@workflow @docs-contract
Feature: Subdomain scanning capability contract

  @sub_001 @workflow
  Scenario: [SUB-001] Subdomain scan workflow is present in the repository
    Then the repository file ".github/workflows/scan-subdomains.yml" should exist

  @sub_002 @workflow
  Scenario: [SUB-002] A subdomain scan stops in time and continues in the next run
    Then the workflow file ".github/workflows/scan-subdomains.yml" should stop its scan at least 10 minutes before the job limit
    And the repository file "src/cli/scan_subdomains.py" should include "previous=previous"
