"""Tests for hybrid extraction."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from talenta_parser.core.models import (
    ContactInfo,
    CostTracking,
    ExperienceEntry,
    ExtractionMethod,
    ResumeData,
    Skills,
)
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.hybrid import HybridExtractor
from talenta_parser.providers.base import AIProviderResponse


class TestHybridExtractor:
    @pytest.fixture
    def mock_provider(self):
        provider = MagicMock()
        provider.name = "mock"
        provider.analyze_resume = AsyncMock(
            return_value=AIProviderResponse(
                resume=ResumeData(
                    contact=ContactInfo(name="AI Name", email="ai@test.com"),
                    experience=[
                        ExperienceEntry(
                            company="AI Corp", title="Engineer",
                            start_date="2020-01", is_current=True,
                            achievements=["Built ML pipeline"],
                        ),
                    ],
                    skills=Skills(technical=["Python", "ML"], tools=["Docker"]),
                ),
                raw_response="{}",
                cost=CostTracking(
                    provider="mock", model="v1",
                    input_tokens=5000, output_tokens=1000,
                    estimated_cost_usd=0.05,
                ),
            )
        )
        return provider

    @pytest.fixture
    def extractor(self, mock_provider):
        return HybridExtractor(provider=mock_provider, dpi=72)

    @pytest.mark.asyncio
    async def test_hybrid_method(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.method == ExtractionMethod.HYBRID

    @pytest.mark.asyncio
    async def test_merges_contact(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        # Should have a name from one of the sources
        assert result.resume.contact.name is not None

    @pytest.mark.asyncio
    async def test_merges_skills(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        # Should have skills from both sources (union)
        all_technical = result.resume.skills.technical
        assert len(all_technical) > 0

    @pytest.mark.asyncio
    async def test_has_confidence_score(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.confidence > 0

    @pytest.mark.asyncio
    async def test_tracks_ai_cost(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.cost is not None
        assert result.metadata.cost.estimated_cost_usd > 0
