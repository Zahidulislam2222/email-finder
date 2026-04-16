"""
Core email finder — waterfall discovery and verification pipeline.

Pipeline:
    1. DNS/MX validation (is domain real?)
    2. Web scraping (any emails on their website?)
    3. Pattern generation (likely email formats)
    4. Multi-signal verification (Gravatar, GitHub, disposable check)
    5. Confidence scoring and ranking
"""

from email_finder.scrapers.patterns import generate_patterns, name_in_email
from email_finder.scrapers.website import scrape_website
from email_finder.utils.scoring import score_email
from email_finder.verifiers.disposable import is_disposable_email
from email_finder.verifiers.dns_check import (
    detect_provider,
    domain_accepts_email,
    get_domain_info,
    get_primary_mx,
)
from email_finder.verifiers.github import check_github
from email_finder.verifiers.gravatar import check_gravatar
from email_finder.verifiers.syntax import is_valid_email


class EmailFinder:
    """
    HTTP-based email discovery and verification.

    Usage:
        finder = EmailFinder()
        result = finder.find("Chris", "Lewis", "wholegraindigital.com")
        print(result["email"], result["confidence"])
    """

    def __init__(self, verbose: bool = False):
        self.verbose = verbose

    def _log(self, msg: str) -> None:
        if self.verbose:
            print(msg)

    def find(self, first_name: str, last_name: str, domain: str) -> dict:
        """
        Find the most likely email for a person at a company.

        Returns dict with: name, domain, email, method, confidence, details
        """
        result = {
            "name": f"{first_name} {last_name}".strip(),
            "domain": domain,
            "email": None,
            "method": None,
            "confidence": 0,
            "details": {},
        }

        self._log(f"\n{'='*60}")
        self._log(f"Finding email for: {first_name} {last_name} @ {domain}")
        self._log(f"{'='*60}")

        # --- Step 1: DNS validation ---
        self._log("\n[1/5] Checking DNS records...")
        domain_info = get_domain_info(domain)
        result["details"]["dns"] = domain_info

        if not domain_info["has_mx"]:
            self._log("  ERROR: No MX record. Domain cannot receive email.")
            return result

        self._log(f"  MX: {domain_info['mx_records'][0]}")
        self._log(f"  Provider: {domain_info['provider']}")
        if domain_info["spf"]:
            self._log(f"  SPF: {domain_info['spf'][:60]}...")
        if domain_info["dmarc"]:
            self._log(f"  DMARC: {domain_info['dmarc'][:60]}...")

        # --- Step 2: Scrape website ---
        self._log("\n[2/5] Scraping website for visible emails...")
        scraped = scrape_website(domain)
        result["details"]["scraped_emails"] = scraped

        if scraped:
            self._log(f"  Found {len(scraped)} email(s): {scraped}")
        else:
            self._log("  No emails found on website.")

        # --- Step 3: Generate patterns ---
        self._log("\n[3/5] Generating email patterns...")
        patterns = generate_patterns(first_name, last_name, domain)
        result["details"]["patterns"] = patterns

        for p in patterns:
            self._log(f"  - {p}")

        # --- Step 4: Build candidate list ---
        candidates = []

        # Scraped emails matching the domain
        for email in scraped:
            if domain.lower() in email:
                is_name = name_in_email(email, first_name, last_name)
                method = "scraped_name_match" if is_name else "scraped_domain"
                candidates.append({
                    "email": email, "method": method, "name_match": is_name
                })

        # Pattern-generated emails (skip duplicates)
        existing = {c["email"] for c in candidates}
        for i, pattern in enumerate(patterns):
            if pattern not in existing:
                candidates.append({
                    "email": pattern,
                    "method": "pattern_top" if i == 0 else "pattern_other",
                    "name_match": True,
                })

        self._log(f"\n[4/5] Verifying {len(candidates)} candidates...")

        # --- Step 5: Verify and score ---
        scored = []

        for cand in candidates:
            email = cand["email"]
            self._log(f"\n  {email}")

            if not is_valid_email(email):
                self._log("    Syntax: INVALID — skipping")
                continue

            disposable = is_disposable_email(email)
            if disposable:
                self._log("    Disposable: YES — skipping")
                continue

            # Only check Gravatar/GitHub for personal emails (not info@, hello@)
            local = email.split("@")[0]
            generic = local in (
                "info", "hello", "contact", "support", "admin",
                "sales", "team", "careers", "jobs", "hr",
            )

            has_gravatar = False
            has_github = False

            if not generic:
                has_gravatar = check_gravatar(email)
                self._log(f"    Gravatar: {'YES' if has_gravatar else 'no'}")

                has_github = check_github(email)
                self._log(f"    GitHub: {'YES' if has_github else 'no'}")
            else:
                self._log("    (generic address — skipping Gravatar/GitHub)")

            confidence = score_email(
                method=cand["method"],
                has_gravatar=has_gravatar,
                has_github=has_github,
                name_match=cand["name_match"],
                is_disposable=False,
            )

            self._log(f"    Score: {confidence}%")

            scored.append({
                "email": email,
                "method": cand["method"],
                "confidence": confidence,
                "gravatar": has_gravatar,
                "github": has_github,
            })

        # --- Step 6: Rank and select best ---
        self._log(f"\n[5/5] Ranking results...")
        scored.sort(key=lambda x: x["confidence"], reverse=True)
        result["details"]["candidates"] = scored

        if scored:
            best = scored[0]
            result["email"] = best["email"]
            result["method"] = best["method"]
            result["confidence"] = best["confidence"]

            self._log(f"\n  BEST: {best['email']}")
            self._log(f"  Method: {best['method']}")
            self._log(f"  Confidence: {best['confidence']}%")
            self._log(f"  Gravatar: {'Yes' if best['gravatar'] else 'No'}")
            self._log(f"  GitHub: {'Yes' if best['github'] else 'No'}")
        else:
            self._log("\n  FAILED: No email candidates found.")

        return result

    def verify(self, email: str) -> dict:
        """Verify a single email address using all available checks."""
        domain = email.split("@")[1] if "@" in email else ""

        result = {
            "email": email,
            "valid_syntax": is_valid_email(email),
            "domain_has_mx": domain_accepts_email(domain) if domain else False,
            "provider": detect_provider(domain) if domain else None,
            "is_disposable": is_disposable_email(email),
            "has_gravatar": False,
            "has_github": False,
            "confidence": 0,
        }

        if not result["valid_syntax"]:
            return result

        if not result["domain_has_mx"]:
            return result

        if result["is_disposable"]:
            return result

        result["has_gravatar"] = check_gravatar(email)
        result["has_github"] = check_github(email)

        score = 50  # Base: valid syntax + domain accepts email
        if result["has_gravatar"]:
            score += 25
        if result["has_github"]:
            score += 15
        result["confidence"] = min(score, 99)

        return result
