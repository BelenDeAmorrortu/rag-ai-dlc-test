from google.genai import errors as genai_errors

from app.rag.llm_client import LLMServiceError, _map_gemini_error


def test_map_rate_limit_error() -> None:
    exc = genai_errors.ClientError(429, {"error": {"message": "quota"}})
    mapped = _map_gemini_error(exc)
    assert mapped.status_code == 429
    assert "rate limit" in mapped.message.lower()


def test_map_other_client_error() -> None:
    exc = genai_errors.ClientError(400, {"error": {"message": "bad request"}})
    mapped = _map_gemini_error(exc)
    assert mapped.status_code == 502
