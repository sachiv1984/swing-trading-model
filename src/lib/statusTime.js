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
