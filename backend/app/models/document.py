from datetime import datetime, timezone
from enum import StrEnum

from pydantic import BaseModel, Field


class ProcessingStatus(StrEnum):
    PENDING = "pending"
    PROCESSING = "processing"
    INDEXED = "indexed"
    FAILED = "failed"


class DocumentResponse(BaseModel):
    id: str
    filename: str
    mime_type: str
    file_size_bytes: int
    page_count: int | None
    chunk_count: int
    status: ProcessingStatus
    error_message: str | None
    created_at: datetime
    updated_at: datetime


class DocumentListResponse(BaseModel):
    documents: list[DocumentResponse]


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
