"""Tests for QA report generation."""

from talenta_parser.core.models import (
    ContactInfo,
    ExtractionMetadata,
    ExtractionResult,
    ResumeData,
)
from talenta_parser.qa.comparator import compare_results
from talenta_parser.qa.confidence import score_extraction
from talenta_parser.qa.report import format_qa_report_markdown, generate_qa_report


def _make_result(name="John", email="john@test.com"):
    result = ExtractionResult(
        metadata=ExtractionMetadata(source_filename="test.pdf"),
        resume=ResumeData(contact=ContactInfo(name=name, email=email)),
    )
    return score_extraction(result)


class TestQAReport:
    def test_generate_report(self):
        a = _make_result()
        b = _make_result(name="Different")
        comp = compare_results(a, b)
        report = generate_qa_report(comp)

        assert report.total_fields_compared > 0
        assert report.fields_agreed >= 0
        assert report.fields_disagreed >= 0
        assert report.agreement_rate <= 1.0

    def test_markdown_format(self):
        a = _make_result()
        b = _make_result()
        comp = compare_results(a, b)
        report = generate_qa_report(comp)
        md = format_qa_report_markdown(report)

        assert "# QA Comparison Report" in md
        assert "Agreement Rate" in md
        assert "Field-by-Field" in md
