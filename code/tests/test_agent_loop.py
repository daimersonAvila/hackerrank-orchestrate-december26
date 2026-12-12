"""The agent tool loop driven end-to-end by MockClient. No API, no network (see conftest.py)."""
from __future__ import annotations

import socket

import pytest
from pydantic import BaseModel

from agent import AgentLoopError, Tool, ToolOutput, ToolRegistry, run_agent_loop
from llm import ImagePart, Message, StructuredOutputError, ToolCall, UsageLedger
from llm.mock_client import MockClient, MockScriptExhausted


# --------------------------------------------------------------------------- fixtures
class BriefArgs(BaseModel):
    campaign_id: str


class DeliveriesArgs(BaseModel):
    case_id: str
    as_of: str


class CreativeArgs(BaseModel):
    ad_id: str


class Allocation(BaseModel):
    ad_variant_id: str
    scope_id: str
    allocation_usd: float


class Plan(BaseModel):
    allocations: list[Allocation]
    unallocated_budget_usd: float


PLAN = {"allocations": [{"ad_variant_id": "ad_12", "scope_id": "scope_110", "allocation_usd": 55},
                        {"ad_variant_id": "ad_13", "scope_id": "scope_29", "allocation_usd": 110}],
        "unallocated_budget_usd": 15}


@pytest.fixture
def calls() -> list[tuple[str, dict]]:
    return []


@pytest.fixture
def tools(calls) -> ToolRegistry:
    reg = ToolRegistry()

    @reg.tool("get_brief", "Campaign brief", BriefArgs)
    def get_brief(campaign_id: str):
        calls.append(("get_brief", {"campaign_id": campaign_id}))
        return {"campaign_id": campaign_id, "budget_usd": 580, "primary": "cost_per_outcome"}

    @reg.tool("query_deliveries", "Deliveries visible at as_of", DeliveriesArgs)
    def query_deliveries(case_id: str, as_of: str):
        calls.append(("query_deliveries", {"case_id": case_id, "as_of": as_of}))
        if case_id == "case_missing":
            raise KeyError(case_id)
        return [{"delivery_id": "delivery_01", "ad_id": "ad_13", "spend_usd": 72.0},
                {"delivery_id": "delivery_02", "ad_id": "ad_12", "spend_usd": 72.0}]

    @reg.tool("view_creative", "Look at an ad's image or video frame", CreativeArgs)
    def view_creative(ad_id: str):
        calls.append(("view_creative", {"ad_id": ad_id}))
        img = ImagePart(media_type="image/png", data_b64="iVBORw0KGgo=", source_ref=f"{ad_id}#t=00:03")
        return ToolOutput({"ad_id": ad_id, "frame": "00:03"}, images=[img])

    return reg


def conversation() -> list[Message]:
    return [Message.system("You allocate ad budgets."), Message.user("Plan case_01 as of 2026-06-05.")]


# --------------------------------------------------------------------------- happy paths
def test_tool_call_then_structured_answer(tools, calls):
    mock = MockClient([
        MockClient.tool_call("get_brief", {"campaign_id": "campaign_03"}, call_id="c1"),
        MockClient.json(PLAN),
    ], ledger=UsageLedger())
    result = run_agent_loop(mock, conversation(), tools, Plan)

    assert result.turns == 2 and result.final.stop_reason == "end"
    assert isinstance(result.parsed, Plan) and result.parsed.unallocated_budget_usd == 15
    assert calls == [("get_brief", {"campaign_id": "campaign_03"})]
    # second call carries the assistant tool call and its matching result
    sent = mock.sent(1)
    assert [m.role for m in sent] == ["system", "user", "assistant", "tool"]
    assert sent[2].tool_calls[0].id == "c1" and sent[3].tool_call_id == "c1" and not sent[3].is_error
    assert '"budget_usd": 580' in sent[3].text
    # tools were advertised on every call, schema requested on every call
    assert all([s.name for s in c["tools"]] == ["get_brief", "query_deliveries", "view_creative"] for c in mock.calls)
    assert all(c["response_schema"] is Plan for c in mock.calls)
    mock.assert_exhausted()


