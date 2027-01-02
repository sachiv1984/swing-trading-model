"""
Reports Service

Business logic for the tax-year P&L report.

Spec: docs/specs/api_contracts/reports_endpoints.md v0.3
Data model: docs/specs/data_model.md §3 (trade_history), §2 (positions)

Schema note: trade_history stores exit value as net_proceeds (exit proceeds
after fees), not exit_proceeds as named in data_model.md. The report field
exit_proceeds_gbp maps to net_proceeds. fees are deductible for tax purposes,
so net_proceeds is the correct value.
"""

import csv
import io
import logging
import os
from contextlib import nullcontext
from datetime import date, datetime, timezone, timedelta
from io import BytesIO
from typing import Dict, Optional

import db_pool
import psycopg2
from psycopg2.extras import RealDictCursor
from urllib.parse import urlparse, urlencode, urlunparse, parse_qs

from database import (
    get_db,
    get_portfolio,
    get_positions,
    get_trade_history_by_tax_year,
    get_trade_history_pnl_sum_by_tax_year,
    get_monthly_pnl,
    get_monthly_pnl_by_tax_year,
    get_monthly_pnl_by_exit_reason,
    get_daily_pnl,
    get_monthly_pnl_snapshot,
    insert_monthly_pnl_snapshot_if_absent,
    get_monthly_pnl_snapshots_in_range,
    ensure_monthly_pnl_snapshots_table,
)
from exit_reasons import (
    DEFAULT_EXIT_REASON,
    EXIT_REASONS,
    LEGACY_ALIASES,
    SECTION_8_MANUAL,
    SECTION_8_REBALANCE,
    SECTION_8_RISK_OFF,
    SECTION_8_STOP_LOSS,
)
from utils.formatting import decimal_to_float

logger = logging.getLogger(__name__)


