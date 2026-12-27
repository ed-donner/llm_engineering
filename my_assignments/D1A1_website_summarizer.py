"""
Website summarizer using local Ollama model (gemma4:e2b)
- Scrapes website content
- Summarizes using local gemma4:e2b
- No API costs, data stays local
"""

import requests
from bs4 import BeautifulSoup
from openai import OpenAI

# Connect to Ollama
ollama = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)

def fetch_website_contents(url: str) -> str:
    """
    Scrape website content using requests + BeautifulSoup
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up whitespace
        lines = (line.strip() for line in text.splitlines())
        text = '\n'.join(line for line in lines if line)
        
        # Limit to first 8000 characters (model context limit)
        return text[:8000]
        
    except Exception as e:
        return f"Error fetching website: {e}"

def summarize_with_local_model(url: str, model: str = "gemma4:e2b") -> str:
    """
    Summarize a website using local Ollama model
    """
    # Fetch website content
    website_content = fetch_website_contents(url)
    
    # Prepare the prompt
    system_prompt = """
    You are a helpful assistant that summarizes website content.
    Provide a concise summary of the main points, ignoring navigation menus and unrelated text.
    Respond in plain text.
    """
    
    user_prompt = f"""
    Here is the content of a website:
    
    {website_content}
    
    Please provide a summary of this website.
    """
    
    # Call the local model
    response = ollama.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
    )
    
    return response.choices[0].message.content

# Example usage
if __name__ == "__main__":
    # Test with a simple website
    url = "https://bbc.com"
    print(f"Fetching and summarizing: {url}\n")
    
    summary = summarize_with_local_model(url)
    print(f"Summary:\n{summary}")
