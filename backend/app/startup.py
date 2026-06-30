import logging
import shutil

from app.config.settings import Settings
from app.storage.embeddings import EmbeddingService
from app.storage.vector_store import PineconeVectorStore

logger = logging.getLogger(__name__)


def validate_startup(settings: Settings) -> None:
    if not settings.pinecone_api_key:
        raise RuntimeError("PINECONE_API_KEY is required")
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is required")

    settings.sqlite_db_path.parent.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)

    vector_store = PineconeVectorStore(settings)
    if not vector_store.health_check():
        raise RuntimeError(
            f"Pinecone index '{settings.pinecone_index_name}' is unreachable. "
            "Create a 384-dimension cosine index in the Pinecone console."
        )

    if shutil.which("tesseract") is None:
        logger.warning("Tesseract not found on PATH — OCR for scanned PDFs will fail")

    # Warm settings cache for embedding service singleton registration
    EmbeddingService.get_instance(settings)
    logger.info("Startup validation complete")
