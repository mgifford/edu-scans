"""Unit tests for the Google Lighthouse scanner service."""

from __future__ import annotations

import asyncio
import json
import subprocess
import sys
import time as time_mod
from unittest.mock import MagicMock, patch

import pytest

from src.services.lighthouse_scanner import (
    LighthouseScanResult,
    LighthouseScanner,
    _parse_lighthouse_output,
)


# ---------------------------------------------------------------------------
# _parse_lighthouse_output
# ---------------------------------------------------------------------------

def _make_lighthouse_json(
    performance: float | None = 0.95,
    accessibility: float | None = 0.87,
    best_practices: float | None = 1.0,
    seo: float | None = 0.92,
    pwa: float | None = 0.0,
) -> str:
    """Build a minimal Lighthouse JSON output string."""
    categories = {}
    if performance is not None:
        categories["performance"] = {"score": performance}
    if accessibility is not None:
        categories["accessibility"] = {"score": accessibility}
    if best_practices is not None:
        categories["best-practices"] = {"score": best_practices}
    if seo is not None:
        categories["seo"] = {"score": seo}
    if pwa is not None:
        categories["pwa"] = {"score": pwa}
    return json.dumps({"categories": categories})


def test_parse_lighthouse_output_all_scores():
    """All five category scores should be extracted correctly."""
    raw = _make_lighthouse_json(
        performance=0.95, accessibility=0.87, best_practices=1.0, seo=0.92, pwa=0.0
    )
    scores = _parse_lighthouse_output(raw)
    assert scores["performance"] == pytest.approx(0.95)
    assert scores["accessibility"] == pytest.approx(0.87)
    assert scores["best-practices"] == pytest.approx(1.0)
    assert scores["seo"] == pytest.approx(0.92)
    assert scores["pwa"] == pytest.approx(0.0)


def test_parse_lighthouse_output_missing_category():
    """A missing category key should return None for that score."""
    raw = json.dumps({"categories": {"performance": {"score": 0.80}}})
    scores = _parse_lighthouse_output(raw)
    assert scores["performance"] == pytest.approx(0.80)
    assert scores["accessibility"] is None
    assert scores["best-practices"] is None
    assert scores["seo"] is None
    assert scores["pwa"] is None


def test_parse_lighthouse_output_invalid_json():
    """Invalid JSON should raise ValueError."""
    with pytest.raises(ValueError, match="Invalid JSON"):
        _parse_lighthouse_output("not json at all")


def test_parse_lighthouse_output_no_categories():
    """JSON without 'categories' key should raise ValueError."""
    with pytest.raises(ValueError, match="no 'categories' key"):
        _parse_lighthouse_output(json.dumps({"audits": {}}))


# ---------------------------------------------------------------------------
# LighthouseScanner.scan_url
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_scan_url_success():
    """Successful scan should return all category scores."""
    scanner = LighthouseScanner(timeout_seconds=60)
    raw = _make_lighthouse_json(
        performance=0.9, accessibility=0.85, best_practices=0.95, seo=0.88, pwa=0.3
    )

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        result = await scanner.scan_url("https://gov.example/")

    assert result.url == "https://gov.example/"
    assert result.performance_score == pytest.approx(0.9)
    assert result.accessibility_score == pytest.approx(0.85)
    assert result.best_practices_score == pytest.approx(0.95)
    assert result.seo_score == pytest.approx(0.88)
    assert result.pwa_score == pytest.approx(0.3)
    assert result.error_message is None
    assert result.scanned_at is not None


@pytest.mark.asyncio
async def test_scan_url_lighthouse_not_found():
    """FileNotFoundError should yield an informative error message."""
    scanner = LighthouseScanner()

    with patch.object(scanner, "_run_lighthouse", side_effect=FileNotFoundError()):
        result = await scanner.scan_url("https://gov.example/")

    assert result.performance_score is None
    assert result.error_message is not None
    assert "npm install -g lighthouse" in result.error_message


@pytest.mark.asyncio
async def test_scan_url_timeout():
    """TimeoutExpired should yield a timeout error message."""
    scanner = LighthouseScanner(timeout_seconds=30)

    with patch.object(
        scanner,
        "_run_lighthouse",
        side_effect=subprocess.TimeoutExpired(cmd=["lighthouse"], timeout=30),
    ):
        result = await scanner.scan_url("https://slow.gov/")

    assert result.performance_score is None
    assert result.error_message is not None
    assert "timed out" in result.error_message


