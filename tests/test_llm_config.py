"""Unit tests for llm_config: no real Ollama or API key needed.

Run:  uv run pytest tests/test_llm_config.py
"""

from __future__ import annotations

import base64
from pathlib import Path
from types import SimpleNamespace

import pytest
from openai import OpenAI

import llm_config as cfg

# ---------------------------------------------------------------- the switch


@pytest.mark.parametrize("value", ["1", "true", "YES", " on "])
def test_use_local_true_values(monkeypatch, value):
    monkeypatch.setenv("USE_LOCAL", value)
    assert cfg.use_local() is True


@pytest.mark.parametrize("value", ["0", "false", "", "no"])
def test_use_local_false_values(monkeypatch, value):
    monkeypatch.setenv("USE_LOCAL", value)
    assert cfg.use_local() is False


def test_load_env_reads_the_file_it_is_given(tmp_path, monkeypatch):
    monkeypatch.setenv("USE_LOCAL", "0")  # restored after the test
    monkeypatch.setenv("LOCAL_CHAT_MODEL", "before")
    env = tmp_path / ".env"
    env.write_text("USE_LOCAL=1\nLOCAL_CHAT_MODEL=from-root-env\n")
    assert cfg.load_env(env) is True
    assert cfg.use_local() is True
    assert cfg.local_chat_model() == "from-root-env"


def test_env_file_is_next_to_llm_config():
    assert cfg.ENV_FILE == Path(cfg.__file__).resolve().parent / ".env"


def test_cloud_mode_returns_eds_names_unchanged(cloud_mode):
    assert cfg.chat_model("gpt-6-luna") == "gpt-6-luna"
    assert cfg.embedding_model("text-embedding-3-large") == "text-embedding-3-large"
    assert cfg.vector_db_name("vector_db") == "vector_db"


def test_local_mode_swaps_names(fake_ollama):
    assert cfg.chat_model("gpt-6-luna") == "inkling-2-mini"
    assert cfg.embedding_model() == "bge-m3"
    assert cfg.vector_db_name("vector_db") == "vector_db_local"


def test_cloud_client_is_passed_through(cloud_mode):
    mine = OpenAI(api_key="sk-other")
    assert cfg.chat_client(mine) is mine


def test_local_client_points_at_ollama_v1(fake_ollama):
    assert str(cfg.chat_client().base_url).rstrip("/") == f"{fake_ollama.url}/v1"


# ---------------------------------------------------------------- thinking levels


def test_effort_cloud_passes_through_including_none(cloud_mode):
    assert cfg.effort("none") == "none"
    assert cfg.effort(None) is None


def test_effort_local_keeps_eds_level(fake_ollama):
    for level in ("none", "minimal", "low", "medium", "high"):
        assert cfg.effort(level) == level


def test_effort_local_defaults_to_low_not_inklings_high(fake_ollama):
    assert cfg.effort(None) == "low"


def test_effort_local_default_comes_from_env(fake_ollama, monkeypatch):
    monkeypatch.setenv("LOCAL_DEFAULT_EFFORT", "minimal")
    assert cfg.effort(None) == "minimal"


def test_effort_rejects_unknown_level(fake_ollama):
    with pytest.raises(ValueError, match="Unknown thinking level"):
        cfg.effort("extreme")


def test_openai_sdk_sends_level_to_ollama(fake_ollama):
    client = cfg.chat_client()
    client.chat.completions.create(
        model=cfg.chat_model("gpt-6-luna"),
        reasoning_effort=cfg.effort("minimal"),
        messages=[{"role": "user", "content": "hi"}],
    )
    body = fake_ollama.last("/v1/chat/completions")
    assert body["model"] == "inkling-2-mini"
    assert body["reasoning_effort"] == "minimal"


def test_effort_kwargs_cloud_adds_nothing_when_ed_sets_nothing(cloud_mode):
    assert cfg.effort_kwargs() == {}
    assert cfg.effort_kwargs("none") == {"reasoning_effort": "none"}


