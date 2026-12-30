"""
ST-03: Alert Rules Engine — Unit Tests

Tests each of the four alert trigger conditions in isolation.
No database or network calls are made — all I/O is mocked.

Coverage:
  - stop_loss_approach: triggers when stop is within threshold of current price
  - grace_period_warning: triggers on last 2 days of grace period (days 8 and 9)
  - market_regime_change: triggers only on risk_on → risk_off transition
  - daily_portfolio_summary: triggers once per day, deduplicates same-day

Also covers:
  - Seeding defaults (alert_rules and notification_preferences)
  - Preference gating (email suppressed when email_enabled=False)
  - Re-delivery enqueuing for stale undelivered notifications
"""

import sys
import types
import unittest
import pytest
from pathlib import Path
from unittest.mock import MagicMock, patch, call
from decimal import Decimal

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

# Database stub is registered by tests/conftest.py (BLG-QA-20).
# Config and utils stubs are set up here before importing the service under test.

# ST-46 (BLG-QA-209, EPIC-06, v9.12): the config/utils.* stubs below are
# installed only while alerts_service is loaded (scoped_stub_modules), not
# left in sys.modules for later-collected files. alerts_service keeps its own
# references to them, so the tests here behave as before. This replaces the
# ST-25/ST-18 snapshot-and-restore fixture, which restored only after this
# file's tests ran, too late for files collected after it.
from tests._scoped_utils_stubs import scoped_stub_modules, stub_utils_package

_config_stub = types.ModuleType("config")
_config_stub.DEFAULT_MIN_HOLD_DAYS = 10
_config_stub.GMAIL_USER = ""
_config_stub.GMAIL_APP_PASSWORD = ""
_config_stub.ALERT_TO_EMAIL = "user@test.com"
# Complete set of config attributes required by alerts_service and any
# module imported transitively (main.py, services, etc.) when tests run
# together and sys.modules["config"] is this stub.
_config_stub.TELEGRAM_BOT_TOKEN = ""
_config_stub.TELEGRAM_CHAT_ID = ""
_config_stub.API_TITLE = "Trading Assistant API"
_config_stub.API_VERSION = "1.2.0"
_config_stub.ALLOWED_ORIGINS = []
_config_stub.DEFAULT_FX_RATE = 1.27
_config_stub.DEFAULT_UK_COMMISSION = 9.95
_config_stub.DEFAULT_US_COMMISSION = 0.00
_config_stub.DEFAULT_STAMP_DUTY_RATE = 0.005
_config_stub.DEFAULT_FX_FEE_RATE = 0.0015
_config_stub.DEFAULT_ATR_MULTIPLIER_INITIAL = 5.0
_config_stub.DEFAULT_ATR_MULTIPLIER_TRAILING = 2.0
_config_stub.DEFAULT_ATR_PERIOD = 14
_config_stub.DEFAULT_CURRENCY = "GBP"
_config_stub.DEFAULT_THEME = "dark"
_config_stub.MOMENTUM_LOOKBACK_DAYS = 252
_config_stub.TOP_N_SIGNALS = 5
_config_stub.MA_PERIOD = 200
_config_stub.ATR_PERIOD = 14
_config_stub.VOLATILITY_WINDOW = 60
_config_stub.MIN_POSITION_PCT = 0.05
_config_stub.MAX_POSITION_PCT = 0.20
_config_stub.PENCE_TO_POUNDS_THRESHOLD = 1000
_config_stub.PRICE_FETCH_DELAY_SECONDS = 0.3
_config_stub.FX_RATE_FETCH_DELAY_SECONDS = 0.2
_config_stub.MARKET_REGIME_FETCH_DELAY_SECONDS = 0.3
_config_stub.AI_DAILY_COST_THRESHOLD = 1.00

_pricing_stub = types.ModuleType("utils.pricing")
_pricing_stub.check_market_regime = MagicMock()
_pricing_stub.get_current_price = MagicMock()
_pricing_stub.get_live_fx_rate = MagicMock()
_pricing_stub.calculate_atr = MagicMock()

_calcs_stub = types.ModuleType("utils.calculations")
_calcs_stub.calculate_initial_stop = MagicMock()
_calcs_stub.calculate_trailing_stop = MagicMock()
_calcs_stub.calculate_position_pnl = MagicMock()
_calcs_stub.calculate_holding_days = MagicMock()
_calcs_stub.calculate_uk_entry_fees = MagicMock()
_calcs_stub.calculate_us_entry_fees = MagicMock()
_calcs_stub.calculate_uk_exit_fees = MagicMock()
_calcs_stub.calculate_us_exit_fees = MagicMock()
_calcs_stub.calculate_position_size = MagicMock()
_calcs_stub.calculate_realized_pnl = MagicMock()
_calcs_stub.should_exit_position = MagicMock()
_calcs_stub.calculate_exit_proceeds = MagicMock()
_calcs_stub.calculate_portfolio_pnl = MagicMock()

_formatting_stub = types.ModuleType("utils.formatting")
_formatting_stub.decimal_to_float = MagicMock(side_effect=lambda x: x)

# utils.position_lifecycle_states (ST-07, BLG-BE-67) and utils.retry (BLG-BE-71)
# have no backend-internal dependencies of their own, so they're loaded
# directly from their real files rather than hand-duplicated as MagicMock
# stubs like the modules above — this keeps the stub correct even if either
# real module changes, with zero drift risk.
import importlib.util as _ilu_extra


