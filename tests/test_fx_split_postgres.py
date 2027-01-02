"""
ST-18 (EPIC-02, v9.19, BLG-FEAT-102): the two trade_history reads that feed the
US price and currency split, against a real Postgres.

- get_trade_history_for_analytics_metrics (GET /analytics/metrics) and
  get_trade_history_with_stops (GET /trades) both return the stored split inputs
  and the linked position's full-precision fx_rate as position_fx_rate
  (DECIMAL(10,6)), or NULL when the row has no linked position.
- price_fx_split over those real rows: the review scenario (live rate 1.267893,
  unchanged price and rate) is £0.00 / £0.00 with the position linked, and the
  4 dp fallback without one; a NULL entry_fx_rate row is not available.

Phase B only: skipped when DATABASE_URL is a stub or unreachable (Phase A),
like tests/test_weekly_digest_postgres.py. Each test uses its own schema,
dropped afterwards. Never point this at a shared database.
"""
import os
import sys
import uuid
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from unittest.mock import patch

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from tests._real_database import load_real_database  # noqa: E402
from utils.fx_split import price_fx_split  # noqa: E402

DB_URL = os.environ.get("DATABASE_URL", "")


def _connect():
    return psycopg2.connect(DB_URL, cursor_factory=RealDictCursor, connect_timeout=3)


def _db_available():
    if not DB_URL or "stub" in DB_URL:
        return False
    try:
        _connect().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")

# Column types per data_model.md (positions.fx_rate DECIMAL(10,6);
# trade_history.entry_fx_rate NUMERIC(10,4), money NUMERIC(12,2)).
TABLES = """
CREATE TABLE portfolios (id UUID PRIMARY KEY);
CREATE TABLE portfolio_history (
    portfolio_id UUID, snapshot_date DATE, total_value NUMERIC(12,2), cash_balance NUMERIC(12,2),
    positions_value NUMERIC(12,2), total_pnl NUMERIC(12,2), position_count INTEGER
);
CREATE TABLE positions (
    id UUID PRIMARY KEY,
    initial_stop DECIMAL(10,4),
    created_at TIMESTAMP DEFAULT NOW(),
    fx_rate DECIMAL(10,6)
);
CREATE TABLE trade_history (
    id UUID PRIMARY KEY,
    portfolio_id UUID,
    position_id UUID,
    ticker TEXT, market TEXT,
    entry_date DATE, exit_date DATE,
    shares DECIMAL(12,4), entry_price DECIMAL(10,4), exit_price DECIMAL(10,4),
    total_cost NUMERIC(12,2), gross_proceeds NUMERIC(12,2), net_proceeds NUMERIC(12,2),
    entry_fees NUMERIC(12,2), exit_fees NUMERIC(12,2),
    pnl NUMERIC(12,2), pnl_pct NUMERIC(8,2), holding_days INTEGER,
    exit_reason TEXT, entry_note TEXT, exit_note TEXT, tags TEXT[],
    entry_fx_rate NUMERIC(10,4), exit_fx_rate NUMERIC(10,4)
);
"""

PORTFOLIO, OTHER_PORTFOLIO, OTHER_TRADE = (str(uuid.uuid4()) for _ in range(3))
POS = str(uuid.uuid4())
LINKED, UNLINKED, NO_RATE = (str(uuid.uuid4()) for _ in range(3))
RATE = 1.267893
COST = round(400 * 125 / RATE, 2)


