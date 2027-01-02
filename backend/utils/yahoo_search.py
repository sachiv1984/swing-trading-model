"""
Sector and industry from Yahoo's search endpoint, which needs no session token
(ST-12, BLG-OPS-238, EPIC-02, v9.21).

`Ticker.info` needs the token Yahoo has refused production since 2026-12-02.
The search endpoint answered without one for WDC, BARC.L, LGEN.L and BRK-B on
2026-12-23. It is undocumented, like every Yahoo endpoint this app uses.
"""
import logging
from typing import Optional, Tuple

import requests

from utils.upstream_call import get_timeout
from utils.yahoo_info import INFO_TTL_SECONDS, TTLCache

logger = logging.getLogger(__name__)

URL = "https://query1.finance.yahoo.com/v1/finance/search"
_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}
Classification = Tuple[Optional[str], Optional[str]]
# A symbol search does not classify is asked for again after MISS_TTL_SECONDS.
# After a failed search, none is sent for PAUSE_SECONDS, so a slow endpoint
# costs a page one timeout, not one per position.
MISS_TTL_SECONDS = 30 * 60
PAUSE_SECONDS = 5 * 60
_cache = TTLCache()
_PAUSED = object()  # the key that marks a pause; no symbol can equal it


def find(symbol: str) -> dict:
    """Search's entry for an exact Yahoo symbol, or {} when it does not list it. Raises
    when the search itself fails."""
    response = requests.get(
        URL, params={"q": symbol, "quotesCount": 5, "newsCount": 0},
        headers=_HEADERS, timeout=get_timeout("yfinance"),
    )
    response.raise_for_status()
    quotes = response.json().get("quotes") or []
    return next((q for q in quotes if str(q.get("symbol", "")).upper() == symbol.upper()), {})


def classification(symbol: str) -> Classification:
    """(sector, industry) for an exact Yahoo symbol, or (None, None) when the
    search failed, or does not list or classify it."""
    key = symbol.upper()
    cached = _cache.get(key)
    if cached is not None:
        return cached
    if _cache.get(_PAUSED):
        return None, None
    try:
        match = find(symbol)
    except Exception as exc:
        logger.warning("Yahoo search failed for %s: %s", symbol, type(exc).__name__)
        _cache.set(_PAUSED, True, PAUSE_SECONDS)
        return None, None
    # Search writes "Banks—Diversified" where Ticker.info writes "Banks - Diversified".
    industry = (match.get("industry") or "").replace("—", " - ") or None
    found = (match.get("sector") or None, industry)
    _cache.set(key, found, INFO_TTL_SECONDS if found[0] else MISS_TTL_SECONDS)
    return found
