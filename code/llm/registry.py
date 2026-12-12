"""Named model profiles: the only place that knows providers and model names.

    from llm import get_client
    client = get_client("agent_main")      # or "vision", "judge", ...

Profiles live in config/models.yaml (override the path with LLM_CONFIG). API keys are read
only from environment variables; a local code/.env file is loaded first if it exists
(it never overrides variables already set in the shell).

Lower level: client_from_spec("anthropic:<model>") builds a client without a profile —
meant for adapter tests, not for the agent, tools or evals.
"""
from __future__ import annotations

import os
import threading
import warnings
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .base import LLMClient

CODE_DIR = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = CODE_DIR / "config" / "models.yaml"
DEFAULT_ENV_FILE = CODE_DIR / ".env"

Provider = Literal["anthropic", "openai", "openai-responses", "mock"]
# Environment variable holding each provider's key unless a profile sets api_key_env.
DEFAULT_KEY_ENV: dict[str, str | None] = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY",
                                          "openai-responses": "OPENAI_API_KEY", "mock": None}


def key_env(p: "Profile") -> str | None:
    return p.api_key_env or DEFAULT_KEY_ENV.get(p.provider)
_NO_SAMPLING = {"anthropic"}  # current Anthropic API accepts no temperature


# --------------------------------------------------------------------------- config schema
class FallbackPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid")

    profiles: list[str] = Field(min_length=1)  # tried in order after this profile fails
    # named "triggers" (not "on"): YAML 1.1 parses a bare `on:` key as the boolean True
    triggers: list[Literal["rate_limit", "transient", "invalid_output", "auth", "context_length", "bad_request"]] = \
        Field(default_factory=lambda: ["rate_limit", "transient", "invalid_output"])
    cooldown_s: float = Field(60.0, ge=0)


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid")  # typos in models.yaml fail loudly

    provider: Provider
    model: str
    temperature: float | None = None
    max_tokens: int = 4096
    api_key_env: str | None = None  # default per provider: ANTHROPIC_API_KEY / OPENAI_API_KEY
    base_url: str | None = None  # OpenAI-compatible servers; OPENAI_BASE_URL also works
    max_retries: int | None = None
    max_concurrency: int | None = None
    max_rpm: float | None = None  # client-side requests-per-minute cap, shared per provider:model
    cache: bool | None = None  # wrap in CachedClient (uses defaults.cache_dir)
    client: dict[str, Any] = Field(default_factory=dict)  # adapter constructor options
    options: dict[str, Any] = Field(default_factory=dict)  # default per-call options sent with chat()
    fallback: FallbackPolicy | None = None  # switch to other profiles after max_retries failures
    description: str = ""


class Defaults(BaseModel):
    model_config = ConfigDict(extra="forbid")

    max_retries: int = 5
    max_concurrency: int = 8
    max_rpm: float | None = None
    cache: bool = False
    cache_dir: str = ".llm_cache"


