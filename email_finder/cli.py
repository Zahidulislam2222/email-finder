"""Command-line interface for EmailFinder."""

import argparse
import csv
import json
import sys

from email_finder.finder import EmailFinder
from email_finder.scrapers.website import scrape_page


def main():
    parser = argparse.ArgumentParser(
        prog="email-finder",
        description=(
            "Find and verify business emails from name + domain. "
            "HTTP-only — no SMTP, no paid APIs, no limits."
        ),
    )

    subparsers = parser.add_subparsers(dest="command")

    # --- find ---
    find_parser = subparsers.add_parser("find", help="Find email for a person")
    find_parser.add_argument("--name", required=True, help="Full name")
    find_parser.add_argument("--domain", required=True, help="Company domain")
    find_parser.add_argument("-v", "--verbose", action="store_true")
    find_parser.add_argument("--json", action="store_true", help="JSON output")

    # --- verify ---
    verify_parser = subparsers.add_parser("verify", help="Verify an email address")
    verify_parser.add_argument("email", help="Email to verify")
    verify_parser.add_argument("--json", action="store_true")

    # --- scrape ---
    scrape_parser = subparsers.add_parser("scrape", help="Scrape a URL for emails")
    scrape_parser.add_argument("url", help="URL to scrape")

    # --- batch ---
    batch_parser = subparsers.add_parser("batch", help="Process CSV batch")
    batch_parser.add_argument("--input", required=True, help="Input CSV (name,domain)")
    batch_parser.add_argument("--output", default="results.csv", help="Output CSV")
    batch_parser.add_argument("-v", "--verbose", action="store_true")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    if args.command == "find":
        parts = args.name.split(None, 1)
        first = parts[0] if parts else ""
        last = parts[1] if len(parts) > 1 else ""

        finder = EmailFinder(verbose=args.verbose)
        result = finder.find(first, last, args.domain)

        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            if result["email"]:
                print(f"\n  Email:      {result['email']}")
                print(f"  Method:     {result['method']}")
                print(f"  Confidence: {result['confidence']}%")
            else:
                print("\n  Not found.")

    elif args.command == "verify":
        finder = EmailFinder(verbose=True)
        result = finder.verify(args.email)

        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"\n  Email:       {result['email']}")
            print(f"  Syntax:      {'Valid' if result['valid_syntax'] else 'INVALID'}")
            print(f"  Domain MX:   {'Yes' if result['domain_has_mx'] else 'No'}")
            print(f"  Provider:    {result['provider']}")
            print(f"  Disposable:  {'YES' if result['is_disposable'] else 'No'}")
            print(f"  Gravatar:    {'Yes' if result['has_gravatar'] else 'No'}")
            print(f"  GitHub:      {'Yes' if result['has_github'] else 'No'}")
            print(f"  Confidence:  {result['confidence']}%")

    elif args.command == "scrape":
        emails = scrape_page(args.url)
        print(f"Emails found on {args.url}:")
        for e in emails:
            print(f"  {e}")
        if not emails:
            print("  (none)")

    elif args.command == "batch":
        finder = EmailFinder(verbose=args.verbose)

        with open(args.input, "r", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        print(f"Processing {len(rows)} entries...\n")
        results = []

        for i, row in enumerate(rows, 1):
            name = row.get("name", "").strip()
            domain = row.get("domain", "").strip()
            if not name or not domain:
                continue

            parts = name.split(None, 1)
            first = parts[0] if parts else ""
            last = parts[1] if len(parts) > 1 else ""

            print(f"[{i}/{len(rows)}] {name} @ {domain}")
            result = finder.find(first, last, domain)
            results.append(result)

            if result["email"]:
                icon = "+" if result["confidence"] >= 70 else "~"
                print(f"  {icon} {result['email']} ({result['confidence']}%)")
            else:
                print("  - NOT FOUND")

        with open(args.output, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "domain", "email", "method", "confidence"])
            for r in results:
                writer.writerow([
                    r["name"], r["domain"], r["email"] or "",
                    r["method"] or "", r["confidence"],
                ])

        found = sum(1 for r in results if r["email"])
        high = sum(1 for r in results if r["confidence"] >= 70)
        print(f"\nSaved to {args.output}")
        print(f"Found: {found}/{len(results)} | High confidence: {high}/{len(results)}")


if __name__ == "__main__":
    main()
