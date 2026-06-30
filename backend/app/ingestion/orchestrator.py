import logging
import time
from dataclasses import dataclass
from pathlib import Path

from app.config.settings import Settings
from app.ingestion.chunking import ChunkingEngine, PipelineTimer
from app.ingestion.ocr import OCRUnavailableError, TesseractOCRAdapter
from app.ingestion.validator import TextExtractor
from app.models.document import ProcessingStatus
from app.storage.database import DocumentRepository
from app.storage.embeddings import EmbeddingService
from app.storage.vector_store import PineconeVectorStore, VectorStoreError

logger = logging.getLogger(__name__)


@dataclass
class IngestionResult:
    document_id: str
    status: ProcessingStatus
    chunk_count: int
    error_message: str | None = None


class IngestionOrchestrator:
    def __init__(
        self,
        settings: Settings,
        repository: DocumentRepository,
        vector_store: PineconeVectorStore,
        embedding_service: EmbeddingService,
    ) -> None:
        self._settings = settings
        self._repository = repository
        self._vector_store = vector_store
        self._embedding_service = embedding_service
        self._extractor = TextExtractor(settings)
        self._ocr = TesseractOCRAdapter(settings)
        self._chunker = ChunkingEngine(settings)

    def ingest(self, document_id: str, file_path: Path, mime_type: str, filename: str) -> IngestionResult:
        timer = PipelineTimer()
        self._repository.update_status(document_id, ProcessingStatus.PROCESSING)
        try:
            start = time.perf_counter()
            extraction = self._extractor.extract(file_path, mime_type)
            timer.record("extract_ms", (time.perf_counter() - start) * 1000)

            if extraction.needs_ocr:
                start = time.perf_counter()
                extraction = self._ocr.ocr_pdf(file_path)
                timer.record("ocr_ms", (time.perf_counter() - start) * 1000)

            if len(extraction.text.strip()) < self._settings.min_text_length:
                raise ValueError("No readable text found in document")

            start = time.perf_counter()
            chunks = self._chunker.chunk_document(extraction.text, mime_type, document_id)
            timer.record("chunk_ms", (time.perf_counter() - start) * 1000)
            if not chunks:
                raise ValueError("No chunks produced")

            start = time.perf_counter()
            vectors: list[list[float]] = []
            batch_size = self._settings.embedding_batch_size
            texts = [chunk.text for chunk in chunks]
            for start_index in range(0, len(texts), batch_size):
                batch = texts[start_index : start_index + batch_size]
                vectors.extend(self._embedding_service.encode(batch))
            timer.record("embed_ms", (time.perf_counter() - start) * 1000)

            start = time.perf_counter()
            upserted = self._vector_store.upsert(filename, chunks, vectors)
            timer.record("index_ms", (time.perf_counter() - start) * 1000)

            self._repository.update_status(
                document_id,
                ProcessingStatus.INDEXED,
                chunk_count=upserted,
                page_count=extraction.page_count,
            )
            logger.info(
                "ingestion_complete document_id=%s chunk_count=%s phases=%s",
                document_id,
                upserted,
                timer.phases,
            )
            return IngestionResult(document_id=document_id, status=ProcessingStatus.INDEXED, chunk_count=upserted)

        except OCRUnavailableError as exc:
            return self._fail(document_id, str(exc))
        except VectorStoreError:
            self._rollback_vectors(document_id)
            return self._fail(document_id, "Indexing failed: vector store error")
        except Exception as exc:
            logger.exception("ingestion_failed document_id=%s", document_id)
            self._rollback_vectors(document_id)
            return self._fail(document_id, str(exc))

    def reindex(self, document_id: str, file_path: Path, mime_type: str, filename: str) -> IngestionResult:
        self._vector_store.delete_by_document(document_id)
        return self.ingest(document_id, file_path, mime_type, filename)

    def _fail(self, document_id: str, message: str) -> IngestionResult:
        self._repository.update_status(
            document_id,
            ProcessingStatus.FAILED,
            error_message=message,
        )
        return IngestionResult(
            document_id=document_id,
            status=ProcessingStatus.FAILED,
            chunk_count=0,
            error_message=message,
        )

    def _rollback_vectors(self, document_id: str) -> None:
        try:
            self._vector_store.delete_by_document(document_id)
        except VectorStoreError:
            logger.warning("vector rollback failed for document_id=%s", document_id)