def _clean_db_url_reports(url: str) -> str:
    parsed = urlparse(url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    params.pop("pgbouncer", None)
    new_query = urlencode({k: v[0] for k, v in params.items()})
    return urlunparse(parsed._replace(query=new_query))


def get_arc5_compliance_summary(period_days: int = 30) -> Optional[dict]:
    """
    Return Arc 5 compliance metrics for the given period (default 30d).

    Returns a dict with: validation_pass_rate, override_count,
    red_flag_events_count, most_frequent_rule_breach.
    Returns None if DATABASE_URL is not configured.

    Spec: docs/specs/api_contracts/arc5_compliance_analytics.md
    """
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        return None

    since_iso = (datetime.now(timezone.utc) - timedelta(days=period_days)).isoformat()
    week_ago_iso = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()

    try:
        conn = psycopg2.connect(_clean_db_url_reports(database_url))
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            # Overall validation pass rate across all rules for period
            validation_pass_rate = None
            try:
                cursor.execute("""
                    SELECT
                        COUNT(*) FILTER (WHERE status = 'pass') AS pass_count,
                        COUNT(*) AS total
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz
                """, (since_iso,))
                row = cursor.fetchone()
                if row and int(row['total']) > 0:
                    validation_pass_rate = round(int(row['pass_count']) / int(row['total']), 4)
            except psycopg2.errors.UndefinedTable:
                cursor.connection.rollback()

            # Override count (last 7d for consistency with arc5-compliance endpoint)
            override_count = 0
            try:
                cursor.execute("""
                    SELECT COUNT(*) AS cnt FROM red_flag_events
                    WHERE created_at >= %s::timestamptz
                      AND event_type = 'pre_entry_override'
                """, (week_ago_iso,))
                row = cursor.fetchone()
                override_count = int(row['cnt']) if row else 0
            except psycopg2.errors.UndefinedTable:
                cursor.connection.rollback()

            # Red flag events count (period)
            red_flag_events_count = 0
            try:
                cursor.execute("""
                    SELECT COUNT(*) AS cnt FROM red_flag_events
                    WHERE created_at >= %s::timestamptz
                """, (since_iso,))
                row = cursor.fetchone()
                red_flag_events_count = int(row['cnt']) if row else 0
            except psycopg2.errors.UndefinedTable:
                cursor.connection.rollback()

            # Most frequent rule breach (period)
            most_frequent_rule_breach = None
            try:
                cursor.execute("""
                    SELECT rule_type, COUNT(*) AS fail_count
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz
                      AND status = 'fail'
                    GROUP BY rule_type
                    ORDER BY fail_count DESC
                    LIMIT 1
                """, (since_iso,))
                row = cursor.fetchone()
                if row:
                    most_frequent_rule_breach = row['rule_type']
            except psycopg2.errors.UndefinedTable:
                cursor.connection.rollback()

            return {
                "period_days": period_days,
                "validation_pass_rate": validation_pass_rate,
                "override_count": override_count,
                "red_flag_events_count": red_flag_events_count,
                "most_frequent_rule_breach": most_frequent_rule_breach,
            }
        finally:
            cursor.close()
            conn.close()
    except Exception:
        return None


UNREALISED_NOTE = (
    "Reflects current open positions at time of report generation, "
    "not positions open during the specified tax year. "
    "Indicative only — not a tax liability. "
    "Calculated live at current prices, on the same basis as the Positions page."
)


def get_estimated_unrealised_pnl(portfolio_id: str):
    """(live unrealised P&L in GBP, number of positions priced from a stale price).

    Shared by the Tax Year, Monthly and Daily P&L reports (ST-14, BLG-FEAT-70, v7.0).

    ST-30 (BLG-SPEC-203, v9.18; Product Owner decision 2026-11-18, option (a)):
    the sum of the GBP `pnl` that get_positions_with_prices() computes for each
    open position, the Positions page's path, so both pages show the same figure
    at the same moment. Before, this summed positions.pnl, written once a night
    (DEV-REPORTS-ST06-01). A position whose live price fetch fails is valued at
    its stored price and flagged price_is_stale, as on Positions; the count is
    returned so the card can say so. If the live path fails entirely the figure
    is None and the card is hidden, rather than falling back to the nightly basis.
    `portfolio_id` is kept for callers; get_positions_with_prices() reads the
    single portfolio itself.
    """
    from services.position_service import get_positions_with_prices
    try:
        open_positions = get_positions_with_prices()
    except Exception:
        logger.warning("Live unrealised P&L failed; the report omits it", exc_info=True)
        return None, 0
    total = round(sum(float(p.get('pnl') or 0) for p in open_positions), 2)
    stale_count = sum(1 for p in open_positions if p.get('price_is_stale') is True)
    return total, stale_count


def _get_restated_month_count(portfolio_id: str, start_date: date, end_date: date) -> int:
    """Count months overlapping [start_date, end_date] whose live-computed
    total now disagrees with its stored `monthly_pnl_snapshots` baseline
    (ST-08, EPIC-02, v9.6, BLG-FR-05). Feeds the Tax Year report's
    `summary.restated_month_count`/`restated_months_notice` -- see
    data_model.md DS-20 for the disclosed April/tax-year boundary
    approximation this uses (calendar-month overlap, not day-exact).
    """
    snapshots = get_monthly_pnl_snapshots_in_range(portfolio_id, start_date, end_date)
    if not snapshots:
        return 0
    live_by_month = {
        (int(r["year"]), int(r["month"])): r for r in get_monthly_pnl(portfolio_id)
    }
    restated = 0
    for snap in snapshots:
        live = live_by_month.get((int(snap["year"]), int(snap["month"])))
        if live is None:
            # Aged out of get_monthly_pnl's rolling window -- cannot confirm
            # either way; conservative: not counted rather than guessed.
            continue
        if (
            round(float(live["realised_pnl_gbp"]), 2) != round(float(snap["realised_pnl_gbp"]), 2)
            or int(live["trade_count"]) != int(snap["trade_count"])
        ):
            restated += 1
    return restated


def get_tax_year_report(year: int) -> Dict:
    """
    Build a UK tax-year P&L report for the given start year.

    Args:
        year: The start year of the UK tax year (e.g. 2025 for 2025/26).

    Returns:
        Dict matching the data schema in reports_endpoints.md §Response.

    Raises:
        ValueError: "tax year has not started yet" if year is in the future.
        ValueError: "Portfolio not found" if no portfolio exists.
    """
    tax_year_start = date(year, 4, 6)
    if tax_year_start > date.today():
        raise ValueError("tax year has not started yet")

    tax_year_end = date(year + 1, 4, 5)

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    portfolio_id = str(portfolio['id'])

    # --- Closed trades for this tax year ---
    raw_trades = get_trade_history_by_tax_year(portfolio_id, tax_year_start, tax_year_end)
    trades = [decimal_to_float(t) for t in raw_trades]

    trades_out = []
    for t in trades:
        realised_pnl = round(float(t.get('pnl', 0)), 2)
        total_cost = round(float(t.get('total_cost', 0)), 2)
        # exit_proceeds_gbp = net_proceeds (after exit fees — deductible for tax)
        exit_proceeds = round(float(t.get('net_proceeds', 0)), 2)
        pnl_pct = round(realised_pnl / total_cost * 100, 2) if total_cost else 0.0
        market = t['market']
        trades_out.append({
            "id": str(t['id']),
            "ticker": t['ticker'],
            "market": market,
            "entry_date": str(t['entry_date']),
            "exit_date": str(t['exit_date']),
            "holding_days": int(t.get('holding_days', 0)),
            "entry_price_native": round(float(t.get('entry_price', 0)), 4),
            "exit_price_native": round(float(t.get('exit_price', 0)), 4),
            "entry_fx_rate": float(t['entry_fx_rate']) if t.get('entry_fx_rate') else None,
            "exit_fx_rate": float(t['exit_fx_rate']) if t.get('exit_fx_rate') else None,
            "shares": float(t.get('shares', 0)),
            "total_cost_gbp": total_cost,
            "exit_proceeds_gbp": exit_proceeds,
            "realised_pnl_gbp": realised_pnl,
            "pnl_pct": pnl_pct,
            "currency": "USD" if market == "US" else "GBP",
            "tags": t.get('tags') or [],
            # ST-31 (BLG-FEAT-78, EPIC-01, v8.4): "Signal" or "Manual" — see
            # get_trade_history_by_tax_year()'s docstring for derivation.
            # Defaults to "Manual" if the DB layer/mock omits the key.
            "trade_origin": t.get('trade_origin') or "Manual",
        })

    # --- Summary ---
    total_count = len(trades_out)
    total_pnl = round(sum(t['realised_pnl_gbp'] for t in trades_out), 2)
    gross_profit = round(sum(t['realised_pnl_gbp'] for t in trades_out if t['realised_pnl_gbp'] > 0), 2)
    gross_loss = round(sum(t['realised_pnl_gbp'] for t in trades_out if t['realised_pnl_gbp'] <= 0), 2)
    win_count = sum(1 for t in trades_out if t['realised_pnl_gbp'] > 0)
    loss_count = total_count - win_count
    win_rate = round(win_count / total_count * 100, 1) if total_count else 0.0

    # --- Estimated unrealised P&L from currently open positions ---
    estimated_unrealised_pnl, unrealised_price_stale_count = get_estimated_unrealised_pnl(portfolio_id)

    # --- Restated-month notice (ST-08, EPIC-02, v9.6, BLG-FR-05) ---
    # Derived from monthly_pnl_snapshots -- no separate tax-year snapshot
    # (addendum: "not a second snapshot").
    restated_month_count = _get_restated_month_count(portfolio_id, tax_year_start, tax_year_end)
    restated_months_notice = (
        f"Includes {restated_month_count} restated month{'s' if restated_month_count != 1 else ''}"
        if restated_month_count else None
    )

    return {
        "tax_year_start": str(tax_year_start),
        "tax_year_end": str(tax_year_end),
        "tax_year_label": f"{year}/{str(year + 1)[2:]}",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "summary": {
            "total_closed_trades": total_count,
            "total_realised_pnl": total_pnl,
            "total_gross_profit": gross_profit,
            "total_gross_loss": gross_loss,
            "win_count": win_count,
            "loss_count": loss_count,
            "win_rate": win_rate,
            "estimated_unrealised_pnl": estimated_unrealised_pnl,
            "unrealised_note": UNREALISED_NOTE,
            "unrealised_price_stale_count": unrealised_price_stale_count,
            "restated_month_count": restated_month_count,
            "restated_months_notice": restated_months_notice,
        },
        "trades": trades_out,
    }


def get_reconciliation_report(year: int) -> Dict:
    """
    Compare the Tax Year report's system-computed realised P&L total against
    an independently re-derived export-side sum, for the P&L / tax record
    reconciliation report (ST-01, EPIC-01, v8.2, BLG-FEAT-88).

    Args:
        year: The start year of the UK tax year (e.g. 2025 for 2025/26).

    Returns:
        Dict matching the data schema in reports_endpoints.md §GET /reports/reconciliation.

    Raises:
        ValueError: "tax year has not started yet" if year is in the future.
        ValueError: "Portfolio not found" if no portfolio exists.
    """
    tax_year_start = date(year, 4, 6)
    if tax_year_start > date.today():
        raise ValueError("tax year has not started yet")
    tax_year_end = date(year + 1, 4, 5)

    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    portfolio_id = str(portfolio['id'])

    # System total: existing Tax Year summary realised total, unchanged computation.
    system_report = get_tax_year_report(year)
    system_total = system_report["summary"]["total_realised_pnl"]
    total_closed_trades = system_report["summary"]["total_closed_trades"]

    # Export total: independently re-derived via a separate query path
    # (server-side SUM, not a re-sum of the rows already fetched above).
    export_row = get_trade_history_pnl_sum_by_tax_year(portfolio_id, tax_year_start, tax_year_end)
    export_total = round(float(export_row["total"]), 2)

    matched = abs(round(system_total - export_total, 2)) <= 0.01

    return {
        "tax_year_label": system_report["tax_year_label"],
        "total_closed_trades": total_closed_trades,
        "system_total_pnl_gbp": system_total,
        "export_total_pnl_gbp": export_total,
        "matched": matched,
    }


def _is_closed_month(year: int, month: int, today: date) -> bool:
    """A month is "closed" once it is strictly before the current calendar
    month (server clock) -- the in-progress month is never snapshotted
    (data_model.md DS-20)."""
    return (year, month) < (today.year, today.month)


def _snapshot_month(portfolio_id: str, year: int, month: int, realised_pnl_gbp: float, trade_count: int, conn=None) -> dict:
    """Baseline-once + restatement-diff for a single closed month
    (ST-08, EPIC-02, v9.6, BLG-FR-05). Returns the snapshot-related fields
    to merge into that month's response row.

    Connection reuse (ST-12, EPIC-03, v9.7, BLG-BE-126): pass `conn` (an
    open connection, already table-ensured) so a request evaluating several
    closed months reuses one connection instead of opening one per month.
    """
    snapshot = get_monthly_pnl_snapshot(portfolio_id, year, month, conn)
    if snapshot is None:
        # First read of this closed month: baseline it at its current value.
        insert_monthly_pnl_snapshot_if_absent(portfolio_id, year, month, realised_pnl_gbp, trade_count, conn)
        return {
            "snapshotted": True,
            "restated": False,
            "snapshot_realised_pnl_gbp": realised_pnl_gbp,
            "restated_diff_gbp": 0.0,
        }
    snapshot_pnl = round(float(snapshot["realised_pnl_gbp"]), 2)
    restated = (
        round(realised_pnl_gbp, 2) != snapshot_pnl
        or trade_count != int(snapshot["trade_count"])
    )
    return {
        "snapshotted": True,
        "restated": restated,
        "snapshot_realised_pnl_gbp": snapshot_pnl,
        "restated_diff_gbp": round(realised_pnl_gbp - snapshot_pnl, 2) if restated else 0.0,
    }


# ST-24 (EPIC-04, v9.14, BLG-FEAT-99): by_exit_condition keys, one per
# metrics_definitions.md §Exit Condition Category.
EXIT_CONDITION_KEYS = {
    SECTION_8_STOP_LOSS: "stop_loss",
    SECTION_8_RISK_OFF: "risk_off",
    SECTION_8_MANUAL: "manual",
    # ST-28 (BLG-SPEC-206, v9.20): strategy_rules.md §8.4 Rebalance Exit.
    SECTION_8_REBALANCE: "rebalance",
}


def _exit_condition_key(exit_reason: Optional[str]) -> str:
    """Map a stored exit_reason to its by_exit_condition key. NULL reads as
    Manual Exit; a legacy snake-case spelling resolves through LEGACY_ALIASES.
    Raises KeyError for any other value (DS-34 makes that unreachable)."""
    reason = exit_reason or DEFAULT_EXIT_REASON
    reason = LEGACY_ALIASES.get(reason, reason)
    return EXIT_CONDITION_KEYS[EXIT_REASONS[reason]]


def _exit_condition_breakdowns(portfolio_id: str, months: list, tax_year_start=None, tax_year_end=None) -> list:
    """Return one by_exit_condition dict per entry of `months`, in order.

    Each is {stop_loss|risk_off|manual|rebalance: {realised_pnl_gbp, trade_count}}.
    Raises ValueError if any month's categories do not sum to its
    realised_pnl_gbp and trade_count (e.g. a trade closed between the two
    queries), so the caller omits the breakdown rather than show a total
    that disagrees with the Monthly Financial Table.
    """
    totals = {}
    for r in get_monthly_pnl_by_exit_reason(portfolio_id, tax_year_start, tax_year_end):
        month_totals = totals.setdefault((int(r["year"]), int(r["month"])), {
            key: {"realised_pnl_gbp": 0.0, "trade_count": 0} for key in EXIT_CONDITION_KEYS.values()
        })
        bucket = month_totals[_exit_condition_key(r["exit_reason"])]
        bucket["realised_pnl_gbp"] += float(r["realised_pnl_gbp"])
        bucket["trade_count"] += int(r["trade_count"])

    breakdowns = []
    for m in months:
        month_totals = totals.get((m["year"], m["month"]), {})
        breakdown = {
            key: {
                "realised_pnl_gbp": round(month_totals.get(key, {}).get("realised_pnl_gbp", 0.0), 2),
                "trade_count": month_totals.get(key, {}).get("trade_count", 0),
            }
            for key in EXIT_CONDITION_KEYS.values()
        }
        pnl_sum = sum(c["realised_pnl_gbp"] for c in breakdown.values())
        count_sum = sum(c["trade_count"] for c in breakdown.values())
        if abs(pnl_sum - m["realised_pnl_gbp"]) >= 0.005 or count_sum != m["trade_count"]:
            raise ValueError(
                f"exit-condition breakdown for {m['year']}-{m['month']:02d} does not reconcile "
                f"({pnl_sum:.2f}/{count_sum} vs {m['realised_pnl_gbp']:.2f}/{m['trade_count']})"
            )
        breakdowns.append(breakdown)
    return breakdowns


@db_pool.unshared
def _snapshot_fields(portfolio_id: str, months: list, today) -> list:
    """Each month's restatement fields, baselining closed months not yet stored.
    One transaction of its own, so a failure part-way stores nothing."""
    any_closed_month = any(_is_closed_month(m["year"], m["month"], today) for m in months)
    if any_closed_month:
        ensure_monthly_pnl_snapshots_table()
    fields = []
    with (get_db() if any_closed_month else nullcontext(None)) as conn:
        for m in months:
            if _is_closed_month(m["year"], m["month"], today):
                fields.append(_snapshot_month(
                    portfolio_id, m["year"], m["month"], m["realised_pnl_gbp"], m["trade_count"], conn
                ))
            else:
                fields.append({
                    "snapshotted": False,
                    "restated": False,
                    "snapshot_realised_pnl_gbp": None,
                    "restated_diff_gbp": None,
                })
    return fields


@db_pool.shared_reads()
def get_monthly_pnl_report(year: Optional[int] = None) -> dict:
    """
    Return month-by-month realised P&L, plus a current-snapshot estimated
    unrealised P&L figure (ST-14, BLG-FEAT-70, v7.0).

    Args:
        year: optional UK tax-year start year (e.g. 2025 for 2025/26) -- when
              given, scopes the returned months to that tax year (Apr 6 -
              Apr 5) instead of the default fixed rolling window (ST-03,
              EPIC-01, v9.8, BLG-FE-190). Raises ValueError if the tax year
              has not started yet, matching get_tax_year_report's own guard.
              When omitted: unchanged behaviour -- current and prior calendar
              year via get_monthly_pnl's fixed window.

    Returns:
        {
          "months": list of dicts matching reports_endpoints.md §GET /reports/monthly-pnl
                    (year, month, realised_pnl_gbp, trade_count, null_fee_trade_count,
                    snapshotted, restated, snapshot_realised_pnl_gbp, restated_diff_gbp
                    -- ST-08, EPIC-02, v9.6, BLG-FR-05: the current, in-progress month
                    always has snapshotted=False and no snapshot/diff fields populated;
                    ST-09, EPIC-02, v9.13, BLG-BE-156: if monthly_pnl_snapshots cannot be
                    read or written, every month omits all four snapshot fields and the
                    failure is logged with exc_info -- the report itself still succeeds;
                    ST-24, EPIC-04, v9.14, BLG-FEAT-99: by_exit_condition per month, omitted
                    from every month if the breakdown fails or does not reconcile),
          "estimated_unrealised_pnl": float | None — None when there is no portfolio yet,
          "unrealised_note": str,
        }
    """
    portfolio = get_portfolio()
    if not portfolio:
        return {"months": [], "estimated_unrealised_pnl": None, "unrealised_note": UNREALISED_NOTE, "unrealised_price_stale_count": 0}
    portfolio_id = str(portfolio['id'])
    tax_year_start = tax_year_end = None
    if year is not None:
        tax_year_start = date(year, 4, 6)
        if tax_year_start > date.today():
            raise ValueError("tax year has not started yet")
        tax_year_end = date(year + 1, 4, 5)
        rows = get_monthly_pnl_by_tax_year(portfolio_id, tax_year_start, tax_year_end)
    else:
        rows = get_monthly_pnl(portfolio_id)
    today = datetime.now(timezone.utc).date()
    months = []

    for r in rows:
        months.append({
            "year": int(r["year"]),
            "month": int(r["month"]),
            "realised_pnl_gbp": round(float(r["realised_pnl_gbp"]), 2),
            "trade_count": int(r["trade_count"]),
            # ST-07 (EPIC-02, v9.6, BLG-FR-04): flag closed trades missing a
            # fee leg -- see get_monthly_pnl()'s docstring. 0 for legacy row
            # shapes (e.g. cached fixtures/tests) that predate this field.
            "null_fee_trade_count": int(r.get("null_fee_trade_count", 0) or 0),
        })

    # At most two connections per request (ST-49, BLG-BE-202, v9.22): the report's
    # reads share one, and the snapshot check has its own transaction.
    #
    # ST-09 (EPIC-02, v9.13, BLG-BE-156): a failure to read or write
    # monthly_pnl_snapshots does not fail the request. Every month is then returned
    # without the snapshot fields, which is the "Restatement check unavailable."
    # signal reports.md §Monthly Restatement Marker defines.
    try:
        snapshot_fields = _snapshot_fields(portfolio_id, months, today)
    except Exception:
        logger.error(
            "Monthly P&L snapshot check failed; returning realised P&L without restatement fields",
            exc_info=True,
        )
    else:
        for m, fields in zip(months, snapshot_fields):
            m.update(fields)

    # ST-24 (EPIC-04, v9.14, BLG-FEAT-99): per-month realised P&L by §8 exit
    # condition. Like the snapshot fields above, a failure is non-blocking:
    # every month omits by_exit_condition, which is the "Exit-condition
    # breakdown unavailable." signal reports.md §Exit Condition Breakdown defines.
    if months:
        try:
            breakdowns = _exit_condition_breakdowns(portfolio_id, months, tax_year_start, tax_year_end)
        except Exception:
            logger.error(
                "Monthly P&L exit-condition breakdown failed; returning realised P&L without by_exit_condition",
                exc_info=True,
            )
        else:
            for m, breakdown in zip(months, breakdowns):
                m["by_exit_condition"] = breakdown
    unrealised_pnl, unrealised_price_stale_count = get_estimated_unrealised_pnl(portfolio_id)
    return {
        "months": months,
        "estimated_unrealised_pnl": unrealised_pnl,
        "unrealised_note": UNREALISED_NOTE,
        "unrealised_price_stale_count": unrealised_price_stale_count,
    }


def get_daily_pnl_report(year: int, month: int) -> dict:
    """
    Return day-by-day realised P&L for a single calendar month, plus a
    current-snapshot estimated unrealised P&L figure (ST-04, BLG-FE-118, v7.5).
    Day-granularity sibling of get_monthly_pnl_report — same
    estimated_unrealised_pnl/unrealised_note pattern (never per-day, per
    readiness pass AC-03 — no historical daily mark-to-market source exists).

    Returns:
        {
          "days": list of dicts — day (1-31), realised_pnl_gbp, trade_count,
          "estimated_unrealised_pnl": float | None — None when there is no portfolio yet,
          "unrealised_note": str,
        }
    """
    portfolio = get_portfolio()
    if not portfolio:
        return {"days": [], "estimated_unrealised_pnl": None, "unrealised_note": UNREALISED_NOTE, "unrealised_price_stale_count": 0}
    portfolio_id = str(portfolio['id'])
    rows = get_daily_pnl(portfolio_id, year, month)
    days = [
        {
            "day": int(r["day"]),
            "realised_pnl_gbp": round(float(r["realised_pnl_gbp"]), 2),
            "trade_count": int(r["trade_count"]),
        }
        for r in rows
    ]
    unrealised_pnl, unrealised_price_stale_count = get_estimated_unrealised_pnl(portfolio_id)
    return {
        "days": days,
        "estimated_unrealised_pnl": unrealised_pnl,
        "unrealised_note": UNREALISED_NOTE,
        "unrealised_price_stale_count": unrealised_price_stale_count,
    }


_DISCLAIMER = (
    "Disclaimer: The tax-year P&L report is provided for user reference only. "
    "It is not a substitute for qualified tax advice. Users are responsible for "
    "verifying the figures against their broker records and obtaining appropriate "
    "professional advice before submitting any tax return."
)

# Also shown on the Tax Year page (SHARE_MATCHING_NOTE in ReportViews.js); a test
# keeps the two the same (reports.md §Disclaimer Banner; ST-02, v9.22, BLG-FE-366).
_SHARE_MATCHING_NOTE = (
    "Each trade's profit is worked out on its own. HMRC's same-day, 30-day and "
    "share-pooling rules are not applied, so your gains for Capital Gains Tax may "
    "differ. This does not matter for shares held in an ISA."
)


_TAGS_COL_MM = 21


def _tags_cell(tags, width: float):
    """The Tags cell of the tax-year PDF: plain text when it fits the column, else a
    paragraph that wraps inside it, breaking a tag longer than a line (ST-69,
    BLG-BE-254, v9.23). `width` is the column's, in points."""
    from xml.sax.saxutils import escape

    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.platypus import Paragraph

    text = ", ".join(tags or [])
    if stringWidth(text, "Helvetica", 7) <= width - 12:  # 6 pt padding each side
        return text
    return Paragraph(escape(text), ParagraphStyle(
        "TaxTags", fontName="Helvetica", fontSize=7, leading=8.4, alignment=1, splitLongWords=1))


def build_tax_year_pdf(report_data: dict) -> bytes:
    """
    Render a tax-year P&L report dict as a PDF document (bytes).

    Args:
        report_data: Dict returned by get_tax_year_report().

    Returns:
        Raw PDF bytes suitable for streaming as application/pdf.
    """
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4, landscape
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )
    styles = getSampleStyleSheet()
    story = []

    # --- Title ---
    title_style = ParagraphStyle(
        "ReportTitle", parent=styles["Heading1"], fontSize=16, spaceAfter=4
    )
    story.append(
        Paragraph(f"Tax Year P&amp;L — {report_data['tax_year_label']}", title_style)
    )
    sub_style = ParagraphStyle(
        "ReportSub", parent=styles["Normal"], fontSize=9, textColor=colors.grey
    )
    story.append(
        Paragraph(f"Generated: {report_data['generated_at']} (UTC)", sub_style)
    )
    story.append(Spacer(1, 6 * mm))

    # --- Summary bar ---
    summary = report_data["summary"]
    _DARK = colors.HexColor("#1e293b")
    _LIGHT = colors.HexColor("#f8fafc")

    summary_data = [
        ["Total Realised P&L", "Gross Profit", "Gross Loss", "Win Rate", "Total Trades"],
        [
            f"£{summary['total_realised_pnl']:,.2f}",
            f"£{summary['total_gross_profit']:,.2f}",
            f"£{summary['total_gross_loss']:,.2f}",
            f"{summary['win_rate']}%",
            str(summary["total_closed_trades"]),
        ],
    ]
    col_w = 52 * mm
    summary_table = Table(summary_data, colWidths=[col_w] * 5)
    summary_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), _DARK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("FONTSIZE", (0, 1), (-1, 1), 12),
                ("FONTNAME", (0, 1), (-1, 1), "Helvetica-Bold"),
                ("BACKGROUND", (0, 1), (-1, 1), _LIGHT),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(summary_table)
    story.append(Spacer(1, 6 * mm))

    # --- Trades table ---
    trades = report_data.get("trades", [])
    if trades:
        headers = [
            "Ticker", "Mkt", "Entry Date", "Exit Date", "Days",
            "Entry Price", "Exit Price", "Shares",
            "Cost GBP", "Proceeds GBP", "P&L GBP", "P&L %",
            "FX In", "FX Out", "CCY", "Tags",
        ]
        rows = [headers]
        for t in trades:
            fx_in = f"{t['entry_fx_rate']:.4f}" if t.get("entry_fx_rate") else "—"
            fx_out = f"{t['exit_fx_rate']:.4f}" if t.get("exit_fx_rate") else "—"
            rows.append(
                [
                    t["ticker"],
                    t["market"],
                    t["entry_date"],
                    t["exit_date"],
                    str(t["holding_days"]),
                    f"{t['entry_price_native']:,.4f}",
                    f"{t['exit_price_native']:,.4f}",
                    f"{t['shares']:.2f}",
                    f"£{t['total_cost_gbp']:,.2f}",
                    f"£{t['exit_proceeds_gbp']:,.2f}",
                    f"£{t['realised_pnl_gbp']:,.2f}",
                    f"{t['pnl_pct']:.2f}%",
                    fx_in,
                    fx_out,
                    t["currency"],
                    _tags_cell(t.get("tags"), _TAGS_COL_MM * mm),
                ]
            )

        # Landscape A4 usable width ≈ 267mm
        col_widths = [
            16, 8, 20, 20, 10,   # ticker, mkt, entry_date, exit_date, days
            22, 22, 14,           # entry_price, exit_price, shares
            24, 26, 22, 14,       # cost, proceeds, pnl, pnl%
            14, 14, 10, _TAGS_COL_MM,  # fx_in, fx_out, ccy, tags
        ]
        col_widths = [w * mm for w in col_widths]

        # splitInRow: a row with very many tags may be taller than a page.
        trade_table = Table(rows, colWidths=col_widths, repeatRows=1, splitInRow=1)
        pnl_col_idx = 10  # "P&L GBP" column (0-indexed)
        cell_style = [
            ("BACKGROUND", (0, 0), (-1, 0), _DARK),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 7),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, _LIGHT]),
            ("TOPPADDING", (0, 0), (-1, -1), 2),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]
        for i, t in enumerate(trades, start=1):
            pnl = t["realised_pnl_gbp"]
            if pnl > 0:
                cell_style.append(
                    ("TEXTCOLOR", (pnl_col_idx, i), (pnl_col_idx, i), colors.HexColor("#16a34a"))
                )
            elif pnl < 0:
                cell_style.append(
                    ("TEXTCOLOR", (pnl_col_idx, i), (pnl_col_idx, i), colors.HexColor("#dc2626"))
                )
        trade_table.setStyle(TableStyle(cell_style))
        story.append(trade_table)
    else:
        story.append(Paragraph("No trades recorded in this tax year.", styles["Normal"]))

    story.append(Spacer(1, 6 * mm))

    # --- Disclaimer ---
    disclaimer_style = ParagraphStyle(
        "Disclaimer", parent=styles["Normal"], fontSize=7, textColor=colors.grey
    )
    story.append(Paragraph(_DISCLAIMER.replace("&", "&amp;"), disclaimer_style))
    story.append(Spacer(1, 2 * mm))
    story.append(Paragraph(_SHARE_MATCHING_NOTE, disclaimer_style))

    doc.build(story)
    return buffer.getvalue()


