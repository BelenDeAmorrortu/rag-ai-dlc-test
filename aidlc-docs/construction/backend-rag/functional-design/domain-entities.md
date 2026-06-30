# Domain Entities — backend-rag

## Overview

Entities for chat Q&A, manual RAG pipeline, and session-only memory. No SQLite persistence for conversations (FR-3.7, NFR-6.2).

---

## ChatRequest

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| session_id | string (UUID) | Yes | Client-generated session identifier |
| message | string | Yes | User question |

---

## ChatResponse

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| session_id | string | Yes | Echo client session ID |
| answer | string | Yes | LLM-generated response |
| citations | list[Citation] | Yes | Sources used (may be empty for "I don't know") |
| retrieval_performed | boolean | Yes | False when blocked by guardrails early |

---

## Citation

| Field | Type | Description |
|-------|------|-------------|
| document_id | string | Source document UUID |
| document_name | string | Original filename |
| chunk_index | integer | Chunk order in document |
| page_number | integer | No | PDF/OCR page |
| section_title | string | No | Markdown section |
| excerpt | string | text_preview from Pinecone metadata |
| similarity_score | float | 0.0–1.0 cosine similarity (human-readable %) |

---

## ScoredChunk

Internal retrieval result before citation assembly.

| Field | Type | Description |
|-------|------|-------------|
| id | string | Pinecone vector ID |
| score | float | Raw similarity score |
| metadata | dict | Pinecone metadata payload |
| text | string | text_preview or fetched content |

---

## Message (Session Turn)

| Field | Type | Description |
|-------|------|-------------|
| role | enum | `user` \| `assistant` |
| content | string | Turn text |

---

## SessionState (In-Memory)

| Field | Type | Description |
|-------|------|-------------|
| session_id | string | Key |
| history | list[Message] | Ordered conversation turns |
| last_accessed | datetime | For TTL expiry |
| created_at | datetime | Session creation time |

**Storage**: In-process dict — not SQLite. Lost on server restart.

---

## LLMMessage

| Field | Type | Description |
|-------|------|-------------|
| role | string | `system` \| `user` \| `assistant` |
| content | string | Prompt content |

---

## GuardrailResult

| Field | Type | Description |
|-------|------|-------------|
| passed | boolean | Whether check passed |
| reason | string | No | Failure reason code/message |
| action | enum | `proceed` \| `reject_input` \| `insufficient_context` |

---

## RAGPipelineResult (Internal)

| Field | Type | Description |
|-------|------|-------------|
| answer | string | |
| citations | list[Citation] | |
| chunks_used | list[ScoredChunk] | |

---

## Entity Relationships

```text
ChatRequest --> RAGOrchestrator --> ScoredChunk[] --> Citation[]
                |
                +--> SessionState.history (read/write)
                +--> LLMMessage[] --> Gemini API
```

---

## Story Mapping

| Entity | Stories |
|--------|---------|
| ChatRequest/Response | US-005, US-006, US-008 |
| SessionState | US-006, US-007 |
| Citation | US-008 |
| GuardrailResult | US-005 |

---
