#!/usr/bin/env python3
"""Alert when a data-provider feature had failures and no success for a whole
trading day (ST-15, BLG-OPS-244, EPIC-02, v9.21).

Yahoo refused its session token from 2026-12-02, and nobody noticed until
2026-12-22: the weekly volume check (check_market_data_volume.py) compares
totals with a baseline, and the token back-off kept the failures low.

Reads one weekday's `api_call_log` rows from the database (read-only) and
groups them by service, feature and kind of request:

  - Yahoo prices ("/v8/finance/chart/...") are one kind.
  - Yahoo lookups (earnings, sector and quote data) are another: the session
    token request ("getcrumb") and the two requests that need the token. A
    token that was issued counts as success only when the feature made no
    lookup. The screener's refused tokens are left out: its fallback price
    request works without one, and it is refused on ordinary days.
  - Yahoo requests that need no token (search, fundamentals, consent and
    cookie pages) keep working while the token is refused, so they are a
    third kind and never hide a refusal. Consent and cookie pages are ignored.
  - Any other provider has one kind.

A group alerts when it has no success and its failures name at least two
different endpoints. yfinance sends a failed request twice, so two failures
on one endpoint can be a single bad ticker. Alpha Vantage and Alpaca news have
one endpoint for every symbol, so two failures are enough there.

After a refusal the app stops sending lookups for 24 hours (utils/yahoo_info),
so a day can pass with no failed lookup while Yahoo still refuses. The check
therefore also alerts when the newest page-load tokens, within
REFUSAL_WINDOW_DAYS, were refused at least REFUSAL_CONFIRM apart and none was
issued since.

Alpha Vantage answers a refused key with HTTP 200, which the log counts as a
success. The check therefore also alerts when the earnings calendar was asked
for that day but none was stored in the CALENDAR_STALE before that call.

The day checked is the latest weekday that has ended (UTC). GitHub starts
scheduled runs up to a day late, so the workflow runs just after midnight.

Exit 0: no silent outage, or the alert was sent. Exit 1: the check could not
run or the alert could not be sent, so GitHub's failure email is the notice.
"""
import argparse
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend" / "utils"))
sys.path.insert(0, str(ROOT / "scripts"))

from api_attribution import PROVIDER_SERVICES, YAHOO_TOKEN_PATH  # noqa: E402
from check_si05_digest_staleness import _clean_db_url  # noqa: E402
from telegram_notify import send_telegram  # noqa: E402

MIN_FAILED_ENDPOINTS = 2
ONE_ENDPOINT_SERVICES = {"alpha_vantage", "alpaca_news"}  # one URL serves every symbol
MIN_FAILURES = 2  # for those
YAHOO_PRICE_PATH = "/v8/finance/chart/"
YAHOO_LOOKUP_PATHS = ("/v10/finance/quoteSummary/", "/v7/finance/quote")
TOKEN_NOT_NEEDED = {"POST /screener/run"}  # screener_data_service._yahoo_fetch_ohlcv
REFUSAL_WINDOW_DAYS = 7
REFUSAL_CONFIRM = timedelta(minutes=1)
CALENDAR_STALE = timedelta(hours=36)  # refreshed daily, dropped after 3 days (us_earnings_calendar.MAX_AGE)

QUERY = """
    SELECT service, COALESCE(feature, 'unattributed') AS feature, endpoint, success, COUNT(*) AS calls
    FROM api_call_log
    WHERE service = ANY(%s) AND called_at >= %s AND called_at < %s
    GROUP BY 1, 2, 3, 4
"""
# The refused page-load tokens since the last one issued to anybody.
REFUSAL_QUERY = """
    WITH tokens AS (
        SELECT called_at, success, COALESCE(feature, '') AS feature
        FROM api_call_log
        WHERE service = 'yahoo' AND endpoint = %s AND called_at >= %s AND called_at < %s
    )
    SELECT MIN(called_at), MAX(called_at)
    FROM tokens
    WHERE NOT success AND NOT feature = ANY(%s)
      AND called_at > COALESCE((SELECT MAX(called_at) FROM tokens WHERE success), '-infinity')
"""
# One row at most: a calendar that was tried since the day began but is stale.
CALENDAR_QUERY = """
    SELECT fetched_at FROM us_earnings_calendar
    WHERE last_attempt_at >= %s AND (fetched_at IS NULL OR last_attempt_at - fetched_at >= %s)
"""


def last_ended_weekday(now):
    day = now.astimezone(timezone.utc).date() - timedelta(days=1)
    while day.weekday() > 4:
        day -= timedelta(days=1)
    return day


