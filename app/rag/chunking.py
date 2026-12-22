# app/rag/chunking.py

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)


class DocumentChunker:
    """Split extracted document text into smaller chunks."""

    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")

        if chunk_overlap < 0:
            raise ValueError("chunk_overlap cannot be negative.")

        if chunk_overlap >= chunk_size:
            raise ValueError(
                "chunk_overlap must be smaller than chunk_size."
            )

        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def fixed_size_chunking(self, text: str) -> list[str]:
        """Split text into fixed-size character chunks."""

        text = text.strip()

        if not text:
            return []

        chunks = []

        start = 0

        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]

            chunks.append(chunk)

            if end >= len(text):
                break

            start = end - self.chunk_overlap

        return chunks

    def recursive_chunking(self, text: str) -> list[str]:
        """Split text recursively using natural text boundaries."""

        text = text.strip()

        if not text:
            return []

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", ". ", " ", ""],
            length_function=len,
        )

        return splitter.split_text(text)
