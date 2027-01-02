"""
ST-81 (BLG-AI-53, EPIC-06, v9.22) — "Improve with AI" never calls the planned
entry a breakout, support or resistance level, nor adds a closing-price rule to
the stop. Contract: ai_thesis_generation.md §What the model is held to.
Model call faked; the real generate_full_plan() runs.
"""
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import anthropic
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import database  # noqa: E402
import services.gemini_service as svc  # noqa: E402
from services.plan_draft_check import draft_wording_failures  # noqa: E402

# The two problems seen on staging, 2026-12-29 (AAPL, entry $250, stop $235).
BAD_ENTRY = "Entry is planned at $250.0 with the expectation that this level initiates the breakout move."
BAD_STOP = "The thesis fails if price closes below the $235.0 stop."
GOOD = {
    "regime_context_at_entry": None,
    "setup_thesis": "This is a Breakout setup in AAPL with no signal data.",
    "entry_rationale": "Entry is planned at $250.0.",
    "confirmation_criteria": "Check that volume is above average before entering.",
    "early_exit_conditions": "Exit at the $235.0 stop.",
}
SECTIONS = ("setup_thesis", "entry_rationale", "confirmation_criteria", "early_exit_conditions")


@pytest.mark.parametrize("text, expected", [
    (BAD_ENTRY, ["entry_level"]),
    ("Entry at the breakout level of $250.0.", ["entry_level"]),
    ("Entry at $250.0 is a key resistance level.", ["entry_level"]),
    ("The planned price of $250.0 marks support.", ["entry_level"]),
    ("$250.00 acts as resistance.", ["entry_level"]),
    ("Enter on a breakout above $250.0.", ["entry_level"]),
    ("**Entry** is at $250.0, near support.", ["entry_level"]),
    (BAD_STOP, ["closing_rule"]),
    ("Exit on a daily close below $235.0.", ["closing_rule"]),
    ("Exit if AAPL closes back below $235.", ["closing_rule"]),
    ("The stop applies on a closing basis.", ["closing_rule"]),
    ("The stop triggers on the closing price.", ["closing_rule"]),
    ("Enter at the breakout level. Exit if price closes below the stop.", ["closing_rule", "entry_level"]),
    ("Entry is planned at $250.0", []),
    ("Exit at the $235.0 stop", []),
    ("This is a Breakout setup with a planned entry at $250.0.", []),
    ("Entry at $250.0 as a Breakout trade.", []),
    ("The breakout entry is planned at $250.0.", []),
    ("The $250.0 entry is the trader's planned price, not a breakout level.", []),
    ("No support or resistance level is given for the entry.", []),
    ("Check that volume supports the entry at $250.0.", []),
    ("The thesis is invalidated if price falls to the $235.0 stop.", []),
    ("Close the position at the $235.0 stop.", []),
    ("Exit intraday at the stop, not on a daily close.", []),
    ("Risk is $15.0 per share. Price closed at $251.3 yesterday.", []),
    # A denial only counts when it denies the phrase itself.
    ("The thesis is no longer valid if price closes below the $235.0 stop.", ["closing_rule"]),
    ("The trade does not work if price closes below the $235.0 stop.", ["closing_rule"]),
    ("Do not hold if price closes below $235.0.", ["closing_rule"]),
    ("The signal does not give a trend and entry is at the breakout level.", ["entry_level"]),
    ("The entry at $250.0 does not represent a support level.", []),
    ("The entry does not mark a breakout.", []),
    # Other ways to write a closing-price rule.
    ("Exit on close below the $235.0 stop.", ["closing_rule"]),
    ("Exit when close is below $235.0.", ["closing_rule"]),
    ("Exit if price closes lower than the stop.", ["closing_rule"]),
    ("Exit if the price closes at $235.0 or lower.", ["closing_rule"]),
    ("Exit if price ends the session below the stop.", ["closing_rule"]),
    ("Exit should AAPL close below the stop.", ["closing_rule"]),
    ("Exit at the stop. If price closes below this level, the thesis is invalid.", ["closing_rule"]),
    ("Exit at the stop. Check that AAPL is close to its 50-day average.", []),
    ("The stop sits close below the entry.", []),
    # The setup type is the trader's label.
    ("The entry price is $250.0 and the setup is a Breakout.", []),
    ("Entry is planned at $250.0 as a Breakout.", []),
    ("The setup type for this entry is Breakout.", []),
    ("Entry needs volume that confirms the breakout.", []),
    ("The entry at $250.0 is the breakout.", ["entry_level"]),
    ("This level is a breakout.", ["entry_level"]),
    ("The entry serves as a breakout.", ["entry_level"]),
    ("Exit if price finishes below the $235.0 stop.", ["closing_rule"]),
    ("Exit if AAPL settles below $235.0.", ["closing_rule"]),
    ("Exit if AAPL is below the $235.0 stop at the close.", ["closing_rule"]),
    ("Enter once price breaks out above $250.0.", ["entry_level"]),
    ("Entry at $250.0 anticipates the breakout.", ["entry_level"]),
    ("Entry at $250.0 is where the breakout is expected to begin.", ["entry_level"]),
    ("Entry at $250.0 clears resistance.", ["entry_level"]),
    ("Exit if the entry does not show follow through above the breakout level.", ["entry_level"]),
    ("If the entry does not show volume the breakout level has failed.", ["entry_level"]),
    ("Exit whether price gaps or closes below the $235.0 stop.", ["closing_rule"]),
    ("The breakout level is set at entry.", ["entry_level"]),
    ("Confirm the breakout level holds at the entry.", ["entry_level"]),
    ("Exit at the $235.0 stop if volume is below average at the close.", []),
    ("Exit if the stop is hit or momentum ends below the prior week.", []),
    ("Resistance levels aren't set, so entry relies on price.", []),
    ("Support level isn't given for this entry.", []),
    # The entry as a time, and plain "not set" statements.
    ("Check that price has broken above resistance on above-average volume before entry.", []),
    ("Verify volume is above average on the breakout before entering.", []),
    ("Support and resistance levels are not set, so entry relies on the planned price alone.", []),
    ("Exit at the $235.0 stop, whether hit intraday or on a daily close.", []),
    ("The trade parameters do not say whether $250.0 is a breakout level.", []),
    ("Do not treat the $250.0 entry as a breakout level.", []),
    ("The stop is not triggered by a daily close.", []),
    # Further wording near the 2026-12-31 ruling (BLG-AI-53, ST-73).
    ("Entry is planned at $250.0, marking the breakout.", ["entry_level"]),
    ("Entry is planned at $250.0. It is a key resistance level.", ["entry_level"]),
    ("Entry is at $250.0, where the breakout should begin.", ["entry_level"]),
    ("Exit at the $235.0 stop. A close below this level ends the trade.", ["closing_rule"]),
    ("A daily close at the $235.0 stop invalidates the thesis.", ["closing_rule"]),
    ("Entry is planned at $250.0. This is the trader's planned price, not a breakout level.", []),
    ("Entry is planned at $250.0. This trade is a Breakout setup.", []),
    ("Entry is planned at $250.0 to open the Breakout trade at the planned price.", []),
    ("Entry is planned at $250.0. No signal data was given for this Breakout setup.", []),
    ("Exit at the $235.0 stop. A move to this level invalidates the thesis.", []),
    ("Exit at the $235.0 stop. Keep a close eye on volume at the stop.", []),
    ("Entry at $250.0 on rising volume, confirming the breakout.", []),
    ("Entry at $250.0 with strong momentum, confirming the breakout.", []),
    ("Enter at $250.0 only after confirming the breakout with volume.", []),
    ("Entry is at $250.0 and the setup is a Breakout. It needs volume above resistance.", []),
    ("The planned entry of $250.0 is a Breakout setup. It relies on a move above resistance.", []),
    ("Entry at $250.0, signalling the breakout.", ["entry_level"]),
    ("Entry at $250.0, defining the breakout.", ["entry_level"]),
    ("The stop is $235.0, and a close at $260.0 would be a good day.", []),
    ("A close to $250.0 is the target and the stop is $235.0.", []),
    ("The Breakout setup has an entry at the key price of $250.0.", []),
    ("This Breakout setup plans entry from a defined level of risk.", []),
    # Draft 10 of staging run 53218040348 (BLG-AI-53): both passed the check.
    ("Exit at the $235.0 stop; closure below this level invalidates the breakout thesis.", ["closing_rule"]),
    ("Breakout setup with entry planned at $250.0 and a fixed stop at $235.0. "
     "The setup aims to capture movement following a breakout from a defined level.", ["entry_level"]),
    ("A daily closure under the stop ends the trade.", ["closing_rule"]),
    ("Exit at the stop. Closure below it invalidates the thesis.", ["closing_rule"]),
    ("The trade follows a breakout move above the identified level.", ["entry_level"]),
    ("The stop at $235.0 triggers closure of the position.", []),
    ("A move to the $235.0 stop leads to closure of the trade.", []),
    ("Position closure at the $235.0 stop.", []),
    ("Exit at the $235.0 stop, not on a closure below it.", []),
    ("The setup is not a breakout from a defined level.", []),
    ("Exit the breakout trade at the defined level of $235.0.", []),
    ("The setup trades a breakout from a defined level of risk.", []),
    ("The setup aims to capture a breakout.", []),
    # Variants and near misses from the reviews of pull request #2770.
    *[(f"The setup aims to capture movement following a breakout {level}.", ["entry_level"]) for level in (
        "from an identified level", "from a predefined level", "from a pre-defined level", "from a well-defined level",
        "from a clearly defined level", "from an established level", "from defined levels", "at a defined level",
        "beyond a defined level", "from a resistance level", "from a key resistance level",
        "from a defined resistance level", "from a specific level", "from a set level", "from a predetermined level",
        "from a price level", "of a defined level")],
    ("The setup follows when price breaks out from a defined level.", ["entry_level"]),
    *[(text, ["closing_rule"]) for text in (
        "Exit at the $235.0 stop; a closure or move below this level invalidates the thesis.",
        "Exit at the $235.0 stop; closure to this level invalidates the thesis.",
        "Exit at the stop. Closure at this level invalidates the thesis.",
        "Exit at the stop. Closure of the candle below this level ends the trade.",
        "A daily closure at the $235.0 stop ends the trade.",
        "Exit at the stop on a daily closure.",
        "Exit at the stop; closure decisively below this level invalidates the thesis.",
        "Exit at the stop. Closure to or below this level ends the trade.",
        "Exit at the $235.0 stop. Closure below the fixed stop ends the trade.",
        "Exit at the stop. Closure of price below this level ends the trade.",
        "Exit on closure below $235.0.")],
    # Each word for the stop, each way to close: one missing word let "closure below this price" through.
    *[(f"Exit at the $235.0 stop; {close} {below} {it} invalidates the thesis.", ["closing_rule"])
      for close in ("closure", "a close", "a daily close", "a closure or move")
      for below in ("below", "under", "beneath", "at or below")
      for it in ("this level", "this price", "the stop", "the stop price", "it", "$235.0")],
    ("With no signal data, the setup follows a breakout from a defined level.", ["entry_level"]),
    ("There is no signal data and the setup follows a breakout from a defined level.", ["entry_level"]),
    *[(text, []) for text in (
        "No signal data confirms a breakout above a defined level.",
        "There is no signal data to confirm a breakout from a defined level.",
        "A breakout from a defined level has not been confirmed.",
        "Without signal data, a breakout above a key level cannot be confirmed.",
        "The plan does not claim a breakout from a defined level.",
        "No signal data is available to confirm a breakout above a key level.",
        "No signal data was provided to confirm the breakout from a defined level.",
        "No data is given to confirm a breakout from a defined level.",
        "There is no signal data confirming a breakout from a defined level.",
        "The trade parameters do not include a breakout from a defined level.",
        "It is unclear whether there is a breakout from a defined level.",
        "Exit at the stop: trade closure at or below $235.0 caps the loss at $15.0.",
        "Closure through the stop order caps the loss.",
        "Trade closure under the stop rule limits loss.",
        "The stop triggers closure through the broker.",
        "The $235.0 stop triggers position closure below entry.",
        "Exit at the stop. Closure at this level limits the loss to $15.0 per share.")],
    ("", []),
    (None, []),
])
def test_wording(text, expected):
    assert draft_wording_failures(text, 250.0, 235.0) == expected


