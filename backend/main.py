import logging

# BLG-BE-107 (ST-02, EPIC-01, v9.0): production runs
# `uvicorn main:app --host 0.0.0.0 --port $PORT` (render.yaml's
# startCommand) with no --log-config/--log-level flag, and nothing else in
# backend/ ever configures the root logger. Uvicorn's own default logging
# setup only wires up its own named loggers ("uvicorn", "uvicorn.error",
# "uvicorn.access") -- each has propagate: False, so they never reach the
# root logger and are unaffected by this change (verified: no duplicate
# log lines, no regression to uvicorn's own access/error formatting). With
# the root logger left at its default level (WARNING) and no handler
# attached, every logger.info(...) call anywhere in application code
# (logging.getLogger(__name__), used throughout backend/services/) was
# silently filtered out before reaching a handler -- confirmed empirically
# for services/si05_digest_service.py's "SI-05 digest sent..." line
# (docs/ops/api_performance_baseline.md §36.5). basicConfig() must run
# before any other module logs anything, so it's the first statement in
# this file, ahead of every other import.
#
# ST-02 (EPIC-01, v9.5, BLG-BE-112): output is JSON Lines (NDJSON) per
# docs/specs/structured_logging_standards.md §Structured Log Format,
# replacing the plain-text format string this previously used (that gap
# was documented as DEV-v9.3-ST03-01 in that spec's Known Deviations
# section). Passing `handlers=` rather than `format=` preserves
# basicConfig()'s existing no-op-if-a-handler-already-exists behaviour
# (tests/test_root_logging_config.py::test_basicconfig_is_a_no_op_if_root_already_has_a_handler).
from utils.json_log_formatter import JsonLinesFormatter  # noqa: E402

_root_handler = logging.StreamHandler()
_root_handler.setFormatter(JsonLinesFormatter())
logging.basicConfig(level=logging.INFO, handlers=[_root_handler])

# ST-03 (EPIC-01, v9.3, BLG-BE-48): install the correlation-ID log record
# factory so every log line emitted anywhere in the backend (any
# logging.getLogger(__name__) call) carries the current request's
# correlation ID via the %(correlation_id)s field added to the format string
# above. Must run immediately after basicConfig(), before any other module
# logs anything (same ordering rationale as BLG-BE-107, above).
from utils.correlation_id import (  # noqa: E402
    install_correlation_id_log_record_factory, new_correlation_id,
    set_correlation_id, reset_correlation_id,
)
install_correlation_id_log_record_factory()

# ST-31 (EPIC-05, v9.13, BLG-OPS-19): tag every outbound market-data call
# with the feature that triggered it (utils/api_attribution.py). Installed
# before the services import requests or yfinance sessions are created.
from utils import api_attribution  # noqa: E402
api_attribution.install()

import db_pool
from utils.request_timing import track_request
from utils.path_ids import UnknownIdError, require_valid_path_ids, unknown_id_response
from fastapi import Depends, FastAPI, HTTPException, Request, Header
from starlette.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from datetime import timedelta, timezone
import time
import os
import hmac
import requests
from config import API_TITLE
from config import ALLOWED_ORIGINS
from utils.calculations import calculate_initial_stop
from utils.formatting import decimal_to_float
from utils.position_lifecycle_states import GRACE
from strategy_parameters import (
    ATR_PERIOD_DAYS,
    GRACE_PERIOD_DAYS,
    INITIAL_ATR_MULTIPLIER,
    PROFIT_ATR_MULTIPLIER,
)
from exit_reasons import EXIT_REASONS, INVALID_EXIT_REASON
from pydantic import BaseModel
from routers import validation, analytics, test, portfolio_size, trades_export, prospective_heat, alerts
from routers import watchlist as watchlist_router
from routers import digest as digest_router
from routers import ai as ai_router
from routers import news as news_router
from routers import ticker_universe as ticker_universe_router
from routers import screener as screener_router
from routers import trade_plans as trade_plans_router
from routers import earnings as earnings_router
from routers import research as research_router
from routers import portfolio_risk as portfolio_risk_router
from routers import plan_vs_reality as plan_vs_reality_router
from routers import paper_trading as paper_trading_router
from routers import pre_entry_validation as pre_entry_validation_router
from routers import red_flag_journal as red_flag_journal_router
from routers import strategy_benchmark as strategy_benchmark_router
from routers import saved_filters as saved_filters_router
from routers import changelog as changelog_router
from routers import backtest_rule_change as backtest_rule_change_router
from routers import replay as replay_router
from routers import trade_debrief as trade_debrief_router
from routers import cost_monitoring as cost_monitoring_router
from services.watchlist_service import ensure_watchlist_table
from services.saved_filters_service import ensure_saved_filters_table
from services.ai_audit_service import ensure_ai_audit_table
from services.ticker_universe_service import ensure_ticker_universe_table, ensure_company_name_column, seed_default_tickers, deactivate_invalid_tickers, backfill_company_names, backfill_legacy_ticker_created_at
from services.screener_batch_service import ensure_screener_results_table



from database import (
    get_portfolio,
    get_positions,
    update_position,
    create_position,
    update_portfolio_cash,
    get_settings,
    create_settings,
    update_settings,
    get_last_settings_change,
    create_trade_history,
    update_position_note,
    update_position_tags,
    get_all_tags,
    search_positions_by_tags,
    apply_split_adjustments,
)

from utils.pricing import (
    get_current_price,
    get_live_fx_rate,
    get_fx_rate_info,
    check_market_regime,
    calculate_atr,
    market_regime_status,
)

from models import (
    AddPositionRequest,
    SettingsRequest,
    CashTransactionRequest,
    ExitPositionRequest
)

from config import (
    API_TITLE,
    ALLOWED_ORIGINS,
    DEFAULT_FX_RATE
)

from utils.calculations import (
    # Fee calculations
    calculate_uk_entry_fees,
    calculate_us_entry_fees,
    calculate_uk_exit_fees,
    calculate_us_exit_fees,
    # P&L calculations
    calculate_position_pnl,
    calculate_exit_proceeds,
    calculate_realized_pnl,
    # Stop loss calculations
    calculate_trailing_stop,
    should_exit_position,
    calculate_holding_days
)

from services.alerts_service import ensure_alerts_tables
from services.compliance_service import get_position_compliance
from services.compliance_recheck_service import get_compliance_recheck
from services.position_service import SPLIT_PENDING_EXIT_ERROR
from services.split_service import (
    SplitNotPendingError,
    SplitSharesError,
    confirm_split,
    detect_position_splits,
)
from services.gap_risk_service import get_gap_risk
from services.position_lifecycle_service import (
    get_lifecycle_fields_for_position,
    refresh_position_lifecycle,
    compute_days_in_state,
)
from database import get_position_by_id
from database import SIGNAL_UPDATABLE_COLUMNS

from services import (
    # Position service
    get_positions_with_prices,
    analyze_positions,
    add_position,
    exit_position,
    update_note,
    update_tags,
    mark_position_reviewed,
    get_available_tags,
    filter_by_tags,
    # Portfolio service
    get_portfolio_summary,
    create_daily_snapshot,
    get_performance_history,
    # Trade service
    get_trade_history_with_stats,
    get_reflection,
    save_reflection,
    # Cash service
    create_transaction,
    get_transaction_history,
    get_cash_summary,
    # Signal service
    generate_momentum_signals,
    get_signals,
    update_signal_status,
    delete_signal,
    generate_rebalance_exit_signals,
    add_month_end_ranking_fields,
    # Nightly jobs (ST-01, ST-05)
    run_nightly_trailing_stop_update,
    run_nightly_risk_off_alerts,
    # Health service
    get_basic_health,
    get_detailed_health,
    get_operational_health,
    record_market_status_check,
    get_db_size_info,
    send_db_size_alert_if_needed,
    record_nightly_job,
    get_scheduler_health,
    # Reports service
    get_tax_year_report,
    build_tax_year_pdf,
    build_tax_year_csv,
    build_monthly_pnl_csv,
    get_monthly_pnl_report,
    get_daily_pnl_report,
    get_arc5_compliance_summary,
    get_reconciliation_report,
)
app = FastAPI(title=API_TITLE, dependencies=[Depends(require_valid_path_ids)])
app.add_exception_handler(UnknownIdError, unknown_id_response)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    # No allow_credentials (ST-29, BLG-SEC-45): the front end authenticates with
    # the X-API-Key header and never sends cookies cross-origin.
    allow_methods=["*"],
    allow_headers=["*"],
)


def _route_feature(request: Request) -> str:
    """"<METHOD> <route template>" for the route this request matched, so
    /news/AAPL and /news/MSFT are one feature. The router sets
    scope["route"] once it has matched, after this middleware runs."""
    route = request.scope.get("route")
    path = getattr(route, "path", None)
    return f"{request.method} {path}" if path else f"{request.method} unmatched"


@app.middleware("http")
async def api_attribution_middleware(request: Request, call_next):
    """ST-31 (EPIC-05, v9.13, BLG-OPS-19): attribute market-data calls made
    while handling this request to its route, then have them written in one
    batch without holding the response (ST-42, BLG-BE-195).
    Background tasks inherit the feature; calls they make after the response
    is sent are written by the next flush (screener runs flush themselves)."""
    token = api_attribution.set_feature(lambda: _route_feature(request))
    try:
        return await call_next(request)
    finally:
        api_attribution.reset_feature(token)
        if api_attribution.pending_count():
            api_attribution.flush_soon()


@app.middleware("http")
async def api_key_middleware(request: Request, call_next):
    api_key = os.environ.get("API_KEY")
    if not api_key:
        # API_KEY not set — skip auth (local dev)
        return await call_next(request)
    # Exempt OPTIONS (CORS preflight) and GET /health
    if request.method == "OPTIONS":
        return await call_next(request)
    if request.method == "GET" and request.url.path == "/health":
        return await call_next(request)
    # Validate X-API-Key header
    provided_key = request.headers.get("X-API-Key")
    if not provided_key or provided_key != api_key:
        return JSONResponse(
            status_code=401,
            content={"status": "error", "message": "Unauthorized"},
        )
    return await call_next(request)


