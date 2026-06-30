import logging
import shutil
from pathlib import Path

import pytesseract
from pdf2image import convert_from_path

from app.config.settings import Settings
from app.models.chunk import ExtractionMethod, ExtractionResult, PageText

logger = logging.getLogger(__name__)


class OCRUnavailableError(Exception):
    pass


class TesseractOCRAdapter:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

    def is_available(self) -> bool:
        return shutil.which("tesseract") is not None

    def ocr_pdf(self, file_path: Path) -> ExtractionResult:
        if not self.is_available():
            raise OCRUnavailableError(
                "OCR unavailable. Install Tesseract: brew install tesseract"
            )
        pages: list[PageText] = []
        images = convert_from_path(str(file_path))
        for index, image in enumerate(images, start=1):
            text = pytesseract.image_to_string(image, lang="eng")
            pages.append(PageText(page_number=index, text=text))
        combined = "\n\n".join(page.text for page in pages)
        return ExtractionResult(
            text=combined,
            pages=pages,
            page_count=len(pages),
            needs_ocr=False,
            extraction_method=ExtractionMethod.OCR,
        )
