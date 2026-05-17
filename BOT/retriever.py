import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR.parent / "VectorDB" / "db"


# DB
client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_or_create_collection("RAG_MoCA")


# EMBEDDING MODEL
model = SentenceTransformer(
    "BAAI/bge-large-en-v1.5"
)


# Retrieval
def retrieve(query, k=6):

    query_embedding = model.encode(
        query,
        normalize_embeddings=True
    ).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    documents = results.get("documents", [])

    if not documents or not documents[0]:
        return []

    return documents[0]