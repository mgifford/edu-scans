---
title: Scan Database
layout: page
---

All scans add their results to one SQLite database, `data/metadata.db`. It is
not committed. Each workflow downloads it from the `validation-metadata`
artifact, adds results and uploads the whole file again. GitHub keeps each copy
for 90 days.

## Rules for workflows

Each upload replaces the whole file, so a mistake can lose the scan history.
Every workflow that uses the database must:

1. use the `metadata-db` concurrency group, so only one of them runs at a time
2. use `.github/actions/restore-metadata`, which stops the run if the database
   cannot be found or is damaged, and never starts from an empty one
3. use `.github/actions/save-metadata`, which uploads a separate, checked copy,
   so a cancelled scan that is still writing cannot damage it, and does not
   upload a damaged or unchanged database

The report workflow only reads the database, so it needs only the second rule.

## Daily schedule (UTC)

| Time | Workflow |
|---|---|
| 00:20 | Accessibility statements |
| 03:20 | Social media |
| 06:20 | Technology |
| 09:20 | Third-party JavaScript |
| 12:20 | Lighthouse |
| 18:20 | URL validation |
| 20:20 | Recurring issue triggers |
| 22:20 | Reports |

A new validation cycle also starts at 21:20 on the first day of each quarter.

Slots are at least two hours apart because scans can take up to two hours and
GitHub can start them late. GitHub keeps one waiting run per group. If a third
run arrives, it replaces the one that is waiting. Nothing is lost: each scan
continues where it stopped on its next run.

URLs scanned in the last 7 days are skipped (30 for Lighthouse and URL validation).

## Restoring or repairing the database

If a workflow reports that the database is damaged or missing:

1. In **Actions**, open the failed run. The step "Find the newest scan database"
   shows the ID of the run that saved the database.
2. Run the **Restore Metadata** workflow with that run ID. To go back further,
   use the ID of any earlier run that has a `validation-metadata` artifact.
3. Read the run summary. If the database was damaged, it lists how many rows
   were recovered from each table.

Restoring an earlier copy replaces the current one, so results saved since then
are no longer used. They stay available in their own artifacts for 90 days.

To check or repair a downloaded copy yourself:

```bash
python3 scripts/metadata_db.py check metadata.db
```

```bash
python3 scripts/metadata_db.py repair metadata.db repaired.db
```
