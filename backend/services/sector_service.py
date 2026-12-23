"""
Sector & Industry Classification Service (DS-03)

Fetches sector and industry classification for tickers via Yahoo Finance.
Used for screener results enrichment and position sector display.

Scope: US and UK tickers. UK tickers use the .L suffix for Yahoo Finance.
Data source: yfinance Ticker.info; when that fails, Yahoo's search endpoint,
which needs no session token (ST-12, BLG-OPS-238, v9.21).
"""
import yfinance as yf

from utils import yahoo_info, yahoo_search
from typing import Optional, Tuple


def get_sector_and_industry(ticker: str, market: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Fetch sector and industry for a ticker via Yahoo Finance.

    Returns (sector, industry). Both may be None if Yahoo Finance
    does not carry classification for this ticker (common for some UK stocks).
    """
    yf_ticker = ticker
    if market == "UK" and not ticker.endswith(".L"):
        yf_ticker = ticker + ".L"
    try:
        # ST-15 (BLG-OPS-217, v9.17): shared Ticker.info cache and concurrency
        # cap; GET /positions looked this up once per position on every load.
        # It stays first because it also fills the cache earnings lookups use.
        t = yf.Ticker(yf_ticker)
        info = yahoo_info.get_info(yf_ticker, lambda: t.info)
        if yahoo_info.is_usable_info(info) or info.get("sector"):
            return info.get("sector") or None, info.get("industry") or None
    except Exception:
        pass  # refused, backing off or failed: search needs no token
    try:
        return yahoo_search.classification(yf_ticker)
    except Exception:
        return None, None


def enrich_positions_with_sector(positions: list) -> list:
    """
    Add sector and industry fields to each position dict.

    Fetches classification for every position. Positions that cannot be
    enriched receive sector=None, industry=None.
    """
    enriched = []
    for pos in positions:
        sector, industry = get_sector_and_industry(pos["ticker"], pos["market"])
        enriched.append({**pos, "sector": sector, "industry": industry})
    return enriched