def test_effort_kwargs_local_adds_default_level(fake_ollama):
    assert cfg.effort_kwargs() == {"reasoning_effort": "low"}


# ---------------------------------------------------------------- LiteLLM


def test_litellm_args_cloud_matches_eds_extra_body_style(cloud_mode):
    assert cfg.litellm_args("openai/gpt-6-luna") == {"model": "openai/gpt-6-luna"}
    assert cfg.litellm_args("openai/gpt-6-luna", "none") == {
        "model": "openai/gpt-6-luna",
        "extra_body": {"reasoning_effort": "none"},
    }


def test_litellm_args_local_uses_ollama_chat_and_exact_level(fake_ollama):
    args = cfg.litellm_args("openai/gpt-6-luna", "low")
    assert args == {
        "model": "ollama_chat/inkling-2-mini",
        "api_base": fake_ollama.url,
        "think": "low",
        "input_cost_per_token": 0.0,
        "output_cost_per_token": 0.0,
    }


def test_litellm_local_request_keeps_level_and_reports_zero_cost(fake_ollama):
    from litellm import completion

    response = completion(
        messages=[{"role": "user", "content": "hi"}], **cfg.litellm_args("x", "low")
    )
    body = fake_ollama.last("/api/chat")
    assert body["think"] == "low"  # not collapsed to True
    assert (
        response._hidden_params["response_cost"] == 0.0
    )  # Ed's cost prints need a number


def test_local_litellm_args_ignores_switch(cloud_mode, monkeypatch):
    monkeypatch.setenv("OLLAMA_URL", "http://localhost:11434")
    args = cfg.local_litellm_args("none")
    assert args["model"] == "ollama_chat/inkling-2-mini"
    assert args["think"] == "none"


# ---------------------------------------------------------------- embeddings and LangChain


def test_embeddings_go_to_ollama(fake_ollama):
    client = cfg.chat_client()
    result = client.embeddings.create(model=cfg.embedding_model(), input=["a", "b"])
    assert len(result.data) == 2
    assert fake_ollama.last("/v1/embeddings")["model"] == "bge-m3"


def test_langchain_embeddings_local(fake_ollama):
    vectors = cfg.langchain_embeddings().embed_documents(["chunk one", "chunk two"])
    assert len(vectors) == 2
    assert fake_ollama.last("/api/embed")["model"] == "bge-m3"


def test_langchain_chat_local_sends_level(fake_ollama):
    llm = cfg.langchain_chat("gpt-6-luna")
    assert llm.invoke("hi").content == "ok"
    body = fake_ollama.last("/v1/chat/completions")
    assert body["model"] == "inkling-2-mini"
    assert body["reasoning_effort"] == "low"


# ---------------------------------------------------------------- speech


def test_kokoro_cli_call(monkeypatch, tmp_path):
    cli = tmp_path / "mlx_audio.tts.generate"
    cli.write_text("")
    monkeypatch.setenv("LOCAL_TTS_CLI", str(cli))
    seen = {}

    def fake_run(args, check, capture_output):
        seen["args"] = args
        out = Path(args[args.index("--output_path") + 1]) / "speech.wav"
        out.write_bytes(b"RIFF-kokoro")

    monkeypatch.setattr(cfg.subprocess, "run", fake_run)
    assert cfg._speak_kokoro("hello", "am_michael") == b"RIFF-kokoro"
    args = seen["args"]
    assert args[0] == str(cli)
    assert args[args.index("--voice") + 1] == "am_michael"
    assert args[args.index("--audio_format") + 1] == "wav"
    assert "--join_audio" in args


