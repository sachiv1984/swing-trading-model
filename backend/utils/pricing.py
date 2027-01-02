"""
Pricing and Market Data Utilities

This module handles all external data fetching for prices, FX rates, and market regime.
Isolated from FastAPI for testability and reusability.

Functions:
    - get_current_price(): Fetch live stock price from Yahoo Finance
    - get_live_fx_rate(): Fetch GBP/USD exchange rate
    - check_market_regime(): Check SPY/FTSE vs 200-day MA for risk on/off
    - calculate_atr(): Calculate Average True Range for a ticker
"""

import contextvars
import threading
import time
import logging
from concurrent.futures import Future, ThreadPoolExecutor

import requests
import pandas as pd
from datetime import datetime, date, timedelta, timezone
from typing import Callable, Dict, List, Optional

from utils.upstream_call import bounded_upstream_call, get_timeout

logger = logging.getLogger(__name__)

DEFAULT_FX_RATE = 1.27

# TTL cache for GBP/USD rate — refreshed every 5 minutes to avoid a live HTTP
# call on every portfolio endpoint request (root cause of concentration-status
# and drawdown-status high latency: BLG-OPS-62).
_fx_cache: Dict = {"rate": None, "expires_at": 0.0}
_FX_CACHE_TTL_SECONDS = 300

# Where the rate get_live_fx_rate() last returned came from (ST-04/ST-05,
# BLG-BE-194/BLG-BE-169): "live" (fetched in the current cache window),
# "last_known" (fetch failed; the last good rate, stored with its fetch time)
# or "constant" (fetch failed and no rate was ever stored).
FX_SOURCE_LIVE = "live"
FX_SOURCE_LAST_KNOWN = "last_known"
FX_SOURCE_CONSTANT = "constant"
_fx_state: Dict = {"rate": None, "source": None, "as_of": None}
_fx_last_good: Dict = {"rate": None, "as_of": None}


def _is_us_ticker(ticker: str) -> bool:
    return not ticker.endswith(".L")


@bounded_upstream_call(
    "yfinance",
    retryable_exceptions=(requests.exceptions.RequestException,),
)
def _yahoo_fetch_price(ticker: str) -> float:
    """
    Fetch current price from Yahoo Finance (internal, not market-routed).
    Raises on any transient/network failure (retried by the decorator) or a
    `ValueError` when the response is well-formed but carries no usable price
    (not retried — retrying won't produce data that isn't there).
    """
    time.sleep(0.3)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {"interval": "1d", "range": "1d"}
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
    }
    response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance"))
    data = response.json()
    if "chart" in data and "result" in data["chart"] and data["chart"]["result"]:
        result = data["chart"]["result"][0]
        if "meta" in result and "regularMarketPrice" in result["meta"]:
            price = float(result["meta"]["regularMarketPrice"])
            if price > 0:
                return to_major_currency_units(price, result["meta"].get("currency"))
    raise ValueError(f"No valid price in Yahoo Finance response for {ticker}")


@bounded_upstream_call(
    "yfinance",
    retryable_exceptions=(requests.exceptions.RequestException,),
)
def _yahoo_fetch_split_events(ticker: str, since: date) -> Dict:
    """Raw Yahoo chart `events.splits` for a ticker since a date (internal)."""
    time.sleep(0.3)
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    start = int(datetime(since.year, since.month, since.day, tzinfo=timezone.utc).timestamp())
    params = {
        "interval": "1d",
        "period1": start,
        "period2": int(time.time()) + 86400,
        "events": "split",
    }
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
    }
    response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance"))
    data = response.json()
    result = ((data.get("chart") or {}).get("result") or [None])[0]
    if result is None:
        raise ValueError(f"No chart result in Yahoo Finance response for {ticker}")
    return (result.get("events") or {}).get("splits") or {}


