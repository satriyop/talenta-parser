"""Confidence scoring for extraction results."""

from __future__ import annotations

from talenta_parser.core.models import (
    ConfidenceLevel,
    ExtractionResult,
    SectionConfidence,
)


def _level_from_score(score: float) -> ConfidenceLevel:
    if score >= 0.8:
        return ConfidenceLevel.HIGH
    if score >= 0.5:
        return ConfidenceLevel.MEDIUM
    return ConfidenceLevel.LOW


def score_extraction(result: ExtractionResult) -> ExtractionResult:
    """Add confidence scores to an extraction result.

    Scoring heuristics:
    - Contact: has name + email = high, name only = medium
    - Experience: entries with company + title + dates = high
    - Education: entries with institution + degree = high
    - Skills: any skills found = medium+
    """
    resume = result.resume
    section_scores: list[SectionConfidence] = []

    # Contact confidence
    contact_score = 0.0
    notes: list[str] = []
    if resume.contact.name:
        contact_score += 0.4
    else:
        notes.append("No name detected")
    if resume.contact.email:
        contact_score += 0.3
    if resume.contact.phone:
        contact_score += 0.15
    if resume.contact.linkedin or resume.contact.github:
        contact_score += 0.15
    section_scores.append(
        SectionConfidence(
            section="contact",
            score=min(contact_score, 1.0),
            level=_level_from_score(contact_score),
            notes=notes,
        )
    )

    # Experience confidence
    exp_score = 0.0
    exp_notes: list[str] = []
    if resume.experience:
        entry_scores = []
        for entry in resume.experience:
            es = 0.0
            if entry.company:
                es += 0.3
            if entry.title:
                es += 0.3
            if entry.start_date:
                es += 0.2
            if entry.achievements:
                es += 0.2
            entry_scores.append(es)
        exp_score = sum(entry_scores) / len(entry_scores)
    else:
        exp_notes.append("No experience entries found")
    section_scores.append(
        SectionConfidence(
            section="experience",
            score=min(exp_score, 1.0),
            level=_level_from_score(exp_score),
            notes=exp_notes,
        )
    )

    # Education confidence
    edu_score = 0.0
    edu_notes: list[str] = []
    if resume.education:
        entry_scores = []
        for entry in resume.education:
            es = 0.0
            if entry.institution:
                es += 0.4
            if entry.degree:
                es += 0.3
            if entry.start_date or entry.end_date:
                es += 0.3
            entry_scores.append(es)
        edu_score = sum(entry_scores) / len(entry_scores)
    else:
        edu_notes.append("No education entries found")
    section_scores.append(
        SectionConfidence(
            section="education",
            score=min(edu_score, 1.0),
            level=_level_from_score(edu_score),
            notes=edu_notes,
        )
    )

    # Skills confidence
    skills = resume.skills
    total_skills = (
        len(skills.technical) + len(skills.tools) + len(skills.soft)
        + len(skills.languages) + len(skills.other)
    )
    skills_score = min(total_skills / 5.0, 1.0) if total_skills else 0.0
    skills_notes: list[str] = []
    if total_skills == 0:
        skills_notes.append("No skills detected")
    section_scores.append(
        SectionConfidence(
            section="skills",
            score=skills_score,
            level=_level_from_score(skills_score),
            notes=skills_notes,
        )
    )

    # Overall confidence = weighted average
    weights = {"contact": 0.2, "experience": 0.35, "education": 0.2, "skills": 0.25}
    overall = sum(
        sc.score * weights.get(sc.section, 0.1)
        for sc in section_scores
    )
    overall = min(overall, 1.0)

    result.metadata.section_confidences = section_scores
    result.metadata.confidence = round(overall, 3)
    return result
