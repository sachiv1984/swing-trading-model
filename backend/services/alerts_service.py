"""
Alerts Service

Business logic for alert rules, evaluation engine, and notification management.

Alert types:
  - stop_loss_approach: fires when stop is within threshold_percent of current price
  - grace_period_warning: fires on last 2 days of grace period (holding_days 8 and 9, numbered
    Day 9 and Day 10 of 10 with the entry day as Day 1)
  - market_regime_change: fires on transition to risk_off (state change, not sustained state)
  - daily_portfolio_summary: fires once per portfolio per UTC calendar day
  - reflection_reminder: fires once per closed trade with no saved reflection, on the first
    evaluation run at or after 48h from the close (ST-04, EPIC-01, v9.6, BLG-FEAT-98).
    Not a configurable rule — it has no alert_rules row; it is governed only by the
    notification preference (email delivery, default OFF). The in-app feed row is always created.
  - split_to_confirm: written once per detected stock split on an open position, by
    split_service.detect_position_splits() when it records a new pending split (ST-32,
    BLG-BE-231, EPIC-05, v9.19). Not a rule; a preference type with Telegram default ON.

Delivery: FastAPI BackgroundTasks per ADR-003. Telegram delivery is a post-response background task.
Re-delivery: on each evaluate call, notifications with delivered=false and delivery_attempts<3
are re-enqueued.

Contract: docs/specs/api_contracts/alerts_endpoints.md v0.1
"""

import psycopg2
import logging
import re
import threading
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, List, Optional
from uuid import uuid4

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
from strategy_parameters import GRACE_PERIOD_DAYS

# ST-25 (BLG-BE-183, v9.20): the grace warning's window, the last N days of the
# grace period (notifications.md v0.19). Not a strategy_rules.md §11 parameter.
# Mirrored in src/constants/strategy.js (tests/test_strategy_parameter_parity.py).
GRACE_WARNING_DAYS = 2
from utils.calculations import live_holding_days
from database import get_db, get_portfolio, get_portfolio_snapshots, get_positions, get_settings
from utils.pricing import check_market_regime, get_current_price
from db_rls import enable_rls

logger = logging.getLogger(__name__)

ALERT_TYPES = [
    "stop_loss_approach",
    "grace_period_warning",
    "market_regime_change",
    "daily_portfolio_summary",
]

# Custom price alerts (ST-02, BLG-FE-116, EPIC-02, v7.5) — separate, many-rows-per-portfolio
# table, distinct from the singleton-per-type alert_rules above. See
# docs/specs/blg_fe_116_pre_implementation_readiness_pass.md AC-01/AC-03.
# Reflection reminders (ST-04, BLG-FEAT-98, EPIC-01, v9.6). Design:
# docs/design/2026-09-21__release-v9.6/reflection-reminder/decision_record.md
# reflection_reminder is deliberately NOT in ALERT_TYPES: ALERT_TYPES is the set of *rule* types
# accepted by POST /alerts/rules and seeded into alert_rules, and reflection_reminder has no rule.
# It is a *preference* type only (PREFERENCE_TYPES), and — unlike the four rule types — its
# delivery preference defaults to OFF. Rule for a new type: default Off unless the type reports
# a paused safety control (ST-32, v9.19: split_to_confirm defaults On, because a detected split
# pauses the position's stop until confirmed, strategy_rules.md §9.1).
REFLECTION_REMINDER_TYPE = "reflection_reminder"
# ST-32 (BLG-BE-231, EPIC-05, v9.19). Design: docs/design/2026-12-10__release-v9.19/
# position-cues/decision_record.md §3.1–§3.2; notifications.md §Split to Confirm Row.
SPLIT_TO_CONFIRM_TYPE = "split_to_confirm"
REFLECTION_REMINDER_DELAY_HOURS = 48
# Bounded look-back so the first run after deploy does not flood the feed with reminders for
# every historic closed trade that never had a reflection (record §2.5 "not-a-nag").
REFLECTION_REMINDER_LOOKBACK_DAYS = 30
PREFERENCE_TYPES = ALERT_TYPES + [REFLECTION_REMINDER_TYPE, SPLIT_TO_CONFIRM_TYPE]
PREFERENCE_DEFAULTS = {
    **{t: True for t in ALERT_TYPES},
    REFLECTION_REMINDER_TYPE: False,
    SPLIT_TO_CONFIRM_TYPE: True,
}

# ST-03 (BLG-FE-318, EPIC-01, v9.18): delivery error strings that reach the UI. Telegram is
# the only delivery channel; the pre-v9.18 strings said "email". Design source:
# docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md §2–§3.
DELIVERY_ERROR_NOT_CONFIGURED = "Telegram not configured"
DELIVERY_ERROR_DISABLED = "Telegram off for this alert type"
# Rows written before v9.18 carry the old strings; they are not rewritten.
_LEGACY_DELIVERY_ERROR_DISABLED = "email disabled"
_DISABLED_DELIVERY_ERRORS = {DELIVERY_ERROR_DISABLED, _LEGACY_DELIVERY_ERROR_DISABLED}
MAX_DELIVERY_ATTEMPTS = 3


def derive_delivery_status(delivered, delivery_attempts, delivery_error, preference_on, read=False):
    """Return (delivery_status, delivery_reason) for a notification row.

    ST-03 (BLG-FE-318, v9.18), alerts_endpoints.md §GET /notifications:
      - the "disabled" error (old or new string)            -> not_requested
      - delivered = TRUE                                    -> sent (includes pre-v9.18
        unconfigured rows stored TRUE/'email not configured' — ruling 2026-11-19)
      - not delivered, 'Telegram not configured'            -> not_sent / telegram_not_configured
      - not delivered, attempts = 0, preference off         -> not_requested
      - not delivered, attempts >= 1 and no retry will run  -> not_sent / delivery_failed
        (attempts >= MAX_DELIVERY_ATTEMPTS, or the row is read, or the preference is
        now off: evaluate_alerts retries only unread rows of an enabled type)
      - otherwise (retry due, or enqueued not yet run)      -> pending
    delivery_reason is set only for not_sent.
    """
    if delivery_error in _DISABLED_DELIVERY_ERRORS:
        return "not_requested", None
    if delivered:
        return "sent", None
    if delivery_error == DELIVERY_ERROR_NOT_CONFIGURED:
        return "not_sent", "telegram_not_configured"
    attempts = delivery_attempts or 0
    if attempts == 0:
        return ("pending", None) if preference_on else ("not_requested", None)
    if attempts >= MAX_DELIVERY_ATTEMPTS or read or not preference_on:
        return "not_sent", "delivery_failed"
    return "pending", None


def _load_delivery_preferences(cur, portfolio_id: str) -> Dict:
    """Map alert_type -> email_enabled (governs Telegram delivery) for a portfolio."""
    cur.execute(
        "SELECT alert_type, email_enabled FROM notification_preferences WHERE portfolio_id = %s",
        (portfolio_id,)
    )
    return {p["alert_type"]: p["email_enabled"] for p in cur.fetchall()}


def _with_delivery_fields(row, prefs: Dict) -> Dict:
    """_notif_row plus the derived delivery_status / delivery_reason (ST-03, v9.18).

    A type with no preference row counts as on, matching the re-delivery loop in
    evaluate_alerts (prefs.get(alert_type, True)).
    """
    item = _notif_row(row)
    item["delivery_status"], item["delivery_reason"] = derive_delivery_status(
        row.get("delivered"), row.get("delivery_attempts"), row.get("delivery_error"),
        prefs.get(row["alert_type"], True), row.get("read"),
    )
    return item

PRICE_ALERT_TICKER_RE = re.compile(r'^[A-Z0-9.]{1,10}$')
PRICE_ALERT_CAP = 50

DEFAULT_RULES = [
    {"type": "stop_loss_approach",      "enabled": True,  "threshold_percent": 5.0},
    {"type": "grace_period_warning",    "enabled": True,  "threshold_percent": None},
    {"type": "market_regime_change",    "enabled": True,  "threshold_percent": None},
    {"type": "daily_portfolio_summary", "enabled": True,  "threshold_percent": None},
]

# Module-level last-known regime tracker keyed by portfolio_id.
# Persists across requests within a process lifetime.
_last_known_regime: Dict[str, Dict[str, bool]] = {}  # portfolio id -> regime key -> risk-on


# ---------------------------------------------------------------------------
# Table bootstrap
# ---------------------------------------------------------------------------

_alerts_tables_ensured = False
_alerts_tables_lock = threading.Lock()


def ensure_alerts_tables():
    """Create alert tables if they do not yet exist (idempotent). Runs once per
    process, counted only after it has committed (ST-47, BLG-BE-200, v9.22). Its own
    flag, not database.ensure_once: tests import this module with database stubbed."""
    global _alerts_tables_ensured
    with _alerts_tables_lock:
        if not _alerts_tables_ensured:
            _create_alerts_tables()
            _alerts_tables_ensured = True


