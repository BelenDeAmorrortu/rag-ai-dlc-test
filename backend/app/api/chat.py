from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import get_rag_service
from app.models.chat import ChatRequest, ChatResponse
from app.rag.guardrails import GuardrailValidationError
from app.rag.llm_client import LLMServiceError
from app.rag.prompts import RETRIEVAL_UNAVAILABLE_MESSAGE
from app.rag.service import RAGService
from app.storage.vector_store import VectorStoreError

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/message", response_model=ChatResponse)
def send_message(
    request: ChatRequest,
    service: RAGService = Depends(get_rag_service),
) -> ChatResponse:
    try:
        return service.chat(request)
    except GuardrailValidationError as exc:
        raise HTTPException(status_code=400, detail=exc.message) from exc
    except VectorStoreError as exc:
        raise HTTPException(status_code=502, detail=RETRIEVAL_UNAVAILABLE_MESSAGE) from exc
    except LLMServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc
