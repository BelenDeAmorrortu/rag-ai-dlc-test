# Business Logic Model — backend-rag

## Overview

Manual RAG pipeline orchestrated by `RAGOrchestrator`, exposed via `ChatService` and `POST /api/chat/message`.

```text
Chat API --> ChatService --> RAGOrchestrator
                                  |
    +----------+----------+-------+--------+----------+
    |          |          |       |        |          |
Guardrails  Retriever  Context  Prompt   TokenCtr   LLMClient
              |          Builder  Engine              |
              v                                      v
         Pinecone                              Gemini API
              ^
              |
      EmbeddingService (shared)
              |
      SessionMemoryStore
```

---

## Workflow: Process Chat Message (US-005, US-006, US-008)

```text
START process_query(session_id, message)
  |
  v
[SessionStore.evict_expired()]
  |
  v
[Guardrails.validate_input(message)] --fail--> RETURN 400
  |
  v
[KnowledgeBase.has_indexed_documents()] --false-->
    RETURN canned "No documents indexed yet"
  |
  v
[SessionStore.get_history(session_id)]
  |
  v
[Retriever.retrieve(message, top_k)]
  |
  v
[Guardrails.validate_retrieval(scored_chunks)] --insufficient-->
    RETURN "I don't know" + empty citations
  |
  v
[Filter chunks where score >= threshold]
  |
  v
[ContextBuilder.build(filtered_chunks)]
  |
  v
[PromptEngine.build_messages(system, history, context, message)]
  |
  v
[TokenCounter.trim_to_budget(messages)]
  |
  v
[LLMClient.generate(messages)] --error--> RETURN 502
  |
  v
[CitationBuilder.from_chunks(filtered_chunks)]
  |
  v
[SessionStore.append(session_id, user=message, assistant=answer)]
  |
  v
RETURN ChatResponse(answer, citations, session_id)
END
```

---

## Component Logic

### Retriever

```python
def retrieve(query: str, top_k: int) -> list[ScoredChunk]:
    vector = embedding_service.encode_query(query)
    results = vector_store.search(vector, top_k)
    return sorted(results, key=lambda c: c.score, reverse=True)
```

**New method on PineconeVectorStore**: `search(query_vector, top_k) -> list[ScoredChunk]`

Pinecone query returns matches with `id`, `score`, `metadata`.

---

### ContextBuilder

```python
def build(chunks: list[ScoredChunk]) -> str:
    blocks = []
    for chunk in chunks:
        meta = chunk.metadata
        header = f"[Source: {meta['document_name']}, chunk {meta['chunk_index']}"
        if meta.get("page_number"):
            header += f", page {meta['page_number']}"
        header += "]\n"
        blocks.append(header + meta.get("text_preview", ""))
    return "\n---\n".join(blocks)
```

---

### PromptTemplateEngine

Builds message list for Gemini:

```text
1. system: SYSTEM_PROMPT (grounding rules)
2. For each history turn: user/assistant messages
3. user: "Context:\n{context}\n\nQuestion: {current_message}"
```

For follow-ups (US-006), history provides prior Q&A; retrieval runs fresh on each turn.

---

### GuardrailsService

**validate_input**:
- Empty/length checks
- Injection pattern regex list

**validate_retrieval**:
- If no matches OR all scores < threshold → `insufficient_context`
- Else → `proceed`

---

### TokenCounter

```python
def trim_to_budget(messages: list[LLMMessage], max_tokens: int) -> list[LLMMessage]:
    # 1. Always keep system + last user message
    # 2. Remove oldest history pairs until under budget
    # 3. If still over, truncate context portion in last user message
```

---

### SessionMemoryStore

```python
_sessions: dict[str, SessionState] = {}

def get_history(session_id: str) -> list[Message]
def append_turn(session_id: str, user: str, assistant: str) -> None
def evict_expired() -> None  # TTL based on last_accessed
```

No persistence. Client generates new UUID on tab open (US-007 — frontend concern).

---

### CitationBuilder

Maps `ScoredChunk` → `Citation`:
- `similarity_score = round(chunk.score, 4)`
- Fields from metadata

Only chunks passed to LLM context are cited.

---

## API Contract

```python
POST /api/chat/message
Request:  { "session_id": "uuid", "message": "How does X work?" }
Response: {
  "session_id": "uuid",
  "answer": "...",
  "citations": [
    {
      "document_id": "...",
      "document_name": "docs.pdf",
      "chunk_index": 2,
      "page_number": 5,
      "section_title": null,
      "excerpt": "...",
      "similarity_score": 0.87
    }
  ]
}
```

---

## Error Responses

| Condition | HTTP | Body |
|-----------|------|------|
| Empty message | 400 | detail message |
| Injection detected | 400 | "Invalid query content" |
| No indexed docs | 200 | answer with KB empty message, citations=[] |
| Low retrieval scores | 200 | "I don't know..." answer, citations=[] |
| Gemini failure | 502 | "LLM service unavailable" |
| Pinecone failure | 502 | "Retrieval service unavailable" |

Note: Guardrail "soft fails" (insufficient context) return 200 with explanatory answer — not errors.

---

## Integration with Unit 1

| Dependency | Usage |
|------------|-------|
| `EmbeddingService.encode_query()` | Query embedding |
| `PineconeVectorStore.search()` | **New** — to be added to shared module |
| `DocumentRepository.list_all()` | KB check for indexed docs |
| `Settings` | Shared thresholds, API keys |

**Extension to vector_store.py**: Add `search()` without breaking ingestion `upsert`/`delete`.

---

## Concurrency

- Session store: thread-safe dict with lock (FastAPI may handle concurrent requests)
- Embedding singleton: shared read-only after load
- Each request independent retrieval + LLM call

---

## Story Coverage

| Story | Workflow Step |
|-------|---------------|
| US-005 | Full pipeline |
| US-006 | Session history in prompt building |
| US-007 | No server-side persistence; TTL eviction only |
| US-008 | CitationBuilder in response |

---

## Manual Pipeline Compliance (FR-4.1)

No LangChain/LlamaIndex. Each stage is an explicit Python class/module:
- `rag/retriever.py`
- `rag/context_builder.py`
- `rag/prompts.py`
- `rag/guardrails.py`
- `rag/token_counter.py`
- `rag/llm_client.py`
- `rag/session.py`
- `rag/orchestrator.py`
- `rag/service.py`
- `api/chat.py`

---
