# Unit of Work Dependencies

## Build Sequence (Mandatory)

```text
  Step 1                Step 2                Step 3
+-------------+       +-------------+       +-------------+
| backend-    |       | backend-    |       | frontend    |
| ingestion   | ----> | rag         | ----> |             |
| (Unit 1)    |       | (Unit 2)    |       | (Unit 3)    |
+-------------+       +-------------+       +-------------+
      |                     |                     |
      v                     v                     v
  Pinecone write      Pinecone read         REST consumer
  SQLite write        Session memory        of both APIs
  File storage        Gemini API
```

**Rule**: Unit 2 cannot be integration-tested without Unit 1 indexed documents. Unit 3 requires both API surfaces.

---

## Dependency Matrix

Row **depends on** column.

| Unit | backend-ingestion | backend-rag | frontend | Pinecone | Gemini | SQLite | Local FS | Embeddings |
|------|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| **backend-ingestion** | — | | | write | | write | write | write |
| **backend-rag** | indexed data | — | | read | call | read* | | read |
| **frontend** | API | API | — | | | | | |

*backend-rag reads document metadata indirectly via citation assembly (document names from Pinecone metadata); no direct SQLite writes.

---

## Inter-Unit Interfaces

### Unit 1 → Unit 2 (Data Contract)

Unit 2 depends on vectors and metadata written by Unit 1:

| Contract | Provider | Consumer | Description |
|----------|----------|----------|-------------|
| Pinecone vectors | backend-ingestion | backend-rag | Chunks indexed with metadata schema |
| Document existence | backend-ingestion | backend-rag | At least one `indexed` document for meaningful retrieval |
| Embedding model | backend-ingestion (owner) | backend-rag | Shared singleton, same vector dimensions (384) |

**Pinecone metadata schema** (defined by Unit 1, consumed by Unit 2):
```json
{
  "document_id": "uuid",
  "document_name": "filename.pdf",
  "chunk_index": 0,
  "page_number": 1,
  "section_title": "Introduction",
  "text_preview": "..."
}
```

### Unit 1 → Unit 3 (API Contract)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/documents/upload` | POST | Upload + index |
| `/api/documents` | GET | List documents |
| `/api/documents/{id}` | GET | Get document |
| `/api/documents/{id}` | DELETE | Delete document |
| `/api/documents/{id}/reindex` | POST | Re-index |

### Unit 2 → Unit 3 (API Contract)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/chat/message` | POST | Send question, receive answer + citations |

**Request**: `{ session_id: string, message: string }`  
**Response**: `{ answer: string, citations: Citation[], session_id: string }`

---

## Shared Module Dependencies

```text
                    +------------------+
                    |  backend/app/    |
                    |  storage/        |
                    +--------+---------+
                             |
              +--------------+--------------+
              |                             |
    +---------v---------+         +---------v---------+
    | Unit 1 (owner)    |         | Unit 2 (consumer) |
    | - database.py     |         | - retriever uses  |
    | - vector_store.py |         |   vector_store    |
    | - file_storage.py |         | - retriever uses  |
    | - embeddings.py   |         |   embeddings      |
    +-------------------+         +-------------------+
```

**Ownership rule**: Unit 1 owns `storage/` implementation. Unit 2 imports but does not modify storage modules during its code generation (extend only via agreed interfaces).

---

## Runtime Dependencies

### Unit 1: backend-ingestion

| Dependency | Type | Required At |
|------------|------|-------------|
| Python 3.12+ | Runtime | Dev/build |
| FastAPI, uvicorn | Framework | Dev/build |
| PyPDF2 / pdfplumber | Library | Text extraction |
| pytesseract + Tesseract binary | Library + system | OCR |
| sentence-transformers | Library | Embeddings |
| pinecone-client | Library | Vector store |
| SQLAlchemy / aiosqlite | Library | SQLite |
| python-multipart | Library | File upload |

### Unit 2: backend-rag

| Dependency | Type | Required At |
|------------|------|-------------|
| google-generativeai | Library | Gemini API |
| pinecone-client | Library | Vector search |
| tiktoken / custom | Library | Token counting |
| Unit 1 storage modules | Internal | Embeddings + vector read |

### Unit 3: frontend

| Dependency | Type | Required At |
|------------|------|-------------|
| React 18+, Vite | Framework | Dev/build |
| TypeScript | Language | Dev/build |
| shadcn/ui, TailwindCSS | UI | Components |
| @tanstack/react-query | Library | Data fetching |
| react-router-dom | Library | Routing |

---

## Circular Dependency Prevention

| Potential Cycle | Prevention |
|-----------------|------------|
| ingestion ↔ rag | Unidirectional: ingestion writes, rag reads |
| rag → ingestion import | RAG must not import ingestion business logic; only `storage/` |
| frontend ↔ backend | Frontend HTTP only; no shared code packages |

---

## Integration Test Checkpoints

| After Unit | Integration Test |
|------------|-----------------|
| Unit 1 | Upload PDF → verify SQLite record + Pinecone vectors |
| Unit 2 | Query indexed doc → verify retrieval + Gemini response + citations |
| Unit 3 | E2E browser flow: upload → ask → see citations |
| Build and Test | Full MVP success criteria (all 6 points) |

---

## Parallelization Opportunities

| Can Parallelize | Cannot Parallelize |
|-----------------|-------------------|
| Frontend UI mockups with mock API (optional) | Unit 2 before Unit 1 complete |
| Unit 1 unit tests during development | Unit 3 before backend APIs exist |
| Documentation updates | Pinecone indexing before RAG retrieval tests |

**Recommended**: Strict sequential — Unit 1 → Unit 2 → Unit 3.

---

## Version & Contract Stability

| Interface | Stability Owner | Change Impact |
|-----------|----------------|---------------|
| REST API DTOs | Both backend units | Frontend breaks if changed |
| Pinecone metadata schema | Unit 1 | Unit 2 retrieval/citations break |
| SQLite schema | Unit 1 | Unit 1 only (RAG uses Pinecone metadata) |
| Chat session format | Unit 2 + frontend | Session memory behavior |

---

## Dependency Diagram

```text
                    +-------------+
                    |  frontend   |
                    +------+------+
                           | HTTP
              +------------+------------+
              |                         |
       +------v------+           +------v------+
       |  Unit 1     |           |  Unit 2     |
       |  ingestion  |           |  rag        |
       +------+------+           +------+------+
              |                         |
              |    +----------------+     |
              +--> | storage/       | <---+
                   | (shared)       |
                   +-------+--------+
                           |
         +-----------------+-----------------+
         |                 |                 |
    +----v----+      +-----v-----+     +-----v-----+
    | SQLite  |      | Pinecone  |     | Gemini    |
    +---------+      +-----------+     +-----------+
         |
    +----v----+
    | uploads/|
    +---------+
```
