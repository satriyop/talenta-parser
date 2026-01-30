"""Compare extraction results from different methods."""

from __future__ import annotations

from dataclasses import dataclass, field

from talenta_parser.core.models import ExtractionResult


@dataclass
class FieldComparison:
    """Comparison of a single field between two extraction results."""

    field: str
    traditional_value: str | None
    ai_value: str | None
    agrees: bool
    selected_source: str  # "traditional", "ai", or "both"


@dataclass
class ComparisonResult:
    """Full comparison between traditional and AI extraction."""

    field_comparisons: list[FieldComparison] = field(default_factory=list)
    agreement_rate: float = 0.0
    traditional_confidence: float = 0.0
    ai_confidence: float = 0.0
    flagged_fields: list[str] = field(default_factory=list)


def compare_results(
    traditional: ExtractionResult,
    ai: ExtractionResult,
) -> ComparisonResult:
    """Compare two extraction results field by field."""
    comparisons: list[FieldComparison] = []
    flagged: list[str] = []

    trad = traditional.resume
    ai_r = ai.resume

    # Compare contact fields
    contact_fields = [
        ("contact.name", trad.contact.name, ai_r.contact.name),
        ("contact.email", trad.contact.email, ai_r.contact.email),
        ("contact.phone", trad.contact.phone, ai_r.contact.phone),
        ("contact.linkedin", trad.contact.linkedin, ai_r.contact.linkedin),
        ("contact.location", trad.contact.location, ai_r.contact.location),
    ]

    for field_name, trad_val, ai_val in contact_fields:
        agrees = _values_agree(trad_val, ai_val)
        if not agrees:
            flagged.append(field_name)
        comparisons.append(
            FieldComparison(
                field=field_name,
                traditional_value=trad_val,
                ai_value=ai_val,
                agrees=agrees,
                selected_source="both" if agrees else "ai",
            )
        )

    # Compare counts
    comparisons.append(
        FieldComparison(
            field="experience_count",
            traditional_value=str(len(trad.experience)),
            ai_value=str(len(ai_r.experience)),
            agrees=len(trad.experience) == len(ai_r.experience),
            selected_source="both",
        )
    )
    if len(trad.experience) != len(ai_r.experience):
        flagged.append("experience_count")

    comparisons.append(
        FieldComparison(
            field="education_count",
            traditional_value=str(len(trad.education)),
            ai_value=str(len(ai_r.education)),
            agrees=len(trad.education) == len(ai_r.education),
            selected_source="both",
        )
    )
    if len(trad.education) != len(ai_r.education):
        flagged.append("education_count")

    # Summary presence
    comparisons.append(
        FieldComparison(
            field="has_summary",
            traditional_value=str(bool(trad.summary)),
            ai_value=str(bool(ai_r.summary)),
            agrees=bool(trad.summary) == bool(ai_r.summary),
            selected_source="both",
        )
    )

    # Calculate agreement rate
    agree_count = sum(1 for c in comparisons if c.agrees)
    total = len(comparisons)
    agreement_rate = agree_count / total if total > 0 else 0.0

    return ComparisonResult(
        field_comparisons=comparisons,
        agreement_rate=round(agreement_rate, 3),
        traditional_confidence=traditional.metadata.confidence,
        ai_confidence=ai.metadata.confidence,
        flagged_fields=flagged,
    )


def _values_agree(a: str | None, b: str | None) -> bool:
    """Check if two values agree (case-insensitive, None matches None)."""
    if a is None and b is None:
        return True
    if a is None or b is None:
        return False
    return a.lower().strip() == b.lower().strip()
