# Business Logic Model — backend-ingestion

## Overview

The ingestion unit implements a **synchronous pipeline** orchestrated by `IngestionOrchestrator`, exposed via `DocumentService` and the Document API.

---

## Service Layer Model

```text
Document API Router
        |
        v
DocumentService (facade)
   |         |         |         |
   v         v         v         v
 upload    list     delete    reindex
   |                   |         |
   v                   |         v
IngestionOrchestrator <-+---------+
   |
   +-- TextExtractor
   +-- OCRProcessor (conditional)
   +-- ChunkingEngine
   +-- EmbeddingGenerator
   +-- VectorStoreClient
   +-- DocumentRepository
   +-- FileStorageService
```

---

## Workflow 1: Upload and Index (US-001)

```text
START upload(file)
  |
  v
[Validate file] --fail--> RETURN 400
  |
  v
[Generate document_id (UUID)]
  |
  v
[FileStorage.save] --> path
  |
  v
[DocumentRepository.create] --> status=pending
  |
  v
[IngestionOrchestrator.ingest(document_id, path, mime_type)]
  |
  v
RETURN DocumentResponse (final status)
END
```

### Ingestion Pipeline (Detailed)

```text
START ingest(document_id, file_path, mime_type)
  |
  v
[Update status -> processing]
  |
  v
[TextExtractor.extract(file_path, mime_type)]
  |
  +-- needs_ocr? --YES--> [OCRProcessor.ocr_pdf(file_path)]
  |                              |
  +-- NO ------------------------+
  |
  v
[Validate text length >= 50 chars] --fail--> [status=failed] END
  |
  v
[ChunkingEngine.chunk(text, mime_type, document_id)]
  |
  v
[chunks empty?] --YES--> [status=failed: "No chunks produced"] END
  |
  v
[EmbeddingGenerator.embed_texts(chunk texts)] --> vectors
  |
  v
[VectorStore.upsert(chunks, vectors)]
  |
  +-- fail --> [VectorStore.delete_by_document (rollback)] --> [status=failed] END
  |
  v
[Update status=indexed, chunk_count=N]
  |
  v
RETURN IngestionResult(success)
END
```

---

## Workflow 2: List Documents (US-002)

```text
START list()
  |
  v
[DocumentRepository.list_all()] --> sorted by created_at DESC
  |
  v
[Map to DocumentResponse list]
  |
  v
RETURN 200 + documents[]
END
```

---

## Workflow 3: Delete Document (US-003)

```text
START delete(document_id)
  |
  v
[DocumentRepository.get_by_id] --not found--> RETURN 404
  |
  v
[VectorStore.delete_by_document(document_id)] --fail--> RETURN 500
  |
  v
[FileStorage.delete(file_path)] --fail--> LOG warning (continue)
  |
  v
[DocumentRepository.delete(document_id)]
  |
  v
RETURN 204
END
```

---

## Workflow 4: Re-index Document (US-004)

```text
START reindex(document_id)
  |
  v
[DocumentRepository.get_by_id] --not found--> RETURN 404
  |
  v
[status == processing?] --YES--> RETURN 409
  |
  v
[status not in (indexed, failed)?] --YES--> RETURN 400
  |
  v
[VectorStore.delete_by_document(document_id)]
  |
  v
[IngestionOrchestrator.ingest(document_id, file_path, mime_type)]
  |
  v
RETURN DocumentResponse (final status)
END
```

---

## Component Logic Details

### TextExtractor

| MIME Type | Algorithm |
|-----------|-----------|
| PDF | pdfplumber per-page extraction; compute chars/page; set needs_ocr if avg < 50 |
| Markdown | Read UTF-8 file content as single string |
| Plain text | Read UTF-8 file content as single string |

**Output**: `ExtractionResult` with unified `text` (pages joined with `\n\n` for PDF).

### OCRProcessor

- Input: PDF file path only
- Process: Convert PDF pages to images → Tesseract per page
- Output: `ExtractionResult` with `extraction_method=ocr`, page list populated

