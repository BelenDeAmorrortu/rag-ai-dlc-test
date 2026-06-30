import math
import re
from pathlib import Path

import pdfplumber

from app.config.settings import Settings
from app.models.chunk import Chunk, ExtractionMethod, ExtractionResult, PageText


class UploadValidationError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


ALLOWED_EXTENSIONS = {".pdf": "application/pdf", ".md": "text/markdown", ".txt": "text/plain"}


class UploadValidator:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def sanitize_filename(self, name: str) -> str:
        cleaned = Path(name).name.replace("\x00", "").strip()
        cleaned = re.sub(r"[^\w.\- ]", "_", cleaned)
        if not cleaned:
            raise UploadValidationError("Invalid filename")
        return cleaned

    def validate_size(self, size_bytes: int) -> None:
        if size_bytes <= 0:
            raise UploadValidationError("File is empty")
        if size_bytes > self._settings.max_file_size_bytes:
            raise UploadValidationError("File exceeds maximum size of 10 MB")

    def validate_mime_type(self, filename: str) -> str:
        extension = Path(filename).suffix.lower()
        mime_type = ALLOWED_EXTENSIONS.get(extension)
        if not mime_type:
            raise UploadValidationError("Unsupported file type")
        return mime_type

    def validate_pdf_pages(self, file_path: Path) -> int:
        with pdfplumber.open(file_path) as pdf:
            page_count = len(pdf.pages)
        if page_count > self._settings.max_pdf_pages:
            raise UploadValidationError("PDF exceeds maximum of 50 pages")
        return page_count


def estimate_tokens(text: str) -> int:
    word_count = len(text.split())
    return max(1, math.ceil(word_count * 1.3))


class TextExtractor:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def extract(self, file_path: Path, mime_type: str) -> ExtractionResult:
        if mime_type == "application/pdf":
            return self._extract_pdf(file_path)
        text = file_path.read_text(encoding="utf-8")
        return ExtractionResult(text=text, page_count=None, needs_ocr=False)

    def _extract_pdf(self, file_path: Path) -> ExtractionResult:
        pages: list[PageText] = []
        with pdfplumber.open(file_path) as pdf:
            for index, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text() or ""
                pages.append(PageText(page_number=index, text=page_text))
        combined = "\n\n".join(page.text for page in pages)
        page_count = len(pages)
        avg_chars = (len(combined) / page_count) if page_count else 0
        needs_ocr = len(combined.strip()) < self._settings.min_text_length or (
            page_count > 0 and avg_chars < self._settings.ocr_chars_per_page_threshold
        )
        return ExtractionResult(
            text=combined,
            pages=pages,
            page_count=page_count,
            needs_ocr=needs_ocr,
            extraction_method=ExtractionMethod.NATIVE,
        )
