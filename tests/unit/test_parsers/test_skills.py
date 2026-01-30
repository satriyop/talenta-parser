"""Tests for skills extraction."""

from talenta_parser.parsers.skills import extract_skills


class TestExtractSkills:
    def test_labeled_skills(self):
        text = """Technical: Python, TypeScript, Go, Rust
Tools: Docker, Kubernetes, AWS, Git
Languages: English (native), Spanish (conversational)"""
        skills = extract_skills(text)
        assert "Python" in skills.technical
        assert "Docker" in skills.tools
        assert "English (native)" in skills.languages

    def test_unlabeled_skills(self):
        text = "Python, Go, Docker, AWS"
        skills = extract_skills(text)
        assert len(skills.other) == 4
        assert "Python" in skills.other

    def test_mixed_format(self):
        text = """Programming: Python, Java
Docker, AWS, Git"""
        skills = extract_skills(text)
        assert len(skills.technical) == 2
        assert len(skills.other) == 3

    def test_empty_text(self):
        skills = extract_skills("")
        assert skills.technical == []
        assert skills.tools == []
        assert skills.other == []

    def test_soft_skills(self):
        text = "Soft Skills: Leadership, Communication, Problem Solving"
        skills = extract_skills(text)
        assert "Leadership" in skills.soft