@pytest.mark.asyncio
async def test_scan_url_non_zero_exit():
    """CalledProcessError should yield an error message with the exit code."""
    scanner = LighthouseScanner()

    with patch.object(
        scanner,
        "_run_lighthouse",
        side_effect=subprocess.CalledProcessError(
            returncode=1,
            cmd=["lighthouse"],
            output="",
            stderr="Chrome could not be launched",
        ),
    ):
        result = await scanner.scan_url("https://error.gov/")

    assert result.performance_score is None
    assert result.error_message is not None
    assert "1" in result.error_message


@pytest.mark.asyncio
async def test_scan_url_invalid_json_output():
    """Invalid JSON from Lighthouse should yield a parse error message."""
    scanner = LighthouseScanner()

    with patch.object(scanner, "_run_lighthouse", return_value="garbage output"):
        result = await scanner.scan_url("https://gov.example/")

    assert result.performance_score is None
    assert result.error_message is not None
    assert "Invalid JSON" in result.error_message


# ---------------------------------------------------------------------------
# LighthouseScanner.scan_urls_batch
# ---------------------------------------------------------------------------

@pytest.mark.asyncio
async def test_scan_urls_batch_returns_all_results():
    """Batch scan should return a result for every provided URL."""
    scanner = LighthouseScanner()
    urls = ["https://gov1.example/", "https://gov2.example/"]
    raw = _make_lighthouse_json()

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        results = await scanner.scan_urls_batch(urls, rate_limit_per_second=0)

    assert len(results) == 2
    for url in urls:
        assert url in results
        assert results[url].error_message is None


@pytest.mark.asyncio
async def test_scan_urls_batch_on_result_callback():
    """on_result callback should be called once per URL."""
    scanner = LighthouseScanner()
    urls = ["https://gov1.example/", "https://gov2.example/"]
    raw = _make_lighthouse_json()
    collected: list[LighthouseScanResult] = []

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        await scanner.scan_urls_batch(
            urls,
            rate_limit_per_second=0,
            on_result=collected.append,
        )

    assert len(collected) == 2
    assert {r.url for r in collected} == set(urls)


@pytest.mark.asyncio
async def test_scan_urls_batch_stops_early_when_budget_exhausted():
    """Scanning should stop when the time budget is nearly used up."""
    scanner = LighthouseScanner()
    urls = ["https://gov1.example/", "https://gov2.example/", "https://gov3.example/"]
    raw = _make_lighthouse_json()

    # Simulate budget almost exhausted: 9970 s elapsed of 10000 s budget.
    # safety_buffer=60 s → threshold=9940 s, already exceeded → no tasks run.
    elapsed_start = time_mod.monotonic() - 9970

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        results = await scanner.scan_urls_batch(
            urls,
            rate_limit_per_second=0,
            max_runtime_seconds=10000,
            start_time=elapsed_start,
        )

    assert len(results) == 0


@pytest.mark.asyncio
async def test_scan_urls_batch_queued_tasks_bail_when_budget_expires():
    """Tasks queued behind the semaphore should not scan after budget expires.

    With high submission rates and low concurrency, many tasks can be queued
    waiting for the semaphore long after the budget has expired.  The fix adds
    a pre-semaphore budget check so those tasks drain immediately instead of
    waiting for a semaphore slot and then running Lighthouse.
    """
    scanner = LighthouseScanner()
    # Use concurrency=1 so URLs 2-5 queue while URL 1 holds the semaphore.
    urls = [f"https://gov{i}.example/" for i in range(5)]

    scanned_urls: list[str] = []
    # 9970 s already elapsed of a 10000 s budget; safety_buffer=60 s means the
    # threshold (9940 s) is already exceeded — all tasks should bail out.
    budget_seconds = 10_000.0
    elapsed_start = time_mod.monotonic() - (budget_seconds - 30)

    async def _mock_scan_url(url: str) -> LighthouseScanResult:
        scanned_urls.append(url)
        await asyncio.sleep(0)  # yield so queued tasks can check budget
        return LighthouseScanResult(url=url, scanned_at="2026-01-01T00:00:00+00:00")

    with patch.object(scanner, "scan_url", side_effect=_mock_scan_url):
        results = await scanner.scan_urls_batch(
            urls,
            rate_limit_per_second=0,
            max_runtime_seconds=budget_seconds,
            start_time=elapsed_start,
            concurrency=1,
        )

    # Budget is exhausted before tasks can acquire the semaphore; nothing runs.
    assert len(results) == 0
    assert scanned_urls == []


@pytest.mark.asyncio
async def test_scan_urls_batch_no_max_runtime_scans_all():
    """All URLs should be scanned when max_runtime_seconds is None."""
    scanner = LighthouseScanner()
    urls = ["https://gov1.example/", "https://gov2.example/", "https://gov3.example/"]
    raw = _make_lighthouse_json()

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        results = await scanner.scan_urls_batch(
            urls,
            rate_limit_per_second=0,
            max_runtime_seconds=None,
        )

    assert len(results) == 3


