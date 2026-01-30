"""Base extractor interface (Strategy pattern)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from talenta_parser.core.models import ExtractionResult
from talenta_parser.core.pdf_reader import PDFDocument


class BaseExtractor(ABC):
    """Abstract base for all extraction strategies."""

    @abstractmethod
    async def extract(self, pdf: PDFDocument, filename: str) -> ExtractionResult:
        """Extract structured resume data from a PDF.

        Args:
            pdf: The loaded PDF document.
            filename: Original filename (for metadata).

        Returns:
            ExtractionResult with resume data and metadata.
        """
