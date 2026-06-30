# Business Rules — backend-ingestion

## BR-UPLOAD: Upload Validation

| ID | Rule | Error Response |
|----|------|----------------|
| BR-U-01 | File size MUST NOT exceed 10 MB (10,485,760 bytes) | HTTP 400: "File exceeds maximum size of 10 MB" |
| BR-U-02 | MIME type MUST be one of: `application/pdf`, `text/plain`, `text/markdown` | HTTP 400: "Unsupported file type" |
| BR-U-03 | File extension MUST match MIME type (`.pdf`, `.txt`, `.md`) | HTTP 400: "File extension does not match content type" |
| BR-U-04 | Filename MUST NOT be empty after sanitization | HTTP 400: "Invalid filename" |
| BR-U-05 | PDF page count MUST NOT exceed 50 pages | HTTP 400: "PDF exceeds maximum of 50 pages" |
| BR-U-06 | Upload MUST NOT accept zero-byte files | HTTP 400: "File is empty" |

### Filename Sanitization
- Remove path separators and null bytes
- Replace unsafe characters with underscore
- Preserve original name for display; store sanitized name on disk

---

## BR-EXTRACT: Text Extraction

| ID | Rule | Description |
|----|------|-------------|
| BR-E-01 | PDF extraction uses native text layer first (pdfplumber) | Per-page text collected |
| BR-E-02 | OCR trigger: average extracted chars per page < 50 OR total extracted text < 100 chars | Sets `needs_ocr = true` |
| BR-E-03 | Markdown read as UTF-8; decode errors → failed status | Error: "Unable to decode file as UTF-8" |
| BR-E-04 | Plain text read as UTF-8 with same decode rule as MD | Same as BR-E-03 |
| BR-E-05 | After OCR, if total text still < 50 chars → failed | Error: "No readable text found in document" |

---

## BR-OCR: OCR Processing

| ID | Rule | Description |
|----|------|-------------|
| BR-O-01 | OCR applies ONLY to PDF files when BR-E-02 triggers | Not used for MD/TXT |
| BR-O-02 | Tesseract language: English (`eng`) for MVP | Configurable later |
| BR-O-03 | OCR output preserves page boundaries in PageText list | page_number 1-based |
| BR-O-04 | OCR failure (Tesseract not installed) → failed with actionable message | "OCR unavailable: Tesseract not found" |

---

## BR-CHUNK: Chunking

| ID | Rule | Description |
|----|------|-------------|
| BR-C-01 | PDF (`application/pdf`): fixed-size chunking — 512 tokens, 50 token overlap | FR-2.4 |
| BR-C-02 | Markdown: split on `#` headings (levels 1–3); chunks inherit nearest heading as section_title | FR-2.5 |
| BR-C-03 | Plain text: split on double newline (paragraph boundaries) | FR-2.5 |
| BR-C-04 | Paragraph/section chunks exceeding 512 tokens are sub-split with fixed-size overlap | Prevents oversized chunks |
| BR-C-05 | Minimum chunk length: 20 characters; shorter segments merged with adjacent | Avoids noise vectors |
| BR-C-06 | Empty chunks after trimming whitespace are discarded | |
| BR-C-07 | chunk_index assigned sequentially starting at 0 | |
| BR-C-08 | PDF chunks inherit page_number from source page mapping when available | |

### Token Estimation (MVP)
```
token_count = ceil(word_count * 1.3)
word_count = len(text.split())
```

---

## BR-EMBED: Embedding

| ID | Rule | Description |
|----|------|-------------|
| BR-EM-01 | Model: `sentence-transformers/all-MiniLM-L6-v2` | 384 dimensions |
| BR-EM-02 | Batch size: 32 chunks per batch | Memory efficiency |
| BR-EM-03 | Empty text chunks MUST NOT be embedded | Skipped before embedding |
| BR-EM-04 | Embedding failure → document status `failed` | Error includes batch index |

---

## BR-INDEX: Pinecone Indexing

| ID | Rule | Description |
|----|------|-------------|
| BR-I-01 | Vector ID format: `{document_id}_{chunk_index}` | Globally unique |
| BR-I-02 | Upsert in batches of 100 vectors | Pinecone best practice |
| BR-I-03 | All VectorMetadata fields populated per domain-entities.md | Unit 2 dependency |
| BR-I-04 | text_preview = first 200 chars of chunk text, truncated with ellipsis if longer | |
| BR-I-05 | On re-index: delete ALL vectors where metadata.document_id matches BEFORE upsert | Idempotent re-index |
| BR-I-06 | On document delete: delete ALL vectors for document_id | FR-1.5 |
| BR-I-07 | Pinecone upsert failure → status `failed`; partial vectors deleted (rollback) | Best-effort cleanup |

---

## BR-STATUS: Processing Status

| ID | Rule | Description |
|----|------|-------------|
| BR-S-01 | Status set to `processing` at pipeline start | Before any heavy work |
| BR-S-02 | Status set to `indexed` only after ALL chunks upserted successfully | |
| BR-S-03 | chunk_count updated on successful index | |
| BR-S-04 | updated_at refreshed on every status change | |
| BR-S-05 | Processing is synchronous — API response returns final status | FR-2.9 |
| BR-S-06 | Failed documents retain file on disk for debugging/re-index | Not auto-deleted |

---

## BR-DELETE: Document Deletion

| ID | Rule | Description |
|----|------|-------------|
| BR-D-01 | Delete order: (1) Pinecone vectors, (2) local file, (3) SQLite record | Cascade |
| BR-D-02 | If Pinecone delete fails → abort; return HTTP 500; file and DB record preserved | |
| BR-D-03 | If file delete fails after Pinecone success → log warning; still delete DB record | Orphan file acceptable for MVP |
| BR-D-04 | Deleting non-existent document → HTTP 404 | |

---

## BR-REINDEX: Re-indexing

| ID | Rule | Description |
|----|------|-------------|
| BR-R-01 | Only documents with status `indexed` or `failed` may be re-indexed | |
| BR-R-02 | Re-index uses stored file at file_path; no new upload | |
| BR-R-03 | Re-index MUST NOT change document id or filename | |
| BR-R-04 | Cannot re-index while status is `processing` → HTTP 409 | |
| BR-R-05 | Re-index follows same pipeline as initial ingest | |

---

## BR-LIST: Document Listing

| ID | Rule | Description |
|----|------|-------------|
| BR-L-01 | List sorted by created_at descending (newest first) | |
| BR-L-02 | Return all documents regardless of status | |
| BR-L-03 | Empty list returns HTTP 200 with empty array | US-002 empty state |

---

## Error Message Guidelines

| Scenario | User-Facing Message Pattern |
|----------|----------------------------|
| Validation | Specific constraint violated (size, pages, type) |
| OCR unavailable | Actionable: install Tesseract |
| No readable text | Suggest scanned PDF quality or different file |
| Pinecone error | "Indexing failed: vector store error" + logged detail |
| Embedding error | "Indexing failed: embedding model error" |

---

## Requirements Traceability

| Rule Group | Requirements |
|------------|-------------|
| BR-UPLOAD | FR-1.1–FR-1.3, FR-1.7, FR-1.8 |
| BR-EXTRACT, BR-OCR | FR-2.1, FR-2.2 |
| BR-CHUNK | FR-2.4, FR-2.5 |
| BR-EMBED | FR-2.6 |
| BR-INDEX | FR-2.7 |
| BR-STATUS | FR-2.8, FR-2.9, FR-2.10, FR-6.6 |
| BR-DELETE | FR-1.5 |
| BR-REINDEX | FR-1.6 |
| BR-LIST | FR-1.4 |

---
