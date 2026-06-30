# Unit of Work — Story Map

## Overview

Maps all 8 MVP user stories to units of work. Primary unit owns backend logic; frontend unit implements UI for all stories.

---

## Story-to-Unit Matrix

| Story | Title | Primary Unit | Frontend Unit | Backend Only |
|-------|-------|:------------:|:-------------:|:------------:|
| US-001 | Upload and Index a Document | backend-ingestion | ✓ UI | |
| US-002 | View Indexed Documents | backend-ingestion | ✓ UI | |
| US-003 | Delete an Indexed Document | backend-ingestion | ✓ UI | |
| US-004 | Re-index an Existing Document | backend-ingestion | ✓ UI | |
| US-005 | Start a Chat Session and Ask a Question | backend-rag | ✓ UI | |
| US-006 | Ask a Follow-up Question in Same Session | backend-rag | ✓ UI | |
| US-007 | Session Memory Clears on Tab Close | backend-rag | ✓ UI | |
| US-008 | View Source Citations and Retrieval Scores | backend-rag | ✓ UI | |

---

## Unit 1: backend-ingestion — Story Details

### US-001: Upload and Index a Document
**Role**: Primary implementer

| Acceptance Area | Implementation |
|-----------------|----------------|
| File upload validation (10 MB, MIME types) | `api/documents.py` + DocumentService |
| PDF page limit (50) | DocumentService validation |
| Sync processing pipeline | IngestionOrchestrator |
| OCR fallback | OCRProcessor |
| Dual chunking strategies | ChunkingEngine |
| Local embeddings + Pinecone upsert | EmbeddingGenerator + VectorStore |
| Status transitions | DocumentRepository |
| Error handling | IngestionOrchestrator try/catch + status update |

**Requirements**: FR-1.1–FR-1.3, FR-1.7–FR-1.8, FR-2.1–FR-2.10, FR-4.1, FR-6.6

---

### US-002: View Indexed Documents
**Role**: Primary implementer (API); frontend displays

| Acceptance Area | Implementation |
|-----------------|----------------|
| List endpoint with metadata | GET `/api/documents` |
| Status field in response | DocumentRepository |
| Empty state | Frontend concern |

**Requirements**: FR-1.4, FR-6.6

---

### US-003: Delete an Indexed Document
**Role**: Primary implementer

| Acceptance Area | Implementation |
|-----------------|----------------|
| Delete from SQLite, Pinecone, filesystem | DocumentService.delete |
| Chunks no longer retrievable | VectorStore.delete_by_document |
| Confirmation before delete | Frontend concern |

**Requirements**: FR-1.5

---

### US-004: Re-index an Existing Document
**Role**: Primary implementer

| Acceptance Area | Implementation |
|-----------------|----------------|
| Re-process stored file | IngestionOrchestrator.reindex |
| Replace Pinecone vectors | VectorStore delete + upsert |
| Update metadata | DocumentRepository |

**Requirements**: FR-1.6, FR-2.4, FR-2.5, FR-2.7

---

## Unit 2: backend-rag — Story Details

### US-005: Start a Chat Session and Ask a Question
**Role**: Primary implementer

| Acceptance Area | Implementation |
|-----------------|----------------|
| Chat endpoint | POST `/api/chat/message` |
| Semantic retrieval | Retriever + Pinecone search |
| Gemini generation | LLMClient |
| Manual RAG pipeline | RAGOrchestrator |
| Input guardrails | GuardrailsService.validate_input |
| Injection heuristics | GuardrailsService |
| Low score threshold | GuardrailsService.validate_retrieval |
| No indexed docs message | ChatService pre-check |

**Requirements**: FR-3.1–FR-3.4, FR-4.2–FR-4.5, FR-5.1–FR-5.5

---

### US-006: Ask a Follow-up Question in Same Session
**Role**: Primary implementer

| Acceptance Area | Implementation |
|-----------------|----------------|
| Session history in context | SessionMemoryStore + ContextBuilder |
| Token budget trimming | TokenCounter |
| Retrieval per turn | Retriever (each message) |

**Requirements**: FR-3.8, FR-4.4

---

### US-007: Session Memory Clears on Tab Close
**Role**: Primary (backend) + frontend

