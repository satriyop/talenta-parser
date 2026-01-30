"""Smoke tests for the CLI."""

from pathlib import Path

from typer.testing import CliRunner

from talenta_parser.cli import app

runner = CliRunner()


def test_help_exits_zero():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "talenta-parser" in result.output


def test_version_command():
    result = runner.invoke(app, ["version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_parse_help():
    result = runner.invoke(app, ["parse", "--help"])
    assert result.exit_code == 0
    assert "--method" in result.output
    assert "--format" in result.output
    assert "--provider" in result.output


def test_info_command(simple_resume_path: Path):
    result = runner.invoke(app, ["info", str(simple_resume_path)])
    assert result.exit_code == 0
    assert "Pages" in result.output


def test_parse_traditional(simple_resume_path: Path):
    result = runner.invoke(app, ["parse", str(simple_resume_path)])
    assert result.exit_code == 0
    assert "John Doe" in result.output


def test_parse_markdown(simple_resume_path: Path):
    result = runner.invoke(app, ["parse", str(simple_resume_path), "-f", "markdown"])
    assert result.exit_code == 0
    assert "# John Doe" in result.output


def test_parse_verbose(simple_resume_path: Path):
    result = runner.invoke(app, ["parse", str(simple_resume_path), "-v"])
    assert result.exit_code == 0
    assert "Confidence" in result.output


def test_parse_output_file(simple_resume_path: Path, tmp_path: Path):
    out = tmp_path / "result.json"
    result = runner.invoke(app, ["parse", str(simple_resume_path), "-o", str(out)])
    assert result.exit_code == 0
    assert out.exists()
    assert "John Doe" in out.read_text()


def test_parse_no_metadata(simple_resume_path: Path):
    result = runner.invoke(app, ["parse", str(simple_resume_path), "--no-metadata"])
    assert result.exit_code == 0
    assert "source_filename" not in result.output


def test_info_nonexistent():
    result = runner.invoke(app, ["info", "/nonexistent.pdf"])
    assert result.exit_code == 1


def test_batch_parse(simple_resume_path: Path):
    result = runner.invoke(app, ["parse", str(simple_resume_path.parent)])
    assert result.exit_code == 0