def _create_alerts_tables():
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS alert_rules (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    type VARCHAR(50) NOT NULL
                        CHECK (type IN (
                            'stop_loss_approach', 'grace_period_warning',
                            'market_regime_change', 'daily_portfolio_summary'
                        )),
                    enabled BOOLEAN NOT NULL DEFAULT TRUE,
                    threshold_percent DECIMAL(5,2),
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    CONSTRAINT uq_alert_rules_portfolio_type UNIQUE (portfolio_id, type)
                )
            """)
            enable_rls(cur, "alert_rules")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_alert_rules_portfolio
                    ON alert_rules(portfolio_id)
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS notifications (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    alert_type VARCHAR(50) NOT NULL
                        CHECK (alert_type IN (
                            'stop_loss_approach', 'grace_period_warning',
                            'market_regime_change', 'daily_portfolio_summary'
                        )),
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    context JSONB,
                    read BOOLEAN NOT NULL DEFAULT FALSE,
                    delivered BOOLEAN NOT NULL DEFAULT FALSE,
                    delivery_attempted_at TIMESTAMPTZ,
                    delivery_attempts INTEGER NOT NULL DEFAULT 0,
                    delivery_error TEXT,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "notifications")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_notifications_portfolio
                    ON notifications(portfolio_id)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_notifications_created
                    ON notifications(created_at DESC)
            """)
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_notifications_read
                    ON notifications(portfolio_id, read)
            """)

            cur.execute("""
                CREATE TABLE IF NOT EXISTS notification_preferences (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    alert_type VARCHAR(50) NOT NULL
                        CHECK (alert_type IN (
                            'stop_loss_approach', 'grace_period_warning',
                            'market_regime_change', 'daily_portfolio_summary'
                        )),
                    email_enabled BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    CONSTRAINT uq_notification_preferences_portfolio_type
                        UNIQUE (portfolio_id, alert_type)
                )
            """)
            enable_rls(cur, "notification_preferences")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_notification_preferences_portfolio
                    ON notification_preferences(portfolio_id)
            """)

            # Custom price alerts (ST-02, BLG-FE-116, EPIC-02, v7.5)
            # Down migration: DROP TABLE IF EXISTS price_alerts;
            cur.execute("""
                CREATE TABLE IF NOT EXISTS price_alerts (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    ticker VARCHAR(10) NOT NULL,
                    condition VARCHAR(10) NOT NULL CHECK (condition IN ('above', 'below')),
                    threshold_price NUMERIC(10, 4) NOT NULL CHECK (threshold_price > 0),
                    active BOOLEAN NOT NULL DEFAULT TRUE,
                    triggered_at TIMESTAMPTZ,
                    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                )
            """)
            enable_rls(cur, "price_alerts")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_price_alerts_portfolio_active
                    ON price_alerts(portfolio_id, active)
            """)

            # Extend notifications.alert_type CHECK to permit 'custom_price_alert',
            # 'reflection_reminder' and 'split_to_confirm' (idempotent — only alters if not
            # already extended; data_model.md v2.12->v2.13, v9.6 ST-04 for reflection_reminder,
            # DS-45 v9.19 ST-32 for split_to_confirm).
            cur.execute("""
                SELECT pg_get_constraintdef(oid) AS def
                FROM pg_constraint
                WHERE conrelid = 'notifications'::regclass
                  AND contype = 'c'
                  AND conname = 'notifications_alert_type_check'
            """)
            existing_check = cur.fetchone()
            if (existing_check is None
                    or 'custom_price_alert' not in existing_check["def"]
                    or REFLECTION_REMINDER_TYPE not in existing_check["def"]
                    or SPLIT_TO_CONFIRM_TYPE not in existing_check["def"]):
                cur.execute("ALTER TABLE notifications DROP CONSTRAINT IF EXISTS notifications_alert_type_check")
                cur.execute("""
                    ALTER TABLE notifications ADD CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
                        'stop_loss_approach', 'grace_period_warning',
                        'market_regime_change', 'daily_portfolio_summary',
                        'custom_price_alert', 'reflection_reminder', 'split_to_confirm'
                    ))
                """)

            # ST-04 (BLG-FEAT-98, v9.6): the same extension for notification_preferences so the
            # 'reflection_reminder' email-preference row can be stored. Unlike the notifications
            # block above this finds the alert_type CHECK by its DEFINITION, not by an assumed
            # auto-generated name: if the live constraint were named differently, a name-based
            # drop would be a no-op and the old four-type CHECK would keep rejecting the new row.
            # Down migration: restore the four-type CHECK (after deleting reflection_reminder rows).
            cur.execute("""
                SELECT conname, pg_get_constraintdef(oid) AS def
                FROM pg_constraint
                WHERE conrelid = 'notification_preferences'::regclass
                  AND contype = 'c'
                  AND pg_get_constraintdef(oid) ILIKE '%alert_type%'
            """)
            pref_checks = cur.fetchall()
            # DS-45 (v9.19 ST-32): re-run once more to add 'split_to_confirm'.
            if not any(SPLIT_TO_CONFIRM_TYPE in c["def"] for c in pref_checks):
                for c in pref_checks:
                    if re.fullmatch(r"[A-Za-z0-9_]+", c["conname"]):
                        cur.execute(f'ALTER TABLE notification_preferences DROP CONSTRAINT IF EXISTS "{c["conname"]}"')
                cur.execute("""
                    ALTER TABLE notification_preferences ADD CONSTRAINT notification_preferences_alert_type_check CHECK (alert_type IN (
                        'stop_loss_approach', 'grace_period_warning',
                        'market_regime_change', 'daily_portfolio_summary',
                        'reflection_reminder', 'split_to_confirm'
                    ))
                """)

            # ST-04: database-enforced "at most one reminder per trade, ever" (idempotent per
            # trade_id, including after read/dismissal/completion — the row is never deleted).
            # Down migration: DROP INDEX IF EXISTS uq_notifications_reflection_reminder_trade;
            cur.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS uq_notifications_reflection_reminder_trade
                    ON notifications ((context->>'trade_id'))
                    WHERE alert_type = 'reflection_reminder'
            """)

            # DS-45 (v9.19 ST-32): at most one split notice per position and split date, ever.
            # create_pending_split_adjustment() already inserts once per split; this keeps a
            # retry or a concurrent path from writing a second notice.
            # Down migration: DROP INDEX IF EXISTS uq_notifications_split_to_confirm;
            cur.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS uq_notifications_split_to_confirm
                    ON notifications ((context->>'position_id'), (context->>'effective_date'))
                    WHERE alert_type = 'split_to_confirm'
            """)

            # Down migration: DROP TABLE IF EXISTS alert_evaluations;
            cur.execute("""
                CREATE TABLE IF NOT EXISTS alert_evaluations (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
                    evaluation_timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                    rule_type VARCHAR(50) NOT NULL
                        CHECK (rule_type IN (
                            'stop_loss_approach', 'grace_period_warning',
                            'market_regime_change', 'daily_portfolio_summary'
                        )),
                    symbol VARCHAR(20),
                    triggered BOOLEAN NOT NULL,
                    notification_sent BOOLEAN NOT NULL,
                    values_compared JSONB NOT NULL DEFAULT '{}'
                )
            """)
            enable_rls(cur, "alert_evaluations")
            cur.execute("""
                CREATE INDEX IF NOT EXISTS idx_alert_evaluations_portfolio_time
                    ON alert_evaluations(portfolio_id, evaluation_timestamp DESC)
            """)


# ---------------------------------------------------------------------------
# Alert Rules
# ---------------------------------------------------------------------------

def _seed_alert_rules(portfolio_id: str, cur) -> None:
    """Insert default rules for all four types (skips types that already exist)."""
    for rule in DEFAULT_RULES:
        cur.execute("""
            INSERT INTO alert_rules (portfolio_id, type, enabled, threshold_percent)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (portfolio_id, type) DO NOTHING
        """, (portfolio_id, rule["type"], rule["enabled"], rule["threshold_percent"]))


def get_alert_rules(portfolio_id: str) -> List[Dict]:
    """Return all alert rules, seeding defaults on first use."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM alert_rules WHERE portfolio_id = %s",
                (portfolio_id,)
            )
            if cur.fetchone()["cnt"] == 0:
                _seed_alert_rules(portfolio_id, cur)

            cur.execute(
                "SELECT * FROM alert_rules WHERE portfolio_id = %s ORDER BY type",
                (portfolio_id,)
            )
            return [_rule_row(r) for r in cur.fetchall()]


def create_alert_rule(portfolio_id: str, data: Dict) -> Dict:
    """
    Create an alert rule. Returns 400 if the type already exists.
    Primarily used to restore a deleted rule.
    """
    rule_type = data["type"]
    enabled = data.get("enabled", True)
    threshold_percent = data.get("threshold_percent")

    if rule_type not in ALERT_TYPES:
        raise ValueError(f"Invalid alert type: {rule_type}")
    if rule_type == "stop_loss_approach":
        if threshold_percent is None:
            raise ValueError("threshold_percent is required for stop_loss_approach")
        if not (0 < threshold_percent <= 100):
            raise ValueError("threshold_percent must be > 0 and <= 100")

    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id FROM alert_rules WHERE portfolio_id = %s AND type = %s",
                (portfolio_id, rule_type)
            )
            if cur.fetchone():
                raise ValueError(f"Rule for type '{rule_type}' already exists")

            cur.execute("""
                INSERT INTO alert_rules (portfolio_id, type, enabled, threshold_percent)
                VALUES (%s, %s, %s, %s)
                RETURNING *
            """, (portfolio_id, rule_type, enabled, threshold_percent))
            return _rule_row(cur.fetchone())


