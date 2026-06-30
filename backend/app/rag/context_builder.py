from app.models.chunk import ScoredChunk


class ContextBuilder:
    def build(self, chunks: list[ScoredChunk]) -> str:
        blocks: list[str] = []
        for chunk in chunks:
            meta = chunk.metadata
            header = f"[Source: {meta.get('document_name', 'unknown')}, chunk {meta.get('chunk_index', 0)}"
            page_number = meta.get("page_number")
            if page_number is not None:
                header += f", page {page_number}"
            header += "]\n"
            text = chunk.text or meta.get("text_preview", "")
            blocks.append(header + text)
        return "\n---\n".join(blocks)
