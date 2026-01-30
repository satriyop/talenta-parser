"""Tests for education parsing."""

from talenta_parser.parsers.education import parse_education


class TestParseEducation:
    def test_single_entry(self):
        text = """Bachelor of Science in Computer Science
Stanford University | 2013 - 2017 | GPA: 3.8"""
        entries = parse_education(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.degree is not None
        assert "Bachelor" in entry.degree
        assert entry.gpa == "3.8"

    def test_institution_detection(self):
        text = """Stanford University
Bachelor of Science in Computer Science
2013 - 2017"""
        entries = parse_education(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.institution is not None
        assert "Stanford" in entry.institution

    def test_empty_text(self):
        assert parse_education("") == []

    def test_multiple_entries(self):
        text = """M.S. Computer Science
MIT | 2018 - 2020

B.S. Computer Science
Stanford | 2014 - 2018"""
        entries = parse_education(text)
        assert len(entries) >= 2

    def test_honors_detection(self):
        text = """Bachelor of Arts, magna cum laude
Harvard University | 2015 - 2019"""
        entries = parse_education(text)
        assert len(entries) >= 1
        assert len(entries[0].honors) > 0
