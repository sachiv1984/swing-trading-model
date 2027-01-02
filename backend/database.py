import os
import re
import logging
import threading
import functools
import contextvars
import psycopg2
from psycopg2.extras import RealDictCursor
from contextlib import contextmanager
from typing import Optional, List, Dict
from datetime import datetime, timezone, timedelta
import pandas as pd
import time
import uuid
from decimal import Decimal
import requests
from urllib.parse import urlparse, urlencode, urlunparse, parse_qs
from utils.upstream_call import get_timeout
from utils.exit_idempotency import EXIT_POSITION_CHANGED_ERROR, ExitAlreadyRecorded
from db_rls import enable_rls
import db_pool
from utils.request_timing import timed

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# ST-21 (BLG-BE-166, EPIC-03, v9.14): run an insert path's ensure_* DDL once
# per process. Each ALTER/CREATE ... IF NOT EXISTS opens a connection and
# takes an ACCESS EXCLUSIVE lock even when it changes nothing; the insert
# paths below ran theirs on every write. A decorated function records its
# first successful run and skips later calls. A failed run is not recorded,
# so the next call tries again. The lock is re-entrant because one decorated
# function can call another (ensure_chat_answer_ratings_table ensures
# claude_audit_log first). on_startup's calls go through the same
# wrapper, so a startup run also covers the first insert.
# ---------------------------------------------------------------------------
_ENSURED_ONCE: set = set()
_ENSURED_ONCE_LOCK = threading.RLock()  # re-entrant: a decorated ensure may call another


def ensure_once(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        if fn.__name__ in _ENSURED_ONCE:
            return None
        with _ENSURED_ONCE_LOCK:
            if fn.__name__ in _ENSURED_ONCE:
                return None
            result = db_pool.run_unshared(lambda: fn(*args, **kwargs))
            _ENSURED_ONCE.add(fn.__name__)
            return result
    return wrapper


def reset_ensure_once() -> None:
    """Forget every recorded ensure_* run (tests; not called in production)."""
    _ENSURED_ONCE.clear()

DATABASE_URL = os.getenv("DATABASE_URL")

# ST-21 (BLG-BE-228, v9.19): the connection of the exit_transaction() in
# progress on this thread or task, if any (see get_db()).
_EXIT_TX_CONN: contextvars.ContextVar = contextvars.ContextVar("_EXIT_TX_CONN", default=None)


class _SharedTxConn:
    """The exit transaction's connection as get_db() hands it out: commit,
    rollback and close do nothing (some writers, e.g. update_position(),
    commit explicitly), so only exit_transaction() ends the transaction and
    releases its row locks."""

    def __init__(self, conn):
        self._conn = conn

    def commit(self):
        return None

    def rollback(self):
        return None

    def close(self):
        return None

    def __getattr__(self, name):
        return getattr(self._conn, name)

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable not set")


def _clean_db_url(url: str) -> str:
    """Strip Supabase-specific params (e.g. pgbouncer) not supported by libpq."""
    parsed = urlparse(url)
    params = parse_qs(parsed.query, keep_blank_values=True)
    params.pop("pgbouncer", None)
    new_query = urlencode({k: v[0] for k, v in params.items()})
    return urlunparse(parsed._replace(query=new_query))


class _TimedCursor(RealDictCursor):
    """RealDictCursor that reports query time to the request (ST-38)."""

    def execute(self, query, vars=None):
        with timed("db"):
            return super().execute(query, vars)


def _open_connection():
    with timed("connect"):
        # A connection is kept between requests, so the network can drop it without
        # telling us. These bound the wait for one that no longer answers; without
        # them the pool's check could block for minutes.
        return psycopg2.connect(
            _clean_db_url(DATABASE_URL), cursor_factory=_TimedCursor, connect_timeout=10,
            tcp_user_timeout=5000, keepalives=1, keepalives_idle=30, keepalives_interval=5, keepalives_count=3,
        )


@contextmanager
def get_db():
    """Database connection context manager.

    The connection comes from db_pool and goes back to it (ST-38, BLG-BE-257,
    v9.22). Inside db_pool.shared_reads() every call yields that block's
    autocommit connection.

    Inside exit_transaction() (ST-21, v9.19) it yields that transaction's
    connection and leaves commit, rollback and close to exit_transaction, so
    the exit's existing writes run in one locked transaction.
    """
    shared = _EXIT_TX_CONN.get()
    if shared is not None:
        yield _SharedTxConn(shared)
        return
    reads = db_pool.current_shared_reads()
    if reads is not None:
        yield _SharedTxConn(reads.connection(DATABASE_URL, _open_connection))
        return
    conn = db_pool.acquire(DATABASE_URL, _open_connection)
    try:
        yield conn
        conn.commit()  # CRITICAL: Ensure commit happens
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        db_pool.release(DATABASE_URL, conn)


@contextmanager
def _optional_lookup(cur, name: str):
    """A read whose failure must not break the caller's transaction: it runs in a
    savepoint, and its error is raised after the rollback to it. An autocommit
    connection (db_pool.shared_reads()) has no transaction to protect, and
    Postgres refuses SAVEPOINT there."""
    if getattr(getattr(cur, "connection", None), "autocommit", False) is True:
        yield
        return
    cur.execute(f"SAVEPOINT {name}")
    try:
        yield
    except Exception:
        cur.execute(f"ROLLBACK TO SAVEPOINT {name}")
        raise
    cur.execute(f"RELEASE SAVEPOINT {name}")


def get_portfolio(conn=None) -> Optional[Dict]:
    """Get the main portfolio (assumes single portfolio).

    If conn is provided, reuses it instead of opening a new connection.
    """
    if conn is not None:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM portfolios LIMIT 1")
            return cur.fetchone()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM portfolios LIMIT 1")
            return cur.fetchone()


def update_portfolio_cash(portfolio_id: str, cash: float):
    """Update portfolio cash balance"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE portfolios SET cash = %s, last_updated = NOW() WHERE id = %s",
                (cash, portfolio_id)
            )


def get_positions(portfolio_id: str, status: str = None, conn=None) -> List[Dict]:
    """Get positions, optionally filtered by status.

    If conn is provided, reuses it instead of opening a new connection.
    """
    def _run(cur):
        if status:
            cur.execute(
                "SELECT * FROM positions WHERE portfolio_id = %s AND status = %s ORDER BY entry_date DESC",
                (portfolio_id, status)
            )
        else:
            cur.execute(
                "SELECT * FROM positions WHERE portfolio_id = %s ORDER BY entry_date DESC",
                (portfolio_id,)
            )
        # ST-27 (BLG-BE-223, v9.18): confirmed splits applied on read.
        return apply_split_adjustments(cur, cur.fetchall())

    if conn is not None:
        with conn.cursor() as cur:
            return _run(cur)
    with get_db() as conn:
        with conn.cursor() as cur:
            return _run(cur)


def create_position(portfolio_id: str, position_data: Dict) -> Dict:
    """Create a new position"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO positions (
                    portfolio_id, ticker, market, entry_date, entry_price,
                    fill_price, fill_currency, fx_rate, shares, total_cost,
                    fees_paid, fee_type, initial_stop, current_stop, current_price,
                    atr, holding_days, pnl, pnl_pct, status,
                    entry_note, tags, user_fill_price, strategy_version_at_entry,
                    atr_source
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s
                )
                RETURNING *
            """, (
                portfolio_id,
                position_data.get('ticker'),
                position_data.get('market'),
                position_data.get('entry_date'),
                position_data.get('entry_price'),
                position_data.get('fill_price'),
                position_data.get('fill_currency'),
                position_data.get('fx_rate'),
                position_data.get('shares'),
                position_data.get('total_cost'),
                position_data.get('fees_paid'),
                position_data.get('fee_type'),
                position_data.get('initial_stop'),
                position_data.get('current_stop'),
                position_data.get('current_price'),
                position_data.get('atr'),
                position_data.get('holding_days', 0),
                position_data.get('pnl', 0),
                position_data.get('pnl_pct', 0),
                position_data.get('status', 'open'),
                position_data.get('entry_note'),
                position_data.get('tags'),
                position_data.get('user_fill_price'),
                position_data.get('strategy_version_at_entry'),
                position_data.get('atr_source'),
            ))
            return cur.fetchone()


def update_position(position_id: str, updates: Dict):
    """Update a position - FIXED VERSION with explicit commit and debugging"""
    with get_db() as conn:
        with conn.cursor() as cur:
            # Build dynamic UPDATE query
            set_parts = []
            values = []
            
            for key, value in updates.items():
                set_parts.append(f"{key} = %s")
                values.append(value)
            
            # Add position_id for WHERE clause
            values.append(position_id)
            
            # Build and execute query
            query = f"""
                UPDATE positions 
                SET {', '.join(set_parts)}, updated_at = NOW() 
                WHERE id = %s 
                RETURNING *
            """
            
            print(f"🔍 DEBUG: Executing update_position")
            print(f"   Position ID: {position_id}")
            print(f"   Updates: {updates}")
            print(f"   Query: {query}")
            print(f"   Values: {values}")
            
            cur.execute(query, values)
            result = cur.fetchone()
            
            if result:
                print(f"✅ Position updated successfully")
                print(f"   New status: {result.get('status')}")
                print(f"   Exit date: {result.get('exit_date')}")
            else:
                print(f"❌ WARNING: update_position returned None!")
                print(f"   This means no rows were updated")
                print(f"   Position ID might not exist: {position_id}")
            
            # CRITICAL: Ensure the transaction commits
            conn.commit()
            print(f"✅ Transaction committed")
            
            return result


def delete_position(position_id: str):
    """Delete a position"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM positions WHERE id = %s", (position_id,))


def get_trade_history(portfolio_id: str) -> List[Dict]:
    """Get trade history"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_history WHERE portfolio_id = %s ORDER BY exit_date DESC",
                (portfolio_id,)
            )
            return cur.fetchall()


def get_trade_history_by_ids(portfolio_id: str, trade_ids: List[str]) -> List[Dict]:
    """Return trade_history rows matching `trade_ids` AND `portfolio_id` (own-data
    scoping — a foreign-portfolio id, or one that does not exist, is simply absent from
    the result, not an error). Used by POST /replay/run's "Trade Set" mode.

    Spec: docs/product/decisions/po05_replay_scope_confirmation.md D2.
    """
    if not trade_ids:
        return []
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_history WHERE id = ANY(%s::uuid[]) AND portfolio_id = %s",
                (trade_ids, portfolio_id)
            )
            return cur.fetchall()


def get_trade_history_by_date_range(portfolio_id: str, date_from, date_to) -> List[Dict]:
    """Return trade_history rows for `portfolio_id` whose `exit_date` falls within
    [date_from, date_to] inclusive. Used by POST /replay/run's "Date Range" mode.

    Spec: docs/product/decisions/po05_replay_scope_confirmation.md D2.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_history WHERE portfolio_id = %s AND exit_date BETWEEN %s AND %s",
                (portfolio_id, date_from, date_to)
            )
            return cur.fetchall()


def fetch_journal_notes(trade_ids: Optional[List[str]] = None, date_from=None, date_to=None) -> List[Dict]:
    """Fetch entry_note/exit_note for closed trades, filtered by trade_ids OR a
    date_from/date_to range (mutually exclusive at the call site — trade_ids
    takes precedence when both would otherwise be considered).

    ST-23 (BLG-BE-56, EPIC-05, v9.0): moved out of
    backend/routers/ai.py's journal_summary() handler, where this query
    (including dynamic WHERE-clause construction for the date-range case)
    was previously built and executed directly in the router — a
    router→service→database layering-boundary violation per
    claude/agents/backend_engineering_patterns_owner.md §"Routers must be
    thin. No business logic, no SQL, no calculations in a router."
    Used by POST /ai/journal-summary.

    ST-01 (BLG-BE-162, EPIC-01, v9.12): trade_ids are trade_history UUIDs
    (strings), cast to uuid[] in the query.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            if trade_ids:
                cur.execute(
                    """
                    SELECT entry_note, exit_note
                    FROM trade_history
                    WHERE id = ANY(%s::uuid[]) AND exit_date IS NOT NULL
                    """,
                    ([str(t) for t in trade_ids],),
                )
            else:
                params: list = []
                filters = ["exit_date IS NOT NULL"]
                if date_from:
                    filters.append("exit_date >= %s")
                    params.append(date_from)
                if date_to:
                    filters.append("exit_date <= %s")
                    params.append(date_to)
                where = " AND ".join(filters)
                cur.execute(
                    f"SELECT entry_note, exit_note FROM trade_history WHERE {where}",
                    params,
                )
            return cur.fetchall()


def get_trade_history_by_tax_year(portfolio_id: str, year_start, year_end) -> List[Dict]:
    """Get trade history filtered to trades whose exit_date falls within [year_start, year_end] inclusive.

    Used by GET /reports/tax-year.
    Spec: docs/specs/api_contracts/reports_endpoints.md §Tax year attribution.

    ST-31 (BLG-FEAT-78, EPIC-01, v8.4): each row also carries a `trade_origin`
    column — "Signal" if the trade's linked trade_plan (if any) has a non-null
    signal_id (momentum screener signal), else "Manual". Derived via the
    documented two-hop relationship trade_history.position_id = positions.id
    AND trade_plans.position_id = positions.id (data_model.md §Trade Plan to
    Position Relationship) -- since a trade_plan's position_id and a
    trade_history row's position_id both reference the same positions.id when
    linked, trade_plans.position_id = trade_history.position_id is a valid
    direct equijoin without needing to name positions explicitly. Cardinality
    is one trade_plan to zero-or-one positions, so this LEFT JOIN cannot
    duplicate trade_history rows. Trades with no linked plan, or a plan whose
    signal_id is null, are "Manual" -- there is no separate schema linkage for
    the unrelated price_alerts (BLG-FE-116) feature (see ESC-EXEC-20260807-01).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT th.*,
                          CASE WHEN tp.signal_id IS NOT NULL THEN 'Signal' ELSE 'Manual' END AS trade_origin
                   FROM trade_history th
                   LEFT JOIN trade_plans tp ON tp.position_id = th.position_id
                   WHERE th.portfolio_id = %s
                   AND th.exit_date BETWEEN %s AND %s
                   ORDER BY th.exit_date ASC""",
                (portfolio_id, year_start, year_end)
            )
            return cur.fetchall()


def get_trade_history_pnl_sum_by_tax_year(portfolio_id: str, year_start, year_end) -> Dict:
    """Independently re-derive the realised P&L total for a tax year via a
    server-side SUM, as a separate query path from get_trade_history_by_tax_year
    (which fetches full rows for the Tax Year report/CSV export).

    Returns {"total": float, "trade_count": int}.

    Used by GET /reports/reconciliation (ST-01, EPIC-01, v8.2, BLG-FEAT-88) so a
    divergence between the system total and the export total is meaningful
    rather than definitionally impossible (docs/design/2026-08-04__release-v8.2/
    pnl-reconciliation-report/decision_record.md §4).
    Spec: docs/specs/api_contracts/reports_endpoints.md §GET /reports/reconciliation.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT COALESCE(SUM(pnl), 0)::float AS total, COUNT(*)::int AS trade_count
                   FROM trade_history
                   WHERE portfolio_id = %s
                   AND exit_date BETWEEN %s AND %s""",
                (portfolio_id, year_start, year_end)
            )
            row = cur.fetchone()
            return row


def _monthly_pnl_window(tax_year_start=None, tax_year_end=None) -> tuple:
    """(SQL condition, parameters) for the trades a monthly P&L report covers: the
    given tax year, else the current and prior calendar year. The month rows and
    their exit-reason groups both use it, so the groups always sum to the month."""
    if tax_year_start is not None and tax_year_end is not None:
        return "exit_date BETWEEN %s AND %s", (tax_year_start, tax_year_end)
    return "exit_date >= date_trunc('year', (NOW() AT TIME ZONE 'UTC')::date - INTERVAL '1 year')", ()


def _monthly_pnl_rows(portfolio_id: str, window: tuple) -> List[Dict]:
    window_sql, window_params = window
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""SELECT
                   EXTRACT(YEAR FROM exit_date)::int AS year,
                   EXTRACT(MONTH FROM exit_date)::int AS month,
                   COALESCE(SUM(pnl), 0)::float AS realised_pnl_gbp,
                   COUNT(*)::int AS trade_count,
                   COUNT(*) FILTER (WHERE entry_fees IS NULL OR exit_fees IS NULL)::int AS null_fee_trade_count
                   FROM trade_history
                   WHERE portfolio_id = %s
                   AND {window_sql}
                   GROUP BY year, month
                   ORDER BY year DESC, month DESC""",
                (portfolio_id, *window_params)
            )
            return cur.fetchall()


def get_monthly_pnl(portfolio_id: str) -> List[Dict]:
    """Aggregate realised P&L by calendar month for the current and prior year.

    Used by GET /reports/monthly-pnl.
    Spec: docs/specs/api_contracts/reports_endpoints.md §GET /reports/monthly-pnl

    `null_fee_trade_count` (ST-07, EPIC-02, v9.6, BLG-FR-04): count of closed
    trades in the month where `entry_fees` or `exit_fees` is NULL. `pnl` for
    such a trade was computed with the missing fee leg treated as an
    unrecorded cost rather than a genuinely-known zero -- see
    metrics_definitions.md §Realized / Unrealized P&L Split, "Fee-Netting
    Basis". Audit-only: this story does not change any stored pnl figure.

    Clock source (ST-11, EPIC-03, v9.7, BLG-BE-125): the 1-year window bound
    derives "today" via `(NOW() AT TIME ZONE 'UTC')::date`, deliberately not
    the session-timezone-dependent date keyword this used before -- that
    keyword resolves against the Postgres session's configured timezone,
    which need not be UTC, while reports_service._is_closed_month derives
    "today" from Python's `datetime.now(timezone.utc).date()`. Using the same
    explicit UTC clock source here keeps the two in agreement regardless of
    the session/server timezone setting.
    """
    return _monthly_pnl_rows(portfolio_id, _monthly_pnl_window())


def get_monthly_pnl_by_tax_year(portfolio_id: str, tax_year_start, tax_year_end) -> List[Dict]:
    """Aggregate realised P&L by calendar month for trades whose exit_date falls
    within [tax_year_start, tax_year_end] inclusive -- the tax-year-scoped sibling
    of get_monthly_pnl's fixed rolling-1-year window (ST-03, EPIC-01, v9.8, BLG-FE-190).

    Used by GET /reports/monthly-pnl?year=<n> -- lets the Monthly tab's restated-
    months notice link land on a view that actually shows the months it counted,
    for any tax year, not just the current rolling window.
    Spec: docs/specs/api_contracts/reports_endpoints.md §GET /reports/monthly-pnl
    """
    return _monthly_pnl_rows(portfolio_id, _monthly_pnl_window(tax_year_start, tax_year_end))


def get_monthly_pnl_by_exit_reason(portfolio_id: str, tax_year_start=None, tax_year_end=None) -> List[Dict]:
    """Realised P&L and trade count per calendar month and stored exit_reason
    (ST-24, EPIC-04, v9.14, BLG-FEAT-99).

    Same rows as get_monthly_pnl_by_tax_year when both bounds are given, else
    the same rows as get_monthly_pnl's rolling window, so each month's groups
    sum to that month's realised_pnl_gbp and trade_count. exit_reason is
    returned raw (NULL included); reports_service maps it to its §8 category.

    Used by GET /reports/monthly-pnl's by_exit_condition.
    Spec: docs/specs/api_contracts/reports_endpoints.md §GET /reports/monthly-pnl
    """
    window_sql, window_params = _monthly_pnl_window(tax_year_start, tax_year_end)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""SELECT
                   EXTRACT(YEAR FROM exit_date)::int AS year,
                   EXTRACT(MONTH FROM exit_date)::int AS month,
                   exit_reason,
                   COALESCE(SUM(pnl), 0)::float AS realised_pnl_gbp,
                   COUNT(*)::int AS trade_count
                   FROM trade_history
                   WHERE portfolio_id = %s
                   AND {window_sql}
                   GROUP BY year, month, exit_reason""",
                (portfolio_id, *window_params)
            )
            return cur.fetchall()


def get_daily_pnl(portfolio_id: str, year: int, month: int) -> List[Dict]:
    """Aggregate realised P&L by calendar day for a single given month (ST-04, BLG-FE-118, v7.5).

    Day-granularity sibling of get_monthly_pnl — identical grouping logic,
    narrower window and finer bucket, per readiness pass AC-02.
    Used by GET /reports/daily-pnl.
    Spec: docs/specs/api_contracts/reports_endpoints.md §GET /reports/daily-pnl
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT
                   EXTRACT(DAY FROM exit_date)::int AS day,
                   COALESCE(SUM(pnl), 0)::float AS realised_pnl_gbp,
                   COUNT(*)::int AS trade_count
                   FROM trade_history
                   WHERE portfolio_id = %s
                   AND EXTRACT(YEAR FROM exit_date)::int = %s
                   AND EXTRACT(MONTH FROM exit_date)::int = %s
                   GROUP BY day
                   ORDER BY day ASC""",
                (portfolio_id, year, month)
            )
            return cur.fetchall()


@ensure_once
def ensure_monthly_pnl_snapshots_table() -> None:
    """Create monthly_pnl_snapshots table if it does not exist (idempotent).

    One row per closed calendar month per portfolio; never updated once
    inserted (ST-08, EPIC-02, v9.6, BLG-FR-05). Runs in its own transaction,
    once per process after it has committed (ST-47, BLG-BE-200, v9.22).
    Spec: docs/specs/data_model.md#DS-20
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS monthly_pnl_snapshots (
                    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id        UUID NOT NULL,
                    year                INTEGER NOT NULL,
                    month               INTEGER NOT NULL,
                    realised_pnl_gbp    NUMERIC(12, 2) NOT NULL,
                    trade_count         INTEGER NOT NULL,
                    snapshotted_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    UNIQUE (portfolio_id, year, month)
                )
            """)
            enable_rls(cur, "monthly_pnl_snapshots")
        conn.commit()


def get_monthly_pnl_snapshot(portfolio_id: str, year: int, month: int, conn=None) -> Optional[Dict]:
    """Return the stored baseline for one (portfolio, year, month), or None
    if that month has not been baselined yet.

    Connection reuse (ST-12, EPIC-03, v9.7, BLG-BE-126): pass an existing
    `conn` to run this on it (and skip the table-ensure, which the caller
    must already have run) instead of opening
    a new connection per call -- callers evaluating multiple closed months
    in one request (e.g. get_monthly_pnl_report) would otherwise open one
    connection per month via this function alone.
    """
    if conn is not None:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT year, month, realised_pnl_gbp::float AS realised_pnl_gbp,
                          trade_count, snapshotted_at
                   FROM monthly_pnl_snapshots
                   WHERE portfolio_id = %s AND year = %s AND month = %s""",
                (portfolio_id, year, month)
            )
            return cur.fetchone()
    ensure_monthly_pnl_snapshots_table()
    with get_db() as conn:
        return get_monthly_pnl_snapshot(portfolio_id, year, month, conn)


def insert_monthly_pnl_snapshot_if_absent(
    portfolio_id: str, year: int, month: int, realised_pnl_gbp: float, trade_count: int, conn=None
) -> None:
    """Baseline a closed month exactly once (insert-only, never update).

    `ON CONFLICT ... DO NOTHING` is deliberate, not a race-safety nicety: a
    second call after the underlying figures have since drifted must NOT
    overwrite the original baseline -- that baseline is the very thing a
    restatement diff is measured against (data_model.md DS-20).

    Connection reuse (ST-12, EPIC-03, v9.7, BLG-BE-126): see
    get_monthly_pnl_snapshot's docstring -- same pattern, same rationale.
    With a shared `conn` the caller is responsible for committing.
    """
    if conn is not None:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO monthly_pnl_snapshots
                       (portfolio_id, year, month, realised_pnl_gbp, trade_count)
                   VALUES (%s, %s, %s, %s, %s)
                   ON CONFLICT (portfolio_id, year, month) DO NOTHING""",
                (portfolio_id, year, month, realised_pnl_gbp, trade_count)
            )
        return
    ensure_monthly_pnl_snapshots_table()
    with get_db() as conn:
        insert_monthly_pnl_snapshot_if_absent(portfolio_id, year, month, realised_pnl_gbp, trade_count, conn)
        conn.commit()


def get_monthly_pnl_snapshots_in_range(portfolio_id: str, start_date, end_date) -> List[Dict]:
    """Return all stored snapshots whose (year, month) overlaps [start_date, end_date]
    at all (calendar-month granularity -- see data_model.md DS-20's disclosed
    April/tax-year boundary approximation). Used to derive the Tax Year
    report's restated-month count.
    """
    ensure_monthly_pnl_snapshots_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT year, month, realised_pnl_gbp::float AS realised_pnl_gbp, trade_count
                   FROM monthly_pnl_snapshots
                   WHERE portfolio_id = %s
                   AND make_date(year, month, 1) <= %s
                   AND (make_date(year, month, 1) + INTERVAL '1 month - 1 day') >= %s""",
                (portfolio_id, end_date, start_date)
            )
            return cur.fetchall()


def create_trade_history(portfolio_id: str, trade_data: Dict) -> Dict:
    """Add a trade to history. trade_data['idempotency_key'] (ST-21, DS-44) is
    written only when set, so the insert works before DS-44 is applied."""
    idempotency_key = trade_data.get('idempotency_key')
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO trade_history (
                    portfolio_id, position_id, ticker, market, entry_date, exit_date,
                    shares, entry_price, exit_price, total_cost, gross_proceeds,
                    net_proceeds, entry_fees, exit_fees, pnl, pnl_pct,
                    holding_days, exit_reason, entry_fx_rate, exit_fx_rate,
                    entry_note, exit_note, tags, fill_price, planned_entry_price,
                    active_atr_multiplier, atr, grace_period_days, parameter_source{idempotency_key_column}
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s, %s, %s{idempotency_key_value}
                )
                RETURNING *
            """.format(
                idempotency_key_column=", idempotency_key" if idempotency_key else "",
                idempotency_key_value=", %s" if idempotency_key else "",
            ), (
                portfolio_id,
                trade_data.get('position_id'),
                trade_data.get('ticker'),
                trade_data.get('market'),
                trade_data.get('entry_date'),
                trade_data.get('exit_date'),
                trade_data.get('shares'),
                trade_data.get('entry_price'),
                trade_data.get('exit_price'),
                trade_data.get('total_cost'),
                trade_data.get('gross_proceeds'),
                trade_data.get('net_proceeds'),
                trade_data.get('entry_fees'),
                trade_data.get('exit_fees'),
                trade_data.get('pnl'),
                trade_data.get('pnl_pct'),
                trade_data.get('holding_days'),
                trade_data.get('exit_reason'),
                trade_data.get('entry_fx_rate'),
                trade_data.get('exit_fx_rate'),
                trade_data.get('entry_note'),
                trade_data.get('exit_note'),
                trade_data.get('tags'),
                trade_data.get('fill_price'),
                trade_data.get('planned_entry_price'),
                # ST-17 (BLG-FR-06, v9.11, DS-29): strategy parameters in force at exit.
                trade_data.get('active_atr_multiplier'),
                trade_data.get('atr'),
                trade_data.get('grace_period_days'),
                trade_data.get('parameter_source'),
            ) + ((idempotency_key,) if idempotency_key else ()))
            return cur.fetchone()


@ensure_once
def ensure_trade_history_idempotency_key_column():
    """DS-44 (data_model.md v2.74, ST-21, BLG-BE-228, v9.19): the exit's
    request key. Unique, so one Exit dialog submit records one trade row;
    NULL for rows written without a key (every row before v9.19)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS idempotency_key UUID")
            cur.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS uq_trade_history_idempotency_key "
                "ON trade_history (idempotency_key)"
            )


# The stored columns an exit's figures depend on. The caller passes the values
# it read, in stored units (a confirmed split's `split_original`), so they are
# compared as stored, not converted back from an adjusted read.
_EXIT_INPUT_FIELDS = ("shares", "total_cost", "fees_paid")


def _exit_inputs_changed(locked: Dict, expected: Dict) -> bool:
    for field in _EXIT_INPUT_FIELDS:
        if field not in expected:
            continue
        before, now = expected[field], locked.get(field)
        if before is None or now is None:
            if before is not now:
                return True
            continue
        if abs(float(now) - float(before)) > 1e-9:
            return True
    return False


def find_recorded_exit(portfolio_id: str, position_id: str, idempotency_key: str):
    """The exit already recorded under this key for this position, as an
    ExitAlreadyRecorded (not raised), or None (ST-21, DS-44). Read before the
    exit validates anything, so a retry after a lost response replays even
    when the position has since changed. No lock: exit_transaction() repeats
    the lookup under the lock for a request that overlaps the first."""
    ensure_trade_history_idempotency_key_column()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_history WHERE idempotency_key = %s AND position_id = %s",
                (idempotency_key, position_id),
            )
            prior = cur.fetchone()
            if not prior:
                return None
            cur.execute("SELECT cash FROM portfolios WHERE id = %s", (portfolio_id,))
            portfolio = cur.fetchone()
            cur.execute("SELECT status, shares FROM positions WHERE id = %s", (position_id,))
            position = cur.fetchone() or {}
    return ExitAlreadyRecorded(
        dict(prior),
        float(portfolio["cash"]) if portfolio and portfolio.get("cash") is not None else None,
        position.get("status"),
        float(position["shares"]) if position.get("shares") is not None else None,
    )


@contextmanager
def exit_transaction(portfolio_id: str, position_id: str, expected: Optional[Dict] = None,
                     idempotency_key: Optional[str] = None):
    """One transaction for an exit's writes (ST-21, BLG-BE-228, v9.19).

    Locks the portfolio row, then the position row (always in that order), and
    re-checks the position under the lock, before the caller writes the trade
    row, the position and cash through the usual functions (get_db() reuses
    this connection). Commits when the block ends; rolls back on any error.

    Raises, before anything is written:
      ExitAlreadyRecorded -- idempotency_key is already on a trade row for this position
      ValueError("Position not found")
      ValueError("Position already closed")
      ValueError(EXIT_POSITION_CHANGED_ERROR) -- the stored shares, total_cost
        or fees_paid differ from `expected`, the stored values the caller's
        exit figures were computed from, or the confirmed/pending split count
        differs (a split confirmed or detected since the read). updated_at is not compared: the price
        refresh rewrites it on every open position.
    """
    if _EXIT_TX_CONN.get() is not None:
        raise RuntimeError("exit_transaction() cannot be nested")
    conn = psycopg2.connect(_clean_db_url(DATABASE_URL), cursor_factory=RealDictCursor)
    token = _EXIT_TX_CONN.set(conn)
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT cash FROM portfolios WHERE id = %s FOR UPDATE", (portfolio_id,))
            portfolio = cur.fetchone()
            cur.execute(
                "SELECT status, shares, total_cost, fees_paid FROM positions "
                "WHERE id = %s AND portfolio_id = %s FOR UPDATE",
                (position_id, portfolio_id),
            )
            locked = cur.fetchone()
            if not locked:
                raise ValueError("Position not found")
            if idempotency_key:
                cur.execute(
                    "SELECT * FROM trade_history WHERE idempotency_key = %s AND position_id = %s",
                    (idempotency_key, position_id),
                )
                prior = cur.fetchone()
                if prior:
                    raise ExitAlreadyRecorded(
                        dict(prior),
                        float(portfolio["cash"]) if portfolio and portfolio.get("cash") is not None else None,
                        locked.get("status"),
                        float(locked["shares"]) if locked.get("shares") is not None else None,
                    )
            if locked.get("status") == "closed":
                raise ValueError("Position already closed")
            if expected and _exit_inputs_changed(locked, expected):
                raise ValueError(EXIT_POSITION_CHANGED_ERROR)
            if expected and "split_confirmed" in expected:
                cur.execute("SELECT to_regclass('position_split_adjustments') AS t")
                if cur.fetchone()["t"] is not None:
                    cur.execute(
                        "SELECT COUNT(*) FILTER (WHERE confirmed_at IS NOT NULL) AS confirmed, "
                        "COUNT(*) FILTER (WHERE confirmed_at IS NULL) AS pending "
                        "FROM position_split_adjustments WHERE position_id = %s",
                        (position_id,),
                    )
                    counts = cur.fetchone()
                    if (int(counts["confirmed"]) != int(expected["split_confirmed"])
                            or min(int(counts["pending"]), 1) != int(expected.get("split_pending", 0))):
                        raise ValueError(EXIT_POSITION_CHANGED_ERROR)
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        _EXIT_TX_CONN.reset(token)
        conn.close()


