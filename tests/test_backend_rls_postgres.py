"""
ST-11 (EPIC-02, v9.20, BLG-BE-247): every table the backend creates at runtime
has row-level security on (data_model.md DS-46).

- Runs every real ``ensure_*`` function that holds a ``CREATE TABLE`` on an
  empty schema, then reads ``pg_class.relrowsecurity`` for each table. The
  table list comes from ``scripts/check_backend_rls.py``'s own scan of
  ``backend/``, so a new ``CREATE TABLE`` that this test does not create fails
  here as "not created", not silently skipped.
- A table created before this change (RLS off) gets RLS on the next time its
  ``ensure_*`` runs, and a second run takes no ``ALTER TABLE``.

Phase B only: skipped when DATABASE_URL is a stub (Phase A), like
tests/test_ai_audit_uuid_and_cost_postgres.py. Runs in a dedicated schema
(search_path set through PGOPTIONS for every connection the code under test
opens), dropped before and after. Never point this at a shared database.
"""
import importlib.util as _ilu
import os
import sys
from pathlib import Path

import pytest

psycopg2 = pytest.importorskip("psycopg2")
from psycopg2.extras import RealDictCursor  # noqa: E402

ROOT = Path(__file__).parent.parent
_DATABASE_URL = os.getenv("DATABASE_URL", "")
pytestmark = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; the RLS integration test needs real Postgres (Phase B)",
)

SCHEMA = "st11_backend_rls_it"
PGOPTIONS = f"-c search_path={SCHEMA}"

from tests._real_database import load_real_database  # noqa: E402
from tests._scoped_utils_stubs import scoped_stub_modules  # noqa: E402

sys.path.insert(0, str(ROOT / "backend"))
database = load_real_database("database_real_for_st11_rls")


def _load(name, rel):
    spec = _ilu.spec_from_file_location(f"{name}_st11_rls_it", ROOT / "backend" / rel)
    module = _ilu.module_from_spec(spec)
    with scoped_stub_modules({"database": database}):
        spec.loader.exec_module(module)
    return module


_spec = _ilu.spec_from_file_location("check_backend_rls_st11_it", ROOT / "scripts" / "check_backend_rls.py")
check_backend_rls = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(check_backend_rls)

# The core tables the ensure_* functions reference (FKs, ALTERs). They come
# from hand-applied migrations, not from backend code, so they are created
# here with only the columns those references need.
CORE_TABLES = """
CREATE TABLE portfolios (id UUID PRIMARY KEY DEFAULT gen_random_uuid());
CREATE TABLE settings (id UUID PRIMARY KEY DEFAULT gen_random_uuid());
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID REFERENCES portfolios(id),
    ticker VARCHAR(20), market VARCHAR(10), status VARCHAR(20), entry_date DATE
);
CREATE TABLE trade_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID, position_id UUID, ticker VARCHAR(20), exit_date DATE
);
CREATE TABLE signals (id UUID PRIMARY KEY DEFAULT gen_random_uuid(), status VARCHAR(30));
"""


