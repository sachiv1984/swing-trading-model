"""
ST-14 (BLG-OPS-166, EPIC-04, v9.6): Nightly trailing-stop update
dead-man's-switch.

Tests the pure comparison logic in
scripts/check_nightly_stop_update_staleness.py directly (no live API call
needed -- is_nightly_stop_update_overdue() takes plain values). This is the
"simulated missed run" AC-01 evidence: a deliberately-stale case exercises
the exact alert path without ever calling the real
POST /positions/nightly-stop-update endpoint, so live stops are never
disturbed (RISK-04). AC-02 ("a successful run clears it") is the mirror
case: a recent, "ok"-status run is not overdue.
"""
import sys
import pytest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from check_nightly_stop_update_staleness import (  # noqa: E402
    is_nightly_stop_update_overdue,
    latest_due_slot,
)


def utc(text):
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc)


# 2026-12-14 is a Monday. Slots: weekdays 22:30 UTC, due 26 hours later.
@pytest.mark.parametrize("now, slot", [
    ("2026-12-16T00:29", "2026-12-11T22:30"),  # Monday's slot is 25h59m old: Friday's is the last one due
    ("2026-12-16T00:30", "2026-12-14T22:30"),  # exactly 26 h: Monday's is due
    ("2026-12-19T12:00", "2026-12-17T22:30"),  # Saturday midday: Friday's is not due yet
    ("2026-12-20T00:30", "2026-12-18T22:30"),
    ("2026-12-21T23:00", "2026-12-18T22:30"),  # Monday night: still Friday's
    ("2027-01-01T12:00", "2026-12-30T22:30"),  # across a year end
])
def test_latest_due_slot(now, slot):
    assert latest_due_slot(utc(now)) == utc(slot)


@pytest.mark.parametrize("last_run, now, overdue", [
    # Production completion times (GitHub runs, December 2026).
    ("2026-12-17T02:35", "2026-12-17T06:00", False),
    ("2026-12-19T01:26", "2026-12-21T18:00", False),  # a weekend: 64 h, but no run was due
    ("2026-12-12T11:53", "2026-12-14T20:00", False),  # Friday's run finished on Saturday
    ("2026-12-03T21:37", "2026-12-04T00:35", False),  # the slowest: 23.1 h after Wednesday's slot
    # Missed runs.
    ("2026-12-15T23:00", "2026-12-18T00:29", False),  # Wednesday's is not due yet
    ("2026-12-15T23:00", "2026-12-18T00:30", True),   # AC-01: Wednesday's was missed
    ("2026-12-17T23:00", "2026-12-20T00:30", True),   # Friday's was missed: seen on Sunday
    ("2026-12-14T12:00", "2026-12-16T00:30", True),   # a manual run at noon does not cover that night
])
def test_overdue_against_the_weekday_schedule(last_run, now, overdue):
    result, reason = is_nightly_stop_update_overdue(utc(last_run), "ok", utc(now))
    assert result is overdue
    assert utc(last_run).isoformat() in reason


@pytest.mark.parametrize("last_status", ["never_run", "error", None])
def test_no_recorded_run_is_overdue(last_status):
    """The last run survives a restart (BLG-OPS-239), so none recorded is an alert again."""
    overdue, reason = is_nightly_stop_update_overdue(None, last_status, datetime.now(timezone.utc))
    assert overdue is True
    assert "no trailing_stop run is recorded" in reason


def test_most_recent_run_errored_is_overdue_at_once():
    now = datetime.now(timezone.utc)
    overdue, reason = is_nightly_stop_update_overdue(now - timedelta(hours=1), "error", now)
    assert overdue is True
    assert "did not succeed" in reason and "error" in reason


def test_custom_threshold_is_respected():
    args = (utc("2026-12-14T23:00"), "ok", utc("2026-12-16T23:00"))
    assert is_nightly_stop_update_overdue(*args)[0] is False  # Tuesday's slot: 24.5 h old
    assert is_nightly_stop_update_overdue(*args, threshold_hours=24)[0] is True


# ST-21 (BLG-OPS-227, v9.20): the free-plan instance sleeps, and the 30 s read
# timed out in 28 of the last 30 runs. main() wakes it first.
def test_main_wakes_the_api_before_reading_scheduler_health(monkeypatch):
    from unittest.mock import patch

    import check_nightly_stop_update_staleness as staleness

    order = []
    monkeypatch.setenv("API_URL", "https://api.example")
    monkeypatch.setenv("API_KEY", "k")
    monkeypatch.setattr(sys, "argv", ["check"])
    recent = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
    with patch.object(staleness, "warm_up", side_effect=lambda url, **kw: order.append(("warm", url))), \
         patch.object(staleness, "get_scheduler_health", side_effect=lambda url, key: order.append(("read", url)) or {
             "jobs": {"trailing_stop": {"last_run_utc": recent, "last_status": "ok"}}}):
        try:
            staleness.main()
        except SystemExit as exc:
            assert exc.code == 0
    assert order == [("warm", "https://api.example"), ("read", "https://api.example")]
