"""Tests for core data models."""

import json
from datetime import UTC, datetime

from talenta_parser.core.models import (
    ConfidenceLevel,
    ContactInfo,
    CostTracking,
    EducationEntry,
    ExperienceEntry,
    ExtractionMetadata,
    ExtractionMethod,
    ExtractionResult,
    ExtractionWarning,
    ResumeData,
    SectionConfidence,
    Skills,
)


class TestResumeDataDefaults:
    """ResumeData should be fully constructible with defaults (best-effort)."""

    def test_empty_resume(self):
        resume = ResumeData()
        assert resume.contact.name is None
        assert resume.experience == []
        assert resume.education == []
        assert resume.skills.technical == []

    def test_contact_info(self):
        contact = ContactInfo(
            name="John Doe",
            email="john@example.com",
            phone="+1-555-0100",
        )
        assert contact.name == "John Doe"
        assert contact.linkedin is None

    def test_experience_entry(self):
        exp = ExperienceEntry(
            company="Acme Corp",
            title="Senior Engineer",
            start_date="2020-01",
            is_current=True,
            achievements=["Led team of 5", "Shipped v2.0"],
        )
        assert exp.is_current is True
        assert len(exp.achievements) == 2
        assert exp.end_date is None

    def test_education_entry(self):
        edu = EducationEntry(
            institution="MIT",
            degree="Bachelor of Science",
            field_of_study="Computer Science",
            gpa="3.8",
        )
        assert edu.institution == "MIT"
        assert edu.honors == []

    def test_skills_categorized(self):
        skills = Skills(
            technical=["Python", "Rust"],
            tools=["Docker", "Git"],
            languages=["English", "Indonesian"],
        )
        assert "Python" in skills.technical
        assert skills.soft == []


class TestExtractionResult:
    """ExtractionResult round-trip serialization."""

    def _make_result(self) -> ExtractionResult:
        return ExtractionResult(
            metadata=ExtractionMetadata(
                source_filename="resume.pdf",
                page_count=2,
                method=ExtractionMethod.TRADITIONAL,
                started_at=datetime(2025, 1, 1, tzinfo=UTC),
                completed_at=datetime(2025, 1, 1, 0, 0, 5, tzinfo=UTC),
                confidence=0.85,
                section_confidences=[
                    SectionConfidence(
                        section="experience",
                        score=0.9,
                        level=ConfidenceLevel.HIGH,
                    ),
                ],
                cost=CostTracking(
                    provider="openai",
                    model="gpt-4o",
                    input_tokens=1000,
                    output_tokens=500,
                    estimated_cost_usd=0.02,
                ),
                warnings=[
                    ExtractionWarning(
                        code="LOW_TEXT",
                        message="Very little text extracted",
                        section="skills",
                    ),
                ],
            ),
            resume=ResumeData(
                contact=ContactInfo(name="Jane Smith", email="jane@example.com"),
                summary="Experienced software engineer",
                experience=[
                    ExperienceEntry(
                        company="BigCo",
                        title="Staff Engineer",
                        start_date="2022-03",
                        is_current=True,
                    ),
                ],
            ),
            raw_text="Jane Smith\nStaff Engineer at BigCo",
        )

    def test_json_round_trip(self):
        result = self._make_result()
        json_str = result.model_dump_json()
        parsed = json.loads(json_str)

        assert parsed["metadata"]["source_filename"] == "resume.pdf"
        assert parsed["metadata"]["method"] == "traditional"
        assert parsed["resume"]["contact"]["name"] == "Jane Smith"
        assert len(parsed["resume"]["experience"]) == 1

    def test_model_round_trip(self):
        result = self._make_result()
        json_str = result.model_dump_json()
        restored = ExtractionResult.model_validate_json(json_str)

        assert restored.metadata.source_filename == "resume.pdf"
        assert restored.resume.contact.name == "Jane Smith"
        assert restored.metadata.cost is not None
        assert restored.metadata.cost.provider == "openai"

    def test_confidence_bounds(self):
        """Confidence must be between 0 and 1."""
        import pytest

        with pytest.raises(Exception):  # noqa: B017
            SectionConfidence(section="test", score=1.5)
        with pytest.raises(Exception):  # noqa: B017
            SectionConfidence(section="test", score=-0.1)


class TestExtractionMethod:
    def test_enum_values(self):
        assert ExtractionMethod.TRADITIONAL == "traditional"
        assert ExtractionMethod.AI_VISION == "ai_vision"
        assert ExtractionMethod.HYBRID == "hybrid"

    def test_enum_from_string(self):
        assert ExtractionMethod("traditional") == ExtractionMethod.TRADITIONAL
