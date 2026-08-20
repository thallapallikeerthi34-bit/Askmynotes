
import numpy as np


# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def create_chunks(text, chunk_size=500):
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i + chunk_size]

        if chunk.strip():
            chunks.append(chunk.strip())

    return chunks


def create_embeddings(chunks):
    embeddings = model.encode(chunks)

    embeddings = np.array(embeddings).astype("float32")

    return embeddings


def create_vector_database(embeddings):
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)

    index.add(embeddings)

    return index
def search_similar_chunks(question, chunks, index, top_k=2):
    question_embedding = model.encode([question])

    question_embedding = np.array(question_embedding).astype("float32")

    distances, indices = index.search(question_embedding, top_k)

    results = []

    for i in indices[0]:
        if i < len(chunks):
            results.append(chunks[i])

    return results
import os
from groq import Groq


client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_answer(question, relevant_chunks):
    context = "\n\n".join(relevant_chunks)

    prompt = f"""
You are AskMyNote, an AI assistant that answers questions using the user's notes.

Use ONLY the information provided in the context below.
If the answer is not present in the context, say:
"I couldn't find the answer in your notes."

Context:
{context}

Question:
{question}

Answer:
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    return response.choices[0].message.content