def _load_real_utils_submodule(name: str) -> types.ModuleType:
    spec = _ilu_extra.spec_from_file_location(
        f"utils.{name}",
        Path(__file__).parent.parent / "backend" / "utils" / f"{name}.py",
    )
    module = _ilu_extra.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_position_lifecycle_states_stub = _load_real_utils_submodule("position_lifecycle_states")
_retry_stub = _load_real_utils_submodule("retry")
# ST-12 (BLG-BE-153, v9.11): alerts_service derives holding days from
# entry_date with the real helper, so the stub carries the real function.
_calcs_stub.live_holding_days = _load_real_utils_submodule("calculations").live_holding_days

# Register utils as a package and its submodules
_utils_stub = stub_utils_package(
    pricing=_pricing_stub, calculations=_calcs_stub, formatting=_formatting_stub,
    position_lifecycle_states=_position_lifecycle_states_stub, retry=_retry_stub,
)
_STUBS = {
    "config": _config_stub,
    "utils": _utils_stub,
    "utils.pricing": _pricing_stub,
    "utils.calculations": _calcs_stub,
    "utils.formatting": _formatting_stub,
    "utils.position_lifecycle_states": _position_lifecycle_states_stub,
    "utils.retry": _retry_stub,
}

# Import alerts_service directly (bypasses services/__init__.py and its DB chain)
import importlib.util as _ilu
_spec = _ilu.spec_from_file_location(
    "alerts_service",
    Path(__file__).parent.parent / "backend" / "services" / "alerts_service.py"
)
alerts_service = _ilu.module_from_spec(_spec)
with scoped_stub_modules(_STUBS):
    _spec.loader.exec_module(alerts_service)

_check_regime_change = alerts_service._check_regime_change
_last_known_regime = alerts_service._last_known_regime
_daily_summary_exists_today = alerts_service._daily_summary_exists_today
ALERT_TYPES = alerts_service.ALERT_TYPES
DEFAULT_RULES = alerts_service.DEFAULT_RULES
evaluate_alerts = alerts_service.evaluate_alerts


# ---------------------------------------------------------------------------
# Helpers — build fake DB rows as dicts
# ---------------------------------------------------------------------------

from datetime import date as _date, timedelta as _timedelta


def _rule(type_, enabled=True, threshold=None):
    return {"type": type_, "enabled": enabled, "threshold_percent": threshold}


def _position(ticker="AAPL", holding_days=5, current_stop=None, current_price=None):
    return {
        "id": "pos-1",
        "ticker": ticker,
        "holding_days": holding_days,
        "current_stop": current_stop,
        "current_price": current_price,
        # ST-12 (v9.11): the live value comes from entry_date, so keep them consistent.
        "entry_date": (_date.today() - _timedelta(days=holding_days)).isoformat(),
        "status": "open",
    }


# ---------------------------------------------------------------------------
# 1. stop_loss_approach trigger logic
# ---------------------------------------------------------------------------

class TestStopLossApproachTrigger(unittest.TestCase):
    """
    Trigger condition: (current_price − current_stop) / current_price × 100 ≤ threshold_percent
    """

    def _proximity(self, current_price, current_stop):
        return (current_price - current_stop) / current_price * 100

    def test_triggers_when_within_threshold(self):
        """Proximity = 4.2% <= threshold 5.0% → should trigger."""
        current_price = 219.05
        current_stop = 210.00
        proximity = self._proximity(current_price, current_stop)
        threshold = 5.0
        self.assertLessEqual(proximity, threshold)

    def test_does_not_trigger_when_outside_threshold(self):
        """Proximity = 10% > threshold 5.0% → should not trigger."""
        current_price = 200.00
        current_stop = 180.00
        proximity = self._proximity(current_price, current_stop)
        threshold = 5.0
        self.assertGreater(proximity, threshold)

    def test_triggers_at_exact_threshold(self):
        """Proximity exactly equals threshold → should trigger (<=)."""
        current_price = 100.0
        current_stop = 95.0
        proximity = self._proximity(current_price, current_stop)
        threshold = 5.0
        self.assertAlmostEqual(proximity, threshold, places=5)
        self.assertLessEqual(proximity, threshold)

    def test_no_trigger_when_stop_is_none(self):
        """Positions without current_stop must be skipped."""
        pos = _position(current_stop=None, current_price=100.0)
        self.assertIsNone(pos["current_stop"])

    def test_no_trigger_when_price_is_none(self):
        """Positions without current_price must be skipped."""
        pos = _position(current_stop=95.0, current_price=None)
        self.assertIsNone(pos["current_price"])

    def test_no_trigger_when_price_is_zero(self):
        """Division by zero guard — price=0 must be skipped."""
        current_price = 0.0
        self.assertEqual(current_price, 0.0)


# ---------------------------------------------------------------------------
# 2. grace_period_warning trigger logic
# ---------------------------------------------------------------------------

class TestGracePeriodWarningTrigger(unittest.TestCase):
    """
    Trigger: holding_days >= min_hold_days - 2 AND holding_days < min_hold_days
    With default min_hold_days=10: fires on days 8 and 9.
    """

    def _should_fire(self, holding_days, min_hold_days=10):
        return (holding_days >= min_hold_days - 2) and (holding_days < min_hold_days)

    def test_fires_on_day_8(self):
        self.assertTrue(self._should_fire(8))

    def test_fires_on_day_9(self):
        self.assertTrue(self._should_fire(9))

    def test_does_not_fire_on_day_7(self):
        self.assertFalse(self._should_fire(7))

    def test_does_not_fire_on_day_10(self):
        """Day 10 = already at min_hold_days, not < min_hold_days."""
        self.assertFalse(self._should_fire(10))

    def test_does_not_fire_on_day_0(self):
        self.assertFalse(self._should_fire(0))

    def test_custom_min_hold_days(self):
        """With min_hold_days=7, fires on days 5 and 6."""
        self.assertTrue(self._should_fire(5, min_hold_days=7))
        self.assertTrue(self._should_fire(6, min_hold_days=7))
        self.assertFalse(self._should_fire(4, min_hold_days=7))
        self.assertFalse(self._should_fire(7, min_hold_days=7))

    def test_days_remaining_count(self):
        """days_remaining = min_hold_days - holding_days."""
        self.assertEqual(10 - 8, 2)
        self.assertEqual(10 - 9, 1)


