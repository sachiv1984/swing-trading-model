"""
Tests for backend/services/debrief_service.py — ST-06, EPIC-02, v8.9, BLG-FEAT-90

Covers the §13 review's Condition 9 output-side enforcement (prescriptive-
language scan, numeric cross-check, regenerate-then-fallback sequencing),
the deterministic (never model-generated) summary text, and audit logging
of the compliance-check outcome.
"""
from datetime import date
from unittest.mock import patch, MagicMock

import pytest

from services.debrief_service import (
    scan_prescriptive,
    numeric_cross_check,
    _build_summary_text,
    _journal_context_for_trade,
    generate_trade_debrief,
    _FOCUS_AREA_SYSTEM,
)


# ─── Condition 1/9: prescriptive-language scan ────────────────────────────

class TestScanPrescriptive:
    def test_observational_sentence_passes(self):
        text = "Your exit was 3 days earlier than the 15-day median across your last 5 trades in this setup type."
        assert scan_prescriptive(text) is False

    @pytest.mark.parametrize("text", [
        "You should hold winners longer.",
        "Consider reducing position size on high-volatility setups.",
        "Next time, do X differently.",
        "Reduce your stop distance on similar setups.",
        "Make sure to check volume before entering.",
        "It's recommended to wait for confirmation.",
        "We recommend tightening your stop next time.",
    ])
    def test_prescriptive_phrasing_detected(self, text):
        assert scan_prescriptive(text) is True

    def test_empty_text_is_not_a_violation(self):
        assert scan_prescriptive("") is False
        assert scan_prescriptive(None) is False


# ─── Condition 2/9: numeric cross-check ───────────────────────────────────

class TestNumericCrossCheck:
    def test_numbers_matching_source_pass(self):
        source = {"entry_price": 100.0, "exit_price": 108.5, "pnl": 8.5}
        text = "Your exit at 108.5 was above your entry at 100."
        assert numeric_cross_check(text, source) is True

    def test_fabricated_number_fails(self):
        source = {"entry_price": 100.0, "exit_price": 108.5}
        text = "This trade returned 42% more than your average."
        assert numeric_cross_check(text, source) is False

    def test_no_numbers_in_text_passes_trivially(self):
        source = {"entry_price": 100.0}
        text = "Your exit aligned closely with your stated plan."
        assert numeric_cross_check(text, source) is True

    def test_rounded_number_within_tolerance_passes(self):
        # Source has 108.6 -- model may state the full value or its 0dp rounding (109) -- both allowed.
        source = {"exit_price": 108.6}
        assert numeric_cross_check("Exit was 108.6.", source) is True
        assert numeric_cross_check("Exit was 109.", source) is True

    def test_none_values_in_source_are_skipped_safely(self):
        source = {"entry_price": None, "exit_price": 100.0}
        assert numeric_cross_check("Exit at 100.", source) is True


# ─── Deterministic summary (never model-generated) ────────────────────────

class TestBuildSummaryText:
    def test_summary_contains_only_real_trade_values(self):
        trade = {
            "entry_price": 100.0, "exit_price": 108.5, "pnl": 8.5,
            "pnl_pct": 8.5, "exit_reason": "Target Reached", "holding_days": 12,
        }
        summary = _build_summary_text(trade, None)
        assert "100.0" in summary
        assert "108.5" in summary
        assert "Target Reached" in summary
        assert "No linked trade plan" in summary

    def test_summary_includes_plan_fields_when_plan_present(self):
        trade = {"entry_price": 100.0, "exit_price": 108.5, "pnl": 8.5, "pnl_pct": 8.5,
                  "exit_reason": "Target Reached", "holding_days": 12}
        plan = {"planned_entry_price": 99.0, "planned_stop_price": 95.0, "r_target": 2.0}
        summary = _build_summary_text(trade, plan)
        assert "99.0" in summary
        assert "95.0" in summary
        # ST-01 (v9.11): the target is stated as an R multiple.
        assert "2R target" in summary


# ─── ST-04 (BLG-TECH-17, v9.0) — prompt no longer encourages unverifiable
#     cross-trade pattern language ────────────────────────────────────────

class TestFocusAreaPromptExcludesCrossTradeLanguage:
    """BLG-TECH-17: the prompt previously framed the focus area as "a
    pattern in this trade's own plan-vs-reality data", which -- combined
    with the multi-trade journal_context passed as prompt context -- could
    invite the model toward frequency/count claims across trades ("this is
    the Nth time...") that numeric_cross_check() cannot reliably catch (a
    fabricated count either fails the check outright, losing the feature's
    value, or coincidentally matches an unrelated approved number and passes
    despite being an ungrounded guess). Fixed by removing the "pattern"
    framing and explicitly prohibiting cross-trade count/frequency/
    comparison claims in the prompt itself (option (a) from the backlog
    item's two proposed directions)."""

    def test_prompt_does_not_use_pattern_framing(self):
        assert "a pattern in this trade" not in _FOCUS_AREA_SYSTEM

    def test_prompt_explicitly_prohibits_cross_trade_claims(self):
        lowered = _FOCUS_AREA_SYSTEM.lower()
        assert "nth time" in lowered
        assert "across multiple trades" in lowered or "aggregate data" in lowered

    def test_prompt_still_scopes_to_single_trade(self):
        assert "THIS trade only" in _FOCUS_AREA_SYSTEM


class TestNumericCrossCheckCatchesUngroundedFrequencyClaim:
    """Defense in depth (BLG-TECH-17): even if a cross-trade count claim
    slipped past the prompt-level prohibition, numeric_cross_check() must
    still reject a count number that isn't one of the trade's own source
    values."""

    def test_ungrounded_count_not_matching_any_source_value_fails(self):
        source = {"entry_price": 100.0, "exit_price": 108.5, "holding_days": 12}
        text = "This is the 7th time this setup has stopped out early."
        assert numeric_cross_check(text, source) is False


# ─── ST-03 (BLG-BE-108, v9.0) — journal context sources both entry/exit
#     notes and Red Flag Journal events, per Product Owner decision
#     (ESC-EXEC-20260821-01) ───────────────────────────────────────────────

class TestJournalContextForTrade:
    """BLG-BE-108: 'linked journal entries' in ST-06's own AC draws on BOTH
    the trade's entry_note/exit_note (the fields the UI itself labels
    "Trade Journal") and Red Flag Journal events -- not one or the other."""

    _LINKED = {"ticker": "AAPL", "portfolio_id": "pf-1", "position_id": "pos-1",
               "entry_date": "2026-07-02", "exit_date": "2026-07-20"}

    def test_flags_are_read_for_the_trade_not_the_ticker(self):
        """ST-44 (BLG-BE-186): the read is bounded by the trade's own window."""
        with patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[]) as read:
            _journal_context_for_trade(self._LINKED)
        read.assert_called_once_with(self._LINKED)

    def test_a_trade_without_a_position_reads_no_flags(self):
        with patch("services.debrief_service.get_red_flag_events_for_trade") as read:
            assert _journal_context_for_trade({**self._LINKED, "position_id": None}) == "None"
        read.assert_not_called()

    def test_includes_entry_and_exit_notes_when_present(self):
        trade = {"ticker": "AAPL", "entry_note": "Broke out on volume.", "exit_note": "Hit target."}
        with patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[]):
            ctx = _journal_context_for_trade(trade)
        assert "Broke out on volume." in ctx
        assert "Hit target." in ctx

    def test_includes_red_flag_events_when_present(self):
        trade = {**self._LINKED, "entry_note": None, "exit_note": None, **self._LINKED}
        events = [{"event_type": "pre_entry_override"}]
        with patch("services.debrief_service.get_red_flag_events_for_trade", return_value=events):
            ctx = _journal_context_for_trade(trade)
        assert "pre_entry_override" in ctx
        assert "1 flag(s) recorded for this trade" in ctx

    def test_includes_both_sources_together_when_both_present(self):
        trade = {"ticker": "AAPL", "entry_note": "Broke out on volume.", "exit_note": None, **self._LINKED}
        events = [{"event_type": "pre_entry_override"}]
        with patch("services.debrief_service.get_red_flag_events_for_trade", return_value=events):
            ctx = _journal_context_for_trade(trade)
        assert "Broke out on volume." in ctx
        assert "pre_entry_override" in ctx

    def test_blank_or_whitespace_only_notes_are_treated_as_absent(self):
        trade = {"ticker": "AAPL", "entry_note": "   ", "exit_note": ""}
        with patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[]):
            ctx = _journal_context_for_trade(trade)
        assert ctx == "None"

    def test_no_ticker_and_no_notes_returns_none(self):
        trade = {"ticker": None, "entry_note": None, "exit_note": None}
        assert _journal_context_for_trade(trade) == "None"

    def test_red_flag_lookup_failure_does_not_drop_notes(self):
        trade = {"ticker": "AAPL", "entry_note": "Broke out on volume.", "exit_note": None, **self._LINKED}
        with patch("services.debrief_service.get_red_flag_events_for_trade", side_effect=Exception("db down")):
            ctx = _journal_context_for_trade(trade)
        assert "Broke out on volume." in ctx


