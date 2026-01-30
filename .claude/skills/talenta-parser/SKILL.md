---
name: talenta-parser
description: Architecture, patterns, and development workflows for the talenta-parser PDF resume parser. Use when developing features, fixing bugs, adding new extractors/providers/parsers, modifying the pipeline, working with models, or understanding the codebase structure. Triggers on any work within the talenta-parser project.
---

# Talenta Parser Development

## Architecture

### Core Patterns

| Pattern | Location | Purpose |
|---------|----------|---------|
| Strategy | `extractors/` | `BaseExtractor` -> Traditional, AIVision, Hybrid |
| Adapter | `providers/` | `BaseAIProvider` -> OpenAI, Anthropic |
| Pipeline | `core/pipeline.py` | `parse_pdf()` chains: read -> extract -> score -> format |
| Factory | `providers/factory.py` | `create_provider(name, settings)` |

### Data Flow

```
PDF bytes -> PDFDocument (context manager)
  -> Extractor (strategy selected by ExtractionMethod enum)
    -> Traditional: PyMuPDF/pdfplumber -> raw text -> section detection -> parsers -> ResumeData
    -> AI Vision: pages -> PNG bytes -> AI provider -> structured JSON -> ResumeData
    -> Hybrid: asyncio.gather(traditional, ai_vision) -> merge by confidence -> ResumeData
  -> score_extraction() -> confidence heuristics
  -> format_json() or format_markdown()
```

### Key Invariants

1. **All resume fields Optional** — best-effort philosophy, never reject a PDF
2. **`bytes` as pipeline input** — `parse_pdf()` accepts `bytes | str | Path`, core is filesystem-agnostic
3. **Async extractors** — all implement `async extract(pdf, filename) -> ExtractionResult`
4. **Parsers are stateless pure functions** — `text -> structured data`, only used by traditional path
5. **`ResumeData` is canonical** — all extractors produce it, all formatters consume it

## Adding New Components

### New AI Provider

1. Create `src/talenta_parser/providers/new_provider.py`
2. Implement `BaseAIProvider`: `name` property, `async analyze_resume()`, `_cost_per_token()`
3. Add case to `providers/factory.py` `create_provider()`
4. Add config fields to `core/config.py` (`Settings`)
5. Add unit tests with mocked client

### New Parser

1. Create `src/talenta_parser/parsers/new_parser.py` — pure function, no state
2. Add `SectionType` to `parsers/sections.py` enum + regex pattern in `_SECTION_PATTERNS`
3. Wire into `extractors/traditional.py` `match/case` block
4. Add unit tests

### New Output Format

1. Create `src/talenta_parser/output/new_formatter.py` with `format_X(result, include_metadata) -> str`
2. Add to `OutputFormat` enum in `core/pipeline.py`
3. Wire into `parse_pdf()` format selection

## Critical Files

| File | Impact | Notes |
|------|--------|-------|
| `core/models.py` | **HIGH** — everything depends on it | Add fields carefully, all must be Optional |
| `core/pipeline.py` | **HIGH** — orchestrates everything | `parse_pdf()` is the main entry point |
| `extractors/hybrid.py` | **MEDIUM** — merge logic is nuanced | Contact prefers AI; skills use union; exp/edu by confidence |
| `providers/base.py` | **MEDIUM** — provider contract | `analyze_resume(pdf_bytes, page_images, prompt)` |
| `parsers/sections.py` | **MEDIUM** — section detection | Multilingual patterns (EN + ID), heading heuristics |
| `qa/confidence.py` | **LOW** — scoring weights | contact=0.2, experience=0.35, education=0.2, skills=0.25 |

## Gotchas

- **PyMuPDF import**: `import fitz`, not `import pymupdf`
- **Anthropic native PDF**: Sends raw PDF bytes, no image conversion needed. OpenAI requires base64 PNG.
- **PIL Image.format**: In-memory images from fitz have `.format = 'PNG'`. Check `.mode` for validation.
- **Empty sections**: `detect_sections("")` returns `[]`. Last section only appends if content non-empty.
- **Ruff B008**: Ignored — FastAPI uses function calls in defaults (`File()`, `Query()`, `Depends()`)
- **Ruff E501**: Ignored for `extractors/prompts.py` — AI prompts are intentionally long
- **Env vars**: All prefixed `TALENTA_` (e.g., `TALENTA_OPENAI_API_KEY`)

## Testing Patterns

- Test PDFs generated programmatically in `conftest.py` via fitz — no static fixtures
- Mock AI providers with `AsyncMock` — never call real APIs in unit tests
- `@pytest.mark.integration` for tests needing API keys
- `asyncio_mode = "auto"` — async tests auto-detected
- Always use `PDFDocument` context manager (`with` statement)

## Reference

For detailed model schemas and config options, see [references/models.md](references/models.md).
