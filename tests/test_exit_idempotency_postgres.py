"""
ST-21 (BLG-BE-228, EPIC-03, v9.19): the exit write path cannot record a second
trade_history row for the same exit, against a real Postgres.

Production cause (docs/ops/intc_duplicate_trade_history_20261215.md): two
POST /positions/{id}/exit requests 1.26 s apart both read the INTC position as
open before either closed it, and both wrote a trade row. exit_position() now
writes the trade row, the position and cash inside database.exit_transaction(),
which locks the portfolio and position rows and re-checks the position, and an
Exit dialog's idempotency_key (DS-44, unique) is recorded once.

These tests run the real services.position_service.exit_position() with its
database names bound to a private copy of the real backend/database.py pointed
at a scratch schema. A barrier inside the patched read makes both requests read
the position as open before either writes, which is the production interleaving.
The fixture is the real INTC trade: 15 shares, entry $93.14, exit $105.50,
exit rate 1.3534, cost £1,028.77.

Phase B only: skipped when DATABASE_URL is a stub or unreachable, like
tests/test_fx_split_postgres.py. Each test uses its own schema, dropped
afterwards. Never point this at a shared database.
"""
import contextlib
import os
import sys
import threading
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "backend"))
from tests._real_database import load_real_database  # noqa: E402
import services.position_service as position_service  # noqa: E402

DB_URL = os.environ.get("DATABASE_URL", "")


def _connect(**kwargs):
    return psycopg2.connect(DB_URL, cursor_factory=RealDictCursor, connect_timeout=3, **kwargs)


def _db_available():
    if not DB_URL or "stub" in DB_URL:
        return False
    try:
        _connect().close()
        return True
    except Exception:
        return False


pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")

# Column types per data_model.md (positions, trade_history, portfolios); only
# the columns exit_position() reads or writes.
TABLES = """
CREATE TABLE portfolios (
    id UUID PRIMARY KEY,
    cash NUMERIC(12,2) NOT NULL,
    last_updated TIMESTAMP DEFAULT NOW()
);
CREATE TABLE positions (
    id UUID PRIMARY KEY,
    portfolio_id UUID NOT NULL,
    ticker VARCHAR(10) NOT NULL, market VARCHAR(2) NOT NULL,
    entry_date DATE NOT NULL,
    shares DECIMAL(10,4) NOT NULL,
    entry_price DECIMAL(10,4) NOT NULL,
    fill_price DECIMAL(10,4), user_fill_price NUMERIC(10,4),
    fx_rate DECIMAL(10,6),
    total_cost DECIMAL(12,2) NOT NULL,
    fees_paid DECIMAL(10,2) NOT NULL,
    status VARCHAR(10) DEFAULT 'open',
    exit_date DATE, exit_price DECIMAL(10,4), exit_reason VARCHAR(50),
    entry_note TEXT, tags TEXT[],
    atr DECIMAL(10,4), active_atr_multiplier DECIMAL(4,2),
    updated_at TIMESTAMP DEFAULT NOW()
);
CREATE TABLE trade_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID, position_id UUID,
    ticker TEXT, market TEXT,
    entry_date DATE, exit_date DATE,
    shares DECIMAL(10,4), entry_price DECIMAL(10,4) NOT NULL, exit_price DECIMAL(10,4),
    total_cost NUMERIC(12,2), gross_proceeds NUMERIC(12,2), net_proceeds NUMERIC(12,2),
    entry_fees NUMERIC(10,2), exit_fees NUMERIC(10,2),
    pnl NUMERIC(12,2), pnl_pct NUMERIC(8,2), holding_days INTEGER,
    exit_reason TEXT, entry_fx_rate NUMERIC(10,4), exit_fx_rate NUMERIC(10,4),
    entry_note TEXT, exit_note TEXT, tags TEXT[],
    fill_price NUMERIC(10,4), planned_entry_price NUMERIC(20,6),
    active_atr_multiplier DECIMAL(4,2), atr DECIMAL(10,4),
    grace_period_days INTEGER, parameter_source TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);
"""

