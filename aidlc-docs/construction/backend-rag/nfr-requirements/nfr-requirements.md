# NFR Requirements — backend-rag

## Scope

Non-functional requirements for Unit 2: chat API, manual RAG pipeline, Gemini LLM, session memory, guardrails.

---

## Performance (NFR-P)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-P-01 | End-to-end chat response (retrieve + LLM) SHOULD complete within **30 seconds** | ≤ 30s p95 | Should |
| NFR-P-02 | Pinecone retrieval SHOULD complete within **3 seconds** | ≤ 3s | Should |
| NFR-P-03 | Gemini API call timeout **60 seconds** | Hard timeout | Must |
| NFR-P-04 | Query embedding reuses warm model (< 1s after first load) | ≤ 1s | Should |
| NFR-P-05 | Session store lookup **< 10ms** | In-memory | Must |

---

## Scalability (NFR-S)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-S-01 | Support **10 concurrent chat sessions** in-memory on dev machine | 10 sessions | Should |
| NFR-S-02 | Session history capped at **20 turns** (10 Q&A pairs) before token trim | Configurable | Should |
| NFR-S-03 | No horizontal scaling required | N/A | Must |

---

## Availability & Reliability (NFR-A)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-A-01 | Gemini API failure → HTTP 502 with generic message | Must | Must |
| NFR-A-02 | Pinecone query failure → HTTP 502 | Must | Must |
| NFR-A-03 | Low retrieval scores → graceful 200 "I don't know" (not error) | Must | Must |
| NFR-A-04 | Session data lost on restart — acceptable | N/A | Must |
| NFR-A-05 | Expired sessions evicted automatically (TTL 3600s) | Must | Should |

---

## Security (NFR-SEC)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-SEC-01 | `GEMINI_API_KEY` from env only; never logged or committed | Must | Must |
| NFR-SEC-02 | Prompt injection heuristic checks on all user input | Must | Must |
| NFR-SEC-03 | Do not echo injection patterns in error responses | Must | Must |
| NFR-SEC-04 | No auth required (local single user) | Must | Must |
| NFR-SEC-05 | User queries not persisted to SQLite | Must | Must |

---

## Maintainability (NFR-M)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-M-01 | Each RAG stage in separate module under `app/rag/` | Must | Must |
| NFR-M-02 | System prompt externalized in `prompts.py` constant or template file | Must | Should |
| NFR-M-03 | Unit tests for guardrails and token counter (pure functions) | Must | Should |
| NFR-M-04 | Mock LLM client for orchestrator unit tests | Should | Should |

---

## Cost (NFR-CO)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-CO-01 | Gemini **Free Tier** only (`gemini-2.0-flash` or equivalent) | Must | Must |
| NFR-CO-02 | No paid embedding API for queries (local model) | Must | Must |
| NFR-CO-03 | top_k=5 default to limit context size and API tokens | Must | Should |

---

## Observability (NFR-O)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-O-01 | Log retrieval duration, chunk count, max score per query | Should | Should |
| NFR-O-02 | Log LLM latency; do NOT log full prompts at INFO | Should | Should |
| NFR-O-03 | No token usage dashboard (deferred) | N/A | N/A |

---

## Compatibility (NFR-C)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-C-01 | google-generativeai SDK or google-genai package | Latest stable | Must |
| NFR-C-02 | Compatible with Pinecone search API from Unit 1 | Must | Must |

---

## Traceability

| Unit NFR | Project NFR / FR |
|----------|------------------|
| NFR-P-01 | NFR-3.2 |
| NFR-SEC-01 | NFR-7.1, NFR-2.3 |
| NFR-SEC-05 | NFR-6.2, FR-3.7 |
| NFR-CO-01 | NFR-1.4 |
| NFR-M-01 | NFR-4.1, FR-4.1 |

---

## Validation Criteria (Build & Test)

1. Chat with indexed doc returns answer + citations in < 30s
2. Empty query returns 400
3. Query with no indexed docs returns helpful message (no 500)
4. Missing GEMINI_API_KEY fails at startup or first call with clear error

---
