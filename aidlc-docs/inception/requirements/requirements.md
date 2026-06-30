# Requirements — AI-Powered Technical Knowledge Assistant

## Intent Analysis

| Attribute | Value |
|-----------|-------|
| **User Request** | Build a RAG learning application as an AI-powered technical knowledge assistant |
| **Request Type** | New Project (greenfield) |
| **Scope Estimate** | Multiple components (frontend, backend, ingestion pipeline, vector store, LLM integration) |
| **Complexity Estimate** | Moderate — focused MVP with deferred features; manual RAG implementation adds learning depth |
| **Primary Constraint** | All technologies must be free (test/learning project) |

### Project Purpose

Hands-on learning platform to understand the complete lifecycle of a modern RAG system — document ingestion through LLM response — without replicating enterprise cloud infrastructure. Serves as preparation for a future enterprise-grade RAG architecture.

---

## Key Decisions Summary

| Decision Area | Choice |
|---------------|--------|
| LLM | Google Gemini API (Free Tier) |
| RAG Framework | None — manual pipeline implementation |
| Vector Database | Pinecone Starter (Free Tier) |
| Embeddings | `sentence-transformers/all-MiniLM-L6-v2` (local) |
| OCR | Tesseract OCR |
| Metadata Storage | SQLite |
| Deployment | Fully local (developer machine) |
| Authentication | None — single local user |
| Conversation Memory | Session-only (cleared on tab/session end) |
| Chunking | Both fixed-size (default) + structure-aware per document type |
| Guardrails | Moderate |
| Source Code Ingestion | Deferred (MVP: file uploads only) |
| Evaluation Workflows | Deferred |
| Admin Dashboard | Deferred (MVP: chat + document management) |
| Document Limits | Max 10 MB/file, max 50 pages/PDF, synchronous processing |
| MVP Success | End-to-end: upload → ask → cited answer with retrieval scores |

### Extension Configuration

| Extension | Enabled |
|-----------|---------|
| Security Baseline | No |
| Resiliency Baseline | No |
| Property-Based Testing | No |

---

## Functional Requirements

### FR-1: Document Management

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-1.1 | Users SHALL upload PDF documents | MVP |
| FR-1.2 | Users SHALL upload Markdown (`.md`) documents | MVP |
| FR-1.3 | Users SHALL upload plain text (`.txt`) documents | MVP |
| FR-1.4 | Users SHALL view a list of indexed documents with metadata (filename, type, status, chunk count, upload date) | MVP |
| FR-1.5 | Users SHALL delete indexed documents (removes from SQLite, Pinecone, and local file storage) | MVP |
| FR-1.6 | Users SHALL re-index an existing document (re-process and replace vectors) | MVP |
| FR-1.7 | System SHALL reject files exceeding 10 MB | MVP |
| FR-1.8 | System SHALL reject PDFs exceeding 50 pages | MVP |
| FR-1.9 | Git repository ingestion SHALL be deferred to a future phase | Deferred |
| FR-1.10 | ZIP archive source code ingestion SHALL be deferred to a future phase | Deferred |

### FR-2: Document Processing

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-2.1 | System SHALL extract text from PDF, Markdown, and plain text uploads | MVP |
| FR-2.2 | System SHALL perform OCR via Tesseract when PDF text extraction yields insufficient content (scanned documents) | MVP |
| FR-2.3 | System SHALL generate document metadata (filename, MIME type, page count, processing timestamp, chunk count, processing status) | MVP |
| FR-2.4 | System SHALL split documents into chunks using fixed-size strategy (512 tokens, 50-token overlap) as default | MVP |
| FR-2.5 | System SHALL support structure-aware chunking for Markdown (by headings/sections) and plain text (by paragraphs) as an optional per-document-type strategy | MVP |
| FR-2.6 | System SHALL generate embeddings locally using `all-MiniLM-L6-v2` | MVP |
| FR-2.7 | System SHALL store embeddings and chunk metadata in Pinecone | MVP |
| FR-2.8 | System SHALL persist document records and processing status in SQLite | MVP |
| FR-2.9 | Processing SHALL be synchronous with user-visible progress/status feedback | MVP |
| FR-2.10 | System SHALL handle processing failures gracefully with actionable error messages | MVP |

### FR-3: Question Answering (Chat)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-3.1 | Users SHALL ask natural language questions via a chat interface | MVP |
| FR-3.2 | System SHALL retrieve relevant chunks from Pinecone using semantic search | MVP |
| FR-3.3 | System SHALL construct LLM context from retrieved chunks | MVP |
| FR-3.4 | System SHALL generate answers using Google Gemini API (Free Tier) | MVP |
| FR-3.5 | System SHALL display source citations (document name, chunk reference, page/section where applicable) | MVP |
| FR-3.6 | System SHALL display retrieval similarity scores for each cited source | MVP |
| FR-3.7 | Conversation memory SHALL be session-only (in-memory or browser session; not persisted to SQLite) | MVP |
| FR-3.8 | System SHALL support multi-turn conversation within a session using prior turns as context | MVP |

