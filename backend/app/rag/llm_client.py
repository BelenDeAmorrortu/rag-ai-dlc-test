import logging
import time

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

from app.config.settings import Settings
from app.rag.prompts import LLM_RATE_LIMIT_MESSAGE, LLM_UNAVAILABLE_MESSAGE
from app.rag.prompts_builder import LLMMessage, LLMRole

logger = logging.getLogger(__name__)


class LLMServiceError(Exception):
    def __init__(self, message: str, *, status_code: int = 502) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


def _map_gemini_error(exc: Exception) -> LLMServiceError:
    if isinstance(exc, genai_errors.ClientError) and exc.code == 429:
        return LLMServiceError(LLM_RATE_LIMIT_MESSAGE, status_code=429)
    if isinstance(exc, (genai_errors.ClientError, genai_errors.ServerError)):
        logger.error("Gemini API error %s: %s", getattr(exc, "code", "?"), getattr(exc, "status", ""))
        return LLMServiceError(LLM_UNAVAILABLE_MESSAGE)
    logger.error("Gemini API error: %s", type(exc).__name__)
    return LLMServiceError(LLM_UNAVAILABLE_MESSAGE)


class GeminiLLMClient:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = genai.Client(
            api_key=settings.gemini_api_key,
            http_options=types.HttpOptions(
                timeout=settings.gemini_timeout_seconds * 1000,
                retry_options=types.HttpRetryOptions(
                    attempts=settings.gemini_retry_attempts,
                    initial_delay=settings.gemini_retry_initial_delay,
                    max_delay=settings.gemini_retry_max_delay,
                    http_status_codes=[408, 429, 500, 502, 503, 504],
                ),
            ),
        )

    def generate(self, messages: list[LLMMessage]) -> str:
        system_instruction = None
        contents: list[types.Content] = []

        for message in messages:
            if message.role == LLMRole.SYSTEM:
                system_instruction = message.content
                continue

            role = "user" if message.role == LLMRole.USER else "model"
            contents.append(
                types.Content(role=role, parts=[types.Part(text=message.content)])
            )

        last_error: Exception | None = None
        for attempt in range(2):
            try:
                response = self._client.models.generate_content(
                    model=self._settings.gemini_model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                    ),
                )
                text = response.text
                if not text:
                    raise LLMServiceError("Empty LLM response")
                return text.strip()
            except LLMServiceError:
                raise
            except (genai_errors.ClientError, genai_errors.ServerError, Exception) as exc:
                last_error = exc
                if isinstance(exc, genai_errors.ClientError) and exc.code == 429 and attempt == 0:
                    wait_seconds = self._settings.gemini_retry_initial_delay
                    logger.warning(
                        "Gemini rate limit (429), retrying in %.1fs",
                        wait_seconds,
                    )
                    time.sleep(wait_seconds)
                    continue
                raise _map_gemini_error(exc) from exc

        raise _map_gemini_error(last_error or LLMServiceError(LLM_UNAVAILABLE_MESSAGE))
