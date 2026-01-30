"""Tests for AI Vision extraction (mocked provider)."""

from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import pytest

from talenta_parser.core.models import (
    ContactInfo,
    CostTracking,
    ExtractionMethod,
    ResumeData,
    Skills,
)
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.ai_vision import AIVisionExtractor
from talenta_parser.providers.base import AIProviderResponse


class TestAIVisionExtractor:
    @pytest.fixture
    def mock_provider(self):
        provider = MagicMock()
        provider.name = "mock"
        provider.analyze_resume = AsyncMock(
            return_value=AIProviderResponse(
                resume=ResumeData(
                    contact=ContactInfo(name="AI Parsed Name", email="ai@test.com"),
                    summary="Extracted by AI",
                    skills=Skills(technical=["Python", "ML"]),
                ),
                raw_response='{"contact": {"name": "AI Parsed Name"}}',
                cost=CostTracking(
                    provider="mock",
                    model="mock-v1",
                    input_tokens=5000,
                    output_tokens=1000,
                    estimated_cost_usd=0.05,
                ),
            )
        )
        return provider

    @pytest.fixture
    def extractor(self, mock_provider):
        return AIVisionExtractor(provider=mock_provider, dpi=72)

    @pytest.mark.asyncio
    async def test_extracts_via_ai(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.method == ExtractionMethod.AI_VISION
        assert result.metadata.provider == "mock"
        assert result.resume.contact.name == "AI Parsed Name"
        assert result.resume.skills.technical == ["Python", "ML"]

    @pytest.mark.asyncio
    async def test_tracks_cost(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.cost is not None
        assert result.metadata.cost.input_tokens == 5000
        assert result.metadata.cost.estimated_cost_usd == 0.05

    @pytest.mark.asyncio
    async def test_has_timestamps(self, extractor, simple_resume_path: Path):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            result = await extractor.extract(pdf, "test.pdf")

        assert result.metadata.started_at is not None
        assert result.metadata.completed_at is not None

    @pytest.mark.asyncio
    async def test_provider_receives_images(
        self, extractor, mock_provider, simple_resume_path: Path,
    ):
        with PDFDocument.from_path(simple_resume_path) as pdf:
            await extractor.extract(pdf, "test.pdf")

        call_args = mock_provider.analyze_resume.call_args
        assert len(call_args.kwargs["page_images"]) == 1
        # Verify it's a PNG
        assert call_args.kwargs["page_images"][0][:4] == b"\x89PNG"
