"""Tests for email pattern generation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from email_finder.scrapers.patterns import generate_patterns, name_in_email


def test_standard_patterns():
    patterns = generate_patterns("Chris", "Lewis", "example.com")
    assert "chris@example.com" in patterns
    assert "chris.lewis@example.com" in patterns
    assert "c.lewis@example.com" in patterns
    assert "chrislewis@example.com" in patterns
    assert "clewis@example.com" in patterns
    assert "lewis@example.com" in patterns
    assert len(patterns) <= 8


def test_first_name_only():
    patterns = generate_patterns("Chris", "", "example.com")
    assert patterns == ["chris@example.com"]


def test_last_name_only():
    patterns = generate_patterns("", "Lewis", "example.com")
    assert patterns == ["lewis@example.com"]


def test_empty_names():
    patterns = generate_patterns("", "", "example.com")
    assert patterns == []


def test_name_in_email():
    assert name_in_email("chris@example.com", "Chris", "Lewis")
    assert name_in_email("lewis@example.com", "Chris", "Lewis")
    assert name_in_email("chris.lewis@example.com", "Chris", "Lewis")
    assert not name_in_email("info@example.com", "Chris", "Lewis")
    assert not name_in_email("hello@example.com", "Chris", "Lewis")


def test_case_insensitive():
    patterns = generate_patterns("CHRIS", "LEWIS", "example.com")
    assert all(p == p.lower() for p in patterns)


if __name__ == "__main__":
    test_standard_patterns()
    test_first_name_only()
    test_last_name_only()
    test_empty_names()
    test_name_in_email()
    test_case_insensitive()
    print("All pattern tests passed.")
