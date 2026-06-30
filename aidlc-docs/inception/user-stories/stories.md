# User Stories — AI-Powered Technical Knowledge Assistant (MVP)

## Story Plan Decisions

| Decision | Choice |
|----------|--------|
| Organization | Hybrid — user journey sections with feature sub-grouping |
| Personas | Single — Alex, the Developer Learner |
| Granularity | Coarse (~8 stories) |
| Acceptance Criteria | Given/When/Then bullet checklists |
| Priority Labels | MVP / Deferred |
| Edge Cases | Minimal — happy-path stories; edge cases in AC bullets |
| Deferred Features | Omitted from this document |
| Story IDs | US-001 sequential |
| Chat Memory | Three stories — start, follow-up, session reset |
| Chunking | Single story with AC covering both strategies |

---

## Journey 1: Upload & Index

### Feature: Document Processing

---

#### US-001: Upload and Index a Document

**As** Alex, the Developer Learner  
**I want to** upload a PDF, Markdown, or plain text file and have it indexed automatically  
**So that** I can query its content through the chat assistant

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-1.1, FR-1.2, FR-1.3, FR-1.7, FR-1.8, FR-2.1–FR-2.10, FR-4.1–FR-4.5, FR-6.6

**Acceptance Criteria**:

- **Given** I am on the document management page  
  **When** I upload a valid PDF, `.md`, or `.txt` file under 10 MB  
  **Then** the system accepts the file and shows processing status (pending → processing → indexed)

- **Given** I upload a PDF with 50 pages or fewer  
  **When** processing completes  
  **Then** text is extracted, chunked, embedded locally (`all-MiniLM-L6-v2`), and vectors are stored in Pinecone

- **Given** I upload a Markdown file  
  **When** indexing runs  
  **Then** structure-aware chunking splits by headings/sections (FR-2.5)

- **Given** I upload a plain text file  
  **When** indexing runs  
  **Then** structure-aware chunking splits by paragraphs (FR-2.5)

- **Given** I upload a PDF or file type using default chunking  
  **When** structure-aware chunking does not apply  
  **Then** fixed-size chunking is used (512 tokens, 50-token overlap) (FR-2.4)

- **Given** a scanned PDF with insufficient extractable text  
  **When** text extraction yields insufficient content  
  **Then** Tesseract OCR is applied automatically (FR-2.2)

- **Given** processing completes successfully  
  **When** I view the document entry  
  **Then** metadata is shown: filename, type, page count, chunk count, upload timestamp, status "indexed" (FR-2.3, FR-6.6)

- **Given** I upload a file larger than 10 MB  
  **When** I submit the upload  
  **Then** the system rejects it with a clear error message (FR-1.7)

- **Given** I upload a PDF with more than 50 pages  
  **When** I submit the upload  
  **Then** the system rejects it with a clear error message (FR-1.8)

- **Given** processing fails (OCR error, embedding failure, Pinecone error)  
  **When** the failure occurs  
  **Then** status shows "failed" with an actionable error message (FR-2.10)

- **Given** the RAG pipeline runs  
  **When** ingestion executes  
  **Then** it uses manual modular components (no LangChain/LlamaIndex) and persists document records in SQLite (FR-4.1, FR-2.8)

---

## Journey 2: Manage Documents

### Feature: Document Management

---

#### US-002: View Indexed Documents

**As** Alex, the Developer Learner  
**I want to** see a list of all indexed documents with their metadata and status  
**So that** I know which documents are available for querying

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-1.4, FR-6.6

**Acceptance Criteria**:

- **Given** I have uploaded one or more documents  
  **When** I open the document management page  
  **Then** I see a list showing filename, document type, processing status, chunk count, and upload date

- **Given** a document is currently processing  
  **When** I view the list  
  **Then** its status shows "processing" and updates when complete (FR-6.6)

- **Given** no documents have been uploaded  
  **When** I open the document management page  
  **Then** I see an empty state prompting me to upload my first document

---

#### US-003: Delete an Indexed Document

**As** Alex, the Developer Learner  
**I want to** delete a document from my knowledge base  
**So that** I can remove outdated or test content

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-1.5

**Acceptance Criteria**:

- **Given** an indexed document exists in my list  
  **When** I confirm deletion  
  **Then** the document is removed from SQLite, Pinecone vectors are deleted, and the local file is removed

- **Given** I delete a document  
  **When** I ask a question about its content in chat  
  **Then** the deleted document's chunks are no longer retrieved

- **Given** I attempt to delete a document  
  **When** I have not confirmed the action  
  **Then** the document is not deleted (confirmation required)

---

#### US-004: Re-index an Existing Document

**As** Alex, the Developer Learner  
**I want to** re-index an existing document  
**So that** I can refresh vectors after updating the source file or changing chunking behavior

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-1.6, FR-2.4, FR-2.5, FR-2.7

**Acceptance Criteria**:

- **Given** an indexed document exists  
  **When** I trigger re-index  
  **Then** the system re-processes the document synchronously with visible status feedback

- **Given** re-indexing completes  
  **When** I view the document metadata  
  **Then** chunk count and processing timestamp are updated and old Pinecone vectors are replaced

- **Given** re-indexing fails  
  **When** the error occurs  
  **Then** status shows "failed" with an actionable error message and prior indexed state is handled gracefully

---

## Journey 3: Ask Questions

### Feature: Chat & Q&A

---

#### US-005: Start a Chat Session and Ask a Question

**As** Alex, the Developer Learner  
**I want to** open the chat interface and ask a natural language question  
**So that** I get an AI-generated answer grounded in my indexed documents

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-3.1, FR-3.2, FR-3.3, FR-3.4, FR-4.2–FR-4.5, FR-5.1–FR-5.5

