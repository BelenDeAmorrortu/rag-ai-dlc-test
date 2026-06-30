# Domain Entities — backend-ingestion

## Entity Relationship Overview

```text
Document (1) ----< Chunk (transient) ----> VectorRecord (Pinecone)
     |
     +---- FileAsset (filesystem)
```

Chunks exist transiently during ingestion; only vectors persist in Pinecone with chunk metadata embedded.

---

## Document

Primary aggregate root for the ingestion unit.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | UUID string | Yes | Primary key, also used in file path and Pinecone metadata |
| filename | string | Yes | Original upload filename |
| mime_type | enum | Yes | `application/pdf`, `text/plain`, `text/markdown` |
| file_path | string | Yes | Absolute path to stored file |
| file_size_bytes | integer | Yes | Size after upload |
| page_count | integer | No | PDF page count; null for text/md |
| chunk_count | integer | Yes | Default 0; updated after indexing |
| status | ProcessingStatus | Yes | Lifecycle state |
| error_message | string | No | Populated when status = failed |
| created_at | datetime | Yes | Upload timestamp (UTC) |
| updated_at | datetime | Yes | Last status/metadata change (UTC) |

### ProcessingStatus (Enum)

| Value | Meaning |
|-------|---------|
| `pending` | Record created, ingestion not yet started |
| `processing` | Pipeline running |
| `indexed` | Successfully indexed in Pinecone |
| `failed` | Pipeline error; see error_message |

### State Transitions

```text
pending --> processing --> indexed
                |
                +--> failed
```

- Re-index: `indexed` or `failed` → `processing` → `indexed` | `failed`
- Delete: any state → removed (terminal)

---

## Chunk (Transient Value Object)

Not persisted in SQLite. Created during ingestion, embedded, and stored as Pinecone vectors.

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| id | string | Yes | `{document_id}_{chunk_index}` — Pinecone vector ID |
| document_id | UUID string | Yes | Parent document |
| text | string | Yes | Chunk content for embedding and citation preview |
| chunk_index | integer | Yes | Zero-based order within document |
| page_number | integer | No | Source page (PDF/OCR) |
| section_title | string | No | Markdown heading or inferred section |
| token_count | integer | Yes | Estimated tokens in chunk text |
| mime_type | string | Yes | Copied from parent for traceability |

---

## ExtractionResult (Value Object)

Output of text extraction or OCR.

| Field | Type | Description |
|-------|------|-------------|
| text | string | Full extracted text |
| pages | list[PageText] | Per-page text segments (PDF only) |
| page_count | integer | Total pages |
| needs_ocr | boolean | True if OCR should run |
| extraction_method | enum | `native`, `ocr` |

### PageText

| Field | Type | Description |
|-------|------|-------------|
| page_number | integer | 1-based page index |
| text | string | Text content for that page |

---

## IngestionResult (Value Object)

Pipeline output returned to DocumentService.

| Field | Type | Description |
|-------|------|-------------|
| document_id | UUID string | Processed document |
| status | ProcessingStatus | Final status |
| chunk_count | integer | Chunks indexed |
| error_message | string | No | Set on failure |

---

## VectorMetadata (Pinecone Payload)

Metadata stored alongside each vector in Pinecone.

| Field | Type | Description |
|-------|------|-------------|
| document_id | string | UUID |
| document_name | string | Original filename |
| chunk_index | integer | Chunk order |
| page_number | integer | No | Source page |
| section_title | string | No | Section heading |
| text_preview | string | First 200 characters of chunk text |
| mime_type | string | Parent document MIME type |

---

## FileAsset (Implicit Entity)

| Field | Type | Description |
|-------|------|-------------|
| path | Path | `uploads/{document_id}/{sanitized_filename}` |
| document_id | UUID | Owner reference |

**Invariant**: One active file per document. Re-index reads existing file; re-upload creates new document record.

---

## Allowed MIME Types

| MIME Type | Extension | Chunking Strategy |
|-----------|-----------|-------------------|
| `application/pdf` | `.pdf` | Fixed-size |
| `text/markdown` | `.md` | Structure-aware (headings) |
| `text/plain` | `.txt` | Structure-aware (paragraphs) |

---

## Entity Invariants

1. A Document in `indexed` status MUST have `chunk_count > 0`
2. A Document in `failed` status MUST have non-empty `error_message`
3. Pinecone vectors for a document MUST be deleted before document record deletion
4. Vector IDs MUST be unique globally within the Pinecone index
5. `file_path` MUST reference an existing file while status is `indexed` or `processing`

---

## Story Mapping

| Entity / Concept | Stories |
|------------------|---------|
| Document + status lifecycle | US-001, US-002, US-004 |
| Chunk + VectorMetadata | US-001 |
| Document deletion cascade | US-003 |
| ExtractionResult + OCR | US-001 |

---
