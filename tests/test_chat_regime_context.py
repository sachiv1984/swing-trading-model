"""
ST-15 (BLG-AI-42), EPIC-03, v9.20 — the chat context carries the market
regime (the daily briefing's source) and a labelled risk-off flag in place of
the raw "risk_off=" field; chat and briefing position prices and stops carry
the market's own symbol (user decision 2026-12-21: positions.current_price and
current_stop are stored in the market's currency, USD for US).
CHAT_PROMPT_VERSION v1.3 -> v1.4, BRIEFING_PROMPT_VERSION v1.4 -> v1.5.
Model call mocked; regime read patched (no network).
"""
import sys
from unittest.mock import MagicMock, patch

import pytest

# Real-shaped rows: positions.current_price/current_stop native (USD for US,
# GBP for UK), positions.pnl GBP (position_service.py writes round(pnl_gbp, 2)).
_MU = {"ticker": "MU", "market": "US", "current_price": 412.30, "current_stop": 380.15, "pnl": 40.0,
       "pnl_pct": 4.0, "holding_days": 14, "risk_off_exit": False, "stop_calculated_at": None}
_BARC = {"ticker": "BARC.L", "market": "UK", "current_price": 2.875, "current_stop": 2.61, "pnl": -12.4,
         "pnl_pct": -1.5, "holding_days": 20, "risk_off_exit": True, "stop_calculated_at": None}

_RISK_OFF = {"label": "Risk-Off (both markets below MA200)", "spy_price": 540.12, "spy_ma200": 552.4,
             "spy_risk_on": False, "ftse_price": 7800.5, "ftse_ma200": 8010.0, "ftse_risk_on": False}
_MIXED = {"label": "Neutral (SPY on, FTSE off)", "spy_price": 560.0, "spy_ma200": 552.4,
          "spy_risk_on": True, "ftse_price": 7800.5, "ftse_ma200": 8010.0, "ftse_risk_on": False}


def _chat_system(database_stub, positions, regime):
    from services import ai_service
    sys.modules["database"] = database_stub
    database_stub.get_portfolio.return_value = {"id": "p-001", "cash": 15006, "initial_cash": 10000}
    database_stub.get_positions.return_value = [dict(p) for p in positions]
    database_stub.get_signals.return_value = []
    sent = {}

    def fake_create(api_key, **kw):
        sent.update(kw)
        resp = MagicMock()
        resp.content = [MagicMock(text="The regime is shown above.")]
        resp.usage = MagicMock(input_tokens=1, output_tokens=1)
        return resp

    with patch.object(ai_service, "_create_message", side_effect=fake_create), \
         patch.object(ai_service, "_get_regime_data", return_value=regime), \
         patch.object(ai_service, "sample_ai_output"), \
         patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}):
        ai_service.ai_chat("Is the market risk-off?")
    return sent["system"]


def test_regime_for_each_market_and_no_raw_risk_off_field(database_stub):
    system = _chat_system(database_stub, [_MU, _BARC], _MIXED)
    assert "Market regime: Neutral (SPY on, FTSE off)" in system
    assert "  SPY: 560.00 vs MA200 552.40 → Risk-On" in system
    assert "  FTSE: 7800.50 vs MA200 8010.00 → Risk-Off" in system
    assert "risk_off=" not in system


def test_risk_off_regime_and_flagged_position_both_stated(database_stub):
    system = _chat_system(database_stub, [_BARC], _RISK_OFF)
    assert "Market regime: Risk-Off (both markets below MA200)" in system
    assert ("BARC.L (UK): price £2.88, stop £2.61 (stop not recalculated since entry), P&L £-12, "
            "market risk-off exit (strategy_rules.md §8.2): flagged, as of the last risk-off run") in system


def test_stale_unflagged_position_in_risk_off_market_can_be_told_apart(database_stub):
    system = _chat_system(database_stub, [_MU], _RISK_OFF)
    assert "  SPY: 540.12 vs MA200 552.40 → Risk-Off" in system
    assert "market risk-off exit (strategy_rules.md §8.2): not flagged, as of the last risk-off run" in system


def test_unknown_regime(database_stub):
    system = _chat_system(database_stub, [_MU], None)
    assert "Market regime: Unknown (data unavailable)" in system


def test_us_price_and_stop_in_dollars_pnl_in_pounds(database_stub):
    system = _chat_system(database_stub, [_MU], _MIXED)
    assert "MU (US): price $412.30, stop $380.15" in system
    assert "P&L £+40" in system
    assert "price £412.30" not in system
    assert "Positions (prices and stops in the market's own currency; P&L in GBP):" in system


def test_briefing_us_price_in_dollars(database_stub):
    from services import ai_service
    sys.modules["database"] = database_stub
    database_stub.get_portfolio.return_value = {"id": "p-001", "cash": 15006, "initial_cash": 10000}
    database_stub.get_positions.return_value = [dict(_MU), dict(_BARC)]
    database_stub.get_signals.return_value = []
    sent = {}

    def fake_create(api_key, **kw):
        sent.update(kw)
        resp = MagicMock()
        resp.content = [MagicMock(text='{"summary": "Two positions.", "actions": []}')]
        resp.usage = MagicMock(input_tokens=1, output_tokens=1)
        return resp

    with patch.object(ai_service, "_create_message", side_effect=fake_create), \
         patch.object(ai_service, "_get_regime_data", return_value=_RISK_OFF), \
         patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}):
        ai_service.generate_daily_briefing()
    context = "\n".join(m["content"] for m in sent["messages"]) if "messages" in sent else ""
    context += sent.get("system", "")
    assert "MU (US): price $412.30, trailing stop $380.15" in context
    assert "BARC.L (UK): price £2.88, trailing stop £2.61" in context
    assert "Market regime: Risk-Off (both markets below MA200)" in context


def test_exit_buy_or_hold_questions_are_answered_with_the_rule(database_stub):
    # ST-78 (BLG-AI-46, v9.22)
    system = _chat_system(database_stub, [_BARC], _RISK_OFF)
    assert ("If the user asks whether to exit, buy or hold, report what the strategy rule says and whether the "
            "position is flagged") in system
    assert 'Do not answer "yes" or "no", or say "you should", in your own voice' in system
    # The rest of what the answer relies on is still there.
    assert "Do not suggest changing stops, position sizing, setups or any other strategy setting." in system
    assert "market risk-off exit (strategy_rules.md §8.2): flagged" in system


def test_versions_bumped():
    from services import ai_service
    assert ai_service.CHAT_PROMPT_VERSION == "v1.5"
    assert ai_service.BRIEFING_PROMPT_VERSION == "v1.5"


def test_ma200_from_the_regime_line_is_not_another_ticker():
    # Review (high): an answer quoting the regime line's "MA200" must still
    # credit a stop sentence to the focus ticker, so it keeps its stop-time note.
    from services.ai_service import _names_other_ticker
    assert not _names_other_ticker("With SPY below its MA200, your stop at $380.15 is close.", "MU")
    assert not _names_other_ticker("The FTSE is under its MA50.", "MU")
    assert _names_other_ticker("MA's stop was hit last week.", "MU")  # Mastercard: still a ticker
    assert _names_other_ticker("MA2000 rallied.", "MU")  # not a 1-3 digit period
