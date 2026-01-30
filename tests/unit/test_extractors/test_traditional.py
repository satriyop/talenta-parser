"""Tests for traditional text extraction."""

from pathlib import Path

import pytest

from talenta_parser.core.models import ExtractionMethod
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.traditional import TraditionalExtractor


class TestTraditionalExtractor:
    @pytest.fixture
    def extractor(self):
        return TraditionalExtractor()

    @pytest.mark.asyncio
    async def test_extracts_simple_resume(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "simple_resume.pdf")

        assert result.metadata.method == ExtractionMethod.TRADITIONAL
        assert result.metadata.source_filename == "simple_resume.pdf"
        assert result.metadata.page_count == 1
        assert result.raw_text is not None
        assert "John Doe" in result.raw_text

    @pytest.mark.asyncio
    async def test_extracts_contact_info(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "simple_resume.pdf")

        contact = result.resume.contact
        assert contact.name == "John Doe"
        assert contact.email == "john.doe@example.com"

    @pytest.mark.asyncio
    async def test_extracts_skills(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "simple_resume.pdf")

        skills = result.resume.skills
        assert len(skills.technical) > 0 or len(skills.other) > 0

    @pytest.mark.asyncio
    async def test_has_timestamps(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "simple_resume.pdf")

        assert result.metadata.started_at is not None
        assert result.metadata.completed_at is not None
        assert result.metadata.completed_at >= result.metadata.started_at

    @pytest.mark.asyncio
    async def test_two_page_resume(self, extractor, two_page_resume_path: Path):
        with PDFDocument.from_path(two_page_resume_path) as pdf:
            result = await extractor.extract(pdf, "two_page.pdf")

        assert result.metadata.page_count == 2
        assert result.raw_text is not None
        assert "Jane Smith" in result.raw_text
