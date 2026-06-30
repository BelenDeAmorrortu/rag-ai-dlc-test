# Components

## Overview

Three logical units map to physical modules in a **modular monolith** FastAPI backend plus a React frontend.

```text
frontend/                    backend/
  UI Components                api/ (HTTP layer)
  API Client                   ingestion/ (Unit 1)
                               rag/ (Unit 2)
                               storage/ (shared)
                               config/ (shared)
```

---

## Frontend Components

### FC-1: App Shell
- **Purpose**: Root layout, routing, global providers
- **Responsibilities**: React Router navigation; React Query provider; theme (shadcn/ui)
- **Interfaces**: Routes to Document Management and Chat pages

### FC-2: Document Management UI
- **Purpose**: Upload, list, delete, re-index documents
- **Responsibilities**: File upload form; document table with status/metadata; delete/re-index actions; processing feedback
- **Interfaces**: Calls Document API via React Query hooks
- **Stories**: US-001, US-002, US-003, US-004

### FC-3: Chat UI
- **Purpose**: Q&A interface with citations
- **Responsibilities**: Message input/display; session ID management; citation and score rendering; multi-turn history (client-side display)
- **Interfaces**: Calls Chat API via React Query hooks
- **Stories**: US-005, US-006, US-007, US-008

### FC-4: API Client Layer
- **Purpose**: Typed HTTP client for backend
- **Responsibilities**: Request/response types; error handling; session ID header injection
- **Interfaces**: `documentsApi`, `chatApi`

---

## Backend — Ingestion Unit (Unit 1)

### BC-1: Document API Router
- **Purpose**: HTTP endpoints for document lifecycle
- **Responsibilities**: Upload, list, get, delete, re-index endpoints; request validation (size, type)
- **Interfaces**: REST `/api/documents/*`

### BC-2: Ingestion Orchestrator
- **Purpose**: Coordinate synchronous document processing pipeline
- **Responsibilities**: Invoke extract → OCR (if needed) → chunk → embed → index; update status; error handling
- **Interfaces**: Called by Document API Router

### BC-3: Text Extractor
- **Purpose**: Extract raw text from uploaded files
- **Responsibilities**: PDF text extraction; Markdown/plain text reading; detect insufficient text for OCR trigger
- **Interfaces**: Input: file path + MIME type → Output: extracted text + page map

### BC-4: OCR Processor
- **Purpose**: Tesseract OCR for scanned PDFs
- **Responsibilities**: Run OCR when text extraction insufficient; return text with page boundaries
- **Interfaces**: Input: file path → Output: OCR text

### BC-5: Chunking Engine
- **Purpose**: Split documents into retrievable chunks
- **Responsibilities**: Fixed-size chunking (512 tokens, 50 overlap); structure-aware chunking (MD headings, text paragraphs); attach chunk metadata
- **Interfaces**: Input: text + document type → Output: list of Chunk objects

### BC-6: Embedding Generator
- **Purpose**: Local vector embedding generation
- **Responsibilities**: Load `all-MiniLM-L6-v2`; batch-embed chunks
- **Interfaces**: Input: text chunks → Output: float vectors (384-dim)

### BC-7: Vector Store Client (Write)
- **Purpose**: Pinecone upsert/delete operations
- **Responsibilities**: Upsert chunk vectors with metadata; delete vectors by document_id; query index stats (internal)
- **Interfaces**: Pinecone SDK wrapper

### BC-8: Document Repository
- **Purpose**: SQLite persistence for document metadata
- **Responsibilities**: CRUD document records; status transitions (pending/processing/indexed/failed)
- **Interfaces**: SQLAlchemy or sqlite3 adapter

### BC-9: File Storage Service
- **Purpose**: Local file persistence
- **Responsibilities**: Save uploaded files; delete on document removal; resolve paths for re-index
- **Interfaces**: Input: UploadFile → Output: stored path

---

## Backend — RAG Unit (Unit 2)

### BC-10: Chat API Router
- **Purpose**: HTTP endpoints for Q&A
- **Responsibilities**: Accept question + session ID; return answer, citations, scores
- **Interfaces**: REST `/api/chat/*`

### BC-11: RAG Orchestrator
- **Purpose**: Coordinate retrieval → context → guardrails → LLM
- **Responsibilities**: Pipeline execution; error handling; response assembly
- **Interfaces**: Input: query + session → Output: ChatResponse

### BC-12: Retriever
- **Purpose**: Semantic search over Pinecone
- **Responsibilities**: Embed query; top-k similarity search; return chunks with scores
- **Interfaces**: Uses Embedding Generator + Vector Store Client (Read)

### BC-13: Context Builder
- **Purpose**: Assemble LLM context from retrieved chunks and session history
- **Responsibilities**: Format chunks; include prior turns; respect token budget
- **Interfaces**: Input: chunks + history → Output: context string

### BC-14: Prompt Template Engine
- **Purpose**: Build grounded prompts
- **Responsibilities**: System/user prompt templates; source-grounding instructions
- **Interfaces**: Input: context + query → Output: prompt messages

### BC-15: Guardrails Service
- **Purpose**: Input validation and safety checks
- **Responsibilities**: Empty query rejection; length limits; injection heuristics; low-score threshold check
- **Interfaces**: Input: query + retrieval scores → Output: pass/fail + reason

### BC-16: Token Counter
- **Purpose**: Track and limit context window usage
- **Responsibilities**: Count tokens in context + history; trim history if over limit
- **Interfaces**: Input: messages → Output: trimmed messages within budget

### BC-17: LLM Client
- **Purpose**: Google Gemini API integration
- **Responsibilities**: Send prompt; parse response; handle API errors
- **Interfaces**: Input: messages → Output: generated text

### BC-18: Session Memory Store
- **Purpose**: In-memory conversation history per session
- **Responsibilities**: Store/retrieve turns by session ID; clear on expiry; not persisted to SQLite
- **Interfaces**: Input: session_id → Output: message history

---

## Shared Backend Components

### BC-19: Configuration Manager
- **Purpose**: Centralized env-based settings
- **Responsibilities**: API keys, chunk sizes, thresholds, paths, Pinecone index name
- **Interfaces**: `Settings` singleton loaded from `.env`

### BC-20: Embedding Generator (Shared)
- **Note**: BC-6 used by both ingestion (batch) and RAG (query embedding). Single shared instance.

---

## Component-to-Unit Mapping

| Component | Unit |
|-----------|------|
| FC-1 – FC-4 | frontend |
| BC-1 – BC-9 | backend-ingestion |
| BC-10 – BC-18 | backend-rag |
| BC-19 – BC-20 | shared (backend) |

---

## Component-to-Story Mapping

| Story | Primary Components |
|-------|-------------------|
| US-001 | FC-2, BC-1, BC-2, BC-3–BC-9 |
| US-002 | FC-2, BC-1, BC-8 |
| US-003 | FC-2, BC-1, BC-7, BC-8, BC-9 |
| US-004 | FC-2, BC-1, BC-2 |
| US-005 | FC-3, BC-10, BC-11–BC-17 |
| US-006 | FC-3, BC-10, BC-11, BC-18 |
| US-007 | FC-3, BC-18 |
| US-008 | FC-3, BC-11, BC-12 |
