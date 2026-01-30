"""Parser for generic additional sections (awards, projects, certifications, etc.)."""

from __future__ import annotations

import re

from talenta_parser.core.models import AdditionalSection, Certification

_BULLET_RE = re.compile(r"^\s*[-•·●○■▪►▸‣*]\s*")


def parse_additional_section(title: str, text: str) -> AdditionalSection:
    """Parse a generic section into a list of items."""
    items: list[str] = []
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        # Remove bullet prefix
        cleaned = _BULLET_RE.sub("", stripped).strip()
        if cleaned:
            items.append(cleaned)
    return AdditionalSection(title=title, items=items)


def parse_certifications(text: str) -> list[Certification]:
    """Parse certifications section into structured entries."""
    certs: list[Certification] = []
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped:
            continue
        cleaned = _BULLET_RE.sub("", stripped).strip()
        if not cleaned:
            continue

        # Try to extract issuer with common patterns: "Name - Issuer" or "Name, Issuer"
        name = cleaned
        issuer: str | None = None
        date: str | None = None

        # Try "Name - Issuer (Date)" or "Name | Issuer | Date"
        parts = re.split(r"\s*[-|]\s*", cleaned)
        if len(parts) >= 2:
            name = parts[0].strip()
            issuer = parts[1].strip()
            if len(parts) >= 3:
                date = parts[2].strip()

        # Extract year if present
        if not date:
            year_match = re.search(r"\b(20\d{2})\b", cleaned)
            if year_match:
                date = year_match.group(1)

        certs.append(Certification(name=name, issuer=issuer, date=date))
    return certs
