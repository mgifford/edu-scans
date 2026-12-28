"""Tests for the scan database safety checks."""

from __future__ import annotations

import sqlite3
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

from scripts import metadata_db
from src.storage.schema import initialize_schema

TABLE = "url_third_party_js_results"


def _artifact(run_id: int, created_at: str, **overrides: Any) -> dict[str, Any]:
    """Return an artifact entry shaped like the GitHub API response."""
    run = {"id": run_id, "head_branch": "main", "repository_id": 1}
    run["head_repository_id"] = overrides.pop("head_repository_id", 1)
    run["head_branch"] = overrides.pop("head_branch", "main")
    return {"created_at": created_at, "expired": False, "workflow_run": run, **overrides}


def _database(path: Path, rows: int = 3000) -> Path:
    """Create a scan database with some results in it."""
    initialize_schema(f"sqlite:///{path}")
    conn = sqlite3.connect(path)
    conn.executemany(
        f"INSERT INTO {TABLE} (url, country_code, scan_id, scanned_at) "
        "VALUES (?, 'TEST', 'scan-1', '2026-12-01')",
        [(f"https://example.org/{number}",) for number in range(rows)],
    )
    conn.commit()
    conn.close()
    return path


def _damage(path: Path) -> None:
    """Overwrite one page that holds table rows."""
    conn = sqlite3.connect(path)
    page_size = conn.execute("PRAGMA page_size").fetchone()[0]
    conn.close()
    data = bytearray(path.read_bytes())
    # Page type 13 is a table leaf; the same URL also appears in index pages.
    start = next(
        offset
        for offset in range(page_size, len(data), page_size)
        if data[offset] == 13
        and b"https://example.org/1500" in data[offset : offset + page_size]
    )
    data[start : start + page_size] = b"\xff" * page_size
    path.write_bytes(data)


def test_latest_run_id_picks_the_newest_copy() -> None:
    """The newest artifact wins, whatever order the API returns."""
    payload = {
        "artifacts": [
            _artifact(1, "2026-12-01T00:00:00Z"),
            _artifact(3, "2026-12-03T00:00:00Z"),
            _artifact(2, "2026-12-02T00:00:00Z"),
        ]
    }
    assert metadata_db.latest_run_id(payload, "main") == 3


def test_latest_run_id_ignores_unusable_copies() -> None:
    """Expired copies, other branches and forks are never used."""
    payload = {
        "artifacts": [
            _artifact(1, "2026-12-01T00:00:00Z"),
            _artifact(2, "2026-12-02T00:00:00Z", expired=True),
            _artifact(3, "2026-12-03T00:00:00Z", head_branch="test"),
            _artifact(4, "2026-12-04T00:00:00Z", head_repository_id=9),
        ]
    }
    assert metadata_db.latest_run_id(payload, "main") == 1
    assert metadata_db.latest_run_id({"artifacts": []}, "main") is None


def test_latest_run_id_rejects_an_error_response() -> None:
    """An API error must not look like "there is no database yet"."""
    with pytest.raises(KeyError):
        metadata_db.latest_run_id({"message": "Server Error"}, "main")


def test_check_accepts_a_healthy_database(tmp_path: Path) -> None:
    """A database with results passes."""
    assert metadata_db.find_problems(_database(tmp_path / "metadata.db")) == []


def test_check_rejects_missing_empty_and_damaged_files(tmp_path: Path) -> None:
    """None of these may be used or uploaded."""
    assert metadata_db.find_problems(tmp_path / "missing.db")
    assert not (tmp_path / "missing.db").exists()
    (tmp_path / "empty.db").touch()
    assert metadata_db.find_problems(tmp_path / "empty.db")
    (tmp_path / "text.db").write_text("not a database" * 100)
    assert metadata_db.find_problems(tmp_path / "text.db")
    damaged = _database(tmp_path / "damaged.db")
    _damage(damaged)
    assert metadata_db.main(["check", str(damaged)]) == 1


def test_repair_keeps_readable_rows(tmp_path: Path) -> None:
    """Only the rows on the damaged page are lost, and the result is healthy."""
    damaged = _database(tmp_path / "damaged.db")
    _damage(damaged)
    original = damaged.read_bytes()
    repaired = tmp_path / "repaired.db"

    report = metadata_db.repair(damaged, repaired)

    assert metadata_db.find_problems(repaired) == []
    assert 2800 < report[TABLE]["copied"] < 3000
    conn = sqlite3.connect(repaired)
    urls = {row[0] for row in conn.execute(f"SELECT url FROM {TABLE}")}
    conn.close()
    assert len(urls) == report[TABLE]["copied"]
    assert {"https://example.org/0", "https://example.org/2999"} <= urls
    assert damaged.read_bytes() == original


def test_repair_never_overwrites_a_file(tmp_path: Path) -> None:
    """The target must be new, so a good database cannot be replaced by mistake."""
    database = _database(tmp_path / "metadata.db", rows=1)
    with pytest.raises(FileExistsError):
        metadata_db.repair(database, database)


def test_snapshot_is_healthy_while_a_scan_is_still_writing(tmp_path: Path) -> None:
    """A cancelled scan can keep writing while the database is being saved."""
    database = _database(tmp_path / "metadata.db")
    script = (
        "import itertools, sqlite3, sys\n"
        "conn = sqlite3.connect(sys.argv[1], timeout=30)\n"
        "for i in itertools.count():\n"
        f"    conn.execute('INSERT INTO {TABLE} (url, country_code, scan_id, scanned_at)'\n"
        "                 ' VALUES (?, ?, ?, ?)', (f'https://new.example/{i}', 'X', 's', 't'))\n"
        "    conn.commit()\n"
        "    if i == 0:\n"
        "        print('writing', flush=True)\n"
    )
    with subprocess.Popen(
        [sys.executable, "-c", script, str(database)], stdout=subprocess.PIPE
    ) as writer:
        try:
            assert writer.stdout.readline()
            for number in range(5):
                copy = tmp_path / f"copy{number}" / "metadata.db"
                metadata_db.snapshot(database, copy)
                assert metadata_db.find_problems(copy) == []
            assert writer.poll() is None
        finally:
            writer.kill()

    conn = sqlite3.connect(copy)
    assert conn.execute(f"SELECT count(*) FROM {TABLE}").fetchone()[0] > 3000
    conn.close()


def test_snapshot_fails_clearly(tmp_path: Path) -> None:
    """A missing or unreadable database must stop the save."""
    copy = tmp_path / "copy.db"
    assert metadata_db.main(["snapshot", str(tmp_path / "missing.db"), str(copy)]) == 1
    assert not copy.exists()
    (tmp_path / "text.db").write_text("not a database" * 100)
    assert metadata_db.main(["snapshot", str(tmp_path / "text.db"), str(copy)]) == 1
