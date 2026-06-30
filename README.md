# RAG Assistant — Learning Project

AI-powered technical knowledge assistant built with FastAPI, Pinecone, and Gemini.

## Prerequisites

- Python 3.12+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) (`brew install tesseract`)
- [Poppler](https://poppler.freedesktop.org/) for PDF OCR (`brew install poppler`)
- Node.js 20+ (frontend)
- Pinecone Starter account with a **384-dimension cosine** index
- Google Gemini API key

## Setup

```bash
cp .env.example .env
# Edit .env with your PINECONE_API_KEY and PINECONE_INDEX_NAME

cd backend
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Run Backend

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

API docs: http://127.0.0.1:8000/docs

Requires `.env` with `PINECONE_API_KEY`, `PINECONE_INDEX_NAME`, and `GEMINI_API_KEY`.

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — Vite proxies `/api` to the backend on port 8000.

## Test

```bash
cd backend
pytest tests/unit -v
```

## API Endpoints

### Ingestion

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/documents/upload` | Upload and index document |
| GET | `/api/documents` | List documents |
| GET | `/api/documents/{id}` | Get document |
| DELETE | `/api/documents/{id}` | Delete document |
| POST | `/api/documents/{id}/reindex` | Re-index document |

### Chat (RAG)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat/message` | Ask a question with session context |

## Pinecone Index Setup

Create an index in Pinecone console:
- **Dimensions**: 384
- **Metric**: cosine
- **Name**: match `PINECONE_INDEX_NAME` in `.env`

## Project Structure

```text
backend/app/
  api/          # FastAPI routers (documents, chat)
  ingestion/    # Document processing pipeline
  rag/          # Manual RAG pipeline (retrieval, LLM, guardrails)
  storage/      # SQLite, Pinecone, embeddings, files
  models/       # Domain types
  config/       # Settings

frontend/src/
  api/          # API client + React Query hooks
  components/   # Chat, documents, layout, shadcn/ui
  pages/        # Documents and Chat pages
```

Documentation: `aidlc-docs/`
