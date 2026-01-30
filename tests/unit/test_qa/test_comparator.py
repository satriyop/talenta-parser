"""Tests for result comparator."""

from talenta_parser.core.models import (
    ContactInfo,
    ExperienceEntry,
    ExtractionMetadata,
    ExtractionResult,
    ResumeData,
)
from talenta_parser.qa.comparator import compare_results
from talenta_parser.qa.confidence import score_extraction


def _make_result(name="John", email="john@test.com", exp_count=1):
    result = ExtractionResult(
        metadata=ExtractionMetadata(source_filename="test.pdf"),
        resume=ResumeData(
            contact=ContactInfo(name=name, email=email),
            experience=[
                ExperienceEntry(company=f"Co{i}", title="Eng")
                for i in range(exp_count)
            ],
        ),
    )
    return score_extraction(result)


class TestCompareResults:
    def test_identical_results_agree(self):
        a = _make_result()
        b = _make_result()
        comp = compare_results(a, b)
        assert comp.agreement_rate == 1.0
        assert len(comp.flagged_fields) == 0

    def test_different_names_flagged(self):
        a = _make_result(name="John Doe")
        b = _make_result(name="Jane Smith")
        comp = compare_results(a, b)
        assert "contact.name" in comp.flagged_fields
        assert comp.agreement_rate < 1.0

    def test_different_experience_count_flagged(self):
        a = _make_result(exp_count=2)
        b = _make_result(exp_count=3)
        comp = compare_results(a, b)
        assert "experience_count" in comp.flagged_fields

    def test_comparisons_list(self):
        a = _make_result()
        b = _make_result()
        comp = compare_results(a, b)
        assert len(comp.field_comparisons) > 0
