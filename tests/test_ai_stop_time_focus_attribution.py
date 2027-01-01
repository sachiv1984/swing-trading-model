"""
ST-16 (BLG-AI-18), EPIC-03, v9.13 — the stop-time check attributes a chat
stop citation to the focused ticker, and case-normalises action tickers.

AI Compliance & Governance Officer ruling ESC-EXEC-20261027-01 (B), extending
ESC-EXEC-20261013-01: ai_chat() passes context.ticker as the focus ticker. A
stop sentence that names no held ticker is attributed to the focus ticker,
only when that ticker is an open position; a sentence naming a held ticker is
attributed only to the tickers it names. The warning line carries
attribution=focus. compliance_check_result values are unchanged. Model call
mocked.
"""
import logging
import sys
from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

import pytest

from services.ai_service import _missing_stop_time_notes

_POSITIONS = [
    {"ticker": "NVDA", "market": "US", "current_price": 470.0, "current_stop": 450.0,
     "pnl": 40.0, "risk_off_exit": False,
     "stop_calculated_at": datetime(2026, 10, 12, 21, 5, tzinfo=timezone.utc)},
    {"ticker": "VOD.L", "market": "UK", "current_price": 70.0, "current_stop": 66.0,
     "pnl": 5.0, "holding_days": 14, "risk_off_exit": False, "stop_calculated_at": None},
]
_MU = {"ticker": "MU", "market": "US", "current_price": 100.0, "current_stop": 95.0, "pnl": 1.0,
       "risk_off_exit": False, "stop_calculated_at": datetime(2026, 10, 20, 21, 5, tzinfo=timezone.utc)}
NVDA_NOTE = "NVDA stop last recalculated 2026-10-12 21:05 UTC."
MU_NOTE = "MU stop last recalculated 2026-10-20 21:05 UTC."
VOD_NOTE = "VOD.L stop not recalculated since entry."


def _texts(result):
    """(note texts, outcome) of a stop-time check; every note is a stop_time note."""
    notes, outcome = result
    assert all(n["kind"] == "stop_time" for n in notes)
    return [n["text"] for n in notes], outcome


def _check(text, focus=None, own=None, endpoint="POST /ai/chat"):
    return _texts(_missing_stop_time_notes(text, _POSITIONS, endpoint, "response", "v1.2",
                                           own_ticker=own, focus_ticker=focus))


class TestFocusAttribution:
    def test_focused_reply_without_ticker_gets_note(self, caplog):
        text = "Your stop is at £450."
        with caplog.at_level(logging.WARNING):
            assert _check(text, focus="NVDA") == ([NVDA_NOTE], "appended")
        assert any("ticker=NVDA action=appended prompt_version=v1.2 attribution=focus" in r.getMessage()
                   for r in caplog.records)

    def test_without_focus_still_unattributed(self):
        text = "Your stop is at £450."
        assert _check(text) == ([], "unattributed")

    def test_focus_not_held_stays_unattributed(self):
        text = "Your stop is at £450."
        assert _check(text, focus="AAPL") == ([], "unattributed")

    def test_sentence_naming_another_holding_not_given_to_focus(self, caplog):
        text = "VOD.L is below its stop."
        with caplog.at_level(logging.WARNING):
            assert _check(text, focus="NVDA") == ([VOD_NOTE], "appended")
        assert not any("attribution=focus" in r.getMessage() for r in caplog.records)

    def test_sentence_naming_a_ticker_not_held_not_given_to_focus(self, caplog):
        # ST-17 (BLG-AI-22, EPIC-03, v9.14; ruling ESC-EXEC-20261030-03): with
        # focus MU (held), a sentence about TSLA (not held) gets no MU note.
        positions = _POSITIONS + [{"ticker": "MU", "market": "US", "current_price": 100.0,
                                   "current_stop": 95.0, "pnl": 1.0, "risk_off_exit": False,
                                   "stop_calculated_at": datetime(2026, 10, 20, 21, 5, tzinfo=timezone.utc)}]
        text = "TSLA's stop was hit last week."
        with caplog.at_level(logging.WARNING):
            out, outcome = _texts(_missing_stop_time_notes(text, positions, "POST /ai/chat", "response", "v1.2",
                                                           focus_ticker="MU"))
        assert (out, outcome) == ([], "unattributed")
        assert "attribution=focus" not in caplog.text

    def test_non_ticker_words_do_not_block_focus(self):
        out, outcome = _check("Your stop is above the MA and ATR stays OK.", focus="NVDA")
        assert (out, outcome) == ([NVDA_NOTE], "appended")

    @pytest.mark.parametrize("text", [
        "Your stop was hit at 3 PM.",
        "Your stop moved up EOD.",
        "Your stop is fine, IMO.",
        "Your stop held after Q3 earnings.",
        "The stop is near the VIX spike level.",
    ])
    def test_time_and_chat_words_do_not_block_focus(self, text):
        # ST-26 (BLG-AI-25, EPIC-04, v9.15): the five sentences in BLG-AI-25's
        # Problem, with focus MU held, get the MU note (v9.13 behaviour).
        positions = _POSITIONS + [_MU]
        out, outcome = _texts(_missing_stop_time_notes(text, positions, "POST /ai/chat", "response", "v1.2",
                                                       focus_ticker="MU"))
        assert (out, outcome) == ([MU_NOTE], "appended")

    def test_focus_named_by_itself_still_attributed(self):
        assert _check("NVDA: stop at £450.", focus="NVDA")[1] == "appended"

    def test_focus_suffix_folded(self):
        text = "Your stop has not moved."
        assert _check(text, focus="VOD") == ([VOD_NOTE], "appended")

    def test_focused_reply_with_time_passes(self):
        text = "Your stop, last recalculated 2026-10-12, is at £450."
        assert _check(text, focus="NVDA") == ([], None)


