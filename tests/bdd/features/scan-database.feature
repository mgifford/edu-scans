@workflow @docs-contract
Feature: Scan database safety contracts

  @data_001 @workflow
  Scenario: [DATA-001] Scans never start from an empty or damaged database
    Given the documentation file "docs/scan-database.md"
    Then it should include "never starts from an empty one"
    And every workflow that uses "actions/save-metadata" should include "group: metadata-db"

  @data_002 @workflow
  Scenario: [DATA-002] The scan database can be restored or repaired
    Given the documentation file "docs/scan-database.md"
    Then it should include "Restoring or repairing the database"
    And the repository file ".github/workflows/restore-metadata.yml" should exist

  @data_003 @workflow
  Scenario: [DATA-003] The database is saved from a separate, checked copy
    Given the documentation file "docs/scan-database.md"
    Then it should include "uploads a separate, checked copy"
    And the repository file ".github/actions/save-metadata/action.yml" should include "metadata_db.py snapshot"
