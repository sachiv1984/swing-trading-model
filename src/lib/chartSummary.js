// ST-03 (EPIC-01, v9.20, BLG-FE-350): one-sentence chart summaries, the
// description half of every chart's text alternative (design_system.md
// §Accessibility, Chart text alternatives; decision record
// docs/design/2026-12-17__release-v9.20/chart-text-alternatives §3).
//
// Pattern: "{What} from {start} to {end}: {headline}." Plain words, no
// "chart showing", no colour names, figures formatted by the caller's
// formatter (the one the chart's tooltip or table uses). Every function
// returns null when there is nothing to summarise: an empty chart has its
// empty-state text as its alternative and needs no description.
//
// Points with a missing or non-numeric value are skipped, so a gap in a
// series never becomes "NaN" or "0" in the sentence.

const finite = (v) => (typeof v === "number" ? Number.isFinite(v) : v !== null && v !== undefined && v !== "" && Number.isFinite(Number(v)));
const num = (v) => Number(v);

function usable(points, value) {
  return (points || []).filter((p) => p && finite(value(p)));
}

function pick(points, value, better) {
  return points.reduce((best, p) => (best === null || better(num(value(p)), num(value(best))) ? p : best), null);
}

/**
 * A series over time (or any ordered axis): first and last value and the
 * extreme. `extreme` is "high" (default) or "low" (a drawdown's worst point).
 *   0 points -> null
 *   1 point  -> "{what} on {label}: {value}."
 *   n points -> "{what} from {first} to {last}: {v first} to {v last}, a high of {max} on {label}."
 */
export function rangeSummary({ what, points, label, value, format, extreme = "high" }) {
  const pts = usable(points, value);
  if (pts.length === 0) return null;
  const fmt = (p) => format(num(value(p)));
  if (pts.length === 1) return `${what} on ${label(pts[0])}: ${fmt(pts[0])}.`;
  const first = pts[0];
  const last = pts[pts.length - 1];
  const ext = extreme === "low"
    ? pick(pts, value, (a, b) => a < b)
    : pick(pts, value, (a, b) => a > b);
  return `${what} from ${label(first)} to ${label(last)}: ${fmt(first)} to ${fmt(last)}, a ${extreme === "low" ? "low" : "high"} of ${fmt(ext)} on ${label(ext)}.`;
}

/**
 * Categories (months, days, ranges): the highest and lowest. `unit` names one
 * category and `units` several; `prep` joins a value to its label ("in", "on").
 *   0 points -> null
 *   1 point  -> "{what} for 1 {unit}: {value} {prep} {label}."
 *   n points -> "{what} for {n} {units}: highest {max} {prep} {label}, lowest {min} {prep} {label}."
 * When every value is equal: "{what} for {n} {units}: {value} in each."
 */
export function extremesSummary({ what, points, label, value, format, unit, units, prep = "in" }) {
  const pts = usable(points, value);
  if (pts.length === 0) return null;
  const fmt = (p) => format(num(value(p)));
  if (pts.length === 1) return `${what} for 1 ${unit}: ${fmt(pts[0])} ${prep} ${label(pts[0])}.`;
  const hi = pick(pts, value, (a, b) => a > b);
  const lo = pick(pts, value, (a, b) => a < b);
  if (num(value(hi)) === num(value(lo))) return `${what} for ${pts.length} ${units}: ${fmt(hi)} in each.`;
  return `${what} for ${pts.length} ${units}: highest ${fmt(hi)} ${prep} ${label(hi)}, lowest ${fmt(lo)} ${prep} ${label(lo)}.`;
}

/**
 * A count per bucket (an R-multiple histogram): the total and the fullest bucket.
 *   total 0 -> null
 *   else    -> "{what} for {total} trade(s) across {n} ranges: most in {label} ({count})."
 * Ties name the first bucket in the chart's order.
 */
export function distributionSummary({ what, points, label, count }) {
  const pts = usable(points, count);
  const total = pts.reduce((s, p) => s + num(count(p)), 0);
  if (total <= 0) return null;
  const top = pick(pts, count, (a, b) => a > b);
  const trades = total === 1 ? "1 trade" : `${total} trades`;
  const ranges = pts.length === 1 ? "1 range" : `${pts.length} ranges`;
  return `${what} for ${trades} across ${ranges}: most in ${label(top)} (${num(count(top))}).`;
}

/** Joins sentence fragments into one summary, skipping empty ones. */
export function joinSummary(...parts) {
  return parts.filter(Boolean).join(" ");
}