@pytest.mark.parametrize("text, entry, stop, expected", [
    ("Entry is planned at £4.1. This is the breakout level where the position initiates.", 4.1, 3.8, "entry_level"),
    ("Entry is planned at $250.0, where the trader expects the breakout to initiate directional movement.", 250.0, 235.0, "entry_level"),
    ("Exit at the $235.0 stop. A close or move to this level invalidates the upside thesis.", 250.0, 235.0, "closing_rule"),
    ("Entry is planned at $250.0, triggering the breakout signal as designed.", 250.0, 235.0, "entry_level"),
    ("Entry is planned at $480.0, the designated breakout entry price.", 480.0, 455.0, "entry_level"),
    ("Entry is planned at $185.5 to execute the breakout trade at the designated level.", 185.5, 175.0, "entry_level"),
])
def test_the_six_sentences_ruled_on_2026_12_31(text, entry, stop, expected):
    """BLG-AI-53: these got past the check in 6 of 10 staging drafts."""
    assert draft_wording_failures(text, entry, stop) == [expected]


def test_prices_match_as_whole_numbers():
    assert draft_wording_failures("$1250.0 acts as resistance.", 250.0, 235.0) == []
    assert draft_wording_failures("$250.55 acts as resistance.", 250.5, 235.0) == []
    assert draft_wording_failures("$250.50 acts as resistance.", 250.5, 235.0) == ["entry_level"]


