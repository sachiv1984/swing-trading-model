"""
Position Service

Business logic for position management including:
- Position retrieval with live prices
- Daily position analysis with stop loss updates
- Position entry with fee calculation and validation
- Position exit with trade history recording

All functions are independent of FastAPI for maximum testability.
"""
import re
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timezone
from decimal import Decimal
from services.grace_service import compute_grace_days_remaining
from services.sector_service import get_sector_and_industry
from services.split_service import ensure_splits_detected, is_split_pending, split_preview
from services.trade_r_basis import choose_trade_plan, plan_in_position_units
from utils.position_lifecycle_states import GRACE, PROFITABLE, LOSING


from database import (
    get_portfolio,
    get_positions,
    update_position,
    ensure_stop_last_moved_columns,
    create_position,
    update_portfolio_cash,
    exit_transaction,
    find_recorded_exit,
    ensure_trade_history_idempotency_key_column,
    get_settings,
    create_trade_history,
    update_position_note,
    update_position_tags,
    get_all_tags,
    search_positions_by_tags,
    get_trade_plans_by_position,
    get_unlinked_trade_plan_for_entry,
    get_trade_plan_by_id,
    update_trade_plan,
    ensure_planned_entry_price_column,
    mark_position_reviewed as db_mark_position_reviewed,
    create_position_audit_log_entry,
)
from utils.split_adjustments import snap_shares, stored_units_for_split, valuation_price
from utils.exit_idempotency import EXIT_KEY_REUSED_ERROR, ExitAlreadyRecorded, replay_matches
from strategy_version_registry import get_current_strategy_version

from utils.pricing import (
    get_current_price,
    get_page_prices,
    parallel_lookups,
    get_live_fx_rate,
    get_fx_rate_info,
    check_market_regime,
    calculate_atr,
    market_symbol,
    market_regime_status,
    REGIME_RISK_OFF,
    REGIME_UNKNOWN,
)

from utils.calculations import (
    calculate_position_pnl,
    calculate_holding_days,
    calculate_trailing_stop,
    should_exit_position,
    calculate_uk_entry_fees,
    calculate_us_entry_fees,
    calculate_exit_proceeds,
    calculate_realized_pnl,
    stop_distance_percent,
    calculate_initial_stop
)

from utils.formatting import decimal_to_float
from strategy_parameters import (
    GRACE_PERIOD_DAYS,
    INITIAL_ATR_MULTIPLIER,
    PROFIT_ATR_MULTIPLIER,
    ATR_PERIOD_DAYS,
    stop_multiplier_settings,
)


# ============================================================================
# GET POSITIONS
# ============================================================================

def stop_to_store(new_stop: float, stored_stop: Optional[float]) -> float:
    """Value to write to positions.current_stop after a recompute (ST-11, BLG-BE-160).

    The stop is stored at 2 dp, but a stored stop can carry more places (an
    initial stop written by add_position(), or a pre-v9.12 row). When the
    recompute keeps that stop, or raises it by less than half a penny/cent,
    round(new, 2) could fall below the stored value. That would move the stop
    down, which strategy_rules.md §7.3 forbids. Never write below the stored stop.
    """
    stored = stored_stop or 0
    return max(round(new_stop, 2), stored)


def stop_move_columns_ready() -> bool:
    """True when positions.stop_last_moved_date/previous_stop exist (ST-09, DS-40).

    They are added at startup. If they are still missing, both recompute paths
    ratchet stops as before and record no move, rather than failing the update.
    """
    try:
        ensure_stop_last_moved_columns()
        return True
    except Exception as e:
        print(f"⚠️ stop_last_moved columns unavailable; stop moves not recorded: {e}")
        return False


def record_stop_move(updates: Dict, pos: Dict, stored_stop: float, move_date: str) -> None:
    """Add the stop-move fields to a recompute's update when it raised the stop.

    ST-09 (BLG-BE-205, EPIC-04, v9.17; data_model.md DS-40). Both recompute paths
    (GET /positions/analyze and the nightly job) call this: ruling 2026-11-13 by
    the user acting as Head of Specs Team and Data Model & Domain Schema Owner,
    because the 16:00 UTC snapshot's on-load recompute usually raises a stop
    before the 22:30 nightly run. A move is a stored value above a non-null
    stored stop (the §7.3 ratchet raised it) that is visible at 2 dp; a NULL
    stop's first write is not. An unchanged stop leaves both fields as they were.
    """
    before = pos.get('current_stop')
    if before is None:
        return
    before = float(before)
    # A rise that 2 dp hides is not shown as a move ("from 85.00 to 85.00").
    if round(stored_stop, 2) <= round(before, 2):
        return
    updates['stop_last_moved_date'] = move_date
    # Several raises on one UTC day (16:00 snapshot, page loads, 22:30 nightly)
    # keep the stop from before the day's first move, so the row shows the
    # whole day's move rather than its last step.
    last = pos.get('stop_last_moved_date')
    if last is not None and str(last) == move_date and pos.get('previous_stop') is not None:
        return
    updates['previous_stop'] = before


def native_entry_price(pos: Dict, live_fx_rate: float) -> float:
    """A position's entry price in its native currency, for stop arithmetic (ST-12, BLG-BE-145).

    UK: entry_price. US: fill_price, the native entry. positions.entry_price is GBP
    for every market (data_model_positions_dictionary.md v0.4), so a US row with a
    NULL fill_price is converted back with its stored fx_rate, or the live rate if
    that is NULL too. pos.get('fill_price', ...) used to return None for such a
    row, which crashed both stop recompute paths.

    The single implementation of this fallback (ST-25, BLG-BE-208, v9.18): the
    lifecycle badge, the portfolio summary and both portfolio_risk functions
    call it. A row with no market is treated as UK, as those callers did.
    """
    if pos.get('market') != 'US':
        return pos['entry_price']
    fill_price = pos.get('fill_price')
    if fill_price:
        return fill_price
    return float(pos['entry_price']) * float(pos.get('fx_rate') or live_fx_rate)


def _stored_stop(pos: Dict) -> float:
    """The stored trailing stop, or the initial stop when none is stored (NULL or 0).
    Rows must come from get_positions(), which split-adjusts initial_stop. The stop
    alerts read raw rows, so they skip a position with no stored stop instead."""
    return pos.get('current_stop') or pos.get('initial_stop') or 0