def test_parallel_tool_calls_run_in_order_and_are_traced(tools, calls):
    mock = MockClient([
        MockClient.turn("Gathering evidence.", tool_calls=[
            ("get_brief", {"campaign_id": "campaign_03"}, "a"),
            ("query_deliveries", {"case_id": "case_01", "as_of": "2026-06-05"}, "b"),
        ]),
        MockClient.tool_call("view_creative", {"ad_id": "ad_13"}, call_id="c"),
        MockClient.json(PLAN),
    ], ledger=(ledger := UsageLedger()))
    result = run_agent_loop(mock, conversation(), tools, Plan)

    assert [c[0] for c in calls] == ["get_brief", "query_deliveries", "view_creative"]
    assert result.tools_used == ["get_brief", "query_deliveries", "view_creative"]
    assert [(s.turn, s.call_id, s.ok) for s in result.trace] == [(1, "a", True), (1, "b", True), (2, "c", True)]
    second = mock.sent(1)
    assert [m.tool_call_id for m in second if m.role == "tool"] == ["a", "b"]
    assert second[2].text == "Gathering evidence."
    # image returned by a tool travels back to the model
    third = mock.sent(2)
    img = [p for p in third[-1].content if isinstance(p, ImagePart)]
    assert img and img[0].source_ref == "ad_13#t=00:03"
    (row,) = ledger.snapshot().values()
    assert result.usage.total_tokens > 0 and result.usage == row["usage"] and row["calls"] == 3


def test_plain_text_answer_without_schema(tools):
    mock = MockClient([MockClient.text("Fund ad_12 in Boston.")])
    result = run_agent_loop(mock, conversation(), tools)
    assert result.final.text == "Fund ad_12 in Boston." and result.parsed is None and result.trace == []


def test_responder_function_reacts_to_tool_results(tools):
    """A callable step can decide based on what the agent actually sent."""
    def responder(messages, _tools, _opts):
        last = messages[-1]
        if last.role != "tool":
            return MockClient.tool_call("query_deliveries", {"case_id": "case_01", "as_of": "2026-06-05"})
        spent = sum(row["spend_usd"] for row in __import__("json").loads(last.text))
        return MockClient.json({"allocations": [], "unallocated_budget_usd": 180 - spent})

    result = run_agent_loop(MockClient(responder), conversation(), tools, Plan)
    assert result.parsed.unallocated_budget_usd == 36


# --------------------------------------------------------------------------- recovery paths
@pytest.mark.parametrize("bad_call, expected", [
    (("delete_everything", {}), "Unknown tool 'delete_everything'"),
    (("query_deliveries", {"case_id": "case_01"}), "Invalid arguments for query_deliveries"),
    (("query_deliveries", {"case_id": "case_missing", "as_of": "2026-06-05"}), "KeyError: 'case_missing'"),
    (("get_brief", {"_raw": "{campaign_id: oops"}), "Arguments were not valid JSON"),
])
def test_tool_problems_are_returned_to_the_model(tools, bad_call, expected):
    mock = MockClient([MockClient.turn(tool_calls=[(*bad_call, "x1")]), MockClient.json(PLAN)])
    result = run_agent_loop(mock, conversation(), tools, Plan)

    err = mock.sent(1)[-1]
    assert err.role == "tool" and err.is_error and err.tool_call_id == "x1"
    assert err.text.startswith("ERROR: ") and expected in err.text
    assert result.trace[0].ok is False and expected in result.trace[0].error
    assert isinstance(result.parsed, Plan)  # the loop kept going after the error


def test_invalid_json_answer_is_repaired_once(tools):
    mock = MockClient([MockClient.text('{"allocations": "nope"}'), MockClient.json(PLAN)])
    result = run_agent_loop(mock, conversation(), tools, Plan)
    assert isinstance(result.parsed, Plan) and len(mock.calls) == 2
    assert "did not match the required JSON schema" in mock.sent(1)[-1].text


