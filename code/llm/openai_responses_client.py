"""OpenAI Responses API adapter (stateless: store=False, full history sent each turn).

Selected with `provider: openai-responses` in config/models.yaml. For OpenAI-compatible servers and the
classic Chat Completions API, see openai_client.py (`provider: openai`).
"""
from __future__ import annotations

import json
import os
from typing import Any

from pydantic import BaseModel

from .base import (AuthError, ImagePart, LLMClient, LLMResponse, Message, TextPart, ToolCall, ToolSpec, Usage,
                   parse_tool_arguments, strict_json_schema, system_text)

_PASSTHROUGH_SKIP = {"max_tokens", "temperature", "tool_choice", "cache", "timeout", "image_detail", "strict"}


class OpenAIResponsesClient(LLMClient):
    provider = "openai"
    _tag = "openai-responses"  # opaque replay tag (provider name is shared for pricing)

    def __init__(self, model: str, *, api_key: str | None = None, base_url: str | None = None,
                 api_key_env: str = "OPENAI_API_KEY", sdk_client: Any = None, **kw: Any) -> None:
        super().__init__(model, **kw)
        if sdk_client is None:
            import openai  # lazy: only required when this provider is used

            key = api_key or os.environ.get(api_key_env)
            if not key:
                raise AuthError(f"{api_key_env} is not set; export it in your shell or .env (never in code)",
                                provider=self.provider)
            sdk_client = openai.OpenAI(api_key=key, base_url=base_url or os.environ.get("OPENAI_BASE_URL"),
                                       max_retries=0)  # retries handled in base
        self._sdk = sdk_client

    # ------------------------------------------------------------------ #
    def _chat(self, messages, tools, response_schema, opts) -> LLMResponse:
        request = self.to_request(messages, tools, response_schema, opts)
        raw = self._sdk.responses.create(**request, timeout=opts.get("timeout"))
        return self.from_response(raw)

    def to_request(self, messages: list[Message], tools: list[ToolSpec],
                   response_schema: type[BaseModel] | None, opts: dict[str, Any]) -> dict[str, Any]:
        system, rest = system_text(messages)
        req: dict[str, Any] = {"model": self.model, "input": _convert_messages(rest, opts.get("image_detail", "auto")),
                               "max_output_tokens": opts["max_tokens"], "store": False}
        if system:
            req["instructions"] = system
        if opts.get("temperature") is not None:
            req["temperature"] = opts["temperature"]
        if tools:
            req["tools"] = [{"type": "function", "name": t.name, "description": t.description,
                             "parameters": t.parameters, "strict": False} for t in tools]
            choice = opts.get("tool_choice", "auto")
            req["tool_choice"] = {"type": "function", "name": choice["name"]} if isinstance(choice, dict) else choice
        if response_schema is not None:
            strict = opts.get("strict", True)
            schema = response_schema.model_json_schema()
            req["text"] = {"format": {"type": "json_schema", "name": response_schema.__name__[:64],
                                      "schema": strict_json_schema(schema) if strict else schema, "strict": strict}}
        if opts.get("reasoning") is not None:
            # stateless reasoning: ask for encrypted reasoning items so they can be replayed in the tool loop
            req["include"] = sorted({*opts.get("include", []), "reasoning.encrypted_content"})
        if opts.get("cache") and opts.get("prompt_cache_key"):
            req["prompt_cache_key"] = opts["prompt_cache_key"]  # caching itself is automatic
        req.update({k: v for k, v in opts.items() if k not in _PASSTHROUGH_SKIP and k not in req and k != "include"})
        return req

    def from_response(self, raw: Any) -> LLMResponse:
        data = raw.model_dump(exclude_none=True) if hasattr(raw, "model_dump") else dict(raw)
        texts, calls, refusal = [], [], False
        output = data.get("output", [])
        for item in output:
            kind = item.get("type")
            if kind == "message":
                for part in item.get("content", []):
                    if part.get("type") == "output_text":
                        texts.append(part.get("text", ""))
                    elif part.get("type") == "refusal":
                        texts.append(part.get("refusal", ""))
                        refusal = True
            elif kind == "function_call":
                calls.append(ToolCall(id=item["call_id"], name=item["name"],
                                      arguments=parse_tool_arguments(item.get("arguments"))))
        if calls:
            stop = "tool_use"
        elif data.get("status") == "incomplete":
            reason = (data.get("incomplete_details") or {}).get("reason")
            stop = "max_tokens" if reason == "max_output_tokens" else "other"
        else:
            stop = "other" if refusal else "end"
        u = data.get("usage") or {}
        cached = ((u.get("input_tokens_details") or {}).get("cached_tokens") or 0)
        return LLMResponse(
            text="".join(texts), tool_calls=calls, stop_reason=stop,
            usage=Usage(input_tokens=max((u.get("input_tokens") or 0) - cached, 0),
                        output_tokens=u.get("output_tokens") or 0, cache_read_tokens=cached),
            provider=self.provider, model=data.get("model", self.model),
            opaque={"provider": self._tag, "items": [_replayable(i) for i in output if _keep(i)]}, raw=raw)


# ---------------------------------------------------------------------- #

def _keep(item: dict[str, Any]) -> bool:
    # with store=False a reasoning item can only be replayed if its encrypted content was returned
    return item.get("type") != "reasoning" or bool(item.get("encrypted_content"))


def _replayable(item: dict[str, Any]) -> dict[str, Any]:
    if item.get("type") in ("message", "function_call"):
        # server-side ids are not persisted when store=False; drop them on replay
        return {k: v for k, v in item.items() if k not in ("id", "status")}
    return item


def _parts(content: list[TextPart | ImagePart], detail: str) -> list[dict[str, Any]]:
    out = []
    for p in content:
        if isinstance(p, ImagePart):
            out.append({"type": "input_image", "image_url": p.data_url(), "detail": detail})
        elif p.text:
            out.append({"type": "input_text", "text": p.text})
    return out


def _convert_messages(messages: list[Message], detail: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for m in messages:
        if m.role == "user":
            items.append({"role": "user", "content": _parts(m.content, detail)})
        elif m.role == "assistant":
            if m.opaque and m.opaque.get("provider") == "openai-responses":
                items.extend(dict(i) for i in m.opaque["items"])
                continue
            if m.text:
                items.append({"role": "assistant", "content": m.text})
            items.extend({"type": "function_call", "call_id": c.id, "name": c.name,
                          "arguments": json.dumps(c.arguments, ensure_ascii=False)} for c in m.tool_calls)
        elif m.role == "tool":
            has_image = any(isinstance(p, ImagePart) for p in m.content)
            text = m.text or "(empty)"
            if m.is_error:
                text = f"ERROR: {text}"
            output: Any = text
            if has_image:
                output = [{"type": "input_text", "text": text},
                          *[x for x in _parts(m.content, detail) if x["type"] == "input_image"]]
            items.append({"type": "function_call_output", "call_id": m.tool_call_id, "output": output})
    return items
