"""Profiles in config/models.yaml -> clients. No network, no real keys."""
from __future__ import annotations

import re
import textwrap
from pathlib import Path

import pytest
from pydantic import ValidationError

from llm import AuthError, CachedClient, get_client, load_pricing, profile
from llm import registry
from llm.mock_client import MockClient

CODE = Path(__file__).resolve().parents[1]


def write_config(tmp_path, monkeypatch, body: str) -> Path:
    path = tmp_path / "models.yaml"
    path.write_text(textwrap.dedent(body), encoding="utf-8")
    monkeypatch.setenv("LLM_CONFIG", str(path))
    return path


MOCK_CONFIG = """
defaults: {max_retries: 2, max_concurrency: 3, cache: false, cache_dir: %s}
profiles:
  agent_main: {provider: mock, model: planner-mock, temperature: 0.3, max_tokens: 1234, options: {effort: low}}
  vision:     {provider: mock, model: vision-mock, max_retries: 9}
  judge:      {provider: mock, model: judge-mock, cache: true}
pricing:
  "mock:planner-mock": {input: 1.0, output: 4.0}
"""


@pytest.fixture
def mock_cfg(tmp_path, monkeypatch):
    return write_config(tmp_path, monkeypatch, MOCK_CONFIG % (tmp_path / "cache"))


# --------------------------------------------------------------------------- shipped config
SHIPPED = sorted((CODE / "config").glob("*.yaml"))


@pytest.mark.parametrize("path", SHIPPED, ids=lambda p: p.name)
def test_shipped_configs_are_valid_and_have_required_profiles(path):
    cfg = registry.load_config(path)
    assert {"agent_main", "vision", "judge"} <= set(cfg.profiles)
    for p in cfg.profiles.values():
        assert p.provider and p.model