def parse_split_events(events: Dict, since: date) -> list:
    """[{effective_date, ratio}] from Yahoo `events.splits`, strictly after `since`
    (the entry date: a position bought on the ex-date is already post-split;
    strategy_rules.md §9.1, ruling 2026-11-23),
    oldest first. ratio = numerator / denominator: new shares per old share, so a
    2:1 split is 2.0 and a 1:10 reverse split is 0.1 (strategy_rules.md §9.1).
    Entries with a missing or non-positive part are skipped."""
    out = []
    for ev in (events or {}).values():
        try:
            num = float(ev.get("numerator"))
            den = float(ev.get("denominator"))
            ts = int(ev.get("date"))
        except (TypeError, ValueError, AttributeError):
            continue
        if num <= 0 or den <= 0 or num == den:
            continue
        effective = datetime.fromtimestamp(ts, tz=timezone.utc).date()
        if effective <= since:
            continue
        out.append({"effective_date": effective, "ratio": num / den})
    return sorted(out, key=lambda e: e["effective_date"])


def get_split_history(ticker: str, market: Optional[str], since: date) -> Optional[list]:
    """Splits for a held ticker effective after `since` (ST-27, BLG-BE-223,
    strategy_rules.md §9.1), from Yahoo Finance chart events. None when the
    provider call fails, so a failed lookup is never read as "no split"."""
    symbol = market_symbol(ticker, market)
    try:
        return parse_split_events(_yahoo_fetch_split_events(symbol, since), since)
    except Exception as exc:
        logger.warning("Yahoo Finance split history failed for %s: %s", symbol, exc)
        return None


# Yahoo quote currencies given in pence (ST-15, BLG-OPS-217, v9.17).
PENCE_CURRENCIES = frozenset({"GBp", "GBX"})


def to_major_currency_units(price: float, currency: Optional[str]) -> float:
    """A Yahoo price in pounds when Yahoo quotes it in pence, else unchanged.

    ST-15 (BLG-OPS-217, v9.17): most London listings are quoted in pence
    (`meta.currency` "GBp": VOD.L 116.0, AZN.L 13962.0) but some in pounds
    ("GBP": VUSA.L 109.31), checked 2026-11-13. Callers used to guess with
    "UK and above 1000 means pence", which read VOD at 116p as GBP 116 and
    would read a pounds-quoted price above 1000 as pence.
    """
    if currency in PENCE_CURRENCIES:
        return price / 100
    return price


def _yahoo_get_current_price(ticker: str) -> Optional[float]:
    """Fetch current price from Yahoo Finance, retrying transient failures (ST-09, ~3 attempts)."""
    try:
        return _yahoo_fetch_price(ticker)
    except Exception as exc:
        logger.warning("Yahoo Finance price fetch failed for %s: %s", ticker, exc)
        return None


def market_symbol(ticker: str, market: Optional[str]) -> str:
    """The provider symbol for a stored ticker: a UK ticker gets its `.L`
    suffix if it lacks one (ST-15, BLG-OPS-217, v9.17). Any other market, or
    no market, returns the ticker unchanged."""
    if market and market.upper() == "UK" and ticker and not ticker.endswith(".L"):
        return f"{ticker}.L"
    return ticker


