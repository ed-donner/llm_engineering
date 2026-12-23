import requests
import json
from dotenv import load_dotenv
from openai import OpenAI
import gradio as gr

load_dotenv()
openai=OpenAI()
MODEL = "gpt-6-luna"


def parse_url(url):
    parts = url.strip().split("github.com/")[1].split("?")[0].split("#")[0].split("/") # splits the url into parts before and after gihub.com , [1] gives part after tht and then again split by /
    owner = parts[0]
    repo = parts[1].removesuffix(".git")
    return owner, repo

def list_files(owner, repo):
    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()

    files = []
    for item in data["tree"]:
        if item["type"] == "blob" and item["path"].endswith((".py", ".ipynb", ".md")):
            files.append(item["path"])
    return files

def filter_files(files):
    skip=("community-contributions","node_modules")
    return [f for f in files if not any(s in f.lower() for s in skip )]

def read_file(owner, repo, path):
    url = f"https://raw.githubusercontent.com/{owner}/{repo}/HEAD/{path}"
    response = requests.get(url)
    response.raise_for_status()
    return response.text

def clean_notebook(text):   #.ipynb file is stored as json object and we need to get only the content inside source with cell types  code and markdown, rest is the matadata which we dont care about
    notebook = json.loads(text)                     
    parts = []                                      
    for cell in notebook.get("cells", []):          
        source = "".join(cell["source"]).strip()    
        if not source:                             
            continue
        if cell["cell_type"] == "code":            
            parts.append(f"[code]\n{source}")
        elif cell["cell_type"] == "markdown":
            parts.append(f"[markdown]\n{source}")
    return "\n\n".join(parts)                      

def get_content(owner, repo, path, max_chars=8000):
    text = read_file(owner, repo, path)
    if path.endswith(".ipynb"):
        text = clean_notebook(text)
    return text[:max_chars]

def select_files(files):
    file_list="\n".join(files)
    user_prompt = f"""
        You are given the list of file paths in a GitHub repo.
        Pick 15-20 files that together explain the WHOLE repo.

        Rules:
        - Always include the main README.
        - First look at the main folders. If the repo is split into parts
          (week1, week2... or modules), pick at least 1 file from EVERY part.
        - Only after every part is covered, add a second file for important parts.
        - Notebooks (.ipynb) are as important as .py files.
        - Avoid tests, setup guides and near-duplicate files.
        - Only use paths exactly as they appear in the list.

        Respond in JSON like this:
        {{"files": ["README.md", "src/main.py"]}}

        Files:
        {file_list}
        """
    response=openai.chat.completions.create(model=MODEL, messages=[{"role":"user","content":user_prompt}],response_format={"type": "json_object"},)
    result=json.loads(response.choices[0].message.content)
    return [f for f in result["files"] if f in files]

def build_prompt(owner, repo, chosen, files):
    file_list = "\n".join(files)
    prompt = f"""
    Explain the GitHub repo {owner}/{repo} in simple language for a beginner.
    Cover: what it does, how it works, the main files, and how to start using it.
    If the repo is split into parts (weeks, modules), explain EVERY part in order.
    Use only the information below. If you only have file names for a part,
    say what it seems to cover and don't invent details.
    Respond in markdown, without code blocks around it.

    All file paths in the repo:
    {file_list}
    """
    for path in chosen:
        prompt += f"\n\n--- File: {path} ---\n{get_content(owner, repo, path)}"
    return prompt

def explain_repo(url):

    yield "Finding files.."
    owner,repo=parse_url(url)
    files=filter_files(list_files(owner,repo))

    yield f"Found {len(files)} files, picking the important ones..."
    chosen = select_files(files[:1500])
    print(chosen)  

    yield "Reading the chosen files..."
    prompt = build_prompt(owner, repo, chosen, files[:1500])

    stream = openai.chat.completions.create(
        model='gpt-6-luna',
        reasoning_effort='none',
        messages=[{"role":"user","content":prompt}],
        stream=True
    )

    result = ""
    for chunk in stream:
        result += chunk.choices[0].delta.content or ""
        yield result


gr_input = gr.Textbox(label="Your message:", info="Enter the git repo url which u want to understand")
gr_output = gr.Markdown(label="Exlanation:")
demo=gr.Interface(fn=explain_repo,inputs=gr_input,outputs=gr_output,title="Your Github repo explainer!",examples=["https://github.com/ed-donner/llm_engineering"],flagging_mode="never",)
demo.launch()



