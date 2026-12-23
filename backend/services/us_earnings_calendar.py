"""
US earnings dates from Alpha Vantage's EARNINGS_CALENDAR
(ST-12, BLG-OPS-238, EPIC-02, v9.21).

Why: from 2026-12-02 Yahoo refused its session token to production, so every
earnings lookup failed. Alpha Vantage returns every US date it knows in one
CSV, so one call a day serves all symbols.

  - The key is ALPHA_VANTAGE_API_KEY. Without it, next_report_date() returns
    None and earnings_service uses Yahoo alone, as before.
  - The free key allows 25 calls a day and the free instance restarts often,
    so the calendar and the time of the last attempt are kept in the
    us_earnings_calendar table (data_model.md DS-50). Claiming an attempt is
    one atomic statement, so at most one call is made per RETRY_SECONDS, even
    across restarts.
  - A failed refresh keeps the last calendar for up to MAX_AGE, then drops it.
  - The calendar is not complete: on 2026-12-23 it had WDC, AAPL and INTC but
    not NVDA. A missing symbol is therefore "not known", never "no report".
  - The key travels in the URL, so an exception's text is never logged.
"""
import csv
import io
import logging
import os
import threading
import time
from datetime import date, datetime, timedelta, timezone
from typing import Dict, List, Optional, Tuple

import requests

from database import (
    claim_us_earnings_calendar_attempt, get_us_earnings_calendar, save_us_earnings_calendar,
)
from utils.upstream_call import get_timeout

logger = logging.getLogger(__name__)

URL = "https://www.alphavantage.co/query"
HORIZON = "6month"
REFRESH_AFTER = timedelta(hours=24)
MAX_AGE = timedelta(days=3)
RETRY_SECONDS = 2 * 60 * 60
# How long this process trusts what it last read before looking again.
RECHECK_SECONDS = 5 * 60
# A refusal, or a header with almost no rows, is not a calendar.
MIN_SYMBOLS = 100

Calendar = Dict[str, List[str]]

# Held while one thread refreshes. The others use the copy they have, or wait
# this long for the first one, so a slow provider never blocks a page.
_refreshing = threading.Lock()
FIRST_COPY_WAIT_SECONDS = 5.0
_state: Dict = {"fetched_at": None, "dates": {}, "checked": None}


def _api_key() -> str:
    return os.getenv("ALPHA_VANTAGE_API_KEY", "").strip()


def _norm(symbol: str) -> str:
    """BRK.B and BRK-B are the same share class."""
    return symbol.strip().upper().replace(".", "-")


def clear() -> None:
    """Forget this process's copy (tests)."""
    _state.update(fetched_at=None, dates={}, checked=None)


def parse_calendar(text: str) -> Calendar:
    """{symbol: [ISO report dates, ascending]}. Raises ValueError when `text`
    is not a calendar: a refused call answers 200 with JSON."""
    reader = csv.DictReader(io.StringIO(text))
    if not {"symbol", "reportDate"} <= set(reader.fieldnames or []):
        raise ValueError("not an earnings calendar")
    found: Dict[str, set] = {}
    for row in reader:
        symbol = _norm(row["symbol"] or "")
        try:
            reported = date.fromisoformat((row["reportDate"] or "").strip())
        except ValueError:
            continue
        if symbol:
            found.setdefault(symbol, set()).add(reported.isoformat())
    if len(found) < MIN_SYMBOLS:
        raise ValueError(f"only {len(found)} symbols")
    return {symbol: sorted(dates) for symbol, dates in found.items()}


def _fetch(key: str) -> Optional[Calendar]:
    try:
        response = requests.get(
            URL,
            params={"function": "EARNINGS_CALENDAR", "horizon": HORIZON, "apikey": key},
            timeout=get_timeout("alpha_vantage"),
        )
    except requests.RequestException as exc:
        logger.warning("Alpha Vantage earnings calendar failed: %s", type(exc).__name__)
        return None
    if response.status_code != 200:
        logger.warning("Alpha Vantage earnings calendar failed: HTTP %s", response.status_code)
        return None
    try:
        return parse_calendar(response.text)
    except (ValueError, csv.Error) as exc:
        logger.warning("Alpha Vantage earnings calendar refused or unreadable: %s", exc)
        return None


def _load(key: str, now: datetime) -> Tuple[Optional[datetime], Calendar]:
    """The newest calendar, fetched if it is due and no attempt was made lately."""
    row = get_us_earnings_calendar()
    fetched_at, dates = (row["fetched_at"], row["dates"] or {}) if row else (None, {})
    due = fetched_at is None or now - fetched_at >= REFRESH_AFTER
    if due and claim_us_earnings_calendar_attempt(RETRY_SECONDS):
        fresh = _fetch(key)
        if fresh is not None:
            try:
                save_us_earnings_calendar(fresh)
            except Exception as exc:  # this process can still use it
                logger.warning("Earnings calendar not stored: %s", type(exc).__name__)
            return now, fresh
    return fetched_at, dates


def _due() -> bool:
    checked = _state["checked"]
    return checked is None or time.monotonic() - checked >= RECHECK_SECONDS


def _refresh_if_due(key: str, now: datetime) -> None:
    if not _due():
        return
    if not _refreshing.acquire(timeout=0 if _state["fetched_at"] else FIRST_COPY_WAIT_SECONDS):
        return
    try:
        if not _due():  # another thread refreshed while this one waited
            return
        try:
            fetched_at, dates = _load(key, now)
            held = _state["fetched_at"]
            if fetched_at and (held is None or fetched_at > held):  # keep a copy that could not be stored
                _state.update(fetched_at=fetched_at, dates=dates)
        except Exception as exc:  # database down: keep what this process has
            logger.warning("Earnings calendar storage failed: %s", type(exc).__name__)
        _state["checked"] = time.monotonic()
    finally:
        _refreshing.release()


def next_report_date(symbol: str, today: date) -> Optional[date]:
    """The first report on or after `today`, or None when it is not known."""
    key = _api_key()
    if not key:
        return None
    now = datetime.now(timezone.utc)
    _refresh_if_due(key, now)
    fetched_at, dates = _state["fetched_at"], _state["dates"]
    if fetched_at is None or now - fetched_at > MAX_AGE:
        return None
    upcoming = [d for d in dates.get(_norm(symbol), []) if d >= today.isoformat()]
    return date.fromisoformat(upcoming[0]) if upcoming else None
