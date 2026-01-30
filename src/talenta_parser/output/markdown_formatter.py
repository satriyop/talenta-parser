"""Markdown output formatter."""

from __future__ import annotations

from talenta_parser.core.models import ExtractionResult


def format_markdown(
    result: ExtractionResult,
    *,
    include_metadata: bool = False,
) -> str:
    """Format extraction result as Markdown.

    Output format:
    # Name
    Contact info
    ## Summary
    ## Experience
    ## Education
    ## Skills
    ## Certifications
    ## Additional Sections
    """
    resume = result.resume
    lines: list[str] = []

    # Header / Name
    name = resume.contact.name or "Unknown Candidate"
    lines.append(f"# {name}")
    lines.append("")

    # Contact info line
    contact_parts: list[str] = []
    if resume.contact.email:
        contact_parts.append(resume.contact.email)
    if resume.contact.phone:
        contact_parts.append(resume.contact.phone)
    if resume.contact.linkedin:
        contact_parts.append(resume.contact.linkedin)
    if resume.contact.github:
        contact_parts.append(resume.contact.github)
    if resume.contact.website:
        contact_parts.append(resume.contact.website)
    if resume.contact.location:
        contact_parts.append(resume.contact.location)

    if contact_parts:
        lines.append(" | ".join(contact_parts))
        lines.append("")

    # Summary
    if resume.summary:
        lines.append("## Summary")
        lines.append("")
        lines.append(resume.summary)
        lines.append("")

    # Experience
    if resume.experience:
        lines.append("## Experience")
        lines.append("")
        for exp in resume.experience:
            title = exp.title or "Role"
            company = exp.company or "Company"
            date_str = _format_date_range(exp.start_date, exp.end_date, exp.is_current)
            lines.append(f"### {title}")
            location_part = f" | {exp.location}" if exp.location else ""
            lines.append(f"**{company}**{location_part} | {date_str}")
            lines.append("")
            if exp.description:
                lines.append(exp.description)
                lines.append("")
            for achievement in exp.achievements:
                lines.append(f"- {achievement}")
            if exp.achievements:
                lines.append("")

    # Education
    if resume.education:
        lines.append("## Education")
        lines.append("")
        for edu in resume.education:
            degree = edu.degree or "Degree"
            institution = edu.institution or "Institution"
            date_str = _format_date_range(edu.start_date, edu.end_date, False)
            field_str = f" in {edu.field_of_study}" if edu.field_of_study else ""
            lines.append(f"### {degree}{field_str}")
            gpa_str = f" | GPA: {edu.gpa}" if edu.gpa else ""
            lines.append(f"**{institution}** | {date_str}{gpa_str}")
            if edu.honors:
                lines.append(f"Honors: {', '.join(edu.honors)}")
            lines.append("")

    # Skills
    skills = resume.skills
    has_skills = any([
        skills.technical, skills.tools, skills.soft,
        skills.languages, skills.other,
    ])
    if has_skills:
        lines.append("## Skills")
        lines.append("")
        if skills.technical:
            lines.append(f"**Technical:** {', '.join(skills.technical)}")
        if skills.tools:
            lines.append(f"**Tools:** {', '.join(skills.tools)}")
        if skills.soft:
            lines.append(f"**Soft Skills:** {', '.join(skills.soft)}")
        if skills.languages:
            lines.append(f"**Languages:** {', '.join(skills.languages)}")
        if skills.other:
            lines.append(f"**Other:** {', '.join(skills.other)}")
        lines.append("")

    # Certifications
    if resume.certifications:
        lines.append("## Certifications")
        lines.append("")
        for cert in resume.certifications:
            parts = [cert.name or "Certification"]
            if cert.issuer:
                parts.append(cert.issuer)
            if cert.date:
                parts.append(cert.date)
            lines.append(f"- {' — '.join(parts)}")
        lines.append("")

    # Additional sections
    for section in resume.additional_sections:
        lines.append(f"## {section.title}")
        lines.append("")
        for item in section.items:
            lines.append(f"- {item}")
        lines.append("")

    # Metadata footer
    if include_metadata:
        meta = result.metadata
        lines.append("---")
        lines.append("")
        lines.append(f"*Extracted from {meta.source_filename} "
                      f"using {meta.method} method "
                      f"(confidence: {meta.confidence:.0%})*")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _format_date_range(
    start: str | None,
    end: str | None,
    is_current: bool,
) -> str:
    """Format a date range for display."""
    if not start and not end:
        return ""
    start_str = start or "?"
    if is_current:
        return f"{start_str} — Present"
    end_str = end or "?"
    return f"{start_str} — {end_str}"
