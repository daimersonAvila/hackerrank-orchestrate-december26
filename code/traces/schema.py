"""The single trace format (JSONL, one event per line). Version bump on any breaking change.

Event kinds, all sharing TraceBase fields:
  run_start  one per case: metadata about the request being solved
  llm_call   every LLMClient.chat() (agent turns, nested calls made inside tools, cache hits)
  tool_call  every tool the agent loop executed
  fallback   a profile failed after its retries (or is cooling down) and the next profile took over
  run_end    one per case: status, totals, final answer

llm_call.messages holds only the messages added since the previous llm_call of the same
thread (`messages_prefix` = how many leading messages are shared with that call); use
traces.reader.reconstruct_messages() to rebuild the full request. Images are stored as a
hash + size + source_ref, never as base64.
"""
from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field

SCHEMA_VERSION = "1.1"  # 1.1: fallback event, run_end.fallbacks (1.0 files still read)


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class TraceUsage(_Strict):
    input_tokens: int = 0
    output_tokens: int = 0
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class TraceError(_Strict):
    type: str
    message: str
    retryable: bool = False
    status: int | None = None


class TracePart(_Strict):
    type: Literal["text", "image"]
    text: str | None = None  # text parts
    media_type: str | None = None  # image parts
    sha256: str | None = None
    bytes: int | None = None
    source_ref: str | None = None


class TraceToolCall(_Strict):
    id: str
    name: str
    arguments: dict[str, Any]


class TraceMessage(_Strict):
    role: Literal["system", "user", "assistant", "tool"]
    content: list[TracePart] = Field(default_factory=list)
    tool_calls: list[TraceToolCall] = Field(default_factory=list)
    tool_call_id: str | None = None
    is_error: bool = False


class TraceResponse(_Strict):
    text: str
    tool_calls: list[TraceToolCall]
    stop_reason: str
    parsed: Any = None  # JSON of the structured answer when a response_schema was used


class TraceBase(_Strict):
    schema_version: Literal["1.0", "1.1"] = SCHEMA_VERSION
    run_id: str
    case_id: str | None
    seq: int  # order within the file, starting at 1
    ts: str  # ISO-8601 UTC
    step: int | None  # agent turn this event belongs to (None outside the loop)
    parent_call_id: str | None  # tool call that triggered this event (nested LLM calls)


class RunStartEvent(TraceBase):
    kind: Literal["run_start"] = "run_start"
    metadata: dict[str, Any]


class LLMCallEvent(TraceBase):
    kind: Literal["llm_call"] = "llm_call"
    profile: str | None
    provider: str
    model: str
    thread_id: str
    messages_prefix: int
    messages: list[TraceMessage]
    message_count: int
    tools: list[str]
    response_schema: str | None
    options: dict[str, Any]
    response: TraceResponse | None
    usage: TraceUsage
    latency_ms: int
    attempts: int
    cached: bool
    error: TraceError | None


class ToolCallEvent(TraceBase):
    kind: Literal["tool_call"] = "tool_call"
    call_id: str
    name: str
    arguments: dict[str, Any]
    ok: bool
    result: str | None  # rendered result sent to the model (truncated)
    result_truncated: bool
    images: list[str]  # source_ref of images returned to the model
    error: str | None
    duration_ms: int


class FallbackEvent(TraceBase):
    kind: Literal["fallback"] = "fallback"
    from_profile: str
    to_profile: str | None  # None: nothing left to try
    trigger: Literal["rate_limit", "transient", "invalid_output", "auth", "context_length", "bad_request",
                     "cooldown"]
    error: TraceError | None  # the error that caused the switch (None for cooldown skips)
    cooldown_remaining_s: float | None


class RunEndEvent(TraceBase):
    kind: Literal["run_end"] = "run_end"
    status: Literal["ok", "error"]
    duration_ms: int
    llm_calls: int
    tool_calls: int
    errors: int
    fallbacks: int = 0
    usage: TraceUsage
    usage_by_profile: dict[str, TraceUsage]
    final_text: str | None
    final_parsed: Any = None
    error: TraceError | None


TraceEvent = Annotated[Union[RunStartEvent, LLMCallEvent, ToolCallEvent, FallbackEvent, RunEndEvent],
                      Field(discriminator="kind")]


class _EventLine(BaseModel):
    event: TraceEvent


def parse_event(data: dict[str, Any]):
    """Validate one decoded JSONL line into its event model (raises on any schema drift)."""
    return _EventLine.model_validate({"event": data}).event


def json_schema() -> dict[str, Any]:
    """JSON Schema of one JSONL line (written to traces/schema.json for other tools)."""
    return _EventLine.model_json_schema()["$defs"] | {"TraceEvent": _EventLine.model_json_schema()["properties"]["event"]}
