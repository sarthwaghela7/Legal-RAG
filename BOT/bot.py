import os

from groq import Groq

from retriever import retrieve
from configuration import sys_prompt


GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY is not set.")

client = Groq(api_key=GROQ_API_KEY)
GROQ_MODEL = "llama-3.1-8b-instant"


def chat(query: str):
    # 1. retrieve relevant chunks
    chunks = retrieve(query)

    # 2. build context
    context = "\n\n".join(chunks)

    # 3. format the system prompt using the context and the user's query
    system_message = sys_prompt.format(context=context, q=query)

    # 4. call Groq
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "system", "content": system_message}]
    )

    return response.choices[0].message.content
