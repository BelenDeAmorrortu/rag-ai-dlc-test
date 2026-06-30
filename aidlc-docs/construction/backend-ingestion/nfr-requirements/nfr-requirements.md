# NFR Requirements — backend-ingestion

## Scope

Non-functional requirements for Unit 1: document upload, extraction, OCR, chunking, embedding, and Pinecone indexing. Derived from project-level requirements (NFR-1 through NFR-7) scoped to ingestion responsibilities.

---

## Performance (NFR-P)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-P-01 | Single document upload + full indexing MUST complete within **120 seconds** for a 10 MB / 50-page PDF on typical dev hardware | ≤ 120s p95 | Should |
| NFR-P-02 | Text-only files (MD/TXT) under 1 MB MUST index within **15 seconds** | ≤ 15s p95 | Should |
| NFR-P-03 | API list/get endpoints MUST respond within **500 ms** | ≤ 500ms | Must |
| NFR-P-04 | Delete endpoint MUST complete within **5 seconds** (including Pinecone delete) | ≤ 5s | Should |
| NFR-P-05 | Embedding batch processing MUST use batches of 32 to balance memory and speed | Configurable | Must |
| NFR-P-06 | Pinecone upsert MUST use batches of 100 vectors | Configurable | Must |
| NFR-P-07 | Synchronous processing blocks HTTP response — acceptable for MVP (FR-2.9) | N/A | Must |
| NFR-P-08 | First embedding model load MAY take up to 30s (cold start); subsequent calls amortized | ≤ 30s once | Should |

**Rationale**: Learning project with small files; no background queue. User waits for upload response with final status.

---

## Scalability (NFR-S)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-S-01 | Support up to **100 indexed documents** within Pinecone Starter free tier | 100 docs | Should |
| NFR-S-02 | Support up to **10,000 total chunks** in Pinecone index | 10K vectors | Should |
| NFR-S-03 | Concurrent uploads: best-effort sequential per worker; no hard multi-tenant isolation | 1-2 concurrent | Must |
| NFR-S-04 | No horizontal scaling required for MVP | N/A | Must |
| NFR-S-05 | File storage grows linearly with uploads; no automatic cleanup | User-managed | Must |

**Pinecone Starter limits** (documented constraint): Monitor index size and operation counts during learning; design for small corpus.

---

## Availability & Reliability (NFR-A)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-A-01 | No HA or failover required — single local instance | N/A | Must |
| NFR-A-02 | Pipeline failure MUST set document status `failed` with error_message | 100% | Must |
| NFR-A-03 | Partial Pinecone upsert failure MUST trigger vector rollback for document_id | Best-effort | Must |
| NFR-A-04 | SQLite and local files persist across backend restarts | Must | Must |
| NFR-A-05 | In-flight processing lost on server crash → document stuck in `processing`; user may re-index | Acceptable | Should |
| NFR-A-06 | Pinecone unavailable → failed status with "vector store error" | Must | Must |
| NFR-A-07 | Tesseract unavailable → failed status with install guidance | Must | Must |

---

## Security (NFR-SEC)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-SEC-01 | Pinecone API key loaded from environment only; never logged or committed | Must | Must |
| NFR-SEC-02 | Upload MIME type validated by extension AND content sniffing (python-magic or file signature) | Must | Should |
| NFR-SEC-03 | Filenames sanitized to prevent path traversal | Must | Must |
| NFR-SEC-04 | No authentication on API (single local user) — bind to localhost in dev | Must | Must |
| NFR-SEC-05 | Uploaded files stored outside web root; served only via application logic | Must | Must |
| NFR-SEC-06 | No PII redaction in ingestion (deferred per FR-5.6) | N/A | N/A |
| NFR-SEC-07 | CORS restricted to frontend origin in dev (`http://localhost:5173`) | Must | Should |

**Note**: Security Baseline extension disabled — PoC-appropriate controls only.

---

## Maintainability (NFR-M)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-M-01 | Each pipeline stage in separate module (extractor, ocr, chunking, etc.) | Must | Must |
| NFR-M-02 | All thresholds externalized via Settings (env / `.env`) | Must | Must |
| NFR-M-03 | Structured logging at INFO for pipeline stages; ERROR on failures | Must | Should |
| NFR-M-04 | Unit tests for chunking strategies and validation rules | ≥ 80% on pure functions | Should |
| NFR-M-05 | Integration test: upload sample PDF → verify SQLite + Pinecone | 1 test minimum | Should |
| NFR-M-06 | Type hints on all public functions (Python 3.12+) | Must | Should |
| NFR-M-07 | README section for ingestion setup (Tesseract, model download) | Must | Should |

---

## Data & Storage (NFR-D)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-D-01 | SQLite file at configurable path (default `./data/rag.db`) | Must | Must |
| NFR-D-02 | Upload directory configurable (default `./uploads/`) | Must | Must |
| NFR-D-03 | Pinecone index name configurable via env | Must | Must |
| NFR-D-04 | Vector dimension MUST be 384 (all-MiniLM-L6-v2) | Fixed | Must |
| NFR-D-05 | Document metadata in SQLite; chunk text in Pinecone metadata preview only | Must | Must |
| NFR-D-06 | UTC timestamps for created_at / updated_at | Must | Must |

---

## Observability (NFR-O)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-O-01 | Log ingestion duration per document (extract, chunk, embed, index phases) | Should | Should |
| NFR-O-02 | Log chunk_count and vector upsert count on success | Should | Should |
| NFR-O-03 | No metrics dashboard (deferred FR-6.x) | N/A | N/A |
| NFR-O-04 | No APM or distributed tracing for MVP | N/A | Must |

---

## Compatibility (NFR-C)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-C-01 | Python 3.12+ required | Must | Must |
| NFR-C-02 | Tesseract 5.x binary on system PATH | Must | Must |
| NFR-C-03 | macOS and Linux dev support; Windows best-effort | Should | Should |
| NFR-C-04 | Pinecone SDK v3+ compatible with Starter tier | Must | Must |

---

## Cost (NFR-CO)

| ID | Requirement | Target | Priority |
|----|-------------|--------|----------|
| NFR-CO-01 | Pinecone Starter free tier only — no paid upgrade paths in code | Must | Must |
| NFR-CO-02 | Embeddings run locally — no paid embedding API | Must | Must |
| NFR-CO-03 | OCR via open-source Tesseract only | Must | Must |

---

## Out of Scope (Ingestion Unit)

- Background job queues / Celery
- Multi-user authentication
- Rate limiting
- CDN / cloud file storage
- Automated Pinecone index provisioning in CI
- Resiliency Baseline patterns (extension disabled)

---

## Traceability to Project Requirements

| Unit NFR | Project NFR |
|----------|-------------|
| NFR-P-01–P-08 | NFR-3.1, NFR-3.3 |
| NFR-S-01–S-05 | NFR-1.2 |
| NFR-A-04, NFR-D-* | NFR-6.1, NFR-6.3, NFR-6.4 |
| NFR-SEC-01 | NFR-7.1 |
| NFR-SEC-02–05 | NFR-7.2, NFR-7.3 |
| NFR-M-01–M-02 | NFR-4.1, NFR-4.4 |
| NFR-CO-* | NFR-1.1–NFR-1.3, NFR-1.5 |

---

## Acceptance Criteria for NFR Validation (Build & Test)

1. Upload 5-page PDF completes in < 60s on dev machine
2. List documents returns in < 500ms with 50 documents
3. Pinecone API key absent → clear startup error
4. 11 MB file rejected with HTTP 400
5. Delete removes vectors verifiable via Pinecone query

---
