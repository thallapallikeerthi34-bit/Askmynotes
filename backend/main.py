from fastapi import FastAPI, UploadFile, File
from pathlib import Path
from pypdf import PdfReader

app = FastAPI()

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

notes_text = ""


@app.get("/")
def home():
    return {"message": "AskMyNote Backend is running!"}


@app.post("/upload")
async def upload_note(file: UploadFile = File(...)):
    global notes_text

    file_path = UPLOAD_FOLDER / file.filename
    contents = await file.read()

    with open(file_path, "wb") as f:
        f.write(contents)

    extracted_text = ""

    if file.filename.lower().endswith(".txt"):
        extracted_text = contents.decode("utf-8")

    elif file.filename.lower().endswith(".pdf"):
        reader = PdfReader(file_path)

        for page in reader.pages:
            text = page.extract_text()
            if text:
                extracted_text += text

    notes_text = extracted_text

    return {
        "message": "File uploaded and text extracted successfully",
        "filename": file.filename,
        "text": extracted_text
    }


@app.get("/ask")
def ask_question(question: str):
    if not notes_text:
        return {
            "answer": "Please upload your notes first."
        }

    question_words = question.lower().split()
    sentences = notes_text.split(".")

    relevant_sentences = []

    for sentence in sentences:
        sentence_lower = sentence.lower()

        for word in question_words:
            if len(word) > 2 and word in sentence_lower:
                relevant_sentences.append(sentence.strip())
                break

    if relevant_sentences:
        return {
            "question": question,
            "answer": ". ".join(relevant_sentences)
        }

    return {
        "question": question,
        "answer": "I could not find the answer in your notes."
    }