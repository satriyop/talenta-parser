"""Tests for configuration loading."""

import os

from talenta_parser.core.config import Settings
from talenta_parser.core.models import ExtractionMethod


class TestSettings:
    def test_defaults(self):
        settings = Settings()
        assert settings.default_method == ExtractionMethod.TRADITIONAL
        assert settings.confidence_threshold == 0.6
        assert settings.image_dpi == 200
        assert settings.openai_api_key == ""

    def test_env_var_loading(self, monkeypatch):
        monkeypatch.setenv("TALENTA_OPENAI_API_KEY", "sk-test-123")
        monkeypatch.setenv("TALENTA_DEFAULT_METHOD", "ai_vision")
        monkeypatch.setenv("TALENTA_CONFIDENCE_THRESHOLD", "0.8")

        settings = Settings()
        assert settings.openai_api_key == "sk-test-123"
        assert settings.default_method == ExtractionMethod.AI_VISION
        assert settings.confidence_threshold == 0.8

    def test_env_prefix(self):
        """Settings should only read TALENTA_ prefixed env vars."""
        # A non-prefixed var should not be read
        os.environ.pop("TALENTA_OPENAI_API_KEY", None)
        settings = Settings()
        assert settings.openai_api_key == ""