PORTFOLIO = str(uuid.uuid4())
POSITION = str(uuid.uuid4())
START_CASH = 4547.24
# The real INTC position (docs/ops/intc_duplicate_trade_history_20261215.md):
# entry $93.14 at 1.3534 -> GBP entry price 68.82, cost £1,028.77 incl. fees.
INTC = dict(ticker="INTC", market="US", entry_date="2026-08-19", shares=15,
            entry_price=68.8193, fill_price=93.14, fx_rate=1.3534,
            total_cost=1028.77, fees_paid=1.79)
EXIT = dict(exit_price=105.50, exit_date="2026-09-08", exit_reason="Trailing Stop", exit_fx_rate=1.3534)


@pytest.fixture
def scratch():
    schema = f"st21_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {schema}")
        cur.execute(f"SET search_path TO {schema}")
        cur.execute(TABLES)
        cur.execute("INSERT INTO portfolios (id, cash) VALUES (%s, %s)", (PORTFOLIO, START_CASH))
        cur.execute(
            "INSERT INTO positions (id, portfolio_id, ticker, market, entry_date, shares, entry_price, "
            "fill_price, fx_rate, total_cost, fees_paid) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
            (POSITION, PORTFOLIO, INTC["ticker"], INTC["market"], INTC["entry_date"], INTC["shares"],
             INTC["entry_price"], INTC["fill_price"], INTC["fx_rate"], INTC["total_cost"], INTC["fees_paid"]),
        )
    database = load_real_database(f"database_real_{schema}")
    database.DATABASE_URL = f"{DB_URL}{'&' if '?' in DB_URL else '?'}options=-csearch_path%3D{schema}"
    try:
        yield database, schema
    finally:
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {schema} CASCADE")
        admin.close()


def _bind(database, barrier=None, lock=True):
    """Patch exit_position's database names onto the real module. `barrier`
    holds each request after its position read, so both read before either
    writes. lock=False swaps exit_transaction for a no-op (the pre-fix path)."""

    def get_positions(portfolio_id, *args, **kwargs):
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM positions WHERE portfolio_id = %s", (portfolio_id,))
            rows = [dict(r) for r in cur.fetchall()]
        if barrier is not None:
            barrier.wait(timeout=10)
        return rows

    names = {
        "get_portfolio": database.get_portfolio,
        "get_positions": get_positions,
        "get_settings": lambda: [{}],
        "get_trade_plans_by_position": lambda *a, **k: [],
        "ensure_planned_entry_price_column": lambda: None,
        "ensure_trade_history_idempotency_key_column": database.ensure_trade_history_idempotency_key_column,
        "create_trade_history": database.create_trade_history,
        "update_position": database.update_position,
        "update_portfolio_cash": database.update_portfolio_cash,
        "exit_transaction": database.exit_transaction if lock else (lambda *a, **k: contextlib.nullcontext()),
        "find_recorded_exit": database.find_recorded_exit,
        "_close_linked_trade_plans": lambda *a, **k: [],
    }
    stack = contextlib.ExitStack()
    for name, value in names.items():
        stack.enter_context(patch.object(position_service, name, value))
    return stack


def _run_two(database, kwargs_a, kwargs_b, lock=True):
    """Two exit requests at once; returns each one's result or exception."""
    barrier = threading.Barrier(2)
    outcomes = [None, None]

    def worker(i, kwargs):
        try:
            outcomes[i] = position_service.exit_position(position_id=POSITION, **EXIT, **kwargs)
        except Exception as e:  # noqa: BLE001 - recorded for the assertions
            outcomes[i] = e

    with _bind(database, barrier=barrier, lock=lock):
        threads = [threading.Thread(target=worker, args=(i, kw)) for i, kw in enumerate((kwargs_a, kwargs_b))]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
    return outcomes


def _state(schema):
    conn = _connect()
    try:
        with conn.cursor() as cur:
            cur.execute(f"SET search_path TO {schema}")
            cur.execute("SELECT * FROM trade_history ORDER BY created_at")
            trades = cur.fetchall()
            cur.execute("SELECT cash FROM portfolios")
            cash = float(cur.fetchone()["cash"])
            cur.execute("SELECT status, shares FROM positions")
            position = cur.fetchone()
        return trades, cash, position
    finally:
        conn.close()