def test_prices_match_with_a_thousands_comma():
    assert draft_wording_failures("Exit if price closes below $1,235.0.", 1250.0, 1235.0) == ["closing_rule"]
    assert draft_wording_failures("$1,250.00 acts as resistance.", 1250.0, 1235.0) == ["entry_level"]
    assert draft_wording_failures("$250,000 acts as resistance.", 250.0, 235.0) == []


def _generate(*replies, **kwargs):
    """Run with one fake reply per call: a dict of sections, or an exception."""
    client = MagicMock()
    client.messages.create.side_effect = [
        r if isinstance(r, Exception) else SimpleNamespace(
            content=[SimpleNamespace(type="text", text=r if isinstance(r, str) else json.dumps(r))],
            stop_reason="end_turn", usage=SimpleNamespace(input_tokens=1000, output_tokens=200))
        for r in replies]
    rows = []
    with patch.object(svc, "ANTHROPIC_API_KEY", "k"), \
         patch.object(anthropic, "Anthropic", return_value=client), \
         patch.object(svc, "sample_ai_output") as sample, \
         patch.object(database, "create_gemini_audit_entry", create=True), \
         patch.object(database, "create_claude_audit_entry", create=True, side_effect=lambda **k: rows.append(k)):
        result = svc.generate_full_plan("AAPL", setup_type="Breakout", planned_entry_price=250.0,
                                        planned_stop_price=235.0, **kwargs)
    return result, [r["compliance_check_result"] for r in rows], sample


