// The rows and sentence of GracePeriodView (positions.md §Grace Period View).
// ST-08 and ST-09 (BLG-SPEC-234, BLG-SPEC-235, EPIC-01, v9.22).

import { isInGrace } from "./positionUrgency";

const hasDays = (d) => d !== null && d !== undefined;

const byDaysThenTicker = (a, b) => {
  const da = hasDays(a.grace_days_remaining) ? a.grace_days_remaining : Infinity;
  const db = hasDays(b.grace_days_remaining) ? b.grace_days_remaining : Infinity;
  if (da !== db) return da - db;
  return String(a.ticker).localeCompare(String(b.ticker));
};

/**
 * The view's rows: exactly the positions in grace now (isInGrace), joined to their
 * grace-period alert for the trade plan summary. An alert whose position is not in
 * grace is dropped, so the strip, the Risk Dashboard panel and Dashboard Card 3
 * count the same positions (ST-09, BLG-SPEC-235, v9.22).
 *
 * `planKnown` is false when no alert row exists for the position: only while the
 * alerts query is loading or has failed, as it returns every position in grace.
 */
export function graceRows(positions = [], alerts = []) {
  const alertById = new Map(alerts.map((a) => [String(a.position_id), a]));
  return positions.filter(isInGrace).map((p) => {
    const alert = alertById.get(String(p.id));
    return {
      id: p.id,
      ticker: p.ticker,
      grace_days_remaining: hasDays(p.grace_days_remaining) ? p.grace_days_remaining : alert?.grace_days_remaining ?? null,
      planKnown: Boolean(alert),
      trade_plan_id: alert?.trade_plan_id ?? null,
      trade_plan_summary: alert?.trade_plan_summary ?? null,
    };
  }).sort(byDaysThenTicker);
}

/**
 * Stand-in rows while GET /positions is loading or has failed: the alerts with 1 or
 * more days left (positions.md §Grace Period View).
 */
export function standInGraceRows(alerts = []) {
  return alerts
    .filter((a) => hasDays(a.grace_days_remaining) && a.grace_days_remaining >= 1)
    .map((a) => ({
      id: a.position_id,
      ticker: a.ticker,
      grace_days_remaining: a.grace_days_remaining,
      planKnown: true,
      trade_plan_id: a.trade_plan_id ?? null,
      trade_plan_summary: a.trade_plan_summary ?? null,
    }))
    .sort(byDaysThenTicker);
}

// n = grace_days_remaining, and n = 1 is the last day, so a value n ends in n − 1
// days, as the Risk Dashboard and Card 3 count it (ST-08, BLG-SPEC-234, v9.22).
export function graceSentence(daysLeft) {
  if (!hasDays(daysLeft)) return "Your grace period is ending. Review your original thesis before the window closes.";
  if (daysLeft <= 1) return "Your grace period ends today. The trailing stop applies from the next session.";
  const n = daysLeft - 1;
  return `Your grace period ends in ${n} day${n !== 1 ? "s" : ""}. Review your original thesis before the window closes.`;
}