def _ensure_calls():
    """Every ensure_* that creates a table, in an order that satisfies FKs."""
    alerts = _load("alerts_service", "services/alerts_service.py")
    return [
        database.ensure_claude_audit_log_table,  # before chat_answer_ratings (FK)
        database.ensure_monthly_pnl_snapshots_table,
        database.ensure_sector_regime_history_table,
        database.ensure_trade_plans_table,
        database.ensure_red_flag_events_table,
        database.ensure_pre_entry_validation_log_table,
        database.ensure_trailing_stop_recommendation_log_table,
        database.ensure_gemini_audit_log_table,
        database.ensure_ai_output_boundary_samples_table,
        database.ensure_api_call_log_table,
        database.ensure_trade_debriefs_table,
        database.ensure_monthly_pnl_narratives_table,
        database.ensure_fx_rate_last_good_table,
        database.ensure_momentum_signal_runs_table,
        database.ensure_nightly_job_runs_table,
        database.ensure_us_earnings_calendar_table,
        database.ensure_chat_answer_ratings_table,
        database.ensure_position_audit_log_table,
        database.ensure_position_state_history_table,
        database.ensure_position_split_adjustments_table,
        database.ensure_trade_plan_audit_log_table,
        database.ensure_si05_digest_log_table,
        database.ensure_backtest_tables,
        database.ensure_idempotency_keys_table,
        database.ensure_backtest_rule_run_tables,
        database.ensure_loop_events_table,
        database.ensure_scheduled_alert_dedup_table,
        _load("screener_batch_service", "services/screener_batch_service.py").ensure_screener_results_table,
        alerts.ensure_alerts_tables,
        _load("ai_audit_service", "services/ai_audit_service.py").ensure_ai_audit_table,
        _load("watchlist_service", "services/watchlist_service.py").ensure_watchlist_table,
        _load("ticker_universe_service", "services/ticker_universe_service.py").ensure_ticker_universe_table,
        _load("saved_filters_service", "services/saved_filters_service.py").ensure_saved_filters_table,
    ]


def _backend_created_tables():
    tables = set()
    for path in check_backend_rls.iter_backend_files(ROOT / "backend"):
        tables |= check_backend_rls.created_tables(path)
    return tables


def _drop_schema():
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL))
    try:
        with conn.cursor() as cur:
            cur.execute(f"DROP SCHEMA IF EXISTS {SCHEMA} CASCADE")
        conn.commit()
    finally:
        conn.close()


@pytest.fixture
def schema(monkeypatch):
    _drop_schema()
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL), options=PGOPTIONS)
    with conn.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {SCHEMA}")
        cur.execute(CORE_TABLES)
    conn.commit()
    conn.close()
    monkeypatch.setenv("PGOPTIONS", PGOPTIONS)
    database.reset_ensure_once()
    yield
    database.reset_ensure_once()
    _drop_schema()


def _rls_by_table():
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL), cursor_factory=RealDictCursor)
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT c.relname, c.relrowsecurity FROM pg_class c "
                "JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname = %s AND c.relkind = 'r'",
                (SCHEMA,),
            )
            return {r["relname"]: r["relrowsecurity"] for r in cur.fetchall()}
    finally:
        conn.close()


def test_every_backend_table_has_rls_on_after_its_ensure_function(schema):
    for ensure in _ensure_calls():
        ensure()
    rls = _rls_by_table()
    expected = _backend_created_tables()
    assert len(expected) >= 39  # 39 runtime CREATE TABLEs at v9.20
    missing = sorted(expected - rls.keys())
    assert missing == [], f"backend CREATE TABLEs this test did not create: {missing}"
    off = sorted(t for t in expected if rls[t] is not True)
    assert off == [], f"tables created with row-level security off: {off}"


def test_existing_table_with_rls_off_is_switched_on_and_steady_state_skips_alter(schema):
    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL), options=PGOPTIONS)
    with conn.cursor() as cur:
        # The shape a table had before this change: created, RLS off.
        cur.execute("CREATE TABLE fx_rate_last_good (pair TEXT PRIMARY KEY, rate NUMERIC, fetched_at TIMESTAMPTZ)")
    conn.commit()
    conn.close()
    assert _rls_by_table()["fx_rate_last_good"] is False

    database.ensure_fx_rate_last_good_table()
    assert _rls_by_table()["fx_rate_last_good"] is True

    # Steady state: RLS already on, so enable_rls must not issue ALTER TABLE.
    from db_rls import enable_rls

    executed = []

    class Recorder:
        def __init__(self, cur):
            self._cur = cur

        def execute(self, sql, params=None):
            executed.append(sql)
            return self._cur.execute(sql, params)

        def fetchone(self):
            return self._cur.fetchone()

    conn = psycopg2.connect(database._clean_db_url(_DATABASE_URL), options=PGOPTIONS)
    try:
        with conn.cursor() as cur:
            enable_rls(Recorder(cur), "fx_rate_last_good")
    finally:
        conn.close()
    assert not any("ALTER TABLE" in s for s in executed), executed
