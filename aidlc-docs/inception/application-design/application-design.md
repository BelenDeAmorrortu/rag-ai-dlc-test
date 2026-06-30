# Application Design — AI-Powered Technical Knowledge Assistant

## Summary

Greenfield RAG learning application with a **modular monolith FastAPI backend** and **React frontend**. Two backend logical units (`backend-ingestion`, `backend-rag`) share storage and configuration infrastructure within a single process.

---

## Architecture Diagram

```text
                         +------------------+
                         |   React Frontend  |
                         |  (Unit 3)         |
                         +--------+---------+
                                  | REST
                                  v
                         +------------------+
                         |   FastAPI App     |
                         +--------+---------+
                                  |
            +---------------------+---------------------+
            |                                           |
   +--------v---------+                       +---------v--------+
   | DocumentService  |                       |   ChatService    |
   | + Ingestion Orch.|                       | + RAG Orchestrator|
   |   (Unit 1)       |                       |   (Unit 2)       |
   +--------+---------+                       +---------+--------+
            |                                           |
            +---------------------+---------------------+
                                  |
            +---------------------+---------------------+
            |                     |                     |
   +--------v--------+  +--------v--------+  +---------v--------+
   | SQLite (meta)   |  | Pinecone (vec)  |  | Local uploads/   |
   +-----------------+  +-----------------+  +------------------+
                                  |
                         +--------v---------+
                         | Gemini API (LLM)  |
                         +------------------+
```

---

## Design Principles

1. **Manual RAG pipeline** — no LangChain/LlamaIndex; each stage is an explicit module (FR-4.1)
2. **Learning-friendly modularity** — clear separation: ingestion vs retrieval/generation (NFR-4.1)
3. **Free-tier only** — Pinecone Starter, Gemini Free, local embeddings (NFR-1.x)
4. **Synchronous MVP** — upload and processing block with status polling (FR-2.9)
5. **Session-only memory** — in-memory backend store + sessionStorage on frontend (FR-3.7)

---

## Components (20 total)

| ID | Component | Unit |
|----|-----------|------|
| FC-1 | App Shell | frontend |
| FC-2 | Document Management UI | frontend |
| FC-3 | Chat UI | frontend |
| FC-4 | API Client Layer | frontend |
| BC-1 | Document API Router | backend-ingestion |
| BC-2 | Ingestion Orchestrator | backend-ingestion |
| BC-3 | Text Extractor | backend-ingestion |
| BC-4 | OCR Processor | backend-ingestion |
| BC-5 | Chunking Engine | backend-ingestion |
| BC-6 | Embedding Generator | shared |
| BC-7 | Vector Store Client | shared |
| BC-8 | Document Repository | backend-ingestion |
| BC-9 | File Storage Service | backend-ingestion |
| BC-10 | Chat API Router | backend-rag |
| BC-11 | RAG Orchestrator | backend-rag |
| BC-12 | Retriever | backend-rag |
| BC-13 | Context Builder | backend-rag |
| BC-14 | Prompt Template Engine | backend-rag |
| BC-15 | Guardrails Service | backend-rag |
| BC-16 | Token Counter | backend-rag |
| BC-17 | LLM Client | backend-rag |
| BC-18 | Session Memory Store | backend-rag |
| BC-19 | Configuration Manager | shared |

See `components.md` for responsibilities and story mapping.

---

## Services (5 backend + 2 frontend)

| Service | Unit | Role |
|---------|------|------|
| DocumentService | ingestion | Document lifecycle facade |
| IngestionOrchestrator | ingestion | Sync processing pipeline |
| ChatService | rag | Q&A facade |
| RAGOrchestrator | rag | Manual RAG pipeline |
| Shared Infrastructure | shared | Embedding model + config singletons |
| Document Hooks | frontend | React Query for documents |
| Chat Hooks | frontend | React Query + session management |

See `services.md` for orchestration flows.

---

## API Contract Summary

### Documents

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/documents/upload` | Upload and synchronously index |
| GET | `/api/documents` | List all documents |
| GET | `/api/documents/{id}` | Get single document |
| DELETE | `/api/documents/{id}` | Delete document + vectors + file |
| POST | `/api/documents/{id}/reindex` | Re-process document |

### Chat

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/chat/message` | Send message, receive answer + citations |

See `component-methods.md` for full signatures and DTOs.

---

## Key Data Models

- **Document** — SQLite: metadata, status, chunk count
- **Chunk** — transient during ingestion; persisted as Pinecone vectors with metadata
- **Citation** — returned in chat response; built from retrieved ScoredChunks
- **Message** — session history turn (user + assistant)

---

## Dependency Summary

- Frontend → Backend: REST only (loose coupling)
- Ingestion → Storage: SQLite write, Pinecone write, file system
- RAG → Storage: Pinecone read, session memory (in-memory)
- Shared: EmbeddingGenerator singleton used by both units
- No circular dependencies; layered architecture enforced

See `component-dependency.md` for matrix and data flows.

---

## Repository Layout (Target)

```text
backend/
  app/
    main.py                 # FastAPI entry
    config/settings.py      # BC-19
    api/
      documents.py          # BC-1
      chat.py               # BC-10
    ingestion/
      orchestrator.py       # BC-2, SVC-2
      extractor.py          # BC-3
      ocr.py                # BC-4
      chunking.py           # BC-5
      service.py            # SVC-1
    rag/
      orchestrator.py       # BC-11, SVC-4
      retriever.py          # BC-12
      context_builder.py    # BC-13
      prompts.py            # BC-14
      guardrails.py         # BC-15
      token_counter.py      # BC-16
      llm_client.py         # BC-17
      session.py            # BC-18
      service.py            # SVC-3
    storage/
      database.py           # BC-8
      vector_store.py       # BC-7
      file_storage.py       # BC-9
      embeddings.py         # BC-6
    models/
      document.py
      chunk.py
      chat.py

frontend/
  src/
    pages/DocumentsPage.tsx
    pages/ChatPage.tsx
    components/...
    api/documents.ts
    api/chat.ts
    hooks/...
```

---

## Traceability

| Artifact | Covers |
|----------|--------|
| components.md | FR-1–FR-6, US-001–US-008 |
| component-methods.md | API contracts, DTOs, method signatures |
| services.md | Orchestration flows, FR-2.9, FR-4.5 |
| component-dependency.md | NFR-4.1 modularity, data flows |

---

## Related Documents

- `components.md` — Component definitions and responsibilities
- `component-methods.md` — Method signatures and DTOs
- `services.md` — Service orchestration patterns
- `component-dependency.md` — Dependencies and data flows
- `../plans/application-design-plan.md` — Design plan and checklist

---

## Next Stage

**Units Generation** — Decompose into implementable units with dependency graph and story mapping.
