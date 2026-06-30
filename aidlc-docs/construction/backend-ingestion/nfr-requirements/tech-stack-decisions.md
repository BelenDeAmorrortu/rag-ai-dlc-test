# Tech Stack Decisions — backend-ingestion

## Decision Summary

| Layer | Choice | Rationale |
|-------|--------|-----------|
| Language | Python 3.12+ | Project requirement; strong ML/OCR ecosystem |
| Web framework | FastAPI | Project requirement; async-ready, OpenAPI docs |
| ASGI server | uvicorn | Standard FastAPI dev/prod server |
| Package manager | uv or pip + pyproject.toml | Modern Python dependency management |
| ORM / DB | SQLAlchemy 2.x + SQLite | Lightweight local metadata store |
| Migrations | Alembic (optional) or init script | MVP: single `documents` table via create_all |
| PDF extraction | pdfplumber | Reliable text layer extraction per page |
| OCR | pytesseract + Tesseract 5.x | Free, local, project requirement |
| PDF images for OCR | pdf2image + poppler | Convert PDF pages for Tesseract |
| Chunking tokens | tiktoken (`cl100k_base`) or word heuristic | MVP: word × 1.3 heuristic (no extra dep) |
| Embeddings | sentence-transformers 3.x | Local all-MiniLM-L6-v2 |
| Vector DB client | pinecone-client 5.x | Pinecone Starter free tier |
| File upload | python-multipart | FastAPI file upload support |
| Config | pydantic-settings | Env-based Settings with validation |
| Logging | Python stdlib logging | No extra dependency |
| Testing | pytest + pytest-asyncio + httpx | FastAPI test client |
| MIME detection | python-magic (optional) or extension-only | MVP: extension + content-type header; magic optional |

---

## Core Dependencies (pyproject.toml)

```toml
[project]
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.115.0",
    "uvicorn[standard]>=0.32.0",
    "python-multipart>=0.0.12",
    "sqlalchemy>=2.0.36",
    "pydantic-settings>=2.6.0",
    "pdfplumber>=0.11.0",
    "pytesseract>=0.3.13",
    "pdf2image>=1.17.0",
    "sentence-transformers>=3.3.0",
    "pinecone-client>=5.0.0",
    "httpx>=0.28.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.3.0",
    "pytest-asyncio>=0.24.0",
]
```

---

## System Dependencies (Developer Machine)

| Tool | Purpose | Install (macOS) |
|------|---------|-----------------|
| Tesseract 5.x | OCR | `brew install tesseract` |
| Poppler | PDF to image for OCR | `brew install poppler` |
| Python 3.12+ | Runtime | `brew install python@3.12` |

---

## Rejected Alternatives

| Alternative | Reason Rejected |
|-------------|-----------------|
| LangChain document loaders | Manual pipeline requirement (FR-4.1) |
| LlamaIndex ingestion | Same as above |
| PyPDF2 alone | pdfplumber better page-level extraction |
| OpenAI embeddings | Cost constraint; local model required |
| ChromaDB | Pinecone chosen per requirements |
| Celery + Redis async queue | Sync MVP; deferred complexity |
| PostgreSQL | SQLite sufficient for local single-user |
| Docker Compose | NFR-2.4 — plain local setup |

---

## Configuration (.env.example)

```bash
# Required
PINECONE_API_KEY=your-pinecone-key
PINECONE_INDEX_NAME=rag-learning-index

# Optional (defaults shown)
SQLITE_DB_PATH=./data/rag.db
UPLOAD_DIR=./uploads
MAX_FILE_SIZE_MB=10
MAX_PDF_PAGES=50
CHUNK_SIZE_TOKENS=512
CHUNK_OVERLAP_TOKENS=50
EMBEDDING_MODEL=all-MiniLM-L6-v2
EMBEDDING_BATCH_SIZE=32
PINECONE_UPSERT_BATCH_SIZE=100
TESSERACT_CMD=          # auto-detect if empty
CORS_ORIGINS=http://localhost:5173
LOG_LEVEL=INFO
```

---

## Pinecone Index Setup (Manual, One-Time)

| Setting | Value |
|---------|-------|
| Dimensions | 384 |
| Metric | cosine |
| Cloud | AWS (Starter default) |
| Pod type | Starter (free) |

**Note**: Index created manually in Pinecone console before first run. Code validates index exists at startup.

---

## Module-to-Technology Mapping

| Module | Libraries |
|--------|-----------|
| `api/documents.py` | FastAPI, python-multipart |
| `ingestion/extractor.py` | pdfplumber |
| `ingestion/ocr.py` | pytesseract, pdf2image |
| `ingestion/chunking.py` | stdlib regex |
| `storage/embeddings.py` | sentence-transformers, torch (transitive) |
| `storage/vector_store.py` | pinecone-client |
| `storage/database.py` | SQLAlchemy |
| `storage/file_storage.py` | stdlib pathlib, shutil |
| `config/settings.py` | pydantic-settings |

---

## Performance Considerations

| Component | Strategy |
|-----------|----------|
| Embedding model | Lazy singleton load; cache in process memory |
| pdfplumber | Open file once; close in finally block |
| OCR | Most expensive step; only when triggered |
| Pinecone upsert | Batch 100; retry once on transient error |
| SQLite | WAL mode enabled for concurrent reads during processing |

---

## Shared with Unit 2 (backend-rag)

| Component | Owner | Shared Usage |
|-----------|-------|--------------|
| `storage/embeddings.py` | Unit 1 | Unit 2 uses `embed_query()` |
| `storage/vector_store.py` | Unit 1 | Unit 2 uses `search()` |
| `config/settings.py` | Shared | Both units |
| `models/document.py` | Unit 1 | Unit 2 reads metadata via Pinecone |

---

## Version Pinning Strategy

- **Major versions pinned** in pyproject.toml with minimum bounds
- **Lock file** (`uv.lock` or `requirements.lock`) generated at first install
- **sentence-transformers** may pull torch — expect ~2GB download on first run

---

## Decision Log

| Date | Decision | Decided By |
|------|----------|------------|
| 2026-06-29 | pdfplumber over PyPDF2 | NFR assessment — page-level extraction |
| 2026-06-29 | Word heuristic over tiktoken for MVP | Reduce dependencies; acceptable for learning |
| 2026-06-29 | SQLAlchemy create_all over Alembic for MVP | Single table; simpler setup |
| 2026-06-29 | Manual Pinecone index creation | Starter tier; no IaC stage |

---
