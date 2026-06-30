# Logical Components — backend-ingestion

Logical infrastructure components that implement NFR design patterns. These are not separate deployable services — they are modules/classes within the FastAPI monolith.

---

## Component Overview

```text
+------------------------------------------------------------------+
|                        FastAPI Application                        |
|  +------------------+  +-------------------+  +----------------+ |
|  | StartupValidator |  | CORSMiddleware    |  | RequestLogger  | |
|  +------------------+  +-------------------+  +----------------+ |
|  +--------------------------------------------------------------+|
|  |                    DocumentService (Facade)                   ||
|  +--------------------------------------------------------------+|
|  | IngestionOrchestrator | UploadValidator | DocumentRepository  ||
|  +--------------------------------------------------------------+|
|  | PdfExtractor | TesseractOCR | ChunkingEngine | FileStorage   ||
|  +--------------------------------------------------------------+|
|  | EmbeddingService (singleton) | PineconeVectorStore (adapter)  ||
|  +--------------------------------------------------------------+|
+------------------------------------------------------------------+
         |              |                    |
         v              v                    v
    SQLite (WAL)   Local FS            Pinecone Cloud
```

---

## LC-1: StartupValidator

**Purpose**: Fail fast on missing configuration or unreachable dependencies at app boot.

**Checks**:
| Check | On Failure |
|-------|------------|
| `PINECONE_API_KEY` present | Exit with error message |
| Pinecone index exists + dim=384 | Exit with setup instructions |
| `uploads/` directory creatable | Exit |
| `data/` directory creatable | Exit |
| Tesseract on PATH (warning only) | Log warning, don't exit |

**NFR**: NFR-SEC-01, NFR-D-01, NFR-D-02, NFR-A-06

---

## LC-2: SettingsProvider

**Purpose**: Single source of truth for all configurable thresholds.

**Type**: `pydantic-settings` singleton, injected via FastAPI `Depends(get_settings)`.

**NFR**: NFR-M-02

---

## LC-3: UploadValidator

**Purpose**: Fail-fast validation before file persistence.

**Methods**:
- `validate_size(file) -> None`
- `validate_mime_type(filename, content_type) -> str`
- `validate_pdf_pages(file_path) -> int`
- `sanitize_filename(name) -> str`

**NFR**: NFR-SEC-02, NFR-SEC-03, BR-U-01–BR-U-06

---

## LC-4: FileStorageManager

**Purpose**: Safe local file persistence.

**Layout**:
```text
uploads/
  {document_id}/
    {sanitized_filename}
```

**Rules**:
- Paths resolved under `UPLOAD_DIR` only (no traversal)
- Create parent dirs on save
- Delete entire `{document_id}/` folder on document delete

**NFR**: NFR-D-02, NFR-SEC-05, NFR-6.3

---

## LC-5: DocumentRepository

**Purpose**: SQLite access layer for Document entity.

**Schema**:
```sql
CREATE TABLE documents (
    id TEXT PRIMARY KEY,
    filename TEXT NOT NULL,
    mime_type TEXT NOT NULL,
    file_path TEXT NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    page_count INTEGER,
    chunk_count INTEGER DEFAULT 0,
    status TEXT NOT NULL,
    error_message TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);
```

**NFR**: NFR-D-01, NFR-D-06, NFR-A-04

---

## LC-6: EmbeddingService (Singleton)

**Purpose**: Lazy-loaded sentence-transformers model with batch encoding.

**Lifecycle**:
1. First `encode()` call loads model (~30s)
2. Subsequent calls reuse cached model
3. Thread-safe for single-worker uvicorn (MVP)

**Memory**: ~500MB–1GB when loaded — acceptable for dev machine.

**NFR**: NFR-P-05, NFR-P-08, NFR-CO-02

---

## LC-7: PineconeVectorStore (Adapter)

**Purpose**: Abstract Pinecone upsert/delete/query operations.

**Interface**:
```python
class VectorStoreProtocol(Protocol):
    def upsert(self, records: list[VectorRecord]) -> int: ...
    def delete_by_document(self, document_id: str) -> None: ...
    def health_check(self) -> bool: ...
```

**Implementation details**:
- Vector ID: `{document_id}_{chunk_index}`
- Metadata filter delete: `{"document_id": {"$eq": id}}`
- Batch size: 100
- Retry: 1 attempt on transient error

**NFR**: NFR-P-06, NFR-A-03, NFR-D-04, NFR-CO-01

---

## LC-8: IngestionOrchestrator

**Purpose**: Pipeline coordinator implementing compensating transaction pattern.

**Dependencies**: LC-3 through LC-7, extractors, chunking engine

**Timing instrumentation**: Records phase durations for structured logging.

**NFR**: NFR-O-01, NFR-A-02, NFR-P-07

---

## LC-9: PdfTextExtractor

**Purpose**: pdfplumber wrapper returning ExtractionResult.

