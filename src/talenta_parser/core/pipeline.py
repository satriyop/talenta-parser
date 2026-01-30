"""Pipeline orchestration — the main entry point for parsing."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from talenta_parser.core.config import Settings
from talenta_parser.core.exceptions import PDFReadError, TalentaParserError
from talenta_parser.core.models import ExtractionMethod, ExtractionResult
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.extractors.ai_vision import AIVisionExtractor
from talenta_parser.extractors.hybrid import HybridExtractor
from talenta_parser.extractors.traditional import TraditionalExtractor
from talenta_parser.output.json_formatter import format_json
from talenta_parser.output.markdown_formatter import format_markdown
from talenta_parser.providers.factory import create_provider
from talenta_parser.qa.comparator import ComparisonResult, compare_results
from talenta_parser.qa.confidence import score_extraction
from talenta_parser.qa.report import QAReport, generate_qa_report


class OutputFormat(StrEnum):
    JSON = "json"
    MARKDOWN = "markdown"


@dataclass
class ParseOptions:
    """Options for the parse pipeline."""

    method: ExtractionMethod = ExtractionMethod.TRADITIONAL
    output_format: OutputFormat = OutputFormat.JSON
    provider: str = "openai"
    qa_report: bool = False
    include_metadata: bool = True
    verbose: bool = False


@dataclass
class ParseResult:
    """Result of a pipeline execution."""

    extraction: ExtractionResult
    formatted_output: str
    qa_report: QAReport | None = None
    comparison: ComparisonResult | None = None
    errors: list[str] = field(default_factory=list)


async def parse_pdf(
    source: bytes | str | Path,
    options: ParseOptions | None = None,
    settings: Settings | None = None,
) -> ParseResult:
    """Parse a PDF resume through the extraction pipeline.

    Args:
        source: PDF bytes, file path string, or Path object.
        options: Parse options (method, format, etc.).
        settings: Application settings (API keys, etc.).

    Returns:
        ParseResult with extraction data and formatted output.
    """
    opts = options or ParseOptions()
    cfg = settings or Settings()

    # Load PDF
    filename = "unknown.pdf"
    if isinstance(source, (str, Path)):
        path = Path(source)
        filename = path.name
        pdf = PDFDocument.from_path(path)
    elif isinstance(source, bytes):
        pdf = PDFDocument.from_bytes(source, filename)
    else:
        raise TalentaParserError(f"Invalid source type: {type(source)}")

    errors: list[str] = []
    comparison: ComparisonResult | None = None
    qa_report_obj: QAReport | None = None

    with pdf:
        # Select extractor based on method
        if opts.method == ExtractionMethod.TRADITIONAL:
            extractor = TraditionalExtractor()
            result = await extractor.extract(pdf, filename)

        elif opts.method == ExtractionMethod.AI_VISION:
            provider = create_provider(opts.provider, cfg)
            extractor = AIVisionExtractor(provider=provider, dpi=cfg.image_dpi)
            result = await extractor.extract(pdf, filename)

        elif opts.method == ExtractionMethod.HYBRID:
            provider = create_provider(opts.provider, cfg)
            hybrid = HybridExtractor(provider=provider, dpi=cfg.image_dpi)
            result = await hybrid.extract(pdf, filename)

            # Generate QA report if requested
            if opts.qa_report:
                trad = TraditionalExtractor()
                ai = AIVisionExtractor(provider=provider, dpi=cfg.image_dpi)
                trad_result, ai_result = await asyncio.gather(
                    trad.extract(pdf, filename),
                    ai.extract(pdf, filename),
                )
                trad_result = score_extraction(trad_result)
                ai_result = score_extraction(ai_result)
                comparison = compare_results(trad_result, ai_result)
                qa_report_obj = generate_qa_report(comparison)

        else:
            raise TalentaParserError(f"Unknown method: {opts.method}")

    # Score the result
    result = score_extraction(result)

    # Format output
    if opts.output_format == OutputFormat.JSON:
        formatted = format_json(result, include_metadata=opts.include_metadata)
    elif opts.output_format == OutputFormat.MARKDOWN:
        formatted = format_markdown(result, include_metadata=opts.include_metadata)
    else:
        formatted = format_json(result)

    return ParseResult(
        extraction=result,
        formatted_output=formatted,
        qa_report=qa_report_obj,
        comparison=comparison,
        errors=errors,
    )


async def parse_pdf_batch(
    paths: list[Path],
    options: ParseOptions | None = None,
    settings: Settings | None = None,
) -> list[ParseResult]:
    """Parse multiple PDFs sequentially."""
    results: list[ParseResult] = []
    for path in paths:
        try:
            result = await parse_pdf(path, options, settings)
            results.append(result)
        except (PDFReadError, TalentaParserError) as exc:
            results.append(
                ParseResult(
                    extraction=ExtractionResult(
                        metadata=__import__(
                            "talenta_parser.core.models", fromlist=["ExtractionMetadata"]
                        ).ExtractionMetadata(source_filename=path.name),
                    ),
                    formatted_output="",
                    errors=[str(exc)],
                )
            )
    return results
