import json
import os
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from openai import OpenAI
import requests

load_dotenv(override=True)
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("Please set GEMINI_API_KEY (or GOOGLE_API_KEY) in your .env file.")

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
FAST_MODEL = "gemini-3.5-flash-lite"
TRANSLATION_MODEL = "gemini-helium"

gemini = OpenAI(base_url=GEMINI_BASE_URL, api_key=api_key)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/117.0.0.0 Safari/537.36"
}


def fetch_website_contents(url):
    response = requests.get(url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(response.content, "html.parser")
    title = soup.title.string if soup.title else "No title found"
    if soup.body:
        for irrelevant in soup.body(["script", "style", "img", "input"]):
            irrelevant.decompose()
        text = soup.body.get_text(separator="\n", strip=True)
    else:
        text = ""
    return (title + "\n\n" + text)[:2_000]


def fetch_website_links(url):
    response = requests.get(url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(response.content, "html.parser")
    links = [link.get("href") for link in soup.find_all("a")]
    return [link for link in links if link]


link_system_prompt = """
    You are a marketing and business growth specialist and provided with a list of links of a webpage.
    You are fully capable to decide which links would be most suitable to include in a brochure of a company.
    Select the best links that would be useful to potential customers and investors to show the company's values and goals.
    Respond in JSON format as in this example:

    {
        "links": [
            {"type": "about page", "url": "https://company-name/about/"},
            {"type": "products page", "url": "https://company-name/products/"}
        ]
    }
"""

brochure_system_prompt = """
    You are a senior marketing specialist and provided contents of a Landing Page and several other pages.
    You need to create a short brochure including the company's values, goals, and vision, and you know exactly which information to include
    in order to catch the attention of potential clients and investors.
    Do not forget to include the contact details.
    Respond in markdown without including code blocks.
"""


def get_links_user_prompt(url):
    user_prompt = f"""
        Here is the website link of a company: {url}
        You need to extract the most relevant links from the website
        and provide the full URL of the links.
        Do not include Terms of Service, Privacy, or email links.

        Links (some are relative):

    """
    links = fetch_website_links(url)
    user_prompt += "\n".join(links)
    return user_prompt


def select_relevant_links(url):
    print(f"Fetching relevant links with {FAST_MODEL}...")
    response = gemini.chat.completions.create(
        model=FAST_MODEL,
        messages=[
            {"role": "system", "content": link_system_prompt},
            {"role": "user", "content": get_links_user_prompt(url)},
        ],
        response_format={"type": "json_object"},
    )
    result = response.choices[0].message.content
    links_obj = json.loads(result)
    print(f"Fetched {len(links_obj['links'])} relevant links.")
    return links_obj["links"]


def fetch_page_and_all_relevant_links(url):
    contents = fetch_website_contents(url)
    relevant_links = select_relevant_links(url)
    result = f"## Landing Page:\n\n{contents}\n## Relevant Links:\n"
    for link in relevant_links:
        result += f"\n### Link: {link['type']}\n"
        result += fetch_website_contents(link["url"])
    return result


def get_brochure_user_prompt(company_name, url):
    user_prompt = f"""
        You are looking at a company: {company_name}.
        You are provided with the contents of several web pages and you need to create a short brochure based on the contents of these pages.
        Below are the contents of the website:

    """
    user_prompt += fetch_page_and_all_relevant_links(url)
    return user_prompt[:5_000]


def get_translation_system_prompt(translate_from, translate_to):
    return f"""
        You are a professional translator from {translate_from} language to {translate_to} language.
        You are able to translate language-specific phrases and words without losing their meanings.
        Respond in markdown without using code blocks.
    """


def get_translation_user_prompt(translate_from, translate_to, markdown):
    return f"""
        You are given a markdown brochure currently in {translate_from} language and you need to accurately translate it to {translate_to} language.
        Make sure to accurately translate the markdown in full length to {translate_to} language.
        Here is the markdown:

        {markdown}
    """


def translate_brochure(translate_from, translate_to, markdown):
    print(f"Translating brochure from {translate_from} to {translate_to} using {TRANSLATION_MODEL}...")
    system_prompt = get_translation_system_prompt(translate_from, translate_to)
    user_prompt = get_translation_user_prompt(translate_from, translate_to, markdown)

    response = gemini.chat.completions.create(
        model=TRANSLATION_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content


def create_brochure(company_name, url, translate_from="English", translate_to="Turkmen"):
    print(f"Creating a brochure with {FAST_MODEL}...")
    response = gemini.chat.completions.create(
        model=FAST_MODEL,
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(company_name, url)},
        ],
    )
    result = response.choices[0].message.content
    return translate_brochure(translate_from, translate_to, result)


def stream_brochure(company_name, url):
    print(f"Streaming brochure with {FAST_MODEL}...")
    stream = gemini.chat.completions.create(
        model=FAST_MODEL,
        messages=[
            {"role": "system", "content": brochure_system_prompt},
            {"role": "user", "content": get_brochure_user_prompt(company_name, url)},
        ],
        stream=True,
    )
    for chunk in stream:
        content = chunk.choices[0].delta.content or ""
        print(content, end="", flush=True)
    print()


if __name__ == "__main__":
    brochure = create_brochure("HuggingFace", "https://huggingface.co")
    print(brochure)