def get_settings():
    """Get all settings"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM settings ORDER BY created_at DESC LIMIT 1")
            result = cur.fetchone()
            if result:
                return [dict(result)]
            return []


# ST-26 (BLG-SEC-41, EPIC-04, v9.12): every settings write appends one
# settings_change_log row per changed field (data_model.md DS-33), in the same
# transaction as the write. One save shares one batch_id, so GET /settings can
# return the whole save as last_change.
SETTINGS_REQUEST_SOURCES = ("settings_page", "api")
_SETTINGS_LOG_SKIPPED_COLUMNS = {"id", "created_at", "updated_at"}


def _settings_value_text(value):
    """Stored text form of a settings value: numbers without trailing zeros."""
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return str(value)
    text = format(Decimal(str(value)).normalize(), "f")
    return "0" if text in ("-0", "") else text


def _log_settings_changes(cur, settings_id, changes, request_source):
    """Insert one settings_change_log row per (field, old, new) change, sharing a batch_id."""
    if not changes:
        return
    source = request_source if request_source in SETTINGS_REQUEST_SOURCES else "api"
    batch_id = str(uuid.uuid4())
    for field, old_value, new_value in changes:
        cur.execute(
            "INSERT INTO settings_change_log "
            "(settings_id, batch_id, field, old_value, new_value, request_source) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (str(settings_id), batch_id, field, old_value, new_value, source),
        )


def create_settings(data, request_source="api"):
    """Create new settings record.

    ST-16 (BLG-BE-144, v9.12): None values are dropped, as update_settings()
    already does, so a field the request left out keeps its column default.
    Since the v9.10 parameter-authority ruling the Settings page no longer sends
    min_hold_days, atr_period, atr_multiplier_initial or atr_multiplier_trailing,
    and inserting the request model's None for them wrote NULL over the defaults.

    ST-26 (BLG-SEC-41, v9.12): logs every non-null column of the new row,
    including column defaults, with old_value NULL.
    """
    data = {k: v for k, v in data.items() if v is not None}
    with get_db() as conn:
        with conn.cursor() as cur:
            if not data:
                cur.execute("INSERT INTO settings DEFAULT VALUES RETURNING *")
            else:
                columns = ', '.join(data.keys())
                placeholders = ', '.join(['%s'] * len(data))
                query = f"INSERT INTO settings ({columns}) VALUES ({placeholders}) RETURNING *"
                cur.execute(query, list(data.values()))
            result = dict(cur.fetchone())
            changes = [
                (k, None, _settings_value_text(v)) for k, v in result.items()
                if k not in _SETTINGS_LOG_SKIPPED_COLUMNS and v is not None
            ]
            _log_settings_changes(cur, result["id"], changes, request_source)
            return result


def update_settings(settings_id: str, data: dict, request_source: str = "api") -> dict:
    """Update existing settings.

    ST-26 (BLG-SEC-41, v9.12): reads the row FOR UPDATE first and logs each field
    whose value changes. A write that changes no value logs nothing.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            # Filter out None values
            filtered_data = {k: v for k, v in data.items() if v is not None}

            cur.execute("SELECT * FROM settings WHERE id = %s FOR UPDATE", (settings_id,))
            current = cur.fetchone()
            if not current:
                raise ValueError(f"Settings with id {settings_id} not found")
            current = dict(current)

            if not filtered_data:
                return current

            # Build SET clause
            set_parts = [f"{k} = %s" for k in filtered_data.keys()]
            set_clause = ', '.join(set_parts)
            query = f"UPDATE settings SET {set_clause}, updated_at = NOW() WHERE id = %s RETURNING *"

            # Execute
            values = list(filtered_data.values()) + [settings_id]
            cur.execute(query, values)
            result = cur.fetchone()

            if not result:
                raise ValueError(f"Settings with id {settings_id} not found")

            changes = []
            for k, v in filtered_data.items():
                if k in _SETTINGS_LOG_SKIPPED_COLUMNS:
                    continue
                old_text, new_text = _settings_value_text(current.get(k)), _settings_value_text(v)
                if old_text != new_text:
                    changes.append((k, old_text, new_text))
            _log_settings_changes(cur, settings_id, changes, request_source)

            return dict(result)


def get_last_settings_change():
    """The most recent settings save as {field, old_value, new_value, changed_at,
    request_source, changes: [...]}, or None when nothing is logged (ST-26)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT field, old_value, new_value, changed_at, request_source "
                "FROM settings_change_log WHERE batch_id = ("
                "SELECT batch_id FROM settings_change_log ORDER BY changed_at DESC, id DESC LIMIT 1"
                ") ORDER BY id"
            )
            rows = [dict(r) for r in cur.fetchall()]
    if not rows:
        return None
    first = rows[0]
    changed_at = first["changed_at"]
    return {
        "field": first["field"],
        "old_value": first["old_value"],
        "new_value": first["new_value"],
        "changed_at": changed_at.isoformat() if hasattr(changed_at, "isoformat") else changed_at,
        "request_source": first["request_source"],
        "changes": [{"field": r["field"], "old_value": r["old_value"], "new_value": r["new_value"]} for r in rows],
    }

def download_ticker_data(ticker: str, start_date: str, end_date: str = None):
    """Download historical data for a single ticker using Yahoo API"""
    try:
        time.sleep(0.1)  # Rate limiting
        
        if end_date is None:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        # Convert dates to timestamps
        start_ts = int(datetime.strptime(start_date, '%Y-%m-%d').timestamp())
        end_ts = int(datetime.strptime(end_date, '%Y-%m-%d').timestamp())
        
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}"
        params = {
            "interval": "1d",
            "period1": start_ts,
            "period2": end_ts
        }
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json',
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=get_timeout("yfinance_history"))

        if response.status_code != 200:
            return None

        data = response.json()

        if "chart" in data and "result" in data["chart"] and len(data["chart"]["result"]) > 0:
            result = data["chart"]["result"][0]

            # Get timestamps
            if "timestamp" not in result:
                return None

            timestamps = result["timestamp"]
            dates = [datetime.fromtimestamp(ts) for ts in timestamps]

            # Get price data
            if "indicators" not in result or "quote" not in result["indicators"]:
                return None
                
            quote = result["indicators"]["quote"][0]
            
            # Use adjusted close if available, otherwise close
            if "adjclose" in result["indicators"] and result["indicators"]["adjclose"]:
                closes = result["indicators"]["adjclose"][0]["adjclose"]
            else:
                closes = quote.get("close", [])
            
            highs = quote.get("high", [])
            lows = quote.get("low", [])
            volumes = quote.get("volume", [])

            # Create DataFrame
            df_data = {
                'date': dates,
                'close': closes,
                'high': highs,
                'low': lows,
            }
            # Include volume when available (used by ST-09 supplementary indicators)
            if volumes:
                df_data['volume'] = volumes

            df = pd.DataFrame(df_data)
            
            # Remove None values
            df = df.dropna()
            
            if len(df) < 50:  # Minimum data requirement
                return None
            
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date')
            # The quote's own currency ("GBp" pence, "GBP" pounds): ST-50, BLG-BE-218.
            df.attrs['currency'] = (result.get('meta') or {}).get('currency')
            
            return df
            
        return None
        
    except Exception as e:
        print(f"  ⚠️  Error fetching {ticker}: {str(e)[:50]}")
        return None


def compute_atr_simple(prices: pd.Series, period: int = 14):
    """
    Thin wrapper over the canonical close-to-close ATR approximation (ST-01,
    EPIC-01, v9.9, BLG-BE-135) -- kept here under its original name so
    existing callers (e.g. services/signal_service.py) are unaffected.
    See utils.pricing.compute_atr_close_approximation for the full
    consolidation rationale and strategy_rules.md §7.1 for the RISK-01 ruling.
    """
    from utils.pricing import compute_atr_close_approximation
    return compute_atr_close_approximation(prices, period)


# ============================================================================
# CASH TRANSACTION FUNCTIONS
# ============================================================================

def create_cash_transaction(portfolio_id: str, transaction_data: Dict) -> Dict:
    """Create a cash transaction (deposit or withdrawal)"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO cash_transactions 
                (portfolio_id, type, amount, date, note)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING *;
            """, (
                portfolio_id,
                transaction_data['type'],
                transaction_data['amount'],
                transaction_data.get('date', datetime.now().date()),
                transaction_data.get('note', '')
            ))
            return cur.fetchone()


def get_cash_transactions(portfolio_id: str, order_by: str = 'DESC') -> List[Dict]:
    """Get all cash transactions for a portfolio"""
    with get_db() as conn:
        with conn.cursor() as cur:
            query = f"""
                SELECT * FROM cash_transactions
                WHERE portfolio_id = %s
                ORDER BY date {order_by}, created_at {order_by}
            """
            cur.execute(query, (portfolio_id,))
            return cur.fetchall()


def get_total_deposits_withdrawals(portfolio_id: str, conn=None) -> Dict:
    """Get total deposits and withdrawals for a portfolio.

    If conn is provided, reuses it instead of opening a new connection.
    """
    def _run(cur):
        cur.execute("""
            SELECT
                COALESCE(SUM(CASE WHEN type = 'deposit' THEN amount ELSE 0 END), 0) as total_deposits,
                COALESCE(SUM(CASE WHEN type = 'withdrawal' THEN amount ELSE 0 END), 0) as total_withdrawals
            FROM cash_transactions
            WHERE portfolio_id = %s
        """, (portfolio_id,))
        result = cur.fetchone()
        return {
            'total_deposits': float(result['total_deposits']),
            'total_withdrawals': float(result['total_withdrawals']),
            'net_cash_flow': float(result['total_deposits']) - float(result['total_withdrawals'])
        }

    if conn is not None:
        with conn.cursor() as cur:
            return _run(cur)
    with get_db() as conn:
        with conn.cursor() as cur:
            return _run(cur)


# ============================================================================
# PORTFOLIO HISTORY FUNCTIONS
# ============================================================================

def create_portfolio_snapshot(snapshot_data: Dict) -> Dict:
    """Create a portfolio snapshot (or update if exists for that date)"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO portfolio_history 
                (portfolio_id, snapshot_date, total_value, cash_balance, 
                 positions_value, total_pnl, position_count)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (portfolio_id, snapshot_date) 
                DO UPDATE SET
                    total_value = EXCLUDED.total_value,
                    cash_balance = EXCLUDED.cash_balance,
                    positions_value = EXCLUDED.positions_value,
                    total_pnl = EXCLUDED.total_pnl,
                    position_count = EXCLUDED.position_count,
                    created_at = CURRENT_TIMESTAMP
                RETURNING *;
            """, (
                snapshot_data['portfolio_id'],
                snapshot_data['snapshot_date'],
                snapshot_data['total_value'],
                snapshot_data['cash_balance'],
                snapshot_data['positions_value'],
                snapshot_data['total_pnl'],
                snapshot_data.get('position_count', 0)
            ))
            return cur.fetchone()


def get_portfolio_snapshots(portfolio_id: str, days: int = 30) -> List[Dict]:
    """Get portfolio history for last N days"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    snapshot_date,
                    total_value,
                    cash_balance,
                    positions_value,
                    total_pnl,
                    position_count,
                    created_at
                FROM portfolio_history
                WHERE portfolio_id = %s
                AND snapshot_date >= CURRENT_DATE - INTERVAL '%s days'
                ORDER BY snapshot_date ASC
            """, (portfolio_id, days))
            return cur.fetchall()


def get_latest_snapshot(portfolio_id: str) -> Optional[Dict]:
    """Get the most recent snapshot"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM portfolio_history
                WHERE portfolio_id = %s
                ORDER BY snapshot_date DESC
                LIMIT 1
            """, (portfolio_id,))
            return cur.fetchone()


# ============================================================================
# SECTOR/REGIME HISTORY (ST-02, EPIC-02, v7.9, BLG-FEAT-67)
# ============================================================================
#
# No historical sector or regime data existed anywhere before this table —
# GET /portfolio/sector-weights and GET /market/status both compute their
# figures live from current data on every call, with no persisted daily/
# weekly record. This table starts capturing that going forward only; no
# retroactive backfill is attempted (there is no reliable way to reconstruct
# past sector allocations or regime status from current live-computed data
# without fabricating history). See docs/specs/data_model.md's migration
# entry for this table and the Metrics Definitions & Analytics Owner's
# scope decision recorded in execution_state.json for this story.

@ensure_once
def ensure_sector_regime_history_table() -> None:
    """Create sector_regime_history table if it does not yet exist (idempotent)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS sector_regime_history (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    snapshot_date DATE NOT NULL,
                    sectors JSONB NOT NULL DEFAULT '[]',
                    regime_us BOOLEAN,
                    regime_uk BOOLEAN,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE (portfolio_id, snapshot_date)
                )
            """)
            enable_rls(cur, "sector_regime_history")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_sector_regime_history_portfolio_date
                    ON sector_regime_history (portfolio_id, snapshot_date DESC)
            """)


def create_sector_regime_snapshot(portfolio_id: str, snapshot_date, sectors: list, regime_us, regime_uk) -> Dict:
    """Create (or upsert, idempotent per day like create_portfolio_snapshot) today's
    sector/regime snapshot row."""
    ensure_sector_regime_history_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            _json = __import__("json").dumps
            cur.execute("""
                INSERT INTO sector_regime_history
                    (portfolio_id, snapshot_date, sectors, regime_us, regime_uk)
                VALUES (%s, %s, %s::jsonb, %s, %s)
                ON CONFLICT (portfolio_id, snapshot_date)
                DO UPDATE SET
                    sectors = EXCLUDED.sectors,
                    regime_us = EXCLUDED.regime_us,
                    regime_uk = EXCLUDED.regime_uk,
                    created_at = CURRENT_TIMESTAMP
                RETURNING *;
            """, (portfolio_id, snapshot_date, _json(sectors), regime_us, regime_uk))
            return cur.fetchone()


def get_sector_regime_history(portfolio_id: str, weeks: int = 12) -> List[Dict]:
    """Return the last `weeks * 7` days of raw snapshot rows, oldest first.
    Weekly bucketing (one row per ISO week, per §8b.1 design) is applied by
    the service layer, not here — this returns the raw daily rows only."""
    ensure_sector_regime_history_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT snapshot_date, sectors, regime_us, regime_uk
                FROM sector_regime_history
                WHERE portfolio_id = %s
                AND snapshot_date >= CURRENT_DATE - (%s || ' days')::interval
                ORDER BY snapshot_date ASC
            """, (portfolio_id, weeks * 7))
            return cur.fetchall()


# ============================================================================
# SIGNALS FUNCTIONS
# ============================================================================

# BLG-SEC-02: ticker/market strings are interpolated into AI prompts (daily
# briefing, chat) downstream of signal writes. Sanitise at write time so no
# unvalidated value from an upstream data source (screener, ticker universe)
# reaches the signals table. Allow '.', '-', '/', ':' for international
# ticker formats (e.g. "VOD.L"); strip everything else; cap at 12 chars.
_SIGNAL_STRING_DISALLOWED = re.compile(r'[^A-Za-z0-9.\-/:]')
_SIGNAL_STRING_MAX_LEN = 12


def _sanitize_signal_string(value: str) -> str:
    if value is None:
        return value
    cleaned = _SIGNAL_STRING_DISALLOWED.sub('', str(value))
    return cleaned[:_SIGNAL_STRING_MAX_LEN]


def _signal_upsert(
    portfolio_id: str, ticker: str, market: str, signal_date: str, rank,
    momentum_percent, current_price, price_gbp, atr_value, volatility,
    initial_stop, suggested_shares, allocation_gbp, total_cost, status: str,
    reason: Optional[str], conflict_update_columns: List[str], cur=None,
    yield_to_exit: bool = False,
) -> Dict:
    """Single validated INSERT ... ON CONFLICT ... DO UPDATE path for the `signals`
    table (ST-02, EPIC-01, v9.3, BLG-BE-44 — consolidates the previously-separate
    create_signal() and create_rebalance_exit_signal() write paths, which each
    independently reimplemented the same INSERT/upsert shape and its BLG-SEC-02
    ticker/market sanitisation).

    `conflict_update_columns` preserves each caller's distinct on-conflict
    semantics rather than forcing a lossy full merge:
    - create_signal() must not reset `status` on conflict (would clobber a
      signal already marked `entered`/`dismissed`/etc by the user).
    - create_rebalance_exit_signal() must not overwrite real sizing fields
      with its 0/None sentinels on conflict.

    update_signal() (PATCH /signals/{id}) remains a distinct write path by
    design — a partial-column UPDATE against caller-supplied fields, not an
    upsert against a fixed column set — and is not folded into this function;
    it already shares _sanitize_signal_string() for ticker/market.

    With `cur`, the write joins the caller's transaction. With `yield_to_exit`, a
    conflicting month-end exit row (BLG-BE-251) is left unchanged, and None is
    returned, while the ticker is still held; once it is not, the new signal
    replaces it, status included.
    """
    ticker = _sanitize_signal_string(ticker)
    market = _sanitize_signal_string(market)
    set_clause = ", ".join(f"{col} = EXCLUDED.{col}" for col in conflict_update_columns)
    where = ""
    if yield_to_exit:
        set_clause += (", status = CASE WHEN signals.status = 'exit_rebalance'"
                       " THEN EXCLUDED.status ELSE signals.status END")
        where = "WHERE NOT (signals.status = 'exit_rebalance' AND EXCLUDED.status = 'already_held')"
    query = f"""
                INSERT INTO signals (
                    portfolio_id, ticker, market, signal_date, rank,
                    momentum_percent, current_price, price_gbp, atr_value,
                    volatility, initial_stop, suggested_shares, allocation_gbp,
                    total_cost, status, reason
                ) VALUES (
                    %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                )
                ON CONFLICT (portfolio_id, ticker, signal_date)
                DO UPDATE SET {set_clause}, updated_at = NOW()
                {where}
                RETURNING *
            """
    params = (
        portfolio_id, ticker, market, signal_date, rank,
        momentum_percent, current_price, price_gbp, atr_value,
        volatility, initial_stop, suggested_shares, allocation_gbp,
        total_cost, status, reason,
    )
    if cur is not None:
        cur.execute(query, params)
        return cur.fetchone()
    with get_db() as conn:
        with conn.cursor() as own_cur:
            own_cur.execute(query, params)
            return own_cur.fetchone()


def create_signal(portfolio_id: str, signal_data: Dict) -> Dict:
    """Create or update a signal (momentum path). See _signal_upsert()."""
    return _signal_upsert(
        portfolio_id=portfolio_id,
        ticker=signal_data['ticker'],
        market=signal_data['market'],
        signal_date=signal_data['signal_date'],
        rank=signal_data['rank'],
        momentum_percent=signal_data['momentum_percent'],
        current_price=signal_data['current_price'],
        price_gbp=signal_data['price_gbp'],
        atr_value=signal_data['atr_value'],
        volatility=signal_data['volatility'],
        initial_stop=signal_data['initial_stop'],
        suggested_shares=signal_data['suggested_shares'],
        allocation_gbp=signal_data['allocation_gbp'],
        total_cost=signal_data['total_cost'],
        status=signal_data.get('status', 'new'),
        reason=signal_data.get('reason'),
        conflict_update_columns=[
            "rank", "momentum_percent", "current_price", "price_gbp",
            "atr_value", "volatility", "initial_stop", "suggested_shares",
            "allocation_gbp", "total_cost", "reason",
        ],
        yield_to_exit=True,
    )


def get_signals(portfolio_id: str, status: str = None) -> List[Dict]:
    """Get signals, optionally filtered by status"""
    with get_db() as conn:
        with conn.cursor() as cur:
            if status:
                cur.execute(
                    "SELECT * FROM signals WHERE portfolio_id = %s AND status = %s ORDER BY signal_date DESC, rank ASC",
                    (portfolio_id, status)
                )
            else:
                cur.execute(
                    "SELECT * FROM signals WHERE portfolio_id = %s ORDER BY signal_date DESC, rank ASC",
                    (portfolio_id,)
                )
            return cur.fetchall()


def get_signals_for_ticker(portfolio_id: str, ticker: str) -> List[Dict]:
    """Get signals for one portfolio+ticker, most recent first (ST-12,
    BLG-BE-94, EPIC-02, v8.8 — Pre-Trade Research View query-latency review).

    Targeted variant of get_signals() — avoids fetching every signal ever
    generated for the portfolio just to filter to one ticker in Python
    (routers/research.py's per-page-load lookup does exactly this today, an
    unbounded-growth query cost as the signals table accumulates history
    across screener runs). Uses idx_signals_portfolio for the portfolio_id
    predicate; the UPPER(ticker) predicate requires the functional index
    idx_signals_ticker_upper (added alongside this function, correcting
    this docstring's original — incorrect — claim that the existing plain
    idx_signals_ticker would serve: a plain index cannot satisfy a
    predicate that wraps the column in a function, per this codebase's own
    ST-10/BLG-BE-82 precedent for trade_plans/red_flag_events).
    Same ordering as get_signals() so callers that re-sort the result the
    same way select the identical row — this only reduces I/O, it does not
    change selection semantics.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM signals WHERE portfolio_id = %s AND UPPER(ticker) = UPPER(%s) "
                "ORDER BY signal_date DESC, rank ASC",
                (portfolio_id, ticker)
            )
            return cur.fetchall()


# BLG-SEC-08: dict keys passed to update_signal() are spliced directly into the
# SQL UPDATE statement as column names (parameterization only covers values,
# not identifiers) — an unvalidated key is a SQL-injection-adjacent arbitrary
# column write. This is the full set of signals columns a client update may
# legitimately target; id/portfolio_id/created_at/updated_at are excluded.
SIGNAL_UPDATABLE_COLUMNS = frozenset({
    "ticker", "market", "signal_date", "rank", "momentum_percent",
    "current_price", "price_gbp", "atr_value", "volatility", "initial_stop",
    "suggested_shares", "allocation_gbp", "total_cost", "status", "reason",
})


def update_signal(signal_id: str, updates: Dict) -> Dict:
    """Update a signal.

    Raises:
        ValueError: If `updates` contains a key outside SIGNAL_UPDATABLE_COLUMNS
            (BLG-SEC-08 — see module-level comment above).
    """
    unknown_keys = set(updates) - SIGNAL_UPDATABLE_COLUMNS
    if unknown_keys:
        raise ValueError(f"Unrecognised signal field(s): {sorted(unknown_keys)}")

    with get_db() as conn:
        with conn.cursor() as cur:
            set_parts = []
            values = []

            for key, value in updates.items():
                # BLG-SEC-02: PATCH /signals/{id} is a second signal write path — ticker/market
                # must be sanitised here too, or the INSERT-time protection in create_signal()
                # is bypassed entirely.
                if key in ("ticker", "market"):
                    value = _sanitize_signal_string(value)
                set_parts.append(f"{key} = %s")
                values.append(value)
            
            values.append(signal_id)
            
            query = f"""
                UPDATE signals 
                SET {', '.join(set_parts)}, updated_at = NOW() 
                WHERE id = %s 
                RETURNING *
            """
            
            cur.execute(query, values)
            conn.commit()
            return cur.fetchone()


def delete_signal(signal_id: str):
    """Delete a signal"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM signals WHERE id = %s", (signal_id,))

def update_position_note(position_id: str, entry_note: str) -> Dict:
    """Update entry note for a position"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE positions 
                SET entry_note = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, ticker, entry_note
            """, (entry_note, position_id))
            
            result = cur.fetchone()
            
            if not result:
                raise ValueError(f"Position {position_id} not found")
            
            return {
                "id": str(result['id']),
                "ticker": result['ticker'],
                "entry_note": result['entry_note'],
                "updated_at": datetime.now().isoformat()
            }


def update_position_tags(position_id: str, tags: List[str]) -> Dict:
    """Update tags for a position"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE positions 
                SET tags = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, ticker, tags
            """, (tags, position_id))
            
            result = cur.fetchone()
            
            if not result:
                raise ValueError(f"Position {position_id} not found")
            
            return {
                "id": str(result['id']),
                "ticker": result['ticker'],
                "tags": result['tags'] or [],
                "updated_at": datetime.now().isoformat()
            }


def get_all_tags(portfolio_id: str) -> List[str]:
    """Get all unique tags used across positions and trade history"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT DISTINCT unnest(tags) as tag
                FROM (
                    SELECT tags FROM positions WHERE portfolio_id = %s
                    UNION ALL
                    SELECT tags FROM trade_history WHERE portfolio_id = %s
                ) combined
                WHERE tags IS NOT NULL
                ORDER BY tag
            """, (portfolio_id, portfolio_id))
            
            tags = [row['tag'] for row in cur.fetchall()]
            return tags


def search_positions_by_tags(portfolio_id: str, tags: List[str]) -> List[Dict]:
    """Search positions by tags (OR logic - any tag match)"""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM positions
                WHERE portfolio_id = %s 
                AND tags && %s
                ORDER BY entry_date DESC
            """, (portfolio_id, tags))

            # ST-27 (BLG-BE-223, v9.18): confirmed splits applied on read.
            positions = apply_split_adjustments(cur, cur.fetchall())
            return [dict(p) for p in positions]

# ---------------------------------------------------------------------------
# Current Drawdown: peak portfolio value query
# ---------------------------------------------------------------------------

def get_peak_portfolio_value(portfolio_id: str, conn=None) -> float:
    """
    Return the all-time peak total_value from portfolio_history for
    this portfolio. Returns 0.0 when no snapshots exist.

    All-time means across ALL portfolio_history records — not
    period-scoped. This is the correct behaviour per
    metrics_definitions.md v1.5.8 §Implementation Note and
    portfolio_endpoints.md v1.8.2 §peak_portfolio_value field note.

    If conn is provided, reuses it instead of opening a new connection.

    Returns:
        float: Peak total_value in GBP. 0.0 if no records exist.
    """
    def _run(cur):
        cur.execute(
            """
            SELECT COALESCE(MAX(total_value), 0.0) AS peak_value
            FROM portfolio_history
            WHERE portfolio_id = %s
            """,
            (portfolio_id,),
        )
        result = cur.fetchone()
        return float(result['peak_value'])

    if conn is not None:
        with conn.cursor() as cur:
            return _run(cur)
    with get_db() as conn:
        with conn.cursor() as cur:
            return _run(cur)


# ---------------------------------------------------------------------------
# CSV export: closed trade history query
# ---------------------------------------------------------------------------

def get_all_closed_trades_for_csv_export(portfolio_id: str) -> list:
    """
    Return all closed trades for the CSV export endpoint, ordered
    by exit_date descending (newest first).

    Selects exactly the 14 fields required by the CSV column spec in
    trade_endpoints.md v1.8.4. No business logic — caller handles
    serialisation.

    Returns:
        list[dict]: List of trade dicts. Empty list if no closed trades.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    ticker,
                    market,
                    entry_date,
                    exit_date,
                    shares,
                    entry_price,
                    exit_price,
                    pnl,
                    pnl_pct,
                    holding_days,
                    exit_reason,
                    tags,
                    entry_note,
                    exit_note
                FROM trade_history
                WHERE portfolio_id = %s
                ORDER BY exit_date DESC
                """,
                (portfolio_id,),
            )
            rows = cur.fetchall()
            return [dict(row) for row in rows]


# ---------------------------------------------------------------------------
# Trade reflections — ST-02, EPIC-01, v1.9
# Spec: docs/specs/frontend/pages/trade_reflection.md §7
# Schema: docs/specs/data_model.md §v1.8
# ---------------------------------------------------------------------------

def get_trade_reflection(trade_id: str) -> Optional[Dict]:
    """
    Retrieve an existing reflection for a closed trade.

    Returns:
        dict with reflection fields, or None if no reflection saved yet.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, trade_id, trade_rationale, what_worked,
                       what_didnt_work, discipline_assessment, key_takeaway,
                       created_at, updated_at
                FROM trade_reflections
                WHERE trade_id = %s
                """,
                (trade_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def upsert_trade_reflection(trade_id: str, data: Dict) -> Dict:
    """
    Create or update a trade reflection (upsert on trade_id unique constraint).

    Args:
        trade_id: UUID of the trade_history record.
        data: dict with any subset of the five reflection text fields.

    Returns:
        The full reflection row after upsert.

    Raises:
        ValueError: if trade_id does not exist in trade_history.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            # Guard: confirm the trade record exists before writing reflection
            cur.execute(
                "SELECT id FROM trade_history WHERE id = %s",
                (trade_id,),
            )
            if cur.fetchone() is None:
                raise ValueError(f"Trade '{trade_id}' not found in trade_history")

            cur.execute(
                """
                INSERT INTO trade_reflections (
                    trade_id, trade_rationale, what_worked, what_didnt_work,
                    discipline_assessment, key_takeaway
                ) VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (trade_id) DO UPDATE SET
                    trade_rationale       = EXCLUDED.trade_rationale,
                    what_worked           = EXCLUDED.what_worked,
                    what_didnt_work       = EXCLUDED.what_didnt_work,
                    discipline_assessment = EXCLUDED.discipline_assessment,
                    key_takeaway          = EXCLUDED.key_takeaway,
                    updated_at            = NOW()
                RETURNING id, trade_id, trade_rationale, what_worked,
                          what_didnt_work, discipline_assessment, key_takeaway,
                          created_at, updated_at
                """,
                (
                    trade_id,
                    data.get("trade_rationale"),
                    data.get("what_worked"),
                    data.get("what_didnt_work"),
                    data.get("discipline_assessment"),
                    data.get("key_takeaway"),
                ),
            )
            reflection_row = dict(cur.fetchone())

            # ST-04 (BLG-FEAT-98, EPIC-01, v9.6): completing the reflection after its reminder
            # exists auto-marks that reminder read (decision_record.md §2.3). Best-effort and
            # isolated by a SAVEPOINT so it can never fail or roll back the reflection save itself.
            try:
                cur.execute("SAVEPOINT reflection_reminder_read")
                cur.execute(
                    """
                    UPDATE notifications
                    SET read = TRUE
                    WHERE alert_type = 'reflection_reminder'
                      AND context->>'trade_id' = %s
                      AND read = FALSE
                    """,
                    (str(trade_id),),
                )
                cur.execute("RELEASE SAVEPOINT reflection_reminder_read")
            except Exception as e:  # pragma: no cover - defensive; notifications table missing etc.
                logger.warning("reflection reminder auto-read skipped for trade %s: %s", trade_id, e)
                try:
                    cur.execute("ROLLBACK TO SAVEPOINT reflection_reminder_read")
                except Exception:
                    pass

            return reflection_row


# ---------------------------------------------------------------------------
# Trade Plans (DS-04 / ST-02, v3.1)
# ---------------------------------------------------------------------------

_trade_plans_table_ensured = False
# ST-08 (BLG-BE-106, EPIC-02, v9.0): guards the check-and-set below. FastAPI
# runs sync endpoint functions (all 11 trade_plans call sites) in a worker
# thread pool, so two concurrent first-requests could otherwise both read
# _trade_plans_table_ensured as False before either sets it True, and both
# proceed to run the DDL block concurrently -- redundant at best, and at
# worst a real PostgreSQL race (two concurrent `CREATE TABLE IF NOT EXISTS`
# on a table that doesn't exist yet can raise a duplicate-table error, since
# the existence check and the create are not atomic against each other
# across sessions). The lock makes the whole check-and-set section atomic:
# only one thread ever runs the DDL, every other concurrent caller blocks
# briefly then sees the flag already True and returns immediately.
_trade_plans_table_lock = threading.Lock()


@db_pool.unshared
def ensure_trade_plans_table():
    """Create trade_plans table if it does not exist (idempotent).

    ST-08 (BLG-BE-98, EPIC-03, v8.9): this function is called at the top of
    every trade_plans router endpoint (11 call sites) -- correct for
    idempotent-schema safety, but each call previously re-ran a CREATE TABLE
    + 4 CREATE INDEX statements *and* 5 further ensure_*_column() sub-calls
    (each opening its own get_db() connection) on every single request, not
    just the first. Root cause of GET /trade-plans/tags's ~10s p50 (vs.
    GET /positions/tags's ~2.4s -- that endpoint has no equivalent ensure_*
    call at all). Memoized here with a process-level flag: the real DDL work
    still runs exactly once per process (fresh deploy/restart), and every
    subsequent call across all 11 trade_plans endpoints becomes a cheap
    no-op instead of 6 DDL round-trips. Live p50 re-measurement against
    GET /positions/tags is a staging/production-only follow-up (not
    CI-reproducible) per this story's own staging-only AC note.
    """
    global _trade_plans_table_ensured
    if _trade_plans_table_ensured:
        return
    with _trade_plans_table_lock:
        # Re-check inside the lock (double-checked locking): if another
        # thread already ran the DDL block while this one was waiting for
        # the lock, the flag is now True and there's nothing left to do.
        if _trade_plans_table_ensured:
            return
        _ensure_trade_plans_table_locked()


def _ensure_trade_plans_table_locked():
    """The actual DDL work, only ever called with _trade_plans_table_lock
    held. Split out from ensure_trade_plans_table() so the lock only wraps
    the check-and-set, not exposed as a second public no-lock entry point."""
    global _trade_plans_table_ensured
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS trade_plans (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL,
                    position_id UUID,
                    ticker VARCHAR(20) NOT NULL,
                    market VARCHAR(10) NOT NULL CHECK (market IN ('US', 'UK')),
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    setup_type VARCHAR(50),
                    setup_thesis TEXT,
                    entry_rationale TEXT,
                    regime_context_at_entry TEXT,
                    r_target NUMERIC(8,2),
                    early_exit_conditions TEXT,
                    confirmation_criteria TEXT,
                    checklist_completed BOOLEAN NOT NULL DEFAULT FALSE,
                    checklist_items JSONB NOT NULL DEFAULT '[]'::JSONB,
                    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'active', 'closed')),
                    pre_entry_override_acknowledged BOOLEAN,
                    thesis_feedback VARCHAR(20) CHECK (thesis_feedback IN ('useful', 'not_useful'))
                )
            """)
            enable_rls(cur, "trade_plans")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_plans_portfolio ON trade_plans(portfolio_id)")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_plans_position ON trade_plans(position_id) WHERE position_id IS NOT NULL")
            cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_plans_status ON trade_plans(status)")
            # ST-10 (BLG-BE-82, EPIC-03, v8.4): functional index matching get_trade_plans()'s
            # actual WHERE UPPER(ticker)=%s predicate. The plain (non-functional) idx_trade_plans_ticker
            # documented in data_model.md's canonical schema would not be used by this predicate --
            # matches the sibling red_flag_events.idx_rfe_ticker pattern (also UPPER(ticker)).
            cur.execute("CREATE INDEX IF NOT EXISTS idx_trade_plans_ticker_upper ON trade_plans (UPPER(ticker))")
        conn.commit()
    ensure_regime_context_text_column()
    ensure_trade_plan_tags_column()
    ensure_thesis_provenance_columns()
    ensure_invalidation_condition_column()
    ensure_is_ai_draft_column()
    _trade_plans_table_ensured = True


