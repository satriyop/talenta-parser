# Talenta Parser — Development Guide

## Overview

PDF resume parser with three extraction strategies: traditional (text), AI vision, and hybrid (merge both). Outputs JSON or Markdown. CLI-first with FastAPI REST API.

## Quick Commands

```bash
uv sync --all-extras          # Install all deps
uv run pytest                 # Run unit tests
uv run pytest -m integration  # Run integration tests (needs API keys)
uv run ruff check src/ tests/ # Lint
uv run mypy src/              # Type check
uv run talenta-parser parse tests/fixtures/simple_resume.pdf
uv run uvicorn talenta_parser.main:app  # Start API
```

## Architecture

### Design Patterns

| Pattern | Location | Purpose |
|---------|----------|---------|
| Strategy | `extractors/` | Traditional, AI Vision, Hybrid extraction |
| Adapter | `providers/` | Swap AI backends (OpenAI, Anthropic) |
| Pipeline | `core/pipeline.py` | Chain: read -> extract -> score -> format |
| Factory | `providers/factory.py` | Create provider from config string |

### Data Flow

```
PDF bytes -> PDFDocument (reader)
  -> Extractor (strategy)
    -> Traditional: PyMuPDF/pdfplumber -> raw text -> Parsers -> ResumeData
    -> AI Vision: pages -> PNG images -> AI provider -> ResumeData
    -> Hybrid: run both concurrently, merge by confidence
  -> score_extraction() -> confidence scoring
  -> Output formatter (JSON | Markdown)
```

### Key Files

| File | Role |
|------|------|
| `core/models.py` | THE canonical models — `ResumeData`, `ExtractionResult`. Touch with care. |
| `core/pipeline.py` | Main entry point `parse_pdf()`. Routes to extractors, scores, formats. |
| `core/pdf_reader.py` | `PDFDocument` context manager. `from_bytes()` / `from_path()`. |
| `extractors/traditional.py` | Text extraction + section parsing dispatch via `match/case`. |
| `extractors/ai_vision.py` | Converts pages to PNG, sends to AI provider. |
| `extractors/hybrid.py` | Runs both concurrently, merges by confidence per field. |
| `providers/base.py` | `BaseAIProvider` ABC — implement `analyze_resume()`. |
| `parsers/sections.py` | Section detection with multilingual patterns (EN + ID). |
| `qa/confidence.py` | Heuristic confidence scoring (contact=0.2, exp=0.35, edu=0.2, skills=0.25). |

## Coding Conventions

### All Fields Optional (Best-Effort Philosophy)

Never reject a PDF. All resume fields are `Optional`. Collect warnings, flag low confidence, return what you have.

```python
# RIGHT: all Optional
class ContactInfo(BaseModel):
    name: str | None = None
    email: str | None = None

# WRONG: required fields that reject input
class ContactInfo(BaseModel):
    name: str  # Will crash on missing data
```

### bytes as Pipeline Input

Core is filesystem-agnostic. CLI reads file to bytes/Path, API reads upload. `parse_pdf()` accepts `bytes | str | Path`.

### Async Extractors

All extractors are async. CLI wraps with `asyncio.run()`. FastAPI uses `await` natively. The `BaseExtractor` ABC defines:
```python
async def extract(self, pdf: PDFDocument, filename: str) -> ExtractionResult
```

### Parsers Are Stateless Functions

Parsers under `parsers/` are pure functions: `text -> structured data`. Only used by the traditional extractor. AI path gets structured data directly from the model.

### Pydantic v2 Models

Use `str | None` syntax (not `Optional[str]`). Use `Field(default_factory=list)` for mutable defaults. All models in `core/models.py`.

### Type Annotations

mypy strict mode is enabled. All functions need return types. Use `from __future__ import annotations` in every file.

## Environment Variables

All prefixed with `TALENTA_`:

| Variable | Default | Purpose |
|----------|---------|---------|
| `TALENTA_OPENAI_API_KEY` | `""` | OpenAI API key |
| `TALENTA_ANTHROPIC_API_KEY` | `""` | Anthropic API key |
| `TALENTA_DEFAULT_METHOD` | `traditional` | Default extraction method |
| `TALENTA_DEFAULT_PROVIDER` | `openai` | Default AI provider |
| `TALENTA_OPENAI_MODEL` | `gpt-4o` | OpenAI model name |
| `TALENTA_ANTHROPIC_MODEL` | `claude-sonnet-4-20250514` | Anthropic model name |
| `TALENTA_CONFIDENCE_THRESHOLD` | `0.6` | Minimum confidence score |
| `TALENTA_IMAGE_DPI` | `200` | PDF-to-image DPI |

## Testing

### Fixtures

Test PDFs are generated programmatically in `tests/conftest.py` using PyMuPDF (fitz). No static PDF fixtures needed. Session-scoped fixture auto-creates them.

Key fixtures: `simple_resume_path`, `two_page_resume_path`, `simple_resume_bytes`, `corrupt_pdf_bytes`.

### Test Organization

```
tests/
  unit/
    test_models.py, test_config.py
    test_parsers/        # Pure function tests
    test_extractors/     # Mocked provider tests
    test_providers/      # Mocked client tests
    test_output/         # Formatter tests
    test_qa/             # Confidence/comparator tests
    test_api/            # httpx AsyncClient tests
  integration/
    test_traditional_pipeline.py  # End-to-end with real PDFs
    test_ai_vision_live.py        # Real API calls (needs keys)
    test_cli.py                   # CLI subprocess tests
```

### Patterns

- Mock AI providers with `unittest.mock.AsyncMock` — never call real APIs in unit tests
- Use `@pytest.mark.integration` for tests needing API keys
- `pytest-asyncio` with `asyncio_mode = "auto"` — all async tests auto-detected
- Use `PDFDocument.from_path()` context manager in tests

## Known Gotchas

1. **PyMuPDF import**: Import as `import fitz`, not `import pymupdf`. The package is `pymupdf` but module is `fitz`.

2. **PIL Image.format**: In-memory images from `fitz` have `.format = 'PNG'` (not `None`). Check `.mode` instead for validation.

3. **pdfplumber context manager**: Must close documents. `PDFDocument` handles this via `__enter__`/`__exit__`.

4. **Empty text sections**: `detect_sections("")` should return `[]`. The last section only appends if content is non-empty.

5. **FastAPI B008 lint**: Ruff B008 is ignored — FastAPI uses function calls in defaults (`File()`, `Query()`, `Depends()`).

6. **Prompts line length**: `extractors/prompts.py` has E501 ignored — AI prompts are intentionally long strings.

7. **Anthropic native PDF**: Anthropic Claude supports native PDF bytes (no image conversion needed). OpenAI requires base64 PNG images.

8. **Hybrid merge strategy**: Contact prefers AI. Skills use union. Experience/education by confidence score. Summary prefers AI.

9. **Cost tracking**: Token counts come from provider response headers/usage fields. `estimate_cost()` uses per-token rate tables.

10. **Section detection**: Headings detected by: all-uppercase (3+ chars), known pattern match, or colon-terminated. Max 60 chars.

## Adding a New AI Provider

1. Create `providers/new_provider.py` implementing `BaseAIProvider`
2. Implement `analyze_resume()`, `name` property, `_cost_per_token()`
3. Register in `providers/factory.py` `create_provider()` match/case
4. Add config fields to `core/config.py` Settings
5. Add tests in `tests/unit/test_providers/`

## Adding a New Parser

1. Create `parsers/new_parser.py` with pure function signature
2. Add section type to `parsers/sections.py` `SectionType` enum and `_SECTION_PATTERNS`
3. Wire into `extractors/traditional.py` `match/case` block
4. Add tests in `tests/unit/test_parsers/`

## Ruff Configuration

```
select = ["E", "F", "I", "N", "W", "UP", "B", "SIM"]
ignore = ["B008"]  # FastAPI defaults
per-file-ignores: prompts.py = ["E501"]
```
