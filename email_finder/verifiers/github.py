"""GitHub-based email verification.

Searches GitHub's public API for users with a matching email.
If found, the email is real and used in public git commits.
"""

import json

from email_finder.utils.http import get


def check_github(email: str) -> bool:
    """
    Check if an email appears in GitHub's user database.

    Uses the unauthenticated search API (rate limited: 10 requests/minute).
    Returns True if at least one GitHub user has this email publicly.
    """
    url = f"https://api.github.com/search/users?q={email}+in:email"
    body = get(url, delay=1.0)
    if not body:
        return False
    try:
        data = json.loads(body)
        return data.get("total_count", 0) > 0
    except (json.JSONDecodeError, KeyError):
        return False
