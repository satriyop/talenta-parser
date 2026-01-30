"""Tests for confidence scoring."""

from talenta_parser.core.models import (
    ContactInfo,
    EducationEntry,
    ExperienceEntry,
    ExtractionMetadata,
    ExtractionResult,
    ResumeData,
    Skills,
)
from talenta_parser.qa.confidence import score_extraction


def _make_result(**kwargs) -> ExtractionResult:
    return ExtractionResult(
        metadata=ExtractionMetadata(source_filename="test.pdf"),
        resume=ResumeData(**kwargs),
    )


class TestScoreExtraction:
    def test_empty_resume_low_confidence(self):
        result = score_extraction(_make_result())
        assert result.metadata.confidence < 0.3
        assert len(result.metadata.section_confidences) == 4

    def test_full_resume_high_confidence(self):
        result = score_extraction(
            _make_result(
                contact=ContactInfo(
                    name="John", email="john@test.com", phone="+1-555", linkedin="linkedin.com/in/j"
                ),
                experience=[
                    ExperienceEntry(
                        company="Acme", title="Engineer", start_date="2020-01",
                        achievements=["Led team"],
                    ),
                ],
                education=[
                    EducationEntry(institution="MIT", degree="BS", start_date="2016"),
                ],
                skills=Skills(technical=["Python", "Go", "Rust", "Docker", "K8s"]),
            )
        )
        assert result.metadata.confidence > 0.7

    def test_contact_only(self):
        result = score_extraction(
            _make_result(
                contact=ContactInfo(name="Jane", email="jane@test.com"),
            )
        )
        # Contact is high, but other sections are 0
        contact_conf = next(
            sc for sc in result.metadata.section_confidences if sc.section == "contact"
        )
        assert contact_conf.score >= 0.7

    def test_returns_same_result_object(self):
        original = _make_result()
        scored = score_extraction(original)
        assert scored is original
