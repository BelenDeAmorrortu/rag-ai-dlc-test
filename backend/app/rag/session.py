from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from threading import Lock


class MessageRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    role: MessageRole
    content: str


@dataclass
class SessionState:
    session_id: str
    history: list[Message] = field(default_factory=list)
    last_accessed: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SessionMemoryStore:
    def __init__(self, ttl_seconds: int, max_turns: int) -> None:
        self._sessions: dict[str, SessionState] = {}
        self._ttl_seconds = ttl_seconds
        self._max_turns = max_turns
        self._lock = Lock()

    def evict_expired(self) -> None:
        now = datetime.now(timezone.utc)
        with self._lock:
            expired = [
                session_id
                for session_id, state in self._sessions.items()
                if (now - state.last_accessed).total_seconds() > self._ttl_seconds
            ]
            for session_id in expired:
                del self._sessions[session_id]

    def get_history(self, session_id: str) -> list[Message]:
        with self._lock:
            state = self._sessions.get(session_id)
            if not state:
                return []
            state.last_accessed = datetime.now(timezone.utc)
            return list(state.history)

    def append_turn(self, session_id: str, user_message: str, assistant_message: str) -> None:
        with self._lock:
            state = self._sessions.get(session_id)
            if not state:
                state = SessionState(session_id=session_id)
                self._sessions[session_id] = state

            state.history.append(Message(role=MessageRole.USER, content=user_message))
            state.history.append(Message(role=MessageRole.ASSISTANT, content=assistant_message))

            if len(state.history) > self._max_turns:
                state.history = state.history[-self._max_turns :]

            state.last_accessed = datetime.now(timezone.utc)
