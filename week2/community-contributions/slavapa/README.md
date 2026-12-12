# slavapa — Week 2 community contributions

## Day 1 — Multi-bot conversations

`day1_multi_bot_chat.ipynb` — exercises from `week2/day1.ipynb`:

1. **2-way chat** (GPT optimist vs Claude pessimist) with debug prints of the stitched `messages` list
2. **3-way chat** (GPT + Claude + Gemini) using one system prompt + one user prompt that embeds the full transcript
3. **Bonus:** same 3-way pattern with Charlie on local Ollama (`llama3.2`)

Theme: whether AI can help teach Kabbalah (kabbalahmedia.info / michaellaitman.com).

### Setup

`.env` needs:

```
OPENAI_API_KEY=...
ANTHROPIC_API_KEY=...
GOOGLE_API_KEY=...
```

Optional Ollama bonus:

```bash
ollama pull llama3.2
```

Confirm [http://localhost:11434/](http://localhost:11434/) shows Ollama running.

Select the `.venv (Python 3.12.x)` Jupyter kernel.

## Day 4 — Airline assistant + set price tool

`day4_set_ticket_price.ipynb` — exercise from `week2/day4.ipynb`:

1. SQLite-backed `get_ticket_price` / `set_ticket_price`
2. Both exposed as OpenAI tools (JSON schemas)
3. Multi-round tool loop with name→function dispatch (no `if` chain)

Creates local `prices.db` next to the notebook (gitignored via `week2/**/prices.db`).

### Setup

`.env` needs:

```
OPENAI_API_KEY=...
```

Optional Ollama: uncomment the Ollama lines in the init cell (`llama3.2`).
