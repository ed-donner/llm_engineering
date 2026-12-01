"""Day 2 homework: summarize a webpage with a local Ollama model.

Day 1 scrapes a URL and asks a frontier model for a short markdown summary.
This module keeps that scraper and those prompts, and sends the chat
completion to Ollama's OpenAI-compatible endpoint on this machine.

From the repo root:

    uv run week1/solution2.py
    uv run week1/solution2.py https://edwarddonner.com
"""

import sys
from pathlib import Path

import requests
from openai import OpenAI

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scraper import fetch_website_contents

OLLAMA_BASE_URL = "http://localhost:11434/v1"
MODEL = "llama3.2"
DEFAULT_URL = "https://edwarddonner.com"

system_prompt = """
You are an assistant that analyzes the contents of a website,
and provides a short summary, ignoring text that might be navigation related.
Respond in markdown. Do not wrap the markdown in a code block - respond just with the markdown.
"""

user_prompt_prefix = """
Here are the contents of a website.
Provide a short summary of this website in markdown.
If it includes news or announcements, then summarize these too.

"""


def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website},
    ]


def summarize(url, model=MODEL):
    """Fetch a page and summarize it with the local Ollama model."""
    website = fetch_website_contents(url)
    ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key="ollama")
    response = ollama.chat.completions.create(
        model=model,
        messages=messages_for(website),
    )
    return response.choices[0].message.content


def ensure_ollama():
    try:
        response = requests.get("http://localhost:11434", timeout=3)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(
            "Ollama is not running. Start it with `ollama serve`, "
            "then pull the model with `ollama pull llama3.2`."
        ) from exc


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    url = args[0] if args else DEFAULT_URL
    ensure_ollama()
    print(f"Summarizing {url} with {MODEL} via Ollama...\n")
    print(summarize(url))


if __name__ == "__main__":
    main()
