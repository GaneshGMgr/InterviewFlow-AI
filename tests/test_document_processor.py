# tests\test_document_processor.py
import pytest

from pypdf import PdfWriter

from app.rag.document_processor import DocumentProcessor


def test_extract_txt(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text(
        "InterviewFlow AI document processing test.",
        encoding="utf-8",
    )

    processor = DocumentProcessor()

    result = processor.extract_text(file_path)

    assert result == "InterviewFlow AI document processing test."


def test_extract_pdf(tmp_path):
    file_path = tmp_path / "sample.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)

    with file_path.open("wb") as file:
        writer.write(file)

    processor = DocumentProcessor()

    # A blank PDF has no extractable text.
    with pytest.raises(ValueError, match="no extractable text"):
        processor.extract_text(file_path)


def test_unsupported_file(tmp_path):
    file_path = tmp_path / "sample.docx"
    file_path.write_text("Unsupported format")

    processor = DocumentProcessor()

    with pytest.raises(ValueError, match="Unsupported file format"):
        processor.extract_text(file_path)


def test_missing_file():
    processor = DocumentProcessor()

    with pytest.raises(FileNotFoundError):
        processor.extract_text("missing.txt")