# ─── Regenerate-then-fallback sequencing (Condition 9) ────────────────────

class TestGenerateTradeDebriefSequencing:
    _TRADE = {
        "id": "trade-1", "portfolio_id": "pf-1", "position_id": None,
        "ticker": "AAPL", "entry_price": 100.0, "exit_price": 108.5,
        "pnl": 8.5, "pnl_pct": 8.5, "exit_reason": "Target Reached",
        "holding_days": 12,
    }

    @patch("services.debrief_service.create_claude_audit_entry")
    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
    @patch("services.debrief_service.get_trade_plans_by_position", return_value=[])
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
    def test_compliant_first_attempt_generates_status_ok(
        self, mock_get_trade, mock_get_plans, mock_red_flags, mock_create_debrief, mock_audit
    ):
        mock_get_trade.return_value = dict(self._TRADE)
        mock_usage = MagicMock(input_tokens=50, output_tokens=20)
        mock_create_debrief.return_value = {
            "summary_text": "x", "focus_area_text": "Your exit at 108.5 matched your plan.",
            "generation_status": "ok", "model_version": "claude-haiku-4-5",
            "prompt_version": "v1.0", "generated_at": None,
        }
        with patch("services.debrief_service._call_claude",
                   return_value=("Your exit at 108.5 matched your plan.", mock_usage)):
            result = generate_trade_debrief("trade-1")

        assert result["generation_status"] == "ok"
        # Compliance outcome must be logged, per Condition 9's third bullet.
        assert mock_audit.call_count == 1
        assert mock_audit.call_args.kwargs["compliance_check_result"] == "pass"

    @patch("services.debrief_service.create_claude_audit_entry")
    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
    @patch("services.debrief_service.get_trade_plans_by_position", return_value=[])
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
    def test_prescriptive_first_attempt_regenerates_then_passes(
        self, mock_get_trade, mock_get_plans, mock_red_flags, mock_create_debrief, mock_audit
    ):
        mock_get_trade.return_value = dict(self._TRADE)
        mock_usage = MagicMock(input_tokens=50, output_tokens=20)
        mock_create_debrief.return_value = {
            "summary_text": "x", "focus_area_text": "Your exit at 108.5 matched your plan.",
            "generation_status": "ok", "model_version": "claude-haiku-4-5",
            "prompt_version": "v1.0", "generated_at": None,
        }
        responses = iter([
            ("You should hold winners longer.", mock_usage),          # attempt 1: violation
            ("Your exit at 108.5 matched your plan.", mock_usage),     # attempt 2: compliant
        ])
        with patch("services.debrief_service._call_claude", side_effect=lambda *a, **k: next(responses)):
            result = generate_trade_debrief("trade-1")

        assert result["generation_status"] == "ok"
        assert mock_audit.call_args.kwargs["compliance_check_result"] == "pass_on_regenerate"

    @patch("services.debrief_service.create_claude_audit_entry")
    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
    @patch("services.debrief_service.get_trade_plans_by_position", return_value=[])
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
    def test_two_consecutive_failures_fall_back_never_persist_bad_text(
        self, mock_get_trade, mock_get_plans, mock_red_flags, mock_create_debrief, mock_audit
    ):
        mock_get_trade.return_value = dict(self._TRADE)
        mock_usage = MagicMock(input_tokens=50, output_tokens=20)
        mock_create_debrief.return_value = {
            "summary_text": "x", "focus_area_text": None,
            "generation_status": "fallback_no_focus_area", "model_version": "claude-haiku-4-5",
            "prompt_version": "v1.0", "generated_at": None,
        }
        responses = iter([
            ("You should hold winners longer.", mock_usage),    # attempt 1: violation
            ("Increase your position size next time.", mock_usage),  # attempt 2 (regenerated): violation again
        ])
        with patch("services.debrief_service._call_claude", side_effect=lambda *a, **k: next(responses)):
            result = generate_trade_debrief("trade-1")

        assert result["generation_status"] == "fallback_no_focus_area"
        assert result["focus_area_text"] is None
        # Never persisted with the non-compliant text on either attempt.
        persisted_kwargs = mock_create_debrief.call_args[0][2]
        assert persisted_kwargs["focus_area_text"] is None
        assert "prescriptive_language_detected" in persisted_kwargs["focus_area_omitted_reason"]
        assert mock_audit.call_args.kwargs["compliance_check_result"].startswith("fail_fallback")
        # Exactly one regeneration -- _call_claude invoked exactly twice, not more.
        assert mock_get_trade.call_count == 1

    @patch("services.debrief_service.create_claude_audit_entry")
    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
    @patch("services.debrief_service.get_trade_plans_by_position", return_value=[])
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
    def test_fail_then_raise_writes_one_model_call_failed_row(
        self, mock_get_trade, mock_get_plans, mock_red_flags, mock_create_debrief, mock_audit
    ):
        # ST-19 (BLG-BE-164, EPIC-03, v9.14): attempt 1 fails compliance and
        # the regeneration raises. One audit row, marked model_call_failed,
        # carrying attempt 1's tokens and cost; no second compliance_check_result=None row.
        mock_get_trade.return_value = dict(self._TRADE)
        mock_create_debrief.side_effect = lambda t, p, d: dict(d, generated_at=None)
        responses = iter([("You should hold winners longer.", MagicMock(input_tokens=50, output_tokens=20))])

        def call(*a, **k):
            try:
                return next(responses)
            except StopIteration:
                raise RuntimeError("down")

        with patch("services.debrief_service._call_claude", side_effect=call):
            result = generate_trade_debrief("trade-1")

        assert result["generation_status"] == "ai_unavailable"
        assert mock_audit.call_count == 1
        row = mock_audit.call_args.kwargs
        assert row["compliance_check_result"] == "model_call_failed"
        assert (row["input_tokens"], row["output_tokens"]) == (50, 20)
        assert row["cost_usd"] == round(50 * 1.00 / 1_000_000 + 20 * 5.00 / 1_000_000, 8)

    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_trade_plans_by_position", return_value=[])
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "")
    def test_no_api_key_falls_back_to_summary_only(self, mock_get_trade, mock_get_plans, mock_create_debrief):
        mock_get_trade.return_value = dict(self._TRADE)
        mock_create_debrief.return_value = {
            "summary_text": "x", "focus_area_text": None,
            "generation_status": "ai_unavailable", "model_version": "claude-haiku-4-5",
            "prompt_version": "v1.0", "generated_at": None,
        }
        result = generate_trade_debrief("trade-1")
        assert result["generation_status"] == "ai_unavailable"
        assert result["focus_area_text"] is None

    @patch("services.debrief_service.get_trade_by_id", return_value=None)
    def test_unknown_trade_raises_value_error(self, mock_get_trade):
        with pytest.raises(ValueError):
            generate_trade_debrief("does-not-exist")


# ─── ST-01 (BLG-BE-152, v9.11) — derived figures: R achieved, stop at exit,
#     entry slippage. Condition 2 ruling (AI Compliance & Governance Officer,
#     agent-mediated, 2026-10-08) binding conditions 1-8. ─────────────────

from services.debrief_service import derive_trade_figures, r_value_check  # noqa: E402

# The three 2026-10-07 production examples (BLG-BE-152 Problem section).
_EX1_TRADE = {
    "id": "t-ex1", "portfolio_id": "pf-1", "position_id": "pos-ex1", "ticker": "MU",
    "market": "US", "entry_price": 926.80, "exit_price": 1058.60, "pnl": 217.56,
    "pnl_pct": 15.80, "exit_reason": "Stop Loss Hit", "holding_days": 16,
}
_EX1_PLAN = {"planned_entry_price": 926.80, "planned_stop_price": 868.00, "r_target": 2.2, "status": "completed"}
# ST-22: the real MU position row (read-only production query, 2026-12-15):
# initial_stop is the strategy's 5xATR stop, not the plan's $868.00.
_EX1_POSITION = {"initial_stop": 702.85, "current_stop": 1055.00}

