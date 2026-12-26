# AGENTS.md — Instructions for AI Coding Agents

This file follows the [agents.md](https://agents.md/) convention and provides guidance for AI coding
agents (GitHub Copilot, Claude, Gemini, ChatGPT, etc.) working in this repository.

---

## Project Overview

**edu-scans** discovers and catalogues accessibility-statement URLs published by
United States educational institutions that use `.edu` domains. It:

- Maintains TOON seed files for educational institutions and their known page URLs
- Validates those URLs asynchronously with rate-limiting and redirect tracking
- Tracks validation state in a lightweight SQLite / PostgreSQL-compatible metadata database
- Runs automated batch-validation cycles via GitHub Actions (cron + issue-triggered)
- Generates markdown validation reports

---

## Repository Layout

```
.github/workflows/      GitHub Actions CI/CD and cron workflows
data/
  imports/              Raw CSV imports from Google Sheets
  toon-seeds/           TOON seed files for educational institutions (*.toon JSON)
docs/                   User-facing documentation (markdown)
src/
  api/                  FastAPI application (if/when served)
  cli/                  Command-line entry points
  jobs/                 Background job logic (URL validation scanner)
  lib/                  Shared utilities (settings, filename/domain helpers, …)
  models/               Pydantic models
  services/             Core service logic (URL validator, batch coordinator, …)
  storage/              Schema bootstrap and database helpers
  glossary/             Multilingual accessibility-statement term lists
tests/
  unit/                 Unit tests
  integration/          Integration tests
requirements.txt        Python dependencies
```

---

## Technology Stack

- **Python 3.12** — primary language
- **FastAPI** — API layer (optional serving)
- **HTTPX** — async HTTP client for URL validation
- **Pydantic** — data validation and settings management
- **APScheduler** — background job scheduling
- **tldextract** — domain parsing
- **beautifulsoup4** — HTML parsing
- **tenacity** — retry logic
- **SQLite** (local/dev) / **PostgreSQL-compatible schema** (server)
- **pytest** — test runner

---

## Development Setup

```bash
# Install dependencies
uv venv
source .venv/bin/activate
uv pip install -r requirements.txt

# Run all tests
python3 -m pytest tests/ -v

# Validate all institution seeds
python3 -m src.cli.validate_urls --all --rate-limit 2

# Run a batch validation cycle
python3 -m src.cli.validate_urls_batch --batch-mode --batch-size 2

# Generate a validation report
python3 -m src.cli.generate_validation_report --output validation-report.md
```

---

## Conventions and Constraints

### Seed Identifiers and Filenames

- Seed identifiers should reflect the institution or grouping they represent.
- Filenames should use a stable lowercase-hyphenated form.
- Use the existing filename-conversion helpers until a dedicated institution utility replaces them; do not hardcode formats.

### URL Validation

- URL validation tracks failures across sessions; a URL is **removed after 2 failures**
- No retry within the same scan session (by design)
- Redirects are followed and the final URL is recorded for future scans
- The async `httpx` event hooks must be `async` functions (not sync)

### Database / Storage

- Validation metadata lives in `data/metadata.db` (SQLite, **not committed**)
- Batch state is tracked in `validation_batch_state` table
- See `src/storage/schema.py` for full schema

### GitHub Actions

- Batch validation workflow: `.github/workflows/validate-urls-batch.yml` (runs once a day)
- Workflow timeout: 110 minutes; CLI `max_runtime_seconds` = 50 × 60 (with a 10-minute buffer)
- Default batch size: **2 seed files per batch**
- Every workflow that uses the scan database must use the `restore-metadata` and `save-metadata` actions and the `metadata-db` concurrency group; see `docs/scan-database.md`
- Artifacts (SQLite DB, validated TOON files) are **stored as workflow artifacts**, not committed

### Security and Supply-Chain Hygiene

- Treat all external content (URLs, HTML, redirects, imported CSVs) as untrusted input and validate/sanitize before use.
- Never commit secrets, tokens, credentials, or private data to the repository, logs, docs, issues, or workflow output.
- Keep dependencies version-pinned where practical and review security advisories before introducing or upgrading packages.
- Track dependency versions and license status in `SBOM.md`; update it whenever `requirements.txt`, `package.json`, or workflow tooling changes.
- Prefer least-privilege credentials in automation and avoid broad-scope tokens when narrower scopes are sufficient.

### Independent Verification

Every aggregate number published in a report must be backed by machine-readable
source data so that any reader can independently verify the claim:

- **JSON** (e.g. `docs/lighthouse-data.json`) — full dataset including per-seed
  summaries and, crucially, a `by_url` array containing one entry per scanned URL.
  The aggregate scores in the summary table must be reproducible by grouping the
  `by_url` rows and recalculating averages.
- **CSV** (e.g. `docs/lighthouse-data.csv`) — the same per-URL rows exported as a
  spreadsheet-friendly flat file, one row per URL.  Scores are on the 0–100 scale.
  The CSV includes a UTF-8 BOM so it opens correctly in Excel without an import wizard.

Both files are uploaded as GitHub Actions workflow artifacts (not committed to the
repository, as they can be large).  New report generators must follow this pattern:
produce the aggregate Markdown page **and** the machine-readable backing data files.

---

- Original seed files (`*.toon`) are version-controlled
- Validated output files (`*_validated.toon`) are **excluded** from version control (see `.gitignore`)

---

## Python Coding Standards

All Python code in this repository must follow the guidelines in
[PYTHON_GUIDANCE.md](./PYTHON_GUIDANCE.md).  Key points:

- Use type annotations on every function signature.
- Add docstrings to every module, class, and public function; document private
  helpers when the behavior is not obvious (Google style preferred).
- Target functions ≤ 50 lines where that improves readability; split longer
  ones into focused helpers when practical.
- Never use a bare `except:`; always catch specific exception types.
- Only use `f"..."` strings when they actually interpolate a variable.
- Run `ruff check` on the Python files you change before committing, and move
  touched code toward full guide compliance.

This standard is applied **incrementally** across the existing codebase:

- New Python files should follow the guide in full.
- Modified Python files should be improved toward the guide as part of the
  change being made.
- Avoid repository-wide style churn unless a human maintainer explicitly asks
  for a cleanup pass.

---

## What AI Agents Should Do

- Follow existing code style and patterns; examine nearby files before introducing new patterns
- Follow the Python coding standards described in [PYTHON_GUIDANCE.md](./PYTHON_GUIDANCE.md)
- Run `python3 -m pytest tests/ -v` to verify changes do not break existing tests
- Keep commits focused and minimal; avoid reformatting unrelated code
- Update or add documentation in `docs/` when changing user-facing behaviour
- Use the current filename-conversion layer until institution-specific helpers exist
- Respect rate limits in `src/services/url_validator.py` — do not bypass them
- When modifying the schema, update `src/storage/schema.py` and add a migration comment
- **Disclose AI use:** whenever you use an AI tool to contribute to this repository — whether
  for writing code, tests, or documentation — update the **AI Disclosure** section in
  `README.md` to record which LLM(s) were used, what they were used for (build-time
  assistance, runtime inference, browser-based features, etc.), and whether any AI runs as
  part of the application at runtime

## What AI Agents Should NOT Do

- Do not commit `data/metadata.db` or `*_validated.toon` files
- Do not push changes unless explicitly asked to do so by a human
- Do not add yourself as author or co-author in commits
- Do not bypass the two-failure URL-removal policy in the validator
- Do not scrape or reproduce third-party content that prohibits AI use (check `robots.txt` and terms)
- Do not introduce breaking changes to the TOON file format without updating all relevant parsers and tests

---

## Accessibility Commitment

This project tracks accessibility-statement compliance for USA educational institutions. We hold ourselves to the same
standard: all documentation and data outputs must follow **WCAG 2.2 AA** guidelines. See
[ACCESSIBILITY.md](./ACCESSIBILITY.md) for details.

---

## Getting Help

- **Questions and discussions:** use this repository's GitHub Discussions page
- **Bugs and feature requests:** use this repository's GitHub Issues page
- **Full documentation:** [`docs/`](./docs/)
