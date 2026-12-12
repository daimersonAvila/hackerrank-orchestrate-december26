"""Fallback policy: primary profile fails after its retries -> secondary profile, recorded in traces."""
from __future__ import annotations

import json
import textwrap

import pytest
from pydantic import BaseModel, ValidationError

from agent import ToolRegistry, run_agent_loop
from llm import (BadRequestError, FallbackClient, FallbackExhaustedError, Message, RateLimitError, TransientError,
                 get_client)
from llm import registry
from llm.mock_client import MockClient
from traces import Tracer, load_case, read_events

CONFIG = """
defaults: {cache: false}
profiles:
  agent_main:
    provider: mock
    model: primary-mock
    max_retries: 2                       # N = 2 retries -> 3 attempts before falling back
    fallback: {profiles: [agent_backup], cooldown_s: 30}
  agent_backup: {provider: mock, model: backup-mock}
  strict_main:
    provider: mock
    model: strict-mock
    max_retries: 0
    fallback: {profiles: [agent_backup], triggers: [transient]}
  chain_a: {provider: mock, model: a-mock, max_retries: 0, fallback: {profiles: [chain_b, agent_backup]}}
  chain_b: {provider: mock, model: b-mock, max_retries: 0}
"""


class Answer(BaseModel):
    case_id: str
    budget_usd: float


GOOD = {"case_id": "case_01", "budget_usd": 180}


@pytest.fixture(autouse=True)
def cfg(tmp_path, monkeypatch):
    path = tmp_path / "models.yaml"
    path.write_text(textwrap.dedent(CONFIG), encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(path))


def bare(name):
    return get_client(name, no_fallback=True)


def kinds(path):
    return [e.kind for e in read_events(path)]


# ----------------------------------------------------------------------------- the main scenario
def test_rate_limited_primary_falls_back_after_n_retries_and_trace_records_it(tmp_path):
    fb = get_client("agent_main")
    assert isinstance(fb, FallbackClient) and fb.chain == ["agent_main", "agent_backup"]
    bare("agent_main").queue(*[RateLimitError("429 quota", retry_after=0.01, status=429)] * 3)
    bare("agent_backup").queue(MockClient.text("served by backup"))

    path = tmp_path / "t.jsonl"
    with Tracer(path, run_id="r", case_id="case_01"):
        resp = fb.chat([Message.user("hi")])

    assert resp.text == "served by backup"
    assert len(bare("agent_main").calls) == 3            # 1 try + N=2 retries, then fallback
    assert len(bare("agent_backup").calls) == 1
    events = read_events(path)
    assert [e.kind for e in events] == ["run_start", "llm_call", "fallback", "llm_call", "run_end"]
    failed, switch, served, end = events[1:]
    assert (failed.profile, failed.model, failed.error.type) == ("agent_main", "primary-mock", "RateLimitError")
    assert (switch.from_profile, switch.to_profile, switch.trigger) == ("agent_main", "agent_backup", "rate_limit")
    assert switch.error.type == "RateLimitError" and switch.error.status == 429 and switch.error.retryable
    assert (served.profile, served.model, served.error) == ("agent_backup", "backup-mock", None)
    assert end.status == "ok" and end.fallbacks == 1 and end.final_text == "served by backup"
    assert set(end.usage_by_profile) == {"agent_main", "agent_backup"}


def test_cooldown_skips_the_failed_primary_then_retries_it(tmp_path):
    fb = get_client("agent_main")
    now = [1000.0]
    fb._clock = lambda: now[0]
    bare("agent_main").queue(*[TransientError("503", status=503)] * 3, MockClient.text("primary is back"))
    bare("agent_backup").queue(MockClient.text("b1"), MockClient.text("b2"))
    path = tmp_path / "t.jsonl"
    with Tracer(path, run_id="r", case_id="c"):
        assert fb.chat([Message.user("1")]).text == "b1"
        now[0] += 10                                        # still cooling down (30 s)
        assert fb.chat([Message.user("2")]).text == "b2"
        now[0] += 25                                        # cooldown over: primary tried again
        assert fb.chat([Message.user("3")]).text == "primary is back"
    assert len(bare("agent_main").calls) == 4               # 3 failed attempts + 1 after cooldown
    falls = [e for e in read_events(path) if e.kind == "fallback"]
    assert [(f.trigger, f.error is None) for f in falls] == [("transient", False), ("cooldown", True)]
    assert falls[1].cooldown_remaining_s == pytest.approx(20.0)


def test_invalid_output_falls_back():
    fb = get_client("agent_main")
    bare("agent_main").queue(MockClient.text("not json"), MockClient.text("still not json"))  # + repair attempt
    bare("agent_backup").queue(MockClient.json(GOOD))
    r = fb.chat([Message.user("x")], response_schema=Answer)
    assert r.parsed == Answer(**GOOD) and fb.switches == 1


# ----------------------------------------------------------------------------- what must NOT fall back
def test_triggers_not_in_policy_surface_unchanged():
    fb = get_client("strict_main")                          # triggers: [transient] only
    bare("strict_main").queue(BadRequestError("400 bad field", status=400))
    with pytest.raises(BadRequestError):
        fb.chat([Message.user("x")])
    assert bare("agent_backup").calls == []


def test_programming_errors_never_trigger_fallback():
    fb = get_client("agent_main")

    def boom(*_):
        raise KeyError("bug")
    bare("agent_main").respond_with(boom)
    with pytest.raises(KeyError):
        fb.chat([Message.user("x")])
    assert bare("agent_backup").calls == []


