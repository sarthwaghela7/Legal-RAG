import ollama
from retriever import retrieve
from configuration import sys_prompt


def chat(query: str):
    # 1. retrieve relevant chunks
    chunks = retrieve(query)

    # 2. build context
    context = "\n\n".join(chunks)

    # 3. format the system prompt using the context and the user's query
    system_message = sys_prompt.format(context=context, q=query)

    # 4. call Ollama
    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[{"role": "system", "content": system_message}]
    )

    return response["message"]["content"]
