"""Offline tests for code/llm. Real SDKs are exercised through an httpx MockTransport."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx
import pytest
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from llm import (BadRequestError, CachedClient, ContextLengthError, ImagePart, Message, RateLimitError,  # noqa: E402
                 StructuredOutputError, ToolCall, ToolSpec, TransientError, Usage, UsageLedger, client_from_spec)
from llm.anthropic_client import AnthropicClient  # noqa: E402
from llm.base import classify_sdk_error, strict_json_schema  # noqa: E402
from llm.mock_client import MockClient  # noqa: E402
from llm.openai_responses_client import OpenAIResponsesClient  # noqa: E402

REPO = Path(__file__).resolve().parents[2]


class Allocation(BaseModel):
    ad_variant_id: str
    scope_id: str
    allocation_usd: float
    note: str | None = None


class Plan(BaseModel):
    allocations: list[Allocation]
    unallocated_budget_usd: float


QUERY = ToolSpec.from_model("query_deliveries", "Deliveries for a case", type("Q", (BaseModel,), {"__annotations__": {"case_id": str}}))
PLAN = {"allocations": [{"ad_variant_id": "ad_12", "scope_id": "scope_110", "allocation_usd": 55, "note": None}],
        "unallocated_budget_usd": 125}


def history() -> list[Message]:
    call = ToolCall(id="toolu_1", name="query_deliveries", arguments={"case_id": "case_01"})
    return [Message.system("You plan ad budgets."),
            Message.user("Plan case_01"),
            Message.assistant("Looking it up.", [call]),
            Message.tool_result("toolu_1", {"rows": 2}),
            Message.user("Also consider this image.", ImagePart(media_type="image/png", data_b64="iVBORw0KGgo="))]


def transport(responses: list[tuple[int, dict]], seen: list[dict], headers: dict | None = None, lib=httpx):
    """lib: the httpx flavour the SDK uses (recent anthropic SDKs ship on httpx2)."""
    def handler(request):
        seen.append(json.loads(request.content))
        status, body = responses.pop(0)
        return lib.Response(status, json=body, headers=headers or {})
    return lib.Client(transport=lib.MockTransport(handler))


def _anthropic_httpx():
    try:
        import httpx2
        return httpx2
    except ImportError:
        return httpx


def anthropic_client(responses, seen, **kw):
    import anthropic
    sdk = anthropic.Anthropic(api_key="test", max_retries=0, http_client=transport(responses, seen, kw.pop("headers", None), _anthropic_httpx()))
    return AnthropicClient("claude-test", sdk_client=sdk, ledger=UsageLedger(), sleep=lambda s: None, **kw)


def openai_client(responses, seen, **kw):
    import openai
    sdk = openai.OpenAI(api_key="test", max_retries=0, http_client=transport(responses, seen, kw.pop("headers", None)))
    return OpenAIResponsesClient("gpt-test", sdk_client=sdk, ledger=UsageLedger(), sleep=lambda s: None, **kw)


def a_msg(content, stop="end_turn", usage=None):
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": "claude-test", "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": usage or {"input_tokens": 100, "output_tokens": 20, "cache_read_input_tokens": 50,
                               "cache_creation_input_tokens": 10}}


def o_resp(output, status="completed", usage=None, incomplete=None):
    return {"id": "resp_1", "object": "response", "created_at": 0, "model": "gpt-test", "status": status,
            "output": output, "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
            "incomplete_details": incomplete,
            "usage": usage or {"input_tokens": 120, "output_tokens": 30, "total_tokens": 150,
                               "input_tokens_details": {"cached_tokens": 40},
                               "output_tokens_details": {"reasoning_tokens": 0}}}


# ----------------------------------------------------------------------------- Anthropic
def test_anthropic_request_shape_and_tool_call_response():
    seen: list[dict] = []
    resp_body = a_msg([{"type": "text", "text": "Checking."},
                       {"type": "tool_use", "id": "toolu_2", "name": "query_deliveries", "input": {"case_id": "case_02"}}],
                      stop="tool_use")
    c = anthropic_client([(200, resp_body)], seen)
    r = c.chat(history(), tools=[QUERY])

    req = seen[0]
    assert req["system"] == "You plan ad budgets." and req["cache_control"] == {"type": "ephemeral"}
    assert [m["role"] for m in req["messages"]] == ["user", "assistant", "user"]  # tool result + user merged
    last = req["messages"][2]["content"]
    assert last[0]["type"] == "tool_result" and last[0]["tool_use_id"] == "toolu_1"
    assert last[2]["type"] == "image" and last[2]["source"]["media_type"] == "image/png"
    assert req["messages"][1]["content"][1] == {"type": "tool_use", "id": "toolu_1", "name": "query_deliveries",
                                                "input": {"case_id": "case_01"}}
    assert req["tools"][0]["input_schema"]["properties"]["case_id"]["type"] == "string"
    assert req["tool_choice"] == {"type": "auto"} and "temperature" not in req

    assert r.stop_reason == "tool_use" and r.text == "Checking."
    assert r.tool_calls == [ToolCall(id="toolu_2", name="query_deliveries", arguments={"case_id": "case_02"})]
    assert r.usage == Usage(input_tokens=100, output_tokens=20, cache_read_tokens=50, cache_write_tokens=10)
    # assistant turn replays verbatim (thinking blocks would survive)
    assert r.as_message().opaque["content"][1]["id"] == "toolu_2"


def test_anthropic_structured_output_with_repair():
    seen: list[dict] = []
    bad = a_msg([{"type": "text", "text": "{\"allocations\": \"oops\"}"}])
    good = a_msg([{"type": "text", "text": json.dumps(PLAN)}])
    c = anthropic_client([(200, bad), (200, good)], seen)
    r = c.chat([Message.user("Plan it")], response_schema=Plan, effort="low")

    fmt = seen[0]["output_config"]["format"]
    assert fmt["type"] == "json_schema" and seen[0]["output_config"]["effort"] == "low"
    assert fmt["schema"]["additionalProperties"] is False
    assert [m["role"] for m in seen[1]["messages"]] == ["user", "assistant", "user"]
    assert "did not match the required JSON schema" in seen[1]["messages"][-1]["content"][0]["text"]
    assert isinstance(r.parsed, Plan) and r.parsed.allocations[0].allocation_usd == 55
    assert r.stop_reason == "end" and r.usage.input_tokens == 200 and r.attempts == 2


def test_anthropic_schema_with_tools_returns_tool_calls_unparsed():
    seen: list[dict] = []
    tool = a_msg([{"type": "tool_use", "id": "t1", "name": "query_deliveries", "input": {"case_id": "c"}}], stop="tool_use")
    c = anthropic_client([(200, tool)], seen)
    r = c.chat([Message.user("x")], tools=[QUERY], response_schema=Plan, tool_choice="required")
    assert seen[0]["tool_choice"] == {"type": "any"} and "output_config" in seen[0]
    assert r.parsed is None and r.tool_calls[0].name == "query_deliveries"


def test_anthropic_rate_limit_retry_then_overloaded_then_ok():
    seen: list[dict] = []
    err = {"type": "error", "error": {"type": "rate_limit_error", "message": "slow down"}}
    over = {"type": "error", "error": {"type": "overloaded_error", "message": "Overloaded"}}
    c = anthropic_client([(429, err), (529, over), (200, a_msg([{"type": "text", "text": "ok"}]))], seen,
                         headers={"retry-after": "1"})
    r = c.chat([Message.user("hi")])
    assert r.text == "ok" and r.attempts == 3
    (row,) = c.ledger.snapshot().values()
    assert row["calls"] == 1 and row["retries"] == 2


def test_anthropic_context_error_not_retried():
    seen: list[dict] = []
    body = {"type": "error", "error": {"type": "invalid_request_error", "message": "prompt is too long: 300000 tokens"}}
    c = anthropic_client([(400, body)], seen)
    with pytest.raises(ContextLengthError):
        c.chat([Message.user("hi")])
    assert len(seen) == 1


# ----------------------------------------------------------------------------- OpenAI Responses API
def test_openai_request_shape_and_tool_call_response():
    seen: list[dict] = []
    body = o_resp([{"type": "reasoning", "id": "rs_1", "summary": []},  # no encrypted content -> not replayed
                   {"type": "function_call", "id": "fc_1", "call_id": "call_9", "name": "query_deliveries",
                    "arguments": "{\"case_id\": \"case_09\"}", "status": "completed"},
                   {"type": "function_call", "id": "fc_2", "call_id": "call_10", "name": "query_deliveries",
                    "arguments": "{broken", "status": "completed"}])
    c = openai_client([(200, body)], seen)
    r = c.chat(history(), tools=[QUERY], tool_choice={"name": "query_deliveries"})

    req = seen[0]
    assert req["instructions"] == "You plan ad budgets." and req["store"] is False
    kinds = [i.get("type", i.get("role")) for i in req["input"]]
    assert kinds == ["user", "assistant", "function_call", "function_call_output", "user"]
    assert req["input"][2] == {"type": "function_call", "call_id": "toolu_1", "name": "query_deliveries",
                               "arguments": "{\"case_id\": \"case_01\"}"}
    assert req["input"][3]["output"] == "{\"rows\": 2}"
    assert req["input"][4]["content"][1]["image_url"].startswith("data:image/png;base64,")
    assert req["tools"][0]["type"] == "function" and req["tool_choice"] == {"type": "function", "name": "query_deliveries"}
    assert req["max_output_tokens"] == 4096

    assert r.stop_reason == "tool_use"
    assert r.tool_calls[0].arguments == {"case_id": "case_09"} and r.tool_calls[1].arguments == {"_raw": "{broken"}
    assert r.usage == Usage(input_tokens=80, output_tokens=30, cache_read_tokens=40)
    replay = r.as_message().opaque["items"]
    assert [i["type"] for i in replay] == ["function_call", "function_call"] and "id" not in replay[0]


def test_openai_structured_output_strict_schema():
    seen: list[dict] = []
    msg = {"type": "message", "id": "msg_1", "role": "assistant", "status": "completed",
           "content": [{"type": "output_text", "text": json.dumps(PLAN), "annotations": []}]}
    c = openai_client([(200, o_resp([msg]))], seen)
    r = c.chat([Message.user("Plan")], response_schema=Plan)
    fmt = seen[0]["text"]["format"]
    assert fmt["type"] == "json_schema" and fmt["strict"] is True and fmt["name"] == "Plan"
    alloc = fmt["schema"]["properties"]["allocations"]["items"]
    assert alloc["additionalProperties"] is False and "note" in alloc["required"] and "$defs" not in fmt["schema"]
    assert r.parsed == Plan.model_validate(PLAN)


def test_openai_tool_result_with_image_and_truncation():
    seen: list[dict] = []
    msg = {"type": "message", "id": "m", "role": "assistant", "status": "incomplete",
           "content": [{"type": "output_text", "text": "{\"allocations\": [", "annotations": []}]}
    c = openai_client([(200, o_resp([msg], status="incomplete", incomplete={"reason": "max_output_tokens"}))], seen)
    call = ToolCall(id="c1", name="view_creative", arguments={"ad_id": "ad_13"})
    img = ImagePart(media_type="image/jpeg", data_b64="AAAA", source_ref="ad_13#t=00:03")
    msgs = [Message.user("x"), Message.assistant("", [call]), Message.tool_result("c1", "frame at 3s", images=[img])]
    with pytest.raises(StructuredOutputError, match="truncated"):
        c.chat(msgs, response_schema=Plan)
    out = seen[0]["input"][2]["output"]
    assert out[0] == {"type": "input_text", "text": "frame at 3s"} and out[1]["type"] == "input_image"


def test_openai_quota_is_not_retried():
    seen: list[dict] = []
    body = {"error": {"message": "You exceeded your current quota", "type": "insufficient_quota", "code": "insufficient_quota"}}
    c = openai_client([(429, body)], seen)
    with pytest.raises(Exception) as ei:
        c.chat([Message.user("x")])
    assert type(ei.value).__name__ == "QuotaExhaustedError" and len(seen) == 1  # billing quota: not retried


# ----------------------------------------------------------------------------- shared layer
def test_mock_retry_ledger_and_registry():
    ledger = UsageLedger()
    m = client_from_spec("mock", ledger=ledger)
    m._script = [TransientError("boom"), RateLimitError("slow", retry_after=0.1), MockClient.text("done")]
    r = m.chat([Message.user("hello")])
    assert r.text == "done" and r.attempts == 3 and r.usage.total_tokens > 0
    md = ledger.to_markdown(n_requests=1, pricing={"mock:mock-1": {"input": 1.0, "output": 2.0}})
    assert "| mock | mock-1 | 1 |" in md and "Estimated cost per request" in md
    with pytest.raises(ValueError):
        client_from_spec("cohere:x")


def test_message_validation():
    from llm import BadRequestError
    with pytest.raises(BadRequestError):
        MockClient([MockClient.text("x")]).chat([Message.user("a"), Message.system("late")])
    with pytest.raises(BadRequestError):
        MockClient([MockClient.text("x")]).chat([Message.user("a"), Message.tool_result("nope", "r")])


def test_cached_client(tmp_path):
    ledger = UsageLedger()
    inner = MockClient([MockClient.json(PLAN)], ledger=ledger)
    c = CachedClient(inner, tmp_path)
    r1 = c.chat([Message.user("plan")], response_schema=Plan)
    r2 = c.chat([Message.user("plan")], response_schema=Plan, timeout=5)  # timeout is not part of the key
    assert not r1.cached and r2.cached and r2.parsed == r1.parsed and isinstance(r2.parsed, Plan)
    assert len(inner.calls) == 1 and c.hits == 1
    (row,) = ledger.snapshot().values()
    assert row["calls"] == 1 and row["cache_hits"] == 1


def test_image_part_from_dataset_and_resize(tmp_path):
    jpg = next((REPO / "dataset" / "media").rglob("*.jpg"), None)
    if jpg:
        p = ImagePart.from_path(jpg)
        assert p.media_type == "image/jpeg" and p.source_ref == str(jpg)
    from PIL import Image
    big = tmp_path / "big.png"
    Image.new("RGBA", (4000, 1000), (255, 0, 0, 128)).save(big)
    p = ImagePart.from_path(big, max_side=1000)
    import base64, io
    w, h = Image.open(io.BytesIO(base64.b64decode(p.data_b64))).size
    assert max(w, h) == 1000 and p.media_type == "image/jpeg"


def test_strict_schema_and_error_classification():
    s = strict_json_schema(Plan.model_json_schema())
    assert s["additionalProperties"] is False and set(s["required"]) == {"allocations", "unallocated_budget_usd"}
    import anthropic
    lib = _anthropic_httpx()
    req = lib.Request("POST", "https://x")
    e = anthropic.APITimeoutError(request=req)
    assert isinstance(classify_sdk_error(e, "anthropic"), TransientError)
    resp = lib.Response(429, request=req, headers={"retry-after-ms": "1500"})
    rl = classify_sdk_error(anthropic.RateLimitError("rl", response=resp, body=None), "anthropic")
    assert isinstance(rl, RateLimitError) and rl.retry_after == 1.5


# ----------------------------------------------------------------------------- Anthropic: key, backoff, round trip
def test_anthropic_api_key_comes_from_env(monkeypatch):
    from llm import AuthError
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    with pytest.raises(AuthError, match="ANTHROPIC_API_KEY is not set"):
        AnthropicClient("claude-test")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-from-env")
    c = AnthropicClient("claude-test")
    assert c._sdk.api_key == "sk-from-env"
    src = (Path(__file__).resolve().parents[1] / "llm" / "anthropic_client.py").read_text()
    assert "sk-" not in src  # no key literal in code


def test_anthropic_exponential_backoff_on_429_and_5xx(monkeypatch):
    import llm.base as base
    monkeypatch.setattr(base.random, "uniform", lambda a, b: b)  # take the top of each jitter range
    sleeps: list[float] = []
    err = {"type": "error", "error": {"type": "api_error", "message": "boom"}}
    rl = {"type": "error", "error": {"type": "rate_limit_error", "message": "slow"}}
    seen: list[dict] = []
    c = anthropic_client([(500, err), (429, rl), (503, err), (502, err), (200, a_msg([{"type": "text", "text": "ok"}]))], seen)
    c._sleep = sleeps.append
    r = c.chat([Message.user("hi")])
    assert r.text == "ok" and r.attempts == 5 and len(seen) == 5
    assert sleeps == [1.25, 2.25, 4.25, 8.25]  # 2^(n-1) * jitter + 0.25: exponential


def test_anthropic_gives_up_after_max_retries():
    seen: list[dict] = []
    err = {"type": "error", "error": {"type": "api_error", "message": "boom"}}
    c = anthropic_client([(500, err)] * 3, seen, max_retries=2)
    with pytest.raises(TransientError):
        c.chat([Message.user("hi")])
    assert len(seen) == 3  # 1 try + 2 retries
    (row,) = c.ledger.snapshot().values()
    assert row["errors"] == 1


def test_anthropic_retry_after_header_is_honoured(monkeypatch):
    import llm.base as base
    monkeypatch.setattr(base.random, "uniform", lambda a, b: 0.0)
    sleeps: list[float] = []
    rl = {"type": "error", "error": {"type": "rate_limit_error", "message": "slow"}}
    c = anthropic_client([(429, rl), (200, a_msg([{"type": "text", "text": "ok"}]))], [], headers={"retry-after": "7"})
    c._sleep = sleeps.append
    c.chat([Message.user("hi")])
    assert sleeps == [7.0]


def test_anthropic_tool_round_trip_through_agent_loop():
    """Full round trip on the real SDK (HTTP mocked): tool_use -> local tool -> tool_result -> final answer."""
    from agent import ToolRegistry, run_agent_loop

    class BudgetArgs(BaseModel):
        case_id: str

    class Answer(BaseModel):
        case_id: str
        budget_usd: float

    reg = ToolRegistry()
    reg.tool("get_budget", "Remaining budget for a case", BudgetArgs)(lambda case_id: {"case_id": case_id, "budget_usd": 180})

    seen: list[dict] = []
    first = a_msg([{"type": "text", "text": "Let me check."},
                   {"type": "tool_use", "id": "toolu_A1", "name": "get_budget", "input": {"case_id": "case_01"}}],
                  stop="tool_use")
    final = a_msg([{"type": "text", "text": json.dumps({"case_id": "case_01", "budget_usd": 180})}])
    c = anthropic_client([(200, first), (200, final)], seen)
    result = run_agent_loop(c, [Message.system("Use tools."), Message.user("Budget for case_01?")], reg, Answer)

    assert result.parsed == Answer(case_id="case_01", budget_usd=180)
    assert result.trace[0].tool == "get_budget" and result.trace[0].ok
    second = seen[1]["messages"]
    assert [m["role"] for m in second] == ["user", "assistant", "user"]
    assert second[1]["content"][1] == {"type": "tool_use", "id": "toolu_A1", "name": "get_budget",
                                       "input": {"case_id": "case_01"}}  # replayed verbatim
    tr = second[2]["content"][0]
    assert tr["type"] == "tool_result" and tr["tool_use_id"] == "toolu_A1" and "is_error" not in tr
    assert json.loads(tr["content"][0]["text"]) == {"case_id": "case_01", "budget_usd": 180}
    assert seen[1]["output_config"]["format"]["type"] == "json_schema"
    assert result.usage.input_tokens == 200 and result.usage.cache_read_tokens == 100


# ----------------------------------------------------------------------------- OpenAI Chat Completions: config knobs
def chat_client(responses, seen, **kw):
    import openai
    from llm.openai_client import OpenAIClient
    base_url = kw.pop("base_url", "https://compat.example/v1")
    sdk = openai.OpenAI(api_key="test", max_retries=0, base_url=base_url, http_client=transport(responses, seen))
    return OpenAIClient("local-model", sdk_client=sdk, ledger=UsageLedger(), sleep=lambda s: None, **kw)


def chat_body(content):
    return {"id": "c", "object": "chat.completion", "created": 0, "model": "local-model",
            "choices": [{"index": 0, "finish_reason": "stop", "logprobs": None,
                         "message": {"role": "assistant", "content": content, "refusal": None}}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}


def test_chat_base_url_from_env_and_key_required(monkeypatch):
    from llm import AuthError
    from llm.openai_client import OpenAIClient
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    with pytest.raises(AuthError, match="OPENAI_API_KEY is not set"):
        OpenAIClient("m")
    monkeypatch.setenv("GROQ_API_KEY", "k")
    monkeypatch.setenv("OPENAI_BASE_URL", "http://localhost:8000/v1")
    c = OpenAIClient("m", api_key_env="GROQ_API_KEY")
    assert str(c._sdk.base_url).startswith("http://localhost:8000/v1") and c._sdk.api_key == "k"
    c2 = client_from_spec("openai:m", api_key="k", base_url="https://openrouter.example/api/v1")
    assert str(c2._sdk.base_url).startswith("https://openrouter.example/api/v1")


def test_chat_wire_format_details():
    seen: list[dict] = []
    c = chat_client([(200, chat_body("ok"))], seen, system_role="developer", max_tokens_param="max_tokens")
    c.chat(history(), tools=[QUERY], temperature=0.2, seed=7)
    req = seen[0]
    assert req["messages"][0] == {"role": "developer", "content": "You plan ad budgets."}
    assert req["messages"][1] == {"role": "user", "content": "Plan case_01"}  # text-only -> plain string
    asst = req["messages"][2]
    assert asst["tool_calls"][0]["function"]["arguments"] == '{"case_id": "case_01"}'  # JSON string
    assert req["messages"][3] == {"role": "tool", "tool_call_id": "toolu_1", "content": '{"rows": 2}'}
    assert req["messages"][4]["content"][1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert req["max_tokens"] == 4096 and "max_completion_tokens" not in req
    assert req["temperature"] == 0.2 and req["seed"] == 7


@pytest.mark.parametrize("mode", ["json_object", "prompt"])
def test_chat_structured_fallbacks_for_compatible_servers(mode):
    seen: list[dict] = []
    c = chat_client([(200, chat_body("```json\n" + json.dumps(PLAN) + "\n```"))], seen, structured_mode=mode)
    r = c.chat([Message.system("Plan."), Message.user("go")], response_schema=Plan)
    assert r.parsed == Plan.model_validate(PLAN)  # code fences tolerated
    sys_msg = seen[0]["messages"][0]["content"]
    assert sys_msg.startswith("Plan.") and '"unallocated_budget_usd"' in sys_msg
    assert seen[0].get("response_format") == ({"type": "json_object"} if mode == "json_object" else None)


# ----------------------------------------------------------------------------- compatible servers: errors + compat fallback
GEMINI_400 = [{"error": {"code": 400, "message": "Invalid JSON payload received. Unknown name \"default\"",
                         "status": "INVALID_ARGUMENT"}}]


class FrameArgs(BaseModel):
    ad_id: str
    title: str = "x"                       # a *property* named like a schema keyword
    timestamps_s: list[float] | None = None


FRAME_TOOL = ToolSpec.from_model("inspect", "look", FrameArgs)


def test_list_shaped_error_body_is_surfaced():
    seen: list[dict] = []
    c = chat_client([(400, GEMINI_400)], seen, compat_fallback=False)
    with pytest.raises(BadRequestError, match='Unknown name "default"'):
        c.chat([Message.user("x")], tools=[FRAME_TOOL])


def test_compat_fallback_retries_once_and_sticks():
    seen: list[dict] = []
    c = chat_client([(400, GEMINI_400), (200, chat_body(json.dumps(PLAN))), (200, chat_body(json.dumps(PLAN)))], seen)
    with pytest.warns(UserWarning, match='Unknown name "default".*compat mode'):
        r = c.chat([Message.system("Plan."), Message.user("go")], tools=[FRAME_TOOL], response_schema=Plan)
    assert r.parsed == Plan.model_validate(PLAN) and len(seen) == 2
    first, second = seen
    assert first["response_format"]["type"] == "json_schema"
    assert "response_format" not in second and '"unallocated_budget_usd"' in second["messages"][0]["content"]
    params = second["tools"][0]["function"]["parameters"]
    assert "title" in params["properties"] and "title" not in params        # property kept, keyword dropped
    assert params["properties"]["timestamps_s"] == {"type": "array", "items": {"type": "number"}}
    assert "default" not in json.dumps(params)
    c.chat([Message.user("again")], tools=[FRAME_TOOL], response_schema=Plan)
    assert len(seen) == 3 and "response_format" not in seen[2]          # stays in compat mode, no extra 400


def test_no_fallback_for_plain_requests():
    seen: list[dict] = []
    c = chat_client([(400, GEMINI_400), (200, chat_body("never"))], seen)
    with pytest.raises(BadRequestError):
        c.chat([Message.user("x")])
    assert len(seen) == 1


def test_compat_tool_schema_mode_from_config():
    seen: list[dict] = []
    c = chat_client([(200, chat_body("ok"))], seen, tool_schema_mode="compat")
    c.chat([Message.user("x")], tools=[FRAME_TOOL])
    assert "default" not in json.dumps(seen[0]["tools"]) and "anyOf" not in json.dumps(seen[0]["tools"])


# ----------------------------------------------------------------------------- Gemini thought signatures (provider extras on tool calls)
def chat_tool_body(calls, extra_msg=None):
    msg = {"role": "assistant", "content": None, "refusal": None, "tool_calls": calls, **(extra_msg or {})}
    return {"id": "c", "object": "chat.completion", "created": 0, "model": "gemini-x",
            "choices": [{"index": 0, "finish_reason": "tool_calls", "logprobs": None, "message": msg}],
            "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}}


SIGNED = [{"id": "t1", "type": "function", "function": {"name": "query_deliveries", "arguments": '{"case_id": "c"}'},
           "extra_content": {"google": {"thought_signature": "SIG_A=="}}},
          {"id": "t2", "type": "function", "function": {"name": "query_deliveries", "arguments": '{"case_id": "d"}'}}]


def test_thought_signature_round_trips_through_the_agent_loop():
    from agent import ToolRegistry, run_agent_loop

    class A(BaseModel):
        case_id: str

    reg = ToolRegistry()
    reg.tool("query_deliveries", "d", A)(lambda case_id: {"ok": case_id})
    seen: list[dict] = []
    c = chat_client([(200, chat_tool_body(SIGNED)), (200, chat_body("done"))], seen)
    run_agent_loop(c, [Message.user("x")], reg)
    replayed = seen[1]["messages"][1]["tool_calls"]
    assert replayed[0]["extra_content"] == {"google": {"thought_signature": "SIG_A=="}}   # echoed verbatim
    assert "extra_content" not in replayed[1]                                            # parallel call: untouched


def test_signature_survives_the_response_cache(tmp_path):
    seen: list[dict] = []
    c = CachedClient(chat_client([(200, chat_tool_body(SIGNED[:1]))], seen), tmp_path)
    c.chat([Message.user("x")], tools=[QUERY])
    cached = c.chat([Message.user("x")], tools=[QUERY])
    assert cached.cached and cached.as_message().opaque["tool_call_extra"]["t1"]["extra_content"]


def test_signature_fallback_only_for_unsigned_history():
    call = ToolCall(id="t9", name="query_deliveries", arguments={"case_id": "c"})
    hist = [Message.user("x"), Message.assistant("", [call]), Message.tool_result("t9", "r")]
    seen: list[dict] = []
    chat_client([(200, chat_body("ok"))], seen, signature_fallback="skip_thought_signature_validator").chat(hist)
    assert seen[0]["messages"][1]["tool_calls"][0]["extra_content"] == {
        "google": {"thought_signature": "skip_thought_signature_validator"}}
    seen2: list[dict] = []
    chat_client([(200, chat_body("ok"))], seen2).chat(hist)                 # not configured: nothing added
    assert "extra_content" not in seen2[0]["messages"][1]["tool_calls"][0]


def test_missing_signature_error_does_not_trigger_compat_retry():
    body = [{"error": {"code": 400, "status": "INVALID_ARGUMENT",
                       "message": "Function call is missing a thought_signature in functionCall parts."}}]
    seen: list[dict] = []
    c = chat_client([(400, body), (200, chat_body("never"))], seen)
    with pytest.raises(BadRequestError, match="thought_signature"):
        c.chat([Message.user("x")], tools=[QUERY], response_schema=Plan)
    assert len(seen) == 1


# ----------------------------------------------------------------------------- Gemini free-tier 429s and the RPM limiter
GEMINI_RPM_429 = [{"error": {"code": 429, "status": "RESOURCE_EXHAUSTED", "message": (
    "You exceeded your current quota, please check your plan and billing details. "
    "* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 15, "
    "model: gemini-3.5-flash-lite, description: Generate content requests per minute limit exceeded on Free Tier. "
    "Please retry in 58.157956651s."),
    "details": [{"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "58s"}]}}]
GEMINI_RPD_429 = [{"error": {"code": 429, "status": "RESOURCE_EXHAUSTED", "message": (
    "You exceeded your current quota, please check your plan and billing details. "
    "* Quota exceeded for metric: generativelanguage.googleapis.com/generate_content_free_tier_requests, limit: 500, "
    "model: gemini-3.5-flash-lite, description: Generate content requests per day limit exceeded on Free Tier.")}}]


def test_gemini_per_minute_429_waits_the_requested_delay_and_retries():
    seen: list[dict] = []
    c = chat_client([(429, GEMINI_RPM_429), (200, chat_body("ok"))], seen)
    sleeps: list[float] = []
    c._sleep = sleeps.append
    r = c.chat([Message.user("x")])
    assert r.text == "ok" and r.attempts == 2 and len(seen) == 2
    assert 58 <= sleeps[0] <= 58.5          # RetryInfo retryDelay from the body (+ jitter), not a blind backoff


def test_gemini_per_day_429_is_quota_exhausted_not_retried_but_falls_back():
    from llm import QuotaExhaustedError
    from llm.fallback import trigger_of
    seen: list[dict] = []
    c = chat_client([(429, GEMINI_RPD_429), (200, chat_body("never"))], seen)
    with pytest.raises(QuotaExhaustedError) as ei:
        c.chat([Message.user("x")])
    assert len(seen) == 1 and not ei.value.retryable
    assert trigger_of(ei.value) == "rate_limit"     # a fallback profile on another model takes over


def test_rate_limiter_spaces_requests_and_is_shared_per_model():
    from llm import RateLimiter
    now = [0.0]
    slept: list[float] = []

    def sleep(d):
        slept.append(d)
        now[0] += d

    lim = RateLimiter(rpm=2, clock=lambda: now[0], sleep=sleep)
    assert lim.acquire() == 0 and lim.acquire() == 0
    waited = lim.acquire()                         # third request in the same minute must wait
    assert waited == pytest.approx(60.05) and slept == [pytest.approx(60.05)]
    a = chat_client([], [], max_rpm=14)
    b = chat_client([], [], max_rpm=14)
    assert a.rate_limiter is b.rate_limiter is RateLimiter.shared("openai:local-model", 14)
