import logging

from app.config.settings import Settings
from app.models.chunk import ScoredChunk
from app.storage.embeddings import EmbeddingService
from app.storage.vector_store import PineconeVectorStore

logger = logging.getLogger(__name__)


class Retriever:
    def __init__(
        self,
        settings: Settings,
        embedding_service: EmbeddingService,
        vector_store: PineconeVectorStore,
    ) -> None:
        self._settings = settings
        self._embedding_service = embedding_service
        self._vector_store = vector_store

    def retrieve(self, query: str) -> list[ScoredChunk]:
        vector = self._embedding_service.encode_query(query)
        top_k = self._settings.retrieval_top_k
        logger.info("Retrieving top %d chunks for query", top_k)
        return self._vector_store.search(vector, top_k)
