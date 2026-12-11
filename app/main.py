import os
import uvicorn

from dotenv import load_dotenv
from fastapi import FastAPI
from app.schemas import QuestionRequest
from app.retrieval import search_policies
from app.generation import generate_answer

load_dotenv()

app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="An AI-powered assistant for answering questions about company policies.",
    version="1.0.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))

    uvicorn.run(app, host="0.0.0.0", port=port)

@app.post("/ask")
def ask_question(request: QuestionRequest):
    question = request.question

    retrieved_sections = search_policies(question)

    result = generate_answer(question, retrieved_sections)
    \
    return result