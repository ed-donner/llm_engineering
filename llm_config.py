"""One switch between Ed Donner's cloud models and local models served by Ollama.

Put this file in the root of the course repo (next to pyproject.toml) and set
USE_LOCAL=1 in .env to send chat, embeddings, images and speech to your Mac.
With USE_LOCAL=0 (or unset) every helper returns exactly what Ed's code used.

In a notebook or a weekN/*.py file:

    import sys; sys.path.append("..")   # notebooks run inside week1/, week2/, ...
    import llm_config as cfg

    openai = cfg.chat_client()
    MODEL = cfg.chat_model("gpt-6-luna")
    openai.chat.completions.create(model=MODEL, reasoning_effort=cfg.effort("none"), messages=...)
"""

from __future__ import annotations

import base64
import os
import platform
import shutil
import subprocess
import tempfile
import warnings
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

ENV_FILE = Path(__file__).resolve().with_name(".env")


def load_env(path: Path = ENV_FILE) -> bool:
    """Load the repo-root .env (the one next to this file).

    python-dotenv's default search stops at the first .env above the current folder,
    so a stray week1/.env would hide the repo-root settings from every week1 notebook.
    """
    return load_dotenv(path, override=True)


load_env()

# Thinking levels Inkling 2 Mini accepts. Ed's notebooks use none/minimal/low/medium/high.
INKLING_LEVELS = ("none", "minimal", "low", "medium", "high", "xhigh", "max")


def _env(name: str, default: str) -> str:
    return os.getenv(name, default).strip() or default


def ollama_url() -> str:
    """Base URL of the Ollama server, without a trailing slash or /v1."""
    return _env("OLLAMA_URL", "http://localhost:11434").rstrip("/")


def local_chat_model() -> str:
    return _env("LOCAL_CHAT_MODEL", "inkling-2-mini")


def local_embed_model() -> str:
    return _env("LOCAL_EMBED_MODEL", "bge-m3")


def default_level() -> str:
    level = _env("LOCAL_DEFAULT_EFFORT", "low")
    _check_level(level)
    return level


def use_local() -> bool:
    """True when .env (or the shell) sets USE_LOCAL to 1/true/yes/on."""
    return os.getenv("USE_LOCAL", "0").strip().lower() in {"1", "true", "yes", "on"}


def _check_level(level: str) -> None:
    if level not in INKLING_LEVELS:
        raise ValueError(
            f"Unknown thinking level {level!r}; use one of {INKLING_LEVELS}"
        )


# ---------------------------------------------------------------- chat (OpenAI SDK)


def local_client(timeout: float = 600.0) -> OpenAI:
    """OpenAI SDK client pointed at Ollama, whatever USE_LOCAL says (for contestants)."""
    return OpenAI(base_url=f"{ollama_url()}/v1", api_key="ollama", timeout=timeout)


def chat_client(cloud_client: OpenAI | None = None) -> OpenAI:
    """Ollama client when USE_LOCAL=1, otherwise Ed's client (default: OpenAI())."""
    if use_local():
        return local_client()
    return cloud_client if cloud_client is not None else OpenAI()


def chat_model(cloud_model: str) -> str:
    """Local chat model name when USE_LOCAL=1, otherwise Ed's model name unchanged."""
    return local_chat_model() if use_local() else cloud_model


def effort(level: str | None = None) -> str | None:
    """Value for reasoning_effort=.

    Cloud: returns Ed's level unchanged (None stays None).
    Local: keeps Ed's level; when a call gives none, uses LOCAL_DEFAULT_EFFORT ("low"),
    because Inkling otherwise thinks at "high" on every call.
    """
    if not use_local():
        return level
    if level is None:
        return default_level()
    _check_level(level)
    return level


def effort_kwargs(level: str | None = None) -> dict[str, str]:
    """For calls where Ed sets no reasoning_effort: adds one locally, adds nothing in the cloud.

    client.chat.completions.create(model=..., messages=..., **effort_kwargs())
    """
    value = effort(level)
    return {} if value is None else {"reasoning_effort": value}


# ---------------------------------------------------------------- LiteLLM


