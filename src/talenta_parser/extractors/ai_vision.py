"""AI Vision extraction — send PDF pages to an AI provider for structured parsing."""

from __future__ import annotations

from datetime import UTC, datetime

from talenta_parser.core.models import (
    ExtractionMetadata,
    ExtractionMethod,
    ExtractionResult,
    ExtractionWarning,
)
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.base import BaseExtractor
from talenta_parser.extractors.prompts import RESUME_EXTRACTION_PROMPT
from talenta_parser.providers.base import BaseAIProvider


class AIVisionExtractor(BaseExtractor):
    """Extract resume data by sending pages to an AI vision model."""

    def __init__(self, provider: BaseAIProvider, dpi: int = 200) -> None:
        self._provider = provider
        self._dpi = dpi

    async def extract(self, pdf: PDFDocument, filename: str) -> ExtractionResult:
        started_at = datetime.now(UTC)
        warnings: list[ExtractionWarning] = []

        # Convert pages to images for providers that need them
        page_images = [page.to_png_bytes(dpi=self._dpi) for page in pdf.pages]

        # Get the raw PDF bytes for providers with native PDF support (Anthropic)
        pdf_bytes = pdf.pdf_bytes

        # Send to AI provider
        response = await self._provider.analyze_resume(
            pdf_bytes=pdf_bytes,
            page_images=page_images,
            prompt=RESUME_EXTRACTION_PROMPT,
        )

        completed_at = datetime.now(UTC)

        return ExtractionResult(
            metadata=ExtractionMetadata(
                source_filename=filename,
                page_count=pdf.page_count,
                method=ExtractionMethod.AI_VISION,
                provider=self._provider.name,
                started_at=started_at,
                completed_at=completed_at,
                cost=response.cost,
                warnings=warnings,
            ),
            resume=response.resume,
            raw_text=response.raw_response or None,
        )