def test_two_concurrent_full_exits_record_one_trade(scratch):
    """The production case: two submits of a full exit, no request key."""
    database, schema = scratch
    outcomes = _run_two(database, {}, {})

    successes = [o for o in outcomes if isinstance(o, dict)]
    failures = [o for o in outcomes if isinstance(o, Exception)]
    assert len(successes) == 1 and len(failures) == 1, outcomes
    assert str(failures[0]) in ("Position already closed", position_service_changed_error())

    trades, cash, position = _state(schema)
    assert len(trades) == 1
    assert position["status"] == "closed"
    assert cash == pytest.approx(START_CASH + float(trades[0]["net_proceeds"]), abs=0.005)


def test_without_the_lock_the_same_interleaving_records_two_trades(scratch):
    """Negative control: the pre-fix path (no exit_transaction) duplicates the
    trade under the same interleaving, so the test above is testing the lock."""
    database, schema = scratch
    outcomes = _run_two(database, {}, {}, lock=False)

    assert all(isinstance(o, dict) for o in outcomes), outcomes
    trades, _, _ = _state(schema)
    assert len(trades) == 2


def test_same_request_key_twice_at_once_records_one_partial_exit(scratch):
    """A double-clicked partial exit: the lock alone would allow both (the
    position stays open), the request key stops the second."""
    database, schema = scratch
    key = str(uuid.uuid4())
    outcomes = _run_two(database, {"shares": 5, "idempotency_key": key}, {"shares": 5, "idempotency_key": key})

    trades, cash, position = _state(schema)
    assert len(trades) == 1
    assert str(trades[0]["idempotency_key"]) == key
    assert float(position["shares"]) == 10
    assert cash == pytest.approx(START_CASH + float(trades[0]["net_proceeds"]), abs=0.005)
    # The waiting request either replays the first result or, if it read the
    # position before the first committed, is told the position changed.
    for o in outcomes:
        if isinstance(o, Exception):
            assert str(o) == position_service_changed_error()
        else:
            assert o["shares"] == 5


def test_a_repeated_request_returns_the_first_result_and_writes_nothing(scratch):
    database, schema = scratch
    key = str(uuid.uuid4())
    with _bind(database):
        first = position_service.exit_position(position_id=POSITION, idempotency_key=key, **EXIT)
        again = position_service.exit_position(position_id=POSITION, idempotency_key=key, **EXIT)

    trades, cash, position = _state(schema)
    assert len(trades) == 1
    assert position["status"] == "closed"
    assert "already_recorded" not in first
    assert again["already_recorded"] is True
    for field in ("ticker", "market", "exit_price", "shares", "net_proceeds", "realized_pnl",
                  "exit_fx_rate", "exit_date", "is_partial_exit", "remaining_shares"):
        assert again[field] == pytest.approx(first[field]) if isinstance(first[field], float) else again[field] == first[field], field
    assert again["new_cash_balance"] == pytest.approx(first["new_cash_balance"])
    assert cash == pytest.approx(first["new_cash_balance"], abs=0.005)


def test_two_partial_exits_with_different_keys_are_both_recorded(scratch):
    """Two genuine partial exits (two dialog opens) at the same price and date."""
    database, schema = scratch
    with _bind(database):
        position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=str(uuid.uuid4()), **EXIT)
        position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=str(uuid.uuid4()), **EXIT)

    trades, cash, position = _state(schema)
    assert len(trades) == 2
    assert float(position["shares"]) == 5
    assert cash == pytest.approx(START_CASH + sum(float(t["net_proceeds"]) for t in trades), abs=0.005)


def test_a_failed_write_rolls_back_the_whole_exit(scratch):
    """One transaction: if the position update fails, no trade row and no cash."""
    database, schema = scratch

    def failing_update(*args, **kwargs):
        raise RuntimeError("position update failed")

    with _bind(database), patch.object(position_service, "update_position", failing_update):
        with pytest.raises(RuntimeError):
            position_service.exit_position(position_id=POSITION, **EXIT)

    trades, cash, position = _state(schema)
    assert trades == []
    assert cash == pytest.approx(START_CASH)
    assert position["status"] == "open"


