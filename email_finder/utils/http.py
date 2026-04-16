"""HTTP utilities for making safe, rate-limited requests."""

import socket
import time
import urllib.error
import urllib.request

DEFAULT_TIMEOUT = 15
DEFAULT_DELAY = 0.5
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

_last_request_time = 0.0


def _rate_limit(delay: float = DEFAULT_DELAY) -> None:
    """Enforce minimum delay between HTTP requests."""
    global _last_request_time
    now = time.time()
    elapsed = now - _last_request_time
    if elapsed < delay:
        time.sleep(delay - elapsed)
    _last_request_time = time.time()


def get(url: str, timeout: int = DEFAULT_TIMEOUT,
        delay: float = DEFAULT_DELAY) -> str | None:
    """GET request returning body text or None on any error."""
    _rate_limit(delay)
    headers = {"User-Agent": USER_AGENT}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read().decode("utf-8", errors="ignore")
    except Exception:
        return None


def head_status(url: str, timeout: int = DEFAULT_TIMEOUT,
                delay: float = DEFAULT_DELAY) -> int | None:
    """GET request returning HTTP status code or None on error."""
    _rate_limit(delay)
    headers = {"User-Agent": USER_AGENT}
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception:
        return None
