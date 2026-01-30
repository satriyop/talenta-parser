"""Tests for Markdown formatter."""

from talenta_parser.core.models import (
    ContactInfo,
    ExperienceEntry,
    ExtractionMetadata,
    ExtractionResult,
    ResumeData,
    Skills,
)
from talenta_parser.output.markdown_formatter import format_markdown


def _make_result():
    return ExtractionResult(
        metadata=ExtractionMetadata(
            source_filename="test.pdf",
            page_count=1,
            confidence=0.85,
        ),
        resume=ResumeData(
            contact=ContactInfo(
                name="John Doe",
                email="john@test.com",
                location="San Francisco, CA",
            ),
            summary="Senior engineer with 8 years experience.",
            experience=[
                ExperienceEntry(
                    company="Acme Corp",
                    title="Senior Engineer",
                    start_date="2020-01",
                    is_current=True,
                    achievements=["Led team of 5", "Reduced latency 40%"],
                ),
            ],
            skills=Skills(technical=["Python", "Go"], tools=["Docker"]),
        ),
    )


class TestFormatMarkdown:
    def test_has_name_header(self):
        md = format_markdown(_make_result())
        assert md.startswith("# John Doe")

    def test_has_contact_info(self):
        md = format_markdown(_make_result())
        assert "john@test.com" in md

    def test_has_summary(self):
        md = format_markdown(_make_result())
        assert "## Summary" in md
        assert "8 years" in md

    def test_has_experience(self):
        md = format_markdown(_make_result())
        assert "## Experience" in md
        assert "Senior Engineer" in md
        assert "Acme Corp" in md
        assert "Led team of 5" in md

    def test_has_skills(self):
        md = format_markdown(_make_result())
        assert "## Skills" in md
        assert "Python" in md

    def test_metadata_footer(self):
        md = format_markdown(_make_result(), include_metadata=True)
        assert "test.pdf" in md
        assert "85%" in md

    def test_no_metadata_by_default(self):
        md = format_markdown(_make_result(), include_metadata=False)
        assert "---" not in md