def get_positions_with_prices() -> List[Dict]:
    """
    Get all open positions with live prices and P&L calculations
    
    Returns:
        List of position dictionaries with:
            - Live current prices (native and GBP)
            - P&L calculations (amount and percentage)
            - Stop prices (considering grace period)
            - Holding days and grace period status
            - Display status (GRACE/PROFITABLE/LOSING)
    
    Raises:
        ValueError: If portfolio not found
        
    Note:
        - Fetches live prices, at most PAGE_PRICE_TTL_SECONDS old
        - Converts prices to GBP for portfolio aggregation
        - Grace period = first 10 days (no active stop)
    """
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    
    portfolio_id = str(portfolio['id'])
    positions = get_positions(portfolio_id, status='open')
    
    if not positions:
        return []
    
    # Get live FX rate for USD/GBP conversions
    live_fx_rate = get_live_fx_rate()
    fx_info = get_fx_rate_info(live_fx_rate)
    
    print(f"\n📊 Fetching live prices for {len(positions)} position(s)")
    
    positions_list = []
    # ST-38 (BLG-BE-257, v9.22): all prices, then all sectors, at the same time.
    live_prices = get_page_prices(positions, get_current_price)
    sectors = parallel_lookups(get_sector_and_industry, [(p['ticker'], p['market']) for p in positions])

    for pos, live_price, (sector, industry) in zip(positions, live_prices, sectors):
        pos = decimal_to_float(pos)
        
        # ST-07 (BLG-BE-168, v9.14): true when the live fetch failed and the
        # stored price is shown, the same flag GET /portfolio returns.
        price_is_stale = not live_price
        if live_price:
            # ST-15 (v9.17): get_current_price returns UK prices in pounds.
            current_price_native = live_price
            print(f"   ✓ Live: {current_price_native:.2f}")
        else:
            # Fallback to stored price
            print(f"   ⚠️  Using stored price")
            current_price_native = pos.get('current_price', pos['entry_price'])
        
        # Calculate P&L
        entry_price_display = native_entry_price(pos, live_fx_rate)
        
        # ST-27 (BLG-BE-223, v9.18): while a split is pending, P&L is on the
        # pre-split basis (live price × ratio), matching the stored shares and entry.
        pnl_native, pnl_gbp, pnl_pct = calculate_position_pnl(
            entry_price=entry_price_display,
            current_price=valuation_price(pos, current_price_native),
            shares=pos['shares'],
            market=pos['market'],
            live_fx_rate=live_fx_rate
        )
        
        # Convert to GBP for Dashboard calculations
        if pos['market'] == 'US':
            current_price_gbp = current_price_native / live_fx_rate
            print(f"   💱 ${current_price_native:.2f} → £{current_price_gbp:.2f}")
        else:
            current_price_gbp = current_price_native
        
        # Calculate holding days and grace period
        holding_days = calculate_holding_days(str(pos['entry_date']))
        grace_period = holding_days < GRACE_PERIOD_DAYS
        
        # Stop price handling
        if grace_period:
            # During grace period: No stop shown
            stop_price_native = 0
            print(f"   🆕 Grace period: {holding_days}/{GRACE_PERIOD_DAYS} days - No stop active")
        else:
            # After grace period: Show stop from database (already in native currency)
            stop_price_native = _stored_stop(pos)
        
        # Convert stop to GBP for portfolio aggregation
        if pos['market'] == 'US':
            stop_price_gbp = stop_price_native / live_fx_rate if stop_price_native > 0 else 0
        else:
            stop_price_gbp = stop_price_native
        
        # Display ticker without .L suffix
        display_ticker = pos['ticker'].replace('.L', '') if pos['market'] == 'UK' else pos['ticker']
        
        # Determine status. ST-13 (BLG-BE-149, v9.12): on native P&L, the same test
        # position_state uses (native price above native entry), so FX movement
        # cannot make the Risk page and the lifecycle badge disagree.
        if grace_period:
            display_status = GRACE
        elif pnl_native > 0:
            display_status = PROFITABLE
        else:
            display_status = LOSING

        grace_period = holding_days < GRACE_PERIOD_DAYS
        grace_days_remaining = compute_grace_days_remaining(
        grace_period=grace_period,
        holding_days=holding_days,
        )

        
        initial_stop = pos.get("initial_stop")

        # Fallbacks if your DB uses different column names
        if initial_stop is None:
            initial_stop = pos.get("initial_stop_price", pos.get("stop_price"))

        # ST-01 (BLG-FEAT-46): current_trailing_stop — always the computed stop value,
        # non-zero even during grace period (informational; stop_price is 0 during grace)
        current_trailing_stop_native = _stored_stop(pos)
        if pos['market'] == 'US':
            current_trailing_stop_gbp = current_trailing_stop_native / live_fx_rate if current_trailing_stop_native > 0 else 0
        else:
            current_trailing_stop_gbp = current_trailing_stop_native

        # risk_off_exit — per-position alert flag, set by nightly risk-off job (ST-05)
        risk_off_exit = bool(pos.get('risk_off_exit', False))
        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): a detected split not
        # yet confirmed. No exit is recommended for it, and the confirmation
        # dialog's Before -> After figures travel with the row.
        split_pending = split_preview(pos, live_fx_rate) if is_split_pending(pos) else None
        if split_pending:
            risk_off_exit = False
        split_adjustments = [
            {
                "ratio": float(a["ratio"]),
                "effective_date": str(a["effective_date"]),
                "source": a.get("source"),
                "confirmed_at": a["confirmed_at"].isoformat() if hasattr(a.get("confirmed_at"), "isoformat") else a.get("confirmed_at"),
                "shares_before": float(a["shares_before"]) if a.get("shares_before") is not None else None,
                "shares_after": float(a["shares_after"]) if a.get("shares_after") is not None else None,
            }
            for a in (pos.get("split_adjustments") or [])
        ]

        # last_reviewed_at — position review cadence nudge (ST-15, BLG-FEAT-68, v7.0)
        last_reviewed_at = pos.get('last_reviewed_at')
        last_reviewed_at = last_reviewed_at.isoformat() if last_reviewed_at else None

        # ST-01 (BLG-BE-135, EPIC-01, v9.9): stop/ATR recalculation
        # timestamps and active multiplier, written by analyze_positions()
        # and run_nightly_trailing_stop_update() (strategy_rules.md §7.1).
        # NULL (-> None) for any position not yet recomputed since DS-22.
        stop_calculated_at = pos.get('stop_calculated_at')
        stop_calculated_at = stop_calculated_at.isoformat() if stop_calculated_at else None
        atr_calculated_at = pos.get('atr_calculated_at')
        atr_calculated_at = atr_calculated_at.isoformat() if atr_calculated_at else None
        active_atr_multiplier = pos.get('active_atr_multiplier')

        # ST-02 (BLG-BE-139, EPIC-01, v9.10): where the stored ATR came from --
        # 'fetched' / 'user' / 'fallback' (DS-25). NULL for positions entered
        # before the column existed and never freshly recomputed since.
        atr_source = pos.get('atr_source')
        # ST-01 (BLG-BE-138, v9.10): 'on_load' / 'nightly' (DS-26); NULL until
        # the first recompute after the column was added.
        stop_calculation_source = pos.get('stop_calculation_source')
        # ST-15 (BLG-FE-202, v9.12, DS-32): 'atr_unavailable' when the last
        # post-grace recompute kept the stop for lack of ATR; NULL otherwise.
        stop_frozen_reason = pos.get('stop_frozen_reason')
        # ST-09 (BLG-BE-205, v9.17, DS-40): when a recompute (on-load or nightly)
        # last raised the stop, and the native stop before that move. NULL until
        # the first move.
        stop_last_moved_date = pos.get('stop_last_moved_date')
        stop_last_moved_date = str(stop_last_moved_date) if stop_last_moved_date else None
        previous_stop = pos.get('previous_stop')
        previous_stop = round(float(previous_stop), 2) if previous_stop is not None else None

        # ST-02 (BLG-FEAT-106, v9.21): Open R, and the distance to the trailing stop
        # in R, from the unrounded native prices (metrics_definitions.md §Open R;
        # positions.md §Stop Distance). The row's own prices are rounded to 2 dp,
        # too coarse for a share priced under £1.
        open_r = stop_distance_r = None
        if not split_pending and initial_stop and 0 < initial_stop < entry_price_display:
            initial_risk = entry_price_display - initial_stop
            open_r = round(float((current_price_native - entry_price_display) / initial_risk), 6)
            if current_trailing_stop_native > 0:
                stop_distance_r = round(float((current_price_native - current_trailing_stop_native) / initial_risk), 6)

        # ST-06 (BLG-SPEC-232, v9.22): the same figure GET /portfolio sends. Null
        # while a split is pending: the stop is pre-split and the price is not.
        stop_distance_pct = (
            None if split_pending else stop_distance_percent(current_price_native, current_trailing_stop_native)
        )

        # Build position dict
        positions_list.append({
            "id": str(pos['id']),
            # ST-11 (BLG-BE-90, EPIC-04, v8.7 — N+1 query audit): carry the
            # raw lifecycle columns through so get_lifecycle_fields_for_position()
            # (called once per position by the /positions endpoint) can pass
            # this dict straight to refresh_position_lifecycle() as
            # prefetched_position, instead of that function re-fetching the
            # same row via get_position_by_id() per position (a
            # clearly-attributable N+1: 1 list query + N redundant
            # single-row re-fetches). Not part of the endpoint's own
            # documented response contract -- popped back off before the
            # API response is returned, see get_positions_endpoint().
            "position_state": pos.get("position_state"),
            "state_history": pos.get("state_history"),
            "state_entered_at": pos.get("state_entered_at"),
            # ST-17 (BLG-BE-176, v9.16): the native entry display_status used, so
            # the badge compares with the same value (this row's entry_price is
            # already native and it has no fill_price). Popped with state_history.
            "native_entry_price": entry_price_display,
            "ticker": display_ticker,
            "market": pos['market'],
            "initial_stop": round(initial_stop, 2) if initial_stop is not None else None,
            "current_trailing_stop": round(current_trailing_stop_gbp, 2),
            # ST-02 (BLG-BE-103, v8.9): native-currency counterpart of current_trailing_stop
            # above (which is GBP-converted for US-market positions). initial_stop and
            # stop_price_native are already native — this field closes the gap so every
            # stop-price field on the position has an unambiguous native-currency sibling
            # the frontend can pair with the native currency symbol it derives from `market`.
            "current_trailing_stop_native": round(current_trailing_stop_native, 2),
            "risk_off_exit": risk_off_exit,
            "entry_date": str(pos['entry_date']),
            "entry_price": round(entry_price_display, 2),
            "shares": pos['shares'],
            "current_price": round(current_price_gbp, 2),
            "current_price_native": round(current_price_native, 2),
            "price_is_stale": price_is_stale,
            "open_r": open_r,
            "stop_distance_r": stop_distance_r,
            "stop_distance_pct": stop_distance_pct,
            # False when the stop fields use the initial stop because none is stored:
            # scripts/check_post_grace_stop_health.py alerts on it.
            "stop_is_stored": bool(pos.get('current_stop')),
            # ST-27 (BLG-BE-223, v9.18): split to confirm / splits applied.
            "split_pending": split_pending,
            "split_adjustments": split_adjustments,
            "stop_price": round(stop_price_gbp, 2),
            "stop_price_native": round(stop_price_native, 2),
            "pnl": round(pnl_gbp, 2),
            "pnl_percent": round(pnl_pct, 2),
            "holding_days": holding_days,
            "status": "open",
            "display_status": display_status,
            "exit_reason": None,
            "grace_period": grace_period,
            "grace_days_remaining": grace_days_remaining,
            "stop_reason": f"Grace period ({holding_days}/{GRACE_PERIOD_DAYS} days)" if grace_period else "Active",
            "atr_value": pos.get('atr', 0),
            "atr_calculated_at": atr_calculated_at,
            "stop_calculated_at": stop_calculated_at,
            "active_atr_multiplier": active_atr_multiplier,
            "atr_source": atr_source,
            "stop_calculation_source": stop_calculation_source,
            "stop_frozen_reason": stop_frozen_reason,
            "stop_last_moved_date": stop_last_moved_date,
            "previous_stop": previous_stop,
            "fx_rate": pos.get('fx_rate', 1.0),
            "live_fx_rate": live_fx_rate,
            # ST-05 (BLG-BE-169, v9.14): where live_fx_rate came from.
            "fx_rate_source": fx_info["fx_rate_source"],
            "fx_rate_as_of": fx_info["fx_rate_as_of"],
            "total_cost": round(pos.get('total_cost', 0), 2),
            "entry_note": pos.get('entry_note'),
            "exit_note": pos.get('exit_note'),
            "tags": pos.get('tags', []),
            "sector": sector,
            "industry": industry,
            "last_reviewed_at": last_reviewed_at,
        })
    
    print(f"✓ Returned {len(positions_list)} positions with live prices\n")
    
    return positions_list


# ============================================================================
# ANALYZE POSITIONS (Daily Analysis)
# ============================================================================

