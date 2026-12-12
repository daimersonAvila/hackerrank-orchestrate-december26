"""Build clients from a spec string:

    "anthropic:<model>"         Anthropic Messages API
    "openai:<model>"            OpenAI Chat Completions (or any OpenAI-compatible server: pass base_url=
                                or set OPENAI_BASE_URL)
    "openai-responses:<model>"  OpenAI Responses API
    "mock[:<name>]"             offline scripted client

API keys come from the environment (ANTHROPIC_API_KEY / OPENAI_API_KEY), never from code.
The default spec comes from LLM_MODEL when get_client() is called without one.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .base import LLMClient

# USD per million tokens, keyed "provider:model". Left empty on purpose: fill it from the
# provider's current price page (or a JSON file named by LLM_PRICING_FILE) before
# generating usage_report.md; models without a price show "n/a" in the report.
# Example entry: "anthropic:<model>": {"input": 0.0, "output": 0.0, "cache_read": 0.0, "cache_write": 0.0}
PRICING: dict[str, dict[str, float]] = {}


def load_pricing() -> dict[str, dict[str, float]]:
    prices = dict(PRICING)
    path = os.environ.get("LLM_PRICING_FILE")
    if path:
        prices.update(json.loads(Path(path).read_text(encoding="utf-8")))
    return prices


def get_client(spec: str | None = None, **kw: Any) -> LLMClient:
    spec = spec or os.environ.get("LLM_MODEL")
    if not spec:
        raise ValueError('No model given: pass get_client("provider:model") or set LLM_MODEL')
    provider, _, model = spec.partition(":")
    provider = provider.strip().lower()
    if provider == "mock":
        from .mock_client import MockClient

        return MockClient(model=model or "mock-1", **kw)
    if not model:
        raise ValueError(f"Spec {spec!r} needs a model name after the colon")
    if provider == "anthropic":
        from .anthropic_client import AnthropicClient

        return AnthropicClient(model, **kw)
    if provider == "openai":
        from .openai_client import OpenAIClient

        return OpenAIClient(model, **kw)
    if provider == "openai-responses":
        from .openai_responses_client import OpenAIResponsesClient

        return OpenAIResponsesClient(model, **kw)
    raise ValueError(f"Unknown provider {provider!r}; expected anthropic, openai, openai-responses or mock")
