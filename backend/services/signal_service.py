"""
Signal Service

Business logic for momentum signal generation including:
- Momentum signal generation from price data
- Signal retrieval and filtering
- Signal status updates
- Signal deletion

All functions are independent of FastAPI for maximum testability.
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta, timezone
import pandas as pd

from database import (
    get_portfolio,
    get_positions,
    get_settings,
    create_signal,
    get_signals as db_get_signals,
    get_signals_for_ticker as db_get_signals_for_ticker,
    update_signal as db_update_signal,
    delete_signal as db_delete_signal,
    download_ticker_data,
    compute_atr_simple,
    save_month_end_evaluation,
    is_month_end_evaluated,
    record_momentum_signal_run,
    get_momentum_signal_run,
    get_latest_momentum_signal_run,
)
from services.ticker_universe_service import get_all_tickers

from config import MA_PERIOD, MOMENTUM_LOOKBACK_DAYS, TOP_N_SIGNALS
from utils.pricing import get_live_fx_rate, to_major_currency_units
from utils.formatting import decimal_to_float
from .sizing_service import size_position, size_batch_inv_vol


def generate_momentum_signals(
    lookback_days: int = 252,
    top_n: int = 5,
    ma_period: int = 200,
    atr_period: int = 14,
    volatility_window: int = 60,
) -> Dict:
    """
    Generate momentum signals based on current portfolio state
    
    Args:
        lookback_days: Momentum calculation period (default 252 = 1 year)
        top_n: Number of top momentum stocks to signal (default 5)
        ma_period: Moving average period for trend filter (default 200)
        atr_period: ATR calculation period (default 14)
        volatility_window: Volatility calculation window (default 60)
    
    Returns:
        Dictionary with:
            - signals_generated: Total number of signals
            - new_signals: Number of new signals (not already held)
            - already_held: Number of signals for stocks already in portfolio
            - signal_date: Signal generation date
            - fx_rate: GBP/USD rate used
            - available_cash: Cash available for new positions
            - market_regime: SPY and FTSE risk status
            - signals: List of signal dictionaries
    
    Raises:
        ValueError: If portfolio not found or price data unavailable
    
    Note:
        - Only generates signals in risk-on market conditions
        - Filters by 200-day MA trend (price > MA200)
        - Calculates position sizing based on available cash
        - Saves signals to database for later review
    """
    print("\n" + "="*70)
    print("🎯 GENERATING MOMENTUM SIGNALS")
    print("="*70)
    # BLG-BE-207: only a run with the strategy_rules.md §8.4 settings may set the
    # ranking that the month-end job tests and Positions shows.
    is_strategy_ranking = (lookback_days, top_n, ma_period) == (
        MOMENTUM_LOOKBACK_DAYS, TOP_N_SIGNALS, MA_PERIOD)
    
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    
    portfolio_id = str(portfolio['id'])
    available_cash = float(portfolio['cash'])
    
    # Get open positions to check for already-held stocks
    open_positions = get_positions(portfolio_id, status='open')
    held_tickers = set([pos['ticker'] for pos in open_positions])
    
    print(f"Portfolio cash: £{available_cash:,.2f}")
    print(f"Open positions: {len(open_positions)}")
    print(f"Held tickers: {held_tickers}\n")
    
    # Get settings
    settings_list = get_settings()
    settings = settings_list[0] if settings_list else None
    
    # Load universe — active ticker_universe entries, not the deprecated `tickers` table (BLG-BE-40)
    tickers = [row['ticker'] for row in get_all_tickers(active_only=True)]

    print(f"Universe: {len(tickers)} tickers")
    
    # Calculate dates
    end_date = datetime.now()
    start_date = end_date - timedelta(days=lookback_days + 300)
    
    signal_date_str = end_date.strftime('%Y-%m-%d')
    
    # Download prices for all tickers
    print("Downloading price data...\n")

    prices_dict = {}
    # Store full DataFrames (close + high + volume) for supplementary indicators (ST-09)
    full_data_dict = {}
    failed = []

    for ticker in tickers:
        df_price = download_ticker_data(
            ticker,
            start_date.strftime('%Y-%m-%d'),
            end_date.strftime('%Y-%m-%d')
        )
        if df_price is not None and len(df_price) >= lookback_days:
            prices_dict[ticker] = df_price['close']
            full_data_dict[ticker] = df_price
        else:
            failed.append(ticker)

    if not prices_dict:
        raise ValueError("Failed to download price data")

    prices = pd.DataFrame(prices_dict)
    prices = prices.ffill(limit=5)
    
    print(f"✓ Downloaded {len(prices.columns)} tickers")
    if failed:
        print(f"⚠️  Failed: {len(failed)} tickers\n")
    
    # Get live FX rate
    live_fx_rate = get_live_fx_rate()
    
    # Download market indices
    print("Checking market regime...")
    spy_data = download_ticker_data(
        "SPY", 
        start_date.strftime('%Y-%m-%d'), 
        end_date.strftime('%Y-%m-%d')
    )
    ftse_data = download_ticker_data(
        "^FTSE", 
        start_date.strftime('%Y-%m-%d'), 
        end_date.strftime('%Y-%m-%d')
    )
    
    # Benchmark momentum for relative_strength_pct (ST-09 supplementary indicator)
    spy_benchmark_momentum = None
    ftse_benchmark_momentum = None

    # ST-03 ruling (a), strategy_rules.md §4.2.1: a market whose index data is
    # unavailable is unknown (None), not assumed risk-on, so it gets no entry
    # signals until it is measured.
    spy_risk_on = None
    ftse_risk_on = None
    if spy_data is None:
        print("⚠️  SPY data unavailable — US regime unknown, no US entry signals")
    else:
        spy_close = spy_data['close']
        spy_ma200 = spy_close.rolling(ma_period).mean()
        spy_risk_on = bool(spy_close.iloc[-1] > spy_ma200.iloc[-1])

        # Benchmark momentum over same lookback_days (for relative_strength_pct)
        spy_mom_series = spy_close.pct_change(lookback_days)
        if len(spy_mom_series) > 0 and not pd.isna(spy_mom_series.iloc[-1]):
            spy_benchmark_momentum = spy_mom_series.iloc[-1]

    if ftse_data is None:
        print("⚠️  FTSE data unavailable — UK regime unknown, no UK entry signals")
    else:
        ftse_close = ftse_data['close']
        ftse_ma200 = ftse_close.rolling(ma_period).mean()
        ftse_risk_on = bool(ftse_close.iloc[-1] > ftse_ma200.iloc[-1])

        ftse_mom_series = ftse_close.pct_change(lookback_days)
        if len(ftse_mom_series) > 0 and not pd.isna(ftse_mom_series.iloc[-1]):
            ftse_benchmark_momentum = ftse_mom_series.iloc[-1]
    
    print(f"SPY: {'Unknown' if spy_risk_on is None else ('🟢 Risk On' if spy_risk_on else '🔴 Risk Off')}")
    print(f"FTSE: {'Unknown' if ftse_risk_on is None else ('🟢 Risk On' if ftse_risk_on else '🔴 Risk Off')}\n")
    
    # Calculate momentum
    print("Calculating momentum...")
    momentum = prices.pct_change(lookback_days, fill_method=None)
    
    # Calculate MA200 trend
    ma200 = prices.rolling(ma_period).mean()
    trend = prices > ma200
    
    # Get latest values
    latest_momentum = momentum.iloc[-1]
    latest_trend = trend.iloc[-1]
    latest_prices = prices.iloc[-1]
    
    # Calculate ATR for all tickers
    print("Calculating ATR...")
    atr_dict = {}
    for ticker in prices.columns:
        atr = compute_atr_simple(prices[ticker], atr_period)
        if len(atr) > 0 and not pd.isna(atr.iloc[-1]):
            atr_dict[ticker] = atr.iloc[-1]
    
    # Calculate volatility
    print("Calculating volatility...")
    volatility_dict = {}
    for ticker in prices.columns:
        returns = prices[ticker].pct_change()
        vol = returns.rolling(volatility_window).std()
        if len(vol) > 0 and not pd.isna(vol.iloc[-1]):
            volatility_dict[ticker] = vol.iloc[-1]

    # ST-09: Pre-compute 50-day MA for price_vs_50d_ma supplementary indicator
    ma50 = prices.rolling(50).mean()

    # Rank stocks by momentum
    ranks = latest_momentum.rank(ascending=False, method='first')
    
    # Generate signals
    print("\nGenerating signals...\n")
    signals = []
    # Ranked tickers whose price units are unknown. They stay in the recorded ranking, so
    # the month-end job does not read a held one as having dropped out.
    ranked_without_signal = []
    
    for ticker in prices.columns:
        # Check trend and rank
        if pd.isna(latest_trend[ticker]) or not latest_trend[ticker]:
            continue
        
        if pd.isna(ranks[ticker]) or ranks[ticker] > top_n:
            continue
        
        # Check market regime
        is_uk = ticker.endswith('.L')
        market_risk_on = ftse_risk_on if is_uk else spy_risk_on
        
        # Risk-off or unknown (None): no entry signal (§4.2.1, ST-03 ruling (a)).
        if not market_risk_on:
            continue
        
        # Get price and ATR
        native_price = latest_prices[ticker]
        native_atr = atr_dict.get(ticker)
        
        if pd.isna(native_atr) or native_atr == 0:
            continue
        
        # Convert to GBP
        if is_uk:
            # London listings are quoted in pence or in pounds; the bars say which
            # (ST-50, BLG-BE-218, v9.23). Without it the units are unknown.
            quote_currency = full_data_dict[ticker].attrs.get('currency')
            if not quote_currency:
                print(f"⚠️  {ticker}: no quote currency, no signal")
                ranked_without_signal.append(ticker)
                continue
            price_gbp = to_major_currency_units(native_price, quote_currency)
            atr_gbp = to_major_currency_units(native_atr, quote_currency)
            price_display = price_gbp
            currency = "GBP"
            market = "UK"
        else:
            # US prices in USD
            price_gbp = native_price / live_fx_rate
            atr_gbp = native_atr / live_fx_rate
            price_display = native_price
            currency = "USD"
            market = "US"
        
        # Get volatility
        vol = volatility_dict.get(ticker, 0)
        if pd.isna(vol) or vol == 0:
            continue
        
        # Check if already held
        status = 'already_held' if ticker in held_tickers else 'new'

        # -------------------------------------------------------------------
        # ST-09 supplementary indicators (display-only, do not affect rank)
        # -------------------------------------------------------------------

        # 1. relative_strength_pct: stock momentum vs benchmark (informational)
        benchmark_mom = spy_benchmark_momentum if market == 'US' else ftse_benchmark_momentum
        stock_mom = latest_momentum[ticker]
        if benchmark_mom is not None and not pd.isna(stock_mom) and not pd.isna(benchmark_mom):
            relative_strength_pct = round((stock_mom - benchmark_mom) * 100, 2)
        else:
            relative_strength_pct = None

        # 2. week52_high_proximity_pct: how far below the 52-week high (native price)
        full_df = full_data_dict.get(ticker)
        if full_df is not None and 'high' in full_df.columns and len(full_df) >= 252:
            week52_high = full_df['high'].iloc[-252:].max()
            if week52_high and week52_high > 0:
                week52_high_proximity_pct = round(
                    (native_price - float(week52_high)) / float(week52_high) * 100, 2
                )
            else:
                week52_high_proximity_pct = None
        else:
            week52_high_proximity_pct = None

        # 3. avg_daily_volume_20d: average daily volume over last 20 trading days
        if full_df is not None and 'volume' in full_df.columns and len(full_df) >= 20:
            recent_vol_series = full_df['volume'].iloc[-20:].dropna()
            avg_daily_volume_20d = (
                int(recent_vol_series.mean()) if len(recent_vol_series) > 0 else None
            )
        else:
            avg_daily_volume_20d = None

        # 4. price_vs_50d_ma: % deviation from 50-day moving average (native price)
        ma50_val = ma50[ticker].iloc[-1] if ticker in ma50.columns else None
        if ma50_val is not None and not pd.isna(ma50_val) and float(ma50_val) > 0:
            price_vs_50d_ma = round((native_price - float(ma50_val)) / float(ma50_val) * 100, 2)
        else:
            price_vs_50d_ma = None

        signals.append({
            'ticker': ticker,
            'market': market,
            'rank': int(ranks[ticker]),
            'momentum_percent': round(latest_momentum[ticker] * 100, 2),
            'current_price': round(price_display, 2),
            'price_gbp': round(price_gbp, 2),
            'atr_value': round(atr_gbp, 4),
            'volatility': round(vol, 6),
            'initial_stop': round(
                price_display - (5 * (atr_gbp if currency == 'GBP' else native_atr)),
                2
            ),
            'status': status,
            # ST-09 supplementary indicators — display-only, no effect on rank
            'relative_strength_pct': relative_strength_pct,
            'week52_high_proximity_pct': week52_high_proximity_pct,
            'avg_daily_volume_20d': avg_daily_volume_20d,
            'price_vs_50d_ma': price_vs_50d_ma,
        })
    
    # ST-41 (BLG-BE-261): a market whose index download failed has no ranking.
    markets_measured = [m for m, risk_on in (("US", spy_risk_on), ("UK", ftse_risk_on)) if risk_on is not None]

    if not signals:
        print("⚠️  No qualifying signals found\n")
        if is_strategy_ranking:
            _record_run_completed(portfolio_id, signal_date_str, ranked_without_signal, markets_measured)
        return {
            "signals_generated": 0,
            "new_signals": 0,
            "already_held": 0,
            "signal_date": signal_date_str,
            "fx_rate": live_fx_rate,
            "available_cash": available_cash,
            "market_regime": {
                "spy_risk_on": spy_risk_on,
                "ftse_risk_on": ftse_risk_on
            },
            "signals": []
        }
    
    # Sort by rank
    signals_sorted = sorted(signals, key=lambda x: x['rank'])

    # ST-04 (BLG-FEAT-48): Inverse-volatility batch sizing for new signal entries.
    # Manual position sizing (POST /portfolio/size → size_position()) is untouched — RISK-03.
    new_signals = [s for s in signals_sorted if s['status'] == 'new']
    already_held_signals = [s for s in signals_sorted if s['status'] != 'new']

    if new_signals:
        new_signals = size_batch_inv_vol(new_signals, available_cash, fx_rate=live_fx_rate)

    for signal in already_held_signals:
        signal['allocation_gbp'] = 0
        signal['suggested_shares'] = 0
        signal['total_cost'] = 0
        signal['inv_vol_weight'] = 0
        signal['reason'] = None

    signals_sorted = sorted(new_signals + already_held_signals, key=lambda x: x['rank'])
    
    # Save to database
    print(f"Saving {len(signals_sorted)} signals to database...")
    
    for signal_data in signals_sorted:
        signal_data['portfolio_id'] = portfolio_id
        signal_data['signal_date'] = signal_date_str
        create_signal(portfolio_id, decimal_to_float(signal_data))
    
    print(f"✓ Saved {len(signals_sorted)} signals\n")
    if is_strategy_ranking:
        _record_run_completed(
            portfolio_id, signal_date_str, [s['ticker'] for s in signals_sorted] + ranked_without_signal, markets_measured)
    print("="*70 + "\n")
    
    return {
        "signals_generated": len(signals_sorted),
        "new_signals": len([s for s in signals_sorted if s['status'] == 'new']),
        "already_held": len([s for s in signals_sorted if s['status'] == 'already_held']),
        "signal_date": signal_date_str,
        "fx_rate": live_fx_rate,
        "available_cash": available_cash,
        "market_regime": {
            "spy_risk_on": spy_risk_on,
            "ftse_risk_on": ftse_risk_on
        },
        "signals": [decimal_to_float(s) for s in signals_sorted]
    }


def _record_run_completed(portfolio_id: str, signal_date_str: str, tickers: List[str],
                          markets_measured: List[str]) -> None:
    """Write the momentum run's completion marker (DS-39, ST-30/ST-32, BLG-OPS-190/192).

    Written only after the run has saved its signals, so a run that fails part
    way leaves no marker. A failed write is logged, not raised: the signals are
    already saved, and the month-end job then reports the run as missing
    (a false alert, never a ranking built from an incomplete run).
    """
    try:
        record_momentum_signal_run(portfolio_id, signal_date_str, tickers, markets_measured)
    except Exception as exc:
        print(f"⚠️  Could not record momentum run completion for {signal_date_str}: {exc}")


# Month-end job timing (BLG-BE-251). GitHub starts scheduled runs late, often
# after midnight UTC, and never early.
MONTH_END_JOB_TIME_UTC = (22, 45)   # rebalance-exit.yml: evaluated from then on
MOMENTUM_RUN_HOUR_UTC = 16          # daily-snapshot.yml: runs from then on count
MONTH_END_CATCH_UP_DAYS = 7         # how long a missed month-end can still be evaluated


MARKETS = ("US", "UK")


def _month_ends_to_evaluate(now: datetime) -> List[Tuple[datetime, List[str]]]:
    """The month-ends whose evaluation time (22:45 UTC that day) has passed, at
    most MONTH_END_CATCH_UP_DAYS ago, oldest first, each with the markets it is
    the month-end of. Usually one; two when the exchanges' last sessions differ
    (August 2026: UK 28th, US 31st)."""
    hour, minute = MONTH_END_JOB_TIME_UTC
    found = []
    for days_back in range(MONTH_END_CATCH_UP_DAYS, -1, -1):
        due = (now - timedelta(days=days_back)).replace(hour=hour, minute=minute, second=0, microsecond=0)
        markets = rebalance_markets(due)
        if due <= now and markets:
            found.append((due, markets))
    return found


def rebalance_markets(day: datetime) -> List[str]:
    """The markets for which `day` is the last trading day of its month (§8.4)."""
    return [m for m in MARKETS if _is_last_trading_day_of_month(day, m)]


def _is_last_trading_day_of_month(check_date: datetime, market: str) -> bool:
    """True if `check_date` is a session of the market's exchange and its next
    session is in another month (ST-45, BLG-BE-187, v9.21: exchange holidays,
    not weekends only)."""
    from services.uk_market_calendar import is_session
    d = check_date.date()
    if not is_session(d, market):
        return False
    nxt = d + timedelta(days=1)
    while not is_session(nxt, market):
        nxt += timedelta(days=1)
    return nxt.month != d.month


def next_rebalance(today: datetime, market: str) -> Dict:
    """The market's next month-end rebalance evaluation day on or after `today`,
    and how many of its trading days are left to it (0 on the day itself), for
    GET /positions (ST-01, BLG-FEAT-105). Uses the month-end job's own test."""
    from services.uk_market_calendar import is_session
    day, trading_days = today, 0
    while not _is_last_trading_day_of_month(day, market):
        day += timedelta(days=1)
        if is_session(day.date(), market):
            trading_days += 1
    return {
        "next_rebalance_date": day.strftime('%Y-%m-%d'),
        "trading_days_to_rebalance": trading_days,
    }


