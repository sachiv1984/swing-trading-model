"""
ST-32 (BLG-BE-231, EPIC-05, v9.19): the "split to confirm" notice.

Design: docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md §3.1–§3.2
(and the post-gate addendum: written inside detect_position_splits(), once per split).
Specs: notifications.md §Split to Confirm Row; alerts_endpoints.md (alert_type
split_to_confirm); data_model.md DS-45.

Slice AC 1: a newly detected split writes exactly one notification naming the ticker,
ratio and date. Date format: '14 Dec 2026' (Head of UX & Design ruling 2026-12-14).

No database or network: all I/O is mocked. The SQL is asserted structurally here; the
ON CONFLICT against the partial expression index runs on real Postgres in
tests/test_split_to_confirm_notice_postgres.py.
"""

import importlib.util as _ilu
import json
import sys
import types
from datetime import date, timedelta
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

BACKEND = Path(__file__).parent.parent / "backend"
sys.path.insert(0, str(BACKEND))

import services.split_service as split_service  # noqa: E402

_config_stub = types.ModuleType("config")
_config_stub.DEFAULT_MIN_HOLD_DAYS = 10
_config_stub.TELEGRAM_BOT_TOKEN = ""
_config_stub.TELEGRAM_CHAT_ID = ""
_pricing_stub = types.ModuleType("utils.pricing")
_pricing_stub.check_market_regime = MagicMock()
_pricing_stub.get_current_price = MagicMock()
from tests._scoped_utils_stubs import scoped_stub_modules, stub_utils_package  # noqa: E402
_utils_stub = stub_utils_package(pricing=_pricing_stub)

_spec = _ilu.spec_from_file_location("alerts_service_st32", BACKEND / "services" / "alerts_service.py")
alerts_service = _ilu.module_from_spec(_spec)
with scoped_stub_modules({"config": _config_stub, "utils": _utils_stub, "utils.pricing": _pricing_stub}):
    _spec.loader.exec_module(alerts_service)

PORTFOLIO = "portfolio-1"
POSITION = {"id": "pos-aapl", "portfolio_id": PORTFOLIO, "ticker": "AAPL", "market": "US", "status": "open"}


def _db(pref_row, insert_row):
    """get_db() context whose cursor returns the preference row, then the INSERT ... RETURNING row."""
    cur = MagicMock()
    cur.fetchone.side_effect = [pref_row, insert_row]
    conn = MagicMock()
    conn.cursor.return_value.__enter__.return_value = cur
    ctx = MagicMock()
    ctx.__enter__.return_value = conn
    return ctx, cur


def _record(pref_row=None, insert_row=None, position=POSITION, ratio="2:1", effective="2026-12-14"):
    insert_row = {"id": "notif-1"} if insert_row is None else insert_row
    ctx, cur = _db(pref_row, insert_row if insert_row != "conflict" else None)
    start = MagicMock()
    with patch.object(alerts_service, "get_db", return_value=ctx):
        out = alerts_service.record_split_notification(position, ratio, effective, start_delivery=start)
    insert = [c for c in cur.execute.call_args_list if "INSERT INTO notifications" in c.args[0]]
    return out, start, insert


class TestNoticeText:
    @pytest.mark.parametrize("given,expected", [
        ("2026-12-14", "14 Dec 2026"),
        (date(2026, 1, 5), "5 Jan 2026"),        # no leading zero, as Positions (d MMM yyyy)
        ("2026-02-28T00:00:00", "28 Feb 2026"),  # a timestamp string is read by its date
        ("not a date", "not a date"),
        (None, "None"),
    ])
    def test_date_label(self, given, expected):
        assert alerts_service.split_date_label(given) == expected

    def test_title_and_message_name_ticker_ratio_and_date(self):
        title, message = alerts_service.split_notice_text("AAPL", "2:1", "2026-12-14")
        assert title == "Split to confirm — AAPL"
        assert message == ("AAPL: a 2:1 split effective 14 Dec 2026 was detected. "
                           "The stop is paused until the split is confirmed on Positions.")

    def test_reverse_split_label(self):
        _, message = alerts_service.split_notice_text("VOD.L", "1:10", "2026-12-14")
        assert "a 1:10 split effective 14 Dec 2026" in message

    def test_copy_recommends_no_action(self):
        # §13.1/§13.2: states the split and the paused stop; no advice verbs.
        _, message = alerts_service.split_notice_text("AAPL", "2:1", "2026-12-14")
        for word in ("should", "consider", "recommend", "sell", "exit", "buy", "hold"):
            assert word not in message.lower()


