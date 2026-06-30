import math
import re
from dataclasses import dataclass, field

from app.config.settings import Settings
from app.ingestion.validator import estimate_tokens
from app.models.chunk import Chunk


@dataclass
class PipelineTimer:
    phases: dict[str, float] = field(default_factory=dict)

    def record(self, phase: str, duration_ms: float) -> None:
        self.phases[phase] = duration_ms


class ChunkingEngine:
    MIN_CHUNK_CHARS = 20

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def chunk_document(self, text: str, mime_type: str, document_id: str) -> list[Chunk]:
        if mime_type == "application/pdf":
            raw_chunks = self._chunk_fixed(text)
        elif mime_type == "text/markdown":
            raw_chunks = self._chunk_markdown(text)
        else:
            raw_chunks = self._chunk_paragraphs(text)

        chunks: list[Chunk] = []
        for index, chunk_text in enumerate(raw_chunks):
            stripped = chunk_text.strip()
            if len(stripped) < self.MIN_CHUNK_CHARS:
                continue
            chunks.append(
                Chunk(
                    id=f"{document_id}_{index}",
                    document_id=document_id,
                    text=stripped,
                    chunk_index=index,
                    section_title=self._extract_section_title(chunk_text, mime_type),
                    token_count=estimate_tokens(stripped),
                    mime_type=mime_type,
                )
            )
        return self._reindex_chunks(chunks)

    def _reindex_chunks(self, chunks: list[Chunk]) -> list[Chunk]:
        for index, chunk in enumerate(chunks):
            chunk.chunk_index = index
            chunk.id = f"{chunk.document_id}_{index}"
        return chunks

    def _extract_section_title(self, text: str, mime_type: str) -> str | None:
        if mime_type != "text/markdown":
            return None
        for line in text.splitlines():
            match = re.match(r"^#{1,3}\s+(.+)$", line.strip())
            if match:
                return match.group(1).strip()
        return None

    def _chunk_fixed(self, text: str) -> list[str]:
        words = text.split()
        if not words:
            return []
        chunk_size = self._settings.chunk_size_tokens
        overlap = self._settings.chunk_overlap_tokens
        word_chunk_size = max(1, math.floor(chunk_size / 1.3))
        word_overlap = max(0, math.floor(overlap / 1.3))
        step = max(1, word_chunk_size - word_overlap)
        chunks: list[str] = []
        for start in range(0, len(words), step):
            segment = words[start : start + word_chunk_size]
            if not segment:
                break
            chunks.append(" ".join(segment))
            if start + word_chunk_size >= len(words):
                break
        return chunks

    def _chunk_markdown(self, text: str) -> list[str]:
        sections = re.split(r"(?=^#{1,3}\s+)", text, flags=re.MULTILINE)
        sections = [section.strip() for section in sections if section.strip()]
        chunks: list[str] = []
        for section in sections:
            if estimate_tokens(section) > self._settings.chunk_size_tokens:
                chunks.extend(self._chunk_fixed(section))
            else:
                chunks.append(section)
        return chunks

    def _chunk_paragraphs(self, text: str) -> list[str]:
        paragraphs = [part.strip() for part in re.split(r"\n\s*\n+", text) if part.strip()]
        merged: list[str] = []
        buffer = ""
        for paragraph in paragraphs:
            if len(paragraph) < self.MIN_CHUNK_CHARS and buffer:
                buffer = f"{buffer}\n\n{paragraph}"
                continue
            if buffer:
                merged.append(buffer)
            buffer = paragraph
        if buffer:
            merged.append(buffer)

        chunks: list[str] = []
        for paragraph in merged:
            if estimate_tokens(paragraph) > self._settings.chunk_size_tokens:
                chunks.extend(self._chunk_fixed(paragraph))
            else:
                chunks.append(paragraph)
        return chunks
