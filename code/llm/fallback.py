"""Fallback across profiles: if the primary profile still fails after its own retries, the
request goes to the next profile in the chain. Configured per profile in models.yaml:

    agent_main:
      ...
      fallback:
        profiles: [agent_alt]                         # tried in order
        triggers: [rate_limit, transient, invalid_output]   # default
        cooldown_s: 60                                # skip a failed member for this long

Each member keeps its own retries/backoff (max_retries = the "N" before falling back), cache,
ledger and tracing (its llm_call events carry its own profile). Every switch is reported to
observers via on_fallback(), which the tracer writes as a `fallback` event.
"""
from __future__ import annotations

import time
from typing import Any, Callable

from pydantic import BaseModel

from .base import (AuthError, BadRequestError, ContextLengthError, LLMError, LLMResponse, Message, RateLimitError,
                   StructuredOutputError, ToolSpec, TransientError, notify_fallback)

TRIGGERS = ("rate_limit", "transient", "invalid_output", "auth", "context_length", "bad_request")
DEFAULT_TRIGGERS = ("rate_limit", "transient", "invalid_output")


class FallbackExhaustedError(LLMError):
    """Every profile in the chain failed (or was skipped); `errors` holds (profile, error) pairs."""

    def __init__(self, message: str, errors: list[tuple[str, Exception]], **kw: Any):
        super().__init__(message, **kw)
        self.errors = errors


def trigger_of(err: Exception) -> str | None:
    """Fallback category of an error; None for errors that must surface (e.g. programming bugs)."""
    if isinstance(err, RateLimitError):
        return "rate_limit"
    if isinstance(err, TransientError):
        return "transient"
    if isinstance(err, StructuredOutputError):
        return "invalid_output"
    if isinstance(err, AuthError):
        return "auth"
    if isinstance(err, ContextLengthError):
        return "context_length"
    if isinstance(err, BadRequestError):
        return "bad_request"
    if isinstance(err, LLMError) and err.retryable:
        return "transient"
    return None


class FallbackClient:
    """Duck-types LLMClient (chat/provider/model/profile/default_opts/ledger)."""

    def __init__(self, profile_name: str, members: list[tuple[str, Callable[[], Any]]], *,
                 on: tuple[str, ...] = DEFAULT_TRIGGERS, cooldown_s: float = 60.0,
                 clock: Callable[[], float] = time.monotonic) -> None:
        unknown = set(on) - set(TRIGGERS)
        if unknown:
            raise ValueError(f"unknown fallback triggers {sorted(unknown)}; allowed: {TRIGGERS}")
        self.profile = profile_name
        self.chain = [name for name, _ in members]
        self._factories = dict(members)
        self._clients: dict[str, Any] = {}
        self.on, self.cooldown_s, self._clock = tuple(on), cooldown_s, clock
        self._cooling: dict[str, float] = {}  # profile -> monotonic time until which it is skipped
        self.switches = 0

    # attributes the rest of the code reads from a client
    def member(self, name: str):
        if name not in self._clients:
            self._clients[name] = self._factories[name]()
        return self._clients[name]

    @property
    def primary(self):
        return self.member(self.chain[0])

    @property
    def provider(self) -> str:
        return self.primary.provider

    @property
    def model(self) -> str:
        return self.primary.model

    @property
    def default_opts(self) -> dict[str, Any]:
        return self.primary.default_opts

    @property
    def ledger(self):
        return self.primary.ledger

    # ------------------------------------------------------------------ #
    def chat(self, messages: list[Message], tools: list[ToolSpec] | None = None,
             response_schema: type[BaseModel] | None = None, **opts: Any) -> LLMResponse:
        errors: list[tuple[str, Exception]] = []
        for i, name in enumerate(self.chain):
            nxt = self.chain[i + 1] if i + 1 < len(self.chain) else None
            until = self._cooling.get(name)
            if until is not None and self._clock() < until and nxt is not None:
                self._switch(name, nxt, "cooldown", None, until)
                continue
            try:
                client = self.member(name)
                resp = client.chat(messages, tools, response_schema, **opts)
                self._cooling.pop(name, None)
                return resp
            except Exception as err:  # noqa: BLE001 - classified below
                trig = trigger_of(err)
                if trig is None or trig not in self.on:
                    raise  # not a fallback case: surface it unchanged
                errors.append((name, err))
                self._cooling[name] = self._clock() + self.cooldown_s
                self._switch(name, nxt, trig, err, None)
        detail = "; ".join(f"{n}: {type(e).__name__}: {e}" for n, e in errors) or "all profiles cooling down"
        raise FallbackExhaustedError(f"All profiles in {self.chain} failed: {detail}", errors,
                                     provider=self.provider) from (errors[-1][1] if errors else None)

    def _switch(self, src: str, dst: str | None, trigger: str, err: Exception | None, until: float | None) -> None:
        if dst is not None:
            self.switches += 1
        notify_fallback(from_profile=src, to_profile=dst, trigger=trigger, error=err,
                        cooldown_remaining_s=None if until is None else max(0.0, until - self._clock()))
