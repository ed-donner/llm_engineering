"""Live checks against the Ollama server on your Mac.

Each test covers one API feature Ed's notebooks rely on, so a failure tells you
which week will break before you start it.

Run (Ollama app open, models pulled):
    uv run pytest tests/test_live_ollama.py -v              # everything except slow
    uv run pytest tests/test_live_ollama.py -v --run-slow   # adds image generation + "high" thinking

Every test skips itself when Ollama is not reachable.
"""

from __future__ import annotations

import base64
import json
import platform

import httpx
import pytest
from pydantic import BaseModel

import llm_config as cfg

pytestmark = pytest.mark.live


def _tags() -> set[str]:
    try:
        response = httpx.get(f"{cfg.ollama_url()}/api/tags", timeout=3)
        response.raise_for_status()
    except httpx.HTTPError:
        return set()
    names = {m["name"] for m in response.json().get("models", [])}
    return names | {n.removesuffix(":latest") for n in names}


TAGS = _tags()
if not TAGS:
    pytest.skip(
        f"Ollama is not reachable at {cfg.ollama_url()}", allow_module_level=True
    )

CHAT = cfg.local_chat_model()
EMBED = cfg.local_embed_model()
IMAGE = cfg.local_image_model()
KNOWN_EMBED_SIZES = {"bge-m3": 1024, "mxbai-embed-large": 1024, "nomic-embed-text": 768}


@pytest.fixture(scope="module")
def client():
    return cfg.local_client(timeout=900)


def _ask(client, prompt: str, level: str = "none", **extra):
    return client.chat.completions.create(
        model=CHAT,
        reasoning_effort=level,
        messages=[{"role": "user", "content": prompt}],
        **extra,
    )


# ---------------------------------------------------------------- setup


def test_chat_model_is_pulled():
    how = (
        "ollama create inkling-course -f inkling-course.Modelfile"
        if CHAT == "inkling-course"
        else f"ollama pull {CHAT}"
    )
    assert CHAT in TAGS, f"Run: {how}"


def test_embedding_model_is_pulled():
    assert EMBED in TAGS, f"Run: ollama pull {EMBED}"


def test_context_window_fits_the_course(client):
    """Ollama picks 4k/32k/256k from free memory; 256k wastes RAM, 4k truncates RAG prompts."""
    _ask(client, "Say ok.")
    loaded = (
        httpx.get(f"{cfg.ollama_url()}/api/ps", timeout=10).json().get("models", [])
    )
    model = next((m for m in loaded if m["name"].removesuffix(":latest") == CHAT), None)
    if model is None or "context_length" not in model:
        pytest.skip(
            "This Ollama version does not report context_length; check `ollama ps`"
        )
    assert 8_192 <= model["context_length"] <= 65_536, (
        f"Context is {model['context_length']}; use the 32k alias "
        "(LOCAL_CHAT_MODEL=inkling-course, built from inkling-course.Modelfile)"
    )


# ---------------------------------------------------------------- Weeks 1-2: chat


def test_reply_is_not_empty(client):
    """Catches the hf.co GGUF bug where every reply is ''."""
    reply = (
        _ask(client, "Reply with exactly one word: ready").choices[0].message.content
    )
    assert reply and reply.strip(), (
        "Empty reply: you are probably on an hf.co GGUF import"
    )


@pytest.mark.parametrize("level", ["none", "minimal", "low", "medium"])
def test_every_level_ed_uses_is_accepted(client, level):
    reply = (
        _ask(client, "What is 6 x 7? Answer with the number only.", level)
        .choices[0]
        .message.content
    )
    assert "42" in reply
    assert "<|" not in reply, (
        "Special tokens leaked into the answer: thinking is not being parsed"
    )


@pytest.mark.slow
def test_high_level_is_accepted(client):
    reply = (
        _ask(client, "What is 6 x 7? Answer with the number only.", "high")
        .choices[0]
        .message.content
    )
    assert "42" in reply


