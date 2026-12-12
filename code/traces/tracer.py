"""Write one JSONL trace file per case.

    with Tracer.for_case(run_id, case_id, metadata={...}) as tracer:
        result = run_agent_loop("agent_main", messages, tools, Plan)

While the block is active (in this thread/task), every LLM call is recorded through the
llm observer hook — including calls made inside tools and cache hits — and the agent loop
adds tool_call events. run_end is written on exit with totals and the final answer.
"""
from __future__ import annotations

import hashlib
import json
import threading
import time
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from pydantic import BaseModel

from llm import ImagePart, LLMError, Message, observe

from .schema import (FallbackEvent, LLMCallEvent, RunEndEvent, RunStartEvent, ToolCallEvent, TraceError, TraceMessage, TracePart,
                     TraceResponse, TraceToolCall, TraceUsage)

CODE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_DIR = CODE_DIR / "traces" / "runs"
_CURRENT: ContextVar["Tracer | None"] = ContextVar("current_tracer", default=None)
_OPTION_SKIP = {"timeout"}


def current() -> "Tracer | None":
    return _CURRENT.get()


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _jsonable(value: Any) -> Any:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")
    return json.loads(json.dumps(value, default=str))


def _error(e: BaseException | None) -> TraceError | None:
    if e is None:
        return None
    return TraceError(type=type(e).__name__, message=str(e)[:2000], retryable=bool(getattr(e, "retryable", False)),
                      status=getattr(e, "status", None) if isinstance(e, LLMError) else getattr(e, "status_code", None))