class TestActionTickerCase:
    def test_lower_case_held_action_ticker_gets_note(self):
        text = "Price is through the stop."
        out = _texts(_missing_stop_time_notes(text, _POSITIONS, "POST /ai/daily-briefing",
                                              "actions[0].description", "v1.3", own_ticker="nvda"))
        assert out == ([NVDA_NOTE], "appended")

    def test_action_focus_rule_not_applied(self):
        # Briefing actions keep their own_ticker behaviour only (ruling condition 4).
        text = "VOD.L is below its stop."
        out = _texts(_missing_stop_time_notes(text, _POSITIONS, "POST /ai/daily-briefing",
                                              "actions[0].description", "v1.3", own_ticker="NVDA"))
        assert out[1] == "appended" and NVDA_NOTE in out[0] and VOD_NOTE in out[0]


@pytest.fixture
def db(database_stub):
    sys.modules["database"] = database_stub
    database_stub.get_portfolio.return_value = {"id": "p-001", "cash": 5000, "initial_cash": 10000}
    database_stub.get_positions.return_value = [dict(p) for p in _POSITIONS]
    database_stub.get_signals.return_value = []
    database_stub.create_claude_audit_entry.reset_mock()
    return database_stub


def _chat(question, context, text):
    from services import ai_service
    resp = MagicMock()
    resp.content = [MagicMock(text=text)]
    resp.usage = MagicMock(input_tokens=1, output_tokens=1)
    with patch.object(ai_service, "_create_message", return_value=resp), \
         patch.object(ai_service, "sample_ai_output") as sample, \
         patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}):
        return ai_service.ai_chat(question, context), sample


def test_chat_focused_on_position_gets_note_and_raw_text_sampled(db):
    raw = "Your stop is at £450."
    result, sample = _chat("Where is my stop?", {"ticker": "NVDA"}, raw)
    assert result["response"] == raw
    assert result["response_notes"] == [{"kind": "stop_time", "text": NVDA_NOTE}]
    assert sample.call_args.args[1] == raw
    assert db.create_claude_audit_entry.call_args.kwargs["compliance_check_result"] == "stop_time_missing_appended"


def test_chat_without_context_unchanged(db):
    raw = "Your stop is at £450."
    result, _ = _chat("Where is my stop?", None, raw)
    assert result["response"] == raw
    assert db.create_claude_audit_entry.call_args.kwargs["compliance_check_result"] == "stop_time_missing_unattributed"
