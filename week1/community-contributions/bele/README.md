# Belema — Week 1 Community Contribution

Week 1 lab work: website scraping helpers plus Day 1 / Day 2 notebooks for summarizing pages with LLMs.

## What's here

| File | Purpose |
| --- | --- |
| `scraper.py` | Simple scraper with `requests` + BeautifulSoup. Good for static HTML pages. |
| `playwriter_scraper.py` | Playwright scraper that opens a real browser, waits for JavaScript to run, then extracts text. Useful for sites like openai.com. |
| `bele_day1.ipynb` | Day 1 website summarizer using the Playwright scraper. |
| `bele_day2.ipynb` | Day 2 Chat Completions / OpenAI client notes, plus a homework summarizer using `scraper.py`. |

## Scrapers at a glance

- **`scraper.py`**
  - `fetch_website_contents(url)` → title + visible text (truncated to 2,000 characters)
  - `fetch_website_links(url)` → list of links on the page
- **`playwriter_scraper.py`**
  - `fetch_rendered_html(url)` → full HTML after JS rendering (async)
  - `fetch_website_contents(url)` → title + visible text from the rendered page (async, truncated to 2,000 characters)

Use `scraper.py` for simple sites. Switch to `playwriter_scraper.py` when the page is mostly empty without JavaScript.

## Setup

From the repo root (with the course `.venv` active):

```bash
# already covered by the course env for the simple scraper
# requests + beautifulsoup4

# needed only for playwriter_scraper.py
uv add playwright
playwright install chromium
```

Also set `OPENAI_API_KEY` in the project `.env` (same as the rest of the course).

## Run the notebooks

1. Open `bele_day1.ipynb` or `bele_day2.ipynb` in Cursor / Jupyter.
2. Select the course `.venv` kernel.
3. Run the cells top to bottom.

For Day 1, the Playwright helper is async, so call it with `await`:

```python
from playwriter_scraper import fetch_website_contents

text = await fetch_website_contents("https://example.com")
```

## Notes

- Playwright is **not** added to the course `pyproject.toml` / `uv.lock` on purpose. Install it locally if you want the JS scraper.
- Content is truncated to keep LLM prompts small and cheap.
- Be polite when scraping: respect site terms and don't hammer endpoints.
