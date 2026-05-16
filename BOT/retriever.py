import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR.parent / "VectorDB" / "db"


# DB    
client = chromadb.PersistentClient(path=str(DB_DIR))
collection = client.get_or_create_collection("legal_rag")

# EMBEDDING MODEL
model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

# Retrieval 
def retrieve(query, k=4):
    query_embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )

    documents = results.get("documents", [])
    if not documents or not documents[0]:
        return []

    return documents[0]