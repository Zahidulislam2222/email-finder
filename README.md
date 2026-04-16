<p align="center">
  <h1 align="center">EmailFinder</h1>
  <p align="center">
    Find and verify business emails from a person's name and company domain.<br/>
    HTTP-only. No SMTP. No paid APIs. No rate limits.
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT License"/>
  <img src="https://img.shields.io/badge/dependencies-1_(dnspython)-blue?style=flat-square" alt="Dependencies"/>
  <img src="https://img.shields.io/badge/SMTP-not_required-orange?style=flat-square" alt="No SMTP"/>
  <img src="https://img.shields.io/badge/cost-$0_forever-brightgreen?style=flat-square" alt="Free"/>
</p>

---

## The Problem

Email finder tools like Hunter.io, Snov.io, and Apollo.io charge per lookup and rely on SMTP verification that most residential ISPs block (port 25). If you're a freelancer or small business doing cold outreach, you're either paying monthly fees or guessing email addresses blind.

## The Solution

EmailFinder discovers and verifies business emails using only HTTP requests. It runs a 5-step waterfall pipeline that combines web scraping, DNS validation, and multi-signal verification to find the most likely email and score its reliability from 0-99%.

**No SMTP needed. No API keys. No monthly fees. Works from any internet connection.**

---

## How It Works

```
Input: "Ryan Bollenbach" + "boompah.com"

Step 1: DNS Check       --> MX: aspmx.l.google.com (Google Workspace)
Step 2: Web Scrape      --> Found ryan@boompah.com on /about page
Step 3: Pattern Gen     --> Generated 8 candidates (ryan@, ryan.bollenbach@, ...)
Step 4: Verification    --> Gravatar: YES | GitHub: YES
Step 5: Score           --> ryan@boompah.com = 99% confidence

Output: ryan@boompah.com (verified)
```

### The 5-Step Pipeline

| Step | Method | What It Does | Cost |
|------|--------|-------------|------|
| **1. DNS Validation** | MX, SPF, DMARC lookup | Confirms domain receives email, identifies provider (Google/Microsoft/Zoho/etc.) | Free |
| **2. Web Scraping** | Crawls 15+ pages per domain | Extracts emails from HTML, `mailto:` links, and obfuscated patterns (`name [at] domain [dot] com`) | Free |
| **3. Pattern Generation** | 8 common formats | Generates `first@`, `first.last@`, `f.last@`, `firstlast@`, `flast@`, `last@`, `first_last@`, `first-last@` | Free |
| **4. Multi-Signal Verification** | Gravatar + GitHub + Disposable check | Verifies if email is real and actively used, flags throwaway domains | Free |
| **5. Confidence Scoring** | Weighted scoring engine | Ranks candidates 0-99% based on discovery method and verification signals | Free |

### Confidence Scoring

| Score | What It Means | Recommended Action |
|-------|--------------|-------------------|
| **85-99%** | Found on website + name match + Gravatar/GitHub confirmed | Use directly |
| **65-84%** | Scraped from website or strong pattern + Gravatar | High confidence, use it |
| **45-64%** | Pattern match, no external verification | Verify manually before sending |
| **Below 45** | Weak match or generic address | Don't use |

### Verification Signals

| Method | How It Works | Coverage |
|--------|-------------|----------|
| **Gravatar** | MD5 hash of email checked against `gravatar.com/avatar/{hash}?d=404`. Returns 200 if registered. | ~30% of business emails |
| **GitHub** | Searches GitHub's public user API for matching email in commits. | Developers and technical people |
| **Disposable Detection** | Checks domain against 100+ known temporary email providers (mailinator, guerrillamail, yopmail, etc.) | Catches all major disposable services |
| **DNS/MX Records** | Confirms domain can receive email, identifies provider, checks SPF/DMARC configuration. | 100% of valid domains |

---

## Installation

```bash
git clone https://github.com/Zahidulislam2222/email-finder.git
cd email-finder
pip install -r requirements.txt
```

**Requirements:** Python 3.10+ and `dnspython` (the only dependency)

---

## Usage

### Find an Email

```bash
python -m email_finder.cli find --name "Chris Lewis" --domain "wholegraindigital.com"
```

```
  Email:      chris@wholegraindigital.com
  Method:     pattern_top
  Confidence: 65%
```

### Verbose Mode

```bash
python -m email_finder.cli find --name "Ryan Bollenbach" --domain "boompah.com" -v
```

```
============================================================
Finding email for: Ryan Bollenbach @ boompah.com
============================================================

[1/5] Checking DNS records...
  MX: aspmx.l.google.com
  Provider: google
  SPF: v=spf1 include:_spf.google.com ~all

[2/5] Scraping website for visible emails...
  Found 1 email(s): ['ryan@boompah.com']

[3/5] Generating email patterns...
  - ryan@boompah.com
  - ryan.bollenbach@boompah.com
  ...

[4/5] Verifying 8 candidates...
  ryan@boompah.com
    Gravatar: YES
    GitHub: YES
    Score: 99%

[5/5] Ranking results...
  BEST: ryan@boompah.com (99%)
```

