"""CLI interface for talenta-parser."""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.panel import Panel

from talenta_parser import __version__
from talenta_parser.core.config import Settings
from talenta_parser.core.exceptions import TalentaParserError
from talenta_parser.core.models import ExtractionMethod
from talenta_parser.core.pdf_reader import PDFDocument
from talenta_parser.core.pipeline import OutputFormat, ParseOptions, parse_pdf, parse_pdf_batch
from talenta_parser.qa.report import format_qa_report_markdown

app = typer.Typer(
    name="talenta-parser",
    help="PDF resume parser with traditional, AI vision, and hybrid extraction.",
    no_args_is_help=True,
)
console = Console()


@app.command()
def parse(
    path: Annotated[str, typer.Argument(help="PDF file or directory to parse")],
    method: Annotated[
        ExtractionMethod, typer.Option("--method", "-m", help="Extraction method")
    ] = ExtractionMethod.TRADITIONAL,
    format: Annotated[
        OutputFormat, typer.Option("--format", "-f", help="Output format")
    ] = OutputFormat.JSON,
    provider: Annotated[
        str, typer.Option("--provider", "-p", help="AI provider (openai/anthropic)")
    ] = "openai",
    qa_report: Annotated[
        bool, typer.Option("--qa-report", help="Generate QA comparison report")
    ] = False,
    output: Annotated[
        str | None, typer.Option("--output", "-o", help="Write output to file")
    ] = None,
    verbose: Annotated[
        bool, typer.Option("--verbose", "-v", help="Verbose output")
    ] = False,
    no_metadata: Annotated[
        bool, typer.Option("--no-metadata", help="Exclude metadata from output")
    ] = False,
) -> None:
    """Parse a PDF resume into structured data."""
    p = Path(path)
    options = ParseOptions(
        method=method,
        output_format=format,
        provider=provider,
        qa_report=qa_report,
        include_metadata=not no_metadata,
        verbose=verbose,
    )
    settings = Settings()

    try:
        if p.is_dir():
            # Batch mode
            pdf_files = sorted(p.glob("*.pdf"))
            if not pdf_files:
                console.print(f"[red]No PDF files found in {path}[/red]")
                raise typer.Exit(1)

            console.print(f"[bold]Batch parsing {len(pdf_files)} files...[/bold]")
            results = asyncio.run(parse_pdf_batch(pdf_files, options, settings))

            for result in results:
                if result.errors:
                    console.print(f"[red]Error: {result.errors[0]}[/red]")
                else:
                    name = result.extraction.metadata.source_filename
                    conf = result.extraction.metadata.confidence
                    console.print(f"[green]✓[/green] {name} (confidence: {conf:.0%})")
                    if output:
                        out_path = Path(output) / f"{Path(name).stem}.{format.value}"
                        out_path.parent.mkdir(parents=True, exist_ok=True)
                        out_path.write_text(result.formatted_output)
                    elif verbose:
                        console.print(result.formatted_output)
        else:
            # Single file mode
            if verbose:
                console.print(f"[bold]Parsing:[/bold] {path}")
                console.print(f"  Method: {method.value}")
                console.print(f"  Format: {format.value}")
                if method != ExtractionMethod.TRADITIONAL:
                    console.print(f"  Provider: {provider}")

            result = asyncio.run(parse_pdf(p, options, settings))

            if result.errors:
                for err in result.errors:
                    console.print(f"[red]Error: {err}[/red]")
                raise typer.Exit(1)

            # Output formatted result
            if output:
                Path(output).write_text(result.formatted_output)
                console.print(f"[green]Written to {output}[/green]")
            else:
                console.print(result.formatted_output)

            # Show QA report if requested
            if result.qa_report:
                qa_md = format_qa_report_markdown(result.qa_report)
                console.print()
                console.print(Panel(qa_md, title="QA Report", border_style="cyan"))

            # Show metadata summary in verbose mode
            if verbose:
                meta = result.extraction.metadata
                console.print()
                console.print(f"[dim]Confidence: {meta.confidence:.0%}[/dim]")
                if meta.cost:
                    c = meta.cost
                    console.print(
                        f"[dim]Cost: ${c.estimated_cost_usd:.4f} "
                        f"({c.input_tokens} in + {c.output_tokens} out)[/dim]"
                    )
                if meta.warnings:
                    for w in meta.warnings:
                        console.print(f"[yellow]Warning: {w.message}[/yellow]")

    except TalentaParserError as exc:
        console.print(f"[red]Error: {exc}[/red]")
        raise typer.Exit(1) from exc


@app.command()
def info(
    path: Annotated[str, typer.Argument(help="PDF file to inspect")],
) -> None:
    """Show PDF metadata and page info."""
    try:
        with PDFDocument.from_path(path) as doc:
            console.print(f"[bold]File:[/bold] {path}")
            console.print(f"[bold]Pages:[/bold] {doc.page_count}")

            if doc.metadata:
                console.print("[bold]Metadata:[/bold]")
                for key, value in doc.metadata.items():
                    console.print(f"  {key}: {value}")

            for page in doc.pages:
                console.print(
                    f"  Page {page.page_number + 1}: "
                    f"{page.width:.0f}x{page.height:.0f} pt"
                )
    except TalentaParserError as exc:
        console.print(f"[red]Error: {exc}[/red]")
        raise typer.Exit(1) from exc


@app.command()
def version() -> None:
    """Show parser version."""
    console.print(f"talenta-parser {__version__}")
