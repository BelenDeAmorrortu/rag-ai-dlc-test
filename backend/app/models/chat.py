from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    session_id: str = Field(..., min_length=1, max_length=128)
    message: str = Field(..., min_length=1)


class Citation(BaseModel):
    document_id: str
    document_name: str
    chunk_index: int
    page_number: int | None = None
    section_title: str | None = None
    excerpt: str
    similarity_score: float


class ChatResponse(BaseModel):
    session_id: str
    answer: str
    citations: list[Citation]
    retrieval_performed: bool