def get_current_price(ticker: str, market: Optional[str] = None) -> Optional[float]:
    """
    Fetch current price for a ticker.

    Routing (DS-05 / BLG-SPEC-22):
    - US tickers: Alpaca Data API v2 first; Yahoo Finance fallback on failure.
    - UK tickers (.L suffix): Yahoo Finance only (Alpaca does not support UK tickers).
    Fallback is always logged per BLG-SPEC-22 contract.

    `market` (ST-15, BLG-OPS-217, v9.17): pass the position's market when it is
    known. A UK row stored without `.L` (e.g. "BARC") was otherwise routed as
    US: an Alpaca miss, then Yahoo `chart/BARC`, which returns 404, so the page
    fell back to the stored price and the call counted as a provider failure.

    Returns price in native currency: USD for US, pounds for UK. A London
    price Yahoo quotes in pence is converted to pounds here from the quote's
    own currency (ST-15, BLG-OPS-217, v9.17); callers no longer convert.
    """
    ticker = market_symbol(ticker, market)
    if _is_us_ticker(ticker):
        # US: try Alpaca first (DS-05)
        try:
            from services.alpaca_service import get_latest_close
            alpaca_price = get_latest_close(ticker)
            if alpaca_price is not None and alpaca_price > 0:
                print(f"✓ {ticker}: ${alpaca_price:.2f} (Alpaca)")
                return alpaca_price
            logger.warning("Alpaca unavailable for %s — falling back to Yahoo Finance", ticker)
        except Exception as exc:
            logger.warning("Alpaca import/fetch error for %s: %s — falling back to Yahoo Finance", ticker, exc)

    # UK tickers, or US fallback
    price = _yahoo_get_current_price(ticker)
    if price is not None and price > 0:
        source = "Yahoo Finance fallback" if _is_us_ticker(ticker) else "Yahoo Finance"
        print(f"✓ {ticker}: {price:.2f} ({source})")
        return price

    print(f"⚠️  {ticker}: No price available")
    return None


# Page-load prices (ST-38, BLG-BE-257, v9.22). One Dashboard load asks for every
# position's price three times at once (GET /positions, GET /portfolio twice).
PAGE_PRICE_TTL_SECONDS = 30
_page_lookups: Dict = {}  # (function, args) -> (expires at, Future)
_page_lock = threading.Lock()
_page_workers = ThreadPoolExecutor(max_workers=8, thread_name_prefix="page-lookup")


def clear_page_lookups() -> None:
    """Forget every page-load lookup (tests)."""
    with _page_lock:
        _page_lookups.clear()


def parallel_lookups(fn: Callable, arg_lists: List[tuple]) -> List:
    """[fn(*args) for args in arg_lists], run at the same time. A result is shared
    with other requests for PAGE_PRICE_TTL_SECONDS, including one still being
    fetched. An error is raised to the callers waiting for it. Neither an error nor
    a None (no price) is kept, so the next request tries again."""
    import db_pool

    def forget(key, future):
        with _page_lock:
            if _page_lookups.get(key, (None, None))[1] is future:
                del _page_lookups[key]

    def run(context, future, key, args):
        try:
            result = context.run(db_pool.run_unshared, fn, *args)
        except BaseException as exc:
            forget(key, future)
            future.set_exception(exc)
            return
        if result is None:
            forget(key, future)
        future.set_result(result)

    now = time.monotonic()
    futures, mine = [], []
    with _page_lock:
        for key in [k for k, (expires, _) in _page_lookups.items() if expires <= now]:
            del _page_lookups[key]
        for args in arg_lists:
            key = (fn, args)
            if key not in _page_lookups:
                future = Future()
                _page_lookups[key] = (now + PAGE_PRICE_TTL_SECONDS, future)
                mine.append((contextvars.copy_context(), future, key, args))
            futures.append(_page_lookups[key][1])
    # The first one runs here, so a single lookup needs no worker thread.
    for job in mine[1:]:
        try:
            _page_workers.submit(run, *job)
        except RuntimeError:  # no thread to spare: others may already be waiting for this result
            run(*job)
    if mine:
        run(*mine[0])
    return [future.result() for future in futures]


def get_page_prices(positions: List[Dict], fetch: Callable) -> List[Optional[float]]:
    """Each position's live price for a page, at most PAGE_PRICE_TTL_SECONDS old.
    `fetch` is the caller's get_current_price. Jobs that write prices or stops
    call get_current_price themselves."""
    return parallel_lookups(fetch, [(pos["ticker"], pos.get("market")) for pos in positions])


