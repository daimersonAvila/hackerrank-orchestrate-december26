"""Optional live test against the Anthropic API.

Skipped unless ANTHROPIC_API_KEY is set. Model: ANTHROPIC_TEST_MODEL (default: the
small Haiku model). Cost is a few hundred tokens.

    ANTHROPIC_API_KEY=... python -m pytest -m integration -v
"""
from __future__ import annotations

import os

import pytest
from pydantic import BaseModel

from agent import ToolRegistry, run_agent_loop
from llm import ImagePart, LEDGER, Message, get_client

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(not os.environ.get("ANTHROPIC_API_KEY"), reason="ANTHROPIC_API_KEY not set"),
]
MODEL = os.environ.get("ANTHROPIC_TEST_MODEL", "claude-haiku-5-5")


class BudgetArgs(BaseModel):
    case_id: str


class Answer(BaseModel):
    case_id: str
    budget_usd: float


def test_live_tool_round_trip():
    calls: list[str] = []
    reg = ToolRegistry()

    @reg.tool("get_budget", "Returns the remaining budget in USD for a marketing case id.", BudgetArgs)
    def get_budget(case_id: str):
        calls.append(case_id)
        return {"case_id": case_id, "budget_usd": 187.5}

    client = get_client(f"anthropic:{MODEL}", max_tokens=512)
    result = run_agent_loop(
        client,
        [Message.system("You must call get_budget before answering. Never guess numbers."),
         Message.user("What is the remaining budget for case_77?")],
        reg, Answer, max_turns=4)

    assert calls == ["case_77"], "the model should call the tool exactly once with the right id"
    assert result.parsed == Answer(case_id="case_77", budget_usd=187.5)
    assert result.trace[0].ok and result.turns == 2
    assert result.usage.input_tokens + result.usage.cache_read_tokens > 0 and result.usage.output_tokens > 0
    print("\nusage:", result.usage, "\n", LEDGER.to_markdown(n_requests=1))


def test_live_image_input():
    from pathlib import Path
    jpg = next((Path(__file__).resolve().parents[2] / "dataset" / "media").rglob("*.jpg"), None)
    if jpg is None:
        pytest.skip("dataset media not present")

    class Seen(BaseModel):
        description: str

    client = get_client(f"anthropic:{MODEL}", max_tokens=300)
    r = client.chat([Message.user("Describe this ad image in one sentence.", ImagePart.from_path(jpg))],
                    response_schema=Seen)
    assert r.parsed and len(r.parsed.description) > 10
