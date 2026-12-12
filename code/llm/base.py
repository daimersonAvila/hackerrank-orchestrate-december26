"""Provider-neutral types, the LLMClient contract, errors, retries and usage accounting.

Adapters (anthropic_client.py, openai_client.py, mock_client.py) only translate
between these neutral types and their SDK. Everything shared lives here:
defaults, message validation, retries with backoff, concurrency limits,
structured-output validation/repair and the usage ledger.
"""
from __future__ import annotations

import base64
import io
import json
import random
import re
import threading
import time
from abc import ABC, abstractmethod
from collections import defaultdict
from contextlib import contextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import Any, Callable, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, ValidationError

# --------------------------------------------------------------------------- #
# Neutral message types
# --------------------------------------------------------------------------- #

ImageMediaType = Literal["image/jpeg", "image/png", "image/webp", "image/gif"]
_PIL_FORMAT = {"image/jpeg": "JPEG", "image/png": "PNG", "image/webp": "WEBP", "image/gif": "GIF"}
_MAX_IMAGE_BYTES = 3_750_000  # raw bytes; ~5 MB once base64-encoded (strictest provider limit)


class TextPart(BaseModel):
    type: Literal["text"] = "text"
    text: str


class ImagePart(BaseModel):
    type: Literal["image"] = "image"
    media_type: ImageMediaType
    data_b64: str
    source_ref: str | None = None  # e.g. "media/nike/x.jpg" or "ad_13#t=00:03" — kept for citations

    @classmethod
    def from_bytes(cls, data: bytes, *, source_ref: str | None = None, max_side: int = 1568) -> "ImagePart":
        """Downscale to max_side, re-encode if needed, and keep under the size limit."""
        from PIL import Image  # local import: pillow only needed when images are used

        img = Image.open(io.BytesIO(data))
        fmt = (img.format or "").upper()
        media_type = next((m for m, f in _PIL_FORMAT.items() if f == fmt), None)
        resized = max(img.size) > max_side
        if not resized and media_type and len(data) <= _MAX_IMAGE_BYTES:
            return cls(media_type=media_type, data_b64=base64.b64encode(data).decode(), source_ref=source_ref)
        if resized:
            img.thumbnail((max_side, max_side))
        if img.mode not in ("RGB", "L"):
            img = img.convert("RGB")
        quality = 88
        while True:
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality)
            if buf.tell() <= _MAX_IMAGE_BYTES or quality <= 40:
                break
            quality -= 12
        return cls(media_type="image/jpeg", data_b64=base64.b64encode(buf.getvalue()).decode(), source_ref=source_ref)

    @classmethod
    def from_path(cls, path: str | Path, *, source_ref: str | None = None, max_side: int = 1568) -> "ImagePart":
        p = Path(path)
        return cls.from_bytes(p.read_bytes(), source_ref=source_ref or str(p), max_side=max_side)

    def data_url(self) -> str:
        return f"data:{self.media_type};base64,{self.data_b64}"


ContentPart = Union[TextPart, ImagePart]


class ToolCall(BaseModel):
    id: str
    name: str
    arguments: dict[str, Any]  # always a parsed dict; {"_raw": "..."} if the provider sent invalid JSON


class Message(BaseModel):
    role: Literal["system", "user", "assistant", "tool"]
    content: list[ContentPart] = Field(default_factory=list)
    tool_calls: list[ToolCall] = Field(default_factory=list)  # assistant only
    tool_call_id: str | None = None  # tool only
    is_error: bool = False  # tool only: the tool failed
    # Provider-native replay data (reasoning/thinking blocks, item ids). Used only when the
    # message is sent back to the same provider; ignored otherwise. JSON-serialisable.
    opaque: dict[str, Any] | None = None

    @property
    def text(self) -> str:
        return "".join(p.text for p in self.content if isinstance(p, TextPart))

    @classmethod
    def system(cls, text: str) -> "Message":
        return cls(role="system", content=[TextPart(text=text)])

    @classmethod
    def user(cls, *parts: str | ContentPart) -> "Message":
        return cls(role="user", content=[TextPart(text=p) if isinstance(p, str) else p for p in parts])

    @classmethod
    def assistant(cls, text: str = "", tool_calls: list[ToolCall] | None = None) -> "Message":
        return cls(role="assistant", content=[TextPart(text=text)] if text else [], tool_calls=tool_calls or [])

    @classmethod
    def tool_result(cls, tool_call_id: str, result: Any, *, is_error: bool = False,
                    images: list[ImagePart] | None = None) -> "Message":
        text = result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, default=str)
        return cls(role="tool", tool_call_id=tool_call_id, is_error=is_error,
                   content=[TextPart(text=text), *(images or [])])


