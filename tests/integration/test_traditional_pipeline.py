"""End-to-end integration tests for the traditional extraction pipeline."""

from pathlib import Path

import pytest

from talenta_parser.core.models import ExtractionMethod
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.traditional import TraditionalExtractor
from talenta_parser.qa.confidence import score_extraction


class TestTraditionalPipeline:
    @pytest.fixture
    def extractor(self):
        return TraditionalExtractor()

    @pytest.mark.asyncio
    async def test_simple_resume_end_to_end(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "simple_resume.pdf")

        # Score the result
        result = score_extraction(result)

        # Verify metadata
        assert result.metadata.method == ExtractionMethod.TRADITIONAL
        assert result.metadata.page_count == 1
        assert result.metadata.confidence > 0

        # Verify contact
        assert result.resume.contact.name == "John Doe"
        assert result.resume.contact.email == "john.doe@example.com"

        # Verify experience was parsed
        assert len(result.resume.experience) > 0

        # Verify skills
        skills = result.resume.skills
        total = (
            len(skills.technical) + len(skills.tools)
            + len(skills.languages) + len(skills.other)
        )
        assert total > 0

    @pytest.mark.asyncio
    async def test_two_page_resume(self, extractor, two_page_resume_path: Path):
        with PDFDocument.from_path(two_page_resume_path) as pdf:
            result = await extractor.extract(pdf, "two_page.pdf")

        result = score_extraction(result)
        assert result.metadata.page_count == 2
        assert result.resume.contact.name is not None

    @pytest.mark.asyncio
    async def test_result_serializes_to_json(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        result = score_extraction(result)
        json_str = result.model_dump_json()
        assert "John Doe" in json_str
        assert "traditional" in json_str