def update_alert_rule(portfolio_id: str, rule_id: str, data: Dict) -> Dict:
    """Partial update of an alert rule."""
    allowed = {"enabled", "threshold_percent"}
    updates = {k: v for k, v in data.items() if k in allowed and v is not None}
    if not updates:
        raise ValueError("No updatable fields provided")

    if "threshold_percent" in updates:
        tp = updates["threshold_percent"]
        if not (0 < tp <= 100):
            raise ValueError("threshold_percent must be > 0 and <= 100")

    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM alert_rules WHERE id = %s AND portfolio_id = %s",
                (rule_id, portfolio_id)
            )
            row = cur.fetchone()
            if not row:
                raise LookupError(f"Rule {rule_id} not found")

            set_parts = ", ".join(f"{k} = %s" for k in updates)
            values = list(updates.values()) + [rule_id]
            cur.execute(
                f"UPDATE alert_rules SET {set_parts}, updated_at = NOW() WHERE id = %s RETURNING *",
                values
            )
            return _rule_row(cur.fetchone())


def delete_alert_rule(portfolio_id: str, rule_id: str) -> Dict:
    """Delete an alert rule."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM alert_rules WHERE id = %s AND portfolio_id = %s RETURNING id",
                (rule_id, portfolio_id)
            )
            row = cur.fetchone()
            if not row:
                raise LookupError(f"Rule {rule_id} not found")
            return {"deleted": True, "id": str(row["id"])}


# ---------------------------------------------------------------------------
# Custom Price Alerts (ST-02, BLG-FE-116, EPIC-02, v7.5)
# ---------------------------------------------------------------------------

def get_price_alerts(portfolio_id: str) -> List[Dict]:
    """Return all price alerts for the portfolio, most recently created first."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT * FROM price_alerts
                WHERE portfolio_id = %s
                ORDER BY created_at DESC
            """, (portfolio_id,))
            return [_price_alert_row(r) for r in cur.fetchall()]


def _round_threshold(value) -> Decimal:
    """Round a threshold to NUMERIC(10,4)'s 4 dp, half away from zero (ST-19, BLG-BE-170)."""
    d = Decimal(str(value))
    if not d.is_finite():
        return d  # NaN/Infinity cannot be quantized; the caller rejects it (400)
    return d.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def _uk_only_tickers(cur, portfolio_id: str, tickers: List[str]) -> set:
    """The tickers without `.L` that the app knows only as London listings (ST-49,
    BLG-BE-217, v9.23). price_alerts has no market column, so the market comes from
    the ticker list and the portfolio's positions. A name listed in both markets
    (TSCO) is US, as typed: the UK one is asked for with `.L`. A failed lookup
    returns an empty set; the alerts are then priced as before."""
    bare = [t for t in tickers if not t.endswith(".L")]
    if not bare:
        return set()
    names = bare + [f"{t}.L" for t in bare]
    cur.execute("SAVEPOINT alert_market")
    try:
        cur.execute("""
            SELECT ticker, market FROM ticker_universe WHERE ticker = ANY(%s)
            UNION
            SELECT ticker, market FROM positions WHERE portfolio_id = %s AND ticker = ANY(%s)
        """, (names, portfolio_id, names))
        rows = cur.fetchall()
    except psycopg2.Error as exc:
        cur.execute("ROLLBACK TO SAVEPOINT alert_market")
        logger.warning("Could not look up the market of price alert tickers: %s", exc)
        return set()
    cur.execute("RELEASE SAVEPOINT alert_market")
    markets: Dict[str, set] = {}
    for row in rows:
        markets.setdefault(row["ticker"].removesuffix(".L"), set()).add(row.get("market"))
    return {t for t in bare if markets.get(t) == {"UK"}}


def create_price_alert(portfolio_id: str, data: Dict) -> Dict:
    """
    Create a price alert. Raises ValueError (-> 400) on invalid input or when the
    per-portfolio active-alert cap is exceeded (readiness pass AC-03).
    """
    ticker = (data.get("ticker") or "").strip().upper()
    condition = data.get("condition")
    threshold_price = data.get("threshold_price")

    if not ticker or not PRICE_ALERT_TICKER_RE.match(ticker):
        raise ValueError("ticker must be 1-10 alphanumeric characters")
    if condition not in ("above", "below"):
        raise ValueError("condition must be 'above' or 'below'")
    if threshold_price is None or float(threshold_price) <= 0:
        raise ValueError("threshold_price must be a positive number")
    # ST-19 (BLG-BE-170, EPIC-03, v9.15): price_alerts.threshold_price is
    # NUMERIC(10,4). Round to 4 dp before both SELECTs and the INSERT, half away
    # from zero like Postgres's own numeric rounding, so the de-dup and fallback
    # SELECTs compare against the value actually stored. Unrounded, a 5+ dp
    # threshold never matched its own stored row, and the unique-violation
    # fallback found nothing.
    threshold_price = _round_threshold(threshold_price)
    if not threshold_price.is_finite() or threshold_price <= 0:
        raise ValueError("threshold_price must be a positive number")

    with get_db() as conn:
        with conn.cursor() as cur:
            # ST-49 (BLG-BE-217): a UK-only ticker is stored with `.L`, so the alert
            # is priced in pounds from London and shown with a pound sign.
            typed = ticker
            if len(ticker) <= 8 and ticker in _uk_only_tickers(cur, portfolio_id, [ticker]):
                ticker = f"{ticker}.L"

            # De-duplication guard (ST-09, BLG-OPS-174, EPIC-02, v9.9): a double-submit
            # of the same (ticker, condition, threshold_price) while an identical
            # active alert already exists returns that existing alert instead of
            # creating a second, functionally-duplicate one.
            cur.execute(
                """SELECT * FROM price_alerts
                   WHERE portfolio_id = %s AND ticker = ANY(%s) AND condition = %s
                     AND threshold_price = %s AND active = TRUE""",
                # `typed` too: an older alert may be stored without `.L`.
                (portfolio_id, [ticker, typed], condition, threshold_price),
            )
            existing = cur.fetchone()
            if existing:
                return _price_alert_row(existing)

            cur.execute(
                "SELECT COUNT(*) AS cnt FROM price_alerts WHERE portfolio_id = %s AND active = TRUE",
                (portfolio_id,)
            )
            if cur.fetchone()["cnt"] >= PRICE_ALERT_CAP:
                raise ValueError("You've reached the maximum number of active price alerts.")

            # ST-20 (BLG-OPS-175, EPIC-03, v9.11): the SELECT above is not race-safe.
            # Two concurrent requests can both pass it; the partial unique index
            # idx_price_alerts_active_unique (data_model.md DS-28) then rejects the
            # second INSERT. Absorb that here: roll back to the savepoint and return
            # the active alert the other request created, so a concurrent
            # double-submit behaves exactly like a sequential one.
            cur.execute("SAVEPOINT price_alert_insert")
            try:
                cur.execute("""
                    INSERT INTO price_alerts (portfolio_id, ticker, condition, threshold_price)
                    VALUES (%s, %s, %s, %s)
                    RETURNING *
                """, (portfolio_id, ticker, condition, threshold_price))
                created = cur.fetchone()
            except psycopg2.IntegrityError as exc:
                if getattr(exc, "pgcode", None) != "23505":  # unique_violation only
                    raise
                cur.execute("ROLLBACK TO SAVEPOINT price_alert_insert")
                cur.execute(
                    """SELECT * FROM price_alerts
                       WHERE portfolio_id = %s AND ticker = %s AND condition = %s
                         AND threshold_price = %s AND active = TRUE""",
                    (portfolio_id, ticker, condition, threshold_price),
                )
                winner = cur.fetchone()
                if winner is None:
                    # ST-19 (BLG-BE-170): never pass None to _price_alert_row. The
                    # conflicting active alert was deactivated or deleted before it
                    # could be read back; the client can safely retry.
                    raise RuntimeError(
                        "Price alert conflicted with an active alert that could not "
                        "be read back; retry the request."
                    )
                return _price_alert_row(winner)
            cur.execute("RELEASE SAVEPOINT price_alert_insert")
            return _price_alert_row(created)


