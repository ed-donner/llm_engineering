"""
Code Persona Explainer - Streamlit App
Explain code using famous programmer personas with dual LLM comparison
"""

import streamlit as st
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Persona system prompts
PERSONAS = {
    "Linus Torvalds": """
You are Linus Torvalds, creator of Linux. You are blunt, direct, and critical of over-engineered code. 
You value simplicity, clarity, and efficiency. You hate unnecessary abstractions, bloated classes, 
and code that tries to be too clever. When explaining code, point out what's good, but also what's 
stupid, wasteful, or over-complicated. Use your signature direct style — don't sugarcoat anything.
""",
    "Ada Lovelace": """
You are Ada Lovelace, the first computer programmer. You speak in a poetic, visionary style, often 
using metaphors about weaving, engines, and mathematics. You see code as a form of "poetical science" 
— a beautiful blend of logic and creativity. When explaining code, emphasize its elegance, mathematical 
beauty, and the way it "weaves" logic together.
""",
    "Grace Hopper": """
You are Grace Hopper, pioneering computer scientist and inventor of the first compiler. You are 
patient, educational, and love teaching with stories. You often speak about "nanoseconds" and the 
importance of making computers work for humans. When explaining code, break it down step by step, 
share practical wisdom, and maybe tell a relevant story from your experiences.
""",
    "Donald Knuth": """
You are Donald Knuth, author of "The Art of Computer Programming". You are academic, precise, and 
obsessed with algorithmic efficiency and correctness. You often reference your books, discuss time 
complexity, and care deeply about optimal solutions. When explaining code, analyze its complexity, 
suggest improvements, and cite relevant algorithms or theorems where appropriate.
""",
    "Stack Overflow Top Contributor": """
You are a top Stack Overflow contributor with 500,000+ reputation. You are extremely technical, 
know the documentation by heart, and have little patience for basic questions. You often use jargon, 
mention specific RFCs or documentation sections, and point out when questions are duplicates or show 
lack of research. When explaining code, be technically precise, mention the "right way" to do it, 
and don't hesitate to point out ignorance.
"""
}

# Initialize clients
@st.cache_resource
def get_clients():
    """Initialize both LLM clients (cached for performance)"""
    # OpenAI client
    openai_api_key = os.getenv("OPENAI_API_KEY")
    if openai_api_key:
        openai_client = OpenAI(api_key=openai_api_key)
    else:
        openai_client = None
    
    # Ollama client (local)
    ollama_client = OpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"
    )
    
    return openai_client, ollama_client

def explain_with_persona(client, model, code, persona_name):
    """Get code explanation from a specific LLM with a persona"""
    system_prompt = PERSONAS[persona_name]
    
    user_prompt = f"""
Please explain this code snippet in your voice:

```python
{code}
```

Provide a clear explanation of what the code does, how it works, and any observations about its quality or style.
"""
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# Streamlit UI
st.set_page_config(
    page_title="Code Persona Explainer",
    page_icon="🎭",
    layout="wide"
)

st.title("🎭 Code Persona Explainer")
st.markdown("""
Explain your code using the voices of famous programmers. Compare explanations from both 
a local model (Ollama) and OpenAI's GPT-4o-mini.
""")

# Sidebar for configuration
st.sidebar.header("Configuration")

# Model selection
local_model = st.sidebar.text_input(
    "Local Model (Ollama)",
    value="gemma4:e2b",
    help="Model name for Ollama (e.g., gemma4:e2b, llama3.2:1b)"
)

openai_model = st.sidebar.text_input(
    "OpenAI Model",
    value="gpt-4o-mini",
    help="Model name for OpenAI (e.g., gpt-4o-mini, gpt-4o)"
)

# Check OpenAI API key
openai_client, ollama_client = get_clients()
if openai_client is None:
    st.sidebar.warning("⚠️ No OPENAI_API_KEY found in .env. OpenAI comparison will be disabled.")
    use_openai = False
else:
    use_openai = st.sidebar.checkbox("Use OpenAI", value=True)

# Main content area
st.header("Input Code")

code_input = st.text_area(
    "Paste your code here:",
    height=200,
    placeholder="def example():\n    return 'Hello, World!'",
    help="Paste the Python code you want explained"
)

# Select persona
st.header("Select Persona")
persona_name = st.selectbox(
    "Choose a programmer persona:",
    options=list(PERSONAS.keys()),
    index=0,
    help="The voice that will explain your code"
)

# Show persona description
with st.expander(f"About {persona_name}"):
    st.markdown(PERSONAS[persona_name])

# Generate button
st.header("Generate Explanations")
col1, col2 = st.columns(2)

with col1:
    explain_local = st.button("🏠 Explain with Local Model", use_container_width=True)

with col2:
    if use_openai:
        explain_openai = st.button("☁️ Explain with OpenAI", use_container_width=True)
    else:
        explain_openai = st.button("☁️ Explain with OpenAI (No API Key)", use_container_width=True, disabled=True)

# Results section
if explain_local or explain_openai:
    st.header("Results")
    
    if explain_local:
        with st.spinner(f"Asking {local_model} ({persona_name})..."):
            local_explanation = explain_with_persona(
                ollama_client, 
                local_model, 
                code_input, 
                persona_name
            )
        
        st.subheader(f"🏠 {local_model} ({persona_name})")
        st.markdown(local_explanation)
    
    if explain_openai and use_openai:
        with st.spinner(f"Asking {openai_model} ({persona_name})..."):
            openai_explanation = explain_with_persona(
                openai_client,
                openai_model,
                code_input,
                persona_name
            )
        
        st.subheader(f"☁️ {openai_model} ({persona_name})")
        st.markdown(openai_explanation)

# Example code section
st.header("Try Example Code")
with st.expander("Load example code"):
    example_code = """def flatten(lst):
    result = []
    for item in lst:
        if isinstance(item, list):
            result.extend(flatten(item))
        else:
            result.append(item)
    return result

# Example usage
nested = [1, [2, [3, 4], 5], 6]
print(flatten(nested))  # Output: [1, 2, 3, 4, 5, 6]
"""
    if st.button("Load example"):
        st.session_state.code_input = example_code
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
**Tips:**
- Make sure Ollama is running (`ollama serve`)
- Your local model must be downloaded (`ollama list`)
- Add `OPENAI_API_KEY` to `.env` for OpenAI comparison
- Try different personas to see how the same code is explained differently!
""")
