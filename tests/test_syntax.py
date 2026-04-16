"""Tests for email syntax validation."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from email_finder.verifiers.syntax import is_valid_email, normalize_email


def test_valid_emails():
    assert is_valid_email("chris@example.com")
    assert is_valid_email("chris.lewis@example.com")
    assert is_valid_email("c.lewis@example.co.uk")
    assert is_valid_email("chris+tag@example.com")
    assert is_valid_email("chris_lewis@example.com")
    assert is_valid_email("chris-lewis@example.com")


def test_invalid_emails():
    assert not is_valid_email("")
    assert not is_valid_email(None)
    assert not is_valid_email("chris")
    assert not is_valid_email("chris@")
    assert not is_valid_email("@example.com")
    assert not is_valid_email("chris@.com")
    assert not is_valid_email("chris@example")
    assert not is_valid_email("chris..lewis@example.com")
    assert not is_valid_email("a" * 255 + "@example.com")


def test_normalize():
    assert normalize_email("  Chris@Example.COM  ") == "chris@example.com"
    assert normalize_email("TEST@DOMAIN.COM") == "test@domain.com"


if __name__ == "__main__":
    test_valid_emails()
    test_invalid_emails()
    test_normalize()
    print("All syntax tests passed.")
