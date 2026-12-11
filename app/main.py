import os
import uvicorn

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.schemas import QuestionRequest
from app.retrieval import search_policies
from app.generation import generate_answer

load_dotenv()

app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="An AI-powered assistant for answering questions about company policies.",
    version="1.0.0",
)
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "error": "Invalid question. It must contain between 1 and 1000 characters and cannot be blank."
        }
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

    retrieved_sections = search_policies(question, top_k=10)

    result = generate_answer(question, retrieved_sections)
    \
    return result