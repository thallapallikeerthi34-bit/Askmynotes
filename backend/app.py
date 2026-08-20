import re

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str
    notes: str


@app.get("/")
def home():
    return {"message": "AskMyNotes backend is running"}


@app.post("/predict")
def predict(request: AskRequest):
    question = request.question.strip()
    notes = request.notes.strip()

    if not question:
        raise HTTPException(status_code=400, detail="Please enter a question.")

    if not notes:
        raise HTTPException(status_code=400, detail="Please select a text note file.")

    ignored_words = {
        "what", "when", "where", "which", "who", "why", "how",
        "is", "are", "was", "were", "the", "a", "an", "about",
        "does", "do", "of", "to", "and", "in", "for"
    }

    question_words = [
        word.lower()
        for word in re.findall(r"\b[a-zA-Z]{3,}\b", question)
        if word.lower() not in ignored_words
    ]

    sentences = re.split(r"(?<=[.!?])\s+|\n+", notes)
    matches = []

    for sentence in sentences:
        sentence = sentence.strip()

        if not sentence:
            continue

        sentence_lower = sentence.lower()
        score = sum(word in sentence_lower for word in question_words)

        if score > 0:
            matches.append((score, sentence))

    matches.sort(key=lambda item: item[0], reverse=True)

    if not matches:
        answer = "I could not find an answer to that question in the selected note."
    else:
        answer = " ".join(sentence for _, sentence in matches[:3])

    return {
        "answer": answer
    }