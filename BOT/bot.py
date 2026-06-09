import os
from groq import Groq
from dotenv import load_dotenv
from pathlib import Path

from BOT.retriever import retrieve
from BOT.reranker import rerank                      #Mayur
from BOT.configuration import RESPONSE_MODEL_NAME, sys_prompt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)


GROQ_MODEL = RESPONSE_MODEL_NAME


def _get_groq_client():
    """Create and return a Groq client using the `GROQ_API_KEY` env var.

    This is created lazily to avoid import-time failures when running tooling
    that imports this module but doesn't immediately call `chat()`.
    """
    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError("GROQ_API_KEY is not set. Put a valid Groq API key in the repo-root .env file and restart the server.")
    return Groq(api_key=key)


def chat(query: str, chat_history: str = "None"):
    # 1. retrieve relevant chunks
    chunks = retrieve(query, k=20)

    # 2. Rerank and keep the best 5                      # Mayur
    chunks = rerank(query, chunks, top_n=5)                #Mayur

    # 3. build context
    context = "\n\n".join(chunks)

    # 4. build the system prompt with query + context + chat history
    system_message = sys_prompt.format(q=query, context=context, chat_history=chat_history)

    # 5. call Groq
    client = _get_groq_client()

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[{"role": "system", "content": system_message}]
        )
    except Exception as e:
        # surface Groq errors (including invalid API key) with context
        raise RuntimeError(f"Groq API error: {e}")

    # SDK returns choices; be defensive when accessing the result
    try:
        return response.choices[0].message.content
    except Exception:
        # fallback: return stringified response
        return str(response)
