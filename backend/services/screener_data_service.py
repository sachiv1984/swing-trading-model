"""
Screener Data Service (DS-01 / ST-02)

Fetches OHLCV data for screener engine consumption.
  - US tickers: Alpaca Data API v2 (primary), Yahoo Finance crumb-based (fallback)
  - UK tickers: Yahoo Finance simple/no-crumb (sequential, 0.3s spacing in batch service)

Returns normalised daily OHLCV records:
  [{"date": "YYYY-MM-DD", "open": float, "high": float, "low": float,
    "close": float, "volume": int}]

Pence-denominated UK tickers (currency=GBp) are divided by 100 → GBP.
Returns None when data is unavailable from all sources.
"""
import logging
import random
import threading
import requests
import time as _time
from datetime import datetime, timezone
from typing import Optional, List, Dict

from services.alpaca_service import get_ohlcv_bars
from services.health_service import record_external_api_call
from utils.pricing import PENCE_CURRENCIES
from utils.upstream_call import get_timeout

logger = logging.getLogger(__name__)

_YAHOO_CHART_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
_YAHOO_CRUMB_URL = "https://query1.finance.yahoo.com/v1/test/getcrumb"
_YAHOO_CONSENT_URL = "https://finance.yahoo.com/"

_YAHOO_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "*/*",
}

_crumb_lock = threading.Lock()
_yahoo_session: Optional[requests.Session] = None
_yahoo_crumb: Optional[str] = None
_yahoo_cooldown_until: float = 0.0  # monotonic; 0 = no cooldown active
_YAHOO_COOLDOWN_SECS = 120  # back off 2 minutes after a 429 on the crumb endpoint
_YAHOO_401_COOLDOWN_SECS = 60   # back off 1 minute after 3 consecutive 401s
_crumb_consecutive_401s: int = 0

OHLCVRecord = Dict[str, object]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _refresh_yahoo_crumb() -> Optional[str]:
    """Establish a new Yahoo Finance session and fetch a fresh crumb token."""
    global _yahoo_session, _yahoo_crumb, _yahoo_cooldown_until, _crumb_consecutive_401s
    with _crumb_lock:
        # Skip the network call entirely while in cooldown
        if _time.monotonic() < _yahoo_cooldown_until:
            return None
        # If another thread already refreshed the crumb while we waited for the
        # lock, reuse it rather than firing another HTTP request (thundering herd).
        if _yahoo_crumb is not None:
            return _yahoo_crumb
        sess = requests.Session()
        try:
            sess.get(_YAHOO_CONSENT_URL, headers=_YAHOO_HEADERS, timeout=get_timeout("yfinance"))
            resp = sess.get(_YAHOO_CRUMB_URL, headers=_YAHOO_HEADERS, timeout=get_timeout("yfinance"))
            if resp.status_code == 200 and resp.text.strip():
                _yahoo_session = sess
                _yahoo_crumb = resp.text.strip()
                _yahoo_cooldown_until = 0.0
                _crumb_consecutive_401s = 0
                logger.info("Yahoo Finance crumb refreshed successfully")
                return _yahoo_crumb
            if resp.status_code == 429:
                _crumb_consecutive_401s = 0
                _yahoo_cooldown_until = _time.monotonic() + _YAHOO_COOLDOWN_SECS
                logger.warning(
                    "Yahoo Finance crumb fetch returned HTTP 429 — entering %ds cooldown",
                    _YAHOO_COOLDOWN_SECS,
                )
            elif resp.status_code == 401:
                _crumb_consecutive_401s += 1
                logger.warning(
                    "Yahoo Finance crumb fetch returned HTTP 401 (consecutive: %d)",
                    _crumb_consecutive_401s,
                )
                if _crumb_consecutive_401s >= 3:
                    _yahoo_cooldown_until = _time.monotonic() + _YAHOO_401_COOLDOWN_SECS
                    logger.warning(
                        "Yahoo Finance crumb returned 401 %d times — entering %ds cooldown",
                        _crumb_consecutive_401s, _YAHOO_401_COOLDOWN_SECS,
                    )
            else:
                logger.warning("Yahoo Finance crumb fetch returned HTTP %d", resp.status_code)
        except requests.RequestException as exc:
            logger.warning("Yahoo Finance crumb refresh failed: %s", exc)
        return None


def _alpaca_bars_to_ohlcv(bars: List[Dict]) -> List[OHLCVRecord]:
    result = []
    for b in bars:
        try:
            date_str = b["t"][:10]  # ISO timestamp → YYYY-MM-DD
            result.append({
                "date": date_str,
                "open": float(b["o"]),
                "high": float(b["h"]),
                "low": float(b["l"]),
                "close": float(b["c"]),
                "volume": int(b["v"]),
            })
        except (KeyError, ValueError, TypeError):
            continue
    return sorted(result, key=lambda r: r["date"])


