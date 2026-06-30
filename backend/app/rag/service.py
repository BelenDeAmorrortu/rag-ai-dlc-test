from app.models.chat import ChatRequest, ChatResponse
from app.rag.orchestrator import RAGOrchestrator


class RAGService:
    def __init__(self, orchestrator: RAGOrchestrator) -> None:
        self._orchestrator = orchestrator

    def chat(self, request: ChatRequest) -> ChatResponse:
        return self._orchestrator.process_query(request.session_id, request.message)