def create_trade_plan(portfolio_id: str, data: dict) -> dict:
    with get_db() as conn:
        with conn.cursor() as cur:
            _json = __import__("json").dumps
            cur.execute(
                """INSERT INTO trade_plans
                   (portfolio_id, position_id, ticker, market, setup_type, setup_thesis, entry_rationale,
                    regime_context_at_entry, r_target, early_exit_conditions, confirmation_criteria,
                    checklist_completed, checklist_items, status, pre_entry_override_acknowledged,
                    thesis_feedback,
                    planned_quantity, planned_entry_price, planned_stop_price,
                    signal_id, risk_percent_used, portfolio_value_at_entry,
                    pre_entry_validation_snapshot, effective_settings_snapshot, trade_tags,
                    strategy_version_at_entry, thesis_model_version, thesis_prompt_version,
                    invalidation_condition, is_ai_draft, triggered_by_price_alert_id)
                   VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s::jsonb,%s::jsonb,%s,%s,%s,%s,%s,%s,%s)
                   RETURNING *""",
                (
                    portfolio_id,
                    data.get("position_id"),
                    data["ticker"],
                    data["market"],
                    data.get("setup_type"),
                    data.get("setup_thesis"),
                    data.get("entry_rationale"),
                    data.get("regime_context_at_entry"),
                    data.get("r_target"),
                    data.get("early_exit_conditions"),
                    data.get("confirmation_criteria"),
                    data.get("checklist_completed", False),
                    _json(data.get("checklist_items", [])),
                    data.get("status", "draft"),
                    data.get("pre_entry_override_acknowledged"),
                    data.get("thesis_feedback"),
                    data.get("planned_quantity"),
                    data.get("planned_entry_price"),
                    data.get("planned_stop_price"),
                    data.get("signal_id"),
                    data.get("risk_percent_used"),
                    data.get("portfolio_value_at_entry"),
                    _json(data["pre_entry_validation_snapshot"]) if data.get("pre_entry_validation_snapshot") is not None else None,
                    _json(data["effective_settings_snapshot"]) if data.get("effective_settings_snapshot") is not None else None,
                    data.get("trade_tags") or [],
                    data.get("strategy_version_at_entry"),
                    # ST-12 (BLG-BE-70, EPIC-03, v8.4): frontend-passed, nullable -- present only
                    # when setup_thesis/entry_rationale etc. were populated from the
                    # generate-plan AI response and saved as-is (not user-edited).
                    data.get("thesis_model_version"),
                    data.get("thesis_prompt_version"),
                    data.get("invalidation_condition"),
                    bool(data.get("is_ai_draft")),
                    data.get("triggered_by_price_alert_id"),
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return dict(row)


def get_trade_plans(
    portfolio_id: str, status: str = None, ticker: str = None,
    cursor: str = None, limit: int = None,
) -> list:
    """cursor/limit are additive and opt-in (ST-17, BLG-BE-47 — canonical
    cursor pagination pattern, backend_engineering_patterns.md). When both
    are None (the default), behaviour is byte-for-byte identical to before
    this pattern existed: no LIMIT clause, full result set, unchanged query
    shape. When limit is provided, fetches limit + 1 rows so the caller
    (via utils/pagination.py::paginate_results) can determine whether a
    next page exists without a separate COUNT query."""
    from utils.pagination import cursor_where_clause

    with get_db() as conn:
        with conn.cursor() as cur:
            clauses = ["portfolio_id=%s"]
            params = [portfolio_id]
            if status:
                clauses.append("status=%s")
                params.append(status)
            if ticker:
                clauses.append("UPPER(ticker)=%s")
                params.append(ticker.upper())
            if limit is not None:
                cursor_clause, cursor_params = cursor_where_clause(cursor)
                if cursor_clause:
                    clauses.append(cursor_clause)
                    params.extend(cursor_params)
            where = " AND ".join(clauses)
            order_by = "created_at DESC, id DESC" if limit is not None else "created_at DESC"
            query = f"SELECT * FROM trade_plans WHERE {where} ORDER BY {order_by}"
            if limit is not None:
                query += " LIMIT %s"
                params.append(limit + 1)
            cur.execute(query, params)
            return [dict(r) for r in cur.fetchall()]


def get_trade_plan_by_id(trade_plan_id: str, portfolio_id: str) -> dict:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_plans WHERE id=%s AND portfolio_id=%s",
                (trade_plan_id, portfolio_id),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def update_trade_plan(trade_plan_id: str, portfolio_id: str, data: dict, audit_source: str = "post-entry-edit") -> dict:
    allowed = {
        "position_id", "setup_type", "setup_thesis", "entry_rationale", "regime_context_at_entry",
        "r_target", "early_exit_conditions", "confirmation_criteria",
        "checklist_completed", "checklist_items", "status", "abandonment_reason",
        "pre_entry_override_acknowledged", "thesis_feedback",
        "planned_quantity", "planned_entry_price", "planned_stop_price",
        "trade_tags", "thesis_model_version", "thesis_prompt_version",
        "invalidation_condition", "is_ai_draft",
        # ST-05 (EPIC-02, v9.16, BLG-FE-271): trade_plan.md v1.22 §5e
        "pre_entry_validation_snapshot",
    }
    fields = {k: v for k, v in data.items() if k in allowed}
    if not fields:
        return get_trade_plan_by_id(trade_plan_id, portfolio_id)

    # ST-13 (BLG-BE-77, EPIC-03, v8.4): capture before-state so post-entry
    # edits can be audit-logged. Cheap single-row lookup; None if the plan
    # doesn't exist (the UPDATE below then affects 0 rows, unchanged
    # behaviour from before this story).
    before_plan = get_trade_plan_by_id(trade_plan_id, portfolio_id)

    set_clauses = []
    values = []
    for k, v in fields.items():
        if k == "pre_entry_validation_snapshot" and v is None:
            # ST-29 (BLG-FE-277, v9.20): a cleared snapshot is SQL NULL, as a
            # plan saved before v1.22 stores it, not the JSON value null.
            set_clauses.append(f"{k} = NULL")
        elif k in ("checklist_items", "pre_entry_validation_snapshot"):
            set_clauses.append(f"{k} = %s::jsonb")
            values.append(__import__("json").dumps(v))
        else:
            set_clauses.append(f"{k} = %s")
            values.append(v)
    set_clauses.append("updated_at = NOW()")
    values.extend([trade_plan_id, portfolio_id])
    # ST-59 (BLG-BE-214, v9.23): closed and abandoned are final. The condition is in the
    # write, so a status change that loses a race to either one changes nothing.
    still_open = ""
    if "status" in fields:
        still_open = " AND (status NOT IN ('closed', 'abandoned') OR status = %s)"
        values.append(fields["status"])
    sql = f"UPDATE trade_plans SET {', '.join(set_clauses)} WHERE id=%s AND portfolio_id=%s{still_open} RETURNING *"
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, values)
            row = cur.fetchone()
        conn.commit()
        after_plan = dict(row) if row else None

    # ST-44 (BLG-BE-186, v9.21): the plan's override events were written before
    # the position existed. Non-blocking: readers also find them by plan_id.
    if after_plan and fields.get("position_id"):
        try:
            link_override_events_to_position(trade_plan_id, str(fields["position_id"]))
        except Exception as exc:
            from services.health_service import record_red_flag_write_failure
            record_red_flag_write_failure("pre_entry_override", after_plan.get("ticker", ""), exc)

    # ST-13 (BLG-BE-77, EPIC-03, v8.4): audit-trail pattern extended from
    # position_audit_log (BLG-BE-73) to trade plan mutations post-entry —
    # "post-entry" means the plan is linked to a position (position_id set).
    # Pre-entry edits to a draft plan are ordinary iterative authoring, not
    # logged. Non-blocking: a logging failure never affects the edit itself.
    if after_plan and before_plan and (before_plan.get("position_id") or after_plan.get("position_id")):
        for field_name in fields:
            if field_name in ("checklist_items", "pre_entry_validation_snapshot"):
                continue  # structural field, not a meaningful single-value diff
            before_val = before_plan.get(field_name)
            after_val = after_plan.get(field_name)
            if before_val != after_val:
                create_trade_plan_audit_log_entry(
                    trade_plan_id, audit_source, field_name, before_val, after_val,
                )

    return after_plan


def delete_trade_plan(trade_plan_id: str, portfolio_id: str) -> bool:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM trade_plans WHERE id=%s AND portfolio_id=%s",
                (trade_plan_id, portfolio_id),
            )
            deleted = cur.rowcount > 0
        conn.commit()
        return deleted


def get_trade_plans_by_position(position_id: str, portfolio_id: str) -> list:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_plans WHERE position_id=%s AND portfolio_id=%s ORDER BY created_at DESC",
                (position_id, portfolio_id),
            )
            return [dict(r) for r in cur.fetchall()]


def get_trade_plan_price_edit_dates(trade_plan_id: str) -> Dict:
    """{field: time of its last logged edit} for a plan's entry and stop prices
    (ST-55, BLG-BE-262, v9.23). Edits are logged once the plan is linked to a position,
    which is when a split can follow. Empty when there are none or the log cannot be
    read: the plan's creation date is used then."""
    try:
        ensure_trade_plan_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT field, MAX(changed_at) AS changed_at FROM trade_plan_audit_log
                    WHERE trade_plan_id = %s AND field IN ('planned_entry_price', 'planned_stop_price')
                    GROUP BY field
                    """,
                    (trade_plan_id,),
                )
                return {r["field"]: r["changed_at"] for r in cur.fetchall()}
    except Exception:
        logger.warning("Trade plan edit log could not be read", exc_info=True)
        return {}


_TRADE_PLAN_BULK_MAX_IDS = 100


def bulk_tag_trade_plans(portfolio_id: str, ids: list, tags: list) -> dict:
    """
    Add tags to each selected trade plan's existing trade_tags (union, not replace).
    Returns {succeeded: [ids], failed: [{id, reason}]} (ST-03, BLG-FE-117, EPIC-03, v7.5).
    Caller (router) is responsible for validating/cleaning `tags` via _validate_trade_tags.
    """
    if not ids:
        raise ValueError("ids must be a non-empty array")
    if len(ids) > _TRADE_PLAN_BULK_MAX_IDS:
        raise ValueError(f"ids exceeds the maximum batch size ({_TRADE_PLAN_BULK_MAX_IDS})")

    succeeded, failed = [], []
    with get_db() as conn:
        with conn.cursor() as cur:
            for plan_id in ids:
                cur.execute(
                    "SELECT trade_tags FROM trade_plans WHERE id = %s AND portfolio_id = %s",
                    (plan_id, portfolio_id),
                )
                row = cur.fetchone()
                if not row:
                    failed.append({"id": plan_id, "reason": "not_found"})
                    continue
                existing = list(row["trade_tags"]) if row.get("trade_tags") else []
                merged = existing[:]
                for t in tags:
                    if t not in merged:
                        merged.append(t)
                merged = merged[:10]
                cur.execute(
                    "UPDATE trade_plans SET trade_tags = %s, updated_at = NOW() WHERE id = %s AND portfolio_id = %s",
                    (merged, plan_id, portfolio_id),
                )
                succeeded.append(plan_id)
        conn.commit()

    return {"succeeded": succeeded, "failed": failed}


def bulk_archive_trade_plans(portfolio_id: str, ids: list, abandonment_reason: str) -> dict:
    """
    Archive (abandon) each selected trade plan. Plans with status='active' or
    'closed' (reason 'closed_status_excluded') are excluded (mirrors the single-item Abandon button's hide rule, trade_plan.md
    §8.1) and reported in `failed` with reason 'active_status_excluded'.
    Returns {succeeded: [ids], failed: [{id, reason}]}.
    """
    if not ids:
        raise ValueError("ids must be a non-empty array")
    if len(ids) > _TRADE_PLAN_BULK_MAX_IDS:
        raise ValueError(f"ids exceeds the maximum batch size ({_TRADE_PLAN_BULK_MAX_IDS})")

    succeeded, failed = [], []
    with get_db() as conn:
        with conn.cursor() as cur:
            for plan_id in ids:
                cur.execute(
                    "SELECT status FROM trade_plans WHERE id = %s AND portfolio_id = %s",
                    (plan_id, portfolio_id),
                )
                row = cur.fetchone()
                if not row:
                    failed.append({"id": plan_id, "reason": "not_found"})
                    continue
                # ST-59 (BLG-BE-214, v9.23): a closed plan is final too.
                if row["status"] in ("active", "closed"):
                    failed.append({"id": plan_id, "reason": f"{row['status']}_status_excluded"})
                    continue
                cur.execute(
                    """UPDATE trade_plans
                       SET status = 'abandoned', abandonment_reason = %s, updated_at = NOW()
                       WHERE id = %s AND portfolio_id = %s""",
                    (abandonment_reason, plan_id, portfolio_id),
                )
                succeeded.append(plan_id)
        conn.commit()

    return {"succeeded": succeeded, "failed": failed}


def bulk_delete_trade_plans(portfolio_id: str, ids: list) -> dict:
    """Delete each selected trade plan. Returns {succeeded, failed} per-row."""
    if not ids:
        raise ValueError("ids must be a non-empty array")
    if len(ids) > _TRADE_PLAN_BULK_MAX_IDS:
        raise ValueError(f"ids exceeds the maximum batch size ({_TRADE_PLAN_BULK_MAX_IDS})")

    succeeded, failed = [], []
    with get_db() as conn:
        with conn.cursor() as cur:
            for plan_id in ids:
                cur.execute(
                    "DELETE FROM trade_plans WHERE id = %s AND portfolio_id = %s RETURNING id",
                    (plan_id, portfolio_id),
                )
                if cur.fetchone() is None:
                    failed.append({"id": plan_id, "reason": "not_found"})
                else:
                    succeeded.append(plan_id)
        conn.commit()

    return {"succeeded": succeeded, "failed": failed}


def get_unlinked_trade_plan_for_entry(portfolio_id: str, ticker: str, market: str) -> Optional[Dict]:
    """Find the most recent not-yet-linked trade plan for a ticker/market (BLG-BE-46).

    Used by add_position() to auto-link a newly entered position back to the
    draft plan it was entered from — the pre-trade planning flow (TradePlan.js)
    and the position-entry flow (TradeEntry.js) are separate pages with no
    explicit hand-off, so position_id was never populated on trade_plans in
    production. Matches on ticker+market with position_id still NULL and status
    still in a pre-entry state; excludes 'active', 'closed', 'abandoned' plans.
    """
    ticker_upper = ticker.upper()
    ticker_bare = ticker_upper[:-2] if ticker_upper.endswith(".L") else ticker_upper
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT * FROM trade_plans
                   WHERE portfolio_id=%s
                     AND (UPPER(ticker)=%s OR UPPER(ticker)=%s)
                     AND market=%s
                     AND position_id IS NULL
                     AND status NOT IN ('active', 'closed', 'abandoned')
                   ORDER BY created_at DESC LIMIT 1""",
                (portfolio_id, ticker_bare, ticker_bare + ".L", market),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def get_position_by_id(position_id: str) -> Optional[Dict]:
    """Fetch a single position by its UUID."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM positions WHERE id = %s", (position_id,))
            row = cur.fetchone()
            if not row:
                return None
            # ST-27 (BLG-BE-223, v9.18): confirmed splits applied on read.
            return dict(apply_split_adjustments(cur, [row])[0])


def update_position_lifecycle_state(
    position_id: str,
    state: str,
    entered_at,
    history: list,
) -> Optional[Dict]:
    """Persist a lifecycle state transition on a position.

    Uses %s::jsonb cast because psycopg2 does not auto-cast list → JSONB.
    """
    import json as _json
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE positions
                   SET position_state = %s,
                       state_entered_at = %s,
                       state_history = %s::jsonb,
                       updated_at = NOW()
                   WHERE id = %s
                   RETURNING *""",
                (state, entered_at, _json.dumps(history), position_id),
            )
            row = cur.fetchone()
        conn.commit()
        return dict(row) if row else None


def ensure_lifecycle_columns():
    """Add position_state, state_entered_at, state_history columns to positions (idempotent).

    v2.6 migration — DS-05. All nullable except state_history which defaults to '[]'.
    Reversible: DROP COLUMN IF EXISTS position_state, state_entered_at, state_history.
    Spec: docs/specs/data_model.md §Migration v2.6
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS position_state VARCHAR(20)"
            )
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS state_entered_at TIMESTAMP WITHOUT TIME ZONE"
            )
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS state_history JSONB NOT NULL DEFAULT '[]'::JSONB"
            )
        conn.commit()


def ensure_last_reviewed_at_column():
    """Add last_reviewed_at column to positions (idempotent).

    ST-15 (BLG-FEAT-68, EPIC-03, v7.0) — position review cadence nudge.
    Nullable TIMESTAMP WITH TIME ZONE; null means "never reviewed".
    Reversible: DROP COLUMN IF EXISTS last_reviewed_at.
    Spec: docs/design/2026-07-12__release-v7.0/position-review-cadence-nudge/ux_spec.md
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_reviewed_at TIMESTAMP WITH TIME ZONE"
            )
        conn.commit()


@ensure_once
def ensure_stop_last_moved_columns():
    """Add stop_last_moved_date and previous_stop to positions (idempotent).

    ST-09 (BLG-BE-205, EPIC-04, v9.17, data_model.md DS-40). Written by both
    stop recompute paths (analyze_positions, run_nightly_trailing_stop_update)
    when the §7.3 ratchet raises the stored stop; read-only on GET /positions. Nullable, no default, no backfill.
    Reversible: DROP COLUMN IF EXISTS for each.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS stop_last_moved_date DATE"
            )
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS previous_stop DECIMAL(10, 4)"
            )
        conn.commit()


def mark_position_reviewed(position_id: str) -> dict:
    """Set last_reviewed_at = NOW() for the given position (ST-15, BLG-FEAT-68).

    Returns the updated position row, or None if the position does not exist.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE positions SET last_reviewed_at = NOW() WHERE id = %s RETURNING id, last_reviewed_at",
                (position_id,),
            )
            row = cur.fetchone()
        conn.commit()
    return dict(row) if row else None


def ensure_plan_vs_reality_columns():
    """Add plan_vs_reality JSONB to trade_history and planned_stop_price to trade_plans (idempotent).

    PO-01 migration — ST-05 (EPIC-02, v3.5).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS plan_vs_reality JSONB"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS planned_stop_price NUMERIC(20, 6)"
            )
        conn.commit()


def ensure_setup_type_column():
    """Add setup_type VARCHAR(50) to trade_plans table (idempotent).

    ST-06 (EPIC-03, v3.8) — BLG-FEAT-23.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS setup_type VARCHAR(50)"
            )
        conn.commit()


@ensure_once
def ensure_triggered_by_price_alert_id_column():
    """Add triggered_by_price_alert_id UUID to trade_plans table (idempotent).

    ST-09 (BLG-BE-84, EPIC-02, v8.8) — real alert-to-trade provenance.
    Nullable; set only when a trade plan is created via the
    alert-notification-to-trade-plan UI path (routers/trade_plans.py
    create_plan()). No FK constraint — matches this codebase's existing
    convention for optional linkage columns (e.g. signal_id) of not
    cascading, so a plan's provenance record survives independently of the
    price_alerts row's own lifecycle. Reporting treatment: a separate field
    rather than a third trade_origin value — see data_model.md DS-14 for
    the reasoning.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS triggered_by_price_alert_id UUID"
            )
        conn.commit()


def ensure_override_acknowledged_column():
    """Add pre_entry_override_acknowledged BOOLEAN to trade_plans table (idempotent).

    ST-03 (EPIC-01, v3.8) — SI-01 pre-entry advisory panel override flag.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS pre_entry_override_acknowledged BOOLEAN"
            )
        conn.commit()


def ensure_regime_context_text_column():
    """Widen regime_context_at_entry from VARCHAR(50) to TEXT (idempotent).

    AI-generated regime context is a full sentence; VARCHAR(50) is too short.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ALTER COLUMN regime_context_at_entry TYPE TEXT"
            )
        conn.commit()


def ensure_thesis_provenance_columns():
    """Add thesis_model_version/thesis_prompt_version to trade_plans (idempotent).

    ST-12 (BLG-BE-70, EPIC-03, v8.4) -- AI Compliance & Governance Officer
    finding: gemini_service.generate_full_plan()/generate_setup_thesis()
    already return model_version/prompt_version to the caller and log them
    to gemini_audit_log keyed by plan_id, but the *stored* trade_plans row
    itself carried no provenance -- retroactive audit required a fragile
    join via plan_id (often null at generate-plan time, before a plan
    exists). Nullable, no backfill -- existing rows unaffected.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_model_version VARCHAR(50)"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_prompt_version VARCHAR(20)"
            )
        conn.commit()


def ensure_invalidation_condition_column():
    """Add invalidation_condition TEXT to trade_plans (idempotent).

    ST-01 (BLG-FEAT-84, EPIC-01, v8.7) -- optional, manually-authored
    "what would prove this thesis wrong?" field, trade_plan.md §5.1.
    Nullable, no backfill -- existing rows unaffected.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS invalidation_condition TEXT"
            )
        conn.commit()


def ensure_is_ai_draft_column():
    """Add is_ai_draft BOOLEAN to trade_plans (idempotent).

    ST-03 (BLG-BE-95, EPIC-01, v8.7) -- persists the AI-origin flag server-side
    so TradeEntry.js's Setup Thesis Digest panel (trade_plan.md §10.5) can show
    the "AI draft" badge for a *linked* plan, not just the plan's own editor
    session (client-only isAiDraft state was never persisted -- DEV-v8.6-ST02-01).
    Default false, nullable-equivalent, no backfill -- existing rows read false.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS is_ai_draft BOOLEAN NOT NULL DEFAULT FALSE"
            )
        conn.commit()


def ensure_thesis_feedback_column():
    """Add thesis_feedback VARCHAR(20) to trade_plans table (idempotent).

    ST-07 (EPIC-03, v6.5, BLG-FE-46) — Claude thesis generation feedback mechanism.
    Nullable; 'useful' | 'not_useful'. No metric reads it (thesis adoption rate
    retired 2026-12-29).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_feedback VARCHAR(20)"
            )
        conn.commit()


def ensure_signals_ticker_upper_index():
    """Add a functional index on UPPER(ticker) to signals (idempotent).

    ST-12 (BLG-BE-94, EPIC-02, v8.8) — Head-of-Engineering-review correction
    (agent-mediated §5.3): get_signals_for_ticker()'s query predicate is
    `WHERE ... AND UPPER(ticker) = UPPER(%s)`. The existing idx_signals_ticker
    is a plain (non-functional) index on the bare ticker column and is not
    usable by a predicate that wraps the column in UPPER() — same class of
    gap already documented and fixed for trade_plans/red_flag_events
    (ST-10, BLG-BE-82, EPIC-03, v8.4 — see idx_trade_plans_ticker_upper
    above and idx_rfe_ticker below). Without this, get_signals_for_ticker()
    still requires a scan filtered row-by-row on UPPER(ticker) rather than
    an index scan, undermining the point of the targeted query.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_signals_ticker_upper ON signals (UPPER(ticker))"
            )
        conn.commit()


# Every signals.status value (ST-66, BLG-BE-221, v9.23). The three functions below used
# to re-create the CHECK with their own shorter lists, so the older two failed at every
# startup once a row had a newer status.
SIGNAL_STATUSES = (
    "new", "entered", "dismissed", "expired", "already_held", "watchlisted",
    "allocation_insufficient", "exit_rebalance",
)


def _ensure_signals_status_check() -> None:
    """Make signals_status_check allow SIGNAL_STATUSES. Does nothing, and takes no
    lock, when it already does."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT pg_get_constraintdef(oid) AS def FROM pg_constraint "
                "WHERE conrelid = to_regclass('signals') AND conname = 'signals_status_check'"
            )
            row = cur.fetchone()
            if row and all(f"'{s}'" in row["def"] for s in SIGNAL_STATUSES):
                return
            cur.execute("ALTER TABLE signals DROP CONSTRAINT IF EXISTS signals_status_check")
            values = ", ".join(f"'{s}'" for s in SIGNAL_STATUSES)
            cur.execute(f"ALTER TABLE signals ADD CONSTRAINT signals_status_check CHECK (status IN ({values}))")
        conn.commit()


def ensure_signals_watchlisted_status():
    """'watchlisted' (ST-01, EPIC-01, v3.7)."""
    _ensure_signals_status_check()


def ensure_signals_allocation_insufficient_status():
    """'allocation_insufficient' (ST-06, EPIC-03, v5.0, BLG-FEAT-43)."""
    _ensure_signals_status_check()


def ensure_exit_reason_checks():
    """Keep the DS-34 exit_reason CHECKs on positions and trade_history in
    step with backend/exit_reasons.py (idempotent).

    ST-28 (BLG-SPEC-206, EPIC-05, v9.20, DS-47; ruling 2026-12-22: startup
    ensure, the DS-45 pattern). DS-34's CHECKs were applied by hand, so this
    only *updates* an existing constraint whose definition lacks an allowed
    value: it drops and re-adds it in one transaction. A table with no such
    constraint is left as it is (DS-34 governs adding one). Returns the names
    of the constraints it re-created.
    """
    from exit_reasons import EXIT_REASONS
    allowed = list(EXIT_REASONS)
    values_sql = ", ".join("'" + v.replace("'", "''") + "'" for v in allowed)
    updated = []
    with get_db() as conn:
        with conn.cursor() as cur:
            # Fail fast rather than queue an ACCESS EXCLUSIVE lock behind an open
            # transaction (e.g. the old instance mid-deploy), which would stall every
            # later read of these tables. A timeout is logged at startup and the
            # step runs again on the next start (code review, ST-28).
            cur.execute("SET LOCAL lock_timeout = '5s'")
            for table, name in (("positions", "chk_positions_exit_reason"),
                                ("trade_history", "chk_trade_history_exit_reason")):
                cur.execute(
                    "SELECT pg_get_constraintdef(c.oid) AS def FROM pg_constraint c "
                    "WHERE c.conrelid = to_regclass(%s) AND c.conname = %s",
                    (table, name),
                )
                row = cur.fetchone()
                if not row:
                    continue
                definition = row["def"] if isinstance(row, dict) else row[0]
                if all(f"'{v}'" in definition for v in allowed):
                    continue
                cur.execute(f"ALTER TABLE {table} DROP CONSTRAINT {name}")
                cur.execute(
                    f"ALTER TABLE {table} ADD CONSTRAINT {name} "
                    f"CHECK (exit_reason IS NULL OR exit_reason IN ({values_sql}))"
                )
                updated.append(name)
        conn.commit()
    return updated


def ensure_signals_reason_column():
    """Add nullable reason column to signals table (idempotent).

    ST-06 (EPIC-03, v5.0) — BLG-FEAT-43. Stores human-readable explanation
    for allocation_insufficient signals. Nullable; existing rows default NULL.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE signals ADD COLUMN IF NOT EXISTS reason TEXT"
            )
        conn.commit()


def ensure_positions_user_fill_price_column():
    """Add user_fill_price to positions (idempotent).

    Slippage tracking migration — stores the user-provided actual fill price.
    Nullable; existing records default null.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS user_fill_price NUMERIC(10, 4)"
            )
        conn.commit()


def ensure_trade_history_fill_price_column():
    """Add fill_price to trade_history (idempotent).

    v1.9→v2.0 migration — slippage tracking. Copied from positions.user_fill_price at exit.
    Nullable; existing records default null.
    Spec: docs/specs/data_model.md §Migration v2.0
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS fill_price NUMERIC(10, 4)"
            )
        conn.commit()


@ensure_once
def ensure_planned_entry_price_column():
    """Add planned_entry_price to trade_history (idempotent).

    Arc 4 PO-01 migration — ST-01 (EPIC-01, v3.6). Nullable; existing records default null.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS planned_entry_price NUMERIC(20, 6)"
            )
        conn.commit()


def ensure_trade_plan_pre_entry_columns():
    """Add planned_quantity and planned_entry_price to trade_plans (idempotent).

    Persists pre-entry check inputs so they survive save/reload cycles.
    planned_stop_price already exists (ensure_plan_vs_reality_columns).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS planned_quantity INTEGER"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS planned_entry_price NUMERIC(20, 6)"
            )
        conn.commit()


def ensure_settings_concentration_columns():
    """Add concentration threshold columns to settings (idempotent).

    Allows users to configure position and sector concentration limits
    via the Settings page rather than relying on hardcoded defaults.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS "
                "concentration_position_threshold_pct NUMERIC(5, 2)"
            )
            cur.execute(
                "ALTER TABLE settings ADD COLUMN IF NOT EXISTS "
                "concentration_sector_threshold_pct NUMERIC(5, 2)"
            )
        conn.commit()


def get_trade_by_id(trade_id: str) -> Optional[Dict]:
    """Fetch a single trade_history record by its UUID."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM trade_history WHERE id = %s", (trade_id,))
            row = cur.fetchone()
            return dict(row) if row else None


def ensure_trade_cost_columns() -> None:
    """Add commission_gbp and spread_cost_gbp columns to trade_history (idempotent).

    ST-03 (EPIC-02, v6.0) — BLG-FEAT-20. Optional cost fields for net-of-costs
    R-multiple tracking. Nullable; existing records default NULL (backward-compatible).
    Spec: docs/specs/data_model.md §Migration v6.0
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS commission_gbp NUMERIC(10, 2)"
            )
            cur.execute(
                "ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS spread_cost_gbp NUMERIC(10, 2)"
            )
        conn.commit()


def update_trade_costs(trade_id: str, portfolio_id: str, commission_gbp: Optional[float], spread_cost_gbp: Optional[float]) -> bool:
    """Update commission_gbp and spread_cost_gbp for a trade_history record.

    Returns True if a row was updated, False if trade not found.
    ST-03 (EPIC-02, v6.0) — BLG-FEAT-20.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE trade_history
                   SET commission_gbp = %s, spread_cost_gbp = %s
                   WHERE id = %s AND portfolio_id = %s""",
                (commission_gbp, spread_cost_gbp, trade_id, portfolio_id)
            )
            updated = cur.rowcount > 0
        conn.commit()
    return updated


def get_trade_history_with_stops(portfolio_id: str) -> List[Dict]:
    """Get trade history joined with positions.initial_stop for net-R computation.

    LEFT JOINs positions on position_id to add stop_price_at_entry.
    Records without a linked position have stop_price_at_entry = NULL.
    ST-03 (EPIC-02, v6.0) — BLG-FEAT-20. ST-13 (v9.18) also selects the
    position row's created_at (position_created_at) for §Rules Followed.
    ST-18 (v9.19) also selects the position's full-precision fx_rate
    (position_fx_rate, DECIMAL(10,6)) for the US price and currency split.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT th.*, p.initial_stop AS stop_price_at_entry,
                          p.created_at AS position_created_at,
                          p.fx_rate AS position_fx_rate
                   FROM trade_history th
                   LEFT JOIN positions p ON th.position_id = p.id
                   WHERE th.portfolio_id = %s
                   ORDER BY th.exit_date DESC""",
                (portfolio_id,)
            )
            return cur.fetchall()


def _checklist_has_unticked_judgement_item(checklist_items) -> bool:
    """True when a saved checklist has an unticked judgement item, by the same
    rule the checklist_skipped writer uses (utils/checklist.py)."""
    from utils.checklist import count_unchecked_judgement_items
    return count_unchecked_judgement_items(checklist_items)[0] > 0


def get_rules_followed_evidence(portfolio_id: str, position_ids: List[str]) -> Dict[str, Dict]:
    """Per-position evidence for the rules-followed classification.

    metrics_definitions.md §Rules Followed (ST-13, BLG-FE-320, v9.18; revised
    ESC-EXEC-20261126-02 and -03). Returns {position_id: {"events": set of
    red-flag event types, "override_acknowledged": bool, "has_snapshot": bool,
    "checklist_incomplete": bool}} for the given positions only:
    - events written with the position's id (red_flag_events.position_id);
    - events written at plan save, before the position existed, that name a
      plan (context->>'plan_id') now linked to the position
      (trade_plans.position_id); an override only while the plan still
      acknowledges it, because the trader can withdraw it before entry;
    - checklist_skipped events are not read while a plan is linked
      (ESC-EXEC-20261126-03): the linked plan's last saved checklist decides —
      "checklist_incomplete" is true when a judgement item (utils/checklist.py)
      is unticked, so a draft saved before research and completed later does
      not count, and pre-v9.18 events that counted the old system ticks no
      longer matter. With no linked plan (deleted or unlinked), a
      checklist_skipped event written with the position's id still counts;
    - a linked plan's pre_entry_override_acknowledged and whether it holds a
      pre_entry_validation_snapshot.
    Events with no position link and no linked plan are never joined (not by
    ticker either). A missing trade_plans table means no plans exist yet, so
    the plan evidence is empty; any other failure raises, and the caller marks
    every trade "not known" rather than guessing.
    """
    ids = sorted({str(pid) for pid in position_ids if pid})
    evidence: Dict[str, Dict] = {}
    if not ids:
        return evidence

    def entry(pid):
        return evidence.setdefault(str(pid), {
            "events": set(), "override_acknowledged": False, "has_snapshot": False, "checklist_incomplete": False,
        })

    position_skip_events = set()
    with get_db() as conn:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT position_id, ARRAY_AGG(DISTINCT event_type) AS event_types
                       FROM red_flag_events
                       WHERE position_id::text = ANY(%s)
                       GROUP BY position_id""",
                    (ids,)
                )
                for row in cur.fetchall():
                    types = set(row["event_types"] or [])
                    if "checklist_skipped" in types:
                        position_skip_events.add(str(row["position_id"]))
                    types.discard("checklist_skipped")
                    if types:
                        entry(row["position_id"])["events"].update(types)
        except psycopg2.errors.UndefinedTable:
            # red_flag_events is created on first use: no table means no events.
            conn.rollback()
        linked_plan_positions = set()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT tp.position_id, ARRAY_AGG(DISTINCT e.event_type) AS event_types
                       FROM red_flag_events e
                       JOIN trade_plans tp ON tp.id::text = e.context->>'plan_id'
                       WHERE e.position_id IS NULL
                         AND e.event_type <> 'checklist_skipped'
                         AND (e.event_type <> 'pre_entry_override'
                              OR tp.pre_entry_override_acknowledged IS TRUE)
                         AND tp.portfolio_id = %s
                         AND tp.position_id::text = ANY(%s)
                       GROUP BY tp.position_id""",
                    (portfolio_id, ids)
                )
                for row in cur.fetchall():
                    entry(row["position_id"])["events"].update(row["event_types"] or [])
        except psycopg2.errors.UndefinedTable:
            # Either table missing (created on first use): nothing to join.
            conn.rollback()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT position_id,
                              BOOL_OR(pre_entry_override_acknowledged IS TRUE) AS override_acknowledged,
                              BOOL_OR(pre_entry_validation_snapshot IS NOT NULL) AS has_snapshot
                       FROM trade_plans
                       WHERE portfolio_id = %s AND position_id::text = ANY(%s)
                       GROUP BY position_id""",
                    (portfolio_id, ids)
                )
                for row in cur.fetchall():
                    e = entry(row["position_id"])
                    e["override_acknowledged"] = bool(row["override_acknowledged"])
                    e["has_snapshot"] = bool(row["has_snapshot"])
                cur.execute(
                    """SELECT position_id, checklist_items
                       FROM trade_plans
                       WHERE portfolio_id = %s AND position_id::text = ANY(%s)""",
                    (portfolio_id, ids)
                )
                for row in cur.fetchall():
                    linked_plan_positions.add(str(row["position_id"]))
                    if _checklist_has_unticked_judgement_item(row["checklist_items"]):
                        entry(row["position_id"])["checklist_incomplete"] = True
        except psycopg2.errors.UndefinedTable:
            # A missing table (created on first use) means no plans or no events
            # to join through a plan.
            conn.rollback()
    # With no linked plan to read (deleted or unlinked), a checklist_skipped
    # event written with the position's id is the remaining record.
    for pid in position_skip_events - linked_plan_positions:
        entry(pid)["checklist_incomplete"] = True
    return evidence


