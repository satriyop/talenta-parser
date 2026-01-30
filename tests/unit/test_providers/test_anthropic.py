"""Tests for Anthropic provider (mocked)."""

import json
from unittest.mock import AsyncMock, MagicMock

import pytest

from talenta_parser.providers.anthropic import AnthropicProvider, _extract_json


class TestAnthropicProvider:
    @pytest.fixture
    def provider(self):
        return AnthropicProvider(api_key="sk-ant-test", model="claude-sonnet-4-20250514")

    def test_name(self, provider):
        assert provider.name == "anthropic"

    def test_cost_estimation(self, provider):
        cost = provider.estimate_cost(input_tokens=1000, output_tokens=500)
        assert cost > 0

    @pytest.mark.asyncio
    async def test_analyze_resume_mocked(self, provider):
        resume_json = json.dumps({
            "contact": {"name": "Claude User", "email": "claude@example.com"},
            "experience": [],
            "skills": {"technical": ["Python", "Rust"]},
        })

        mock_block = MagicMock()
        mock_block.type = "text"
        mock_block.text = resume_json

        mock_usage = MagicMock()
        mock_usage.input_tokens = 2000
        mock_usage.output_tokens = 800

        mock_response = MagicMock()
        mock_response.content = [mock_block]
        mock_response.usage = mock_usage

        provider._client = MagicMock()
        provider._client.messages = MagicMock()
        provider._client.messages.create = AsyncMock(return_value=mock_response)

        result = await provider.analyze_resume(
            pdf_bytes=b"fake-pdf",
            page_images=[],
            prompt="Extract resume",
        )

        assert result.resume.contact.name == "Claude User"
        assert result.cost.provider == "anthropic"
        assert result.cost.input_tokens == 2000


class TestExtractJson:
    def test_plain_json(self):
        assert _extract_json('{"key": "value"}') == '{"key": "value"}'

    def test_markdown_wrapped(self):
        text = '```json\n{"key": "value"}\n```'
        assert json.loads(_extract_json(text)) == {"key": "value"}

    def test_markdown_without_language(self):
        text = '```\n{"key": "value"}\n```'
        assert json.loads(_extract_json(text)) == {"key": "value"}
