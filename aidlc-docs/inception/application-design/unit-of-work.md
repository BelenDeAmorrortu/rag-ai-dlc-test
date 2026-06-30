# Unit of Work Definitions

## Overview

Three units of work for MVP implementation. Units 1 and 2 are **logical modules** within a single FastAPI backend process. Unit 3 is a separate React frontend application.

---

## Unit 1: `backend-ingestion`

### Type
Backend module (logical unit within monolith)

### Purpose
Handle document upload, validation, text extraction, OCR, chunking, embedding, and Pinecone indexing. Own document metadata in SQLite and files on local disk.

### Responsibilities
- Document API endpoints (`/api/documents/*`)
- Synchronous ingestion pipeline (extract → OCR → chunk → embed → index)
- Document CRUD in SQLite
- Local file storage (`uploads/`)
- Pinecone vector upsert and delete by document
- Processing status management (pending/processing/indexed/failed)
- Upload validation (10 MB, 50 PDF pages, allowed MIME types)

### Components Owned
| ID | Component |
|----|-----------|
| BC-1 | Document API Router |
| BC-2 | Ingestion Orchestrator |
| BC-3 | Text Extractor |
| BC-4 | OCR Processor |
| BC-5 | Chunking Engine |
| BC-8 | Document Repository |
| BC-9 | File Storage Service |

### Shared Components (Primary Owner)
| ID | Component | Notes |
|----|-----------|-------|
| BC-6 | Embedding Generator | Singleton; also used by Unit 2 |
| BC-7 | Vector Store Client | Write + delete; Unit 2 reads |
| BC-19 | Configuration Manager | Shared across backend |

### Services
- **DocumentService** (SVC-1) — lifecycle facade
- **IngestionOrchestrator** (SVC-2) — pipeline execution

### Data Owned
- **SQLite**: `documents` table (metadata, status, chunk_count)
- **Filesystem**: `uploads/{document_id}/` files
- **Pinecone**: vectors with document metadata (write/delete)

### External Dependencies
- Tesseract OCR
- sentence-transformers (`all-MiniLM-L6-v2`)
- Pinecone Starter (upsert, delete)

### Construction Stages
| Stage | Execute |
|-------|---------|
| Functional Design | Yes |
| NFR Requirements | Yes |
| NFR Design | Yes |
| Infrastructure Design | Skip |
| Code Generation | Yes |

### Code Location
```text
backend/
  app/
    api/documents.py
    ingestion/
      service.py
      orchestrator.py
      extractor.py
      ocr.py
      chunking.py
    storage/           # Primary owner (shared with Unit 2)
      database.py
      vector_store.py
      file_storage.py
      embeddings.py
    models/document.py
    config/settings.py
  tests/unit/ingestion/
  tests/integration/ingestion/
  pyproject.toml
```

---

## Unit 2: `backend-rag`

### Type
Backend module (logical unit within monolith)

### Purpose
Implement the manual RAG pipeline: semantic retrieval, context building, guardrails, prompt templates, token counting, and Gemini LLM integration. Provide chat API.

### Responsibilities
- Chat API endpoint (`/api/chat/message`)
- Manual RAG orchestration (no LangChain/LlamaIndex)
- Pinecone semantic search (read)
- Session-only conversation memory (in-memory)
- Moderate guardrails (input validation, injection heuristics, retrieval threshold)
- Source-grounded prompt construction
- Citation and similarity score assembly in responses

### Components Owned
| ID | Component |
|----|-----------|
| BC-10 | Chat API Router |
| BC-11 | RAG Orchestrator |
| BC-12 | Retriever |
| BC-13 | Context Builder |
| BC-14 | Prompt Template Engine |
| BC-15 | Guardrails Service |
| BC-16 | Token Counter |
| BC-17 | LLM Client |
| BC-18 | Session Memory Store |

### Shared Components (Consumer)
| ID | Component | Notes |
|----|-----------|-------|
| BC-6 | Embedding Generator | Query embedding for retrieval |
| BC-7 | Vector Store Client | Search/read only |
| BC-19 | Configuration Manager | API keys, thresholds |

### Services
- **ChatService** (SVC-3) — Q&A facade
- **RAGOrchestrator** (SVC-4) — pipeline execution

### Data Owned
- **In-memory**: session conversation history (not SQLite)
- **Reads**: Pinecone vectors (no write)

### External Dependencies
- Google Gemini API (Free Tier)
- Pinecone Starter (query)
- Shared Embedding Generator (local)

### Prerequisites
- Unit 1 complete — documents must be indexed in Pinecone before meaningful retrieval

### Construction Stages
| Stage | Execute |
|-------|---------|
| Functional Design | Yes |
| NFR Requirements | Yes |
| NFR Design | Yes |
| Infrastructure Design | Skip |
| Code Generation | Yes |

