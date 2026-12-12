"""Shared test setup: make code/ importable and forbid any real network access."""
import socket
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class NetworkBlocked(RuntimeError):
    pass


@pytest.fixture(autouse=True)
def no_network(request, monkeypatch):
    """Any attempt to open a socket fails the test: proves no API is ever called.
    Tests marked @pytest.mark.integration are exempt (they call the real API on purpose)."""
    if request.node.get_closest_marker("integration"):
        return
    def guard(*_a, **_kw):
        raise NetworkBlocked("Tests must not touch the network")
    monkeypatch.setattr(socket.socket, "connect", guard)
    monkeypatch.setattr(socket, "create_connection", guard)
    monkeypatch.setattr(socket, "getaddrinfo", guard)


@pytest.fixture(autouse=True)
def fresh_registry():
    """Each test sees models.yaml / LLM_CONFIG as they are now, not a cached copy."""
    from llm import registry
    registry.reset()
    yield
    registry.reset()