def position_service_changed_error():
    from utils.exit_idempotency import EXIT_POSITION_CHANGED_ERROR
    return EXIT_POSITION_CHANGED_ERROR


def test_a_new_key_on_a_closed_position_is_still_already_closed(scratch):
    database, schema = scratch
    with _bind(database):
        position_service.exit_position(position_id=POSITION, idempotency_key=str(uuid.uuid4()), **EXIT)
        with pytest.raises(ValueError, match="Position already closed"):
            position_service.exit_position(position_id=POSITION, idempotency_key=str(uuid.uuid4()), **EXIT)

    trades, _, _ = _state(schema)
    assert len(trades) == 1


def test_a_retried_partial_exit_replays_even_when_fewer_shares_remain(scratch):
    """Review finding (2026-12-15): 60 of 100 exited, response lost, retried
    with the same key. The retry must replay, not fail the share check."""
    database, schema = scratch
    key = str(uuid.uuid4())
    with _bind(database):
        first = position_service.exit_position(position_id=POSITION, shares=10, idempotency_key=key, **EXIT)
        again = position_service.exit_position(position_id=POSITION, shares=10, idempotency_key=key, **EXIT)
    # 15 - 10 = 5 shares left, so a fresh 10-share exit would be rejected.
    trades, cash, position = _state(schema)
    assert len(trades) == 1
    assert float(position["shares"]) == 5
    assert again["already_recorded"] is True
    assert again["shares"] == first["shares"] == 10
    assert again["remaining_shares"] == 5
    assert cash == pytest.approx(first["new_cash_balance"], abs=0.005)


def _bind_with_write_after_read(database, sql):
    """Like _bind, with `sql` run on the position after the exit reads it and
    before it takes the lock (a price refresh or another exit in between)."""
    stack = _bind(database)

    def get_positions(portfolio_id, *args, **kwargs):
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM positions WHERE portfolio_id = %s", (portfolio_id,))
            rows = [dict(r) for r in cur.fetchall()]
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute(sql, (POSITION,))
        return rows

    stack.enter_context(patch.object(position_service, "get_positions", get_positions))
    return stack


def test_a_price_refresh_between_read_and_lock_does_not_block_the_exit(scratch):
    """Review finding: the price refresh rewrites updated_at on every open
    position; that alone must not turn an exit into a 409."""
    database, schema = scratch
    with _bind_with_write_after_read(database, "UPDATE positions SET updated_at = NOW() + interval '1 second', atr = 2.5 WHERE id = %s"):
        result = position_service.exit_position(position_id=POSITION, **EXIT)

    trades, _, position = _state(schema)
    assert len(trades) == 1
    assert position["status"] == "closed"
    assert "already_recorded" not in result


def test_shares_changed_between_read_and_lock_is_a_409_and_writes_nothing(scratch):
    database, schema = scratch
    with _bind_with_write_after_read(database, "UPDATE positions SET shares = 10, total_cost = 685.85 WHERE id = %s"):
        with pytest.raises(ValueError) as raised:
            position_service.exit_position(position_id=POSITION, shares=5, **EXIT)
    assert str(raised.value) == position_service_changed_error()

    trades, cash, position = _state(schema)
    assert trades == []
    assert cash == pytest.approx(START_CASH)
    assert float(position["shares"]) == 10


def test_a_different_exit_under_a_recorded_key_is_a_409_not_a_replay(scratch):
    """Second review finding: after an uncertain failure that was in fact
    recorded (10 shares), the user confirms a different exit (5 shares) with the
    same key. It must not be answered with the 10-share replay."""
    database, schema = scratch
    from utils.exit_idempotency import EXIT_KEY_REUSED_ERROR
    key = str(uuid.uuid4())
    with _bind(database):
        position_service.exit_position(position_id=POSITION, shares=10, idempotency_key=key, **EXIT)
        with pytest.raises(ValueError, match="already recorded from this dialog"):
            position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=key, **EXIT)
        other_price = dict(EXIT, exit_price=106.0)
        with pytest.raises(ValueError) as raised:
            position_service.exit_position(position_id=POSITION, shares=10, idempotency_key=key, **other_price)
    assert str(raised.value) == EXIT_KEY_REUSED_ERROR

    trades, _, position = _state(schema)
    assert len(trades) == 1
    assert float(position["shares"]) == 5


