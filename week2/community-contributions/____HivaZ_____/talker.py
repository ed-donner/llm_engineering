
import base64
import tempfile
import requests


def talker(message, api_key, voice="Kore"):
    url = "https://generativelanguage.googleapis.com/v1beta/interactions"

    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json"
    }

    payload = {
        "model": "gemini-3.8-flash-tts",
        "input": [{
            "type": "user_input",
            "content": [{
                "type": "text",
                "text": message,
                "annotations": [{
                    "type": "speech_metadata",
                    "style": "warm, friendly and natural"
                }]
            }]
        }],
        "response_format": {
            "type": "audio"
        },
        "generation_config": {
            "speech_config": [
                {"voice": voice}
            ]
        }
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=120
    )

    response.raise_for_status()
    result = response.json()

    audio_data = None

    for step in result.get("steps", []):
        if step.get("type") == "model_output":
            for part in step.get("content", []):
                if part.get("type") == "audio":
                    audio_data = part.get("data")
                    break

    if not audio_data:
        raise ValueError("Gemini did not return audio data.")

    audio_bytes = base64.b64decode(audio_data)

    with tempfile.NamedTemporaryFile(
        suffix=".wav",
        delete=False
    ) as audio_file:
        audio_file.write(audio_bytes)
        return audio_file.name