def test_invalid_json_twice_raises(tools):
    mock = MockClient([MockClient.text("not json"), MockClient.text("still not json")])
    with pytest.raises(StructuredOutputError):
        run_agent_loop(mock, conversation(), tools, Plan)


def test_transient_errors_are_retried_inside_the_loop(tools):
    from llm import RateLimitError, TransientError
    ledger = UsageLedger()
    mock = MockClient([TransientError("503"), RateLimitError("429", retry_after=0.01),
                       MockClient.tool_call("get_brief", {"campaign_id": "campaign_03"}), MockClient.json(PLAN)],
                      ledger=ledger)
    result = run_agent_loop(mock, conversation(), tools, Plan)
    assert isinstance(result.parsed, Plan)
    (row,) = ledger.snapshot().values()
    assert row["calls"] == 2 and row["retries"] == 2


# --------------------------------------------------------------------------- limits
def test_last_turn_forbids_tools(tools):
    mock = MockClient([MockClient.tool_call("get_brief", {"campaign_id": "campaign_03"}), MockClient.json(PLAN)])
    result = run_agent_loop(mock, conversation(), tools, Plan, max_turns=2)
    assert mock.calls[0]["opts"]["tool_choice"] == "auto"
    assert mock.calls[1]["opts"]["tool_choice"] == "none"
    assert isinstance(result.parsed, Plan)


def test_loop_gives_up_if_model_ignores_the_limit(tools, calls):
    looping = MockClient.tool_call("get_brief", {"campaign_id": "campaign_03"})
    mock = MockClient([looping, looping, looping])
    with pytest.raises(AgentLoopError) as ei:
        run_agent_loop(mock, conversation(), tools, Plan, max_turns=3)
    assert len(calls) == 2  # tools from the final (forbidden) turn are not executed
    assert ei.value.result.final is None and len(ei.value.result.trace) == 2


def test_long_tool_results_are_truncated(tools):
    reg = ToolRegistry([Tool("dump", "big output", BriefArgs, lambda campaign_id: "x" * 50)])
    mock = MockClient([MockClient.tool_call("dump", {"campaign_id": "c"}), MockClient.text("ok")])
    run_agent_loop(mock, conversation(), reg, max_result_chars=10)
    assert mock.sent(1)[-1].text.startswith("xxxxxxxxxx\n…[truncated 40 chars]")


def test_caller_history_is_not_mutated(tools):
    msgs = conversation()
    run_agent_loop(MockClient([MockClient.tool_call("get_brief", {"campaign_id": "c"}), MockClient.text("ok")]), msgs, tools)
    assert len(msgs) == 2


# --------------------------------------------------------------------------- mock behaviour & isolation
def test_mock_script_exhaustion_and_leftovers(tools):
    with pytest.raises(MockScriptExhausted):
        run_agent_loop(MockClient([MockClient.tool_call("get_brief", {"campaign_id": "c"})]), conversation(), tools)
    mock = MockClient([MockClient.text("done"), MockClient.text("never used")])
    run_agent_loop(mock, conversation(), tools)
    assert mock.remaining == 1
    with pytest.raises(AssertionError, match="never used"):
        mock.assert_exhausted()


def test_auto_ids_are_unique():
    turn = MockClient.turn(tool_calls=[("a", {}), ("b", {}), ToolCall(id="fixed", name="c", arguments={})])
    ids = [c.id for c in turn.tool_calls]
    assert len(set(ids)) == 3 and ids[2] == "fixed" and turn.stop_reason == "tool_use"


def test_network_is_blocked():
    with pytest.raises(RuntimeError, match="must not touch the network"):
        socket.create_connection(("api.openai.com", 443))


def test_programming_errors_are_not_disguised_as_llm_errors(tools):
    """A bug (here a KeyError raised while producing a response) must surface as itself, not be retried."""
    def broken(_m, _t, _o):
        raise KeyError("bug in responder")
    mock = MockClient(broken)
    with pytest.raises(KeyError):
        run_agent_loop(mock, conversation(), tools)
    assert len(mock.calls) == 1  # not retried