class TestRecordSplitNotification:
    def test_writes_one_row_with_title_message_and_context(self):
        out, _, insert = _record()
        assert out == "notif-1"
        assert len(insert) == 1
        sql, params = insert[0].args
        assert "VALUES (%s, 'split_to_confirm'" in sql
        assert "ON CONFLICT ((context->>'position_id'), (context->>'effective_date'))" in sql
        assert "WHERE alert_type = 'split_to_confirm'" in sql
        assert "DO NOTHING" in sql and "RETURNING id" in sql
        portfolio, title, message, context, delivered, error = params
        assert portfolio == PORTFOLIO
        assert title == "Split to confirm — AAPL"
        assert "AAPL: a 2:1 split effective 14 Dec 2026 was detected." in message
        assert json.loads(context) == {"position_id": "pos-aapl", "ticker": "AAPL",
                                       "ratio_label": "2:1", "effective_date": "2026-12-14"}
        assert (delivered, error) == (False, None)

    def test_no_preference_row_means_telegram_on_by_default_and_delivery_starts(self):
        out, start, insert = _record(pref_row=None)
        start.assert_called_once_with("notif-1")
        assert insert[0].args[1][4] is False  # pending delivery

    def test_preference_on_starts_delivery(self):
        _, start, _ = _record(pref_row={"email_enabled": True})
        start.assert_called_once_with("notif-1")

    def test_preference_off_writes_the_row_settled_and_sends_nothing(self):
        # Settled like reflection_reminder: the re-delivery loop selects delivered = FALSE
        # only, so turning the preference On later does not send old notices.
        _, start, insert = _record(pref_row={"email_enabled": False})
        start.assert_not_called()
        params = insert[0].args[1]
        assert params[4] is True
        assert params[5] == alerts_service.DELIVERY_ERROR_DISABLED

    def test_existing_notice_for_the_split_is_a_silent_no_op(self):
        out, start, _ = _record(insert_row="conflict")
        assert out is None
        start.assert_not_called()

    def test_effective_date_as_a_date_is_stored_as_iso(self):
        _, _, insert = _record(effective=date(2026, 12, 14))
        assert json.loads(insert[0].args[1][3])["effective_date"] == "2026-12-14"

    def test_portfolio_falls_back_to_the_current_portfolio(self):
        pos = {k: v for k, v in POSITION.items() if k != "portfolio_id"}
        with patch.object(alerts_service, "get_portfolio", return_value={"id": "portfolio-9"}):
            _, _, insert = _record(position=pos)
        assert insert[0].args[1][0] == "portfolio-9"

    def test_no_portfolio_raises_for_the_caller_to_log(self):
        pos = {k: v for k, v in POSITION.items() if k != "portfolio_id"}
        with patch.object(alerts_service, "get_portfolio", return_value=None):
            with pytest.raises(ValueError):
                alerts_service.record_split_notification(pos, "2:1", "2026-12-14", start_delivery=MagicMock())

    def test_default_delivery_runs_on_a_daemon_thread(self):
        with patch("threading.Thread") as thread:
            alerts_service._start_delivery("notif-1")
        thread.assert_called_once_with(target=alerts_service.deliver_notification, args=("notif-1",), daemon=True)
        thread.return_value.start.assert_called_once()


# ---------------------------------------------------------------------------
# Written where the split is recorded (addendum): once per new pending split
# ---------------------------------------------------------------------------

DAY_D = date.today()


