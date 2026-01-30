"""OpenAI GPT-4o vision provider."""

from __future__ import annotations

import base64
import json

from openai import AsyncOpenAI

from talenta_parser.core.exceptions import AIProviderError
from talenta_parser.core.models import CostTracking, ResumeData
from talenta_parser.providers.base import AIProviderResponse, BaseAIProvider


class OpenAIProvider(BaseAIProvider):
    """OpenAI GPT-4o provider — uses base64 images for vision."""

    def __init__(self, api_key: str, model: str = "gpt-4o") -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._model = model

    @property
    def name(self) -> str:
        return "openai"

    async def analyze_resume(
        self,
        pdf_bytes: bytes,
        page_images: list[bytes],
        prompt: str,
    ) -> AIProviderResponse:
        """Send page images to GPT-4o and get structured resume data."""
        # Build content blocks: text prompt + base64 images
        content: list[dict] = [{"type": "text", "text": prompt}]
        for img_bytes in page_images:
            b64 = base64.b64encode(img_bytes).decode("utf-8")
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{b64}",
                    "detail": "high",
                },
            })

        try:
            response = await self._client.chat.completions.create(
                model=self._model,
                messages=[{"role": "user", "content": content}],
                response_format={"type": "json_object"},
                max_tokens=4096,
            )
        except Exception as exc:
            raise AIProviderError("openai", str(exc)) from exc

        raw_text = response.choices[0].message.content or "{}"
        usage = response.usage

        # Parse the response JSON into ResumeData
        try:
            data = json.loads(raw_text)
            resume = ResumeData.model_validate(data)
        except Exception as exc:
            raise AIProviderError(
                "openai",
                f"Failed to parse response as ResumeData: {exc}",
            ) from exc

        input_tokens = usage.prompt_tokens if usage else 0
        output_tokens = usage.completion_tokens if usage else 0

        return AIProviderResponse(
            resume=resume,
            raw_response=raw_text,
            cost=CostTracking(
                provider="openai",
                model=self._model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                estimated_cost_usd=self.estimate_cost(input_tokens, output_tokens),
            ),
        )

    def _cost_per_token(self) -> dict[str, float]:
        # GPT-4o pricing (as of early 2025)
        return {
            "input": 2.50 / 1_000_000,
            "output": 10.00 / 1_000_000,
        }