def _yahoo_fetch_ohlcv(ticker: str, days: int) -> Optional[List[OHLCVRecord]]:
    global _yahoo_session, _yahoo_crumb

    # Fast-fail during cooldown — avoids hammering the crumb endpoint on sustained 429s
    if _time.monotonic() < _yahoo_cooldown_until:
        return None

    range_param = f"{max(days, 30)}d"
    url = _YAHOO_CHART_URL.format(ticker=ticker)

    # Ensure we have a session and crumb; refresh lazily if missing
    if _yahoo_crumb is None:
        _refresh_yahoo_crumb()

    def _do_request(crumb: Optional[str]) -> requests.Response:
        sess = _yahoo_session or requests
        params: Dict = {"interval": "1d", "range": range_param}
        if crumb:
            params["crumb"] = crumb
        return sess.get(url, params=params, headers=_YAHOO_HEADERS, timeout=get_timeout("yfinance_history"))

    t0 = _time.monotonic()
    try:
        resp = _do_request(_yahoo_crumb)

        # On 401 (Invalid Crumb) or 429 (rate limit): refresh crumb and retry once with backoff
        if resp.status_code in (401, 429):
            consecutive_failures = getattr(_yahoo_fetch_ohlcv, "_consecutive_401", 0) + 1
            _yahoo_fetch_ohlcv._consecutive_401 = consecutive_failures
            logger.warning(
                "Yahoo Finance HTTP %d for %s — refreshing crumb (consecutive failures: %d)",
                resp.status_code, ticker, consecutive_failures,
            )
            new_crumb = _refresh_yahoo_crumb()
            # Exponential backoff with jitter: base 1s * 2^(min(failures-1,3)) + uniform jitter
            backoff = min(1.0 * (2 ** min(consecutive_failures - 1, 3)), 8.0)
            jitter = random.uniform(0, backoff * 0.3)
            _time.sleep(backoff + jitter)
            if new_crumb:
                resp = _do_request(new_crumb)
            else:
                latency = (_time.monotonic() - t0) * 1000
                record_external_api_call("yahoo_finance", False, latency)
                logger.warning("Yahoo Finance crumb refresh failed for %s — marking as failed", ticker)
                return None
        else:
            _yahoo_fetch_ohlcv._consecutive_401 = 0

        latency = (_time.monotonic() - t0) * 1000
        if resp.status_code != 200:
            record_external_api_call("yahoo_finance", False, latency)
            logger.warning("Yahoo Finance HTTP %d for %s (range=%sd)", resp.status_code, ticker, max(days, 30))
            return None
        record_external_api_call("yahoo_finance", True, latency)
        data = resp.json()
    except requests.RequestException as exc:
        latency = (_time.monotonic() - t0) * 1000
        record_external_api_call("yahoo_finance", False, latency)
        logger.warning("Yahoo Finance request error for %s: %s", ticker, exc)
        return None

    try:
        result_block = data["chart"]["result"]
        if not result_block:
            return None
        r = result_block[0]
        timestamps = r.get("timestamp", [])
        quote = r["indicators"]["quote"][0]
        opens = quote.get("open", [])
        highs = quote.get("high", [])
        lows = quote.get("low", [])
        closes = quote.get("close", [])
        volumes = quote.get("volume", [])

        currency = r.get("meta", {}).get("currency", "")
        scale = 100.0 if currency in PENCE_CURRENCIES else 1.0

        records = []
        for i, ts in enumerate(timestamps):
            try:
                date_str = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
                records.append({
                    "date": date_str,
                    "open": float(opens[i]) / scale if opens[i] is not None else None,
                    "high": float(highs[i]) / scale if highs[i] is not None else None,
                    "low": float(lows[i]) / scale if lows[i] is not None else None,
                    "close": float(closes[i]) / scale if closes[i] is not None else None,
                    "volume": int(volumes[i]) if i < len(volumes) and volumes[i] is not None else 0,
                })
            except (IndexError, TypeError, ValueError):
                continue

        # Drop records with missing close (unusable for screener)
        records = [rec for rec in records if rec["close"] is not None]
        return sorted(records, key=lambda r: r["date"]) or None
    except (KeyError, IndexError, TypeError) as exc:
        logger.warning("Yahoo Finance parse error for %s: %s", ticker, exc)
        return None


# ---------------------------------------------------------------------------
# Yahoo Finance — simple no-crumb fetch (UK screener path)
# ---------------------------------------------------------------------------

_YAHOO_SIMPLE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}

