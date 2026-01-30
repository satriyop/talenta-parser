"""PDF reading foundation — page access, text extraction, image conversion."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Self

import fitz  # PyMuPDF
import pdfplumber
from PIL import Image

from talenta_parser.core.exceptions import PDFReadError


class PDFPage:
    """A single page of a PDF document."""

    def __init__(
        self,
        page_number: int,
        fitz_page: fitz.Page,
        plumber_page: pdfplumber.page.Page,
    ) -> None:
        self.page_number = page_number
        self._fitz_page = fitz_page
        self._plumber_page = plumber_page

    @property
    def width(self) -> float:
        return self._fitz_page.rect.width

    @property
    def height(self) -> float:
        return self._fitz_page.rect.height

    def extract_text_pymupdf(self) -> str:
        """Extract text using PyMuPDF (fast, good for simple layouts)."""
        return self._fitz_page.get_text("text")

    def extract_text_pdfplumber(self) -> str:
        """Extract text using pdfplumber (better for tables/columns)."""
        return self._plumber_page.extract_text() or ""

    def to_image(self, dpi: int = 200) -> Image.Image:
        """Render page to PIL Image at given DPI."""
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = self._fitz_page.get_pixmap(matrix=mat)
        return Image.open(io.BytesIO(pix.tobytes("png")))

    def to_png_bytes(self, dpi: int = 200) -> bytes:
        """Render page to PNG bytes."""
        zoom = dpi / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = self._fitz_page.get_pixmap(matrix=mat)
        return pix.tobytes("png")


class PDFDocument:
    """A loaded PDF document with page access and metadata.

    Use as a context manager or call close() when done.
    """

    def __init__(self, fitz_doc: fitz.Document, plumber_doc: pdfplumber.PDF) -> None:
        self._fitz_doc = fitz_doc
        self._plumber_doc = plumber_doc
        self._pages: list[PDFPage] | None = None

    @classmethod
    def from_bytes(cls, data: bytes, filename: str = "unknown.pdf") -> Self:
        """Create from raw PDF bytes."""
        try:
            fitz_doc = fitz.open(stream=data, filetype="pdf")
        except Exception as exc:
            raise PDFReadError(filename, str(exc)) from exc

        try:
            plumber_doc = pdfplumber.open(io.BytesIO(data))
        except Exception as exc:
            fitz_doc.close()
            raise PDFReadError(filename, str(exc)) from exc

        return cls(fitz_doc, plumber_doc)

    @classmethod
    def from_path(cls, path: str | Path) -> Self:
        """Create from a file path."""
        p = Path(path)
        if not p.exists():
            raise PDFReadError(str(p), "file not found")
        if not p.suffix.lower() == ".pdf":
            raise PDFReadError(str(p), "not a PDF file")
        try:
            data = p.read_bytes()
        except OSError as exc:
            raise PDFReadError(str(p), str(exc)) from exc
        return cls.from_bytes(data, p.name)

    @property
    def page_count(self) -> int:
        return len(self._fitz_doc)

    @property
    def metadata(self) -> dict[str, str]:
        """PDF metadata (title, author, creator, etc.)."""
        raw = self._fitz_doc.metadata or {}
        return {k: v for k, v in raw.items() if v}

    @property
    def pages(self) -> list[PDFPage]:
        if self._pages is None:
            self._pages = [
                PDFPage(i, self._fitz_doc[i], self._plumber_doc.pages[i])
                for i in range(self.page_count)
            ]
        return self._pages

    @property
    def pdf_bytes(self) -> bytes:
        """Return the raw PDF bytes (for AI providers that accept native PDF)."""
        return self._fitz_doc.tobytes()

    def close(self) -> None:
        self._fitz_doc.close()
        self._plumber_doc.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    def __repr__(self) -> str:
        return f"PDFDocument(pages={self.page_count})"
