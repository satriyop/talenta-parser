"""Tests for provider factory."""

import pytest

from talenta_parser.core.config import Settings
from talenta_parser.core.exceptions import AIProviderError
from talenta_parser.providers.anthropic import AnthropicProvider
from talenta_parser.providers.factory import create_provider
from talenta_parser.providers.openai import OpenAIProvider


class TestCreateProvider:
    def test_creates_openai(self):
        settings = Settings(openai_api_key="sk-test")
        provider = create_provider("openai", settings)
        assert isinstance(provider, OpenAIProvider)

    def test_creates_anthropic(self):
        settings = Settings(anthropic_api_key="sk-ant-test")
        provider = create_provider("anthropic", settings)
        assert isinstance(provider, AnthropicProvider)

    def test_unknown_provider(self):
        with pytest.raises(AIProviderError, match="Unknown provider"):
            create_provider("gemini", Settings())

    def test_missing_openai_key(self):
        with pytest.raises(AIProviderError, match="TALENTA_OPENAI_API_KEY"):
            create_provider("openai", Settings())

    def test_missing_anthropic_key(self):
        with pytest.raises(AIProviderError, match="TALENTA_ANTHROPIC_API_KEY"):
            create_provider("anthropic", Settings())

    def test_case_insensitive(self):
        settings = Settings(openai_api_key="sk-test")
        provider = create_provider("OpenAI", settings)
        assert isinstance(provider, OpenAIProvider)
