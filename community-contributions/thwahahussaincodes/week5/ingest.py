import os
from pathlib import Path
from dotenv import load_dotenv
from google.oauth2 import service_account
from googleapiclient.discovery import build
from langchain_text_splitters import MarkdownHeaderTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_chroma import Chroma

load_dotenv(override=True)

DB_NAME = str(Path(__file__).parent / "railway_vector_db")
COLLECTION_NAME = "railway_docs"
EMBEDDING_MODEL = "text-embedding-3-large"

credentials = service_account.Credentials.from_service_account_file(
    os.getenv("GOOGLE_APPLICATION_CREDENTIALS"),
    scopes=["https://www.googleapis.com/auth/drive.readonly"]
)

drive = build("drive", "v3", credentials=credentials)


def fetch_documents():
    response = drive.files().list(
        q="trashed = false",
        fields="files(id, name, mimeType)",
        page_size=100
    ).execute()

    files = response.get("files", [])
    documents = []

    for file in files:
        if file["name"].endswith(".md"):
            content = drive.files().get_media(
                fileId=file["id"]
            ).execute().decode("utf-8")

            documents.append({
                "name": file["name"],
                "source": file["id"],
                "text": content
            })

    return documents


def create_chunks(documents):
    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "title"),
            ("##", "section"),
            ("###", "subsection")
        ],
        strip_headers=False
    )

    all_chunks = []

    for document in documents:
        chunks = splitter.split_text(document["text"])

        for chunk in chunks:
            chunk.metadata["name"] = document["name"]
            chunk.metadata["source"] = document["source"]

        all_chunks.extend(chunks)

    return all_chunks


def create_embeddings(chunks):
    embeddings = OpenAIEmbeddings(model=EMBEDDING_MODEL)

    vectorstore = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=DB_NAME
    )

    vectorstore.reset_collection()
    vectorstore.add_documents(chunks)

    print(f"Total stored chunks: {vectorstore._collection.count()}")


def main():
    documents = fetch_documents()
    print(f"Total documents: {len(documents)}")

    chunks = create_chunks(documents)
    print(f"Total chunks: {len(chunks)}")

    create_embeddings(chunks)

    print("Ingestion complete!")


if __name__ == "__main__":
    main()