# ST-09 (EPIC-02, v9.20, BLG-SEC-48): the access layer. The owner reaches the
# app through a Cloudflare Worker behind Cloudflare Access; the Worker adds
# EDGE_SECRET_HEADER to every request it forwards. With EDGE_SHARED_SECRET set
# on Render, a request without it (a direct call to the public onrender.com
# URL) is refused, so Access cannot be bypassed. CI and scheduled workflows send
# the same header from a GitHub secret. Unset (local dev, staging until the
# owner switches it on): no check. GET /health stays open for Render's own
# health check and the uptime alert; OPTIONS for CORS preflights. Runbook:
# docs/ops/access_control_runbook.md.
EDGE_SECRET_HEADER = "X-Edge-Secret"


@app.middleware("http")
async def edge_secret_middleware(request: Request, call_next):
    expected = os.environ.get("EDGE_SHARED_SECRET")
    if not expected:
        return await call_next(request)
    if request.method == "OPTIONS":
        return await call_next(request)
    if request.method == "GET" and request.url.path == "/health":
        return await call_next(request)
    provided = request.headers.get(EDGE_SECRET_HEADER) or ""
    if not hmac.compare_digest(provided.encode(), expected.encode()):
        return JSONResponse(
            status_code=403,
            content={"status": "error", "message": "Forbidden"},
        )
    return await call_next(request)


@app.middleware("http")
async def correlation_id_middleware(request: Request, call_next):
    """ST-03 (EPIC-01, v9.3, BLG-BE-48): assign a correlation ID to every
    request (reusing an inbound X-Correlation-ID header if the caller
    supplied one, e.g. for a request chained from another service) so every
    log line emitted while handling this request can be tied back to it.

    Registered after api_key_middleware: Starlette's http middleware runs in
    reverse-registration order on the way in (the last-registered
    `@app.middleware("http")` function is outermost), so this ordering makes
    correlation_id_middleware the outermost layer — the ID is assigned, and
    therefore present in the 401 log line too, even for a request
    api_key_middleware rejects.
    """
    incoming = request.headers.get("X-Correlation-ID")
    correlation_id = incoming if incoming else new_correlation_id()
    token = set_correlation_id(correlation_id)
    try:
        response = await call_next(request)
    finally:
        reset_correlation_id(token)
    response.headers["X-Correlation-ID"] = correlation_id
    return response


# ST-30 (EPIC-03, v9.21, BLG-SEC-47): API answers carry the owner's positions,
# trades, cash, journal and AI text, so no browser or proxy may keep a copy.
# Every response is no-store unless its path is listed here; add a path only if
# it returns no portfolio data (docs/specs/api_contracts/conventions.md §2.3).
CACHEABLE_PATHS = frozenset({"/health"})


@app.middleware("http")
async def no_store_middleware(request: Request, call_next):
    """Registered last, so it is outermost and also covers the 401 and 403
    answers of the middlewares above. Adds Server-Timing for the same reason
    (utils/request_timing.py)."""
    with track_request() as timing:
        response = await call_next(request)
    response.headers["Server-Timing"] = timing.header()
    if request.url.path not in CACHEABLE_PATHS:
        response.headers["Cache-Control"] = "no-store"
        response.headers["Pragma"] = "no-cache"
    return response


app.include_router(validation.router)
app.include_router(analytics.router)
app.include_router(test.router)
app.include_router(portfolio_size.router)
app.include_router(prospective_heat.router)
app.include_router(trades_export.router)
app.include_router(alerts.router)
app.include_router(watchlist_router.router)
app.include_router(digest_router.router)
app.include_router(ai_router.router)
app.include_router(news_router.router)
app.include_router(ticker_universe_router.router)
app.include_router(screener_router.router)
app.include_router(trade_plans_router.router)
app.include_router(earnings_router.router)
app.include_router(research_router.router)
app.include_router(portfolio_risk_router.router)
app.include_router(pre_entry_validation_router.router)
app.include_router(plan_vs_reality_router.router)
app.include_router(paper_trading_router.router)
app.include_router(red_flag_journal_router.router)
app.include_router(strategy_benchmark_router.router)
app.include_router(saved_filters_router.router)
app.include_router(changelog_router.router)
app.include_router(backtest_rule_change_router.router)
app.include_router(replay_router.router)
app.include_router(trade_debrief_router.router)
app.include_router(cost_monitoring_router.router)


@app.on_event("shutdown")
def on_shutdown():
    api_attribution.flush()
    db_pool.close_all()