def test_kokoro_missing_cli_raises_with_install_hint(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCAL_TTS_CLI", str(tmp_path / "nope"))
    monkeypatch.setattr(cfg.shutil, "which", lambda name: None)
    monkeypatch.setattr(cfg.Path, "home", lambda: tmp_path)
    with pytest.raises(FileNotFoundError, match="uv tool install mlx-audio"):
        cfg._speak_kokoro("hello", "am_michael")


def test_local_speech_falls_back_to_macos_say(monkeypatch):
    def no_kokoro(text, voice):
        raise FileNotFoundError("mlx-audio CLI not found")

    monkeypatch.setattr(cfg, "_speak_kokoro", no_kokoro)
    monkeypatch.setattr(cfg.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cfg.shutil, "which", lambda name: "/usr/bin/say")
    monkeypatch.setattr(cfg, "_speak_macos_say", lambda text: b"RIFF-from-say")
    with pytest.warns(UserWarning, match="using macOS say"):
        assert cfg.local_speech("hello") == b"RIFF-from-say"


def test_local_speech_falls_back_on_any_kokoro_error(monkeypatch):
    def broken_kokoro(text, voice):
        raise RuntimeError("espeak not found")

    monkeypatch.setattr(cfg, "_speak_kokoro", broken_kokoro)
    monkeypatch.setattr(cfg.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cfg.shutil, "which", lambda name: "/usr/bin/say")
    monkeypatch.setattr(cfg, "_speak_macos_say", lambda text: b"RIFF-from-say")
    with pytest.warns(UserWarning, match="espeak not found"):
        assert cfg.local_speech("hello") == b"RIFF-from-say"


def test_local_speech_explains_missing_tts_off_mac(monkeypatch):
    def no_kokoro(text, voice):
        raise FileNotFoundError("mlx-audio CLI not found")

    monkeypatch.setattr(cfg, "_speak_kokoro", no_kokoro)
    monkeypatch.setattr(cfg.platform, "system", lambda: "Linux")
    with pytest.raises(RuntimeError, match="uv tool install mlx-audio"):
        cfg.local_speech("hello")


def test_talker_local_uses_local_speech(fake_ollama, monkeypatch):
    monkeypatch.setattr(cfg, "local_speech", lambda text: b"RIFF-local")
    assert cfg.talker("hello") == b"RIFF-local"


def test_langchain_chat_cloud_keeps_eds_level(cloud_mode):
    llm = cfg.langchain_chat("gpt-6-luna", level="none")
    assert llm.model_name == "gpt-6-luna"
    assert llm.reasoning_effort == "none"


# ---------------------------------------------------------------- images


def test_local_image_cli_call(fake_ollama, monkeypatch, tmp_path):
    cli = tmp_path / "mflux-generate-z-image-turbo"
    cli.write_text("")
    monkeypatch.setenv("LOCAL_IMAGE_CLI", str(cli))
    seen = {}

    def fake_run(args, check, capture_output):
        seen["args"] = args
        Path(args[args.index("--output") + 1]).write_bytes(b"\x89PNG-local")

    monkeypatch.setattr(cfg.subprocess, "run", fake_run)
    assert cfg.image_png("a pop-art city", size="512x768") == b"\x89PNG-local"
    args = seen["args"]
    assert args[0] == str(cli)
    assert args[args.index("--width") + 1] == "512"
    assert args[args.index("--height") + 1] == "768"
    assert args[args.index("--steps") + 1] == "4"


def test_local_image_missing_cli_raises_with_install_hint(
    fake_ollama, monkeypatch, tmp_path
):
    monkeypatch.setenv("LOCAL_IMAGE_CLI", str(tmp_path / "nope"))
    monkeypatch.setattr(cfg.shutil, "which", lambda name: None)
    monkeypatch.setattr(cfg.Path, "home", lambda: tmp_path)
    with pytest.raises(FileNotFoundError, match="uv tool install mflux"):
        cfg.image_png("anything")


def test_image_png_cloud_decodes_eds_b64(cloud_mode):
    png = b"\x89PNG-cloud"
    calls = {}

    def generate(**kwargs):
        calls.update(kwargs)
        return SimpleNamespace(
            data=[SimpleNamespace(b64_json=base64.b64encode(png).decode())]
        )

    client = SimpleNamespace(images=SimpleNamespace(generate=generate))
    assert cfg.image_png("a city", cloud_client=client) == png
    assert calls["model"] == "gpt-image-1-mini" and calls["size"] == "1024x1024"