_EX2_TRADE = {
    "id": "t-ex2", "portfolio_id": "pf-1", "position_id": "pos-ex2", "ticker": "WDC",
    "market": "US", "entry_price": 100.00, "exit_price": 108.64, "pnl": 64.10,
    "pnl_pct": 8.64, "exit_reason": "Stop Loss Hit", "holding_days": 14,
}
_EX2_PLAN = {"planned_entry_price": 100.00, "planned_stop_price": 90.00, "r_target": 2.2, "status": "completed"}
_EX2_POSITION = {"initial_stop": 90.00, "current_stop": 108.00}


class TestDeriveTradeFigures:
    def test_example_1_r_achieved_and_trailing_stop(self):
        f = derive_trade_figures(_EX1_TRADE, _EX1_PLAN, _EX1_POSITION)
        assert f["r_achieved"] == 2.24
        assert f["r_vs_target"] == 0.04
        assert f["stop_at_exit"] == 1055.00
        assert f["trailing_stop_exit"] is True
        assert f["entry_slippage_pct"] == 0.0

    def test_example_2_r_achieved_below_target(self):
        f = derive_trade_figures(_EX2_TRADE, _EX2_PLAN, _EX2_POSITION)
        assert f["r_achieved"] == 0.86
        assert f["r_vs_target"] == -1.34

    def test_missing_initial_stop_leaves_r_not_computed(self):
        # Binding condition 2: no R when entry - stop is unavailable. ST-22:
        # a plan stop would supply it, so this case has a plan without one.
        plan = dict(_EX1_PLAN, planned_stop_price=None)
        f = derive_trade_figures(_EX1_TRADE, plan, None)
        assert f["r_achieved"] is None and f["r_vs_target"] is None
        assert f["r_basis"] is None

    def test_stop_at_or_above_entry_as_initial_stop_leaves_r_not_computed(self):
        plan = dict(_EX1_PLAN, planned_stop_price=None)
        f = derive_trade_figures(_EX1_TRADE, plan, {"initial_stop": 926.80, "current_stop": 1000.0})
        assert f["r_achieved"] is None

    def test_losing_stop_out_is_not_a_trailing_stop(self):
        trade = dict(_EX2_TRADE, exit_price=90.0, pnl=-100.0, pnl_pct=-10.0)
        f = derive_trade_figures(trade, _EX2_PLAN, {"initial_stop": 90.0, "current_stop": 90.0})
        assert f["trailing_stop_exit"] is False
        assert f["r_achieved"] == -1.0

    def test_entry_slippage_against_plan(self):
        trade = dict(_EX2_TRADE, entry_price=101.0)
        f = derive_trade_figures(trade, _EX2_PLAN, _EX2_POSITION)
        assert f["entry_slippage_pct"] == 1.0


class TestSummaryStatesRAndStopAtExit:
    def test_example_1_states_r_vs_target_and_trailing_stop(self):
        f = derive_trade_figures(_EX1_TRADE, _EX1_PLAN, _EX1_POSITION)
        summary = _build_summary_text(_EX1_TRADE, _EX1_PLAN, f)
        assert "+2.24R against a 2.2R target" in summary
        assert "trailing stop (raised from $702.85 to $1,055.00) was hit" in summary
        assert "Entered at the planned $926.80" in summary
        # The entry price is not repeated when it matched the plan.
        assert summary.count("926.80") == 1
        assert "+£217.56" in summary and "+15.80%" in summary
        assert "after 16 days" in summary

    def test_example_2_states_r_below_target(self):
        f = derive_trade_figures(_EX2_TRADE, _EX2_PLAN, _EX2_POSITION)
        summary = _build_summary_text(_EX2_TRADE, _EX2_PLAN, f)
        assert "+0.86R against a 2.2R target" in summary
        assert "trailing stop" in summary

    def test_example_3_profitable_stop_loss_hit_is_described_as_trailing_stop(self):
        f = derive_trade_figures(_EX1_TRADE, _EX1_PLAN, _EX1_POSITION)
        summary = _build_summary_text(_EX1_TRADE, _EX1_PLAN, f)
        assert "trailing stop" in summary
        assert "contradict" not in summary.lower()

    def test_r_not_recorded_is_stated_when_initial_stop_missing(self):
        plan = dict(_EX1_PLAN, planned_stop_price=None)
        f = derive_trade_figures(_EX1_TRADE, plan, None)
        summary = _build_summary_text(_EX1_TRADE, plan, f)
        assert "R achieved is not recorded" in summary
        assert "R against" not in summary


class TestNumericCheckAcceptsDerivedR:
    _SOURCE = {
        "entry_price": 926.80, "exit_price": 1058.60, "pnl": 217.56, "pnl_pct": 15.80,
        "holding_days": 16, "planned_entry_price": 926.80, "planned_stop_price": 868.00,
        "r_target": 2.2, "initial_stop": 868.00, "stop_at_exit": 1055.00,
        "r_achieved": 2.24, "r_vs_target": 0.04, "entry_slippage_pct": 0.0,
    }

    def test_focus_area_citing_r_achieved_passes(self):
        text = "This trade exited at 2.24R against a 2.2R target when the trailing stop at 1055.00 was hit."
        assert numeric_cross_check(text, self._SOURCE)
        assert r_value_check(text, self._SOURCE)

    def test_fabricated_r_value_still_fails(self):
        # Binding condition 4.
        text = "This trade exited at 2.5R."
        assert not (numeric_cross_check(text, self._SOURCE) and r_value_check(text, self._SOURCE))

    def test_coarse_rounding_of_r_fails_r_check(self):
        # Binding condition 8: "2R" would pass the value-only check via the
        # 0 dp rounding of 2.24, but an R multiple must match exactly.
        text = "This trade exited at 2R."
        assert numeric_cross_check(text, self._SOURCE)
        assert not r_value_check(text, self._SOURCE)

    def test_known_limitation_r_equal_to_target_value_passes(self):
        # Binding condition 8, recorded known limitation: the check compares
        # values, so "achieved 2.2R" passes because 2.2 is the target.
        assert r_value_check("This trade achieved 2.2R.", self._SOURCE)


class TestPromptIncludesTrailingStopContext:
    @patch("services.debrief_service.create_claude_audit_entry")
    @patch("services.debrief_service.create_trade_debrief")
    @patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
    @patch("services.debrief_service.get_position_by_id")
    @patch("services.debrief_service.get_trade_plans_by_position")
    @patch("services.debrief_service.get_trade_by_id")
    @patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
    def test_profitable_stop_loss_hit_prompt_includes_trailing_stop_at_exit(
        self, mock_get_trade, mock_get_plans, mock_get_position, mock_red_flags, mock_create_debrief, mock_audit
    ):
        mock_get_trade.return_value = dict(_EX1_TRADE)
        mock_get_plans.return_value = [dict(_EX1_PLAN)]
        mock_get_position.return_value = dict(_EX1_POSITION)
        mock_create_debrief.return_value = {
            "summary_text": "x", "focus_area_text": "y", "generation_status": "ok",
            "model_version": "m", "prompt_version": "v1.2", "generated_at": None,
        }
        captured = {}

        def fake_call(system, user, *a, **k):
            captured["system"], captured["user"] = system, user
            return ("This trade exited at 2.24R when the trailing stop at 1055.00 was hit.",
                    MagicMock(input_tokens=1, output_tokens=1))

        with patch("services.debrief_service._call_claude", side_effect=fake_call):
            generate_trade_debrief("t-ex1")

        user = captured["user"]
        assert "Exit reason: Stop Loss Hit" in user
        assert "Stop at exit, the stop level recorded on the position, not the exit price (USD): 1055.0" in user
        assert "Initial stop level (USD): 702.85" in user
        assert "Exit was a trailing stop above entry (computed): yes" in user
        assert "R achieved (computed): 2.24" in user
        assert "Holding days: 16" in user
        assert "trailing stop that locked in a profit" in captured["system"]
        # The position read is read-only (binding condition 6) and the
        # derived R reaches the persisted debrief's compliance outcome.
        mock_get_position.assert_called_once_with("pos-ex1")
        assert mock_audit.call_args.kwargs["compliance_check_result"] == "pass"
        assert mock_audit.call_args.kwargs["prompt_version"] == "v1.4"


# ─── ST-22 (BLG-BE-226, v9.19) — R achieved and the R target on one basis ──
# Ruling DEL-20261215-02 (Metrics Definitions & Analytics Owner, 2026-12-15).
# Real production rows (read-only query, 2026-12-15): positions.initial_stop
# is the 5xATR stop; trade_plans.planned_stop_price is the user's stop.

