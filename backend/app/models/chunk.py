from dataclasses import dataclass, field
from enum import StrEnum


class ExtractionMethod(StrEnum):
    NATIVE = "native"
    OCR = "ocr"


@dataclass
class PageText:
    page_number: int
    text: str


@dataclass
class ExtractionResult:
    text: str
    pages: list[PageText] = field(default_factory=list)
    page_count: int | None = None
    needs_ocr: bool = False
    extraction_method: ExtractionMethod = ExtractionMethod.NATIVE


@dataclass
class Chunk:
    id: str
    document_id: str
    text: str
    chunk_index: int
    page_number: int | None = None
    section_title: str | None = None
    token_count: int = 0
    mime_type: str = ""


@dataclass
class VectorRecord:
    id: str
    values: list[float]
    metadata: dict


@dataclass
class ScoredChunk:
    id: str
    score: float
    metadata: dict
    text: str = ""
