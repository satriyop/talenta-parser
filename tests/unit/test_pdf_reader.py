"""Tests for PDF reading foundation."""

from pathlib import Path

import pytest

from talenta_parser.core.exceptions import PDFReadError
from talenta_parser.core.pdf_reader import PDFDocument


class TestPDFDocumentFromPath:
    def test_reads_valid_pdf(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            assert doc.page_count == 1
            assert len(doc.pages) == 1

    def test_reads_two_page_pdf(self, two_page_resume_path: Path):
        with PDFDocument.from_path(two_page_resume_path) as doc:
            assert doc.page_count == 2

    def test_raises_on_missing_file(self):
        with pytest.raises(PDFReadError, match="file not found"):
            PDFDocument.from_path("/nonexistent/file.pdf")

    def test_raises_on_non_pdf(self, tmp_path: Path):
        txt = tmp_path / "readme.txt"
        txt.write_text("hello")
        with pytest.raises(PDFReadError, match="not a PDF"):
            PDFDocument.from_path(txt)


class TestPDFDocumentFromBytes:
    def test_reads_valid_bytes(self, simple_resume_bytes: bytes):
        with PDFDocument.from_bytes(simple_resume_bytes) as doc:
            assert doc.page_count == 1

    def test_raises_on_corrupt_bytes(self, corrupt_pdf_bytes: bytes):
        with pytest.raises(PDFReadError):
            PDFDocument.from_bytes(corrupt_pdf_bytes)


class TestPDFPage:
    def test_page_dimensions(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            page = doc.pages[0]
            assert page.width == pytest.approx(612, abs=1)
            assert page.height == pytest.approx(792, abs=1)

    def test_pymupdf_text_extraction(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            text = doc.pages[0].extract_text_pymupdf()
            assert "John Doe" in text
            assert "john.doe@example.com" in text

    def test_pdfplumber_text_extraction(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            text = doc.pages[0].extract_text_pdfplumber()
            assert "John Doe" in text

    def test_to_image_returns_pil(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            img = doc.pages[0].to_image(dpi=72)
            assert img.mode in ("RGB", "RGBA")
            assert img.width > 0
            assert img.height > 0

    def test_to_png_bytes(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            data = doc.pages[0].to_png_bytes(dpi=72)
            assert data[:8] == b"\x89PNG\r\n\x1a\n"


class TestPDFMetadata:
    def test_metadata_dict(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            meta = doc.metadata
            assert isinstance(meta, dict)


class TestContextManager:
    def test_context_manager(self, simple_resume_path: Path):
        doc = PDFDocument.from_path(simple_resume_path)
        with doc:
            assert doc.page_count == 1
        # After close, doc object still exists but should not be used

    def test_repr(self, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as doc:
            assert "PDFDocument(pages=1)" in repr(doc)
