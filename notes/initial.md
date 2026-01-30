# What was built
  ┌────────────┬───────┬─────────────────────────────────────────────────────────────────────┐
  │   Layer    │ Files │                           Key Components                            │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Core       │ 5     │ Pydantic models, config, exceptions, PDF reader, pipeline           │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Parsers    │ 7     │ Sections, contact, dates, skills, experience, education, additional │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Extractors │ 5     │ Base (Strategy), traditional, AI vision, hybrid, prompts            │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Providers  │ 4     │ Base (Adapter), OpenAI, Anthropic, factory                          │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Output     │ 2     │ JSON formatter, Markdown formatter                                  │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ QA         │ 3     │ Confidence scoring, comparator, report                              │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ CLI        │ 2     │ Typer commands, __main__                                            │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ API        │ 4     │ FastAPI routes, schemas, job store, dependencies                    │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Infra      │ 3     │ Dockerfile, docker-compose, GitHub Actions CI                       │
  ├────────────┼───────┼─────────────────────────────────────────────────────────────────────┤
  │ Tests      │ 28    │ Unit + integration across all modules                               │
  └────────────┴───────┴─────────────────────────────────────────────────────────────────────┘
  Usage

  ## Traditional extraction (default)
  uv run talenta-parser parse resume.pdf

  ## Markdown output
  uv run talenta-parser parse resume.pdf -f markdown

  ## AI vision (requires API key)
  TALENTA_OPENAI_API_KEY=sk-... uv run talenta-parser parse resume.pdf --method ai_vision

  ## Hybrid (both methods merged)
  TALENTA_ANTHROPIC_API_KEY=sk-... uv run talenta-parser parse resume.pdf --method hybrid --qa-report

  ## API server
  uv run uvicorn talenta_parser.main:app
  ## POST /api/v1/parse with PDF file


## Insight

  ★ Insight ─────────────────────────────────────
  - bytes as pipeline input enables clean separation: CLI reads files, API reads uploads, core is filesystem-agnostic and fully testable with generated PDFs in conftest.py
  - Anthropic's native PDF support means no image conversion is needed for Claude — the provider sends raw PDF bytes directly, while OpenAI still needs base64 page images
  - Strategy + Provider patterns make it trivial to add new extraction methods or AI providers — implement the ABC, register in factory
  ─────────────────────────────────────────────────