### FR-4: RAG Pipeline (Manual Implementation)

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-4.1 | System SHALL implement the RAG pipeline without LangChain or LlamaIndex | MVP |
| FR-4.2 | Pipeline components SHALL be modular: Retriever, Context Builder, Prompt Templates, Guardrails, Token Counter, LLM Client | MVP |
| FR-4.3 | Prompt templates SHALL enforce source-grounding (answer only from retrieved context) | MVP |
| FR-4.4 | Token counter SHALL track and limit context window usage before LLM calls | MVP |
| FR-4.5 | AI Orchestrator SHALL coordinate retrieval → context building → guardrails → LLM invocation | MVP |

### FR-5: Guardrails

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-5.1 | System SHALL reject empty or whitespace-only queries | MVP |
| FR-5.2 | System SHALL enforce input length limits on user queries | MVP |
| FR-5.3 | System SHALL return "I don't know" / insufficient context response when all retrieval scores fall below configurable threshold | MVP |
| FR-5.4 | System SHALL apply basic prompt injection detection heuristics (pattern-based) on user input | MVP |
| FR-5.5 | System SHALL enforce source-grounding — LLM instructed to answer only from retrieved chunks | MVP |
| FR-5.6 | Content filtering, PII redaction, and hallucination scoring SHALL be deferred | Deferred |

### FR-6: Administration & Metrics

| ID | Requirement | Priority |
|----|-------------|----------|
| FR-6.1 | Admin dashboard with indexed document statistics SHALL be deferred | Deferred |
| FR-6.2 | Pinecone statistics dashboard SHALL be deferred | Deferred |
| FR-6.3 | Token usage metrics dashboard SHALL be deferred | Deferred |
| FR-6.4 | Processing metrics dashboard SHALL be deferred | Deferred |
| FR-6.5 | Evaluation metrics (manual or automated) SHALL be deferred | Deferred |
| FR-6.6 | Basic processing status per document (pending, processing, indexed, failed) SHALL be visible in document management UI | MVP |

### FR-7: Deferred Features (Future Phases)

| Feature | Rationale |
|---------|-----------|
| Git repository ingestion | Out of MVP scope per user decision |
| Evaluation workflows (manual + automated) | Focus MVP on core RAG pipeline |
| Admin metrics dashboard | Deferred; basic status in doc management suffices |
| Persistent conversation history | Session-only chosen for simplicity |
| Authentication / multi-user | Single local user for learning |
| Ollama / local LLM support | Gemini free tier chosen |
| ChromaDB (local vector DB) | Pinecone Starter chosen for cloud vector storage |

---

## Non-Functional Requirements

### NFR-1: Cost & Licensing

| ID | Requirement |
|----|-------------|
| NFR-1.1 | All core technologies MUST be free — no paid subscriptions required for MVP |
| NFR-1.2 | Pinecone MUST use Starter (Free Tier) — no paid subscription required for MVP |
| NFR-1.3 | Embeddings MUST run locally via sentence-transformers |
| NFR-1.4 | LLM MUST use Google Gemini Free Tier API |
| NFR-1.5 | OCR MUST use Tesseract (open source) |

### NFR-2: Deployment & Runtime

| ID | Requirement |
|----|-------------|
| NFR-2.1 | Application MUST run on developer's local machine (frontend + backend) |
| NFR-2.2 | Frontend, backend, SQLite, and embedding model MUST run locally; Pinecone handles vector storage in the cloud |
| NFR-2.3 | Gemini API key and Pinecone API key SHALL be required external credentials |
| NFR-2.4 | Docker Compose is NOT required for MVP (plain local setup) |

### NFR-3: Performance

| ID | Requirement |
|----|-------------|
| NFR-3.1 | Synchronous document processing acceptable for files up to 10 MB / 50 pages |
| NFR-3.2 | Chat response latency SHOULD be reasonable for learning use (< 30 seconds typical) |
| NFR-3.3 | Embedding generation MAY block during ingestion (acceptable for MVP scale) |

### NFR-4: Maintainability & Learning Goals

| ID | Requirement |
|----|-------------|
| NFR-4.1 | Codebase MUST be modular to support learning each RAG concept independently |
| NFR-4.2 | Manual RAG pipeline MUST expose clear separation of concerns (ingestion, retrieval, generation) |
| NFR-4.3 | Project MUST follow AI-DLC workflow for documentation and reproducibility |
| NFR-4.4 | Configuration (API keys, thresholds, chunk sizes) SHOULD be externalized (env vars / config file) |

### NFR-5: Usability

