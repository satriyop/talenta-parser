"""Contact information extraction via regex patterns."""

from __future__ import annotations

import re

from talenta_parser.core.models import ContactInfo

# Patterns
_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
_PHONE_RE = re.compile(
    r"(?:\+?\d{1,3}[-.\s]?)?"  # country code
    r"(?:\(?\d{1,4}\)?[-.\s]?)?"  # area code
    r"\d{3,4}[-.\s]?\d{3,4}"  # number
)
_LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/in/[\w-]+", re.IGNORECASE)
_GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[\w-]+", re.IGNORECASE)
_URL_RE = re.compile(r"https?://[^\s,|]+")


def extract_contact(text: str) -> ContactInfo:
    """Extract contact information from text (typically the first section)."""
    lines = text.strip().split("\n")

    # Name is typically the first non-empty line
    name = None
    for line in lines:
        stripped = line.strip()
        if stripped and not _EMAIL_RE.search(stripped) and len(stripped) < 60:
            name = stripped
            break

    # Email
    email_match = _EMAIL_RE.search(text)
    email = email_match.group(0) if email_match else None

    # Phone
    phone = None
    phone_match = _PHONE_RE.search(text)
    if phone_match:
        candidate = phone_match.group(0).strip()
        # Avoid matching years like 2020
        if len(candidate.replace("-", "").replace(" ", "").replace(".", "")) >= 7:
            phone = candidate

    # LinkedIn
    linkedin_match = _LINKEDIN_RE.search(text)
    linkedin = linkedin_match.group(0) if linkedin_match else None

    # GitHub
    github_match = _GITHUB_RE.search(text)
    github = github_match.group(0) if github_match else None

    # Website (any URL that isn't LinkedIn or GitHub)
    website = None
    for url_match in _URL_RE.finditer(text):
        url = url_match.group(0)
        if "linkedin.com" not in url and "github.com" not in url:
            website = url
            break

    # Location heuristic: line with city/state patterns or after contact info
    location = _extract_location(lines, name, email)

    return ContactInfo(
        name=name,
        email=email,
        phone=phone,
        linkedin=linkedin,
        github=github,
        website=website,
        location=location,
    )


def _extract_location(
    lines: list[str],
    name: str | None,
    email: str | None,
) -> str | None:
    """Try to find a location string from the contact block."""
    # Look for lines with common location patterns
    location_patterns = [
        re.compile(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?,\s*[A-Z]{2}\b"),  # City, ST
        re.compile(r"\b[A-Z][a-z]+(?:\s[A-Z][a-z]+)?,\s*[A-Z][a-z]+\b"),  # City, Country
    ]
    for line in lines:
        stripped = line.strip()
        # Skip name and email lines
        if stripped == name or (email and email in stripped):
            continue
        for pattern in location_patterns:
            match = pattern.search(stripped)
            if match:
                return match.group(0)
    return None
