"""
Shared cache and concurrency cap for yfinance `Ticker.info` lookups
(ST-15, BLG-OPS-217, EPIC-06, v9.17).

Why: production `api_call_log` (7 days to 2026-11-13) showed 86% of the week's
on-demand Yahoo failures in one two-minute burst (2026-11-09 15:37-15:38: 471
calls, 418 failed). A page that renders one earnings badge per row fires one
`GET /earnings/{ticker}` per row at once, each costing about four Yahoo calls
(getcrumb, quoteSummary, quote, timeseries). Yahoo then refuses the crumb and
the crumb-dependent calls fail. Quiet page loads succeeded. Research made
three `Ticker.info` calls for the same symbol per request (sector, market cap,
earnings), and each Positions load ran one per position for the sector.

What this module does:
  - `get_info(symbol, load)` returns a cached `Ticker.info` dict for `symbol`,
    or calls `load()` to fetch it. Only a usable result (one carrying
    `quoteType`, which every successful quoteSummary/quote answer has) is
    cached, for INFO_TTL_SECONDS. A failed or empty lookup is never cached, so
    a throttled answer is not kept as "no data".
  - At most MAX_CONCURRENT_LOOKUPS fetches run at once across the process; the
    rest wait up to SLOT_WAIT_SECONDS for a slot, then raise YahooInfoBusy,
    which callers treat like any failed lookup.
  - `TTLCache` is also used by earnings_service for its own results.
  - Token back-off (ST-20, BLG-OPS-226, v9.20): once Yahoo has refused its
    session token ("getcrumb") on two lookups TOKEN_CONFIRM_SECONDS to
    TOKEN_CONFIRM_MAX_SECONDS apart, with no token issued in between, no
    lookup is sent until
    TOKEN_BACKOFF_SECONDS after the latest refusal; `call_with_slot` raises
    YahooTokenBackoff instead, which callers already treat as a failed lookup
    ("unknown"). Cached answers are still served. A token issued to another
    caller ends the back-off early: the weekday screener run requests its own
    token (`screener_data_service`), as do the direct `Ticker.info` calls of
    the watchlist and the ticker universe. Their refusals extend it too: the
    screener's own token request is refused with yfinance's (production,
    2026-12-02 to 2026-12-22: both 0 issued), and counting it keeps a
    refused-every-day back-off open instead of re-confirming it daily
    through two failed page loads.

`load` is passed in, rather than this module calling yf.Ticker itself, so each
caller keeps its own `yf.Ticker` reference (and its existing test patches).

Trade-off: FastAPI runs sync endpoints on a worker thread pool (40 threads by
default). During a cold burst, waiting requests hold a thread while queued, so
other endpoints may wait too until the burst drains. A warm cache serves the
same page with no Yahoo call and no wait.

Why the token back-off: from 2026-12-02 04:51 UTC Yahoo refused every token
request from production's Render host (staging's most days), while price
charts, which need no token, never failed. A refused lookup is not cached, so
every page load tried again, about 7 failed calls each: 286 and 317 failures
in the weeks to 2026-12-14 and 2026-12-21 against a baseline of 21
(docs/ops/data_pipeline_cost_baseline.md §4). The free instance sleeps when
idle and restarts on the next request, which would empty an in-memory
window, so the latest refusal and success are also read from api_call_log
(cached TOKEN_STATE_TTL_SECONDS). A refusal this process saw counts at once,
since api_call_log writes are buffered. If that read fails, lookups are sent
as before. Replaying the back-off over those two weeks' production failures
gives 85 and 57 instead of 286 and 317. The in-memory state is per process.
"""
import bisect
import logging
import threading
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

MAX_CONCURRENT_LOOKUPS = 4
SLOT_WAIT_SECONDS = 30.0
INFO_TTL_SECONDS = 12 * 60 * 60
TOKEN_BACKOFF_SECONDS = 24 * 60 * 60
TOKEN_STATE_TTL_SECONDS = 5 * 60
TOKEN_CONFIRM_SECONDS = 60
TOKEN_CONFIRM_MAX_SECONDS = 6 * 60 * 60
FIRST_READ_WAIT_SECONDS = 5.0
# A read still marked in flight after this long is treated as stuck, and the
# next caller reads again (the read's own timeouts end well before it).
READ_STUCK_SECONDS = 60

_MISSING = object()


class YahooInfoBusy(Exception):
    """No lookup slot came free within SLOT_WAIT_SECONDS."""


