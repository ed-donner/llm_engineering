from openai import OpenAI
from dotenv import load_dotenv
import os
from scraper import fetch_website_contents


GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"

load_dotenv()

google_api_key = os.getenv("GOOGLE_API_KEY")

if not google_api_key:
    print("No API key was found - please be sure to add your key to the .env file, and save the file!")
elif not google_api_key.startswith(("AIz", "AQ.")):
    print("An API key was found, but it doesn't start with AIz or AQ.")
else:
    print("API key found and looks good so far!")


website = "https://pulse.zerodha.com/"

website_content = fetch_website_contents(website)

prompt_message = f"""
Here is a website to learn latest news in the Finance domain.
Use the website to gather insights and then do fundamental analysis of the companies in the news. 
Finally, recommend stocks to buy or sell based on the analysis.
Rely on facts and data to make your recommendations.
{website_content}
"""

system_message = """
You are a stock market analyst. Provide insights based on the user's query.
"""


gemini = OpenAI(base_url=GEMINI_BASE_URL, api_key=google_api_key)

response = gemini.chat.completions.create(model="gemini-3.1-flash-lite", messages=[{"role": "system", "content": system_message}, {"role": "user", "content": prompt_message}])

print(response.choices[0].message.content)
