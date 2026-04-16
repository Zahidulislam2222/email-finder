"""
EmailFinder — HTTP-based email discovery and verification tool.

Finds business emails from name + domain using web scraping, DNS validation,
Gravatar verification, GitHub commit search, and disposable domain detection.
No SMTP required. No paid API keys. Free and unlimited.
"""

__version__ = "1.0.0"
__author__ = "Zahidul Islam"

from email_finder.finder import EmailFinder
from email_finder.verifiers.syntax import is_valid_email

__all__ = ["EmailFinder", "is_valid_email"]