def get_database_size_bytes() -> int:
    """Return the current database size in bytes.

    Uses PostgreSQL's pg_database_size() to query the size of the current
    database. Called by the DB size monitoring service (BLG-OPS-09).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT pg_database_size(current_database()) AS size_bytes")
            row = cur.fetchone()
            return int(row["size_bytes"])


# ---------------------------------------------------------------------------
# Red Flag Events (SI-03 / ST-07, EPIC-03, v3.9)
# ---------------------------------------------------------------------------

_VALID_EVENT_TYPES = frozenset({
    "pre_entry_override",
    "checklist_skipped",
    "stop_prompt_dismissed",
    "drawdown_prompt_dismissed",
})


@ensure_once
def ensure_red_flag_events_table() -> None:
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """CREATE TABLE IF NOT EXISTS red_flag_events (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    event_type TEXT NOT NULL,
                    ticker TEXT NOT NULL,
                    position_id UUID,
                    context JSONB,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
                )"""
            )
            enable_rls(cur, "red_flag_events")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_rfe_event_type ON red_flag_events (event_type)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_rfe_ticker ON red_flag_events (UPPER(ticker))"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_rfe_created_at ON red_flag_events (created_at DESC)"
            )
        conn.commit()


@db_pool.unshared
def ensure_red_flag_events_severity_column() -> None:
    """Add severity column to red_flag_events and backfill defaults (idempotent).

    ST-09 (EPIC-03, v4.6) — BLG-BE-16. Adds severity VARCHAR(20) with values:
    info / warning / critical. Backfills: pre_entry_override events → 'warning';
    all other existing events → 'info'. Future SI-02 drift events → 'critical'
    (set at creation time, not backfilled here).
    Spec: docs/specs/api_contracts/portfolio_endpoints.md §GET /portfolio/red-flag-journal
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE red_flag_events ADD COLUMN IF NOT EXISTS severity VARCHAR(20) DEFAULT 'info'"
            )
            cur.execute(
                "UPDATE red_flag_events SET severity = 'warning' WHERE event_type = 'pre_entry_override' AND severity IS NULL"
            )
            cur.execute(
                "UPDATE red_flag_events SET severity = 'info' WHERE severity IS NULL"
            )
        conn.commit()


@ensure_once
def ensure_pre_entry_validation_log_table() -> None:
    """Create pre_entry_validation_log table for ST-01 arc5-compliance metrics."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS pre_entry_validation_log (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    ticker TEXT NOT NULL,
                    market TEXT NOT NULL DEFAULT 'US',
                    rule_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    validated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "pre_entry_validation_log")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_pevl_rule_type ON pre_entry_validation_log (rule_type)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_pevl_validated_at ON pre_entry_validation_log (validated_at DESC)"
            )
        conn.commit()


def log_pre_entry_validation_results(
    ticker: str, market: str, checks: list
) -> None:
    """Log individual rule results to pre_entry_validation_log (fire-and-forget)."""
    try:
        ensure_pre_entry_validation_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                for check in checks:
                    rule_type = check.get("rule")
                    status = check.get("status")
                    if not rule_type or not status or status == "skipped":
                        continue
                    cur.execute(
                        """INSERT INTO pre_entry_validation_log (ticker, market, rule_type, status)
                           VALUES (%s, %s, %s, %s)""",
                        (ticker.upper(), market.upper(), rule_type, status),
                    )
            conn.commit()
    except Exception:
        pass  # fire-and-forget — never block the validation response


@ensure_once
def ensure_trailing_stop_recommendation_log_table() -> None:
    """Create trailing_stop_recommendation_log table (ST-07, BLG-BE-50, v7.0).

    Captures every ATR-based trail-stop recommendation shown to the user
    (GET /positions/{id}/stop-trail), so trailing_stop_action_rate
    (docs/specs/metrics_definitions.md #Trailing Stop Action Rate) is
    computable — numerator/denominator joins each row here to the earliest
    subsequent PATCH /positions/{id} that set positions.current_stop >=
    recommended_stop within the capture window (24h, Product Owner-confirmed
    at sprint planning), using positions.updated_at as the PATCH timestamp.
    Same pattern as pre_entry_validation_log above.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS trailing_stop_recommendation_log (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    position_id UUID NOT NULL REFERENCES positions(id),
                    current_stop_at_recommendation DECIMAL(10,4),
                    recommended_stop DECIMAL(10,4) NOT NULL,
                    recommended_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "trailing_stop_recommendation_log")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_tsrl_position_id ON trailing_stop_recommendation_log (position_id)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_tsrl_recommended_at ON trailing_stop_recommendation_log (recommended_at DESC)"
            )
        conn.commit()


def log_trailing_stop_recommendation(
    position_id: str, current_stop_at_recommendation, recommended_stop: float
) -> None:
    """Log one trail-stop recommendation event (fire-and-forget, ST-07/BLG-BE-50).

    Called once per GET /positions/{id}/stop-trail response — never blocks or
    fails the recommendation response itself.
    """
    try:
        ensure_trailing_stop_recommendation_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO trailing_stop_recommendation_log
                       (position_id, current_stop_at_recommendation, recommended_stop)
                       VALUES (%s, %s, %s)""",
                    (position_id, current_stop_at_recommendation, recommended_stop),
                )
            conn.commit()
    except Exception:
        pass  # fire-and-forget — never block the recommendation response


def create_red_flag_event(
    event_type: str,
    ticker: str,
    position_id: Optional[str] = None,
    context: Optional[dict] = None,
    severity: Optional[str] = None,
    once_per_plan: bool = False,
) -> dict:
    """Create a red flag event. severity defaults: pre_entry_override → 'warning'; others → 'info'.

    once_per_plan (ST-46, BLG-BE-189, v9.21): if context["plan_id"] already has
    an event of this type, return that one instead of adding another. It gains
    the position if it had none: rules-followed reads it by position once the
    plan is deleted."""
    import json as _json
    if severity is None:
        severity = "warning" if event_type == "pre_entry_override" else "info"
    plan_id = (context or {}).get("plan_id") if once_per_plan else None
    with get_db() as conn:
        with conn.cursor() as cur:
            if plan_id:
                # Two saves of one plan at once wait here, so only one inserts.
                cur.execute("SELECT pg_advisory_xact_lock(hashtext(%s))", (f"{event_type}:{plan_id}",))
                cur.execute(
                    """UPDATE red_flag_events SET position_id = COALESCE(position_id, %s::uuid)
                       WHERE event_type = %s AND context->>'plan_id' = %s
                       RETURNING *""",
                    (position_id, event_type, plan_id),
                )
                existing = cur.fetchone()
                if existing:
                    conn.commit()
                    return dict(existing)
            cur.execute(
                """INSERT INTO red_flag_events (event_type, ticker, position_id, context, severity)
                   VALUES (%s, %s, %s, %s::jsonb, %s)
                   RETURNING *""",
                (
                    event_type,
                    ticker.upper(),
                    position_id,
                    _json.dumps(context) if context is not None else None,
                    severity,
                ),
            )
            row = cur.fetchone()
        conn.commit()
        return dict(row)


def link_override_events_to_position(plan_id: str, position_id: str) -> None:
    """Put the position on a plan's pre_entry_override events when the plan is
    linked (ST-44, BLG-BE-186, v9.21; data_model.md DS-51), unless the trader
    withdrew the override before entry. checklist_skipped events are left alone:
    rules-followed judges a linked plan by its saved checklist, and would count
    a position-linked event once the plan is gone."""
    ensure_red_flag_events_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """UPDATE red_flag_events e SET position_id = %s
                   FROM trade_plans tp
                   WHERE e.event_type = 'pre_entry_override' AND e.context->>'plan_id' = %s
                     AND tp.id::text = e.context->>'plan_id'
                     AND tp.pre_entry_override_acknowledged IS TRUE""",
                (position_id, str(plan_id)),
            )
        conn.commit()


def get_red_flag_events_for_trade(trade: Dict) -> List[Dict]:
    """A closed trade's own red flag events, newest first (ST-44, BLG-BE-186,
    v9.21): written with its position, or naming a plan linked to it. Never
    matched by ticker. What a linked plan last saved decides, as in
    get_rules_followed_evidence: an override it withdrew and a checklist it
    completed are left out.

    The trade's window (UTC dates) runs from the entry to the exit, each taken
    as dated or as recorded, whichever is wider, and starts at the first linked
    plan's creation if that is earlier: a past trade can be typed in later."""
    portfolio_id, position_id = str(trade["portfolio_id"]), str(trade["position_id"])
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT id::text AS id, (created_at AT TIME ZONE 'UTC')::date AS created,
                          pre_entry_override_acknowledged AS acknowledged, checklist_items
                   FROM trade_plans WHERE portfolio_id = %s AND position_id::text = %s""",
                (portfolio_id, position_id),
            )
            plans = cur.fetchall()
            overrides = [p["id"] for p in plans if p["acknowledged"]]
            skipped = [p["id"] for p in plans if _checklist_has_unticked_judgement_item(p["checklist_items"])]
            cur.execute(
                """SELECT e.event_type, e.created_at
                   FROM red_flag_events e
                   WHERE CASE WHEN e.event_type = 'checklist_skipped' AND %s
                              THEN e.context->>'plan_id' = ANY(%s)
                              ELSE e.position_id::text = %s OR e.context->>'plan_id' = ANY(%s) END
                     AND (e.created_at AT TIME ZONE 'UTC')::date BETWEEN
                         LEAST(%s::date, %s::date, (SELECT created_at::date FROM positions WHERE id::text = %s))
                         AND GREATEST(%s::date, %s::date)
                   ORDER BY e.created_at DESC""",
                (bool(plans), skipped, position_id, overrides,
                 trade.get("entry_date"), min((p["created"] for p in plans), default=None), position_id,
                 trade["exit_date"], trade.get("created_at")),
            )
            return [dict(r) for r in cur.fetchall()]


def get_red_flag_events(
    page: int = 1,
    page_size: int = 20,
    event_type: Optional[str] = None,
    ticker: Optional[str] = None,
    since: Optional[str] = None,
    severity: Optional[str] = None,
) -> dict:
    """Fetch paginated red flag events. severity filter: info / warning / critical."""
    clauses = []
    params: list = []
    if event_type:
        clauses.append("event_type = %s")
        params.append(event_type)
    if ticker:
        clauses.append("UPPER(ticker) = %s")
        params.append(ticker.upper())
    if since:
        clauses.append("created_at >= %s::timestamptz")
        params.append(since)
    if severity:
        clauses.append("severity = %s")
        params.append(severity)
    where = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    offset = (page - 1) * page_size
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) AS cnt FROM red_flag_events {where}", params)
            total = cur.fetchone()["cnt"]
            cur.execute(
                f"SELECT * FROM red_flag_events {where} ORDER BY created_at DESC LIMIT %s OFFSET %s",
                params + [page_size, offset],
            )
            items = [dict(r) for r in cur.fetchall()]
    return {"total": total, "page": page, "page_size": page_size, "items": items}


@ensure_once
def ensure_gemini_audit_log_table() -> None:
    """Create gemini_audit_log table for ST-07 AI compliance audit trail."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS gemini_audit_log (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    plan_id UUID,
                    model_version TEXT NOT NULL,
                    prompt_version TEXT NOT NULL,
                    input_hash TEXT NOT NULL,
                    output_hash TEXT NOT NULL,
                    generated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
                    prompt_tokens INTEGER,
                    completion_tokens INTEGER,
                    total_tokens INTEGER,
                    estimated_cost_usd NUMERIC(12, 8)
                )
            """)
            enable_rls(cur, "gemini_audit_log")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_gal_generated_at ON gemini_audit_log (generated_at DESC)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_gal_plan_id ON gemini_audit_log (plan_id)"
            )
        conn.commit()


def create_gemini_audit_entry(
    plan_id: Optional[str],
    model_version: str,
    prompt_version: str,
    input_hash: str,
    output_hash: str,
    prompt_tokens: Optional[int] = None,
    completion_tokens: Optional[int] = None,
    total_tokens: Optional[int] = None,
    estimated_cost_usd: Optional[float] = None,
) -> None:
    """Append audit record for a Gemini thesis generation call (ST-07)."""
    try:
        ensure_gemini_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO gemini_audit_log
                       (plan_id, model_version, prompt_version, input_hash, output_hash,
                        prompt_tokens, completion_tokens, total_tokens, estimated_cost_usd)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (
                        plan_id,
                        model_version,
                        prompt_version,
                        input_hash,
                        output_hash,
                        prompt_tokens,
                        completion_tokens,
                        total_tokens,
                        estimated_cost_usd,
                    ),
                )
            conn.commit()
    except Exception:
        pass


def purge_gemini_audit_log_older_than_90_days() -> int:
    """Delete gemini_audit_log rows older than 90 days. Returns rows deleted."""
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM gemini_audit_log WHERE generated_at < NOW() - INTERVAL '90 days'"
                )
                deleted = cur.rowcount
            conn.commit()
        return deleted
    except Exception:
        return 0


def get_daily_ai_cost(day: Optional[str] = None) -> dict:
    """Return one UTC day's Claude API spend total from claude_audit_log.

    ST-41 (BLG-OPS-186, EPIC-06, v9.14): `day` is an ISO date (YYYY-MM-DD)
    and the sum covers that UTC day only, [day 00:00 UTC, next day 00:00 UTC).
    None means today (UTC). The daily check passes yesterday too, so spend
    after the day's last scheduled run is still compared with its own day's
    threshold.

    ST-06 (BLG-OPS-183, EPIC-01, v9.12): this read gemini_audit_log, which only
    plan and thesis generation write, so briefing, chat, journal summary,
    debrief and the monthly P&L narrative were never counted and the daily
    alert could not fire for them. Every Claude call writes claude_audit_log
    (plan/thesis write both tables), so summing claude_audit_log alone counts
    each call exactly once.

    ST-28 (BLG-OPS-187, EPIC-05, v9.13): a query failure raises instead of
    returning a $0 total, so the caller reports an error rather than "no
    spend today".
    """
    if day is None:
        day = datetime.now(timezone.utc).date().isoformat()
    ensure_claude_audit_log_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    COALESCE(SUM(cost_usd), 0.0) AS total_cost,
                    COUNT(*) AS request_count
                FROM claude_audit_log
                WHERE generated_at >= (%s::date)::timestamp AT TIME ZONE 'UTC'
                  AND generated_at < ((%s::date) + 1)::timestamp AT TIME ZONE 'UTC'
            """, (day, day))
            row = cur.fetchone()
            return {
                "total_cost_usd": float(row["total_cost"]),
                "request_count": int(row["request_count"])
            }


# ---------------------------------------------------------------------------
# claude_audit_log — immutable audit trail for Claude API calls
# ---------------------------------------------------------------------------

@ensure_once
def ensure_claude_audit_log_table() -> None:
    """Create claude_audit_log table if it does not exist."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS claude_audit_log (
                    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    endpoint        TEXT NOT NULL,
                    model_id        TEXT NOT NULL,
                    prompt_version  TEXT NOT NULL,
                    input_tokens    INTEGER,
                    output_tokens   INTEGER,
                    cost_usd        NUMERIC(12, 8),
                    generated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "claude_audit_log")
        conn.commit()


@ensure_once
def ensure_claude_audit_log_compliance_check_column() -> None:
    """Add compliance_check_result to claude_audit_log (idempotent).

    ST-06 (EPIC-02, v8.9), §13 review Condition 9 (`decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`):
    the post-trade debrief's output-side prescriptive-language and numeric
    cross-check outcome must be part of what is logged to claude_audit_log,
    not just "generation succeeded" -- so a compliance failure remains
    auditable even when the fallback path silently protects the display.
    Nullable; all other existing callers pass None (no behaviour change).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS compliance_check_result TEXT"
            )
        conn.commit()


@ensure_once
def ensure_claude_audit_log_latency_column() -> None:
    """Add latency_ms to claude_audit_log (idempotent). ST-13 (BLG-OPS-161,
    EPIC-02, v9.5): claude_audit_log previously carried no latency column,
    so POST /ai/check-endpoint-anomalies's latency-anomaly check had no
    real-data source and ran against a simulated feed only
    (services/ai_endpoint_anomaly_service.py's `latency_data_source:
    "not_available_pending_BLG-OPS-161"`). Nullable; all pre-existing rows
    and any caller that does not yet pass latency_ms are unaffected."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS latency_ms INTEGER"
            )
        conn.commit()


@ensure_once
def ensure_claude_audit_log_prompt_hash_columns() -> None:
    """Add prompt_hash and response_length to claude_audit_log (idempotent).
    ST-06 (BLG-AI-08, EPIC-01, v9.11, DS-27): AI governance policy requires a
    prompt hash and the response length on every logged AI response.
    `prompt_hash` is the SHA-256 of the system prompt plus the user message,
    truncated to 16 hex characters (non-reversible, same form as
    gemini_audit_log.input_hash). `response_length` is the response text
    length in characters. Both nullable; earlier rows and callers that do
    not pass them are unaffected."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS prompt_hash VARCHAR(16)"
            )
            cur.execute(
                "ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS response_length INTEGER"
            )
        conn.commit()


def create_claude_audit_entry(
    endpoint: str,
    model_id: str,
    prompt_version: str,
    input_tokens: int | None = None,
    output_tokens: int | None = None,
    cost_usd: float | None = None,
    compliance_check_result: str | None = None,
    latency_ms: int | None = None,
    prompt_hash: str | None = None,
    response_length: int | None = None,
) -> str | None:
    """Insert one row into claude_audit_log. Non-blocking on failure.

    A model call that failed is logged with compliance_check_result =
    'model_call_failed' (ST-06, BLG-AI-08, v9.11). Returns the new row's id
    (ST-22, v9.13: a chat answer's `answer_id`), or None if the insert failed."""
    try:
        ensure_claude_audit_log_table()
        ensure_claude_audit_log_compliance_check_column()
        ensure_claude_audit_log_latency_column()
        ensure_claude_audit_log_prompt_hash_columns()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO claude_audit_log
                        (endpoint, model_id, prompt_version, input_tokens, output_tokens, cost_usd,
                         compliance_check_result, latency_ms, prompt_hash, response_length)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (endpoint, model_id, prompt_version, input_tokens, output_tokens, cost_usd,
                     compliance_check_result, latency_ms, prompt_hash, response_length),
                )
                row = cur.fetchone()
            conn.commit()
            return str(row["id"]) if row else None
    except Exception as e:
        # ST-16 (BLG-GOV-141, EPIC-04, v9.10): still non-blocking -- an audit
        # write must never fail the AI response -- but no longer silent. A
        # dropped row now leaves a warning naming the endpoint and model.
        logger.warning(
            "claude_audit_log insert failed for %s (model %s): %s", endpoint, model_id, e
        )
        return None


# ---------------------------------------------------------------------------
# ai_output_boundary_samples — §13.2 boundary-language compliance sampling
#
# ST-23 (BLG-AI-06, EPIC-05, v9.4): unlike gemini_audit_log above (which
# deliberately stores only hashes of prompt/response text) or claude_audit_log
# above (which stores no prompt/response representation at all, hash or
# text) -- both per claude_api_log_hygiene_policy.md's "never INFO in
# production" restriction on full prompt/response text -- this table stores
# the actual generated output TEXT -- required so
# scripts/run_ai_output_boundary_sample_audit.py
# can scan it for prescriptive/prediction-language drift. This is a
# deliberate, narrow exception to that policy's general text-avoidance
# principle, not a silent broadening of it -- see
# docs/ops/claude_api_log_hygiene_policy.md §2.4 for the exception's own
# governance (opt-in, sampling-rate-bounded, 90-day retention matching the
# gemini_audit_log precedent). Writing here is always gated by
# ai_output_sampling_service.maybe_sample_output() -- this module's own
# functions do not themselves enforce the opt-in/rate gate, the same
# division of responsibility as create_gemini_audit_entry() (unconditional
# writer) vs. its callers (which decide whether to call it at all).
# ---------------------------------------------------------------------------

@ensure_once
def ensure_ai_output_boundary_samples_table() -> None:
    """Create ai_output_boundary_samples table if it does not exist (ST-23)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS ai_output_boundary_samples (
                    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    feature        TEXT NOT NULL,
                    output_text    TEXT NOT NULL,
                    model_version  TEXT,
                    sampled_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "ai_output_boundary_samples")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_aobs_sampled_at ON ai_output_boundary_samples (sampled_at DESC)"
            )
        conn.commit()


def create_ai_output_boundary_sample(
    feature: str,
    output_text: str,
    model_version: str | None = None,
) -> None:
    """Insert one sampled AI output row. Non-blocking on failure -- same
    fail-safe convention as create_gemini_audit_entry/create_claude_audit_entry
    above: sampling instrumentation must never break the caller's actual
    AI-response request."""
    try:
        ensure_ai_output_boundary_samples_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO ai_output_boundary_samples (feature, output_text, model_version)
                       VALUES (%s, %s, %s)""",
                    (feature, output_text, model_version),
                )
            conn.commit()
    except Exception:
        pass


def get_ai_output_boundary_samples(limit: int = 10) -> list[dict]:
    """Return up to `limit` most recent sampled rows, newest first. Used by
    scripts/run_ai_output_boundary_sample_audit.py's real-sample consumer
    path (AC-03)."""
    try:
        ensure_ai_output_boundary_samples_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT feature, output_text, model_version, sampled_at
                       FROM ai_output_boundary_samples
                       ORDER BY sampled_at DESC
                       LIMIT %s""",
                    (limit,),
                )
                rows = cur.fetchall()
                return [dict(r) for r in rows]
    except Exception:
        return []


def purge_ai_output_boundary_samples_older_than_90_days() -> int:
    """Delete ai_output_boundary_samples rows older than 90 days. Returns
    rows deleted -- same 90-day retention window as
    purge_gemini_audit_log_older_than_90_days, per
    claude_api_log_hygiene_policy.md §2.4."""
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM ai_output_boundary_samples WHERE sampled_at < NOW() - INTERVAL '90 days'"
                )
                deleted = cur.rowcount
            conn.commit()
        return deleted
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# api_call_log — generic external-API call-count instrumentation
#
# ST-11 (BLG-OPS-17, EPIC-03, v9.3): reference instrumentation pattern for
# tracking external API call volume (distinct from claude_audit_log/
# gemini_audit_log above, which track LLM cost/tokens per call — this table
# tracks call *counts* for rate-limit/quota-sensitive external services with
# no per-call cost figure, e.g. Alpaca market data, the Research endpoint's
# upstream sources). Reused by ST-12 (research endpoint session reporting).
# ---------------------------------------------------------------------------

_api_call_log_ready = False


@db_pool.unshared
def ensure_api_call_log_table() -> None:
    """Create api_call_log table if it does not exist (ST-11, BLG-OPS-17).

    DS-36 (ST-31, v9.13): adds the nullable `feature` column, the trigger a
    provider call is attributed to (utils/api_attribution.py). Runs once per
    process; ALTER TABLE takes a lock even when the column exists."""
    global _api_call_log_ready
    if _api_call_log_ready:
        return
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS api_call_log (
                    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    service     TEXT NOT NULL,
                    endpoint    TEXT NOT NULL,
                    session_id  TEXT,
                    called_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    success     BOOLEAN NOT NULL,
                    feature     TEXT
                )
            """)
            enable_rls(cur, "api_call_log")
            cur.execute("ALTER TABLE api_call_log ADD COLUMN IF NOT EXISTS feature TEXT")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_acl_service_called_at ON api_call_log (service, called_at DESC)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_acl_session_id ON api_call_log (session_id)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_acl_called_at_feature ON api_call_log (called_at DESC, feature)"
            )
        conn.commit()
    _api_call_log_ready = True


def log_api_call(service: str, endpoint: str, session_id: str | None = None, success: bool = True) -> None:
    """Append one row to api_call_log. Non-blocking on failure (matches
    create_claude_audit_entry/create_gemini_audit_entry's fail-safe convention
    above — instrumentation must never break the caller's actual request)."""
    try:
        ensure_api_call_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO api_call_log (service, endpoint, session_id, success)
                       VALUES (%s, %s, %s, %s)""",
                    (service, endpoint, session_id, success),
                )
            conn.commit()
    except Exception:
        pass


def log_api_calls(rows: list) -> None:
    """Insert attributed provider calls in one statement (ST-31, DS-36).

    rows: [(service, endpoint, feature, success, called_at)]. Raises on
    failure; utils/api_attribution.flush() catches it and drops the batch."""
    if not rows:
        return
    from psycopg2.extras import execute_values

    ensure_api_call_log_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            execute_values(
                cur,
                "INSERT INTO api_call_log (service, endpoint, feature, success, called_at) VALUES %s",
                rows,
            )
        conn.commit()


def get_api_call_attribution(services: tuple, window: str = "weekly") -> list:
    """Per-(feature, service) call counts for `services` over `window`
    ("daily" = today UTC, "weekly" = last 7 days). ST-31, DS-36.

    Raises on a query failure: an empty report would read as "no calls"."""
    since_clause = "CURRENT_DATE" if window == "daily" else "NOW() - INTERVAL '7 days'"
    ensure_api_call_log_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"""
                SELECT
                    COALESCE(feature, 'unattributed') AS feature,
                    service,
                    COUNT(*) AS total_calls,
                    COUNT(*) FILTER (WHERE NOT success) AS failure_count
                FROM api_call_log
                WHERE service = ANY(%s) AND called_at >= {since_clause}
                GROUP BY 1, 2
                """,
                (list(services),),
            )
            return [dict(r) for r in cur.fetchall()]


def get_yahoo_token_results(hours: int = 30, conn=None) -> dict:
    """Yahoo session-token requests ("getcrumb") in the last `hours`: the
    latest success (`last_ok`) and the times of the failures after it
    (`refusals`, oldest first, at most 500), as UTC datetimes
    (ST-20, BLG-OPS-226, v9.20). utils/yahoo_info reads it so its token
    back-off survives a restart (Render's free instance sleeps when idle).

    It runs on a request thread, so it uses its own connection with a 3 s
    connect timeout, a 5 s TCP timeout and a 2 s statement timeout, never the shared
    connection of exit_transaction(). `conn` is for tests. Raises on any
    failure; the caller then sends lookups as before."""
    own = conn is None
    if own:
        # connect_timeout bounds connecting; tcp_user_timeout and keepalives
        # bound a socket that stalls after it (statement_timeout is enforced
        # by the server, so it cannot end a stalled connection).
        conn = psycopg2.connect(
            _clean_db_url(DATABASE_URL), cursor_factory=RealDictCursor, connect_timeout=3,
            tcp_user_timeout=5000, keepalives=1, keepalives_idle=2, keepalives_interval=1, keepalives_count=2,
        )
    try:
        with conn.cursor() as cur:
            cur.execute("SET LOCAL statement_timeout = '2s'")
            cur.execute(
                """
                WITH t AS (
                    SELECT called_at, success
                    FROM api_call_log
                    WHERE service = 'yahoo'
                      AND endpoint = '/v1/test/getcrumb'
                      AND called_at >= NOW() - make_interval(hours => %s)
                ), ok AS (
                    SELECT MAX(called_at) AS last_ok FROM t WHERE success
                )
                SELECT ok.last_ok,
                       COALESCE((
                           SELECT array_agg(called_at ORDER BY called_at)
                           FROM (
                               SELECT t.called_at FROM t
                               WHERE NOT t.success AND (ok.last_ok IS NULL OR t.called_at > ok.last_ok)
                               ORDER BY t.called_at DESC
                               LIMIT 500
                           ) latest
                       ), ARRAY[]::timestamptz[]) AS refusals
                FROM ok
                """,
                (int(hours),),
            )
            row = cur.fetchone()
        conn.rollback()  # read-only: end the transaction (and SET LOCAL) cleanly
        return {"last_ok": row["last_ok"], "refusals": list(row["refusals"] or [])}
    finally:
        if own:
            conn.close()


def get_api_call_report(service: str, window: str = "daily") -> dict:
    """Aggregate api_call_log call counts for `service` over `window`
    ("daily" = today UTC, "weekly" = last 7 days). ST-11.
    """
    since_clause = "CURRENT_DATE" if window == "daily" else "NOW() - INTERVAL '7 days'"
    try:
        ensure_api_call_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""
                    SELECT
                        COUNT(*) AS total_calls,
                        COUNT(*) FILTER (WHERE success) AS success_count,
                        COUNT(*) FILTER (WHERE NOT success) AS failure_count
                    FROM api_call_log
                    WHERE service = %s AND called_at >= {since_clause}
                    """,
                    (service,),
                )
                row = cur.fetchone()
                return {
                    "service": service,
                    "window": window,
                    "total_calls": int(row["total_calls"]),
                    "success_count": int(row["success_count"]),
                    "failure_count": int(row["failure_count"]),
                }
    except Exception:
        return {"service": service, "window": window, "total_calls": 0, "success_count": 0, "failure_count": 0}


def purge_api_call_log_older_than_90_days() -> int:
    """Delete api_call_log rows older than 90 days. Returns rows deleted.
    ST-07 (BLG-OPS-154, EPIC-02, v9.5) — mirrors purge_claude_audit_log_older_than_730_days()'s
    fail-safe shape. Retention window rationale:
    docs/ops/ai_audit_log_retention_policy.md §api_call_log — 90 days matches
    gemini_audit_log's window; api_call_log is short-lived rate-limit/quota
    instrumentation (call counts only, no cost/compliance value), not a
    long-range audit trail like claude_audit_log."""
    try:
        ensure_api_call_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM api_call_log WHERE called_at < NOW() - INTERVAL '90 days'"
                )
                deleted = cur.rowcount
            conn.commit()
        return deleted
    except Exception:
        return 0


def count_api_call_log_older_than_90_days() -> int:
    """Read-only count of api_call_log rows past the 90-day retention
    window, independent of purge_api_call_log_older_than_90_days()'s DELETE
    -- used to detect a silently-broken purge (BLG-OPS-153 sub-item 3, ST-06):
    if this is > 0 immediately after a purge run reported 0 rows deleted,
    the purge itself is malfunctioning, not merely "nothing to delete"."""
    try:
        ensure_api_call_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS c FROM api_call_log WHERE called_at < NOW() - INTERVAL '90 days'"
                )
                return int(cur.fetchone()["c"])
    except Exception:
        return 0