def _part(p) -> TracePart:
    if isinstance(p, ImagePart):
        raw = p.data_b64.encode()
        return TracePart(type="image", media_type=p.media_type, sha256=hashlib.sha256(raw).hexdigest(),
                         bytes=len(raw) * 3 // 4, source_ref=p.source_ref)
    return TracePart(type="text", text=p.text)


def trace_message(m: Message) -> TraceMessage:
    """Neutral, provider-independent view of a message (no opaque replay data, no base64)."""
    return TraceMessage(role=m.role, content=[_part(p) for p in m.content],
                        tool_calls=[TraceToolCall(id=c.id, name=c.name, arguments=c.arguments) for c in m.tool_calls],
                        tool_call_id=m.tool_call_id, is_error=m.is_error)


class Tracer:
    def __init__(self, path: str | Path, run_id: str, case_id: str | None = None,
                 metadata: dict[str, Any] | None = None) -> None:
        self.path = Path(path)
        self.run_id, self.case_id = run_id, case_id
        self.metadata = metadata or {}
        self._lock = threading.Lock()
        self._seq = 0
        self._threads: dict[str, list[dict]] = {}  # thread_id -> messages last sent (serialised)
        self._step: ContextVar[int | None] = ContextVar(f"step_{id(self)}", default=None)
        self._parent: ContextVar[str | None] = ContextVar(f"parent_{id(self)}", default=None)
        self._llm_events: list[LLMCallEvent] = []
        self._tool_events = 0
        self._fallbacks = 0
        self._errors = 0
        self._start = 0.0
        self._fh = None
        self._tokens: list = []

    @classmethod
    def for_case(cls, run_id: str, case_id: str, metadata: dict[str, Any] | None = None,
                 base_dir: str | Path = DEFAULT_DIR) -> "Tracer":
        return cls(Path(base_dir) / run_id / f"{case_id}.jsonl", run_id, case_id, metadata)

    # ------------------------------------------------------------------ lifecycle
    def __enter__(self) -> "Tracer":
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._fh = self.path.open("w", encoding="utf-8", newline="\n")
        self._start = time.monotonic()
        self._tokens = [_CURRENT.set(self)]
        self._observe = observe(self)
        self._observe.__enter__()
        self._write(RunStartEvent(**self._base(), metadata=_jsonable(self.metadata)))
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        try:
            top = [e for e in self._llm_events if e.parent_call_id is None and e.response is not None]
            final = top[-1].response if top else None
            usage, by_profile = TraceUsage(), {}
            for e in self._llm_events:
                usage = _add(usage, e.usage)
                key = e.profile or f"{e.provider}:{e.model}"
                by_profile[key] = _add(by_profile.get(key, TraceUsage()), e.usage)
            self._write(RunEndEvent(
                **self._base(step=None, parent=None), status="error" if exc else "ok",
                duration_ms=int((time.monotonic() - self._start) * 1000), llm_calls=len(self._llm_events),
                tool_calls=self._tool_events, errors=self._errors + (1 if exc else 0), fallbacks=self._fallbacks,
                usage=usage,
                usage_by_profile=by_profile, final_text=final.text if final else None,
                final_parsed=final.parsed if final else None, error=_error(exc)))
        finally:
            self._observe.__exit__(exc_type, exc, tb)
            for t in reversed(self._tokens):
                _CURRENT.reset(t)
            self._fh.close()

    # ------------------------------------------------------------------ context used by the agent loop
    @contextmanager
    def step(self, n: int):
        token = self._step.set(n)
        try:
            yield
        finally:
            self._step.reset(token)

    @contextmanager
    def parent(self, call_id: str):
        token = self._parent.set(call_id)
        try:
            yield
        finally:
            self._parent.reset(token)

    # ------------------------------------------------------------------ events
    def on_llm_call(self, *, client, messages, tools, response_schema, opts, response, error, latency_ms) -> None:
        serial = [trace_message(m).model_dump(mode="json") for m in messages]
        thread_id = hashlib.sha256(json.dumps(serial[:2], sort_keys=True).encode()).hexdigest()[:16]
        with self._lock:
            prev = self._threads.get(thread_id, [])
            prefix = len(prev) if serial[:len(prev)] == prev else 0
            self._threads[thread_id] = serial
        resp = None
        if response is not None:
            resp = TraceResponse(text=response.text, stop_reason=response.stop_reason, parsed=_jsonable(response.parsed),
                                 tool_calls=[TraceToolCall(id=c.id, name=c.name, arguments=c.arguments)
                                             for c in response.tool_calls])
        usage = TraceUsage(**response.usage.model_dump()) if response is not None else TraceUsage()
        event = LLMCallEvent(
            **self._base(), profile=getattr(client, "profile", None), provider=client.provider, model=client.model,
            thread_id=thread_id, messages_prefix=prefix, messages=[TraceMessage(**m) for m in serial[prefix:]],
            message_count=len(serial), tools=[t.name for t in tools],
            response_schema=response_schema.__name__ if response_schema else None,
            options={k: _jsonable(v) for k, v in sorted(opts.items()) if k not in _OPTION_SKIP},
            response=resp, usage=usage, latency_ms=latency_ms,
            attempts=getattr(response, "attempts", 0) if response is not None else 0,
            cached=bool(getattr(response, "cached", False)), error=_error(error))
        with self._lock:
            self._llm_events.append(event)
            self._errors += error is not None
        self._write(event)

    def on_fallback(self, *, from_profile: str, to_profile: str | None, trigger: str, error: BaseException | None,
                    cooldown_remaining_s: float | None) -> None:
        with self._lock:
            self._fallbacks += to_profile is not None
        self._write(FallbackEvent(**self._base(), from_profile=from_profile, to_profile=to_profile, trigger=trigger,
                                  error=_error(error),
                                  cooldown_remaining_s=None if cooldown_remaining_s is None
                                  else round(cooldown_remaining_s, 3)))

    def tool_call(self, *, call_id: str, name: str, arguments: dict[str, Any], ok: bool, result: str | None,
                  result_truncated: bool, images: list[str], error: str | None, duration_ms: int) -> None:
        with self._lock:
            self._tool_events += 1
            self._errors += not ok
        self._write(ToolCallEvent(**self._base(), call_id=call_id, name=name, arguments=_jsonable(arguments), ok=ok,
                                  result=result, result_truncated=result_truncated, images=images, error=error,
                                  duration_ms=duration_ms))

    # ------------------------------------------------------------------ internals
    def _base(self, step: Any = ..., parent: Any = ...) -> dict[str, Any]:
        with self._lock:
            self._seq += 1
            seq = self._seq
        return {"run_id": self.run_id, "case_id": self.case_id, "seq": seq, "ts": _now(),
                "step": self._step.get() if step is ... else step,
                "parent_call_id": self._parent.get() if parent is ... else parent}

    def _write(self, event) -> None:
        line = event.model_dump_json()
        with self._lock:
            self._fh.write(line + "\n")
            self._fh.flush()


def _add(a: TraceUsage, b: TraceUsage) -> TraceUsage:
    return TraceUsage(**{k: getattr(a, k) + getattr(b, k) for k in TraceUsage.model_fields})