_MU_TRADE = {"id": "t-mu", "portfolio_id": "pf-1", "position_id": "pos-mu", "ticker": "MU",
             "market": "US", "entry_price": 926.80, "exit_price": 1058.60,
             "exit_reason": "Stop Loss Hit", "holding_days": 16}
_MU_PLAN = {"planned_entry_price": 926.80, "planned_stop_price": 868.00, "r_target": 2.2, "status": "completed"}
_MU_POSITION = {"initial_stop": 702.85, "current_stop": 1010.73}


class TestRMeasuredFromThePlanStop:
    def test_mu_is_reported_against_its_target_from_the_plan_stop(self):
        f = derive_trade_figures(_MU_TRADE, _MU_PLAN, _MU_POSITION)
        # (1058.60 - 926.80) / (926.80 - 868.00) = 131.80 / 58.80 = 2.2415
        assert f["r_achieved"] == 2.24
        assert f["r_vs_target"] == 0.04
        assert f["r_basis"] == "planned_stop" and f["r_stop"] == 868.00
        summary = _build_summary_text(_MU_TRADE, _MU_PLAN, f)
        assert "+2.24R against a 2.2R target, measured from your planned stop of $868.00" in summary
        assert "0.59R" not in summary
        # The planned stop is not repeated in the plan sentence.
        assert summary.count("$868.00") == 1
        # ST-17 (v9.20, T = 2%): MU's recorded stop ($1,010.73) is 4.7% below
        # the exit, so it is not named as hit; the exit reason is stated.
        assert "exited at $1,058.60 (Stop Loss Hit) after 16 days." in summary
        # Within T, the trailing sentence still starts from the position's
        # own initial stop.
        near = _build_summary_text(dict(_MU_TRADE, exit_price=1020.00), _MU_PLAN,
                                   derive_trade_figures(dict(_MU_TRADE, exit_price=1020.00), _MU_PLAN, _MU_POSITION))
        assert "raised from $702.85 to $1,010.73" in near

    @pytest.mark.parametrize("ticker,entry,exit_price,initial,planned,expected", [
        ("SNDK", 1571.00, 1684.14, 1046.47, 1440.00, 0.86),
        ("INTC", 93.14, 105.50, 60.83, 85.00, 1.52),
    ])
    def test_other_production_trades_use_the_plan_stop(self, ticker, entry, exit_price, initial, planned, expected):
        trade = dict(_MU_TRADE, ticker=ticker, entry_price=entry, exit_price=exit_price)
        plan = dict(_MU_PLAN, planned_entry_price=entry, planned_stop_price=planned)
        f = derive_trade_figures(trade, plan, {"initial_stop": initial, "current_stop": initial})
        assert f["r_achieved"] == expected

    def test_a_trade_with_no_plan_keeps_its_initial_stop_r(self):
        f = derive_trade_figures(_MU_TRADE, None, _MU_POSITION)
        # 131.80 / 223.95 = 0.5885
        assert f["r_achieved"] == 0.59
        assert f["r_basis"] == "initial_stop"
        summary = _build_summary_text(_MU_TRADE, None, f)
        assert "+0.59R achieved" in summary
        assert "measured from" not in summary

    @pytest.mark.parametrize("plan_change", [
        {"planned_stop_price": None},          # no plan stop
        {"planned_stop_price": 926.80},        # plan stop at entry
        {"planned_stop_price": 950.00},        # plan stop above entry
        {"r_target": None},                    # no R target to compare with
        {"r_target": 0},                       # placeholder target
        {"planned_stop_price": 0},             # placeholder stop
        {"planned_stop_price": -5.0},          # negative stop
        {"status": "abandoned"},               # a plan that was never followed
    ])
    def test_a_plan_without_a_usable_stop_and_target_keeps_the_initial_stop(self, plan_change):
        plan = dict(_MU_PLAN, **plan_change)
        f = derive_trade_figures(_MU_TRADE, plan, _MU_POSITION)
        assert f["r_achieved"] == 0.59
        assert f["r_basis"] == "initial_stop"
        assert "measured from" not in _build_summary_text(_MU_TRADE, plan, f)

    def test_plan_stop_basis_needs_no_position_row(self):
        f = derive_trade_figures(_MU_TRADE, _MU_PLAN, None)
        assert f["r_achieved"] == 2.24 and f["r_basis"] == "planned_stop"

    def test_a_losing_trade_on_the_plan_stop(self):
        trade = dict(_MU_TRADE, exit_price=868.00, exit_reason="Manual Exit")
        f = derive_trade_figures(trade, _MU_PLAN, _MU_POSITION)
        assert f["r_achieved"] == -1.0
        assert f["r_vs_target"] == -3.2


@patch("services.debrief_service.create_claude_audit_entry")
@patch("services.debrief_service.create_trade_debrief")
@patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
@patch("services.debrief_service.get_position_by_id")
@patch("services.debrief_service.get_trade_plans_by_position")
@patch("services.debrief_service.get_trade_by_id")
@patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
def test_focus_area_prompt_gets_the_same_plan_stop_figures(
    mock_get_trade, mock_get_plans, mock_get_position, mock_red_flags, mock_create_debrief, mock_audit
):
    mock_get_trade.return_value = dict(_MU_TRADE, pnl=217.56, pnl_pct=15.80)
    mock_get_plans.return_value = [dict(_MU_PLAN)]
    mock_get_position.return_value = dict(_MU_POSITION)
    mock_create_debrief.return_value = {
        "summary_text": "x", "focus_area_text": "y", "generation_status": "ok",
        "model_version": "m", "prompt_version": "v1.2", "generated_at": None,
    }
    captured = {}

    def fake_call(system, user, *a, **k):
        captured["user"] = user
        return ("This trade reached 2.24R against its 2.2R target.", MagicMock(input_tokens=1, output_tokens=1))

    with patch("services.debrief_service._call_claude", side_effect=fake_call):
        generate_trade_debrief("t-mu")

    user = captured["user"]
    assert "R achieved (computed): 2.24" in user
    assert "R achieved minus R target (computed): 0.04" in user
    assert "R achieved is measured from (computed): the planned stop" in user
    assert "0.59" not in user
    assert "+2.24R against a 2.2R target, measured from your planned stop of $868.00" in str(mock_create_debrief.call_args)


@pytest.mark.parametrize("plans,expected_stop", [
    # The closed plan is chosen over a newer draft (no "completed" status exists).
    ([{"status": "draft", "planned_stop_price": 900.0, "r_target": 2.2, "planned_entry_price": 926.80},
      dict(_MU_PLAN, status="closed")], "$868.00"),
    # An abandoned plan is passed over for one that was kept.
    ([dict(_MU_PLAN, status="abandoned", planned_stop_price=900.0),
      dict(_MU_PLAN, status="entry_conditions_set")], "$868.00"),
])
@patch("services.debrief_service.create_claude_audit_entry")
@patch("services.debrief_service.create_trade_debrief")
@patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
@patch("services.debrief_service.get_position_by_id")
@patch("services.debrief_service.get_trade_plans_by_position")
@patch("services.debrief_service.get_trade_by_id")
@patch("services.debrief_service.ANTHROPIC_API_KEY", "")
def test_the_debrief_uses_the_traded_plan(
    mock_get_trade, mock_get_plans, mock_get_position, mock_red_flags, mock_create_debrief, mock_audit,
    plans, expected_stop,
):
    mock_get_trade.return_value = dict(_MU_TRADE, pnl=217.56, pnl_pct=15.80)
    mock_get_plans.return_value = plans
    mock_get_position.return_value = dict(_MU_POSITION)
    mock_create_debrief.return_value = {"summary_text": "x", "generation_status": "ai_unavailable"}
    generate_trade_debrief("t-mu")
    assert f"measured from your planned stop of {expected_stop}" in str(mock_create_debrief.call_args)


# ─── ST-23 (BLG-AI-35, v9.19) — numbers from the trade's own notes ────────
# strategy_rules.md §13.2 (AI text that describes the user's data, naming the
# post-trade debrief) and the §13.5 attestation row for the ST-06 §13 review
# (decisions--2026-08-17__release-v8.9--ST-06-section13-review.md, CONDITIONAL),
# Condition 2: numbers must be "taken directly from the trade_plans/
# trade_history/SI-02 data passed into the prompt". entry_note/exit_note are
# trade_history data passed into the prompt, so a number repeated from them is
# sourced; a number calculated from them is not. Ruling 2026-12-15 (AI
# Compliance & Governance Officer), docs/ops/debrief_numeric_check_failures_20261215.md.
# §13.2's no-parameter-change rule is unaffected: the prescriptive scan runs
# unchanged on every output.

