"""
ST-32 (BLG-BE-231, EPIC-05, v9.19): real-Postgres test for the split_to_confirm notice
(DS-45). tests/test_split_to_confirm_notice.py asserts the SQL text; this runs it.

Starts from the v9.18 alerts schema (both alert_type CHECKs already carry
'reflection_reminder', not 'split_to_confirm'), lets ensure_alerts_tables() migrate it,
then drives the real record_split_notification():
  - both CHECKs accept 'split_to_confirm' and the partial unique index exists
  - the same split (position, effective date) gets one row, however often it is written;
    another date or another position gets its own row
  - preference ON (and no preference row): the row waits for delivery, and evaluate_alerts()'s
    re-delivery loop re-enqueues it; preference OFF: the row is settled and never re-delivered

Phase B only: skipped when DATABASE_URL contains 'stub'. Runs in a dedicated schema dropped
before and after.
"""
import importlib.util as _ilu
import os
import sys
import types
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

_DATABASE_URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; split notice integration test requires real Postgres (Phase B)",
)

SCHEMA = "st32_split_to_confirm_it"
PORTFOLIO = "11111111-1111-1111-1111-111111111111"
POS_A = "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa"
POS_B = "bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb"

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
_config_stub = types.ModuleType("config")
_config_stub.DEFAULT_MIN_HOLD_DAYS = 10
_config_stub.TELEGRAM_BOT_TOKEN = ""
_config_stub.TELEGRAM_CHAT_ID = ""
_pricing_stub = types.ModuleType("utils.pricing")
_pricing_stub.check_market_regime = MagicMock()
_pricing_stub.get_current_price = MagicMock()
from tests._scoped_utils_stubs import scoped_stub_modules, stub_utils_package  # noqa: E402
_utils_stub = stub_utils_package(pricing=_pricing_stub)
_database_stub = types.ModuleType("database")
for _name in ("get_db", "get_portfolio", "get_portfolio_snapshots", "get_positions", "get_settings"):
    setattr(_database_stub, _name, MagicMock())

_spec = _ilu.spec_from_file_location(
    "alerts_service_st32_it", Path(__file__).parent.parent / "backend" / "services" / "alerts_service.py"
)
alerts_service = _ilu.module_from_spec(_spec)
with scoped_stub_modules({
    "config": _config_stub, "utils": _utils_stub, "utils.pricing": _pricing_stub, "database": _database_stub,
}):
    _spec.loader.exec_module(alerts_service)


def _connect():
    conn = psycopg2.connect(_DATABASE_URL, cursor_factory=RealDictCursor)
    with conn.cursor() as cur:
        cur.execute(f"SET search_path TO {SCHEMA}")
    return conn


@contextmanager
def _schema_get_db():
    conn = _connect()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


_V918_DDL = f"""
CREATE SCHEMA {SCHEMA};
SET search_path TO {SCHEMA};
CREATE TABLE portfolios (id UUID PRIMARY KEY, name TEXT);
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(), portfolio_id UUID, ticker TEXT,
    holding_days INTEGER, current_stop NUMERIC, current_price NUMERIC, entry_date DATE, status TEXT
);
CREATE TABLE trade_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    ticker TEXT NOT NULL, exit_date DATE NOT NULL, created_at TIMESTAMP
);
CREATE TABLE trade_reflections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trade_id UUID NOT NULL UNIQUE REFERENCES trade_history(id) ON DELETE CASCADE
);
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL,
    title TEXT NOT NULL, message TEXT NOT NULL, context JSONB,
    read BOOLEAN NOT NULL DEFAULT FALSE, delivered BOOLEAN NOT NULL DEFAULT FALSE,
    delivery_attempted_at TIMESTAMPTZ, delivery_attempts INTEGER NOT NULL DEFAULT 0,
    delivery_error TEXT, created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
        'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
        'daily_portfolio_summary', 'custom_price_alert', 'reflection_reminder'))
);
CREATE UNIQUE INDEX uq_notifications_reflection_reminder_trade
    ON notifications ((context->>'trade_id')) WHERE alert_type = 'reflection_reminder';
CREATE TABLE notification_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL,
    email_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(), updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT notification_preferences_alert_type_check CHECK (alert_type IN (
        'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
        'daily_portfolio_summary', 'reflection_reminder')),
    CONSTRAINT uq_notification_preferences_portfolio_type UNIQUE (portfolio_id, alert_type)
);
"""


