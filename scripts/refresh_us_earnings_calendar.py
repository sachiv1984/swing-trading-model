"""Fetch the US earnings calendar from Alpha Vantage (ST-12, BLG-OPS-238).

Alpha Vantage refused production's first request from Render on 2026-12-23,
although the same request works elsewhere, so a scheduled GitHub job is to
fetch the calendar instead. This version only fetches: it writes nothing.

Reads ALPHA_VANTAGE_API_KEY. The key is never printed.
Exit codes: 0 a calendar was returned; 1 refused, unreadable or no key.
"""
import logging
import os
import sys
import time
from pathlib import Path

# The database module wants a URL when it is imported. Nothing connects to it.
os.environ.setdefault("DATABASE_URL", "postgresql://unused:unused@localhost:5432/unused")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from services import us_earnings_calendar as calendar  # noqa: E402

ATTEMPTS = 2
WAIT_SECONDS = 60


def fetch():
    """The calendar, or None when every attempt was refused. _fetch logs why."""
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


def main():
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    dates = fetch()
    if dates is None:
        return 1
    first, last = min(d[0] for d in dates.values()), max(d[-1] for d in dates.values())
    print(f"Calendar received: {len(dates)} companies, reports from {first} to {last}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
