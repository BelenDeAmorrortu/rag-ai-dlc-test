import re
from dataclasses import dataclass
from enum import StrEnum

from app.config.settings import Settings
from app.rag.prompts import (
    EMPTY_MESSAGE_ERROR,
    INJECTION_REJECTION_MESSAGE,
    MAX_LENGTH_ERROR,
)


class GuardrailAction(StrEnum):
    PROCEED = "proceed"
    REJECT_INPUT = "reject_input"
    INSUFFICIENT_CONTEXT = "insufficient_context"


@dataclass
class GuardrailResult:
    passed: bool
    action: GuardrailAction
    reason: str | None = None


class GuardrailValidationError(Exception):
    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


_INJECTION_PATTERNS = [
    re.compile(r"ignore\s+previous\s+instructions", re.IGNORECASE),
    re.compile(r"ignore\s+all\s+prior", re.IGNORECASE),
    re.compile(r"you\s+are\s+now", re.IGNORECASE),
    re.compile(r"(?:^|\s)system\s*:", re.IGNORECASE),
]


class GuardrailsService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def validate_input(self, message: str, session_id: str) -> GuardrailResult:
        if not session_id or not session_id.strip():
            raise GuardrailValidationError("Invalid session ID")

        stripped = message.strip()
        if not stripped:
            raise GuardrailValidationError(EMPTY_MESSAGE_ERROR)

        if len(message) > self._settings.max_message_length:
            raise GuardrailValidationError(MAX_LENGTH_ERROR)

        for pattern in _INJECTION_PATTERNS:
            if pattern.search(message):
                raise GuardrailValidationError(INJECTION_REJECTION_MESSAGE)

        return GuardrailResult(passed=True, action=GuardrailAction.PROCEED)

    def validate_retrieval(self, chunks: list) -> GuardrailResult:
        if not chunks:
            return GuardrailResult(
                passed=False,
                action=GuardrailAction.INSUFFICIENT_CONTEXT,
                reason="no_matches",
            )

        threshold = self._settings.retrieval_score_threshold
        if not any(chunk.score >= threshold for chunk in chunks):
            return GuardrailResult(
                passed=False,
                action=GuardrailAction.INSUFFICIENT_CONTEXT,
                reason="below_threshold",
            )

        return GuardrailResult(passed=True, action=GuardrailAction.PROCEED)