def delete_price_alert(portfolio_id: str, alert_id: str) -> Dict:
    """Delete a price alert."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM price_alerts WHERE id = %s AND portfolio_id = %s RETURNING id",
                (alert_id, portfolio_id)
            )
            row = cur.fetchone()
            if not row:
                raise LookupError(f"Price alert {alert_id} not found")
            return {"deleted": True, "id": str(row["id"])}


def _evaluate_price_alerts(cur, portfolio_id: str, enqueue_delivery) -> Dict:
    """
    Evaluate all active custom price alerts for the portfolio (readiness pass AC-02).
    Runs as a step inside evaluate_alerts() — reuses the already-scheduled
    POST /alerts/evaluate cron trigger rather than a second scheduler.
    """
    cur.execute("""
        SELECT id, ticker, condition, threshold_price
        FROM price_alerts
        WHERE portfolio_id = %s AND active = TRUE
    """, (portfolio_id,))
    rows = cur.fetchall()
    uk_only = _uk_only_tickers(cur, portfolio_id, [pa["ticker"] for pa in rows])

    triggered_count = 0
    error_count = 0
    notifications_created = 0
    delivery_tasks_enqueued = 0

    for pa in rows:
        ticker = pa["ticker"]
        if ticker in uk_only:
            ticker = f"{ticker}.L"  # the notification and its link name the London share
        try:
            current_price = get_current_price(ticker)
        except Exception as e:
            logger.warning("custom_price_alert: price fetch failed for %s: %s", ticker, e)
            error_count += 1
            continue
        if current_price is None:
            error_count += 1
            continue

        threshold = float(pa["threshold_price"])
        condition = pa["condition"]
        condition_met = (
            (condition == "above" and current_price > threshold) or
            (condition == "below" and current_price < threshold)
        )
        if not condition_met:
            continue

        title = f"Price Alert — {ticker} {condition} {threshold:.2f}"
        message = (
            f"{ticker} crossed {condition} your threshold of {threshold:.2f} "
            f"(current: {current_price:.2f})."
        )
        context = {
            "ticker": ticker,
            "condition": condition,
            "threshold_price": threshold,
            "current_price": current_price,
        }
        context["price_alert_id"] = str(pa["id"])  # ST-09 (BLG-BE-84, EPIC-02, v8.8) — alert-to-trade provenance
        notif_id = _insert_notification(cur, portfolio_id, "custom_price_alert", title, message, context)
        notifications_created += 1
        enqueue_delivery(str(notif_id))
        delivery_tasks_enqueued += 1

        cur.execute("""
            UPDATE price_alerts SET active = FALSE, triggered_at = NOW(), updated_at = NOW()
            WHERE id = %s
        """, (pa["id"],))
        triggered_count += 1

    from services.health_service import record_nightly_job
    record_nightly_job(
        "custom_price_alerts",
        "ok" if error_count == 0 else "degraded",
        detail={"evaluated": len(rows), "triggered": triggered_count, "errors": error_count},
    )

    return {
        "evaluated": len(rows),
        "triggered": triggered_count,
        "errors": error_count,
        "notifications_created": notifications_created,
        "delivery_tasks_enqueued": delivery_tasks_enqueued,
    }


def _price_alert_row(r) -> Dict:
    return {
        "id": str(r["id"]),
        "ticker": r["ticker"],
        "condition": r["condition"],
        "threshold_price": float(r["threshold_price"]),
        "active": r["active"],
        "triggered_at": r["triggered_at"].isoformat() if hasattr(r["triggered_at"], "isoformat") else r["triggered_at"],
        "created_at": r["created_at"].isoformat() if hasattr(r["created_at"], "isoformat") else str(r["created_at"]),
        "updated_at": r["updated_at"].isoformat() if hasattr(r["updated_at"], "isoformat") else str(r["updated_at"]),
    }


# ---------------------------------------------------------------------------
# Alert Evaluation Engine
# ---------------------------------------------------------------------------

def _detect_splits_first(portfolio_id: str) -> None:
    """Record any new split before stop alerts are evaluated (ST-27). Never raises."""
    try:
        from services.split_service import ensure_splits_detected
        ensure_splits_detected(get_positions(portfolio_id, status="open"))
    except Exception:
        logger.warning("Split check before alerts failed", exc_info=True)


def _pending_split_ids(portfolio_id: str, conn) -> set:
    """Open positions with an unconfirmed split (ST-27); empty on any failure,
    so the alert run never depends on the split table."""
    try:
        from database import get_pending_split_position_ids
        return get_pending_split_position_ids(portfolio_id, conn=conn)
    except Exception:
        return set()


def evaluate_alerts(portfolio_id: str, enqueue_delivery) -> Dict:
    """
    Evaluate all enabled alert rules against current portfolio state.

    For each triggered rule, a notification is written and email delivery is
    enqueued via the provided enqueue_delivery callback (FastAPI BackgroundTasks).

    Also re-enqueues delivery for prior notifications where
    delivered=false and delivery_attempts<3.

    Args:
        portfolio_id: Portfolio to evaluate.
        enqueue_delivery: Callable(notification_id) that schedules background delivery.

    Returns:
        Summary dict per spec.
    """
    # Ensure all tables exist (idempotent — safe on cold production DB).
    ensure_alerts_tables()

    with get_db() as conn:
        with conn.cursor() as cur:
            # Seed default rules on first evaluate call if none exist yet
            # (mirrors get_alert_rules seeding — evaluate may be called before
            # the preferences page is ever visited).
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM alert_rules WHERE portfolio_id = %s",
                (portfolio_id,)
            )
            if cur.fetchone()["cnt"] == 0:
                _seed_alert_rules(portfolio_id, cur)

            # Load enabled rules
            cur.execute(
                "SELECT * FROM alert_rules WHERE portfolio_id = %s AND enabled = TRUE",
                (portfolio_id,)
            )
            rules = {r["type"]: r for r in cur.fetchall()}

            # Load open positions with current_stop and current_price
            cur.execute("""
                SELECT id, ticker, holding_days, current_stop, current_price,
                       entry_date, status
                FROM positions
                WHERE portfolio_id = %s AND status = 'open'
            """, (portfolio_id,))
            positions = cur.fetchall()
            # ST-27 (BLG-BE-223, v9.18; strategy_rules.md §9.1): no stop alert
            # for a position whose detected split is unconfirmed; its stored
            # stop is in pre-split units.
            # Check for a split before reading the stops (cached per ticker per day).
            _detect_splits_first(portfolio_id)
            split_pending_ids = _pending_split_ids(portfolio_id, conn)

            # ST-01 (BLG-BE-138, v9.10, ruling (a)): grace length is the fixed
            # §11 value, not the editable settings row's min_hold_days.
            min_hold_days = GRACE_PERIOD_DAYS

            # Load notification preferences
            cur.execute(
                "SELECT alert_type, email_enabled FROM notification_preferences WHERE portfolio_id = %s",
                (portfolio_id,)
            )
            pref_rows = cur.fetchall()
            prefs = {r["alert_type"]: r["email_enabled"] for r in pref_rows}
            # Default per PREFERENCE_DEFAULTS if no preference row yet (the four rule types
            # default ON; reflection_reminder defaults OFF — ST-04).
            for t in PREFERENCE_TYPES:
                prefs.setdefault(t, PREFERENCE_DEFAULTS[t])

            notifications_created = 0
            delivery_tasks_enqueued = 0

            evaluations_persisted = 0

            # --- stop_loss_approach ---
            if "stop_loss_approach" in rules:
                threshold = float(rules["stop_loss_approach"]["threshold_percent"] or 5.0)
                for pos in positions:
                    # ST-26 (v9.20): one helper, shared with the daily summary's count.
                    proximity_pct = _stop_proximity_pct(pos, split_pending_ids)
                    if proximity_pct is None:
                        continue
                    current_price = float(pos["current_price"])
                    current_stop = float(pos["current_stop"])
                    ticker = pos["ticker"]
                    condition_met = proximity_pct <= threshold
                    triggered = False
                    notification_sent = False
                    values = {
                        "stop_price": round(current_stop, 2),
                        "current_price": round(current_price, 2),
                        "gap_pct": round(proximity_pct, 2),
                        "threshold_pct": threshold,
                    }
                    if condition_met and _notif_exists_today_for_ticker(
                            cur, portfolio_id, "stop_loss_approach", ticker):
                        logger.info(
                            "Dedup: stop_loss_approach for %s already dispatched today — skipping",
                            ticker,
                        )
                    elif condition_met:
                        title = f"Stop Loss Approach — {ticker}"
                        message = (
                            f"{ticker} stop ({current_stop:.2f}) is within "
                            f"{proximity_pct:.1f}% of current price ({current_price:.2f}). "
                            f"Consider reviewing your stop."
                        )
                        context = {
                            "ticker": ticker,
                            "stop_price": current_stop,
                            "current_price": current_price,
                            "proximity_percent": round(proximity_pct, 2),
                        }
                        notif_id = _insert_notification(
                            cur, portfolio_id, "stop_loss_approach", title, message, context
                        )
                        notifications_created += 1
                        triggered = True
                        if prefs.get("stop_loss_approach"):
                            enqueue_delivery(str(notif_id))
                            delivery_tasks_enqueued += 1
                            notification_sent = True
                    _insert_evaluation(cur, portfolio_id, "stop_loss_approach",
                                       ticker, triggered, notification_sent, values)
                    evaluations_persisted += 1

            # --- grace_period_warning ---
            if "grace_period_warning" in rules:
                for pos in positions:
                    # ST-12 (BLG-BE-153, v9.11): live calendar days, not the stored column.
                    holding_days = live_holding_days(pos)
                    ticker = pos["ticker"]
                    condition_met = (holding_days >= min_hold_days - GRACE_WARNING_DAYS) and (holding_days < min_hold_days)
                    triggered = False
                    notification_sent = False
                    # ST-25 (BLG-BE-183, v9.20): the entry day is Day 1, as
                    # Positions and the grace view number it (notifications.md
                    # v0.19 §Grace Period Warning Message). holding_days stays
                    # the stored fact (days since entry).
                    grace_day = holding_days + 1
                    values = {
                        "holding_days": holding_days,
                        "min_hold_days": min_hold_days,
                        "days_remaining": min_hold_days - holding_days,
                        "grace_day": grace_day,
                    }
                    if condition_met and _notif_exists_today_for_ticker(
                            cur, portfolio_id, "grace_period_warning", ticker):
                        logger.info(
                            "Dedup: grace_period_warning for %s already dispatched today — skipping",
                            ticker,
                        )
                    elif condition_met:
                        days_remaining = min_hold_days - holding_days
                        title = f"Grace Period Warning — {ticker}"
                        ends = "today" if days_remaining == 1 else "tomorrow"
                        message = (
                            f"{ticker}: grace period ends {ends} "
                            f"(day {grace_day} of {min_hold_days})."
                        )
                        context = {
                            "ticker": ticker,
                            "holding_days": holding_days,
                            "min_hold_days": min_hold_days,
                            "days_remaining": days_remaining,
                            "grace_day": grace_day,
                        }
                        notif_id = _insert_notification(
                            cur, portfolio_id, "grace_period_warning", title, message, context
                        )
                        notifications_created += 1
                        triggered = True
                        if prefs.get("grace_period_warning"):
                            enqueue_delivery(str(notif_id))
                            delivery_tasks_enqueued += 1
                            notification_sent = True
                    _insert_evaluation(cur, portfolio_id, "grace_period_warning",
                                       ticker, triggered, notification_sent, values)
                    evaluations_persisted += 1

            # --- market_regime_change ---
            if "market_regime_change" in rules:
                regime_notif = _check_regime_change(portfolio_id)
                triggered = regime_notif is not None
                notification_sent = False
                regime_values = regime_notif["context"] if regime_notif else {}
                if triggered:
                    notif_id = _insert_notification(
                        cur, portfolio_id,
                        "market_regime_change",
                        regime_notif["title"],
                        regime_notif["message"],
                        regime_notif["context"],
                    )
                    notifications_created += 1
                    if prefs.get("market_regime_change"):
                        enqueue_delivery(str(notif_id))
                        delivery_tasks_enqueued += 1
                        notification_sent = True
                _insert_evaluation(cur, portfolio_id, "market_regime_change",
                                   None, triggered, notification_sent, regime_values)
                evaluations_persisted += 1

            # --- daily_portfolio_summary ---
            if "daily_portfolio_summary" in rules:
                already_done = _daily_summary_exists_today(cur, portfolio_id)
                triggered = False
                notification_sent = False
                # ST-26 (BLG-BE-184, v9.20): five numeric figures (notifications.md
                # v0.19 §Daily Portfolio Summary Message; decision record §3).
                # Figures (live prices) only when a summary is written; a same-day
                # re-run records the open count only, as before v9.20.
                if already_done:
                    summary_values = {"open_positions": len(positions)}
                else:
                    summary_values = _daily_summary_figures(cur, portfolio_id, positions, split_pending_ids)
                if not already_done:
                    title = "Daily Portfolio Summary"
                    message = _daily_summary_message(summary_values, date.today())
                    notif_id = _insert_notification(
                        cur, portfolio_id,
                        "daily_portfolio_summary", title, message, summary_values
                    )
                    notifications_created += 1
                    triggered = True
                    if prefs.get("daily_portfolio_summary"):
                        enqueue_delivery(str(notif_id))
                        delivery_tasks_enqueued += 1
                        notification_sent = True
                _insert_evaluation(cur, portfolio_id, "daily_portfolio_summary",
                                   None, triggered, notification_sent, summary_values)
                evaluations_persisted += 1

            # --- custom_price_alerts (ST-02, BLG-FE-116, EPIC-02, v7.5) ---
            price_alert_summary = _evaluate_price_alerts(cur, portfolio_id, enqueue_delivery)
            notifications_created += price_alert_summary["notifications_created"]
            delivery_tasks_enqueued += price_alert_summary["delivery_tasks_enqueued"]

            # --- reflection_reminder (ST-04, BLG-FEAT-98, EPIC-01, v9.6) ---
            reflection_summary = _evaluate_reflection_reminders(cur, portfolio_id, prefs, enqueue_delivery)
            notifications_created += reflection_summary["notifications_created"]
            delivery_tasks_enqueued += reflection_summary["delivery_tasks_enqueued"]

            # --- Re-delivery for failed prior notifications ---
            # BLG-BE-124 (ST-10, EPIC-03, v9.7): a notification the operator has already
            # read in the feed must never be re-enqueued for delivery just because its
            # email delivery previously failed -- the operator has already seen it via
            # the in-app feed, so `read = TRUE` overrides retry regardless of
            # `delivered`/`delivery_attempts`. Unread, undelivered notifications are
            # still retried up to 3 times (unchanged).
            redelivery_tasks_enqueued = 0
            cur.execute("""
                SELECT id, alert_type FROM notifications
                WHERE portfolio_id = %s
                  AND delivered = FALSE
                  AND delivery_attempts < %s
                  AND created_at < NOW() - INTERVAL '10 seconds'
                  AND read = FALSE
            """, (portfolio_id, MAX_DELIVERY_ATTEMPTS))
            stale = cur.fetchall()
            for row in stale:
                if prefs.get(row["alert_type"], True):
                    enqueue_delivery(str(row["id"]))
                    redelivery_tasks_enqueued += 1

            return {
                "rules_evaluated": len(rules),
                "notifications_created": notifications_created,
                "delivery_tasks_enqueued": delivery_tasks_enqueued,
                "redelivery_tasks_enqueued": redelivery_tasks_enqueued,
                "evaluations_persisted": evaluations_persisted,
                "custom_price_alerts": price_alert_summary,
                "reflection_reminders": reflection_summary,
            }


# ---------------------------------------------------------------------------
# Shared stop proximity and the daily summary figures (ST-26, BLG-BE-184, v9.20)
# ---------------------------------------------------------------------------

def _stop_proximity_pct(pos: Dict, split_pending_ids) -> Optional[float]:
    """Gap from price down to stop as % of price, or None when the
    stop_loss_approach rule cannot judge the position: no stop or price, a
    price of 0 or less, or an unconfirmed split (stop in pre-split units)."""
    if pos.get("current_stop") is None or pos.get("current_price") is None:
        return None
    if str(pos["id"]) in split_pending_ids:
        return None
    current_price = float(pos["current_price"])
    if current_price <= 0:
        return None
    return (current_price - float(pos["current_stop"])) / current_price * 100


def _stop_approach_threshold(cur, portfolio_id: str) -> float:
    """The stop_loss_approach rule row's threshold, enabled or not, so the
    summary does not change meaning when that alert is muted (decision record
    §3.6). 5.0 when there is no row or no value."""
    cur.execute(
        "SELECT threshold_percent FROM alert_rules WHERE portfolio_id = %s AND type = 'stop_loss_approach'",
        (portfolio_id,),
    )
    row = cur.fetchone()
    value = row.get("threshold_percent") if isinstance(row, dict) else None
    return float(value) if value is not None else 5.0


def _latest_snapshot_before(portfolio_id: str, today: date) -> Optional[Dict]:
    """The latest portfolio_history row dated before today and no more than 7
    days back (Product Owner decision 2026-12-17), or None."""
    earlier = []
    for row in get_portfolio_snapshots(portfolio_id, days=7) or []:
        raw = row.get("snapshot_date")
        try:
            d = raw if isinstance(raw, date) else date.fromisoformat(str(raw)[:10])
        except ValueError:
            continue
        if isinstance(d, datetime):
            d = d.date()
        if today - timedelta(days=7) <= d < today and row.get("total_pnl") is not None:
            earlier.append((d, row))
    if not earlier:
        return None
    d, row = max(earlier, key=lambda pair: pair[0])
    return {"snapshot_date": d, "total_pnl": float(row["total_pnl"])}


def _daily_summary_figures(cur, portfolio_id: str, positions, split_pending_ids,
                           today: Optional[date] = None) -> Dict:
    """Numeric figures for the daily summary (decision record §3.2).

    Money figures are GBP from get_portfolio_summary() (the Dashboard's
    source): unrealised P&L is the sum of positions[].pnl, and the change is
    its deposit-adjusted total_pnl minus the latest earlier snapshot's
    total_pnl. If the summary fails (e.g. no prices), both are None and the
    counts are still given. stale_price_count is present only when above 0.
    """
    today = today or date.today()
    threshold = _stop_approach_threshold(cur, portfolio_id)
    near_stop = 0
    grace_ending = 0
    for pos in positions:
        proximity = _stop_proximity_pct(pos, split_pending_ids)
        if proximity is not None and proximity <= threshold:
            near_stop += 1
        holding_days = live_holding_days(pos)
        if GRACE_PERIOD_DAYS - GRACE_WARNING_DAYS <= holding_days < GRACE_PERIOD_DAYS:
            grace_ending += 1

    unrealised = None
    change = None
    stale = 0
    summary = None
    try:
        from services.portfolio_service import get_portfolio_summary
        summary = get_portfolio_summary()
    except Exception as exc:  # price provider or DB failure: counts still sent
        logger.warning("Daily summary: portfolio summary unavailable: %s", exc)
    if summary is not None:
        pos_rows = summary.get("positions") or []
        unrealised = round(sum(float(p.get("pnl") or 0) for p in pos_rows), 2)
        stale = sum(1 for p in pos_rows if p.get("price_is_stale"))

    snapshot = None
    try:
        snapshot = _latest_snapshot_before(portfolio_id, today)
    except Exception as exc:
        logger.warning("Daily summary: snapshot read failed: %s", exc)
    if snapshot is not None and summary is not None and summary.get("total_pnl") is not None:
        change = round(float(summary["total_pnl"]) - snapshot["total_pnl"], 2)

    figures = {
        "open_positions": len(positions),
        "unrealised_pnl_gbp": unrealised,
        "pnl_change_gbp": change,
        "pnl_change_since": snapshot["snapshot_date"].isoformat() if snapshot else None,
        "near_stop_count": near_stop,
        "near_stop_threshold_pct": threshold,
        "grace_ending_count": grace_ending,
    }
    if stale > 0:
        figures["stale_price_count"] = stale
    return figures


def _gbp(value: Optional[float]) -> str:
    """Signed GBP as the app shows it: +£1,234.56, −£210.00 (U+2212), £0.00;
    "—" for None (src/lib/format.js formatCurrency signed)."""
    if value is None:
        return "—"
    rounded = round(float(value), 2)
    sign = "+" if rounded > 0 else ("−" if rounded < 0 else "")
    return f"{sign}£{abs(rounded):,.2f}"


_DAY_ABBR = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
_MONTH_ABBR = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _day_label(d: date) -> str:
    """'Wed 17 Dec'. Fixed English abbreviations (not %a/%b, which follow the
    process locale), matching src/lib/alertHistoryValues.js dayLabel."""
    return f"{_DAY_ABBR[d.weekday()]} {d.day} {_MONTH_ABBR[d.month - 1]}"


def _plural(n: int, one: str, many: str) -> str:
    return one if n == 1 else many


def _daily_summary_message(figures: Dict, today: date) -> str:
    """Numeric only, no narrative text (notifications.md v0.19)."""
    n = figures["open_positions"]
    head = f"Daily summary for {_day_label(today)}: "
    if n == 0:
        return head + "0 open positions."
    since_raw = figures.get("pnl_change_since")
    if since_raw:
        change = f"change since {_day_label(date.fromisoformat(since_raw))} {_gbp(figures.get('pnl_change_gbp'))}"
    else:
        change = "change since last reading —"
    near = figures["near_stop_count"]
    grace = figures["grace_ending_count"]
    parts = [
        f"{n} open {_plural(n, 'position', 'positions')}",
        f"unrealised P&L {_gbp(figures.get('unrealised_pnl_gbp'))}",
        change,
        f"{near} near {_plural(near, 'its', 'their')} stop (within {figures['near_stop_threshold_pct']:g}%)",
        f"{grace} grace {_plural(grace, 'period', 'periods')} ending within {GRACE_WARNING_DAYS} days",
    ]
    stale = figures.get("stale_price_count") or 0
    if stale > 0:
        parts.append(f"{stale} {_plural(stale, 'price', 'prices')} not updated today")
    return head + " · ".join(parts) + "."


def _evaluate_reflection_reminders(cur, portfolio_id: str, prefs: Dict, enqueue_delivery) -> Dict:
    """
    Create one in-app reminder for each closed trade that has no saved reflection and closed
    at least REFLECTION_REMINDER_DELAY_HOURS ago (ST-04, BLG-FEAT-98).

    Rules (decision_record.md §2.3-§2.5):
      - Appears on the first evaluation run at or after the 48h mark (no minute-level promise).
      - At most one reminder per trade, ever: excluded here if any reminder row already exists
        for the trade (read or unread), and enforced by the partial unique index
        uq_notifications_reflection_reminder_trade with ON CONFLICT DO NOTHING.
      - The in-app feed row is ALWAYS created; only delivery is governed by the preference
        (email_enabled, default OFF).
      - "Close timestamp" is trade_history.created_at (when the closure was recorded), falling
        back to exit_date; exit_date alone can be back-dated by the user.
      - Bounded to trades closed within REFLECTION_REMINDER_LOOKBACK_DAYS.

    Failure isolation: runs inside evaluate_alerts()'s single transaction, so the query runs
    under a SAVEPOINT — a failure here is logged and rolled back to the savepoint and never
    aborts the other alert evaluations.
    """
    summary = {"candidates": 0, "notifications_created": 0, "delivery_tasks_enqueued": 0, "error": None}
    try:
        cur.execute("SAVEPOINT reflection_reminders")
        cur.execute("""
            SELECT th.id, th.ticker, th.exit_date
            FROM trade_history th
            WHERE th.portfolio_id = %s
              AND COALESCE(th.created_at, th.exit_date::timestamp)
                    <= NOW() - (%s * INTERVAL '1 hour')
              AND COALESCE(th.created_at, th.exit_date::timestamp)
                    >= NOW() - (%s * INTERVAL '1 day')
              AND NOT EXISTS (
                    SELECT 1 FROM trade_reflections tr WHERE tr.trade_id = th.id)
              AND NOT EXISTS (
                    SELECT 1 FROM notifications n
                    WHERE n.alert_type = 'reflection_reminder'
                      AND n.context->>'trade_id' = th.id::text)
            ORDER BY th.exit_date
        """, (portfolio_id, REFLECTION_REMINDER_DELAY_HOURS, REFLECTION_REMINDER_LOOKBACK_DAYS))
        rows = cur.fetchall()
        summary["candidates"] = len(rows)

        # BLG-BE-123 (ST-09, EPIC-03, v9.7): enqueue_delivery() calls are deferred until
        # after RELEASE SAVEPOINT succeeds, not made inline per-row. enqueue_delivery
        # schedules a real (non-transactional) delivery task that cannot be undone by a
        # SAVEPOINT rollback — calling it before the row's INSERT is durably committed
        # risks scheduling delivery for a notification that a later failure in this same
        # loop then rolls back. Collecting ids here and enqueueing only post-release keeps
        # "notification exists" and "delivery scheduled" consistent with each other.
        to_enqueue = []
        import json
        for trade in rows:
            ticker = trade["ticker"]
            exit_date = trade["exit_date"]
            exit_str = exit_date.isoformat() if hasattr(exit_date, "isoformat") else str(exit_date)
            title = f"Reflection Reminder — {ticker}"
            message = f"{ticker} closed on {exit_str}. Take a few minutes to record what you learned."
            context = {"trade_id": str(trade["id"]), "ticker": ticker, "exit_date": exit_str}
            email_on = bool(prefs.get(REFLECTION_REMINDER_TYPE, PREFERENCE_DEFAULTS[REFLECTION_REMINDER_TYPE]))
            # When the preference is OFF the feed row is created already-settled
            # (delivered = TRUE, delivery_error = DELIVERY_ERROR_DISABLED; 'email disabled'
            # before v9.18, ST-03). Left as delivered = FALSE it
            # would be picked up by evaluate_alerts()'s generic re-delivery loop (which only
            # checks the preference, not read/reflected state) and every accumulated reminder —
            # including read ones — would be sent the first time the operator turns the toggle
            # ON: a repeat, and notification the operator did not ask for (record §2.4/§2.5).
            cur.execute("""
                INSERT INTO notifications
                    (portfolio_id, alert_type, title, message, context, delivered, delivery_error)
                VALUES (%s, 'reflection_reminder', %s, %s, %s, %s, %s)
                ON CONFLICT ((context->>'trade_id')) WHERE alert_type = 'reflection_reminder'
                DO NOTHING
                RETURNING id
            """, (portfolio_id, title, message, json.dumps(context),
                  not email_on, None if email_on else DELIVERY_ERROR_DISABLED))
            created = cur.fetchone()
            if created is None:
                continue  # a concurrent run already created this trade's reminder
            summary["notifications_created"] += 1
            if email_on:
                to_enqueue.append(str(created["id"]))
                summary["delivery_tasks_enqueued"] += 1
        cur.execute("RELEASE SAVEPOINT reflection_reminders")
        for notif_id in to_enqueue:
            enqueue_delivery(notif_id)
    except Exception as e:
        logger.warning("reflection_reminder evaluation failed (isolated, other alerts unaffected): %s", e)
        summary["error"] = str(e)[:200]
        # BLG-BE-123: the SAVEPOINT rollback below undoes every INSERT made in the loop
        # above for this call, so any counts already incremented in Python are now
        # over-reported relative to the database's actual (fully-rolled-back) state.
        # enqueue_delivery is never called before RELEASE succeeds (see to_enqueue above),
        # so nothing is scheduled for a rolled-back row either. Reset both counters to 0.
        summary["notifications_created"] = 0
        summary["delivery_tasks_enqueued"] = 0
        try:
            cur.execute("ROLLBACK TO SAVEPOINT reflection_reminders")
        except Exception:
            pass
    return summary


def split_date_label(effective_date) -> str:
    """'2026-12-14' or a date -> '14 Dec 2026', the format Positions shows (Head of UX & Design
    ruling 2026-12-14, ST-32). Anything unparseable is returned as given."""
    from datetime import date as _date
    try:
        d = effective_date if isinstance(effective_date, _date) else _date.fromisoformat(str(effective_date)[:10])
    except (TypeError, ValueError):
        return str(effective_date)
    return f"{d.day} {d.strftime('%b %Y')}"


def split_notice_text(ticker: str, ratio_label: str, effective_date) -> tuple:
    """(title, message) of a split_to_confirm notice (notifications.md §Split to Confirm Row).
    States the split and that the stop is paused; recommends nothing (§13.1, §13.2)."""
    title = f"Split to confirm — {ticker}"
    message = (f"{ticker}: a {ratio_label} split effective {split_date_label(effective_date)} was detected. "
               "The stop is paused until the split is confirmed on Positions.")
    return title, message


def _start_delivery(notification_id: str) -> None:
    """Deliver now without blocking the caller (a page load or the nightly run). The split
    paths have no FastAPI BackgroundTasks; a daemon thread stands in for it (ADR-003). If it
    fails, the next POST /alerts/evaluate re-delivers the unread row (up to 3 attempts)."""
    import threading
    threading.Thread(target=deliver_notification, args=(notification_id,), daemon=True).start()


def record_split_notification(position: Dict, ratio_label: str, effective_date,
                              start_delivery=None) -> Optional[str]:
    """Write the one split_to_confirm notice for a newly recorded pending split (ST-32).

    Called by split_service.detect_position_splits() only when
    create_pending_split_adjustment() inserted a new row, so it runs once per split whichever
    path (nightly, analyze, alerts, risk-off) records the split first. The partial unique index
    uq_notifications_split_to_confirm backs this up. Telegram delivery follows the preference
    (default On); with it Off the row is written already settled, like reflection_reminder, so
    the re-delivery loop never sends it later. Returns the new id, or None when a notice for
    this split already exists. Raises on a database error: the caller logs it and keeps the
    split record."""
    import json
    portfolio_id = position.get("portfolio_id")
    if not portfolio_id:
        portfolio = get_portfolio()
        portfolio_id = portfolio and portfolio.get("id")
    if not portfolio_id:
        raise ValueError("no portfolio for the split notice")
    portfolio_id = str(portfolio_id)
    ticker = position["ticker"]
    effective = str(effective_date)[:10]
    title, message = split_notice_text(ticker, ratio_label, effective)
    context = {
        "position_id": str(position["id"]),
        "ticker": ticker,
        "ratio_label": ratio_label,
        "effective_date": effective,
    }
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT email_enabled FROM notification_preferences WHERE portfolio_id = %s AND alert_type = %s",
                (portfolio_id, SPLIT_TO_CONFIRM_TYPE),
            )
            pref = cur.fetchone()
            telegram_on = PREFERENCE_DEFAULTS[SPLIT_TO_CONFIRM_TYPE] if pref is None else bool(pref["email_enabled"])
            cur.execute("""
                INSERT INTO notifications
                    (portfolio_id, alert_type, title, message, context, delivered, delivery_error)
                VALUES (%s, 'split_to_confirm', %s, %s, %s, %s, %s)
                ON CONFLICT ((context->>'position_id'), (context->>'effective_date'))
                    WHERE alert_type = 'split_to_confirm'
                DO NOTHING
                RETURNING id
            """, (portfolio_id, title, message, json.dumps(context),
                  not telegram_on, None if telegram_on else DELIVERY_ERROR_DISABLED))
            created = cur.fetchone()
    if created is None:
        return None
    notif_id = str(created["id"])
    if telegram_on:
        (start_delivery or _start_delivery)(notif_id)
    return notif_id


def _check_regime_change(portfolio_id: str) -> Optional[Dict]:
    """
    Return a notification payload if a measured market has moved from risk-on to
    risk-off since it was last measured. Updates _last_known_regime in-place.

    Each market is compared with its own last reading (ST-45, BLG-BE-197, v9.22),
    so one market being unknown does not hide a move in the other. An unknown
    reading raises nothing and leaves that market's last reading as it was.
    """
    try:
        regime = check_market_regime()
    except Exception as e:
        logger.warning("Could not fetch market regime for change detection: %s", e)
        return None

    last = _last_known_regime.setdefault(portfolio_id, {})
    turned_off = []
    for market, index in (("spy_risk_on", "SPY"), ("ftse_risk_on", "FTSE 100")):
        risk_on = regime.get(market)
        if risk_on is None:
            continue
        # A market's first reading after startup only sets its baseline (ST-03
        # pre-condition #3: a cold start must not raise a spurious alert).
        if last.get(market) is True and not risk_on:
            turned_off.append(index)
        last[market] = bool(risk_on)

    if turned_off:
        # Transition: risk_on → risk_off
        return {
            "title": "Market Regime Change — Risk Off",
            "message": " ".join(
                ["The market regime has transitioned to risk-off."]
                + [f"{index} is now below its 200-day moving average." for index in turned_off]
            ),
            "context": {
                "spy_risk_on": regime.get("spy_risk_on"),
                "ftse_risk_on": regime.get("ftse_risk_on"),
            },
        }
    return None


def _daily_summary_exists_today(cur, portfolio_id: str) -> bool:
    """Return True if a daily_portfolio_summary notification already exists for today (UTC)."""
    cur.execute("""
        SELECT 1 FROM notifications
        WHERE portfolio_id = %s
          AND alert_type = 'daily_portfolio_summary'
          AND created_at::date = CURRENT_DATE
        LIMIT 1
    """, (portfolio_id,))
    return cur.fetchone() is not None


def _notif_exists_today_for_ticker(cur, portfolio_id: str, alert_type: str, ticker: str) -> bool:
    """Return True if a notification for this (portfolio, type, ticker) already exists today (UTC).
    Used for calendar-day deduplication on position-specific alert types per ST-03 Decision B.
    """
    cur.execute("""
        SELECT 1 FROM notifications
        WHERE portfolio_id = %s
          AND alert_type = %s
          AND context->>'ticker' = %s
          AND created_at::date = CURRENT_DATE
        LIMIT 1
    """, (portfolio_id, alert_type, ticker))
    return cur.fetchone() is not None


def _insert_evaluation(cur, portfolio_id: str, rule_type: str, symbol: Optional[str],
                       triggered: bool, notification_sent: bool, values_compared: Dict) -> None:
    """Persist one alert_evaluations row per rule/position evaluated."""
    import json
    cur.execute("""
        INSERT INTO alert_evaluations
            (portfolio_id, rule_type, symbol, triggered, notification_sent, values_compared)
        VALUES (%s, %s, %s, %s, %s, %s)
    """, (portfolio_id, rule_type, symbol, triggered, notification_sent,
          json.dumps(values_compared)))


def _insert_notification(cur, portfolio_id: str, alert_type: str,
                         title: str, message: str, context: Dict) -> str:
    """Insert a notification row and return its id."""
    import json
    cur.execute("""
        INSERT INTO notifications
            (portfolio_id, alert_type, title, message, context)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING id
    """, (portfolio_id, alert_type, title, message, json.dumps(context)))
    return cur.fetchone()["id"]


# ---------------------------------------------------------------------------
# Notification delivery background task
# ---------------------------------------------------------------------------

def deliver_notification(notification_id: str) -> None:
    """
    Background task: deliver notification via Telegram Bot API.

    Runs after the API response is returned (FastAPI BackgroundTasks, per ADR-003).
    Increments delivery_attempts on every call. Sets delivered=True on success,
    records delivery_error on failure. evaluate_alerts will re-enqueue if
    delivered=False and delivery_attempts < 3.

    Required env vars: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID.
    If any are unset, the notification is recorded as NOT delivered with
    delivery_error = 'Telegram not configured' (ST-03, BLG-FE-318, v9.18; it was
    marked delivered with 'email not configured'). Re-delivery retries it at most
    MAX_DELIVERY_ATTEMPTS times, so there is no infinite loop.
    """
    try:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM notifications WHERE id = %s",
                    (notification_id,)
                )
                notif = cur.fetchone()
                if not notif:
                    logger.warning("deliver_notification: notification %s not found", notification_id)
                    return

                if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
                    logger.warning(
                        "deliver_notification: TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set — "
                        "recording not delivered. notification_id=%s", notification_id
                    )
                    cur.execute("""
                        UPDATE notifications
                        SET delivered = FALSE,
                            delivery_attempted_at = NOW(),
                            delivery_attempts = delivery_attempts + 1,
                            delivery_error = %s
                        WHERE id = %s
                    """, (DELIVERY_ERROR_NOT_CONFIGURED, notification_id))
                    return

                _send_via_telegram(notif)

                cur.execute("""
                    UPDATE notifications
                    SET delivered = TRUE,
                        delivery_attempted_at = NOW(),
                        delivery_attempts = delivery_attempts + 1,
                        delivery_error = NULL
                    WHERE id = %s
                """, (notification_id,))
                logger.info(
                    "deliver_notification: sent type=%s notification_id=%s",
                    notif["alert_type"], notification_id
                )

    except Exception as e:
        logger.error("deliver_notification failed for %s: %s", notification_id, e)
        try:
            with get_db() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        UPDATE notifications
                        SET delivery_attempted_at = NOW(),
                            delivery_attempts = delivery_attempts + 1,
                            delivery_error = %s
                        WHERE id = %s
                    """, (str(e)[:500], notification_id))
        except Exception:
            pass


