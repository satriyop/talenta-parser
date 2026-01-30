"""Application configuration via environment variables."""

from __future__ import annotations

from pydantic_settings import BaseSettings

from talenta_parser.core.models import ExtractionMethod


class Settings(BaseSettings):
    """Settings loaded from environment variables with TALENTA_ prefix."""

    model_config = {"env_prefix": "TALENTA_"}

    # AI provider keys
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # Default extraction settings
    default_method: ExtractionMethod = ExtractionMethod.TRADITIONAL
    default_provider: str = "openai"

    # AI model names
    openai_model: str = "gpt-4o"
    anthropic_model: str = "claude-sonnet-4-20250514"

    # Quality thresholds
    confidence_threshold: float = 0.6

    # Cost tracking
    enable_cost_tracking: bool = True

    # Image conversion
    image_dpi: int = 200

    # API settings
    api_host: str = "0.0.0.0"  # noqa: S104
    api_port: int = 8000
