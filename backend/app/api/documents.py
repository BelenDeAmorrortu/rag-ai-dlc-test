from fastapi import APIRouter, Depends, HTTPException, UploadFile

from app.dependencies import get_document_service
from app.ingestion.service import DocumentService
from app.ingestion.validator import UploadValidationError
from app.models.document import DocumentListResponse, DocumentResponse
from app.storage.vector_store import VectorStoreError

router = APIRouter(prefix="/api/documents", tags=["documents"])


@router.post("/upload", response_model=DocumentResponse)
def upload_document(
    file: UploadFile,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    try:
        return service.upload(file)
    except UploadValidationError as exc:
        raise HTTPException(status_code=400, detail=exc.message) from exc


@router.get("", response_model=DocumentListResponse)
def list_documents(service: DocumentService = Depends(get_document_service)) -> DocumentListResponse:
    return service.list_documents()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    document = service.get_document(document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.delete("/{document_id}", status_code=204)
def delete_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
) -> None:
    try:
        deleted = service.delete(document_id)
    except VectorStoreError as exc:
        raise HTTPException(status_code=500, detail="Failed to delete vectors") from exc
    if not deleted:
        raise HTTPException(status_code=404, detail="Document not found")


@router.post("/{document_id}/reindex", response_model=DocumentResponse)
def reindex_document(
    document_id: str,
    service: DocumentService = Depends(get_document_service),
) -> DocumentResponse:
    try:
        document = service.reindex(document_id)
    except ValueError as exc:
        if "processing" in str(exc).lower():
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document
