
# app\rag\document_processor.py
from pathlib import Path

from pypdf import PdfReader


class DocumentProcessor:
    """Extract text from supported document formats."""

    SUPPORTED_EXTENSIONS = {".pdf", ".txt"}

    def extract_text(self, file_path: str | Path) -> str:
        """Extract text from a PDF or TXT document."""

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Document not found: {path}"
            )

        if not path.is_file():
            raise ValueError(
                f"Expected a file, received: {path}"
            )

        extension = path.suffix.lower()

        if extension not in self.SUPPORTED_EXTENSIONS:
            raise ValueError(
                f"Unsupported file format: {extension}"
            )

        if extension == ".pdf":
            text = self._extract_pdf(path)
        else:
            text = self._extract_txt(path)

        text = text.strip()

        if not text:
            raise ValueError(
                "The document contains no extractable text."
            )

        return text

    def _extract_pdf(self, path: Path) -> str:
        """Extract text from all pages of a PDF."""

        reader = PdfReader(str(path))

        pages = [
            page.extract_text() or ""
            for page in reader.pages
        ]

        return "\n\n".join(pages)

    def _extract_txt(self, path: Path) -> str:
        """Read text from a TXT file."""

        return path.read_text(encoding="utf-8")
