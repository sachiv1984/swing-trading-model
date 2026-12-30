// Decision-first urgency order for open positions (ST-01, BLG-FE-260, v9.17).
// Spec: positions.md v2.25 §Decision-First Table (§Urgency Order, §Stop Distance).
// Design: docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md §2.
//
// Display-only (§13): the tiers apply the existing §7/§8 tests from
// exitCondition.js and the Risk Dashboard's existing ≤ 5% stop-distance band
// (risk_dashboard.md §6). No new score, ranking signal or recommendation.
// Used by the Table view, the narrow-screen cards and the Grid view.

import { GRACE_PERIOD_DAYS } from "../constants/strategy";
import { getExitCondition, isAtOrBelowStop, isPostGraceStopBreach, isSplitPending } from "./exitCondition";

export const URGENCY_TIER = {
  // ST-27 (BLG-BE-223, v9.18): a detected split to confirm (positions.md v2.30
  // §Split Detected State). Above tier 1: the position's stop and exit tests
  // are suppressed until it is confirmed, so it must not sort as healthy.
  SPLIT_TO_CONFIRM: 0,
  EXIT_CONDITION: 1,
  STOP_REACHED: 2,
  NEAR_STOP: 3,
  OTHER: 4,
};

// The risk_dashboard.md §6 rose band. A display band, not a strategy rule.
export const NEAR_STOP_PCT = 5.0;
// The risk_dashboard.md §6 amber band.
export const WARN_STOP_PCT = 15.0;

export function isInGrace(position) {
  return position?.grace_period === true;
}

// Past grace: only an explicit false. An unknown value (null, missing) is neither in
// nor past grace, so it never reads as a breach or an exit condition. Other files use
// these two instead of comparing grace_period themselves (ST-17, BLG-TECH-35, v9.22).
export function isPastGrace(position) {
  return position?.grace_period === false;
}

// dashboard.md v4.4 §4B (ST-10, BLG-FE-308, v9.18): one grace definition for
// every Dashboard grace count. A day count is only read for an in-grace
// position, and only when it is a finite number (`GET /positions` sends
// `grace_days_remaining` only while in grace, else null).
export function graceDaysRemaining(position) {
  if (!isInGrace(position)) return null;
  const v = position.grace_days_remaining;
  // A number, or a numeric string; whitespace, booleans and other values are
  // not a day count (Number(" ") is 0 and Number(true) is 1).
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  if (typeof v === "string" && /^-?\d+(\.\d+)?$/.test(v.trim())) return Number(v);
  return null;
}

// Grace ends today: in grace with 1 day left (Day 10 of 10). The Today list's
// "Grace ends today" group.
export function isGraceEndingToday(position) {
  return graceDaysRemaining(position) === 1;
}

// In grace with between 1 and `days` days left (Positions to Watch: "ending
// within 2 days"). 0 or below means grace has already ended ("Grace period has
// ended" on Card 3), so it is not "ending".
export function isGraceEndingWithin(position, days) {
  const n = graceDaysRemaining(position);
  return n !== null && n >= 1 && n <= days;
}

// "Day {n} of 10" (ST-08, BLG-SPEC-234, v9.22): the one day convention on Positions.
// The entry day is Day 1 and grace_days_remaining 1 is Day 10. null without a count.
export function graceDayNumber(daysRemaining) {
  if (daysRemaining === null || daysRemaining === undefined) return null;
  return Math.min(GRACE_PERIOD_DAYS + 1 - daysRemaining, GRACE_PERIOD_DAYS);
}

// ST-07 (BLG-SPEC-233, v9.22): in grace with the price at or below the stop. The
// stop is not enforced in grace (strategy_rules.md §6), so this orders and labels
// the row only; it is never an exit condition (§13).
export function isGraceAtOrBelowStop(position) {
  return isInGrace(position) && isAtOrBelowStop(position);
}

// The smallest day count among in-grace positions, or null when none has one.
export function minGraceDaysRemaining(positions) {
  const days = (Array.isArray(positions) ? positions : []).map(graceDaysRemaining).filter((d) => d !== null);
  return days.length ? Math.min(...days) : null;
}