def _yahoo_fetch_ohlcv_simple(ticker: str, days: int) -> Optional[List[OHLCVRecord]]:
    """Cookie-free Yahoo Finance fetch — mirrors the signal service approach.

    No crumb, no session, no shared cooldown state. Safe to call sequentially
    from the screener without interfering with the crumb-based path used by
    the US fallback and earnings service.
    """
    url = _YAHOO_CHART_URL.format(ticker=ticker)
    # Use timestamp range (same as signal service) rather than range=Nd
    # so we get a predictable window even near market open.
    from datetime import timedelta
    end_dt = datetime.now(tz=timezone.utc)
    start_dt = end_dt - timedelta(days=max(days, 30) + 10)  # small buffer for weekends
    params = {
        "interval": "1d",
        "period1": int(start_dt.timestamp()),
        "period2": int(end_dt.timestamp()),
    }
    t0 = _time.monotonic()
    try:
        resp = requests.get(url, params=params, headers=_YAHOO_SIMPLE_HEADERS, timeout=get_timeout("yfinance_history"))
        latency = (_time.monotonic() - t0) * 1000

        if resp.status_code != 200:
            record_external_api_call("yahoo_finance", False, latency)
            logger.warning("Yahoo Finance (simple) HTTP %d for %s", resp.status_code, ticker)
            return None

        data = resp.json()
        result_block = data.get("chart", {}).get("result")
        if not result_block:
            record_external_api_call("yahoo_finance", False, latency)
            return None

        r = result_block[0]
        timestamps = r.get("timestamp", [])
        quote = r["indicators"]["quote"][0]
        currency = r.get("meta", {}).get("currency", "")
        scale = 100.0 if currency in PENCE_CURRENCIES else 1.0

        records = []
        for i, ts in enumerate(timestamps):
            try:
                c = quote["close"][i]
                if c is None:
                    continue
                records.append({
                    "date": datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d"),
                    "open": (quote["open"][i] or c) / scale,
                    "high": (quote["high"][i] or c) / scale,
                    "low": (quote["low"][i] or c) / scale,
                    "close": c / scale,
                    "volume": int(quote.get("volume", [0] * (i + 1))[i] or 0),
                })
            except (KeyError, IndexError, TypeError):
                continue

        if not records:
            record_external_api_call("yahoo_finance", False, latency)
            return None

        records = records[-days:] if len(records) > days else records
        record_external_api_call("yahoo_finance", True, latency)
        logger.info("OHLCV OK via Yahoo Finance for %s (%d bars)", ticker, len(records))
        return records

    except requests.RequestException as exc:
        latency = (_time.monotonic() - t0) * 1000
        record_external_api_call("yahoo_finance", False, latency)
        logger.warning("Yahoo Finance (simple) request error for %s: %s", ticker, exc)
        return None


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

def fetch_ohlcv(ticker: str, market: str, days: int = 30) -> Optional[List[OHLCVRecord]]:
    """
    Fetch normalised OHLCV data for a ticker.

    market='US' → Alpaca primary, Yahoo Finance fallback.
    market='UK' → Yahoo Finance only.

    Returns a list of OHLCVRecord dicts ordered by date ascending,
    or None if no data could be obtained.
    """
    ticker = ticker.strip().upper()

    if market == "US":
        t0 = _time.monotonic()
        alpaca_symbol = ticker.replace("-", ".")
        bars = get_ohlcv_bars(alpaca_symbol, limit=days)
        latency = (_time.monotonic() - t0) * 1000
        if bars:
            record_external_api_call("alpaca", True, latency)
            ohlcv = _alpaca_bars_to_ohlcv(bars)
            if ohlcv:
                logger.info("OHLCV OK via Alpaca for %s (%d bars)", ticker, len(ohlcv))
                return ohlcv
        else:
            record_external_api_call("alpaca", False, latency)
        logger.info("Alpaca unavailable for %s — falling back to Yahoo Finance", ticker)
        result = _yahoo_fetch_ohlcv(ticker, days)
        if result:
            return result
        logger.warning("OHLCV FAILED for %s (market=%s) — no data from any source", ticker, market)
        return None

    # UK tickers: simple no-crumb Yahoo Finance fetch.
    # Twelve Data requires a paid plan for LSE symbols.
    # Stooq consistently times out from Render's IP range.
    # The crumb-based _yahoo_fetch_ohlcv shares cooldown state with the earnings
    # service and gets 429'd before the screener even starts; the simple path
    # uses no session/crumb and doesn't interfere with that state.
    result = _yahoo_fetch_ohlcv_simple(ticker, days)
    if result:
        return result
    logger.warning("OHLCV FAILED for %s (market=%s) — no data from any source", ticker, market)
    return None
