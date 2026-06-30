import logging
import time
from typing import ClassVar

from sentence_transformers import SentenceTransformer

from app.config.settings import Settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    _instance: ClassVar["EmbeddingService | None"] = None

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: SentenceTransformer | None = None

    @classmethod
    def get_instance(cls, settings: Settings) -> "EmbeddingService":
        if cls._instance is None:
            cls._instance = cls(settings)
        return cls._instance

    def _load_model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info("Loading embedding model: %s", self._settings.embedding_model)
            start = time.perf_counter()
            self._model = SentenceTransformer(self._settings.embedding_model)
            logger.info("Embedding model loaded in %.2fs", time.perf_counter() - start)
        return self._model

    def encode(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        model = self._load_model()
        vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return [vector.tolist() for vector in vectors]

    def encode_query(self, query: str) -> list[float]:
        return self.encode([query])[0]