def analyze_positions() -> Dict:
    """
    Run daily position analysis with live prices and market regime
    
    Performs:
        - Fetches live prices for all open positions
        - Calculates P&L using current FX rates
        - Updates trailing stops based on profitability
        - Checks market regime (SPY/FTSE vs 200-day MA)
        - Determines EXIT or HOLD for each position
        - Updates position data in database
    
    Returns:
        Dictionary with:
            - analysis_date: Date of analysis
            - market_regime: SPY and FTSE risk status
            - live_fx_rate: Current GBP/USD rate
            - summary: Portfolio totals and exit count
            - actions: List of position actions (HOLD/EXIT)
    
    Raises:
        ValueError: If portfolio not found
    """
    print("\n" + "="*70)
    print("🔍 STARTING POSITION ANALYSIS")
    print("="*70)
    
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    
    portfolio_id = str(portfolio['id'])
    positions = get_positions(portfolio_id, status='open')
    # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): check for a split
    # before comparing prices, so an ex-date load before the nightly run does
    # not read a split as a stop breach. Cached per ticker per day.
    if positions and ensure_splits_detected(positions):
        positions = get_positions(portfolio_id, status='open')
    
    if not positions:
        print("✓ No open positions to analyze")
        return {
            "analysis_date": datetime.now().strftime('%Y-%m-%d'),
            "summary": {
                "total_value": 0,
                "total_pnl": 0,
                "exit_count": 0
            },
            "actions": []
        }
    
    # Get live FX rate
    live_fx_rate = get_live_fx_rate()
    # ST-09 (BLG-BE-205, v9.17, DS-40): record stop moves on this path too.
    record_moves = stop_move_columns_ready()
    move_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
    # Get market regime
    print("\n📊 Checking market regime...")
    market_regime = check_market_regime()
    print(f"   SPY: {market_regime_status(market_regime, 'US')}")
    print(f"   FTSE: {market_regime_status(market_regime, 'UK')}")
    
    # ST-01 (BLG-BE-138, v9.10, ruling (a)): stop multipliers come from the
    # fixed §11 source, never from the editable settings row.
    stop_settings = stop_multiplier_settings()
    
    actions = []
    total_value_gbp = 0
    total_pnl_gbp = 0
    
    print(f"\n💼 Analyzing {len(positions)} position(s)...")
    
    for pos in positions:
        pos = decimal_to_float(pos)
        
        print(f"\n{'='*70}")
        print(f"📈 Analyzing: {pos['ticker']} ({pos['market']})")
        print(f"{'='*70}")
        
        # Get live price
        print(f"   🔍 Fetching live price from Yahoo Finance...")
        live_price = get_current_price(pos['ticker'], pos.get('market'))
        
        # Determine entry price
        entry_price = native_entry_price(pos, live_fx_rate)
        
        if live_price:
            # ST-15 (v9.17): get_current_price returns UK prices in pounds.
            
            print(f"   ✓ Live price: {live_price:.2f}")
            print(f"   Entry price: {entry_price:.2f}")
            print(f"   Change: {((live_price - entry_price) / entry_price * 100):+.2f}%")
            current_price = live_price
        else:
            print(f"   ⚠️  Failed to fetch live price")
            print(f"   Using stored price: {pos.get('current_price', entry_price):.2f}")
            current_price = pos.get('current_price', entry_price)
        
        # Calculate metrics
        shares = pos['shares']
        # ST-27 (BLG-BE-223, v9.18): pre-split units while a split is pending.
        value_price = valuation_price(pos, current_price)
        
        # Calculate value and P&L
        current_value_native = value_price * shares
        if pos['market'] == 'US':
            current_value_gbp = current_value_native / live_fx_rate
            print(f"   💱 Converting USD to GBP (LIVE rate): ${current_value_native:.2f} / {live_fx_rate:.4f} = £{current_value_gbp:.2f}")
        else:
            current_value_gbp = current_value_native
        
        pnl_native, pnl_gbp, pnl_pct = calculate_position_pnl(
            entry_price=entry_price,
            current_price=value_price,
            shares=shares,
            market=pos['market'],
            live_fx_rate=live_fx_rate
        )
        
        if pos['market'] == 'US':
            print(f"   💰 P&L in GBP (LIVE rate): ${pnl_native:.2f} / {live_fx_rate:.4f} = £{pnl_gbp:.2f}")
        
        total_value_gbp += current_value_gbp
        total_pnl_gbp += pnl_gbp
        
        # Calculate holding days
        holding_days = calculate_holding_days(str(pos['entry_date']))
        
        print(f"   Holdings: {shares} shares = £{current_value_gbp:.2f} (GBP)")
        print(f"   P&L: £{pnl_gbp:+.2f} ({pnl_pct:+.2f}%)")
        print(f"   Days held: {holding_days}")
        
        # Get current stop from database (stored in NATIVE currency)
        current_stop_native = _stored_stop(pos)
        
        # Check grace period
        grace_period = holding_days < GRACE_PERIOD_DAYS
        atr_unavailable = False
        
        # Calculate trailing stop
        if grace_period:
            trailing_stop_native = current_stop_native
            display_stop_native = 0
            stop_reason = f"Grace period ({holding_days}/{GRACE_PERIOD_DAYS} days)"
            atr_mult = 0
            print(f"   🆕 Grace period active - no stop loss")
        else:
            # Get ATR value
            atr_value = pos.get('atr')
            if not atr_value or atr_value == 0:
                print(f"   ⚠️  No ATR in database, calculating...")
                atr_value = calculate_atr(market_symbol(pos['ticker'], pos.get('market')))

                if atr_value and atr_value > 0:
                    update_position(str(pos['id']), {
                        'atr': round(atr_value, 4),
                        # ST-01 (BLG-BE-135, EPIC-01, v9.9): stamp when ATR was
                        # actually freshly computed, not merely read from cache.
                        'atr_calculated_at': datetime.now(timezone.utc),
                        # ST-02 (BLG-BE-139, EPIC-01, v9.10): provenance.
                        'atr_source': 'fetched',
                    })
                    print(f"   💾 Stored calculated ATR: {atr_value:.2f}")
            
            if atr_value and atr_value > 0:
                # Get entry price in native currency
                entry_price_native = entry_price
                
                # Calculate trailing stop
                trailing_stop_native, stop_reason, atr_mult = calculate_trailing_stop(
                    current_price=current_price,
                    atr=atr_value,
                    is_profitable=(pnl_native > 0),
                    current_stop=current_stop_native,
                    entry_price=entry_price_native,
                    settings=stop_settings
                )
                
                display_stop_native = trailing_stop_native
                
                currency_symbol = "$" if pos['market'] == 'US' else "£"
                if trailing_stop_native > current_stop_native:
                    print(f"   📈 Stop moved up: {currency_symbol}{current_stop_native:.2f} → {currency_symbol}{trailing_stop_native:.2f}")
                else:
                    print(f"   📊 Stop unchanged: {currency_symbol}{trailing_stop_native:.2f}")
            else:
                # ST-02 (BLG-BE-139, EPIC-01, v9.10): no ATR available. Keep the
                # stored stop and flag the position. The previous behaviour
                # moved the stop up to entry, which for a losing position put
                # it above the current price and produced a stop-breach signal
                # that §7.2's wide-stop rule would not.
                trailing_stop_native = current_stop_native
                display_stop_native = trailing_stop_native
                stop_reason = "ATR unavailable - stop unchanged"
                atr_mult = 0
                atr_unavailable = True
                print(f"   ⚠️  No ATR value available, stop left unchanged")
        
        # Determine action
        is_uk = pos['market'] == 'UK'
        market_risk_on = market_regime['ftse_risk_on'] if is_uk else market_regime['spy_risk_on']
        
        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): while a detected
        # split is unconfirmed, no exit is recommended and nothing about the
        # stop is written: the stored entry and stop are in pre-split units.
        split_pending = is_split_pending(pos)
        if split_pending:
            should_exit, exit_reason = False, None
            stop_reason = "Split to confirm: stop paused"
        else:
            should_exit, exit_reason = should_exit_position(
                current_price=current_price,
                stop_price=trailing_stop_native,
                holding_days=holding_days,
                market_risk_on=market_risk_on,
                grace_period_days=GRACE_PERIOD_DAYS
            )
        
        if should_exit:
            action = "EXIT"
            if exit_reason == "Risk-Off Signal":
                stop_reason = "Market risk-off"
                print(f"   🔴 EXIT: Market risk-off")
            else:
                stop_reason = "Stop triggered"
                currency_symbol = "$" if pos['market'] == 'US' else "£"
                print(f"   🔴 EXIT: Stop loss hit ({currency_symbol}{trailing_stop_native:.2f})")
        else:
            action = "HOLD"
            print(f"   ✅ HOLD: {stop_reason}")
        
        # Update position in database (not while a split is pending, §9.1)
        if live_price and not split_pending:
            print(f"   💾 Updating position in database...")
            position_updates = {
                'current_price': round(current_price, 4),
                'holding_days': holding_days,
                'pnl': round(pnl_gbp, 2),
                'pnl_pct': round(pnl_pct, 2)
            }
            # ST-16 (BLG-BE-143, EPIC-03, v9.11; strategy_rules.md §6.3 v1.15):
            # during grace the stored stop is left exactly as it is -- not
            # rewritten, not even rounded. Trailing starts on day 10.
            if not grace_period:
                position_updates['current_stop'] = stop_to_store(trailing_stop_native, current_stop_native)
                if record_moves:
                    record_stop_move(position_updates, pos, position_updates['current_stop'], move_date)
            # ST-01 (BLG-BE-135, EPIC-01, v9.9): only stamp stop_calculated_at /
            # active_atr_multiplier when the stop was actually recalculated
            # against ATR (grace period carries the stop over unchanged, with
            # atr_mult=0 -- not a real multiplier value worth persisting).
            if not grace_period and atr_mult:
                position_updates['stop_calculated_at'] = datetime.now(timezone.utc)
                position_updates['active_atr_multiplier'] = atr_mult
                # ST-01 (v9.10, DS-26): which path last recalculated the stop.
                position_updates['stop_calculation_source'] = 'on_load'
            # ST-15 (BLG-FE-202, v9.12, DS-32): record a stop kept for lack of
            # ATR, and clear it on the next post-grace recompute that has one.
            if not grace_period:
                position_updates['stop_frozen_reason'] = 'atr_unavailable' if atr_unavailable else None
            update_position(str(pos['id']), position_updates)
        elif not grace_period and atr_unavailable and not split_pending:
            # ST-18 (BLG-BE-177, v9.16): no live price, and the stop was kept for
            # lack of ATR. Nothing else is written without a live price, but the
            # stop is still frozen, so record it now rather than waiting for the
            # nightly job (which writes only this field in the same case).
            update_position(str(pos['id']), {'stop_frozen_reason': 'atr_unavailable'})

        # Add to actions
        actions.append({
            "ticker": pos['ticker'],
            "market": pos['market'],
            "action": action,
            "exit_reason": exit_reason,
            "entry_price": round(entry_price, 2),
            "current_price": round(current_price, 2),
            "shares": shares,
            "pnl": round(pnl_gbp, 2),
            "pnl_pct": round(pnl_pct, 2),
            "current_stop": round(display_stop_native, 2),
            "holding_days": holding_days,
            "stop_reason": stop_reason,
            "grace_period": grace_period,
            "atr_unavailable": atr_unavailable,
            "split_pending": split_pending,
        })
    
    exit_count = len([a for a in actions if a['action'] == 'EXIT'])
    
    print(f"\n{'='*70}")
    print(f"📊 ANALYSIS COMPLETE")
    print(f"{'='*70}")
    print(f"Total Value: £{total_value_gbp:.2f} (GBP)")
    print(f"Total P&L: £{total_pnl_gbp:+.2f} (GBP)")
    print(f"Live FX Rate: {live_fx_rate:.4f}")
    print(f"Exit Signals: {exit_count}")
    print("="*70 + "\n")
    
    return {
        "analysis_date": datetime.now().strftime('%Y-%m-%d'),
        "market_regime": market_regime,
        "live_fx_rate": live_fx_rate,
        "summary": {
            "total_value": round(total_value_gbp, 2),
            "total_pnl": round(total_pnl_gbp, 2),
            "exit_count": exit_count
        },
        "actions": actions
    }


