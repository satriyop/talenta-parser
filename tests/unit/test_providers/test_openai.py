"""Tests for OpenAI provider (mocked)."""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from talenta_parser.providers.openai import OpenAIProvider


class TestOpenAIProvider:
    @pytest.fixture
    def provider(self):
        return OpenAIProvider(api_key="sk-test-key", model="gpt-4o")

    def test_name(self, provider):
        assert provider.name == "openai"

    def test_cost_estimation(self, provider):
        cost = provider.estimate_cost(input_tokens=1000, output_tokens=500)
        assert cost > 0
        assert isinstance(cost, float)

    @pytest.mark.asyncio
    async def test_analyze_resume_mocked(self, provider):
        resume_json = json.dumps({
            "contact": {"name": "Test User", "email": "test@example.com"},
            "experience": [],
            "education": [],
            "skills": {"technical": ["Python"]},
        })

        mock_usage = MagicMock()
        mock_usage.prompt_tokens = 1000
        mock_usage.completion_tokens = 500

        mock_message = MagicMock()
        mock_message.content = resume_json

        mock_choice = MagicMock()
        mock_choice.message = mock_message

        mock_response = MagicMock()
        mock_response.choices = [mock_choice]
        mock_response.usage = mock_usage

        provider._client = MagicMock()
        provider._client.chat = MagicMock()
        provider._client.chat.completions = MagicMock()
        provider._client.chat.completions.create = AsyncMock(return_value=mock_response)

        result = await provider.analyze_resume(
            pdf_bytes=b"fake-pdf",
            page_images=[b"fake-png"],
            prompt="Extract resume data",
        )

        assert result.resume.contact.name == "Test User"
        assert result.cost.provider == "openai"
        assert result.cost.input_tokens == 1000
        assert result.cost.estimated_cost_usd > 0
