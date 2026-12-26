from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma

load_dotenv(override=True)

DB_NAME = str(Path(__file__).parent / "railway_vector_db")
COLLECTION_NAME = "railway_docs"
EMBEDDING_MODEL = "text-embedding-3-large"
MODEL = "gpt-6-luna"
RETRIEVAL_K = 5

embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)

vectorstore = Chroma(
    collection_name=COLLECTION_NAME,
    embedding_function=embeddings,
    persist_directory=DB_NAME
)

llm = ChatOpenAI(model=MODEL)

SYSTEM_PROMPT = """
You are Rail knowledge Memory, a knowledgeable assistant for BharatRail,
a fictional railway booking platform.

Answer questions using the provided context.
Do not invent information.
If the context does not contain enough information,
say that you do not know.

Context:
{context}
"""

REWRITE_PROMPT = """
You are a query rewriting assistant for BharatRail.

Rewrite the latest user question into a standalone
search query using the conversation history.

Rules:
- Preserve the original intent of the latest question.
- Include only relevant information from the history.
- Ignore unrelated previous questions.
- If the question is already standalone, keep it unchanged.
- Do not answer the question.
- Do not invent information.
- Return only the search query.
"""


def fetch_context(question):
    return vectorstore.similarity_search(
        question,
        k=RETRIEVAL_K
    )

def rewrite_query(question, history):
    if not history:
        return question

    messages = [
        {
            "role": "system",
            "content": REWRITE_PROMPT
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": question
    })

    response = llm.invoke(messages)

    return response.content.strip()

def answer_question(question, history=None):
    history = history or []

    search_question = rewrite_query(question, history)

    print(f"Original question: {question}")
    print(f"Rewritten query: {search_question}")
    
    chunks = fetch_context(search_question)

    context = "\n\n".join(
        chunk.page_content for chunk in chunks
    )

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT.format(context=context)
        }
    ]

    messages.extend(history)

    messages.append({
        "role": "user",
        "content": question
    })

    response = llm.invoke(messages)

    return response.content, chunks

def get_sources(chunks):
    sources = {}

    for chunk in chunks:
        name = chunk.metadata["name"]
        file_id = chunk.metadata["source"]

        sources[name] = f"https://drive.google.com/open?id={file_id}"

    return sources


if __name__ == "__main__":
    question = "What is the cancellation charge for Sleeper Class?"

    answer, chunks = answer_question(question)

    print(answer)

    print("\nRetrieved sources:")

    for name, url in get_sources(chunks).items():
        print(f"{name}: {url}")