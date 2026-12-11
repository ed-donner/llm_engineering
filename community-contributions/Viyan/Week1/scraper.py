from bs4 import BeautifulSoup
from bs4.builder._lxml import LXMLTreeBuilderForXML
import requests


# Standard headers to fetch a website
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}


def fetch_website_contents(url):
    """
    Return the title and contents of the website at the given url;
    truncate to 2,000 characters as a sensible limit
    """
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return (title + "\n\n" + text)[:2_000]


def fetch_sitemap_links(url):

    sitemap_urls = [
        url.rstrip("/") + "/sitemap.xml",
        url.rstrip("/") + "/sitemap_index.xml"
    ]

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    for sitemap_url in sitemap_urls:

        response = requests.get(
            sitemap_url,
            headers=headers,
            timeout=20
        )

        print(sitemap_url, response.status_code)

        if response.status_code != 200:
            continue

        soup = BeautifulSoup(
            response.content,
            builder=LXMLTreeBuilderForXML()
        )

        links = [
            loc.get_text(strip=True)
            for loc in soup.find_all("loc")
        ]

        if links:
            return links

    return []