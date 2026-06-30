# Component Methods

Method signatures define interfaces only. Detailed business rules are specified in per-unit Functional Design (CONSTRUCTION phase).

---

## FC-4: API Client Layer

```typescript
// documentsApi
uploadDocument(file: File): Promise<DocumentResponse>
listDocuments(): Promise<DocumentListResponse>
getDocument(id: string): Promise<DocumentResponse>
deleteDocument(id: string): Promise<void>
reindexDocument(id: string): Promise<DocumentResponse>

// chatApi
sendMessage(sessionId: string, message: string): Promise<ChatResponse>
```

---

## BC-1: Document API Router

```python
POST   /api/documents/upload          -> DocumentResponse
GET    /api/documents                 -> list[DocumentResponse]
GET    /api/documents/{document_id}   -> DocumentResponse
DELETE /api/documents/{document_id}   -> None
POST   /api/documents/{document_id}/reindex -> DocumentResponse
```

**Validation**: Max 10 MB; allowed MIME types (PDF, text/plain, text/markdown); PDF max 50 pages.

---

## BC-2: Ingestion Orchestrator

```python
def ingest_document(document_id: str, file_path: Path, mime_type: str) -> IngestionResult:
    """Run full synchronous pipeline: extract -> OCR? -> chunk -> embed -> index."""

def reindex_document(document_id: str) -> IngestionResult:
    """Delete existing vectors, re-run ingest_document on stored file."""
```

---

## BC-3: Text Extractor

```python
def extract_text(file_path: Path, mime_type: str) -> ExtractionResult:
    """
    Returns:
        text: str
        pages: list[PageText] | None
        needs_ocr: bool
    """
```

---

## BC-4: OCR Processor

```python
def ocr_pdf(file_path: Path) -> ExtractionResult:
    """Tesseract OCR for scanned PDFs. Returns text with page boundaries."""
```

---

## BC-5: Chunking Engine

```python
def chunk_document(text: str, mime_type: str, document_id: str) -> list[Chunk]:
    """
    Strategy selection:
        - text/markdown -> structure-aware (headings/sections)
        - text/plain    -> structure-aware (paragraphs)
        - application/pdf -> fixed-size (512 tokens, 50 overlap)
    """

def chunk_fixed(text: str, chunk_size: int, overlap: int) -> list[Chunk]

def chunk_by_structure(text: str, mime_type: str) -> list[Chunk]
```

**Chunk model**:
```python
@dataclass
class Chunk:
    id: str
    document_id: str
    text: str
    chunk_index: int
    page_number: int | None
    section_title: str | None
    token_count: int
```

---

## BC-6: Embedding Generator

```python
def embed_texts(texts: list[str]) -> list[list[float]]:
    """Batch embed using all-MiniLM-L6-v2 (384 dimensions)."""

def embed_query(query: str) -> list[float]:
    """Single query embedding for retrieval."""
```

---

## BC-7: Vector Store Client

```python
def upsert_chunks(chunks: list[Chunk], vectors: list[list[float]]) -> int:
    """Upsert to Pinecone with metadata: document_id, chunk_index, page, section."""

def delete_by_document(document_id: str) -> int:
    """Delete all vectors for a document."""

def search(query_vector: list[float], top_k: int) -> list[ScoredChunk]:
    """Semantic search; returns chunks with similarity scores."""
```

---

## BC-8: Document Repository

```python
def create(document: DocumentCreate) -> Document
def get_by_id(document_id: str) -> Document | None
def list_all() -> list[Document]
def update_status(document_id: str, status: ProcessingStatus, **metadata) -> Document
def delete(document_id: str) -> None
```

**Document model**:
```python
@dataclass
class Document:
    id: str
    filename: str
    mime_type: str
    file_path: str
    file_size_bytes: int
    page_count: int | None
    chunk_count: int
    status: ProcessingStatus  # pending | processing | indexed | failed
    error_message: str | None
    created_at: datetime
    updated_at: datetime
```

