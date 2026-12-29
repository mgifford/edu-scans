# FEATURES.md

This file is the living source of truth for product behavior in `edu-scans`.

## Behavior-Spec Chain (required)

Every behavior change must update this chain end-to-end:

1. **Capability** in `FEATURES.md`
2. **User story** (in the capability section)
3. **Gherkin** scenario in `tests/bdd/features/*.feature`
4. **Step definitions** in `tests/bdd/steps/*.js`
5. **Cucumber execution** via `npm run test:bdd:docs-contract` (and Playwright-backed scenarios as they are added)

Pull requests that change scanner/workflow behavior are expected to update this chain.

## Capability Map

| Capability ID | Area | Status | Owner / Reviewer | Primary code areas |
|---|---|---|---|---|
| VAL | URL validation | Active | Validation maintainers | `src/services/url_validator.py`, `src/cli/validate_urls.py` |
| BATCH | Batch validation | Active | Validation maintainers | `src/services/batch_coordinator.py`, `src/cli/validate_urls_batch.py` |
| ISSUE | Issue-triggered validation | Active | Validation maintainers | `src/services/issue_trigger_handler.py`, `src/cli/issue_triggered_validation.py` |
| DATA | Scan database | Active | Validation maintainers | `scripts/metadata_db.py`, `.github/actions/restore-metadata/`, `.github/actions/save-metadata/` |
| ACC | Accessibility scan | Active | Scanner maintainers | `src/services/accessibility_scanner.py`, `src/cli/scan_accessibility.py` |
| LH | Lighthouse scan | Active | Scanner maintainers | `src/services/lighthouse_scanner.py`, `src/cli/scan_lighthouse.py` |
| SOC | Social media scan | Active | Scanner maintainers | `src/services/social_media_scanner.py`, `src/cli/scan_social_media.py` |
| TECH | Technology scan | Active | Scanner maintainers | `src/services/tech_detector.py`, `src/cli/scan_technology.py` |
| TPJS | Third-party JavaScript scan | Active | Scanner maintainers | `src/services/third_party_js_scanner.py`, `src/cli/scan_third_party_js.py` |
| SUB | Subdomain scanning | Active | Scanner maintainers | `src/services/subdomain_scanner.py`, `src/cli/scan_subdomains.py` |
| REP | Reporting and progress publishing | Active | Reporting maintainers | `src/cli/generate_*_report.py`, `src/cli/generate_scan_progress.py` |

## User Stories by Capability

### VAL — URL validation
- **VAL-US-001:** As a maintainer, I need failed URLs removed after two consecutive failures so the dataset stays healthy.
- **VAL-US-002:** As a maintainer, I need validation to avoid same-session retries so each run is predictable.

### BATCH — Batch validation
- **BATCH-US-001:** As an operator, I need resumable validation cycles so long scans can continue across workflow runs.
- **BATCH-US-002:** As an operator, I need progress tracked in GitHub issues for visibility.

### ISSUE — Issue-triggered validation
- **ISSUE-US-001:** As a maintainer, I need title-prefix schedules so issue titles can control scan cadence.
- **ISSUE-US-002:** As an operator, I need validation workflows serialized to protect shared artifacts.
- **ISSUE-US-003:** As a maintainer, I need a request to start when I open the issue, without a workflow checking every hour.

### DATA — Scan database
- **DATA-US-001:** As an operator, I need scans to stop when the database is missing or damaged so the scan history is never replaced by an empty one.
- **DATA-US-002:** As an operator, I need to restore or repair the scan database from an earlier run.
- **DATA-US-003:** As an operator, I need the database saved from a separate, checked copy so a cancelled scan that is still writing cannot damage it.

### ACC — Accessibility scanning
- **ACC-US-001:** As a stakeholder, I need accessibility statement scanning represented in published project behavior.

### LH — Lighthouse scanning
- **LH-US-001:** As a stakeholder, I need Lighthouse scanning represented in published project behavior.
- **LH-US-002:** As an operator, I need Lighthouse scans to read full reports, stop when their time is up and close Chrome after a timeout, so results are saved.

### SOC — Social media scanning
- **SOC-US-001:** As a stakeholder, I need social media scanning represented in published project behavior.

### TECH — Technology scanning
- **TECH-US-001:** As a stakeholder, I need technology scanning represented in published project behavior.
- **TECH-US-002:** As an operator, I need a technology scan to stop before it starts if detection is not working, and to retry URLs whose analysis failed, so errors are not mistaken for results.

### TPJS — Third-party JavaScript scanning
- **TPJS-US-001:** As a stakeholder, I need third-party JavaScript scanning represented in published project behavior.
- **TPJS-US-002:** As an operator, I need recently scanned URLs skipped so each run makes progress through the remaining URLs.

### SUB — Subdomain scanning
- **SUB-US-001:** As a maintainer, I need subdomain scanning represented in project behavior and workflows.
- **SUB-US-002:** As a maintainer, I need each subdomain scan to stop in time and continue where the last one stopped, so every institution is covered and earlier finds are kept.

### REP — Reporting
- **REP-US-001:** As a reader, I need scan progress and domain/report pages published clearly.
- **REP-US-002:** As a maintainer, I need changes to the published site checked for accessibility problems before they are merged.

## Traceability Matrix

| Capability | Story ID | Feature file | Scenario IDs | Step definitions | Cucumber/Playwright status |
|---|---|---|---|---|---|
| VAL | VAL-US-001, VAL-US-002 | `tests/bdd/features/url-validation.feature` | VAL-001, VAL-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| BATCH | BATCH-US-001, BATCH-US-002 | `tests/bdd/features/batch-validation.feature` | BATCH-001, BATCH-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| ISSUE | ISSUE-US-001, ISSUE-US-002, ISSUE-US-003 | `tests/bdd/features/issue-triggered-validation.feature` | ISSUE-001, ISSUE-002, ISSUE-003 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| DATA | DATA-US-001, DATA-US-002, DATA-US-003 | `tests/bdd/features/scan-database.feature` | DATA-001, DATA-002, DATA-003 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| ACC | ACC-US-001 | `tests/bdd/features/accessibility-scan.feature` | ACC-001 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| LH | LH-US-001, LH-US-002 | `tests/bdd/features/lighthouse-scan.feature` | LH-001, LH-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| SOC | SOC-US-001 | `tests/bdd/features/social-media-scan.feature` | SOC-001 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| TECH | TECH-US-001, TECH-US-002 | `tests/bdd/features/technology-scan.feature` | TECH-001, TECH-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| TPJS | TPJS-US-001, TPJS-US-002 | `tests/bdd/features/third-party-js-scan.feature` | TPJS-001, TPJS-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| SUB | SUB-US-001, SUB-US-002 | `tests/bdd/features/subdomains-scan.feature` | SUB-001, SUB-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |
| REP | REP-US-001, REP-US-002 | `tests/bdd/features/reporting.feature` | REP-001, REP-002 | `tests/bdd/steps/docs_contract.steps.js` | Automated (Cucumber docs-contract) |

## Governance

- **Review ownership:** each capability is reviewed by the owner listed in the capability map.
- **PR expectation:** behavior-changing PRs update `FEATURES.md`, relevant user stories, and Gherkin scenarios.
- **Periodic review:** maintainers should review this file and related feature files regularly to remove stale scenarios, clarify wording, and keep tests readable for non-engineers.
