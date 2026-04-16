"""Gravatar-based email verification.

Gravatar stores user avatars indexed by MD5 hash of email.
If a Gravatar exists for an email, the email is registered and actively used.
"""

import hashlib

from email_finder.utils.http import head_status


def check_gravatar(email: str) -> bool:
    """
    Check if an email has a Gravatar profile.

    Uses Gravatar's d=404 parameter: returns 404 if no avatar exists,
    200 if the email is registered. Requests a 1x1 pixel to minimize bandwidth.
    """
    email_hash = hashlib.md5(email.lower().strip().encode()).hexdigest()
    url = f"https://www.gravatar.com/avatar/{email_hash}?d=404&s=1"
    status = head_status(url)
    return status == 200
