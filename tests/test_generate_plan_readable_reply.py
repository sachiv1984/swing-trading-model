"""BLG-BE-256: "Improve with AI" returns a readable plan, and says what it wasn't given."""
import json
import logging
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import anthropic
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import database  # noqa: E402
import services.gemini_service as svc  # noqa: E402

FIELDS = {
    "regime_context_at_entry": "Risk-on regime with strong sectors.",
    "setup_thesis": "Thesis.",
    "entry_rationale": "Why.",
    "confirmation_criteria": "Check.",
    "early_exit_conditions": "When.",
}


def _generate(text=None, stop_reason="end_turn", content=None, **kwargs):
    """Run the real function against a fake client. Returns (result, request, audit rows)."""
    if content is None:
        content = [SimpleNamespace(type="text", text=json.dumps(FIELDS) if text is None else text)]
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(
        content=content, stop_reason=stop_reason,
        usage=SimpleNamespace(input_tokens=1000, output_tokens=200))
    rows = []
    with patch.object(svc, "ANTHROPIC_API_KEY", "k"), \
         patch.object(anthropic, "Anthropic", return_value=client), \
         patch.object(database, "create_gemini_audit_entry", create=True), \
         patch.object(database, "create_claude_audit_entry", create=True, side_effect=lambda **k: rows.append(k)):
        result = svc.generate_full_plan("AAPL", **kwargs)
    return result, client.messages.create.call_args.kwargs, rows


def _user_prompt(request):
    return request["messages"][0]["content"]


def test_the_request_carries_the_json_format():
    _, request, _ = _generate()
    fmt = request["output_config"]["format"]
    assert fmt["type"] == "json_schema"
    schema = fmt["schema"]
    assert schema["additionalProperties"] is False
    assert set(schema["required"]) == set(schema["properties"]) == set(FIELDS)


@pytest.mark.parametrize("reply, reason", [
    (dict(text='{"setup_thesis": "SECRET'), "not_json"),
    (dict(text=json.dumps(FIELDS) + "\n\nNote: SECRET"), "not_json"),
    (dict(text='["SECRET"]'), "not_an_object"),
    (dict(text='{"setup_thesis": "SECRET', stop_reason="max_tokens"), "cut_off"),
    (dict(text="SECRET", stop_reason="refusal"), "refusal"),
    (dict(content=[], stop_reason="refusal"), "refusal"),
    (dict(content=[]), "empty"),
])
def test_an_unreadable_reply_is_logged_without_its_text_and_costed(reply, reason, caplog):
    with caplog.at_level(logging.WARNING, logger=svc.logger.name):
        result, _, rows = _generate(**reply)
    assert result == {"available": False, "error": "Claude returned non-JSON response"}
    assert f"reason={reason}" in caplog.text
    assert "SECRET" not in caplog.text
    assert len(rows) == 1
    assert rows[0]["compliance_check_result"] == f"fail_unreadable:{reason}"
    assert rows[0]["cost_usd"] == pytest.approx(0.002)


def test_a_readable_reply_is_audited_once_with_no_failure_mark():
    result, _, rows = _generate()
    assert result["available"] is True
    assert len(rows) == 1 and rows[0]["compliance_check_result"] is None


def test_blank_prices_are_sent_as_not_set():
    prompt = _user_prompt(_generate()[1])
    for line in ("Entry price: not set", "Stop price: not set", "Stop method: not set",
                 "Planned shares: not set", "R-target: not set", "Risk per share: not set",
                 "Signal data: None"):
        assert line in prompt


@pytest.mark.parametrize("market, symbol", [("US", "$"), ("UK", "£")])
def test_prices_carry_the_plan_currency(market, symbol):
    prompt = _user_prompt(_generate(
        market=market, planned_entry_price=250.0, planned_stop_price=235.0, r_target=2.0)[1])
    assert f"Entry price: {symbol}250.0" in prompt
    assert f"Stop price: {symbol}235.0" in prompt
    assert f"Risk per share: {symbol}15.0" in prompt


@pytest.mark.parametrize("signal, sent", [
    (None, None),
    ({"momentum_percent": 4.2}, None),      # what the page's signals look like
    ({"regime": None}, None),
    ({"regime": ""}, None),
    ({"regime": "risk_off"}, "risk_off"),
    ({"regime": "risk_on"}, "risk_on"),
    ({"regime": False}, "risk_off"),
])
def test_a_regime_is_returned_only_when_one_was_sent(signal, sent):
    result, request, _ = _generate(signal_data=signal)
    got = result["fields"]["regime_context_at_entry"]
    if sent:
        assert f"regime={sent}" in _user_prompt(request)
        assert got == FIELDS["regime_context_at_entry"]
    else:
        assert "regime=" not in _user_prompt(request)
        assert got is None


@pytest.mark.parametrize("given, signal, expected", [
    (2.5, None, 2.5), (None, {"r_target": 3}, 3), (2.5, {"r_target": 3}, 2.5), (None, None, None),
])
def test_r_target_is_the_requests_own(given, signal, expected):
    assert _generate(r_target=given, signal_data=signal)[0]["fields"]["r_target"] == expected


def test_the_50_day_average_is_named_correctly():
    prompt = _user_prompt(_generate(signal_data={"price_vs_50d_ma": 3.1})[1])
    assert "vs_50d_MA=3.1%" in prompt and "200" not in prompt


def test_the_prompt_forbids_invented_levels_and_regimes():
    assert "Do not call it support, resistance or a breakout level" in svc._FULL_PLAN_SYSTEM
    assert "Mention the market regime only if the signal data gives one" in svc._FULL_PLAN_SYSTEM