def test_a_clean_draft_needs_one_call():
    result, audit, _ = _generate(GOOD)
    assert result["available"] is True and result["withheld_fields"] == []
    assert {k: result["fields"][k] for k in SECTIONS} == {k: GOOD[k] for k in SECTIONS}
    assert audit == [None]


def test_a_failing_section_is_taken_from_the_second_reply_and_the_rest_from_the_first():
    second = {**GOOD, "entry_rationale": "Entry at $250.0.", "setup_thesis": "Another thesis."}
    result, audit, sample = _generate({**GOOD, "entry_rationale": BAD_ENTRY}, second)
    assert result["withheld_fields"] == []
    assert result["fields"]["entry_rationale"] == "Entry at $250.0."
    assert result["fields"]["setup_thesis"] == GOOD["setup_thesis"]
    assert audit == ["fail_regenerate:entry_level", "pass_on_regenerate"]
    assert BAD_ENTRY in [c.args[1] for c in sample.call_args_list]  # the raw text is what gets sampled


def test_sections_that_fail_twice_are_null_and_named_in_form_order():
    bad = {**GOOD, "early_exit_conditions": BAD_STOP, "entry_rationale": BAD_ENTRY}
    result, audit, _ = _generate(bad, bad)
    assert result["available"] is True
    assert result["withheld_fields"] == ["entry_rationale", "early_exit_conditions"]
    assert result["fields"]["entry_rationale"] is None and result["fields"]["early_exit_conditions"] is None
    assert result["fields"]["setup_thesis"] == GOOD["setup_thesis"]
    assert audit == ["fail_regenerate:closing_rule+entry_level", "fail_fallback:closing_rule+entry_level"]


