"""Section detection — split raw resume text into labeled blocks."""

from __future__ import annotations

import re
from dataclasses import dataclass
from enum import StrEnum


class SectionType(StrEnum):
    """Known resume section types."""

    CONTACT = "contact"
    SUMMARY = "summary"
    EXPERIENCE = "experience"
    EDUCATION = "education"
    SKILLS = "skills"
    CERTIFICATIONS = "certifications"
    PROJECTS = "projects"
    AWARDS = "awards"
    PUBLICATIONS = "publications"
    VOLUNTEER = "volunteer"
    LANGUAGES = "languages"
    INTERESTS = "interests"
    REFERENCES = "references"
    UNKNOWN = "unknown"


# Multilingual header patterns (English + Indonesian)
_SECTION_PATTERNS: dict[SectionType, re.Pattern[str]] = {
    SectionType.SUMMARY: re.compile(
        r"^(?:summary|profile|about\s*me|objective|ringkasan|profil|tentang\s*saya)",
        re.IGNORECASE,
    ),
    SectionType.EXPERIENCE: re.compile(
        r"^(?:experience|work\s*experience|employment|professional\s*experience|"
        r"pengalaman\s*kerja|pengalaman)",
        re.IGNORECASE,
    ),
    SectionType.EDUCATION: re.compile(
        r"^(?:education|academic|pendidikan|riwayat\s*pendidikan)",
        re.IGNORECASE,
    ),
    SectionType.SKILLS: re.compile(
        r"^(?:skills|technical\s*skills|core\s*competencies|keahlian|kemampuan)",
        re.IGNORECASE,
    ),
    SectionType.CERTIFICATIONS: re.compile(
        r"^(?:certifications?|licenses?|sertifikasi|lisensi)",
        re.IGNORECASE,
    ),
    SectionType.PROJECTS: re.compile(
        r"^(?:projects?|personal\s*projects?|proyek)",
        re.IGNORECASE,
    ),
    SectionType.AWARDS: re.compile(
        r"^(?:awards?|honors?|achievements?|penghargaan)",
        re.IGNORECASE,
    ),
    SectionType.PUBLICATIONS: re.compile(
        r"^(?:publications?|papers?|research|publikasi|penelitian)",
        re.IGNORECASE,
    ),
    SectionType.VOLUNTEER: re.compile(
        r"^(?:volunteer|volunteering|community|organisasi|sukarelawan)",
        re.IGNORECASE,
    ),
    SectionType.LANGUAGES: re.compile(
        r"^(?:languages?|bahasa)",
        re.IGNORECASE,
    ),
    SectionType.INTERESTS: re.compile(
        r"^(?:interests?|hobbies?|minat|hobi)",
        re.IGNORECASE,
    ),
    SectionType.REFERENCES: re.compile(
        r"^(?:references?|referensi)",
        re.IGNORECASE,
    ),
}


@dataclass
class SectionBlock:
    """A detected section with its type and raw text content."""

    section_type: SectionType
    title: str
    content: str
    start_line: int
    end_line: int


def _classify_heading(text: str) -> SectionType:
    """Classify a heading line into a section type."""
    cleaned = text.strip().rstrip(":").strip()
    for section_type, pattern in _SECTION_PATTERNS.items():
        if pattern.match(cleaned):
            return section_type
    return SectionType.UNKNOWN


def _is_heading(line: str) -> bool:
    """Heuristic: a line is a section heading if it's short, uppercase, or ends with a colon."""
    stripped = line.strip()
    if not stripped or len(stripped) > 60:
        return False
    # All uppercase (at least 3 chars)
    if len(stripped) >= 3 and stripped.replace(" ", "").replace(":", "").isupper():
        return True
    # Known pattern match
    cleaned = stripped.rstrip(":").strip()
    return any(pattern.match(cleaned) for pattern in _SECTION_PATTERNS.values())


def detect_sections(text: str) -> list[SectionBlock]:
    """Split raw resume text into labeled section blocks.

    The first block before any heading is classified as CONTACT.
    """
    lines = text.split("\n")
    sections: list[SectionBlock] = []
    current_title = ""
    current_type = SectionType.CONTACT
    current_start = 0
    current_lines: list[str] = []

    for i, line in enumerate(lines):
        if _is_heading(line):
            # Save previous section
            if current_lines or current_type == SectionType.CONTACT:
                sections.append(
                    SectionBlock(
                        section_type=current_type,
                        title=current_title,
                        content="\n".join(current_lines).strip(),
                        start_line=current_start,
                        end_line=i - 1,
                    )
                )
            current_title = line.strip()
            current_type = _classify_heading(line)
            current_start = i
            current_lines = []
        else:
            current_lines.append(line)

    # Don't forget the last section
    last_content = "\n".join(current_lines).strip()
    if last_content:
        sections.append(
            SectionBlock(
                section_type=current_type,
                title=current_title,
                content=last_content,
                start_line=current_start,
                end_line=len(lines) - 1,
            )
        )

    return sections
