# Services

## Service Layer Overview

Services orchestrate components and enforce unit boundaries. The backend exposes two primary **application services** plus one **shared infrastructure service**.

```text
                    +---------------------+
                    |   FastAPI App       |
                    +----------+----------+
                               |
              +----------------+----------------+
              |                                 |
    +---------v---------+             +---------v---------+
    | DocumentService   |             | ChatService         |
    | (Unit 1 facade)   |             | (Unit 2 facade)   |
    +---------+---------+             +---------+---------+
              |                                 |
    +---------v---------+             +---------v---------+
    | IngestionOrchestr.|             | RAGOrchestrator     |
    +-------------------+             +---------------------+
```

---

## SVC-1: Document Service

**Unit**: backend-ingestion  
**Purpose**: Facade for all document lifecycle operations  
**Orchestrates**: BC-1 through BC-9

### Responsibilities
- Accept file uploads and initiate synchronous ingestion
- List/retrieve document metadata from SQLite
- Delete documents (SQLite + Pinecone + local file)
- Trigger re-indexing
- Enforce upload validation (size, type, page count)

### Key Operations

| Operation | Orchestration Flow |
|-----------|-------------------|
| `upload` | Validate → save file → create DB record (pending) → IngestionOrchestrator.ingest → return Document |
| `list` | DocumentRepository.list_all |
| `delete` | VectorStore.delete_by_document → FileStorage.delete → DocumentRepository.delete |
| `reindex` | VectorStore.delete_by_document → IngestionOrchestrator.reindex |

### Error Handling
- Validation errors → HTTP 400 with message
- Processing failures → status `failed` + error_message in DB; HTTP 200 with failed status (sync pipeline)

---

## SVC-2: Ingestion Orchestrator Service

**Unit**: backend-ingestion  
**Purpose**: Execute the document processing pipeline  
**Orchestrates**: BC-3, BC-4, BC-5, BC-6, BC-7, BC-8

### Pipeline Sequence

```text
1. DocumentRepository.update_status(processing)
2. TextExtractor.extract_text
3. IF needs_ocr -> OCRProcessor.ocr_pdf
4. ChunkingEngine.chunk_document
5. EmbeddingGenerator.embed_texts
6. VectorStoreClient.upsert_chunks
7. DocumentRepository.update_status(indexed, chunk_count=N)
   ON ERROR -> update_status(failed, error_message)
```

### Design Notes
- **Synchronous**: Caller blocks until complete (FR-2.9)
- **Idempotent re-index**: Deletes vectors before re-processing
- **Progress**: Status field updates; frontend polls list endpoint during processing

---

## SVC-3: Chat Service

**Unit**: backend-rag  
**Purpose**: Facade for Q&A operations  
**Orchestrates**: BC-10, BC-11

### Responsibilities
- Accept chat messages with session ID
- Delegate to RAG Orchestrator
- Return structured response with citations

### Key Operations

| Operation | Orchestration Flow |
|-----------|-------------------|
| `send_message` | RAGOrchestrator.process_query(session_id, message) |

### Pre-conditions
- At least one indexed document recommended (handled gracefully if none)

---

## SVC-4: RAG Orchestrator Service

**Unit**: backend-rag  
**Purpose**: Execute manual RAG pipeline (no LangChain/LlamaIndex)  
**Orchestrates**: BC-12 through BC-18

### Pipeline Sequence

```text
1. GuardrailsService.validate_input(query)
2. SessionMemoryStore.get_history(session_id)
3. Retriever.retrieve(query, top_k)
4. GuardrailsService.validate_retrieval(scored_chunks)
   IF fail -> return "I don't know" response
5. ContextBuilder.build_context(chunks, history)
6. PromptTemplateEngine.build_messages(context, query, history)
7. TokenCounter.trim_to_budget(messages, max_context_tokens)
8. LLMClient.generate(messages)
9. SessionMemoryStore.append_turn(session_id, query, answer)
10. Assemble ChatResponse with Citation objects from scored chunks
```

### Grounding Enforcement
- System prompt instructs: answer ONLY from provided context
- Citations built from chunks actually sent to LLM
- Low retrieval scores trigger insufficient-context response before LLM call

---

## SVC-5: Shared Infrastructure Service

**Unit**: shared  
**Purpose**: Provide singleton instances of expensive resources  
**Components**: BC-6 (Embedding Generator), BC-19 (Config), Pinecone client

### Responsibilities
- Lazy-load embedding model on first use
- Initialize Pinecone connection at startup
- Share embedding model between ingestion and retrieval

---

## Frontend Service Layer

### SVC-F1: Document Hooks (React Query)
- `useDocuments()` — list with refetch interval during processing
- `useUploadDocument()` — mutation with progress
- `useDeleteDocument()` — mutation
- `useReindexDocument()` — mutation

### SVC-F2: Chat Hooks (React Query)
- `useChatSession()` — manages session ID (UUID in sessionStorage)
- `useSendMessage()` — mutation; appends to local message state

### Session Management (Frontend)
- Generate `session_id` on first chat visit; store in `sessionStorage`
- Display message history in component state (not persisted to backend SQLite)
- On tab close: sessionStorage cleared → new session on return (US-007)

---

## Service Interaction Diagram

```text
  [Browser]
      |
      |  REST
      v
  [DocumentService] -----> [IngestionOrchestrator]
      |                          |
      |                          +--> TextExtractor
      |                          +--> OCRProcessor
      |                          +--> ChunkingEngine
      |                          +--> EmbeddingGenerator --+
      |                          +--> VectorStoreClient    |
      |                          +--> DocumentRepository   |
      |                          +--> FileStorage          |
      |                                                    |
  [ChatService] -----> [RAGOrchestrator]                   |
                           |                               |
                           +--> Retriever ------------------+(EmbeddingGenerator)
                           +--> ContextBuilder
                           +--> PromptTemplateEngine
                           +--> GuardrailsService
                           +--> TokenCounter
                           +--> LLMClient (Gemini)
                           +--> SessionMemoryStore
                           +--> VectorStoreClient (read)
```

---

## Cross-Unit Communication

| From | To | Pattern |
|------|-----|---------|
| frontend | DocumentService | REST HTTP |
| frontend | ChatService | REST HTTP |
| IngestionOrchestrator | VectorStoreClient | Direct call (same process) |
| RAGOrchestrator | VectorStoreClient | Direct call (same process) |
| IngestionOrchestrator | EmbeddingGenerator | Shared singleton |
| Retriever | EmbeddingGenerator | Shared singleton |

**No inter-process communication** — single FastAPI process, modular packages.

---

## Service-to-Requirement Mapping

| Service | Requirements |
|---------|-------------|
| DocumentService | FR-1.1–FR-1.8, FR-6.6 |
| IngestionOrchestrator | FR-2.1–FR-2.10 |
| ChatService | FR-3.1 |
| RAGOrchestrator | FR-3.2–FR-3.8, FR-4.1–FR-4.5, FR-5.1–FR-5.5 |
