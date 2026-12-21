"""
Shared plan choice and R basis for a closed trade — ST-16 (BLG-BE-245,
EPIC-03, v9.20).

The post-trade debrief (POST /trades/{id}/debrief, v9.19 ST-22) and the
Trade History Plan vs Reality panel (GET /trades/{id}/plan-vs-reality) both
state R achieved against the plan's R target. Before v9.20 they picked
different plans and measured R from different stops, so the same trade could
show two R figures. Both now call these two functions, so they cannot drift
(design record docs/design/2026-12-17__release-v9.20/trade-figures/
decision_record.md §2.1-§2.2; metrics_definitions.md §Debrief R Achieved
Against the Plan Target).

Prices are the trade's native currency throughout (trade_history entry/exit,
positions.initial_stop, trade_plans.planned_stop_price).
"""

from typing import Optional, Tuple


def _num(v) -> Optional[float]:
    try:
        return None if v is None else float(v)
    except (TypeError, ValueError):
        return None


def choose_trade_plan(plans) -> Optional[dict]:
    """The plan a closed trade is measured against: the plan that was traded
    (status `active` or `closed`), else any plan not `abandoned`, else any.
    `plans` keeps the caller's order (get_trade_plans_by_position: newest
    first), so ties go to the newest. `trade_plans.status` has no
    `completed` (data_model.md Trade Plan Lifecycle)."""
    plans = list(plans or [])
    traded = [p for p in plans if p.get("status") in ("active", "closed")]
    kept = [p for p in plans if p.get("status") != "abandoned"]
    candidates = traded or kept or plans
    return candidates[0] if candidates else None


def r_achieved_on_plan_basis(entry_price, exit_price, plan: Optional[dict],
                             initial_stop) -> Tuple[Optional[str], Optional[float], Optional[float]]:
    """(r_basis, r_stop, r_achieved).

    The stop is the plan's stop when the plan is not abandoned, has an
    `r_target` above 0 and a `planned_stop_price` above 0 and below entry
    (r_basis "planned_stop"); otherwise `positions.initial_stop`
    ("initial_stop"). R = (exit - entry) / (entry - stop), rounded to 2 dp.
    When entry, exit or the stop is missing, or entry - stop is zero or
    negative, R is not computed and all three are None.

    An abandoned plan was never followed, and a stop or target of 0 or below
    is a placeholder (plan fields are not validated), so neither replaces the
    canonical stop (v9.19 ST-22 ruling DEL-20261215-02)."""
    entry = _num(entry_price)
    exit_ = _num(exit_price)
    plan = plan or {}
    r_target = _num(plan.get("r_target"))
    planned_stop = _num(plan.get("planned_stop_price"))
    if (plan.get("status") != "abandoned" and r_target is not None and r_target > 0
            and planned_stop is not None and entry is not None and 0 < planned_stop < entry):
        basis, stop = "planned_stop", planned_stop
    else:
        basis, stop = "initial_stop", _num(initial_stop)

    if entry is None or exit_ is None or stop is None:
        return None, None, None
    risk = entry - stop
    if risk <= 0:
        return None, None, None
    return basis, stop, round((exit_ - entry) / risk, 2)
