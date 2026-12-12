"""Optional live tests: the same tool round trip against every provider whose key is set.

    ANTHROPIC_API_KEY=... OPENAI_API_KEY=... python -m pytest -m integration -v -s

Models: ANTHROPIC_TEST_MODEL (default claude-haiku-5-5), OPENAI_TEST_MODEL (required to run
OpenAI cases; OPENAI_BASE_URL may point to any OpenAI-compatible server). A few hundred
tokens per provider.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest
from pydantic import BaseModel

from agent import ToolRegistry, run_agent_loop
from llm import ImagePart, Message, UsageLedger, get_client

pytestmark = pytest.mark.integration


def _live(spec_env: str, key_env: str, prefix: str, default: str | None = None):
    model = os.environ.get(spec_env, default)
    reason = None if os.environ.get(key_env) else f"{key_env} not set"
    reason = reason or (None if model else f"{spec_env} not set")
    return pytest.param(f"{prefix}:{model}", id=prefix, marks=pytest.mark.skipif(bool(reason), reason=reason or ""))


LIVE = [_live("ANTHROPIC_TEST_MODEL", "ANTHROPIC_API_KEY", "anthropic", "claude-haiku-5-5"),
        _live("OPENAI_TEST_MODEL", "OPENAI_API_KEY", "openai"),
        _live("OPENAI_TEST_MODEL", "OPENAI_API_KEY", "openai-responses")]


class BudgetArgs(BaseModel):
    case_id: str


class Answer(BaseModel):
    case_id: str
    budget_usd: float


@pytest.mark.parametrize("spec", LIVE)
def test_live_tool_round_trip(spec):
    calls: list[str] = []
    reg = ToolRegistry()

    @reg.tool("get_budget", "Returns the remaining budget in USD for a marketing case id.", BudgetArgs)
    def get_budget(case_id: str):
        calls.append(case_id)
        return {"case_id": case_id, "budget_usd": 187.5}

    ledger = UsageLedger()
    client = get_client(spec, max_tokens=1024, ledger=ledger)
    result = run_agent_loop(
        client,
        [Message.system("You must call get_budget before answering. Never guess numbers."),
         Message.user("What is the remaining budget for case_77?")],
        reg, Answer, max_turns=4)

    assert calls == ["case_77"], "the model should call the tool exactly once with the right id"
    assert result.parsed == Answer(case_id="case_77", budget_usd=187.5)
    assert result.trace[0].ok and result.turns == 2
    assert result.usage.output_tokens > 0
    print(f"\n[{spec}] {result.usage}\n{ledger.to_markdown(n_requests=1)}")


@pytest.mark.parametrize("spec", LIVE)
def test_live_image_input(spec):
    jpg = next((Path(__file__).resolve().parents[2] / "dataset" / "media").rglob("*.jpg"), None)
    if jpg is None:
        pytest.skip("dataset media not present")

    class Seen(BaseModel):
        description: str

    r = get_client(spec, max_tokens=512).chat(
        [Message.user("Describe this ad image in one sentence.", ImagePart.from_path(jpg))], response_schema=Seen)
    assert r.parsed and len(r.parsed.description) > 10