def add_month_end_ranking_fields(positions: List[Dict]) -> None:
    """Add the month-end ranking fields to GET /positions rows, in place (ST-01,
    BLG-FEAT-105; position_endpoints.md §GET /positions). Display only: the
    month-end job reads its own run (get_momentum_signal_run).

    The job often starts after midnight UTC, so a month-end it can still evaluate
    stays the next rebalance (0 trading days left) until it has done so.

    The ranking is the latest run that measured the holding's market (ST-41).

    A failed read leaves the ranking fields null, or the date at the next
    month-end, and is logged, so it never fails the positions list."""
    if not positions:
        return
    now = datetime.now(timezone.utc)
    runs, rebalance_from = {}, {}   # market -> its latest run; its month-end not yet evaluated
    try:
        portfolio = get_portfolio()
        if portfolio:
            portfolio_id = str(portfolio['id'])
            for market in {pos["market"] for pos in positions}:
                runs[market] = get_latest_momentum_signal_run(portfolio_id, market)
            for due, markets in _month_ends_to_evaluate(now):
                for market in markets:
                    if due.date() < now.date() and not is_month_end_evaluated(
                            portfolio_id, due.strftime('%Y-%m-%d'), market):
                        rebalance_from[market] = due
    except Exception as exc:
        print(f"⚠️  Could not read the latest momentum ranking or month-end evaluation: {exc}")
    for pos in positions:
        run = runs.get(pos["market"])
        ranking = run["tickers_ranked"] if run else []
        # The rows show UK tickers without ".L"; the ranking stores them with it.
        ticker = pos["ticker"]
        if pos["market"] == "UK" and not ticker.endswith(".L"):
            ticker = f"{ticker}.L"
        in_ranking = ticker in ranking
        pos["in_top_ranking"] = in_ranking if run else None
        pos["momentum_rank"] = ranking.index(ticker) + 1 if in_ranking else None
        pos["ranking_run_date"] = run["run_date"] if run else None
        due = rebalance_from.get(pos["market"])
        # A month-end before the position was opened is not its next rebalance.
        pos.update(next_rebalance(now if due is None or _opened_after(pos, due) else due, pos["market"]))