def local_litellm_args(level: str | None = None) -> dict[str, Any]:
    """LiteLLM kwargs that always target Ollama.

    Uses the ollama_chat/ route: the old ollama/ route sends a flat "### User:" prompt
    with no chat template. think= carries the exact level; LiteLLM's own
    reasoning_effort mapping collapses every level except "none" to think=True.
    The zero prices make response_cost 0.0 instead of None (LiteLLM 1.79 has no
    price for local models), so Ed's `response_cost * 100` prints don't crash.
    """
    level = level if level is not None else default_level()
    _check_level(level)
    return {
        "model": f"ollama_chat/{local_chat_model()}",
        "api_base": ollama_url(),
        "think": level,
        "input_cost_per_token": 0.0,
        "output_cost_per_token": 0.0,
    }


def litellm_args(cloud_model: str, level: str | None = None) -> dict[str, Any]:
    """Spread into litellm.completion(messages=..., **litellm_args("openai/gpt-6-luna", "low")).

    Cloud: the level goes in extra_body, as in Ed's Week 5/6 code, so LiteLLM does not
    reject reasoning_effort for models it has no metadata for.
    """
    if use_local():
        return local_litellm_args(level)
    args: dict[str, Any] = {"model": cloud_model}
    if level is not None:
        args["extra_body"] = {"reasoning_effort": level}
    return args


# ---------------------------------------------------------------- embeddings


def embedding_model(cloud_model: str = "text-embedding-3-large") -> str:
    """For chat_client().embeddings.create(model=embedding_model(...), input=...)."""
    return local_embed_model() if use_local() else cloud_model


def langchain_embeddings(cloud_model: str = "text-embedding-3-large"):
    """LangChain embeddings object for Week 5 (OllamaEmbeddings locally)."""
    if use_local():
        from langchain_ollama import OllamaEmbeddings

        return OllamaEmbeddings(model=local_embed_model(), base_url=ollama_url())
    from langchain_openai import OpenAIEmbeddings

    return OpenAIEmbeddings(model=cloud_model)


def langchain_chat(cloud_model: str, temperature: float = 0, level: str | None = None):
    """LangChain chat model for Week 5 (ChatOpenAI pointed at Ollama locally)."""
    from langchain_openai import ChatOpenAI

    if use_local():
        return ChatOpenAI(
            model=local_chat_model(),
            base_url=f"{ollama_url()}/v1",
            api_key="ollama",
            temperature=temperature,
            reasoning_effort=effort(level),
        )
    return ChatOpenAI(
        model=cloud_model, temperature=temperature, **effort_kwargs(level)
    )


def vector_db_name(cloud_name: str) -> str:
    """Separate Chroma folder for local embeddings (bge-m3: 1024 dimensions vs OpenAI's 3072).

    Mixing the two in one folder raises a dimension error; a separate folder means
    nothing has to be deleted when you switch back and forth.
    """
    return f"{cloud_name}_local" if use_local() else cloud_name


# ---------------------------------------------------------------- images and speech (Week 2 Day 5)


IMAGE_INSTALL = "uv tool install mflux"


