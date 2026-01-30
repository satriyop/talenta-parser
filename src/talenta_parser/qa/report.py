"""QA report generation."""

from __future__ import annotations

from pydantic import BaseModel, Field

from talenta_parser.qa.comparator import ComparisonResult


class QAReport(BaseModel):
    """Structured QA comparison report."""

    agreement_rate: float
    traditional_confidence: float
    ai_confidence: float
    total_fields_compared: int
    fields_agreed: int
    fields_disagreed: int
    flagged_fields: list[str] = Field(default_factory=list)
    comparisons: list[dict[str, str | bool | None]] = Field(default_factory=list)


def generate_qa_report(comparison: ComparisonResult) -> QAReport:
    """Generate a QA report from a comparison result."""
    agreed = sum(1 for c in comparison.field_comparisons if c.agrees)
    disagreed = len(comparison.field_comparisons) - agreed

    return QAReport(
        agreement_rate=comparison.agreement_rate,
        traditional_confidence=comparison.traditional_confidence,
        ai_confidence=comparison.ai_confidence,
        total_fields_compared=len(comparison.field_comparisons),
        fields_agreed=agreed,
        fields_disagreed=disagreed,
        flagged_fields=comparison.flagged_fields,
        comparisons=[
            {
                "field": c.field,
                "traditional": c.traditional_value,
                "ai": c.ai_value,
                "agrees": c.agrees,
                "selected": c.selected_source,
            }
            for c in comparison.field_comparisons
        ],
    )


def format_qa_report_markdown(report: QAReport) -> str:
    """Format a QA report as Markdown."""
    lines = [
        "# QA Comparison Report",
        "",
        f"**Agreement Rate:** {report.agreement_rate:.1%}",
        f"**Traditional Confidence:** {report.traditional_confidence:.1%}",
        f"**AI Confidence:** {report.ai_confidence:.1%}",
        "",
        "| Metric | Value |",
        "|--------|-------|",
        f"| Fields Compared | {report.total_fields_compared} |",
        f"| Fields Agreed | {report.fields_agreed} |",
        f"| Fields Disagreed | {report.fields_disagreed} |",
        "",
    ]

    if report.flagged_fields:
        lines.append("## Flagged Fields")
        lines.append("")
        for field in report.flagged_fields:
            lines.append(f"- `{field}`")
        lines.append("")

    lines.append("## Field-by-Field Comparison")
    lines.append("")
    lines.append("| Field | Traditional | AI | Agrees | Selected |")
    lines.append("|-------|------------|-----|--------|----------|")
    for comp in report.comparisons:
        trad = comp.get("traditional") or "—"
        ai = comp.get("ai") or "—"
        agrees = "Yes" if comp.get("agrees") else "**No**"
        selected = comp.get("selected", "—")
        lines.append(f"| {comp['field']} | {trad} | {ai} | {agrees} | {selected} |")

    return "\n".join(lines)