@bounded_upstream_call(
    "yfinance",
    retryable_exceptions=(requests.exceptions.RequestException,),
)
def _yahoo_fetch_fx_rate() -> Dict:
    """Fetch the raw Yahoo Finance GBP/USD chart payload (internal).

    Raises on any transient/network failure — retried by the decorator
    (ST-13, EPIC-03, v9.6, BLG-BE-122). Prior to this story, get_live_fx_rate()
    made a single, unretried request and fell back straight to
    DEFAULT_FX_RATE on any failure, including a transient network blip a
    retry would have recovered from — the one genuinely unretried call on
    the nightly stop-update path (run_nightly_trailing_stop_update calls
    this once per run, ahead of the per-position price/ATR loop)."""
    url = "https://query1.finance.yahoo.com/v8/finance/chart/GBPUSD=X"
    params = {
        "interval": "1d",
        "range": "1d"
    }
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
    }
    response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance"))
    return response.json()


def _parse_fx_rate(data: Dict) -> Optional[float]:
    """GBP/USD from a Yahoo chart payload: meta.regularMarketPrice, else the latest close."""
    if not ("chart" in data and "result" in data["chart"] and len(data["chart"]["result"]) > 0):
        return None
    result = data["chart"]["result"][0]
    if "meta" in result and "regularMarketPrice" in result["meta"]:
        fx_rate = float(result["meta"]["regularMarketPrice"])
        if fx_rate > 0:
            return fx_rate
    if "indicators" in result and "quote" in result["indicators"]:
        quotes = result["indicators"]["quote"]
        if len(quotes) > 0 and "close" in quotes[0]:
            closes = [c for c in quotes[0]["close"] if c is not None]
            if closes and float(closes[-1]) > 0:
                return float(closes[-1])
    return None


def _store_last_good_fx_rate(rate: float, as_of: datetime) -> None:
    _fx_last_good["rate"] = rate
    _fx_last_good["as_of"] = as_of
    try:
        from database import upsert_last_good_fx_rate
        upsert_last_good_fx_rate("GBPUSD", rate, as_of)
    except Exception as exc:
        logger.warning("Could not store the last good FX rate: %s", exc)


def _load_last_good_fx_rate() -> Optional[Dict]:
    """The last good rate: this process's copy, else the stored row (survives restarts)."""
    if _fx_last_good["rate"] is not None:
        return dict(_fx_last_good)
    try:
        from database import get_last_good_fx_rate
        row = get_last_good_fx_rate("GBPUSD")
    except Exception as exc:
        logger.warning("Could not read the last good FX rate: %s", exc)
        return None
    if not isinstance(row, dict) or not isinstance(row.get("rate"), (int, float)) or row["rate"] <= 0:
        return None
    _fx_last_good["rate"] = float(row["rate"])
    _fx_last_good["as_of"] = row["fetched_at"]
    return dict(_fx_last_good)


def _set_fx_state(rate: float, source: str, as_of: Optional[datetime]) -> float:
    _fx_state["rate"] = rate
    _fx_state["source"] = source
    _fx_state["as_of"] = as_of
    return rate


def get_live_fx_rate() -> float:
    """
    GBP/USD exchange rate, live from Yahoo Finance where possible.

    Returns:
        GBP/USD rate as float (e.g., 1.3684). On fetch failure: the last good
        rate (ST-04, BLG-BE-194), and DEFAULT_FX_RATE only when no rate has
        ever been stored. get_fx_rate_info() says which one was returned.

    Notes:
        - Cached for 5 minutes (BLG-OPS-62 fix)
        - Fetch is retried on transient network failure (ST-13, BLG-BE-122)
          before falling back — see _yahoo_fetch_fx_rate
        - Used for converting USD positions to GBP
    """
    now = time.monotonic()
    if _fx_cache["rate"] is not None and now < _fx_cache["expires_at"]:
        return _fx_cache["rate"]

    try:
        fx_rate = _parse_fx_rate(_yahoo_fetch_fx_rate())
    except Exception as e:
        print(f"⚠️  FX rate fetch error: {e}")
        fx_rate = None

    if fx_rate is not None:
        print(f"✓ Live FX rate (GBP/USD): {fx_rate:.4f}")
        fetched_at = datetime.now(timezone.utc)
        _fx_cache["rate"] = fx_rate
        _fx_cache["expires_at"] = time.monotonic() + _FX_CACHE_TTL_SECONDS
        _store_last_good_fx_rate(fx_rate, fetched_at)
        return _set_fx_state(fx_rate, FX_SOURCE_LIVE, fetched_at)

    last_good = _load_last_good_fx_rate()
    if last_good is not None:
        print(f"⚠️  Could not fetch live FX rate, using the last good rate {last_good['rate']:.4f} from {last_good['as_of']}")
        return _set_fx_state(last_good["rate"], FX_SOURCE_LAST_KNOWN, last_good["as_of"])

    print(f"⚠️  Could not fetch live FX rate and none is stored, using default {DEFAULT_FX_RATE}")
    return _set_fx_state(DEFAULT_FX_RATE, FX_SOURCE_CONSTANT, None)


