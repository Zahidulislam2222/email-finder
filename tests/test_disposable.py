"""Tests for disposable email detection."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from email_finder.verifiers.disposable import is_disposable_domain, is_disposable_email


def test_disposable_domains():
    assert is_disposable_domain("mailinator.com")
    assert is_disposable_domain("guerrillamail.com")
    assert is_disposable_domain("yopmail.com")
    assert is_disposable_domain("tempmail.com")
    assert is_disposable_domain("throwaway.email")


def test_legit_domains():
    assert not is_disposable_domain("gmail.com")
    assert not is_disposable_domain("outlook.com")
    assert not is_disposable_domain("wholegraindigital.com")
    assert not is_disposable_domain("killerspots.com")
    assert not is_disposable_domain("geminiams.com")


def test_disposable_email():
    assert is_disposable_email("test@mailinator.com")
    assert is_disposable_email("fake@guerrillamail.com")
    assert not is_disposable_email("chris@example.com")
    assert not is_disposable_email("storm@killerspots.com")


def test_case_insensitive():
    assert is_disposable_domain("MAILINATOR.COM")
    assert is_disposable_domain("Yopmail.Com")


def test_invalid_input():
    assert not is_disposable_email("notanemail")
    assert not is_disposable_email("")


if __name__ == "__main__":
    test_disposable_domains()
    test_legit_domains()
    test_disposable_email()
    test_case_insensitive()
    test_invalid_input()
    print("All disposable tests passed.")
