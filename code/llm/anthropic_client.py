"""Anthropic Messages API adapter.

Notes on the current API (SDK 2.x): structured output is native (output_config.format),
prompt caching can be enabled with a single top-level cache_control, and sampling
parameters such as temperature are no longer accepted, so they are never sent.
"""
from __future__ import annotations

import os
from typing import Any

from pydantic import BaseModel

from .base import (AuthError, ImagePart, LLMClient, LLMResponse, Message, TextPart, ToolCall, ToolSpec, Usage,
                   parse_tool_arguments, strict_json_schema, system_text)

API_KEY_ENV = "ANTHROPIC_API_KEY"
_STOP = {"end_turn": "end", "stop_sequence": "end", "tool_use": "tool_use", "max_tokens": "max_tokens"}
_PASSTHROUGH_SKIP = {"max_tokens", "temperature", "tool_choice", "cache", "timeout", "effort"}


class AnthropicClient(LLMClient):
    provider = "anthropic"

    def __init__(self, model: str, *, api_key: str | None = None, api_key_env: str = API_KEY_ENV,
                 base_url: str | None = None, sdk_client: Any = None, **kw: Any) -> None:
        super().__init__(model, **kw)
        if sdk_client is None:
            import anthropic  # lazy: only required when this provider is used

            key = api_key or os.environ.get(api_key_env)
            if not key:
                raise AuthError(f"{api_key_env} is not set; export it in your shell or .env (never in code)",
                                provider=self.provider)
            sdk_client = anthropic.Anthropic(api_key=key, base_url=base_url, max_retries=0)  # retries handled in base
        self._sdk = sdk_client

    # ------------------------------------------------------------------ #
    def _chat(self, messages, tools, response_schema, opts) -> LLMResponse:
        request = self.to_request(messages, tools, response_schema, opts)
        raw = self._sdk.messages.create(**request, timeout=opts.get("timeout"))
        return self.from_response(raw)

    def to_request(self, messages: list[Message], tools: list[ToolSpec],
                   response_schema: type[BaseModel] | None, opts: dict[str, Any]) -> dict[str, Any]:
        system, rest = system_text(messages)
        req: dict[str, Any] = {"model": self.model, "max_tokens": opts["max_tokens"],
                               "messages": _convert_messages(rest)}
        if system:
            req["system"] = system
        if opts.get("cache"):
            req["cache_control"] = {"type": "ephemeral"}  # marks the last cacheable block automatically
        if tools:
            req["tools"] = [{"name": t.name, "description": t.description, "input_schema": t.parameters} for t in tools]
            req["tool_choice"] = _tool_choice(opts.get("tool_choice", "auto"))
        output_config: dict[str, Any] = {}
        if response_schema is not None:
            output_config["format"] = {"type": "json_schema", "schema": _schema(response_schema)}
        if opts.get("effort"):
            output_config["effort"] = opts["effort"]
        if output_config:
            req["output_config"] = output_config
        req.update({k: v for k, v in opts.items() if k not in _PASSTHROUGH_SKIP and k not in req})  # e.g. thinking
        return req

    def from_response(self, raw: Any) -> LLMResponse:
        data = raw.model_dump(exclude_none=True) if hasattr(raw, "model_dump") else dict(raw)
        blocks = data.get("content", [])
        texts, calls = [], []
        for b in blocks:
            if b.get("type") == "text":
                texts.append(b.get("text", ""))
            elif b.get("type") == "tool_use":
                calls.append(ToolCall(id=b["id"], name=b["name"], arguments=parse_tool_arguments(b.get("input"))))
        u = data.get("usage") or {}
        return LLMResponse(
            text="".join(texts), tool_calls=calls, stop_reason=_STOP.get(data.get("stop_reason") or "", "other"),
            usage=Usage(input_tokens=u.get("input_tokens", 0) or 0, output_tokens=u.get("output_tokens", 0) or 0,
                        cache_read_tokens=u.get("cache_read_input_tokens", 0) or 0,
                        cache_write_tokens=u.get("cache_creation_input_tokens", 0) or 0),
            provider=self.provider, model=data.get("model", self.model),
            opaque={"provider": self.provider, "content": blocks}, raw=raw)


# ---------------------------------------------------------------------- #

def _schema(model: type[BaseModel]) -> dict[str, Any]:
    try:
        from anthropic import transform_schema  # SDK's own conversion to the API's accepted subset

        return transform_schema(model.model_json_schema())
    except ImportError:  # older SDKs
        return strict_json_schema(model.model_json_schema())


def _tool_choice(choice: Any) -> dict[str, Any]:
    if isinstance(choice, dict):
        return {"type": "tool", "name": choice["name"]}
    return {"auto": {"type": "auto"}, "required": {"type": "any"}, "none": {"type": "none"}}[choice]


def _part(p: TextPart | ImagePart) -> dict[str, Any] | None:
    if isinstance(p, ImagePart):
        return {"type": "image", "source": {"type": "base64", "media_type": p.media_type, "data": p.data_b64}}
    return {"type": "text", "text": p.text} if p.text else None  # empty text blocks are rejected


def _convert_messages(messages: list[Message]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []

    def push(role: str, blocks: list[dict[str, Any]]) -> None:
        if not blocks:
            return
        if out and out[-1]["role"] == role:  # merge consecutive same-role turns
            out[-1]["content"].extend(blocks)
        else:
            out.append({"role": role, "content": list(blocks)})

    for m in messages:
        if m.role == "user":
            push("user", [b for b in map(_part, m.content) if b])
        elif m.role == "assistant":
            if m.opaque and m.opaque.get("provider") == "anthropic":
                push("assistant", [dict(b) for b in m.opaque["content"]])  # replays thinking blocks verbatim
            else:
                blocks = [b for b in map(_part, m.content) if b]
                blocks += [{"type": "tool_use", "id": c.id, "name": c.name, "input": c.arguments} for c in m.tool_calls]
                push("assistant", blocks)
        elif m.role == "tool":
            inner = [b for b in map(_part, m.content) if b] or [{"type": "text", "text": "(empty)"}]
            block: dict[str, Any] = {"type": "tool_result", "tool_use_id": m.tool_call_id, "content": inner}
            if m.is_error:
                block["is_error"] = True
            push("user", [block])
    # tool_result blocks must come first inside a user turn
    for msg in out:
        if msg["role"] == "user":
            msg["content"].sort(key=lambda b: b.get("type") != "tool_result")
    return out