@pytest.mark.asyncio
async def test_scan_urls_batch_cancels_pending_tasks_on_timeout():
    """Tasks submitted before a time-budget break are cancelled, not left running."""
    scanner = LighthouseScanner()
    urls = [f"https://gov{i}.example/" for i in range(10)]
    raw = _make_lighthouse_json()

    # Budget almost exhausted before we even start (only ~30 s left, safety = 60 s).
    past_start_time = time_mod.monotonic() - 9970

    with patch.object(scanner, "_run_lighthouse", return_value=raw):
        results = await scanner.scan_urls_batch(
            urls,
            rate_limit_per_second=0,
            max_runtime_seconds=10000,
            start_time=past_start_time,
            concurrency=2,
        )

    # No tasks should have run (budget already expired before submission loop starts).
    assert len(results) == 0


# ---------------------------------------------------------------------------
# LighthouseScanner._build_command
# ---------------------------------------------------------------------------

def test_build_command_includes_url():
    """The built command must include the target URL."""
    scanner = LighthouseScanner()
    cmd = scanner._build_command("https://example.gov/", "/tmp/out.json")
    assert any(arg == "https://example.gov/" for arg in cmd)


def test_build_command_json_output():
    """The built command must request JSON output to a file path."""
    scanner = LighthouseScanner()
    cmd = scanner._build_command("https://example.gov/", "/tmp/out.json")
    assert "--output=json" in cmd
    assert "--output-path=/tmp/out.json" in cmd
    # stdout is no longer used — output goes to a temp file to avoid the
    # 64 KB Linux pipe-buffer limit that caused JSON truncation errors.
    assert "--output-path=stdout" not in cmd


def test_build_command_extra_args():
    """Extra args passed to the constructor should appear in the command."""
    scanner = LighthouseScanner(extra_args=["--only-categories=accessibility"])
    cmd = scanner._build_command("https://example.gov/", "/tmp/out.json")
    assert "--only-categories=accessibility" in cmd


def test_build_command_custom_chrome_flags():
    """Custom chrome-flags should be forwarded to the command."""
    scanner = LighthouseScanner(chrome_flags="--headless --disable-gpu")
    cmd = scanner._build_command("https://example.gov/", "/tmp/out.json")
    assert any("--headless --disable-gpu" in arg for arg in cmd)


# ---------------------------------------------------------------------------
# LighthouseScanner._run_command
# ---------------------------------------------------------------------------

def test_run_command_lets_a_timed_out_process_clean_up(tmp_path):
    """A timeout must send SIGTERM, so that Lighthouse can close Chrome."""
    marker = tmp_path / "cleaned-up"
    script = (
        "import pathlib, signal, sys, time\n"
        "def stop(*_):\n"
        f"    pathlib.Path({str(marker)!r}).touch()\n"
        "    sys.exit(143)\n"
        "signal.signal(signal.SIGTERM, stop)\n"
        "time.sleep(60)\n"
    )
    scanner = LighthouseScanner(timeout_seconds=2)

    with pytest.raises(subprocess.TimeoutExpired):
        scanner._run_command([sys.executable, "-c", script])

    assert marker.exists()


def test_run_command_kills_a_process_that_ignores_the_request():
    """A process that ignores SIGTERM must not block the scan."""
    script = (
        "import signal, time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
        "time.sleep(60)\n"
    )
    scanner = LighthouseScanner(timeout_seconds=2)
    started = time_mod.monotonic()

    with patch("src.services.lighthouse_scanner.STOP_GRACE_SECONDS", 1):
        with pytest.raises(subprocess.TimeoutExpired):
            scanner._run_command([sys.executable, "-c", script])

    assert time_mod.monotonic() - started < 30


@pytest.mark.asyncio
async def test_scan_urls_batch_stops_queued_urls_during_the_run():
    """URLs still queued when the time budget runs out must not be scanned."""
    scanner = LighthouseScanner()
    urls = [f"https://site{i}.example/" for i in range(50)]

    async def _mock_scan_url(url: str) -> LighthouseScanResult:
        await asyncio.sleep(0.2)
        return LighthouseScanResult(url=url, scanned_at="2026-01-01T00:00:00+00:00")

    # The scanner keeps a 60 s safety buffer, so this leaves about 1 s to scan.
    with patch.object(scanner, "scan_url", side_effect=_mock_scan_url):
        results = await scanner.scan_urls_batch(
            urls, rate_limit_per_second=0, max_runtime_seconds=61, concurrency=1
        )

    assert 0 < len(results) < 20
