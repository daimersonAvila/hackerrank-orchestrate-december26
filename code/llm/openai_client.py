"""OpenAI Chat Completions adapter — also works with OpenAI-compatible servers via base_url
(vLLM, Ollama, OpenRouter, Groq, Azure-style gateways...).

Differences absorbed here:
- system prompt travels as the first chat message (role "system", or "developer" if asked);
- tool call arguments arrive as a JSON *string* and are parsed to a dict ({"_raw": ...} if broken);
- images are sent as base64 data URLs in "image_url" parts;
- tool messages only accept text, so images returned by tools are sent in a user message
  placed right after the block of tool results;
- structured output via response_format json_schema (strict), or json_object/prompt for
  compatible servers without json_schema support.

Configuration (all optional): OPENAI_API_KEY (required by default), OPENAI_BASE_URL.
"""
from __future__ import annotations

import json
import os
import warnings
from typing import Any, Literal

from pydantic import BaseModel

from .base import (AuthError, ImagePart, LLMClient, LLMResponse, Message, TextPart, ToolCall, ToolSpec, Usage,
                   parse_tool_arguments, strict_json_schema, system_text)

_STOP = {"stop": "end", "tool_calls": "tool_use", "function_call": "tool_use", "length": "max_tokens"}
_HANDLED = {"max_tokens", "temperature", "tool_choice", "cache", "timeout", "image_detail", "strict",
            "structured_mode", "prompt_cache_key"}
StructuredMode = Literal["json_schema", "json_object", "prompt"]
ToolSchemaMode = Literal["full", "compat"]
_COMPAT_DROP = {"title", "default", "examples", "$schema"}
_TAG = "openai-chat"  # opaque replay tag for provider-specific fields
_STD_CALL_KEYS = {"id", "type", "function", "index"}
_STD_MSG_KEYS = {"role", "content", "tool_calls", "refusal", "annotations", "audio", "function_call", "reasoning"}
_NOT_SCHEMA_ERRORS = ("thought_signature",)  # 400s that the compat fallback cannot fix
_SCHEMA_ERROR_HINTS = ("schema", "unknown name", "invalid json payload", "response_format", "parameters",
                       "properties", "function_declarations", "additionalproperties", "anyof", "$defs",
                       "default", "title", "nullable", "type")


