# Requirements Clarification Questions

Please answer each question by filling in the letter choice after the `[Answer]:` tag. If none of the options match your needs, choose **Other** and describe your preference.

Your project brief is detailed and well-structured. These questions resolve remaining decisions, ambiguities, and constraints — especially the **free-tier-only** requirement.

---

## Question 1 — LLM Provider

Which LLM provider should the application use?

A) Google Gemini API (Free Tier) — cloud-hosted, requires API key, no local GPU needed

B) Ollama + Llama 3 — fully local and free, requires Ollama installed locally

C) Support both with a runtime configuration switch (more complexity, maximum learning value)

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 2 — RAG Framework

Which RAG orchestration framework should be used?

A) LangChain — larger ecosystem, more tutorials, broader integrations

B) LlamaIndex — stronger focus on indexing/retrieval pipelines and data connectors

C) No framework — implement RAG pipeline manually with minimal abstractions (maximum learning, more code)

X) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 3 — Source Code Repository Ingestion

Your overview mentions **source code repositories** as a knowledge source, but functional requirements only list PDF, Markdown, and plain text uploads. Should the MVP include code repository ingestion?

A) Yes — include Git repository URL ingestion (clone + parse source files) in MVP

B) No — defer repository ingestion to a later phase; MVP covers file uploads only

C) Partial — accept uploaded `.zip` archives of source code folders (no Git clone)

X) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 4 — Deployment & Runtime Environment

Where will this application run during development and testing?

A) Fully local — frontend, backend, SQLite, embeddings, and Ollama (if chosen) all on the developer machine; Pinecone cloud only for vectors

B) Local backend + frontend with Docker Compose for reproducible setup

C) Cloud-hosted free tier deployment (e.g., Render/Railway free tier for API, Vercel/Netlify for frontend)

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 5 — User Model & Authentication

Who will use this application?

A) Single local user — no authentication required (simplest for learning)

B) Multi-user with basic authentication (username/password stored locally)

C) Multi-user with session-based auth and per-user document isolation

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 6 — Conversation Memory Scope

How should conversation memory work?

A) Session-only — memory cleared when the browser tab/session ends

B) Persistent — store full conversation history in SQLite, user can resume past chats

C) Persistent with configurable window — store history but only send last N turns to the LLM

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 7 — Chunking Strategy

Which chunking approach should the MVP implement?

A) Fixed-size chunks with overlap (e.g., 512 tokens, 50-token overlap) — simplest baseline

B) Semantic/recursive chunking by document structure (headings, paragraphs, code blocks)

C) Both — fixed-size as default with optional structure-aware chunking per document type

X) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 8 — Guardrails

What level of guardrails should the MVP include?

A) Basic — input length limits, empty-query rejection, and "I don't know" when retrieval score is below threshold

B) Moderate — basic guardrails plus prompt injection detection heuristics and source-grounding enforcement (answer only from retrieved context)

C) Comprehensive — moderate plus content filtering, PII redaction, and hallucination scoring

X) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 9 — Evaluation Workflows

How should RAG evaluation be implemented in the MVP?

A) Manual — admin UI to rate answers (thumbs up/down) and log retrieval quality metrics

B) Automated baseline — include a small golden Q&A dataset and run retrieval/answer metrics (e.g., hit rate, MRR, faithfulness score)

C) Both manual feedback and automated baseline evaluation

D) Defer evaluation features to a later phase — focus MVP on core RAG pipeline

X) Other (please describe after [Answer]: tag below)

[Answer]: D

---

## Question 10 — Free-Tier Constraint & Pinecone Fallback

Pinecone Starter is free but has limits (index size, operations). If Pinecone limits become restrictive during learning, what is your preference?

A) Stay with Pinecone only — accept limits and work within free tier constraints

B) Primary Pinecone with documented fallback to ChromaDB (local, free, no cloud dependency)

C) Use ChromaDB locally instead of Pinecone — fully free, no cloud vector DB

X) Other (please describe after [Answer]: tag below)

[Answer]: A

*Updated per user request: changed from C (ChromaDB) to Pinecone Starter (Free Tier).*

What are acceptable limits for uploaded documents in the MVP?

A) Small — max 10 MB per file, max 50 pages per PDF, synchronous processing only

B) Medium — max 50 MB per file, max 200 pages per PDF, synchronous with progress indicator

C) Large — no strict limits; implement background job queue for heavy processing

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 12 — UI Language & Scope

What should the frontend cover in the MVP?

A) Chat interface + document management + admin dashboard (full scope from your brief)

B) Chat interface + document management only (defer admin metrics dashboard)

C) Chat interface only first; document management added in phase 2

X) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 13 — Security Extensions

Should security extension rules be enforced for this project?

A) Yes — enforce all SECURITY rules as blocking constraints (recommended for production-grade applications)

B) No — skip all SECURITY rules (suitable for PoCs, prototypes, and experimental projects)

X) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 14 — Resiliency Extensions

Should the resiliency baseline be applied to this project?

**What this extension is.** Enabling it applies directional, design-time best practices for building resilient systems (fault tolerance, observability, recoverability).

**What this extension is NOT.** It does not make your workload production-ready or certify availability targets. It is a starting point for good resiliency decisions.

A) Yes — apply the resiliency baseline as directional best practices (recommended if you want to learn enterprise patterns)

B) No — skip the resiliency baseline (suitable for PoCs and rapid learning projects)

X) Other (please describe after [Answer]: tag below)

[Answer]: B

---

## Question 15 — Property-Based Testing Extension

Should property-based testing (PBT) rules be enforced for this project?

A) Yes — enforce all PBT rules as blocking constraints (recommended for projects with data transformations and business logic)

B) Partial — enforce PBT rules only for pure functions and serialization round-trips

C) No — skip all PBT rules (suitable for learning projects focused on integration over algorithmic logic)

X) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 16 — Success Criteria

What defines MVP success for this learning project?

A) End-to-end flow works: upload document → ask question → get cited answer with retrieval scores

B) Above plus admin metrics visible and at least one evaluation metric tracked

C) Above plus ability to compare two chunking or retrieval strategies side-by-side

D) Full feature set from your brief including evaluation workflows and all admin metrics

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---
