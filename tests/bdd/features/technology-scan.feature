@smoke @docs-contract
Feature: Technology scanning capability contract

  @tech_001 @smoke
  Scenario: [TECH-001] Technology scanner is a declared project capability
    Given the documentation file "README.md"
    Then it should include "Technology detection"

  @tech_002 @workflow
  Scenario: [TECH-002] A technology scan stops if detection is not working
    Given the documentation file "src/cli/scan_technology.py"
    Then it should include "check_ready()" before "scan_all_countries("