def test_a_confirmed_split_position_with_odd_stored_shares_exits_without_a_409(scratch):
    """Second review finding: stored 10.0002 shares with a confirmed 2:1 split
    reads as 20 (snapped). Converting 20 back gives 10.0, not 10.0002; the lock
    compares the stored values (split_original), so the exit is not refused."""
    database, schema = scratch
    from utils.split_adjustments import adjust_position_for_splits

    with database.get_db() as conn, conn.cursor() as cur:
        cur.execute("UPDATE positions SET shares = 10.0002 WHERE id = %s", (POSITION,))
    split = {"ratio": 2, "shares_before": None, "shares_after": None,
             "effective_date": "2026-08-25", "confirmed_at": "2026-08-26"}

    def get_positions(portfolio_id, *args, **kwargs):
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM positions WHERE portfolio_id = %s", (portfolio_id,))
            return [adjust_position_for_splits(dict(r), [split]) for r in cur.fetchall()]

    with _bind(database), patch.object(position_service, "get_positions", get_positions):
        result = position_service.exit_position(position_id=POSITION, shares=8, idempotency_key=str(uuid.uuid4()),
                                                exit_price=52.75, exit_date="2026-09-08",
                                                exit_reason="Trailing Stop", exit_fx_rate=1.3534)

    trades, _, position = _state(schema)
    assert len(trades) == 1
    assert result["shares"] == 8
    # 20 - 8 = 12 adjusted shares left, stored as 6.
    assert float(position["shares"]) == pytest.approx(6.0, abs=0.0002)


def test_a_retry_with_a_different_fx_rate_is_a_409_not_a_replay(scratch):
    """Third review finding: the FX rate sets a US exit's GBP proceeds and P&L,
    so a retry that corrects it is a different exit."""
    database, schema = scratch
    from utils.exit_idempotency import EXIT_KEY_REUSED_ERROR
    key = str(uuid.uuid4())
    with _bind(database):
        position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=key, **EXIT)
        with pytest.raises(ValueError) as raised:
            position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=key,
                                           **dict(EXIT, exit_fx_rate=1.2534))
    assert str(raised.value) == EXIT_KEY_REUSED_ERROR
    trades, _, _ = _state(schema)
    assert len(trades) == 1
    assert float(trades[0]["exit_fx_rate"]) == 1.3534


def test_a_price_with_a_half_way_fifth_decimal_still_replays(scratch):
    """Third review finding: Postgres stores 23.45675 as 23.4568 (half away
    from zero); Python rounds the float to 23.4567. A retry must still match."""
    database, schema = scratch
    key = str(uuid.uuid4())
    price = dict(EXIT, exit_price=23.45675)
    with _bind(database):
        position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=key, **price)
        again = position_service.exit_position(position_id=POSITION, shares=5, idempotency_key=key, **price)
    trades, _, _ = _state(schema)
    assert len(trades) == 1
    assert float(trades[0]["exit_price"]) == 23.4568
    assert again["already_recorded"] is True


# data_model.md DS-42 (source defaults only so the tests can omit it).
SPLITS = """
CREATE TABLE position_split_adjustments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id UUID NOT NULL REFERENCES positions(id) ON DELETE CASCADE,
    ratio NUMERIC(12,6) NOT NULL CHECK (ratio > 0),
    effective_date DATE NOT NULL,
    source VARCHAR(20) NOT NULL DEFAULT 'test',
    detected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    confirmed_at TIMESTAMPTZ,
    shares_before NUMERIC(14,4), shares_after NUMERIC(14,4),
    UNIQUE (position_id, effective_date)
);
"""


def _with_splits_table(database):
    with database.get_db() as conn, conn.cursor() as cur:
        cur.execute(SPLITS)