from services.debrief_service import note_numbers, unmatched_numbers  # noqa: E402

# The real SNDK 2026-06-23 row (production, read-only, 2026-12-15).
_SNDK = {
    "entry_price": 1682.4, "exit_price": 2003.01, "pnl": 253.73, "pnl_pct": 20.14, "holding_days": 14,
    "entry_note": "signal - momentum",
    "exit_note": ("I entered at $1,682.40 on June 9 and sold at $2,003.01 on June 23 — a 19.1% gain in 14 days. "
                  "SNDK surged on explosive earnings, analyst upgrades and an AI-driven NAND shortage. The stock "
                  "peaked at $2,354.39, meaning I exited $351 below the high."),
}
_SNDK_SOURCE = {"entry_price": 1682.4, "exit_price": 2003.01, "pnl": 253.73, "pnl_pct": 20.14,
                "holding_days": 14, "initial_stop": 1003.33, "stop_at_exit": 2048.82}


class TestNoteNumbersAreSourced:
    def test_only_amounts_and_percentages_are_taken_from_the_notes(self):
        assert note_numbers(_SNDK) == {"$|1682.40", "$|2003.01", "%|19.1", "$|2354.39", "$|351"}

    @pytest.mark.parametrize("text,ok", [
        ("Peaked at $2,354.39.", True),
        ("Peaked at 2354.39.", True),               # a decimal amount may be written bare
        ("Peaked at £2,354.39.", False),            # never in another currency
        ("A 19.1% gain.", True),
        ("A 19.1 gain.", False),                    # the note's 19.1 is a percentage
        ("A 19.1 % gain.", False),                  # spaced symbol: fails closed
        ("Exited $351 below the high.", True),
        ("Exited 351 below the high.", False),      # whole amount written bare: fails closed
        ("It sold on June 23.", False),             # dates are not taken from the notes
        ("A 23% gain.", False),
        ("Held 23 trading days.", False),
        ("Up 23 dollars.", False),
        ("Up 23p.", False),
        ("A 23\u2013day hold.", False),
        ("Held 14 days.", True),                    # holding_days is a source value, not a note number
        ("Held 9 days.", False),                    # "June 9" in the note does not count
        ("Gave back $351 more than the peak.", True),      # "more" is not the "m" multiplier
        ("Bought at $1,682.40, then sold.", True),        # thousands comma, trailing comma
        ("It rallied 19.1% to $351 below the peak.", True),  # two plain numbers, not a range
    ])
    def test_a_note_number_needs_its_symbol(self, text, ok):
        assert numeric_cross_check(text, _SNDK_SOURCE, note_numbers(_SNDK)) is ok

    @pytest.mark.parametrize("note,text", [
        ("Exited June 23 - shares looked weak", "It sold 23 shares."),        # fourth review pass
        ("Sold on June 23, shares then fell 10%", "It sold 23 shares."),
        ("Exited 2026-06-23 after earnings", "It took (23 trading days)."),
        ("Entry 9/6, exit 23/6", "It took (6 weeks)."),
        ("Bought at 23", "It gained at 23 dollars."),
        ("Gave back $1.2k from the peak", "The stop sat $1.2 below the peak."),   # fifth review pass
        ("Gave back $1.2k from the peak", "It held 1.2 weeks."),
        ("A $2.4m position", "It rose $2.4."),
        ("A $2.4 million position", "It held 2.4 weeks."),                    # sixth review pass
        ("Gave back $1.2 k", "The stop sat $1.2 below."),
        ("Range $1.2-1.5k", "The stop sat $1.2 below."),
        ("A $3 bn company", "It rose $3."),
        ("Stop was $1.2 below", "A $1.2k loss."),                             # multiplier in the output
        ("Stop was $1.2 below", "A $1.2 million loss."),
        ("Up 5%", "Up 5%pts."),
        ("paid $1.2 slippage", "A $1.2-million position."),                  # seventh review pass
        ("Up 19.1%", "Up 19.1%-points."),
        ("paid $1.2 slippage", "A $1.2 MM position."),
        ("paid $1.2 slippage", "A $1.2 mil position."),
        ("paid $1.2 slippage", "A $1.2 b position."),
        ("paid $1.2 slippage", "A $1.2 trillion position."),
        ("paid $1.2 slippage", "A $1.2 thousands position."),
        ("paid $1.2 slippage", "A $1.2 lakh position."),
        ("paid $1.2 slippage", "Between $1.2\u2013$1.5k."),
        ("paid $1.2 slippage", "Between $1.2 to 1.5k."),
        ("paid $1.2 slippage", "Between $1.2/1.5k."),
        ("a $19.10 stop", "Down 19.10 %."),
        ("a $19.10 stop", "Down 19.10 percent."),
        ("a $19.10 stop", "Down 19.10 cents."),
        ("a $19.10 stop", "Down 19.10 bps."),
        ("paid $1.2 slippage", "A $1.2 x return."),
        ("adds at $12,13 and 14", "Added at $1,213."),                     # not thousands commas
        ("risk 2,5% total", "Risk was 25%."),
        ("gain $50, stop 19.1%", "A $-50 result."),                         # sign is compared
        ("gain $50, stop 19.1%", "Down -19.1%."),
        ("paid $1.2 slippage", "A $1.2\u200bk loss."),                      # invisible character
        ("risk was $2.50 per share", "The stop sat 2.50 ATR below entry."),   # eighth review pass
        ("risk was $2.50 per share", "It held 2.50 weeks."),
        ("risk was $2.5 per share", "The stop sat 2.5 below entry."),         # one decimal: not bare
    ])
    def test_a_note_date_or_count_never_passes_as_another_quantity(self, note, text):
        trade = {"entry_note": None, "exit_note": note}
        assert not numeric_cross_check(text, _SNDK_SOURCE, note_numbers(trade))

    def test_a_number_repeated_from_the_note_passes(self):
        text = "The stock peaked at $2,354.39, $351 above where this trade exited."
        assert not numeric_cross_check(text, _SNDK_SOURCE)          # before ST-23
        assert numeric_cross_check(text, _SNDK_SOURCE, note_numbers(_SNDK))
        assert unmatched_numbers(text, _SNDK_SOURCE, note_numbers(_SNDK)) == {"numeric": [], "r": []}

    @pytest.mark.parametrize("calculated", [
        "351.38",   # 2354.39 - 2003.01, calculated by the model in the reproduction
        "2354.4",   # a rounding of a note number: note numbers pass only as written
        "2354",
        "19",
        "671.99",   # 2354.39 - 1682.40
    ])
    def test_a_number_not_in_the_inputs_still_fails(self, calculated):
        text = f"The stock peaked {calculated} above the exit."
        assert not numeric_cross_check(text, _SNDK_SOURCE, note_numbers(_SNDK))
        assert unmatched_numbers(text, _SNDK_SOURCE, note_numbers(_SNDK))["numeric"] == [calculated]

    def test_computed_figures_keep_their_roundings(self):
        # pnl_pct 20.14 still passes as 20.1 and 20 (source values, unchanged).
        assert numeric_cross_check("A 20% gain, 20.1% exactly 20.14%.", _SNDK_SOURCE, note_numbers(_SNDK))

    def test_an_r_multiple_from_a_note_still_fails_the_r_check(self):
        trade = dict(_SNDK, exit_note="This was a 3.5R trade.")
        source = dict(_SNDK_SOURCE, r_achieved=0.86, r_target=2.2, r_vs_target=-1.34)
        text = "This was a 3.5R trade."
        # An R multiple has no $/£/% symbol, so it is not taken from the note,
        # and it still has to equal a computed R figure.
        assert not numeric_cross_check(text, source, note_numbers(trade))
        assert not r_value_check(text, source)
        assert unmatched_numbers(text, source, note_numbers(trade)) == {"numeric": ["3.5"], "r": ["3.5"]}

    def test_no_notes_adds_nothing(self):
        assert note_numbers({"entry_note": None, "exit_note": ""}) == frozenset()

    def test_unmatched_numbers_returns_numbers_not_text(self):
        out = unmatched_numbers("Peak 351.38, then a 2.2R stop.", _SNDK_SOURCE)
        assert out == {"numeric": ["351.38", "2.2"], "r": ["2.2"]}


