"""
ST-54 (BLG-QA-275) and ST-53 (BLG-BE-227), EPIC-04, v9.23: the post-trade debrief run
over ten recorded production trades and the model sentences stored for them, with no
live model call. How to add a trade: docs/testing/debrief_recorded_trades.md.
"""
import json
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

import services.debrief_service as debrief  # noqa: E402

SET = json.loads((Path(__file__).parent / "fixtures" / "debrief_recorded_trades.json").read_text())
CASES = {c["id"]: c for c in SET}


def _rows(case):
    """The rows as the database returns them, without the private columns."""
    t, p = case["trade"], case["position"]
    trade = {**t, "id": "t", "portfolio_id": "pf", "position_id": "p", "pnl": None,
             "created_at": f"{t['recorded_on']} 12:00:00", "entry_note": None,
             "exit_note": " ; ".join(case["note_amounts"])}
    position = {"id": "p", "status": "closed", "exit_date": t["exit_date"], "stop_last_moved_date": None,
                "initial_stop": p["initial_stop"], "current_stop": p["current_stop"],
                "created_at": f"{p['created_on']} 12:00:00"}
    plans = [{"id": "plan", "created_at": f"{t['entry_date']} 09:00:00", **case["plan"]}] if case["plan"] else []
    return trade, position, plans


def _debrief(case, sentence):
    """(stored record, prompt) of a debrief whose model answers `sentence` twice."""
    trade, position, plans = _rows(case)
    usage = MagicMock(input_tokens=1, output_tokens=1)
    with patch.object(debrief, "ANTHROPIC_API_KEY", "fake"), \
         patch.object(debrief, "get_trade_by_id", return_value=trade), \
         patch.object(debrief, "get_position_by_id", return_value=position), \
         patch.object(debrief, "get_trade_plans_by_position", return_value=plans), \
         patch.object(debrief, "get_red_flag_events_for_trade", return_value=[]), \
         patch.object(debrief, "create_claude_audit_entry"), \
         patch.object(debrief, "create_trade_debrief", side_effect=lambda *a: {**a[-1], "generated_at": None}) as create, \
         patch.object(debrief, "_call_claude", return_value=(sentence, usage)) as call:
        debrief.generate_trade_debrief("t")
    return create.call_args.args[-1], call.call_args.args[1]


SUMMARIES = {
    "STX 2026-05-06": "Entered at $420.72 and exited at $767.20 (exit reason: Manual Exit) after 82 days. "
                      "The stop in force at the exit is not known: the exit was recorded on a later day. "
                      "Result: +1.88R achieved. No linked trade plan for this trade.",
    "WDC 2026-06-22": "Entered at $559.09 and exited at $737.37 when the trailing stop (raised from $537.92 to "
                      "$737.76) was hit after 20 days. Result: +8.42R achieved. No linked trade plan for this trade.",
    "SNDK 2026-06-23": "Entered at $1,682.40 and exited at $2,003.01 when the trailing stop (raised from $1,003.33 to "
                       "$2,048.82) was hit after 14 days. Result: +0.47R achieved. No linked trade plan for this trade.",
    "INTC 2026-07-01": "Entered at $125.17 and exited at $137.28 when the trailing stop (raised from $113.09 to "
                       "$137.28) was hit after 15 days. Result: +1.00R achieved. No linked trade plan for this trade.",
    "STX 2026-07-02": "Entered at $1,120.83 and exited at $900.00 when the stop at $1,045.26 was hit after 10 days. "
                      "Result: -2.92R achieved. No linked trade plan for this trade.",
    "WDC 2026-08-24": "Entered at $434.30 against a planned $438.18 and exited at $434.02 when the stop at $434.30 was "
                      "hit after 17 days. Result: -0.01R against a 2.5R target, measured from your planned stop of $399.00.",
    "INTC 2026-09-08": "Entered at the planned $93.14 and exited at $105.50 (exit reason: Trailing Stop) after 20 days. "
                       "The stop in force at the exit is not known: the exit was recorded on a later day. "
                       "Result: +1.52R against a 2.2R target, measured from your planned stop of $85.00.",
    "DELL 2026-09-24": "Entered at the planned $548.50 and exited at $540.50 when the stop at $548.50 was hit after 10 "
                       "days. Result: -0.16R against a 2.2R target, measured from your planned stop of $500.00.",
    "SNDK 2026-09-28": "Entered at the planned $1,571.00 and exited at $1,684.14 when the trailing stop (raised from "
                       "$1,046.47 to $1,684.33) was hit after 13 days. Result: +0.86R against a 2.2R target, measured "
                       "from your planned stop of $1,440.00.",
    "MU 2026-09-30": "Entered at the planned $926.80 and exited at $1,058.60 (exit reason: Stop Loss Hit) after 16 days. "
                     "The stop in force at the exit is not known: the exit was recorded on a later day. "
                     "Result: +2.24R against a 2.2R target, measured from your planned stop of $868.00.",
}