def _open(pid, ticker, **kw):
    base = {"id": pid, "portfolio_id": PORTFOLIO, "ticker": ticker, "market": "US", "status": "open",
            "entry_date": DAY_D - timedelta(days=30), "split_adjustments": [], "split_pending": None}
    base.update(kw)
    return base


class TestDetectionWritesTheNotice:
    def _run(self, positions, history, created=True):
        create = MagicMock(return_value=created) if not callable(created) else MagicMock(side_effect=created)
        notify = MagicMock()
        with patch.object(split_service, "get_portfolio", return_value={"id": PORTFOLIO}), \
             patch.object(split_service, "get_positions", return_value=positions), \
             patch.object(split_service, "get_split_history", side_effect=history), \
             patch.object(split_service, "create_pending_split_adjustment", create), \
             patch.object(split_service, "_notify_split", notify):
            return split_service.detect_position_splits(), notify

    def test_a_new_split_writes_exactly_one_notice_with_ticker_ratio_and_date(self):
        pos = _open("pos-aapl", "AAPL")
        summary, notify = self._run([pos], lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}])
        notify.assert_called_once_with(pos, "2:1", DAY_D)
        assert summary["detected"] == 1

    def test_no_notice_when_the_row_already_existed(self):
        # create_pending_split_adjustment() returns False on ON CONFLICT DO NOTHING: a second
        # path (e.g. analyze after the nightly run) records nothing and writes no notice.
        _, notify = self._run([_open("pos-aapl", "AAPL")],
                              lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}], created=False)
        notify.assert_not_called()

    def test_no_notice_for_a_split_already_known_on_the_position(self):
        # A page-load path (positions passed in): the known split is not recorded again and
        # no notice is written. The nightly catch-up is covered by TestNightlyCatchUp.
        pos = _open("pos-aapl", "AAPL", split_pending={"effective_date": str(DAY_D), "ratio": 2.0})
        create, notify = MagicMock(return_value=True), MagicMock()
        with patch.object(split_service, "get_split_history",
                          side_effect=lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}]), \
             patch.object(split_service, "create_pending_split_adjustment", create), \
             patch.object(split_service, "_notify_split", notify):
            split_service.detect_position_splits(positions=[pos])
        create.assert_not_called()
        notify.assert_not_called()

    def test_no_notice_on_a_provider_failure(self):
        summary, notify = self._run([_open("pos-aapl", "AAPL")], lambda t, m, s: None)
        notify.assert_not_called()
        assert summary["failed"] == ["AAPL"]

    def test_two_positions_two_notices(self):
        a, n = _open("pos-aapl", "AAPL"), _open("pos-nvda", "NVDA")
        _, notify = self._run([a, n], lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0 if t == "AAPL" else 10.0}])
        assert [c.args for c in notify.call_args_list] == [(a, "2:1", DAY_D), (n, "10:1", DAY_D)]

    def test_closed_position_gets_no_notice(self):
        _, notify = self._run([_open("pos-aapl", "AAPL", status="closed")],
                              lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}])
        notify.assert_not_called()