---

## BC-9: File Storage Service

```python
def save_upload(file: UploadFile, document_id: str) -> Path
def delete_file(file_path: Path) -> None
def get_path(document_id: str) -> Path
```

---

## BC-10: Chat API Router

```python
POST /api/chat/message -> ChatResponse
# Request:  { session_id: str, message: str }
# Response: { answer: str, citations: list[Citation], session_id: str }
```

---

## BC-11: RAG Orchestrator

```python
def process_query(session_id: str, query: str) -> ChatResponse:
    """
    Pipeline:
        1. Guardrails (input)
        2. Retriever.search
        3. Guardrails (retrieval scores)
        4. ContextBuilder.build
        5. PromptTemplateEngine.build_messages
        6. TokenCounter.trim
        7. LLMClient.generate
        8. SessionMemoryStore.append
    """
```

---

## BC-12: Retriever

```python
def retrieve(query: str, top_k: int = 5) -> list[ScoredChunk]:
    """Embed query, search Pinecone, return ranked chunks."""
```

---

## BC-13: Context Builder

```python
def build_context(chunks: list[ScoredChunk], history: list[Message]) -> str:
    """Format retrieved chunks and recent history into LLM context block."""
```

---

## BC-14: Prompt Template Engine

```python
def build_messages(context: str, query: str, history: list[Message]) -> list[LLMMessage]:
    """System prompt enforces source-grounding. User prompt includes context + question."""
```

---

## BC-15: Guardrails Service

```python
def validate_input(query: str) -> GuardrailResult:
    """Reject empty, over-length, injection patterns."""

def validate_retrieval(scored_chunks: list[ScoredChunk]) -> GuardrailResult:
    """Return fail if all scores below threshold -> triggers 'I don't know' response."""
```

---

## BC-16: Token Counter

```python
def count_tokens(messages: list[LLMMessage]) -> int

def trim_to_budget(messages: list[LLMMessage], max_tokens: int) -> list[LLMMessage]:
    """Trim oldest history turns first."""
```

---

## BC-17: LLM Client

```python
def generate(messages: list[LLMMessage]) -> str:
    """Call Gemini Free Tier API. Raise on API errors."""
```

---

## BC-18: Session Memory Store

```python
def get_history(session_id: str) -> list[Message]
def append_turn(session_id: str, user_msg: str, assistant_msg: str) -> None
def clear_session(session_id: str) -> None
# In-memory dict; no SQLite persistence. Sessions expire after TTL or server restart.
```

---

## Response DTOs

```python
@dataclass
class Citation:
    document_id: str
    document_name: str
    chunk_index: int
    page_number: int | None
    section_title: str | None
    excerpt: str
    similarity_score: float  # 0.0 - 1.0, human-readable in UI

@dataclass
class ChatResponse:
    answer: str
    citations: list[Citation]
    session_id: str
```

```typescript
interface DocumentResponse {
  id: string;
  filename: string;
  mimeType: string;
  fileSizeBytes: number;
  pageCount: number | null;
  chunkCount: number;
  status: 'pending' | 'processing' | 'indexed' | 'failed';
  errorMessage: string | null;
  createdAt: string;
  updatedAt: string;
}
```

---

## BC-19: Configuration Manager

```python
class Settings:
    gemini_api_key: str
    pinecone_api_key: str
    pinecone_index_name: str
    pinecone_environment: str
    upload_dir: Path
    sqlite_db_path: Path
    max_file_size_mb: int = 10
    max_pdf_pages: int = 50
    chunk_size_tokens: int = 512
    chunk_overlap_tokens: int = 50
    retrieval_top_k: int = 5
    retrieval_score_threshold: float = 0.5
    max_query_length: int = 2000
    max_context_tokens: int = 8000
    session_ttl_seconds: int = 3600
```
