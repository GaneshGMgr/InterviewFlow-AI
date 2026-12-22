# scripts/test_chunking.py

import asyncio

from app.rag.document_processor import DocumentProcessor
from app.rag.chunking import DocumentChunker


def main() -> None:
    # Step 1: Extract actual document text.
    processor = DocumentProcessor()

    text = processor.extract_text(
        "data/uploads/interview_guide.txt"
    )

    # Step 2: Create chunker.
    chunker = DocumentChunker(
        chunk_size=150,
        chunk_overlap=30,
    )

    # Step 3: Apply both strategies.
    fixed_chunks = chunker.fixed_size_chunking(text)
    recursive_chunks = chunker.recursive_chunking(text)

    # Step 4: Display results.
    print("\n========== FIXED-SIZE CHUNKS ==========")

    for index, chunk in enumerate(fixed_chunks, start=1):
        print(f"\nChunk {index}:")
        print(chunk)

    print("\n========== RECURSIVE CHUNKS ==========")

    for index, chunk in enumerate(recursive_chunks, start=1):
        print(f"\nChunk {index}:")
        print(chunk)


if __name__ == "__main__":
    main()
