import { format, formatDistance, isValid, parseISO } from "date-fns";

// ST-13 (EPIC-02, v9.19, BLG-FE-315): System Status times, moved from moment
// to date-fns. parseISO reads an offset-less timestamp as local time, as
// moment did. A missing or unparseable value never prints "Invalid date"
// (moment) or throws (date-fns format).

function toDate(value) {
  const date = typeof value === "string" ? parseISO(value) : null;
  return date && isValid(date) ? date : null;
}

// Stop Freshness "As of 09:00, 17 Oct 2026" (was format('HH:mm, D MMM YYYY')).
export function formatAsOf(value) {
  const date = toDate(value);
  return date ? format(date, "HH:mm, d MMM yyyy") : "—";
}

// System Health "Last Updated" (was fromNow()): "less than a minute ago",
// "5 minutes ago", "about 1 hour ago", "8 months ago". Months and years are
// kept, as moment had them. Missing or unparseable → fallback ("Never").
export function formatFromNow(value, { fallback = "Never", now = new Date() } = {}) {
  const date = toDate(value);
  return date ? formatDistance(date, now, { addSuffix: true }) : fallback;
}

// Hours with one decimal below 48 h, else days and hours. It rounds before it
// chooses, so 47.96 h reads "2 d 0 h" (system_status.md §Stop Freshness Panel;
// ST-04, BLG-FE-233, v9.21).
export function formatStopAge(hours) {
  if (typeof hours !== "number" || Number.isNaN(hours)) return "—";
  const age = Math.max(0, hours);
  const rounded = Math.round(age * 10) / 10;
  if (rounded < 48) return `${rounded.toFixed(1)} h`;
  const totalHours = Math.round(age);
  return `${Math.floor(totalHours / 24)} d ${totalHours % 24} h`;
}