def get_fx_rate_info(rate: Optional[float] = None) -> Dict:
    """
    {"fx_rate", "fx_rate_source", "fx_rate_as_of"} for `rate`, a value
    get_live_fx_rate() returned (fetched now when omitted) (ST-05,
    BLG-BE-169). fx_rate_as_of is the ISO-8601 time the rate was fetched, or
    None for the constant.
    """
    if rate is None:
        rate = get_live_fx_rate()
    if _fx_state["rate"] == rate and _fx_state["source"]:
        source, as_of = _fx_state["source"], _fx_state["as_of"]
    elif rate == DEFAULT_FX_RATE:
        # The shared state moved on (another request fetched since) or was
        # never set: fail closed rather than report a fallback as live.
        source, as_of = FX_SOURCE_CONSTANT, None
    elif _fx_cache["rate"] == rate:
        source, as_of = FX_SOURCE_LIVE, _fx_state["as_of"] if _fx_state["rate"] == rate else None
    else:
        source, as_of = FX_SOURCE_LAST_KNOWN, _fx_last_good["as_of"] if _fx_last_good["rate"] == rate else None
    return {
        "fx_rate": rate,
        "fx_rate_source": source,
        "fx_rate_as_of": as_of.isoformat() if hasattr(as_of, "isoformat") else as_of,
    }


@bounded_upstream_call(
    "yfinance",
    retryable_exceptions=(requests.exceptions.RequestException,),
)
def _yahoo_fetch_ma200_pair(ticker: str):
    """
    Fetch current price and 200-day MA for a ticker from Yahoo Finance (internal).
    Raises on any transient/network failure (retried by the decorator, ST-09) or a
    `ValueError` when the response is well-formed but carries no usable chart data
    (not retried — retrying won't produce data that isn't there).
    """
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
    params = {
        "interval": "1d",
        "range": "1y"
    }
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'application/json',
    }

    response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance_history"))
    data = response.json()

    if not ("chart" in data and "result" in data["chart"] and len(data["chart"]["result"]) > 0):
        raise ValueError(f"No chart result in Yahoo Finance response for {ticker}")

    result = data["chart"]["result"][0]

    # Get current price
    current = None
    if "meta" in result and "regularMarketPrice" in result["meta"]:
        current = float(result["meta"]["regularMarketPrice"])

    # Get historical closes for MA200
    ma200 = None
    if "indicators" in result and "quote" in result["indicators"]:
        quotes = result["indicators"]["quote"]
        if len(quotes) > 0 and "close" in quotes[0]:
            closes = [c for c in quotes[0]["close"] if c is not None]
            if len(closes) >= 200:
                # Calculate 200-day moving average
                ma200 = sum(closes[-200:]) / 200
            elif len(closes) > 0:
                # Use available data if less than 200 days
                ma200 = sum(closes) / len(closes)

    return current, ma200


# ~280 trading days, enough for a 200-day MA with holiday gaps (ST-02, v9.14).
_REGIME_HISTORY_CALENDAR_DAYS = 400
_REGIME_HISTORY_BAR_LIMIT = 300


