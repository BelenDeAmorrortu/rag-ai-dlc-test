# User Personas

## Overview

This MVP serves a **single local user** with no authentication. One primary persona covers all user stories.

---

## Persona 1: Alex — The Developer Learner

| Attribute | Detail |
|-----------|--------|
| **Role** | Software developer learning RAG architecture hands-on |
| **Age / Context** | Mid-level developer exploring AI/ML integration before building an enterprise RAG system |
| **Environment** | Runs the app locally on their developer machine (frontend + backend); uses Gemini and Pinecone free tiers |
| **Technical Comfort** | Comfortable with Python, React, APIs, and CLI tools; new to vector databases and embedding pipelines |

### Goals
- Upload technical documentation (PDFs, Markdown notes, plain text specs) and query them naturally
- Understand each RAG stage by using a **manual pipeline** (no LangChain/LlamaIndex abstractions)
- See **how retrieval works** — citations, similarity scores, chunk references
- Experiment with document ingestion: OCR, chunking, embeddings, Pinecone indexing
- Validate the full loop: **upload → index → ask → cited answer**

### Frustrations
- Black-box RAG tutorials that hide retrieval and prompt construction
- Tools that answer without showing sources or confidence
- Complex cloud setups requiring paid services for a learning exercise
- Losing context mid-conversation when exploring follow-up questions

### Behaviors
- Uploads a few documents at a time (under 10 MB each) for experimentation
- Asks follow-up questions in the same browser session to refine understanding
- Checks document list to confirm indexing status before querying
- Re-indexes documents after changing chunking approach or fixing source files
- Deletes test documents to keep the knowledge base tidy

### Success Metrics
- Can upload a PDF and receive a cited, grounded answer within one session
- Can see retrieval scores and identify which document chunks informed the answer
- Can explain (after using the app) the flow: extract → chunk → embed → retrieve → prompt → generate
- Processing status is visible without needing a separate admin dashboard

### MVP User Journeys

| Journey | Stories |
|---------|---------|
| Upload & Index | US-001 |
| Manage Documents | US-002, US-003, US-004 |
| Chat & Query | US-005, US-006, US-007, US-008 |

---

## Persona-to-Story Mapping

| Persona | Stories |
|---------|---------|
| Alex (Developer Learner) | US-001 through US-008 (all MVP stories) |

---

## Out of Scope Personas (Deferred)

The following persona types are **not** defined for MVP per requirements (no auth, no admin dashboard, no evaluation):

- **Admin / Operator** — deferred with admin metrics dashboard (FR-6.1–FR-6.4)
- **Evaluator / QA** — deferred with evaluation workflows (FR-6.5)
- **Technical Writer (bulk uploader)** — not needed; Alex performs all uploads
