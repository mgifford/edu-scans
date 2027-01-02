---
title: Third-Party JavaScript
layout: page
---

<!-- THIRD_PARTY_JS_STATS_START -->

_Stats as of 2027-01-02 02:44 UTC — last scan: 2027-01-01_

**157** scan batches run

**10,638** of **23,552** available pages scanned (**45.2%** coverage)
**9,734** of **10,638** scanned pages were reachable (**91.5%**)
**7,040** reachable pages loaded at least one third-party script (**72.3%** of reachable)
**10,339** known third-party service loads identified
**26** unique known services across **17** categories

---

## Third-Party JavaScript by Country

| Country | Scanned | Available | Reachable | URLs with 3rd-Party JS | Known Service Loads | Last Scan |
|---------|---------|-----------|-----------|------------------------|--------------------|----------|
| Usa Edu Master | 3,749 | 3,763 | 2,867 | 2,400 | 4,258 | 2027-01-01 |
| Usa Edu Master Subdomains | 9,331 | 19,689 | 8,664 | 6,053 | 8,736 | 2027-01-01 |

> Hover or focus any non-zero country-table count to preview matching pages. Activate the number to keep the preview open and download a CSV for that country and metric from [Download machine-readable third-party tools data (JSON)](third-party-tools-data.json).

---

### Top Third-Party Services

| # | Service | Loads |
|--:|---------|------:|
| 1 | cdnjs (Cloudflare CDN) | **2,161** |
| 2 | Google Analytics (GA4) | **1,698** |
| 3 | jsDelivr CDN | **1,377** |
| 4 | Google Tag Manager | **1,046** |
| 5 | jQuery | **969** |
| 6 | Font Awesome | **889** |
| 7 | Google Hosted Libraries | **683** |
| 8 | Google reCAPTCHA | **411** |
| 9 | unpkg CDN | **319** |
| 10 | Bootstrap | **237** |
| 11 | OneTrust | **122** |
| 12 | Facebook Pixel | **92** |
| 13 | HubSpot | **77** |
| 14 | Cookiebot | **53** |
| 15 | Sentry | **49** |
| 16 | Adobe Dynamic Tag Management / Launch | **47** |
| 17 | Cloudflare Turnstile / Challenge | **37** |
| 18 | Zendesk | **31** |
| 19 | Stripe | **14** |
| 20 | Google Analytics (Universal) | **11** |

### Top Service Categories

| # | Category | Loads |
|--:|----------|------:|
| 1 | CDN | **4,540** |
| 2 | Analytics | **1,863** |
| 3 | JavaScript Library | **1,652** |
| 4 | Tag Manager | **1,093** |
| 5 | Icon Library | **889** |
| 6 | Security | **448** |
| 7 | CAPTCHA | **411** |
| 8 | UI Framework | **237** |
| 9 | Cookie Consent | **176** |
| 10 | Advertising | **94** |
| 11 | CRM | **77** |
| 12 | Marketing | **77** |
| 13 | Error Tracking | **49** |
| 14 | Customer Support | **31** |
| 15 | Chat | **31** |

📥 Machine-readable results: [Download machine-readable third-party tools data (JSON)](third-party-tools-data.json)

<!-- THIRD_PARTY_JS_STATS_END -->

---

## Overview

This scan identifies **third-party JavaScript** loaded by institution websites,
including analytics tags, tag managers, cookie-consent tools, CDNs, customer
support widgets, and other externally hosted scripts.

The goal is to make external dependencies across the current institution dataset easier to inspect. This helps answer questions like:

- Which analytics or advertising vendors appear most often?
- How common are third-party CDNs and consent managers?
- Which seed groups lean more heavily on externally hosted web tooling?

The scanner looks at every `<script src="...">` on a page, excludes
same-origin scripts, and then tries to match known services such as Google Tag
Manager, Google Analytics, Matomo Cloud, OneTrust, Cookiebot, Cloudflare,
Microsoft Clarity, HubSpot, and more.

---

## Why This Matters

Third-party JavaScript can affect:

- **Privacy**: analytics, advertising, and tracking integrations may send data
  to external services.
- **Security**: externally hosted libraries and widgets increase supply-chain
  risk.
- **Resilience**: a page may depend on third-party infrastructure outside the
  control of the institution.
- **Performance**: extra scripts often increase page weight and network cost.

This page gives a dataset-wide view of those dependencies.

---

## Usage

### Scan a single seed

```bash
python3 -m src.cli.scan_third_party_js --country USA_EDU_MASTER --rate-limit 1.0
```

### Scan all seed files

```bash
python3 -m src.cli.scan_third_party_js --all --rate-limit 1.0
```

### Scan all seed files with a runtime cap

```bash
python3 -m src.cli.scan_third_party_js --all --max-runtime 110 --rate-limit 1.0
```

### Command-line options

| Option | Default | Description |
|---|---|---|
| `--country CODE` | — | Seed code to scan (for example `USA_EDU_MASTER`) |
| `--all` | — | Scan all seed files in the TOON directory |
| `--toon-dir PATH` | `data/toon-seeds` | Directory with `.toon` seed files |
| `--rate-limit N` | `1.0` | Maximum HTTP requests per second |
| `--max-runtime N` | `0` (no limit) | Maximum runtime in minutes for graceful CI stops |

---

## GitHub Actions

The **Scan Third-Party JavaScript** workflow
(`.github/workflows/scan-third-party-js.yml`) runs automatically once a day
and can also be triggered manually from the Actions tab.

Artifacts uploaded after each run:

| Artifact | Contents |
|---|---|
| `3pjs-scan-<run_number>` | Scan output log, annotated `*_3pjs.toon` files |
| `validation-metadata` | `data/metadata.db` shared with the other scanners |

---

## Output

### Annotated TOON file

Each page entry in the output `*_3pjs.toon` file gains a `third_party_js`
field:

```json
{
  "url": "https://example.gov/",
  "third_party_js": [
    {
      "src": "https://www.googletagmanager.com/gtm.js?id=GTM-XXXX",
      "host": "www.googletagmanager.com",
      "service_name": "Google Tag Manager",
      "version": "GTM-XXXX",
      "categories": ["Tag Manager"]
    }
  ]
}
```

If scanning failed for a URL, a `third_party_js_error` field is added instead.

### Database table

Results are stored in the `url_third_party_js_results` table:

| Column | Type | Description |
|---|---|---|
| `url` | TEXT | Page URL |
| `country_code` | TEXT | Legacy field name for seed identifier |
| `scan_id` | TEXT | Unique scan run ID |
| `is_reachable` | INTEGER | 1 = page fetched successfully |
| `scripts` | TEXT | JSON array of third-party script records |
| `error_message` | TEXT | Error message if the page fetch failed |
| `scanned_at` | TEXT | ISO-8601 timestamp |

---

## Related Pages

- [Technology Scanning](technology-scanning.md)
- [Accessibility Statements](accessibility-statements.md)
- [Social Media](social-media.md)
- [Scan Progress Report](scan-progress.md)