# ============================================================================
# NIGHTLY TRAILING STOP UPDATE (ST-01 / BLG-FEAT-46)
# ============================================================================

# ST-01 (BLG-BE-138, v9.10): aliases of the single §11 source, kept so the
# nightly job's existing references and tests read unchanged.
_INITIAL_ATR_MULT = INITIAL_ATR_MULTIPLIER
_PROFIT_ATR_MULT = PROFIT_ATR_MULTIPLIER
_ATR_PERIOD = ATR_PERIOD_DAYS


def run_nightly_trailing_stop_update() -> Dict:
    """
    Nightly job: recompute trailing stop for every open position past grace and
    store result. In-grace positions (holding days < GRACE_PERIOD_DAYS) keep
    their stored stop and are reported as skipped, reason "grace period"
    (ST-16, strategy_rules.md §6.3 v1.15).

    Strategy (strategy_rules.md §7.2, via calculate_trailing_stop):
      - In profit: new_stop = max(current_price − (PROFIT_ATR_MULT × ATR), entry_price)
      - Not in profit: new_stop = current_price − (INITIAL_ATR_MULT × ATR)
        (current price, not entry: entry − 5 × ATR is the §5 initial stop)
      - Ratchet: stored stop only ever moves up — max(current_stop, new_stop)

    Constants:
      INITIAL_ATR_MULT=5, PROFIT_ATR_MULT=2, ATR_PERIOD=14

    Returns summary dict with per-position results.
    """
    _SETTINGS = stop_multiplier_settings()

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")

    portfolio_id = str(portfolio['id'])
    positions = get_positions(portfolio_id, status='open')
    live_fx_rate = get_live_fx_rate()
    # ST-09 (BLG-BE-205, v9.17): one UTC date for the run, written to
    # stop_last_moved_date and returned as run_date, so the two always agree.
    run_date = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    # ST-09 (DS-40): if the move columns are missing, ratchet without recording.
    record_moves = stop_move_columns_ready()

    results = []
    for pos in positions:
        pos = decimal_to_float(pos)
        position_id = str(pos['id'])

        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): a pending split
        # pauses the recompute. The provider's history is split-adjusted, so
        # an ATR or stop computed now would be stored in post-split units
        # against a pre-split entry and stop.
        if is_split_pending(pos):
            results.append({"ticker": pos['ticker'], "market": pos.get('market'), "status": "skipped", "reason": "split to confirm"})
            continue

        live_price = get_current_price(pos['ticker'], pos.get('market'))
        if not live_price:
            results.append({"ticker": pos['ticker'], "status": "skipped", "reason": "price unavailable"})
            continue


        entry_price = native_entry_price(pos, live_fx_rate)

        # Recalculate ATR at _ATR_PERIOD to ensure freshness
        atr_value = calculate_atr(market_symbol(pos['ticker'], pos.get('market')), period=_ATR_PERIOD)
        atr_fresh = bool(atr_value)
        if not atr_value or atr_value == 0:
            atr_value = pos.get('atr', 0)
        if not atr_value or atr_value == 0:
            # ST-15 (BLG-FE-202, v9.12, DS-32): the stop is kept, so record why,
            # for GET /positions' frozen-stop indicator. Post-grace only: during
            # grace the stop is frozen by rule (§6.3), not for lack of ATR.
            if calculate_holding_days(str(pos['entry_date'])) >= GRACE_PERIOD_DAYS:
                update_position(position_id, {'stop_frozen_reason': 'atr_unavailable'})
            results.append({"ticker": pos['ticker'], "status": "skipped", "reason": "ATR unavailable"})
            continue

        current_stop_native = _stored_stop(pos)
        holding_days = calculate_holding_days(str(pos['entry_date']))
        now_utc = datetime.now(timezone.utc)

        # ST-39 (BLG-BE-255, v9.22): P&L goes with every price written, calculated
        # as GET /positions does. The briefing and chat read the stored figures.
        pnl_native, pnl_gbp, pnl_pct = calculate_position_pnl(
            entry_price, live_price, pos['shares'], pos['market'], live_fx_rate
        )
        price_updates = {
            'current_price': round(live_price, 4),
            'pnl': round(pnl_gbp, 2),
            'pnl_pct': round(pnl_pct, 2),
        }

        # ST-16 (BLG-BE-143, EPIC-03, v9.11; strategy_rules.md §6.3 v1.15):
        # during grace the stored stop is the §5 initial stop and is neither
        # recalculated nor ratcheted -- the same grace test as the on-load
        # path. Only the non-stop fields are refreshed; a stop already raised
        # before this rule is kept (§7.3).
        if holding_days < GRACE_PERIOD_DAYS:
            grace_updates = {
                **price_updates,
                'atr': round(atr_value, 4),
                'holding_days': holding_days,
            }
            if atr_fresh:
                grace_updates['atr_source'] = 'fetched'
                grace_updates['atr_calculated_at'] = now_utc
            update_position(position_id, grace_updates)
            results.append({"ticker": pos['ticker'], "market": pos['market'], "status": "skipped", "reason": "grace period"})
            continue

        new_stop_native, stop_reason, atr_mult = calculate_trailing_stop(
            current_price=live_price,
            atr=atr_value,
            is_profitable=(pnl_native > 0),
            current_stop=current_stop_native,
            entry_price=entry_price,
            settings=_SETTINGS,
        )

        nightly_updates = {
            **price_updates,
            'current_stop': stop_to_store(new_stop_native, current_stop_native),
            'atr': round(atr_value, 4),
            'holding_days': holding_days,
            # ST-01 (BLG-BE-135, EPIC-01, v9.9): the nightly job always
            # freshly recomputes both ATR and the stop in the same pass, so
            # both timestamps are stamped together here.
            'stop_calculated_at': now_utc,
            'active_atr_multiplier': atr_mult,
            # ST-01 (v9.10, DS-26): which path last recalculated the stop.
            'stop_calculation_source': 'nightly',
            # ST-15 (v9.12, DS-32): an ATR was available, so the stop is not frozen.
            'stop_frozen_reason': None,
        }
        # ST-02 (BLG-BE-139, EPIC-01, v9.10): a freshly fetched ATR is
        # 'fetched'. When the fetch failed and the stored ATR was reused, its
        # existing provenance is left as it was.
        if atr_fresh:
            nightly_updates['atr_source'] = 'fetched'
            # Only a fresh fetch moves atr_calculated_at ("freshly recomputed,
            # not merely read from cache", DS-22). A reused stored ATR keeps
            # its original timestamp.
            nightly_updates['atr_calculated_at'] = now_utc
        # ST-09 (BLG-BE-205, v9.17, DS-40): record when and from where the stop moved.
        if record_moves:
            record_stop_move(nightly_updates, pos, nightly_updates['current_stop'], run_date)
        update_position(position_id, nightly_updates)

        results.append({
            "ticker": pos['ticker'],
            "market": pos['market'],
            "status": "updated",
            "previous_stop": round(current_stop_native, 2),
            "new_stop": round(new_stop_native, 2),
            "stop_moved": new_stop_native > current_stop_native,
            "atr_mult": atr_mult,
            "reason": stop_reason,
        })

    updated = sum(1 for r in results if r['status'] == 'updated')
    skipped = sum(1 for r in results if r['status'] == 'skipped')
    return {
        "run_date": run_date,
        "positions_processed": len(positions),
        "updated": updated,
        "skipped": skipped,
        "results": results,
    }


# ============================================================================
# NIGHTLY RISK-OFF EXIT ALERTS (ST-05 / BLG-FEAT-49)
# ============================================================================

