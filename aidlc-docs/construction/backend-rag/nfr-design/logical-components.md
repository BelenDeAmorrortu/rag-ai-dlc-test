# Logical Components — backend-rag

## Component Diagram

```text
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI (main.py)                       │
│  POST /api/chat/message                                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│  ChatRouter (api/chat.py)                                   │
│  - Validates ChatRequest                                    │
│  - Returns ChatResponse                                     │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│  RAGService (rag/service.py)                                │
│  - Entry point for chat message handling                    │
└──────────────────────────┬──────────────────────────────────┘
                           │
┌──────────────────────────▼──────────────────────────────────┐
│  RAGOrchestrator (rag/orchestrator.py)                      │
│  1. Guardrails → 2. Session → 3. Embed → 4. Retrieve      │
│  5. Context → 6. LLM → 7. Citations → 8. Session update     │
└───┬─────────┬─────────┬─────────┬─────────┬─────────────────┘
    │         │         │         │         │
    ▼         ▼         ▼         ▼         ▼
Guardrails  Session  Embedding Retriever ContextBuilder
            Store    Service            + TokenCounter
                                       + GeminiLLMClient
                                       + CitationExtractor
```

## Shared Dependencies (Unit 1)
- `EmbeddingService` — query embedding
- `PineconeVectorStore` — vector search (+ upsert/delete from Unit 1)
- `DocumentRepository` — has_indexed_documents check
- `Settings` — RAG/Gemini config

## New Modules
| Module | Responsibility |
|--------|----------------|
| `rag/guardrails.py` | Input validation, prompt injection detection |
| `rag/session.py` | In-memory session state |
| `rag/retriever.py` | Embed query + Pinecone search + threshold filter |
| `rag/context_builder.py` | Assemble prompt with token budget |
| `rag/token_counter.py` | Approximate token counting |
| `rag/prompts.py` | System/user prompt templates |
| `rag/llm_client.py` | Gemini API adapter |
| `rag/citations.py` | Extract citations from retrieved chunks |
| `rag/orchestrator.py` | Pipeline coordination |
| `rag/service.py` | Service facade |

## Data Flow
1. User message → guardrails pass
2. Load/create session by session_id
3. Embed message → Pinecone top_k search
4. Filter by score >= 0.5; if none → "I don't know"
5. Build context from chunks + history (trim to 8000 tokens)
6. Call Gemini with system prompt + context
7. Map chunks to citations with scores
8. Append turn to session; return response

---
