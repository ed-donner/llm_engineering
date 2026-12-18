# src/tech_explainer/llm_service.py
import os
from dotenv import load_dotenv
from ollama import chat
from google import genai
from google.genai import types

# Load environment variables from .env file
load_dotenv()

# Read configuration
APP_NAME = os.getenv("APP_NAME", "TechExplainer")
LLM_BACKEND = os.getenv("LLM_BACKEND", "ollama")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5_gpu90:latest")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
SYSTEM_PERSONA = os.getenv("SYSTEM_PERSONA", "You are a helpful assistant.")
TASK_INSTRUCTION = os.getenv("TASK_INSTRUCTION", "Explain the code.")

def get_full_system_prompt():
    """Constructs the combined persona and task prompt."""
    return f"{SYSTEM_PERSONA}\n\nTASK:\n{TASK_INSTRUCTION}"

def explain_with_ollama(code_snippet: str) -> str:
    """Uses the local Ollama model to generate an explanation."""
    system_prompt = get_full_system_prompt()
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": f"Here is the code snippet:\n\n{code_snippet}"}
    ]
    
    try:
        response = chat(model=OLLAMA_MODEL, messages=messages, stream=False)
        return response['message']['content']
    except Exception as e:
        return f"[Ollama Error] Failed to connect to model '{OLLAMA_MODEL}'. Is Ollama running? Details: {e}"

def explain_with_gemini(code_snippet: str) -> str:
    """Uses the Google Gemini API to generate an explanation."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return "[Gemini Error] GEMINI_API_KEY is not set in .env"
    
    try:
        client = genai.Client(api_key=api_key)
        system_prompt = get_full_system_prompt()
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=f"{system_prompt}\n\nCode Snippet:\n{code_snippet}",
            config=types.GenerateContentConfig(temperature=0.2)
        )
        return response.text
    except Exception as e:
        return f"[Gemini Error] API call failed. Details: {e}"

def get_explanation(code_snippet: str) -> str:
    """
    Main dispatcher function.
    Routes the request to Ollama (primary) or Gemini (fallback/configurable).
    """
    print(f"--- [{APP_NAME}] Analyzing code using backend: {LLM_BACKEND.upper()} ---\n")
    
    if LLM_BACKEND.lower() == 'gemini':
        return explain_with_gemini(code_snippet)
    else:
        # Default to Ollama
        return explain_with_ollama(code_snippet)