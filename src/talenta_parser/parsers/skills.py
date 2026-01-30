"""Skills extraction and categorization."""

from __future__ import annotations

import re

from talenta_parser.core.models import Skills

# Category label patterns
_CATEGORY_PATTERNS = {
    "technical": re.compile(
        r"^(?:technical|programming|technologies|tech\s*stack|frameworks?|backend|frontend)",
        re.IGNORECASE,
    ),
    "tools": re.compile(
        r"^(?:tools?|software|platforms?|devops|infrastructure|databases?)",
        re.IGNORECASE,
    ),
    "soft": re.compile(
        r"^(?:soft\s*skills?|interpersonal|leadership|management)",
        re.IGNORECASE,
    ),
    "languages": re.compile(
        r"^(?:languages?|spoken\s*languages?|bahasa)",
        re.IGNORECASE,
    ),
}


def _split_items(text: str) -> list[str]:
    """Split a line of skills by common delimiters."""
    # Split by comma, semicolon, pipe, or bullet
    items = re.split(r"[,;|•·●○■▪]\s*", text)
    return [item.strip() for item in items if item.strip()]


def extract_skills(text: str) -> Skills:
    """Extract and categorize skills from a skills section.

    Handles two formats:
    1. Labeled: "Technical: Python, Go, Rust"
    2. Unlabeled: "Python, Go, Rust, Docker, AWS"
    """
    technical: list[str] = []
    tools: list[str] = []
    soft: list[str] = []
    languages: list[str] = []
    other: list[str] = []

    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue

        # Check for "Category: items" pattern
        colon_split = line.split(":", 1)
        if len(colon_split) == 2:
            label, items_text = colon_split[0].strip(), colon_split[1].strip()
            items = _split_items(items_text)

            matched = False
            for category, pattern in _CATEGORY_PATTERNS.items():
                if pattern.match(label):
                    if category == "technical":
                        technical.extend(items)
                    elif category == "tools":
                        tools.extend(items)
                    elif category == "soft":
                        soft.extend(items)
                    elif category == "languages":
                        languages.extend(items)
                    matched = True
                    break

            if not matched:
                # Unknown category label — treat as other
                other.extend(items)
        else:
            # No label — put in other
            items = _split_items(line)
            other.extend(items)

    return Skills(
        technical=technical,
        tools=tools,
        soft=soft,
        languages=languages,
        other=other,
    )
