@smoke @docs-contract
Feature: Third-party JavaScript scanning capability contract

  @tpjs_001 @smoke
  Scenario: [TPJS-001] Third-party JavaScript scanner is a declared project capability
    Given the documentation file "README.md"
    Then it should include "Third-party JavaScript detection"

  @tpjs_002 @workflow
  Scenario: [TPJS-002] Recently scanned URLs are skipped
    Given the documentation file ".github/workflows/scan-third-party-js.yml"
    Then it should include "--skip-recently-scanned-days"
