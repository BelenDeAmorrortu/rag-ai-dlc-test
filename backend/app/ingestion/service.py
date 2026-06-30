from pathlib import Path

from fastapi import UploadFile

from app.ingestion.orchestrator import IngestionOrchestrator
from app.ingestion.validator import UploadValidationError, UploadValidator
from app.models.document import DocumentListResponse, DocumentResponse, ProcessingStatus
from app.storage.database import DocumentModel, DocumentRepository, FileStorageManager
from app.storage.vector_store import PineconeVectorStore


def to_document_response(document: DocumentModel) -> DocumentResponse:
    return DocumentResponse(
        id=document.id,
        filename=document.filename,
        mime_type=document.mime_type,
        file_size_bytes=document.file_size_bytes,
        page_count=document.page_count,
        chunk_count=document.chunk_count,
        status=ProcessingStatus(document.status),
        error_message=document.error_message,
        created_at=document.created_at,
        updated_at=document.updated_at,
    )


class DocumentService:
    def __init__(
        self,
        repository: DocumentRepository,
        file_storage: FileStorageManager,
        orchestrator: IngestionOrchestrator,
        validator: UploadValidator,
        vector_store: PineconeVectorStore,
    ) -> None:
        self._repository = repository
        self._file_storage = file_storage
        self._orchestrator = orchestrator
        self._validator = validator
        self._vector_store = vector_store

    def upload(self, upload_file: UploadFile) -> DocumentResponse:
        filename = self._validator.sanitize_filename(upload_file.filename or "upload")
        content = upload_file.file.read()
        self._validator.validate_size(len(content))
        mime_type = self._validator.validate_mime_type(filename)

        document = self._repository.create(
            filename=filename,
            mime_type=mime_type,
            file_path="pending",
            file_size_bytes=len(content),
        )

        file_path = self._file_storage.save(document.id, filename, content)
        self._repository.update_file_path(document.id, str(file_path))

        page_count: int | None = None
        if mime_type == "application/pdf":
            page_count = self._validator.validate_pdf_pages(file_path)
            self._repository.update_status(document.id, ProcessingStatus.PENDING, page_count=page_count)

        self._orchestrator.ingest(document.id, file_path, mime_type, filename)
        final = self._repository.get_by_id(document.id)
        assert final is not None
        return to_document_response(final)

    def list_documents(self) -> DocumentListResponse:
        documents = [to_document_response(doc) for doc in self._repository.list_all()]
        return DocumentListResponse(documents=documents)

    def get_document(self, document_id: str) -> DocumentResponse | None:
        document = self._repository.get_by_id(document_id)
        if not document:
            return None
        return to_document_response(document)

    def delete(self, document_id: str) -> bool:
        document = self._repository.get_by_id(document_id)
        if not document:
            return False
        self._vector_store.delete_by_document(document_id)
        self._file_storage.delete_document_files(document.file_path)
        return self._repository.delete(document_id)

    def reindex(self, document_id: str) -> DocumentResponse | None:
        document = self._repository.get_by_id(document_id)
        if not document:
            return None
        if document.status == ProcessingStatus.PROCESSING.value:
            raise ValueError("Document is currently processing")
        if document.status not in {ProcessingStatus.INDEXED.value, ProcessingStatus.FAILED.value}:
            raise ValueError("Document cannot be re-indexed in current status")

        file_path = Path(document.file_path)
        self._orchestrator.reindex(document_id, file_path, document.mime_type, document.filename)
        updated = self._repository.get_by_id(document_id)
        assert updated is not None
        return to_document_response(updated)
