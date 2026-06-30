# Story Generation Plan

## Overview

Convert approved requirements (`aidlc-docs/inception/requirements/requirements.md`) into user stories and personas for the AI-Powered Technical Knowledge Assistant MVP.

**Scope**: Document management, ingestion pipeline, chat Q&A with citations — admin dashboard and evaluation deferred.

---

## Story Breakdown Approaches (Choose One)

| Approach | Description | Best For This Project |
|----------|-------------|----------------------|
| **User Journey-Based** | Stories follow upload → process → query → cite workflows | Strong fit — MVP success is an end-to-end journey |
| **Feature-Based** | Stories grouped by Document Management, Processing, Chat, Guardrails | Good for modular backend implementation |
| **Persona-Based** | Stories grouped by user type | Limited value — single local user |
| **Domain-Based** | Stories by ingestion / retrieval / generation domains | Good for learning RAG concepts separately |
| **Epic-Based** | Hierarchical epics with sub-stories | Good for phased delivery within MVP |

**Recommended default**: Hybrid **User Journey + Feature-Based** — primary organization by user workflow, secondary grouping by feature area for traceability.

---

## Execution Checklist

### Phase A: Planning Decisions (answer questions below first)

- [x] Review and confirm story breakdown approach (Question 1)
- [x] Confirm persona scope (Question 2)
- [x] Confirm story granularity (Question 3)
- [x] Confirm acceptance criteria format (Question 4)
- [x] Confirm priority labeling (Question 5)
- [x] Confirm edge case coverage (Question 6)
- [x] Confirm deferred feature handling (Question 7)
- [x] Resolve all [Answer]: tags in this document
- [x] User approves story generation plan

### Phase B: Persona Generation

- [x] Generate `aidlc-docs/inception/user-stories/personas.md`
- [x] Define primary persona: Developer/Learner using the assistant locally
- [x] Include goals, frustrations, technical comfort level, and success metrics
- [x] Map persona to MVP user journeys (upload, manage, chat)

### Phase C: User Story Generation

- [x] Generate `aidlc-docs/inception/user-stories/stories.md`
- [x] Organize stories per approved breakdown approach
- [x] Cover all MVP functional requirements (FR-1 through FR-6.6)
- [x] Apply INVEST criteria to each story
- [x] Include acceptance criteria for every story
- [x] Map each story to requirement IDs (FR-x.x traceability)
- [x] Label stories as MVP or Deferred where applicable
- [x] Include error/edge-case stories (file too large, OCR needed, low retrieval score)

### Phase D: Validation

- [x] Verify all MVP functional requirements have at least one story
- [x] Verify MVP success criteria covered by story acceptance criteria
- [x] Verify no admin/evaluation stories included (deferred per requirements)
- [x] Verify persona-to-story mapping complete
- [x] Mark all Phase B–D checkboxes complete

---

## Planning Questions

Please answer each question by filling in the letter after `[Answer]:`.

---

## Question 1 — Story Organization

How should user stories be organized in `stories.md`?

A) User Journey-Based — sections: Upload & Index → Manage Documents → Ask Questions → View Citations

B) Feature-Based — sections: Document Management | Document Processing | Chat & Q&A | Guardrails

C) Hybrid — primary sections by user journey, sub-grouped by feature area (recommended)

D) Epic-Based — top-level epics (Ingestion, Retrieval, Generation) with nested stories

X) Other (please describe after [Answer]: tag below)

[Answer]: C — Hybrid User Journey + Feature-Based

---

## Question 2 — Personas

How many personas should be defined?

A) Single persona — "Alex, the Developer Learner" (matches single local user, no auth)

B) Two personas — Developer Learner + Future Admin (admin stories deferred but persona reserved)

C) Three personas — Developer Learner + Technical Writer (content uploader) + Future Evaluator

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 3 — Story Granularity

What level of detail should each story have?

A) Coarse — ~8–12 stories covering major capabilities (e.g., "Upload and index a document")

B) Medium — ~15–25 stories with one clear user action per story (recommended for learning traceability)

C) Fine — ~30+ stories splitting upload, validation, OCR, chunking, embedding, indexing separately

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 4 — Acceptance Criteria Format

What format should acceptance criteria use?

A) Bullet checklist — "Given/When/Then" style scenarios as bullet points

B) Numbered Given-When-Then — formal BDD-style AC blocks per story

C) Simple checklist — plain "System shall..." statements mapped to requirements

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 5 — Priority Labels

How should story priority be labeled?

A) MVP / Deferred — align with requirements document priority columns

B) Must Have / Should Have / Could Have (MoSCoW)

C) P0 / P1 / P2 numeric priority

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 6 — Edge Cases & Error Scenarios

Should dedicated error/edge-case stories be included?

A) Yes — separate stories for: file too large, PDF page limit, OCR fallback, empty query, low retrieval score, processing failure

B) Partial — include edge cases as acceptance criteria within main stories, not separate stories

C) Minimal — only happy-path stories; edge cases documented in AC bullets of main stories

X) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 7 — Deferred Features in Stories

How should deferred features (admin dashboard, evaluation, repo ingestion) appear?

A) Omit entirely — only MVP stories in stories.md

B) Include as "Deferred" epics/stories marked out of scope with brief description for future reference

C) Include only in a "Future Backlog" appendix section at end of stories.md

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 8 — Story ID Convention

What story ID format should be used?

A) US-001, US-002, ... (sequential)

B) Epic-prefixed — ING-001 (Ingestion), CHAT-001 (Chat), DOC-001 (Document Management)

C) Requirement-mapped — US-FR-1-1 tied directly to requirement IDs

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---

## Question 9 — Conversation Memory Stories

Session-only memory was chosen. How should multi-turn chat be represented?

A) Single story — "Continue conversation within session" with AC for context carry-over

B) Two stories — one for starting a chat, one for follow-up questions in same session

C) Three stories — start chat, follow-up, session reset on tab close

X) Other (please describe after [Answer]: tag below)

[Answer]: C

---

## Question 10 — Chunking Strategy Stories

Both fixed-size and structure-aware chunking were chosen. How to represent in stories?

A) Single story — "Index document with appropriate chunking" with AC covering both strategies per doc type

B) Two stories — one for default fixed-size chunking, one for structure-aware chunking on Markdown/text

C) Three stories — upload triggers auto-selection; plus stories for user-visible chunk count/metadata

X) Other (please describe after [Answer]: tag below)

[Answer]: A

---
