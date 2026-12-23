#!/usr/bin/env python3
"""
Nightly Trailing-Stop Update Dead-Man's-Switch (ST-14, BLG-OPS-166, EPIC-04, v9.6).

Alerts when a scheduled nightly trailing-stop run (the `trailing_stop` entry
in `GET /health/scheduler`) has not succeeded within a threshold window
(default 26 hours after its slot: 22:30 UTC, Monday to Friday, per
.github/workflows/nightly-stop-update.yml). Read-only: this script only ever
queries GET /health/scheduler, it never calls POST
/positions/nightly-stop-update itself, so it cannot disturb live stops
(RISK-04).

Follows the same pure-comparison-logic pattern as
scripts/check_si05_digest_staleness.py (BLG-OPS-130, v8.3): the staleness
decision itself (`is_nightly_stop_update_overdue`) takes plain values and
does no I/O, so ST-14's AC-01 ("a simulated missed run raises the alert
within the window") is satisfied by a deliberately-stale unit test case
(tests/test_nightly_stop_update_staleness.py), not by exercising the live
workflow or disturbing a real position's stop.

The window runs from each weekday slot, not from the last run (ST-13,
BLG-OPS-239, v9.21). The job does not run at weekends, so a flat 26 hours
since the last run was exceeded every weekend. GitHub also starts scheduled
runs late: the slowest of the 68 runs from 2026-09-18 to 2026-12-23 finished
23.1 hours after its slot.

No run recorded is OVERDUE. The last run is stored in the database
(nightly_job_runs), so it survives the restarts of Render's free plan. If the
API could not read the table (`status_source: "memory"`), the alert says so.

Usage:
    API_URL=... API_KEY=... python3 scripts/check_nightly_stop_update_staleness.py
"""
import argparse
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from api_warm_up import warm_up  # noqa: E402  (ST-21, BLG-OPS-227: the free instance sleeps)

DEFAULT_THRESHOLD_HOURS = 26  # after each weekday slot; late starts of up to 23.1 h were seen
SLOT_HOUR, SLOT_MINUTE = 22, 30  # nightly-stop-update.yml: 30 22 * * 1-5 (UTC)


def _edge_headers():
    """X-Edge-Secret for the production API behind the access layer (ST-09,
    BLG-SEC-48): set from EDGE_SHARED_SECRET when the workflow provides it."""
    secret = os.environ.get("EDGE_SHARED_SECRET")
    return {"X-Edge-Secret": secret} if secret else {}


def get_scheduler_health(api_url, api_key, timeout=30):
    """Fetch GET /health/scheduler from the live API. Read-only -- never
    calls the trailing-stop update endpoint itself (RISK-04)."""
    resp = requests.get(
        f"{api_url.rstrip('/')}/health/scheduler",
        headers={"X-API-Key": api_key, **_edge_headers()},
        timeout=timeout,
    )
    resp.raise_for_status()
    return resp.json()


def latest_due_slot(now, threshold_hours=DEFAULT_THRESHOLD_HOURS):
    """The newest weekday 22:30 UTC slot that is at least `threshold_hours`
    old, so its run should have succeeded by `now`."""
    latest = now.astimezone(timezone.utc) - timedelta(hours=threshold_hours)
    slot = latest.replace(hour=SLOT_HOUR, minute=SLOT_MINUTE, second=0, microsecond=0)
    if slot > latest:
        slot -= timedelta(days=1)
    while slot.weekday() > 4:
        slot -= timedelta(days=1)
    return slot


def is_nightly_stop_update_overdue(last_run_utc, last_status, now, threshold_hours=DEFAULT_THRESHOLD_HOURS):
    """Pure comparison logic -- no I/O. Returns (overdue, reason).

    A most-recent run whose own status is not "ok" is overdue at once: the
    last recorded attempt is the only success signal this endpoint tracks, so
    a failed attempt means no success is currently on record.
    """
    if last_run_utc is None:
        return True, "no trailing_stop run is recorded"

    if last_status != "ok":
        return True, (
            f"most recent trailing_stop run ({last_run_utc.isoformat()}) did not succeed "
            f"(last_status={last_status!r})"
        )

    slot = latest_due_slot(now, threshold_hours)
    last = f"last successful trailing_stop run was {last_run_utc.isoformat()}"
    if last_run_utc < slot:
        return True, (
            f"{last}; the run due {slot.isoformat()} has not succeeded within {threshold_hours} hours"
        )
    return False, f"{last}, covering the run due {slot.isoformat()}"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--threshold-hours", type=int, default=DEFAULT_THRESHOLD_HOURS)
    args = parser.parse_args()

    api_url = os.getenv("API_URL")
    api_key = os.getenv("API_KEY")
    if not api_url or not api_key:
        raise SystemExit("API_URL and API_KEY must be set.")

    # ST-21 (BLG-OPS-227, v9.20): wake the free-plan instance first. Without
    # it the 30 s read timed out in 28 of the last 30 runs (2026-12-22).
    warm_up(api_url, label="production")
    health = get_scheduler_health(api_url, api_key)
    job = health.get("jobs", {}).get("trailing_stop", {})
    last_run_raw = job.get("last_run_utc")
    last_status = job.get("last_status", "never_run")
    last_run_utc = datetime.fromisoformat(last_run_raw) if last_run_raw else None
    now = datetime.now(timezone.utc)

    overdue, reason = is_nightly_stop_update_overdue(last_run_utc, last_status, now, args.threshold_hours)

    if overdue and health.get("status_source") == "memory":
        reason += " (the API could not read its stored runs, so this covers only runs since its last restart)"

    status = "OVERDUE" if overdue else "OK"
    print(f"[{status}] nightly trailing_stop update: {reason}")

    if overdue:
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
