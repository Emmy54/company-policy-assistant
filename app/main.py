import os
import uvicorn

from dotenv import load_dotenv
from fastapi import FastAPI

load_dotenv()

app = FastAPI(
    title="Company Policy Q&A Assistant",
    description="A FastAPI application that provides an assistant which provides answers to questions about company policies.",
    version="1.0.0",
)

@app.get("/health")
def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))

    uvicorn.run(app, host="0.0.0.0", port=port)