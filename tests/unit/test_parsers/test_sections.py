"""Tests for section detection."""

from talenta_parser.parsers.sections import SectionType, detect_sections


class TestDetectSections:
    def test_basic_sections(self):
        text = """John Doe
john@example.com

EXPERIENCE
Senior Engineer at Acme Corp
Led team of 5

EDUCATION
BS Computer Science, MIT

SKILLS
Python, Go, Docker"""
        sections = detect_sections(text)
        types = [s.section_type for s in sections]
        assert SectionType.CONTACT in types
        assert SectionType.EXPERIENCE in types
        assert SectionType.EDUCATION in types
        assert SectionType.SKILLS in types

    def test_contact_is_first(self):
        text = """John Doe
john@example.com

EXPERIENCE
Some work"""
        sections = detect_sections(text)
        assert sections[0].section_type == SectionType.CONTACT

    def test_section_content(self):
        text = """Name
SKILLS
Python, Go, Rust"""
        sections = detect_sections(text)
        skills = [s for s in sections if s.section_type == SectionType.SKILLS]
        assert len(skills) == 1
        assert "Python" in skills[0].content

    def test_indonesian_headers(self):
        text = """Nama Lengkap
email@test.com

PENGALAMAN KERJA
Engineer di Tokopedia

PENDIDIKAN
S1 Teknik Informatika"""
        sections = detect_sections(text)
        types = [s.section_type for s in sections]
        assert SectionType.EXPERIENCE in types
        assert SectionType.EDUCATION in types

    def test_empty_text(self):
        sections = detect_sections("")
        assert len(sections) == 0

    def test_no_headings(self):
        text = "Just some text\nwith no headings"
        sections = detect_sections(text)
        # Should be treated as contact section
        assert len(sections) == 1
        assert sections[0].section_type == SectionType.CONTACT