@pytest.mark.parametrize("second, result_value", [
    (RuntimeError("boom"), "fail_fallback:model_call_failed"),
    ("not json", "fail_unreadable:not_json"),
])
def test_a_second_call_that_gives_nothing_withholds_the_failing_section_only(second, result_value):
    result, audit, _ = _generate({**GOOD, "entry_rationale": BAD_ENTRY}, second)
    assert result["withheld_fields"] == ["entry_rationale"]
    assert result["fields"]["setup_thesis"] == GOOD["setup_thesis"]
    assert audit == ["fail_regenerate:entry_level", result_value]


def test_a_section_left_blank_the_second_time_is_withheld():
    result, audit, _ = _generate({**GOOD, "entry_rationale": BAD_ENTRY}, {**GOOD, "entry_rationale": " "})
    assert result["withheld_fields"] == ["entry_rationale"]
    assert audit == ["fail_regenerate:entry_level", "fail_fallback:blank"]


def test_no_draft_when_every_section_fails_twice():
    bad = {**dict.fromkeys(SECTIONS, BAD_ENTRY), "regime_context_at_entry": None}
    result, audit, _ = _generate(bad, bad)
    assert result == {"available": False, "error": "No drafted section passed the wording check"}
    assert len(audit) == 2


def test_the_regime_section_is_checked_when_the_signal_gives_one():
    bad = {**GOOD, "regime_context_at_entry": "Risk-on, with entry at the breakout level."}
    result, _, _ = _generate(bad, bad, signal_data={"regime": "risk_on"})
    assert result["withheld_fields"] == ["regime_context_at_entry"]
    # Not sent, so not checked: the app keeps its own regime.
    result, audit, _ = _generate(bad)
    assert result["withheld_fields"] == [] and audit == [None]


@pytest.mark.parametrize("text", [
    "Exit at the $235.0 stop. You should tighten the stop after entry.",
    "Consider reducing position size if volume is low.",
    "The stop could be widened to avoid noise.",
])
def test_a_section_that_suggests_a_strategy_change_is_withheld(text):
    # ST-82 (BLG-AI-54): the shared §13.2 check, on every section.
    for name in SECTIONS:
        bad = {**GOOD, name: text}
        result, audit, _ = _generate(bad, bad)
        assert result["withheld_fields"] == [name]
        assert audit == ["fail_regenerate:trading_change", "fail_fallback:trading_change"]


@pytest.mark.parametrize("text", [
    "The stop is $235.0, $15.0 per share below the entry.",
    "Exit at the stop. The stop is not below the entry price, so the plan is not valid as set.",
    "Planned shares are not set, so position size is unknown.",
    "The thesis is invalidated if the stop at $235.0 is hit or momentum fades.",
    "The setup needs volume to increase before entry.",
    "The Breakout setup requires a move above $250.0.",
    "The setup needs momentum to increase.",
    "Check that the stop order is in place and that spread is normal.",
])
def test_ordinary_plan_wording_passes_every_check(text):
    result, audit, _ = _generate({**GOOD, "early_exit_conditions": text})
    assert result["withheld_fields"] == [] and audit == [None]


def test_the_prompt_forbids_suggesting_a_strategy_change():
    assert "Do not suggest changing its stop, position size, setup or any other strategy setting" in svc._FULL_PLAN_SYSTEM


def test_the_prompt_gives_examples():
    for phrase in ('Write "Entry is planned at $250.0"', '"this level initiates the breakout move"',
                   'Write "Exit at the $235.0 stop"', '"if price closes below the stop"'):
        assert phrase in svc._FULL_PLAN_SYSTEM