@pytest.mark.parametrize("model_text,shown", [
    ("The stock peaked at $2,354.39 after this trade exited at $2,003.01.", True),   # note number
    ("The stock peaked $351.38 above this trade's exit.", False),                     # calculated
])
@patch("services.debrief_service.create_claude_audit_entry")
@patch("services.debrief_service.create_trade_debrief")
@patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[])
@patch("services.debrief_service.get_position_by_id")
@patch("services.debrief_service.get_trade_plans_by_position")
@patch("services.debrief_service.get_trade_by_id")
@patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key")
def test_generate_debrief_checks_against_the_trade_notes(
    mock_get_trade, mock_get_plans, mock_get_position, mock_red_flags, mock_create_debrief, mock_audit,
    model_text, shown, capsys,
):
    mock_get_trade.return_value = dict(_SNDK, id="t-sndk", portfolio_id="pf-1", position_id="pos-sndk",
                                       ticker="SNDK", market="US", exit_reason="Trailing Stop")
    mock_get_plans.return_value = []
    mock_get_position.return_value = {"initial_stop": 1003.33, "current_stop": 2048.82}
    mock_create_debrief.side_effect = lambda tid, pid, rec: rec
    with patch("services.debrief_service._call_claude",
               return_value=(model_text, MagicMock(input_tokens=1, output_tokens=1))):
        generate_trade_debrief("t-sndk")
    saved = mock_create_debrief.call_args.args[2]
    assert bool(saved["focus_area_text"]) is shown
    log = capsys.readouterr().out
    if not shown:
        assert saved["focus_area_omitted_reason"] == "numeric_cross_check_failed"
        # The log names the number, never the sentence.
        assert "['351.38']" in log
        assert "peaked" not in log


@pytest.mark.parametrize("note,text", [
    ("down \u2212$120 on day one", "It was down \u2212$120 on day one."),     # typographic minus, both sides
    ("down \u22125.2% on day one", "It was down \u22125.2%."),
    ("pnl $-120", "A loss of -$120."),                                       # minus before or after the symbol
    ("pnl -$120", "A loss of $-120."),
    ("stopped at $250, or 2.5x the planned risk", "It stopped at $250, or 2.5x the planned risk."),
    ("a $45.20 - 1x ATR stop", "The stop was $45.20."),                       # not a range: no size word
    ("stopped at $250 and 3 points below", "It stopped at $250."),
    ("target $45.20 to 50 percent", "The target was $45.20."),
    ("peaked at $2,354.39", "It peaked at 2354.39 during the hold."),        # bare two-decimal amount
])
def test_a_correctly_repeated_note_amount_passes(note, text):
    """ST-23 eighth review pass: realistic sentences repeating a note
    amount must pass (2.5x, 3 and 50 are allowed source values here)."""
    source = {"exit_price": 100.0, "r_achieved": 2.5, "holding_days": 3, "pnl_pct": 50}
    trade = {"entry_note": note, "exit_note": None}
    assert numeric_cross_check(text, source, note_numbers(trade)), unmatched_numbers(text, source, note_numbers(trade))


# ─── ST-14 (BLG-AI-41, v9.20) — every prompt figure carries its unit ────────
# Figures from the v9.19 production regeneration record
# (docs/ops/debrief_numeric_check_failures_20261215.md): DELL 2026-09-24
# entered at $548.50 with a $500 plan stop and exited at $540.50 under a
# $548.50 stop, with a +£0.29 GBP P&L (the exchange rate moved); SNDK
# 2026-06-23 filled at $2,003.01 under a $2,048.82 stop at exit.

def _capture_prompt(trade, plans, position):
    captured = {}

    def fake_call(system, user, *a, **k):
        captured["system"], captured["user"] = system, user
        return ("The exit came 5 days after entry.", MagicMock(input_tokens=1, output_tokens=1))

    with patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key"), \
         patch("services.debrief_service.get_trade_by_id", return_value=dict(trade)), \
         patch("services.debrief_service.get_trade_plans_by_position", return_value=plans), \
         patch("services.debrief_service.get_position_by_id", return_value=dict(position)), \
         patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[]), \
         patch("services.debrief_service.create_trade_debrief", return_value={
             "summary_text": "x", "focus_area_text": None, "generation_status": "ok",
             "model_version": "m", "prompt_version": "v1.4", "generated_at": None}), \
         patch("services.debrief_service.create_claude_audit_entry") as audit, \
         patch("services.debrief_service._call_claude", side_effect=fake_call):
        generate_trade_debrief(trade["id"])
    captured["audit"] = audit
    return captured


_DELL_TRADE = {"id": "t-dell", "portfolio_id": "pf-1", "position_id": "pos-dell", "ticker": "DELL",
               "market": "US", "entry_price": 548.50, "exit_price": 540.50, "exit_reason": "Stop Loss Hit",
               "holding_days": 5, "pnl": 0.29, "pnl_pct": 0.05,
               "exit_note": "Price dropped $24 from the high before the stop."}
_DELL_PLAN = {"planned_entry_price": 548.50, "planned_stop_price": 500.0, "r_target": 2.0, "status": "closed"}
_DELL_POSITION = {"initial_stop": 500.0, "current_stop": 548.50}


class TestPromptLabelsEveryFigure:
    def test_us_trade_labels_prices_usd_and_pnl_gbp(self):
        c = _capture_prompt(_DELL_TRADE, [dict(_DELL_PLAN)], _DELL_POSITION)
        user = c["user"]
        assert "Price currency: USD" in user
        assert "Entry price (USD): 548.5" in user
        assert "Planned stop level (USD): 500.0" in user
        assert "Exit price, the price the position was sold at (USD): 540.5" in user
        assert "P&L in GBP, the account currency (includes any exchange-rate move): 0.29" in user
        assert "P&L % (return on the GBP cost): 0.05" in user
        assert "Stop at exit, the stop level recorded on the position, not the exit price (USD): 548.5" in user
        assert ("Journal context (the trader's own words and system flags; a figure in a note "
                "belongs to the note, not to the recorded P&L or exit): Exit note:") in user
        # No bare, unlabelled figure lines remain.
        assert "fill" not in user  # entry_price is the user's entry, not the broker fill
        for bare in ("\nP&L: ", "\nP&L %: ", "\nExit price: ", "\nStop at exit: ", "\nActual entry: "):
            assert bare not in user

    def test_system_prompt_states_the_three_rules(self):
        system = _capture_prompt(_DELL_TRADE, [dict(_DELL_PLAN)], _DELL_POSITION)["system"]
        assert "never a price move" in system
        assert "never give it as the exit price" in system
        assert "attribute it to the note" in system

    def test_uk_and_unknown_market_currency(self):
        uk = dict(_DELL_TRADE, market="UK", ticker="BARC")
        assert "Exit price, the price the position was sold at (GBP): 540.5" in _capture_prompt(uk, [], _DELL_POSITION)["user"]
        unknown = dict(_DELL_TRADE, market=None)
        assert ("Exit price, the price the position was sold at (the trade's price currency): 540.5"
                in _capture_prompt(unknown, [], _DELL_POSITION)["user"])

    def test_sndk_fill_and_stop_are_separate_lines(self):
        trade = {"id": "t-sndk", "portfolio_id": "pf-1", "position_id": "pos-sndk", "ticker": "SNDK",
                 "market": "US", "entry_price": 1500.0, "exit_price": 2003.01, "exit_reason": "Trailing Stop",
                 "holding_days": 30, "pnl": 250.0, "pnl_pct": 30.0}
        user = _capture_prompt(trade, [], {"initial_stop": 1300.0, "current_stop": 2048.82})["user"]
        assert "Exit price, the price the position was sold at (USD): 2003.01" in user
        assert "not the exit price (USD): 2048.82" in user

    def test_prompt_version_bumped_and_number_check_unchanged(self):
        from services import debrief_service
        c = _capture_prompt(_DELL_TRADE, [dict(_DELL_PLAN)], _DELL_POSITION)
        assert debrief_service.PROMPT_VERSION == "v1.4"
        assert c["audit"].call_args.kwargs["prompt_version"] == "v1.4"
        # Condition 2 unchanged: a figure the prompt does not give still fails,
        # and the note's "$24" still passes only as the note marks it.
        source = {"exit_price": 540.5, "pnl": 0.29, "stop_at_exit": 548.5}
        notes = note_numbers(_DELL_TRADE)
        assert not numeric_cross_check("It exited at $48.50 below the stop.", source, notes)
        assert numeric_cross_check("Your exit note mentions a $24 drop.", source, notes)


# ─── ST-17 (BLG-BE-246, v9.20) — a stop is named as hit only within T ────────
# Ruling ESC-EXEC-20261221-01 (Metrics Definitions & Analytics Owner,
# 2026-12-21): T = 2%, inclusive. Real figures: INTC exit 2026-09-08
# (production read 2026-12-17, docs/ops/debrief_numeric_check_failures_20261215.md
# and metrics_definitions.md §Debrief R Achieved Against the Plan Target);
# DELL exit 2026-09-24 (same record).
from services.debrief_service import STOP_HIT_TOLERANCE, _build_summary_text  # noqa: E402

