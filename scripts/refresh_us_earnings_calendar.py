"""Fetch the US earnings calendar from Alpha Vantage and, with --save, store it
for the app to read (ST-12, BLG-OPS-238).

Alpha Vantage refused production's first request from Render on 2026-12-23,
while the same request from GitHub's runners worked, so
.github/workflows/us-earnings-calendar-refresh.yml keeps the stored calendar
fresh. The app still fetches for itself when the stored one is a day old.

A refusal can last only moments (one of four requests sent together was
refused, then answered a minute later), so each run tries twice.

Reads ALPHA_VANTAGE_API_KEY and, with --save, DATABASE_URL. It writes the one
row of us_earnings_calendar, in one statement, and only with a full calendar in
hand: a refusal leaves the stored one alone. Neither secret is ever printed.
Exit codes: 0 fetched (and stored, with --save); 1 anything else.
"""
import argparse
import json
import logging
import os
import sys
import time
from pathlib import Path

if "--save" not in sys.argv:
    # The database module wants a URL when it is imported. Nothing connects to it.
    os.environ.setdefault("DATABASE_URL", "postgresql://unused:unused@localhost:5432/unused")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import database  # noqa: E402
from services import us_earnings_calendar as calendar  # noqa: E402

ATTEMPTS = 2
WAIT_SECONDS = 60

# The app creates the table (data_model.md DS-50); this never does.
SAVE = """
    INSERT INTO us_earnings_calendar (id, last_attempt_at, fetched_at, dates)
    VALUES (1, NOW(), NOW(), %s)
    ON CONFLICT (id) DO UPDATE
    SET last_attempt_at = EXCLUDED.last_attempt_at, fetched_at = EXCLUDED.fetched_at, dates = EXCLUDED.dates
"""


def fetch():
    """The calendar, or None when every attempt failed. _fetch logs why."""
    key = calendar._api_key()
    if not key:
        print("::error::ALPHA_VANTAGE_API_KEY is not set")
        return None
    for attempt in range(ATTEMPTS):
        if attempt:
            time.sleep(WAIT_SECONDS)
        dates = calendar._fetch(key)
        if dates is not None:
            return dates
    print("::error::Alpha Vantage returned no earnings calendar")
    return None


def save(dates):
    with database.get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(SAVE, (json.dumps(dates),))
        conn.commit()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Refresh the stored US earnings calendar.")
    parser.add_argument("--save", action="store_true", help="store it in DATABASE_URL (default: fetch only)")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.WARNING, format="%(message)s")

    if args.save and not os.environ.get("DATABASE_URL"):
        print("::error::--save needs DATABASE_URL")
        return 1
    dates = fetch()
    if dates is None:
        return 1
    first, last = min(d[0] for d in dates.values()), max(d[-1] for d in dates.values())
    print(f"Calendar received: {len(dates)} companies, reports from {first} to {last}")
    if not args.save:
        print("Not stored (fetch only)")
        return 0
    try:
        save(dates)
    except Exception as exc:
        # The class only: the text can hold the database host.
        print(f"::error::the calendar was not stored ({type(exc).__name__})")
        return 1
    print("Stored")
    return 0


if __name__ == "__main__":
    sys.exit(main())
