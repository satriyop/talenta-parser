"""Traditional text-based extraction using PyMuPDF + pdfplumber."""

from __future__ import annotations

from datetime import UTC, datetime

from talenta_parser.core.models import (
    Certification,
    ContactInfo,
    EducationEntry,
    ExperienceEntry,
    ExtractionMetadata,
    ExtractionMethod,
    ExtractionResult,
    ExtractionWarning,
    ResumeData,
    Skills,
)
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.base import BaseExtractor
from talenta_parser.parsers.additional import parse_additional_section, parse_certifications
from talenta_parser.parsers.contact import extract_contact
from talenta_parser.parsers.education import parse_education
from talenta_parser.parsers.experience import parse_experience
from talenta_parser.parsers.sections import SectionType, detect_sections
from talenta_parser.parsers.skills import extract_skills


class TraditionalExtractor(BaseExtractor):
    """Extract resume data using traditional text parsing.

    Strategy:
    1. Extract raw text from all pages (PyMuPDF primary, pdfplumber fallback).
    2. Detect section boundaries.
    3. Parse each section with the appropriate parser.
    """

    async def extract(self, pdf: PDFDocument, filename: str) -> ExtractionResult:
        started_at = datetime.now(UTC)
        warnings: list[ExtractionWarning] = []

        # Step 1: Extract raw text
        raw_text = self._extract_text(pdf)

        if len(raw_text.strip()) < 20:
            warnings.append(
                ExtractionWarning(
                    code="LOW_TEXT",
                    message="Very little text extracted — PDF may be scanned/image-based",
                )
            )

        # Step 2: Detect sections
        sections = detect_sections(raw_text)

        # Step 3: Parse each section
        contact = ContactInfo()
        summary: str | None = None
        experience: list[ExperienceEntry] = []
        education: list[EducationEntry] = []
        skills = Skills()
        certifications: list[Certification] = []
        additional_sections = []

        for section in sections:
            match section.section_type:
                case SectionType.CONTACT:
                    contact = extract_contact(section.content)
                case SectionType.SUMMARY:
                    summary = section.content.strip() or None
                case SectionType.EXPERIENCE:
                    experience = parse_experience(section.content)
                case SectionType.EDUCATION:
                    education = parse_education(section.content)
                case SectionType.SKILLS:
                    skills = extract_skills(section.content)
                case SectionType.CERTIFICATIONS:
                    certifications = parse_certifications(section.content)
                case _:
                    if section.section_type != SectionType.UNKNOWN and section.content.strip():
                        additional_sections.append(
                            parse_additional_section(section.title, section.content)
                        )

        resume = ResumeData(
            contact=contact,
            summary=summary,
            experience=experience,
            education=education,
            skills=skills,
            certifications=certifications,
            additional_sections=additional_sections,
        )

        completed_at = datetime.now(UTC)

        return ExtractionResult(
            metadata=ExtractionMetadata(
                source_filename=filename,
                page_count=pdf.page_count,
                method=ExtractionMethod.TRADITIONAL,
                started_at=started_at,
                completed_at=completed_at,
                warnings=warnings,
            ),
            resume=resume,
            raw_text=raw_text,
        )

    def _extract_text(self, pdf: PDFDocument) -> str:
        """Extract text from all pages, preferring PyMuPDF with pdfplumber fallback."""
        parts: list[str] = []
        for page in pdf.pages:
            # Try PyMuPDF first (faster)
            text = page.extract_text_pymupdf()
            if len(text.strip()) < 10:
                # Fallback to pdfplumber (better with tables/columns)
                text = page.extract_text_pdfplumber()
            parts.append(text)
        return "\n".join(parts)
