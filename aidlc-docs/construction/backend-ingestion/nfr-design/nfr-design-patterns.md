# NFR Design Patterns — backend-ingestion

Patterns that implement NFR requirements for the document ingestion unit. PoC-appropriate — no enterprise resiliency extension.

---

## 1. Singleton Resource Pattern (Performance)

**Addresses**: NFR-P-08, NFR-M-01

**Problem**: Loading `sentence-transformers` model on every request is prohibitively slow (~30s).

**Pattern**:
```python
class EmbeddingService:
    _instance: EmbeddingService | None = None
    _model: SentenceTransformer | None = None

    @classmethod
    def get_instance(cls) -> EmbeddingService:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def encode(self, texts: list[str]) -> list[list[float]]:
        if self._model is None:
            self._model = SentenceTransformer(settings.embedding_model)
        return self._model.encode(texts, normalize_embeddings=True)
```

**Application**: Shared between ingestion (batch) and Unit 2 retriever (query). Initialized lazily on first embed call.

---

## 2. Batch Processing Pattern (Performance)

**Addresses**: NFR-P-05, NFR-P-06

**Problem**: Individual embedding/upsert calls are inefficient.

**Pattern**:
```text
chunks [c1..cN]
    |
    v
split into batches of 32 --> EmbeddingService.encode(batch)
    |
    v
split vectors into batches of 100 --> VectorStore.upsert(batch)
```

**Configuration**: `EMBEDDING_BATCH_SIZE=32`, `PINECONE_UPSERT_BATCH_SIZE=100`

---

## 3. Compensating Transaction Pattern (Reliability)

**Addresses**: NFR-A-03, BR-I-07

**Problem**: Partial Pinecone upsert leaves inconsistent state.

**Pattern**:
```text
TRY:
    upsert batch 1..N
CATCH UpsertError:
    delete_by_document(document_id)  # rollback
    raise IngestionError("vector store error")
    set status = failed
```

**Scope**: Best-effort rollback — delete all vectors for document_id on any batch failure.

---

## 4. Fail-Fast Validation Pattern (Security + Performance)

**Addresses**: NFR-SEC-02, NFR-SEC-03, BR-U-01–BR-U-06

**Problem**: Invalid uploads should reject before expensive processing.

**Pattern** — validation pipeline at API boundary:
```text
1. Check Content-Length / file.size <= MAX
2. Validate extension in [.pdf, .md, .txt]
3. Sanitize filename (Path.name, strip ..)
4. Sniff magic bytes for PDF (%PDF-) if extension is .pdf
5. For PDF: count pages BEFORE save (reject > 50)
6. THEN save file and start pipeline
```

**Order matters**: Cheap checks first, expensive checks last.

---

## 5. Status State Machine Pattern (Reliability)

**Addresses**: NFR-A-02, BR-S-01–BR-S-06

**Pattern**:
```text
pending -> processing -> indexed
              |
              +-> failed (terminal until re-index)
```

**Implementation**:
- `DocumentRepository.update_status()` is the single mutation point
- Orchestrator wraps pipeline in try/finally; always sets terminal state
- HTTP response reflects final state (sync model)

---

## 6. Structured Logging Pattern (Observability)

**Addresses**: NFR-O-01, NFR-O-02, NFR-M-03

**Pattern**:
```python
logger.info(
    "ingestion_complete",
    extra={
        "document_id": doc_id,
        "duration_ms": elapsed,
        "chunk_count": n,
        "phases": {"extract_ms": ..., "chunk_ms": ..., "embed_ms": ..., "index_ms": ...},
    },
)
```

**Log levels**:
- INFO: pipeline start/complete, phase timings
- WARNING: file delete after partial failure
- ERROR: pipeline exceptions with stack trace (no API keys in logs)

---

## 7. Configuration Externalization Pattern (Maintainability)

**Addresses**: NFR-M-02, NFR-4.4

**Pattern**: `pydantic-settings` BaseSettings loaded once at startup.

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    pinecone_api_key: str
    # ... all thresholds
```

**Startup validation**: Fail fast if `PINECONE_API_KEY` missing or Pinecone index unreachable.

---

## 8. Adapter Pattern for External Services

**Addresses**: NFR-A-06, NFR-A-07, NFR-C-04

**Problem**: Direct SDK calls scattered in business logic reduce testability.

**Pattern**:

| Adapter | Wraps | Interface |
|---------|-------|-----------|
| `PineconeVectorStore` | pinecone-client | upsert, delete_by_document, health_check |
| `TesseractOCR` | pytesseract | ocr_pdf |
| `PdfTextExtractor` | pdfplumber | extract_text |

**Benefits**: Mock adapters in unit tests; swap implementations without changing orchestrator.

---

## 9. Retry-with-Backoff Pattern (Limited)

**Addresses**: Transient Pinecone network errors

**Pattern**:
```python
@retry(max_attempts=2, backoff_ms=500, exceptions=(PineconeException,))
def upsert_batch(records): ...
```

**Scope**: Pinecone upsert/delete only — 1 retry max. No retries on validation or OCR failures.

**Not applied to**: Embedding (local), SQLite, file I/O.

---

## 10. SQLite WAL Mode Pattern (Concurrency)

**Addresses**: NFR-S-03, NFR-A-04

**Pattern**:
```python
engine = create_engine(
    f"sqlite:///{db_path}",
    connect_args={"check_same_thread": False},
)
# PRAGMA journal_mode=WAL on connect
```

**Rationale**: List endpoint can read while upload writes metadata.

---

## 11. Localhost Binding Pattern (Security)

**Addresses**: NFR-SEC-04

**Pattern**:
```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

**CORS**:
```python
CORSMiddleware(allow_origins=settings.cors_origins, ...)
```

---

## 12. Graceful Degradation Pattern (OCR)

**Addresses**: NFR-A-07

**Pattern**:
```text
IF needs_ocr AND tesseract_not_found:
    status = failed
    error = "OCR unavailable. Install Tesseract: brew install tesseract"
ELSE IF needs_ocr:
    run OCR
```

No silent skip — user gets actionable feedback.

---

## Patterns Explicitly NOT Used (MVP)

| Pattern | Reason |
|---------|--------|
| Circuit Breaker | Single user, local dev; overkill |
| Message Queue | Sync processing requirement |
| Cache (Redis) | No repeated reads of same embeddings in ingestion |
| Connection Pool (external) | SQLite + single Pinecone client sufficient |
| Rate Limiter | Local single user |
| Health Check K8s probes | No container deployment |

---

## Pattern-to-NFR Traceability

| Pattern | NFR IDs |
|---------|---------|
| Singleton Resource | NFR-P-08 |
| Batch Processing | NFR-P-05, NFR-P-06 |
| Compensating Transaction | NFR-A-03 |
| Fail-Fast Validation | NFR-SEC-02, NFR-SEC-03 |
| Status State Machine | NFR-A-02 |
| Structured Logging | NFR-O-01, NFR-O-02 |
| Configuration Externalization | NFR-M-02 |
| Adapter | NFR-M-04, NFR-M-05 |
| Retry-with-Backoff | NFR-A-06 |
| SQLite WAL | NFR-S-03, NFR-A-04 |
| Localhost Binding | NFR-SEC-04 |
| Graceful Degradation | NFR-A-07 |

---
