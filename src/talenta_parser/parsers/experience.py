"""Experience section parser — split entries, extract roles, dates, achievements."""

from __future__ import annotations

import re

from talenta_parser.core.models import ExperienceEntry
from talenta_parser.parsers.dates import parse_date_range

# Patterns for detecting entry boundaries
_DATE_LINE_RE = re.compile(
    r"(?:\w+\s+)?\d{4}\s*[-–—to]+\s*(?:\w+\s+)?\d{4}|"
    r"(?:\w+\s+)?\d{4}\s*[-–—to]+\s*(?:present|current|now|sekarang)",
    re.IGNORECASE,
)

_BULLET_RE = re.compile(r"^\s*[-•·●○■▪►▸‣*]\s*")
_PIPE_SEP_RE = re.compile(r"\s*\|\s*")


def parse_experience(text: str) -> list[ExperienceEntry]:
    """Parse experience section text into structured entries."""
    if not text.strip():
        return []

    # Split into entry blocks (heuristic: entries separated by double newlines
    # or by lines that look like new role headers)
    blocks = _split_into_entry_blocks(text)
    entries = []
    for block in blocks:
        entry = _parse_single_entry(block)
        if entry and (entry.company or entry.title):
            entries.append(entry)
    return entries


def _split_into_entry_blocks(text: str) -> list[str]:
    """Split experience text into individual entry blocks."""
    # Try splitting by double newline first
    blocks = re.split(r"\n\s*\n", text)
    if len(blocks) > 1:
        return [b.strip() for b in blocks if b.strip()]

    # Fallback: detect entry boundaries by lines with dates
    lines = text.split("\n")
    blocks = []
    current: list[str] = []

    for line in lines:
        # A line with a date range that's NOT a bullet point is likely a new entry
        if _DATE_LINE_RE.search(line) and not _BULLET_RE.match(line) and current:
            # Check if previous lines form a meaningful block
            prev_text = "\n".join(current).strip()
            if prev_text and not _DATE_LINE_RE.search(prev_text):
                # The date is part of the same entry as the title above
                current.append(line)
                continue
            blocks.append("\n".join(current).strip())
            current = [line]
        else:
            current.append(line)

    if current:
        blocks.append("\n".join(current).strip())

    return [b for b in blocks if b.strip()]


def _parse_single_entry(block: str) -> ExperienceEntry | None:
    """Parse a single experience entry block."""
    lines = [ln for ln in block.split("\n") if ln.strip()]
    if not lines:
        return None

    title: str | None = None
    company: str | None = None
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    is_current = False
    description_parts: list[str] = []
    achievements: list[str] = []

    # First pass: find the header lines (title, company/dates)
    header_consumed = 0
    for i, line in enumerate(lines):
        stripped = line.strip()
        if _BULLET_RE.match(stripped):
            break  # Reached bullet points

        if _DATE_LINE_RE.search(stripped):
            # This line has dates — parse it for company, location, dates
            date_range = parse_date_range(stripped)
            start_date = date_range.start_date
            end_date = date_range.end_date
            is_current = date_range.is_current

            # Try to extract company and location from the same line
            # Pattern: "Company | Location | Jan 2020 - Present"
            parts = _PIPE_SEP_RE.split(stripped)
            for part in parts:
                part = part.strip()
                if _DATE_LINE_RE.search(part):
                    continue
                if not company:
                    company = part
                elif not location:
                    location = part
            header_consumed = i + 1
        elif i == 0:
            # First line is usually the title
            # Could be "Title" or "Title at Company" or "Title | Company"
            if " at " in stripped:
                parts = stripped.split(" at ", 1)
                title = parts[0].strip()
                company = parts[1].strip()
            elif "|" in stripped:
                parts = stripped.split("|", 1)
                title = parts[0].strip()
                rest = parts[1].strip()
                if not _DATE_LINE_RE.search(rest):
                    company = rest
            else:
                title = stripped
            header_consumed = i + 1
        elif i == 1 and not _DATE_LINE_RE.search(stripped):
            # Second line without dates — might be company
            if not company:
                if "|" in stripped:
                    parts = _PIPE_SEP_RE.split(stripped)
                    company = parts[0].strip() if parts else None
                    if len(parts) > 1 and not _DATE_LINE_RE.search(parts[1]):
                        location = parts[1].strip()
                else:
                    company = stripped
            header_consumed = i + 1

    # Second pass: extract bullets and description from remaining lines
    for line in lines[header_consumed:]:
        stripped = line.strip()
        bullet_match = _BULLET_RE.match(stripped)
        if bullet_match:
            achievement = _BULLET_RE.sub("", stripped).strip()
            if achievement:
                achievements.append(achievement)
        elif stripped:
            description_parts.append(stripped)

    description = " ".join(description_parts).strip() or None

    return ExperienceEntry(
        company=company,
        title=title,
        location=location,
        start_date=start_date,
        end_date=end_date,
        is_current=is_current,
        description=description,
        achievements=achievements,
    )
