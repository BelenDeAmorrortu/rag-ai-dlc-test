from app.storage.vector_store import _sanitize_metadata


def test_sanitize_metadata_omits_none_values() -> None:
    metadata = {
        "document_id": "doc-1",
        "page_number": None,
        "section_title": None,
        "chunk_index": 0,
        "text_preview": "hello",
    }
    sanitized = _sanitize_metadata(metadata)
    assert sanitized == {
        "document_id": "doc-1",
        "chunk_index": 0,
        "text_preview": "hello",
    }
    assert "page_number" not in sanitized
    assert "section_title" not in sanitized


def test_sanitize_metadata_keeps_zero_and_empty_string() -> None:
    metadata = {"page_number": 0, "section_title": ""}
    sanitized = _sanitize_metadata(metadata)
    assert sanitized == {"page_number": 0, "section_title": ""}