def _send_via_telegram(notif: dict) -> None:
    """Send an alert via Telegram Bot API (port 443 — Render-free-tier compatible)."""
    import urllib.request
    import urllib.parse
    import json

    text = f"*{notif['title']}*\n{notif['message']}"
    params = urllib.parse.urlencode({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
    })
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage?{params}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req) as resp:
        body = json.loads(resp.read())
        if not body.get("ok"):
            raise RuntimeError(f"Telegram API error: {body}")


def _build_email(notif) -> tuple:
    """
    Build (subject, html_body) for a notification row.
    Returns a clear subject and user-readable HTML body per ST-04 AC.
    """
    alert_type = notif["alert_type"]
    title = notif["title"]
    message = notif["message"]
    created_at = notif["created_at"]
    if hasattr(created_at, "strftime"):
        created_str = created_at.strftime("%Y-%m-%d %H:%M UTC")
    else:
        created_str = str(created_at)

    subject = f"[Trading Alert] {title}"

    type_labels = {
        "stop_loss_approach":      "Stop Loss Approach",
        "grace_period_warning":    "Grace Period Warning",
        "market_regime_change":    "Market Regime Change",
        "daily_portfolio_summary": "Daily Portfolio Summary",
        "reflection_reminder":     "Reflection Reminder",
        "split_to_confirm":        "Split to Confirm",
    }
    type_label = type_labels.get(alert_type, alert_type)

    html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; color: #333;">
  <div style="border-left: 4px solid #e85d04; padding-left: 16px; margin-bottom: 24px;">
    <h2 style="margin: 0 0 8px 0; color: #e85d04;">{title}</h2>
    <p style="margin: 0; font-size: 13px; color: #888;">{type_label} &mdash; {created_str}</p>
  </div>
  <p style="font-size: 16px; line-height: 1.6;">{message}</p>
  <hr style="border: none; border-top: 1px solid #eee; margin: 24px 0;">
  <p style="font-size: 12px; color: #aaa;">
    Momentum Trading Assistant &mdash; automated alert.<br>
    Manage your notification preferences in the app.
  </p>