class TestNightlyCatchUp:
    """Pre-commit review findings (2026-12-14): a split pending before v9.19, or one whose
    first notice write failed, gets its notice from the next nightly run."""

    def _nightly(self, positions, history, notify_result=True):
        notify = MagicMock(return_value=notify_result)
        with patch.object(split_service, "get_portfolio", return_value={"id": PORTFOLIO}), \
             patch.object(split_service, "get_positions", return_value=positions), \
             patch.object(split_service, "get_split_history", side_effect=history), \
             patch.object(split_service, "create_pending_split_adjustment", MagicMock(return_value=True)), \
             patch.object(split_service, "_notify_split", notify):
            return split_service.detect_position_splits(), notify

    def test_an_already_pending_split_gets_its_notice(self):
        pending = {"ratio": 2.0, "effective_date": "2026-12-12"}  # DB row shape: no ratio_label
        pos = _open("pos-aapl", "AAPL", split_pending=pending)
        summary, notify = self._nightly([pos], lambda t, m, s: [{"effective_date": date(2026, 12, 12), "ratio": 2.0}])
        notify.assert_called_once_with(pos, "2:1", "2026-12-12")
        assert summary["notices_caught_up"] == 1 and summary["detected"] == 0

    def test_a_notice_that_exists_counts_nothing(self):
        pos = _open("pos-aapl", "AAPL", split_pending={"ratio": 2.0, "ratio_label": "2:1", "effective_date": "2026-12-12"})
        summary, notify = self._nightly([pos], lambda t, m, s: [], notify_result=False)
        notify.assert_called_once()
        assert summary["notices_caught_up"] == 0

    def test_a_new_split_is_notified_once_not_again_by_the_catch_up(self):
        pos = _open("pos-aapl", "AAPL")
        summary, notify = self._nightly([pos], lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}])
        notify.assert_called_once_with(pos, "2:1", DAY_D)
        assert summary["notices_caught_up"] == 0

    def test_no_pending_no_closed_no_unreadable_ratio(self):
        rows = [_open("pos-a", "AAA"),
                _open("pos-b", "BBB", status="closed", split_pending={"ratio": 2.0, "effective_date": "2026-12-12"}),
                _open("pos-c", "CCC", split_pending={"ratio": None, "effective_date": "2026-12-12"})]
        summary, notify = self._nightly(rows, lambda t, m, s: [])
        notify.assert_not_called()
        assert summary["notices_caught_up"] == 0

    def test_page_load_paths_do_not_catch_up(self):
        # analyze, alerts and risk-off pass their positions: no catch-up writes on those paths.
        pos = _open("pos-aapl", "AAPL", split_pending={"ratio": 2.0, "effective_date": "2026-12-12"})
        notify = MagicMock()
        with patch.object(split_service, "get_split_history", side_effect=lambda t, m, s: []), \
             patch.object(split_service, "_notify_split", notify):
            summary = split_service.detect_position_splits(positions=[pos])
        notify.assert_not_called()
        assert "notices_caught_up" not in summary


class TestNotifyNeverUndoesTheSplit:
    def _with_recorder(self, recorder):
        stub = types.ModuleType("services.alerts_service")
        stub.record_split_notification = recorder
        return patch.dict(sys.modules, {"services.alerts_service": stub})

    def test_a_failed_write_is_logged_and_swallowed(self):
        with self._with_recorder(MagicMock(side_effect=RuntimeError("db down"))), \
             patch.object(split_service.logger, "warning") as warn:
            split_service._notify_split(_open("pos-aapl", "AAPL"), "2:1", DAY_D)
        warn.assert_called_once()

    def test_detection_still_reports_the_split_when_the_notice_fails(self):
        create = MagicMock(return_value=True)
        with self._with_recorder(MagicMock(side_effect=RuntimeError("db down"))), \
             patch.object(split_service, "get_portfolio", return_value={"id": PORTFOLIO}), \
             patch.object(split_service, "get_positions", return_value=[_open("pos-aapl", "AAPL")]), \
             patch.object(split_service, "get_split_history",
                          side_effect=lambda t, m, s: [{"effective_date": DAY_D, "ratio": 2.0}]), \
             patch.object(split_service, "create_pending_split_adjustment", create):
            summary = split_service.detect_position_splits()
        assert summary["detected"] == 1 and summary["failed"] == []

    def test_passes_position_ratio_and_date_to_the_recorder(self):
        recorder = MagicMock(return_value="notif-1")
        pos = _open("pos-aapl", "AAPL")
        with self._with_recorder(recorder):
            assert split_service._notify_split(pos, "2:1", DAY_D) is True
        recorder.assert_called_once_with(pos, "2:1", DAY_D)

    def test_reports_false_when_the_notice_already_existed_or_failed(self):
        pos = _open("pos-aapl", "AAPL")
        with self._with_recorder(MagicMock(return_value=None)):
            assert split_service._notify_split(pos, "2:1", DAY_D) is False
        with self._with_recorder(MagicMock(side_effect=RuntimeError("db down"))):
            assert split_service._notify_split(pos, "2:1", DAY_D) is False