### ChunkingEngine

**Strategy selection**:
```python
if mime_type == "application/pdf":
    strategy = FIXED_SIZE
elif mime_type == "text/markdown":
    strategy = MARKDOWN_HEADINGS
elif mime_type == "text/plain":
    strategy = PLAIN_PARAGRAPHS
```

**Fixed-size algorithm**:
1. Tokenize text into words
2. Sliding window: 512 tokens, step = 512 - 50 = 462
3. Assign page_number by character offset mapping (if pages available)

**Markdown heading algorithm**:
1. Split on regex `^#{1,3}\s+(.+)$` (multiline)
2. Each section becomes candidate chunk
3. If section > 512 tokens → sub-split with fixed-size within section
4. section_title = heading text

**Plain paragraph algorithm**:
1. Split on `\n\n+`
2. Merge segments < 20 chars with next
3. If paragraph > 512 tokens → sub-split with fixed-size

### EmbeddingGenerator

1. Load model lazily on first call (singleton)
2. Split chunks into batches of 32
3. For each batch: `model.encode(texts, normalize_embeddings=True)`
4. Return list of 384-dim float vectors

### VectorStoreClient (Write Operations)

**upsert_chunks**:
1. Build Pinecone records: `{ id, values, metadata }`
2. Batch upsert (100 per request)
3. Return total upserted count

**delete_by_document**:
1. Delete by metadata filter: `{ "document_id": { "$eq": document_id } }`
2. Pinecone Starter supports metadata filtering on delete

---

## Data Flow Diagram

```text
Upload File
    |
    v
FileStorage -----> uploads/{id}/file.pdf
    |
    v
TextExtractor --> raw text + pages
    |
    +--> OCRProcessor (if needed)
    |
    v
ChunkingEngine --> [Chunk, Chunk, ...]
    |
    v
EmbeddingGenerator --> [vector, vector, ...]
    |
    v
VectorStoreClient --> Pinecone index
    |
    v
DocumentRepository --> SQLite (status, chunk_count)
```

---

## API Response Mapping

| Operation | HTTP | Response Body |
|-----------|------|---------------|
| Upload | 200 | DocumentResponse (may be indexed or failed) |
| List | 200 | `{ documents: DocumentResponse[] }` |
| Get | 200 / 404 | DocumentResponse |
| Delete | 204 / 404 / 500 | empty |
| Reindex | 200 / 404 / 409 | DocumentResponse |

### DocumentResponse Fields
Mapped directly from Document entity. Frontend polls list endpoint when `status == "processing"`.

---

## Concurrency Model

- **Single-threaded sync processing** per request (MVP)
- No background job queue
- Concurrent uploads processed sequentially by FastAPI worker (acceptable for learning scale)
- Re-index blocked if same document is `processing` (409)

---

## Integration Points (Outbound)

| System | Operation | When |
|--------|-----------|------|
| Pinecone | upsert, delete | Index, delete, re-index |
| Tesseract | OCR | Scanned PDF detection |
| sentence-transformers | encode | Every ingest |
| SQLite | CRUD | All document operations |
| Local FS | read/write/delete | Upload, delete, re-index |

---

## Edge Case Handling Summary

| Edge Case | Behavior |
|-----------|----------|
| Scanned PDF | OCR triggered automatically |
| OCR unavailable | failed + actionable error |
| Empty PDF after OCR | failed |
| Very short MD file | Merged chunks; fail if still no valid chunks |
| Pinecone partial upsert fail | Rollback vectors, failed status |
| Delete during processing | 409 or wait — MVP: allow delete; processing may race (log error) |
| Duplicate filename | Allowed — unique document_id distinguishes |

---

## Story Acceptance Coverage

| Story | Workflow | Covered |
|-------|----------|:-------:|
| US-001 | Workflow 1 + Ingestion Pipeline | ✓ |
| US-002 | Workflow 2 | ✓ |
| US-003 | Workflow 3 | ✓ |
| US-004 | Workflow 4 | ✓ |

---
