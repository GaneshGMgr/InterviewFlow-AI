
import pytest

from app.rag.chunking import DocumentChunker


def test_fixed_size_chunking():
    chunker = DocumentChunker(
        chunk_size=10,
        chunk_overlap=2,
    )

    chunks = chunker.fixed_size_chunking(
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    )

    assert chunks == [
        "ABCDEFGHIJ",
        "IJKLMNOPQR",
        "QRSTUVWXYZ",
    ]


def test_recursive_chunking():
    chunker = DocumentChunker(
        chunk_size=50,
        chunk_overlap=5,
    )

    text = (
        "First paragraph contains useful information.\n\n"
        "Second paragraph contains more information."
    )

    chunks = chunker.recursive_chunking(text)

    assert len(chunks) >= 2
    assert all(len(chunk) <= 50 for chunk in chunks)


def test_empty_text():
    chunker = DocumentChunker()

    assert chunker.fixed_size_chunking("") == []
    assert chunker.recursive_chunking("") == []


def test_invalid_chunk_size():
    with pytest.raises(ValueError):
        DocumentChunker(chunk_size=0)


def test_invalid_overlap():
    with pytest.raises(ValueError):
        DocumentChunker(
            chunk_size=100,
            chunk_overlap=100,
        )
