import os
from pathlib import Path

import chromadb

from sentence_transformers import SentenceTransformer

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter


# -----------------------------
# CHROMA DB SETUP
# -----------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR / "db"
DATA_DIR = BASE_DIR.parent / "Data"

client = chromadb.PersistentClient(path=str(DB_DIR))

try:
    client.delete_collection(name="legal_rag")
except Exception:
    pass

collection = client.get_or_create_collection(
    name="legal_rag"
)


# -----------------------------
# EMBEDDING MODEL
# -----------------------------

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# -----------------------------
# PDF CHUNKING
# -----------------------------

folder = str(DATA_DIR)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=1500,
    chunk_overlap=200
)

all_chunks = []


for file in os.listdir(folder):

    if file.endswith(".pdf"):

        print(f"Processing: {file}")

        path = os.path.join(folder, file)

        loader = PyPDFLoader(path)

        documents = loader.load()

        chunks = splitter.split_documents(documents)

        all_chunks.extend(chunks)


# -----------------------------
# STORE IN CHROMA DB
# -----------------------------

for i, chunk in enumerate(all_chunks):

    text = chunk.page_content

    embedding = model.encode(text).tolist()

    collection.add(
        ids=[str(i)],
        documents=[text],
        embeddings=[embedding]
    )

print(f"\nStored {len(all_chunks)} chunks in ChromaDB")