def test_whole_chain_failing_raises_with_every_error_and_traces_each_switch(tmp_path):
    fb = get_client("chain_a")
    bare("chain_a").queue(TransientError("a down", status=500))
    bare("chain_b").queue(RateLimitError("b quota", status=429))
    bare("agent_backup").queue(*[TransientError("backup down", status=502)] * 6)  # default max_retries=5
    path = tmp_path / "t.jsonl"
    with pytest.raises(FallbackExhaustedError) as ei:
        with Tracer(path, run_id="r", case_id="c"):
            fb.chat([Message.user("x")])
    assert [n for n, _ in ei.value.errors] == ["chain_a", "chain_b", "agent_backup"]
    falls = [e for e in read_events(path) if e.kind == "fallback"]
    assert [(f.from_profile, f.to_profile) for f in falls] == [
        ("chain_a", "chain_b"), ("chain_b", "agent_backup"), ("agent_backup", None)]
    end = read_events(path)[-1]
    assert end.status == "error" and end.fallbacks == 2 and end.error.type == "FallbackExhaustedError"


# ----------------------------------------------------------------------------- inside the agent loop
def test_agent_loop_switches_profile_mid_conversation(tmp_path):
    class A(BaseModel):
        case_id: str

    reg = ToolRegistry()
    reg.tool("get_budget", "budget", A)(lambda case_id: {"case_id": case_id, "budget_usd": 180})
    bare("agent_main").queue(MockClient.tool_call("get_budget", {"case_id": "case_01"}, call_id="t1"),
                             *[RateLimitError("429", status=429)] * 3)
    bare("agent_backup").queue(MockClient.json(GOOD))
    path = tmp_path / "case_01.jsonl"
    with Tracer(path, run_id="r", case_id="case_01"):
        result = run_agent_loop("agent_main", [Message.user("Budget for case_01?")], reg, Answer)

    assert result.parsed == Answer(**GOOD)
    backup_sent = bare("agent_backup").sent()
    assert [m.role for m in backup_sent] == ["user", "assistant", "tool"]   # backup got the full history
    ct = load_case(path)
    assert [(e.kind, e.step) for e in read_events(path)][1:-1] == [
        ("llm_call", 1), ("tool_call", 1), ("llm_call", 2), ("fallback", 2), ("llm_call", 2)]
    assert ct.fallbacks[0].to_profile == "agent_backup" and ct.end.final_parsed == GOOD
    assert [e.profile for e in ct.agent_calls()] == ["agent_main", "agent_main", "agent_backup"]


# ----------------------------------------------------------------------------- configuration
@pytest.mark.parametrize("body, msg", [
    ("profiles:\n  a: {provider: mock, model: m}\n  b: {provider: mock, model: n, fallback: {profiles: [a], on: [x]}}\n",
     "fallback"),  # the YAML `on` trap is rejected, not silently ignored
    ("profiles:\n  a: {provider: mock, model: m, fallback: {profiles: [nope]}}\n", "not a defined profile"),
    ("profiles:\n  a: {provider: mock, model: m, fallback: {profiles: [a]}}\n", "cannot fall back to itself"),
    ("profiles:\n  a: {provider: mock, model: m, fallback: {profiles: []}}\n", "at least 1"),
    ("profiles:\n  a: {provider: mock, model: m}\n  b: {provider: mock, model: n, fallback: {profiles: [a], triggers: [typo]}}\n",
     "typo"),
])
def test_bad_fallback_config_is_rejected(tmp_path, monkeypatch, body, msg):
    p = tmp_path / "bad.yaml"
    p.write_text(body, encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(p))
    registry.reset()
    with pytest.raises((ValueError, ValidationError), match=msg):
        registry.get_config()


def test_no_fallback_and_shared_instances():
    fb = get_client("agent_main")
    assert get_client("agent_main") is fb                        # shared
    assert fb.member("agent_main") is bare("agent_main")         # members are the shared bare clients
    assert fb.member("agent_backup") is get_client("agent_backup")
    assert not isinstance(bare("agent_main"), FallbackClient)


def test_shipped_free_config_falls_back_across_quotas():
    from pathlib import Path
    cfg = registry.load_config(Path(__file__).resolve().parents[1] / "config" / "models.free.yaml")
    pol = cfg.profiles["agent_main"].fallback
    assert pol.profiles == ["agent_alt"] and cfg.profiles["agent_alt"].model != cfg.profiles["agent_main"].model
    assert json.dumps(pol.triggers) == '["rate_limit", "transient", "invalid_output"]'


def test_version_1_0_traces_still_load(tmp_path):
    from traces import SCHEMA_VERSION, load_case
    path = tmp_path / "old.jsonl"
    with Tracer(path, run_id="r", case_id="c"):
        bare("agent_backup").queue(MockClient.text("ok"))
        get_client("agent_backup").chat([Message.user("x")])
    old = []
    for line in path.read_text().splitlines():
        ev = json.loads(line)
        ev["schema_version"] = "1.0"
        ev.pop("fallbacks", None)  # field added in 1.1
        old.append(json.dumps(ev))
    path.write_text("\n".join(old) + "\n")
    ct = load_case(path)
    assert SCHEMA_VERSION == "1.1" and ct.end.schema_version == "1.0" and ct.end.fallbacks == 0