class OpenAIClient(LLMClient):
    provider = "openai"

    def __init__(self, model: str, *, api_key: str | None = None, base_url: str | None = None,
                 api_key_env: str = "OPENAI_API_KEY", system_role: Literal["system", "developer"] = "system",
                 max_tokens_param: Literal["max_completion_tokens", "max_tokens"] = "max_completion_tokens",
                 structured_mode: StructuredMode = "json_schema", tool_schema_mode: ToolSchemaMode = "full",
                 compat_fallback: bool = True, signature_fallback: str | None = None,
                 sdk_client: Any = None, **kw: Any) -> None:
        """base_url / api_key_env let the same adapter talk to any OpenAI-compatible server.
        Older or compatible servers often want max_tokens_param="max_tokens" and
        structured_mode="json_object" (or "prompt" when JSON mode is unsupported).
        tool_schema_mode="compat" strips JSON-Schema keywords some servers reject (title, default,
        nullable anyOf). With compat_fallback, a 400 on a request that used tools or a response
        schema is retried once in compat mode (schema in the prompt + compat tool schemas), and
        the client stays in compat mode afterwards.
        Provider-specific fields on tool calls (e.g. Gemini's extra_content.google.thought_signature)
        are kept and sent back on the next turn. signature_fallback (for Gemini, the sentinel
        "skip_thought_signature_validator" used by community proxies) is attached to replayed tool calls with no
        signature at all, such as history produced by another client."""
        super().__init__(model, **kw)
        self.system_role, self.max_tokens_param, self.structured_mode = system_role, max_tokens_param, structured_mode
        self.tool_schema_mode, self.compat_fallback = tool_schema_mode, compat_fallback
        self.signature_fallback = signature_fallback
        self._compat = False  # set after a successful fallback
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
        try:
            raw = self._sdk.chat.completions.create(**request, timeout=opts.get("timeout"))
        except Exception as exc:  # noqa: BLE001
            from .base import error_detail

            detail = error_detail(getattr(exc, "body", None))
            schema_features = "tools" in request or request.get("response_format", {}).get("type") == "json_schema"
            low = detail.lower()
            fixable = not any(k in detail for k in _NOT_SCHEMA_ERRORS) and (
                not detail or any(k in low for k in _SCHEMA_ERROR_HINTS))  # only errors about schemas
            if not (self.compat_fallback and not self._compat and getattr(exc, "status_code", None) == 400
                    and schema_features and fixable):
                raise
            warnings.warn(f"{self.model}: request rejected ({detail or exc}); "
                          "retrying in compat mode (schema in prompt, simplified tool schemas)", stacklevel=2)
            self._compat = True
            request = self.to_request(messages, tools, response_schema, opts)
            raw = self._sdk.chat.completions.create(**request, timeout=opts.get("timeout"))
        return self.from_response(raw)

    def to_request(self, messages: list[Message], tools: list[ToolSpec],
                   response_schema: type[BaseModel] | None, opts: dict[str, Any]) -> dict[str, Any]:
        mode: StructuredMode = "prompt" if self._compat else opts.get("structured_mode", self.structured_mode)
        compat_tools = self._compat or self.tool_schema_mode == "compat"
        system, rest = system_text(messages)
        if response_schema is not None and mode != "json_schema":
            # no native schema enforcement: state the schema in the system prompt
            hint = ("Reply with only a JSON object (no prose, no code fences) matching this JSON schema:\n"
                    + json.dumps(response_schema.model_json_schema(), ensure_ascii=False))
            system = f"{system}\n\n{hint}" if system else hint
        chat: list[dict[str, Any]] = [{"role": self.system_role, "content": system}] if system else []
        chat += _convert_messages(rest, opts.get("image_detail", "auto"), self.signature_fallback)

        req: dict[str, Any] = {"model": self.model, "messages": chat, self.max_tokens_param: opts["max_tokens"]}
        if opts.get("temperature") is not None:
            req["temperature"] = opts["temperature"]
        if tools:
            req["tools"] = [{"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": compat_schema(t.parameters) if compat_tools else t.parameters}} for t in tools]
            choice = opts.get("tool_choice", "auto")
            req["tool_choice"] = ({"type": "function", "function": {"name": choice["name"]}}
                                  if isinstance(choice, dict) else choice)
        if response_schema is not None:
            if mode == "json_schema":
                strict = opts.get("strict", True)
                schema = response_schema.model_json_schema()
                req["response_format"] = {"type": "json_schema", "json_schema": {
                    "name": response_schema.__name__[:64],
                    "schema": strict_json_schema(schema) if strict else schema, "strict": strict}}
            elif mode == "json_object":
                req["response_format"] = {"type": "json_object"}
        if opts.get("cache") and opts.get("prompt_cache_key"):
            req["prompt_cache_key"] = opts["prompt_cache_key"]  # OpenAI caching is automatic otherwise
        req.update({k: v for k, v in opts.items() if k not in _HANDLED and k not in req})  # e.g. reasoning_effort, seed
        return req

    def from_response(self, raw: Any) -> LLMResponse:
        data = raw.model_dump(exclude_none=True) if hasattr(raw, "model_dump") else dict(raw)
        choices = data.get("choices") or [{}]
        choice = choices[0]
        msg = choice.get("message") or {}
        calls = [ToolCall(id=c.get("id") or f"call_{i}", name=(c.get("function") or {}).get("name", ""),
                          arguments=parse_tool_arguments((c.get("function") or {}).get("arguments")))
                 for i, c in enumerate(msg.get("tool_calls") or [])]
        text = msg.get("content") or ""
        finish = choice.get("finish_reason") or ""
        stop = "tool_use" if calls else _STOP.get(finish, "other")
        if msg.get("refusal") and not text:
            text, stop = msg["refusal"], "other"
        u = data.get("usage") or {}
        cached = (u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0
        call_extra = {c.id: {k: v for k, v in raw_c.items() if k not in _STD_CALL_KEYS}
                      for c, raw_c in zip(calls, msg.get("tool_calls") or [])}
        call_extra = {k: v for k, v in call_extra.items() if v}
        msg_extra = {k: v for k, v in msg.items() if k not in _STD_MSG_KEYS}
        opaque = {"provider": _TAG, "tool_call_extra": call_extra, "message_extra": msg_extra} \
            if (call_extra or msg_extra) else None
        return LLMResponse(
            text=text, tool_calls=calls, stop_reason=stop,
            usage=Usage(input_tokens=max((u.get("prompt_tokens") or 0) - cached, 0),
                        output_tokens=u.get("completion_tokens") or 0, cache_read_tokens=cached),
            provider=self.provider, model=data.get("model", self.model), opaque=opaque, raw=raw)


# ---------------------------------------------------------------------- #

def compat_schema(node: Any) -> Any:
    """JSON Schema subset accepted by stricter OpenAI-compatible servers: drops title/default/
    examples and turns optional `anyOf: [X, null]` into X (the field stays optional because it
    is not listed in `required`)."""
    if isinstance(node, list):
        return [compat_schema(v) for v in node]
    if not isinstance(node, dict):
        return node
    any_of = node.get("anyOf")
    if isinstance(any_of, list):
        non_null = [b for b in any_of if not (isinstance(b, dict) and b.get("type") == "null")]
        if len(non_null) == 1 and len(non_null) < len(any_of):
            merged = {**{k: v for k, v in node.items() if k != "anyOf"}, **non_null[0]}
            return compat_schema(merged)
    out = {}
    for k, v in node.items():
        if k in ("properties", "$defs", "definitions") and isinstance(v, dict):
            out[k] = {name: compat_schema(sub) for name, sub in v.items()}  # keys are field names: keep all
        elif k not in _COMPAT_DROP:
            out[k] = compat_schema(v)
    return out


def _user_content(parts: list[TextPart | ImagePart], detail: str) -> str | list[dict[str, Any]]:
    if all(isinstance(p, TextPart) for p in parts):
        return "".join(p.text for p in parts)  # plain string: the most widely supported form
    out: list[dict[str, Any]] = []
    for p in parts:
        if isinstance(p, ImagePart):
            out.append({"type": "image_url", "image_url": {"url": p.data_url(), "detail": detail}})
        elif p.text:
            out.append({"type": "text", "text": p.text})
    return out


def _convert_messages(messages: list[Message], detail: str,
                      signature_fallback: str | None = None) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    pending_images: list[tuple[str, ImagePart]] = []  # images from tool results, flushed after the tool block

    def flush() -> None:
        if not pending_images:
            return
        parts: list[TextPart | ImagePart] = []
        for call_id, img in pending_images:
            label = f"Image returned by tool call {call_id}" + (f" ({img.source_ref})" if img.source_ref else "") + ":"
            parts += [TextPart(text=label), img]
        out.append({"role": "user", "content": _user_content(parts, detail)})
        pending_images.clear()

    for m in messages:
        if m.role != "tool":
            flush()
        if m.role == "user":
            out.append({"role": "user", "content": _user_content(m.content, detail)})
        elif m.role == "assistant":
            entry: dict[str, Any] = {"role": "assistant", "content": m.text or None}
            replay = m.opaque if (m.opaque and m.opaque.get("provider") == _TAG) else {}
            entry.update(replay.get("message_extra") or {})
            if m.tool_calls:
                extras = replay.get("tool_call_extra") or {}
                calls = [{"id": c.id, "type": "function",
                          "function": {"name": c.name, "arguments": json.dumps(c.arguments, ensure_ascii=False)},
                          **extras.get(c.id, {})} for c in m.tool_calls]
                if signature_fallback and not any("extra_content" in c for c in calls):
                    for c in calls:  # history without signatures (other client, hand-built): use the sentinel
                        c["extra_content"] = {"google": {"thought_signature": signature_fallback}}
                entry["tool_calls"] = calls
            out.append(entry)
        elif m.role == "tool":
            text = m.text or "(empty)"
            out.append({"role": "tool", "tool_call_id": m.tool_call_id,
                        "content": f"ERROR: {text}" if m.is_error else text})
            pending_images += [(m.tool_call_id, p) for p in m.content if isinstance(p, ImagePart)]
    flush()
    return out
