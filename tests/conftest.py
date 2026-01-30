"""Shared test fixtures."""

from pathlib import Path

import fitz
import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def _create_simple_resume_pdf() -> bytes:
    """Generate a simple 1-page resume PDF for testing."""
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)  # US Letter

    # Header
    page.insert_text((72, 72), "John Doe", fontsize=20, fontname="helv")
    page.insert_text((72, 95), "john.doe@example.com | +1-555-0100 | linkedin.com/in/johndoe",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 108), "San Francisco, CA", fontsize=10, fontname="helv")

    # Summary
    page.insert_text((72, 140), "SUMMARY", fontsize=14, fontname="hebo")
    page.insert_text(
        (72, 158),
        "Experienced software engineer with 8+ years in full-stack development.",
        fontsize=10, fontname="helv",
    )

    # Experience
    page.insert_text((72, 190), "EXPERIENCE", fontsize=14, fontname="hebo")
    page.insert_text((72, 210), "Senior Software Engineer", fontsize=11, fontname="hebo")
    page.insert_text((72, 225), "Acme Corp | San Francisco, CA | Jan 2020 - Present",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 242), "- Led development of microservices platform",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 256), "- Reduced API latency by 40%",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 270), "- Mentored team of 5 junior developers",
                     fontsize=10, fontname="helv")

    page.insert_text((72, 295), "Software Engineer", fontsize=11, fontname="hebo")
    page.insert_text((72, 310), "StartupXYZ | Remote | Mar 2017 - Dec 2019",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 327), "- Built REST API serving 10M requests/day",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 341), "- Implemented CI/CD pipeline with 95% test coverage",
                     fontsize=10, fontname="helv")

    # Education
    page.insert_text((72, 375), "EDUCATION", fontsize=14, fontname="hebo")
    page.insert_text((72, 395), "Bachelor of Science in Computer Science",
                     fontsize=11, fontname="hebo")
    page.insert_text((72, 410), "Stanford University | 2013 - 2017 | GPA: 3.8",
                     fontsize=10, fontname="helv")

    # Skills
    page.insert_text((72, 445), "SKILLS", fontsize=14, fontname="hebo")
    page.insert_text((72, 463), "Technical: Python, TypeScript, Go, Rust, PostgreSQL, Redis",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 477), "Tools: Docker, Kubernetes, AWS, Git, Jenkins",
                     fontsize=10, fontname="helv")
    page.insert_text((72, 491), "Languages: English (native), Spanish (conversational)",
                     fontsize=10, fontname="helv")

    data = doc.tobytes()
    doc.close()
    return data


def _create_two_page_resume_pdf() -> bytes:
    """Generate a 2-page resume PDF for testing."""
    doc = fitz.open()

    # Page 1
    p1 = doc.new_page(width=612, height=792)
    p1.insert_text((72, 72), "Jane Smith", fontsize=20, fontname="helv")
    p1.insert_text((72, 95), "jane.smith@example.com | github.com/janesmith",
                   fontsize=10, fontname="helv")
    p1.insert_text((72, 130), "EXPERIENCE", fontsize=14, fontname="hebo")
    p1.insert_text((72, 150), "Principal Engineer at MegaCorp | 2021 - Present",
                   fontsize=10, fontname="helv")

    # Page 2
    p2 = doc.new_page(width=612, height=792)
    p2.insert_text((72, 72), "EDUCATION", fontsize=14, fontname="hebo")
    p2.insert_text((72, 92), "M.S. Computer Science, MIT | 2018 - 2020",
                   fontsize=10, fontname="helv")
    p2.insert_text((72, 130), "CERTIFICATIONS", fontsize=14, fontname="hebo")
    p2.insert_text((72, 150), "AWS Solutions Architect Professional",
                   fontsize=10, fontname="helv")

    data = doc.tobytes()
    doc.close()
    return data


@pytest.fixture(scope="session", autouse=True)
def create_test_fixtures():
    """Write test PDF fixtures to disk (once per session)."""
    FIXTURES_DIR.mkdir(exist_ok=True)

    simple = FIXTURES_DIR / "simple_resume.pdf"
    if not simple.exists():
        simple.write_bytes(_create_simple_resume_pdf())

    two_page = FIXTURES_DIR / "two_page_resume.pdf"
    if not two_page.exists():
        two_page.write_bytes(_create_two_page_resume_pdf())


@pytest.fixture
def simple_resume_path() -> Path:
    return FIXTURES_DIR / "simple_resume.pdf"


@pytest.fixture
def two_page_resume_path() -> Path:
    return FIXTURES_DIR / "two_page_resume.pdf"


@pytest.fixture
def simple_resume_bytes() -> bytes:
    return (FIXTURES_DIR / "simple_resume.pdf").read_bytes()


@pytest.fixture
def corrupt_pdf_bytes() -> bytes:
    return b"not a real pdf file"