// risk_dashboard.md §5.2 and dashboard.md §4 Card 3 (moved here from
// GracePeriodPanel.js, ST-10). grace_days_remaining 1 is the last day of grace
// ("Ends today", Day 10 of 10), so a value n ends in n − 1 days. 0 means grace
// has just ended; the position moves on at the next refresh.
export function nextEndsText(days) {
  if (days === null || days === undefined) return null;
  if (days <= 0) return "Grace period has ended";
  if (days === 1) return "Ends today";
  const n = days - 1;
  return `Next ends in ${n} day${n === 1 ? "" : "s"}`;
}

// GET /positions `stop_distance_pct` (ST-06, BLG-SPEC-232, v9.22): the server's
// native figure to 2 dp, the same calculation the Risk Dashboard shows. It is not
// worked out here. Negative when the price is below the stop.
export function stopDistancePct(position) {
  // A pending split pauses the stop (§9.1): pre-split stop, post-split price.
  if (isSplitPending(position)) return null;
  const pct = position?.stop_distance_pct;
  return typeof pct === "number" && Number.isFinite(pct) ? pct : null;
}

// GET /positions `stop_distance_r`: (price − trailing stop) ÷ (entry − initial stop),
// computed on the server from unrounded native prices, like `open_r`. null when it
// cannot be computed.
export function stopDistanceR(position) {
  if (isSplitPending(position)) return null;
  return position?.stop_distance_r ?? null;
}

export function getUrgencyTier(position) {
  if (isSplitPending(position)) return URGENCY_TIER.SPLIT_TO_CONFIRM;
  if (getExitCondition(position).riskOff) return URGENCY_TIER.EXIT_CONDITION;
  if (isPostGraceStopBreach(position)) return URGENCY_TIER.STOP_REACHED;
  if (isPastGrace(position)) {
    const pct = stopDistancePct(position);
    if (pct != null && pct <= NEAR_STOP_PCT) return URGENCY_TIER.NEAR_STOP;
  }
  return URGENCY_TIER.OTHER;
}

// The distance used for ordering. In grace the stop is not enforced and the
// cell shows no distance, so it counts as no distance (sorts last in tier 4).
function sortDistance(position) {
  return isInGrace(position) ? null : stopDistancePct(position);
}

function urgencyKey(position) {
  const tier = getUrgencyTier(position);
  // ST-07: in tier 4, in-grace positions at or below their stop come first, by
  // grace days left. When grace ends they move straight to "Stop reached".
  const graceBreachDays = tier === URGENCY_TIER.OTHER && isGraceAtOrBelowStop(position)
    ? graceDaysRemaining(position) ?? Number.MAX_SAFE_INTEGER
    : null;
  return { tier, graceBreachDays, dist: sortDistance(position), ticker: String(position?.ticker ?? "") };
}

// Ascending, with null last.
function compareNullable(a, b) {
  if (a === b) return 0;
  if (a === null) return 1;
  if (b === null) return -1;
  return a - b;
}

function compareKeys(ka, kb) {
  return ka.tier - kb.tier
    || compareNullable(ka.graceBreachDays, kb.graceBreachDays)
    || compareNullable(ka.dist, kb.dist)
    || ka.ticker.localeCompare(kb.ticker);
}

// Tier; then in tier 4 the in-grace positions at or below their stop, fewest grace
// days first; then stop distance % ascending (none last); then ticker A–Z.
export function compareByUrgency(a, b) {
  return compareKeys(urgencyKey(a), urgencyKey(b));
}

// Works out each position's key once, then sorts.
export function sortByUrgency(positions) {
  return (positions || [])
    .map((position) => ({ position, key: urgencyKey(position) }))
    .sort((x, y) => compareKeys(x.key, y.key))
    .map(({ position }) => position);
}

// Colour class for the "To stop" cell (risk_dashboard.md §6 bands).
export function stopDistanceClass(pct) {
  if (pct == null) return "text-app-muted";
  if (pct <= NEAR_STOP_PCT) return "text-app-negative";
  if (pct <= WARN_STOP_PCT) return "text-app-warning";
  return "text-app-fg";
}

// "{x.x}R · {y.y}%", with "—" for a missing part.
export function formatStopDistance(position) {
  const pct = stopDistancePct(position);
  const r = stopDistanceR(position);
  if (pct == null && r == null) return "—";
  const rText = r == null ? "—" : `${r.toFixed(1)}R`;
  const pctText = pct == null ? "—" : `${pct.toFixed(1)}%`;
  return `${rText} · ${pctText}`;
}