**Acceptance Criteria**:

- **Given** at least one document is indexed  
  **When** I type a question and submit  
  **Then** the system retrieves relevant chunks from Pinecone via semantic search (FR-3.2)

- **Given** chunks are retrieved  
  **When** the answer is generated  
  **Then** context is built from retrieved chunks and sent to Google Gemini Free Tier (FR-3.3, FR-3.4)

- **Given** the AI orchestrator runs  
  **When** a query is processed  
  **Then** the manual pipeline executes: Retriever → Context Builder → Guardrails → Token Counter → LLM Client (FR-4.2, FR-4.5)

- **Given** prompt templates are applied  
  **When** the LLM generates a response  
  **Then** the answer is grounded only in retrieved context (FR-4.3, FR-5.5)

- **Given** I submit an empty or whitespace-only query  
  **When** I press send  
  **Then** the system rejects it with a validation message (FR-5.1)

- **Given** my query exceeds the input length limit  
  **When** I submit  
  **Then** the system rejects it with a clear message (FR-5.2)

- **Given** my query contains known prompt injection patterns  
  **When** guardrails evaluate the input  
  **Then** the system applies heuristic detection and handles it safely (FR-5.4)

- **Given** all retrieval scores fall below the configured threshold  
  **When** I ask a question  
  **Then** the system responds with "I don't know" or insufficient context message (FR-5.3)

- **Given** no documents are indexed  
  **When** I ask a question  
  **Then** the system informs me that no knowledge base content is available

---

#### US-006: Ask a Follow-up Question in the Same Session

**As** Alex, the Developer Learner  
**I want to** ask follow-up questions that reference prior conversation turns  
**So that** I can explore topics naturally without repeating context

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-3.8, FR-4.4

**Acceptance Criteria**:

- **Given** I have asked at least one question in the current session  
  **When** I ask a follow-up question (e.g., "Can you elaborate on that?")  
  **Then** prior session turns are included as conversation context for the LLM

- **Given** conversation history grows  
  **When** context approaches the token limit  
  **Then** the token counter trims or limits history to stay within bounds (FR-4.4)

- **Given** follow-up questions are asked  
  **When** retrieval runs  
  **Then** relevant chunks are still retrieved from Pinecone for each turn (FR-3.2)

---

#### US-007: Session Memory Clears on Tab Close

**As** Alex, the Developer Learner  
**I want** conversation history to reset when I close the browser tab or session  
**So that** each session starts fresh without persisted chat history

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-3.7, NFR-6.2

**Acceptance Criteria**:

- **Given** I have an active chat with multiple turns  
  **When** I close the browser tab or start a new session  
  **Then** prior conversation turns are not available

- **Given** session memory is cleared  
  **When** I open the chat again  
  **Then** no prior messages are displayed and no conversation history exists in SQLite

- **Given** a new session starts  
  **When** I ask a question  
  **Then** the system responds without reference to prior session conversations

---

### Feature: Citations & Retrieval Transparency

---

#### US-008: View Source Citations and Retrieval Scores

**As** Alex, the Developer Learner  
**I want to** see which document chunks informed each answer and their similarity scores  
**So that** I can verify retrieval quality and learn how semantic search works

**Priority**: MVP  
**Persona**: Alex  
**Requirements**: FR-3.5, FR-3.6, NFR-5.3, NFR-5.4

**Acceptance Criteria**:

- **Given** the assistant generates an answer from retrieved chunks  
  **When** the response is displayed  
  **Then** source citations show document name and chunk reference (page or section where applicable) (FR-3.5)

- **Given** citations are displayed  
  **When** I view the response  
  **Then** each cited source shows a human-readable retrieval similarity score (FR-3.6, NFR-5.4)

- **Given** the chat interface renders a response  
  **When** I read the answer  
  **Then** user messages, assistant answers, and citations are visually distinct (NFR-5.3)

- **Given** multiple chunks contribute to an answer  
  **When** citations are shown  
  **Then** all relevant sources are listed, ordered by retrieval score

---

## Requirements Traceability Matrix

| Requirement | Story |
|-------------|-------|
| FR-1.1–FR-1.3 | US-001 |
| FR-1.4 | US-002 |
| FR-1.5 | US-003 |
| FR-1.6 | US-004 |
| FR-1.7–FR-1.8 | US-001 (AC) |
| FR-2.1–FR-2.10 | US-001 |
| FR-3.1 | US-005 |
| FR-3.2–FR-3.4 | US-005, US-006 |
| FR-3.5–FR-3.6 | US-008 |
| FR-3.7 | US-007 |
| FR-3.8 | US-006 |
| FR-4.1–FR-4.5 | US-001, US-005, US-006 |
| FR-5.1–FR-5.5 | US-005 |
| FR-6.6 | US-001, US-002 |

**Deferred requirements** (FR-1.9, FR-1.10, FR-5.6, FR-6.1–FR-6.5): omitted per plan — not represented in MVP stories.

---

## MVP Success Criteria Coverage

| Success Criterion | Covered By |
|-------------------|------------|
| Upload PDF/MD/txt within limits | US-001 |
| Process, chunk, embed, index in Pinecone | US-001 |
| Ask question in chat | US-005 |
| Retrieve chunks, Gemini answer | US-005, US-006 |
| Citations with retrieval scores | US-008 |
| View, delete, re-index documents | US-002, US-003, US-004 |

---

## INVEST Compliance Summary

| Story | Independent | Negotiable | Valuable | Estimable | Small | Testable |
|-------|-------------|------------|----------|-----------|-------|----------|
| US-001 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-002 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-003 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-004 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-005 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-006 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-007 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| US-008 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

**Total MVP Stories**: 8
