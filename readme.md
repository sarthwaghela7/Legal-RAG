This project is using a Knwoledge base which is a pdf that consists all the acts of the 
Ministry of Corporate Affairs.

I have used a model named llama-3.1-8b-instant from groq, to generate response.
for the embedding of the chunks i have used a model named BAAI/bge-large-en-v1.5.

Chunking config is:
chunk_size=500,
chunk_overlap=80,

This is because the knowledge base is not too big, and bigger chunks can make the model hallucinate.
