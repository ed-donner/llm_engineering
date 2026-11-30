# Week 1 Day 1: Rishavkumar11111

This contribution contains the customized Day 1 notebook and a scraper that supports both regular HTML pages and JavaScript-rendered pages through Playwright.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com/) running locally with the `qwen3.5:9b-mtp-nvfp4` model available

## Setup

From this directory, install the Python dependencies and Playwright's Chromium browser:

```bash
uv sync
uv run playwright install chromium
uv run python -m ipykernel install --user --name rishavkumar11111 --display-name "Python (rishavkumar11111)"
```

If the model is not already available in Ollama, download it with:

```bash
ollama pull qwen3.5:9b-mtp-nvfp4
```

Open this contribution directory as the VS Code workspace, then open `day1.ipynb` and select `Python (rishavkumar11111)` in the kernel picker. If it does not appear immediately, run **Developer: Reload Window** from the Command Palette, then choose **Select Kernel** → **Jupyter Kernel**. Opening the contribution directory ensures the notebook can import its sibling `scraper.py`. The notebook connects to local Ollama at `http://localhost:11434/v1`; it does not need a hosted OpenAI API key. Start Ollama before running the model cells.

The Playwright scraper cell uses top-level `await`, which works in a Jupyter notebook. It launches Chromium in headless mode and fetches the JavaScript-rendered content from OpenAI's website.
