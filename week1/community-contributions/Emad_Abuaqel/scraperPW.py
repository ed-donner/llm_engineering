import sys
import asyncio
from playwright.async_api import async_playwright


async def _fetch_playwright(url: str, timeout: int = 30000) -> str:
    # Launch Chrome while hiding automation flags from bot-detection systems
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            channel="chrome",
            args=["--disable-blink-features=AutomationControlled"],
            ignore_default_args=["--enable-automation"],
        )
        try:
            page = await browser.new_page()
            await page.goto(url, wait_until="domcontentloaded", timeout=timeout)

            # Wait until real visible text renders inside the body
            try:
                await page.wait_for_function(
                    "document.body && document.body.innerText.trim().length > 50",
                    timeout=15000,
                )
            except Exception:
                pass

            text_content = await page.locator("body").inner_text()

            # Return page title for debugging if the body text is still empty
            if not text_content.strip():
                title = await page.title()
                return f"[EMPTY BODY] Page title: {title}"

            return text_content
        finally:
            await browser.close()


def _run_in_thread(url: str, timeout: int) -> str:
    # Pass ProactorEventLoop via loop_factory on Windows (replaces deprecated set_event_loop_policy)
    if sys.platform == "win32":
        return asyncio.run(
            _fetch_playwright(url, timeout),
            loop_factory=asyncio.ProactorEventLoop,
        )
    return asyncio.run(_fetch_playwright(url, timeout))


async def get_clean_text(url: str, name: str, timeout: int = 30000) -> dict:
    # Run the browser task in a separate thread to avoid Jupyter event loop conflicts
    loop = asyncio.get_running_loop()
    text = await loop.run_in_executor(None, _run_in_thread, url, timeout)

    # Normalize whitespace and strip unwanted phrases
    text = " ".join(text.split())
    if "(opens in a new window)" in text:
        text = text.replace("(opens in a new window)", "")

    return {"content": text, "name": name}