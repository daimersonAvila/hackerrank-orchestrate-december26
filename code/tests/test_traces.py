"""Trace format: every client (mock and real SDK adapters) must produce the same schema."""
from __future__ import annotations

import json
import textwrap
from pathlib import Path

import pytest
from pydantic import BaseModel

from agent import ToolOutput, ToolRegistry, run_agent_loop
from llm import ImagePart, Message, get_client
from llm.cache import CachedClient
from llm.mock_client import MockClient
from test_llm_contract import HARNESSES, PNG, USAGE, Fail, Reply, _available
from traces import Tracer, json_schema, load_case, read_events, reconstruct_messages

CODE = Path(__file__).resolve().parents[1]


class BudgetArgs(BaseModel):
    case_id: str


class Answer(BaseModel):
    case_id: str
    budget_usd: float


ANSWER = {"case_id": "case_01", "budget_usd": 180}


MAP_FIELDS = {"usage_by_profile", "metadata", "arguments", "parsed", "final_parsed"}  # keys are data, not schema


def shape(value, key=None):
    """Structure of a JSON value: keys and value types, recursively (values themselves ignored)."""
    if isinstance(value, dict) and key in MAP_FIELDS:
        return ["map", sorted({json.dumps(shape(v), sort_keys=True) for v in value.values()})]
    if isinstance(value, dict):
        return {k: shape(v, k) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return ["list", sorted({json.dumps(shape(v), sort_keys=True) for v in value})]
    return type(value).__name__


def run_scenario(harness, tmp_path, script=None, expect_error=False):
    """Agent turn -> tool (makes a nested LLM call, returns an image) -> structured answer."""
    script = script or [Reply(text="Checking.", calls=[("call_A", "get_budget", {"case_id": "case_01"})]),
                        Reply(text="Nested look: budget is 180."),
                        Reply(text=json.dumps(ANSWER))]
    client, _ = harness.make(script)

    def get_budget(case_id: str):
        nested = client.chat([Message.system("You inspect."), Message.user(f"Look at {case_id}")])
        img = ImagePart(media_type="image/png", data_b64=PNG, source_ref="ad_13#t=00:03")
        return ToolOutput({"case_id": case_id, "budget_usd": 180, "note": nested.text}, images=[img])

    reg = ToolRegistry()
    reg.tool("get_budget", "Remaining budget", BudgetArgs)(get_budget)
    path = tmp_path / harness.name / "case_01.jsonl"
    tracer = Tracer(path, run_id="run-test", case_id="case_01", metadata={"question": "budget?", "as_of": "2026-06-05"})
    try:
        with tracer:
            run_agent_loop(client, [Message.system("Use tools."), Message.user("Budget for case_01?")], reg, Answer)
    except Exception:
        if not expect_error:
            raise
    return path


@pytest.fixture(params=[_available(h) for h in HARNESSES])
def h(request):
    return request.param


# ----------------------------------------------------------------------------- per client
def test_trace_lines_validate_and_tell_the_whole_story(h, tmp_path):
    path = run_scenario(h, tmp_path)
    events = read_events(path)  # raises on any line that does not match the schema
    assert [(e.kind, e.step, e.parent_call_id) for e in events] == [
        ("run_start", None, None),
        ("llm_call", 1, None),          # agent asks for the tool
        ("llm_call", 1, "call_A"),      # nested call made inside the tool
        ("tool_call", 1, None),
        ("llm_call", 2, None),          # final structured answer
        ("run_end", None, None)]
    assert [e.seq for e in events] == list(range(1, 7))
    ct = load_case(path)
    first, nested, second = ct.llm_calls
    assert (second.messages_prefix, second.message_count) == (2, 4)       # only the delta is stored
    assert [m.role for m in reconstruct_messages(ct.llm_calls, second)] == ["system", "user", "assistant", "tool"]
    assert nested.thread_id != first.thread_id and second.thread_id == first.thread_id
    tool = ct.tool_calls[0]
    assert tool.ok and tool.name == "get_budget" and tool.images == ["ad_13#t=00:03"]
    assert json.loads(tool.result)["budget_usd"] == 180
    img = second.messages[-1].content[-1] if second.messages[-1].content[-1].type == "image" else None
    tool_msg = reconstruct_messages(ct.llm_calls, second)[-1]
    assert any(p.type == "image" and p.sha256 and p.text is None for p in tool_msg.content) or img
    assert PNG not in path.read_text()                                   # no base64 in traces
    assert second.response.parsed == ANSWER and second.response_schema == "Answer"
    end = ct.end
    assert end.status == "ok" and end.llm_calls == 3 and end.tool_calls == 1 and end.errors == 0
    assert end.final_parsed == ANSWER
    assert end.usage.model_dump() == {k: 3 * v for k, v in USAGE.model_dump().items()}   # normalised everywhere
    assert ct.start.metadata == {"question": "budget?", "as_of": "2026-06-05"}


def test_failed_call_is_traced_with_its_error(h, tmp_path):
    path = run_scenario(h, tmp_path, script=[Fail("bad_request")], expect_error=True)
    events = read_events(path)
    assert [e.kind for e in events] == ["run_start", "llm_call", "run_end"]
    call, end = events[1], events[2]
    assert call.response is None and call.error.type == "BadRequestError" and not call.error.retryable
    assert end.status == "error" and end.errors == 2 and end.error.type == "BadRequestError"


# ----------------------------------------------------------------------------- same schema for every client
def _shapes(path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        ev = json.loads(line)
        for volatile in ("provider", "model"):  # values differ, presence is still checked below
            assert volatile in ev or ev["kind"] != "llm_call"
        out.append(shape(ev))
    return out


@pytest.mark.parametrize("scenario", ["ok", "error"])
def test_mock_and_real_clients_produce_identical_trace_schema(tmp_path, scenario):
    available = [p.values[0] for p in (_available(x) for x in HARNESSES) if not p.marks]
    assert available[0].name == "mock" and len(available) > 1, "need the mock and at least one real adapter"
    kwargs = {} if scenario == "ok" else {"script": [Fail("server"), Fail("bad_request")], "expect_error": True}
    shapes = {h.name: _shapes(run_scenario(h, tmp_path, **kwargs)) for h in available}
    reference = shapes["mock"]
    for name, s in shapes.items():
        assert len(s) == len(reference), f"{name}: {len(s)} events vs {len(reference)} for mock"
        for i, (a, b) in enumerate(zip(s, reference)):
            assert a == b, f"{name} event #{i + 1} differs in structure from mock:\n{a}\nvs\n{b}"


# ----------------------------------------------------------------------------- profile, cache, schema file
def test_profile_and_cache_hits_are_recorded(tmp_path, monkeypatch):
    cfg = tmp_path / "models.yaml"
    cfg.write_text(textwrap.dedent("""
        defaults: {cache: false}
        profiles:
          agent_main: {provider: mock, model: agent-mock}
    """), encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(cfg))
    inner = get_client("agent_main").queue(MockClient.text("hello"))
    cached = CachedClient(inner, tmp_path / "cache")
    path = tmp_path / "t.jsonl"
    with Tracer(path, run_id="r", case_id="c"):
        cached.chat([Message.user("hi")])
        cached.chat([Message.user("hi")])  # served from the cache
    calls = [e for e in read_events(path) if e.kind == "llm_call"]
    assert [(c.profile, c.provider, c.model, c.cached) for c in calls] == [
        ("agent_main", "mock", "agent-mock", False), ("agent_main", "mock", "agent-mock", True)]
    assert calls[1].latency_ms == 0
    end = read_events(path)[-1]
    assert end.usage_by_profile["agent_main"].input_tokens == 2 * calls[0].usage.input_tokens


def test_no_tracer_means_no_overhead_and_no_files(tmp_path):
    mock = MockClient([MockClient.text("ok")])
    run_agent_loop(mock, [Message.user("x")], ToolRegistry())
    assert not any(tmp_path.iterdir())


def test_schema_json_is_up_to_date():
    on_disk = json.loads((CODE / "traces" / "schema.json").read_text(encoding="utf-8"))
    assert on_disk == json.loads(json.dumps(json_schema())), \
        "regenerate: python -c \"import json; from traces import json_schema; " \
        "open('traces/schema.json','w').write(json.dumps(json_schema(), indent=2, sort_keys=True) + '\\n')\""