@pytest.mark.parametrize("case", SET, ids=list(CASES))
def test_summary(case):
    record, prompt = _debrief(case, "Your exit followed the plan.")
    assert record["summary_text"] == SUMMARIES[case["id"]]
    unknown = "not known" in record["summary_text"]
    assert ("the exit price (USD): not recorded" in prompt) is unknown


@pytest.mark.parametrize("case, sentence", [(c, s) for c in SET for s in c["sentences"]],
                         ids=lambda v: v.get("id") or v["text"][:30])
def test_recorded_sentence_gets_its_agreed_result(case, sentence):
    record, _ = _debrief(case, sentence["text"])
    assert record["focus_area_text"] == (sentence["text"] if sentence["expected"] == "pass" else None)


@pytest.mark.parametrize("case, number", [(c, n) for c in SET for n in c["rejected_numbers"]],
                         ids=lambda v: v if isinstance(v, str) else v["id"])
def test_number_the_model_made_up_is_still_rejected(case, number):
    """The rejected sentences were never stored, only their numbers
    (docs/ops/debrief_numeric_check_failures_20261215.md)."""
    record, _ = _debrief(case, f"Your exit was {number} away from the plan.")
    assert record["focus_area_text"] is None
    assert "numeric_cross_check_failed" in record["focus_area_omitted_reason"]


def test_mu_has_one_r_basis():
    record, prompt = _debrief(CASES["MU 2026-09-30"], "Your exit reached 2.24R against a 2.2R target.")
    assert record["focus_area_text"]
    assert "0.59" not in record["summary_text"] and "0.59" not in prompt


def test_stx_shows_no_stop_above_the_exit():
    record, prompt = _debrief(CASES["STX 2026-05-06"], "You held for 82 days.")
    assert "811.88" not in record["summary_text"] and "811.88" not in prompt


def test_the_set_holds_no_private_field():
    """The repository is public: prices, dates and P&L % only (user ruling, 2027-01-02)."""
    allowed = {"ticker", "market", "entry_date", "exit_date", "recorded_on", "entry_price", "exit_price",
               "exit_reason", "holding_days", "pnl_pct"}
    for case in SET:
        assert set(case["trade"]) == allowed
        assert "£" not in json.dumps(case, ensure_ascii=False)


# ── When the recorded stop can be taken as the stop in force at the exit ─────

def _stop(trade=None, position=None):
    t = {"market": "US", "entry_price": 100.0, "exit_price": 130.0, "exit_reason": "Manual Exit", "holding_days": 20,
         "exit_date": "2026-09-10", "created_at": "2026-09-10 15:00:00", **(trade or {})}
    p = {"initial_stop": 80.0, "current_stop": 120.0, "status": "closed", "exit_date": "2026-09-10",
         "created_at": "2026-08-21 10:00:00", "stop_last_moved_date": None, **(position or {})}
    figures = debrief.derive_trade_figures(t, None, p)
    return figures["stop_at_exit"], figures["stop_unknown_reason"]


LATE = {"created_at": "2026-09-22 15:00:00"}


@pytest.mark.parametrize("trade, position, known", [
    ({}, {}, True),                                                   # recorded on the day
    ({"created_at": None}, {}, True),                                 # nothing says it was late
    (LATE, {}, False),
    (LATE, {"stop_last_moved_date": "2026-09-09"}, True),             # it had stopped moving by then
    (LATE, {"stop_last_moved_date": "2026-09-15"}, False),
    ({}, {"stop_last_moved_date": "2026-09-10"}, True),               # recorded and closed that day
    (LATE, {"stop_last_moved_date": "2026-09-10"}, False),            # raised that evening, entered next day
    (LATE, {"current_stop": 80.0}, True),                             # never raised
    (LATE, {"current_stop": 80.0, "created_at": "2026-09-22 14:00:00"}, False),   # position entered after the exit
    ({**LATE, "exit_reason": "Trailing Stop", "exit_price": 122.4}, {}, True),    # filled within 2% of it
    ({**LATE, "exit_reason": "Trailing Stop", "exit_price": 122.5}, {}, False),
    ({**LATE, "exit_reason": "Trailing Stop", "exit_price": 117.6}, {}, True),
    ({**LATE, "exit_reason": "Trailing Stop", "exit_price": 117.5}, {}, False),
    ({}, {"status": "open", "exit_date": None, "stop_last_moved_date": "2026-09-20"}, False),   # partial exit
])
def test_stop_in_force_at_the_exit(trade, position, known):
    stop, reason = _stop(trade, position)
    assert (stop is not None) is known
    assert (reason is None) is known
