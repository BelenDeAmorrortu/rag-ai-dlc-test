# Tech Stack Decisions — backend-rag

## Decision Summary

| Layer | Choice | Rationale |
|-------|--------|-----------|
| LLM SDK | `google-genai` (Google Gen AI SDK) | Official Gemini API client |
| Model | `gemini-2.0-flash` | Free tier, fast, sufficient for RAG |
| Retrieval | Extend existing `PineconeVectorStore.search()` | Reuse Unit 1 adapter |
| Query embedding | Shared `EmbeddingService.encode_query()` | Same model as ingestion |
| Session store | In-memory `dict` + `threading.Lock` | FR-3.7 session-only |
| HTTP | FastAPI router `app/api/chat.py` | Consistent with Unit 1 |

---

## New Dependency

Add to `backend/pyproject.toml`:

```toml
"google-genai>=1.0.0",
```

---

## Configuration Additions (.env)

```bash
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.0-flash
RETRIEVAL_TOP_K=5
RETRIEVAL_SCORE_THRESHOLD=0.5
MAX_QUERY_LENGTH=2000
MAX_CONTEXT_TOKENS=8000
SESSION_TTL_SECONDS=3600
MAX_HISTORY_TURNS=20
```

---

## Module Layout

```text
backend/app/rag/
  service.py           # ChatService facade
  orchestrator.py      # RAGOrchestrator pipeline
  retriever.py         # Semantic search
  context_builder.py   # Format chunks for LLM
  prompts.py           # System prompt templates
  guardrails.py        # Input + retrieval validation
  token_counter.py     # Budget trimming
  llm_client.py        # Gemini wrapper
  session.py           # In-memory session store
  citations.py         # ScoredChunk → Citation mapper

backend/app/api/chat.py
```

---

## Rejected Alternatives

| Alternative | Reason |
|-------------|--------|
| LangChain LLM chain | FR-4.1 manual pipeline |
| OpenAI API | Cost / requirements specify Gemini |
| Redis session store | Overkill; session-only in-memory sufficient |
| Persist chat to SQLite | FR-3.7 explicitly forbids |

---

## Shared Component Changes (Unit 1)

| File | Change |
|------|--------|
| `storage/vector_store.py` | Add `search(query_vector, top_k)` |
| `config/settings.py` | Add Gemini + RAG settings |
| `dependencies.py` | Wire RAG services |
| `main.py` | Register chat router; validate GEMINI_API_KEY at startup |
| `storage/database.py` | Add `has_indexed_documents()` helper |

---

## Gemini Free Tier Notes

- Rate limits apply — MVP acceptable for learning
- Use flash model for lower latency and cost
- Single generateContent call per chat turn (no streaming for MVP)

---
