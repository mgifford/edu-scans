"""Tests that every workflow handles the shared scan database safely."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

from src.services.issue_trigger_handler import TRIGGER_CONFIGS

WORKFLOWS = Path(".github/workflows")
RESTORE = "./.github/actions/restore-metadata"
SAVE = "./.github/actions/save-metadata"


def _load(path: Path) -> dict[Any, Any]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def _steps(workflow: dict[Any, Any]) -> list[dict[str, Any]]:
    return [step for job in workflow["jobs"].values() for step in job["steps"]]


def _using(action: str) -> list[Path]:
    return [
        path
        for path in sorted(WORKFLOWS.glob("*.yml"))
        if any(step.get("uses") == action for step in _steps(_load(path)))
    ]


WRITERS = _using(SAVE)
READERS = _using(RESTORE)


@pytest.mark.parametrize("path", WRITERS, ids=lambda path: path.stem)
def test_writers_run_one_at_a_time(path: Path) -> None:
    """Two writers at once would overwrite each other's results."""
    workflow = _load(path)
    group = workflow.get("concurrency")
    for job in workflow["jobs"].values():
        concurrency = group or job["concurrency"]
        assert concurrency == {"group": "metadata-db", "cancel-in-progress": False}


@pytest.mark.parametrize("path", READERS, ids=lambda path: path.stem)
def test_restore_failures_stop_the_run(path: Path) -> None:
    """A failed restore must not continue to a save."""
    workflow = _load(path)
    for step in _steps(workflow):
        if step.get("uses") == RESTORE:
            assert step["id"] == "metadata"
            assert "continue-on-error" not in step
        if step.get("uses") == SAVE:
            assert step["if"] == "always() && steps.metadata.outcome == 'success'"
    for job in workflow["jobs"].values():
        assert job["permissions"]["actions"] in {"read", "write"}


def test_scan_workflows_only_use_the_shared_actions() -> None:
    """No workflow may upload or download the database on its own."""
    for path in WORKFLOWS.glob("*.yml"):
        for step in _steps(_load(path)):
            assert (step.get("with") or {}).get("name") != "validation-metadata", path
    assert len(WRITERS) >= 10


def test_scheduled_slots_do_not_clash() -> None:
    """Scans can take two hours, so daily slots must be at least that far apart."""
    starts = []
    for path in READERS:
        # YAML reads the key "on" as True.
        for entry in (_load(path)[True].get("schedule")) or []:
            minute, hour, day, *_ = entry["cron"].split()
            if day == "*":
                assert hour.isdigit(), f"{path.name} runs more than once a day"
                starts.append(int(hour) * 60 + int(minute))
    starts.sort()
    gaps = [later - earlier for earlier, later in zip(starts, starts[1:])]
    assert min(gaps) >= 120
    assert starts[0] + 24 * 60 - starts[-1] >= 120


def test_issue_trigger_covers_every_prefix() -> None:
    """The workflow filter must list the same prefixes as the handler."""
    path = WORKFLOWS / "issue-triggered-validation.yml"
    condition = _load(path)["jobs"]["check-and-process-issues"]["if"]
    for config in TRIGGER_CONFIGS:
        assert f"startsWith(github.event.issue.title, '{config.prefix}')" in condition
    assert condition.count("startsWith(") == len(TRIGGER_CONFIGS)


def test_save_uploads_the_checked_copy() -> None:
    """The live file must not be uploaded, because a cancelled scan may be using it."""
    steps = _load(Path(SAVE) / "action.yml")["runs"]["steps"]
    assert 'snapshot data/metadata.db "$COPY"' in steps[0]["run"]
    assert 'check "$COPY"' in steps[0]["run"]
    assert steps[1]["with"]["path"] == "${{ runner.temp }}/metadata-copy/metadata.db"