def test_streaming_yields_text(client):
    stream = client.chat.completions.create(
        model=CHAT,
        reasoning_effort="none",
        stream=True,
        messages=[
            {"role": "user", "content": "Count from 1 to 5, separated by spaces."}
        ],
    )
    text = "".join(
        chunk.choices[0].delta.content or "" for chunk in stream if chunk.choices
    )
    assert "3" in text


# ---------------------------------------------------------------- Week 1 Day 5: JSON mode


def test_json_mode_returns_parseable_json(client):
    reply = (
        _ask(
            client,
            'Return JSON with key "links" holding a list of two made-up URLs.',
            "low",
            response_format={"type": "json_object"},
        )
        .choices[0]
        .message.content
    )
    assert isinstance(json.loads(reply)["links"], list)


# ---------------------------------------------------------------- Weeks 5 + 8: structured outputs


class Capital(BaseModel):
    country: str
    capital: str


def test_structured_output_parse(client):
    result = client.chat.completions.parse(
        model=CHAT,
        reasoning_effort="low",
        response_format=Capital,
        messages=[{"role": "user", "content": "What is the capital of France?"}],
    )
    parsed = result.choices[0].message.parsed
    assert parsed is not None and parsed.capital.lower() == "paris"


# ---------------------------------------------------------------- Weeks 2 + 8: tools

TICKET_TOOL = {
    "type": "function",
    "function": {
        "name": "get_ticket_price",
        "description": "Get the price of a return ticket to the destination city.",
        "parameters": {
            "type": "object",
            "properties": {"destination_city": {"type": "string"}},
            "required": ["destination_city"],
            "additionalProperties": False,
        },
    },
}


def test_tool_call_is_returned(client):
    response = _ask(
        client, "How much is a ticket to Tokyo?", "none", tools=[TICKET_TOOL]
    )
    choice = response.choices[0]
    assert choice.finish_reason == "tool_calls", (
        "Model answered in text instead of calling the tool"
    )
    call = choice.message.tool_calls[0]
    assert call.function.name == "get_ticket_price"
    assert "tokyo" in json.loads(call.function.arguments)["destination_city"].lower()


# ---------------------------------------------------------------- Weeks 5-8: LiteLLM


def test_litellm_route_keeps_cost_numeric():
    from litellm import completion

    response = completion(
        messages=[{"role": "user", "content": "Say ok."}],
        **cfg.local_litellm_args("none"),
    )
    assert response.choices[0].message.content
    assert response._hidden_params["response_cost"] == 0.0


# ---------------------------------------------------------------- Weeks 5 + 8: embeddings


def test_embeddings_have_expected_size(client):
    result = client.embeddings.create(
        model=EMBED, input=["refund policy", "office locations"]
    )
    sizes = {len(item.embedding) for item in result.data}
    assert len(result.data) == 2 and len(sizes) == 1, f"Mixed vector sizes {sizes}"
    expected = KNOWN_EMBED_SIZES.get(EMBED.split(":")[0])
    if expected:
        assert sizes == {expected}, f"{EMBED} should give {expected}, got {sizes}"


# ---------------------------------------------------------------- Week 2 Day 5: images + speech


@pytest.mark.slow
def test_image_generation(client):
    if IMAGE not in TAGS:
        pytest.skip(f"Run: ollama pull {IMAGE}")
    result = client.images.generate(
        model=IMAGE, prompt="a red apple on a desk", size="512x512", n=1
    )
    png = base64.b64decode(result.data[0].b64_json)
    assert png[:4] == b"\x89PNG"


@pytest.mark.skipif(platform.system() != "Darwin", reason="local speech runs on macOS")
def test_local_speech_is_wav():
    audio = cfg.local_speech("Hello from Inkling.")
    assert audio[:4] == b"RIFF" and len(audio) > 10_000
