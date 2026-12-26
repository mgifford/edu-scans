@regression @docs-contract
Feature: Reporting capability contract

  @rep_001 @regression
  Scenario: [REP-001] Scan progress report is a published output
    Given the documentation file "docs/index.md"
    Then it should include each of:
      | Scan Progress Report |
      | Social Media         |
      | Accessibility Statements |
      | Technology Scanning  |

  @rep_002 @workflow
  Scenario: [REP-002] Site changes are checked for accessibility before merging
    Given the documentation file ".github/workflows/axe-site-accessibility.yml"
    Then the workflow should run on pull requests that change "docs/**"
