"""Deterministic, offline client for tests and evaluator dry-runs.

A script is a list of steps consumed one per model call. A step is an LLMResponse
(text, tool calls or both), an Exception (to exercise retries/errors), or a callable
`(messages, tools, opts) -> LLMResponse` for responses that depend on what was sent.

    mock = MockClient([
        MockClient.turn(tool_calls=[("get_brief", {"campaign_id": "campaign_03"}),
                                    ("query_deliveries", {"case_id": "case_01"})]),
        MockClient.json({"allocations": [], "unallocated_budget_usd": 180}),
    ])
"""
from __future__ import annotations

import itertools
import json
from typing import Any, Callable, Iterable, Sequence

from pydantic import BaseModel

from .base import LLMClient, LLMResponse, Message, ToolCall, ToolSpec, Usage

Responder = Callable[[list[Message], list[ToolSpec], dict[str, Any]], LLMResponse]
Step = LLMResponse | Exception | Responder
CallSpec = ToolCall | tuple[str, dict[str, Any]] | tuple[str, dict[str, Any], str]


class MockScriptExhausted(AssertionError):
    pass


class MockClient(LLMClient):
    """Replays a script of steps, or calls one responder function for every call.

    Every call is recorded in `self.calls` (messages, tools, schema, opts) so tests can
    assert on exactly what the agent sent. Token usage is estimated (~4 chars/token)
    when a step has none, so usage reporting can be exercised offline.
    """

    provider = "mock"
    _ids = itertools.count(1)

    def __init__(self, script: Iterable[Step] | Responder = (), *, model: str = "mock-1", **kw: Any) -> None:
        kw.setdefault("sleep", lambda _s: None)  # retries never really wait
        super().__init__(model, **kw)
        self._responder: Responder | None = script if callable(script) else None
        self._script: list[Step] = [] if callable(script) else list(script)
        self.calls: list[dict[str, Any]] = []

    # ------------------------------------------------------------------ #
    def _chat(self, messages, tools, response_schema: type[BaseModel] | None, opts) -> LLMResponse:
        self.calls.append({"messages": [m.model_copy(deep=True) for m in messages], "tools": list(tools),
                           "response_schema": response_schema, "opts": dict(opts)})
        if self._responder is not None:
            step: Step = self._responder
        elif self._script:
            step = self._script.pop(0)
        else:
            raise MockScriptExhausted(f"MockClient script exhausted at call #{len(self.calls)}")
        if isinstance(step, Exception):
            raise step
        resp = step(messages, tools, opts) if callable(step) else step.model_copy(deep=True)
        if resp.usage.total_tokens == 0:
            sent = sum(len(json.dumps(m.model_dump(), default=str)) for m in messages)
            out = len(resp.text) + sum(len(json.dumps(c.arguments)) for c in resp.tool_calls)
            resp.usage = Usage(input_tokens=sent // 4 + 1, output_tokens=out // 4 + 1)
        return resp

    # ---- scripting after construction (e.g. a mock built by get_client from models.yaml) ----
    def queue(self, *steps: Step) -> "MockClient":
        self._script.extend(steps)
        return self

    def respond_with(self, responder: Responder) -> "MockClient":
        self._responder = responder
        return self

    # ---- inspection ------------------------------------------------------
    @property
    def remaining(self) -> int:
        return len(self._script)

    def assert_exhausted(self) -> None:
        if self._script:
            raise AssertionError(f"{len(self._script)} scripted step(s) were never used")

    def sent(self, call_index: int = -1) -> list[Message]:
        """Messages sent on a given call (default: the last one)."""
        return self.calls[call_index]["messages"]

    # ---- step constructors -------------------------------------------------
    @classmethod
    def turn(cls, text: str = "", tool_calls: Sequence[CallSpec] = ()) -> LLMResponse:
        """An assistant turn with optional text and zero or more tool calls."""
        calls = [cls._as_call(c) for c in tool_calls]
        return LLMResponse(text=text, tool_calls=calls, stop_reason="tool_use" if calls else "end")

    @classmethod
    def tool_call(cls, name: str, arguments: dict[str, Any], call_id: str | None = None) -> LLMResponse:
        return cls.turn(tool_calls=[(name, arguments, call_id) if call_id else (name, arguments)])

    @staticmethod
    def text(text: str) -> LLMResponse:
        return LLMResponse(text=text, stop_reason="end")

    @staticmethod
    def json(obj: Any) -> LLMResponse:
        payload = obj.model_dump(mode="json") if isinstance(obj, BaseModel) else obj
        return LLMResponse(text=json.dumps(payload, ensure_ascii=False), stop_reason="end")

    @classmethod
    def _as_call(cls, c: CallSpec) -> ToolCall:
        if isinstance(c, ToolCall):
            return c
        name, args, *rest = c
        return ToolCall(id=rest[0] if rest else f"call_{next(cls._ids)}", name=name, arguments=args)
