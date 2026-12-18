"""Shared pytest setup: markers, import path, and a fake Ollama server."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--run-slow", action="store_true", help="also run tests marked slow"
    )


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers", "live: talks to the real Ollama server on this machine"
    )
    config.addinivalue_line(
        "markers", "slow: takes more than a minute (image generation, high thinking)"
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    if config.getoption("--run-slow"):
        return
    skip_slow = pytest.mark.skip(reason="slow: add --run-slow to include")
    for item in items:
        if "slow" in item.keywords:
            item.add_marker(skip_slow)


@pytest.fixture
def fake_ollama(monkeypatch: pytest.MonkeyPatch):
    """A fake Ollama server; llm_config is pointed at it with USE_LOCAL=1."""
    from fake_ollama import FakeOllama  # imported here: sys.path is set up above

    with FakeOllama() as server:
        monkeypatch.setenv("USE_LOCAL", "1")
        monkeypatch.setenv("OLLAMA_URL", server.url)
        _use_default_model_settings(monkeypatch)
        yield server


@pytest.fixture
def cloud_mode(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("USE_LOCAL", "0")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-not-real")
    _use_default_model_settings(monkeypatch)


def _use_default_model_settings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Unit tests check the built-in defaults, not whatever your .env says."""
    for name in (
        "LOCAL_CHAT_MODEL",
        "LOCAL_EMBED_MODEL",
        "LOCAL_IMAGE_STEPS",
        "LOCAL_IMAGE_QUANTIZE",
        "LOCAL_DEFAULT_EFFORT",
    ):
        monkeypatch.delenv(name, raising=False)