@pytest.mark.parametrize("path", SHIPPED, ids=lambda p: p.name)
def test_env_example_lists_every_key_the_config_needs(path):
    cfg = registry.load_config(path)
    example = (CODE / ".env.example").read_text()
    default_env = {"anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "openai-responses": "OPENAI_API_KEY"}
    for p in cfg.profiles.values():
        if p.provider != "mock":
            assert (p.api_key_env or default_env[p.provider]) + "=" in example
    assert not re.search(r"(?m)^[A-Z_]*KEY=\S", example), ".env.example must not contain real values"


# --------------------------------------------------------------------------- profile -> client
def test_profile_options_reach_the_client(mock_cfg):
    c = get_client("agent_main")
    assert isinstance(c, MockClient) and c.model == "planner-mock"
    assert c.default_opts["max_tokens"] == 1234 and c.default_opts["temperature"] == 0.3
    assert c.default_opts["effort"] == "low" and c.max_retries == 2
    assert get_client("vision").max_retries == 9


def test_profile_options_are_sent_on_every_call(mock_cfg):
    from llm import Message
    c = get_client("agent_main")
    c._script = [MockClient.text("ok")]
    c.chat([Message.user("hi")])
    assert c.calls[0]["opts"]["max_tokens"] == 1234 and c.calls[0]["opts"]["effort"] == "low"


def test_one_shared_instance_per_profile_unless_overridden(mock_cfg):
    assert get_client("agent_main") is get_client("agent_main")
    assert get_client("agent_main") is not get_client("vision")
    tuned = get_client("agent_main", max_tokens=99)
    assert tuned is not get_client("agent_main") and tuned.default_opts["max_tokens"] == 99


def test_cache_flag_wraps_in_cached_client(mock_cfg, tmp_path):
    judge = get_client("judge")
    assert isinstance(judge, CachedClient) and judge.dir == tmp_path / "cache"
    assert not isinstance(get_client("judge", cache_responses=False), CachedClient)


def test_unknown_profile_lists_the_available_ones(mock_cfg):
    with pytest.raises(KeyError, match=r"agent_mian.*\['agent_main', 'judge', 'vision'\]"):
        get_client("agent_mian")


def test_typos_in_config_fail_loudly(tmp_path, monkeypatch):
    write_config(tmp_path, monkeypatch, "profiles:\n  agent_main: {provider: mock, model: m, max_token: 10}\n")
    with pytest.raises(ValidationError, match="max_token"):
        get_client("agent_main")
    registry.reset()
    write_config(tmp_path, monkeypatch, "profiles:\n  agent_main: {provider: cohere, model: m}\n")
    with pytest.raises(ValidationError, match="provider"):
        get_client("agent_main")


def test_missing_config_file(monkeypatch, tmp_path):
    monkeypatch.setenv("LLM_CONFIG", str(tmp_path / "nope.yaml"))
    with pytest.raises(FileNotFoundError, match="nope.yaml"):
        get_client("agent_main")


def test_pricing_comes_from_config(mock_cfg):
    assert load_pricing() == {"mock:planner-mock": {"input": 1.0, "output": 4.0}}
    assert profile("judge").model == "judge-mock"


# --------------------------------------------------------------------------- keys only from env
def test_real_provider_keys_come_from_env(tmp_path, monkeypatch):
    write_config(tmp_path, monkeypatch, """
    profiles:
      a: {provider: anthropic, model: some-model}
      b: {provider: openai, model: other-model, api_key_env: MY_GATEWAY_KEY, base_url: "http://localhost:9/v1"}
    """)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("MY_GATEWAY_KEY", raising=False)
    monkeypatch.setattr(registry, "DEFAULT_ENV_FILE", tmp_path / "absent.env")
    with pytest.raises(AuthError, match="ANTHROPIC_API_KEY"):
        get_client("a")
    with pytest.raises(AuthError, match="MY_GATEWAY_KEY"):
        get_client("b")
    monkeypatch.setenv("ANTHROPIC_API_KEY", "k1")
    monkeypatch.setenv("MY_GATEWAY_KEY", "k2")
    a, b = get_client("a"), get_client("b")
    assert (a.provider, a.model, a._sdk.api_key) == ("anthropic", "some-model", "k1")
    assert (b.provider, b._sdk.api_key) == ("openai", "k2") and str(b._sdk.base_url).startswith("http://localhost:9/v1")


def test_dotenv_file_is_loaded_but_shell_wins(tmp_path, monkeypatch):
    env = tmp_path / ".env"
    env.write_text("# comment\nexport FROM_FILE=\"file-value\"\nBOTH=file\nEMPTY=\n", encoding="utf-8")
    monkeypatch.delenv("FROM_FILE", raising=False)
    monkeypatch.setenv("BOTH", "shell")
    registry.load_env_file(env)
    import os
    assert os.environ["FROM_FILE"] == "file-value" and os.environ["BOTH"] == "shell" and "EMPTY" not in os.environ
    monkeypatch.delenv("FROM_FILE")


def test_anthropic_temperature_warns(tmp_path, monkeypatch):
    write_config(tmp_path, monkeypatch, "profiles:\n  a: {provider: anthropic, model: m, temperature: 0}\n")
    with pytest.warns(UserWarning, match="does not accept temperature"):
        registry.get_config()


# --------------------------------------------------------------------------- no hardcoding outside llm/ and config/
FORBIDDEN = re.compile(
    r"claude-|gpt-|\bo[1-9]-|gemini|llama|mistral|"              # model names
    r"\b(anthropic|openai)\b|openai-responses|"                   # provider names
    r"AnthropicClient|OpenAIClient|OpenAIResponsesClient|client_from_spec|"  # bypassing profiles
    r"(ANTHROPIC|OPENAI)_API_KEY|sk-[A-Za-z0-9]", re.I)
GUARDED = ["agent", "tools", "evaluation", "evals", "main.py"]


def test_no_model_or_provider_names_outside_the_registry():
    offenders = []
    for target in GUARDED:
        path = CODE / target
        files = [path] if path.is_file() else sorted(path.rglob("*.py")) if path.exists() else []
        for f in files:
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if FORBIDDEN.search(line):
                    offenders.append(f"{f.relative_to(CODE)}:{n}: {line.strip()}")
    assert not offenders, "use get_client('<profile>') instead:\n" + "\n".join(offenders)