_INTC_TRADE = {"id": "t-intc", "portfolio_id": "pf-1", "position_id": "pos-intc", "ticker": "INTC",
               "market": "US", "entry_price": 93.14, "exit_price": 105.50, "exit_reason": "Trailing Stop",
               "holding_days": 20, "pnl": 40.0, "pnl_pct": 12.0}
_INTC_PLAN = {"planned_entry_price": 93.14, "planned_stop_price": 85.0, "r_target": 2.2, "status": "closed"}
_INTC_POSITION = {"initial_stop": 60.83, "current_stop": 60.83}


def _summary(trade, plan, position):
    return _build_summary_text(trade, plan, derive_trade_figures(trade, plan, position))


class TestStopNamedOnlyWhenItClosedTheTrade:
    def test_tolerance_is_two_percent(self):
        assert STOP_HIT_TOLERANCE == 0.02

    def test_intc_does_not_say_the_6083_stop_was_hit(self):
        text = _summary(_INTC_TRADE, _INTC_PLAN, _INTC_POSITION)
        assert "was hit" not in text
        assert "$60.83" not in text
        assert "exited at $105.50 (Trailing Stop) after 20 days." in text
        # R is unchanged by ST-17 (plan stop basis, ST-22).
        assert "+1.52R against a 2.2R target" in text

    def test_dell_exit_under_its_stop_still_says_it_was_hit(self):
        text = _summary(_DELL_TRADE, _DELL_PLAN, _DELL_POSITION)
        assert "exited at $540.50 when the stop at $548.50 was hit after 5 days." in text

    @pytest.mark.parametrize("exit_price,named", [
        (100.0, True),     # exit = stop
        (102.0, True),     # exit = stop x (1 + T): inclusive
        (102.01, False),   # just above the boundary
        (95.0, True),      # gap below the stop
    ])
    def test_boundary(self, exit_price, named):
        trade = dict(_DELL_TRADE, entry_price=110.0, exit_price=exit_price, exit_reason="Stop Loss Hit")
        text = _summary(trade, None, {"initial_stop": 100.0, "current_stop": 100.0})
        assert ("when the stop at $100.00 was hit" in text) is named
        if not named:
            assert f"exited at ${exit_price:,.2f} (Stop Loss Hit) after 5 days." in text

    def test_non_exact_boundary_548_50(self):
        # 548.50 x 1.02 = 559.47 is a float 559.47000...; still inclusive.
        trade = dict(_DELL_TRADE, entry_price=500.0, exit_price=559.47)
        text = _summary(trade, None, {"initial_stop": 450.0, "current_stop": 548.50})
        assert "was hit" in text

    def test_trailing_branch_follows_the_tolerance(self):
        # Stop above entry (a trailed stop), exit far above it: not named.
        trade = dict(_DELL_TRADE, entry_price=500.0, exit_price=600.0, exit_reason="Stop Loss Hit")
        figures = derive_trade_figures(trade, None, {"initial_stop": 450.0, "current_stop": 520.0})
        assert figures["trailing_stop_exit"] is False and figures["stop_was_exit_level"] is False
        text = _build_summary_text(trade, None, figures)
        assert "exited at $600.00 (Stop Loss Hit)" in text and "trailing stop" not in text
        # ...and within T it is the trailing sentence, unchanged.
        trade = dict(trade, exit_price=525.0)
        text = _summary(trade, None, {"initial_stop": 450.0, "current_stop": 520.0})
        assert "when the trailing stop (raised from $450.00 to $520.00) was hit" in text

    def test_null_stop_and_non_stop_exit_unchanged(self):
        text = _summary(_INTC_TRADE, None, {"initial_stop": 60.83, "current_stop": None})
        assert "(exit reason: Trailing Stop)" in text
        manual = dict(_INTC_TRADE, exit_reason="Manual Exit")
        figures = derive_trade_figures(manual, None, _INTC_POSITION)
        assert figures["stop_was_exit_level"] is None
        assert "(exit reason: Manual Exit)" in _build_summary_text(manual, None, figures)

    def test_prompt_says_the_recorded_stop_was_not_the_exit_level(self):
        user = _capture_prompt(_INTC_TRADE, [dict(_INTC_PLAN)], _INTC_POSITION)["user"]
        assert "The recorded stop at exit is the level this stop exit closed at (computed): no, the exit was well above it" in user
        assert "Exit was a trailing stop above entry (computed): no" in user
        dell = _capture_prompt(_DELL_TRADE, [dict(_DELL_PLAN)], _DELL_POSITION)
        assert "closed at (computed): yes" in dell["user"]
        assert "never say that stop was hit" in dell["system"]
        # Review (high): the trailing-stop rule is conditional on the flag, so
        # it no longer tells the model to call MU/INTC-shaped exits trailing.
        assert "When the data says the exit was a trailing stop above entry" in dell["system"]
        assert 'A "Stop Loss Hit" exit whose stop at exit is above' not in dell["system"]
        manual = dict(_DELL_TRADE, exit_reason="Manual Exit")
        assert "closed at (computed): not applicable" in _capture_prompt(manual, [], _DELL_POSITION)["user"]


# ─── Prompt v1.4 and the focus-sentence output checks (v9.21) ─────────────
# ST-32 (BLG-AI-44), ST-33 (BLG-AI-41), ST-34 (BLG-AI-45), ST-35 (BLG-AI-36);
# rulings DEL-20261223-08 and -10. STX 2026-07-02: stop $1,045.26, exit
# $900.00, 10 days, -20.61% (the BLG-AI-36 record).
from services.debrief_service import EXIT_IN_GRACE, stop_blame_found  # noqa: E402

_STX_TRADE = {"id": "t-stx", "portfolio_id": "pf-1", "position_id": "pos-stx", "ticker": "STX",
              "market": "US", "entry_price": 1133.66, "exit_price": 900.0, "exit_reason": "Stop Loss Hit",
              "holding_days": 10, "pnl": -210.0, "pnl_pct": -20.61, "exit_date": "2026-07-02"}
_STX_POSITION = {"initial_stop": 1045.26, "current_stop": 1045.26, "status": "closed", "exit_date": date(2026, 7, 2)}
_STX_SENTENCE = ("The trade's stop-loss level at 1045.26 remained unchanged throughout the 10-day holding "
                 "period, allowing the position to decline 20.61% before triggering an exit.")


def _run_debrief(trade, position, outputs):
    usage = MagicMock(input_tokens=1, output_tokens=1)
    with patch("services.debrief_service.ANTHROPIC_API_KEY", "fake-key"), \
         patch("services.debrief_service.get_trade_by_id", return_value=dict(trade)), \
         patch("services.debrief_service.get_trade_plans_by_position", return_value=[]), \
         patch("services.debrief_service.get_position_by_id", return_value=dict(position)), \
         patch("services.debrief_service.get_red_flag_events_for_trade", return_value=[]), \
         patch("services.debrief_service.create_trade_debrief",
               side_effect=lambda *a, **k: {**a[-1], "generated_at": None}) as create, \
         patch("services.debrief_service.create_claude_audit_entry") as audit, \
         patch("services.debrief_service._call_claude",
               side_effect=[(o, usage) for o in outputs]) as call:
        result = generate_trade_debrief(trade["id"])
    return result, create.call_args.args[-1], audit.call_args.kwargs["compliance_check_result"], call.call_count


class TestPromptV14:
    def test_system_prompt_states_the_new_rules(self):
        system = _capture_prompt(_STX_TRADE, [], _STX_POSITION)["system"]
        # ST-32: the three note rules.
        assert "Never write a date or a day number from a note" in system
        assert "only exactly as the note writes it" in system
        assert "Never work out a new difference" in system
        # ST-33: a note's price move is not the trade's result.
        assert "never the trade's gain or loss" in system
        # ST-34: no stop history.
        assert "only the stop at exit is known" in system
        assert "Never say how the stop moved" in system
        # ST-35: state the gap, do not blame the stop.
        assert "state the figure as given" in system
        assert "Never say or imply that the stop allowed, permitted or caused the loss" in system

    def test_gap_below_the_stop_reaches_the_prompt(self):
        line = "Exit price below the recorded stop at exit, as a % of that stop (computed): "
        assert line + "13.9\n" in _capture_prompt(_STX_TRADE, [], _STX_POSITION)["user"]
        # INTC-shaped: the exit was above the recorded stop, so there is no gap.
        assert line + "not applicable\n" in _capture_prompt(_INTC_TRADE, [dict(_INTC_PLAN)], _INTC_POSITION)["user"]

    @pytest.mark.parametrize("trade, position, expected", [
        ({}, {}, 13.9),
        ({"exit_price": 1045.26}, {}, None),                 # sold at the stop
        ({"exit_price": 1050.0}, {}, None),                  # sold just above it
        ({"exit_reason": "Manual Exit"}, {}, None),
        ({"exit_price": 1045.25}, {}, None),                 # rounds to 0.0%
        ({}, {"status": "open", "exit_date": None}, None),   # partial exit, still open
        # An earlier partial exit of a position closed since: the stop may have moved.
        ({"exit_date": "2026-06-26"}, {}, None),
        ({}, {"current_stop": None}, None),
    ])
    def test_stop_gap_pct(self, trade, position, expected):
        figures = derive_trade_figures({**_STX_TRADE, **trade}, None, {**_STX_POSITION, **position})
        assert figures["stop_gap_pct"] == expected


