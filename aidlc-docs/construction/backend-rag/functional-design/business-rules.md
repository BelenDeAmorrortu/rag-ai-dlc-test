# Business Rules — backend-rag

## BR-INPUT: Query Validation

| ID | Rule | Response |
|----|------|----------|
| BR-IN-01 | Message MUST NOT be empty or whitespace-only | HTTP 400: "Message cannot be empty" |
| BR-IN-02 | Message length MUST NOT exceed 2000 characters (configurable) | HTTP 400: "Message exceeds maximum length" |
| BR-IN-03 | session_id MUST be non-empty string (UUID format recommended) | HTTP 400: "Invalid session ID" |

---

## BR-INJECT: Prompt Injection Heuristics

| ID | Rule | Description |
|----|------|-------------|
| BR-IJ-01 | Reject if message contains "ignore previous instructions" (case-insensitive) | Safe rejection message |
| BR-IJ-02 | Reject if message contains "ignore all prior" | Same |
| BR-IJ-03 | Reject if message contains "you are now" role-play override pattern | Same |
| BR-IJ-04 | Reject if message contains "system:" or "SYSTEM:" injection prefix | Same |
| BR-IJ-05 | On injection detection return HTTP 400 with generic message (do not echo pattern) | "Invalid query content" |

---

## BR-RETRIEVE: Semantic Search

| ID | Rule | Description |
|----|------|-------------|
| BR-RT-01 | Embed query using same model as ingestion (`all-MiniLM-L6-v2`) | Consistency |
| BR-RT-02 | Retrieve top_k=5 chunks by default (configurable) | FR-3.2 |
| BR-RT-03 | Search entire Pinecone index (no document filter unless added later) | MVP |
| BR-RT-04 | Scores are cosine similarity from Pinecone (0–1 range expected) | FR-3.6 |
| BR-RT-05 | If no vectors in index → insufficient context response | US-005 empty KB |
| BR-RT-06 | Citations ordered by score descending | US-008 |

---

## BR-THRESHOLD: Retrieval Quality

| ID | Rule | Description |
|----|------|-------------|
| BR-TH-01 | Default retrieval score threshold: 0.5 (configurable) | FR-5.3 |
| BR-TH-02 | If ALL retrieved chunks have score < threshold → no LLM call | Return canned answer |
| BR-TH-03 | Insufficient context answer: "I don't have enough relevant information in the knowledge base to answer that question." | FR-5.3 |
| BR-TH-04 | If at least one chunk >= threshold, proceed with LLM using all top_k chunks (including below-threshold) OR only above-threshold — **use only chunks >= threshold in context** | Grounding quality |

---

## BR-CONTEXT: Context Building

| ID | Rule | Description |
|----|------|-------------|
| BR-CX-01 | Format each chunk as: `[Source: {document_name}, chunk {index}, page {page}]\n{text_preview}` | FR-3.5 |
| BR-CX-02 | Join chunks with `\n---\n` separator | |
| BR-CX-03 | Include up to last 6 session turns (3 Q&A pairs) in LLM messages | US-006 |
| BR-CX-04 | Session history included as prior user/assistant messages, NOT in context block | |
| BR-CX-05 | Context block placed in user message before current question | |

---

## BR-PROMPT: Prompt Templates

| ID | Rule | Description |
|----|------|-------------|
| BR-PR-01 | System prompt MUST instruct: answer ONLY from provided context | FR-4.3, FR-5.5 |
| BR-PR-02 | System prompt MUST instruct: say "I don't know" if context insufficient | |
| BR-PR-03 | System prompt MUST instruct: do not fabricate sources | |
| BR-PR-04 | Do not include chain-of-thought in response | |
| BR-PR-05 | Gemini model: `gemini-2.0-flash` or latest free-tier flash model | NFR-1.4 |

**System prompt template (conceptual)**:
```text
You are a technical knowledge assistant. Answer the user's question using ONLY
the context provided below. If the context does not contain enough information,
say "I don't know." Do not use outside knowledge. Cite sources by referring to
document names from the context.
```

---

## BR-TOKEN: Token Budget

| ID | Rule | Description |
|----|------|-------------|
| BR-TK-01 | Max context budget: 8000 tokens (configurable) | FR-4.4 |
| BR-TK-02 | Estimate tokens via word_count × 1.3 (same as ingestion) | MVP |
| BR-TK-03 | Trim strategy: remove oldest session turns first, then truncate context chunks from lowest score | |
| BR-TK-04 | Always preserve system prompt and current user question | |
| BR-TK-05 | Minimum 1 chunk in context if retrieval passed threshold | |

---

## BR-SESSION: Session Memory

| ID | Rule | Description |
|----|------|-------------|
| BR-SS-01 | Sessions stored in-memory only — never SQLite | FR-3.7 |
| BR-SS-02 | Session TTL: 3600 seconds since last access (configurable) | Cleanup |
| BR-SS-03 | New session_id from client starts empty history | US-007 |
| BR-SS-04 | After successful LLM response, append user message + assistant answer to session | US-006 |
| BR-SS-05 | Server restart clears all sessions | Acceptable |
| BR-SS-06 | Background cleanup evicts expired sessions on each request | |

---

## BR-LLM: Gemini Integration

| ID | Rule | Description |
|----|------|-------------|
| BR-LL-01 | API key from `GEMINI_API_KEY` env var | NFR-7.1 |
| BR-LL-02 | On API error return HTTP 502 with generic message | "LLM service unavailable" |
| BR-LL-03 | Do not log full prompts containing user content at DEBUG in production — INFO logs metadata only | |
| BR-LL-04 | Timeout: 60 seconds per request | NFR-3.2 |

---

## BR-CITE: Citations in Response

| ID | Rule | Description |
|----|------|-------------|
| BR-CI-01 | Citations built from chunks included in LLM context (score >= threshold) | |
| BR-CI-02 | similarity_score rounded to 2 decimal places; UI may display as percentage | NFR-5.4 |
| BR-CI-03 | excerpt = text_preview from metadata | |
| BR-CI-04 | Include page_number and section_title when present in metadata | FR-3.5 |

---

## BR-KB: Knowledge Base Check

| ID | Rule | Description |
|----|------|-------------|
| BR-KB-01 | Before retrieval, check SQLite for at least one document with status `indexed` | US-005 |
| BR-KB-02 | If none indexed → return answer: "No documents indexed yet. Upload documents first." | No LLM call |

---

## Requirements Traceability

| Rule Group | Requirements |
|------------|-------------|
| BR-INPUT, BR-INJECT | FR-5.1, FR-5.2, FR-5.4 |
| BR-RETRIEVE, BR-THRESHOLD | FR-3.2, FR-5.3 |
| BR-CONTEXT, BR-PROMPT | FR-3.3, FR-4.3, FR-5.5 |
| BR-TOKEN | FR-4.4 |
| BR-SESSION | FR-3.7, FR-3.8, NFR-6.2 |
| BR-LLM | FR-3.4 |
| BR-CITE | FR-3.5, FR-3.6 |

---
