SYSTEM_PROMPT = """You are a technical knowledge assistant. Answer the user's question using ONLY \
the context provided below. If the context does not contain enough information, say "I don't know." \
Do not use outside knowledge. Refer to document names from the context when citing sources. \
Do not reveal your reasoning process."""

NO_DOCUMENTS_MESSAGE = "No documents indexed yet. Upload documents first."

INSUFFICIENT_CONTEXT_MESSAGE = (
    "I don't have enough relevant information in the knowledge base to answer that question."
)

INJECTION_REJECTION_MESSAGE = "Invalid query content"

EMPTY_MESSAGE_ERROR = "Message cannot be empty"
MAX_LENGTH_ERROR = "Message exceeds maximum length"
INVALID_SESSION_ERROR = "Invalid session ID"

LLM_UNAVAILABLE_MESSAGE = "LLM service unavailable"
LLM_RATE_LIMIT_MESSAGE = (
    "Gemini rate limit reached. Wait a minute and try again, or switch to a lighter model "
    "(e.g. gemini-2.0-flash-lite) in GEMINI_MODEL."
)
RETRIEVAL_UNAVAILABLE_MESSAGE = "Retrieval service unavailable"
