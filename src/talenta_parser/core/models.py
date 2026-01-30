"""Core data models for resume extraction.

This is THE critical file — all extractors, parsers, formatters, and API schemas
reference these models. ResumeData is the canonical resume representation.
"""

from __future__ import annotations

from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Enums
# ---------------------------------------------------------------------------


class ExtractionMethod(StrEnum):
    """Which extraction strategy was used."""

    TRADITIONAL = "traditional"
    AI_VISION = "ai_vision"
    HYBRID = "hybrid"


class ConfidenceLevel(StrEnum):
    """Qualitative confidence bucket."""

    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


# ---------------------------------------------------------------------------
# Resume data models
# ---------------------------------------------------------------------------


class ContactInfo(BaseModel):
    """Candidate contact information."""

    name: str | None = None
    email: str | None = None
    phone: str | None = None
    linkedin: str | None = None
    github: str | None = None
    website: str | None = None
    location: str | None = None


class ExperienceEntry(BaseModel):
    """A single work experience entry."""

    company: str | None = None
    title: str | None = None
    location: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    is_current: bool = False
    description: str | None = None
    achievements: list[str] = Field(default_factory=list)


class EducationEntry(BaseModel):
    """A single education entry."""

    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    gpa: str | None = None
    honors: list[str] = Field(default_factory=list)


class Skills(BaseModel):
    """Categorized skills."""

    technical: list[str] = Field(default_factory=list)
    soft: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    other: list[str] = Field(default_factory=list)


class Certification(BaseModel):
    """A professional certification."""

    name: str | None = None
    issuer: str | None = None
    date: str | None = None


class AdditionalSection(BaseModel):
    """A generic additional section (awards, publications, projects, etc.)."""

    title: str
    items: list[str] = Field(default_factory=list)


class ResumeData(BaseModel):
    """The canonical resume representation.

    All fields are Optional following the best-effort philosophy:
    never reject a PDF, return what you have.
    """

    contact: ContactInfo = Field(default_factory=ContactInfo)
    summary: str | None = None
    experience: list[ExperienceEntry] = Field(default_factory=list)
    education: list[EducationEntry] = Field(default_factory=list)
    skills: Skills = Field(default_factory=Skills)
    certifications: list[Certification] = Field(default_factory=list)
    additional_sections: list[AdditionalSection] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Metadata & quality models
# ---------------------------------------------------------------------------


class SectionConfidence(BaseModel):
    """Confidence score for a single section."""

    section: str
    score: float = Field(ge=0.0, le=1.0)
    level: ConfidenceLevel = ConfidenceLevel.MEDIUM
    notes: list[str] = Field(default_factory=list)


class CostTracking(BaseModel):
    """AI provider cost tracking."""

    provider: str | None = None
    model: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    estimated_cost_usd: float = 0.0


class ExtractionWarning(BaseModel):
    """A warning encountered during extraction."""

    code: str
    message: str
    section: str | None = None


class ExtractionMetadata(BaseModel):
    """Metadata about the extraction process."""

    source_filename: str
    page_count: int = 0
    method: ExtractionMethod = ExtractionMethod.TRADITIONAL
    provider: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    section_confidences: list[SectionConfidence] = Field(default_factory=list)
    cost: CostTracking | None = None
    warnings: list[ExtractionWarning] = Field(default_factory=list)


class ExtractionResult(BaseModel):
    """The complete result of a resume extraction."""

    metadata: ExtractionMetadata
    resume: ResumeData = Field(default_factory=ResumeData)
    raw_text: str | None = None
