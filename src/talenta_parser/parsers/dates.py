"""Date parsing for resume entries — handles various date formats."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Month name → number mapping
_MONTH_MAP: dict[str, str] = {
    "jan": "01", "january": "01",
    "feb": "02", "february": "02",
    "mar": "03", "march": "03",
    "apr": "04", "april": "04",
    "may": "05",
    "jun": "06", "june": "06",
    "jul": "07", "july": "07",
    "aug": "08", "august": "08",
    "sep": "09", "sept": "09", "september": "09",
    "oct": "10", "october": "10",
    "nov": "11", "november": "11",
    "dec": "12", "december": "12",
}

# Indonesian month names
_MONTH_MAP.update({
    "januari": "01", "februari": "02", "maret": "03",
    "april": "04", "mei": "05", "juni": "06",
    "juli": "07", "agustus": "08", "september": "09",
    "oktober": "10", "november": "11", "desember": "12",
})

# Date component pattern (month year or just year)
_MONTH_YEAR_RE = re.compile(
    r"(?:(\w+)\s+)?(\d{4})",
    re.IGNORECASE,
)

# Present/current indicators
_PRESENT_PATTERNS = re.compile(
    r"\b(?:present|current|now|sekarang|saat\s*ini)\b",
    re.IGNORECASE,
)

# Full date range pattern: "start - end"
_DATE_RANGE_RE = re.compile(
    r"(\w+\s+\d{4}|\d{4})\s*[-–—to]+\s*(\w+\s+\d{4}|\d{4}|present|current|now|sekarang|saat\s*ini)",
    re.IGNORECASE,
)


@dataclass
class DateRange:
    """A parsed date range from a resume entry."""

    start_date: str | None  # "YYYY-MM" or "YYYY"
    end_date: str | None  # "YYYY-MM" or "YYYY" or None if current
    is_current: bool


def _normalize_date(text: str) -> str | None:
    """Normalize a date string to YYYY-MM or YYYY format."""
    text = text.strip()
    match = _MONTH_YEAR_RE.match(text)
    if not match:
        return None

    month_str, year = match.group(1), match.group(2)
    if month_str:
        month_num = _MONTH_MAP.get(month_str.lower())
        if month_num:
            return f"{year}-{month_num}"
    return year


def parse_date_range(text: str) -> DateRange:
    """Parse a date range string like 'Jan 2020 - Present' into structured data."""
    # Check for present/current
    is_current = bool(_PRESENT_PATTERNS.search(text))

    # Try full range pattern
    range_match = _DATE_RANGE_RE.search(text)
    if range_match:
        start_raw = range_match.group(1)
        end_raw = range_match.group(2)

        start_date = _normalize_date(start_raw)
        end_date = None if _PRESENT_PATTERNS.match(end_raw.strip()) else _normalize_date(end_raw)

        return DateRange(
            start_date=start_date,
            end_date=end_date,
            is_current=is_current,
        )

    # Fallback: just find any dates in the text
    dates_found: list[str] = []
    for match in _MONTH_YEAR_RE.finditer(text):
        normalized = _normalize_date(match.group(0))
        if normalized:
            dates_found.append(normalized)

    if len(dates_found) >= 2:
        return DateRange(start_date=dates_found[0], end_date=dates_found[1], is_current=is_current)
    if len(dates_found) == 1:
        return DateRange(start_date=dates_found[0], end_date=None, is_current=is_current)

    return DateRange(start_date=None, end_date=None, is_current=is_current)
