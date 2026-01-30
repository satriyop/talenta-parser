# Talenta Parser — Model & Config Reference

## ResumeData Schema

```python
ResumeData(
    contact=ContactInfo(name, email, phone, linkedin, github, website, location),
    summary: str | None,
    experience: list[ExperienceEntry(company, title, location, start_date, end_date, is_current, description, achievements)],
    education: list[EducationEntry(institution, degree, field_of_study, start_date, end_date, gpa, honors)],
    skills=Skills(technical, soft, tools, languages, other),  # all list[str]
    certifications: list[Certification(name, issuer, date)],
    additional_sections: list[AdditionalSection(title, items)],
)
```

All leaf fields are `str | None` or `list[str]` with empty defaults. Every field is Optional.

## ExtractionResult Schema

```python
ExtractionResult(
    metadata=ExtractionMetadata(
        source_filename: str,
        page_count: int,
        method: ExtractionMethod,       # traditional | ai_vision | hybrid
        provider: str | None,           # openai | anthropic | None
        started_at: datetime | None,
        completed_at: datetime | None,
        confidence: float,              # 0.0-1.0
        section_confidences: list[SectionConfidence(section, score, level, notes)],
        cost: CostTracking | None,      # provider, model, input_tokens, output_tokens, estimated_cost_usd
        warnings: list[ExtractionWarning(code, message, section)],
    ),
    resume=ResumeData,
    raw_text: str | None,               # Only from traditional extraction
)
```

## Settings (env vars, TALENTA_ prefix)

| Field | Type | Default | Env Var |
|-------|------|---------|---------|
| openai_api_key | str | "" | TALENTA_OPENAI_API_KEY |
| anthropic_api_key | str | "" | TALENTA_ANTHROPIC_API_KEY |
| default_method | ExtractionMethod | traditional | TALENTA_DEFAULT_METHOD |
| default_provider | str | openai | TALENTA_DEFAULT_PROVIDER |
| openai_model | str | gpt-4o | TALENTA_OPENAI_MODEL |
| anthropic_model | str | claude-sonnet-4-20250514 | TALENTA_ANTHROPIC_MODEL |
| confidence_threshold | float | 0.6 | TALENTA_CONFIDENCE_THRESHOLD |
| enable_cost_tracking | bool | True | TALENTA_ENABLE_COST_TRACKING |
| image_dpi | int | 200 | TALENTA_IMAGE_DPI |
| api_host | str | 0.0.0.0 | TALENTA_API_HOST |
| api_port | int | 8000 | TALENTA_API_PORT |

## SectionType Enum (sections.py)

contact, summary, experience, education, skills, certifications, projects, awards, publications, volunteer, languages, interests, references, unknown

Each has multilingual regex patterns (English + Indonesian).

## Confidence Weights (qa/confidence.py)

| Section | Weight | Scoring Heuristic |
|---------|--------|-------------------|
| contact | 0.20 | Has name? email? phone? |
| experience | 0.35 | Entry count, has dates/titles? |
| education | 0.20 | Entry count, has institution/degree? |
| skills | 0.25 | Non-empty categories? |

## Hybrid Merge Strategy (extractors/hybrid.py)

| Field | Strategy | Rationale |
|-------|----------|-----------|
| contact | Prefer AI, fallback traditional | AI better at structured extraction |
| summary | Prefer AI | AI better at context understanding |
| experience | Higher confidence score | Both valid approaches |
| education | Higher confidence score | Both valid approaches |
| skills | Union (deduplicated) | Both catch different skills |
| certifications | Whichever has more | Coverage > precision |
| additional | Prefer AI, fallback traditional | AI catches more sections |

## API Routes (api/routes.py)

| Method | Path | Purpose |
|--------|------|---------|
| POST | /api/v1/parse | Sync parse, returns result |
| POST | /api/v1/parse/async | Async parse, returns job_id |
| GET | /api/v1/parse/{job_id}/status | Job status |
| GET | /api/v1/parse/{job_id}/result | Job result |
| GET | /api/v1/parse/{job_id}/qa-report | QA comparison report |
| GET | /health | Health check |
