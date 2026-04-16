"""Confidence scoring for email candidates."""


def score_email(
    method: str,
    has_gravatar: bool = False,
    has_github: bool = False,
    name_match: bool = False,
    is_disposable: bool = False,
) -> int:
    """
    Calculate confidence score (0-99) for a found email.

    Scoring breakdown:
        Base (by method):
            scraped_name_match:  85  (found on website + matches person name)
            scraped_domain:      65  (found on website, right domain)
            pattern_top:         45  (firstname@domain, most common pattern)
            pattern_other:       35  (less common patterns)

        Bonuses:
            Gravatar exists:    +20  (email is registered and used)
            GitHub exists:      +10  (email used in git commits)
            Name in local part: +5   (email contains person's name)

        Penalties:
            Disposable domain:  -50  (temp email, not a real business)
    """
    base_scores = {
        "scraped_name_match": 85,
        "scraped_domain": 65,
        "pattern_top": 45,
        "pattern_other": 35,
    }

    score = base_scores.get(method, 30)

    if has_gravatar:
        score += 20
    if has_github:
        score += 10
    if name_match and method not in ("scraped_name_match",):
        score += 5
    if is_disposable:
        score -= 50

    return max(0, min(99, score))
