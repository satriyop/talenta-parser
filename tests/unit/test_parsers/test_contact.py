"""Tests for contact information extraction."""

from talenta_parser.parsers.contact import extract_contact


class TestExtractContact:
    def test_full_contact(self):
        text = """John Doe
john.doe@example.com | +1-555-0100 | linkedin.com/in/johndoe
San Francisco, CA"""
        contact = extract_contact(text)
        assert contact.name == "John Doe"
        assert contact.email == "john.doe@example.com"
        assert contact.phone is not None
        assert "555" in contact.phone
        assert contact.linkedin == "linkedin.com/in/johndoe"
        assert contact.location == "San Francisco, CA"

    def test_email_only(self):
        text = "alice@company.org"
        contact = extract_contact(text)
        assert contact.email == "alice@company.org"

    def test_github_url(self):
        text = """Jane Smith
jane@example.com | github.com/janesmith"""
        contact = extract_contact(text)
        assert contact.github == "github.com/janesmith"

    def test_website(self):
        text = """Bob Builder
bob@example.com
https://bobbuilder.dev"""
        contact = extract_contact(text)
        assert contact.website == "https://bobbuilder.dev"

    def test_no_contact_info(self):
        contact = extract_contact("")
        assert contact.name is None
        assert contact.email is None
        assert contact.phone is None

    def test_linkedin_with_https(self):
        text = "https://www.linkedin.com/in/johndoe"
        contact = extract_contact(text)
        assert contact.linkedin == "https://www.linkedin.com/in/johndoe"
