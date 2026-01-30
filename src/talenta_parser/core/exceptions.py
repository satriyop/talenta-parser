"""Custom exceptions for the parser."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from talenta_parser.core.models import ResumeData


class TalentaParserError(Exception):
    """Base exception for all parser errors."""


class PDFReadError(TalentaParserError):
    """Failed to read or open a PDF file."""

    def __init__(self, path: str, reason: str = "unknown error") -> None:
        self.path = path
        self.reason = reason
        super().__init__(f"Failed to read PDF '{path}': {reason}")


class ExtractionError(TalentaParserError):
    """Extraction failed, but may have partial data."""

    def __init__(
        self,
        message: str,
        partial_data: ResumeData | None = None,
    ) -> None:
        self.partial_data = partial_data
        super().__init__(message)


class AIProviderError(TalentaParserError):
    """An AI provider returned an error or unexpected response."""

    def __init__(
        self,
        provider: str,
        message: str,
        status_code: int | None = None,
    ) -> None:
        self.provider = provider
        self.status_code = status_code
        super().__init__(f"[{provider}] {message}")