def count_gemini_audit_log_older_than_90_days() -> int:
    """Read-only count of gemini_audit_log rows past its 90-day retention
    window -- silent-purge-failure counterpart to count_api_call_log_older_than_90_days()
    / count_claude_audit_log_older_than_730_days() (BLG-OPS-153 sub-item 3, ST-06)."""
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS c FROM gemini_audit_log WHERE generated_at < NOW() - INTERVAL '90 days'"
                )
                return int(cur.fetchone()["c"])
    except Exception:
        return 0


def count_ai_output_boundary_samples_older_than_90_days() -> int:
    """Read-only count of ai_output_boundary_samples rows past the 90-day
    retention window -- silent-purge-failure counterpart to
    purge_ai_output_boundary_samples_older_than_90_days() (ST-75, BLG-OPS-247).
    The table is created by the first sample, so a missing table counts as 0."""
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS c FROM ai_output_boundary_samples WHERE sampled_at < NOW() - INTERVAL '90 days'"
                )
                return int(cur.fetchone()["c"])
    except Exception:
        return 0


def count_claude_audit_log_older_than_730_days() -> int:
    """Read-only count of claude_audit_log rows past its 730-day retention
    window -- silent-purge-failure counterpart to
    purge_claude_audit_log_older_than_730_days() (BLG-OPS-153 sub-item 3, ST-06):
    if this is > 0 immediately after a purge run reported 0 rows deleted,
    the purge itself is malfunctioning (e.g. a permissions issue that blocks
    DELETE but not SELECT), not merely "nothing to delete"."""
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS c FROM claude_audit_log WHERE generated_at < NOW() - INTERVAL '730 days'"
                )
                return int(cur.fetchone()["c"])
    except Exception:
        return 0


def get_api_session_report(service: str, anomaly_multiplier: float = 2.0) -> dict:
    """Per-session call counts for `service` over the last 7 days, with an
    overall baseline (mean calls/session, reported for context) and sessions
    flagged as anomalous when their call count exceeds `anomaly_multiplier` ×
    a **leave-one-out** baseline (mean of all *other* sessions) — ST-08
    (BLG-OPS-155, EPIC-02, v9.5) fix. The original per-session anomaly
    decision compared each session against the mean of *all* sessions
    including itself, so a genuinely anomalous session inflated the very
    baseline used to judge it (worst case: 2 sessions [1, 100] -> self-
    inclusive baseline 50.5, threshold 101.0, the 100-call session never
    fires). Leave-one-out for that same case: baseline 1.0 (the other
    session alone), threshold 2.0, 100 correctly fires. `baseline_calls_per_session`
    (top-level, still self-inclusive) is retained as a descriptive summary
    stat only — it no longer drives any anomaly decision. ST-12
    (BLG-OPS-20, EPIC-03, v9.3) — reuses ST-11's api_call_log rather than a
    separate logging mechanism (RISK-03). `anomaly_multiplier` default (2.0)
    matches sprint_backlog.md's documented ">2x baseline" threshold — see
    ANOMALY_MULTIPLIER in routers/cost_monitoring.py for the single
    configurable constant this default is sourced from.
    """
    try:
        ensure_api_call_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT session_id, COUNT(*) AS call_count
                    FROM api_call_log
                    WHERE service = %s AND called_at >= NOW() - INTERVAL '7 days'
                      AND session_id IS NOT NULL
                    GROUP BY session_id
                    ORDER BY call_count DESC
                    """,
                    (service,),
                )
                sessions = cur.fetchall()
                counts = [int(s["call_count"]) for s in sessions]
                n = len(counts)
                total = sum(counts)
                overall_baseline = (total / n) if n else 0.0

                session_rows = []
                for s in sessions:
                    c = int(s["call_count"])
                    leave_one_out_baseline = ((total - c) / (n - 1)) if n > 1 else 0.0
                    threshold = leave_one_out_baseline * anomaly_multiplier
                    session_rows.append({
                        "session_id": s["session_id"],
                        "call_count": c,
                        "anomalous": leave_one_out_baseline > 0 and c > threshold,
                    })

                return {
                    "service": service,
                    "period_days": 7,
                    "session_count": n,
                    "baseline_calls_per_session": round(overall_baseline, 2),
                    "anomaly_multiplier": anomaly_multiplier,
                    "sessions": session_rows,
                }
    except Exception:
        return {
            "service": service, "period_days": 7, "session_count": 0,
            "baseline_calls_per_session": 0.0, "anomaly_multiplier": anomaly_multiplier, "sessions": [],
        }


def get_monthly_claude_cost_by_feature() -> list[dict]:
    """Per-feature (endpoint-tagged) breakdown of the current calendar
    month's Claude API spend from claude_audit_log. ST-14 (BLG-OPS-96,
    EPIC-03, v9.3) — extends get_monthly_claude_cost() (single total above)
    with a GROUP BY endpoint breakdown. Feature tag taxonomy (the `endpoint`
    column's values): see docs/specs/api_contracts/ai_endpoints.md
    #GET /ai/monthly-cost-by-feature.
    """
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        endpoint,
                        COALESCE(SUM(cost_usd), 0.0) AS total_cost,
                        COUNT(*) AS request_count
                    FROM claude_audit_log
                    WHERE generated_at >= date_trunc('month', NOW())
                    GROUP BY endpoint
                    ORDER BY total_cost DESC
                """)
                rows = cur.fetchall()
                return [
                    {
                        "endpoint": r["endpoint"],
                        "total_cost_usd": float(r["total_cost"]),
                        "request_count": int(r["request_count"]),
                    }
                    for r in rows
                ]
    except Exception:
        return []


def get_claude_endpoint_cost_windows(recent_hours: int = 24, baseline_days: int = 7) -> list[dict]:
    """Per-endpoint recent-window vs baseline-window average cost-per-request
    from `claude_audit_log`, for the AI endpoint cost anomaly check (ST-09,
    BLG-OPS-151, EPIC-03, v9.4).

    `recent_window`: mean `cost_usd` over the last `recent_hours` hours.
    `baseline_window`: mean `cost_usd` over the `baseline_days` days
    immediately preceding the recent window (i.e. excludes it — a spike in
    the recent window must not inflate its own baseline).

    Feeds `services/ai_endpoint_anomaly_service.check_cost_anomaly`. Real
    (non-simulated) cost data source — `claude_audit_log.endpoint` already
    tags which of the 6 AI-invoking endpoints produced each row (see
    docs/ops/ai_feature_cost_trend_2026_q3.md §3). There is no equivalent
    real-data source for latency: `claude_audit_log` carries no latency
    column (confirmed — schema has no `latency_ms` field), so no
    `get_claude_endpoint_latency_windows()` counterpart exists yet; adding
    one is a data-model change, filed as BLG-OPS-161, and out of scope for
    this wiring story per RISK-03.
    """
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        endpoint,
                        COALESCE(AVG(cost_usd) FILTER (
                            WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                        ), 0.0) AS recent_avg_cost,
                        COUNT(*) FILTER (
                            WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                        ) AS recent_count,
                        COALESCE(AVG(cost_usd) FILTER (
                            WHERE generated_at < NOW() - (%(recent_hours)s || ' hours')::interval
                              AND generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                    - (%(baseline_days)s || ' days')::interval
                        ), 0.0) AS baseline_avg_cost,
                        COUNT(*) FILTER (
                            WHERE generated_at < NOW() - (%(recent_hours)s || ' hours')::interval
                              AND generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                    - (%(baseline_days)s || ' days')::interval
                        ) AS baseline_count
                    FROM claude_audit_log
                    WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                - (%(baseline_days)s || ' days')::interval
                    GROUP BY endpoint
                    ORDER BY endpoint
                    """,
                    {"recent_hours": recent_hours, "baseline_days": baseline_days},
                )
                rows = cur.fetchall()
                return [
                    {
                        "endpoint": r["endpoint"],
                        "recent_avg_cost_usd": float(r["recent_avg_cost"]),
                        "recent_count": int(r["recent_count"]),
                        "baseline_avg_cost_usd": float(r["baseline_avg_cost"]),
                        "baseline_count": int(r["baseline_count"]),
                    }
                    for r in rows
                ]
    except Exception:
        return []


def get_claude_spend_between_by_feature(start_date: str, end_date: str | None = None) -> list[dict]:
    """Per-feature (endpoint-tagged) Claude API spend for [start_date, end_date)
    -- or [start_date, NOW()) when end_date is None. Combines
    get_claude_spend_between()'s date-window bucketing with
    get_monthly_claude_cost_by_feature()'s per-feature GROUP BY (ST-06 sub-item
    2, BLG-OPS-153, EPIC-02, v9.5) -- backs get_ai_spend_trend_by_feature()'s
    per-cycle, per-feature breakdown."""
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                if end_date is not None:
                    cur.execute(
                        """
                        SELECT endpoint, COALESCE(SUM(cost_usd), 0.0) AS total_cost
                        FROM claude_audit_log
                        WHERE generated_at >= %s AND generated_at < %s
                        GROUP BY endpoint
                        ORDER BY total_cost DESC
                        """,
                        (start_date, end_date),
                    )
                else:
                    cur.execute(
                        """
                        SELECT endpoint, COALESCE(SUM(cost_usd), 0.0) AS total_cost
                        FROM claude_audit_log
                        WHERE generated_at >= %s
                        GROUP BY endpoint
                        ORDER BY total_cost DESC
                        """,
                        (start_date,),
                    )
                rows = cur.fetchall()
                return [
                    {"endpoint": r["endpoint"], "spend_usd": round(float(r["total_cost"]), 2)}
                    for r in rows
                ]
    except Exception:
        return []


def get_claude_endpoint_latency_windows(recent_hours: int = 24, baseline_days: int = 7) -> list[dict]:
    """Per-endpoint recent-window vs baseline-window p95 latency from
    `claude_audit_log.latency_ms`, for the AI endpoint latency anomaly check
    (ST-13, BLG-OPS-161, EPIC-02, v9.5) -- the real-data counterpart
    get_claude_endpoint_cost_windows()'s docstring flagged as missing.

    Same recent/baseline window shape as get_claude_endpoint_cost_windows()
    (recent window excludes the baseline window -- a spike must not inflate
    its own baseline). Uses PostgreSQL's `percentile_cont` for a true p95
    rather than an average, matching how latency is actually reported
    everywhere else in this codebase (e.g. api_performance_baseline.md).
    Only rows with a non-null `latency_ms` contribute -- older rows written
    before this column existed are silently excluded, not treated as 0ms.
    """
    try:
        ensure_claude_audit_log_table()
        ensure_claude_audit_log_latency_column()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT
                        endpoint,
                        COALESCE(
                            percentile_cont(0.95) WITHIN GROUP (ORDER BY latency_ms) FILTER (
                                WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                  AND latency_ms IS NOT NULL
                            ), 0.0
                        ) AS recent_p95_latency,
                        COUNT(*) FILTER (
                            WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                              AND latency_ms IS NOT NULL
                        ) AS recent_count,
                        COALESCE(
                            percentile_cont(0.95) WITHIN GROUP (ORDER BY latency_ms) FILTER (
                                WHERE generated_at < NOW() - (%(recent_hours)s || ' hours')::interval
                                  AND generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                        - (%(baseline_days)s || ' days')::interval
                                  AND latency_ms IS NOT NULL
                            ), 0.0
                        ) AS baseline_p95_latency,
                        COUNT(*) FILTER (
                            WHERE generated_at < NOW() - (%(recent_hours)s || ' hours')::interval
                              AND generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                    - (%(baseline_days)s || ' days')::interval
                              AND latency_ms IS NOT NULL
                        ) AS baseline_count
                    FROM claude_audit_log
                    WHERE generated_at >= NOW() - (%(recent_hours)s || ' hours')::interval
                                - (%(baseline_days)s || ' days')::interval
                    GROUP BY endpoint
                    ORDER BY endpoint
                    """,
                    {"recent_hours": recent_hours, "baseline_days": baseline_days},
                )
                rows = cur.fetchall()
                return [
                    {
                        "endpoint": r["endpoint"],
                        "recent_p95_latency_ms": float(r["recent_p95_latency"]),
                        "recent_count": int(r["recent_count"]),
                        "baseline_p95_latency_ms": float(r["baseline_p95_latency"]),
                        "baseline_count": int(r["baseline_count"]),
                    }
                    for r in rows
                ]
    except Exception:
        return []


def purge_claude_audit_log_older_than_730_days() -> int:
    """Delete claude_audit_log rows older than 730 days (24 months). Returns
    rows deleted. ST-13 (BLG-OPS-94, EPIC-03, v9.3) — mirrors
    purge_gemini_audit_log_older_than_90_days()'s existing fail-safe shape.
    Retention window rationale: docs/ops/ai_audit_log_retention_policy.md.
    """
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM claude_audit_log WHERE generated_at < NOW() - INTERVAL '730 days'"
                )
                deleted = cur.rowcount
            conn.commit()
        return deleted
    except Exception:
        return 0


def query_claude_audit_log(
    limit: int = 50,
    endpoint: str = None,
    date_from: str = None,
    date_to: str = None,
) -> list[dict]:
    """Return the most recent rows from claude_audit_log, newest first.

    ST-11 (BLG-BE-51, v7.0): optional server-side filters — `endpoint` (exact
    match) and `date_from`/`date_to` (inclusive, YYYY-MM-DD, applied to
    `generated_at`) — independently or combined. Existing unfiltered callers
    are unaffected (all three params default to None).
    """
    try:
        ensure_claude_audit_log_table()
        where_clauses = []
        params: list = []
        if endpoint is not None:
            where_clauses.append("endpoint = %s")
            params.append(endpoint)
        if date_from is not None:
            where_clauses.append("generated_at >= %s")
            params.append(date_from)
        if date_to is not None:
            where_clauses.append("generated_at < (%s::date + INTERVAL '1 day')")
            params.append(date_to)
        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
        params.append(limit)

        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    f"""
                    SELECT id, endpoint, model_id, prompt_version,
                           input_tokens, output_tokens, cost_usd, generated_at
                    FROM claude_audit_log
                    {where_sql}
                    ORDER BY generated_at DESC
                    LIMIT %s
                    """,
                    tuple(params),
                )
                rows = cur.fetchall()
                return [
                    {
                        "id": str(r["id"]),
                        "endpoint": r["endpoint"],
                        "model_id": r["model_id"],
                        "prompt_version": r["prompt_version"],
                        "input_tokens": r["input_tokens"],
                        "output_tokens": r["output_tokens"],
                        "cost_usd": float(r["cost_usd"]) if r["cost_usd"] is not None else None,
                        "generated_at": r["generated_at"].isoformat() if r["generated_at"] else None,
                    }
                    for r in rows
                ]
    except Exception:
        return []


# ---------------------------------------------------------------------------
# trade_debriefs — AI-generated post-trade debrief per closed trade (ST-06,
# EPIC-02, v8.9, BLG-FEAT-90). One row per trade_history_id (regeneration
# overwrites the prior row -- a debrief is a current-best-effort artefact,
# not an append-only log; the generation call itself is separately and
# immutably logged to claude_audit_log per §13 review Condition 5/9).
# ---------------------------------------------------------------------------

@ensure_once
def ensure_trade_debriefs_table() -> None:
    """Create trade_debriefs table if it does not exist (idempotent).

    Spec: docs/specs/data_model.md#DS-16
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS trade_debriefs (
                    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    trade_history_id        UUID NOT NULL UNIQUE REFERENCES trade_history(id) ON DELETE CASCADE,
                    portfolio_id            UUID NOT NULL,
                    summary_text            TEXT NOT NULL,
                    focus_area_text         TEXT,
                    focus_area_omitted_reason TEXT,
                    model_version           TEXT NOT NULL,
                    prompt_version          TEXT NOT NULL,
                    generation_status       TEXT NOT NULL DEFAULT 'ok',
                    generated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "trade_debriefs")
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_trade_debriefs_portfolio ON trade_debriefs(portfolio_id)"
            )
        conn.commit()


def create_trade_debrief(trade_history_id: str, portfolio_id: str, data: dict) -> dict:
    """Insert or overwrite the debrief for a trade (on-demand regeneration overwrites)."""
    ensure_trade_debriefs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO trade_debriefs
                    (trade_history_id, portfolio_id, summary_text, focus_area_text,
                     focus_area_omitted_reason, model_version, prompt_version, generation_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (trade_history_id) DO UPDATE SET
                    summary_text = EXCLUDED.summary_text,
                    focus_area_text = EXCLUDED.focus_area_text,
                    focus_area_omitted_reason = EXCLUDED.focus_area_omitted_reason,
                    model_version = EXCLUDED.model_version,
                    prompt_version = EXCLUDED.prompt_version,
                    generation_status = EXCLUDED.generation_status,
                    generated_at = NOW()
                RETURNING *
                """,
                (
                    trade_history_id,
                    portfolio_id,
                    data["summary_text"],
                    data.get("focus_area_text"),
                    data.get("focus_area_omitted_reason"),
                    data["model_version"],
                    data["prompt_version"],
                    data.get("generation_status", "ok"),
                ),
            )
            row = cur.fetchone()
        conn.commit()
    return dict(row)


def get_trade_debrief_by_trade_id(trade_history_id: str) -> Optional[Dict]:
    """Fetch the existing debrief for a trade, or None if not yet generated."""
    ensure_trade_debriefs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM trade_debriefs WHERE trade_history_id = %s",
                (trade_history_id,),
            )
            row = cur.fetchone()
            return dict(row) if row else None


# ---------------------------------------------------------------------------
# monthly_pnl_narratives — the stored AI summary for one tax year's Monthly
# P&L range (ST-25, EPIC-04, v9.11, BLG-FEAT-59; data_model.md DS-30). One row
# per (portfolio, tax year), overwritten on each generation. input_hash is a
# hash of the exact figures the summary was written from: a row is only
# returned when it matches the current figures, so a restatement makes the
# stored text unreachable instead of showing a summary of superseded figures.
# Its own table, deliberately not monthly_pnl_snapshots (§13 Condition 5:
# the narrative never enters the financial record).
# ---------------------------------------------------------------------------

@ensure_once
def ensure_monthly_pnl_narratives_table() -> None:
    """Create monthly_pnl_narratives if it does not exist (idempotent).

    Spec: docs/specs/data_model.md#DS-30
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS monthly_pnl_narratives (
                    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id            UUID NOT NULL,
                    tax_year                INTEGER NOT NULL,
                    input_hash              VARCHAR(64) NOT NULL,
                    narrative_text          TEXT NOT NULL,
                    source                  VARCHAR(10) NOT NULL,
                    compliance_check_result TEXT,
                    model_version           TEXT NOT NULL,
                    prompt_version          TEXT NOT NULL,
                    generated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    CONSTRAINT uq_monthly_pnl_narratives_year UNIQUE (portfolio_id, tax_year),
                    CONSTRAINT ck_monthly_pnl_narratives_source CHECK (source IN ('ai', 'fallback'))
                )
            """)
            enable_rls(cur, "monthly_pnl_narratives")
        conn.commit()


def get_monthly_pnl_narrative(portfolio_id: str, tax_year: int, input_hash: str) -> Optional[Dict]:
    """The stored narrative for this tax year, only if it was written from the
    same figures (input_hash match); otherwise None."""
    ensure_monthly_pnl_narratives_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM monthly_pnl_narratives "
                "WHERE portfolio_id = %s AND tax_year = %s AND input_hash = %s",
                (portfolio_id, tax_year, input_hash),
            )
            row = cur.fetchone()
            return dict(row) if row else None


def upsert_monthly_pnl_narrative(portfolio_id: str, tax_year: int, data: dict) -> dict:
    """Insert or overwrite the narrative for a tax year (regeneration overwrites)."""
    ensure_monthly_pnl_narratives_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO monthly_pnl_narratives
                    (portfolio_id, tax_year, input_hash, narrative_text, source,
                     compliance_check_result, model_version, prompt_version)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (portfolio_id, tax_year) DO UPDATE SET
                    input_hash = EXCLUDED.input_hash,
                    narrative_text = EXCLUDED.narrative_text,
                    source = EXCLUDED.source,
                    compliance_check_result = EXCLUDED.compliance_check_result,
                    model_version = EXCLUDED.model_version,
                    prompt_version = EXCLUDED.prompt_version,
                    generated_at = NOW()
                RETURNING *
                """,
                (
                    portfolio_id,
                    tax_year,
                    data["input_hash"],
                    data["narrative_text"],
                    data["source"],
                    data.get("compliance_check_result"),
                    data["model_version"],
                    data["prompt_version"],
                ),
            )
            row = cur.fetchone()
        conn.commit()
    return dict(row)


def count_monthly_pnl_narrative_generations(date_from=None, date_to=None) -> Dict:
    """Usage count for the AI monthly P&L narrative (ST-26, EPIC-04, v9.11,
    BLG-SPEC-174; metrics_definitions.md § AI Monthly P&L Narrative Usage).

    Counts generations, not model calls: one claude_audit_log row per
    completed request, the one with the terminal result ('pass',
    'pass_on_regenerate' or 'fail_fallback:...'). Same rule as
    monthly_pnl_narrative_service.is_generation_row(). date_from is
    inclusive, date_to exclusive (dates or timestamps, UTC); None means open.

    Returns {"generations": int, "ai": int, "fallback": int}.
    """
    ensure_claude_audit_log_table()
    ensure_claude_audit_log_compliance_check_column()
    sql = (
        "SELECT COUNT(*) AS generations, "
        "COUNT(*) FILTER (WHERE compliance_check_result IN ('pass', 'pass_on_regenerate')) AS ai, "
        "COUNT(*) FILTER (WHERE compliance_check_result LIKE 'fail\\_fallback:%%') AS fallback "
        "FROM claude_audit_log "
        "WHERE endpoint = 'POST /reports/monthly-pnl/narrative' "
        "AND (compliance_check_result IN ('pass', 'pass_on_regenerate') "
        "OR compliance_check_result LIKE 'fail\\_fallback:%%')"
    )
    params = []
    if date_from is not None:
        sql += " AND generated_at >= %s"
        params.append(date_from)
    if date_to is not None:
        sql += " AND generated_at < %s"
        params.append(date_to)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
            row = cur.fetchone()
    return {
        "generations": int(row["generations"]) if row else 0,
        "ai": int(row["ai"]) if row else 0,
        "fallback": int(row["fallback"]) if row else 0,
    }


# ---------------------------------------------------------------------------
# chat_answer_ratings — useful / not-useful rating per AI chat answer
# (ST-22, EPIC-03, v9.13, BLG-FE-208; data_model.md DS-35)
# ---------------------------------------------------------------------------

CHAT_ANSWER_RATINGS = ("useful", "not_useful")


@ensure_once
def ensure_fx_rate_last_good_table() -> None:
    """DS-37 Up Migration, idempotent. One row per currency pair: the last
    successfully fetched rate and when it was fetched (ST-04, BLG-BE-194)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS fx_rate_last_good (
                    pair       VARCHAR(10) PRIMARY KEY,
                    rate       NUMERIC(12, 6) NOT NULL,
                    fetched_at TIMESTAMPTZ NOT NULL,
                    CONSTRAINT ck_fx_rate_last_good_rate CHECK (rate > 0)
                )
            """)
            enable_rls(cur, "fx_rate_last_good")
        conn.commit()


def upsert_last_good_fx_rate(pair: str, rate: float, fetched_at) -> None:
    """Store the latest successfully fetched rate for `pair`, replacing the previous one."""
    ensure_fx_rate_last_good_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO fx_rate_last_good (pair, rate, fetched_at)
                VALUES (%s, %s, %s)
                ON CONFLICT (pair) DO UPDATE SET
                    rate = EXCLUDED.rate,
                    fetched_at = EXCLUDED.fetched_at
            """, (pair, rate, fetched_at))
        conn.commit()


def get_last_good_fx_rate(pair: str) -> Optional[Dict]:
    """{"rate", "fetched_at"} for `pair`, or None if no rate has been stored."""
    ensure_fx_rate_last_good_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT rate, fetched_at FROM fx_rate_last_good WHERE pair = %s",
                (pair,),
            )
            row = cur.fetchone()
    if not row:
        return None
    return {"rate": float(row["rate"]), "fetched_at": row["fetched_at"]}


@ensure_once
def ensure_nightly_job_runs_table() -> None:
    """DS-48 Up Migration, idempotent. One row per nightly job: its last run
    (ST-13, BLG-OPS-239), so GET /health/scheduler survives a restart."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS nightly_job_runs (
                    job_name     TEXT PRIMARY KEY,
                    last_run_utc TIMESTAMPTZ NOT NULL,
                    last_status  TEXT NOT NULL,
                    last_error   TEXT,
                    detail       JSONB
                )
            """)
            enable_rls(cur, "nightly_job_runs")
        conn.commit()


def save_nightly_job_run(job_name: str, last_run_utc: datetime, last_status: str,
                         last_error: Optional[str], detail_json: Optional[str]) -> None:
    """Store a nightly job's last run. An older run never replaces a newer one.
    Raises on failure; health_service.record_nightly_job handles it."""
    ensure_nightly_job_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO nightly_job_runs AS stored
                    (job_name, last_run_utc, last_status, last_error, detail)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (job_name) DO UPDATE SET
                    last_run_utc = EXCLUDED.last_run_utc,
                    last_status  = EXCLUDED.last_status,
                    last_error   = EXCLUDED.last_error,
                    detail       = EXCLUDED.detail
                WHERE stored.last_run_utc <= EXCLUDED.last_run_utc
            """, (job_name, last_run_utc, last_status, last_error, detail_json))
        conn.commit()


def get_nightly_job_runs() -> List[Dict]:
    """Every nightly job's stored last run. Raises on failure."""
    ensure_nightly_job_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT job_name, last_run_utc, last_status, last_error, detail FROM nightly_job_runs")
            return [dict(r) for r in cur.fetchall()]


@ensure_once
def ensure_us_earnings_calendar_table() -> None:
    """DS-50 Up Migration, idempotent. One row: the last Alpha Vantage earnings
    calendar and when a call was last tried (ST-12, BLG-OPS-238)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS us_earnings_calendar (
                    id              SMALLINT PRIMARY KEY DEFAULT 1 CHECK (id = 1),
                    last_attempt_at TIMESTAMPTZ NOT NULL,
                    fetched_at      TIMESTAMPTZ,
                    dates           JSONB NOT NULL DEFAULT '{}'
                )
            """)
            enable_rls(cur, "us_earnings_calendar")
        conn.commit()


def get_us_earnings_calendar() -> Optional[Dict]:
    """{fetched_at, dates}, or None before the first attempt. Raises on failure."""
    ensure_us_earnings_calendar_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT fetched_at, dates FROM us_earnings_calendar WHERE id = 1")
            row = cur.fetchone()
            return dict(row) if row else None


def claim_us_earnings_calendar_attempt(min_seconds: int) -> bool:
    """True for the one caller allowed to call the provider now: no attempt was
    made in the last `min_seconds`. One statement, so two callers cannot both win."""
    ensure_us_earnings_calendar_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO us_earnings_calendar AS stored (id, last_attempt_at)
                VALUES (1, NOW())
                ON CONFLICT (id) DO UPDATE SET last_attempt_at = NOW()
                WHERE stored.last_attempt_at <= NOW() - make_interval(secs => %s)
                RETURNING id
            """, (min_seconds,))
            claimed = cur.fetchone() is not None
        conn.commit()
    return claimed


def save_us_earnings_calendar(dates: Dict) -> None:
    """Replace the stored calendar. claim_us_earnings_calendar_attempt made the row."""
    import json as _json
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE us_earnings_calendar SET fetched_at = NOW(), dates = %s WHERE id = 1",
                        (_json.dumps(dates),))
        conn.commit()


# ---------------------------------------------------------------------------
# momentum_signal_runs — completion marker for each momentum signal run
# (ST-30/ST-32, EPIC-05, v9.15, BLG-OPS-190/BLG-OPS-192; data_model.md DS-39)
# ---------------------------------------------------------------------------

@ensure_once
def ensure_momentum_signal_runs_table() -> None:
    """DS-39 Up Migration, idempotent. One row per completed momentum signal
    run: its date, completion time and the tickers it ranked (possibly none)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS momentum_signal_runs (
                    id             SERIAL PRIMARY KEY,
                    portfolio_id   UUID NOT NULL,
                    run_date       DATE NOT NULL,
                    completed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    tickers_ranked JSONB NOT NULL DEFAULT '[]',
                    ranked_count   INTEGER NOT NULL DEFAULT 0,
                    CONSTRAINT ck_momentum_signal_runs_count CHECK (ranked_count >= 0)
                )
            """)
            # BLG-BE-251: the month-end this run's ranking was used to evaluate.
            cur.execute("""
                ALTER TABLE momentum_signal_runs
                ADD COLUMN IF NOT EXISTS evaluated_month_end DATE
            """)
            # ST-41 (BLG-BE-261, v9.22): the markets whose regime the run measured
            # (NULL on older rows: both), and the market evaluated_month_end was
            # evaluated for (NULL on older rows: all), one evaluation for each.
            cur.execute("""
                ALTER TABLE momentum_signal_runs
                ADD COLUMN IF NOT EXISTS markets_measured TEXT[],
                ADD COLUMN IF NOT EXISTS evaluated_market VARCHAR(10)
            """)
            cur.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS uq_momentum_signal_runs_month_end_market
                ON momentum_signal_runs (portfolio_id, evaluated_month_end, (COALESCE(evaluated_market, '')))
            """)
            cur.execute("DROP INDEX IF EXISTS uq_momentum_signal_runs_month_end")
            enable_rls(cur, "momentum_signal_runs")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_momentum_signal_runs_portfolio_date
                ON momentum_signal_runs (portfolio_id, run_date DESC, completed_at DESC)
            """)
        conn.commit()


def record_momentum_signal_run(portfolio_id: str, run_date: str, tickers_ranked: List[str],
                               markets_measured: List[str]) -> None:
    """Record that a momentum signal run for `run_date` completed, with the
    tickers it ranked and the markets whose regime it measured. No tickers is a
    valid ranking for a measured market and says nothing about the others."""
    import json as _json
    ensure_momentum_signal_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO momentum_signal_runs
                    (portfolio_id, run_date, tickers_ranked, ranked_count, markets_measured)
                VALUES (%s, %s, %s, %s, %s)
            """, (portfolio_id, run_date, _json.dumps(list(tickers_ranked)), len(tickers_ranked),
                  list(markets_measured)))
        conn.commit()


def is_month_end_evaluated(portfolio_id: str, month_end: str, market: str) -> bool:
    """True once the month-end job has evaluated `month_end` for `market`
    (BLG-BE-251, BLG-BE-261)."""
    ensure_momentum_signal_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 1 FROM momentum_signal_runs
                WHERE portfolio_id = %s AND evaluated_month_end = %s
                  AND (evaluated_market IS NULL OR evaluated_market = %s)
            """, (portfolio_id, month_end, market))
            return cur.fetchone() is not None


def save_month_end_evaluation(portfolio_id: str, run_id: int, month_end: str,
                              market: str, signals: List[Dict]) -> List[Dict]:
    """Write one market's month-end exit_rebalance signals and record it as
    evaluated, in one transaction (BLG-BE-251): a failure leaves neither, so the next run
    starts clean and cannot restore a signal the user has dismissed. A run that
    already supplied the other market gets a second row, because a row holds
    one market's month-end."""
    ensure_momentum_signal_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE momentum_signal_runs SET evaluated_month_end = %s, evaluated_market = %s
                WHERE id = %s AND portfolio_id = %s AND evaluated_month_end IS NULL
            """, (month_end, market, run_id, portfolio_id))
            if cur.rowcount == 0:
                cur.execute("""
                    INSERT INTO momentum_signal_runs
                        (portfolio_id, run_date, completed_at, tickers_ranked, ranked_count, markets_measured,
                         evaluated_month_end, evaluated_market)
                    SELECT portfolio_id, run_date, completed_at, tickers_ranked, ranked_count, markets_measured,
                           %s, %s
                    FROM momentum_signal_runs WHERE id = %s AND portfolio_id = %s
                """, (month_end, market, run_id, portfolio_id))
            created = [
                create_rebalance_exit_signal(portfolio_id=portfolio_id, cur=cur, **signal)
                for signal in signals
            ]
        conn.commit()
    return [row for row in created if row]


def get_momentum_signal_run(portfolio_id: str, completed_from, completed_before, market: str) -> Optional[Dict]:
    """The latest momentum signal run completed in [completed_from,
    completed_before) that measured `market`'s regime, as {"id", "run_date", "completed_at", "tickers_ranked",
    "ranked_count", "latest_run_date"}, or None. latest_run_date is the newest
    date of any run, inside the window or not. A run with non-default settings
    writes no marker (BLG-BE-207), so its date comes from the signals it saved."""
    ensure_momentum_signal_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT id, run_date, completed_at, tickers_ranked, ranked_count,
                       GREATEST(
                           (SELECT MAX(l.run_date) FROM momentum_signal_runs l
                            WHERE l.portfolio_id = r.portfolio_id),
                           (SELECT MAX(s.signal_date) FROM signals s
                            WHERE s.portfolio_id = r.portfolio_id)
                       ) AS latest_run_date
                FROM momentum_signal_runs r
                WHERE portfolio_id = %s AND completed_at >= %s AND completed_at < %s
                  AND (markets_measured IS NULL OR %s = ANY(markets_measured))
                ORDER BY completed_at DESC
                LIMIT 1
            """, (portfolio_id, completed_from, completed_before, market))
            row = cur.fetchone()
    if not row:
        return None
    tickers = row["tickers_ranked"]
    if isinstance(tickers, str):
        import json as _json
        tickers = _json.loads(tickers)
    return {
        "id": row["id"],
        "run_date": str(row["run_date"])[:10],
        "completed_at": row["completed_at"],
        "tickers_ranked": list(tickers or []),
        "ranked_count": int(row["ranked_count"]),
        "latest_run_date": str(row["latest_run_date"])[:10],
    }