def fetch(database_url, day):
    """([(service, feature, endpoint, success, calls)] for one UTC day,
    when the current token refusal began or None, when the stale earnings
    calendar was stored: a time, "never", or None if it is not stale)."""
    import psycopg2

    start = datetime(day.year, day.month, day.day, tzinfo=timezone.utc)
    end = start + timedelta(days=1)
    conn = psycopg2.connect(_clean_db_url(database_url), connect_timeout=30)
    try:
        conn.set_session(readonly=True)
        with conn.cursor() as cur:
            cur.execute(QUERY, (list(PROVIDER_SERVICES), start, end))
            rows = cur.fetchall()
            cur.execute(REFUSAL_QUERY, (YAHOO_TOKEN_PATH, end - timedelta(days=REFUSAL_WINDOW_DAYS), end,
                                        list(TOKEN_NOT_NEEDED)))
            first, last = cur.fetchone()
            # The app creates this table on the first lookup that has a key.
            cur.execute("SELECT to_regclass('us_earnings_calendar') IS NOT NULL")
            stale = None
            if cur.fetchone()[0]:
                cur.execute(CALENDAR_QUERY, (start, CALENDAR_STALE))
                stale = cur.fetchone()
    finally:
        conn.close()
    refused_since = first if first and last - first >= REFUSAL_CONFIRM else None
    return rows, refused_since, (stale[0] or "never") if stale else None


def _kind(service, endpoint):
    """The kind of request, or None for one that says nothing about the provider."""
    if service != "yahoo":
        return "requests"
    if endpoint.startswith(YAHOO_PRICE_PATH):
        return "prices"
    if endpoint == YAHOO_TOKEN_PATH or endpoint.startswith(YAHOO_LOOKUP_PATHS):
        return "lookups"
    return None if endpoint == "/" or endpoint.startswith("/consent") else "other requests"


def find_outages(rows):
    """[(service, feature, kind, failures)] for every group with no success."""
    groups = defaultdict(lambda: {"ok": 0, "token_ok": 0, "lookups": 0, "failed": 0, "endpoints": set()})
    for service, feature, endpoint, success, calls in rows:
        kind = _kind(service, endpoint)
        token = service == "yahoo" and endpoint == YAHOO_TOKEN_PATH
        if kind is None or (token and feature in TOKEN_NOT_NEEDED):
            continue
        group = groups[(service, feature, kind)]
        if not token:
            group["lookups"] += calls
        if not success:
            group["failed"] += calls
            group["endpoints"].add(endpoint)
        elif token:
            group["token_ok"] += calls
        else:
            group["ok"] += calls

    def failed_enough(service, group):
        if service in ONE_ENDPOINT_SERVICES:
            return group["failed"] >= MIN_FAILURES
        return len(group["endpoints"]) >= MIN_FAILED_ENDPOINTS

    return sorted(
        (service, feature, kind, g["failed"])
        for (service, feature, kind), g in groups.items()
        if failed_enough(service, g) and not g["ok"] and (g["lookups"] or not g["token_ok"])
    )


def build_message(day, outages, refused_since=None, calendar_stored=None):
    lines = [f"Data provider outage on {day:%a %Y-%m-%d} (UTC)."]
    if outages:
        lines.append("Every request failed that day for:")
        lines += [f"- {feature}: {service} {kind}, {failed} failed" for service, feature, kind, failed in outages]
    if refused_since:
        lines.append(f"Yahoo has refused its session token since at least {refused_since:%a %Y-%m-%d}, "
                     "so earnings, sector and quote lookups may be missing.")
    if calendar_stored:
        stored = "has never been stored" if calendar_stored == "never" else f"was last stored {calendar_stored:%a %Y-%m-%d}"
        lines.append(f"Alpha Vantage's earnings calendar {stored}, although it was asked for. "
                     "Check the US Earnings Calendar Refresh runs on GitHub: US earnings dates may be missing.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--date", type=date.fromisoformat, help="UTC day to check (default: the last weekday that ended)")
    args = parser.parse_args()
    day = args.date or last_ended_weekday(datetime.now(timezone.utc))
    url = os.environ.get("PROD_DATABASE_URL")
    if not url:
        print("::error::PROD_DATABASE_URL is not set")
        return 1
    try:
        rows, refused_since, calendar_stored = fetch(url, day)
    except Exception as exc:
        # The class only: a connection error's text can hold the database host.
        print(f"::error::the database was not read ({type(exc).__name__})")
        return 1
    print(f"{day}: {sum(r[4] for r in rows)} provider calls")
    outages = find_outages(rows)
    if not outages and not refused_since and not calendar_stored:
        print("No provider feature failed all day.")
        return 0
    message = build_message(day, outages, refused_since, calendar_stored)
    print(message)
    try:
        send_telegram(message)
    except RuntimeError as exc:
        print(f"::error::{exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
