# Company Policy Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using a collection of company policy documents. It retrieves relevant policy sections, generates plain-language answers using an LLM, and provides citations to the original policy text.

## Features

- **Policy ingestion:** Extracts numbered sections from Markdown policy documents.
- **Hybrid retrieval:** Combines semantic search and keyword matching to find relevant policy sections.
- **RAG-based generation:** Uses an LLM to generate answers grounded in retrieved policy content.
- **Citation validation:** Checks that generated quotations appear in the retrieved policy sections.
- **Safe refusal:** Refuses to answer when sufficient supporting policy evidence cannot be verified.
- **REST API:** Provides endpoints for health checks and policy questions.
- **Evaluation:** Includes a 20-question evaluation script for testing answer quality and refusal behaviour.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| FastAPI | REST API |
| ChromaDB | Vector database |
| Sentence Transformers | Semantic embeddings |
| Groq API | LLM inference |
| OpenAI Python SDK | Groq API integration |
| Pydantic | Request validation |
| Pytest | Automated testing |

## Architecture

The application follows a Retrieval-Augmented Generation architecture.

1. **Ingestion:** Policy Markdown files are parsed into individual numbered sections.
2. **Indexing:** Sections are embedded and stored in ChromaDB.
3. **Retrieval:** Semantic search and keyword search identify relevant policy sections. Reciprocal Rank Fusion combines the results.
4. **Generation:** Retrieved sections are supplied to the LLM as context.
5. **Citation validation:** Generated citations are checked against the retrieved source sections.
6. **Response:** The API returns an answer with citations or a refusal when supporting evidence cannot be verified.

### Architecture overview

```text
Employee Question
       |
       v
   FastAPI API
       |
       v
 Hybrid Retrieval
  /           \
Semantic     Keyword
Search       Search
  \           /
       |
       v
 Reciprocal Rank Fusion
       |
       v
 Relevant Policy Sections
       |
       v
    Groq LLM
       |
       v
 Citation Validation
       |
       v
 Answer + Citations
       |
       v
    API Response
```

## Project Structure

```text
company-policy-assistant/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── ingestion.py
│   ├── retrieval.py
│   ├── generation.py
│   ├── validation.py
│   └── schemas.py
│
├── policies/
│   └── Company policy Markdown documents
│
├── tests/
│   └── Automated tests
│
├── evaluate.py
├── results.csv
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### Requirements

- Python 3.10 or later (depending on dependency compatibility).
- Internet connection for initial embedding model download and Groq API access.
- A Groq API key.

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd company-policy-assistant
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
```

Activate it:

**Linux/macOS:**

```bash
source .venv/bin/activate
```

**Windows:**

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Add your Groq API key to `.env`:

```env
PORT=8000
GROQ_API_KEY=your_groq_api_key
LLM_MODEL=openai/gpt-oss-20b
```

Never commit your actual `.env` file or expose API credentials.

### 5. Build the policy index

Run the indexing function:

```bash
python3 -c "from app.retrieval import build_policy_index; build_policy_index()"
```

This processes the policy documents and stores their embeddings in the local ChromaDB vector store.

The initial embedding model download may take some time.

### 6. Start the application

```bash
python -m app.main
```

The API will run on port 8000 by default, or on the port configured through the `PORT` environment variable.

## API Documentation

### Health Check

**Endpoint:** `GET /health`

Example:

```bash
curl http://localhost:8000/health
```

Expected response:

```json
{
  "status": "ok"
}
```

### Ask a Policy Question

**Endpoint:** `POST /ask`

Example request:

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"How many days of annual leave do full-time employees receive after probation?"}'
```

Example response:

```json
{
  "question": "How many days of annual leave do full-time employees receive after probation?",
  "answered": true,
  "answer": "Full-time employees receive 20 working days of paid annual leave per calendar year after completing probation.",
  "citations": [
    {
      "doc_id": "01_annual_leave_policy",
      "section": "3",
      "quote": "..."
    }
  ]
}
```

The quotation above is illustrative; actual citations contain the