| Acceptance Area | Unit | Implementation |
|-----------------|------|----------------|
| Backend session not persisted to SQLite | backend-rag | SessionMemoryStore in-memory only |
| New session on tab close | frontend | sessionStorage cleared; new UUID |
| No prior messages displayed | frontend | Component state reset |

**Requirements**: FR-3.7, NFR-6.2

---

### US-008: View Source Citations and Retrieval Scores
**Role**: Primary (backend assembly) + frontend display

| Acceptance Area | Unit | Implementation |
|-----------------|------|----------------|
| Citation objects in response | backend-rag | RAGOrchestrator builds Citation DTOs |
| Human-readable scores | backend-rag | ScoredChunk.similarity_score formatted |
| Visual distinction in UI | frontend | MessageBubble + CitationPanel |
| Multiple sources ordered by score | backend-rag | Sort citations by score desc |

**Requirements**: FR-3.5, FR-3.6, NFR-5.3, NFR-5.4

---

## Unit 3: frontend — Story Details

All stories have frontend UI responsibilities:

| Story | Frontend Components | Key Behaviors |
|-------|--------------------|--------------|
| US-001 | DocumentUpload | Drag-drop, progress, error toasts |
| US-002 | DocumentList, DocumentRow | Poll while status=processing |
| US-003 | DocumentRow delete button | Confirm dialog |
| US-004 | DocumentRow re-index button | Trigger reindex mutation |
| US-005 | ChatWindow, MessageBubble | Initial question submit |
| US-006 | ChatWindow | Append follow-up messages |
| US-007 | useChatSession hook | sessionStorage UUID lifecycle |
| US-008 | CitationPanel | Score badges, source links |

---

## Requirement Traceability by Unit

### backend-ingestion
FR-1.1, FR-1.2, FR-1.3, FR-1.4, FR-1.5, FR-1.6, FR-1.7, FR-1.8, FR-2.1–FR-2.10, FR-4.1, FR-6.6, NFR-1.2, NFR-1.3, NFR-2.2, NFR-6.1, NFR-6.3, NFR-6.4

### backend-rag
FR-3.1–FR-3.8, FR-4.2–FR-4.5, FR-5.1–FR-5.5, NFR-1.4, NFR-3.2, NFR-6.2

### frontend
FR-1.4, FR-3.1, FR-3.5, FR-3.6, FR-3.7, FR-6.6, NFR-5.1–NFR-5.4

---

## Story Coverage Validation

| Story | Assigned | Primary Unit | Verified |
|-------|----------|--------------|:--------:|
| US-001 | ✓ | backend-ingestion | ✓ |
| US-002 | ✓ | backend-ingestion | ✓ |
| US-003 | ✓ | backend-ingestion | ✓ |
| US-004 | ✓ | backend-ingestion | ✓ |
| US-005 | ✓ | backend-rag | ✓ |
| US-006 | ✓ | backend-rag | ✓ |
| US-007 | ✓ | backend-rag + frontend | ✓ |
| US-008 | ✓ | backend-rag + frontend | ✓ |

**All 8 MVP stories assigned. No orphaned stories.**

---

## MVP Success Criteria Mapping

| # | Success Criterion | Units Involved |
|---|-------------------|----------------|
| 1 | Upload PDF/MD/txt within limits | backend-ingestion, frontend |
| 2 | Process, chunk, embed, index in Pinecone | backend-ingestion |
| 3 | Ask question in chat | backend-rag, frontend |
| 4 | Retrieve chunks, Gemini answer | backend-rag |
| 5 | Citations with retrieval scores | backend-rag, frontend |
| 6 | View, delete, re-index documents | backend-ingestion, frontend |

---

## Persona Mapping

| Persona | Units Used |
|---------|------------|
| Alex (Developer Learner) | All 3 units |

See `../user-stories/personas.md`.

---

## Construction Phase Entry Point

After approval, begin **CONSTRUCTION PHASE**:

1. **Unit 1** `backend-ingestion` → Functional Design
2. **Unit 2** `backend-rag` → Functional Design (after Unit 1 code complete)
3. **Unit 3** `frontend` → Code Generation (after Unit 2 API available)
4. **Build and Test** → E2E validation
