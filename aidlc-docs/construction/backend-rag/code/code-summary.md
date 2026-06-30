# Code Summary — backend-rag

## Overview

Unit 2 implements the manual RAG pipeline and chat API (`POST /api/chat/message`).

## New Modules

```text
backend/app/rag/
  guardrails.py      # Input validation + retrieval threshold checks
  session.py         # In-memory session store with TTL
  retriever.py       # Query embedding + Pinecone search
  context_builder.py # Chunk formatting for LLM context
  prompts.py         # System prompt + canned messages
  prompts_builder.py # Multi-turn message assembly
  token_counter.py   # Token budget trimming
  llm_client.py      # Gemini adapter (google-genai)
  citations.py       # Citation DTO mapping
  orchestrator.py    # Pipeline coordination
  service.py         # Service facade

backend/app/api/chat.py
backend/app/models/chat.py
```

## Extended Modules

- `config/settings.py` — Gemini + RAG settings
- `storage/vector_store.py` — `search()` method
- `storage/database.py` — `has_indexed_documents()`
- `dependencies.py` — RAG DI wiring
- `main.py` — chat router
- `startup.py` — `GEMINI_API_KEY` validation

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat/message` | Ask a question with session context |

**Request**: `{ "session_id": "uuid", "message": "..." }`

**Response**: `{ "session_id", "answer", "citations", "retrieval_performed" }`

## Stories Covered

- US-005: End-to-end RAG Q&A
- US-006: Session history in prompts
- US-007: In-memory sessions (no persistence)
- US-008: Citations with similarity scores

## Tests

10 new unit tests in `tests/unit/test_rag.py` (guardrails, context, citations, tokens, session, prompts).

Run: `cd backend && pytest tests/unit -v`

## Environment

Add to `.env`:
- `GEMINI_API_KEY` (required)
- Optional: `GEMINI_MODEL`, `RETRIEVAL_TOP_K`, `RETRIEVAL_SCORE_THRESHOLD`, etc.

---
