from app.models.chat import Citation
from app.models.chunk import ScoredChunk


class CitationBuilder:
    def from_chunks(self, chunks: list[ScoredChunk]) -> list[Citation]:
        citations: list[Citation] = []
        for chunk in sorted(chunks, key=lambda c: c.score, reverse=True):
            meta = chunk.metadata
            citations.append(
                Citation(
                    document_id=str(meta.get("document_id", "")),
                    document_name=str(meta.get("document_name", "unknown")),
                    chunk_index=int(meta.get("chunk_index", 0)),
                    page_number=meta.get("page_number"),
                    section_title=meta.get("section_title"),
                    excerpt=chunk.text or str(meta.get("text_preview", "")),
                    similarity_score=round(chunk.score, 2),
                )
            )
        return citations
