# Code Summary — backend-ingestion

## Generated Application Code

**Root**: `/Users/belu/Desktop/Bewise/rag-ai-dlc-test/backend/`

### Project Setup
- `pyproject.toml` — dependencies and pytest config
- `app/main.py` — FastAPI app with CORS and lifespan validation
- `app/startup.py` — Pinecone and directory startup checks
- `app/config/settings.py` — pydantic-settings configuration
- `app/dependencies.py` — DI wiring for services

### Domain Models
- `app/models/document.py` — ProcessingStatus, DocumentResponse DTOs
- `app/models/chunk.py` — Chunk, ExtractionResult, VectorRecord

### Storage Layer
- `app/storage/database.py` — SQLAlchemy DocumentRepository + FileStorageManager
- `app/storage/embeddings.py` — EmbeddingService singleton (all-MiniLM-L6-v2)
- `app/storage/vector_store.py` — PineconeVectorStore adapter

### Ingestion Pipeline
- `app/ingestion/validator.py` — UploadValidator + TextExtractor
- `app/ingestion/ocr.py` — TesseractOCRAdapter
- `app/ingestion/chunking.py` — ChunkingEngine (fixed + structure-aware)
- `app/ingestion/orchestrator.py` — IngestionOrchestrator with rollback
- `app/ingestion/service.py` — DocumentService facade

### API
- `app/api/documents.py` — REST endpoints for US-001–US-004

### Tests
- `tests/unit/test_validator.py`
- `tests/unit/test_chunking.py`

### Workspace Root
- `.env.example`, `.gitignore`, `README.md`

## Stories Implemented

| Story | Status |
|-------|--------|
| US-001 Upload and Index | Implemented |
| US-002 View Documents | Implemented |
| US-003 Delete Document | Implemented |
| US-004 Re-index Document | Implemented |

## Run Instructions

```bash
cd backend && pip install -e ".[dev]" && uvicorn app.main:app --reload
```

## Notes

- Chat API (Unit 2) not yet implemented — `/api/chat` comes in `backend-rag`
- Requires valid Pinecone index (384 dims) and API key at startup
- First embedding request downloads ~400MB model

---
