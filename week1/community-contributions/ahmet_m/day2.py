from scraper import fetch_website_contents
from openai import OpenAI

OLLAMA_BASE_URL = "http://localhost:11434/v1"
ollama = OpenAI(base_url=OLLAMA_BASE_URL, api_key='ollama')

system_prompt = """
    You are an expert in analyzing and extracting useful information from websites.
    You give short and descriptive summary consisting in 2-3 sentences in simple English without using complex words.
    Leave non-essential information such as navigation links and only provide essential information.
    Respond in markdown. Don't wrap the markdown in a code block.
"""
user_prompt = """
    Here are the contents of a website.
    If it has news or announcements, summarize these too.
"""

def messages_for(website):
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt + website}
    ]

def summarize(url):
    website = fetch_website_contents(url)

    response = ollama.chat.completions.create(
        model = "llama3.2:latest",
        messages = messages_for(website)
    )

    return response.choices[0].message.content

print(summarize("https://ahmetm.com"))