@app.on_event("startup")
def on_startup():
    """Bootstrap tables after the ASGI app is ready (idempotent CREATE IF NOT EXISTS)."""
    import logging as _logging
    api_attribution.set_feature("startup")
    _log = _logging.getLogger(__name__)
    try:
        ensure_alerts_tables()
        _log.info("ensure_alerts_tables: OK")
    except Exception as _e:
        _log.error("ensure_alerts_tables FAILED at startup — alert endpoints will return 500 until fixed: %s", _e)
    try:
        ensure_watchlist_table()
        _log.info("ensure_watchlist_table: OK")
    except Exception as _e:
        _log.error("ensure_watchlist_table FAILED at startup: %s", _e)
    try:
        ensure_saved_filters_table()
        _log.info("ensure_saved_filters_table: OK")
    except Exception as _e:
        _log.error("ensure_saved_filters_table FAILED at startup: %s", _e)
    try:
        ensure_ai_audit_table()
        _log.info("ensure_ai_audit_table: OK")
    except Exception as _e:
        _log.error("ensure_ai_audit_table FAILED at startup: %s", _e)
    try:
        ensure_ticker_universe_table()
        seeded = seed_default_tickers()
        ensure_company_name_column()
        deactivated = deactivate_invalid_tickers()
        _log.info("ensure_ticker_universe_table: OK (seeded %d default tickers, deactivated %d invalid)", seeded, deactivated)
        filled = backfill_company_names()
        if filled:
            _log.info("backfill_company_names: updated %d ticker(s) with missing company names", filled)
        legacy_fixed = backfill_legacy_ticker_created_at()
        if legacy_fixed:
            _log.info("backfill_legacy_ticker_created_at: reset created_at for %d legacy ticker(s) (BLG-BE-59 fallout)", legacy_fixed)
    except Exception as _e:
        _log.error("ensure_ticker_universe_table FAILED at startup: %s", _e)
    try:
        ensure_screener_results_table()
        _log.info("ensure_screener_results_table: OK")
    except Exception as _e:
        _log.error("ensure_screener_results_table FAILED at startup: %s", _e)
    try:
        from database import ensure_lifecycle_columns
        ensure_lifecycle_columns()
        _log.info("ensure_lifecycle_columns: OK")
    except Exception as _e:
        _log.error("ensure_lifecycle_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_plan_vs_reality_columns
        ensure_plan_vs_reality_columns()
        _log.info("ensure_plan_vs_reality_columns: OK")
    except Exception as _e:
        _log.error("ensure_plan_vs_reality_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_setup_type_column
        ensure_setup_type_column()
        _log.info("ensure_setup_type_column: OK")
    except Exception as _e:
        _log.error("ensure_setup_type_column FAILED at startup: %s", _e)
    try:
        from database import ensure_triggered_by_price_alert_id_column
        ensure_triggered_by_price_alert_id_column()
        _log.info("ensure_triggered_by_price_alert_id_column: OK")
    except Exception as _e:
        _log.error("ensure_triggered_by_price_alert_id_column FAILED at startup: %s", _e)
    try:
        from database import ensure_override_acknowledged_column
        ensure_override_acknowledged_column()
        _log.info("ensure_override_acknowledged_column: OK")
    except Exception as _e:
        _log.error("ensure_override_acknowledged_column FAILED at startup: %s", _e)
    try:
        from database import ensure_thesis_feedback_column
        ensure_thesis_feedback_column()
        _log.info("ensure_thesis_feedback_column: OK")
    except Exception as _e:
        _log.error("ensure_thesis_feedback_column FAILED at startup: %s", _e)
    try:
        from database import ensure_signals_watchlisted_status
        ensure_signals_watchlisted_status()
        _log.info("ensure_signals_watchlisted_status: OK")
    except Exception as _e:
        _log.error("ensure_signals_watchlisted_status FAILED at startup: %s", _e)
    try:
        from database import ensure_signals_ticker_upper_index
        ensure_signals_ticker_upper_index()
        _log.info("ensure_signals_ticker_upper_index: OK")
    except Exception as _e:
        _log.error("ensure_signals_ticker_upper_index FAILED at startup: %s", _e)
    try:
        from database import ensure_last_reviewed_at_column
        ensure_last_reviewed_at_column()
        _log.info("ensure_last_reviewed_at_column: OK")
    except Exception as _e:
        _log.error("ensure_last_reviewed_at_column FAILED at startup: %s", _e)
    try:
        # ST-09 (BLG-BE-205, v9.17, DS-40): both stop recompute paths write these two
        # columns when they raise a stop, so add them before the first recompute.
        from database import ensure_stop_last_moved_columns
        ensure_stop_last_moved_columns()
        _log.info("ensure_stop_last_moved_columns: OK")
    except Exception as _e:
        _log.error("ensure_stop_last_moved_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_signals_allocation_insufficient_status
        ensure_signals_allocation_insufficient_status()
        _log.info("ensure_signals_allocation_insufficient_status: OK")
    except Exception as _e:
        _log.error("ensure_signals_allocation_insufficient_status FAILED at startup: %s", _e)
    try:
        # ST-28 (BLG-SPEC-206, v9.20, DS-47): the exit_reason CHECKs accept
        # every value in exit_reasons.py (adds Rebalance Exit once).
        from database import ensure_exit_reason_checks
        _log.info("ensure_exit_reason_checks: OK (updated: %s)", ensure_exit_reason_checks() or "none")
    except Exception as _e:
        _log.error("ensure_exit_reason_checks FAILED at startup: %s", _e)
    try:
        from database import ensure_signals_reason_column
        ensure_signals_reason_column()
        _log.info("ensure_signals_reason_column: OK")
    except Exception as _e:
        _log.error("ensure_signals_reason_column FAILED at startup: %s", _e)
    try:
        from database import ensure_red_flag_events_table
        ensure_red_flag_events_table()
        _log.info("ensure_red_flag_events_table: OK")
    except Exception as _e:
        _log.error("ensure_red_flag_events_table FAILED at startup: %s", _e)
    try:
        from database import ensure_pre_entry_validation_log_table
        ensure_pre_entry_validation_log_table()
        _log.info("ensure_pre_entry_validation_log_table: OK")
    except Exception as _e:
        _log.error("ensure_pre_entry_validation_log_table FAILED at startup: %s", _e)
    try:
        from database import ensure_gemini_audit_log_table
        ensure_gemini_audit_log_table()
        _log.info("ensure_gemini_audit_log_table: OK")
    except Exception as _e:
        _log.error("ensure_gemini_audit_log_table FAILED at startup: %s", _e)
    try:
        from database import ensure_positions_user_fill_price_column
        ensure_positions_user_fill_price_column()
        _log.info("ensure_positions_user_fill_price_column: OK")
    except Exception as _e:
        _log.error("ensure_positions_user_fill_price_column FAILED at startup: %s", _e)
    try:
        from database import ensure_trade_history_fill_price_column
        ensure_trade_history_fill_price_column()
        _log.info("ensure_trade_history_fill_price_column: OK")
    except Exception as _e:
        _log.error("ensure_trade_history_fill_price_column FAILED at startup: %s", _e)
    try:
        from database import ensure_planned_entry_price_column
        ensure_planned_entry_price_column()
        _log.info("ensure_planned_entry_price_column: OK")
    except Exception as _e:
        _log.error("ensure_planned_entry_price_column FAILED at startup: %s", _e)
    try:
        from database import ensure_trade_plan_pre_entry_columns
        ensure_trade_plan_pre_entry_columns()
        _log.info("ensure_trade_plan_pre_entry_columns: OK")
    except Exception as _e:
        _log.error("ensure_trade_plan_pre_entry_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_strategy_version_at_entry_columns
        ensure_strategy_version_at_entry_columns()
        _log.info("ensure_strategy_version_at_entry_columns: OK")
    except Exception as _e:
        _log.error("ensure_strategy_version_at_entry_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_settings_concentration_columns
        ensure_settings_concentration_columns()
        _log.info("ensure_settings_concentration_columns: OK")
    except Exception as _e:
        _log.error("ensure_settings_concentration_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_si05_digest_log_table
        ensure_si05_digest_log_table()
        _log.info("ensure_si05_digest_log_table: OK")
    except Exception as _e:
        _log.error("ensure_si05_digest_log_table FAILED at startup: %s", _e)
    try:
        from database import ensure_trade_plans_extended_status
        ensure_trade_plans_extended_status()
        _log.info("ensure_trade_plans_extended_status: OK")
    except Exception as _e:
        _log.error("ensure_trade_plans_extended_status FAILED at startup: %s", _e)
    try:
        from database import ensure_trade_cost_columns
        ensure_trade_cost_columns()
        _log.info("ensure_trade_cost_columns: OK")
    except Exception as _e:
        _log.error("ensure_trade_cost_columns FAILED at startup: %s", _e)
    try:
        from database import ensure_signals_exit_rebalance_status
        ensure_signals_exit_rebalance_status()
        _log.info("ensure_signals_exit_rebalance_status: OK")
    except Exception as _e:
        _log.error("ensure_signals_exit_rebalance_status FAILED at startup: %s", _e)
    try:
        from database import ensure_risk_off_exit_column
        ensure_risk_off_exit_column()
        _log.info("ensure_risk_off_exit_column: OK")
    except Exception as _e:
        _log.error("ensure_risk_off_exit_column FAILED at startup: %s", _e)
    try:
        from database import ensure_trade_plans_active_requires_position_constraint
        ensure_trade_plans_active_requires_position_constraint()
        _log.info("ensure_trade_plans_active_requires_position_constraint: OK")
    except Exception as _e:
        _log.error("ensure_trade_plans_active_requires_position_constraint FAILED at startup: %s", _e)
    try:
        # ST-11 (BLG-BE-211, v9.17, DS-41): close `active` plans whose linked
        # position is already closed. Idempotent; the count is the deploy-time
        # record BLG-BE-211 asks for (0 on every later startup).
        from database import backfill_closed_position_trade_plans
        _closed_plan_ids = backfill_closed_position_trade_plans()
        _log.info("backfill_closed_position_trade_plans: closed %d trade plan(s)", len(_closed_plan_ids))
    except Exception as _e:
        _log.error("backfill_closed_position_trade_plans FAILED at startup: %s", _e)
    try:
        from utils.feature_flags import log_flag_states
        log_flag_states()
    except Exception as _e:
        _log.warning("feature_flags startup log failed: %s", _e)


@app.get("/")
def root():
    return {"status": "ok", "message": "Trading Assistant API v1.0"}


def _settings_request_source(header_value):
    """ST-26: 'settings_page' only when the Settings page says so; any other caller is 'api'."""
    return "settings_page" if header_value == "settings_page" else "api"


@app.get("/settings")
@db_pool.shared_reads()
def get_settings_endpoint():
    """Get user settings"""
    try:
        settings = get_settings()
        if not settings:
            # Return default settings if none exist
            return {
                "status": "ok",
                "data": []
            }
        
        settings_list = [decimal_to_float(s) for s in settings]
        # ST-26 (BLG-SEC-41, v9.12): the most recent logged save, or None.
        # ST-29 (BLG-BE-181, v9.18): a failed change-log read must not fail the
        # settings read; it logs a warning and returns last_change: null.
        try:
            last_change = get_last_settings_change()
        except Exception as change_log_error:
            import logging as _logging
            _logging.getLogger(__name__).warning(
                "GET /settings: settings change-log read failed; returning last_change null: %s",
                change_log_error,
            )
            last_change = None
        settings_list[0]["last_change"] = last_change
        return {
            "status": "ok",
            "data": settings_list
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


# ST-08 (EPIC-02, v9.13, BLG-API-07): the four strategy parameters fixed by
# strategy_rules.md §11. No stop path reads them from settings, so a write that
# sets one is rejected rather than stored and silently ignored (API Contracts &
# Documentation Owner ruling (A), ESC-EXEC-20261017-04). A field counts only if
# the request sets it to a non-null value; absent or null is a no-op.
FIXED_STRATEGY_SETTINGS_FIELDS = ("min_hold_days", "atr_period", "atr_multiplier_initial", "atr_multiplier_trailing")


def _fixed_strategy_fields_rejection(request: SettingsRequest):
    offending = [
        f for f in FIXED_STRATEGY_SETTINGS_FIELDS
        if f in request.model_fields_set and getattr(request, f) is not None
    ]
    if not offending:
        return None
    return JSONResponse(status_code=400, content={
        "status": "error",
        "message": (
            f"{', '.join(offending)} cannot be set through the Settings API. These strategy "
            f"parameters are fixed by strategy_rules.md §11 (grace period {GRACE_PERIOD_DAYS} days, "
            f"ATR period {ATR_PERIOD_DAYS}, initial multiplier {INITIAL_ATR_MULTIPLIER:g}×, trailing "
            f"multiplier {PROFIT_ATR_MULTIPLIER:g}×); changing them is a §12.3 strategy change."
        ),
    })


@app.post("/settings")
def create_settings_endpoint(request: SettingsRequest, x_request_source: Optional[str] = Header(None)):
    """Create new settings. X-Request-Source: settings_page tags the change-log rows (ST-26)."""
    rejection = _fixed_strategy_fields_rejection(request)
    if rejection is not None:
        return rejection
    try:
        settings_data = request.dict()
        new_settings = create_settings(settings_data, request_source=_settings_request_source(x_request_source))
        return {
            "status": "ok",
            "data": decimal_to_float(new_settings)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.patch("/settings/{settings_id}")
def update_settings_endpoint(settings_id: str, request: SettingsRequest, x_request_source: Optional[str] = Header(None)):
    """Update existing settings. X-Request-Source: settings_page tags the change-log rows (ST-26)."""
    rejection = _fixed_strategy_fields_rejection(request)
    if rejection is not None:
        return rejection
    try:
        settings_data = {k: v for k, v in request.dict().items() if v is not None}
        updated_settings = update_settings(settings_id, settings_data, request_source=_settings_request_source(x_request_source))
        return {
            "status": "ok",
            "data": decimal_to_float(updated_settings)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions")
@db_pool.shared_reads()
def get_positions_endpoint():
    """Get open positions with live prices and lifecycle state."""
    try:
        positions = get_positions_with_prices()
        for pos in positions:
            lifecycle = get_lifecycle_fields_for_position(pos)
            pos.update(lifecycle)
            # ST-11 (BLG-BE-90, EPIC-04, v8.7): position_state/state_entered_at
            # are overwritten above with the authoritative post-refresh
            # values from `lifecycle`; state_history was only carried on
            # `pos` as prefetch input for refresh_position_lifecycle() (see
            # get_positions_with_prices()) and was never part of this
            # endpoint's documented response contract -- drop it so the
            # response shape is unchanged from before this optimisation.
            pos.pop("state_history", None)
            # ST-17 (BLG-BE-176, v9.16): lifecycle input only, like state_history.
            pos.pop("native_entry_price", None)
        # ST-01 (BLG-FEAT-105, v9.21): month-end ranking fields.
        add_month_end_ranking_fields(positions)
        return positions
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/portfolio")
@db_pool.shared_reads()
def get_portfolio_endpoint():
    """Returns portfolio with live prices"""
    try:
        portfolio_data = get_portfolio_summary()
        return {
            "status": "ok",
            "data": portfolio_data
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})

# ST-10 (BLG-BE-188, v9.14): exit_position's ValueErrors that mean the
# position cannot be found; every other ValueError is a 400 validation error
# (position_endpoints.md §POST /positions/{position_id}/exit Errors).
EXIT_NOT_FOUND_ERRORS = {"Position not found", "Portfolio not found"}
from utils.exit_idempotency import EXIT_KEY_REUSED_ERROR, EXIT_POSITION_CHANGED_ERROR  # noqa: E402


@app.post("/positions/{position_id}/exit")
def exit_position_endpoint(position_id: str, request: ExitPositionRequest):
    # ST-02 (BLG-SPEC-186, v9.13): only the allowed values (DS-34 CHECK
    # constraint) are stored; anything else is a 400, as the contract says.
    if request.exit_reason is not None and request.exit_reason not in EXIT_REASONS:
        raise HTTPException(status_code=400, detail=INVALID_EXIT_REASON)
    try:
        result = exit_position(
            position_id=position_id,
            exit_price=request.exit_price,
            shares=request.shares,
            exit_date=request.exit_date,
            exit_reason=request.exit_reason,
            exit_fx_rate=request.exit_fx_rate,
            exit_note=request.exit_note,
            idempotency_key=str(request.idempotency_key) if request.idempotency_key else None,
        )
    except ValueError as e:
        status_code = 404 if str(e) in EXIT_NOT_FOUND_ERRORS else 400
        # ST-27 (BLG-BE-223, v9.18): a pending split is a state conflict.
        # ST-21 (BLG-BE-228, v9.19): so is a position changed mid-exit.
        if str(e) in (SPLIT_PENDING_EXIT_ERROR, EXIT_POSITION_CHANGED_ERROR, EXIT_KEY_REUSED_ERROR):
            status_code = 409
        raise HTTPException(status_code=status_code, detail=str(e))
    # A replayed request (already_recorded) synced the paper account the first time.
    if (result.get("market") == "US" and not result.get("is_partial_exit")
            and not result.get("already_recorded")):
        try:
            from services.alpaca_paper_sync_service import sync_close_paper_position
            sync_close_paper_position(result["ticker"])
        except Exception:
            pass  # best-effort sync; primary operation already succeeded
    return {"status": "ok", "data": result}

# ST-10 (BLG-BE-159, v9.12): a supplied entry stop is rejected, never silently
# ignored. Strategy Rules & System Intent Owner ruling ESC-EXEC-20261013-06: the
# initial stop is system-set (strategy_rules.md §5, §11). The multiplier comes
# from the §11 constant so the message cannot drift from it.
STOP_PRICE_NOT_ACCEPTED = (
    "stop_price is not accepted. The initial stop is set by the system at "
    f"entry price − {INITIAL_ATR_MULTIPLIER:g} × ATR (strategy_rules.md §5, §11)."
)


def _write_trade_entry_override_event(ticker, position_id=None) -> None:
    try:
        from database import create_red_flag_event, ensure_red_flag_events_table
        ensure_red_flag_events_table()
        create_red_flag_event(
            event_type="pre_entry_override",
            ticker=ticker,
            position_id=str(position_id) if position_id else None,
            context={"source": "trade_entry", "override_acknowledged": True},
        )
    except Exception as exc:
        # ST-27 (BLG-BE-185, v9.20): logged and counted, still non-blocking.
        from services.health_service import record_red_flag_write_failure
        record_red_flag_write_failure("pre_entry_override", ticker, exc)


@app.post("/portfolio/position")
def add_position_endpoint(request: AddPositionRequest):
    """Add a new position to the portfolio"""
    if request.stop_price is not None:
        raise HTTPException(status_code=400, detail=STOP_PRICE_NOT_ACCEPTED)
    try:
        def _create():
            result = add_position(
                ticker=request.ticker,
                market=request.market,
                entry_date=request.entry_date,
                shares=request.shares,
                entry_price=request.entry_price,
                fill_price=request.fill_price,
                fx_rate=request.fx_rate,
                atr_value=request.atr_value,
                entry_note=request.entry_note,
                tags=request.tags,
                trade_plan_id=request.trade_plan_id
            )

            # ST-01 (BLG-FE-244, EPIC-01, v9.15): an entry saved with the
            # pre-entry acknowledgement ticked writes one pre_entry_override
            # event, as the Trade Plan path does (source "trade_entry"), so the
            # Red Flag Journal and the SI-05 digest count it. A failed event
            # write never fails the save.
            if request.pre_entry_override_acknowledged:
                _write_trade_entry_override_event(result.get("ticker") or request.ticker, result.get("position_id"))

            if request.market == "US":
                try:
                    from services.alpaca_paper_sync_service import sync_open_paper_position
                    sync_open_paper_position(request.ticker, request.shares, result["position_id"])
                except Exception:
                    pass  # best-effort sync; primary operation already succeeded

            return {
                "status": "ok",
                "data": result
            }

        if request.idempotency_key:
            portfolio = get_portfolio()
            portfolio_id = str(portfolio["id"]) if portfolio else None
            if portfolio_id:
                from utils.idempotency import replay_or_create
                return replay_or_create(portfolio_id, "POST /portfolio/position", request.idempotency_key, _create)
        return _create()

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/positions/analyze")
def analyze_positions_endpoint():
    """Run daily position analysis with live prices and market regime"""
    try:
        result = analyze_positions()
        return {
            "status": "ok",
            "data": result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        print(f"\n❌ ANALYSIS FAILED: {str(e)}")
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/positions/nightly-stop-update")
def nightly_stop_update_endpoint():
    """ST-01 (BLG-FEAT-46): Recompute trailing stop for all open positions and store.

    Spec: docs/specs/api_contracts/position_endpoints.md#POST /positions/nightly-stop-update
    """
    try:
        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): detect splits on
        # held tickers first, so a newly split position is paused this run.
        # Never raises; a provider failure is reported per ticker.
        split_summary = detect_position_splits()
        result = run_nightly_trailing_stop_update()
        result["splits"] = split_summary
        record_nightly_job("trailing_stop", "ok", detail=result)
        return {"status": "ok", "data": result}
    except ValueError as e:
        record_nightly_job("trailing_stop", "error", error=str(e))
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        record_nightly_job("trailing_stop", "error", error=str(e))
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/positions/risk-off-alerts")
def risk_off_alerts_endpoint():
    """ST-05 (BLG-FEAT-49): Flag open positions with risk_off_exit alert per market regime.

    Spec: docs/specs/api_contracts/position_endpoints.md#POST /positions/risk-off-alerts

    ST-02 (BLG-OPS-145, EPIC-01, v8.8): now recorded in the GET /health/scheduler job
    registry (job name "risk_off_alerts") so a missed or failed nightly run is visible —
    previously this endpoint's outcome was never recorded, leaving no way to detect the
    scheduled workflow's absence (root cause of the RISK OFF badge staying permanently stuck).
    """
    try:
        result = run_nightly_risk_off_alerts()
        record_nightly_job("risk_off_alerts", "ok", detail=result)
        return {"status": "ok", "data": result}
    except ValueError as e:
        record_nightly_job("risk_off_alerts", "error", error=str(e))
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        record_nightly_job("risk_off_alerts", "error", error=str(e))
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/signals/rebalance-exit")
def rebalance_exit_signals_endpoint():
    """ST-03 (BLG-FEAT-47): Generate exit_rebalance signals on last trading day of month.

    Spec: docs/specs/api_contracts/signal_endpoints.md#POST /signals/rebalance-exit
    """
    try:
        result = generate_rebalance_exit_signals()
        if result.get("screener_run_missing"):
            # ST-05 (BLG-GOV-391 / BLG-OPS-190, v9.13): month-end with no momentum
            # ranking for today. No signals were created; a 503 fails
            # rebalance-exit.yml (curl -f), which is the alert.
            record_nightly_job("rebalance_exit", "error", error=result["message"], detail=result)
            return JSONResponse(status_code=503, content={"status": "error", "message": result["message"], "data": result})
        record_nightly_job("rebalance_exit", "ok", detail=result)
        # inv_vol_sizing runs inside generate_rebalance_exit_signals for sized signals
        record_nightly_job("inv_vol_sizing", "ok", detail={"note": "co-invoked by rebalance-exit"})
        return {"status": "ok", "data": result}
    except ValueError as e:
        record_nightly_job("rebalance_exit", "error", error=str(e))
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        record_nightly_job("rebalance_exit", "error", error=str(e))
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/portfolio/snapshot")
def create_snapshot_endpoint():
    """Create a daily snapshot of portfolio performance"""
    try:
        snapshot = create_daily_snapshot()
        return {
            "status": "ok",
            "data": snapshot
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/portfolio/history")
@db_pool.shared_reads()
def get_history_endpoint(days: int = 30):
    """Get portfolio performance history for the last N days"""
    try:
        history = get_performance_history(days)
        return {
            "status": "ok",
            "data": history
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/cash/transaction")
def create_cash_transaction_endpoint(request: CashTransactionRequest):
    """Create a cash transaction (deposit or withdrawal)"""
    try:
        result = create_transaction(
            transaction_type=request.type,
            amount=request.amount,
            date=request.date,
            note=request.note
        )
        
        return {
            "status": "ok",
            "data": result
        }
    except ValueError as e:
        # ValueError from service = business logic error (400)
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/cash/transactions")
@db_pool.shared_reads()
def get_cash_transactions_endpoint(order: str = "DESC"):
    """Get all cash transactions"""
    try:
        transactions = get_transaction_history(order)
        return {
            "status": "ok",
            "data": transactions
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.get("/cash/summary")
@db_pool.shared_reads()
def get_cash_summary_endpoint():
    """Get summary of all deposits and withdrawals"""
    try:
        summary = get_cash_summary()
        return {
            "status": "ok",
            "data": summary
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})

@app.get("/trades")
@db_pool.shared_reads()
def get_trades_endpoint():
    """Get trade history with statistics"""
    try:
        trade_data = get_trade_history_with_stats()
        return {
            "status": "ok",
            "data": trade_data
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


# ---------------------------------------------------------------------------
# Reports endpoints — ST-04, EPIC-02, v2.0 / ST-12 PDF export, EPIC-05, v2.1
# Spec: docs/specs/api_contracts/reports_endpoints.md v0.3
# ---------------------------------------------------------------------------

@app.get("/reports/tax-year")
@db_pool.shared_reads()
def get_tax_year_report_endpoint(year: Optional[int] = None, format: Optional[str] = None):
    """
    GET /reports/tax-year?year=YYYY[&format=pdf|csv]

    Returns a UK tax-year P&L statement for all closed trades whose
    exit_date falls within the specified tax year (6 April to 5 April).
    When format=pdf, returns a PDF file download instead of JSON.
    When format=csv, returns a CSV file download instead of JSON.
    Spec: reports_endpoints.md v0.3
    """
    from fastapi.responses import JSONResponse, Response
    if year is None:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year parameter is required"})
    if year < 1000 or year > 9999:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year must be a valid four-digit integer"})
    if format is not None and format not in ("pdf", "csv"):
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "format must be one of: pdf, csv"})
    try:
        data = get_tax_year_report(year)
        if format == "pdf":
            pdf_bytes = build_tax_year_pdf(data)
            return Response(
                content=pdf_bytes,
                media_type="application/pdf",
                headers={
                    "Content-Disposition": f'attachment; filename="tax-year-{year}-pnl.pdf"'
                },
            )
        if format == "csv":
            csv_text = build_tax_year_csv(data)
            return Response(
                content=csv_text.encode("utf-8"),
                media_type="text/csv",
                headers={
                    "Content-Disposition": f'attachment; filename="tax-year-{year}-pnl.csv"'
                },
            )
        return {"status": "ok", "data": data}
    except ValueError as e:
        msg = str(e)
        if "not started yet" in msg:
            return JSONResponse(status_code=400,
                content={"status": "error", "message": "tax year has not started yet"})
        return JSONResponse(status_code=404,
            content={"status": "error", "message": msg})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.get("/reports/reconciliation")
def get_reconciliation_report_endpoint(year: Optional[int] = None):
    """
    GET /reports/reconciliation?year=YYYY

    P&L / tax record reconciliation report (ST-01, EPIC-01, v8.2, BLG-FEAT-88):
    compares the Tax Year report's system-computed realised P&L total against
    an independently re-derived export-side sum for the same tax year.
    Spec: reports_endpoints.md §GET /reports/reconciliation
    """
    if year is None:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year parameter is required"})
    if year < 1000 or year > 9999:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year must be a valid four-digit integer"})
    try:
        data = get_reconciliation_report(year)
        return {"status": "ok", "data": data}
    except ValueError as e:
        msg = str(e)
        if "not started yet" in msg:
            return JSONResponse(status_code=400,
                content={"status": "error", "message": "tax year has not started yet"})
        return JSONResponse(status_code=404,
            content={"status": "error", "message": msg})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.get("/reports/daily-pnl")
def get_daily_pnl_endpoint(year: int, month: int):
    """
    GET /reports/daily-pnl?year=YYYY&month=MM

    Day-granularity sibling of GET /reports/monthly-pnl for the Trade History
    Calendar View (ST-04, BLG-FE-118, v7.5) — day-bucketed realised P&L for a
    single calendar month, plus the same current-snapshot
    estimated_unrealised_pnl/unrealised_note pair (never shown per-day).
    Spec: reports_endpoints.md §GET /reports/daily-pnl
    """
    try:
        if not (1 <= month <= 12):
            raise HTTPException(status_code=400, detail="month must be between 1 and 12")
        report = get_daily_pnl_report(year, month)
        return {
            "status": "ok",
            "data": report["days"],
            "estimated_unrealised_pnl": report["estimated_unrealised_pnl"],
            "unrealised_note": report["unrealised_note"],
            # ST-30 (BLG-SPEC-203, v9.18): positions valued at a stale price.
            "unrealised_price_stale_count": report.get("unrealised_price_stale_count", 0),
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500,
            content={"status": "error", "message": "Internal server error"})


@app.get("/reports/monthly-pnl")
def get_monthly_pnl_endpoint(year: Optional[int] = None, format: Optional[str] = None):
    """
    GET /reports/monthly-pnl[?year=YYYY][&format=csv]

    Returns month-by-month realised P&L for the current and prior calendar year,
    plus a compliance_summary (30d Arc 5 compliance metrics) and (v7.0, ST-14,
    BLG-FEAT-70) a current-snapshot estimated_unrealised_pnl/unrealised_note pair
    — same field/computation as the Tax Year tab, top-level siblings of `data`.
    When `year` is given (a UK tax-year start year, e.g. 2024 for 2024/25):
    scopes the returned months to that tax year (Apr 6 - Apr 5) instead of the
    default fixed rolling window (ST-03, EPIC-01, v9.8, BLG-FE-190) -- lets the
    Monthly tab's own Tax Year filter, and the restated-months notice link from
    the Tax Year tab, show months outside the default window.
    When format=csv, returns a CSV file download of the month rows instead of
    JSON (ST-05, EPIC-05, v7.8, BLG-FEAT-81) -- mirrors GET /reports/tax-year's
    existing format=csv handler.
    Spec: reports_endpoints.md §GET /reports/monthly-pnl (v0.6, ST-03 v4.7; v0.7, ST-14 v7.0; v0.8, ST-05 v7.8; v0.9, ST-03 v9.8)
    """
    from fastapi.responses import Response
    if format is not None and format != "csv":
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "format must be: csv"})
    if year is not None and (year < 1000 or year > 9999):
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year must be a valid four-digit integer"})
    try:
        report = get_monthly_pnl_report(year=year)
        if format == "csv":
            csv_text = build_monthly_pnl_csv(report["months"])
            return Response(
                content=csv_text.encode("utf-8"),
                media_type="text/csv",
                headers={
                    "Content-Disposition": 'attachment; filename="monthly-pnl.csv"'
                },
            )
        compliance_summary = get_arc5_compliance_summary(period_days=30)
        return {
            "status": "ok",
            "data": report["months"],
            "estimated_unrealised_pnl": report["estimated_unrealised_pnl"],
            "unrealised_note": report["unrealised_note"],
            # ST-30 (BLG-SPEC-203, v9.18): positions valued at a stale price.
            "unrealised_price_stale_count": report.get("unrealised_price_stale_count", 0),
            "compliance_summary": compliance_summary,
        }
    except ValueError as e:
        msg = str(e)
        if "not started yet" in msg:
            return JSONResponse(status_code=400,
                content={"status": "error", "message": "tax year has not started yet"})
        return JSONResponse(status_code=404,
            content={"status": "error", "message": msg})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500,
            content={"status": "error", "message": "Internal server error"})


# ---------------------------------------------------------------------------
# Trade reflection endpoints — ST-02, EPIC-01, v1.9
# Spec: docs/specs/frontend/pages/trade_reflection.md §7
# Data model: docs/specs/data_model.md §v1.8
# ---------------------------------------------------------------------------

# ─── Monthly P&L AI narrative (ST-25, EPIC-04, v9.11, BLG-FEAT-59) ──────────
# Advisory-only AI summary of one tax year's Monthly P&L figures. §13
# CONDITIONAL — docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md.
# Contract: reports_endpoints.md §GET/§POST /reports/monthly-pnl/narrative.
# Security: docs/design/2026-10-08__release-v9.11/monthly-pnl-ai-narrative/ai_endpoint_security_checklist.md
_MONTHLY_NARRATIVE_LIMIT = 10  # requests/minute/IP, same as /ai/daily-briefing


class MonthlyNarrativeRequest(BaseModel):
    year: int
    regenerate: bool = False


def _narrative_year_error(year: int):
    if year < 1000 or year > 9999:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "year must be a valid four-digit integer"})
    return None


@app.get("/reports/monthly-pnl/narrative")
def get_monthly_pnl_narrative_endpoint(year: int):
    """
    GET /reports/monthly-pnl/narrative?year=YYYY

    The stored AI summary for that tax year, if one was written from the
    current figures; otherwise narrative/source/generated_at are null. Never
    calls the model.
    Spec: reports_endpoints.md §GET /reports/monthly-pnl/narrative (v0.15, ST-25 v9.11)
    """
    from services.monthly_pnl_narrative_service import get_stored_narrative
    err = _narrative_year_error(year)
    if err:
        return err
    try:
        return {"status": "ok", "data": get_stored_narrative(year)}
    except ValueError:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "tax year has not started yet"})
    except Exception:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500,
            content={"status": "error", "message": "Internal server error"})


@app.post("/reports/monthly-pnl/narrative")
def post_monthly_pnl_narrative_endpoint(body: MonthlyNarrativeRequest, request: Request):
    """
    POST /reports/monthly-pnl/narrative  {"year": YYYY, "regenerate": false}

    Returns the stored AI summary for the tax year's current figures, or
    generates one (regenerate=true always generates). Rate limit 10/min/IP;
    daily cap of 40 model calls (429); fails closed with 503.
    Spec: reports_endpoints.md §POST /reports/monthly-pnl/narrative (v0.15, ST-25 v9.11)
    """
    from services.rate_limiter import _ai_limiter
    from services.monthly_pnl_narrative_service import (
        generate_narrative, NarrativeCapReached, NarrativeUnavailable, NoMonthsInRange,
    )
    from datetime import datetime as _dt, timedelta as _td, timezone as _tz
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = _ai_limiter.is_allowed(
        f"monthly-pnl-narrative:{client_ip}", limit=_MONTHLY_NARRATIVE_LIMIT
    )
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    err = _narrative_year_error(body.year)
    if err:
        return err
    try:
        return {"status": "ok", "data": generate_narrative(body.year, regenerate=body.regenerate)}
    except NoMonthsInRange:
        return JSONResponse(status_code=404,
            content={"status": "error", "message": "No closed trades in this tax year."})
    except NarrativeCapReached:
        now = _dt.now(_tz.utc)
        midnight = (now + _td(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return JSONResponse(
            status_code=429,
            content={"status": "error", "message": "Daily limit for AI summaries reached. Try again tomorrow."},
            headers={"Retry-After": str(int((midnight - now).total_seconds()) + 1)},
        )
    except NarrativeUnavailable:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=503,
            content={"status": "error", "message": "AI summary is unavailable right now."})
    except ValueError:
        return JSONResponse(status_code=400,
            content={"status": "error", "message": "tax year has not started yet"})
    except Exception:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500,
            content={"status": "error", "message": "Internal server error"})


class ReflectionRequest(BaseModel):
    trade_rationale: Optional[str] = None
    what_worked: Optional[str] = None
    what_didnt_work: Optional[str] = None
    discipline_assessment: Optional[str] = None
    key_takeaway: Optional[str] = None


@app.get("/trades/{trade_id}/reflection")
def get_trade_reflection_endpoint(trade_id: str):
    """
    GET /trades/{trade_id}/reflection

    Retrieve the saved reflection for a closed trade.
    Returns 404 if no reflection has been saved yet.
    Spec: trade_reflection.md §7
    """
    try:
        reflection = get_reflection(trade_id)
        if reflection is None:
            raise HTTPException(status_code=404, detail="No reflection found for this trade")
        return {"status": "ok", "data": reflection}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/trades/{trade_id}/reflection")
def save_trade_reflection_endpoint(trade_id: str, request: ReflectionRequest):
    """
    POST /trades/{trade_id}/reflection

    Create or update (upsert) the reflection for a closed trade.
    All five fields are optional — any subset (including all null) is valid.
    Returns 404 if trade_id does not exist in trade_history.
    Spec: trade_reflection.md §7
    """
    try:
        data = request.model_dump()
        reflection = save_reflection(trade_id, data)
        return {"status": "ok", "data": reflection}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


class TradeCostsRequest(BaseModel):
    commission_gbp: Optional[float] = None
    spread_cost_gbp: Optional[float] = None


@app.patch("/trades/{trade_id}/costs")
def update_trade_costs_endpoint(trade_id: str, request: TradeCostsRequest):
    """
    PATCH /trades/{trade_id}/costs

    Record or update commission and spread cost (in GBP) for a closed trade.
    Both fields are optional; send only the fields you want to update.
    Returns 404 if trade_id does not exist in trade_history.
    Spec: docs/specs/api_contracts/trade_endpoints.md — ST-03 (EPIC-02, v6.0)
    """
    from database import update_trade_costs

    try:
        portfolio = get_portfolio()
        if not portfolio:
            raise HTTPException(status_code=404, detail="Portfolio not found")
        portfolio_id = str(portfolio["id"])

        updated = update_trade_costs(
            trade_id=trade_id,
            portfolio_id=portfolio_id,
            commission_gbp=request.commission_gbp,
            spread_cost_gbp=request.spread_cost_gbp,
        )
        if not updated:
            raise HTTPException(status_code=404, detail="Trade not found")
        return {"status": "ok", "data": {"trade_id": trade_id}}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.post("/signals/generate")
def generate_signals_endpoint(
    lookback_days: int = 252,
    top_n: int = 5
):
    """Generate momentum signals"""
    try:
        result = generate_momentum_signals(
            lookback_days=lookback_days,
            top_n=top_n,
            ma_period=200,
            atr_period=14,
            volatility_window=60,
        )
        
        return {
            "status": "ok",
            "data": result
        }
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/market/regime")
def get_market_regime():
    """
    GET /market/regime (ST-19, BLG-BE-140, EPIC-03, v9.11)

    Read-only US/UK market regime for display (Dashboard regime widgets).
    The frontend previously read regime from GET /positions/analyze, which
    fetches live prices and ATR for every open position and writes stops, so
    simply viewing the regime could move a stop. This endpoint only reads
    check_market_regime()'s cached result (5-minute cache, the same source
    /positions/analyze and /market/status use): no position read, no write,
    no FX call. Contract: docs/specs/api_contracts/market_endpoints.md.
    """
    try:
        regime = check_market_regime()
        as_of = regime.get("date")
        return {
            "status": "ok",
            "data": [
                {"market": "US", "status": market_regime_status(regime, "US")},
                {"market": "UK", "status": market_regime_status(regime, "UK")},
            ],
            "as_of": as_of.isoformat() if hasattr(as_of, "isoformat") else as_of,
        }
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/market/atr/{ticker}")
def get_market_atr(ticker: str, market: str):
    """
    GET /market/atr/{ticker}?market=UK|US (ST-17, BLG-BE-146, EPIC-03, v9.12)

    Read-only 14-day ATR preview for Trade Entry, so the system stop, risk and
    suggested shares show before save. The ticker is normalised and the ATR
    fetched exactly as add_position() does (calculate_atr()), so the preview
    stop equals the initial_stop that save stores for the same inputs. `atr`
    is native currency, or null when it cannot be fetched (save then falls
    back to 2% of entry). No write. Contract:
    docs/specs/api_contracts/market_endpoints.md.
    """
    if market not in ("UK", "US"):
        raise HTTPException(status_code=400, detail="market must be 'UK' or 'US'")
    symbol = ticker.strip().upper()
    if not symbol:
        raise HTTPException(status_code=400, detail="ticker is required")
    # Same normalisation as add_position(): a .L suffix means UK, and UK
    # tickers are fetched with the suffix.
    if symbol.endswith(".L"):
        market = "UK"
    elif market == "UK":
        symbol = f"{symbol}.L"
    try:
        atr = calculate_atr(symbol)
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")
    return {
        "status": "ok",
        "data": {
            "ticker": symbol[:-2] if market == "UK" else symbol,
            "market": market,
            "atr": float(atr) if atr else None,
            "atr_period": 14,
            "as_of": datetime.now(timezone.utc).isoformat(),
        },
    }


@app.get("/market/status")
def get_market_status():
    """
    Get current market regime (SPY and FTSE vs 200-day MA)
    Returns live FX rate as well
    
    This endpoint provides real-time market status for the Signals page
    """
    try:
        print("\n📊 Fetching market status...")
        
        # Reuse existing check_market_regime() function
        market_regime = check_market_regime()
        record_market_status_check()

        # Get live FX rate, with its source (ST-04/ST-05)
        fx_rate = get_live_fx_rate()
        fx_info = get_fx_rate_info(fx_rate)
        
        print(f"✓ Market status retrieved:")
        print(f"   SPY: {market_regime_status(market_regime, 'US')}")
        print(f"   FTSE: {market_regime_status(market_regime, 'UK')}")
        print(f"   FX Rate: {fx_rate:.4f}\n")

        def _index(prefix: str, market: str) -> dict:
            # ST-03: price, ma200 and is_risk_on are null when the regime is unknown.
            price = market_regime[f"{prefix}_price"]
            ma200 = market_regime[f"{prefix}_ma200"]
            return {
                "price": round(price, 2) if price is not None else None,
                "ma200": round(ma200, 2) if ma200 is not None else None,
                "is_risk_on": market_regime[f"{prefix}_risk_on"],
                "regime_status": market_regime_status(market_regime, market),
            }

        return {
            "status": "ok",
            "data": {
                "spy": _index("spy", "US"),
                "ftse": _index("ftse", "UK"),
                "fx_rate": round(fx_rate, 4),
                "fx_rate_source": fx_info["fx_rate_source"],
                "fx_rate_as_of": fx_info["fx_rate_as_of"],
                "last_updated": datetime.now().isoformat()
            }
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.get("/signals")
@db_pool.shared_reads()
def get_signals_endpoint(status: str = None):
    """Get all signals, optionally filtered by status"""
    try:
        signals = get_signals(status)
        return signals
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


_ALLOWED_SIGNAL_STATUSES = {"entered", "dismissed", "expired", "watchlisted"}

@app.patch("/signals/{signal_id}")
def update_signal_endpoint(signal_id: str, updates: dict):
    """Update a signal (e.g., change status)"""
    if "status" in updates and updates["status"] not in _ALLOWED_SIGNAL_STATUSES:
        raise HTTPException(status_code=400, detail=f"Invalid status '{updates['status']}'. Allowed: {sorted(_ALLOWED_SIGNAL_STATUSES)}")
    # BLG-SEC-08: reject unrecognised fields with 400 here (in addition to the
    # defense-in-depth allowlist check inside database.update_signal()) so a bad
    # request doesn't surface as a misleading 404.
    unknown_keys = set(updates) - SIGNAL_UPDATABLE_COLUMNS
    if unknown_keys:
        raise HTTPException(status_code=400, detail=f"Unrecognised signal field(s): {sorted(unknown_keys)}")
    try:
        updated = update_signal_status(signal_id, updates)
        return {
            "status": "ok",
            "data": updated
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.delete("/signals/{signal_id}")
def delete_signal_endpoint(signal_id: str):
    """Delete a signal"""
    try:
        delete_signal(signal_id)
        return {"status": "ok"}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

_HEALTH_LIMIT = 60  # requests per minute per IP — ST-08 (EPIC-08, v7.8, BLG-SEC-21)


@app.get("/health")
def health_check(request: Request):
    """
    Operational health check (v2.2).

    Returns DB connectivity, and timestamps of last market status check
    and last alert evaluation. Schema per ST-08 / health_endpoints.md.

    Rate limit: 60 requests/minute/IP (ST-08, EPIC-08, v7.8, BLG-SEC-21) —
    this is the app's one endpoint exempted from X-API-Key auth (see
    api_key_middleware above), so it is the only true unauthenticated
    surface and the one place a request flood can reach the DB-read path
    without a valid key.
    """
    from services.rate_limiter import _public_limiter
    client_ip = request.client.host if request.client else "unknown"
    allowed, retry_after = _public_limiter.is_allowed(f"health:{client_ip}", limit=_HEALTH_LIMIT)
    if not allowed:
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded. Try again later."},
            headers={"Retry-After": str(retry_after)},
        )
    try:
        return get_operational_health()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(
            status_code=500,
            content={"status": "error", "db": "error", "last_market_status_check": None, "last_alert_evaluation": None},
        )


@app.get("/health/detailed")
def detailed_health_check():
    """
    Comprehensive system status check
    
    Checks:
    - Database connectivity
    - External services (Yahoo Finance)
    - Service layer health
    - Configuration validity
    """
    try:
        result = get_detailed_health()
        return result
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})