### Code Location
```text
backend/
  app/
    api/chat.py
    rag/
      service.py
      orchestrator.py
      retriever.py
      context_builder.py
      prompts.py
      guardrails.py
      token_counter.py
      llm_client.py
      session.py
    models/chat.py
  tests/unit/rag/
  tests/integration/rag/
```

---

## Unit 3: `frontend`

### Type
Standalone frontend application

### Purpose
Provide React UI for document management and chat Q&A with citations. Consume backend REST API.

### Responsibilities
- Document upload with processing status feedback
- Document list with metadata and status
- Delete and re-index actions
- Chat interface with multi-turn session (sessionStorage)
- Citation and retrieval score display
- Visual distinction of user/assistant/citation content

### Components Owned
| ID | Component |
|----|-----------|
| FC-1 | App Shell |
| FC-2 | Document Management UI |
| FC-3 | Chat UI |
| FC-4 | API Client Layer |

### Data Owned
- **Browser sessionStorage**: chat session ID
- **Component state**: message history display (not persisted to backend SQLite)

### External Dependencies
- Backend REST API (Units 1 + 2)

### Prerequisites
- Units 1 and 2 API endpoints available

### Construction Stages
| Stage | Execute |
|-------|---------|
| Functional Design | Skip |
| NFR Requirements | Skip |
| NFR Design | Skip |
| Infrastructure Design | Skip |
| Code Generation | Yes |

### Code Location
```text
frontend/
  src/
    main.tsx
    App.tsx
    pages/
      DocumentsPage.tsx
      ChatPage.tsx
    components/
      documents/
        DocumentUpload.tsx
        DocumentList.tsx
        DocumentRow.tsx
      chat/
        ChatWindow.tsx
        MessageBubble.tsx
        CitationPanel.tsx
      layout/
        AppShell.tsx
        Navbar.tsx
    api/
      client.ts
      documents.ts
      chat.ts
    hooks/
      useDocuments.ts
      useChatSession.ts
      useSendMessage.ts
    types/
      document.ts
      chat.ts
  package.json
  vite.config.ts
  tailwind.config.ts
```

---

## Greenfield Code Organization Strategy

### Repository Root Layout
```text
rag-ai-dlc-test/
├── backend/                 # Python 3.12+ FastAPI (Units 1 + 2)
├── frontend/                # React + Vite + TypeScript (Unit 3)
├── .env.example             # API keys template (never commit secrets)
├── README.md                # Setup and run instructions
└── aidlc-docs/              # Documentation only (never app code)
```

### Backend Monolith Integration
- Single `main.py` registers both `documents` and `chat` routers
- Units 1 and 2 developed sequentially but deploy as one process
- Shared `storage/` module initialized at app startup
- Embedding model loaded lazily on first use (shared singleton)

### Frontend-Backend Contract
- REST JSON over HTTP
- Base URL configurable via `VITE_API_URL` (default `http://localhost:8000`)
- CORS enabled on backend for local dev

### Testing Strategy (Preview)
| Unit | Test Location |
|------|---------------|
| backend-ingestion | `backend/tests/unit/ingestion/`, `backend/tests/integration/` |
| backend-rag | `backend/tests/unit/rag/`, `backend/tests/integration/` |
| frontend | `frontend/src/**/*.test.tsx` (optional for MVP) |

---

## Unit Summary Table

| Unit | Type | Stories | Design Stages | Build Order |
|------|------|---------|---------------|-------------|
| backend-ingestion | Backend module | US-001–US-004 | FD + NFR + Code | 1 |
| backend-rag | Backend module | US-005–US-008 | FD + NFR + Code | 2 |
| frontend | Frontend app | US-001–US-008 (UI) | Code only | 3 |

---

## Requirements Coverage by Unit

| Requirement Group | Unit |
|-------------------|------|
| FR-1 Document Management | backend-ingestion (+ frontend UI) |
| FR-2 Document Processing | backend-ingestion |
| FR-3 Question Answering | backend-rag (+ frontend UI) |
| FR-4 RAG Pipeline | backend-rag (+ ingestion for indexing) |
| FR-5 Guardrails | backend-rag |
| FR-6.6 Processing Status | backend-ingestion (+ frontend UI) |
| NFR-5 Usability | frontend |
| NFR-6 Data & Storage | backend-ingestion (primary), backend-rag (session) |

---

## Deferred Scope (Not in Any Unit)

- Admin dashboard (FR-6.1–FR-6.4)
- Evaluation workflows (FR-6.5)
- Git/ZIP repository ingestion (FR-1.9–FR-1.10)
- Authentication / multi-user
- Infrastructure Design / deployment IaC
