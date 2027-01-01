"""
ST-08 (BLG-BE-141, EPIC-01, v9.11) — AI briefing and chat state when a
quoted stop was last recalculated.

The per-position context sent to the model carries each stop's
`stop_calculated_at` (DS-22), and both system prompts tell the model to
state that time whenever it mentions a stop or a stop breach. Fixture tests
with the model call mocked: the prompt the model receives contains the
time next to the stop, and the instruction.
"""
import sys
from datetime import date, datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

_POSITIONS = [
    {"ticker": "MU", "market": "US", "current_price": 100.0, "current_stop": 95.0, "pnl_pct": 4.0,
     "pnl": 40.0, "holding_days": 14, "risk_off_exit": False,
     "stop_calculated_at": datetime(2026, 10, 7, 21, 5, tzinfo=timezone.utc)},
    {"ticker": "WDC", "market": "US", "current_price": 50.0, "current_stop": 51.0, "pnl_pct": -2.0,
     "pnl": -20.0, "holding_days": 3, "risk_off_exit": False, "stop_calculated_at": None},
]


@pytest.fixture
def _db(database_stub):
    sys.modules["database"] = database_stub
    database_stub.get_portfolio.return_value = {"id": "p-001", "cash": 5000, "initial_cash": 10000}
    database_stub.get_positions.return_value = [dict(p) for p in _POSITIONS]
    database_stub.get_signals.return_value = []
    return database_stub


def _capture(func, *args, body='{"summary": "x", "actions": []}'):
    from services import ai_service
    captured = {}

    def fake_create(api_key, **kw):
        captured.update(kw)
        resp = MagicMock()
        resp.content = [MagicMock(text=body)]
        resp.usage = MagicMock(input_tokens=1, output_tokens=1)
        return resp

    with patch.object(ai_service, "_create_message", side_effect=fake_create), \
         patch.object(ai_service, "_get_regime_data", return_value=None), \
         patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}):
        getattr(ai_service, func)(*args)
    return captured


def test_briefing_context_carries_stop_recalculation_time(_db):
    sent = _capture("generate_daily_briefing")
    context = sent["messages"][0]["content"]
    assert "trailing stop $95.00 (stop last recalculated 2026-10-07 21:05 UTC)" in context
    # The breach line for WDC (price below stop, in grace) still carries the time.
    assert "trailing stop $51.00 (initial stop, held during the grace period (Day 4 of 10))" in context
    assert "state when that stop was last recalculated" in sent["system"]


def test_chat_context_carries_stop_recalculation_time(_db):
    sent = _capture("ai_chat", "Where is my MU stop?", body="ok")
    assert "stop $95.00 (stop last recalculated 2026-10-07 21:05 UTC)" in sent["system"]
    assert "stop $51.00 (initial stop, held during the grace period (Day 4 of 10))" in sent["system"]
    assert "state when that stop was last recalculated" in sent["system"]


def test_iso_string_timestamp_is_formatted():
    from services.ai_service import _stop_recalculated_label
    assert _stop_recalculated_label({"stop_calculated_at": "2026-10-07T21:05:00Z"}) == \
        "stop last recalculated 2026-10-07 21:05 UTC"


@pytest.mark.parametrize("ts", [
    datetime(2026, 10, 12, 9, 0, tzinfo=timezone(timedelta(hours=1))),
    "2026-10-12T09:00:00+01:00",
])
def test_non_utc_aware_timestamp_is_converted_to_utc(ts):
    # ST-20 (BLG-BE-165, EPIC-03, v9.14): 09:00+01:00 is 08:00 UTC.
    from services.ai_service import _stop_recalculated_label
    assert _stop_recalculated_label({"stop_calculated_at": ts}) == "stop last recalculated 2026-10-12 08:00 UTC"


@pytest.mark.parametrize("ts", [datetime(2026, 10, 12, 9, 0), "2026-10-12T09:00:00"])
def test_naive_timestamp_is_treated_as_utc(ts):
    from services.ai_service import _stop_recalculated_label
    assert _stop_recalculated_label({"stop_calculated_at": ts}) == "stop last recalculated 2026-10-12 09:00 UTC"


def test_stop_time_date_uses_the_utc_date():
    # 00:30+01:00 on the 13th is 23:30 UTC on the 12th, the date the label quotes.
    from services.ai_service import _stop_time_date
    ts = datetime(2026, 10, 13, 0, 30, tzinfo=timezone(timedelta(hours=1)))
    assert _stop_time_date({"stop_calculated_at": ts}) == "2026-10-12"


def test_prompt_versions_bumped_for_st08():
    from services import ai_service
    # Briefing v1.3 was ST-02/ST-03 (v9.12) and chat v1.2 ST-19 (v9.13); both bumped by ST-39 (v9.18).
    assert ai_service.BRIEFING_PROMPT_VERSION == "v1.7"  # ST-74 (v9.23) bump
    assert ai_service.CHAT_PROMPT_VERSION == "v1.7"  # ST-74 (v9.23) bump


