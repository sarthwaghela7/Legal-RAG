import ollama
from retriever import retrieve
from configuration import get_system_prompt

def chat(query):

    # 1. retrieve relevant chunks
    chunks = retrieve(query)

    # 2. build context
    context = "\n\n".join(chunks)


    # 5. call Ollama
    response = ollama.chat(
        model="qwen2.5:3b",
        messages=[{"role": "system", "content": get_system_prompt(context, query)}]
    )

    return response["message"]["content"]