@pytest.fixture
def scratch():
    name = f"st18_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {name}")
        cur.execute(f"SET search_path TO {name}")
        cur.execute(TABLES)
        cur.execute("INSERT INTO portfolios (id) VALUES (%s)", (PORTFOLIO,))
        cur.execute("INSERT INTO portfolios (id) VALUES (%s)", (OTHER_PORTFOLIO,))
        cur.execute("INSERT INTO positions (id, fx_rate) VALUES (%s, %s)", (POS, RATE))
        row = ("US", "2026-11-01", "2026-11-20", 400, 125, 125, COST, COST, COST, 0, 0, 0, 0, 19, "Manual Exit", [])
        sql = ("INSERT INTO trade_history (id, portfolio_id, position_id, ticker, market, entry_date, exit_date, shares, "
               "entry_price, exit_price, total_cost, gross_proceeds, net_proceeds, entry_fees, exit_fees, pnl, pnl_pct, "
               "holding_days, exit_reason, tags, entry_fx_rate, exit_fx_rate) "
               "VALUES (%s, %s, %s, 'AAPL', " + ", ".join(["%s"] * 16) + ", %s, %s)")
        cur.execute(sql, (LINKED, PORTFOLIO, POS, *row, RATE, RATE))
        cur.execute(sql, (UNLINKED, PORTFOLIO, None, *row, RATE, RATE))
        cur.execute(sql, (NO_RATE, PORTFOLIO, None, *row, None, RATE))
        # ST-60 (BLG-BE-242, v9.23): another portfolio's trade and snapshot.
        cur.execute(sql, (OTHER_TRADE, OTHER_PORTFOLIO, None, *row, RATE, RATE))
        for owner, value in ((PORTFOLIO, 1000), (OTHER_PORTFOLIO, 9000)):
            cur.execute("INSERT INTO portfolio_history VALUES (%s, '2026-10-30', %s, 0, 0, 0, 0)", (owner, value))
    conn = _connect()
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO {name}")
    conn.commit()
    database = load_real_database(f"database_real_{name}")
    try:
        yield database, conn
    finally:
        conn.close()
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {name} CASCADE")
        admin.close()


def _by_id(rows):
    return {str(r["id"]): r for r in rows}


def _check(rows):
    rows = _by_id(rows)
    assert float(rows[LINKED]["position_fx_rate"]) == RATE
    assert float(rows[LINKED]["entry_fx_rate"]) == 1.2679  # NUMERIC(10,4) keeps 4 dp
    assert rows[UNLINKED]["position_fx_rate"] is None
    assert price_fx_split(rows[LINKED]) == {"price_effect_gbp": 0.0, "fx_effect_gbp": 0.0, "fees_gbp": 0.0}
    unlinked = price_fx_split(rows[UNLINKED])
    assert unlinked["price_effect_gbp"] == -unlinked["fx_effect_gbp"] != 0
    assert price_fx_split(rows[NO_RATE]) is None


def test_analytics_metrics_read_carries_the_positions_rate(scratch):
    database, conn = scratch
    _check(database.get_trade_history_for_analytics_metrics(conn=conn))


def test_trades_read_carries_the_positions_rate(scratch):
    database, conn = scratch

    @contextmanager
    def _db():
        yield conn

    database.get_db = _db
    _check(database.get_trade_history_with_stops(PORTFOLIO))


def test_the_analytics_reads_leave_out_another_portfolio(scratch):
    """ST-60 (BLG-BE-242, v9.23): the trades behind GET /analytics/* are those of GET /trades."""
    database, conn = scratch

    @contextmanager
    def _db():
        yield conn

    with patch.object(database, "get_db", _db):
        listed = {str(t["id"]) for t in database.get_trade_history(PORTFOLIO)}
        assert listed == {LINKED, UNLINKED, NO_RATE}
        assert {str(r["id"]) for r in database.get_trade_history_for_analytics_metrics()} == listed
        for since in (None, date(2026, 1, 1)):
            assert {t["id"] for t in database.get_trades_for_charts(since)} == listed
            with conn.cursor() as cur:
                assert {t["id"] for t in database._build_trades_for_charts_no_join(cur, since)} == listed
        assert database.get_compliance_core_counts()["total_trades"] == 3
        assert [float(r["portfolio_value_at_entry"]) for r in database.get_position_size_entry_ratios()] == [1000] * 3
        assert [float(r["total_value"]) for r in database.get_portfolio_history_for_analytics()] == [1000]