def build_tax_year_csv(report_data: dict) -> str:
    """
    Render a tax-year P&L report dict as a CSV string.

    Structure per spec reports_endpoints.md v0.25:
      - Section 1: 6-row metadata block (key/value pairs)
      - Row 7: blank
      - Row 8: column header row (18 columns)
      - Rows 9+: trade data rows

    Args:
        report_data: Dict returned by get_tax_year_report().

    Returns:
        UTF-8 CSV string.
    """
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")

    summary = report_data["summary"]

    # Section 1 — Metadata (6 rows)
    writer.writerow(["Tax Year", report_data["tax_year_label"]])
    writer.writerow(["Generated At", report_data["generated_at"]])
    writer.writerow(["Total Realised P&L (GBP)", summary["total_realised_pnl"]])
    writer.writerow(["Total Closed Trades", summary["total_closed_trades"]])
    writer.writerow(["Win Rate (%)", summary["win_rate"]])
    writer.writerow(["Share Matching", _SHARE_MATCHING_NOTE])

    # Blank row
    writer.writerow([])

    # Section 2 — Trades table
    headers = [
        "Trade ID", "Ticker", "Market", "Entry Date", "Exit Date",
        "Holding Days", "Entry Price (Native)", "Exit Price (Native)",
        "Entry FX Rate (GBP/USD)", "Exit FX Rate (GBP/USD)", "Shares",
        "Total Cost (GBP)", "Exit Proceeds (GBP)", "Realised P&L (GBP)",
        "P&L %", "Currency", "Tags",
        # ST-31 (BLG-FEAT-78, EPIC-01, v8.4): additive column, appended at the
        # end per reports_endpoints.md's own versioning note — the CSV column
        # set may be extended without a breaking-change bump (analytics/
        # convenience export, not a stored contract).
        "Trade Origin",
    ]
    writer.writerow(headers)

    for t in report_data.get("trades", []):
        tags = "; ".join(t.get("tags") or [])
        writer.writerow([
            t["id"],
            t["ticker"],
            t["market"],
            t["entry_date"],
            t["exit_date"],
            t["holding_days"],
            t["entry_price_native"],
            t["exit_price_native"],
            t["entry_fx_rate"] if t.get("entry_fx_rate") is not None else "",
            t["exit_fx_rate"] if t.get("exit_fx_rate") is not None else "",
            t["shares"],
            t["total_cost_gbp"],
            t["exit_proceeds_gbp"],
            t["realised_pnl_gbp"],
            t["pnl_pct"],
            t["currency"],
            tags,
            t.get("trade_origin") or "Manual",
        ])

    return output.getvalue()


