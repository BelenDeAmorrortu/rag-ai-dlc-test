from pathlib import Path

import pytest

from app.config.settings import Settings
from app.ingestion.validator import UploadValidationError, UploadValidator


@pytest.fixture
def settings() -> Settings:
    return Settings(
        PINECONE_API_KEY="test-key",
        GEMINI_API_KEY="test-key",
        PINECONE_INDEX_NAME="test-index",
        SQLITE_DB_PATH=Path("./data/test.db"),
        UPLOAD_DIR=Path("./uploads-test"),
    )


@pytest.fixture
def validator(settings: Settings) -> UploadValidator:
    return UploadValidator(settings)


def test_rejects_oversized_file(validator: UploadValidator, settings: Settings) -> None:
    with pytest.raises(UploadValidationError, match="10 MB"):
        validator.validate_size(settings.max_file_size_bytes + 1)


def test_rejects_empty_file(validator: UploadValidator) -> None:
    with pytest.raises(UploadValidationError, match="empty"):
        validator.validate_size(0)


def test_rejects_unsupported_extension(validator: UploadValidator) -> None:
    with pytest.raises(UploadValidationError, match="Unsupported"):
        validator.validate_mime_type("malware.exe")


def test_accepts_pdf_extension(validator: UploadValidator) -> None:
    assert validator.validate_mime_type("report.pdf") == "application/pdf"


def test_sanitize_filename(validator: UploadValidator) -> None:
    assert validator.sanitize_filename("../../etc/passwd") == "passwd"