def run_nightly_risk_off_alerts() -> Dict:
    """
    Nightly job: flag open positions with risk_off_exit alert based on market regime.

    Logic:
      - If SPY < MA200: set risk_off_exit=True for all open US positions
      - If FTSE < MA200: set risk_off_exit=True for all open UK positions
      - Clear (risk_off_exit=False) when the relevant index recovers above MA200
      - Unknown regime (ST-03): that market's flags are left unchanged

    Market isolation: US risk-off does NOT affect UK positions and vice versa.
    """
    from database import update_positions_risk_off_exit

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")

    portfolio_id = str(portfolio['id'])
    positions = get_positions(portfolio_id, status='open')
    # ST-27 (BLG-BE-223, v9.18): a split recorded first is not flagged below.
    if positions and ensure_splits_detected(positions):
        positions = get_positions(portfolio_id, status='open')
    market_regime = check_market_regime()

    spy_risk_on = market_regime.get('spy_risk_on')
    ftse_risk_on = market_regime.get('ftse_risk_on')
    us_status = market_regime_status(market_regime, 'US')
    uk_status = market_regime_status(market_regime, 'UK')

    us_risk_off = us_status == REGIME_RISK_OFF
    uk_risk_off = uk_status == REGIME_RISK_OFF

    flagged_us = 0
    cleared_us = 0
    flagged_uk = 0
    cleared_uk = 0

    for pos in positions:
        pos = decimal_to_float(pos)
        position_id = str(pos['id'])
        market = pos['market']

        # ST-03 ruling (a): an unknown regime never triggers the risk-off
        # exit and does not clear one either — the flag is left as it was.
        if (us_status if market == 'US' else uk_status) == REGIME_UNKNOWN:
            continue

        if market == 'US':
            new_flag = us_risk_off
            if new_flag:
                flagged_us += 1
            else:
                cleared_us += 1
        else:
            new_flag = uk_risk_off
            if new_flag:
                flagged_uk += 1
            else:
                cleared_uk += 1

        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): no exit
        # recommendation while a detected split is unconfirmed. The flag is
        # cleared; the first run after confirmation sets it again if it applies.
        if new_flag and is_split_pending(pos):
            new_flag = False
            if market == 'US':
                flagged_us -= 1
                cleared_us += 1
            else:
                flagged_uk -= 1
                cleared_uk += 1

        update_positions_risk_off_exit(position_id, new_flag)

    return {
        "run_date": datetime.now().strftime('%Y-%m-%d'),
        "market_regime": {
            "spy_risk_on": spy_risk_on,
            "ftse_risk_on": ftse_risk_on,
        },
        "us_risk_off": us_risk_off,
        "uk_risk_off": uk_risk_off,
        "us_regime_status": us_status,
        "uk_regime_status": uk_status,
        "us_positions_flagged": flagged_us,
        "us_positions_cleared": cleared_us,
        "uk_positions_flagged": flagged_uk,
        "uk_positions_cleared": cleared_uk,
    }


# ============================================================================
# ADD POSITION
# ============================================================================

def add_position(
    ticker: str,
    market: str,
    entry_date: str,
    shares: float,
    entry_price: float,
    fx_rate: Optional[float] = None,
    atr_value: Optional[float] = None,
    entry_note: Optional[str] = None,
    tags: Optional[List[str]] = None,
    fill_price: Optional[float] = None,
    trade_plan_id: Optional[str] = None
) -> Dict:
    """
    Add a new position to the portfolio with automatic fee calculation
    
    Args:
        ticker: Stock symbol (e.g., "NVDA", "FRES")
        market: "US" or "UK"
        entry_date: Entry date (YYYY-MM-DD)
        shares: Number of shares (fractional supported)
        entry_price: Entry price in native currency
        fx_rate: Optional GBP/USD rate (auto-fetched if not provided for US)
        atr_value: Optional ATR value (auto-calculated if not provided)
    
    Returns:
        Dictionary with:
            - ticker: Display ticker
            - total_cost: Total cost in GBP
            - fees_paid: Fees paid in GBP
            - entry_price: Entry price in native currency
            - initial_stop: Initial stop level
            - remaining_cash: Cash balance after entry
            - position_id: UUID of created position
    
    Raises:
        ValueError: If portfolio not found, invalid market, or insufficient funds
    """
    # ST-05 (BLG-FE-222, EPIC-01, v9.15): normalise the ticker once (trim,
    # upper-case), as GET /market/atr/{ticker} does, so the previewed stop
    # equals the saved initial_stop for untrimmed or lower-case input.
    ticker = (ticker or "").strip().upper()
    if not ticker:
        raise ValueError("ticker is required")

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")

    portfolio_id = str(portfolio['id'])

    print(f"\n📝 Adding new position: {ticker}")
    
    # Validate market
    if market not in ['US', 'UK']:
        raise ValueError("Market must be 'US' or 'UK'")

    # ST-18 (BLG-FE-203, EPIC-03, v9.12): a typed ATR whose stop multiple meets
    # or exceeds the entry price would store a stop at or below zero — usually
    # an ATR typed in pence or cents. Rejected (400 via the endpoint's
    # ValueError handler), matching Trade Entry's inline error
    # (position_form.md v1.9 §ATR (14-day)).
    if atr_value and atr_value > 0 and INITIAL_ATR_MULTIPLIER * atr_value >= entry_price:
        currency = '£' if market == 'UK' or ticker.endswith('.L') else '$'
        raise ValueError(
            f"atr_value {atr_value:g} puts the initial stop at or below zero: "
            f"{INITIAL_ATR_MULTIPLIER:g} × ATR must be less than the entry price ({entry_price:g}). "
            f"ATR is in {currency}, not pence or cents."
        )

    # Auto-detect market from ticker if needed
    if ticker.endswith('.L') and market == 'US':
        market = 'UK'
        print(f"   Auto-detected UK market from .L suffix")
    
    # Add .L suffix for UK stocks if missing
    if market == 'UK' and not ticker.endswith('.L'):
        ticker = f"{ticker}.L"
        print(f"   Added .L suffix: {ticker}")
    
    # Get settings for fees
    settings_list = get_settings()
    settings = settings_list[0] if settings_list else None
    
    # Calculate entry details
    entry_price_native = entry_price
    
    # Get or validate FX rate for US stocks
    if market == 'US':
        if fx_rate and fx_rate > 0:
            fx_rate_to_use = fx_rate
            print(f"   Using provided FX rate: {fx_rate_to_use:.4f}")
        else:
            fx_rate_to_use = get_live_fx_rate()
            print(f"   Using live FX rate: {fx_rate_to_use:.4f}")
    else:
        fx_rate_to_use = 1.0
    
    # Calculate gross cost in native currency
    gross_cost_native = entry_price_native * shares
    
    # Calculate fees
    if market == 'UK':
        fee_breakdown = calculate_uk_entry_fees(gross_cost_native, settings or {})
        fee_type = 'stamp_duty'
        print(f"   UK fees: £{fee_breakdown['commission']:.2f} commission + £{fee_breakdown['stamp_duty']:.2f} stamp duty = £{fee_breakdown['total']:.2f}")
    else:
        fee_breakdown = calculate_us_entry_fees(gross_cost_native, settings or {})
        fee_type = 'fx_fee'
        print(f"   US fees: ${fee_breakdown['fx_fee']:.2f} FX fee")
    
    total_fees_native = fee_breakdown['total']
    
    # Total cost in native currency
    total_cost_native = gross_cost_native + total_fees_native
    
    # Convert to GBP for portfolio tracking
    if market == 'US':
        entry_price_gbp = entry_price_native / fx_rate_to_use
        total_cost_gbp = total_cost_native / fx_rate_to_use
        fees_paid_gbp = total_fees_native / fx_rate_to_use
        print(f"   💱 Total cost: ${total_cost_native:.2f} / {fx_rate_to_use:.4f} = £{total_cost_gbp:.2f}")
    else:
        entry_price_gbp = entry_price_native
        total_cost_gbp = total_cost_native
        fees_paid_gbp = total_fees_native
    
    # Check if enough cash
    current_cash = float(portfolio['cash'])
    if total_cost_gbp > current_cash:
        raise ValueError(
            f"Insufficient funds. Need £{total_cost_gbp:.2f}, have £{current_cash:.2f}"
        )
    
    # Get or calculate ATR.
    # ST-02 (BLG-BE-139, EPIC-01, v9.10): record where the ATR came from, so
    # the invented 2%-of-entry substitute is no longer silent (DS-25).
    if atr_value and atr_value > 0:
        atr_source = 'user'
    else:
        print(f"   Calculating ATR for {ticker}...")
        atr_value = calculate_atr(ticker)
        atr_source = 'fetched'
        if not atr_value:
            # Use default 2% of entry price if can't calculate
            atr_value = entry_price_native * 0.02
            atr_source = 'fallback'
            print(f"   ⚠️  Using default ATR (2% of entry): {atr_value:.2f}")

    # ST-06 (EPIC-02, v9.13, BLG-BE-180): a fetched (or, defensively, fallback)
    # ATR whose stop multiple meets or exceeds the entry price gives no §5 stop.
    # Rejected (400 via the endpoint's ValueError handler), the same rule as the
    # typed-ATR guard above (Strategy Rules & System Intent Owner ruling (A),
    # ESC-EXEC-20261017-02). The 2% fallback cannot trigger it (stop = 0.9 x entry).
    if atr_source != 'user' and INITIAL_ATR_MULTIPLIER * atr_value >= entry_price_native:
        raise ValueError(
            # ST-04 (EPIC-01, v9.19, BLG-UX-06): plain words with a next step, no
            # rule reference (glossary.md §UI Labels, 2026-12-10); period from the constant.
            f"The {atr_source} {ATR_PERIOD_DAYS}-day ATR ({atr_value:g}) is too large for this entry: "
            f"{INITIAL_ATR_MULTIPLIER:g} × ATR is at or above the entry price ({entry_price_native:g}), "
            f"so the stop would be at or below zero. The position was not recorded. "
            f"{NO_STOP_NEXT_STEP}"
        )

    # Calculate initial stop
    initial_stop_native = calculate_initial_stop(entry_price_native, atr_value, multiplier=INITIAL_ATR_MULTIPLIER)
    
    print(f"   Entry price: {entry_price_native:.2f}")
    print(f"   ATR: {atr_value:.2f}")
    print(f"   Initial stop: {initial_stop_native:.2f}")
    
    # Create position record
    position_data = {
        'ticker': ticker,
        'market': market,
        'entry_date': entry_date,
        'entry_price': entry_price_gbp,
        'fill_price': entry_price_native,
        'fill_currency': 'USD' if market == 'US' else 'GBP',
        'fx_rate': fx_rate_to_use,
        'shares': shares,
        'total_cost': total_cost_gbp,
        'fees_paid': fees_paid_gbp,
        'fee_type': fee_type,
        'initial_stop': initial_stop_native,
        'current_stop': initial_stop_native,
        'current_price': entry_price_native,
        'atr': atr_value,
        'atr_source': atr_source,
        'holding_days': 0,
        'pnl': 0,
        'pnl_pct': 0,
        'status': 'open',
        'entry_note': entry_note,
        'tags': tags,
        'user_fill_price': fill_price,
        # ST-01 (EPIC-01, v8.0): stamp the active strategy version at entry,
        # forward-only — no backfill of existing rows.
        'strategy_version_at_entry': get_current_strategy_version(),
    }

    # Create position in database
    new_position = create_position(portfolio_id, position_data)

    # Update portfolio cash
    new_cash = current_cash - total_cost_gbp
    update_portfolio_cash(portfolio_id, new_cash)

    # BLG-BE-46: auto-link this new position to the most recent unlinked draft
    # trade plan for the same ticker/market, if one exists. The pre-trade
    # planning flow (TradePlan.js) and position-entry flow (TradeEntry.js) are
    # separate pages with no explicit hand-off between them, which left
    # trade_plans.position_id permanently NULL in production. Best-effort —
    # a lookup/link failure must not block position creation.
    #
    # ST-01 (EPIC-01, v7.3): when the caller passes an explicit trade_plan_id
    # (the "Start Trade from Plan" action), link that exact plan instead of the
    # ticker/market best-effort match — deterministic, no reliance on there
    # being exactly one unlinked plan per ticker.
    #
    # ST-03 (BLG-BE-91, EPIC-02, v8.6): trade-plan linkage is the enforced
    # DEFAULT path, not silently optional -- track and surface the outcome
    # (trade_plan_linked / trade_plan_id) in the response instead of only a
    # server-side print(), so the entry flow (and any test/staging check) can
    # observe when a position was created with no trade plan behind it, per
    # trade_plan.md §10's "Start Trade from Plan" default-path intent.
    trade_plan_linked = False
    linked_trade_plan_id = None
    try:
        plan_to_link = (
            get_trade_plan_by_id(trade_plan_id, portfolio_id)
            if trade_plan_id
            else get_unlinked_trade_plan_for_entry(portfolio_id, ticker, market)
        )
        # ST-59 (BLG-BE-214, v9.23): a plan already traded or given up is not linked.
        if plan_to_link and plan_to_link.get("status") in ("active", "closed", "abandoned"):
            print(f"   ⚠️  Trade plan {plan_to_link['id']} is {plan_to_link['status']}; not linked")
        elif plan_to_link and not plan_to_link.get("position_id") and update_trade_plan(
            str(plan_to_link["id"]), portfolio_id, {"position_id": str(new_position["id"]), "status": "active"}
        ):  # no row back: the plan was closed or abandoned since it was read
            trade_plan_linked = True
            linked_trade_plan_id = str(plan_to_link["id"])
            print(f"   ✓ Linked trade plan {plan_to_link['id']} to new position")
        elif not plan_to_link:
            print(f"   ⚠️  No trade plan linked — position created without a pre-trade plan")
    except Exception as e:
        print(f"   ⚠️  Trade plan auto-link skipped: {e}")

    print(f"   ✓ Position created")
    print(f"   Cash: £{current_cash:.2f} → £{new_cash:.2f}\n")

    # Return response
    display_ticker = ticker.replace('.L', '') if market == 'UK' else ticker

    return {
        "ticker": display_ticker,
        "total_cost": round(total_cost_gbp, 2),
        "fees_paid": round(fees_paid_gbp, 2),
        "entry_price": round(entry_price_native, 2),
        "trade_plan_linked": trade_plan_linked,
        "trade_plan_id": linked_trade_plan_id,
        "initial_stop": round(initial_stop_native, 2),
        "remaining_cash": round(new_cash, 2),
        "position_id": str(new_position['id']),
        # ST-03 (EPIC-01, v8.0): §4.1.5 requires the FX rate used be returned
        # for auditability — was already persisted to positions.fx_rate but
        # never surfaced in this response.
        "fx_rate_used": round(fx_rate_to_use, 4),
    }


