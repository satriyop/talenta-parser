"""Provider factory — create AI provider from configuration."""

from __future__ import annotations

from talenta_parser.core.config import Settings
from talenta_parser.core.exceptions import AIProviderError
from talenta_parser.providers.anthropic import AnthropicProvider
from talenta_parser.providers.base import BaseAIProvider
from talenta_parser.providers.openai import OpenAIProvider


def create_provider(name: str, settings: Settings) -> BaseAIProvider:
    """Create an AI provider by name.

    Args:
        name: Provider name ('openai' or 'anthropic').
        settings: Application settings with API keys.

    Returns:
        Configured AI provider instance.

    Raises:
        AIProviderError: If the provider is unknown or API key is missing.
    """
    match name.lower():
        case "openai":
            if not settings.openai_api_key:
                raise AIProviderError("openai", "TALENTA_OPENAI_API_KEY not set")
            return OpenAIProvider(
                api_key=settings.openai_api_key,
                model=settings.openai_model,
            )
        case "anthropic":
            if not settings.anthropic_api_key:
                raise AIProviderError("anthropic", "TALENTA_ANTHROPIC_API_KEY not set")
            return AnthropicProvider(
                api_key=settings.anthropic_api_key,
                model=settings.anthropic_model,
            )
        case _:
            raise AIProviderError(name, f"Unknown provider: {name}")
