from dataclasses import dataclass
from enum import StrEnum

from app.rag.prompts import SYSTEM_PROMPT
from app.rag.session import Message, MessageRole


class LLMRole(StrEnum):
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class LLMMessage:
    role: LLMRole
    content: str


class PromptBuilder:
    def build_messages(
        self,
        history: list[Message],
        context: str,
        current_message: str,
    ) -> list[LLMMessage]:
        messages: list[LLMMessage] = [LLMMessage(role=LLMRole.SYSTEM, content=SYSTEM_PROMPT)]

        for turn in history:
            role = LLMRole.USER if turn.role == MessageRole.USER else LLMRole.ASSISTANT
            messages.append(LLMMessage(role=role, content=turn.content))

        user_content = f"Context:\n{context}\n\nQuestion: {current_message}"
        messages.append(LLMMessage(role=LLMRole.USER, content=user_content))
        return messages