_COST_BASIS_METHOD_NOTE = (
    "Specific Identification (per-position lot) -- each closed trade's "
    "realised P&L uses that position's own entry cost (total_cost), prorated "
    "by shares exited for a partial exit. Not FIFO: this product never "
    "commingles multiple purchase lots of the same ticker into a single "
    "cost pool -- each position row is tracked, and exited, independently "
    "from creation to close."
)


def build_monthly_pnl_csv(months: list) -> str:
    """
    Render the monthly P&L report's month rows as a CSV string
    (ST-05, EPIC-05, v7.8, BLG-FEAT-81).

    Structure per monthly-csv-export/ux_spec.md §3: exports exactly the
    rows rendered in the on-screen Monthly Financial Table -- no
    client-side recalculation, no metadata block (unlike the Tax Year
    export), just a header row + one row per month present in `months`.

    Cost-basis method disclosure (ST-04, EPIC-04, v7.9, BLG-FEAT-85): a
    trailing note is appended after the month table (not a leading
    metadata block, unlike the Tax Year export) so the on-screen-mirroring
    main table above is unchanged -- the disclosure is additive only.

    Args:
        months: The `months` list from get_monthly_pnl_report() -- dicts
            with year, month, realised_pnl_gbp, trade_count.

    Returns:
        UTF-8 CSV string.
    """
    output = io.StringIO()
    writer = csv.writer(output, lineterminator="\n")

    writer.writerow(["Year", "Month", "Realised P&L (GBP)", "Trades"])
    for m in months:
        writer.writerow([m["year"], m["month"], m["realised_pnl_gbp"], m["trade_count"]])

    writer.writerow([])
    writer.writerow(["Cost Basis Method", _COST_BASIS_METHOD_NOTE])

    return output.getvalue()
