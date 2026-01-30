"""Education section parser — institution, degree, field, dates, GPA."""

from __future__ import annotations

import re

from talenta_parser.core.models import EducationEntry
from talenta_parser.parsers.dates import parse_date_range

_GPA_RE = re.compile(r"(?:GPA|IPK)[:\s]*(\d+\.\d+)", re.IGNORECASE)
_DEGREE_PATTERNS = re.compile(
    r"\b(?:Bachelor|Master|Doctor|Ph\.?D|MBA|B\.?S\.?|M\.?S\.?|B\.?A\.?|M\.?A\.?|"
    r"Associate|Diploma|Sarjana|Magister|Doktor|S\.?1|S\.?2|S\.?3|D\.?3|D\.?4)\b",
    re.IGNORECASE,
)
_HONORS_RE = re.compile(
    r"\b(?:cum laude|magna cum laude|summa cum laude|honors|distinction|"
    r"dean'?s?\s*list|valedictorian)\b",
    re.IGNORECASE,
)
_PIPE_SEP_RE = re.compile(r"\s*\|\s*")
_DATE_RE = re.compile(r"\d{4}")


def parse_education(text: str) -> list[EducationEntry]:
    """Parse education section text into structured entries."""
    if not text.strip():
        return []

    # Split into blocks (double newline or significant gaps)
    blocks = re.split(r"\n\s*\n", text)
    if len(blocks) == 1:
        # Try splitting by lines that look like new institutions
        blocks = _split_by_institution(text)

    entries = []
    for block in blocks:
        entry = _parse_single_education(block.strip())
        if entry and (entry.institution or entry.degree):
            entries.append(entry)
    return entries


def _split_by_institution(text: str) -> list[str]:
    """Split education text by detecting institution boundaries."""
    lines = text.strip().split("\n")
    if len(lines) <= 2:
        return [text]

    blocks: list[str] = []
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        # Heuristic: a new institution if line doesn't start with bullet
        # and the previous block has dates
        if (
            current
            and not stripped.startswith(("-", "•", "*"))
            and any(_DATE_RE.search(ln) for ln in current)
            and not _DATE_RE.search(stripped)
        ):
            blocks.append("\n".join(current))
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append("\n".join(current))
    return blocks


def _parse_single_education(block: str) -> EducationEntry | None:
    """Parse a single education entry."""
    lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
    if not lines:
        return None

    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    gpa: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    honors: list[str] = []

    full_text = " ".join(lines)

    # Extract GPA
    gpa_match = _GPA_RE.search(full_text)
    if gpa_match:
        gpa = gpa_match.group(1)

    # Extract honors
    for honor_match in _HONORS_RE.finditer(full_text):
        honors.append(honor_match.group(0))

    # Extract dates
    date_range = parse_date_range(full_text)
    start_date = date_range.start_date
    end_date = date_range.end_date

    # Parse degree and institution from the first 1-2 lines
    for line in lines[:3]:
        if _DEGREE_PATTERNS.search(line):
            # This line contains the degree
            degree_text = line
            # Try "Degree in Field" pattern
            in_match = re.search(r"(.+?)\s+(?:in|of)\s+(.+)", degree_text, re.IGNORECASE)
            if in_match:
                degree = in_match.group(1).strip()
                field_of_study = in_match.group(2).strip()
                # Clean field of study from dates/GPA
                field_of_study = _GPA_RE.sub("", field_of_study).strip()
                field_of_study = re.sub(r"\d{4}.*", "", field_of_study).strip()
                field_of_study = field_of_study.rstrip(",").strip() or None
            else:
                degree = degree_text.strip()
        elif not institution:
            # First non-degree line is likely the institution
            # Remove dates and GPA from institution name
            inst = line
            inst = _GPA_RE.sub("", inst)
            inst = re.sub(r"\|\s*\d{4}.*", "", inst)
            inst = re.sub(r"\d{4}\s*[-–—].*", "", inst)
            inst = inst.strip().rstrip("|").strip()
            if inst:
                institution = inst

    return EducationEntry(
        institution=institution,
        degree=degree,
        field_of_study=field_of_study,
        start_date=start_date,
        end_date=end_date,
        gpa=gpa,
        honors=honors,
    )