def _image_cli() -> str | None:
    """mflux's Z-Image Turbo CLI, installed as a uv tool (Ollama dropped image generation in v0.32.6)."""
    candidates = [
        os.getenv("LOCAL_IMAGE_CLI", ""),
        shutil.which("mflux-generate-z-image-turbo") or "",
        str(Path.home() / ".local" / "bin" / "mflux-generate-z-image-turbo"),
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def local_image_png(prompt: str, size: str = "1024x1024") -> bytes:
    """Z-Image Turbo (Apache 2.0) on Apple Silicon through mflux; returns PNG bytes."""
    cli = _image_cli()
    if cli is None:
        raise FileNotFoundError(
            f"mflux CLI not found; install it with: {IMAGE_INSTALL}"
        )
    width, height = (int(n) for n in size.lower().split("x"))
    with tempfile.TemporaryDirectory() as folder:
        out = Path(folder) / "image.png"
        subprocess.run(
            [
                cli,
                "--prompt",
                prompt,
                "--width",
                str(width),
                "--height",
                str(height),
                "--steps",
                _env("LOCAL_IMAGE_STEPS", "4"),
                "--quantize",
                _env("LOCAL_IMAGE_QUANTIZE", "8"),
                "--output",
                str(out),
            ],
            check=True,
            capture_output=True,
        )
        return out.read_bytes()


def image_png(
    prompt: str,
    size: str = "1024x1024",
    cloud_model: str = "gpt-image-1-mini",
    cloud_client: OpenAI | None = None,
) -> bytes:
    """Drop-in for Week 2 Day 5's image call: PNG bytes from Z-Image locally, Ed's model in the cloud."""
    if use_local():
        return local_image_png(prompt, size)
    client = cloud_client if cloud_client is not None else OpenAI()
    result = client.images.generate(model=cloud_model, prompt=prompt, size=size, n=1)
    return base64.b64decode(result.data[0].b64_json)


TTS_INSTALL = (
    'uv tool install mlx-audio --with "misaki[en]" --with "en_core_web_sm @ '
    "https://github.com/explosion/spacy-models/releases/download/"
    'en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"'
)


def _tts_cli() -> str | None:
    """mlx-audio's CLI, installed as a uv tool so its packages stay out of Ed's env.

    Notebooks started from an IDE often lack ~/.local/bin on PATH, so check it directly.
    """
    candidates = [
        os.getenv("LOCAL_TTS_CLI", ""),
        shutil.which("mlx_audio.tts.generate") or "",
        str(Path.home() / ".local" / "bin" / "mlx_audio.tts.generate"),
    ]
    return next((c for c in candidates if c and Path(c).exists()), None)


def _speak_kokoro(text: str, voice: str) -> bytes:
    """Kokoro-82M (Apache 2.0) through the mlx-audio CLI; returns 24 kHz mono WAV bytes."""
    cli = _tts_cli()
    if cli is None:
        raise FileNotFoundError(
            f"mlx-audio CLI not found; install it with: {TTS_INSTALL}"
        )
    with tempfile.TemporaryDirectory() as folder:
        subprocess.run(
            [
                cli,
                "--model",
                _env("LOCAL_TTS_MODEL", "mlx-community/Kokoro-82M-bf16"),
                "--text",
                text,
                "--voice",
                voice,
                "--lang_code",
                "a",
                "--output_path",
                folder,
                "--file_prefix",
                "speech",
                "--audio_format",
                "wav",
                "--join_audio",
            ],
            check=True,
            capture_output=True,
        )
        return (Path(folder) / "speech.wav").read_bytes()


def _speak_macos_say(text: str) -> bytes:
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "speech.wav"
        subprocess.run(
            [
                "say",
                "-o",
                str(path),
                "--file-format=WAVE",
                "--data-format=LEI16@24000",
                text,
            ],
            check=True,
        )
        return path.read_bytes()


def local_speech(text: str, voice: str | None = None) -> bytes:
    """Local text-to-speech as WAV bytes: Kokoro via the mlx-audio CLI, else macOS `say`.

    Any Kokoro failure (CLI missing, model download blocked, missing phoneme
    dependency) falls back to `say` with a warning, so the Gradio app keeps talking.
    """
    try:
        return _speak_kokoro(text, voice or _env("LOCAL_TTS_VOICE", "am_michael"))
    except Exception as error:  # any Kokoro problem -> fallback to say
        if platform.system() == "Darwin" and shutil.which("say"):
            warnings.warn(
                f"Kokoro unavailable ({error!r}); using macOS say", stacklevel=2
            )
            return _speak_macos_say(text)
        raise RuntimeError(f"No local TTS. On your Mac run: {TTS_INSTALL}") from error


def talker(
    message: str, voice: str = "onyx", cloud_client: OpenAI | None = None
) -> bytes:
    """Drop-in for Week 2 Day 5's talker(): MP3 from OpenAI in the cloud, WAV locally."""
    if use_local():
        return local_speech(message)
    client = cloud_client if cloud_client is not None else OpenAI()
    response = client.audio.speech.create(
        model="gpt-4o-mini-tts", voice=voice, input=message
    )
    return response.content
