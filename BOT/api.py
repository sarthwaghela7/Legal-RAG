import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from BOT.configuration import VEC_COLLECTION_NAME, CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL_NAME 
from BOT.bot import chat


load_dotenv(PROJECT_ROOT / ".env", override=True)


class Query(BaseModel):
    query: str


# In-memory chat history
chat_history = []


app = FastAPI(title="RAG MoCA")

# CORS configuration
# Set ALLOWED_ORIGINS as a comma-separated list of origins, e.g.
#   ALLOWED_ORIGINS="http://localhost:3000,http://localhost"
# Default is localhost origins for development.

origins_env = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost,http://localhost:3000,http://127.0.0.1:3000,http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:5173,http://localhost:5173"
)
origins = [o.strip() for o in origins_env.split(",") if o.strip()]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat_endpoint(q: Query):
    """Return the assistant's answer for the supplied `query`.

    Response is JSON: {"answer": "..."} where the value is the raw
    assistant output (which already includes the References section).
    """
    try:
        # Load recent chat history into the prompt path via the query payload.
        history_lines = []
        for turn in chat_history[-8:]:
            history_lines.append(f"User: {turn['user']}")
            history_lines.append(f"Assistant: {turn['assistant']}")

        history_block = "\n".join(history_lines) if history_lines else "None"
        prompt_query = (
            f"{q.query}\n\n"
            "[CHAT_HISTORY]\n"
            f"{history_block}\n"
            "[/CHAT_HISTORY]"
        )

        answer = chat(prompt_query)
        chat_history.append({"user": q.query, "assistant": answer})

        return {"answer": answer}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    # Run directly for local development
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