# ─── A stop in grace is held by rule (ST-74, BLG-AI-56, v9.23) ─────────────

_HELD = "initial stop, held during the grace period"


def _held(ticker, market, days, **extra):
    """A position entered `days` calendar days ago whose stop was never recalculated."""
    return {"ticker": ticker, "market": market, "current_price": 50.0, "current_stop": 45.0, "pnl_pct": 1.0, "pnl": 10.0,
            "risk_off_exit": False, "stop_calculated_at": None,
            "entry_date": (date.today() - timedelta(days=days)).isoformat(), **extra}


@pytest.mark.parametrize("ticker,market,symbol", [("CSCO", "US", "$"), ("BARC.L", "UK", "£")])
@pytest.mark.parametrize("days,label", [
    (0, f"{_HELD} (Day 1 of 10)"),
    (2, f"{_HELD} (Day 3 of 10)"),
    (9, f"{_HELD} (Day 10 of 10)"),
    (10, "stop not recalculated since entry"),
])
def test_both_contexts_and_the_note_by_day(_db, ticker, market, symbol, days, label):
    from services.ai_service import _missing_stop_time_notes
    position = _held(ticker, market, days)
    _db.get_positions.return_value = [position]
    assert f"trailing stop {symbol}45.00 ({label})" in _capture("generate_daily_briefing")["messages"][0]["content"]
    assert f"stop {symbol}45.00 ({label})" in _capture("ai_chat", "How is it?", body="ok")["system"]
    notes, outcome = _missing_stop_time_notes(f"{ticker} is above its stop.", [position], "POST /ai/chat", "response", "v1.7")
    expected = f"{ticker}'s stop is its {label}." if days < 10 else f"{ticker} {label}."
    assert ([n["text"] for n in notes], outcome) == ([expected], "appended")
    # An answer that already says it gets no note.
    assert _missing_stop_time_notes(expected, [position], "POST /ai/chat", "response", "v1.7") == ([], None)


@pytest.mark.parametrize("text,missing", [
    ("CSCO's initial stop is held during its grace period.", False),
    ("CSCO is in its grace period, so its stop is held through the grace period at $45.00.", False),
    ("CSCO's stop has not been recalculated since entry.", True),   # reads as overdue
    ("CSCO is below its stop, with 7 days of grace left.", True),
    ("CSCO trades below its initial stop of $42.50, but it is in its grace period.", True),
    ("CSCO is being held in the grace period and its stop is $42.50.", True),
    ("CSCO's initial stop of $42.50 is held during the grace period.", False),
    ("CSCO's stop is not enforced and the position is held in grace.", True),
    ("The stop on CSCO is $42.50 and CSCO stays held through grace.", True),
    ("CSCO's stop is not held during the grace period.", True),
    ("CSCO is below its stop but is held in the grace period.", True),
    ("CSCO is below its stop, which is not enforced for positions held in the grace period.", True),
    ("CSCO hit its stop, yet it stays held through grace.", True),
    ("CSCO's stop was hit, yet the shares are held in the grace period.", True),
    ("CSCO is below its stop; it is held under the grace period.", True),
    ("CSCO's stop isn\u2019t currently held in the grace period.", True),
    ("CSCO's stop is not enforced on a position held during the grace period.", True),
    ("CSCO's stop is not currently held during the grace period.", True),
    ("CSCO is below its stop; the position is held under the grace period.", True),
    ("The stop for this position is held during the grace period at CSCO.", False),
])
def test_which_answers_say_the_stop_is_held(text, missing):
    from services.ai_service import _missing_stop_time_notes
    _, outcome = _missing_stop_time_notes(text, [_held("CSCO", "US", 2)], "POST /ai/chat", "response", "v1.7")
    assert outcome == ("appended" if missing else None)


def test_the_held_wording_does_not_stand_in_for_a_missing_time_after_grace():
    from services.ai_service import _missing_stop_time_notes
    notes, _ = _missing_stop_time_notes("CSCO's stop is its initial stop, held during the grace period.",
                                        [_held("CSCO", "US", 12)], "POST /ai/chat", "response", "v1.7")
    assert [n["text"] for n in notes] == ["CSCO stop not recalculated since entry."]


def test_no_day_is_given_when_the_entry_date_is_unknown():
    from services.ai_service import _stop_recalculated_label
    assert _stop_recalculated_label({"stop_calculated_at": None}) == _HELD


def test_a_stop_recalculated_in_grace_keeps_its_time():
    from services.ai_service import _stop_recalculated_label
    position = _held("CSCO", "US", 2, stop_calculated_at="2026-12-30T21:05:00Z")
    assert _stop_recalculated_label(position) == "stop last recalculated 2026-12-30 21:05 UTC"
