"""Base AI provider interface (Adapter pattern)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from talenta_parser.core.models import CostTracking, ResumeData


@dataclass
class AIProviderResponse:
    """Response from an AI provider."""

    resume: ResumeData
    raw_response: str = ""
    cost: CostTracking = field(default_factory=CostTracking)


class BaseAIProvider(ABC):
    """Abstract base for AI vision providers."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name (e.g., 'openai', 'anthropic')."""

    @abstractmethod
    async def analyze_resume(
        self,
        pdf_bytes: bytes,
        page_images: list[bytes],
        prompt: str,
    ) -> AIProviderResponse:
        """Analyze resume pages and return structured data.

        Args:
            pdf_bytes: Raw PDF bytes (for providers with native PDF support).
            page_images: List of PNG-encoded page images.
            prompt: The extraction prompt with instructions.

        Returns:
            AIProviderResponse with structured resume data and cost tracking.
        """

    def estimate_cost(
        self,
        input_tokens: int,
        output_tokens: int,
    ) -> float:
        """Estimate cost in USD for given token counts."""
        rates = self._cost_per_token()
        return (input_tokens * rates["input"]) + (output_tokens * rates["output"])

    @abstractmethod
    def _cost_per_token(self) -> dict[str, float]:
        """Return cost per token for input and output."""
