"""Prompt templates for AI vision extraction."""

from __future__ import annotations

RESUME_EXTRACTION_PROMPT = """You are a precise resume parser. Analyze the attached resume document and extract ALL information into the following JSON structure.

IMPORTANT RULES:
1. Return ONLY valid JSON — no markdown, no explanation, no code blocks.
2. Use null for any field you cannot determine.
3. Normalize dates to "YYYY-MM" format (e.g., "2020-01"). If only year, use "YYYY".
4. For current positions, set is_current to true and end_date to null.
5. Categorize skills: technical (programming languages, frameworks), tools (software, platforms), soft (interpersonal), languages (spoken/written).
6. Extract ALL achievements as separate bullet points.
7. Be thorough — do not skip any section or detail.

JSON SCHEMA:
{
  "contact": {
    "name": "string | null",
    "email": "string | null",
    "phone": "string | null",
    "linkedin": "string | null",
    "github": "string | null",
    "website": "string | null",
    "location": "string | null"
  },
  "summary": "string | null",
  "experience": [
    {
      "company": "string | null",
      "title": "string | null",
      "location": "string | null",
      "start_date": "YYYY-MM | null",
      "end_date": "YYYY-MM | null",
      "is_current": false,
      "description": "string | null",
      "achievements": ["string"]
    }
  ],
  "education": [
    {
      "institution": "string | null",
      "degree": "string | null",
      "field_of_study": "string | null",
      "start_date": "YYYY-MM | null",
      "end_date": "YYYY-MM | null",
      "gpa": "string | null",
      "honors": ["string"]
    }
  ],
  "skills": {
    "technical": ["string"],
    "soft": ["string"],
    "tools": ["string"],
    "languages": ["string"],
    "other": ["string"]
  },
  "certifications": [
    {
      "name": "string | null",
      "issuer": "string | null",
      "date": "string | null"
    }
  ],
  "additional_sections": [
    {
      "title": "string",
      "items": ["string"]
    }
  ]
}

Return the JSON now:"""
