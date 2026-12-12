"""Provider-agnostic tool loop: call the model, run the tools it asks for, repeat.

The LLM layer's chat() is single-turn; this module owns the multi-turn loop and
records a trace of every step (which the evaluator later uses to check what
evidence the agent retrieved).
"""
from __future__ import annotations

import json
import time
from contextlib import nullcontext
from dataclasses import dataclass, field
from typing import Any, Callable

from pydantic import BaseModel, ValidationError

from llm import ImagePart, LLMClient, LLMResponse, Message, ToolCall, ToolSpec, Usage, get_client

AGENT_PROFILE = "agent_main"  # model profile in config/models.yaml

import traces  # noqa: E402  (after llm: traces depends on llm)


class AgentLoopError(RuntimeError):
    def __init__(self, message: str, result: "AgentResult"):
        super().__init__(message)
        self.result = result


@dataclass
class ToolOutput:
    """Return this from a tool to attach images (e.g. creative frames) to its result."""
    content: Any
    images: list[ImagePart] = field(default_factory=list)


@dataclass
class Tool:
    name: str
    description: str
    args_model: type[BaseModel]
    fn: Callable[..., Any]  # called as fn(**validated_args)

    @property
    def spec(self) -> ToolSpec:
        return ToolSpec.from_model(self.name, self.description, self.args_model)


class ToolRegistry:
    def __init__(self, tools: list[Tool] | None = None) -> None:
        self._tools: dict[str, Tool] = {}
        for t in tools or []:
            self.add(t)

    def add(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Duplicate tool name {tool.name!r}")
        self._tools[tool.name] = tool

    def tool(self, name: str, description: str, args_model: type[BaseModel]):
        """Decorator form: @registry.tool("get_brief", "...", GetBriefArgs)."""
        def wrap(fn: Callable[..., Any]) -> Callable[..., Any]:
            self.add(Tool(name, description, args_model, fn))
            return fn
        return wrap

    def specs(self) -> list[ToolSpec]:
        return [t.spec for t in self._tools.values()]

    def __contains__(self, name: str) -> bool:
        return name in self._tools

    def execute(self, call: ToolCall) -> tuple[Any, list[ImagePart], str | None]:
        """Run one call. Returns (content, images, error). Never raises for tool problems:
        errors go back to the model as is_error results so it can recover."""
        tool = self._tools.get(call.name)
        if tool is None:
            return None, [], f"Unknown tool {call.name!r}. Available: {sorted(self._tools)}"
        if "_raw" in call.arguments:
            return None, [], f"Arguments were not valid JSON: {call.arguments['_raw'][:300]}"
        try:
            args = tool.args_model.model_validate(call.arguments)
        except ValidationError as e:
            return None, [], f"Invalid arguments for {call.name}: {e.errors(include_url=False)}"
        try:
            out = tool.fn(**args.model_dump())
        except Exception as e:  # noqa: BLE001 - reported to the model
            return None, [], f"{type(e).__name__}: {e}"
        if isinstance(out, ToolOutput):
            return out.content, out.images, None
        return out, [], None


@dataclass
class TraceStep:
    turn: int
    tool: str
    call_id: str
    arguments: dict[str, Any]
    ok: bool
    result_preview: str
    error: str | None = None
    duration_ms: int = 0


@dataclass
class AgentResult:
    final: LLMResponse | None
    messages: list[Message]
    trace: list[TraceStep]
    usage: Usage
    turns: int

    @property
    def parsed(self) -> Any:
        return self.final.parsed if self.final else None

    @property
    def tools_used(self) -> list[str]:
        return [s.tool for s in self.trace]


def _render(content: Any) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, BaseModel):
        return content.model_dump_json()
    return json.dumps(content, ensure_ascii=False, default=str)


def run_agent_loop(client: LLMClient | str, messages: list[Message], tools: ToolRegistry,
                   response_schema: type[BaseModel] | None = None, *, max_turns: int = 12,
                   max_result_chars: int = 20_000, **opts: Any) -> AgentResult:
    """Loop until the model answers without tool calls.

    `client` is a profile name from config/models.yaml (normally AGENT_PROFILE) or an
    already-built LLMClient (tests inject a MockClient this way).

    The last allowed turn is sent with tool_choice="none" so the model must answer.
    Raises AgentLoopError (carrying the partial result) if it still asks for tools.
    """
    if max_turns < 1:
        raise ValueError("max_turns must be >= 1")
    if isinstance(client, str):
        client = get_client(client)
    history = list(messages)
    specs = tools.specs()
    trace: list[TraceStep] = []
    usage = Usage()

    tracer = traces.current()  # active when the caller wraps the run in traces.Tracer(...)
    for turn in range(1, max_turns + 1):
        turn_opts = dict(opts)
        if turn == max_turns and specs:
            turn_opts["tool_choice"] = "none"
        with tracer.step(turn) if tracer else nullcontext():
            resp = client.chat(history, specs or None, response_schema, **turn_opts)
            usage = usage + resp.usage
            history.append(resp.as_message())

            if not resp.tool_calls:
                return AgentResult(final=resp, messages=history, trace=trace, usage=usage, turns=turn)

            if turn == max_turns:
                break
            for call in resp.tool_calls:
                start = time.monotonic()
                with tracer.parent(call.id) if tracer else nullcontext():  # nested LLM calls point at this call
                    content, images, error = tools.execute(call)
                text = _render(content) if error is None else f"ERROR: {error}"
                truncated = len(text) > max_result_chars
                if truncated:
                    text = text[:max_result_chars] + f"\n…[truncated {len(text) - max_result_chars} chars]"
                history.append(Message.tool_result(call.id, text, is_error=error is not None, images=images))
                duration = int((time.monotonic() - start) * 1000)
                trace.append(TraceStep(turn=turn, tool=call.name, call_id=call.id, arguments=call.arguments,
                                       ok=error is None, result_preview=text[:200], error=error, duration_ms=duration))
                if tracer:
                    tracer.tool_call(call_id=call.id, name=call.name, arguments=call.arguments, ok=error is None,
                                     result=text, result_truncated=truncated,
                                     images=[i.source_ref or "" for i in images], error=error, duration_ms=duration)

    result = AgentResult(final=None, messages=history, trace=trace, usage=usage, turns=max_turns)
    raise AgentLoopError(f"Model still requested tools after {max_turns} turns", result)
