"""Email pattern generation from name + domain."""


MAX_PATTERNS = 8


def generate_patterns(first_name: str, last_name: str, domain: str) -> list[str]:
    """
    Generate common business email patterns from name + domain.

    Pattern priority (most common first):
        1. chris@domain.com         (firstname)
        2. chris.lewis@domain.com   (first.last)
        3. c.lewis@domain.com       (initial.last)
        4. chrislewis@domain.com    (firstlast)
        5. clevis@domain.com        (initiallast)
        6. lewis@domain.com         (lastname)
        7. chris_lewis@domain.com   (first_last)
        8. chris-lewis@domain.com   (first-last)
    """
    f = first_name.lower().strip()
    l = last_name.lower().strip()

    if not f and not l:
        return []
    if not l:
        return [f"{f}@{domain}"]
    if not f:
        return [f"{l}@{domain}"]

    patterns = [
        f"{f}@{domain}",
        f"{f}.{l}@{domain}",
        f"{f[0]}.{l}@{domain}",
        f"{f}{l}@{domain}",
        f"{f[0]}{l}@{domain}",
        f"{l}@{domain}",
        f"{f}_{l}@{domain}",
        f"{f}-{l}@{domain}",
    ]

    return patterns[:MAX_PATTERNS]


def name_in_email(email: str, first_name: str, last_name: str) -> bool:
    """Check if the person's name appears in the email local part."""
    local = email.split("@")[0].lower()
    f = first_name.lower().strip()
    l = last_name.lower().strip()
    return bool((f and f in local) or (l and l in local))
