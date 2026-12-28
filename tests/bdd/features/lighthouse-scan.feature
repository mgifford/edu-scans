@smoke @docs-contract
Feature: Lighthouse scanning capability contract

  @lh_001 @smoke
  Scenario: [LH-001] Lighthouse scanner is a declared project capability
    Given the documentation file "README.md"
    Then it should include "Lighthouse audits"

  @lh_002 @workflow
  Scenario: [LH-002] Lighthouse scans have a time budget and save full reports
    Given the documentation file ".github/workflows/scan-lighthouse.yml"
    Then it should include "--max-runtime"
    And the repository file "src/services/lighthouse_scanner.py" should include "--output-path={output_path}"
