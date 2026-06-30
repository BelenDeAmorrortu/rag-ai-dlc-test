# Application Design Plan

## Context
- **Source**: Approved requirements, user stories, execution plan (3 units)
- **Approach**: Standard depth — modular monolith backend, REST API, manual RAG pipeline
- **Decisions pre-resolved by prior phases**: Pinecone, Gemini, SQLite, manual pipeline (no LangChain), 3-unit decomposition

## Design Decisions (Approved via Execution Plan)

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Backend structure | Single FastAPI app, modular subpackages | Simpler local dev; units are logical modules |
| API style | REST JSON (synchronous) | Matches sync processing requirement (FR-2.9) |
| Chat delivery | Full response (no SSE) | MVP simplicity; NFR-3.2 allows <30s |
| Session memory | In-memory on backend per session ID | FR-3.7 session-only; browser sends session ID |
| Pinecone layout | Single index, metadata filters by document_id | Starter free tier; simpler ops |
| File storage | Local `uploads/` directory | NFR-6.3 |

## Execution Checklist

### Phase A: Planning
- [x] Analyze requirements and user stories
- [x] Document design decisions (derived from approved execution plan)
- [x] User approves approach via execution plan approval

### Phase B: Artifact Generation
- [x] Generate `components.md`
- [x] Generate `component-methods.md`
- [x] Generate `services.md`
- [x] Generate `component-dependency.md`
- [x] Generate consolidated `application-design.md`
- [x] Validate design completeness and consistency

---
