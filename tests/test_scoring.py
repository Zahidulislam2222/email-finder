"""Tests for confidence scoring."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from email_finder.utils.scoring import score_email


def test_scraped_name_match():
    score = score_email("scraped_name_match")
    assert score == 85


def test_scraped_name_match_with_gravatar():
    score = score_email("scraped_name_match", has_gravatar=True)
    assert score == 99  # Capped at 99


def test_scraped_domain():
    score = score_email("scraped_domain")
    assert score == 65


def test_pattern_top():
    score = score_email("pattern_top")
    assert score == 45


def test_pattern_top_with_gravatar():
    score = score_email("pattern_top", has_gravatar=True)
    assert score == 65


def test_pattern_top_with_gravatar_and_github():
    score = score_email("pattern_top", has_gravatar=True, has_github=True)
    assert score == 75


def test_disposable_penalty():
    score = score_email("scraped_name_match", is_disposable=True)
    assert score == 35  # 85 - 50


def test_score_never_exceeds_99():
    score = score_email(
        "scraped_name_match",
        has_gravatar=True,
        has_github=True,
        name_match=True,
    )
    assert score <= 99


def test_score_never_below_zero():
    score = score_email("pattern_other", is_disposable=True)
    assert score >= 0


if __name__ == "__main__":
    test_scraped_name_match()
    test_scraped_name_match_with_gravatar()
    test_scraped_domain()
    test_pattern_top()
    test_pattern_top_with_gravatar()
    test_pattern_top_with_gravatar_and_github()
    test_disposable_penalty()
    test_score_never_exceeds_99()
    test_score_never_below_zero()
    print("All scoring tests passed.")
