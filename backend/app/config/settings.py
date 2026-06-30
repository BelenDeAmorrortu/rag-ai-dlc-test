from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    pinecone_api_key: str = Field(..., alias="PINECONE_API_KEY")
    pinecone_index_name: str = Field("rag-learning-index", alias="PINECONE_INDEX_NAME")

    sqlite_db_path: Path = Field(Path("./data/rag.db"), alias="SQLITE_DB_PATH")
    upload_dir: Path = Field(Path("./uploads"), alias="UPLOAD_DIR")

    max_file_size_mb: int = Field(10, alias="MAX_FILE_SIZE_MB")
    max_pdf_pages: int = Field(50, alias="MAX_PDF_PAGES")
    chunk_size_tokens: int = Field(512, alias="CHUNK_SIZE_TOKENS")
    chunk_overlap_tokens: int = Field(50, alias="CHUNK_OVERLAP_TOKENS")

    embedding_model: str = Field("all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")
    embedding_batch_size: int = Field(32, alias="EMBEDDING_BATCH_SIZE")
    pinecone_upsert_batch_size: int = Field(100, alias="PINECONE_UPSERT_BATCH_SIZE")

    cors_origins: str = Field("http://localhost:5173", alias="CORS_ORIGINS")
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    tesseract_cmd: str | None = Field(None, alias="TESSERACT_CMD")

    gemini_api_key: str = Field(..., alias="GEMINI_API_KEY")
    gemini_model: str = Field("gemini-2.0-flash", alias="GEMINI_MODEL")
    gemini_timeout_seconds: int = Field(60, alias="GEMINI_TIMEOUT_SECONDS")
    gemini_retry_attempts: int = Field(6, alias="GEMINI_RETRY_ATTEMPTS")
    gemini_retry_initial_delay: float = Field(2.0, alias="GEMINI_RETRY_INITIAL_DELAY")
    gemini_retry_max_delay: float = Field(60.0, alias="GEMINI_RETRY_MAX_DELAY")

    retrieval_top_k: int = Field(5, alias="RETRIEVAL_TOP_K")
    retrieval_score_threshold: float = Field(0.5, alias="RETRIEVAL_SCORE_THRESHOLD")
    max_message_length: int = Field(2000, alias="MAX_MESSAGE_LENGTH")
    max_context_tokens: int = Field(8000, alias="MAX_CONTEXT_TOKENS")
    max_session_turns: int = Field(6, alias="MAX_SESSION_TURNS")
    session_ttl_seconds: int = Field(3600, alias="SESSION_TTL_SECONDS")

    ocr_chars_per_page_threshold: int = 50
    min_text_length: int = 50
    vector_dimension: int = 384

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
