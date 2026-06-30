import logging

from app.config.settings import Settings
from app.models.chat import ChatResponse
from app.rag.citations import CitationBuilder
from app.rag.context_builder import ContextBuilder
from app.rag.guardrails import GuardrailAction, GuardrailsService
from app.rag.llm_client import GeminiLLMClient, LLMServiceError
from app.rag.prompts import INSUFFICIENT_CONTEXT_MESSAGE, NO_DOCUMENTS_MESSAGE
from app.rag.prompts_builder import PromptBuilder
from app.rag.retriever import Retriever
from app.rag.session import SessionMemoryStore
from app.rag.token_counter import TokenCounter
from app.storage.database import DocumentRepository
from app.storage.vector_store import VectorStoreError

logger = logging.getLogger(__name__)


class RAGOrchestrator:
    def __init__(
        self,
        settings: Settings,
        guardrails: GuardrailsService,
        session_store: SessionMemoryStore,
        retriever: Retriever,
        context_builder: ContextBuilder,
        prompt_builder: PromptBuilder,
        token_counter: TokenCounter,
        llm_client: GeminiLLMClient,
        citation_builder: CitationBuilder,
        repository: DocumentRepository,
    ) -> None:
        self._settings = settings
        self._guardrails = guardrails
        self._session_store = session_store
        self._retriever = retriever
        self._context_builder = context_builder
        self._prompt_builder = prompt_builder
        self._token_counter = token_counter
        self._llm_client = llm_client
        self._citation_builder = citation_builder
        self._repository = repository

    def process_query(self, session_id: str, message: str) -> ChatResponse:
        self._session_store.evict_expired()
        self._guardrails.validate_input(message, session_id)

        if not self._repository.has_indexed_documents():
            return ChatResponse(
                session_id=session_id,
                answer=NO_DOCUMENTS_MESSAGE,
                citations=[],
                retrieval_performed=False,
            )

        history = self._session_store.get_history(session_id)

        try:
            chunks = self._retriever.retrieve(message)
        except VectorStoreError as exc:
            logger.error("Retrieval failed: %s", exc)
            raise

        retrieval_result = self._guardrails.validate_retrieval(chunks)
        if retrieval_result.action == GuardrailAction.INSUFFICIENT_CONTEXT:
            return ChatResponse(
                session_id=session_id,
                answer=INSUFFICIENT_CONTEXT_MESSAGE,
                citations=[],
                retrieval_performed=True,
            )

        threshold = self._settings.retrieval_score_threshold
        filtered = [chunk for chunk in chunks if chunk.score >= threshold]
        context = self._context_builder.build(filtered)
        messages = self._prompt_builder.build_messages(history, context, message)
        trimmed = self._token_counter.trim_to_budget(messages, self._settings.max_context_tokens)

        answer = self._llm_client.generate(trimmed)
        citations = self._citation_builder.from_chunks(filtered)
        self._session_store.append_turn(session_id, message, answer)

        return ChatResponse(
            session_id=session_id,
            answer=answer,
            citations=citations,
            retrieval_performed=True,
        )