@pytest.fixture
def migrated():
    admin = psycopg2.connect(_DATABASE_URL, cursor_factory=RealDictCursor)
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")
        cur.execute(_V918_DDL)
        cur.execute(f"INSERT INTO {SCHEMA}.portfolios (id, name) VALUES (%s, 'main')", (PORTFOLIO,))
    with patch.object(alerts_service, "get_db", _schema_get_db), \
         patch.object(alerts_service, "get_settings", return_value=[]), \
         patch.object(alerts_service, "_detect_splits_first"), \
         patch.object(alerts_service, "_check_regime_change", return_value=None):
        alerts_service._create_alerts_tables()
        try:
            yield
        finally:
            with admin.cursor() as cur:
                cur.execute(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")
            admin.close()


def _pos(pid, ticker="AAPL"):
    return {"id": pid, "portfolio_id": PORTFOLIO, "ticker": ticker}


def _rows():
    with _schema_get_db() as conn, conn.cursor() as cur:
        cur.execute(
            "SELECT id, title, message, context, delivered, delivery_error FROM notifications "
            "WHERE alert_type = 'split_to_confirm' ORDER BY created_at, id"
        )
        return cur.fetchall()


def test_migration_extends_both_checks_and_adds_the_index(migrated):
    with _schema_get_db() as conn, conn.cursor() as cur:
        cur.execute("SELECT indexdef FROM pg_indexes WHERE schemaname = %s AND indexname = 'uq_notifications_split_to_confirm'",
                    (SCHEMA,))
        row = cur.fetchone()
        assert row is not None and "UNIQUE" in row["indexdef"]
        cur.execute("INSERT INTO notification_preferences (portfolio_id, alert_type, email_enabled) "
                    "VALUES (%s, 'split_to_confirm', TRUE)", (PORTFOLIO,))
        # The older types still pass both CHECKs.
        cur.execute("INSERT INTO notifications (portfolio_id, alert_type, title, message) "
                    "VALUES (%s, 'reflection_reminder', 't', 'm'), (%s, 'custom_price_alert', 't', 'm')",
                    (PORTFOLIO, PORTFOLIO))


def test_one_row_per_split_whatever_the_number_of_writes(migrated):
    start = MagicMock()
    first = alerts_service.record_split_notification(_pos(POS_A), "2:1", "2026-12-14", start_delivery=start)
    second = alerts_service.record_split_notification(_pos(POS_A), "2:1", "2026-12-14", start_delivery=start)
    assert first is not None and second is None
    start.assert_called_once_with(first)
    # A later split on the same position, and the same split on another position, are new.
    assert alerts_service.record_split_notification(_pos(POS_A), "3:1", "2027-03-01", start_delivery=start)
    assert alerts_service.record_split_notification(_pos(POS_B, "NVDA"), "10:1", "2026-12-14", start_delivery=start)
    rows = _rows()
    assert len(rows) == 3
    assert rows[0]["title"] == "Split to confirm — AAPL"
    assert rows[0]["message"] == ("AAPL: a 2:1 split effective 14 Dec 2026 was detected. "
                                  "The stop is paused until the split is confirmed on Positions.")
    assert rows[0]["context"] == {"position_id": POS_A, "ticker": "AAPL", "ratio_label": "2:1",
                                  "effective_date": "2026-12-14"}


def test_preference_on_is_redelivered_and_off_is_settled(migrated):
    # Default (no preference row) = On: waits for delivery.
    on_id = alerts_service.record_split_notification(_pos(POS_A), "2:1", "2026-12-14", start_delivery=MagicMock())
    with _schema_get_db() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO notification_preferences (portfolio_id, alert_type, email_enabled) "
                    "VALUES (%s, 'split_to_confirm', FALSE)", (PORTFOLIO,))
    start = MagicMock()
    off_id = alerts_service.record_split_notification(_pos(POS_B, "NVDA"), "2:1", "2026-12-14", start_delivery=start)
    start.assert_not_called()
    by_id = {str(r["id"]): r for r in _rows()}
    assert by_id[on_id]["delivered"] is False and by_id[on_id]["delivery_error"] is None
    assert by_id[off_id]["delivered"] is True
    assert by_id[off_id]["delivery_error"] == alerts_service.DELIVERY_ERROR_DISABLED

    # Turn the preference On, age both rows past the 10 s guard, and run the alert evaluation
    # with every rule disabled: only the waiting row is re-enqueued, never the settled one.
    with _schema_get_db() as conn, conn.cursor() as cur:
        cur.execute("UPDATE notification_preferences SET email_enabled = TRUE WHERE alert_type = 'split_to_confirm'")
        cur.execute("UPDATE notifications SET created_at = NOW() - INTERVAL '1 minute'")
        for rule in alerts_service.DEFAULT_RULES:
            cur.execute("INSERT INTO alert_rules (portfolio_id, type, enabled) VALUES (%s, %s, FALSE)",
                        (PORTFOLIO, rule["type"]))
    enqueue = MagicMock()
    alerts_service.evaluate_alerts(PORTFOLIO, enqueue)
    enqueued = [c.args[0] for c in enqueue.call_args_list]
    assert on_id in enqueued
    assert off_id not in enqueued