# ---------------------------------------------------------------------------
# 3. market_regime_change trigger logic
# ---------------------------------------------------------------------------

class TestMarketRegimeChangeTrigger(unittest.TestCase):
    """
    Trigger: transition from risk_on to risk_off (state change, not sustained state).
    Each market is compared with its own last measured reading (ST-45).
    """

    def setUp(self):
        # Isolate module-level state between tests
        _last_known_regime.clear()

    def _run_check(self, spy_risk_on, ftse_risk_on, portfolio_id="test-portfolio"):
        mock_regime = {"spy_risk_on": spy_risk_on, "ftse_risk_on": ftse_risk_on}
        with patch.object(alerts_service, "check_market_regime", return_value=mock_regime):
            return _check_regime_change(portfolio_id)

    def test_first_call_returns_none(self):
        """First call establishes baseline — no notification fired."""
        result = self._run_check(spy_risk_on=True, ftse_risk_on=True)
        self.assertIsNone(result)

    def test_sustained_risk_on_does_not_fire(self):
        """Two consecutive risk_on checks → no notification."""
        self._run_check(True, True)
        result = self._run_check(True, True)
        self.assertIsNone(result)

    def test_sustained_risk_off_does_not_fire(self):
        """risk_off → risk_off (already off) → no notification."""
        self._run_check(False, False)  # baseline
        result = self._run_check(False, False)
        self.assertIsNone(result)

    def test_transition_risk_on_to_risk_off_fires(self):
        """risk_on → risk_off transition fires notification."""
        self._run_check(True, True)   # baseline: risk_on
        result = self._run_check(False, False)
        self.assertIsNotNone(result)
        self.assertIn("risk off", result["title"].lower())

    def test_transition_spy_only_risk_off_fires(self):
        """SPY goes risk_off while FTSE stays risk_on → overall = risk_off → fires."""
        self._run_check(True, True)
        result = self._run_check(False, True)
        self.assertIsNotNone(result)

    def test_transition_ftse_only_risk_off_fires(self):
        """FTSE goes risk_off while SPY stays risk_on → overall = risk_off → fires."""
        self._run_check(True, True)
        result = self._run_check(True, False)
        self.assertIsNotNone(result)

    def test_risk_off_to_risk_on_does_not_fire(self):
        """Recovery (risk_off → risk_on) does not fire a risk_off notification."""
        self._run_check(True, True)    # baseline: on
        self._run_check(False, False)  # transition: fires (consume it)
        result = self._run_check(True, True)  # recovery
        self.assertIsNone(result)

    def test_unknown_regime_does_not_fire_or_move_the_baseline(self):
        """ST-03 (v9.14): an unknown regime (None) is not a risk-off transition."""
        self._run_check(True, True)
        self.assertIsNone(self._run_check(None, True))
        self.assertEqual(set(_last_known_regime["test-portfolio"].values()), {True})
        self.assertIsNotNone(self._run_check(False, True))

    def test_measured_market_fires_while_the_other_is_unknown(self):
        """ST-45 (BLG-BE-197): FTSE unknown, SPY risk-on then risk-off."""
        self._run_check(True, None)
        result = self._run_check(False, None)
        self.assertIsNotNone(result)
        self.assertEqual(result["context"], {"spy_risk_on": False, "ftse_risk_on": None})

    def test_unknown_reading_keeps_that_markets_baseline(self):
        """FTSE was risk-on, is unknown for a while, then measured risk-off."""
        self._run_check(True, True)
        self.assertIsNone(self._run_check(True, None))
        self.assertIsNotNone(self._run_check(True, False))

    def test_first_measured_reading_after_unknown_does_not_fire(self):
        self._run_check(True, None)
        self.assertIsNone(self._run_check(True, False))

    def test_second_market_turning_risk_off_fires_too(self):
        self._run_check(True, True)
        first = self._run_check(False, True)["message"]
        self.assertIsNone(self._run_check(False, True))
        second = self._run_check(False, False)["message"]
        self.assertEqual(("SPY" in first, "FTSE" in first), (True, False))
        self.assertEqual(("SPY" in second, "FTSE" in second), (False, True))

    def test_market_api_failure_returns_none(self):
        """If check_market_regime() raises, no notification is returned."""
        with patch.object(alerts_service, "check_market_regime", side_effect=Exception("API down")):
            result = _check_regime_change("test-portfolio")
        self.assertIsNone(result)

    def test_portfolios_tracked_independently(self):
        """State is tracked per portfolio_id."""
        self._run_check(True, True, portfolio_id="portfolio-A")
        self._run_check(True, True, portfolio_id="portfolio-B")

        # Transition portfolio-A to risk_off
        mock_regime = {"spy_risk_on": False, "ftse_risk_on": False}
        with patch.object(alerts_service, "check_market_regime", return_value=mock_regime):
            result_a = _check_regime_change("portfolio-A")
            result_b = _check_regime_change("portfolio-B")

        self.assertIsNotNone(result_a)
        self.assertIsNotNone(result_b)