class TestManualExitAgainstTheStop:
    """BLG-AI-49: a v1.1 production debrief said a manual exit at 767.2 came
    "before the trailing stop at exit (811.88) could be triggered"."""

    @pytest.mark.parametrize("trade, position, expected", [
        ({"exit_price": 767.2}, {}, "at or below it"),
        ({"exit_price": 811.88}, {}, "at or below it"),
        ({"exit_price": 820.0}, {}, "above it"),
        ({"exit_price": 767.2, "exit_reason": "Trailing Stop"}, {}, None),
        ({"exit_price": 767.2}, {"status": "open", "exit_date": None}, None),
        ({"exit_price": 767.2, "exit_date": "2026-06-26"}, {}, None),
        ({"exit_price": 767.2}, {"current_stop": None}, None),
        # §6.3: no stop is enforced on days 0-9, so nothing was missed.
        ({"exit_price": 767.2, "holding_days": 0}, {}, EXIT_IN_GRACE),
        ({"exit_price": 767.2, "holding_days": 9}, {}, EXIT_IN_GRACE),
        ({"exit_price": 767.2, "holding_days": 10}, {}, "at or below it"),
        ({"exit_price": 767.2, "holding_days": None}, {}, "at or below it"),
    ])
    def test_exit_vs_stop(self, trade, position, expected):
        trade = {**_STX_TRADE, "exit_reason": "Manual Exit", **trade}
        position = {"initial_stop": 236.38, "current_stop": 811.88, "status": "closed",
                    "exit_date": date(2026, 7, 2), **position}
        assert derive_trade_figures(trade, None, position)["exit_vs_stop"] == expected
        line = "for an exit that was not a stop exit (computed): "
        assert line + (expected or "not applicable") + "\n" in _capture_prompt(trade, [], position)["user"]

    def test_system_prompt_rule(self):
        system = _capture_prompt(_STX_TRADE, [], _STX_POSITION)["system"]
        assert "never say the exit came before the stop could be triggered" in system


class TestNumberWords:
    """ST-34: a count written as a word is checked like its digits."""

    @pytest.mark.parametrize("text, days, ok", [
        ("The high came six days earlier.", 20, False),
        ("The high came six days earlier.", 6, True),
        ("Held for twenty-five days.", 25, True),
        ("Held for twenty-five days.", 20, False),
        ("Held for twenty five days.", 25, True),
        ("Held for thirty days.", 30, True),
        ("Held for Thirty days.", 29, False),
        ("Held for one day.", 1, True),
        ("Held for one day.", 5, False),
        ("The exit came one trading day after entry.", 5, False),
        ("The exit came one full day later.", 1, True),
        ("The six trading days ended at the stop.", 5, False),
        # Counting things named in the sentence.
        ("The difference between the two prices was small.", 5, True),
        ("Two stops were recorded.", 5, False),
        # "one" as a pronoun is not a number.
        ("One takeaway: the exit matched the plan, a clean one.", 20, True),
        ("The someone who wrote the note often tended to it.", 20, True),
        # A size word makes it another number.
        ("The gain was two hundred dollars.", 2, False),
    ])
    def test_word_counts(self, text, days, ok):
        source = {"holding_days": days}
        assert numeric_cross_check(text, source, number_words=True) is ok
        assert (unmatched_numbers(text, source)["numeric"] == []) is ok

    def test_other_callers_keep_their_result(self):
        assert numeric_cross_check("The high came six days earlier.", {"holding_days": 20})

    def test_generation_regenerates_a_wrong_word_count(self):
        good = "The position was held for 10 days."
        _, stored, result, calls = _run_debrief(
            _STX_TRADE, _STX_POSITION, ["The high came six days earlier.", good])
        assert (stored["focus_area_text"], result, calls) == (good, "pass_on_regenerate", 2)


class TestStopBlame:
    """ST-35, ruling DEL-20261223-08."""

    @pytest.mark.parametrize("text", [
        _STX_SENTENCE,
        "The wide stop let the loss grow to 20.61%.",
        "Your initial stop permitted a 20.61% fall.",
        "The loss was caused by the stop at 1045.26.",
        "The unmoved stop caused the loss.",
        "The price fell below entry while the stop allowed a 20.61% decline.",
        "The position dropped under entry and your stop let the loss grow.",
        "The 20.61% decline that the unmoved stop allowed was larger than planned.",
        "The stop allowed for a 20.61% downside.",
        "The stop allowed the price to go down 20.61%.",
        "The stop left unmoved after the entry allowed a 20% decline.",
        "The stop stayed at 1045.26 after the entry and allowed a 20% loss.",
        "The stop at 1045.26, unmoved while the price fell, allowed a 20.61% loss.",
        "The stop was not moved and the unmoved stop caused the loss.",
        "The stop allowed most of the gain to erode.",
        "The stop allowed the position to keep falling 20%.",
        "The stop let the price keep dropping until 900.0.",
        "The stop allowed the trade to capture a 20% loss.",
        "The stop was set wide and the wide distance caused the loss.",
        "The stop was left unmoved and this inaction caused the loss.",
    ])
    def test_blaming_the_stop_fails(self, text):
        assert stop_blame_found(text)

    @pytest.mark.parametrize("text", [
        "The gap below the stop caused the 20.61% loss.",
        "The price gapped through your recorded stop, causing a 20.61% loss.",
        "The exit at 900.0 was 13.9% below the recorded stop, so the loss was larger than planned.",
        "The stop did not cause the loss.",
        "The stop didn\u2019t cause the loss.",
        "The stop did not directly cause the loss.",
        "The stop caused the exit, which limited the loss.",
        "Your trailing stop let you lock in gains before the price fell further.",
        "The stop did its job and caused no further loss.",
        "The exit was 13.9% below the $1,045.26 stop, which caused a larger loss.",
        "The stop limited the loss.",
        "The trailing stop let the position keep running.",
        "The stop was hit. The gap caused the loss.",
        # Something else is the cause (review, 2026-12-23).
        "The exchange-rate move, not the stop, caused the loss.",
        "The recorded stop was 1045.26 and the overnight gap caused a larger loss.",
        "The stop closed the trade after an earnings miss caused the drop.",
        "Your stop was reached after earnings caused a drop.",
        "The loss was caused by the gap, not by the stop.",
        "The trailing stop allowed you to keep most of the gain when the price dropped.",
        "", None,
    ])
    def test_gap_and_neutral_wording_passes(self, text):
        assert not stop_blame_found(text)

    def test_stx_sentence_regenerates_then_passes(self):
        good = "The exit at 900.0 was 13.9% below the recorded stop of 1045.26."
        _, stored, result, calls = _run_debrief(_STX_TRADE, _STX_POSITION, [_STX_SENTENCE, good])
        assert (stored["focus_area_text"], result, calls) == (good, "pass_on_regenerate", 2)

    def test_stx_sentence_twice_is_omitted(self):
        _, stored, result, _ = _run_debrief(_STX_TRADE, _STX_POSITION, [_STX_SENTENCE] * 2)
        assert stored["focus_area_text"] is None
        assert stored["generation_status"] == "fallback_no_focus_area"
        assert stored["focus_area_omitted_reason"] == "stop_blamed_for_loss"
        assert result == "fail_fallback:stop_blamed_for_loss"


class TestTradingChangeCheck:
    """ST-39, ruling DEL-20261223-10: the debrief runs the §13.2 check."""

    def test_advice_twice_is_omitted(self):
        _, stored, result, _ = _run_debrief(
            _STX_TRADE, _STX_POSITION, ["Position sizing should be reviewed."] * 2)
        assert stored["focus_area_text"] is None
        assert result == "fail_fallback:trading_change"
