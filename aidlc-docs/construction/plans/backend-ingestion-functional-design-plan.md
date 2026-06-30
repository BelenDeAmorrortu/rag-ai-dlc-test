# Functional Design Plan — backend-ingestion

## Unit Context
- **Unit**: backend-ingestion (Unit 1)
- **Stories**: US-001, US-002, US-003, US-004
- **Scope**: Document upload, validation, extraction, OCR, chunking, embedding, Pinecone indexing

## Design Decisions (From Approved Requirements & Application Design)

| Area | Decision |
|------|----------|
| OCR trigger | When extracted text < 50 chars per page average |
| PDF chunking | Fixed-size (512 tokens, 50 overlap) |
| MD/TXT chunking | Structure-aware |
| Vector ID format | `{document_id}_{chunk_index}` |
| Re-index | Delete all vectors for document_id, then full re-process |
| Token counting | Approximate via whitespace split × 1.3 factor for MVP |

## Execution Checklist

- [x] Analyze unit context and story map
- [x] Define domain entities
- [x] Define business rules and validation
- [x] Define business logic model and workflows
- [x] Validate against US-001 through US-004 acceptance criteria
- [x] User approved — proceed to NFR Requirements

---
