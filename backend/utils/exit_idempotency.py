"""
ST-21 (BLG-BE-228, EPIC-03, v9.19): shared names for the exit write path.

They live here, not in `database`, because `tests/conftest.py` replaces every
name a backend module imports from `database` with a stub; an exception class
stubbed that way cannot be caught.
"""
from typing import Dict, Optional


# 409 from POST /positions/{position_id}/exit (position_endpoints.md Errors).
EXIT_POSITION_CHANGED_ERROR = (
    "This position changed while the exit was being recorded. "
    "Reload Positions and check it before exiting again."
)


# 409 when an idempotency_key already recorded an exit with different shares,
# price or date (position_endpoints.md Errors). Nothing is written. The Exit
# dialog keeps its key for the rest of that open (positions.md, one key per
# open), so a changed retry after a lost response gets this 409, not a second exit.
EXIT_KEY_REUSED_ERROR = (
    "An exit was already recorded from this dialog with different details. "
    "Reload Positions and check it before recording another exit."
)


# NUMERIC(10,4) columns: Postgres rounds half away from zero, Python's
# round() works on the binary float, so allow one unit in the 4th place.
_TOLERANCE_4DP = 0.0001 + 1e-9


def _close(stored, requested) -> bool:
    return stored is not None and abs(float(stored) - float(requested)) <= _TOLERANCE_4DP


def replay_matches(trade: Dict, shares: Optional[float], exit_price: float,
                   exit_date: Optional[str], exit_fx_rate: Optional[float] = None,
                   exit_reason: Optional[str] = None, exit_note: Optional[str] = None) -> bool:
    """True when a repeated request describes the exit recorded under its key:
    every field the trade row stores from the request. Shares and exit date
    when given (omitted means "all" and "today", as for the first request);
    exit price, and for a US exit the FX rate, at the columns' 4 dp; reason
    (omitted is "Manual Exit") and note (empty is none). A request that
    differs is a different exit, not a retry."""
    if shares and not _close(trade.get("shares"), shares):
        return False
    if not _close(trade.get("exit_price"), exit_price):
        return False
    if exit_date and str(trade.get("exit_date"))[:10] != str(exit_date)[:10]:
        return False
    if trade.get("market") == "US" and exit_fx_rate and not _close(trade.get("exit_fx_rate"), exit_fx_rate):
        return False
    if (exit_reason or "Manual Exit") != (trade.get("exit_reason") or "Manual Exit"):
        return False
    if (exit_note or None) != (trade.get("exit_note") or None):
        return False
    return True


class ExitAlreadyRecorded(Exception):
    """An exit with this idempotency_key is already in trade_history.

    Raised by database.exit_transaction() before anything is written, so the
    service can answer a repeated request with the first exit's result.
    """

    def __init__(self, trade: Dict, cash: Optional[float], position_status: Optional[str],
                 position_shares: Optional[float]):
        super().__init__("Exit already recorded")
        self.trade = trade
        self.cash = cash
        self.position_status = position_status
        self.position_shares = position_shares
