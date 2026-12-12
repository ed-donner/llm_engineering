from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()

OLLAMA_API_ENDPOINT = "http://localhost:11434/v1"

MODEL_GPT = 'gpt-4o-mini'
MODEL_LLAMA = 'llama3.2'

def get_user_prompt():
    return input("Enter your question: ")

def get_system_prompt():
    return """
You are a helpful technical assistant. User will provide you a technical question and you will explain the answer in a detailed manner.
Make sure to keep the explanation concise and to the point. Explain key concepts and logic as if explaining to a beginner.
Include examples where necessary.
"""

def select_model():
    selected_model = input("Enter model (gpt/llama): ")
    if (selected_model == "gpt"):
        return MODEL_GPT
    elif (selected_model == "llama"):
        return MODEL_LLAMA
    else:
        print("Invalid model")
        exit()

def get_client(model):
    if (model == MODEL_GPT):
        return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    else:
        return OpenAI(
            base_url=OLLAMA_API_ENDPOINT,
            api_key="ollama",  
        )

def print_response(response):
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            print(content, end="", flush=True)


USER_PROMPT_MESSAGE = get_user_prompt()

SYSTEM_PROMPT_MESSAGE = get_system_prompt()

model = select_model()
client = get_client(model)

response = client.chat.completions.create(
    model=model,
    messages=[
        {"role": "system", "content": SYSTEM_PROMPT_MESSAGE},
        {"role": "user", "content": USER_PROMPT_MESSAGE}
    ],
    stream=True
)

print_response(response)