def _split_aware_get_positions(database, after_read_sql=None):
    from utils.split_adjustments import adjust_position_for_splits

    def get_positions(portfolio_id, *args, **kwargs):
        with database.get_db() as conn, conn.cursor() as cur:
            cur.execute("SELECT * FROM positions WHERE portfolio_id = %s", (portfolio_id,))
            rows = [dict(r) for r in cur.fetchall()]
            cur.execute("SELECT * FROM position_split_adjustments")
            adjustments = [dict(r) for r in cur.fetchall()]
        out = [adjust_position_for_splits(r, [a for a in adjustments if str(a["position_id"]) == str(r["id"])])
               for r in rows]
        if after_read_sql:
            with database.get_db() as conn, conn.cursor() as cur:
                cur.execute(after_read_sql, (POSITION,))
        return out

    return get_positions


def test_a_split_confirmed_between_read_and_lock_is_a_409(scratch):
    """Third review finding: confirming a split writes only
    position_split_adjustments, so the stored-columns check alone misses it."""
    database, schema = scratch
    _with_splits_table(database)
    confirm = ("INSERT INTO position_split_adjustments (position_id, ratio, effective_date, confirmed_at) "
               "VALUES (%s, 2, '2026-08-25', NOW())")
    with _bind(database), patch.object(position_service, "get_positions",
                                       _split_aware_get_positions(database, after_read_sql=confirm)):
        with pytest.raises(ValueError) as raised:
            position_service.exit_position(position_id=POSITION, shares=5, **EXIT)
    assert str(raised.value) == position_service_changed_error()
    trades, cash, position = _state(schema)
    assert trades == []
    assert cash == pytest.approx(START_CASH)
    assert float(position["shares"]) == 15


def test_a_replay_on_a_split_position_reports_adjusted_remaining_shares(scratch):
    """Third review finding: the stored shares column is pre-split; the replay
    reports the remainder in the units the first response used."""
    database, schema = scratch
    _with_splits_table(database)
    with database.get_db() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO position_split_adjustments (position_id, ratio, effective_date, confirmed_at) "
                    "VALUES (%s, 2, '2026-08-25', NOW())", (POSITION,))
    key = str(uuid.uuid4())
    price = dict(EXIT, exit_price=52.75)
    with _bind(database), patch.object(position_service, "get_positions", _split_aware_get_positions(database)):
        first = position_service.exit_position(position_id=POSITION, shares=8, idempotency_key=key, **price)
        again = position_service.exit_position(position_id=POSITION, shares=8, idempotency_key=key, **price)
    # 15 stored = 30 adjusted; 30 - 8 = 22 adjusted (11 stored).
    assert first["remaining_shares"] == 22
    assert again["already_recorded"] is True
    assert again["remaining_shares"] == 22


def test_a_split_detected_after_the_read_is_a_409_when_no_split_rows_existed(scratch):
    """Fourth review finding: a portfolio with no split rows reads positions
    without split keys; the lock must still count (0 and 0)."""
    database, schema = scratch
    _with_splits_table(database)
    detect = ("INSERT INTO position_split_adjustments (position_id, ratio, effective_date) "
              "VALUES (%s, 2, '2026-09-08')")
    with _bind_with_write_after_read(database, detect):
        with pytest.raises(ValueError) as raised:
            position_service.exit_position(position_id=POSITION, shares=5, **EXIT)
    assert str(raised.value) == position_service_changed_error()
    trades, cash, _ = _state(schema)
    assert trades == []
    assert cash == pytest.approx(START_CASH)


def test_split_detection_waits_for_an_exit_holding_the_position_lock(scratch):
    """Fourth review finding: detection and confirmation take the position row
    lock first, so no split can appear between an exit's count and its commit."""
    database, schema = scratch
    _with_splits_table(database)
    done = threading.Event()
    errors = []

    def detect():
        try:
            database.create_pending_split_adjustment(POSITION, 2, "2026-09-08", "test")
        except Exception as exc:  # surfaced by the assertion below
            errors.append(exc)
        done.set()

    with database.exit_transaction(PORTFOLIO, POSITION):
        worker = threading.Thread(target=detect)
        worker.start()
        assert not done.wait(0.5), "split detection ran while the exit held the position lock"
    worker.join(5)
    assert done.is_set()
    assert errors == []
