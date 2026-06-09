from sentence_transformers import CrossEncoder
from BOT.configuration import RERANKER_MODEL_NAME

# Load once at module level (same pattern as retriever.py)
reranker = CrossEncoder(RERANKER_MODEL_NAME)


def rerank(query: str, chunks: list[str], top_n: int = 5) -> list[str]:
    """
    Rerank retrieved chunks using a cross-encoder.

    Args:
        query:  The user's query string.
        chunks: Raw chunks returned by the vector retriever.
        top_n:  How many top chunks to keep after reranking.

    Returns:
        A list of the top_n most relevant chunks, ordered best-first.
    """
    if not chunks:
        return []

    # Build (query, chunk) pairs — cross-encoder scores each pair together
    pairs = [(query, chunk) for chunk in chunks]

    # Scores: higher = more relevant to query
    scores = reranker.predict(pairs)

    # Sort chunks by score descending, keep top_n
    scored = sorted(zip(scores, chunks), key=lambda x: x[0], reverse=True)

    return [chunk for _, chunk in scored[:top_n]]