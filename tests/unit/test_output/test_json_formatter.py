"""Tests for JSON formatter."""

import json

from talenta_parser.core.models import (
    ContactInfo,
    ExtractionMetadata,
    ExtractionResult,
    ResumeData,
    Skills,
)
from talenta_parser.output.json_formatter import format_json


def _make_result():
    return ExtractionResult(
        metadata=ExtractionMetadata(source_filename="test.pdf", page_count=1),
        resume=ResumeData(
            contact=ContactInfo(name="John Doe", email="john@test.com"),
            summary="Senior engineer",
            skills=Skills(technical=["Python", "Go"]),
        ),
    )


class TestFormatJson:
    def test_valid_json_output(self):
        result = format_json(_make_result())
        parsed = json.loads(result)
        assert parsed["resume"]["contact"]["name"] == "John Doe"

    def test_pretty_print(self):
        result = format_json(_make_result(), pretty=True)
        assert "\n" in result  # Pretty-printed has newlines

    def test_compact(self):
        result = format_json(_make_result(), pretty=False)
        # Compact JSON is a single line
        assert result.count("\n") == 0

    def test_exclude_metadata(self):
        result = format_json(_make_result(), include_metadata=False)
        parsed = json.loads(result)
        assert "metadata" not in parsed

    def test_include_metadata(self):
        result = format_json(_make_result(), include_metadata=True)
        parsed = json.loads(result)
        assert "metadata" in parsed
        assert parsed["metadata"]["source_filename"] == "test.pdf"

    def test_exclude_nulls(self):
        result = format_json(_make_result(), exclude_nulls=True)
        parsed = json.loads(result)
        # Phone is None, should be excluded
        assert "phone" not in parsed["resume"]["contact"]

    def test_include_nulls(self):
        result = format_json(_make_result(), exclude_nulls=False)
        parsed = json.loads(result)
        assert "phone" in parsed["resume"]["contact"]
        assert parsed["resume"]["contact"]["phone"] is None
