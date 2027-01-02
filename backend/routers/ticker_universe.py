"""
Ticker Universe Router (DS-01 / ST-01)
Contract: docs/specs/api_contracts/ticker_universe_api_contract.md
"""
import concurrent.futures
import logging
import os

import yfinance as yf
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional
from services.ticker_universe_service import (
    LOOKUP_TIMEOUT_SECONDS, VALID_MARKETS, add_ticker, get_all_tickers, get_saved_ticker, soft_delete_ticker,
)
from utils import yahoo_info, yahoo_search
from utils.pricing import market_symbol

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ticker-universe", tags=["Screener"])


def _validate_ticker_yfinance(ticker: str, market: str) -> tuple[int, str] | None:
    """
    Check that Yahoo Finance knows a new ticker. Returns None when it does, else the
    (HTTP status, message) to answer with.

    Company info comes first, for at most 5 seconds; when Yahoo refuses it, its search
    answers, which needs no session token. 422 means Yahoo answered and does not list the
    ticker; 503 means Yahoo did not answer (ST-65, BLG-BE-259, v9.23).

    Bypass entirely by setting env var SKIP_TICKER_VALIDATION=true (CI / integration tests).
    """
    symbol = market_symbol(ticker, market)
    # Not migrated to utils.upstream_call (ST-07, BLG-BE-128): this bounds a
    # ThreadPoolExecutor future, not a direct HTTP request timeout, and is a
    # deliberately tighter interactive-UX bound than the general "yfinance"
    # timeout — see upstream_call.py's module docstring for the full
    # disposition list.
    executor = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        future = executor.submit(yahoo_info.get_info, symbol, lambda: yf.Ticker(symbol).info)
        if yahoo_info.is_usable_info(future.result(timeout=LOOKUP_TIMEOUT_SECONDS)):
            return None
    except Exception as exc:
        logger.info("Yahoo company info failed for %s: %s", symbol, type(exc).__name__)
    finally:
        executor.shutdown(wait=False)
    try:
        listed = yahoo_search.find(symbol)
    except Exception as exc:
        logger.warning("Yahoo search failed for %s: %s", symbol, type(exc).__name__)
        return 503, f"Yahoo Finance isn't responding, so {ticker} couldn't be checked. Try again in a few minutes."
    if listed:
        return None
    return 422, f"{ticker} wasn't found on Yahoo Finance. Check the symbol and market."


class AddTickerRequest(BaseModel):
    ticker: str
    market: str
    sector: Optional[str] = None
    industry: Optional[str] = None


@router.get("")
def list_tickers(market: Optional[str] = None, active_only: bool = True):
    """
    GET /ticker-universe

    Returns the list of tickers eligible for screener runs.
    Filtered by market (UK|US) and/or active status.
    """
    if market is not None and market not in ("UK", "US"):
        return JSONResponse(status_code=400, content={"status": "error", "message": "market must be UK or US"})
    tickers = get_all_tickers(market=market, active_only=active_only)
    return {"status": "ok", "data": tickers}


@router.post("", status_code=201)
def create_ticker(request: AddTickerRequest):
    """
    POST /ticker-universe

    Add a ticker to the screener universe.
    Re-activates soft-deleted tickers on conflict.
    Returns 400 if market is not UK or US, or ticker is blank.
    Returns 422 if Yahoo Finance does not list a new ticker, and 503 if it cannot be
    asked. A ticker already saved is not checked, so it can be switched back on while
    Yahoo is refusing requests.
    Set SKIP_TICKER_VALIDATION=true to bypass the Yahoo Finance lookup (CI / tests).
    """
    try:
        ticker_upper = request.ticker.strip().upper()
        skip = os.getenv("SKIP_TICKER_VALIDATION", "").lower() == "true"
        # A blank ticker or unknown market is refused by add_ticker() below.
        if not skip and ticker_upper and request.market in VALID_MARKETS \
                and not get_saved_ticker(ticker_upper, request.market):
            error = _validate_ticker_yfinance(ticker_upper, request.market)
            if error:
                raise HTTPException(status_code=error[0], detail=error[1])
        row = add_ticker(
            ticker=request.ticker,
            market=request.market,
            sector=request.sector,
            industry=request.industry,
        )
        return {"status": "ok", "data": row}
    except HTTPException as e:
        return JSONResponse(
            status_code=e.status_code,
            content={"status": "error", "message": e.detail if isinstance(e.detail, str) else str(e.detail)},
        )
    except ValueError as e:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "message": str(e)},
        )


@router.delete("/{ticker}")
def delete_ticker(ticker: str):
    """
    DELETE /ticker-universe/{ticker}

    Soft-deletes a ticker (sets active=FALSE).
    Returns 404 if ticker not found or already inactive.
    """
    removed = soft_delete_ticker(ticker)
    if not removed:
        return JSONResponse(status_code=404, content={"status": "error", "message": f"Ticker '{ticker.upper()}' not found or already inactive"})
    return {"status": "ok"}
