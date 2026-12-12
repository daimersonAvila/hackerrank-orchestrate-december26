"""Provider-agnostic on-disk response cache: wraps any LLMClient.

The key is a SHA-256 over everything that can change the answer (provider, model,
messages incl. image bytes, tools, schema, semantic options). Re-running the same
request is free and deterministic. Cache hits are counted in the ledger but add no tokens.
"""
from __future__ import annotations

import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from .base import LLMClient, LLMResponse, Message, ToolSpec, notify_observers

_NON_SEMANTIC = {"timeout"}
_CACHE_ONLY: ContextVar[bool] = ContextVar("llm_cache_only", default=False)


class CacheMiss(LookupError):
    """Raised inside cache_only() when a response is not cached (no API call is made)."""


@contextmanager
def cache_only():
    """Serve only cached responses in this context; anything else raises CacheMiss. Used to replay
    finished work instantly (no quota) before planning the remaining cases."""
    token = _CACHE_ONLY.set(True)
    try:
        yield
    finally:
        _CACHE_ONLY.reset(token)


class CachedClient(LLMClient):
    def __init__(self, inner: LLMClient, cache_dir: str | Path, *, enabled: bool = True) -> None:
        # Not calling super().__init__: retries/semaphore/ledger stay with the inner client.
        self.inner = inner
        self.provider, self.model = inner.provider, inner.model
        self.profile = inner.profile
        self.default_opts, self.ledger = inner.default_opts, inner.ledger
        self.dir = Path(cache_dir)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.enabled = enabled
        self.hits = self.misses = 0

    def chat(self, messages: list[Message], tools: list[ToolSpec] | None = None,
             response_schema: type[BaseModel] | None = None, **opts: Any) -> LLMResponse:
        key = self.key(messages, tools or [], response_schema, {**self.default_opts, **opts})
        path = self.dir / key[:2] / f"{key}.json"
        if self.enabled and path.exists():
            resp = LLMResponse.model_validate_json(path.read_text(encoding="utf-8"))
            if response_schema is not None and resp.parsed is not None:
                resp.parsed = response_schema.model_validate(resp.parsed)
            resp.cached = True
            self.hits += 1
            if self.ledger:
                self.ledger.record(self.provider, self.model, resp.usage, cached=True)
            notify_observers(client=self, messages=messages, tools=tools or [], response_schema=response_schema,
                             opts={**self.default_opts, **opts}, response=resp, error=None, latency_ms=0)
            return resp
        if _CACHE_ONLY.get():
            raise CacheMiss(f"{self.provider}:{self.model} response not cached")
        resp = self.inner.chat(messages, tools, response_schema, **opts)
        self.misses += 1
        if self.enabled:
            _atomic_write(path, resp.model_dump_json())
        return resp

    def _chat(self, *a, **kw):  # pragma: no cover - never called; chat() delegates to inner
        raise NotImplementedError

    def key(self, messages, tools, response_schema, opts) -> str:
        payload = {
            "provider": self.provider, "model": self.model,
            "messages": [m.model_dump(mode="json") for m in messages],
            "tools": [t.model_dump(mode="json") for t in tools],
            "schema": response_schema.model_json_schema() if response_schema else None,
            "opts": {k: v for k, v in sorted(opts.items()) if k not in _NON_SEMANTIC},
        }
        blob = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)
        return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _atomic_write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)