# ============================================================================
# EXIT POSITION
# ============================================================================

def strategy_parameter_snapshot(position: Dict, holding_days: int) -> Dict:
    """The strategy parameters in force on a position at exit (ST-17, BLG-FR-06,
    EPIC-03, v9.11; data_model.md DS-29).

    Copied onto the trade_history row so a closed trade can be tied to the rules
    that produced its stops, even if strategy_rules.md §11 changes later.

    - active_atr_multiplier: the multiplier behind the stop in force. Taken from
      the position's own active_atr_multiplier (stamped on every post-grace
      recompute). A position exited in grace with none stamped is still on its
      §5 initial stop (frozen in grace, strategy_rules.md §6.3 v1.15), so the
      initial multiplier applies. Otherwise unknown: NULL, never invented.
    - atr: the position's stored ATR.
    - grace_period_days: the §6.2 / §11 grace length.
    - parameter_source: where the multiplier and grace length come from:
      strategy_parameters.py, the single source of the fixed §11 values since
      the v9.10 ruling (named by the ST-16 ruling, ESC-EXEC-20261008-01), with
      the strategy version in force (strategy_version_registry).
    """
    multiplier = position.get('active_atr_multiplier')
    if multiplier is None and holding_days < GRACE_PERIOD_DAYS:
        multiplier = INITIAL_ATR_MULTIPLIER
    atr = position.get('atr')
    return {
        'active_atr_multiplier': float(multiplier) if multiplier is not None else None,
        'atr': float(atr) if atr is not None else None,
        'grace_period_days': GRACE_PERIOD_DAYS,
        'parameter_source': f"strategy_parameters.py@{get_current_strategy_version()}",
    }


def _close_linked_trade_plans(position_id: str, portfolio_id: str) -> List[str]:
    """Set every `active` trade plan linked to this position to `closed`.

    ST-11 (BLG-BE-211, EPIC-05, v9.17). Called only on a full exit. Only
    `active` plans move: `closed` and `abandoned` are terminal, and a linked
    plan in any other status was set there by hand through
    PUT /trade-plans/{id}, so it is left alone. update_trade_plan() audit-logs
    the change with source 'position-exit', so it reads differently from a
    user's own edit. Best-effort, per plan: one failed write does not stop
    the others or the exit. Returns the IDs closed.
    """
    closed_ids: List[str] = []
    try:
        plans = get_trade_plans_by_position(position_id, portfolio_id)
    except Exception as e:
        print(f"   ⚠️  Trade plan close skipped: {e}")
        return closed_ids
    for plan in plans:
        if plan.get("status") != "active":
            continue
        try:
            update_trade_plan(str(plan["id"]), portfolio_id, {"status": "closed"}, audit_source="position-exit")
            closed_ids.append(str(plan["id"]))
            print(f"   ✓ Trade plan {plan['id']} closed with its position")
        except Exception as e:
            print(f"   ⚠️  Trade plan {plan.get('id')} close skipped: {e}")
    return closed_ids


# Next step for an entry with no valid stop; Trade Entry's caption ends with the same sentence.
NO_STOP_NEXT_STEP = "Check the entry price; if it is right, the strategy has no stop for this trade, so skip it."


SPLIT_PENDING_EXIT_ERROR = (
    "A stock split on this position is waiting for confirmation. Confirm the split "
    "on Positions first, so the exit is recorded in post-split shares and prices."
)


