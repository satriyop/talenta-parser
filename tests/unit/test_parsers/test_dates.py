"""Tests for date parsing."""

from talenta_parser.parsers.dates import parse_date_range


class TestParseDateRange:
    def test_month_year_range(self):
        result = parse_date_range("Jan 2020 - Dec 2023")
        assert result.start_date == "2020-01"
        assert result.end_date == "2023-12"
        assert result.is_current is False

    def test_present_end(self):
        result = parse_date_range("Mar 2021 - Present")
        assert result.start_date == "2021-03"
        assert result.end_date is None
        assert result.is_current is True

    def test_year_only(self):
        result = parse_date_range("2019 - 2023")
        assert result.start_date == "2019"
        assert result.end_date == "2023"

    def test_full_month_names(self):
        result = parse_date_range("January 2020 - March 2022")
        assert result.start_date == "2020-01"
        assert result.end_date == "2022-03"

    def test_indonesian_present(self):
        result = parse_date_range("Jan 2020 - Sekarang")
        assert result.is_current is True
        assert result.end_date is None

    def test_em_dash_separator(self):
        result = parse_date_range("Jun 2018 — Nov 2020")
        assert result.start_date == "2018-06"
        assert result.end_date == "2020-11"

    def test_no_dates(self):
        result = parse_date_range("Some random text")
        assert result.start_date is None
        assert result.end_date is None
        assert result.is_current is False

    def test_current_indicator(self):
        result = parse_date_range("2020 - current")
        assert result.is_current is True
