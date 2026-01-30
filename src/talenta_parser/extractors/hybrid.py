"""Hybrid extraction — run traditional + AI, merge by confidence."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime

from talenta_parser.core.models import (
    ContactInfo,
    ExtractionMetadata,
    ExtractionMethod,
    ExtractionResult,
    ExtractionWarning,
    ResumeData,
    Skills,
)
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.ai_vision import AIVisionExtractor
from talenta_parser.extractors.base import BaseExtractor
from talenta_parser.extractors.traditional import TraditionalExtractor
from talenta_parser.providers.base import BaseAIProvider
from talenta_parser.qa.confidence import score_extraction


class HybridExtractor(BaseExtractor):
    """Run both traditional and AI vision extraction, merge by confidence.

    Strategy:
    1. Run both extractors concurrently.
    2. Score each result.
    3. For each section, pick the higher-confidence source.
    4. Flag disagreements for QA review.
    """

    def __init__(self, provider: BaseAIProvider, dpi: int = 200) -> None:
        self._traditional = TraditionalExtractor()
        self._ai_vision = AIVisionExtractor(provider=provider, dpi=dpi)

    async def extract(self, pdf: PDFDocument, filename: str) -> ExtractionResult:
        started_at = datetime.now(UTC)
        warnings: list[ExtractionWarning] = []

        # Run both extractors concurrently
        trad_result, ai_result = await asyncio.gather(
            self._traditional.extract(pdf, filename),
            self._ai_vision.extract(pdf, filename),
        )

        # Score both
        trad_scored = score_extraction(trad_result)
        ai_scored = score_extraction(ai_result)

        # Merge by section confidence
        merged_resume = self._merge_results(trad_scored, ai_scored, warnings)

        # Track cost from AI extraction
        cost = ai_result.metadata.cost

        completed_at = datetime.now(UTC)

        result = ExtractionResult(
            metadata=ExtractionMetadata(
                source_filename=filename,
                page_count=pdf.page_count,
                method=ExtractionMethod.HYBRID,
                provider=ai_result.metadata.provider,
                started_at=started_at,
                completed_at=completed_at,
                cost=cost,
                warnings=warnings,
            ),
            resume=merged_resume,
            raw_text=trad_result.raw_text,
        )

        return score_extraction(result)

    def _merge_results(
        self,
        trad: ExtractionResult,
        ai: ExtractionResult,
        warnings: list[ExtractionWarning],
    ) -> ResumeData:
        """Field-by-field merge using confidence-weighted selection."""
        trad_conf = {sc.section: sc.score for sc in trad.metadata.section_confidences}
        ai_conf = {sc.section: sc.score for sc in ai.metadata.section_confidences}

        # Contact: prefer AI (better at structured extraction)
        contact = self._merge_contact(
            trad.resume.contact, ai.resume.contact, trad_conf, ai_conf, warnings
        )

        # Experience: prefer higher confidence
        if ai_conf.get("experience", 0) >= trad_conf.get("experience", 0):
            experience = ai.resume.experience
        else:
            experience = trad.resume.experience

        # Education: prefer higher confidence
        if ai_conf.get("education", 0) >= trad_conf.get("education", 0):
            education = ai.resume.education
        else:
            education = trad.resume.education

        # Skills: merge both (union)
        skills = self._merge_skills(trad.resume.skills, ai.resume.skills)

        # Summary: prefer AI (better at understanding context)
        summary = ai.resume.summary or trad.resume.summary

        # Certifications: prefer whichever has more
        certifications = (
            ai.resume.certifications
            if len(ai.resume.certifications) >= len(trad.resume.certifications)
            else trad.resume.certifications
        )

        # Additional sections: merge unique
        additional = ai.resume.additional_sections or trad.resume.additional_sections

        return ResumeData(
            contact=contact,
            summary=summary,
            experience=experience,
            education=education,
            skills=skills,
            certifications=certifications,
            additional_sections=additional,
        )

    def _merge_contact(
        self,
        trad: ContactInfo,
        ai: ContactInfo,
        trad_conf: dict[str, float],
        ai_conf: dict[str, float],
        warnings: list[ExtractionWarning],
    ) -> ContactInfo:
        """Merge contact info, preferring non-null values from the higher-confidence source."""

        def pick(trad_val: str | None, ai_val: str | None, field: str) -> str | None:
            if trad_val and ai_val and trad_val.lower() != ai_val.lower():
                warnings.append(
                    ExtractionWarning(
                        code="CONTACT_DISAGREEMENT",
                        message=f"Traditional='{trad_val}' vs AI='{ai_val}'",
                        section=f"contact.{field}",
                    )
                )
            # Prefer AI, fall back to traditional
            return ai_val or trad_val

        return ContactInfo(
            name=pick(trad.name, ai.name, "name"),
            email=pick(trad.email, ai.email, "email"),
            phone=pick(trad.phone, ai.phone, "phone"),
            linkedin=pick(trad.linkedin, ai.linkedin, "linkedin"),
            github=pick(trad.github, ai.github, "github"),
            website=pick(trad.website, ai.website, "website"),
            location=pick(trad.location, ai.location, "location"),
        )

    def _merge_skills(self, trad: Skills, ai: Skills) -> Skills:
        """Merge skills from both sources (union, deduplicated)."""

        def union(a: list[str], b: list[str]) -> list[str]:
            seen: set[str] = set()
            result: list[str] = []
            for item in a + b:
                key = item.lower().strip()
                if key not in seen:
                    seen.add(key)
                    result.append(item)
            return result

        return Skills(
            technical=union(trad.technical, ai.technical),
            tools=union(trad.tools, ai.tools),
            soft=union(trad.soft, ai.soft),
            languages=union(trad.languages, ai.languages),
            other=union(trad.other, ai.other),
        )