@app.get("/health/database")
def database_size_check():
    """
    Database size monitoring endpoint (BLG-OPS-09).

    Returns current database size, percentage of Render free tier limit used,
    and configured alert threshold. Triggers a Telegram notification if usage
    is at or above the threshold (notification-only — no automated cleanup).

    Contract: docs/specs/api_contracts/health_endpoints.md v1.2
    """
    try:
        info = get_db_size_info()
        send_db_size_alert_if_needed(info)
        return info
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.get("/health/scheduler")
def scheduler_health():
    """
    Nightly computation job health (ST-13, BLG-OPS-79).

    Returns last-run status, timestamps, and any error details for each nightly
    computation job: trailing_stop, rebalance_exit, inv_vol_sizing.

    Trigger mechanism: GitHub Actions external cron (not an in-process scheduler).
    Status is in-memory and resets on process restart.

    Contract: docs/specs/api_contracts/health_endpoints.md
    """
    try:
        return get_scheduler_health()
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


class UpdateNoteRequest(BaseModel):
    entry_note: str

class UpdateTagsRequest(BaseModel):
    tags: List[str]

@app.patch("/positions/{position_id}/note")
def update_position_note_endpoint(position_id: str, request: UpdateNoteRequest):
    """Update entry note for a position"""
    try:
        result = update_note(position_id, request.entry_note)  # ✅ Direct call
        return {"status": "ok", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

def get_portfolio_id() -> str:
    """Helper to get portfolio ID"""
    portfolio = get_portfolio()
    if not portfolio:
        raise ValueError("Portfolio not found")
    return str(portfolio['id'])

@app.patch("/positions/{position_id}/tags")
def update_position_tags_endpoint(position_id: str, request: UpdateTagsRequest):
    """
    Update tags for a position.
    
    Tags help categorize trades by strategy, setup type, or other criteria.
    Examples: ["momentum", "breakout", "earnings-play"]
    """
    try:
        result = update_tags(position_id, request.tags)
        return {"status": "ok", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.patch("/positions/{position_id}/mark-reviewed")
def mark_position_reviewed_endpoint(position_id: str):
    """
    PATCH /positions/{position_id}/mark-reviewed

    Sets last_reviewed_at = NOW() for the given position (ST-15, BLG-FEAT-68, v7.0).
    §13 display-only: no automated action beyond the explicit user-triggered timestamp
    update — this is the confirm action for the position review cadence nudge.
    Spec: docs/design/2026-07-12__release-v7.0/position-review-cadence-nudge/ux_spec.md

    Routes through position_service.mark_position_reviewed() (ST-04, BLG-BE-61,
    v7.1), which performs the same portfolio-ownership check (get_position())
    as note/tags — the prior direct database call had no ownership check.
    """
    try:
        result = mark_position_reviewed(position_id)
        return {
            "status": "ok",
            "data": {
                "id": str(result["id"]),
                "last_reviewed_at": result["last_reviewed_at"].isoformat() if result["last_reviewed_at"] else None,
            },
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions/compliance")
def get_positions_compliance_endpoint():
    """
    GET /positions/compliance

    Returns ATR-based strategy compliance flags for all open positions.

    Per-position fields:
      - stop_compliant: bool | null — stop within 2.5× ATR of entry; null in grace period
      - stop_age_days: int | null — approximate days since stop was set; null in grace period
      - size_compliant: bool | null — risk amount within strategy limit; null if no snapshot

    Scope constraint §13.3: Display-only. No automated action generated.
    Spec: docs/specs/api_contracts/position_endpoints.md §GET /positions/compliance
    """
    try:
        result = get_position_compliance()
        return {"status": "ok", "data": result}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions/tags")
def get_available_tags_endpoint():
    """
    Get all unique tags used across positions and trade history.
    
    Used for tag autocomplete and filtering.
    """
    try:
        portfolio_id = get_portfolio_id()  # Your existing helper
        tags = get_available_tags(portfolio_id)
        return {"status": "ok", "data": tags}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions/search/tags")
def search_positions_by_tags_endpoint(tags: str):
    """
    Search positions by tags.
    
    Query params:
        tags: Comma-separated list of tags (e.g., "momentum,breakout")
    
    Returns positions that match ANY of the provided tags.
    """
    try:
        portfolio_id = get_portfolio_id()
        tag_list = [t.strip() for t in tags.split(",") if t.strip()]
        
        if not tag_list:
            raise ValueError("At least one tag is required")
        
        positions = filter_by_tags(portfolio_id, tag_list)
        return {"status": "ok", "data": positions}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

def _calendar_days_since(entry):
    """Calendar days from an entry date (date or ISO string) to today, or None."""
    from datetime import date
    if not entry:
        return None
    try:
        entry_d = date.fromisoformat(str(entry).split("T")[0].split(" ")[0]) if isinstance(entry, str) else entry
        return max(0, (date.today() - entry_d).days)
    except (ValueError, TypeError, AttributeError):
        return None


@app.get("/positions/stop-freshness")
def get_stop_freshness_endpoint():
    """
    GET /positions/stop-freshness

    Median and maximum age of stop_calculated_at across open positions, with the
    oldest stop's ticker and the never-recalculated count (ST-10, EPIC-02, v9.13,
    BLG-SPEC-188). Definition: metrics_definitions.md §Stop Freshness. Read by
    System Status's Stop Freshness panel.

    §13 display-only: reading the age changes no stop.
    Spec: docs/specs/api_contracts/position_endpoints.md §GET /positions/stop-freshness
    """
    from services.stop_freshness_service import get_stop_freshness
    try:
        return {"status": "ok", "data": get_stop_freshness()}
    except Exception:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions/grace-period-alerts")
@db_pool.shared_reads()
def get_grace_period_alerts_endpoint(all: bool = False):
    """
    GET /positions/grace-period-alerts[?all=true]

    Returns positions in GRACE lifecycle state with grace_days_remaining <= 2, i.e. at least 8
    calendar days since entry (ST-14, v9.11; previously days_in_state >= 8). Includes linked
    trade plan summary if available.

    ?all=true (ST-30, BLG-BE-215, EPIC-05, v9.20): every open position in grace — GRACE
    state, or fewer than 10 calendar days since entry (GET /positions' grace_period rule) —
    with no <= 2 days filter, so the Positions grace view has the plan line for every row
    (positions.md §Grace Period View; closes DEV-EPIC01-ST04-01).

    Response fields per alert:
      - position_id, ticker, days_in_state
      - trade_plan_id (null if no linked plan)
      - trade_plan_summary: {setup_thesis excerpt, entry_rationale, stop_level, r_target} or null

    §13 display-only: system surfaces contextual information; human decides next action.
    Spec: docs/specs/api_contracts/grace_period_alert_endpoint.md
    """
    from datetime import datetime, timezone
    from database import get_db

    try:
        portfolio = get_portfolio()
        if not portfolio:
            raise ValueError("Portfolio not found")
        portfolio_id = str(portfolio["id"])

        # Fetch open positions with lifecycle state columns (available post EPIC-01 migration)
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.id, p.ticker, p.market, p.position_state, p.state_entered_at,
                           p.entry_date, p.entry_price, p.atr, p.initial_stop,
                           tp.id AS trade_plan_id,
                           tp.setup_thesis, tp.entry_rationale, tp.planned_stop_price AS stop_level, tp.r_target
                    FROM positions p
                    LEFT JOIN trade_plans tp ON tp.position_id = p.id
                    WHERE p.portfolio_id = %s AND p.status = 'open'
                      AND (p.position_state = %s OR %s)
                    ORDER BY p.entry_date ASC
                    """,
                    (portfolio_id, GRACE, bool(all)),
                )
                # ST-27 (BLG-BE-223, v9.18): confirmed splits applied on read.
                rows = apply_split_adjustments(cur, cur.fetchall())

        alerts = []
        for row in rows:
            state_entered_at = row.get("state_entered_at")
            if state_entered_at:
                if hasattr(state_entered_at, "tzinfo") and state_entered_at.tzinfo is None:
                    state_entered_at = state_entered_at.replace(tzinfo=timezone.utc)
                days_in_state = (datetime.now(timezone.utc) - state_entered_at).days
            else:
                # Fallback: calendar days from entry_date (ST-12, v9.10:
                # was a weekday count, which disagreed with §6.2's calendar days)
                days_in_state = _calendar_days_since(row.get("entry_date")) or 0

            # ST-12 (BLG-FE-196, v9.10): calendar days of grace left, the same
            # rule as GET /positions' grace_days_remaining. The alert copy
            # uses this instead of 10 - days_in_state.
            days_held = _calendar_days_since(row.get("entry_date"))
            grace_days_remaining = max(0, 10 - days_held) if days_held is not None else None

            # ST-14 (BLG-BE-147, v9.11): select on calendar days since entry
            # (grace_days_remaining <= 2, i.e. >= 8 calendar days held), not on
            # days_in_state, which restarts whenever state_entered_at is rewritten
            # and could drop a day-8 position from the list.
            # (grace-alert-calendar-days decision record §2.)
            if all:
                # Every position in grace: GRACE state, or under 10 calendar days
                # held (a lagging stored state must not drop an in-grace row).
                in_grace_by_days = grace_days_remaining is not None and grace_days_remaining > 0
                if row.get("position_state") != GRACE and not in_grace_by_days:
                    continue
            elif grace_days_remaining is not None:
                if grace_days_remaining > 2:
                    continue
            elif days_in_state < 8:
                continue

            trade_plan_summary = None
            if row.get("trade_plan_id"):
                setup_thesis = row.get("setup_thesis") or ""
                trade_plan_summary = {
                    "setup_thesis": setup_thesis[:200] if setup_thesis else None,
                    "entry_rationale": row.get("entry_rationale"),
                    "stop_level": row.get("stop_level"),
                    "r_target": row.get("r_target"),
                }

            ticker = str(row.get("ticker") or "")
            if row.get("market") == "UK":
                ticker = ticker.replace(".L", "")

            alerts.append({
                "position_id": str(row["id"]),
                "ticker": ticker,
                "market": row.get("market"),
                "days_in_state": days_in_state,
                "grace_days_remaining": grace_days_remaining,
                "trade_plan_id": str(row["trade_plan_id"]) if row.get("trade_plan_id") else None,
                "trade_plan_summary": trade_plan_summary,
            })

        return {"status": "ok", "data": alerts}

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/positions/{position_id}")
def get_position_by_id_endpoint(position_id: str):
    """Get a single position by ID with live prices and lifecycle state."""
    from utils.formatting import decimal_to_float
    from utils.calculations import calculate_holding_days
    from utils.pricing import get_current_price, get_live_fx_rate
    from services.grace_service import compute_grace_days_remaining
    from services.sector_service import get_sector_and_industry
    from utils.calculations import calculate_position_pnl

    try:
        raw = get_position_by_id(position_id)
        if not raw:
            raise HTTPException(status_code=404, detail="Position not found")
        pos = decimal_to_float(dict(raw))
        if pos.get("status") != "open":
            lifecycle = get_lifecycle_fields_for_position(pos)
            pos.update(lifecycle)
            return pos

        live_fx_rate = get_live_fx_rate()
        live_price = get_current_price(pos["ticker"], pos.get("market"))
        if live_price:
            current_price_native = live_price
        else:
            current_price_native = pos.get("current_price") or pos["entry_price"]

        if pos["market"] == "US":
            # ST-17 (BLG-BE-176, v9.16): one native-entry fallback on every path
            # (fill_price, else entry_price x stored fx_rate, else x live rate).
            # pos.get("fx_rate", 1.27) returned None for a NULL fx_rate and raised.
            from services.position_service import native_entry_price
            entry_price_display = native_entry_price(pos, live_fx_rate)
            current_price_gbp = current_price_native / live_fx_rate
        else:
            entry_price_display = pos["entry_price"]
            current_price_gbp = current_price_native

        pnl_native, pnl_gbp, pnl_pct = calculate_position_pnl(
            entry_price=entry_price_display,
            current_price=current_price_native,
            shares=pos["shares"],
            market=pos["market"],
            live_fx_rate=live_fx_rate,
        )
        holding_days = calculate_holding_days(str(pos["entry_date"]))
        from strategy_parameters import GRACE_PERIOD_DAYS
        grace_period = holding_days < GRACE_PERIOD_DAYS
        grace_days_remaining = compute_grace_days_remaining(
            grace_period=grace_period, holding_days=holding_days
        )
        stop_price_native = 0 if grace_period else (pos.get("current_stop") or pos.get("initial_stop") or 0)
        stop_price_gbp = stop_price_native / live_fx_rate if pos["market"] == "US" and stop_price_native else stop_price_native
        sector, industry = get_sector_and_industry(pos["ticker"], pos["market"])
        display_ticker = pos["ticker"].replace(".L", "") if pos["market"] == "UK" else pos["ticker"]

        result = {
            "id": str(pos["id"]),
            "ticker": display_ticker,
            "market": pos["market"],
            "initial_stop": round(pos["initial_stop"], 2) if pos.get("initial_stop") else None,
            "entry_date": str(pos["entry_date"]),
            "entry_price": round(entry_price_display, 2),
            "shares": pos["shares"],
            "current_price": round(current_price_gbp, 2),
            "current_price_native": round(current_price_native, 2),
            "stop_price": round(stop_price_gbp, 2),
            "stop_price_native": round(stop_price_native, 2),
            "pnl": round(pnl_gbp, 2),
            "pnl_percent": round(pnl_pct, 2),
            "holding_days": holding_days,
            "status": "open",
            "grace_period": grace_period,
            "grace_days_remaining": grace_days_remaining,
            "atr_value": pos.get("atr", 0),
            "fx_rate": pos.get("fx_rate", 1.0),
            "live_fx_rate": live_fx_rate,
            "total_cost": round(pos.get("total_cost", 0), 2),
            "entry_note": pos.get("entry_note"),
            "exit_note": pos.get("exit_note"),
            "tags": pos.get("tags", []),
            "sector": sector,
            "industry": industry,
        }
        lifecycle = get_lifecycle_fields_for_position(
            {**pos, "current_price_native": current_price_native, "live_fx_rate": live_fx_rate}
        )
        result.update(lifecycle)
        return result
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


class SplitConfirmRequest(BaseModel):
    """ST-27 (BLG-BE-223, v9.18): `shares` is the post-split share count, needed
    only when quantity × ratio is not whole (strategy_rules.md §9.1)."""
    shares: Optional[float] = None


@app.post("/positions/{position_id}/split-adjustment/confirm")
def confirm_split_adjustment_endpoint(position_id: str, request: SplitConfirmRequest = None):
    """Confirm a detected stock split on an open position (ST-27, BLG-BE-223, v9.18).

    Spec: docs/specs/api_contracts/position_endpoints.md#POST /positions/{position_id}/split-adjustment/confirm
    """
    try:
        result = confirm_split(position_id, shares=(request.shares if request else None))
        return {"status": "ok", "data": result}
    except SplitNotPendingError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except SplitSharesError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "error", "message": "Internal server error"})


@app.post("/positions/{position_id}/refresh-state")
def refresh_position_state_endpoint(position_id: str):
    """Explicitly refresh lifecycle state for a position."""
    from utils.formatting import decimal_to_float

    try:
        raw = get_position_by_id(position_id)
        if not raw:
            raise HTTPException(status_code=404, detail="Position not found")
        updated = refresh_position_lifecycle(position_id)
        if not updated:
            raise HTTPException(status_code=404, detail="Position not found")
        updated = decimal_to_float(dict(updated))
        state_entered_at = updated.get("state_entered_at")
        return {
            "status": "ok",
            "data": {
                "position_id": position_id,
                "position_state": updated.get("position_state"),
                "state_entered_at": state_entered_at.isoformat() if hasattr(state_entered_at, "isoformat") else str(state_entered_at) if state_entered_at else None,
                "days_in_state": compute_days_in_state(state_entered_at),
            },
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

@app.get("/positions/{position_id}/compliance-recheck")
def get_position_compliance_recheck_endpoint(position_id: str):
    """
    GET /positions/{position_id}/compliance-recheck

    Re-applies the 5 existing SI-01 pre-entry deterministic rule checks against
    an open position's current state (current regime, current signal conditions,
    current heat/sizing) rather than its entry-time snapshot. On-demand only —
    no automatic polling or background job (AC-03). Does not replace or duplicate
    SI-02 (drift detection), which remains a separate gated capability.

    §13 compliance: display-only re-application of existing deterministic rules;
    no new statistical model, scoring, or prediction introduced (AC-04).
    Spec: docs/specs/api_contracts/position_endpoints.md#GET /positions/{position_id}/compliance-recheck
    """
    try:
        result = get_compliance_recheck(position_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Position not found")
        return {"status": "ok", "data": result}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


@app.get("/positions/{position_id}/gap-risk")
def get_position_gap_risk_endpoint(position_id: str):
    """
    GET /positions/{position_id}/gap-risk

    Returns overnight/weekend gap risk flag for a single open position —
    combines the DS-04 earnings calendar with historical OHLCV gap statistics.
    Deterministic only: flags a known calendar event or Friday-close weekend
    hold plus historical gap magnitude — no directional/magnitude prediction (§13, AC-04).

    Fetched per-position (mirrors the existing per-ticker earnings pattern,
    GET /earnings/{ticker}) rather than embedded in GET /positions: the
    historical-OHLCV lookup is too slow to run inline for every open position
    on every list load, and the Alerts column already defines an independent
    per-cell loading state (positions.md §Gap Risk Badge), so a lazily-fetched
    per-position endpoint fits the documented UX without slowing the bulk list.
    Spec: docs/specs/api_contracts/position_endpoints.md#GET /positions/{position_id}/gap-risk
    """
    try:
        raw = get_position_by_id(position_id)
        if not raw:
            raise HTTPException(status_code=404, detail="Position not found")
        pos = decimal_to_float(dict(raw))
        result = get_gap_risk(pos["ticker"], pos["market"])
        return {"status": "ok", "data": result}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")


SPLIT_PENDING_TRAIL_ERROR = (
    "A stock split on this position is waiting for confirmation; the trail is shown "
    "after it is confirmed."
)


@app.get("/positions/{position_id}/stop-trail")
def get_stop_trail_endpoint(position_id: str):
    """
    GET /positions/{position_id}/stop-trail

    Returns ATR-based trail stop recommendation for a position.

    Response fields:
      - current_stop: current stop price from position record (null if not set)
      - atr_trail_stop: the §7.2 stop calculate_trailing_stop() gives for the
        live price and stored ATR, with the §11 multipliers (profit multiplier
        when price > entry, never below entry; initial multiplier otherwise).
        Not ratcheted against current_stop, so trail_difference stays signed
        (ST-06, BLG-BE-173, v9.15).
      - trail_difference: atr_trail_stop - current_stop (null if current_stop null)
      - trail_r_terms: trail_difference expressed as R-multiples (null if R unavailable)
      - recommendation: display string "Raise stop to {atr_trail_stop}" (§13 display-only)

    §13 display-only: recommendation is informational; human must confirm any stop change.
    Spec: docs/specs/api_contracts/stop_trail_endpoint.md
    """
    from database import get_db

    try:
        portfolio = get_portfolio()
        if not portfolio:
            raise ValueError("Portfolio not found")
        portfolio_id = str(portfolio["id"])

        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.id, p.ticker, p.market, p.entry_price, p.fill_price, p.fx_rate,
                           p.initial_stop, p.current_stop, p.atr,
                           tp.id AS trade_plan_id, tp.r_target
                    FROM positions p
                    LEFT JOIN trade_plans tp ON tp.position_id = p.id
                    WHERE p.id = %s AND p.portfolio_id = %s AND p.status = 'open'
                    """,
                    (position_id, portfolio_id),
                )
                row = cur.fetchone()
                # ST-27 (BLG-BE-223, v9.18): confirmed splits applied on read, so
                # entry and initial stop match the rescaled current_stop and atr.
                if row:
                    row = apply_split_adjustments(cur, [row])[0]

        if not row:
            raise HTTPException(status_code=404, detail=f"Position {position_id} not found")

        # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): with a split
        # pending, the stored entry, stop and ATR are pre-split while the live
        # price is post-split, so no trail is computed or logged.
        if row.get("split_pending"):
            raise HTTPException(status_code=409, detail=SPLIT_PENDING_TRAIL_ERROR)

        ticker = str(row.get("ticker") or "")
        if row.get("market") == "UK":
            ticker = ticker.replace(".L", "")

        current_price = get_current_price(str(row.get("ticker") or ""), row.get("market"))
        if current_price is None:
            raise HTTPException(status_code=503, detail="Live price unavailable")

        atr = float(row.get("atr") or 0)
        if atr <= 0:
            raise HTTPException(status_code=422, detail="ATR not available for this position")

        # ST-06 (BLG-BE-173, EPIC-01, v9.15): the same §7.2 formula and §11
        # multipliers as the live recompute (calculate_trailing_stop with
        # stop_multiplier_settings()), breakeven floor included. No literal
        # multiplier. The candidate is not ratcheted against current_stop
        # (-inf), so trail_difference compares it with the stored stop.
        from strategy_parameters import stop_multiplier_settings
        # BLG-BE-229 (fixed in ST-27, v9.18): the native entry, as every other
        # stop path uses (BLG-BE-208). entry_price is GBP for a US row, so the
        # profit test, breakeven floor and R compared GBP with the USD price.
        from services.position_service import native_entry_price
        row = decimal_to_float(dict(row))
        entry_price = float(native_entry_price(row, get_live_fx_rate())) if row.get("entry_price") is not None else 0.0
        atr_trail_stop, _reason, _mult = calculate_trailing_stop(
            current_price=current_price,
            atr=atr,
            is_profitable=current_price > entry_price,
            current_stop=float("-inf"),
            entry_price=entry_price,
            settings=stop_multiplier_settings(),
        )
        atr_trail_stop = round(atr_trail_stop, 4)

        current_stop = row.get("current_stop")
        if current_stop is not None:
            current_stop = float(current_stop)

        trail_difference = None
        if current_stop is not None:
            trail_difference = round(atr_trail_stop - current_stop, 4)

        # Express trail_difference in R-multiples if R is available
        trail_r_terms = None
        initial_stop = row.get("initial_stop")
        if initial_stop is not None and entry_price > 0 and trail_difference is not None:
            r_value = entry_price - float(initial_stop)
            if r_value > 0:
                trail_r_terms = round(trail_difference / r_value, 2)

        recommendation = f"Raise stop to {atr_trail_stop:.4f}" if (
            trail_difference is not None and trail_difference > 0
        ) else (
            "Trail stop is below current stop — no action required"
        )

        # ST-07 (BLG-BE-50, v7.0): capture every recommendation for
        # trailing_stop_action_rate — fire-and-forget, never blocks the response.
        from database import log_trailing_stop_recommendation
        log_trailing_stop_recommendation(position_id, current_stop, atr_trail_stop)

        return {
            "status": "ok",
            "data": {
                "position_id": position_id,
                "ticker": ticker,
                "current_price": round(current_price, 4),
                "current_stop": current_stop,
                "atr_trail_stop": atr_trail_stop,
                "trail_difference": trail_difference,
                "trail_r_terms": trail_r_terms,
                "recommendation": recommendation,
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Internal server error")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