**NFR**: NFR-C-01

---

## LC-10: TesseractOCRAdapter

**Purpose**: pytesseract + pdf2image wrapper.

**Pre-check**: `shutil.which("tesseract")` before invocation.

**NFR**: NFR-A-07, NFR-C-02

---

## LC-11: ChunkingEngine

**Purpose**: Strategy-pattern chunking implementation.

**Strategies**:
| Strategy | Class | MIME |
|----------|-------|------|
| FixedSizeStrategy | 512/50 tokens | PDF |
| MarkdownHeadingStrategy | `#` split | MD |
| PlainParagraphStrategy | `\n\n` split | TXT |

**NFR**: NFR-M-01, FR-2.4, FR-2.5

---

## LC-12: PipelineTimer

**Purpose**: Lightweight phase timing utility.

```python
with timer.phase("extract"):
    result = extractor.extract(...)
# timer.phases -> {"extract_ms": 120, "chunk_ms": 45, ...}
```

**NFR**: NFR-O-01

---

## LC-13: IngestionLogger

**Purpose**: Structured log formatter for ingestion events.

**Events**: `upload_started`, `upload_validated`, `ingestion_started`, `ingestion_complete`, `ingestion_failed`, `document_deleted`

**NFR**: NFR-M-03, NFR-O-02

---

## Component Interaction — Upload Flow

```text
Client POST /upload
    -> UploadValidator
    -> FileStorageManager.save
    -> DocumentRepository.create (pending)
    -> IngestionOrchestrator
          -> PipelineTimer.start
          -> PdfTextExtractor / TextReader
          -> TesseractOCRAdapter (if needed)
          -> ChunkingEngine
          -> EmbeddingService.encode (batches)
          -> PineconeVectorStore.upsert (batches)
          -> DocumentRepository.update (indexed)
          -> IngestionLogger.info
    <- DocumentResponse
```

---

## Component Interaction — Delete Flow

```text
Client DELETE /documents/{id}
    -> DocumentRepository.get
    -> PineconeVectorStore.delete_by_document
    -> FileStorageManager.delete
    -> DocumentRepository.delete
    <- 204
```

---

## Testing Hooks

| Component | Test Approach |
|-----------|---------------|
| UploadValidator | Pure unit tests, no I/O |
| ChunkingEngine | Pure unit tests with fixtures |
| EmbeddingService | Mock model in unit tests; real model in integration |
| PineconeVectorStore | Mock adapter in unit; test index in integration |
| IngestionOrchestrator | Integration test with mocked externals |
| DocumentRepository | In-memory SQLite for tests |

**NFR**: NFR-M-04, NFR-M-05

---

## Shared with Unit 2

| Component | Usage in Unit 2 |
|-----------|-----------------|
| LC-6 EmbeddingService | `encode_query()` for retrieval |
| LC-7 PineconeVectorStore | Add `search()` method |
| LC-2 SettingsProvider | Shared config |
| LC-5 DocumentRepository | Read-only for citation filename lookup (optional) |

**Extension point**: Add `search(query_vector, top_k)` to `PineconeVectorStore` without modifying ingestion logic.

---

## File Mapping (Implementation Preview)

| Logical Component | File Path |
|-------------------|-----------|
| LC-1 StartupValidator | `app/startup.py` |
| LC-2 SettingsProvider | `app/config/settings.py` |
| LC-3 UploadValidator | `app/ingestion/validator.py` |
| LC-4 FileStorageManager | `app/storage/file_storage.py` |
| LC-5 DocumentRepository | `app/storage/database.py` |
| LC-6 EmbeddingService | `app/storage/embeddings.py` |
| LC-7 PineconeVectorStore | `app/storage/vector_store.py` |
| LC-8 IngestionOrchestrator | `app/ingestion/orchestrator.py` |
| LC-9 PdfTextExtractor | `app/ingestion/extractor.py` |
| LC-10 TesseractOCRAdapter | `app/ingestion/ocr.py` |
| LC-11 ChunkingEngine | `app/ingestion/chunking.py` |
| LC-12 PipelineTimer | `app/ingestion/timer.py` |
| LC-13 IngestionLogger | `app/ingestion/logging.py` |

---

## Logical Component-to-NFR Matrix

| Component | Primary NFRs |
|-----------|-------------|
| StartupValidator | NFR-A-06, NFR-SEC-01 |
| UploadValidator | NFR-SEC-02, NFR-SEC-03 |
| EmbeddingService | NFR-P-08, NFR-CO-02 |
| PineconeVectorStore | NFR-A-03, NFR-P-06 |
| IngestionOrchestrator | NFR-P-07, NFR-A-02 |
| DocumentRepository | NFR-D-01, NFR-A-04 |
| FileStorageManager | NFR-D-02, NFR-SEC-05 |
| PipelineTimer | NFR-O-01 |

---
