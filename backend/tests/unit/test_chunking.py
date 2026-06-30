from app.config.settings import Settings
from app.ingestion.chunking import ChunkingEngine


def test_fixed_chunking_produces_multiple_chunks() -> None:
    settings = Settings(
        PINECONE_API_KEY="test",
        GEMINI_API_KEY="test",
        CHUNK_SIZE_TOKENS=10,
        CHUNK_OVERLAP_TOKENS=2,
    )
    engine = ChunkingEngine(settings)
    text = " ".join(["word"] * 100)
    chunks = engine.chunk_document(text, "application/pdf", "doc-1")
    assert len(chunks) > 1
    assert all(chunk.document_id == "doc-1" for chunk in chunks)


def test_markdown_splits_by_heading() -> None:
    settings = Settings(PINECONE_API_KEY="test", GEMINI_API_KEY="test")
    engine = ChunkingEngine(settings)
    text = "# Intro\n\nIntro paragraph with enough characters to pass validation.\n\n## Details\n\nDetail paragraph with enough characters to pass validation."
    chunks = engine.chunk_document(text, "text/markdown", "doc-2")
    assert len(chunks) >= 2
    assert any(chunk.section_title == "Intro" for chunk in chunks)


def test_plain_text_splits_by_paragraph() -> None:
    settings = Settings(PINECONE_API_KEY="test", GEMINI_API_KEY="test")
    engine = ChunkingEngine(settings)
    text = "First paragraph with enough characters to pass validation.\n\nSecond paragraph with enough characters to pass validation."
    chunks = engine.chunk_document(text, "text/plain", "doc-3")
    assert len(chunks) >= 2
