"""Read trace files. The evaluator uses only these functions to inspect a run."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

from .schema import FallbackEvent, LLMCallEvent, RunEndEvent, RunStartEvent, ToolCallEvent, TraceMessage, parse_event


def iter_events(path: str | Path) -> Iterator:
    with Path(path).open(encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if line.strip():
                try:
                    yield parse_event(json.loads(line))
                except Exception as e:  # noqa: BLE001
                    raise ValueError(f"{path}:{n}: invalid trace event: {e}") from e


def read_events(path: str | Path) -> list:
    return list(iter_events(path))


@dataclass
class CaseTrace:
    path: Path
    start: RunStartEvent | None = None
    end: RunEndEvent | None = None
    llm_calls: list[LLMCallEvent] = field(default_factory=list)
    tool_calls: list[ToolCallEvent] = field(default_factory=list)
    fallbacks: list[FallbackEvent] = field(default_factory=list)

    @property
    def case_id(self) -> str | None:
        return (self.start or self.end).case_id if (self.start or self.end) else None

    @property
    def tools_used(self) -> list[str]:
        return [t.name for t in self.tool_calls]

    def agent_calls(self) -> list[LLMCallEvent]:
        """LLM calls made by the agent loop itself (not inside tools)."""
        return [e for e in self.llm_calls if e.parent_call_id is None]

    def full_messages(self, event: LLMCallEvent) -> list[TraceMessage]:
        return reconstruct_messages(self.llm_calls, event)


def load_case(path: str | Path) -> CaseTrace:
    ct = CaseTrace(path=Path(path))
    for e in iter_events(path):
        if isinstance(e, RunStartEvent):
            ct.start = e
        elif isinstance(e, RunEndEvent):
            ct.end = e
        elif isinstance(e, LLMCallEvent):
            ct.llm_calls.append(e)
        elif isinstance(e, ToolCallEvent):
            ct.tool_calls.append(e)
        elif isinstance(e, FallbackEvent):
            ct.fallbacks.append(e)
    return ct


def load_run(run_dir: str | Path) -> dict[str, CaseTrace]:
    """All case traces of a run directory, keyed by case_id."""
    out = {}
    for p in sorted(Path(run_dir).glob("*.jsonl")):
        ct = load_case(p)
        out[ct.case_id or p.stem] = ct
    return out


def reconstruct_messages(llm_calls: list[LLMCallEvent], event: LLMCallEvent) -> list[TraceMessage]:
    """Full message list sent in `event`, rebuilt from the deltas of its thread."""
    history: list[TraceMessage] = []
    for e in llm_calls:
        if e.thread_id != event.thread_id or e.seq > event.seq:
            continue
        history = history[:e.messages_prefix] + list(e.messages)
        if e.seq == event.seq:
            break
    if len(history) != event.message_count:
        raise ValueError(f"could not rebuild messages for seq {event.seq}: got {len(history)}, "
                         f"expected {event.message_count}")
    return history