def exit_position(
    position_id: str,
    exit_price: float,
    shares: Optional[float] = None,
    exit_date: Optional[str] = None,
    exit_reason: Optional[str] = None,
    exit_fx_rate: Optional[float] = None,
    exit_note: Optional[str] = None,
    idempotency_key: Optional[str] = None,
) -> Dict:
    """
    Exit a position (full or partial) and record in trade history

    ST-21 (BLG-BE-228, v9.19): the trade row, the position and cash are written
    in one transaction that locks the position (database.exit_transaction), so
    two requests for the same exit cannot both pass the "already closed" check.
    idempotency_key (the Exit dialog's key, DS-44) makes a repeated submit return
    the first exit's result, with already_recorded: true, and write nothing.
    
    Args:
        position_id: UUID of position to exit
        exit_price: Exit price in native currency (REQUIRED - from broker)
        shares: Number of shares to exit (None = all shares)
        exit_date: Exit date YYYY-MM-DD (None = today)
        exit_reason: Reason for exit (default "Manual Exit")
        exit_fx_rate: GBP/USD rate from broker (REQUIRED for US stocks)
    
    Returns:
        Dictionary with:
            - ticker: Stock symbol
            - market: US or UK
            - exit_price: Exit price in native currency
            - shares: Shares exited
            - gross_proceeds: Gross proceeds in GBP
            - exit_fees: Total fees in GBP
            - fee_breakdown: Commission, stamp duty, FX fee
            - net_proceeds: Net proceeds in GBP
            - realized_pnl: Realized P&L in GBP
            - realized_pnl_pct: Realized P&L percentage
            - new_cash_balance: Portfolio cash after exit
            - exit_fx_rate: FX rate used
            - exit_date: Exit date used
            - is_partial_exit: True if shares remain
            - remaining_shares: Shares remaining (0 if full exit)
    
    Raises:
        ValueError: If position not found, already closed, invalid shares,
                   or missing FX rate for US stocks
    """
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    
    portfolio_id = str(portfolio['id'])
    
    # Get the position
    positions = get_positions(portfolio_id)
    position = None
    for pos in positions:
        if str(pos['id']) == position_id:
            position = pos
            break
    
    if not position:
        raise ValueError("Position not found")
    
    # ST-21 (BLG-BE-228, v9.19): a repeat of a recorded exit is answered with
    # the first result before anything is validated, since the position has
    # changed since (closed, or fewer shares after a partial exit). A repeat
    # that overlaps the first is caught again under the lock.
    if idempotency_key:
        try:
            recorded = find_recorded_exit(portfolio_id, position_id, idempotency_key)
        except Exception as e:
            print(f"   ⚠️  idempotency_key lookup unavailable: {e}")
            recorded = None
        if isinstance(recorded, ExitAlreadyRecorded):
            if not replay_matches(recorded.trade, shares, exit_price, exit_date,
                                  exit_fx_rate, exit_reason, exit_note):
                raise ValueError(EXIT_KEY_REUSED_ERROR)
            print(f"   ↩︎ Exit request {idempotency_key} already recorded; returning the first result")
            settings_list = get_settings()
            return _replayed_exit_result(recorded, settings_list[0] if settings_list else None, position)

    if position['status'] == 'closed':
        raise ValueError("Position already closed")

    # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): with a split pending,
    # the stored shares and entry are in pre-split units while the broker's
    # exit price is post-split, so the realised P&L would be wrong. The
    # split is confirmed first (one click on Positions).
    if is_split_pending(position):
        raise ValueError(SPLIT_PENDING_EXIT_ERROR)
    
    # Validate exit price
    if exit_price <= 0:
        raise ValueError("Exit price must be greater than 0")
    
    # Validate shares
    total_shares = float(position['shares'])
    exit_shares = float(shares) if shares else total_shares
    
    if exit_shares <= 0:
        raise ValueError("Shares to exit must be greater than 0")
    
    if exit_shares > total_shares:
        raise ValueError(
            f"Insufficient shares. Position has {total_shares} shares, exit requested {exit_shares}"
        )
    
    # Validate FX rate for US stocks
    if position['market'] == 'US':
        if exit_fx_rate and exit_fx_rate > 0:
            fx_rate_to_use = exit_fx_rate
            print(f"✓ Exit FX rate: {fx_rate_to_use:.4f} (user-provided from broker)")
        else:
            raise ValueError(
                "FX rate is required for US stock exits. Please provide the GBP/USD rate from your broker statement."
            )
    else:
        fx_rate_to_use = 1.0
    
    print(f"\n📤 Exiting position: {position['ticker']}")
    print(f"   Shares to exit: {exit_shares} of {total_shares}")
    print(f"   Exit price: {exit_price:.2f} (user-provided)")
    
    # Get settings
    settings_list = get_settings()
    settings = settings_list[0] if settings_list else None
    
    market = position['market']
    # ST-16 (BLG-BE-175, v9.16): the native entry written to trade_history.entry_price
    # (NOT NULL, native currency). position.get('fill_price', ...) returned None for
    # a US row whose fill_price is NULL, and the trade_history write failed. Use the
    # same fallback as the recompute paths: fill_price, else entry_price (GBP) x the
    # stored fx_rate, else x this exit's fx_rate.
    position_floats = decimal_to_float(dict(position))
    entry_price = native_entry_price(position_floats, fx_rate_to_use)
    stored_entry_fx_rate = position_floats.get('fx_rate')
    
    # Calculate exit proceeds
    proceeds = calculate_exit_proceeds(
        exit_price=exit_price,
        shares=exit_shares,
        market=market,
        exit_fx_rate=fx_rate_to_use,
        settings=settings or {}
    )
    
    gross_proceeds_gbp = proceeds['gross_proceeds_gbp']
    exit_fees_gbp = proceeds['exit_fees_gbp']
    net_proceeds_gbp = proceeds['net_proceeds_gbp']
    fee_breakdown = proceeds['fee_breakdown']
    
    if market == 'UK':
        print(f"   UK exit fees: £{fee_breakdown['commission']:.2f} commission")
    else:
        print(f"   US exit fees: ${fee_breakdown['fx_fee']:.2f} FX fee")
        print(f"   💱 FX conversion: ${proceeds['net_proceeds_native']:.2f} / {fx_rate_to_use:.4f} = £{net_proceeds_gbp:.2f}")
    
    # Calculate realized P&L
    total_cost = float(position['total_cost'])
    realized_pnl_gbp, realized_pnl_pct = calculate_realized_pnl(
        net_proceeds_gbp=net_proceeds_gbp,
        total_cost=total_cost,
        shares_exited=exit_shares,
        total_shares=total_shares
    )
    
    # Calculate proportional costs.
    #
    # ST-12 (EPIC-04, v8.6, BLG-BE-91 follow-on audit): exit_total_cost and
    # exit_entry_fees are rounded to 2dp HERE (matching the NUMERIC(12,2)/
    # NUMERIC(10,2) DB columns they get persisted to), and the *remaining*
    # position total_cost/fees_paid (below) is derived by subtracting this
    # already-rounded figure from the already-rounded starting total_cost/
    # fees_paid -- not by independently rounding a second, separately
    # computed unrounded remainder. This "round once, derive the rest by
    # exact subtraction" ordering is what a proportional-allocation split
    # needs to telescope exactly: summing every exit_total_cost across a
    # position's full partial-exit lifecycle always reconstructs the
    # original total_cost to the cent, regardless of share count or how
    # many partial exits occur. The prior version rounded exit_total_cost
    # and remaining_cost independently from two separately-unrounded
    # values, which does not telescope -- an agent-mediated review of the
    # original "immaterial, bounded" conclusion (docs/product/decisions/
    # multi-currency-cost-basis-rounding-audit--2026-08-12.md) produced a
    # counter-example (37 sequential single-share exits of a £12,345.67
    # position drifting £0.12, 6x the originally-asserted bound) proving
    # the drift does compound in the general case. See
    # tests/test_multi_currency_cost_basis_rounding_audit.py for the
    # regression coverage.
    cost_per_share = total_cost / total_shares
    exit_total_cost = round(cost_per_share * exit_shares, 2)

    entry_fees = float(position.get('fees_paid', 0))
    entry_fees_per_share = entry_fees / total_shares
    exit_entry_fees = round(entry_fees_per_share * exit_shares, 2)
    
    # Calculate holding period
    exit_date_str = exit_date or datetime.now().strftime('%Y-%m-%d')
    holding_days = calculate_holding_days(
        entry_date=str(position['entry_date']),
        exit_date=exit_date_str
    )
    
    if exit_date:
        print(f"   📅 Exit date: {exit_date_str} (user-provided)")
    else:
        print(f"   📅 Exit date: {exit_date_str} (today)")
    
    print(f"   Gross proceeds: £{gross_proceeds_gbp:.2f}")
    print(f"   Exit fees: £{exit_fees_gbp:.2f}")
    print(f"   Net proceeds: £{net_proceeds_gbp:.2f}")
    print(f"   Cost of exited shares: £{exit_total_cost:.2f}")
    print(f"   Realized P&L: £{realized_pnl_gbp:+.2f} ({realized_pnl_pct:+.2f}%)")
    
    # Get exit reason
    reason = exit_reason if exit_reason else 'Manual Exit'

    # Snapshot the linked plan's planned entry, for Plan vs Reality's entry delta. No plan,
    # or a plan without one, stores NULL (ST-54, BLG-BE-212; ruling 2026-12-29: no fallback).
    planned_entry_price = None
    try:
        ensure_planned_entry_price_column()
        plans = get_trade_plans_by_position(position_id, portfolio_id)
        if plans:
            plan = choose_trade_plan(plans)
            if plan.get('planned_entry_price'):
                # entry_price is already divided by each confirmed split's ratio (§9.1),
                # so the plan's price is put in the same units (ST-55, BLG-BE-262).
                planned_entry_price = float(plan_in_position_units(plan, position)['planned_entry_price'])
    except Exception:
        pass  # best-effort; null is acceptable for pre-arc4 trades

    # Create trade history record
    trade_data = {
        'position_id': position_id,  # BLG-TECH-07: FK enables stop_price JOIN for R-multiple
        'ticker': position['ticker'],
        'market': market,
        'entry_date': position['entry_date'],
        'exit_date': exit_date_str,
        'shares': exit_shares,
        'entry_price': entry_price,
        'exit_price': exit_price,
        'total_cost': exit_total_cost,
        'gross_proceeds': gross_proceeds_gbp,
        'net_proceeds': net_proceeds_gbp,
        'entry_fees': exit_entry_fees,
        'exit_fees': exit_fees_gbp,
        'pnl': realized_pnl_gbp,
        'pnl_pct': realized_pnl_pct,
        'holding_days': holding_days,
        'exit_reason': reason,
        # NULL stays NULL for a US row (entry_fx_rate is nullable); UK keeps 1.0.
        'entry_fx_rate': (
            float(stored_entry_fx_rate) if stored_entry_fx_rate is not None
            else (None if market == 'US' else 1.0)
        ),
        'exit_fx_rate': fx_rate_to_use,
        'entry_note': position.get('entry_note'),
        'exit_note': exit_note,
        'tags': position.get('tags'),
        'fill_price': position.get('user_fill_price'),
        'planned_entry_price': planned_entry_price,
        **strategy_parameter_snapshot(position, holding_days),
    }
    
    # ST-21 (BLG-BE-228, v9.19): DS-44 stores the request key. If the column
    # cannot be added, the exit still runs under the lock without a key.
    if idempotency_key:
        try:
            ensure_trade_history_idempotency_key_column()
            trade_data['idempotency_key'] = idempotency_key
        except Exception as e:
            print(f"   ⚠️  idempotency_key column unavailable, exiting without a key: {e}")
            idempotency_key = None

    is_partial_exit = exit_shares < total_shares

    try:
        # The stored values this exit's figures come from: a confirmed split's
        # read is adjusted, and keeps the stored ones in split_original. The
        # lock compares them as stored.
        stored = position.get('split_original') or position
        expected_inputs = {field: stored.get(field) for field in ('shares', 'total_cost', 'fees_paid')}
        # A split confirmed or detected between the read and the lock changes
        # the units this exit's figures are in (ST-27); the lock re-counts them.
        # A read with no split rows in the portfolio carries no split keys: 0 and 0.
        expected_inputs['split_confirmed'] = len(position.get('split_adjustments') or [])
        expected_inputs['split_pending'] = 1 if position.get('split_pending') else 0
        with exit_transaction(portfolio_id, position_id, expected_inputs, idempotency_key):
            print(f"   💾 Creating trade history record...")
            create_trade_history(portfolio_id, trade_data)
            print(f"   ✓ Trade history created")

            if is_partial_exit:
                # Partial exit - update position to reduce shares
                remaining_shares = total_shares - exit_shares
                # Exact remainder, not an independent re-round: total_cost/entry_fees
                # are already 2dp (read back from a NUMERIC(12,2)/NUMERIC(10,2)
                # column), and exit_total_cost/exit_entry_fees are already rounded
                # above -- subtracting two already-2dp values needs no further
                # rounding and is what makes the per-exit split telescope exactly
                # (see the comment above exit_total_cost's computation).
                remaining_cost = round(total_cost, 2) - exit_total_cost
                remaining_fees = round(entry_fees, 2) - exit_entry_fees

                print(f"   📝 Partial exit: {remaining_shares} shares remaining")

                # ST-27 (BLG-BE-223, v9.18): after a confirmed split the row read here
                # is in adjusted units; the stored columns stay in their original units.
                update_position(position_id, stored_units_for_split(position, {
                    'shares': remaining_shares,
                    'total_cost': remaining_cost,
                    'fees_paid': remaining_fees
                }))

                print(f"   ✓ Position updated: {remaining_shares} shares remaining")
            else:
                # Full exit - close the position. (The pre-v9.19 fallback for
                # missing exit columns is gone: a failed statement now aborts
                # the whole exit transaction, and the columns exist.)
                print(f"   💾 Full exit: closing position...")
                update_position(position_id, {
                    'status': 'closed',
                    'exit_date': exit_date_str,
                    'exit_price': exit_price,
                    'exit_reason': reason
                })
                print(f"   ✓ Position closed")

            # Cash is re-read under the portfolio row lock, so a concurrent
            # exit or cash movement is not overwritten.
            locked_portfolio = get_portfolio() or portfolio
            current_cash = float(locked_portfolio['cash'])
            new_cash = current_cash + net_proceeds_gbp
            update_portfolio_cash(portfolio_id, new_cash)
    except ExitAlreadyRecorded as replay:
        if not replay_matches(replay.trade, shares, exit_price, exit_date,
                              exit_fx_rate, exit_reason, exit_note):
            raise ValueError(EXIT_KEY_REUSED_ERROR)
        print(f"   ↩︎ Exit request {idempotency_key} already recorded; returning the first result")
        return _replayed_exit_result(replay, settings, position)

    print(f"   ✓ Cash updated: £{current_cash:.2f} → £{new_cash:.2f}\n")

    if not is_partial_exit:
        # ST-11 (BLG-BE-211, EPIC-05, v9.17): data_model.md §Trade Plan
        # Lifecycle — `active` → `closed` when the linked position closes.
        # Best-effort, like add_position()'s link step: a failure here must
        # not undo or block the exit. A partial exit leaves the plan `active`.
        # Runs after the exit transaction commits.
        _close_linked_trade_plans(position_id, portfolio_id)
    
    return {
        "ticker": position['ticker'],
        "market": market,
        "exit_price": round(exit_price, 2),
        "shares": exit_shares,
        "gross_proceeds": round(gross_proceeds_gbp, 2),
        "exit_fees": round(exit_fees_gbp, 2),
        "fee_breakdown": fee_breakdown,
        "net_proceeds": round(net_proceeds_gbp, 2),
        "realized_pnl": round(realized_pnl_gbp, 2),
        "realized_pnl_pct": round(realized_pnl_pct, 2),
        "new_cash_balance": round(new_cash, 2),
        "exit_fx_rate": fx_rate_to_use,
        "exit_date": exit_date_str,
        "is_partial_exit": is_partial_exit,
        "remaining_shares": round(total_shares - exit_shares, 4) if is_partial_exit else 0
    }

