"""Optional live tests: one tool round trip + one image per profile in config/models.yaml.

A profile runs only if its provider's API key is in the environment (or code/.env):

    python -m pytest -m integration -v -s

Models come from the profiles, never from this file. Cost: a few hundred tokens per profile.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from pydantic import BaseModel

from agent import ToolRegistry, run_agent_loop
from llm import ImagePart, Message, UsageLedger, get_client
from llm.registry import DEFAULT_ENV_FILE, key_env, load_config, load_env_file

pytestmark = pytest.mark.integration


def _profiles():
    load_env_file(DEFAULT_ENV_FILE)
    params = []
    for name, p in load_config().profiles.items():
        if p.provider == "mock":
            continue
        env = key_env(p)
        missing = not os.environ.get(env)
        params.append(pytest.param(name, id=f"{name}[{p.provider}]",
                                   marks=pytest.mark.skipif(missing, reason=f"{env} not set")))
    return params


class BudgetArgs(BaseModel):
    case_id: str


class Answer(BaseModel):
    case_id: str
    budget_usd: float


@pytest.mark.parametrize("profile_name", _profiles())
def test_live_tool_round_trip(profile_name):
    calls: list[str] = []
    reg = ToolRegistry()

    @reg.tool("get_budget", "Returns the remaining budget in USD for a marketing case id.", BudgetArgs)
    def get_budget(case_id: str):
        calls.append(case_id)
        return {"case_id": case_id, "budget_usd": 187.5}

    ledger = UsageLedger()
    client = get_client(profile_name, ledger=ledger, cache_responses=False)
    result = run_agent_loop(
        client,
        [Message.system("You must call get_budget before answering. Never guess numbers."),
         Message.user("What is the remaining budget for case_77?")],
        reg, Answer, max_turns=4)

    assert calls == ["case_77"], "the model should call the tool exactly once with the right id"
    assert result.parsed == Answer(case_id="case_77", budget_usd=187.5)
    assert result.trace[0].ok and result.turns == 2
    assert result.usage.output_tokens > 0
    print(f"\n[{profile_name}] {result.usage}\n{ledger.to_markdown(n_requests=1)}")


@pytest.mark.parametrize("profile_name", _profiles())
def test_live_image_input(profile_name):
    jpg = next((Path(__file__).resolve().parents[2] / "dataset" / "media").rglob("*.jpg"), None)
    if jpg is None:
        pytest.skip("dataset media not present")

    class Seen(BaseModel):
        description: str

    r = get_client(profile_name, cache_responses=False).chat(
        [Message.user("Describe this ad image in one sentence.", ImagePart.from_path(jpg))], response_schema=Seen)
    assert r.parsed and len(r.parsed.description) > 10


def _keys(value, key=None):
    """Recursive key structure (types ignored: a live model may legitimately return null/empty values)."""
    if isinstance(value, dict) and key not in {"usage_by_profile", "metadata", "arguments", "parsed", "final_parsed"}:
        return {k: _keys(v, k) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return sorted({json.dumps(_keys(v), sort_keys=True) for v in value if isinstance(v, dict)})
    return None


@pytest.mark.parametrize("profile_name", _profiles())
def test_live_trace_has_the_same_schema_as_mock(profile_name, tmp_path):
    from llm.mock_client import MockClient
    from traces import Tracer, read_events

    def scenario(client, path):
        reg = ToolRegistry()
        reg.tool("get_budget", "Returns the remaining budget in USD for a marketing case id.", BudgetArgs)(
            lambda case_id: {"case_id": case_id, "budget_usd": 187.5})
        with Tracer(path, run_id="live", case_id="case_77"):
            run_agent_loop(client, [Message.system("You must call get_budget before answering."),
                                    Message.user("What is the remaining budget for case_77?")], reg, Answer, max_turns=4)
        return read_events(path)  # every line validated against the schema

    def variant(e) -> tuple:
        """Compare like with like: a tool-call turn with a tool-call turn, a final answer with a final answer."""
        resp = getattr(e, "response", None)
        return (e.kind, bool(resp and resp.tool_calls))

    mock = MockClient([MockClient.tool_call("get_budget", {"case_id": "case_77"}),
                       MockClient.json({"case_id": "case_77", "budget_usd": 187.5})])
    ref = {variant(e): _keys(json.loads(e.model_dump_json())) for e in scenario(mock, tmp_path / "mock.jsonl")}
    live = scenario(get_client(profile_name, cache_responses=False), tmp_path / "live.jsonl")
    assert {variant(e) for e in live} >= {("llm_call", True), ("llm_call", False), ("tool_call", False)}
    for e in live:
        assert _keys(json.loads(e.model_dump_json())) == ref[variant(e)], \
            f"{profile_name}: {variant(e)} keys differ from mock"