def _ranking_window(month_end: datetime):
    """When a momentum run must have completed (UTC) to supply this month-end's
    ranking: from 16:00 that day to the end of the next NYSE session. Price
    history stops at the day before a run, so a run up to and including that
    session ranks on the month-end's own closes; a later one would not."""
    from services.us_market_calendar import next_nyse_session
    start = month_end.replace(hour=MOMENTUM_RUN_HOUR_UTC, minute=0, tzinfo=timezone.utc)
    days = (next_nyse_session(month_end.date()) - month_end.date()).days
    return start, start.replace(hour=0) + timedelta(days=days + 1)


def _opened_after(pos: Dict, day: datetime) -> bool:
    """True if the position's entry date is after `day`. Unknown: False."""
    entry = pos.get('entry_date')
    return bool(entry) and str(entry)[:10] > day.strftime('%Y-%m-%d')


def _in_grace_period(pos: Dict, today) -> bool:
    """True while the position is in its §6 grace period (calendar days since
    entry below GRACE_PERIOD_DAYS), the same test the production backtest uses
    (strategy_engine.py: holding_days < min_hold_days). An unknown entry date
    is treated as post-grace."""
    # Local import: tests patch this module's `datetime`.
    from datetime import date as _date, datetime as _datetime
    from strategy_parameters import GRACE_PERIOD_DAYS
    entry = pos.get('entry_date')
    if not entry:
        return False
    if isinstance(entry, _datetime):
        entry_date = entry.date()
    elif isinstance(entry, _date):
        entry_date = entry
    else:
        try:
            entry_date = _datetime.strptime(str(entry)[:10], '%Y-%m-%d').date()
        except ValueError:
            return False
    return (today.date() - entry_date).days < GRACE_PERIOD_DAYS