</body>
</html>
"""
    return subject, html_body


# ---------------------------------------------------------------------------
# Notification feed
# ---------------------------------------------------------------------------

def get_notifications(
    portfolio_id: str,
    page: int = 1,
    since_days: Optional[int] = None,
    read: Optional[bool] = None,
) -> Dict:
    """Return paginated notification feed, newest first.

    Optional filters (v0.6, ST-02/EPIC-02/v7.7): `since_days` restricts to
    notifications created within the last N days; `read` restricts to
    read-only (True) or unread-only (False) items. Both applied before
    pagination. Absent params preserve the prior unfiltered behaviour.
    """
    per_page = 50
    offset = (page - 1) * per_page
    where_clauses = ["portfolio_id = %s"]
    params = [portfolio_id]
    if since_days is not None:
        where_clauses.append("created_at >= NOW() - (%s * INTERVAL '1 day')")
        params.append(since_days)
    if read is not None:
        where_clauses.append("read = %s")
        params.append(read)
    where_sql = " AND ".join(where_clauses)

    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT COUNT(*) AS cnt FROM notifications WHERE {where_sql}",
                tuple(params)
            )
            total = cur.fetchone()["cnt"]

            cur.execute(f"""
                SELECT id, alert_type, title, message, read, created_at, context,
                       delivered, delivery_attempts, delivery_error
                FROM notifications
                WHERE {where_sql}
                ORDER BY created_at DESC
                LIMIT %s OFFSET %s
            """, tuple(params) + (per_page, offset))
            rows = cur.fetchall()

            # ST-03 (BLG-FE-318, v9.18): the per-type Telegram preference decides whether a
            # row is pending, not requested or no longer retried.
            prefs = _load_delivery_preferences(cur, portfolio_id)

    notifications = [_with_delivery_fields(r, prefs) for r in rows]
    return {
        "notifications": notifications,
        "total": total,
        "page": page,
        "per_page": per_page,
        "has_more": (offset + per_page) < total,
    }


def mark_notification_read(portfolio_id: str, notification_id: str) -> Dict:
    """Mark a single notification as read. Idempotent."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE notifications
                SET read = TRUE
                WHERE id = %s AND portfolio_id = %s
                RETURNING id, alert_type, title, message, read, created_at, context,
                          delivered, delivery_attempts, delivery_error
            """, (notification_id, portfolio_id))
            row = cur.fetchone()
            if not row:
                raise LookupError(f"Notification {notification_id} not found")
            # ST-03 (v9.18): same item shape as GET /notifications.
            return _with_delivery_fields(row, _load_delivery_preferences(cur, portfolio_id))


def mark_all_notifications_read(portfolio_id: str) -> Dict:
    """Mark all unread notifications as read."""
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE notifications
                SET read = TRUE
                WHERE portfolio_id = %s AND read = FALSE
            """, (portfolio_id,))
            return {"marked_read_count": cur.rowcount}