class ToolSpec(BaseModel):
    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema (type: object)

    @classmethod
    def from_model(cls, name: str, description: str, model: type[BaseModel]) -> "ToolSpec":
        return cls(name=name, description=description, parameters=inline_refs(model.model_json_schema()))


class Usage(BaseModel):
    input_tokens: int = 0  # uncached input tokens
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens + self.cache_read_tokens + self.cache_write_tokens

    def __add__(self, other: "Usage") -> "Usage":
        return Usage(**{k: getattr(self, k) + getattr(other, k) for k in Usage.model_fields})


StopReason = Literal["end", "tool_use", "max_tokens", "other"]


class LLMResponse(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    text: str = ""
    tool_calls: list[ToolCall] = Field(default_factory=list)
    parsed: Any = None  # instance of response_schema when requested
    structured: Any = None  # adapter-provided raw candidate (dict or JSON string) for parsing
    stop_reason: StopReason = "end"
    usage: Usage = Field(default_factory=Usage)
    provider: str = ""
    model: str = ""
    latency_ms: int = 0
    attempts: int = 1
    cached: bool = False  # served from CachedClient
    opaque: dict[str, Any] | None = None
    raw: Any = Field(default=None, exclude=True)

    def as_message(self) -> Message:
        """The assistant turn to append to history before sending tool results."""
        return Message(role="assistant", content=[TextPart(text=self.text)] if self.text else [],
                       tool_calls=self.tool_calls, opaque=self.opaque)


# --------------------------------------------------------------------------- #
# Errors
# --------------------------------------------------------------------------- #

class LLMError(Exception):
    retryable = False

    def __init__(self, message: str, *, provider: str = "", status: int | None = None, cause: Exception | None = None):
        super().__init__(message)
        self.provider, self.status, self.cause = provider, status, cause


class RateLimitError(LLMError):
    retryable = True

    def __init__(self, message: str, *, retry_after: float | None = None, **kw):
        super().__init__(message, **kw)
        self.retry_after = retry_after


class QuotaExhaustedError(RateLimitError):
    """Daily or billing quota used up: waiting seconds will not help, so it is not retried here,
    but it counts as a rate limit for fallback policies (another model may still have quota)."""
    retryable = False


class TransientError(LLMError):  # 5xx, overloaded, timeouts, connection resets
    retryable = True


class ContextLengthError(LLMError):
    pass


class BadRequestError(LLMError):
    pass


class AuthError(LLMError):  # bad key, permissions, exhausted quota/billing
    pass


class StructuredOutputError(LLMError):
    def __init__(self, message: str, *, response: LLMResponse | None = None, **kw):
        super().__init__(message, **kw)
        self.response = response


_CONTEXT_HINTS = ("context_length", "context length", "prompt is too long", "too many tokens", "maximum context")
# Quota that resets only after a day or a payment. Do NOT include generic words such as "quota" or
# "billing": Gemini's per-minute 429 says "exceeded your current quota ... plan and billing details".
_EXHAUSTED_HINTS = ("insufficient_quota", "credit balance", "spend limit", "per day", "perday", "requests_per_day",
                    "daily limit", "daily quota", "billing_not_active", "budget exceeded")


_PROVIDER_MODULES = {"anthropic", "openai", "httpx", "httpx2", "httpcore", "httpcore2"}


def is_provider_error(exc: Exception) -> bool:
    """True for neutral errors and for exceptions raised by an SDK or its HTTP stack."""
    if isinstance(exc, (LLMError, TimeoutError, ConnectionError)):
        return True
    return any((getattr(c, "__module__", "") or "").partition(".")[0] in _PROVIDER_MODULES for c in type(exc).__mro__)


def error_detail(body: Any, limit: int = 600) -> str:
    """Human-readable message from an API error body: dict, list of dicts (Gemini) or text."""
    if isinstance(body, list) and body:
        body = body[0]
    if isinstance(body, dict):
        inner = body.get("error", body)
        if isinstance(inner, dict):
            text = inner.get("message") or json.dumps(inner, ensure_ascii=False)
        else:
            text = str(inner)
    elif body is None:
        return ""
    else:
        text = str(body)
    return text[:limit]


def classify_sdk_error(exc: Exception, provider: str) -> LLMError:
    """Map any SDK exception (anthropic/openai share the same httpx-based shape) to a neutral error."""
    if isinstance(exc, LLMError):
        return exc
    name = type(exc).__name__
    status = getattr(exc, "status_code", None)
    msg = str(exc)
    body = getattr(exc, "body", None)
    detail = error_detail(body)
    if detail and detail not in msg:
        msg = f"{msg} - {detail}"  # some compatible servers send bodies the SDK can't summarise
    err_type = body.get("type") if isinstance(body, dict) else None
    low = " ".join(str(x) for x in (msg, getattr(exc, "code", None), err_type) if x).lower()
    kw = dict(provider=provider, status=status, cause=exc)
    if "Timeout" in name or "Connection" in name:
        return TransientError(msg, **kw)
    if status is None:
        return LLMError(msg, **kw)
    if any(h in low for h in _EXHAUSTED_HINTS) and status in (400, 402, 403, 429):
        return QuotaExhaustedError(msg, retry_after=None, **kw)
    if status == 429:
        return RateLimitError(msg, retry_after=_retry_after(exc), **kw)
    if status in (401, 403):
        return AuthError(msg, **kw)
    if status == 413 or any(h in low for h in _CONTEXT_HINTS):
        return ContextLengthError(msg, **kw)
    if status in (408, 409) or status >= 500:  # includes Anthropic 529 overloaded
        return TransientError(msg, **kw)
    return BadRequestError(msg, **kw)


def _retry_after(exc: Exception) -> float | None:
    headers = getattr(getattr(exc, "response", None), "headers", None) or {}
    for key in ("retry-after-ms", "retry-after"):
        val = headers.get(key)
        if val is None:
            continue
        try:
            return float(val) / (1000 if key.endswith("-ms") else 1)
        except ValueError:
            pass
    # Gemini puts it in the body: RetryInfo "retryDelay": "58s" and/or "Please retry in 58.15s."
    text = f"{json.dumps(getattr(exc, 'body', None), default=str)} {exc}"
    m = re.search(r'"retryDelay"\s*:\s*"(\d+(?:\.\d+)?)s"', text) or \
        re.search(r"retry in (\d+(?:\.\d+)?)\s*s", text, re.I)
    return float(m.group(1)) if m else None


# --------------------------------------------------------------------------- #
# Usage ledger (feeds evaluation/usage_report.md)
# --------------------------------------------------------------------------- #

class UsageLedger:
    """Thread-safe per (provider, model) totals of calls, tokens, retries and cache hits."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self._lock:
            self._rows: dict[tuple[str, str], dict[str, Any]] = defaultdict(
                lambda: {"calls": 0, "cache_hits": 0, "retries": 0, "errors": 0, "latency_ms": 0, "usage": Usage()})

    def record(self, provider: str, model: str, usage: Usage, *, latency_ms: int = 0, attempts: int = 1,
               cached: bool = False, error: bool = False) -> None:
        with self._lock:
            row = self._rows[(provider, model)]
            if cached:
                row["cache_hits"] += 1
                return
            row["calls"] += 1
            row["retries"] += max(attempts - 1, 0)
            row["errors"] += int(error)
            row["latency_ms"] += latency_ms
            row["usage"] = row["usage"] + usage

    def snapshot(self) -> dict[tuple[str, str], dict[str, Any]]:
        with self._lock:
            return {k: {**v, "usage": v["usage"].model_copy()} for k, v in self._rows.items()}

    def to_markdown(self, n_requests: int, pricing: dict[str, dict[str, float]] | None = None) -> str:
        """pricing: {"provider:model": {"input": $/MTok, "output": ..., "cache_read": ..., "cache_write": ...}}"""
        pricing = pricing or {}
        rows = self.snapshot()
        lines = ["| Provider | Model | Calls | Cache hits | Retries | Input | Cache read | Cache write | Output | Total tokens | Est. cost (USD) |",
                 "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        tot, tot_calls, tot_hits, tot_cost, cost_known = Usage(), 0, 0, 0.0, True
        for (prov, model), r in sorted(rows.items()):
            u: Usage = r["usage"]
            cost = estimate_cost(u, pricing.get(f"{prov}:{model}"))
            cost_known &= cost is not None
            tot, tot_calls, tot_hits = tot + u, tot_calls + r["calls"], tot_hits + r["cache_hits"]
            tot_cost += cost or 0.0
            lines.append(f"| {prov} | {model} | {r['calls']} | {r['cache_hits']} | {r['retries']} | {u.input_tokens:,} | "
                         f"{u.cache_read_tokens:,} | {u.cache_write_tokens:,} | {u.output_tokens:,} | {u.total_tokens:,} | "
                         f"{'n/a' if cost is None else f'{cost:.4f}'} |")
        cost_txt = f"{tot_cost:.4f}" if cost_known else f"{tot_cost:.4f} (some models have no price configured)"
        n = max(n_requests, 1)
        lines += [f"| **Total** | | {tot_calls} | {tot_hits} | | {tot.input_tokens:,} | {tot.cache_read_tokens:,} | "
                  f"{tot.cache_write_tokens:,} | {tot.output_tokens:,} | {tot.total_tokens:,} | {cost_txt} |",
                  "",
                  f"- Requests in run: {n_requests}",
                  f"- Average tokens per request: {tot.total_tokens / n:,.1f}",
                  f"- Average model calls per request: {tot_calls / n:,.2f}",
                  f"- Estimated cost per request (USD): {tot_cost / n:.5f}"]
        return "\n".join(lines)


def estimate_cost(u: Usage, price: dict[str, float] | None) -> float | None:
    if not price:
        return None
    inp = price["input"]
    return (u.input_tokens * inp + u.output_tokens * price["output"]
            + u.cache_read_tokens * price.get("cache_read", inp)
            + u.cache_write_tokens * price.get("cache_write", inp)) / 1_000_000


LEDGER = UsageLedger()  # process-wide default

# --------------------------------------------------------------------------- #
# Observers (tracing hook)
# --------------------------------------------------------------------------- #

_OBSERVERS: ContextVar[tuple[Any, ...]] = ContextVar("llm_observers", default=())


@contextmanager
def observe(observer: Any):
    """Within this context (thread/task-local), every LLMClient.chat() call is reported to
    observer.on_llm_call(client=, messages=, tools=, response_schema=, opts=, response=,
    error=, latency_ms=). Used by traces/; the llm layer does not depend on it."""
    token = _OBSERVERS.set((*_OBSERVERS.get(), observer))
    try:
        yield observer
    finally:
        _OBSERVERS.reset(token)


def notify_fallback(**event: Any) -> None:
    """Report a profile switch (see llm/fallback.py) to observers that implement on_fallback()."""
    for obs in _OBSERVERS.get():
        handler = getattr(obs, "on_fallback", None)
        if handler is None:
            continue
        try:
            handler(**event)
        except Exception as e:  # noqa: BLE001 - tracing must never break a run
            import warnings

            warnings.warn(f"LLM observer {type(obs).__name__} failed: {e!r}", stacklevel=2)


def notify_observers(**event: Any) -> None:
    for obs in _OBSERVERS.get():
        try:
            obs.on_llm_call(**event)
        except Exception as e:  # noqa: BLE001 - tracing must never break a run
            import warnings

            warnings.warn(f"LLM observer {type(obs).__name__} failed: {e!r}", stacklevel=2)

# --------------------------------------------------------------------------- #
# Client contract
# --------------------------------------------------------------------------- #

class RateLimiter:
    """Spaces requests so at most `rpm` start per rolling minute. Shared by every client that
    targets the same provider:model (free-tier quotas are per model, not per profile)."""

    _shared: dict[str, "RateLimiter"] = {}
    _shared_lock = threading.Lock()

    def __init__(self, rpm: float, clock: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep) -> None:
        self.rpm, self._clock, self._sleep = rpm, clock, sleep
        self._starts: list[float] = []
        self._lock = threading.Lock()

    @classmethod
    def shared(cls, key: str, rpm: float) -> "RateLimiter":
        with cls._shared_lock:
            lim = cls._shared.get(key)
            if lim is None or lim.rpm != rpm:
                lim = cls._shared[key] = cls(rpm)
            return lim

    def acquire(self) -> float:
        """Block until a request may start; returns seconds waited."""
        waited = 0.0
        while True:
            with self._lock:
                now = self._clock()
                self._starts = [t for t in self._starts if now - t < 60.0]
                if len(self._starts) < self.rpm:
                    self._starts.append(now)
                    return waited
                delay = 60.0 - (now - self._starts[0]) + 0.05
            self._sleep(delay)
            waited += delay


DEFAULT_OPTS: dict[str, Any] = {
    "max_tokens": 4096,
    # None = not sent. Current Anthropic models accept no sampling params and OpenAI reasoning
    # models reject temperature; set it explicitly only for models that support it.
    "temperature": None,
    "tool_choice": "auto",  # "auto" | "none" | "required" | {"name": "<tool>"}
    "cache": True,  # prompt-cache hint (explicit for Anthropic, automatic for OpenAI)
    "timeout": 120.0,
}


class LLMClient(ABC):
    provider: str = "base"

    def __init__(self, model: str, *, max_retries: int = 5, max_concurrency: int = 8,
                 ledger: UsageLedger | None = LEDGER, sleep: Callable[[float], None] = time.sleep,
                 max_rpm: float | None = None, **default_opts: Any) -> None:
        self.model = model
        self.profile: str | None = None  # set by the registry when built from a named profile
        self.max_retries = max_retries
        self.ledger = ledger
        self.default_opts = {**DEFAULT_OPTS, **default_opts}
        self._sem = threading.BoundedSemaphore(max_concurrency)
        self._sleep = sleep
        self.rate_limiter = RateLimiter.shared(f"{self.provider}:{model}", max_rpm) if max_rpm else None

    # ---- public API -------------------------------------------------------
    def chat(self, messages: list[Message], tools: list[ToolSpec] | None = None,
             response_schema: type[BaseModel] | None = None, **opts: Any) -> LLMResponse:
        """One model turn. Never executes tools; the caller runs the tool loop."""
        validate_messages(messages)
        opts = {**self.default_opts, **opts}
        tools = tools or []
        start = time.monotonic()
        resp, error = None, None
        try:
            resp = self._chat_with_repair(messages, tools, response_schema, opts)
            return resp
        except Exception as e:
            error = e
            raise
        finally:
            if _OBSERVERS.get():
                notify_observers(client=self, messages=messages, tools=tools, response_schema=response_schema,
                                 opts=opts, response=resp if error is None else getattr(error, "response", None),
                                 error=error, latency_ms=int((time.monotonic() - start) * 1000))

    def _chat_with_repair(self, messages, tools, response_schema, opts) -> LLMResponse:
        resp = self._call(messages, tools, response_schema, opts)
        if response_schema is None or resp.tool_calls:
            return resp
        try:
            resp.parsed = parse_structured(response_schema, resp.structured if resp.structured is not None else resp.text)
            return resp
        except (ValidationError, ValueError) as err:
            if resp.stop_reason == "max_tokens":
                raise StructuredOutputError("Output truncated at max_tokens before the structured result was complete",
                                            response=resp, provider=self.provider) from err
            first_error = err
        # one repair attempt, feeding the validation error back to the model
        repair = [*messages, *self._repair_messages(resp, _short_error(first_error))]
        resp2 = self._call(repair, tools, response_schema, opts)
        resp2.usage = resp.usage + resp2.usage
        resp2.attempts += resp.attempts
        try:
            resp2.parsed = parse_structured(response_schema, resp2.structured if resp2.structured is not None else resp2.text)
        except (ValidationError, ValueError) as err:
            raise StructuredOutputError(f"Structured output invalid after repair: {_short_error(err)}",
                                        response=resp2, provider=self.provider) from err
        return resp2

    # ---- adapter hooks ----------------------------------------------------
    @abstractmethod
    def _chat(self, messages: list[Message], tools: list[ToolSpec],
              response_schema: type[BaseModel] | None, opts: dict[str, Any]) -> LLMResponse:
        """Translate, call the SDK once, translate back. Raise SDK errors untouched."""

    def _repair_messages(self, resp: LLMResponse, error: str) -> list[Message]:
        return [resp.as_message(),
                Message.user(f"Your previous answer did not match the required JSON schema: {error}\n"
                             "Reply again with only a corrected JSON object that matches the schema.")]

    # ---- internals --------------------------------------------------------
    def _call(self, messages, tools, response_schema, opts) -> LLMResponse:
        attempt = 0
        while True:
            attempt += 1
            start = time.monotonic()
            try:
                if self.rate_limiter:
                    self.rate_limiter.acquire()  # stay under the provider's requests-per-minute quota
                with self._sem:
                    resp = self._chat(messages, tools, response_schema, opts)
            except Exception as exc:  # noqa: BLE001 - classified below
                if not is_provider_error(exc):
                    raise  # programming errors and test assertions surface unchanged
                err = classify_sdk_error(exc, self.provider)
                if not err.retryable or attempt > self.max_retries:
                    if self.ledger:
                        self.ledger.record(self.provider, self.model, Usage(), attempts=attempt, error=True)
                    raise err from exc
                self._sleep(_backoff(attempt, getattr(err, "retry_after", None)))
                continue
            resp.latency_ms = int((time.monotonic() - start) * 1000)
            resp.attempts = attempt
            resp.provider, resp.model = resp.provider or self.provider, resp.model or self.model
            if self.ledger:
                self.ledger.record(self.provider, self.model, resp.usage, latency_ms=resp.latency_ms, attempts=attempt)
            return resp


def _backoff(attempt: int, retry_after: float | None) -> float:
    if retry_after is not None:
        return min(retry_after, 90.0) + random.uniform(0, 0.5)
    return min(2 ** (attempt - 1), 30.0) * random.uniform(0.5, 1.0) + 0.25


# --------------------------------------------------------------------------- #
# Helpers shared by adapters
# --------------------------------------------------------------------------- #

def validate_messages(messages: list[Message]) -> None:
    if not messages:
        raise BadRequestError("messages is empty")
    open_calls: set[str] = set()
    for i, m in enumerate(messages):
        if m.role == "system" and i != 0:
            raise BadRequestError("Only one system message is allowed, and it must be first")
        if m.role == "tool":
            if not m.tool_call_id:
                raise BadRequestError(f"messages[{i}] has role 'tool' but no tool_call_id")
            if m.tool_call_id not in open_calls:
                raise BadRequestError(f"messages[{i}] answers unknown tool_call_id {m.tool_call_id!r}")
        if m.tool_calls and m.role != "assistant":
            raise BadRequestError(f"messages[{i}]: only assistant messages may carry tool_calls")
        if m.role == "assistant":
            open_calls = {c.id for c in m.tool_calls}


def system_text(messages: list[Message]) -> tuple[str | None, list[Message]]:
    if messages and messages[0].role == "system":
        return messages[0].text, messages[1:]
    return None, messages


def parse_tool_arguments(raw: str | dict | None) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if not raw:
        return {}
    try:
        val = json.loads(raw)
        return val if isinstance(val, dict) else {"_raw": raw}
    except json.JSONDecodeError:
        return {"_raw": raw}


_FENCE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.S)


def parse_structured(schema: type[BaseModel], candidate: Any) -> BaseModel:
    if isinstance(candidate, dict):
        return schema.model_validate(candidate)
    if not isinstance(candidate, str) or not candidate.strip():
        raise ValueError("Model returned no structured content")
    m = _FENCE.match(candidate)
    return schema.model_validate_json(m.group(1) if m else candidate)


def _short_error(err: Exception, limit: int = 1500) -> str:
    text = str(err)
    return text if len(text) <= limit else text[:limit] + " …"


def inline_refs(schema: dict[str, Any]) -> dict[str, Any]:
    """Inline $defs/$ref so every provider sees a self-contained schema (no recursion support)."""
    defs = schema.get("$defs", {})

    def walk(node: Any) -> Any:
        if isinstance(node, dict):
            if "$ref" in node:
                target = defs[node["$ref"].split("/")[-1]]
                extra = {k: v for k, v in node.items() if k != "$ref"}
                return walk({**target, **extra})
            return {k: walk(v) for k, v in node.items() if k != "$defs"}
        if isinstance(node, list):
            return [walk(v) for v in node]
        return node

    return walk(schema)


def strict_json_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Make a Pydantic JSON schema acceptable to strict structured-output modes:
    every object closed (additionalProperties: false) and every property required
    (optional fields stay nullable through their anyOf/null branch); drops 'default'."""

    def walk(node: Any) -> Any:
        if isinstance(node, list):
            return [walk(v) for v in node]
        if not isinstance(node, dict):
            return node
        out = {k: walk(v) for k, v in node.items() if k != "default"}
        if out.get("type") == "object" and "properties" in out:
            out["additionalProperties"] = False
            out["required"] = list(out["properties"].keys())
        return out

    return walk(inline_refs(schema))