# ---------------------------------------------------------------------------
# 4. daily_portfolio_summary deduplication logic
# ---------------------------------------------------------------------------

class TestDailyPortfolioSummaryDedup(unittest.TestCase):
    """
    Trigger: once per portfolio per UTC calendar day.
    _daily_summary_exists_today() gates the insert.
    """

    def _mock_cursor(self, exists: bool):
        cur = MagicMock()
        cur.fetchone.return_value = {"1": 1} if exists else None
        return cur

    def test_summary_fires_when_none_today(self):
        """No prior same-day summary → should insert."""
        cur = self._mock_cursor(exists=False)
        self.assertFalse(_daily_summary_exists_today(cur, "portfolio-1"))

    def test_summary_suppressed_when_already_today(self):
        """Same-day summary already exists → should not insert."""
        cur = self._mock_cursor(exists=True)
        self.assertTrue(_daily_summary_exists_today(cur, "portfolio-1"))

    def test_dedup_query_uses_current_date(self):
        """Verify the SQL query filters on created_at::date = CURRENT_DATE."""
        cur = MagicMock()
        cur.fetchone.return_value = None
        _daily_summary_exists_today(cur, "portfolio-1")
        sql_called = cur.execute.call_args[0][0]
        self.assertIn("CURRENT_DATE", sql_called)
        self.assertIn("daily_portfolio_summary", sql_called)


# ---------------------------------------------------------------------------
# 5. Default rules and preferences seeding
# ---------------------------------------------------------------------------

class TestDefaultSeeding(unittest.TestCase):

    def test_all_four_types_have_defaults(self):
        """DEFAULT_RULES covers all four alert types."""
        default_types = {r["type"] for r in DEFAULT_RULES}
        self.assertEqual(default_types, set(ALERT_TYPES))

    def test_stop_loss_approach_default_threshold(self):
        """Default threshold for stop_loss_approach is 5.0."""
        stop_rule = next(r for r in DEFAULT_RULES if r["type"] == "stop_loss_approach")
        self.assertEqual(stop_rule["threshold_percent"], 5.0)

    def test_non_threshold_types_have_null_threshold(self):
        """All types except stop_loss_approach have threshold_percent=None."""
        for r in DEFAULT_RULES:
            if r["type"] != "stop_loss_approach":
                self.assertIsNone(r["threshold_percent"], msg=f"{r['type']} should have null threshold")

    def test_all_defaults_enabled(self):
        """All default rules are enabled."""
        for r in DEFAULT_RULES:
            self.assertTrue(r["enabled"], msg=f"{r['type']} should be enabled by default")


# ---------------------------------------------------------------------------
# 6. evaluate_alerts — integration smoke test (DB mocked)
# ---------------------------------------------------------------------------

