import logging
import time

from pinecone import Pinecone

from app.config.settings import Settings
from app.models.chunk import Chunk, ScoredChunk, VectorRecord

logger = logging.getLogger(__name__)


def _sanitize_metadata(metadata: dict) -> dict:
    """Pinecone rejects null metadata values — omit optional fields when unset."""
    return {key: value for key, value in metadata.items() if value is not None}


class VectorStoreError(Exception):
    pass


class PineconeVectorStore:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = Pinecone(api_key=settings.pinecone_api_key)
        self._index = self._client.Index(settings.pinecone_index_name)

    def health_check(self) -> bool:
        try:
            stats = self._index.describe_index_stats()
            return stats is not None
        except Exception as exc:
            logger.error("Pinecone health check failed: %s", exc)
            return False

    def upsert(self, document_name: str, chunks: list[Chunk], vectors: list[list[float]]) -> int:
        if len(chunks) != len(vectors):
            raise VectorStoreError("Chunk and vector count mismatch")

        records: list[VectorRecord] = []
        for chunk, vector in zip(chunks, vectors, strict=True):
            preview = chunk.text[:200]
            if len(chunk.text) > 200:
                preview += "..."
            records.append(
                VectorRecord(
                    id=chunk.id,
                    values=vector,
                    metadata={
                        "document_id": chunk.document_id,
                        "document_name": document_name,
                        "chunk_index": chunk.chunk_index,
                        "page_number": chunk.page_number,
                        "section_title": chunk.section_title,
                        "text_preview": preview,
                        "mime_type": chunk.mime_type,
                    },
                )
            )

        batch_size = self._settings.pinecone_upsert_batch_size
        upserted = 0
        for start in range(0, len(records), batch_size):
            batch = records[start : start + batch_size]
            payload = [
                {"id": r.id, "values": r.values, "metadata": _sanitize_metadata(r.metadata)}
                for r in batch
            ]
            self._upsert_with_retry(payload)
            upserted += len(batch)
        return upserted

    def _upsert_with_retry(self, payload: list[dict]) -> None:
        for attempt in range(2):
            try:
                self._index.upsert(vectors=payload)
                return
            except Exception as exc:
                if attempt == 0:
                    logger.warning("Pinecone upsert retry after error: %s", exc)
                    time.sleep(0.5)
                    continue
                raise VectorStoreError("vector store error") from exc

    def search(self, query_vector: list[float], top_k: int) -> list[ScoredChunk]:
        for attempt in range(2):
            try:
                response = self._index.query(
                    vector=query_vector,
                    top_k=top_k,
                    include_metadata=True,
                )
                matches = response.get("matches", []) if isinstance(response, dict) else response.matches
                results: list[ScoredChunk] = []
                for match in matches:
                    match_id = match["id"] if isinstance(match, dict) else match.id
                    score = match["score"] if isinstance(match, dict) else match.score
                    metadata = match.get("metadata", {}) if isinstance(match, dict) else (match.metadata or {})
                    results.append(
                        ScoredChunk(
                            id=match_id,
                            score=float(score),
                            metadata=dict(metadata),
                            text=str(metadata.get("text_preview", "")),
                        )
                    )
                return sorted(results, key=lambda chunk: chunk.score, reverse=True)
            except Exception as exc:
                if attempt == 0:
                    logger.warning("Pinecone search retry after error: %s", exc)
                    time.sleep(0.5)
                    continue
                raise VectorStoreError("vector store error") from exc
        return []

    def delete_by_document(self, document_id: str) -> None:
        for attempt in range(2):
            try:
                self._index.delete(filter={"document_id": {"$eq": document_id}})
                return
            except Exception as exc:
                if attempt == 0:
                    logger.warning("Pinecone delete retry after error: %s", exc)
                    time.sleep(0.5)
                    continue
                raise VectorStoreError("vector store error") from exc
