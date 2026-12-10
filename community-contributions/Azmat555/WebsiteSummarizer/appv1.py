# ============================================================
# IMPORTS
# ============================================================

import os

from dotenv import load_dotenv
from openai import OpenAI

from scraper import fetch_website_contents

# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv(override=True)

api_key = os.getenv("GEMINI_API_KEY")


# ============================================================
# CHECK API KEY
# ============================================================

if not api_key:
    raise ValueError(
        "No GEMINI_API_KEY was found. " "Please add GEMINI_API_KEY to your .env file."
    )


# ============================================================
# CREATE OPENAI CLIENT
# ============================================================
# We are using the OpenAI Python SDK.
# Gemini provides an OpenAI-compatible API karo..
# ============================================================

openai = OpenAI(
    api_key=api_key, base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)


# ============================================================
# TEST MESSAGE
# ============================================================
# This keeps the same basic test from your course.
# ============================================================

message = "Hello, GPT! This is my first ever message to you! Hi!"

messages = [{"role": "user", "content": message}]

# Test the API connection

response = openai.chat.completions.create(model="gemini-3.6-flash", messages=messages)

print(response.choices[0].message.content)


# ============================================================
# WEBSITE CONTENT
# ============================================================
# fetch_website_contents() already exists in scraper.py
# ============================================================

# Example:
#
# ed = fetch_website_contents("https://edwarddonner.com")

ed = fetch_website_contents("https://azmatshaikh.netlify.app/")

print("ed::::", ed)


# ============================================================
# SYSTEM PROMPT
# ============================================================

system_prompt = """
You are a snarky assistant that analyzes the contents of a website,
and provides a short, snarky, humorous summary, ignoring text that
might be navigation related.

Respond in markdown.

Do not wrap the markdown in a code block - respond just with the markdown.
"""


# ============================================================
# USER PROMPT
# ============================================================

user_prompt_prefix = """
Here are the contents of a website.

Provide a short summary of this website.

If it includes news or announcements, then summarize these too.

"""


# ============================================================
# CREATE MESSAGES
# ============================================================
# This creates the exact structure required by
# openai.chat.completions.create()
# ============================================================


def messages_for(website):

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt_prefix + website},
    ]


# ============================================================
# TEST messages_for()
# ============================================================

print("\nMessages generated for the website:\n")

print(messages_for(ed))


# ============================================================
# SUMMARIZE WEBSITE
# ============================================================


def summarize(url):

    # Fetch website content
    website = fetch_website_contents(url)

    # Send website content to Gemini karo.
    response = openai.chat.completions.create(
        model="gemini-3.6-flash", messages=messages_for(website)
    )

    # Return AI generated summary
    return response.choices[0].message.content


# ============================================================
# TEST SUMMARIZE FUNCTION
# ============================================================

summary = summarize("https://azmatshaikh.netlify.app/")

print("\n")
print("=" * 60)
print("WEBSITE SUMMARY")
print("=" * 60)
print("\n")
print(summary)