def generate_rebalance_exit_signals() -> Dict:
    """
    ST-03 (BLG-FEAT-47): Generate exit_rebalance signals on the last trading day
    of each calendar month.

    Implements strategy_rules.md §8.4 (v1.17; ST-05, BLG-GOV-391, ruling
    ESC-EXEC-20261016-01).

    Logic:
      1. Find the month-end to evaluate: one whose 22:45 UTC job time has
         passed, up to 7 days ago, so a run GitHub starts after midnight
         still evaluates it and a missed one is caught up (BLG-BE-251). None, or
         already evaluated: return early. "Today" below is that month-end.
         Each market is evaluated on its own last session (ST-45, BLG-BE-187)
         and recorded on its own (ST-41, BLG-BE-261).
      2. Read today's momentum ranking from the completion marker the
         momentum signal run (generate_momentum_signals) writes once it has
         saved its signals (DS-39): the tickers it ranked, so dismissing or
         entering a signal since cannot change it. A run counts for a market
         only if it measured that market's regime: a failed index download is
         no ranking (BLG-BE-261). With no such run, create no signals for the
         market and return screener_run_missing=True; the endpoint reports it
         as a failure (BLG-OPS-190) and later runs try again. A measured market
         with no ranked tickers is an empty ranking (BLG-OPS-192).
      3. For each open position NOT in the ranking (and opened by month-end):
         - Skip if §8.2 applies (risk_off_exit set): the risk-off exit governs.
         - Skip if §8.1 applies: price at or below the trailing stop, after
           the grace period. In grace §8.1 is inactive (§6.3), so §8.4 still
           applies, as in the backtest.
         - Otherwise generate an exit_rebalance signal record.
      4. Save the signals and record the month-end as evaluated, together. The
         signals take the date of the newest momentum run, so readers that
         show only the latest date show them with that run's entry signals;
         the reason names the month-end.
      5. Returns summary + list of exit_rebalance signals created.
    """
    now = datetime.now()
    due = _month_ends_to_evaluate(now)
    if not due:
        return {
            "run_date": now.strftime('%Y-%m-%d'),
            "is_last_trading_day": False,
            "signals_created": 0,
            "message": "No month-end to evaluate — no action taken",
        }

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")

    portfolio_id = str(portfolio['id'])
    pending = [(day, market) for day, markets in due for market in markets
               if not is_month_end_evaluated(portfolio_id, day.strftime('%Y-%m-%d'), market)]
    if not pending:
        month_end_str = due[-1][0].strftime('%Y-%m-%d')
        return {
            "run_date": month_end_str,
            "is_last_trading_day": True,
            "already_evaluated": True,
            "signals_created": 0,
            "message": f"Month-end {month_end_str} was already evaluated — no action taken",
        }

    results = [_evaluate_month_end(portfolio_id, day, market, now) for day, market in pending]
    if len(results) == 1:
        return results[0]
    # Several at once: the latest one's date, every one's signals, and a missing
    # run on any of them still reported.
    combined = {
        **results[-1],
        "signals_created": sum(r["signals_created"] for r in results),
        "exit_rebalance_signals": [row for r in results for row in r.get("exit_rebalance_signals", [])],
    }
    missing = [r["message"] for r in results if r.get("screener_run_missing")]
    if missing:
        combined.update(screener_run_missing=True, message="; ".join(missing))
    return combined