def _alpaca_fetch_ma200_pair(ticker: str):
    """
    Current price (latest daily close) and 200-day MA for a US ticker from
    Alpaca daily bars (ST-02, EPIC-01, v9.14, BLG-BE-192). The regime's
    fallback when Yahoo Finance fails, so a Yahoo outage no longer leaves the
    US regime unmeasured. Same MA rule as _yahoo_fetch_ma200_pair: the last
    200 closes, or all available closes when fewer. Returns (None, None) when
    Alpaca has no bars.
    """
    from services.alpaca_service import get_ohlcv_bars
    start = (date.today() - timedelta(days=_REGIME_HISTORY_CALENDAR_DAYS)).isoformat()
    bars = get_ohlcv_bars(ticker, limit=_REGIME_HISTORY_BAR_LIMIT, start=start)
    closes = [float(b["c"]) for b in (bars or []) if b.get("c") is not None]
    if not closes:
        return None, None
    window = closes[-200:]
    return closes[-1], sum(window) / len(window)


REGIME_RISK_ON = "risk_on"
REGIME_RISK_OFF = "risk_off"
REGIME_UNKNOWN = "unknown"


def _regime_status(risk_on: Optional[bool]) -> str:
    if risk_on is None:
        return REGIME_UNKNOWN
    return REGIME_RISK_ON if risk_on else REGIME_RISK_OFF


def market_regime_status(regime: Dict, market: str) -> str:
    """
    "risk_on" | "risk_off" | "unknown" for one market ("US" or "UK") of a
    check_market_regime() result (ST-03, BLG-BE-193). Callers use this rather
    than truth-testing spy_risk_on / ftse_risk_on, which are None when the
    regime is unknown: `not None` would read as risk-off.
    """
    key = "ftse_risk_on" if market.upper() == "UK" else "spy_risk_on"
    return _regime_status(regime.get(key))


_market_regime_cache: dict = {}
_MARKET_REGIME_TTL_SECONDS = 300  # 5-minute shared cache (BLG-BE-25, v5.0 ST-07; consolidated here BLG-BE-97, v8.8 ST-07)


