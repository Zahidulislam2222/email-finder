"""DNS-based email verification: MX records, SPF, DMARC, provider detection."""

import dns.resolver

# Known email provider patterns
_PROVIDERS = {
    "google": ["google", "gmail", "googlemail"],
    "microsoft": ["outlook", "microsoft", "hotmail", "live.com"],
    "zoho": ["zoho"],
    "protonmail": ["proton", "protonmail"],
    "fastmail": ["fastmail"],
    "mimecast": ["mimecast"],
    "barracuda": ["barracuda"],
    "icloud": ["icloud", "apple"],
}


def get_mx_records(domain: str) -> list[str]:
    """Get all MX hosts for a domain, sorted by priority."""
    try:
        records = dns.resolver.resolve(domain, "MX")
        sorted_records = sorted(records, key=lambda r: r.preference)
        return [str(r.exchange).rstrip(".") for r in sorted_records]
    except Exception:
        return []


def get_primary_mx(domain: str) -> str | None:
    """Get the highest-priority MX host."""
    records = get_mx_records(domain)
    return records[0] if records else None


def domain_accepts_email(domain: str) -> bool:
    """Check if domain has MX records (can receive email)."""
    return len(get_mx_records(domain)) > 0


def detect_provider(domain: str) -> str:
    """Detect the email provider from MX records."""
    mx_hosts = get_mx_records(domain)
    mx_str = " ".join(mx_hosts).lower()

    for provider, patterns in _PROVIDERS.items():
        if any(p in mx_str for p in patterns):
            return provider
    return "self-hosted"


def get_spf_record(domain: str) -> str | None:
    """Get SPF (TXT) record for a domain."""
    try:
        records = dns.resolver.resolve(domain, "TXT")
        for r in records:
            txt = str(r).strip('"')
            if txt.startswith("v=spf1"):
                return txt
    except Exception:
        pass
    return None


def get_dmarc_record(domain: str) -> str | None:
    """Get DMARC record for a domain."""
    try:
        records = dns.resolver.resolve(f"_dmarc.{domain}", "TXT")
        for r in records:
            txt = str(r).strip('"')
            if txt.startswith("v=DMARC1"):
                return txt
    except Exception:
        pass
    return None


def get_domain_info(domain: str) -> dict:
    """Get comprehensive DNS email info for a domain."""
    mx_records = get_mx_records(domain)
    return {
        "domain": domain,
        "has_mx": len(mx_records) > 0,
        "mx_records": mx_records,
        "provider": detect_provider(domain),
        "spf": get_spf_record(domain),
        "dmarc": get_dmarc_record(domain),
    }