| ID | Requirement |
|----|-------------|
| NFR-5.1 | UI MUST use React + Vite + TypeScript + shadcn/ui + TailwindCSS |
| NFR-5.2 | Document upload MUST provide clear feedback (uploading, processing, success, error) |
| NFR-5.3 | Chat interface MUST clearly distinguish user messages, assistant answers, and citations |
| NFR-5.4 | Retrieval scores MUST be human-readable (e.g., similarity percentage or score) |

### NFR-6: Data & Storage

| ID | Requirement |
|----|-------------|
| NFR-6.1 | SQLite MUST store: document metadata, processing status |
| NFR-6.2 | SQLite MUST NOT store conversation history (session-only) |
| NFR-6.3 | Uploaded files MUST be stored locally on disk |
| NFR-6.4 | Pinecone MUST persist vectors in the cloud between sessions |

### NFR-7: Security (Baseline — No Extension)

| ID | Requirement |
|----|-------------|
| NFR-7.1 | Gemini and Pinecone API keys MUST NOT be committed to source control |
| NFR-7.2 | Basic input sanitization for file uploads (type validation, size limits) |
| NFR-7.3 | No authentication required (single local user, local-only deployment) |
| NFR-7.4 | Security Baseline extension rules are NOT enforced (PoC/learning project) |

---

## Technical Stack (Confirmed)

### Frontend
- React, Vite, TypeScript
- shadcn/ui, TailwindCSS
- React Query, React Router

### Backend
- FastAPI, Python 3.12+
- Manual RAG pipeline (no LangChain / LlamaIndex)

### Data & AI
- **Vector DB**: Pinecone Starter (Free Tier)
- **Embeddings**: `sentence-transformers/all-MiniLM-L6-v2`
- **LLM**: Google Gemini API (Free Tier)
- **OCR**: Tesseract
- **Metadata**: SQLite

---

## Architecture Overview

```text
                    User (local browser)
                          |
                          v
              React + Vite + shadcn/ui
                          |
                          v
                    FastAPI API
                          |
                          v
              Synchronous Processing
                          |
          +---------------+---------------+
          |               |               |
          v               v               v
      Tesseract       Chunking       Embeddings
       (OCR)      (fixed + struct)  (MiniLM-L6-v2)
                          |
                          v
                 Pinecone (Starter / Free)
                          |
                          v
                 AI Orchestrator (manual)
                          |
      +-------------------+-------------------+
      |                   |                   |
      v                   v                   v
  Retriever      Context Builder    Session Memory
      |                   |
      v                   v
 Prompt Templates    Guardrails (moderate)
      |
      v
 Token Counter
      |
      v
 Google Gemini (Free Tier)
```

---

## MVP Success Criteria

The MVP is successful when:

1. User uploads a PDF, Markdown, or text file (within size limits)
2. System processes, chunks, embeds, and indexes the document in Pinecone
3. User asks a natural language question in the chat interface
4. System retrieves relevant chunks, generates a Gemini-powered answer
5. Response displays source citations with retrieval similarity scores
6. User can view, delete, and re-index documents via document management UI

---

## Out of Scope (MVP)

- Git / ZIP source code repository ingestion
- Evaluation workflows (manual ratings, golden datasets, automated metrics)
- Admin dashboard (statistics, token usage, processing metrics)
- Persistent conversation history
- User authentication
- Ollama / local LLM
- ChromaDB or other local vector databases
- LangChain / LlamaIndex frameworks
- Background job queues for async processing
- Docker Compose setup

---

## Traceability: Questions → Requirements

| Question | Answer | Requirement Impact |
|----------|--------|------------------|
| Q1 LLM | A — Gemini Free | FR-3.4, NFR-1.4 |
| Q2 RAG Framework | C — Manual | FR-4.1–FR-4.5 |
| Q3 Repo Ingestion | B — Defer | FR-1.9, FR-1.10 |
| Q4 Deployment | A — Fully local | NFR-2.1–NFR-2.4 |
| Q5 Auth | A — No auth | NFR-7.3 |
| Q6 Memory | A — Session-only | FR-3.7, NFR-6.2 |
| Q7 Chunking | C — Both strategies | FR-2.4, FR-2.5 |
| Q8 Guardrails | B — Moderate | FR-5.1–FR-5.5 |
| Q9 Evaluation | D — Defer | FR-6.5 |
| Q10 Vector DB | A — Pinecone Starter (changed from C — ChromaDB per user request) | FR-2.7, NFR-1.2, NFR-2.2, NFR-2.3 |
| Q11 Limits | A — Small/sync | FR-1.7, FR-1.8, FR-2.9 |
| Q12 UI Scope | B — Chat + docs | FR-6.1–FR-6.4 deferred |
| Q13 Security Ext | B — No | NFR-7.4 |
| Q14 Resiliency Ext | B — No | — |
| Q15 PBT Ext | C — No | — |
| Q16 Success | A — E2E flow | MVP Success Criteria |