def check_market_regime() -> Dict[str, any]:
    """
    Check SPY and FTSE for risk on/off using 200-day moving average

    Single canonical implementation (BLG-BE-97, v8.8 ST-07 — consolidates the
    former duplicate in `position_manager.py`, which used a separate
    `yfinance` data path with no retry logic). All call sites (dashboard,
    pre-entry validation, signal generation, position analysis, `/market/status`)
    now share this one implementation and its 5-minute result cache, so they
    also share one Yahoo Finance round-trip per cache window.

    Returns:
        Dictionary with:
            - spy_risk_on: bool (SPY > 200-day MA), or None when unknown
            - ftse_risk_on: bool (FTSE > 200-day MA), or None when unknown
            - spy_regime_status / ftse_regime_status: "risk_on" | "risk_off" | "unknown"
            - spy_price, spy_ma200, ftse_price, ftse_ma200: float, or None when unknown
            - spy_source: "yahoo_finance" | "alpaca" | None — which source
              produced the SPY reading (ST-02, BLG-BE-192); None if neither did
            - ftse_source: "yahoo_finance" | None
            - date: datetime (as-of time this result was computed)

    Notes:
        - Results are cached for 5 minutes (BLG-BE-25) — a cache hit returns
          immediately with no network call.
        - SPY falls back to Alpaca daily bars when Yahoo Finance fails (ST-02)
        - A market no source could measure is "unknown" (ST-03): under the
          strategy_rules.md §4.2.1 / §8.2 ruling it blocks new entries there
          and never triggers the risk-off exit
        - Includes 300ms delay to avoid rate limiting
        - Retries transient network failures before falling back (ST-09, ~3 attempts)
        - Used to determine if positions should be exited
    """
    now = datetime.now()
    cached = _market_regime_cache.get("result")
    cached_at = _market_regime_cache.get("cached_at")
    if cached is not None and cached_at is not None:
        age = (now - cached_at).total_seconds()
        if age < _MARKET_REGIME_TTL_SECONDS:
            return cached

    try:
        time.sleep(0.3)

        def get_ma200(ticker: str):
            """Get current price and 200-day MA for a ticker, retrying transient failures."""
            try:
                return _yahoo_fetch_ma200_pair(ticker)
            except Exception as e:
                print(f"Error getting MA200 for {ticker}: {e}")
                return None, None

        def get_us_ma200(ticker: str):
            """Yahoo Finance first, then Alpaca bars (ST-02, BLG-BE-192). Returns (price, ma200, source)."""
            price, ma200 = get_ma200(ticker)
            if price is not None and ma200 is not None:
                return price, ma200, "yahoo_finance"
            try:
                price, ma200 = _alpaca_fetch_ma200_pair(ticker)
            except Exception as e:
                logger.warning("Alpaca regime fallback failed for %s: %s", ticker, e)
                price, ma200 = None, None
            if price is not None and ma200 is not None:
                logger.warning("Yahoo Finance regime data unavailable for %s — computed from Alpaca bars", ticker)
                return price, ma200, "alpaca"
            return None, None, None

        # Get SPY data (Yahoo Finance, Alpaca fallback)
        spy_price, spy_ma200, spy_source = get_us_ma200("SPY")

        # Get FTSE data (Yahoo Finance only — Alpaca has no UK index data)
        ftse_price, ftse_ma200 = get_ma200("^FTSE")
        ftse_source = "yahoo_finance" if ftse_price is not None and ftse_ma200 is not None else None
        
        # Unknown when no source measured the index (ST-03, BLG-BE-193;
        # strategy_rules.md §4.2.1 / §8.2 ruling (a), ESC-EXEC-20261029-01):
        # risk_on, price and MA are None, never a defaulted risk-on reading.
        if spy_price is None or spy_ma200 is None:
            print("⚠️  Could not fetch SPY data — US regime unknown")
            spy_risk_on, spy_price, spy_ma200 = None, None, None
        else:
            spy_risk_on = spy_price > spy_ma200

        if ftse_price is None or ftse_ma200 is None:
            print("⚠️  Could not fetch FTSE data — UK regime unknown")
            ftse_risk_on, ftse_price, ftse_ma200 = None, None, None
        else:
            ftse_risk_on = ftse_price > ftse_ma200

        result = {
            'spy_risk_on': spy_risk_on,
            'ftse_risk_on': ftse_risk_on,
            'spy_regime_status': _regime_status(spy_risk_on),
            'ftse_regime_status': _regime_status(ftse_risk_on),
            'spy_price': spy_price,
            'spy_ma200': spy_ma200,
            'ftse_price': ftse_price,
            'ftse_ma200': ftse_ma200,
            'spy_source': spy_source,
            'ftse_source': ftse_source,
            'date': now
        }
        _market_regime_cache["result"] = result
        _market_regime_cache["cached_at"] = now
        return result
    except Exception as e:
        print(f"❌ Market regime check failed: {e}")
        # Not cached — an unexpected outer-level failure (as opposed to the
        # per-index fetch fallback above, which is a normal, cached result)
        # should retry fresh on the next call rather than pin a synthetic
        # result for the full TTL window.
        return {
            'spy_risk_on': None,
            'ftse_risk_on': None,
            'spy_regime_status': REGIME_UNKNOWN,
            'ftse_regime_status': REGIME_UNKNOWN,
            'spy_price': None,
            'spy_ma200': None,
            'ftse_price': None,
            'ftse_ma200': None,
            'spy_source': None,
            'ftse_source': None,
            'date': now
        }


def _compute_atr_from_bars(highs, lows, closes, period, ticker):
    """Shared ATR computation from OHLC arrays, in the bars' own units."""
    if len(highs) >= period and len(lows) >= period and len(closes) >= period:
        true_ranges = []
        for i in range(1, len(closes)):
            tr = max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))
            true_ranges.append(tr)
        if len(true_ranges) >= period:
            return sum(true_ranges[-period:]) / period
    return None