# ---------------------------------------------------------------------------
# Preference model and migration (DS-45)
# ---------------------------------------------------------------------------

class TestPreferenceModel:
    def test_is_a_preference_type_not_a_rule_type(self):
        assert "split_to_confirm" not in alerts_service.ALERT_TYPES
        assert "split_to_confirm" in alerts_service.PREFERENCE_TYPES

    def test_defaults_on_unlike_reflection_reminder(self):
        assert alerts_service.PREFERENCE_DEFAULTS["split_to_confirm"] is True
        assert alerts_service.PREFERENCE_DEFAULTS["reflection_reminder"] is False

    def test_seed_inserts_it_on(self):
        cur = MagicMock()
        alerts_service._seed_preferences(PORTFOLIO, cur)
        seeded = {c.args[1][1]: c.args[1][2] for c in cur.execute.call_args_list}
        assert seeded["split_to_confirm"] is True

    def test_update_preferences_accepts_it(self):
        ctx, cur = _db(None, None)
        cur.fetchall.return_value = []
        with patch.object(alerts_service, "get_db", return_value=ctx):
            alerts_service.update_preferences(PORTFOLIO, {"split_to_confirm": {"email_enabled": False}})
        assert any(c.args[1] == (PORTFOLIO, "split_to_confirm", False)
                   for c in cur.execute.call_args_list if len(c.args) > 1)

    def test_email_label(self):
        _, html = alerts_service._build_email({"alert_type": "split_to_confirm", "title": "t",
                                               "message": "m", "created_at": "2026-12-14"})
        assert "Split to Confirm" in html


class TestMigration:
    def _run(self, notif_def, pref_checks):
        cur = MagicMock()
        cur.fetchone.return_value = {"def": notif_def}
        cur.fetchall.return_value = pref_checks
        conn = MagicMock()
        conn.cursor.return_value.__enter__.return_value = cur
        ctx = MagicMock()
        ctx.__enter__.return_value = conn
        with patch.object(alerts_service, "get_db", return_value=ctx):
            alerts_service._create_alerts_tables()
        return [c.args[0] for c in cur.execute.call_args_list]

    V96_NOTIF = "CHECK (alert_type IN ('custom_price_alert', 'reflection_reminder'))"
    V96_PREF = {"conname": "notification_preferences_alert_type_check",
                "def": "CHECK (alert_type IN ('stop_loss_approach', 'reflection_reminder'))"}
    NEW_NOTIF = "CHECK (alert_type IN ('custom_price_alert', 'reflection_reminder', 'split_to_confirm'))"
    NEW_PREF = {"conname": "notification_preferences_alert_type_check",
                "def": "CHECK (alert_type IN ('reflection_reminder', 'split_to_confirm'))"}

    def test_a_v96_database_gains_the_type_in_both_checks(self):
        sql = self._run(self.V96_NOTIF, [self.V96_PREF])
        notif_add = [q for q in sql if "ADD CONSTRAINT notifications_alert_type_check" in q]
        pref_add = [q for q in sql if "ADD CONSTRAINT notification_preferences_alert_type_check" in q]
        assert len(notif_add) == 1 and len(pref_add) == 1
        for q in notif_add + pref_add:
            assert "'split_to_confirm'" in q and "'reflection_reminder'" in q
        assert "'custom_price_alert'" in notif_add[0]

    def test_an_extended_database_is_left_alone(self):
        sql = self._run(self.NEW_NOTIF, [self.NEW_PREF])
        assert not any("DROP CONSTRAINT" in q for q in sql)

    def test_one_notice_per_position_and_split_date_index(self):
        sql = self._run(self.NEW_NOTIF, [self.NEW_PREF])
        idx = [q for q in sql if "uq_notifications_split_to_confirm" in q]
        assert len(idx) == 1
        assert "CREATE UNIQUE INDEX IF NOT EXISTS" in idx[0]
        assert "((context->>'position_id'), (context->>'effective_date'))" in idx[0]
        assert "WHERE alert_type = 'split_to_confirm'" in idx[0]