def _evaluate_month_end(portfolio_id: str, today: datetime, market: str, now: datetime) -> Dict:
    """Steps 2 to 5 of generate_rebalance_exit_signals for one market's month-end."""
    month_end_str = today.strftime('%Y-%m-%d')
    # Today's momentum ranking (§8.4), from the completion marker the momentum
    # signal run writes once it has saved its signals (DS-39, ST-30/ST-32,
    # BLG-OPS-190/BLG-OPS-192). No marker today means the run is missing or did
    # not finish: create nothing and report it (the endpoint returns 503). So
    # does a marker without this market among those measured (ST-41). A marker
    # with no tickers is a completed run in which nothing qualified: the ranking
    # is empty and every eligible position gets a §8.4 signal.
    window = _ranking_window(today)
    run = get_momentum_signal_run(portfolio_id, *window, market)
    if run is None:
        # A run that measured the other market did finish: with nothing held in
        # this one, there is nothing to miss.
        finished = any(get_momentum_signal_run(portfolio_id, *window, m) for m in MARKETS if m != market)
        if finished and not any(p["market"] == market and not _opened_after(p, today)
                                for p in get_positions(portfolio_id, status='open')):
            return {
                "run_date": month_end_str,
                "is_last_trading_day": True,
                "signals_created": 0,
                "message": f"The {market} regime was not measured for {month_end_str}; no {market} positions held",
            }
        return {
            "run_date": month_end_str,
            "is_last_trading_day": True,
            "screener_run_missing": True,
            "signals_created": 0,
            "message": (
                f"No completed momentum signal run recorded for {month_end_str} with the {market} regime "
                f"measured: no month-end rebalance exit signals created for {market} positions"
            ),
        }
    top5_tickers = set(run["tickers_ranked"])
    live_fx_rate = get_live_fx_rate()

    # Get current open positions
    positions = get_positions(portfolio_id, status='open')
    from utils.formatting import decimal_to_float
    from utils.pricing import get_current_price

    signals = []
    for pos in positions:
        pos = decimal_to_float(pos)
        ticker = pos['ticker']

        if pos['market'] != market:
            continue

        # Not held on the month-end (late or catch-up run).
        if _opened_after(pos, today):
            continue

        # Only rebalance positions NOT in the top-5 momentum list
        if ticker in top5_tickers:
            continue

        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): no exit
        # recommendation while a detected split is unconfirmed.
        if pos.get('split_pending'):
            continue

        # §8.4 precedence: §8.2 governs a position whose market is risk-off.
        if pos.get('risk_off_exit'):
            continue

        # §8.4 precedence: §8.1 governs a position at its trailing stop, but
        # only after grace (§8.1 is inactive during grace, §6.3).
        current_price = pos.get('current_price', 0) or 0
        current_stop = pos.get('current_stop') or pos.get('initial_stop') or 0
        if current_stop > 0 and 0 < current_price <= current_stop and not _in_grace_period(pos, now):
            continue  # Stop already triggered (grace as of now, like the prices) — exit_rebalance is redundant

        is_uk = pos['market'] == 'UK'
        if is_uk:
            price_gbp = current_price
        else:
            price_gbp = current_price / live_fx_rate if current_price else 0

        reason = f"Month-end rebalance: {ticker} not in top-5 momentum list as of {month_end_str}"
        signals.append(dict(
            ticker=ticker,
            market=pos['market'],
            current_price=round(current_price, 2),
            price_gbp=round(price_gbp, 2),
            signal_date=run["latest_run_date"],
            reason=reason,
        ))

    created = [
        decimal_to_float(row)
        for row in save_month_end_evaluation(portfolio_id, run["id"], month_end_str, market, signals)
    ]

    return {
        "run_date": month_end_str,
        "is_last_trading_day": True,
        "signals_created": len(created),
        "top5_tickers": list(top5_tickers),
        "exit_rebalance_signals": created,
    }