def get_latest_momentum_signal_run(portfolio_id: str, market: str) -> Optional[Dict]:
    """The newest completed momentum signal run that measured `market`'s regime,
    as {"run_date", "tickers_ranked"} (tickers in rank order), or None.
    For display (ST-01, BLG-FEAT-105); the month-end job uses
    get_momentum_signal_run's window."""
    ensure_momentum_signal_runs_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT run_date, tickers_ranked FROM momentum_signal_runs
                WHERE portfolio_id = %s
                  AND (markets_measured IS NULL OR %s = ANY(markets_measured))
                ORDER BY run_date DESC, completed_at DESC
                LIMIT 1
            """, (portfolio_id, market))
            row = cur.fetchone()
    if not row:
        return None
    tickers = row["tickers_ranked"]
    if isinstance(tickers, str):
        import json as _json
        tickers = _json.loads(tickers)
    return {"run_date": str(row["run_date"])[:10], "tickers_ranked": list(tickers or [])}


@ensure_once
def ensure_chat_answer_ratings_table() -> None:
    """DS-35 Up Migration, idempotent. One row per rated chat answer."""
    ensure_claude_audit_log_table()
    ensure_claude_audit_log_compliance_check_column()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS chat_answer_ratings (
                    id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    answer_id UUID NOT NULL REFERENCES claude_audit_log(id),
                    rating    VARCHAR(20) NOT NULL,
                    rated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    CONSTRAINT uq_chat_answer_ratings_answer UNIQUE (answer_id),
                    CONSTRAINT ck_chat_answer_ratings_rating CHECK (rating IN ('useful', 'not_useful'))
                )
            """)
            enable_rls(cur, "chat_answer_ratings")
        conn.commit()


def create_chat_answer_rating(answer_id: str, rating: str) -> Optional[Dict]:
    """Store the rating for one chat answer (a POST /ai/chat claude_audit_log
    row that is not a failed call). A second rating is not stored: the
    existing one is returned with created=False. Returns None when the answer
    does not exist.

    Returns {"answer_id", "rating", "rated_at", "created"}."""
    ensure_chat_answer_ratings_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT 1 FROM claude_audit_log WHERE id = %s AND endpoint = 'POST /ai/chat' "
                "AND compliance_check_result IS DISTINCT FROM 'model_call_failed' "
                # ST-39 (v9.18): an answer withheld by the §13.2 check (fail_regenerate:,
                # fail_fallback:) was never shown, so it cannot be rated.
                "AND COALESCE(compliance_check_result, '') NOT LIKE 'fail\\_%%'",
                (answer_id,),
            )
            if cur.fetchone() is None:
                return None
            cur.execute(
                "INSERT INTO chat_answer_ratings (answer_id, rating) VALUES (%s, %s) "
                "ON CONFLICT (answer_id) DO NOTHING RETURNING answer_id, rating, rated_at",
                (answer_id, rating),
            )
            row = cur.fetchone()
            created = row is not None
            if not created:
                cur.execute(
                    "SELECT answer_id, rating, rated_at FROM chat_answer_ratings WHERE answer_id = %s",
                    (answer_id,),
                )
                row = cur.fetchone()
        conn.commit()
    return {
        "answer_id": str(row["answer_id"]),
        "rating": row["rating"],
        "rated_at": row["rated_at"].isoformat() if hasattr(row["rated_at"], "isoformat") else row["rated_at"],
        "created": created,
    }


def get_response_acceptance_rate(date_from=None, date_to=None) -> Dict:
    """Response Acceptance Rate (metrics_definitions.md § AI Chat Engagement,
    measure 3): chat answers rated useful / chat answers rated. Only
    successful chat answers count. The window is on the answer's
    generated_at; date_from inclusive, date_to exclusive, None means open.

    Returns {"rated": int, "useful": int, "rate": float | None} (None when
    nothing has been rated)."""
    ensure_chat_answer_ratings_table()
    ensure_claude_audit_log_compliance_check_column()
    sql = (
        "SELECT COUNT(*) AS rated, "
        "COUNT(*) FILTER (WHERE r.rating = 'useful') AS useful "
        "FROM chat_answer_ratings r "
        "JOIN claude_audit_log a ON a.id = r.answer_id "
        "WHERE a.endpoint = 'POST /ai/chat' "
        "AND a.compliance_check_result IS DISTINCT FROM 'model_call_failed' "
        "AND COALESCE(a.compliance_check_result, '') NOT LIKE 'fail\\_%%'"
    )
    params = []
    if date_from is not None:
        sql += " AND a.generated_at >= %s"
        params.append(date_from)
    if date_to is not None:
        sql += " AND a.generated_at < %s"
        params.append(date_to)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
            row = cur.fetchone()
    rated = int(row["rated"]) if row else 0
    useful = int(row["useful"]) if row else 0
    return {"rated": rated, "useful": useful, "rate": (useful / rated) if rated else None}


def count_claude_audit_entries_today(endpoint: str) -> int:
    """Count today's (UTC) claude_audit_log rows for one endpoint tag.

    Used by the monthly P&L narrative's daily call cap (ST-25 security
    checklist). Deliberately not wrapped: a failed count raises, so the caller
    can fail closed and make no model call.
    """
    ensure_claude_audit_log_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS c FROM claude_audit_log "
                "WHERE endpoint = %s AND generated_at >= date_trunc('day', NOW() AT TIME ZONE 'UTC') AT TIME ZONE 'UTC'",
                (endpoint,),
            )
            row = cur.fetchone()
            return int(row["c"]) if row else 0


# ---------------------------------------------------------------------------
# position_audit_log — audit trail for manual position overrides (ST-06,
# EPIC-06, v7.9, BLG-BE-73). Distinct from claude_audit_log (Claude API call
# accounting) and the AI-journal-generation audit trail (BLG-SEC-14, a
# different write path) — this table covers the three genuinely manual,
# user-initiated position edits that sit outside the automated trade
# lifecycle: note edit, tag edit, and mark-reviewed. Core trade/financial
# fields (entry_price, shares, stop, etc.) have no manual-override endpoint
# in this product and are out of scope — see decision record cited in
# data_model.md's migration entry for this table.
#
# No "who" column: this is a single-user product (no per-user identity
# concept exists anywhere else in this codebase — same precedent as
# claude_audit_log above, which also carries no user/actor field).
# ---------------------------------------------------------------------------

@ensure_once
def ensure_position_audit_log_table() -> None:
    """Create position_audit_log table if it does not exist."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS position_audit_log (
                    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    position_id  UUID NOT NULL,
                    source       TEXT NOT NULL,
                    field        TEXT NOT NULL,
                    before_value TEXT,
                    after_value  TEXT,
                    changed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "position_audit_log")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_position_audit_log_position_id
                ON position_audit_log(position_id)
            """)
        conn.commit()


def create_position_audit_log_entry(
    position_id: str,
    source: str,
    field: str,
    before_value,
    after_value,
) -> None:
    """Insert one row into position_audit_log. Non-blocking on failure —
    an audit-log write failure must never break the underlying position
    edit it is recording (same fail-open convention as
    create_claude_audit_entry above)."""
    try:
        ensure_position_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO position_audit_log
                        (position_id, source, field, before_value, after_value)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (position_id, source, field, str(before_value), str(after_value)),
                )
            conn.commit()
    except Exception:
        pass


# ---------------------------------------------------------------------------
# position_state_history — append-only log of lifecycle state transitions
# (ST-08, EPIC-02, v8.8, BLG-BE-58). Extends the position_audit_log pattern
# (above) to lifecycle state changes specifically. Complements — does not
# replace — the existing state_history JSONB column on positions
# (ensure_lifecycle_columns, v2.6 DS-05): the JSONB column is untouched (no
# behavioural change to compute_position_state()/refresh_position_lifecycle()'s
# existing logic) and this table is written alongside it on every genuine
# transition, giving a normalized, independently-queryable history separate
# from the per-row JSONB blob. Same no-"who"-column rationale (single-user
# product), same fail-open non-blocking write convention.
# ---------------------------------------------------------------------------

@ensure_once
def ensure_position_state_history_table() -> None:
    """Create position_state_history table if it does not exist."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS position_state_history (
                    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    position_id  UUID NOT NULL,
                    from_state   VARCHAR(20),
                    to_state     VARCHAR(20) NOT NULL,
                    entered_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "position_state_history")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_position_state_history_position_id
                ON position_state_history(position_id)
            """)
        conn.commit()


# ---------------------------------------------------------------------------
# position_split_adjustments — stock splits on open positions
# ST-27 (BLG-BE-223, EPIC-05, v9.18; strategy_rules.md §9.1, data_model.md DS-42).
# A split is recorded beside the position, never by editing its entry fields:
# a row is written 'pending' when the nightly run detects a split, and is
# confirmed by the user. Confirmed rows are applied on read by
# apply_split_adjustments(); pending rows only suppress stop and exit signals.
# ---------------------------------------------------------------------------

@ensure_once
def ensure_position_split_adjustments_table() -> None:
    """Create position_split_adjustments if it does not exist (DS-42)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS position_split_adjustments (
                    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    position_id        UUID NOT NULL REFERENCES positions(id) ON DELETE CASCADE,
                    ratio              NUMERIC(12,6) NOT NULL CHECK (ratio > 0),
                    effective_date     DATE NOT NULL,
                    source             VARCHAR(20) NOT NULL,
                    detected_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    confirmed_at       TIMESTAMPTZ,
                    shares_before      NUMERIC(14,4),
                    shares_after       NUMERIC(14,4),
                    UNIQUE (position_id, effective_date)
                )
            """)
            enable_rls(cur, "position_split_adjustments")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_position_split_adjustments_position_id
                ON position_split_adjustments(position_id)
            """)
        conn.commit()


# The split arithmetic is pure and lives in utils.split_adjustments (so test
# stubs of this module never replace it); it is re-exported here for readers.
from utils.split_adjustments import (  # noqa: E402
    adjust_position_for_splits,
    split_factors,
    stored_units_for_split,
)


def apply_split_adjustments(cur, rows) -> list:
    """Apply each row's confirmed splits, reading position_split_adjustments on
    the caller's cursor inside a savepoint. Fail-open: if the table cannot be
    read (not yet created), the rows are returned unchanged, so a lookup
    failure never breaks a positions read."""
    rows = list(rows or [])
    ids = [str(r["id"]) for r in rows if r and r.get("id") is not None]
    if not ids:
        return rows
    try:
        ensure_position_split_adjustments_table()
    except Exception:
        return rows
    by_position: Dict[str, list] = {}
    try:
        with _optional_lookup(cur, "split_lookup"):
            cur.execute(
                "SELECT * FROM position_split_adjustments WHERE position_id::text = ANY(%s)",
                (ids,),
            )
            for a in cur.fetchall() or []:
                by_position.setdefault(str(a["position_id"]), []).append(dict(a))
    except Exception:
        logger.warning("Split lookup failed; positions are shown without split adjustment", exc_info=True)
        return rows
    if not by_position:
        return rows
    return [adjust_position_for_splits(r, by_position.get(str(r["id"]), [])) if r else r for r in rows]


def create_pending_split_adjustment(position_id: str, ratio: float, effective_date, source: str) -> bool:
    """Record a detected split as pending. Returns True if a new row was written
    (a split already recorded for that position and date is left as it is)."""
    ensure_position_split_adjustments_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            # ST-21: hold the position row lock, as exit_transaction() does, so a
            # split cannot appear between an exit's split count and its commit.
            cur.execute("SELECT id FROM positions WHERE id = %s FOR UPDATE", (position_id,))
            cur.execute(
                """
                INSERT INTO position_split_adjustments (position_id, ratio, effective_date, source)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (position_id, effective_date) DO NOTHING
                RETURNING id
                """,
                (position_id, ratio, effective_date, source),
            )
            created = cur.fetchone() is not None
        conn.commit()
    return created


def confirm_split_adjustment(adjustment_id: str, position_id: str, shares_before: float,
                             shares_after: float, position_updates: Dict) -> bool:
    """Confirm a pending split and write the live (non-entry) fields it moves
    (current_stop, previous_stop, atr) in one transaction. Returns False if the
    row is not pending for that position (already confirmed or not found)."""
    ensure_position_split_adjustments_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            # ST-21: hold the position row lock, as exit_transaction() does, so a
            # split cannot appear between an exit's split count and its commit.
            cur.execute("SELECT id FROM positions WHERE id = %s FOR UPDATE", (position_id,))
            cur.execute(
                """
                UPDATE position_split_adjustments
                SET confirmed_at = NOW(), shares_before = %s, shares_after = %s
                WHERE id = %s AND position_id = %s AND confirmed_at IS NULL
                RETURNING id
                """,
                (shares_before, shares_after, adjustment_id, position_id),
            )
            if cur.fetchone() is None:
                conn.rollback()
                return False
            if position_updates:
                cols = ", ".join(f"{k} = %s" for k in position_updates)
                cur.execute(
                    f"UPDATE positions SET {cols} WHERE id = %s",
                    tuple(position_updates.values()) + (position_id,),
                )
        conn.commit()
    return True


def get_pending_split_position_ids(portfolio_id: str, conn=None) -> set:
    """Open positions in the portfolio with an unconfirmed split (fail-open: empty)."""
    def _run(cur):
        cur.execute(
            """
            SELECT DISTINCT s.position_id::text AS position_id
            FROM position_split_adjustments s
            JOIN positions p ON p.id = s.position_id
            WHERE p.portfolio_id = %s AND p.status = 'open' AND s.confirmed_at IS NULL
            """,
            (portfolio_id,),
        )
        return {r["position_id"] for r in cur.fetchall() or []}
    try:
        ensure_position_split_adjustments_table()
        if conn is not None:
            with conn.cursor() as cur:
                with _optional_lookup(cur, "pending_split_lookup"):
                    return _run(cur)
        with get_db() as c:
            with c.cursor() as cur:
                return _run(cur)
    except Exception:
        return set()


def create_position_state_history_entry(
    position_id: str,
    from_state,
    to_state: str,
    entered_at,
) -> None:
    """Insert one row into position_state_history. Non-blocking on failure —
    an audit-log write failure must never break the underlying lifecycle
    state update it is recording (same fail-open convention as
    create_position_audit_log_entry above)."""
    try:
        ensure_position_state_history_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO position_state_history
                        (position_id, from_state, to_state, entered_at)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (position_id, from_state, to_state, entered_at),
                )
            conn.commit()
    except Exception:
        pass


# ---------------------------------------------------------------------------
# trade_plan_audit_log — audit trail for trade plan edits post-entry (ST-13,
# EPIC-03, v8.4, BLG-BE-77). Extends the position_audit_log pattern
# (BLG-BE-73, above) to trade_plans: "post-entry" means the plan is linked
# to a position (position_id is set) at the time of the edit — pre-entry
# edits to a draft plan are ordinary, expected iterative authoring, not an
# audit-worthy mutation. Same schema shape, same no-"who"-column rationale
# (single-user product), same fail-open non-blocking write convention.
# ---------------------------------------------------------------------------

@ensure_once
def ensure_trade_plan_audit_log_table() -> None:
    """Create trade_plan_audit_log table if it does not exist."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS trade_plan_audit_log (
                    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    trade_plan_id UUID NOT NULL,
                    source        TEXT NOT NULL,
                    field         TEXT NOT NULL,
                    before_value  TEXT,
                    after_value   TEXT,
                    changed_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "trade_plan_audit_log")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_trade_plan_audit_log_trade_plan_id
                ON trade_plan_audit_log(trade_plan_id)
            """)
        conn.commit()


def create_trade_plan_audit_log_entry(
    trade_plan_id: str,
    source: str,
    field: str,
    before_value,
    after_value,
) -> None:
    """Insert one row into trade_plan_audit_log. Non-blocking on failure —
    an audit-log write failure must never break the underlying trade plan
    edit it is recording (same fail-open convention as
    create_position_audit_log_entry above)."""
    try:
        ensure_trade_plan_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO trade_plan_audit_log
                        (trade_plan_id, source, field, before_value, after_value)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (trade_plan_id, source, field, str(before_value), str(after_value)),
                )
            conn.commit()
    except Exception:
        pass


def get_monthly_claude_cost() -> dict:
    """Return the current calendar month's Claude API spend total from claude_audit_log.

    ST-07 (EPIC-07, v7.6, BLG-FEAT-77 — reframed per ESC-EXEC-20260720-01):
    Claude is the only AI provider integrated in this codebase (see
    docs/specs/pnl_export_reconciliation.md-adjacent finding — no
    google-generativeai package, no GEMINI_API_KEY, gemini_service.py calls
    only the Anthropic API). claude_audit_log is the immutable audit trail
    and the authoritative cost source going forward.
    """
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        COALESCE(SUM(cost_usd), 0.0) AS total_cost,
                        COUNT(*) AS request_count
                    FROM claude_audit_log
                    WHERE generated_at >= date_trunc('month', NOW())
                """)
                row = cur.fetchone()
                return {
                    "total_cost_usd": float(row["total_cost"]),
                    "request_count": int(row["request_count"]),
                }
    except Exception:
        return {"total_cost_usd": 0.0, "request_count": 0}


def get_claude_spend_between(start_date: str, end_date: str | None = None) -> float:
    """Sum claude_audit_log.cost_usd for [start_date, end_date) -- or
    [start_date, NOW()) when end_date is None (used for the most recent,
    still-open window).

    ST-06 (EPIC-06, v7.8, BLG-FEAT-82): backs the AI spend trend chart's
    per-release-cycle bucketing. start_date/end_date are 'YYYY-MM-DD' strings.
    """
    try:
        ensure_claude_audit_log_table()
        with get_db() as conn:
            with conn.cursor() as cur:
                if end_date is not None:
                    cur.execute(
                        """
                        SELECT COALESCE(SUM(cost_usd), 0.0) AS total_cost
                        FROM claude_audit_log
                        WHERE generated_at >= %s AND generated_at < %s
                        """,
                        (start_date, end_date),
                    )
                else:
                    cur.execute(
                        """
                        SELECT COALESCE(SUM(cost_usd), 0.0) AS total_cost
                        FROM claude_audit_log
                        WHERE generated_at >= %s
                        """,
                        (start_date,),
                    )
                row = cur.fetchone()
                return float(row["total_cost"])
    except Exception:
        return 0.0


# ============================================================================
# DS-07 — SI-02 SCHEMA ADDITIONS (v4.6 ST-01)
# ============================================================================

@ensure_once
def ensure_si02_trade_plans_columns():
    """Add 5 SI-02 nullable columns + P1 index to trade_plans (idempotent).

    DS-07 migration — v4.6 ST-01. All columns nullable; no backfill required.
    Reversible: DROP COLUMN signal_id, risk_percent_used, portfolio_value_at_entry,
    pre_entry_validation_snapshot, effective_settings_snapshot; DROP INDEX idx_trade_plans_signal.
    Note: idx_trade_plans_signal uses CREATE INDEX IF NOT EXISTS (not CONCURRENTLY) to allow
    execution inside a transaction at current data volumes. Use CONCURRENTLY outside a transaction
    in production for zero-downtime creation on large datasets.
    Spec: docs/specs/data_model/si02_data_schema.md §4–§5
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS signal_id UUID REFERENCES signals(id) ON DELETE SET NULL"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS risk_percent_used NUMERIC(4,2)"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS portfolio_value_at_entry NUMERIC(12,2)"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS pre_entry_validation_snapshot JSONB"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS effective_settings_snapshot JSONB"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_trade_plans_signal "
                "ON trade_plans(signal_id) WHERE signal_id IS NOT NULL"
            )
        conn.commit()


@ensure_once
def ensure_strategy_version_at_entry_columns():
    """Add strategy_version_at_entry VARCHAR(10) to trade_plans and positions (idempotent).

    DS-11 migration — v8.0 ST-01 (EPIC-01, BLG-SPEC-78). Forward-only: populated by
    the caller at row-creation time from strategy_version_registry.get_current_strategy_version().
    No backfill of existing rows — historical attribution for trade_history remains the
    derived-window approach in strategy_version_registry.py (SI-04, v7.7 ST-01); this field
    is a direct, unambiguous stamp for rows created from v8.0 onward only.
    Spec: docs/specs/data_model.md DS-11.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS strategy_version_at_entry VARCHAR(10)"
            )
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS strategy_version_at_entry VARCHAR(10)"
            )
        conn.commit()


def ensure_trade_plan_tags_column():
    """Add trade_tags TEXT[] column to trade_plans (idempotent).

    ST-05 (BLG-FEAT-52) migration — v6.8 EPIC-02. Independent, data-only field
    from the existing positions.tags / trade_history.tags columns (no FK, no
    shared service). Nullable-equivalent default '{}'; no backfill required.
    Reversible: DROP COLUMN trade_tags.
    Spec: docs/design/2026-07-08__release-v6.8/trade-tagging/ux_spec.md
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS trade_tags TEXT[] NOT NULL DEFAULT '{}'"
            )
        conn.commit()


def get_all_trade_plan_tags(portfolio_id: str) -> List[str]:
    """Get all unique tags used across trade_plans.trade_tags for a portfolio (ST-05)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT DISTINCT unnest(trade_tags) as tag
                FROM trade_plans
                WHERE portfolio_id = %s AND trade_tags IS NOT NULL
                ORDER BY tag
                """,
                (portfolio_id,),
            )
            return [row['tag'] for row in cur.fetchall()]


def get_tag_performance(portfolio_id: str, tags: List[str]) -> List[Dict]:
    """Win rate and average R-multiple per requested trade-plan tag (ST-05 AC-02).

    Joins trade_plans (trade_tags) to trade_history via position_id, then to
    positions for initial_stop to compute R-multiple using the same formula as
    GET /analytics/r-multiple-distribution: R = (exit - entry) / (entry - stop).
    Only closed trades (trade_history rows) linked to a plan carrying the tag
    are counted. No dependency on trade_annotations/PO-02 (ST-05 AC-04).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT tp.trade_tags, th.pnl, th.entry_price, th.exit_price, p.initial_stop
                FROM trade_plans tp
                JOIN trade_history th ON th.position_id = tp.position_id
                LEFT JOIN positions p ON p.id = th.position_id
                WHERE tp.portfolio_id = %s
                  AND tp.position_id IS NOT NULL
                  AND tp.trade_tags && %s
                """,
                (portfolio_id, tags),
            )
            rows = cur.fetchall()

    per_tag: Dict[str, Dict] = {tag: {"wins": 0, "count": 0, "r_values": []} for tag in tags}
    for row in rows:
        row_tags = set(row["trade_tags"] or [])
        pnl = float(row["pnl"]) if row["pnl"] is not None else 0.0
        entry = float(row["entry_price"]) if row["entry_price"] is not None else None
        exit_ = float(row["exit_price"]) if row["exit_price"] is not None else None
        stop = float(row["initial_stop"]) if row["initial_stop"] is not None else None
        r_value = None
        if entry is not None and exit_ is not None and stop is not None and entry > stop:
            r_value = (exit_ - entry) / (entry - stop)
        for tag in tags:
            if tag in row_tags:
                bucket = per_tag[tag]
                bucket["count"] += 1
                if pnl > 0:
                    bucket["wins"] += 1
                if r_value is not None:
                    bucket["r_values"].append(r_value)

    result = []
    for tag in tags:
        bucket = per_tag[tag]
        count = bucket["count"]
        win_rate = round(bucket["wins"] / count * 100, 1) if count else 0.0
        avg_r = round(sum(bucket["r_values"]) / len(bucket["r_values"]), 2) if bucket["r_values"] else None
        result.append({
            "tag": tag,
            "win_rate": win_rate,
            "avg_r_multiple": avg_r,
            "trade_count": count,
        })
    return result


def get_trade_plan_completion_rate(portfolio_id: str) -> Dict:
    """Trade plan completion rate (ST-01, BLG-FEAT-32, EPIC-01, v8.6).

    plans_created: all trade_plans rows for this portfolio.
    plans_completed: plans linked to a position (tp.position_id) with at
      least one closed trade_history row for that position — the same
      trade_plans.position_id = trade_history.position_id equijoin already
      used by get_trade_history_by_tax_year() and get_tag_performance().
    plans_abandoned: plans with status = 'abandoned'.
    completion_rate: plans_completed / plans_created (percentage, None if
      plans_created is 0 — the empty state is handled by the caller, not by
      returning 0%).

    Design source: docs/design/2026-08-11__release-v8.6/trade-plan-completion-rate-metric/decision_record.md
    Spec: docs/specs/frontend/pages/analytics.md §21
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    COUNT(*) AS plans_created,
                    COUNT(*) FILTER (WHERE status = 'abandoned') AS plans_abandoned,
                    COUNT(DISTINCT tp.id) FILTER (
                        WHERE tp.position_id IS NOT NULL AND th.position_id IS NOT NULL
                    ) AS plans_completed
                FROM trade_plans tp
                LEFT JOIN trade_history th ON th.position_id = tp.position_id
                WHERE tp.portfolio_id = %s
                """,
                (portfolio_id,),
            )
            row = cur.fetchone()

    plans_created = int(row["plans_created"] or 0)
    plans_abandoned = int(row["plans_abandoned"] or 0)
    plans_completed = int(row["plans_completed"] or 0)
    completion_rate = round(plans_completed / plans_created * 100, 1) if plans_created else None

    return {
        "plans_created": plans_created,
        "plans_completed": plans_completed,
        "plans_abandoned": plans_abandoned,
        "completion_rate": completion_rate,
    }


@db_pool.unshared
def ensure_si02_trade_history_indexes():
    """Add P2 indexes to trade_history for SI-02 drift analysis queries (idempotent).

    DS-07 / SI-02 sprint migration — v4.6 ST-01. Separate from column additions per
    si02_data_schema.md §5.2 (P2 indexes). Uses CREATE INDEX IF NOT EXISTS inside a
    transaction at current data volumes. Use CONCURRENTLY outside a transaction in
    production for zero-downtime creation on large datasets.
    Spec: docs/specs/data_model/si02_data_schema.md §5.2
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_trade_history_exit_date "
                "ON trade_history(portfolio_id, exit_date DESC)"
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_trade_history_entry_date "
                "ON trade_history(portfolio_id, entry_date DESC)"
            )
        conn.commit()


def ensure_si05_digest_log_table() -> None:
    """Create si05_digest_log table if it does not exist (idempotent).

    Records each SI-05 weekly digest delivery attempt (success and failure).
    Spec: delegation DEL-20260608-02 (BLG-BE-33, v5.2 ST-06)
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS si05_digest_log (
                    id SERIAL PRIMARY KEY,
                    sent_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
                    status VARCHAR(10) NOT NULL CHECK (status IN ('sent', 'failed')),
                    event_count INTEGER,
                    telegram_message_id VARCHAR(100),
                    error_message TEXT,
                    created_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "si05_digest_log")
        conn.commit()


def ensure_trade_plans_active_requires_position_constraint() -> None:
    """DB-level safeguard against new orphaned trade_plans rows (ST-03,
    BLG-BE-91, EPIC-02, v8.6) -- idempotent.

    `position_id` remains nullable by design (a plan may legitimately exist
    pre-entry, or be abandoned, with no position ever attached) -- a hard
    NOT NULL constraint is not viable. The actual integrity risk is narrower
    and precise: `status = 'active'` is meant to mean "this plan is backing
    a live position" (position_service.py::add_position()'s auto-link step
    sets `position_id` and `status = 'active'` together, in the same
    UPDATE, and is the ONLY code path that ever sets status to 'active').
    But `PUT /trade-plans/{id}` (routers/trade_plans.py::update_plan())
    accepts an arbitrary `status` string with no such guard -- a client
    could set `status = 'active'` directly via that endpoint without ever
    supplying a `position_id`, producing exactly the "active but orphaned"
    row this story exists to prevent. This CHECK constraint is the
    database-layer backstop for that gap (the router-level guard in
    `update_plan()` is the primary defense; this is defense-in-depth in
    case a future code path bypasses the router, e.g. a direct DB write or
    a new endpoint that forgets the check).

    Added `NOT VALID` deliberately: this only enforces the rule on rows
    inserted/updated going forward (matching the story's own "going
    forward" framing) -- it does NOT retroactively validate the 11
    legacy pre-BLG-BE-46 (v6.8) trade_plans rows already known to carry
    `position_id IS NULL` (data_model.md's Table: trade_plans section),
    avoiding a migration failure risk from historical data this routine
    cannot inspect directly. A future `VALIDATE CONSTRAINT` pass (a cheap,
    online-safe operation in Postgres once run) can retroactively confirm
    the full table if ever needed -- not required for this story's AC.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans DROP CONSTRAINT IF EXISTS trade_plans_active_requires_position_check"
            )
            cur.execute(
                "ALTER TABLE trade_plans ADD CONSTRAINT trade_plans_active_requires_position_check "
                "CHECK (status != 'active' OR position_id IS NOT NULL) NOT VALID"
            )
        conn.commit()


def backfill_closed_position_trade_plans() -> list:
    """One-off, idempotent backfill (ST-11, BLG-BE-211, EPIC-05, v9.17; DS-41).

    Before v9.17 no code path moved a linked trade plan from `active` to
    `closed` when its position closed, so every such plan stayed `active`.
    This sets `status = 'closed'` on each `active` plan whose linked position
    is `closed` and, in the same statement and transaction, writes one
    trade_plan_audit_log row per plan (source 'backfill-st11', field
    'status'), so the DS-41 Down Migration can always find what it closed.
    A second run finds no rows, so it is safe at every startup. Returns the
    IDs of the plans it closed.
    """
    ensure_trade_plan_audit_log_table()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH closed AS (
                    UPDATE trade_plans tp
                    SET status = 'closed', updated_at = NOW()
                    FROM positions p
                    WHERE tp.position_id = p.id
                      AND tp.portfolio_id = p.portfolio_id
                      AND tp.status = 'active'
                      AND p.status = 'closed'
                    RETURNING tp.id
                ), audit AS (
                    INSERT INTO trade_plan_audit_log
                        (trade_plan_id, source, field, before_value, after_value)
                    SELECT id, 'backfill-st11', 'status', 'active', 'closed' FROM closed
                )
                SELECT id FROM closed
                """
            )
            ids = [str(r["id"]) for r in cur.fetchall()]
        conn.commit()
    return ids


def ensure_trade_plans_extended_status() -> None:
    """Extend trade_plans_status_check to include workflow statuses (idempotent).

    The original constraint only allowed ('draft', 'active', 'closed').
    The frontend workflow uses additional statuses: research_pending,
    research_complete, entry_conditions_set, abandoned.
    """
    full_statuses = (
        "'draft', 'research_pending', 'research_complete', "
        "'entry_conditions_set', 'active', 'closed', 'abandoned'"
    )
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE trade_plans DROP CONSTRAINT IF EXISTS trade_plans_status_check"
            )
            cur.execute(
                f"ALTER TABLE trade_plans ADD CONSTRAINT trade_plans_status_check "
                f"CHECK (status IN ({full_statuses}))"
            )
        conn.commit()


def get_behavioural_drift_data(portfolio_id: str, window_days: int = 90) -> dict:
    """Fetch all data needed for SI-02 drift metric computation.

    Returns a dict with:
    - trade_count: closed trades in window
    - trades: list of trade records (pnl, entry_date, risk_percent_used, regime_context_at_entry, signal_id)
    - settings: current settings dict (for default_risk_percent)
    Spec: docs/specs/metrics/si02_drift_score.md §2–§4
    """
    result = {"trade_count": 0, "trades": [], "settings": None, "signal_timing": []}
    with get_db() as conn:
        with conn.cursor() as cur:
            # Closed trades in window with plan data
            cur.execute(
                """
                SELECT
                    th.id,
                    th.pnl,
                    p.entry_date,
                    p.exit_date,
                    tp.risk_percent_used,
                    tp.regime_context_at_entry,
                    tp.signal_id,
                    tp.effective_settings_snapshot
                FROM trade_history th
                JOIN positions p ON p.id = th.position_id
                LEFT JOIN trade_plans tp ON tp.position_id = p.id
                WHERE p.portfolio_id = %s
                  AND th.pnl IS NOT NULL
                  AND p.entry_date >= NOW() - INTERVAL '%s days'
                ORDER BY p.entry_date ASC
                """,
                (portfolio_id, window_days),
            )
            result["trades"] = [dict(r) for r in cur.fetchall()]
            result["trade_count"] = len(result["trades"])

            # Signal timing data (for entry_timing_drift) — only trades with signal_id
            cur.execute(
                """
                SELECT
                    p.entry_date,
                    s.signal_date
                FROM trade_history th
                JOIN positions p ON p.id = th.position_id
                JOIN trade_plans tp ON tp.position_id = p.id
                JOIN signals s ON s.id = tp.signal_id
                WHERE p.portfolio_id = %s
                  AND th.pnl IS NOT NULL
                  AND tp.signal_id IS NOT NULL
                  AND p.entry_date >= NOW() - INTERVAL '%s days'
                """,
                (portfolio_id, window_days),
            )
            result["signal_timing"] = [dict(r) for r in cur.fetchall()]

            # Current settings
            cur.execute("SELECT * FROM settings ORDER BY created_at DESC LIMIT 1")
            row = cur.fetchone()
            result["settings"] = dict(row) if row else None
    return result


def get_closed_trade_entry_dates(portfolio_id: str, since_days: int) -> List:
    """Return closed trade entry_dates (ascending) within the last `since_days` days.

    Used by the SI-02 insufficient_data streak metric (ST-05, EPIC-01, v8.2,
    BLG-FEAT-86) to walk backward day-by-day and determine how long the
    rolling 90-day window has held fewer than the minimum trade count —
    a wider lookback than get_behavioural_drift_data's own 90-day window,
    since the streak computation needs to look further back in time.
    Filters by entry_date (not exit_date) to match get_behavioural_drift_data's
    own windowing field, so the streak reflects the same trade_count_in_window
    definition compute_drift() uses.
    Spec: docs/specs/metrics/si02_drift_score.md §3 (insufficient_data_streak_days).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """SELECT p.entry_date
                   FROM trade_history th
                   JOIN positions p ON p.id = th.position_id
                   WHERE p.portfolio_id = %s
                     AND th.pnl IS NOT NULL
                     AND p.entry_date >= NOW() - INTERVAL '%s days'
                   ORDER BY p.entry_date ASC""",
                (portfolio_id, since_days)
            )
            return [row["entry_date"] for row in cur.fetchall()]


