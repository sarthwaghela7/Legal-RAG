import os
from pathlib import Path

import chromadb

from sentence_transformers import SentenceTransformer
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from BOT.configuration import CHUNK_SIZE, CHUNK_OVERLAP


# =========================================================
# PATH SETUP
# =========================================================

BASE_DIR = Path(__file__).resolve().parent

DB_DIR = BASE_DIR / "db"
DATA_DIR = BASE_DIR.parent / "Data"

DB_DIR.mkdir(exist_ok=True)


# =========================================================
# CHROMA DB SETUP
# =========================================================

client = chromadb.PersistentClient(path=str(DB_DIR))

COLLECTION_NAME = "RAG_MoCA"

# delete old collection
try:
    client.delete_collection(name=COLLECTION_NAME)
except:
    pass

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


# =========================================================
# EMBEDDING MODEL
# =========================================================

print("\nLoading embedding model...\n")

model = SentenceTransformer(
    "BAAI/bge-large-en-v1.5"
)

print("Embedding model loaded.\n")


# =========================================================
# TEXT SPLITTER
# =========================================================

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ]
)


# =========================================================
# PDF PROCESSING
# =========================================================

all_chunks = []

for file in os.listdir(DATA_DIR):

    if not file.endswith(".pdf"):
        continue

    print(f"\nProcessing: {file}")

    path = os.path.join(DATA_DIR, file)

    loader = PyPDFLoader(path)

    documents = loader.load()

    chunks = splitter.split_documents(documents)

    print(f"Generated {len(chunks)} chunks")

    for chunk in chunks:

        text = chunk.page_content.strip()

        # skip empty chunks
        if len(text) < 30:
            continue

        metadata = {
            "source": file,
            "page": chunk.metadata.get("page", 0)
        }

        all_chunks.append({
            "text": text,
            "metadata": metadata
        })


print(f"\nTotal chunks: {len(all_chunks)}")


# =========================================================
# EMBEDDING + STORAGE
# =========================================================

print("\nCreating embeddings and storing in ChromaDB...\n")

BATCH_SIZE = 32

for i in range(0, len(all_chunks), BATCH_SIZE):

    batch = all_chunks[i:i+BATCH_SIZE]

    texts = [item["text"] for item in batch]
    metadatas = [item["metadata"] for item in batch]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True
    ).tolist()

    ids = [str(i + j) for j in range(len(batch))]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Stored batch {i // BATCH_SIZE + 1}")


print("\nDone.")
print(f"Stored {len(all_chunks)} chunks in ChromaDB.")