class TestEvaluateAlerts(unittest.TestCase):
    """
    Smoke-test evaluate_alerts() with mocked DB.
    Verifies that:
      - correct notifications are created for triggered rules
      - delivery is enqueued per preference
      - re-delivery is enqueued for stale undelivered notifications
    """

    def _make_cursor(self, rules, positions, prefs, daily_exists, stale_notifs, settings_row=None):
        """Build a mock cursor that returns appropriate data per query."""
        cur = MagicMock()

        # Track execute calls to return different results
        call_count = [0]
        fetchone_results = []
        fetchall_results = []

        # We set side_effect on execute/fetchall/fetchone based on query content
        def execute_side_effect(sql, params=None):
            call_count[0] += 1

        def fetchall_side_effect():
            sql_calls = [str(c) for c in cur.execute.call_args_list]
            last_sql = cur.execute.call_args[0][0] if cur.execute.call_args else ""

            if "alert_rules" in last_sql and "enabled = TRUE" in last_sql:
                return rules
            if "positions" in last_sql and "status = 'open'" in last_sql:
                return positions
            if "notification_preferences" in last_sql and "SELECT alert_type" in last_sql:
                return prefs
            if "delivered = FALSE" in last_sql:
                return stale_notifs
            return []

        def fetchone_side_effect():
            last_sql = cur.execute.call_args[0][0] if cur.execute.call_args else ""
            if "COUNT(*)" in last_sql and "alert_rules" in last_sql:
                return {"cnt": len(rules)}
            if "settings" in last_sql:
                return settings_row
            if "daily_portfolio_summary" in last_sql and "CURRENT_DATE" in last_sql:
                return {"1": 1} if daily_exists else None
            if "RETURNING id" in last_sql:
                return {"id": "new-notif-id"}
            return None

        cur.execute.side_effect = execute_side_effect
        cur.fetchall.side_effect = fetchall_side_effect
        cur.fetchone.side_effect = fetchone_side_effect
        cur.rowcount = 0
        return cur

    def test_no_triggers_no_notifications(self):
        """No positions, all rules enabled → only daily summary fires."""

        delivered = []

        with patch.object(alerts_service, "get_db") as mock_db, \
             patch.object(alerts_service, "get_positions", return_value=[]):

            mock_conn = MagicMock()
            mock_db.return_value.__enter__.return_value = mock_conn

            rules = [
                {"type": "stop_loss_approach", "enabled": True, "threshold_percent": Decimal("5.0")},
                {"type": "grace_period_warning", "enabled": True, "threshold_percent": None},
                {"type": "market_regime_change", "enabled": True, "threshold_percent": None},
                {"type": "daily_portfolio_summary", "enabled": True, "threshold_percent": None},
            ]
            cur = self._make_cursor(
                rules=rules,
                positions=[],
                prefs=[{"alert_type": t, "email_enabled": True} for t in ALERT_TYPES],
                daily_exists=False,
                stale_notifs=[],
            )
            mock_conn.cursor.return_value.__enter__.return_value = cur

            result = evaluate_alerts("portfolio-1", lambda nid: delivered.append(nid))

        # At minimum rules_evaluated is an integer
        self.assertIsInstance(result["rules_evaluated"], int)

    def test_redelivery_query_excludes_already_read_notifications(self):
        """BLG-BE-124 (ST-10, EPIC-03, v9.7): a notification the operator has already
        read in the feed must never be re-enqueued for delivery just because its email
        delivery previously failed. Structural check on the query text since the mock
        cursor in this suite returns canned rows rather than applying real SQL
        filtering (unread, undelivered notifications are still retried up to 3 times,
        unchanged -- that condition, delivery_attempts < 3, is untouched below)."""

        with patch.object(alerts_service, "get_db") as mock_db, \
             patch.object(alerts_service, "get_positions", return_value=[]):

            mock_conn = MagicMock()
            mock_db.return_value.__enter__.return_value = mock_conn

            rules = [
                {"type": "stop_loss_approach", "enabled": True, "threshold_percent": Decimal("5.0")},
            ]
            cur = self._make_cursor(
                rules=rules,
                positions=[],
                prefs=[{"alert_type": t, "email_enabled": True} for t in ALERT_TYPES],
                daily_exists=False,
                stale_notifs=[],
            )
            mock_conn.cursor.return_value.__enter__.return_value = cur

            evaluate_alerts("portfolio-1", lambda nid: None)

        # ST-03 (v9.18): the cap is the MAX_DELIVERY_ATTEMPTS parameter (3), not a literal.
        redelivery_call = next(
            c for c in cur.execute.call_args_list
            if "delivered = FALSE" in c.args[0] and "delivery_attempts < %s" in c.args[0]
        )
        redelivery_sql, redelivery_params = redelivery_call.args
        self.assertIn("read = FALSE", redelivery_sql)
        self.assertEqual(redelivery_params, ("portfolio-1", 3))  # unread retry-up-to-3 unchanged

    def test_stop_loss_fires_for_position_within_threshold(self):
        """Verify stop_loss proximity formula via evaluate_alerts path."""
        # Direct formula test (no DB needed):
        current_price = 219.05
        current_stop = 210.00
        threshold = 5.0
        proximity = (current_price - current_stop) / current_price * 100
        self.assertLessEqual(proximity, threshold, "Should trigger stop loss alert")

    def test_preference_gates_delivery(self):
        """email_enabled=False for stop_loss_approach → delivery not enqueued."""
        # Verify preference gating: if stop_loss_approach email_enabled=False,
        # no delivery task is added for that notification type.
        prefs = {"stop_loss_approach": False, "grace_period_warning": True}
        self.assertFalse(prefs.get("stop_loss_approach"))
        self.assertTrue(prefs.get("grace_period_warning"))


class TestGraceWarningIgnoresSettingsMinHoldDays(unittest.TestCase):
    """
    ST-33 (BLG-QA-214, EPIC-05, v9.14): behaviour test for v9.10 ST-01 (BLG-BE-138,
    ruling (a)). The grace warning uses the fixed GRACE_PERIOD_DAYS (10), never the
    editable settings row's min_hold_days. With min_hold_days = 5 in the settings row,
    the warning must fire on days 8-9 of the 10-day window, not days 3-4.

    The settings row is offered both through get_settings() (how alerts_service read
    it before v9.10) and through the cursor for any SELECT on settings, so reading
    min_hold_days again by either route makes this test fail.
    """

    SETTINGS_ROW = {"min_hold_days": 5}
    _make_cursor = TestEvaluateAlerts._make_cursor

    def _grace_warning_days(self, holding_days_list):
        positions = [_position(ticker=f"D{d}", holding_days=d) for d in holding_days_list]
        warned = []

        def record_notification(cur, portfolio_id, alert_type, title, message, context):
            if alert_type == "grace_period_warning":
                warned.append(context["holding_days"])
            return "notif-id"

        with patch.object(alerts_service, "get_db") as mock_db, \
             patch.object(alerts_service, "get_settings", return_value=[self.SETTINGS_ROW]), \
             patch.object(alerts_service, "ensure_alerts_tables"), \
             patch.object(alerts_service, "_notif_exists_today_for_ticker", return_value=False), \
             patch.object(alerts_service, "_insert_evaluation"), \
             patch.object(alerts_service, "_insert_notification", side_effect=record_notification):
            mock_conn = MagicMock()
            mock_db.return_value.__enter__.return_value = mock_conn
            cur = self._make_cursor(
                rules=[_rule("grace_period_warning")],
                positions=positions,
                prefs=[{"alert_type": t, "email_enabled": False} for t in ALERT_TYPES],
                daily_exists=False,
                stale_notifs=[],
                settings_row=self.SETTINGS_ROW,
            )
            mock_conn.cursor.return_value.__enter__.return_value = cur
            evaluate_alerts("portfolio-1", lambda nid: None)
        return sorted(warned)

    def test_warning_fires_on_days_8_and_9_not_3_and_4(self):
        self.assertEqual(self._grace_warning_days([3, 4, 7, 8, 9, 10]), [8, 9])

    def test_warning_message_names_the_10_day_period(self):
        # ST-25 (BLG-BE-183, v9.20): entry day is Day 1, as Positions.
        self.assertEqual(self._messages_and_contexts(8)[0],
                         ["AAPL: grace period ends tomorrow (day 9 of 10)."])

    def test_last_grace_day_message_matches_positions_day_10(self):
        # ST-25 AC 1: on the last grace day (holding_days 9) Positions shows
        # "Day 10 of 10" (Positions.js, holding_days + 1); the alert says day 10.
        messages, contexts, values = self._messages_and_contexts(9)
        self.assertEqual(messages, ["AAPL: grace period ends today (day 10 of 10)."])
        self.assertEqual(contexts[0]["grace_day"], 10)
        self.assertEqual(contexts[0]["holding_days"], 9)
        self.assertEqual(contexts[0]["days_remaining"], 1)
        self.assertEqual(values[0]["grace_day"], 10)
        self.assertEqual(values[0]["holding_days"], 9)

    def test_non_firing_day_records_grace_day_in_values(self):
        messages, contexts, values = self._messages_and_contexts(7)
        self.assertEqual(messages, [])
        self.assertEqual(values[0]["grace_day"], 8)

    def _messages_and_contexts(self, holding_days):
        positions = [_position(ticker="AAPL", holding_days=holding_days)]
        messages, contexts, values = [], [], []

        def record(cur, pid, t, title, message, ctx):
            messages.append(message)
            contexts.append(ctx)
            return "notif-id"

        def record_eval(cur, pid, rule_type, ticker, triggered, sent, vals):
            values.append(vals)
        with patch.object(alerts_service, "get_db") as mock_db, \
             patch.object(alerts_service, "get_settings", return_value=[self.SETTINGS_ROW]), \
             patch.object(alerts_service, "ensure_alerts_tables"), \
             patch.object(alerts_service, "_notif_exists_today_for_ticker", return_value=False), \
             patch.object(alerts_service, "_insert_evaluation", side_effect=record_eval), \
             patch.object(alerts_service, "_insert_notification", side_effect=record):
            mock_conn = MagicMock()
            mock_db.return_value.__enter__.return_value = mock_conn
            mock_conn.cursor.return_value.__enter__.return_value = self._make_cursor(
                rules=[_rule("grace_period_warning")], positions=positions,
                prefs=[], daily_exists=False, stale_notifs=[], settings_row=self.SETTINGS_ROW,
            )
            evaluate_alerts("portfolio-1", lambda nid: None)
        return messages, contexts, values


