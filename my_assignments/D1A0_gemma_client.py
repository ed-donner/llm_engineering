"""
Simple Python client for Ollama's gemma4:e2b model
Uses the OpenAI-compatible endpoint
"""

from openai import OpenAI

# Connect to Ollama's OpenAI-compatible endpoint
ollama = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"  # Required but ignored by Ollama
)

def chat_with_gemma(prompt: str, model: str = "gemma4:e2b") -> str:
    """
    Send a prompt to gemma4:e2b and get a response
    """
    response = ollama.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

# Example usage
if __name__ == "__main__":
    result = chat_with_gemma("can you access internet and summarize - www.bbc.com?")
    print(f"Gemma: {result}")
