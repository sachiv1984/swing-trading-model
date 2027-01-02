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

from datetime import datetime, timezone
from typing import Optional, Tuple

from database import get_trade_plan_price_edit_dates
from utils.split_adjustments import split_factors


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


def _day(value) -> str:
    return str(value or "")[:10]


def _instant(value) -> Optional[datetime]:
    """A stored timestamp (or its ISO string) as naive UTC, or None."""
    try:
        at = value if isinstance(value, datetime) else datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return at.astimezone(timezone.utc).replace(tzinfo=None) if at.tzinfo else at


def _factor(splits) -> float:
    return split_factors(splits)["price_factor"]


_PLAN_PRICES = ("planned_entry_price", "planned_stop_price")


def plan_in_position_units(plan: Optional[dict], position: Optional[dict], splits=None) -> Optional[dict]:
    """The plan with its prices in the position's split-adjusted units
    (strategy_rules.md §9.1; ST-55, BLG-BE-262, v9.23), or in the units of `splits`, a
    subset of the position's confirmed splits. A price is in the units of every split
    that had taken effect by the day it was written: its last logged edit, else the
    plan's creation. Rounded to 4 dp, as a confirmed split stores the live stop. A copy
    when the position has split; the same object when not."""
    confirmed = (position or {}).get("split_adjustments")
    if not plan or not confirmed:
        return plan
    wanted = confirmed if splits is None else splits
    edited = get_trade_plan_price_edit_dates(str(plan.get("id")))
    out = dict(plan)
    for field in _PLAN_PRICES:
        price = _num(plan.get(field))
        if price is not None:
            written = _day(edited.get(field) or plan.get("created_at"))
            held = [a for a in confirmed if _day(a["effective_date"]) <= written]
            out[field] = round(price * _factor(held) / _factor(wanted), 4)
    return out


def in_trade_units(trade: dict, plan: Optional[dict], position: Optional[dict]) -> Tuple[Optional[dict], Optional[dict]]:
    """(plan, position) with prices in the units the trade's own entry and exit were
    recorded in (ST-55): those of every split confirmed by the time the exit was
    entered. A later split (after a partial exit) is not in the trade's prices, so the
    position's stops are multiplied back. Unchanged when the position has no confirmed
    split."""
    confirmed = (position or {}).get("split_adjustments")
    if not confirmed:
        return plan, position
    recorded = _instant(trade.get("created_at"))
    if recorded is not None:
        in_trade = [a for a in confirmed if (_instant(a["confirmed_at"]) or recorded) <= recorded]
    else:
        in_trade = [a for a in confirmed if _day(a["effective_date"]) <= (_day(trade.get("exit_date")) or "9999")]
    back = _factor(confirmed) / _factor(in_trade)
    stops = {f: round(_num(position.get(f)) * back, 4) for f in ("initial_stop", "current_stop")
             if _num(position.get(f)) is not None}
    return plan_in_position_units(plan, position, in_trade), {**position, **stops}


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