def get_signals(status: Optional[str] = None) -> List[Dict]:
    """
    Get all signals, optionally filtered by status
    
    Args:
        status: Optional status filter - "new", "entered", "dismissed", 
               "expired", "already_held" (None = all signals)
    
    Returns:
        List of signal dictionaries with:
            - ticker: Stock symbol
            - market: US or UK
            - rank: Momentum rank
            - momentum_percent: Momentum return %
            - current_price: Current price (native currency)
            - atr_value: ATR value
            - suggested_shares: Recommended position size
            - status: Signal status
            - signal_date: When signal was generated
    
    Raises:
        ValueError: If portfolio not found
    
    Note:
        - Returns empty list if no signals exist
        - Signals are sorted by rank (best first)
    """
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    
    portfolio_id = str(portfolio['id'])
    signals = db_get_signals(portfolio_id, status)
    
    formatted = [decimal_to_float(s) for s in signals]
    
    print(f"✓ Retrieved {len(formatted)} signal(s)")
    if status:
        print(f"   Filtered by status: {status}")
    print()

    return formatted


def get_signals_for_ticker(ticker: str) -> List[Dict]:
    """Get signals for one ticker, most recent first (ST-12, BLG-BE-94,
    EPIC-02, v8.8 — Pre-Trade Research View query-latency review).

    Targeted variant of get_signals() for callers (routers/research.py)
    that only need one ticker's signals — avoids fetching and formatting
    every signal ever generated for the portfolio just to filter to one
    ticker afterward. Same shape/formatting as get_signals().

    Raises:
        ValueError: If portfolio not found
    """
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")

    portfolio_id = str(portfolio['id'])
    signals = db_get_signals_for_ticker(portfolio_id, ticker)

    return [decimal_to_float(s) for s in signals]


def update_signal_status(signal_id: str, updates: Dict) -> Dict:
    """
    Update a signal (typically to change status)
    
    Args:
        signal_id: UUID of signal to update
        updates: Dictionary of fields to update (e.g., {"status": "entered"})
    
    Returns:
        Updated signal dictionary
    
    Raises:
        ValueError: If signal not found
    
    Note:
        - Common status transitions:
          - "new" → "entered" (position opened)
          - "new" → "dismissed" (user skipped)
          - "new" → "expired" (signal too old)
    """
    updated = db_update_signal(signal_id, updates)
    if updated is None:
        raise ValueError("Signal not found")

    print(f"✓ Signal {signal_id} updated:")
    for key, value in updates.items():
        print(f"   {key}: {value}")
    print()
    
    return decimal_to_float(updated)


def delete_signal(signal_id: str) -> None:
    """
    Delete a signal
    
    Args:
        signal_id: UUID of signal to delete
    
    Raises:
        ValueError: If signal not found
    
    Note:
        - Permanently removes signal from database
        - Cannot be undone
        - Typically used to clean up old/stale signals
    """
    db_delete_signal(signal_id)
    
    print(f"✓ Signal {signal_id} deleted\n")
