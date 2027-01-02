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


# The app's sector names are Yahoo's, which every looked-up classification uses (ST-65,
# BLG-BE-259, v9.23). These other common names for the same sectors are stored as Yahoo's.
_SECTOR_ALIASES = {
    "consumer discretionary": "Consumer Cyclical",
    "consumer staples": "Consumer Defensive",
    "financials": "Financial Services",
    "financial": "Financial Services",
    "health care": "Healthcare",
    "information technology": "Technology",
    "materials": "Basic Materials",
    # Industries that two rows of the ticker list, and the sector history stored from
    # them, held as sectors.
    "aerospace & defense": "Industrials",
    "cloud computing services": "Technology",
}


def shared_sector_name(sector: Optional[str]) -> Optional[str]:
    """`sector` under the app's one set of names; an unknown name is kept as it is."""
    name = (sector or "").strip()
    return _SECTOR_ALIASES.get(name.lower(), name) or None


def get_sector_and_industry(ticker: str, market: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Fetch sector and industry for a ticker via Yahoo Finance.

    Returns (sector, industry). Both may be None if Yahoo Finance
    does not carry classification for this ticker (common for some UK stocks).
    """
    sector, industry, _ = get_sector_industry_source(ticker, market)
    return sector, industry


def get_sector_industry_source(ticker: str, market: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """(sector, industry, data_source). data_source names where the values came from
    (ST-64, BLG-SPEC-250, v9.23): "yahoo_finance" (company info) or "yahoo_search"
    (the search fallback). None when neither gave a classification.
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
            sector, industry = info.get("sector") or None, info.get("industry") or None
            return sector, industry, "yahoo_finance" if sector or industry else None
    except Exception:
        pass  # refused, backing off or failed: search needs no token
    try:
        sector, industry = yahoo_search.classification(yf_ticker)
        return sector, industry, "yahoo_search" if sector or industry else None
    except Exception:
        return None, None, None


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