### Verify a Known Email

```bash
python -m email_finder.cli verify storm@killerspots.com
```

```
  Email:       storm@killerspots.com
  Syntax:      Valid
  Domain MX:   Yes
  Provider:    microsoft
  Disposable:  No
  Gravatar:    Yes
  Confidence:  75%
```

### Detect Disposable Emails

```bash
python -m email_finder.cli verify fake@mailinator.com
```

```
  Disposable:  YES
  Confidence:  0%
```

### Scrape a URL for Emails

```bash
python -m email_finder.cli scrape "https://example.com/about"
```

### Batch CSV Processing

```bash
python -m email_finder.cli batch --input contacts.csv --output results.csv
```

**Input CSV:**
```csv
name,domain
Ryan Bollenbach,boompah.com
Storm Bennett,killerspots.com
```

**Output CSV:**
```csv
name,domain,email,method,confidence
Ryan Bollenbach,boompah.com,ryan@boompah.com,scraped_name_match,99
Storm Bennett,killerspots.com,storm@killerspots.com,pattern_top,75
```

### Python Module

```python
from email_finder import EmailFinder

finder = EmailFinder(verbose=False)
result = finder.find("Ryan", "Bollenbach", "boompah.com")

print(result["email"])       # ryan@boompah.com
print(result["confidence"])  # 99
print(result["method"])      # scraped_name_match
```

---

## Project Structure

```
email-finder/
  email_finder/
    __init__.py            # Package exports
    finder.py              # Core waterfall pipeline
    cli.py                 # Command-line interface
    scrapers/
      website.py           # HTML, mailto, obfuscated email extraction
      patterns.py          # 8 common email format generation
    verifiers/
      syntax.py            # RFC 5322 email validation
      dns_check.py         # MX, SPF, DMARC + provider detection
      gravatar.py          # Gravatar avatar lookup
      github.py            # GitHub public user search
      disposable.py        # 100+ disposable domain database
    utils/
      http.py              # Rate-limited HTTP client
      scoring.py           # Weighted confidence engine
  tests/                   # 4 test suites, 46 assertions
  examples/                # Sample CSV input
```

---

## Tests

```bash
python tests/test_syntax.py      # Email syntax validation
python tests/test_patterns.py    # Pattern generation
python tests/test_disposable.py  # Disposable domain detection
python tests/test_scoring.py     # Confidence scoring logic
```

46 assertions across 4 test suites.

---

## Why HTTP-Only?

Most email finder tools use SMTP verification (port 25) to ask mail servers "does this mailbox exist?" But:

1. **Most ISPs block port 25** to prevent spam. Working from home? SMTP won't work.
2. **Google Workspace and Microsoft 365** don't respond truthfully to SMTP checks anyway.

EmailFinder uses only HTTP-based methods. The tradeoff: slightly lower accuracy than SMTP tools on domains where SMTP would work, but it runs from any internet connection without paid APIs.

| What works everywhere (this tool) | What needs port 25 (SMTP tools) |
|---|---|
| Web scraping | SMTP RCPT TO verification |
| Gravatar check | Catch-all detection |
| GitHub search | Mailbox existence proof |
| DNS/MX validation | |
| Disposable detection | |
| Pattern generation | |

---

## Limitations

- **No SMTP verification** — port 25 blocked by most ISPs. Gravatar + GitHub partially compensate.
- **Gravatar covers ~30%** of business emails. Not everyone registers.
- **GitHub covers developers only.** Non-technical people won't appear.
- **Catch-all domains** accept any format. First pattern is usually correct.
- **Similar patterns** (firstname@ vs f.lastname@) can't be distinguished without SMTP.

---

## Security

- Read-only HTTP requests only. Never sends emails.
- No `eval`, `exec`, `subprocess`, or `os.system`. No code injection surface.
- No POST requests. No data exfiltration.
- Rate limited: 0.5s minimum between requests.
- Only sends MD5 hashes to Gravatar and public search queries to GitHub.
- Disposable domain list is local. No external classification lookups.

---

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Language | Python 3.10+ |
| DNS | dnspython |
| HTTP | urllib (stdlib) |
| Hashing | hashlib (stdlib) |
| CSV | csv (stdlib) |
| Validation | re (stdlib) |
| **Total external dependencies** | **1** |

---

## License

[MIT](LICENSE)

---

## Author

**Zahidul Islam** -- Full Stack Engineer & Cloud Architect

[Portfolio](https://zahidul-islam.vercel.app) | [GitHub](https://github.com/Zahidulislam2222) | muhammadzahidulislam2222@gmail.com