# ---------------------------------------------------------------------------
# Gate Metrics (ST-04, EPIC-02, v5.5)
# ---------------------------------------------------------------------------

def get_gate_metrics(portfolio_id: str) -> Dict:
    """Return trade count and gate progress metrics for a portfolio.

    Used by GET /portfolio/gate-metrics and the SI-05 weekly digest to surface
    data density progress toward the 20/50/100 closed-trade gates.

    Returns:
        dict with keys:
          closed_trades_count (int)
          closed_trades_with_plans (int)
          active_positions_count (int)
          ai_journal_entry_count (int | None — None if table absent)
          oldest_trade_date (str ISO-8601 | None)
          newest_trade_date (str ISO-8601 | None)
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            # Closed trades total
            cur.execute(
                "SELECT COUNT(*)::int AS cnt FROM trade_history WHERE portfolio_id = %s",
                (portfolio_id,),
            )
            closed_trades_count = cur.fetchone()["cnt"]

            # Closed trades that have at least one associated trade plan
            cur.execute(
                """
                SELECT COUNT(DISTINCT th.id)::int AS cnt
                FROM trade_history th
                WHERE th.portfolio_id = %s
                  AND EXISTS (
                      SELECT 1 FROM trade_plans tp
                      WHERE tp.position_id = th.position_id
                  )
                """,
                (portfolio_id,),
            )
            closed_trades_with_plans = cur.fetchone()["cnt"]

            # Active positions
            cur.execute(
                "SELECT COUNT(*)::int AS cnt FROM positions WHERE portfolio_id = %s AND status = 'open'",
                (portfolio_id,),
            )
            active_positions_count = cur.fetchone()["cnt"]

            # Oldest and newest trade dates
            cur.execute(
                """
                SELECT
                    MIN(exit_date)::text AS oldest,
                    MAX(exit_date)::text AS newest
                FROM trade_history
                WHERE portfolio_id = %s
                """,
                (portfolio_id,),
            )
            row = cur.fetchone()
            oldest_trade_date = row["oldest"] if row else None
            newest_trade_date = row["newest"] if row else None

            # ai_journal_entry_count — only if table exists
            ai_journal_entry_count = None
            cur.execute(
                """
                SELECT EXISTS (
                    SELECT 1 FROM information_schema.tables
                    WHERE table_name = 'ai_journal_entries'
                ) AS tbl_exists
                """
            )
            if cur.fetchone()["tbl_exists"]:
                cur.execute(
                    "SELECT COUNT(*)::int AS cnt FROM ai_journal_entries WHERE portfolio_id = %s",
                    (portfolio_id,),
                )
                ai_journal_entry_count = cur.fetchone()["cnt"]

    return {
        "closed_trades_count": closed_trades_count,
        "closed_trades_with_plans": closed_trades_with_plans,
        "active_positions_count": active_positions_count,
        "ai_journal_entry_count": ai_journal_entry_count,
        "oldest_trade_date": oldest_trade_date,
        "newest_trade_date": newest_trade_date,
    }


# ============================================================================
# ST-03 (BLG-FEAT-47) — Rebalance exit signal support
# ============================================================================

def ensure_signals_exit_rebalance_status():
    """'exit_rebalance', for month-end rebalance exit signals (ST-03, EPIC-01, v6.2, BLG-FEAT-47)."""
    _ensure_signals_status_check()


def create_rebalance_exit_signal(portfolio_id: str, ticker: str, market: str,
                                  current_price: float, price_gbp: float,
                                  signal_date: str, reason: str, cur=None) -> Dict:
    """Insert an exit_rebalance signal for a position not in top-5 momentum list.

    Uses the existing signals table with non-applicable sizing fields set to 0/null.
    The UNIQUE(portfolio_id, ticker, signal_date) constraint prevents duplicates.
    See _signal_upsert() (ST-02, EPIC-01, v9.3, BLG-BE-44).
    """
    return _signal_upsert(
        portfolio_id=portfolio_id, ticker=ticker, market=market,
        signal_date=signal_date, rank=0, momentum_percent=0,
        current_price=current_price, price_gbp=price_gbp, atr_value=0,
        volatility=0, initial_stop=0, suggested_shares=0, allocation_gbp=0,
        total_cost=0, status='exit_rebalance', reason=reason,
        conflict_update_columns=["status", "reason"], cur=cur,
    )


# ============================================================================
# ST-05 (BLG-FEAT-49) — Risk-off exit alert column
# ============================================================================

def ensure_risk_off_exit_column():
    """Add risk_off_exit boolean column to positions table (idempotent).

    ST-05 (EPIC-01, v6.2) — BLG-FEAT-49. Per-position flag set by the nightly
    risk-off alert job. Cleared automatically when the index recovers.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "ALTER TABLE positions ADD COLUMN IF NOT EXISTS risk_off_exit BOOLEAN NOT NULL DEFAULT FALSE"
            )
        conn.commit()


def update_positions_risk_off_exit(position_id: str, risk_off_exit: bool) -> None:
    """Set or clear the risk_off_exit flag for a single position."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE positions SET risk_off_exit = %s WHERE id = %s",
                (risk_off_exit, position_id)
            )


# ============================================================================
# ST-11 (BLG-FEAT-53) — Strategy Benchmark: backtest vs live comparison
# ============================================================================

@ensure_once
def ensure_backtest_tables():
    """Create backtest_trades and backtest_yearly_performance tables (idempotent).

    ST-11 (EPIC-03, v6.3) — BLG-FEAT-53. These tables store imported backtest
    results from production_strategy.py CSV outputs so they can be compared
    against live trade history on the Strategy Benchmark page.
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS backtest_trades (
                    id SERIAL PRIMARY KEY,
                    ticker VARCHAR(20) NOT NULL,
                    entry_date DATE NOT NULL,
                    exit_date DATE NOT NULL,
                    holding_days INTEGER,
                    entry_price NUMERIC(12, 4),
                    exit_price NUMERIC(12, 4),
                    pnl_gbp NUMERIC(12, 2),
                    pnl_pct NUMERIC(8, 4),
                    market VARCHAR(10) NOT NULL DEFAULT 'US',
                    exit_reason VARCHAR(50),
                    was_profitable BOOLEAN,
                    entry_year INTEGER NOT NULL,
                    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    UNIQUE (ticker, entry_date, exit_date)
                )
            """)
            enable_rls(cur, "backtest_trades")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS backtest_yearly_performance (
                    id SERIAL PRIMARY KEY,
                    entry_year INTEGER NOT NULL,
                    num_trades INTEGER,
                    avg_pnl_gbp NUMERIC(12, 2),
                    total_pnl_gbp NUMERIC(12, 2),
                    avg_hold_days NUMERIC(8, 2),
                    win_rate_pct NUMERIC(5, 2),
                    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    UNIQUE (entry_year)
                )
            """)
            enable_rls(cur, "backtest_yearly_performance")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS backtest_open_positions (
                    id SERIAL PRIMARY KEY,
                    ticker VARCHAR(20) NOT NULL,
                    entry_date DATE NOT NULL,
                    entry_price NUMERIC(12, 4),
                    current_price NUMERIC(12, 4),
                    unrealized_pnl_gbp NUMERIC(12, 2),
                    unrealized_pnl_pct NUMERIC(8, 4),
                    market VARCHAR(10) NOT NULL DEFAULT 'US',
                    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    UNIQUE (ticker, entry_date)
                )
            """)
            enable_rls(cur, "backtest_open_positions")
            cur.execute("""
                CREATE TABLE IF NOT EXISTS backtest_import_history (
                    id SERIAL PRIMARY KEY,
                    imported_at TIMESTAMPTZ NOT NULL UNIQUE,
                    trades_count INTEGER NOT NULL,
                    total_pnl_gbp NUMERIC(14, 2),
                    open_positions_count INTEGER NOT NULL,
                    total_unrealized_pnl_gbp NUMERIC(14, 2),
                    recorded_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "backtest_import_history")
        conn.commit()