class Price(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input: float
    output: float
    cache_read: float | None = None
    cache_write: float | None = None


class ModelsConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    defaults: Defaults = Field(default_factory=Defaults)
    profiles: dict[str, Profile]
    pricing: dict[str, Price] = Field(default_factory=dict)  # key "provider:model", USD per million tokens


# --------------------------------------------------------------------------- loading
_lock = threading.Lock()
_config: ModelsConfig | None = None
_config_path: Path | None = None
_clients: dict[str, LLMClient] = {}


def config_path() -> Path:
    raw = os.environ.get("LLM_CONFIG")
    if not raw:
        return DEFAULT_CONFIG
    p = Path(raw).expanduser()
    return p if p.is_absolute() else (CODE_DIR / p)


def load_env_file(path: Path = DEFAULT_ENV_FILE) -> None:
    """Minimal .env reader (KEY=value, # comments). Shell variables always win."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.removeprefix("export ").partition("=")
        key, value = key.strip(), value.strip().strip('"').strip("'")
        if key and value:
            os.environ.setdefault(key, value)


def _check_fallbacks(cfg: "ModelsConfig") -> None:
    for name, p in cfg.profiles.items():
        if not p.fallback:
            continue
        for target in p.fallback.profiles:
            if target not in cfg.profiles:
                raise ValueError(f"Profile {name!r}: fallback {target!r} is not a defined profile")
            if target == name:
                raise ValueError(f"Profile {name!r}: cannot fall back to itself")


def load_config(path: Path | None = None) -> ModelsConfig:
    import yaml

    path = path or config_path()
    if not path.exists():
        raise FileNotFoundError(f"Model config not found: {path} (set LLM_CONFIG or create config/models.yaml)")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    cfg = ModelsConfig.model_validate(data)
    _check_fallbacks(cfg)
    for name, p in cfg.profiles.items():
        if p.provider in _NO_SAMPLING and p.temperature is not None:
            warnings.warn(f"Profile {name!r}: {p.provider} does not accept temperature; it will not be sent",
                          stacklevel=2)
    return cfg


def get_config() -> ModelsConfig:
    global _config, _config_path
    path = config_path()
    with _lock:
        if _config is None or _config_path != path:
            load_env_file()
            _config, _config_path = load_config(path), path
            _clients.clear()
        return _config


def reset() -> None:
    """Forget the loaded config and cached clients (tests, or after editing models.yaml)."""
    global _config, _config_path
    with _lock:
        _config, _config_path = None, None
        _clients.clear()


def profile(name: str) -> Profile:
    cfg = get_config()
    if name not in cfg.profiles:
        raise KeyError(f"Unknown model profile {name!r}; defined in {config_path().name}: {sorted(cfg.profiles)}")
    return cfg.profiles[name]


# --------------------------------------------------------------------------- public API
def get_client(profile_name: str, **overrides: Any) -> LLMClient:
    """Client for a named profile. One shared instance per profile (shared retries,
    concurrency limit and usage ledger) unless overrides are given. Profiles with a
    `fallback` policy return a FallbackClient over the shared instances of their chain;
    pass no_fallback=True to get the bare primary."""
    overrides = dict(overrides)
    no_fallback = overrides.pop("no_fallback", False)
    p = profile(profile_name)
    if not p.fallback or no_fallback:
        return _bare_client(profile_name, overrides)
    key = f"{profile_name}+fallback"
    if not overrides and key in _clients:
        return _clients[key]
    from .fallback import FallbackClient

    chain = [profile_name, *p.fallback.profiles]
    members = [(n, (lambda n=n: _bare_client(n, overrides if n == profile_name else {}))) for n in chain]
    client = FallbackClient(profile_name, members, on=tuple(p.fallback.triggers), cooldown_s=p.fallback.cooldown_s)
    if not overrides:
        with _lock:
            client = _clients.setdefault(key, client)
    return client


def _bare_client(profile_name: str, overrides: dict[str, Any]) -> LLMClient:
    """The profile's own client, without fallback (shared instance when there are no overrides)."""
    if not overrides and profile_name in _clients:
        return _clients[profile_name]
    cfg = get_config()
    client = _build(profile(profile_name), cfg.defaults, {**overrides, "_profile_name": profile_name})
    if not overrides:
        with _lock:
            client = _clients.setdefault(profile_name, client)
    return client


def load_pricing() -> dict[str, dict[str, float]]:
    """Prices from models.yaml in the shape UsageLedger.to_markdown() expects."""
    return {k: v.model_dump(exclude_none=True) for k, v in get_config().pricing.items()}


def client_from_spec(spec: str, **kw: Any) -> LLMClient:
    """Build a client from "provider:model" without a profile (adapter tests only)."""
    provider, _, model = spec.partition(":")
    provider = provider.strip().lower()
    if provider != "mock" and not model:
        raise ValueError(f"Spec {spec!r} needs a model name after the colon")
    return _construct(provider, model or "mock-1", kw)


# --------------------------------------------------------------------------- construction
def _build(p: Profile, d: Defaults, overrides: dict[str, Any]) -> LLMClient:
    overrides = dict(overrides)  # never mutate the caller's dict
    kw: dict[str, Any] = {**p.client,
                          "max_retries": p.max_retries if p.max_retries is not None else d.max_retries,
                          "max_concurrency": p.max_concurrency if p.max_concurrency is not None else d.max_concurrency,
                          "max_rpm": p.max_rpm if p.max_rpm is not None else d.max_rpm,
                          "max_tokens": p.max_tokens, "temperature": p.temperature, **p.options}
    if p.api_key_env:
        kw["api_key_env"] = p.api_key_env
    if p.base_url:
        kw["base_url"] = p.base_url
    use_cache = p.cache if p.cache is not None else d.cache
    use_cache = overrides.pop("cache_responses", use_cache)
    profile_name = overrides.pop("_profile_name", None)
    kw.update(overrides)
    client = _construct(p.provider, p.model, kw)
    client.profile = profile_name
    if use_cache:
        from .cache import CachedClient

        cache_dir = Path(d.cache_dir)
        client = CachedClient(client, cache_dir if cache_dir.is_absolute() else CODE_DIR / cache_dir)
    return client


def _construct(provider: str, model: str, kw: dict[str, Any]) -> LLMClient:
    if provider == "mock":
        from .mock_client import MockClient

        for k in ("api_key_env", "base_url"):
            kw.pop(k, None)
        return MockClient(model=model, **kw)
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