def _replayed_exit_result(replay: ExitAlreadyRecorded, settings: Optional[Dict],
                          position: Optional[Dict] = None) -> Dict:
    """The response for a repeated exit request (ST-21, DS-44): built from the
    trade row the first request wrote, so it shows what was recorded, plus the
    current cash and position state. fee_breakdown is recomputed from that row
    (it is not stored)."""
    trade = decimal_to_float(dict(replay.trade))
    exit_price = float(trade['exit_price'])
    shares = float(trade['shares'])
    fx_rate = float(trade.get('exit_fx_rate') or 1.0)
    proceeds = calculate_exit_proceeds(
        exit_price=exit_price,
        shares=shares,
        market=trade['market'],
        exit_fx_rate=fx_rate,
        settings=settings or {},
    )
    still_open = replay.position_status != 'closed'
    # The position's current remaining shares, as the positions list shows them
    # (split-adjusted by the splits confirmed now; the lock refuses an exit
    # whose split count changed, so a split confirmed after the first exit
    # is the only way this differs from the first response).
    remaining = replay.position_shares or 0
    factors = (position or {}).get('split_factors')
    if factors:
        remaining = snap_shares(remaining * factors['shares_factor'])
    exit_date = trade.get('exit_date')
    return {
        "ticker": trade['ticker'],
        "market": trade['market'],
        "exit_price": round(exit_price, 2),
        "shares": shares,
        "gross_proceeds": round(float(trade.get('gross_proceeds') or 0), 2),
        "exit_fees": round(float(trade.get('exit_fees') or 0), 2),
        "fee_breakdown": proceeds['fee_breakdown'],
        "net_proceeds": round(float(trade.get('net_proceeds') or 0), 2),
        "realized_pnl": round(float(trade.get('pnl') or 0), 2),
        "realized_pnl_pct": round(float(trade.get('pnl_pct') or 0), 2),
        "new_cash_balance": round(replay.cash, 2) if replay.cash is not None else None,
        "exit_fx_rate": fx_rate,
        "exit_date": str(exit_date)[:10] if exit_date is not None else None,
        "is_partial_exit": still_open,
        "remaining_shares": round(remaining, 4) if still_open else 0,
        "already_recorded": True,
    }


def update_note(position_id: str, entry_note: str) -> Dict:
    """
    Update entry note for a position.
    
    Args:
        position_id: UUID of position
        entry_note: Note text (can be empty to clear)
    
    Returns:
        Updated position with note
    """
    if not position_id:
        raise ValueError("Position ID is required")
    
    # Validate position exists
    position = get_position(position_id)
    if not position:
        raise ValueError(f"Position {position_id} not found")
    
    # Update note in database
    before_note = position.get('entry_note')
    result = update_position_note(position_id, entry_note)

    # Audit trail (ST-06, EPIC-06, v7.9, BLG-BE-73) — manual override outside
    # the automated trade lifecycle.
    create_position_audit_log_entry(position_id, "note", "entry_note", before_note, entry_note)

    return result


def mark_position_reviewed(position_id: str) -> Dict:
    """
    Set last_reviewed_at = NOW() for the given position (ST-15, BLG-FEAT-68, v7.0).

    Portfolio-ownership check (ST-04, BLG-BE-61, v7.1): routes through
    get_position() first, matching update_note()/update_tags() above — the
    prior direct database.mark_position_reviewed(position_id) call had no
    ownership check at all (raw UPDATE ... WHERE id = %s, no portfolio_id
    filter), unlike every other position-mutating endpoint in this file.

    Args:
        position_id: UUID of position

    Returns:
        Updated position dict with id and last_reviewed_at
    """
    if not position_id:
        raise ValueError("Position ID is required")

    # Validate position exists and belongs to the active portfolio
    position = get_position(position_id)
    if not position:
        raise ValueError(f"Position {position_id} not found")

    before_reviewed_at = position.get('last_reviewed_at')
    result = db_mark_position_reviewed(position_id)
    if result is None:
        raise ValueError(f"Position {position_id} not found")

    # Audit trail (ST-06, EPIC-06, v7.9, BLG-BE-73) — manual override outside
    # the automated trade lifecycle.
    create_position_audit_log_entry(
        position_id, "mark-reviewed", "last_reviewed_at",
        before_reviewed_at, result.get('last_reviewed_at'),
    )

    return result


def update_tags(position_id: str, tags: List[str]) -> Dict:
    """
    Update tags for a position.
    
    Args:
        position_id: UUID of position
        tags: List of tag strings (e.g., ["momentum", "breakout"])
    
    Returns:
        Updated position with tags
    """
    if not position_id:
        raise ValueError("Position ID is required")
    
    # Validate position exists
    position = get_position(position_id)
    if not position:
        raise ValueError(f"Position {position_id} not found")
    
    # Validate tags (lowercase, no special chars except hyphen)
    validated_tags = []
    for tag in tags:
        clean_tag = tag.strip().lower()
        if clean_tag and re.match(r'^[a-z0-9-]+$', clean_tag):
            validated_tags.append(clean_tag)
    
    # Update tags in database
    before_tags = position.get('tags')
    result = update_position_tags(position_id, validated_tags)

    # Audit trail (ST-06, EPIC-06, v7.9, BLG-BE-73) — manual override outside
    # the automated trade lifecycle.
    create_position_audit_log_entry(position_id, "tags", "tags", before_tags, validated_tags)

    return result


def get_available_tags(portfolio_id: str) -> List[str]:
    """Get all unique tags used in portfolio"""
    return get_all_tags(portfolio_id)


_SPLIT_INTERNAL_KEYS = frozenset({"split_pending", "split_adjustments", "split_original", "split_factors"})


def filter_by_tags(portfolio_id: str, tags: List[str]) -> List[Dict]:
    """Search positions by tags"""
    if not tags:
        raise ValueError("At least one tag is required")
    
    # ST-58 (BLG-BE-232, v9.23): without the split read path's internal keys.
    return [{k: v for k, v in p.items() if k not in _SPLIT_INTERNAL_KEYS}
            for p in search_positions_by_tags(portfolio_id, tags)]

def get_position(position_id: str) -> Optional[Dict]:
    """Get a single position by ID"""
    portfolio = get_portfolio()
    if not portfolio:
        return None
    
    portfolio_id = str(portfolio['id'])
    positions = get_positions(portfolio_id)
    
    for pos in positions:
        if str(pos['id']) == position_id:
            return decimal_to_float(pos)
    
    return None