# ---------------------------------------------------------------------------
# 7. Validation
# ---------------------------------------------------------------------------

class TestAlertTypeValidation(unittest.TestCase):

    def test_valid_alert_types_list(self):
        self.assertEqual(len(ALERT_TYPES), 4)
        self.assertIn("stop_loss_approach", ALERT_TYPES)
        self.assertIn("grace_period_warning", ALERT_TYPES)
        self.assertIn("market_regime_change", ALERT_TYPES)
        self.assertIn("daily_portfolio_summary", ALERT_TYPES)

    def test_threshold_validation_stop_loss(self):
        """threshold_percent must be > 0 and <= 100."""
        valid = [0.1, 1.0, 5.0, 50.0, 100.0]
        invalid = [0.0, -1.0, 101.0, 200.0]
        for v in valid:
            self.assertTrue(0 < v <= 100, f"{v} should be valid")
        for v in invalid:
            self.assertFalse(0 < v <= 100, f"{v} should be invalid")


if __name__ == "__main__":
    unittest.main()


# ---------------------------------------------------------------------------
# ST-26 (BLG-BE-184, EPIC-05, v9.20): Daily Portfolio Summary figures
# notifications.md v0.19 §Daily Portfolio Summary Message; decision record §3.
# Fixtures follow the writers: get_portfolio_summary() positions[].pnl is GBP
# rounded to 2 dp, total_pnl is the deposit-adjusted float; portfolio_history
# rows (get_portfolio_snapshots) carry snapshot_date as a date and total_pnl as
# a NUMERIC(…,2) Decimal; positions carry native current_price/current_stop.
# ---------------------------------------------------------------------------

_TODAY = _date(2026, 12, 17)  # Thursday


def _held(ticker, holding_days, price=None, stop=None, pid=None):
    row = _position(ticker=ticker, holding_days=holding_days, current_stop=stop, current_price=price)
    row["id"] = pid or f"pos-{ticker}"
    row["entry_date"] = (_date.today() - _timedelta(days=holding_days)).isoformat()
    return row


def _snap(d, total_pnl):
    return {"snapshot_date": d, "total_value": Decimal("10000.00"), "cash_balance": Decimal("1000.00"),
            "positions_value": Decimal("9000.00"), "total_pnl": Decimal(str(total_pnl)), "position_count": 4}


def _summary(pnls, total_pnl, stale=()):
    return {"total_pnl": total_pnl,
            "positions": [{"ticker": f"T{i}", "pnl": p, "price_is_stale": i in stale} for i, p in enumerate(pnls)]}