class YahooTokenBackoff(YahooInfoBusy):
    """Yahoo refused its session token in the last TOKEN_BACKOFF_SECONDS and
    has not issued one since, so no lookup is sent (ST-20, BLG-OPS-226)."""


class TTLCache:
    """A small thread-safe key -> value cache with a per-entry expiry."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._entries: Dict[Any, Tuple[float, Any]] = {}
        _CACHES.append(self)

    def get(self, key, default=None, now: Optional[float] = None):
        now = time.monotonic() if now is None else now
        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                return default
            expires, value = entry
            if now >= expires:
                del self._entries[key]
                return default
            return value

    def set(self, key, value, ttl_seconds: float, now: Optional[float] = None) -> None:
        now = time.monotonic() if now is None else now
        with self._lock:
            self._entries[key] = (now + ttl_seconds, value)

    def delete(self, key) -> None:
        with self._lock:
            self._entries.pop(key, None)

    def clear(self) -> None:
        with self._lock:
            self._entries.clear()

    def __len__(self) -> int:
        with self._lock:
            return len(self._entries)


_CACHES: List[TTLCache] = []
_slots = threading.BoundedSemaphore(MAX_CONCURRENT_LOOKUPS)
_info_cache = TTLCache()


def clear_caches() -> None:
    """Empty every cache built on TTLCache, and the token state (tests; never
    needed in production)."""
    for cache in list(_CACHES):
        cache.clear()
    with _token_lock:
        _token_state.update(ok_at=None, refusals=[], checked_at=None, reading=False)
    _first_read_done.clear()


# ---------------------------------------------------------------------------
# Token back-off (ST-20, BLG-OPS-226, v9.20)
# ---------------------------------------------------------------------------

_token_lock = threading.Lock()
# Epoch seconds: the latest token issued, the refusals after it (sorted, at
# most MAX_REFUSALS_KEPT), and when api_call_log was last read.
_token_state: Dict[str, Any] = {"ok_at": None, "refusals": [], "checked_at": None, "reading": False}
_first_read_done = threading.Event()
MAX_REFUSALS_KEPT = 500
# api_call_log hours read: a refusal inside the back-off window, and the
# earlier refusal that confirms it.
STORED_WINDOW_HOURS = (TOKEN_BACKOFF_SECONDS + TOKEN_CONFIRM_MAX_SECONDS) // 3600


def _latest(a: Optional[float], b: Optional[float]) -> Optional[float]:
    if a is None:
        return b
    if b is None:
        return a
    return max(a, b)


def _epoch(value) -> Optional[float]:
    return value.timestamp() if isinstance(value, datetime) else None


def _merge_refusals(times, ok_at: Optional[float]) -> None:
    """Add refusal times to the state, keeping only those after `ok_at`.
    Call with _token_lock held."""
    kept = {t for t in _token_state["refusals"] if ok_at is None or t > ok_at}
    kept.update(t for t in times if t is not None and (ok_at is None or t > ok_at))
    _token_state["refusals"] = sorted(kept)[-MAX_REFUSALS_KEPT:]


def note_token_refused(now: Optional[float] = None) -> None:
    """A session-token request failed (called by api_attribution)."""
    now = time.time() if now is None else now
    with _token_lock:
        _merge_refusals([now], _token_state["ok_at"])


def note_token_ok(now: Optional[float] = None) -> None:
    """Yahoo issued a session token; ends any back-off and drops earlier refusals."""
    now = time.time() if now is None else now
    with _token_lock:
        _token_state["ok_at"] = _latest(_token_state["ok_at"], now)
        _merge_refusals([], _token_state["ok_at"])


def _read_stored_token_results() -> Tuple[Optional[float], List[float], bool]:
    """(latest success, refusals after it, read ok) from api_call_log."""
    try:
        from database import get_yahoo_token_results
        row = get_yahoo_token_results(STORED_WINDOW_HOURS)
    except Exception as exc:
        logger.warning("Yahoo token state read failed; lookups are sent as usual: %s", exc)
        return None, [], False
    if not isinstance(row, dict) or not isinstance(row.get("refusals"), (list, tuple)):
        return None, [], False
    refusals = [t for t in (_epoch(v) for v in row["refusals"]) if t is not None]
    return _epoch(row.get("last_ok")), refusals, True


def _refresh_stored_state(now: float) -> None:
    """Merge api_call_log's token results in, at most once per
    TOKEN_STATE_TTL_SECONDS. Only one thread reads. While the first read
    after the process starts is in flight, other callers wait for it (up to
    FIRST_READ_WAIT_SECONDS), so lookups that arrive together after a wake do
    not all reach Yahoo before the stored refusals are known; later refreshes
    do not make anyone wait."""
    with _token_lock:
        checked_at = _token_state["checked_at"]
        fresh = checked_at is not None and now - checked_at < TOKEN_STATE_TTL_SECONDS
        reading = _token_state["reading"] and not (
            checked_at is not None and now - checked_at >= READ_STUCK_SECONDS)
        wait_for_first = reading and not _first_read_done.is_set()
        if (fresh and not _token_state["reading"]) or reading:
            read_here = False
        else:
            read_here = True
            _token_state["reading"] = True
            _token_state["checked_at"] = now
    if not read_here:
        if wait_for_first:
            _first_read_done.wait(FIRST_READ_WAIT_SECONDS)
        return
    try:
        stored_ok, stored_refusals, _ = _read_stored_token_results()
        with _token_lock:
            _token_state["ok_at"] = _latest(_token_state["ok_at"], stored_ok)
            _merge_refusals(stored_refusals, _token_state["ok_at"])
    finally:
        with _token_lock:
            _token_state["reading"] = False
        _first_read_done.set()


def token_backoff_until(now: Optional[float] = None, refresh: bool = True) -> Optional[float]:
    """Epoch seconds at which the token back-off ends, or None if none is active.

    A refusal is confirmed by an earlier one TOKEN_CONFIRM_SECONDS to
    TOKEN_CONFIRM_MAX_SECONDS before it, both after the latest token issued.
    One lookup's failures (yfinance tries the token three times within a
    second or two) cannot confirm each other, and neither can two unrelated
    blips hours apart, so a network blip, timeout or 5xx does not turn
    lookups off for a day. Yahoo's refusal fails every lookup, so the second
    refused lookup confirms it. The back-off ends TOKEN_BACKOFF_SECONDS after
    the latest confirmed refusal.
    """
    now = time.time() if now is None else now
    if refresh:
        _refresh_stored_state(now)
    with _token_lock:
        refusals = list(_token_state["refusals"])
    latest_confirmed = None
    for i, r2 in enumerate(refusals):
        lo = bisect.bisect_left(refusals, r2 - TOKEN_CONFIRM_MAX_SECONDS, 0, i)
        hi = bisect.bisect_right(refusals, r2 - TOKEN_CONFIRM_SECONDS, 0, i)
        if hi > lo:
            latest_confirmed = r2
    if latest_confirmed is None:
        return None
    until = latest_confirmed + TOKEN_BACKOFF_SECONDS
    return until if now < until else None


def is_usable_info(info) -> bool:
    return isinstance(info, dict) and bool(info.get("quoteType"))


def call_with_slot(load: Callable[[], Any]):
    """Run `load` while holding one of the MAX_CONCURRENT_LOOKUPS slots.

    Raises YahooTokenBackoff, without calling `load`, while the token back-off
    is active. The stored state is refreshed before a slot is taken, so a slow
    database read never holds a slot; the check is repeated once the slot is
    held, so lookups queued behind a refused one stop too.
    """
    _raise_if_backing_off(refresh=True)
    if not _slots.acquire(timeout=SLOT_WAIT_SECONDS):
        raise YahooInfoBusy(f"no Yahoo lookup slot free within {SLOT_WAIT_SECONDS:g}s")
    try:
        _raise_if_backing_off(refresh=False)
        return load()
    finally:
        _slots.release()


def _raise_if_backing_off(refresh: bool) -> None:
    until = token_backoff_until(refresh=refresh)
    if until is not None:
        raise YahooTokenBackoff(
            "Yahoo refused its session token; no lookup until "
            + datetime.fromtimestamp(until, tz=timezone.utc).isoformat(timespec="seconds")
        )


def get_info(symbol: str, load: Callable[[], Dict]) -> Dict:
    """`Ticker.info` for a Yahoo symbol, from the cache or from `load()`.

    Raises whatever `load` raises, or YahooInfoBusy; callers already treat an
    exception as "no data".
    """
    key = symbol.upper()
    cached = _info_cache.get(key, _MISSING)
    if cached is not _MISSING:
        return cached

    def fetch():
        # Another request may have filled the cache while this one waited.
        again = _info_cache.get(key, _MISSING)
        if again is not _MISSING:
            return again
        info = load()
        if is_usable_info(info):
            _info_cache.set(key, info, INFO_TTL_SECONDS)
        return info

    return call_with_slot(fetch)