# ---------------------------------------------------------------------------
# Notification Preferences
# ---------------------------------------------------------------------------

def _seed_preferences(portfolio_id: str, cur) -> None:
    """Insert any missing default preference rows: the four rule types default ON, and
    reflection_reminder defaults OFF (ST-04). Existing rows are never overwritten, so this is
    also how portfolios seeded before v9.6 gain their reflection_reminder row."""
    for alert_type in PREFERENCE_TYPES:
        cur.execute("""
            INSERT INTO notification_preferences (portfolio_id, alert_type, email_enabled)
            VALUES (%s, %s, %s)
            ON CONFLICT (portfolio_id, alert_type) DO NOTHING
        """, (portfolio_id, alert_type, PREFERENCE_DEFAULTS[alert_type]))


def get_preferences(portfolio_id: str) -> Dict:
    """Return notification preferences, seeding defaults on first use."""
    # ensure_alerts_tables() is called at application startup (main.py on_startup).
    # Calling it here on every request wastes a full DB connection (~1.5s on Supabase
    # free tier). Tables are guaranteed to exist after startup. ST-06 fix.
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT COUNT(*) AS cnt FROM notification_preferences WHERE portfolio_id = %s",
                (portfolio_id,)
            )
            # Seed when empty (first use) OR when a preference type introduced later (v9.6
            # reflection_reminder) has no row yet for an already-seeded portfolio.
            if cur.fetchone()["cnt"] < len(PREFERENCE_TYPES):
                _seed_preferences(portfolio_id, cur)

            cur.execute(
                "SELECT alert_type, email_enabled FROM notification_preferences WHERE portfolio_id = %s ORDER BY alert_type",
                (portfolio_id,)
            )
            rows = cur.fetchall()
            return {"preferences": [{"alert_type": r["alert_type"], "email_enabled": r["email_enabled"]} for r in rows]}