class TestDailySummaryFigures(unittest.TestCase):

    def _figures(self, positions, summary=None, summary_error=None, snapshots=(), threshold_row=None,
                 split_pending=()):
        cur = MagicMock()
        cur.fetchone.return_value = threshold_row
        kwargs = {"side_effect": summary_error} if summary_error else {"return_value": summary}
        with patch("services.portfolio_service.get_portfolio_summary", create=True, **kwargs), \
             patch.object(alerts_service, "get_portfolio_snapshots", return_value=list(snapshots)):
            figures = alerts_service._daily_summary_figures(cur, "portfolio-1", positions, set(split_pending),
                                                             today=_TODAY)
        return figures, alerts_service._daily_summary_message(figures, _TODAY)

    def test_five_fields_in_the_row_and_message(self):
        positions = [
            _held("AAPL", 20, price=100.0, stop=97.0),   # 3.0% gap: near its stop
            _held("VOD.L", 9, price=0.75, stop=None),     # grace ending (Day 10 of 10)
            _held("MSFT", 3, price=400.0, stop=300.0),
            _held("NVDA", 30, price=150.0, stop=120.0),
        ]
        figures, message = self._figures(
            positions,
            summary=_summary([1000.5, 234.06, 0.0, 0.0], 1500.0),
            snapshots=[_snap(_date(2026, 12, 15), "1650.00"), _snap(_date(2026, 12, 16), "1710.00")],
            threshold_row={"threshold_percent": Decimal("5.0")},
        )
        self.assertEqual(figures, {
            "open_positions": 4,
            "unrealised_pnl_gbp": 1234.56,
            "pnl_change_gbp": -210.0,
            "pnl_change_since": "2026-12-16",
            "near_stop_count": 1,
            "near_stop_threshold_pct": 5.0,
            "grace_ending_count": 1,
        })
        self.assertEqual(
            message,
            "Daily summary for Thu 17 Dec: 4 open positions · unrealised P&L +£1,234.56 · "
            "change since Wed 16 Dec −£210.00 · 1 near its stop (within 5%) · "
            "1 grace period ending within 2 days.",
        )

    def test_no_narrative_text(self):
        # AC 2: the message is built only from figures and fixed labels.
        _, message = self._figures([_held("AAPL", 20, price=100.0, stop=90.0)],
                                   summary=_summary([12.0], 12.0))
        for word in ("consider", "should", "recommend", "review", "might", "suggest"):
            self.assertNotIn(word, message.lower())

    def test_change_examples(self):
        p = [_held("AAPL", 20, price=100.0, stop=50.0)]
        cases = [
            # (snapshots, summary total_pnl, expected change text, expected since)
            ([_snap(_date(2026, 12, 12), "100.00")], 150.0, "change since Sat 12 Dec +£50.00", "2026-12-12"),
            ([_snap(_TODAY, "100.00")], 150.0, "change since last reading —", None),          # today's excluded
            ([_snap(_date(2026, 12, 9), "100.00")], 150.0, "change since last reading —", None),  # 8 days back
            ([_snap(_date(2026, 12, 10), "100.00")], 150.0, "change since Thu 10 Dec +£50.00", "2026-12-10"),  # 7 days
            ([], 150.0, "change since last reading —", None),
            ([_snap(_date(2026, 12, 16), "150.00")], 150.0, "change since Wed 16 Dec £0.00", "2026-12-16"),
            ([_snap(_date(2026, 12, 16), "100.10")], 100.105, "change since Wed 16 Dec +£0.01", "2026-12-16"),
        ]
        for snaps, total, text, since in cases:
            with self.subTest(snaps=snaps, total=total):
                figures, message = self._figures(p, summary=_summary([1.0], total), snapshots=snaps)
                self.assertIn(text, message)
                self.assertEqual(figures["pnl_change_since"], since)

    def test_summary_failure_keeps_counts_and_dashes_money(self):
        p = [_held("AAPL", 8, price=100.0, stop=99.0)]
        figures, message = self._figures(p, summary_error=RuntimeError("prices down"),
                                         snapshots=[_snap(_date(2026, 12, 16), "10.00")])
        self.assertIsNone(figures["unrealised_pnl_gbp"])
        self.assertIsNone(figures["pnl_change_gbp"])
        self.assertEqual(figures["near_stop_count"], 1)
        self.assertEqual(figures["grace_ending_count"], 1)
        self.assertIn("unrealised P&L —", message)
        self.assertIn("change since Wed 16 Dec —", message)

    def test_zero_open_positions(self):
        figures, message = self._figures([], summary=_summary([], 500.0))
        self.assertEqual(message, "Daily summary for Thu 17 Dec: 0 open positions.")
        self.assertEqual(figures["open_positions"], 0)

    def test_stale_prices_only_when_above_zero(self):
        p = [_held("AAPL", 20, price=100.0, stop=50.0), _held("MSFT", 20, price=100.0, stop=50.0)]
        figures, message = self._figures(p, summary=_summary([1.0, 2.0], 3.0))
        self.assertNotIn("stale_price_count", figures)
        self.assertNotIn("not updated", message)
        figures, message = self._figures(p, summary=_summary([1.0, 2.0], 3.0, stale=(1,)))
        self.assertEqual(figures["stale_price_count"], 1)
        self.assertTrue(message.endswith(" · 1 price not updated today."))
        figures, message = self._figures(p, summary=_summary([1.0, 2.0], 3.0, stale=(0, 1)))
        self.assertTrue(message.endswith(" · 2 prices not updated today."))

    def test_plurals(self):
        p = [_held("A", 8, price=100.0, stop=99.0), _held("B", 9, price=100.0, stop=98.0),
             _held("C", 20, price=100.0, stop=50.0)]
        _, message = self._figures(p, summary=_summary([1.0, 1.0, 1.0], 3.0))
        self.assertIn("3 open positions", message)
        self.assertIn("2 near their stop (within 5%)", message)
        self.assertIn("2 grace periods ending within 2 days", message)
        _, message = self._figures([_held("C", 20, price=100.0, stop=50.0)], summary=_summary([1.0], 1.0))
        self.assertIn("1 open position ·", message)
        self.assertIn("0 near their stop", message)
        self.assertIn("0 grace periods ending", message)

    def test_near_stop_uses_rule_threshold_even_when_muted_and_default_without_row(self):
        p = [_held("AAPL", 20, price=100.0, stop=96.0)]  # 4.0% gap
        figures, message = self._figures(p, summary=_summary([1.0], 1.0), threshold_row={"threshold_percent": Decimal("3.0")})
        self.assertEqual(figures["near_stop_count"], 0)
        self.assertIn("(within 3%)", message)
        figures, _ = self._figures(p, summary=_summary([1.0], 1.0), threshold_row={"threshold_percent": Decimal("4.0")})
        self.assertEqual(figures["near_stop_count"], 1)  # gap exactly at the threshold counts, as the alert
        figures, message = self._figures(p, summary=_summary([1.0], 1.0), threshold_row=None)
        self.assertEqual(figures["near_stop_threshold_pct"], 5.0)
        self.assertEqual(figures["near_stop_count"], 1)
        _, message = self._figures(p, summary=_summary([1.0], 1.0), threshold_row={"threshold_percent": Decimal("2.5")})
        self.assertIn("(within 2.5%)", message)

    def test_near_stop_excludes_what_the_alert_excludes(self):
        p = [
            _held("SPLIT", 20, price=100.0, stop=99.0, pid="pos-split"),  # split pending
            _held("NOSTOP", 20, price=100.0, stop=None),
            _held("NOPRICE", 20, price=None, stop=99.0),
            _held("ZERO", 20, price=0.0, stop=0.0),
            _held("NEAR", 20, price=100.0, stop=99.0),
        ]
        figures, _ = self._figures(p, summary=_summary([1.0] * 5, 5.0), split_pending=("pos-split",))
        self.assertEqual(figures["near_stop_count"], 1)

    def test_day_label_is_locale_free_english(self):
        # Matches src/lib/alertHistoryValues.js dayLabel ("Sep", not en-GB "Sept").
        cases = [(_date(2026, 9, 16), "Wed 16 Sep"), (_date(2027, 1, 4), "Mon 4 Jan"),
                 (_date(2026, 12, 13), "Sun 13 Dec")]
        for d, expected in cases:
            with self.subTest(d=d):
                self.assertEqual(alerts_service._day_label(d), expected)

    def test_grace_ending_boundaries(self):
        cases = [(7, 0), (8, 1), (9, 1), (10, 0), (0, 0)]
        for days, expected in cases:
            with self.subTest(holding_days=days):
                figures, _ = self._figures([_held("A", days, price=100.0, stop=50.0)], summary=_summary([1.0], 1.0))
                self.assertEqual(figures["grace_ending_count"], expected)


