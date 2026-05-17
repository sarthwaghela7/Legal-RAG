import chromadb
from sentence_transformers import SentenceTransformer
from pathlib import Path
from BOT.configuration import VEC_COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL_NAME

BASE_DIR = Path(__file__).resolve().parent
DB_DIR = BASE_DIR.parent / "VectorDB" / "db"


# DB
client = chromadb.PersistentClient(path=str(DB_DIR))

collection = client.get_or_create_collection(VEC_COLLECTION_NAME)


# EMBEDDING MODEL
model = SentenceTransformer(
    EMBEDDING_MODEL_NAME                                                    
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