def upsert_backtest_data(
    trades: List[Dict],
    yearly_performance: List[Dict],
    open_positions: Optional[List[Dict]] = None,
) -> Dict:
    """Replace backtest trade, yearly performance, and open position records with a fresh snapshot.

    production_strategy.py recomputes the entire trade history from scratch on
    every run, so each import is the complete, authoritative picture rather
    than an incremental delta. Deleting existing rows first (in the same
    transaction — a failed import rolls back and leaves prior data intact)
    means a trade the model no longer produces (e.g. a stale exit invalidated
    by a bug fix) doesn't linger forever. The previous upsert-only approach
    had no way to remove rows that stopped being generated, which is exactly
    how 5 fictional trades from a fixed phantom-date bug stayed in the table.

    backtest_open_positions is replaced with the same full-wipe pattern
    (ST-08, BLG-FEAT-54, AC-03) — a position that has since closed must not
    linger in the table past the next import.

    Idempotency (ST-09, EPIC-09, v7.7): this function is safe against
    double-run/retry by design. The DELETE+INSERT sequence executes inside
    a single get_db() transaction (commit only on success, rollback on any
    exception — see get_db()'s docstring) — a retry after a failed run simply
    re-runs the full replace against whatever the current DB state is, never
    partially applying. Concurrent overlapping runs (e.g. a manual
    workflow_dispatch while the scheduled cron run is still executing) are
    additionally guarded at the CI level by backtest.yml's `concurrency:`
    group, which queues rather than runs them in parallel — but even without
    that guard, Postgres's row-level locking on DELETE would serialize two
    concurrent transactions here, with the later-committing one's snapshot
    ending up authoritative (correct "most recent computation wins"
    semantics for a full-replace design). See
    docs/product/decisions/decisions--2026-07-21__release-v7.7--nightly-backtest-idempotency-audit.md.

    Before the wipe, the about-to-be-replaced aggregate (total_pnl_gbp,
    total_unrealized_pnl_gbp) is snapshotted into backtest_import_history —
    the full-replace pattern above means the prior night's totals would
    otherwise be unrecoverable, making it impossible to tell a legitimate
    unrealized-to-realized swing apart from an unexplained jump after the
    fact. Returned as previous_total_pnl_gbp / total_pnl_gbp_delta /
    previous_total_unrealized_pnl_gbp so import_backtest.py can print it.

    Returns a dict with 'trades_imported', 'years_imported', and
    'open_positions_imported' counts (plus their _deleted counterparts).
    """
    now = datetime.utcnow()
    trades_count = 0
    years_count = 0
    open_positions_count = 0
    open_positions = open_positions or []
    new_total_pnl_gbp = sum(t.get("pnl_gbp") or 0 for t in trades)
    new_total_unrealized_pnl_gbp = sum(p.get("unrealized_pnl_gbp") or 0 for p in open_positions)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COUNT(*) AS c, COALESCE(SUM(pnl_gbp), 0) AS total, MAX(imported_at) AS ts
                FROM backtest_trades
            """)
            prev_trades = cur.fetchone()
            previous_total_pnl_gbp = None
            previous_total_unrealized_pnl_gbp = None
            if prev_trades and prev_trades["c"] > 0:
                cur.execute("""
                    SELECT COUNT(*) AS c, COALESCE(SUM(unrealized_pnl_gbp), 0) AS total
                    FROM backtest_open_positions
                """)
                prev_open = cur.fetchone()
                previous_total_pnl_gbp = float(prev_trades["total"])
                previous_total_unrealized_pnl_gbp = float(prev_open["total"]) if prev_open else None
                cur.execute("""
                    INSERT INTO backtest_import_history (
                        imported_at, trades_count, total_pnl_gbp,
                        open_positions_count, total_unrealized_pnl_gbp
                    ) VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (imported_at) DO NOTHING
                """, (
                    prev_trades["ts"],
                    prev_trades["c"],
                    previous_total_pnl_gbp,
                    prev_open["c"] if prev_open else 0,
                    previous_total_unrealized_pnl_gbp,
                ))

            cur.execute("DELETE FROM backtest_trades")
            trades_deleted = cur.rowcount
            cur.execute("DELETE FROM backtest_yearly_performance")
            years_deleted = cur.rowcount
            cur.execute("DELETE FROM backtest_open_positions")
            open_positions_deleted = cur.rowcount
            for trade in trades:
                cur.execute("""
                    INSERT INTO backtest_trades (
                        ticker, entry_date, exit_date, holding_days,
                        entry_price, exit_price, pnl_gbp, pnl_pct,
                        market, exit_reason, was_profitable, entry_year, imported_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (ticker, entry_date, exit_date) DO UPDATE SET
                        holding_days = EXCLUDED.holding_days,
                        entry_price = EXCLUDED.entry_price,
                        exit_price = EXCLUDED.exit_price,
                        pnl_gbp = EXCLUDED.pnl_gbp,
                        pnl_pct = EXCLUDED.pnl_pct,
                        market = EXCLUDED.market,
                        exit_reason = EXCLUDED.exit_reason,
                        was_profitable = EXCLUDED.was_profitable,
                        entry_year = EXCLUDED.entry_year,
                        imported_at = EXCLUDED.imported_at
                """, (
                    trade.get("ticker"),
                    trade.get("entry_date"),
                    trade.get("exit_date"),
                    trade.get("holding_days"),
                    trade.get("entry_price"),
                    trade.get("exit_price"),
                    trade.get("pnl_gbp"),
                    trade.get("pnl_pct"),
                    trade.get("market", "US"),
                    trade.get("exit_reason"),
                    trade.get("was_profitable"),
                    trade.get("entry_year"),
                    now,
                ))
                trades_count += 1
            for row in yearly_performance:
                cur.execute("""
                    INSERT INTO backtest_yearly_performance (
                        entry_year, num_trades, avg_pnl_gbp, total_pnl_gbp,
                        avg_hold_days, win_rate_pct, imported_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (entry_year) DO UPDATE SET
                        num_trades = EXCLUDED.num_trades,
                        avg_pnl_gbp = EXCLUDED.avg_pnl_gbp,
                        total_pnl_gbp = EXCLUDED.total_pnl_gbp,
                        avg_hold_days = EXCLUDED.avg_hold_days,
                        win_rate_pct = EXCLUDED.win_rate_pct,
                        imported_at = EXCLUDED.imported_at
                """, (
                    row.get("entry_year"),
                    row.get("num_trades"),
                    row.get("avg_pnl_gbp"),
                    row.get("total_pnl_gbp"),
                    row.get("avg_hold_days"),
                    row.get("win_rate_pct"),
                    now,
                ))
                years_count += 1
            for pos in open_positions:
                cur.execute("""
                    INSERT INTO backtest_open_positions (
                        ticker, entry_date, entry_price, current_price,
                        unrealized_pnl_gbp, unrealized_pnl_pct, market, imported_at
                    ) VALUES (
                        %s, %s, %s, %s, %s, %s, %s, %s
                    )
                    ON CONFLICT (ticker, entry_date) DO UPDATE SET
                        entry_price = EXCLUDED.entry_price,
                        current_price = EXCLUDED.current_price,
                        unrealized_pnl_gbp = EXCLUDED.unrealized_pnl_gbp,
                        unrealized_pnl_pct = EXCLUDED.unrealized_pnl_pct,
                        market = EXCLUDED.market,
                        imported_at = EXCLUDED.imported_at
                """, (
                    pos.get("ticker"),
                    pos.get("entry_date"),
                    pos.get("entry_price"),
                    pos.get("current_price"),
                    pos.get("unrealized_pnl_gbp"),
                    pos.get("unrealized_pnl_pct"),
                    pos.get("market", "US"),
                    now,
                ))
                open_positions_count += 1
        conn.commit()
    return {
        "trades_imported": trades_count,
        "years_imported": years_count,
        "open_positions_imported": open_positions_count,
        "trades_deleted": trades_deleted,
        "years_deleted": years_deleted,
        "open_positions_deleted": open_positions_deleted,
        "imported_at": now.isoformat() + "Z",
        "previous_total_pnl_gbp": previous_total_pnl_gbp,
        "total_pnl_gbp_delta": (
            round(new_total_pnl_gbp - previous_total_pnl_gbp, 2)
            if previous_total_pnl_gbp is not None else None
        ),
        "previous_total_unrealized_pnl_gbp": previous_total_unrealized_pnl_gbp,
    }


def get_backtest_trades(
    year_filter: Optional[int] = None,
    market_filter: Optional[str] = None,
) -> List[Dict]:
    """Return backtest trades filtered by year and/or market."""
    conditions = []
    params: List = []
    if year_filter is not None:
        conditions.append("entry_year = %s")
        params.append(year_filter)
    if market_filter and market_filter.upper() != "ALL":
        conditions.append("market = %s")
        params.append(market_filter.upper())
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT * FROM backtest_trades {where} ORDER BY entry_date ASC",
                params,
            )
            return [dict(r) for r in cur.fetchall()]


def get_backtest_open_positions(market_filter: Optional[str] = None) -> Dict:
    """Return current open (unrealized) backtest positions for Panel 0.

    ST-08 (BLG-FEAT-54, EPIC-03, v6.4). No year filter — open positions are
    current-state, not historical-per-year data (per ux_spec.md "Filter
    Interaction"). days_held is derived live from entry_date rather than
    stored, so it stays correct between imports.
    """
    conditions = []
    params: List = []
    if market_filter and market_filter.upper() != "ALL":
        conditions.append("market = %s")
        params.append(market_filter.upper())
    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT
                    ticker, market, entry_date, entry_price, current_price,
                    unrealized_pnl_gbp, unrealized_pnl_pct,
                    (CURRENT_DATE - entry_date) AS days_held
                FROM backtest_open_positions
                {where}
                ORDER BY unrealized_pnl_pct DESC NULLS LAST
            """, params)
            positions = [dict(r) for r in cur.fetchall()]

            cur.execute(f"""
                SELECT
                    COUNT(*) AS count,
                    ROUND(SUM(unrealized_pnl_gbp)::numeric, 2) AS total_unrealized_pnl_gbp
                FROM backtest_open_positions
                {where}
            """, params)
            summary_row = cur.fetchone()

    return {
        "open_positions": positions,
        "summary": {
            "count": summary_row["count"] if summary_row else 0,
            "total_unrealized_pnl_gbp": summary_row["total_unrealized_pnl_gbp"] if summary_row else None,
        },
    }


def get_backtest_summary(
    year_filter: Optional[int] = None,
    market_filter: Optional[str] = None,
) -> Dict:
    """Return aggregated backtest stats and yearly breakdown for the Strategy Benchmark page.

    backtest_stats covers Panel 1 stats. yearly_breakdown covers Panel 2.
    """
    trade_conditions = []
    trade_params: List = []
    if year_filter is not None:
        trade_conditions.append("entry_year = %s")
        trade_params.append(year_filter)
    if market_filter and market_filter.upper() != "ALL":
        trade_conditions.append("market = %s")
        trade_params.append(market_filter.upper())
    where = ("WHERE " + " AND ".join(trade_conditions)) if trade_conditions else ""

    with get_db() as conn:
        with conn.cursor() as cur:
            # Panel 1 aggregated stats from backtest_trades
            cur.execute(f"""
                SELECT
                    COUNT(*) AS total_trades,
                    ROUND(
                        100.0 * SUM(CASE WHEN was_profitable THEN 1 ELSE 0 END)
                        / NULLIF(COUNT(*), 0), 1
                    ) AS win_rate_pct,
                    ROUND(AVG(pnl_gbp)::numeric, 2) AS avg_pnl_gbp,
                    ROUND(SUM(pnl_gbp)::numeric, 2) AS total_pnl_gbp,
                    ROUND(AVG(holding_days)::numeric, 1) AS avg_hold_days
                FROM backtest_trades {where}
            """, trade_params)
            row = cur.fetchone()
            backtest_stats = dict(row) if row and row["total_trades"] else None

            # Panel 2 yearly breakdown
            yearly_conditions = []
            yearly_params: List = []
            cur.execute("""
                SELECT entry_year, num_trades, avg_pnl_gbp, total_pnl_gbp,
                       avg_hold_days, win_rate_pct
                FROM backtest_yearly_performance
                ORDER BY entry_year ASC
            """)
            yearly_breakdown = [dict(r) for r in cur.fetchall()]

            # Last imported_at
            #
            # ST-03 (BLG-OPS-143, EPIC-01, v8.8): imported_at is TIMESTAMPTZ, so
            # psycopg2 returns a timezone-aware datetime whose .isoformat() already
            # ends in "+00:00" — naively appending "Z" (as elsewhere in this file,
            # where the source datetime is naive) produced a malformed double-suffixed
            # string ("...+00:00Z"), which is not valid ISO-8601 and made
            # `new Date(...)` return Invalid Date on the frontend. Strip any tzinfo
            # after normalising to UTC before appending "Z", so this always matches
            # the single-suffix format the frontend (and every other timestamp in
            # this API) expects.
            cur.execute("SELECT MAX(imported_at) AS last_imported FROM backtest_trades")
            ts_row = cur.fetchone()
            last_imported_at = None
            if ts_row and ts_row["last_imported"]:
                ts = ts_row["last_imported"]
                if ts.tzinfo is not None:
                    ts = ts.astimezone(timezone.utc).replace(tzinfo=None)
                last_imported_at = ts.isoformat() + "Z"

            # Available years for filter dropdown
            cur.execute(
                "SELECT DISTINCT entry_year FROM backtest_trades ORDER BY entry_year ASC"
            )
            available_years = [r["entry_year"] for r in cur.fetchall()]

    return {
        "last_imported_at": last_imported_at,
        "backtest_stats": backtest_stats,
        "yearly_breakdown": yearly_breakdown,
        "available_years": available_years,
    }


def get_actual_stats_for_benchmark(
    portfolio_id: str,
    year_filter: Optional[int] = None,
    market_filter: Optional[str] = None,
) -> Optional[Dict]:
    """Return live trade stats for Panel 1 comparison.

    Returns None if no live trades match the filter (frontend shows '—' per AC-03).
    """
    conditions = ["portfolio_id = %s"]
    params: List = [portfolio_id]
    if year_filter is not None:
        conditions.append("EXTRACT(YEAR FROM entry_date) = %s")
        params.append(year_filter)
    if market_filter and market_filter.upper() != "ALL":
        conditions.append("market = %s")
        params.append(market_filter.upper())
    where = "WHERE " + " AND ".join(conditions)
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT
                    COUNT(*) AS total_trades,
                    ROUND(
                        100.0 * SUM(CASE WHEN pnl > 0 THEN 1 ELSE 0 END)
                        / NULLIF(COUNT(*), 0), 1
                    ) AS win_rate_pct,
                    ROUND(AVG(pnl)::numeric, 2) AS avg_pnl_gbp,
                    ROUND(SUM(pnl)::numeric, 2) AS total_pnl_gbp,
                    ROUND(AVG(holding_days)::numeric, 1) AS avg_hold_days
                FROM trade_history {where}
            """, params)
            row = cur.fetchone()
            if row is None or row["total_trades"] == 0:
                return None
            return dict(row)
        conn.commit()


# ============================================================================
# IDEMPOTENCY KEYS (ST-03, EPIC-01, v7.10, BLG-BE-76)
# ============================================================================

@ensure_once
def ensure_idempotency_keys_table() -> None:
    """Create idempotency_keys table if it does not exist (idempotent).

    Generic, additive, opt-in store for state-mutating POST endpoints. Only
    touched when a caller supplies an idempotency_key (see
    utils/idempotency.py::replay_or_create) — endpoints that never receive
    one never call this function, so behaviour is unchanged when the key is
    absent (RISK-02).
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS idempotency_keys (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL,
                    endpoint VARCHAR(100) NOT NULL,
                    idempotency_key VARCHAR(200) NOT NULL,
                    response_body JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    UNIQUE (portfolio_id, endpoint, idempotency_key)
                )
            """)
            enable_rls(cur, "idempotency_keys")
        conn.commit()


class IdempotencyClaim:
    """What claim_idempotency_key() found: `response` is the stored response of an
    earlier request with the key, or None when this request now owns the key."""

    def __init__(self, cur, row_id, response):
        self._cur, self._row_id, self.response = cur, row_id, response

    def store(self, response_body: Dict) -> None:
        import json
        self._cur.execute(
            "UPDATE idempotency_keys SET response_body = %s::jsonb WHERE id = %s",
            (json.dumps(response_body, default=str), self._row_id),
        )


@contextmanager
def claim_idempotency_key(portfolio_id: str, endpoint: str, idempotency_key: str):
    """Own (portfolio_id, endpoint, idempotency_key) for the length of the block
    (ST-62, BLG-BE-244, v9.23).

    The key's row is inserted first and committed only when the block ends, so the
    unique constraint makes an overlapping request with the same key wait at its own
    insert. It then finds the stored response. When the block raises, the row is rolled
    back and the waiting request runs instead. The block's other work uses its own
    connections, as before."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO idempotency_keys (portfolio_id, endpoint, idempotency_key, response_body)
                   VALUES (%s, %s, %s, '{}'::jsonb)
                   ON CONFLICT (portfolio_id, endpoint, idempotency_key) DO NOTHING
                   RETURNING id""",
                (portfolio_id, endpoint, idempotency_key),
            )
            row = cur.fetchone()
            if row is not None:
                yield IdempotencyClaim(cur, row["id"], None)
                return
            cur.execute(
                """SELECT response_body FROM idempotency_keys
                   WHERE portfolio_id = %s AND endpoint = %s AND idempotency_key = %s""",
                (portfolio_id, endpoint, idempotency_key),
            )
            yield IdempotencyClaim(cur, None, cur.fetchone()["response_body"])


# ---------------------------------------------------------------------------
# ST-07 (BLG-FEAT-89, EPIC-02, v8.9) — Backtest Rule Change runs
#
# Persists each in-app candidate-rule backtest run (Strategy Benchmark page,
# "Backtest Rule Change" tab) for later audit per AC-03. Independent of the
# backtest_trades/backtest_yearly_performance tables above, which store the
# imported *live-rule* production_strategy.py CSV snapshot — these runs are
# generated in-app, on demand, per candidate parameter set.
# ---------------------------------------------------------------------------

@ensure_once
def ensure_backtest_rule_run_tables():
    """Create backtest_rule_runs table (idempotent)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS backtest_rule_runs (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    initiated_by VARCHAR(100),
                    rule_diff_summary TEXT NOT NULL,
                    candidate_params JSONB NOT NULL,
                    live_params JSONB NOT NULL,
                    universe_tickers JSONB NOT NULL,
                    universe_start_date DATE NOT NULL,
                    universe_end_date DATE NOT NULL,
                    candidate_result JSONB NOT NULL,
                    live_result JSONB NOT NULL,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "backtest_rule_runs")
        conn.commit()


def create_backtest_rule_run(
    initiated_by: Optional[str],
    rule_diff_summary: str,
    candidate_params: Dict,
    live_params: Dict,
    universe_tickers: List[str],
    universe_start_date: str,
    universe_end_date: str,
    candidate_result: Dict,
    live_result: Dict,
) -> Dict:
    """Persist a completed backtest rule-change run. Returns the created row
    (id, created_at) for the caller to include in its API response."""
    import json as _json
    ensure_backtest_rule_run_tables()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO backtest_rule_runs (
                    initiated_by, rule_diff_summary, candidate_params, live_params,
                    universe_tickers, universe_start_date, universe_end_date,
                    candidate_result, live_result
                ) VALUES (%s, %s, %s::jsonb, %s::jsonb, %s::jsonb, %s, %s, %s::jsonb, %s::jsonb)
                RETURNING id, created_at
                """,
                (
                    initiated_by,
                    rule_diff_summary,
                    _json.dumps(candidate_params, default=str),
                    _json.dumps(live_params, default=str),
                    _json.dumps(universe_tickers, default=str),
                    universe_start_date,
                    universe_end_date,
                    _json.dumps(candidate_result, default=str),
                    _json.dumps(live_result, default=str),
                ),
            )
            row = cur.fetchone()
        conn.commit()
    return dict(row)


def get_backtest_rule_runs(limit: int = 20, offset: int = 0) -> List[Dict]:
    """Run History list — most recent first, summary fields only (no full
    result payload, to keep the list endpoint light). AC-03.

    `offset` added (ST-10, EPIC-03, v9.6, BLG-BE-118) to allow paging past
    the first page of runs; caller (routers.backtest_rule_change) validates
    both params are non-negative before this is called."""
    ensure_backtest_rule_run_tables()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, initiated_by, rule_diff_summary, universe_start_date,
                       universe_end_date, jsonb_array_length(universe_tickers) AS universe_size,
                       candidate_result, live_result, created_at
                FROM backtest_rule_runs
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
                """,
                (limit, offset),
            )
            return [dict(r) for r in cur.fetchall()]


def get_backtest_rule_run_by_id(run_id: str) -> Optional[Dict]:
    """Full run detail — re-view a prior run's stored output without
    re-running (AC-03: "expandable to re-view its stored output")."""
    ensure_backtest_rule_run_tables()
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM backtest_rule_runs WHERE id = %s", (run_id,))
            row = cur.fetchone()
    return dict(row) if row else None


# ---------------------------------------------------------------------------
# Weekly Digest raw-SQL consolidation (ST-11, BLG-BE-110, EPIC-02, v9.1)
#
# Moved verbatim from routers/digest.py — structural move only, no query
# rewrite, per stage4_backlog_slice.md#ST-11. database.py remains the sole
# SQL layer; routers/digest.py calls get_weekly_digest_data() instead of
# opening its own psycopg2 connection.
# ---------------------------------------------------------------------------

def get_weekly_digest_data(conn=None) -> Dict:
    """All raw data backing GET /digest/weekly — see routers/digest.py for
    field semantics. Opens its own connection via get_db() unless `conn` is
    supplied by the caller."""
    if conn is not None:
        return _fetch_weekly_digest_data(conn)
    with get_db() as conn:
        return _fetch_weekly_digest_data(conn)


LOOP_EVENT_TYPES = ("weekly_digest_opened", "due_today_action")


def iso_week_start_utc(now_utc: datetime) -> datetime:
    """Monday 00:00 UTC of the ISO week containing `now_utc` (§Core Loop Metrics)."""
    day = now_utc.astimezone(timezone.utc).date()
    monday = day - timedelta(days=day.weekday())
    return datetime.combine(monday, datetime.min.time(), tzinfo=timezone.utc)


def _fetch_weekly_loop_counts(conn, cursor, now_utc: datetime) -> Dict:
    """The five core-loop step counts for the current ISO week (ST-17).

    Each count is an int, or None when its query fails (never 0 for a
    failure); a failed query is rolled back so the next one can run. Naive
    TIMESTAMP columns are compared with a naive UTC value, TIMESTAMPTZ
    columns with an aware one, and signal_date (DATE) with the Monday date.
    """
    week_start = iso_week_start_utc(now_utc)
    week_start_naive = week_start.replace(tzinfo=None)
    queries = {
        "signals": ("SELECT COUNT(DISTINCT (ticker, market)) AS n FROM signals WHERE signal_date >= %s",
                    week_start.date()),
        "plans": ("SELECT COUNT(*) AS n FROM trade_plans WHERE created_at >= %s", week_start),
        "entries": ("SELECT COUNT(*) AS n FROM positions WHERE created_at >= %s", week_start_naive),
        "reflections": ("SELECT COUNT(*) AS n FROM trade_reflections WHERE created_at >= %s", week_start_naive),
        "reviews": ("SELECT COUNT(DISTINCT (created_at AT TIME ZONE 'UTC')::date) AS n FROM loop_events "
                    "WHERE event_type = 'weekly_digest_opened' AND created_at >= %s", week_start),
    }
    loop = {"week_start": week_start.date().isoformat()}
    for step, (sql, param) in queries.items():
        try:
            cursor.execute(sql, (param,))
            row = cursor.fetchone()
            loop[step] = int(row["n"]) if row else 0
        except Exception as e:
            logger.warning("Could not compute loop count %s: %s", step, e)
            _rollback_quietly(conn)
            loop[step] = None
    return loop


def ensure_loop_events_table(conn=None) -> None:
    """Create loop_events if it does not exist (DS-43, ST-17)."""
    def _create(c):
        with c.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS loop_events (
                    id          BIGSERIAL PRIMARY KEY,
                    event_type  VARCHAR(40) NOT NULL
                                CHECK (event_type IN ('weekly_digest_opened', 'due_today_action')),
                    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "loop_events")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_loop_events_type_created
                ON loop_events (event_type, created_at)
            """)
        c.commit()
    if conn is not None:
        return _create(conn)
    with get_db() as conn:
        _create(conn)


def record_loop_event(event_type: str, conn=None) -> None:
    """Write one loop_events row (ST-17). Raises ValueError for an unknown type."""
    if event_type not in LOOP_EVENT_TYPES:
        raise ValueError(f"unknown event_type: {event_type}")

    def _insert(c):
        with c.cursor() as cur:
            cur.execute("INSERT INTO loop_events (event_type) VALUES (%s)", (event_type,))
        c.commit()
    if conn is not None:
        return _insert(conn)
    with get_db() as conn:
        _insert(conn)


def _rollback_quietly(conn) -> None:
    """Clear an aborted transaction so the digest's later queries can run.

    On Postgres one failed statement aborts the transaction; every later query
    then fails with "current transaction is aborted". The digest's queries are
    read-only, so rolling back loses nothing."""
    try:
        conn.rollback()
    except Exception as e:  # pragma: no cover — a closed connection
        logger.warning("Weekly digest rollback failed: %s", e)


def _fetch_weekly_digest_data(conn) -> Dict:
    cursor = conn.cursor()
    now_utc = datetime.now(timezone.utc)
    cutoff_7d = now_utc - timedelta(days=7)
    cutoff_7d_date = cutoff_7d.date()

    # 1. Realised P&L — trades closed in the last 7 days
    cursor.execute("""
        SELECT COALESCE(SUM(pnl), 0) AS realised_pnl_7d
        FROM trade_history
        WHERE exit_date >= %s
    """, (cutoff_7d_date,))
    row = cursor.fetchone()
    realised_pnl_7d = round(float(row["realised_pnl_7d"]), 2) if row else 0.0

    # 2. Unrealised P&L delta — portfolio snapshot comparison
    #    current_unrealised - unrealised_7d_ago
    unrealised_pnl_delta_7d = None
    try:
        cursor.execute("""
            SELECT unrealised_pnl
            FROM portfolio_history
            WHERE unrealised_pnl IS NOT NULL
            ORDER BY snapshot_date DESC
            LIMIT 1
        """)
        latest = cursor.fetchone()

        cursor.execute("""
            SELECT unrealised_pnl
            FROM portfolio_history
            WHERE snapshot_date <= %s
              AND unrealised_pnl IS NOT NULL
            ORDER BY snapshot_date DESC
            LIMIT 1
        """, (cutoff_7d_date,))
        seven_days_ago = cursor.fetchone()

        if latest and seven_days_ago:
            unrealised_pnl_delta_7d = round(
                float(latest["unrealised_pnl"]) - float(seven_days_ago["unrealised_pnl"]),
                2,
            )
    except Exception as e:
        logger.warning("Could not compute unrealised_pnl_delta_7d: %s", e)
        _rollback_quietly(conn)

    # 3. Alerts fired and dismissed in last 7 days. Null, not 0, when the
    #    query fails (EPIC-03 pre-PR review: the page shows "Not available").
    alerts_fired_7d = None
    alerts_dismissed_7d = None
    try:
        cursor.execute("""
            SELECT
                COUNT(*) AS fired,
                COUNT(CASE WHEN read = TRUE THEN 1 END) AS dismissed
            FROM notifications
            WHERE created_at >= %s
        """, (cutoff_7d,))
        alert_row = cursor.fetchone()
        alerts_fired_7d = int(alert_row["fired"]) if alert_row else 0
        alerts_dismissed_7d = int(alert_row["dismissed"]) if alert_row else 0
    except Exception as e:
        logger.warning("Could not compute alert counts: %s", e)
        _rollback_quietly(conn)

    # 3b. Red flags in the last 7 days (ST-16, v9.18, Product Owner decision
    #     2026-11-18): red_flag_events rows created in the same rolling window
    #     as the alert counts. Null, not 0, when the query fails.
    red_flags_7d = None
    try:
        cursor.execute("""
            SELECT COUNT(*) AS red_flags
            FROM red_flag_events
            WHERE created_at >= %s
        """, (cutoff_7d,))
        flag_row = cursor.fetchone()
        red_flags_7d = int(flag_row["red_flags"]) if flag_row else 0
    except Exception as e:
        logger.warning("Could not compute red_flags_7d: %s", e)
        _rollback_quietly(conn)

    # 4. Journal completion rate (ST-14, v9.18, BLG-SPEC-204) — same predicate
    #    as get_compliance_core_counts (metrics_definitions.md §Journal
    #    Completion Rate), so the digest and Performance → Compliance agree.
    #    current: all closed trades; 7d ago: trades closed BEFORE the window.
    #    The trade counts let the page tell "no closed trades" from "no notes"
    #    (both rates are 0.0 then).
    #    On a failed query the rate and its count are None (null), never 0:
    #    the contract reads closed_trades_total = 0 as "no closed trades".
    journal_completion_rate_current = None
    journal_completion_rate_7d_ago = None
    closed_trades_total = None
    closed_trades_total_7d_ago = None
    journal_sql = """
            SELECT
                COUNT(*) AS total,
                COUNT(CASE
                    WHEN (entry_note IS NOT NULL AND entry_note != '')
                      OR (exit_note  IS NOT NULL AND exit_note  != '')
                    THEN 1 END) AS with_notes
            FROM trade_history
        """

    def _journal_rate(where_sql="", params=None):
        cursor.execute(journal_sql + where_sql, params)
        row = cursor.fetchone()
        total = int(row["total"]) if row else 0
        rate = round(int(row["with_notes"]) / total * 100, 1) if total > 0 else 0.0
        return rate, total

    try:
        journal_completion_rate_current, closed_trades_total = _journal_rate()
    except Exception as e:
        logger.warning("Could not compute journal completion rate: %s", e)
        _rollback_quietly(conn)
    try:
        journal_completion_rate_7d_ago, closed_trades_total_7d_ago = _journal_rate(
            "WHERE exit_date < %s", (cutoff_7d_date,)
        )
    except Exception as e:
        logger.warning("Could not compute journal completion rate 7 days ago: %s", e)
        _rollback_quietly(conn)

    # 5. Staleness — hours since last portfolio snapshot
    staleness_hours = None
    try:
        cursor.execute("""
            SELECT snapshot_date
            FROM portfolio_history
            ORDER BY snapshot_date DESC
            LIMIT 1
        """)
        snap_row = cursor.fetchone()
        if snap_row and snap_row["snapshot_date"]:
            snap_dt = datetime.combine(
                snap_row["snapshot_date"],
                datetime.min.time(),
                tzinfo=timezone.utc,
            )
            delta = now_utc - snap_dt
            staleness_hours = round(delta.total_seconds() / 3600, 1)
    except Exception as e:
        logger.warning("Could not compute staleness_hours: %s", e)
        _rollback_quietly(conn)

    # 6. This week's loop (ST-17, v9.18, BLG-FEAT-103) — metrics_definitions.md
    #    §Core Loop Metrics: five counts for the current ISO week in UTC.
    loop = _fetch_weekly_loop_counts(conn, cursor, now_utc)

    return {
        "loop": loop,
        "realised_pnl_7d": realised_pnl_7d,
        "unrealised_pnl_delta_7d": unrealised_pnl_delta_7d,
        "alerts_fired_7d": alerts_fired_7d,
        "alerts_dismissed_7d": alerts_dismissed_7d,
        "journal_completion_rate_current": journal_completion_rate_current,
        "journal_completion_rate_7d_ago": journal_completion_rate_7d_ago,
        "closed_trades_total": closed_trades_total,
        "closed_trades_total_7d_ago": closed_trades_total_7d_ago,
        # Deprecated aliases (ST-14): same values as journal_completion_rate_*,
        # except that they keep their old 0.0 (never null) on a failed query.
        "compliance_score_current": journal_completion_rate_current if journal_completion_rate_current is not None else 0.0,
        "compliance_score_7d_ago": journal_completion_rate_7d_ago if journal_completion_rate_7d_ago is not None else 0.0,
        "red_flags_7d": red_flags_7d,
        "staleness_hours": staleness_hours,
        "as_of_utc": now_utc.isoformat(),
    }


# ---------------------------------------------------------------------------
# Analytics raw-SQL consolidation (ST-11, BLG-BE-110, EPIC-02, v9.1)
#
# Moved verbatim from routers/analytics.py — structural move only, no query
# rewrite, per stage4_backlog_slice.md#ST-11. database.py remains the sole
# SQL layer; routers/analytics.py calls these functions instead of opening
# its own psycopg2 connection. Each function accepts an optional `conn` so
# callers that need several of these in one request (e.g. GET
# /analytics/metrics) can share a single connection, matching the original
# router code's connection-reuse behaviour.
# ---------------------------------------------------------------------------

# The portfolio get_portfolio() returns. The analytics reads filter on it, as GET /trades
# does (ST-60, BLG-BE-242, v9.23).
_MAIN_PORTFOLIO = "(SELECT id FROM portfolios LIMIT 1)"


def _build_trades_for_charts_with_join(cursor, since_date) -> list:
    """
    Attempt to build trades_for_charts with stop_price via positions JOIN.

    Returns list of trade dicts with stop_price populated from
    positions.initial_stop. If the position_id column does not exist in
    trade_history (migration pending), falls back to returning all trades
    with stop_price: null so analytics loads without error.
    """
    try:
        if since_date:
            cursor.execute(f"""
                SELECT
                    th.id,
                    th.ticker,
                    th.market,
                    th.entry_date,
                    th.exit_date,
                    th.entry_price,
                    th.exit_price,
                    th.shares,
                    CASE WHEN p.initial_stop IS NOT NULL
                              AND p.initial_stop < th.entry_price
                         THEN p.initial_stop
                         ELSE NULL
                    END AS stop_price,
                    th.pnl,
                    th.pnl_pct      AS pnl_percent,
                    th.exit_reason,
                    th.holding_days,
                    th.tags
                FROM trade_history th
                LEFT JOIN positions p ON th.position_id = p.id
                WHERE th.portfolio_id = {_MAIN_PORTFOLIO} AND th.exit_date >= %s
                ORDER BY th.exit_date ASC
            """, (since_date,))
        else:
            cursor.execute(f"""
                SELECT
                    th.id,
                    th.ticker,
                    th.market,
                    th.entry_date,
                    th.exit_date,
                    th.entry_price,
                    th.exit_price,
                    th.shares,
                    CASE WHEN p.initial_stop IS NOT NULL
                              AND p.initial_stop < th.entry_price
                         THEN p.initial_stop
                         ELSE NULL
                    END AS stop_price,
                    th.pnl,
                    th.pnl_pct      AS pnl_percent,
                    th.exit_reason,
                    th.holding_days,
                    th.tags
                FROM trade_history th
                LEFT JOIN positions p ON th.position_id = p.id
                WHERE th.portfolio_id = {_MAIN_PORTFOLIO}
                ORDER BY th.exit_date ASC
            """)

        trades_for_charts = []
        for row in cursor.fetchall():
            stop = row['stop_price']
            trades_for_charts.append({
                'id':           str(row['id']) if row['id'] else '',
                'ticker':       row['ticker'],
                'market':       row['market'],
                'entry_date':   row['entry_date'].isoformat() if row['entry_date'] else None,
                'exit_date':    row['exit_date'].isoformat() if row['exit_date'] else None,
                'entry_price':  round(float(row['entry_price']), 4) if row['entry_price'] else 0,
                'exit_price':   round(float(row['exit_price']), 4) if row['exit_price'] else 0,
                'shares':       round(float(row['shares']), 4) if row['shares'] else None,
                'stop_price':   round(float(stop), 4) if stop is not None else None,
                'pnl':          round(float(row['pnl']), 2) if row['pnl'] else 0,
                'pnl_percent':  round(float(row['pnl_percent']), 2) if row['pnl_percent'] else 0,
                'exit_reason':  row['exit_reason'],
                'holding_days': int(row['holding_days']) if row['holding_days'] else 0,
                'tags':         row['tags'] or None,
            })
        return trades_for_charts

    except psycopg2.errors.UndefinedColumn:
        # position_id column not yet in live trade_history table.
        # Migration (migration_add_position_id.sql) has not run yet.
        # Roll back the failed transaction so the cursor is still usable,
        # then fall back to trades without stop_price (all null).
        cursor.connection.rollback()
        print(
            "BLG-TECH-07: trade_history.position_id column not found. "
            "Run migration_add_position_id.sql to enable stop_price JOIN. "
            "Returning trades_for_charts with stop_price: null."
        )
        return _build_trades_for_charts_no_join(cursor, since_date)


def _build_trades_for_charts_no_join(cursor, since_date) -> list:
    """
    Fallback: trades_for_charts without stop_price (all null).
    Used when position_id migration has not yet run.
    """
    if since_date:
        cursor.execute(f"""
            SELECT
                id, ticker, market, entry_date, exit_date,
                entry_price, exit_price, shares, pnl, pnl_pct AS pnl_percent,
                exit_reason, holding_days, tags
            FROM trade_history
            WHERE portfolio_id = {_MAIN_PORTFOLIO} AND exit_date >= %s
            ORDER BY exit_date ASC
        """, (since_date,))
    else:
        cursor.execute(f"""
            SELECT
                id, ticker, market, entry_date, exit_date,
                entry_price, exit_price, shares, pnl, pnl_pct AS pnl_percent,
                exit_reason, holding_days, tags
            FROM trade_history
            WHERE portfolio_id = {_MAIN_PORTFOLIO}
            ORDER BY exit_date ASC
        """)

    trades_for_charts = []
    for row in cursor.fetchall():
        trades_for_charts.append({
            'id':           str(row['id']) if row['id'] else '',
            'ticker':       row['ticker'],
            'market':       row['market'],
            'entry_date':   row['entry_date'].isoformat() if row['entry_date'] else None,
            'exit_date':    row['exit_date'].isoformat() if row['exit_date'] else None,
            'entry_price':  round(float(row['entry_price']), 4) if row['entry_price'] else 0,
            'exit_price':   round(float(row['exit_price']), 4) if row['exit_price'] else 0,
            'shares':       round(float(row['shares']), 4) if row['shares'] else None,
            'stop_price':   None,  # not available without position_id migration
            'pnl':          round(float(row['pnl']), 2) if row['pnl'] else 0,
            'pnl_percent':  round(float(row['pnl_percent']), 2) if row['pnl_percent'] else 0,
            'exit_reason':  row['exit_reason'],
            'holding_days': int(row['holding_days']) if row['holding_days'] else 0,
            'tags':         row['tags'] or None,
        })
    return trades_for_charts


def get_trades_for_charts(since_date=None, conn=None) -> list:
    """Public entry point for _build_trades_for_charts_with_join (with its
    built-in no-join fallback). Used by GET /analytics/metrics, /cohort, and
    /r-multiple-distribution."""
    if conn is not None:
        with conn.cursor() as cur:
            return _build_trades_for_charts_with_join(cur, since_date)
    with get_db() as conn:
        with conn.cursor() as cur:
            return _build_trades_for_charts_with_join(cur, since_date)


def get_min_trades_for_analytics(conn=None) -> int:
    """min_trades_for_analytics setting, defaulting to 10 if unset."""
    def _fetch(c):
        with c.cursor() as cur:
            cur.execute("""
                SELECT min_trades_for_analytics
                FROM settings
                ORDER BY created_at DESC
                LIMIT 1
            """)
            row = cur.fetchone()
            return int(row['min_trades_for_analytics']) if row else 10
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_trade_history_for_analytics_metrics(conn=None) -> list:
    """Full trade_history rows (raw, unformatted) for GET /analytics/metrics.

    ST-18 (v9.19): LEFT JOINs positions for the full-precision entry rate
    (position_fx_rate) used by the US price and currency split; a row with no
    linked position gets NULL and the split falls back to entry_fx_rate.
    """
    def _fetch(c):
        with c.cursor() as cur:
            cur.execute(f"""
                SELECT
                    th.id, th.ticker, th.market, th.entry_date, th.exit_date, th.shares,
                    th.entry_price, th.exit_price, th.pnl, th.pnl_pct, th.exit_reason,
                    th.holding_days, th.entry_note, th.exit_note, th.tags,
                    th.entry_fx_rate, th.total_cost, th.entry_fees, th.exit_fees,
                    p.fx_rate AS position_fx_rate
                FROM trade_history th
                LEFT JOIN positions p ON th.position_id = p.id
                WHERE th.portfolio_id = {_MAIN_PORTFOLIO}
                ORDER BY th.exit_date ASC
            """)
            return cur.fetchall()
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_portfolio_history_for_analytics(conn=None) -> list:
    """Full portfolio_history rows (raw, unformatted) for GET /analytics/metrics.
    Returns [] if the table does not exist or on any other fetch error
    (matches the original router's graceful-degradation behaviour)."""
    def _fetch(c):
        try:
            with c.cursor() as cur:
                cur.execute(f"""
                    SELECT
                        snapshot_date, total_value, cash_balance,
                        positions_value, total_pnl, position_count
                    FROM portfolio_history
                    WHERE portfolio_id = {_MAIN_PORTFOLIO}
                    ORDER BY snapshot_date ASC
                """)
                return cur.fetchall()
        except psycopg2.errors.UndefinedTable:
            c.rollback()
            print("portfolio_history table not found, using empty history")
            return []
        except Exception as e:
            c.rollback()
            print(f"Error fetching portfolio history: {e}")
            return []
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_compliance_core_counts(conn=None) -> dict:
    """total_trades / trades_with_notes / stop_exits for GET /analytics/compliance-metrics."""
    def _fetch(c):
        with c.cursor() as cur:
            cur.execute(f"""
                SELECT
                    COUNT(*)                                                   AS total_trades,
                    COUNT(CASE
                        WHEN (entry_note IS NOT NULL AND entry_note != '')
                          OR (exit_note  IS NOT NULL AND exit_note  != '')
                        THEN 1 END)                                            AS trades_with_notes,
                    COUNT(CASE
                        WHEN exit_reason IN ('Stop Loss Hit', 'Trailing Stop')
                        THEN 1 END)                                            AS stop_exits
                FROM trade_history
                WHERE portfolio_id = {_MAIN_PORTFOLIO}
            """)
            return cur.fetchone()
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_position_size_entry_ratios(conn=None) -> list:
    """Raw (total_cost, portfolio_value_at_entry) pairs for
    GET /analytics/compliance-metrics' avg_position_size_pct calculation.
    Ratio math stays in the router — this only does the DB round-trip."""
    def _fetch(c):
        with c.cursor() as cur:
            cur.execute(f"""
                SELECT
                    th.total_cost,
                    (
                        SELECT ph.total_value
                        FROM portfolio_history ph
                        WHERE ph.portfolio_id = th.portfolio_id AND ph.snapshot_date <= th.entry_date
                        ORDER BY ph.snapshot_date DESC
                        LIMIT 1
                    ) AS portfolio_value_at_entry
                FROM trade_history th
                WHERE th.portfolio_id = {_MAIN_PORTFOLIO}
            """)
            return cur.fetchall()
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_open_positions_for_correlation(conn=None) -> list:
    """Open positions for GET /analytics/market-correlation."""
    def _fetch(c):
        with c.cursor() as cur:
            cur.execute("""
                SELECT p.id, p.ticker, p.market, p.shares, p.current_price, p.pnl
                FROM positions p
                JOIN portfolios port ON p.portfolio_id = port.id
                WHERE p.status = 'open'
                  AND p.shares > 0
            """)
            # ST-27 (BLG-BE-223, v9.18): shares × a post-split price needs the
            # split-adjusted share count.
            return apply_split_adjustments(cur, cur.fetchall())
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_validation_pass_rate_by_rule(since_iso, conn=None) -> dict:
    """validation_pass_rate_by_rule for GET /analytics/arc5-compliance."""
    def _fetch(c):
        result = {}
        try:
            with c.cursor() as cur:
                cur.execute("""
                    SELECT rule_type,
                           COUNT(*) FILTER (WHERE status = 'pass') AS pass_count,
                           COUNT(*) FILTER (WHERE status != 'pass') AS fail_count
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz
                    GROUP BY rule_type
                """, (since_iso,))
                for row in cur.fetchall():
                    total = int(row['pass_count']) + int(row['fail_count'])
                    pass_rate = round(int(row['pass_count']) / total, 4) if total else None
                    result[row['rule_type']] = {
                        "pass_rate": pass_rate,
                        "pass_count": int(row['pass_count']),
                        "fail_count": int(row['fail_count']),
                    }
        except psycopg2.errors.UndefinedTable:
            c.rollback()
            result = {}
        return result
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_top_rule_breach(since_iso, conn=None):
    """top_rule_breach (most frequently failing rule) for GET /analytics/arc5-compliance."""
    def _fetch(c):
        top_rule_breach = None
        try:
            with c.cursor() as cur:
                cur.execute("""
                    SELECT rule_type, COUNT(*) AS fail_count
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz
                      AND status = 'fail'
                    GROUP BY rule_type
                    ORDER BY fail_count DESC
                    LIMIT 1
                """, (since_iso,))
                row = cur.fetchone()
                if row:
                    top_rule_breach = row['rule_type']
        except psycopg2.errors.UndefinedTable:
            c.rollback()
        return top_rule_breach
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_events_per_week(week_ago_iso, conn=None) -> float:
    """events_per_week (red_flag_events in last 7 days) for GET /analytics/arc5-compliance."""
    def _fetch(c):
        try:
            with c.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) AS cnt
                    FROM red_flag_events
                    WHERE created_at >= %s::timestamptz
                """, (week_ago_iso,))
                row = cur.fetchone()
                events_count = int(row['cnt']) if row else 0
                return round(events_count / 7.0, 2)
        except psycopg2.errors.UndefinedTable:
            c.rollback()
            return 0.0
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_override_rate(week_ago_iso, conn=None):
    """override_rate (overrides / validation attempts, last 7 days) for GET /analytics/arc5-compliance."""
    def _fetch(c):
        try:
            with c.cursor() as cur:
                cur.execute("""
                    SELECT COUNT(*) AS overrides
                    FROM red_flag_events
                    WHERE created_at >= %s::timestamptz
                      AND event_type = 'pre_entry_override'
                """, (week_ago_iso,))
                row = cur.fetchone()
                overrides = int(row['overrides']) if row else 0

                cur.execute("""
                    SELECT COUNT(*) AS attempts
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz
                """, (week_ago_iso,))
                row = cur.fetchone()
                attempts = int(row['attempts']) if row else 0
                return round(overrides / attempts, 4) if attempts > 0 else None
        except psycopg2.errors.UndefinedTable:
            c.rollback()
            return None
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_trade_plan_adherence_rate(conn=None):
    """trade_plan_adherence_rate + total_closed_trades (all-time) for GET /analytics/arc5-compliance.

    Returns a dict {"rate": float|None, "total_trades": int|None} rather than a
    bare rate — total_trades (the all-time closed-trade count already computed
    here as the ratio's own denominator) is surfaced separately so the frontend
    can render a low-trade-volume advisory without a second query (ST-01,
    EPIC-01, v9.2, BLG-FEAT-44).

    total_trades is `0` for a genuine zero-trades portfolio (the `trade_history`
    table exists and is queryable, it is simply empty) and `None` when the
    table is missing/broken (UndefinedColumn/UndefinedTable) — these are not
    the same state and must not be conflated into the same `0` value (ST-04,
    EPIC-01, v9.3, BLG-BE-111): a broken schema is an error condition the
    frontend's low-trade-volume advisory should not silently render as "0
    trades so far", per docs/specs/api_contracts/arc5_compliance_analytics.md.
    """
    def _fetch(c):
        try:
            with c.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS total FROM trade_history")
                row = cur.fetchone()
                total_trades = int(row['total']) if row else 0

                if total_trades > 0:
                    cur.execute("""
                        SELECT COUNT(DISTINCT th.id) AS with_plan
                        FROM trade_history th
                        JOIN trade_plans tp ON tp.position_id = th.position_id
                    """)
                    row = cur.fetchone()
                    with_plan = int(row['with_plan']) if row else 0
                    return {"rate": round(with_plan / total_trades, 4), "total_trades": total_trades}
                return {"rate": None, "total_trades": total_trades}
        except (psycopg2.errors.UndefinedColumn, psycopg2.errors.UndefinedTable):
            c.rollback()
            return {"rate": None, "total_trades": None}
    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_version_trade_metrics(start_date, end_date, conn=None) -> dict:
    """trade_count, win_rate, avg_R for closed trades with entry_date in
    [start_date, end_date). Used by GET /analytics/strategy-version-comparison.

    avg_R uses the canonical per-trade formula (metrics_definitions.md v1.7.0):
    R = (exit_price - entry_price) / (entry_price - initial_stop_price), via
    positions.initial_stop LEFT JOIN (same source as GET /analytics/r-multiple-distribution).
    Trades without a determinable stop are excluded from avg_R but still counted
    in trade_count and win_rate (win/loss is determinable from pnl alone).
    """
    def _fetch(c):
        end_clause = "AND th.entry_date < %s" if end_date is not None else ""
        params = [start_date] + ([end_date] if end_date is not None else [])

        query = f"""
            SELECT
                th.entry_price, th.exit_price, th.pnl,
                CASE WHEN p.initial_stop IS NOT NULL AND p.initial_stop < th.entry_price
                     THEN p.initial_stop ELSE NULL END AS stop_price
            FROM trade_history th
            LEFT JOIN positions p ON th.position_id = p.id
            WHERE th.exit_date IS NOT NULL
              AND th.entry_date >= %s
              {end_clause}
        """
        with c.cursor() as cur:
            try:
                cur.execute(query, params)
                rows = cur.fetchall()
            except (psycopg2.errors.UndefinedColumn, psycopg2.errors.UndefinedTable):
                c.rollback()
                rows = []

        trade_count = len(rows)
        if trade_count == 0:
            return {"trade_count": 0, "win_rate": None, "avg_R": None}

        winners = sum(1 for r in rows if (r["pnl"] or 0) > 0)
        win_rate = round(winners / trade_count, 4)

        r_values = []
        for r in rows:
            ep, sp, xp = r["entry_price"], r["stop_price"], r["exit_price"]
            if sp is None or ep is None or xp is None or ep <= sp:
                continue
            r_values.append((float(xp) - float(ep)) / (float(ep) - float(sp)))
        avg_R = round(sum(r_values) / len(r_values), 4) if r_values else None

        return {"trade_count": trade_count, "win_rate": win_rate, "avg_R": avg_R}

    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


def get_arc5_composite_for_range(start_date, end_date, conn=None) -> float:
    """Arc 5 compliance composite score (metrics_definitions.md 'Arc 5 Compliance
    Composite Score') computed over an arbitrary [start_date, end_date) range,
    generalising GET /analytics/arc5-compliance's rolling-7/30-day window to a
    strategy-version-scoped historical slice (Strategy Rules & System Intent
    Owner decision, 2026-07-23, v7.7 ST-01 — compliance_rate sources from this
    composite, not journal_completion_rate, per role charter §6 "same field
    must mean the same thing everywhere").

    Returns None if any required input is unavailable (mirrors the composite's
    documented "Composite Score Unavailability" fallback rule) — treats null
    override_rate / trade_plan_adherence_rate as 0.0 per metrics_definitions.md.
    """
    def _fetch(c):
        end_clause = "AND created_at < %s::timestamptz" if end_date is not None else ""
        validated_end_clause = "AND validated_at < %s::timestamptz" if end_date is not None else ""
        range_params = [start_date] + ([end_date] if end_date is not None else [])

        with c.cursor() as cur:
            # override_rate: overrides / validation attempts, over the range
            override_rate = 0.0
            try:
                cur.execute(f"""
                    SELECT COUNT(*) AS overrides FROM red_flag_events
                    WHERE created_at >= %s::timestamptz {end_clause}
                      AND event_type = 'pre_entry_override'
                """, range_params)
                overrides = int(cur.fetchone()["overrides"] or 0)

                cur.execute(f"""
                    SELECT COUNT(*) AS attempts FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz {validated_end_clause}
                """, range_params)
                attempts = int(cur.fetchone()["attempts"] or 0)
                override_rate = round(overrides / attempts, 4) if attempts > 0 else 0.0
            except psycopg2.errors.UndefinedTable:
                c.rollback()

            # events_per_week: red_flag_events over the range, normalised to a weekly rate
            events_per_week = 0.0
            try:
                cur.execute(f"""
                    SELECT COUNT(*) AS cnt FROM red_flag_events
                    WHERE created_at >= %s::timestamptz {end_clause}
                """, range_params)
                events_count = int(cur.fetchone()["cnt"] or 0)
                range_days = (end_date - start_date).days if end_date else (datetime.now().date() - start_date).days
                range_weeks = max(range_days / 7.0, 1 / 7.0)
                events_per_week = round(events_count / range_weeks, 2)
            except psycopg2.errors.UndefinedTable:
                c.rollback()

            # trade_plan_adherence_rate: trades with plan / total closed trades, entry_date in range
            trade_plan_adherence_rate = 0.0
            try:
                end_clause_entry = "AND entry_date < %s" if end_date is not None else ""
                cur.execute(f"""
                    SELECT COUNT(*) AS total FROM trade_history
                    WHERE exit_date IS NOT NULL AND entry_date >= %s {end_clause_entry}
                """, range_params)
                total_trades = int(cur.fetchone()["total"] or 0)

                if total_trades > 0:
                    cur.execute(f"""
                        SELECT COUNT(DISTINCT th.id) AS with_plan
                        FROM trade_history th
                        JOIN trade_plans tp ON tp.position_id = th.position_id
                        WHERE th.exit_date IS NOT NULL AND th.entry_date >= %s {end_clause_entry}
                    """, range_params)
                    with_plan = int(cur.fetchone()["with_plan"] or 0)
                    trade_plan_adherence_rate = round(with_plan / total_trades, 4)
            except (psycopg2.errors.UndefinedColumn, psycopg2.errors.UndefinedTable):
                c.rollback()

            # top_rule_breach severity, over the range
            severity_map = {
                "regime_gate": 1.0,
                "sector_concentration": 0.5,
                "earnings_proximity": 0.5,
                "cash_constraint": 0.5,
                "sizing_validity": 0.0,
            }
            top_rule_breach_severity_normalized = 0.0
            try:
                cur.execute(f"""
                    SELECT rule_type, COUNT(*) AS fail_count
                    FROM pre_entry_validation_log
                    WHERE validated_at >= %s::timestamptz {validated_end_clause}
                      AND status = 'fail'
                    GROUP BY rule_type
                    ORDER BY fail_count DESC
                    LIMIT 1
                """, range_params)
                row = cur.fetchone()
                if row:
                    top_rule_breach_severity_normalized = severity_map.get(row["rule_type"], 0.0)
            except psycopg2.errors.UndefinedTable:
                c.rollback()

        composite_score = (
            (1 - override_rate) * 0.40
            + (1 - min(events_per_week / 10, 1)) * 0.30
            + trade_plan_adherence_rate * 0.20
            + (1 - top_rule_breach_severity_normalized) * 0.10
        )
        return round(composite_score, 4)

    if conn is not None:
        return _fetch(conn)
    with get_db() as conn:
        return _fetch(conn)


# ---------------------------------------------------------------------------
# ST-07/ST-08 (BLG-OPS-172/BLG-OPS-173, EPIC-02, v9.9) — Scheduled-alert
# Telegram de-duplication
#
# A generic, additive store so a scheduled check (daily cost, endpoint
# anomalies) can tell whether it already sent a Telegram alert for the
# current "state" (a date, or a specific set of firing anomalies) and skip
# re-sending while that state is unchanged. Distinct from idempotency_keys
# above, which is an opt-in, client-supplied-key cache for POST response
# bodies -- this is a server-side dedup keyed by the caller's own fingerprint
# of "what would this alert say," with no client involvement at all.
# ---------------------------------------------------------------------------

@ensure_once
def ensure_scheduled_alert_dedup_table() -> None:
    """Create scheduled_alert_dedup table if it does not exist (idempotent)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS scheduled_alert_dedup (
                    alert_key VARCHAR(100) PRIMARY KEY,
                    last_fingerprint TEXT NOT NULL,
                    last_sent_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "scheduled_alert_dedup")
        conn.commit()


def get_last_alert_fingerprint(alert_key: str) -> Optional[str]:
    """Pure read -- returns the stored fingerprint for alert_key, or None if
    no row exists yet (first-ever check for this key)."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT last_fingerprint FROM scheduled_alert_dedup WHERE alert_key = %s",
                (alert_key,),
            )
            row = cur.fetchone()
            return row["last_fingerprint"] if row else None


def record_alert_fingerprint(alert_key: str, fingerprint: str) -> None:
    """Upsert alert_key's fingerprint and bump last_sent_at to now."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """INSERT INTO scheduled_alert_dedup (alert_key, last_fingerprint, last_sent_at)
                   VALUES (%s, %s, NOW())
                   ON CONFLICT (alert_key) DO UPDATE
                       SET last_fingerprint = EXCLUDED.last_fingerprint,
                           last_sent_at = NOW()""",
                (alert_key, fingerprint),
            )
        conn.commit()
