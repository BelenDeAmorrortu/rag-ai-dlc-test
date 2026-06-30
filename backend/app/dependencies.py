from functools import lru_cache

from app.config.settings import Settings, get_settings
from app.ingestion.orchestrator import IngestionOrchestrator
from app.ingestion.service import DocumentService
from app.ingestion.validator import UploadValidator
from app.rag.citations import CitationBuilder
from app.rag.context_builder import ContextBuilder
from app.rag.guardrails import GuardrailsService
from app.rag.llm_client import GeminiLLMClient
from app.rag.orchestrator import RAGOrchestrator
from app.rag.prompts_builder import PromptBuilder
from app.rag.retriever import Retriever
from app.rag.service import RAGService
from app.rag.session import SessionMemoryStore
from app.rag.token_counter import TokenCounter
from app.storage.database import DocumentRepository, FileStorageManager
from app.storage.embeddings import EmbeddingService
from app.storage.vector_store import PineconeVectorStore


@lru_cache
def get_repository() -> DocumentRepository:
    return DocumentRepository(get_settings())


@lru_cache
def get_file_storage() -> FileStorageManager:
    return FileStorageManager(get_settings())


@lru_cache
def get_vector_store() -> PineconeVectorStore:
    return PineconeVectorStore(get_settings())


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService.get_instance(get_settings())


@lru_cache
def get_orchestrator() -> IngestionOrchestrator:
    settings = get_settings()
    return IngestionOrchestrator(
        settings=settings,
        repository=get_repository(),
        vector_store=get_vector_store(),
        embedding_service=get_embedding_service(),
    )


@lru_cache
def get_upload_validator() -> UploadValidator:
    return UploadValidator(get_settings())


def get_document_service() -> DocumentService:
    return DocumentService(
        repository=get_repository(),
        file_storage=get_file_storage(),
        orchestrator=get_orchestrator(),
        validator=get_upload_validator(),
        vector_store=get_vector_store(),
    )


@lru_cache
def get_session_store() -> SessionMemoryStore:
    settings = get_settings()
    return SessionMemoryStore(
        ttl_seconds=settings.session_ttl_seconds,
        max_turns=settings.max_session_turns,
    )


@lru_cache
def get_rag_orchestrator() -> RAGOrchestrator:
    settings = get_settings()
    return RAGOrchestrator(
        settings=settings,
        guardrails=GuardrailsService(settings),
        session_store=get_session_store(),
        retriever=Retriever(settings, get_embedding_service(), get_vector_store()),
        context_builder=ContextBuilder(),
        prompt_builder=PromptBuilder(),
        token_counter=TokenCounter(),
        llm_client=GeminiLLMClient(settings),
        citation_builder=CitationBuilder(),
        repository=get_repository(),
    )


def get_rag_service() -> RAGService:
    return RAGService(orchestrator=get_rag_orchestrator())
