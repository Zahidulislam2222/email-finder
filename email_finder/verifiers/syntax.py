"""Email syntax validation (RFC 5322 simplified)."""

import re

# Simplified RFC 5322 email regex
_EMAIL_RE = re.compile(
    r"^[a-zA-Z0-9]"
    r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]*"
    r"@"
    r"[a-zA-Z0-9]"
    r"(?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    r"(?:\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*"
    r"\.[a-zA-Z]{2,}$"
)


def is_valid_email(email: str) -> bool:
    """Check if email has valid syntax."""
    if not email or not isinstance(email, str):
        return False
    email = email.strip().lower()
    if len(email) < 6 or len(email) > 254:
        return False
    if ".." in email:
        return False
    return bool(_EMAIL_RE.match(email))


def normalize_email(email: str) -> str:
    """Normalize email to lowercase, stripped."""
    return email.strip().lower()
