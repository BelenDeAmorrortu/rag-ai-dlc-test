# Component Dependencies

## Dependency Matrix

Rows depend on columns (row → column).

| Component | Config | FileStorage | DocRepo | TextExt | OCR | Chunk | Embed | VectorStore | SessionMem | Guardrails | TokenCnt | LLM | Retriever | CtxBuild | PromptTpl |
|-----------|--------|-------------|---------|---------|-----|-------|-------|-------------|------------|------------|----------|-----|-----------|----------|-----------|
| Document API | x | | x | | | | | | | | | | | | |
| Ingestion Orch. | x | x | x | x | x | x | x | x | | | | | | | |
| Text Extractor | x | | | | | | | | | | | | | | |
| OCR Processor | x | | | | | | | | | | | | | | |
| Chunking Engine | x | | | | | | | | | | | | | | |
| Embedding Gen. | x | | | | | | | | | | | | | | |
| Vector Store | x | | | | | | | | | | | | | | |
| Document Repo | x | | | | | | | | | | | | | | |
| File Storage | x | | | | | | | | | | | | | | |
| Chat API | x | | | | | | | | | | | | | | |
| RAG Orchestrator | x | | | | | | | x | x | x | x | x | x | x | x |
| Retriever | x | | | | | | x | x | | | | | | | |
| Context Builder | x | | | | | | | | x | | x | | | | |
| Prompt Template | x | | | | | | | | | | | | | | |
| Guardrails | x | | | | | | | | | | | | | | |
| Token Counter | x | | | | | | | | | | | | | | |
| LLM Client | x | | | | | | | | | | | | | | |
| Session Memory | x | | | | | | | | | | | | | | |

---

## Layered Architecture

```text
+--------------------------------------------------+
|  LAYER 4: API (HTTP)                              |
|  Document API Router  |  Chat API Router          |
+--------------------------------------------------+
|  LAYER 3: Application Services                    |
|  DocumentService      |  ChatService              |
+--------------------------------------------------+
|  LAYER 2: Domain Orchestrators                    |
|  IngestionOrchestrator |  RAGOrchestrator          |
+--------------------------------------------------+
|  LAYER 1: Infrastructure / Adapters               |
|  TextExtractor | OCR | Chunking | Embedding       |
|  VectorStore | DocumentRepo | FileStorage         |
|  Retriever | ContextBuilder | PromptTemplate      |
|  Guardrails | TokenCounter | LLMClient            |
|  SessionMemoryStore | Config                      |
+--------------------------------------------------+
|  LAYER 0: External Systems                        |
|  Pinecone | Gemini API | Tesseract | SQLite | FS  |
+--------------------------------------------------+
```

**Dependency rule**: Higher layers depend on lower layers only. No circular dependencies.

---

## Unit Boundary Dependencies

```text
frontend
    |
    | HTTP (REST)
    v
backend (monolith)
    +-- ingestion/  (Unit 1)
    |       depends on: storage/, config/, external (Pinecone write, Tesseract, embeddings)
    |
    +-- rag/        (Unit 2)
    |       depends on: storage/ (read-only vector), config/, external (Pinecone read, Gemini)
    |
    +-- storage/    (shared)
            SQLite, FileStorage, EmbeddingGenerator singleton
```

**Build order**: storage/config → ingestion → rag → frontend

---

## Data Flow — Document Upload

```text
User -> FC-2 (Upload UI)
         -> FC-4 POST /api/documents/upload
              -> DocumentService.upload
                   -> FileStorage.save
                   -> DocumentRepo.create (pending)
                   -> IngestionOrchestrator.ingest
                        -> TextExtractor / OCR
                        -> ChunkingEngine
                        -> EmbeddingGenerator
                        -> VectorStore.upsert
                        -> DocumentRepo.update (indexed)
              <- DocumentResponse
         <- UI shows status
```

---

## Data Flow — Chat Query

```text
User -> FC-3 (Chat UI)
         -> FC-4 POST /api/chat/message {session_id, message}
              -> ChatService.send_message
                   -> RAGOrchestrator.process_query
                        -> Guardrails (input)
                        -> SessionMemory.get_history
                        -> Retriever (embed query -> Pinecone search)
                        -> Guardrails (scores)
                        -> ContextBuilder
                        -> PromptTemplateEngine
                        -> TokenCounter.trim
                        -> LLMClient (Gemini)
                        -> SessionMemory.append
                   <- ChatResponse {answer, citations, scores}
         <- UI renders answer + citations
```

---

## Data Flow — Document Delete

```text
User -> FC-2 Delete action
         -> FC-4 DELETE /api/documents/{id}
              -> DocumentService.delete
                   -> VectorStore.delete_by_document
                   -> FileStorage.delete
                   -> DocumentRepo.delete
```

---

## External System Dependencies

| External System | Used By | Operations | Free Tier |
|----------------|---------|------------|-----------|
| Pinecone | VectorStoreClient | upsert, delete, query | Starter |
| Google Gemini | LLMClient | generate | Free Tier |
| Tesseract | OCRProcessor | OCR | Open source |
| sentence-transformers | EmbeddingGenerator | embed | Local/free |
| SQLite | DocumentRepository | CRUD | Local/free |
| Local filesystem | FileStorageService | read/write/delete | Local/free |

---

## Frontend Dependencies

```text
FC-1 App Shell
  └── FC-2 Document Management UI
  └── FC-3 Chat UI
        └── FC-4 API Client
              └── backend REST API
```

**No direct frontend access** to Pinecone, Gemini, or SQLite.

---

## Coupling & Modularity Notes

| Concern | Decision |
|---------|----------|
| Embedding model sharing | Single singleton in `storage/` — avoids duplicate model load |
| Pinecone client | Single wrapper; ingestion writes, RAG reads |
| SQLite schema | Owned by `storage/models.py`; both units read document metadata |
| Session memory | Isolated in `rag/session.py`; no ingestion dependency |
| Frontend-backend | Loose coupling via REST + typed DTOs |

---

## Pinecone Metadata Schema

Vectors stored with metadata for filtering and citation:

```json
{
  "document_id": "uuid",
  "document_name": "report.pdf",
  "chunk_index": 3,
  "page_number": 12,
  "section_title": "Installation",
  "text_preview": "first 200 chars..."
}
```

**Index strategy**: Single Pinecone index; filter by `document_id` when needed; global semantic search for chat queries.

---

## Communication Patterns

| Pattern | Usage |
|---------|-------|
| **Synchronous request/response** | All API calls (upload blocks until indexed) |
| **Direct method calls** | Backend inter-component (same process) |
| **Polling** | Frontend refetches document list while status = processing |
| **Session ID header/body** | Chat multi-turn context via `session_id` in request body |

No message queues, WebSockets, or event buses in MVP.
