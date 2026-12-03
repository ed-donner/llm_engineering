from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup


def fetch_website_contents(url, max_chars=2000):
    options = Options()
    options.add_argument("--headless=new")      # run without opening a window
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)
    try:
        driver.get(url)
        # wait up to 10s for the body to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        html = driver.page_source
    finally:
        driver.quit()   # always close the browser, even on errors

        soup = BeautifulSoup(html, "html.parser")

    title = soup.title.string.strip() if soup.title and soup.title.string else "MISSING"
    meta_desc = soup.find("meta", attrs={"name": "description"})
    meta_desc = meta_desc["content"] if meta_desc and meta_desc.get("content") else "MISSING"

    headings = [
        f"{h.name.upper()}: {h.get_text(strip=True)}"
        for h in soup.find_all(["h1", "h2", "h3"])
    ]

    images = soup.find_all("img")
    alts = [f"- {img.get('src', '')[:60]} | alt: {img.get('alt') or 'MISSING'}" for img in images]

    links = soup.find_all("a", href=True)

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()
    text = soup.body.get_text(separator="\n", strip=True) if soup.body else ""

    report = f"""TITLE: {title} ({len(title)} chars)
META DESCRIPTION: {meta_desc} ({len(meta_desc)} chars)

HEADINGS:
{chr(10).join(headings) or "None found"}

IMAGES ({len(images)} total):
{chr(10).join(alts[:20]) or "None found"}

LINKS: {len(links)} total

PAGE TEXT:
{text}
"""
    return report[:max_chars]