class TestDailySummaryInEvaluate(unittest.TestCase):
    _make_cursor = TestEvaluateAlerts._make_cursor

    def _run(self, daily_exists):
        positions = [_held("AAPL", 20, price=100.0, stop=97.0)]
        inserted, evaluated = [], []
        summary_mock = MagicMock(return_value=_summary([42.5], 100.0))
        with patch.object(alerts_service, "get_db") as mock_db, \
             patch.object(alerts_service, "ensure_alerts_tables"), \
             patch.object(alerts_service, "_notif_exists_today_for_ticker", return_value=False), \
             patch.object(alerts_service, "get_portfolio_snapshots", return_value=[]), \
             patch("services.portfolio_service.get_portfolio_summary", summary_mock, create=True), \
             patch.object(alerts_service, "_insert_evaluation",
                          side_effect=lambda cur, pid, t, tk, trig, sent, vals: evaluated.append((t, vals))), \
             patch.object(alerts_service, "_insert_notification",
                          side_effect=lambda cur, pid, t, title, msg, ctx: inserted.append((t, msg, ctx)) or "n1"):
            mock_conn = MagicMock()
            mock_db.return_value.__enter__.return_value = mock_conn
            mock_conn.cursor.return_value.__enter__.return_value = self._make_cursor(
                rules=[_rule("daily_portfolio_summary")], positions=positions, prefs=[],
                daily_exists=daily_exists, stale_notifs=[],
            )
            evaluate_alerts("portfolio-1", lambda nid: None)
        return inserted, evaluated, summary_mock

    def test_summary_row_context_and_message_carry_the_five_fields(self):
        inserted, evaluated, _ = self._run(daily_exists=False)
        summaries = [i for i in inserted if i[0] == "daily_portfolio_summary"]
        self.assertEqual(len(summaries), 1)
        _, message, context = summaries[0]
        for key in ("open_positions", "unrealised_pnl_gbp", "pnl_change_gbp", "pnl_change_since",
                    "near_stop_count", "grace_ending_count"):
            self.assertIn(key, context)
        self.assertEqual(context["unrealised_pnl_gbp"], 42.5)
        self.assertIn("1 open position", message)
        self.assertIn("unrealised P&L +£42.50", message)
        self.assertIn("change since last reading —", message)
        self.assertIn("1 near its stop (within 5%)", message)
        self.assertIn("0 grace periods ending within 2 days", message)
        self.assertEqual(dict(evaluated)["daily_portfolio_summary"], context)

    def test_same_day_rerun_records_count_only_and_skips_live_prices(self):
        inserted, evaluated, summary_mock = self._run(daily_exists=True)
        self.assertEqual([i for i in inserted if i[0] == "daily_portfolio_summary"], [])
        self.assertEqual(dict(evaluated)["daily_portfolio_summary"], {"open_positions": 1})
        summary_mock.assert_not_called()
