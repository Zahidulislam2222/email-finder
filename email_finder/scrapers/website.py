"""Website email scraper — extracts emails from public web pages."""

import re
import time

from email_finder.utils.http import get

# Regex for standard email addresses
_EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

# Regex for obfuscated emails: name [at] domain [dot] com
_OBFUSCATED_RE = re.compile(
    r"[a-zA-Z0-9._%+\-]+\s*[\[\(]\s*at\s*[\]\)]\s*"
    r"[a-zA-Z0-9.\-]+\s*[\[\(]\s*dot\s*[\]\)]\s*[a-zA-Z]{2,}",
    re.IGNORECASE,
)

# Regex for mailto: links
_MAILTO_RE = re.compile(
    r"mailto:([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})"
)

# Domains to filter out (not real business emails)
_JUNK_DOMAINS = frozenset({
    "wixpress.com", "sentry.io", "cloudflare.com", "gravatar.com",
    "wordpress.org", "w3.org", "schema.org", "googleapis.com",
    "example.com", "test.com", "sentry-next.wixpress.com",
    "company.com",
})

# Local parts to filter out
_JUNK_LOCALS = frozenset({
    "noreply", "no-reply", "donotreply", "mailer-daemon",
    "postmaster", "webmaster", "abuse",
})

# File extensions that aren't emails
_JUNK_SUFFIXES = (".png", ".jpg", ".jpeg", ".svg", ".gif", ".webp", ".css", ".js")


def _clean_email(email: str) -> str | None:
    """Validate and clean a raw email match."""
    email = email.lower().strip().rstrip(".")

    if len(email) < 6 or len(email) > 254:
        return None

    local, _, domain = email.partition("@")
    if not domain:
        return None

    if domain in _JUNK_DOMAINS:
        return None
    if local in _JUNK_LOCALS:
        return None
    if any(email.endswith(s) for s in _JUNK_SUFFIXES):
        return None
    if "webpack" in email or "babel" in email or "polyfill" in email:
        return None

    return email


def scrape_page(url: str) -> list[str]:
    """Extract email addresses from a single URL."""
    html = get(url)
    if not html:
        return []

    raw_emails = []

    # Standard emails
    raw_emails.extend(_EMAIL_RE.findall(html))

    # Mailto links
    raw_emails.extend(_MAILTO_RE.findall(html))

    # Obfuscated emails
    for obf in _OBFUSCATED_RE.findall(html):
        cleaned = re.sub(r"\s*[\[\(]\s*at\s*[\]\)]\s*", "@", obf, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*[\[\(]\s*dot\s*[\]\)]\s*", ".", cleaned, flags=re.IGNORECASE)
        raw_emails.append(cleaned)

    # Clean and deduplicate
    seen = set()
    result = []
    for raw in raw_emails:
        clean = _clean_email(raw)
        if clean and clean not in seen:
            seen.add(clean)
            result.append(clean)

    return result


def scrape_website(domain: str) -> list[str]:
    """
    Scrape common pages on a domain for email addresses.

    Checks: homepage, about, team, contact, people, staff pages.
    Tries both with and without www prefix.
    """
    bases = [f"https://{domain}", f"https://www.{domain}"]
    paths = [
        "", "/about", "/about-us", "/about/", "/team", "/team/",
        "/our-team", "/our-team/", "/contact", "/contact-us",
        "/contact/", "/people", "/staff", "/connect",
    ]

    all_emails = []
    tested = set()

    for base in bases:
        for path in paths:
            url = base + path
            if url in tested:
                continue
            tested.add(url)

            emails = scrape_page(url)
            for e in emails:
                if e not in all_emails:
                    all_emails.append(e)

            time.sleep(0.5)  # Polite delay

    return all_emails