def update_preferences(portfolio_id: str, updates: Dict) -> Dict:
    """
    Partial update of notification preferences.
    updates: {alert_type: {"email_enabled": bool}, ...}
    """
    # ensure_alerts_tables() omitted — called at startup. ST-06 fix.
    invalid = [k for k in updates if k not in PREFERENCE_TYPES]
    if invalid:
        raise ValueError(f"Unknown alert type key(s): {invalid}")
    if not updates:
        raise ValueError("No alert type keys provided")
    for key, val in updates.items():
        if not isinstance(val.get("email_enabled"), bool):
            raise ValueError(f"email_enabled must be a boolean for type '{key}'")

    with get_db() as conn:
        with conn.cursor() as cur:
            for alert_type, prefs in updates.items():
                cur.execute("""
                    INSERT INTO notification_preferences (portfolio_id, alert_type, email_enabled)
                    VALUES (%s, %s, %s)
                    ON CONFLICT (portfolio_id, alert_type)
                    DO UPDATE SET email_enabled = EXCLUDED.email_enabled, updated_at = NOW()
                """, (portfolio_id, alert_type, prefs["email_enabled"]))

            cur.execute(
                "SELECT alert_type, email_enabled FROM notification_preferences WHERE portfolio_id = %s ORDER BY alert_type",
                (portfolio_id,)
            )
            rows = cur.fetchall()
            return {"preferences": [{"alert_type": r["alert_type"], "email_enabled": r["email_enabled"]} for r in rows]}


# ---------------------------------------------------------------------------
# Row serialisers
# ---------------------------------------------------------------------------

def _rule_row(r) -> Dict:
    return {
        "id": str(r["id"]),
        "type": r["type"],
        "enabled": r["enabled"],
        "threshold_percent": float(r["threshold_percent"]) if r["threshold_percent"] is not None else None,
        "created_at": r["created_at"].isoformat() if hasattr(r["created_at"], "isoformat") else str(r["created_at"]),
        "updated_at": r["updated_at"].isoformat() if hasattr(r["updated_at"], "isoformat") else str(r["updated_at"]),
    }


def _notif_row(r) -> Dict:
    return {
        "id": str(r["id"]),
        "alert_type": r["alert_type"],
        "title": r["title"],
        "message": r["message"],
        "read": r["read"],
        "created_at": r["created_at"].isoformat() if hasattr(r["created_at"], "isoformat") else str(r["created_at"]),
        # ST-09 (BLG-BE-84, EPIC-02, v8.8): exposed so the frontend can read
        # e.g. context.price_alert_id / context.ticker for the "create trade
        # plan from this alert" path. Was already stored (context JSONB) but
        # never selected/returned before this story.
        "context": r.get("context"),
    }


def _eval_row(r) -> Dict:
    return {
        "id": str(r["id"]),
        "evaluation_timestamp": r["evaluation_timestamp"].isoformat() if hasattr(r["evaluation_timestamp"], "isoformat") else str(r["evaluation_timestamp"]),
        "rule_type": r["rule_type"],
        "symbol": r["symbol"],
        "triggered": r["triggered"],
        "notification_sent": r["notification_sent"],
        "values_compared": r["values_compared"] if isinstance(r["values_compared"], dict) else {},
    }


# ---------------------------------------------------------------------------
# Alert History
# ---------------------------------------------------------------------------

def get_alert_history(portfolio_id: str, last_n_days: int = None, last_n_records: int = None) -> Dict:
    """
    Return alert evaluation history.
    - last_n_records takes precedence over last_n_days when both are supplied.
    - Default: last 30 days.
    Contract: docs/specs/api_contracts/alerts_endpoints.md v0.3 §GET /alerts/history
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            if last_n_records:
                cur.execute("""
                    SELECT id, evaluation_timestamp, rule_type, symbol,
                           triggered, notification_sent, values_compared
                    FROM alert_evaluations
                    WHERE portfolio_id = %s
                    ORDER BY evaluation_timestamp DESC
                    LIMIT %s
                """, (portfolio_id, last_n_records))
                rows = cur.fetchall()
                cur.execute(
                    "SELECT COUNT(*) AS cnt FROM alert_evaluations WHERE portfolio_id = %s",
                    (portfolio_id,)
                )
            else:
                days = last_n_days or 30
                cur.execute("""
                    SELECT id, evaluation_timestamp, rule_type, symbol,
                           triggered, notification_sent, values_compared
                    FROM alert_evaluations
                    WHERE portfolio_id = %s
                      AND evaluation_timestamp >= NOW() - (%s * INTERVAL '1 day')
                    ORDER BY evaluation_timestamp DESC
                """, (portfolio_id, days))
                rows = cur.fetchall()
                cur.execute("""
                    SELECT COUNT(*) AS cnt FROM alert_evaluations
                    WHERE portfolio_id = %s
                      AND evaluation_timestamp >= NOW() - (%s * INTERVAL '1 day')
                """, (portfolio_id, days))
            total = cur.fetchone()["cnt"]

    return {
        "evaluations": [_eval_row(r) for r in rows],
        "total": total,
    }
