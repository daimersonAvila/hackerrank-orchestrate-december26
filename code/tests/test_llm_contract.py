"""Provider-neutral contract tests: the same cases run against every available LLMClient.

Each provider gets a Harness that
  * encodes neutral scripted replies/failures into that provider's wire format (served by a
    fake HTTP transport, so the real SDK parses them), and
  * decodes each request the client sent back into a neutral form,
so every assertion below is written once and holds for all clients. No network is used.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

import pytest
from pydantic import BaseModel

from agent import ToolOutput, ToolRegistry, run_agent_loop
from llm import (AuthError, BadRequestError, ContextLengthError, ImagePart, LLMClient, LLMResponse, Message,
                 RateLimitError, ToolCall, ToolSpec, TransientError, Usage, UsageLedger)
from llm.mock_client import MockClient

# ============================================================================ neutral script
USAGE = Usage(input_tokens=80, output_tokens=20, cache_read_tokens=40)  # every reply reports this


@dataclass
class Reply:
    text: str = ""
    calls: list[tuple[str, str, dict]] = field(default_factory=list)  # (id, name, args)
    stop: str = "end"  # end | tool_use | max_tokens
    raw_args: str | None = None  # send this literal string as the first call's arguments


@dataclass
class Fail:
    kind: str  # rate_limit | server | bad_request | auth | context


Step = Reply | Fail
PNG = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="


class BudgetArgs(BaseModel):
    case_id: str


class Answer(BaseModel):
    case_id: str
    budget_usd: float


BUDGET_TOOL = ToolSpec.from_model("get_budget", "Remaining budget for a case", BudgetArgs)
ANSWER = {"case_id": "case_01", "budget_usd": 180}


# ============================================================================ harnesses
def _transport(lib, steps: list[tuple[int, dict]], sent: list[dict]):
    def handler(request):
        sent.append(json.loads(request.content))
        if not steps:
            return lib.Response(500, json={"error": {"message": "script exhausted"}})
        status, body = steps.pop(0)
        return lib.Response(status, json=body)
    return lib.Client(transport=lib.MockTransport(handler))


def _httpx_for(sdk_module: str):
    if sdk_module == "anthropic":
        try:
            import httpx2
            return httpx2
        except ImportError:
            pass
    import httpx
    return httpx


def _b64(url: str) -> str:
    return url.split(",", 1)[1] if url.startswith("data:") else url


def _err(text: str) -> tuple[str, bool]:
    return (text[7:], True) if text.startswith("ERROR: ") else (text, False)


class Harness:
    name: str
    sdk: str | None = None
    string_args = False  # provider sends tool arguments as a JSON string (can be malformed)

    def make(self, script: list[Step], **kw) -> tuple[LLMClient, list[dict]]:
        sent: list[dict] = []
        wire = [self.encode_fail(s) if isinstance(s, Fail) else (200, self.encode_reply(s)) for s in script]
        lib = _httpx_for(self.sdk)
        sdk = self.sdk_client(_transport(lib, wire, sent))
        client = self.client_cls()("model-x", sdk_client=sdk, ledger=UsageLedger(), sleep=lambda s: None, **kw)
        return client, sent

    # provider specifics
    def sdk_client(self, http): ...
    def client_cls(self): ...
    def encode_reply(self, r: Reply) -> dict: ...
    def encode_fail(self, f: Fail) -> tuple[int, dict]: ...
    def decode(self, req: dict) -> dict: ...


class MockHarness(Harness):
    name = "mock"

    def make(self, script, **kw):
        exc = {"rate_limit": RateLimitError("429", retry_after=0.01, status=429),
               "server": TransientError("500", status=500), "bad_request": BadRequestError("400", status=400),
               "auth": AuthError("401", status=401), "context": ContextLengthError("too long", status=400)}
        steps = []
        for s in script:
            if isinstance(s, Fail):
                steps.append(exc[s.kind])
                continue
            calls = [ToolCall(id=i, name=n, arguments=a) for i, n, a in s.calls]
            if s.raw_args is not None and calls:
                calls[0].arguments = {"_raw": s.raw_args}
            steps.append(LLMResponse(text=s.text, tool_calls=calls, usage=USAGE,
                                     stop_reason="tool_use" if calls else s.stop))
        client = MockClient(steps, ledger=UsageLedger(), **kw)
        return client, _MockSent(client)

    def decode(self, req: dict) -> dict:
        turns = []
        msgs = req["messages"]
        system = msgs[0].text if msgs and msgs[0].role == "system" else None
        for m in msgs[1:] if system is not None else msgs:
            turns.append({"role": m.role, "text": m.text,
                          "images": [p.data_b64 for p in m.content if isinstance(p, ImagePart)],
                          "tool_calls": [(c.id, c.name, c.arguments) for c in m.tool_calls],
                          "tool_call_id": m.tool_call_id, "is_error": m.is_error})
        return {"system": system, "turns": turns, "tools": [t.name for t in req["tools"]],
                "tool_choice": req["opts"].get("tool_choice") if req["tools"] else None,
                "structured": req["response_schema"] is not None}


class _MockSent(list):
    """Live view of MockClient.calls so all harnesses expose `sent` the same way."""
    def __init__(self, client):
        super().__init__()
        self._c = client

    def __len__(self):
        return len(self._c.calls)

    def __getitem__(self, i):
        return self._c.calls[i]


class AnthropicHarness(Harness):
    name, sdk = "anthropic", "anthropic"

    def sdk_client(self, http):
        import anthropic
        return anthropic.Anthropic(api_key="test", max_retries=0, http_client=http)

    def client_cls(self):
        from llm.anthropic_client import AnthropicClient
        return AnthropicClient

    def encode_reply(self, r):
        content = [{"type": "text", "text": r.text}] if r.text else []
        content += [{"type": "tool_use", "id": i, "name": n, "input": a} for i, n, a in r.calls]
        stop = "tool_use" if r.calls else {"end": "end_turn", "max_tokens": "max_tokens"}[r.stop]
        return {"id": "msg", "type": "message", "role": "assistant", "model": "model-x", "content": content,
                "stop_reason": stop, "stop_sequence": None,
                "usage": {"input_tokens": 80, "output_tokens": 20, "cache_read_input_tokens": 40,
                          "cache_creation_input_tokens": 0}}

    def encode_fail(self, f):
        status, etype, msg = {"rate_limit": (429, "rate_limit_error", "Rate limited"),
                              "server": (500, "api_error", "Internal error"),
                              "bad_request": (400, "invalid_request_error", "messages: field required"),
                              "auth": (401, "authentication_error", "invalid x-api-key"),
                              "context": (400, "invalid_request_error", "prompt is too long: 250000 tokens > 200000 maximum")}[f.kind]
        return status, {"type": "error", "error": {"type": etype, "message": msg}}

    def decode(self, req):
        system = req.get("system")
        if isinstance(system, list):
            system = "".join(b.get("text", "") for b in system)
        turns = []
        for m in req["messages"]:
            if m["role"] == "assistant":
                turns.append({"role": "assistant", "text": "".join(b["text"] for b in m["content"] if b["type"] == "text"),
                              "images": [], "tool_calls": [(b["id"], b["name"], b["input"]) for b in m["content"]
                                                           if b["type"] == "tool_use"],
                              "tool_call_id": None, "is_error": False})
                continue
            rest = []
            for b in m["content"]:
                if b["type"] == "tool_result":
                    inner = b["content"] if isinstance(b["content"], list) else [{"type": "text", "text": b["content"]}]
                    turns.append({"role": "tool", "text": "".join(x.get("text", "") for x in inner if x["type"] == "text"),
                                  "images": [x["source"]["data"] for x in inner if x["type"] == "image"],
                                  "tool_calls": [], "tool_call_id": b["tool_use_id"], "is_error": bool(b.get("is_error"))})
                else:
                    rest.append(b)
            if rest:
                turns.append({"role": "user", "text": "".join(b.get("text", "") for b in rest if b["type"] == "text"),
                              "images": [b["source"]["data"] for b in rest if b["type"] == "image"],
                              "tool_calls": [], "tool_call_id": None, "is_error": False})
        tc = req.get("tool_choice")
        choice = None if tc is None else ({"name": tc["name"]} if tc["type"] == "tool"
                                          else {"auto": "auto", "any": "required", "none": "none"}[tc["type"]])
        return {"system": system, "turns": turns, "tools": [t["name"] for t in req.get("tools", [])],
                "tool_choice": choice, "structured": "format" in req.get("output_config", {})}


class _OpenAIErrors:
    def encode_fail(self, f):
        status, code, msg = {"rate_limit": (429, "rate_limit_exceeded", "Rate limit reached"),
                             "server": (500, "server_error", "The server had an error"),
                             "bad_request": (400, "invalid_value", "Invalid value for 'messages'"),
                             "auth": (401, "invalid_api_key", "Incorrect API key provided"),
                             "context": (400, "context_length_exceeded",
                                         "This model's maximum context length is 128000 tokens")}[f.kind]
        return status, {"error": {"message": msg, "type": "invalid_request_error", "code": code}}


class OpenAIChatHarness(_OpenAIErrors, Harness):
    name, sdk, string_args = "openai-chat", "openai", True

    def sdk_client(self, http):
        import openai
        return openai.OpenAI(api_key="test", max_retries=0, http_client=http, base_url="https://compat.example/v1")

    def client_cls(self):
        from llm.openai_client import OpenAIClient
        return OpenAIClient

    def encode_reply(self, r):
        calls = [{"id": i, "type": "function",
                  "function": {"name": n, "arguments": r.raw_args if (r.raw_args is not None and k == 0) else json.dumps(a)}}
                 for k, (i, n, a) in enumerate(r.calls)]
        msg: dict[str, Any] = {"role": "assistant", "content": r.text or None, "refusal": None}
        if calls:
            msg["tool_calls"] = calls
        finish = "tool_calls" if calls else {"end": "stop", "max_tokens": "length"}[r.stop]
        return {"id": "cmpl", "object": "chat.completion", "created": 0, "model": "model-x",
                "choices": [{"index": 0, "message": msg, "finish_reason": finish, "logprobs": None}],
                "usage": {"prompt_tokens": 120, "completion_tokens": 20, "total_tokens": 140,
                          "prompt_tokens_details": {"cached_tokens": 40}}}

    def decode(self, req):
        msgs, system = req["messages"], None
        if msgs and msgs[0]["role"] in ("system", "developer"):
            system, msgs = msgs[0]["content"], msgs[1:]
        turns = []
        for m in msgs:
            if m["role"] == "user":
                c = m["content"]
                parts = [{"type": "text", "text": c}] if isinstance(c, str) else c
                turns.append({"role": "user", "text": "".join(p.get("text", "") for p in parts if p["type"] == "text"),
                              "images": [_b64(p["image_url"]["url"]) for p in parts if p["type"] == "image_url"],
                              "tool_calls": [], "tool_call_id": None, "is_error": False})
            elif m["role"] == "assistant":
                turns.append({"role": "assistant", "text": m.get("content") or "", "images": [],
                              "tool_calls": [(c["id"], c["function"]["name"], json.loads(c["function"]["arguments"]))
                                             for c in m.get("tool_calls", [])],
                              "tool_call_id": None, "is_error": False})
            elif m["role"] == "tool":
                text, is_err = _err(m["content"])
                turns.append({"role": "tool", "text": text, "images": [], "tool_calls": [],
                              "tool_call_id": m["tool_call_id"], "is_error": is_err})
        tc = req.get("tool_choice")
        choice = tc if isinstance(tc, str) or tc is None else {"name": tc["function"]["name"]}
        return {"system": system, "turns": turns, "tools": [t["function"]["name"] for t in req.get("tools", [])],
                "tool_choice": choice, "structured": "response_format" in req}


class OpenAIResponsesHarness(_OpenAIErrors, Harness):
    name, sdk, string_args = "openai-responses", "openai", True

    def sdk_client(self, http):
        import openai
        return openai.OpenAI(api_key="test", max_retries=0, http_client=http)

    def client_cls(self):
        from llm.openai_responses_client import OpenAIResponsesClient
        return OpenAIResponsesClient

    def encode_reply(self, r):
        output = []
        if r.text:
            output.append({"type": "message", "id": "msg", "role": "assistant", "status": "completed",
                           "content": [{"type": "output_text", "text": r.text, "annotations": []}]})
        output += [{"type": "function_call", "id": f"fc_{i}", "call_id": i, "name": n, "status": "completed",
                    "arguments": r.raw_args if (r.raw_args is not None and k == 0) else json.dumps(a)}
                   for k, (i, n, a) in enumerate(r.calls)]
        incomplete = r.stop == "max_tokens" and not r.calls
        return {"id": "resp", "object": "response", "created_at": 0, "model": "model-x",
                "status": "incomplete" if incomplete else "completed",
                "incomplete_details": {"reason": "max_output_tokens"} if incomplete else None,
                "output": output, "parallel_tool_calls": True, "tool_choice": "auto", "tools": [],
                "usage": {"input_tokens": 120, "output_tokens": 20, "total_tokens": 140,
                          "input_tokens_details": {"cached_tokens": 40}, "output_tokens_details": {"reasoning_tokens": 0}}}

    def decode(self, req):
        turns: list[dict] = []
        for it in req["input"]:
            kind = it.get("type")
            if it.get("role") == "user":
                parts = it["content"] if isinstance(it["content"], list) else [{"type": "input_text", "text": it["content"]}]
                turns.append({"role": "user", "text": "".join(p.get("text", "") for p in parts if p["type"] == "input_text"),
                              "images": [_b64(p["image_url"]) for p in parts if p["type"] == "input_image"],
                              "tool_calls": [], "tool_call_id": None, "is_error": False})
            elif it.get("role") == "assistant" or kind == "message":
                c = it["content"]
                text = c if isinstance(c, str) else "".join(p.get("text", "") for p in c)
                turns.append({"role": "assistant", "text": text, "images": [], "tool_calls": [],
                              "tool_call_id": None, "is_error": False})
            elif kind == "function_call":
                if not turns or turns[-1]["role"] != "assistant":
                    turns.append({"role": "assistant", "text": "", "images": [], "tool_calls": [],
                                  "tool_call_id": None, "is_error": False})
                turns[-1]["tool_calls"].append((it["call_id"], it["name"], json.loads(it["arguments"])))
            elif kind == "function_call_output":
                out = it["output"]
                parts = [{"type": "input_text", "text": out}] if isinstance(out, str) else out
                text, is_err = _err("".join(p.get("text", "") for p in parts if p["type"] == "input_text"))
                turns.append({"role": "tool", "text": text, "tool_call_id": it["call_id"], "is_error": is_err,
                              "images": [_b64(p["image_url"]) for p in parts if p["type"] == "input_image"],
                              "tool_calls": []})
        tc = req.get("tool_choice")
        choice = tc if isinstance(tc, str) or tc is None else {"name": tc["name"]}
        return {"system": req.get("instructions"), "turns": turns, "tools": [t["name"] for t in req.get("tools", [])],
                "tool_choice": choice, "structured": "format" in req.get("text", {})}


def _available(h: Harness):
    if h.sdk is None:
        return pytest.param(h, id=h.name)
    try:
        __import__(h.sdk)
        return pytest.param(h, id=h.name)
    except ImportError:
        return pytest.param(h, id=h.name, marks=pytest.mark.skip(reason=f"{h.sdk} SDK not installed"))


HARNESSES = [MockHarness(), AnthropicHarness(), OpenAIChatHarness(), OpenAIResponsesHarness()]


@pytest.fixture(params=[_available(h) for h in HARNESSES])
def h(request) -> Harness:
    return request.param


def tool_turn(req: dict, call_id: str) -> tuple[int, dict]:
    for i, t in enumerate(req["turns"]):
        if t["role"] == "tool" and t["tool_call_id"] == call_id:
            return i, t
    raise AssertionError(f"no tool result for {call_id} in {req['turns']}")


# ============================================================================ contract cases
def test_text_reply_and_usage_normalisation(h):
    client, sent = h.make([Reply(text="hello")])
    r = client.chat([Message.user("hi")])
    assert r.text == "hello" and r.stop_reason == "end" and r.tool_calls == []
    assert r.usage == USAGE
    assert len(sent) == 1


def test_system_prompt_is_delivered_once(h):
    client, sent = h.make([Reply(text="ok")])
    client.chat([Message.system("You are a budget planner."), Message.user("hi")])
    req = h.decode(sent[0])
    assert req["system"] == "You are a budget planner."
    assert [t["role"] for t in req["turns"]] == ["user"] and req["turns"][0]["text"] == "hi"


def test_tool_call_is_normalised(h):
    client, sent = h.make([Reply(text="Checking.", calls=[("call_A", "get_budget", {"case_id": "case_01"})])])
    r = client.chat([Message.user("budget?")], tools=[BUDGET_TOOL])
    assert r.stop_reason == "tool_use" and r.text == "Checking."
    assert r.tool_calls == [ToolCall(id="call_A", name="get_budget", arguments={"case_id": "case_01"})]
    req = h.decode(sent[0])
    assert req["tools"] == ["get_budget"] and req["tool_choice"] == "auto"


def test_malformed_tool_arguments_do_not_crash(h):
    if not h.string_args and h.name != "mock":
        pytest.skip("this provider returns arguments as a parsed object")
    client, _ = h.make([Reply(calls=[("call_A", "get_budget", {})], raw_args='{"case_id": "case_01"')])
    r = client.chat([Message.user("x")], tools=[BUDGET_TOOL])
    assert r.tool_calls[0].arguments == {"_raw": '{"case_id": "case_01"'}


@pytest.mark.parametrize("choice", ["auto", "none", "required", {"name": "get_budget"}])
def test_tool_choice_mapping(h, choice):
    client, sent = h.make([Reply(text="ok")])
    client.chat([Message.user("x")], tools=[BUDGET_TOOL], tool_choice=choice)
    assert h.decode(sent[0])["tool_choice"] == choice


def test_agent_loop_round_trip_with_structured_answer(h):
    reg = ToolRegistry()
    reg.tool("get_budget", "Remaining budget", BudgetArgs)(lambda case_id: {"case_id": case_id, "budget_usd": 180})
    client, sent = h.make([Reply(text="Let me check.", calls=[("call_A", "get_budget", {"case_id": "case_01"})]),
                           Reply(text=json.dumps(ANSWER))])
    result = run_agent_loop(client, [Message.system("Use tools."), Message.user("Budget for case_01?")], reg, Answer)

    assert result.parsed == Answer(**ANSWER) and result.turns == 2
    assert result.usage == USAGE + USAGE
    second = h.decode(sent[1])
    assert second["structured"] and second["system"] == "Use tools."
    roles = [t["role"] for t in second["turns"]]
    assert roles[:3] == ["user", "assistant", "tool"]
    asst = second["turns"][1]
    assert asst["text"] == "Let me check." and asst["tool_calls"] == [("call_A", "get_budget", {"case_id": "case_01"})]
    _, tr = tool_turn(second, "call_A")
    assert json.loads(tr["text"]) == {"case_id": "case_01", "budget_usd": 180} and not tr["is_error"]


def test_parallel_tool_calls_round_trip_in_order(h):
    reg = ToolRegistry()
    reg.tool("get_budget", "Remaining budget", BudgetArgs)(lambda case_id: {"case_id": case_id})
    client, sent = h.make([Reply(calls=[("c1", "get_budget", {"case_id": "a"}), ("c2", "get_budget", {"case_id": "b"})]),
                           Reply(text="done")])
    run_agent_loop(client, [Message.user("x")], reg)
    second = h.decode(sent[1])
    ids = [t["tool_call_id"] for t in second["turns"] if t["role"] == "tool"]
    assert ids == ["c1", "c2"]
    i1, _ = tool_turn(second, "c1")
    assert second["turns"][i1 - 1]["tool_calls"][1][0] == "c2"  # both calls in the same assistant turn


def test_tool_error_reaches_the_model(h):
    reg = ToolRegistry()
    reg.tool("get_budget", "Remaining budget", BudgetArgs)(lambda case_id: 1 / 0)
    client, sent = h.make([Reply(calls=[("c1", "get_budget", {"case_id": "a"})]), Reply(text="sorry")])
    run_agent_loop(client, [Message.user("x")], reg)
    _, tr = tool_turn(h.decode(sent[1]), "c1")
    assert tr["is_error"] and "ZeroDivisionError" in tr["text"]


def test_image_in_user_message(h):
    client, sent = h.make([Reply(text="a red pixel")])
    client.chat([Message.user("What is this?", ImagePart(media_type="image/png", data_b64=PNG))])
    (turn,) = h.decode(sent[0])["turns"]
    assert turn["text"] == "What is this?" and turn["images"] == [PNG]


def test_image_returned_by_tool_reaches_the_model(h):
    reg = ToolRegistry()
    img = ImagePart(media_type="image/png", data_b64=PNG, source_ref="ad_13#t=00:03")
    reg.tool("get_budget", "frame", BudgetArgs)(lambda case_id: ToolOutput({"frame": "00:03"}, images=[img]))
    client, sent = h.make([Reply(calls=[("c1", "get_budget", {"case_id": "a"})]), Reply(text="seen")])
    run_agent_loop(client, [Message.user("x")], reg)
    second = h.decode(sent[1])
    i, _ = tool_turn(second, "c1")
    later_images = [b for t in second["turns"][i:] for b in t["images"]]
    assert later_images == [PNG]  # inside the tool result, or in the turn right after it


def test_structured_output_is_parsed(h):
    client, sent = h.make([Reply(text=json.dumps(ANSWER))])
    r = client.chat([Message.user("x")], response_schema=Answer)
    assert r.parsed == Answer(**ANSWER) and h.decode(sent[0])["structured"]


def test_invalid_structured_output_is_repaired_once(h):
    client, sent = h.make([Reply(text='{"case_id": 5}'), Reply(text=json.dumps(ANSWER))])
    r = client.chat([Message.user("x")], response_schema=Answer)
    assert r.parsed == Answer(**ANSWER) and len(sent) == 2 and r.usage == USAGE + USAGE
    last = h.decode(sent[1])["turns"][-1]
    assert last["role"] == "user" and "did not match the required JSON schema" in last["text"]


def test_max_tokens_stop_reason(h):
    client, _ = h.make([Reply(text="partial", stop="max_tokens")])
    assert client.chat([Message.user("x")]).stop_reason == "max_tokens"


def test_retries_rate_limit_and_server_errors(h):
    client, sent = h.make([Fail("rate_limit"), Fail("server"), Reply(text="ok")])
    r = client.chat([Message.user("x")])
    assert r.text == "ok" and r.attempts == 3 and len(sent) == 3
    (row,) = client.ledger.snapshot().values()
    assert row["calls"] == 1 and row["retries"] == 2 and row["usage"] == USAGE


@pytest.mark.parametrize("kind, error", [("bad_request", BadRequestError), ("auth", AuthError),
                                         ("context", ContextLengthError)])
def test_non_retryable_errors(h, kind, error):
    client, sent = h.make([Fail(kind), Reply(text="never")])
    with pytest.raises(error):
        client.chat([Message.user("x")])
    assert len(sent) == 1


def test_gives_up_after_max_retries(h):
    client, sent = h.make([Fail("server")] * 3, max_retries=2)
    with pytest.raises(TransientError):
        client.chat([Message.user("x")])
    assert len(sent) == 3
