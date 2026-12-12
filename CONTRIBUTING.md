# Contributing to `mgifford/edu-scans`

Welcome! Thank you for your interest in contributing to **`mgifford/edu-scans`**. This project discovers and catalogues accessibility-statement URLs published by educational institutions (such as `.edu` domains in the United States), validates those URLs asynchronously with rate-limiting and redirect tracking, records validation metadata in SQLite/PostgreSQL-compatible storage, runs automated batch validation workflows, and generates verifiable reports.

Clear, accurate data on public accessibility statements and web accessibility metrics helps students, educators, researchers, and accessibility advocates understand institutional transparency and progress toward standards such as WCAG 2.1 AA—while holding our own documentation, reports, and data outputs to WCAG 2.2 AA standards. Whether you want to improve URL validation, maintain seed files, write tests, refine reports and documentation, or report an issue, we are glad you are here. Inspired by [The Good Docs Project](https://gitlab.com/tgdp/templates/-/blob/main/CONTRIBUTING.md), this guide helps you get started smoothly.

## Welcoming Contributors with Disabilities

People with disabilities bring vital lived experience, technical insight, and accessibility expertise to open-source work. We warmly welcome contributors who use screen readers (such as NVDA, JAWS, VoiceOver, Orca, or TalkBack), screen magnifiers or browser zoom, voice input, switch devices, keyboard-only navigation, or other assistive technologies and custom workflows.

* **Use What Works Best for You:** Contribute using the editor, terminal, browser, or assistive setup that fits your needs. Contributions made via screen readers, keyboard-driven workflows, voice dictation, or the GitHub web interface are all welcome. You never need to disclose a disability to participate or to ask for a workflow or documentation adjustment.
* **Let Us Know About Barriers:** If any command, seed format, script, test runner, issue template, or review step creates an accessibility barrier for you, please open an issue or reach out so we can fix it and improve the experience for everyone.
* **Accessibility as a Core Standard:** We treat accessibility as an essential part of quality across our documentation, generated reports, machine-readable outputs, and any web views—prioritizing clear heading structure, descriptive links, plain language, keyboard operability, and non-color-only status indicators.

## Table of Contents

1. [How to Set Up the Development Environment](#how-to-set-up-the-development-environment)
2. [Coding Standards and Style Guidelines](#coding-standards-and-style-guidelines)
3. [How to Report Bugs and Request Features](#how-to-report-bugs-and-request-features)
4. [How to Submit Changes (Pull Request Process)](#how-to-submit-changes-pull-request-process)
5. [Testing Requirements](#testing-requirements)
6. [Code Review Process](#code-review-process)
7. [Community Guidelines and Communication Channels](#community-guidelines-and-communication-channels)

## How to Set Up the Development Environment

`mgifford/edu-scans` is primarily a Python data-pipeline and CLI repository featuring TOON seed files (`*.toon`), asynchronous HTTP/URL validation (`httpx`), redirect and retry/failure tracking, SQLite/PostgreSQL-compatible schema and metadata storage, Markdown and machine-readable report generation (`JSON` and `CSV`), a `pytest` suite (`tests/`), and GitHub Actions workflows (`.github/workflows/`).

### Prerequisites

* A [GitHub](https://github.com/) account.
* [Git](https://git-scm.com/) installed on your machine.
* **Python 3** (check `pyproject.toml`, `requirements.txt`, or `.github/workflows/` for the required version), along with `pip`, `venv`, or `uv` if used in the repository.
* A text editor or IDE, a terminal, and a web browser, plus any assistive technologies or display/zoom tools you rely on.

### Step-by-Step Setup

1. **Fork the repository** at `https://github.com/mgifford/edu-scans` on GitHub.

2. **Clone your fork** locally and add `upstream` pointing to `mgifford/edu-scans`:

   ```bash
   git clone https://github.com/<your-username>/edu-scans.git
   cd edu-scans
   git remote add upstream https://github.com/mgifford/edu-scans.git
   git fetch upstream
   ```

3. **Create a feature or fix branch** from your updated `main` branch:

   ```bash
   git checkout -b fix/your-change-name
   ```

4. **Set up an isolated Python environment and install dependencies:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   *(On Windows PowerShell, run `.venv\Scripts\Activate.ps1`.)*

   Install project and test/development dependencies as configured in the repository (for example, `uv sync --dev`, `pip install -e ".[dev]"`, or `pip install -r requirements.txt` plus `pytest`).

5. **Review project docs and workflows** (`README.md`, `ACCESSIBILITY.md`, `AGENTS.md`, `PYTHON_GUIDANCE.md`, and `.github/workflows/`) before running scans so you respect configured rate limits, runtime limits, and `.gitignore` rules for local databases or generated outputs.

## Coding Standards and Style Guidelines

### Python, Data Pipeline, and Seed Conventions

* **Follow Existing Patterns and Guidance:** Check nearby modules and project guides (such as `PYTHON_GUIDANCE.md` and `AGENTS.md`) before introducing new patterns. Apply standards cleanly on new Python files and improve touched files incrementally without wide, unrequested style churn across unrelated code.
* **Include Type Annotations and Docstrings:** Add type annotations to function signatures and write clear docstrings for modules, classes, and public functions (as well as non-obvious helpers).
* **Keep Async Hooks and Validators Sound:** Ensure async HTTP event hooks are `async` functions, preserve configured rate limits and redirect/failure tracking rules, and do not introduce breaking changes to TOON formats without updating all relevant parsers and tests.
* **Maintain Seed and Storage Discipline:** Use existing lowercase-hyphenated identifier and filename helpers rather than hardcoding ad-hoc formats. Keep version-controlled source files (`*.toon`) clean, and do not commit local runtime databases (such as `data/metadata.db`), validated output artifacts (`*_validated.toon`), or secrets. Update `src/storage/schema.py` with a migration comment when changing the database schema.
* **Back Report Summaries with Machine-Readable Data:** When generating reports or aggregate metrics, ensure summary figures align with underlying machine-readable records (such as JSON and CSV exports) and clearly note the limits of automated checks versus human review.
* **Respect External Domains and Terms:** Honor `robots.txt`, terms of service, and rate limits when accessing external sites, and avoid scraping or reproducing third-party content where prohibited.

### Documentation, Accessibility, and AI-Assisted Contributions

* **Write Clear, Welcoming Prose:** Use plain, concise language and inclusive, person-centered accessibility terminology aligned with W3C WAI guidance.
* **Meet WCAG 2.2 AA Standards:** Structure Markdown and HTML with logical heading levels, descriptive link text (avoiding vague phrases like "click here"), clean tables and code blocks, keyboard-operable controls with visible focus in any web output, support for 200% browser zoom, and non-color-only status indicators.
* **Review AI-Generated Code Carefully:** Inspect all AI-assisted code, tests, data, and documentation for correctness, security, licensing compliance, and accessibility before submitting, and follow any AI disclosure guidelines documented in the repository.

## How to Report Bugs and Request Features

Clear, actionable issue reports help maintainers triage problems quickly and plan useful improvements.

### Before You Open an Issue

* **Search existing issues** and check `README.md`, `ACCESSIBILITY.md`, and `docs/` to see if the issue, data discrepancy, or idea is already reported.
* **Use issue templates** in `.github/ISSUE_TEMPLATE/` when provided.

### Reporting a Bug or Data Discrepancy

Please include:

* **Descriptive title:** State the bug, validator behavior, schema issue, or report discrepancy clearly.
* **Steps to reproduce:** List the exact CLI command, script, seed input, or workflow steps needed to reproduce the issue.
* **Expected vs. actual behavior:** Describe what you expected and what happened instead, including error messages, tracebacks, unexpected redirects or status classifications, or report mismatches.
* **Environment details:** Note your OS, Python version, relevant command or workflow, and—for any report or web interface issue—your browser, zoom level, and assistive technology setup.

### Requesting a Feature or Enhancement

Please include:

* **Use case and motivation:** Explain who benefits and what scanning, validation, reporting, or accessibility need this addresses.
* **Proposed approach:** Describe the suggested CLI option, validation rule, seed/report structure, or documentation change.
* **Trade-offs and constraints:** Highlight any rate-limiting, runtime, compatibility, accuracy, or accessibility considerations.

## How to Submit Changes (Pull Request Process)

1. **Keep pull requests focused:** Scope each PR to a single logical change rather than bundling unrelated features, broad refactors, or unrequested formatting changes.
2. **Write clear commit messages:** Use descriptive commit messages that explain why a change was made.
3. **Sync with `upstream/main`:** Before opening or updating a PR, bring your branch up to date with `upstream/main`:

   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

   *(If you merge `upstream/main` instead, keep your branch history and diff clear and easy to follow.)*

4. **Submit your Pull Request** to `mgifford/edu-scans`:
   * Summarize **what** changed, **why** it is needed, and any trade-offs or limitations.
   * Reference related issues using keywords such as `Closes #12` or `Related to #8`.
   * Document the tests and checks you ran locally.
   * Engage constructively with review feedback and push follow-up commits to your branch.

## Testing Requirements

Running tests locally helps catch regressions across URL validation, seed parsing, storage logic, report generation, and workflows:

* **Run the `pytest` suite:** Execute existing tests and add or update unit/integration tests for new functionality, changed behavior, or bug fixes:

  ```bash
  python3 -m pytest tests/ -v
  ```

* **Check CLI tools, schemas, and outputs:** Test affected scripts, report generators, or workflow logic with sample inputs, verify that aggregate report numbers match underlying data rows, and confirm no unintended artifacts or secrets are tracked.
* **Verify documentation and accessibility:** Check Markdown syntax and links, and—for any HTML/web output or interactive interface—test keyboard-only navigation, 200% zoom/text scaling, non-color-only indicators, and screen reader announcements (such as NVDA, JAWS, VoiceOver, Orca, or TalkBack) where applicable.

## Code Review Process

Code reviews in `mgifford/edu-scans` are collaborative, respectful, and focused on correctness, data reliability, and accessibility.

* **What reviewers evaluate:** Accurate validation and data handling, clean and maintainable code, test coverage, adherence to WCAG 2.2 AA and documentation practices, and minimal unintended side effects.
* **Review timelines:** Because contributions and maintenance happen alongside other commitments, reviews may take several days or longer. Feel free to add a polite nudge if your PR has been waiting.
* **Completing a review:** Ask clarifying questions if any feedback is unclear, push follow-up commits to your branch, and once checks pass and reviewers approve, a maintainer will merge the PR.

## Community Guidelines and Communication Channels

* **Code of Conduct:** Everyone participating in `mgifford/edu-scans` is expected to help maintain a welcoming, respectful, harassment-free community free from discrimination or ableism. Please follow the project's Code of Conduct (or community standards such as the [Contributor Covenant](https://www.contributor-covenant.org/)) across all project interactions.
* **Where to Connect:**
  * **GitHub Issues:** Use for bug reports, data or seed issues, feature requests, accessibility barriers, and tracked tasks.
  * **GitHub Pull Requests:** Use for code, test, data, or documentation changes and implementation discussions.
  * **GitHub Discussions & Docs:** Check `mgifford/edu-scans` for discussions, guides in `docs/`, and project updates.

Thank you for contributing to `mgifford/edu-scans` and helping make higher-education accessibility information clearer and more accessible!