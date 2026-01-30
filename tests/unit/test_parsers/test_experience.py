"""Tests for experience parsing."""

from talenta_parser.parsers.experience import parse_experience


class TestParseExperience:
    def test_single_entry_with_bullets(self):
        text = """Senior Software Engineer
Acme Corp | San Francisco, CA | Jan 2020 - Present
- Led development of microservices platform
- Reduced API latency by 40%
- Mentored team of 5 junior developers"""
        entries = parse_experience(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.title == "Senior Software Engineer"
        assert entry.is_current is True
        assert len(entry.achievements) >= 2

    def test_multiple_entries(self):
        text = """Senior Engineer
BigCo | 2021 - Present
- Led team

Software Engineer
StartupXYZ | 2018 - 2021
- Built APIs"""
        entries = parse_experience(text)
        assert len(entries) >= 2

    def test_empty_text(self):
        assert parse_experience("") == []

    def test_entry_with_at_pattern(self):
        text = """Staff Engineer at MegaCorp
Jan 2022 - Present
- Architected new platform"""
        entries = parse_experience(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.title == "Staff Engineer"
        assert entry.company == "MegaCorp"

    def test_date_extraction(self):
        text = """Developer
TechCo | Mar 2019 - Dec 2022
- Developed features"""
        entries = parse_experience(text)
        assert len(entries) >= 1
        entry = entries[0]
        assert entry.start_date == "2019-03"
        assert entry.end_date == "2022-12"
        assert entry.is_current is False
