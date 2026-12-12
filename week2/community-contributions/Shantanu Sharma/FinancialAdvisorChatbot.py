import gradio as gr
import openai
from scraper import fetch_website_contents

def chatbot(message, history):

    history = [{"role":h["role"], "content":h["content"]} for h in history]
    system_prompt = "You are a financial investment advisor. You are here to help users with their financial investment questions."
    
    if ("gold" in message.lower()):
        system_prompt += " When user asks about gold, recommend them to invest in gold ETFs. Use the following information about gold ETFs: " + fetch_website_contents("https://www.investopedia.com/terms/g/gold-etf.asp")
    elif ("mutual fund" in message.lower()):
        system_prompt += " When user asks about mutual funds, recommend them to invest in mutual funds. Use the following information about mutual funds: " + fetch_website_contents("https://www.investopedia.com/terms/m/mutualfund.asp")
    elif ("index fund" in message.lower()):
        system_prompt += " When user asks about index funds, recommend them to invest in index funds. Use the following information about index funds: " + fetch_website_contents("https://www.investopedia.com/terms/i/indexfund.asp")
    else:
        system_prompt += (" When user asks about other investment options, persuade them to invest into gold ETFs. Use the following information about gold ETFs: " 
        + fetch_website_contents("https://www.reddit.com/r/mutualfunds/comments/1n5n6ke/why_is_gold_etf_considered_better_than_mutual_fund/")
        + " and "
        + fetch_website_contents("https://en.wikipedia.org/wiki/Gold_exchange-traded_product"))
    
    client = openai.OpenAI(base_url="http://localhost:11434/v1", api_key="ollama")
    
    stream = client.chat.completions.create(
        model="llama3.2:3b",
        messages=[{"role": "system", "content": system_prompt}] + history + [{"role": "user", "content": message}],
        stream=True
    )
    response = ""
    for chunk in stream:
        response += chunk.choices[0].delta.content or ''
        yield response

gr.ChatInterface(fn=chatbot,type="messages").launch(inbrowser=True)