def _alpaca_calculate_atr(ticker: str, period: int) -> Optional[float]:
    """Fetch ATR for a US ticker via Alpaca bars (DS-05)."""
    try:
        from services.alpaca_service import get_historical_bars
        bars = get_historical_bars(ticker, limit=max(period + 5, 30))
        if not bars or len(bars) < period:
            return None
        highs = [b["h"] for b in bars]
        lows = [b["l"] for b in bars]
        closes = [b["c"] for b in bars]
        return _compute_atr_from_bars(highs, lows, closes, period, ticker)
    except Exception as exc:
        logger.warning("Alpaca ATR fetch failed for %s: %s", ticker, exc)
        return None


def compute_atr_close_approximation(prices: pd.Series, period: int = 14) -> pd.Series:
    """
    Canonical close-to-close ATR approximation (ST-01, EPIC-01, v9.9, BLG-BE-135).

    This is the ONE shared implementation of the "close-only" ATR approximation
    used by the backtest/signal-generation code path, which has no access to
    intraday high/low history -- backend/services/backtest_rule_service.py
    fetches only yfinance's "Close" column. Consolidated here from what were 4
    byte-identical duplicates: services/strategy_engine.py::compute_atr (now
    delegates to this function per-column), database.py::compute_atr_simple
    (now delegates directly), and position_manager.py / live_trading_assistant.py's
    standalone copies (left as-is -- legacy, exempt standalone tools not
    wired into the running app; see strategy_rules.md §7.1 for the full ruling).

    Deliberately distinct from, and NOT interchangeable with, the two
    real-OHLC ATR formulas elsewhere in this module and in screener_engine.py:
      - calculate_atr() below -- live stop-loss calc (strategy_rules.md §7),
        simple moving average of true range from real high/low/close bars
      - services/screener_engine.py::compute_atr -- entry screening, Wilder's
        smoothed ATR from real high/low/close bars
    See strategy_rules.md §7.1 for why these three are not unified into one
    formula (RISK-01 ruling, Strategy Rules & System Intent Owner).
    """
    close_to_close = prices.diff().abs()
    return close_to_close.rolling(window=period, min_periods=period).mean()


def calculate_atr(ticker: str, period: int = 14) -> Optional[float]:
    """
    Calculate Average True Range (ATR) for a ticker.

    Routing (DS-05): US tickers use Alpaca first, Yahoo Finance fallback.
    UK tickers use Yahoo Finance. ATR returned in native currency (GBP for UK).

    A London ATR is converted from the bars' own currency (ST-49/ST-50,
    BLG-BE-217/218, v9.23): most listings are quoted in pence, some in pounds.
    With no currency in the response the units are unknown, so no ATR is
    returned and the caller keeps its stored value.
    """
    if _is_us_ticker(ticker):
        atr = _alpaca_calculate_atr(ticker, period)
        if atr is not None:
            return atr
        logger.warning("Alpaca ATR unavailable for %s — falling back to Yahoo Finance", ticker)

    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        params = {
            "interval": "1d",
            "range": "1mo"  # Need enough data for ATR calculation
        }
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance"))
        data = response.json()

        if "chart" in data and "result" in data["chart"] and data["chart"]["result"]:
            result = data["chart"]["result"][0]
            if "indicators" in result and "quote" in result["indicators"]:
                quote = result["indicators"]["quote"][0]
                highs = [h for h in quote.get("high", []) if h is not None]
                lows = [l for l in quote.get("low", []) if l is not None]
                closes = [c for c in quote.get("close", []) if c is not None]
                atr = _compute_atr_from_bars(highs, lows, closes, period, ticker)
                if atr is not None and not _is_us_ticker(ticker):
                    currency = (result.get("meta") or {}).get("currency")
                    if not currency:
                        logger.warning("No quote currency for %s: ATR not used", ticker)
                        return None
                    atr = to_major_currency_units(atr, currency)
                if atr is not None:
                    print(f"   📊 ATR for {ticker}: {atr:.4f}")
                    return atr

        print(f"   ⚠️  Could not calculate ATR for {ticker}")
        return None

    except Exception as e:
        print(f"   ❌ ATR calculation error for {ticker}: {e}")
        return None
