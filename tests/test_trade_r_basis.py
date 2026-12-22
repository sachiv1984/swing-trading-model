"""
ST-16 (BLG-BE-245), EPIC-03, v9.20 — the Plan vs Reality panel measures R
the way the debrief does, through one shared helper (services.trade_r_basis):
the same plan choice and the same stop basis. Design record
docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md §2.

Real figures: production rows read 2026-12-15 (metrics_definitions.md
§Debrief R Achieved Against the Plan Target worked examples).
"""
from unittest.mock import patch

import pytest

from services.trade_r_basis import choose_trade_plan, r_achieved_on_plan_basis
from services.plan_vs_reality_service import compute_plan_vs_reality, get_plan_vs_reality_for_trade
from services.debrief_service import derive_trade_figures

_MU_TRADE = {"id": "t-mu", "portfolio_id": "pf-1", "position_id": "pos-mu", "ticker": "MU",
             "market": "US", "entry_price": 926.80, "exit_price": 1058.60,
             "exit_reason": "Stop Loss Hit", "holding_days": 16}
_MU_PLAN = {"id": "plan-mu", "planned_entry_price": 926.80, "planned_stop_price": 868.00,
            "r_target": 2.2, "status": "closed"}
_MU_POSITION = {"id": "pos-mu", "status": "closed", "initial_stop": 702.85, "current_stop": 1010.73,
                "position_state": "EXIT ZONE"}


def _canonical_r(trade, position):
    return round((trade["exit_price"] - trade["entry_price"])
                 / (trade["entry_price"] - position["initial_stop"]), 2)


class TestMuInThePanel:
    def test_mu_shows_plus_2_24r_and_plus_0_04r_vs_target(self):
        out = compute_plan_vs_reality(_MU_TRADE, _MU_POSITION, _MU_PLAN)
        assert out["r_achieved"] == 2.24
        assert out["r_delta"] == 0.04
        assert out["r_basis"] == "planned_stop"
        assert out["r_stop"] == 868.00
        assert out["r_target"] == 2.2

    def test_before_v9_20_the_panel_said_0_59r(self):
        # The canonical figure the panel used to compare with the 2.2R target.
        assert _canonical_r(_MU_TRADE, _MU_POSITION) == 0.59


@pytest.mark.parametrize("plan_change", [
    {"planned_stop_price": None},          # no plan stop
    {"planned_stop_price": 926.80},        # plan stop at entry
    {"planned_stop_price": 950.00},        # plan stop above entry
    {"planned_stop_price": 0},             # placeholder stop
    {"r_target": None},                    # no R target
    {"r_target": 0},                       # R target 0
    {"status": "abandoned"},               # abandoned plan
])
def test_cases_that_keep_their_current_figures(plan_change):
    plan = dict(_MU_PLAN, **plan_change)
    out = compute_plan_vs_reality(_MU_TRADE, _MU_POSITION, plan)
    assert out["r_achieved"] == _canonical_r(_MU_TRADE, _MU_POSITION) == 0.59
    assert out["r_basis"] == "initial_stop"
    assert out["r_stop"] == 702.85
    expected_delta = round(0.59 - plan["r_target"], 2) if plan.get("r_target") is not None else None
    assert out["r_delta"] == expected_delta


def test_zero_plan_stop_no_longer_fails_the_endpoint():
    out = compute_plan_vs_reality(_MU_TRADE, _MU_POSITION, dict(_MU_PLAN, planned_stop_price=0))
    assert out["stop_discipline"] == "not_captured"


def test_no_initial_stop_and_no_plan_basis_has_no_r():
    out = compute_plan_vs_reality(_MU_TRADE, dict(_MU_POSITION, initial_stop=None), dict(_MU_PLAN, r_target=None))
    assert out["r_achieved"] is None and out["r_basis"] is None and out["r_stop"] is None and out["r_delta"] is None


def test_non_exact_rounding():
    # SNDK exit 2026-09-28: (1684.14 - 1571) / (1571 - 1440) = 0.8637... -> 0.86
    assert r_achieved_on_plan_basis(1571.00, 1684.14, {"planned_stop_price": 1440.0, "r_target": 2.2,
                                                       "status": "closed"}, 1046.47) == ("planned_stop", 1440.0, 0.86)


class TestPlanChoice:
    @pytest.mark.parametrize("statuses,chosen", [
        (["draft", "closed"], 1),        # newer draft, older closed: the closed (traded) plan
        (["abandoned", "draft"], 1),     # not abandoned beats abandoned
        (["abandoned", "abandoned"], 0), # all abandoned: the newest
        (["active", "closed"], 0),       # both traded: the newest
        ([], None),
    ])
    def test_choice(self, statuses, chosen):
        plans = [{"id": f"p{i}", "status": s} for i, s in enumerate(statuses)]
        got = choose_trade_plan(plans)
        assert (got["id"] if got else None) == (f"p{chosen}" if chosen is not None else None)

    def test_endpoint_uses_the_closed_plan_not_a_newer_draft(self):
        draft = dict(_MU_PLAN, id="plan-draft", status="draft", planned_stop_price=None, r_target=3.0)
        with patch("services.plan_vs_reality_service.get_trade_by_id", return_value=dict(_MU_TRADE)), \
             patch("services.plan_vs_reality_service.get_position_by_id", return_value=dict(_MU_POSITION)), \
             patch("services.plan_vs_reality_service.get_trade_plans_by_position", return_value=[draft, dict(_MU_PLAN)]), \
             patch("services.plan_vs_reality_service.ensure_plan_vs_reality_columns"), \
             patch("services.plan_vs_reality_service.ensure_planned_entry_price_column"):
            out = get_plan_vs_reality_for_trade("t-mu")
        assert out["trade_plan_id"] == "plan-mu"
        assert out["r_achieved"] == 2.24 and out["r_target"] == 2.2


@pytest.mark.parametrize("plan,position", [
    (_MU_PLAN, _MU_POSITION),
    (dict(_MU_PLAN, planned_stop_price=None), _MU_POSITION),
    (dict(_MU_PLAN, status="abandoned"), _MU_POSITION),
    (dict(_MU_PLAN, r_target=None), dict(_MU_POSITION, initial_stop=None)),
])
def test_panel_and_debrief_show_the_same_r(plan, position):
    panel = compute_plan_vs_reality(_MU_TRADE, position, plan)
    debrief = derive_trade_figures(_MU_TRADE, plan, position)
    assert panel["r_achieved"] == debrief["r_achieved"]
    assert panel["r_basis"] == debrief["r_basis"]
    assert panel["r_stop"] == debrief["r_stop"]
