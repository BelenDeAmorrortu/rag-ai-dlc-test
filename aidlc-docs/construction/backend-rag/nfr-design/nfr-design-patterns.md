# NFR Design Patterns — backend-rag

## 1. Pipeline Orchestrator Pattern
Sequential manual RAG stages in `RAGOrchestrator` — no framework abstractions (FR-4.1).

## 2. Adapter Pattern — LLM Client
`GeminiLLMClient` wraps `google-genai` SDK; mockable in tests.

## 3. Adapter Extension — Vector Search
`PineconeVectorStore.search()` added alongside upsert/delete from Unit 1.

## 4. In-Memory Session Repository
Thread-safe dict with TTL eviction; no SQLite (FR-3.7).

## 5. Fail-Soft vs Fail-Hard
- Low retrieval scores → 200 with "I don't know" (fail-soft)
- Gemini/Pinecone errors → 502 (fail-hard)
- Invalid input → 400 (fail-hard)

## 6. Token Budget Trimming
Remove oldest history turns first, then truncate context block.

## 7. Grounding Enforcement
System prompt + context-only user message; citations from chunks in context only.

---
