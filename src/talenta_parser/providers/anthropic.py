"""Anthropic Claude provider — supports native PDF input."""

from __future__ import annotations

import base64
import json

from anthropic import AsyncAnthropic

from talenta_parser.core.exceptions import AIProviderError
from talenta_parser.core.models import CostTracking, ResumeData
from talenta_parser.providers.base import AIProviderResponse, BaseAIProvider


class AnthropicProvider(BaseAIProvider):
    """Anthropic Claude provider — uses native PDF support (no image conversion needed)."""

    def __init__(self, api_key: str, model: str = "claude-sonnet-4-20250514") -> None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._model = model

    @property
    def name(self) -> str:
        return "anthropic"

    async def analyze_resume(
        self,
        pdf_bytes: bytes,
        page_images: list[bytes],
        prompt: str,
    ) -> AIProviderResponse:
        """Send PDF directly to Claude (native PDF support)."""
        # Claude supports native PDF — send the bytes directly
        b64_pdf = base64.b64encode(pdf_bytes).decode("utf-8")

        content: list[dict] = [
            {
                "type": "document",
                "source": {
                    "type": "base64",
                    "media_type": "application/pdf",
                    "data": b64_pdf,
                },
            },
            {"type": "text", "text": prompt},
        ]

        try:
            response = await self._client.messages.create(
                model=self._model,
                max_tokens=4096,
                messages=[{"role": "user", "content": content}],
            )
        except Exception as exc:
            raise AIProviderError("anthropic", str(exc)) from exc

        # Extract text from response
        raw_text = ""
        for block in response.content:
            if block.type == "text":
                raw_text = block.text
                break

        # Parse JSON from response (Claude may wrap in markdown code block)
        json_str = _extract_json(raw_text)

        try:
            data = json.loads(json_str)
            resume = ResumeData.model_validate(data)
        except Exception as exc:
            raise AIProviderError(
                "anthropic",
                f"Failed to parse response as ResumeData: {exc}",
            ) from exc

        input_tokens = response.usage.input_tokens
        output_tokens = response.usage.output_tokens

        return AIProviderResponse(
            resume=resume,
            raw_response=raw_text,
            cost=CostTracking(
                provider="anthropic",
                model=self._model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                estimated_cost_usd=self.estimate_cost(input_tokens, output_tokens),
            ),
        )

    def _cost_per_token(self) -> dict[str, float]:
        # Claude Sonnet 4 pricing
        return {
            "input": 3.00 / 1_000_000,
            "output": 15.00 / 1_000_000,
        }


def _extract_json(text: str) -> str:
    """Extract JSON from text that may be wrapped in markdown code blocks."""
    text = text.strip()
    if text.startswith("```"):
        # Remove opening ```json or ```
        lines = text.split("\n")
        start = 1
        end = len(lines)
        for i in range(len(lines) - 1, 0, -1):
            if lines[i].strip() == "```":
                end = i
                break
        return "\n".join(lines[start:end])
    return text
