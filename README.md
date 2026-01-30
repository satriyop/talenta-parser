# talenta-parser

PDF resume parser with traditional text extraction, AI vision extraction, and hybrid merging. Outputs structured JSON and Markdown.

## Install

```bash
uv sync --all-extras
```

## Usage

```bash
# Parse a resume (traditional extraction, JSON output)
talenta-parser parse resume.pdf

# AI vision extraction
talenta-parser parse resume.pdf --method ai_vision --provider openai

# Hybrid (both methods, merged by confidence)
talenta-parser parse resume.pdf --method hybrid --qa-report

# Markdown output
talenta-parser parse resume.pdf -f markdown

# PDF info
talenta-parser info resume.pdf
```

## Development

```bash
uv run pytest
uv run ruff check src/ tests/
uv run mypy src/
```
