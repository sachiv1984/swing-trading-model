import { formatCurrency, formatPercent } from "./format";
import { GRACE_WARNING_DAYS } from "../constants/strategy";

// ST-04 (BLG-FE-228, v9.18): labels and compact text follow the keys
// alerts_service.py writes (notifications.md v0.12 §Alert History Values).
// Expanded-row labels per key:
const VALUE_LABELS = {
  stop_price:     "Stop price",
  current_price:  "Current price",
  gap_pct:        "Gap to stop",
  threshold_pct:  "Threshold",
  holding_days:   "Days held",
  min_hold_days:  "Grace period (days)",
  days_remaining: "Days left",
  grace_day:      "Grace day",
  spy_risk_on:    "US regime",
  ftse_risk_on:   "UK regime",
  open_positions: "Open positions",
  // ST-26 (BLG-BE-184, v9.20): daily summary figures (notifications.md v0.19).
  unrealised_pnl_gbp:      "Unrealised P&L (GBP)",
  pnl_change_gbp:          "Change (GBP)",
  pnl_change_since:        "Change since",
  near_stop_count:         "Near stop",
  near_stop_threshold_pct: "Near-stop threshold",
  grace_ending_count:      `Grace ending ≤${GRACE_WARNING_DAYS} days`,
  stale_price_count:       "Prices not updated",
};

// 'Tue 16 Dec' from an ISO date ('2026-12-16'), as the summary message
// writes it (alerts_service._day_label). Fixed English abbreviations, not the
// locale's ("Sept" in en-GB), so both sides match; anything else is returned unchanged.
const DAY_ABBR = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const MONTH_ABBR = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
export function dayLabel(iso) {
  if (typeof iso !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) return iso;
  const d = new Date(`${iso}T00:00:00Z`);
  if (Number.isNaN(d.getTime())) return iso;
  return `${DAY_ABBR[d.getUTCDay()]} ${d.getUTCDate()} ${MONTH_ABBR[d.getUTCMonth()]}`;
}

// Prices are in the position's native currency. UK tickers keep the .L
// suffix (data_model.md positions.ticker) and UK prices are pounds.
export function currencyForSymbol(symbol) {
  return typeof symbol === "string" && symbol.toUpperCase().endsWith(".L") ? "GBP" : "USD";
}

function regimeText(value) {
  if (value === true) return "RISK-ON";
  if (value === false) return "RISK-OFF";
  return "UNKNOWN";
}

const has = (obj, ...keys) => keys.every((k) => k in obj);

// Day number from days held (entry day = Day 1). A number or a whole-number
// string gains 1; anything else passes through for formatValue to show.
export function graceDay(holdingDays) {
  if (typeof holdingDays === "number" && Number.isFinite(holdingDays)) return holdingDays + 1;
  if (typeof holdingDays === "string" && /^\d+$/.test(holdingDays.trim())) return Number(holdingDays) + 1;
  return holdingDays;
}

// Compact text per rule type; null when the row lacks the keys, so the
// generic fallback shows whatever it does have.
const COMPACT_TEXT = {
  stop_loss_approach: (v, currency) =>
    has(v, "current_price", "stop_price", "gap_pct")
      ? `Price ${formatValue("current_price", v.current_price, currency)} · Stop ${formatValue("stop_price", v.stop_price, currency)} · Gap ${formatValue("gap_pct", v.gap_pct)}`
      : null,
  // ST-25 (BLG-BE-183, v9.20): the entry day is Day 1, as Positions. Built from
  // holding_days + 1 (not grace_day) so rows written before v9.20 read right too.
  grace_period_warning: (v) =>
    has(v, "holding_days", "min_hold_days", "days_remaining")
      ? `Day ${formatValue("holding_days", graceDay(v.holding_days))} of ${formatValue("min_hold_days", v.min_hold_days)} · ${formatValue("days_remaining", v.days_remaining)} day(s) left`
      : null,
  // {} (not triggered) falls through to compactValues' "—".
  market_regime_change: (v) =>
    has(v, "spy_risk_on", "ftse_risk_on")
      ? `US ${regimeText(v.spy_risk_on)} · UK ${regimeText(v.ftse_risk_on)}`
      : null,
  // ST-26 (v9.20): rows written before v9.20 carry only open_positions.
  daily_portfolio_summary: (v) => {
    if (has(v, "open_positions", "unrealised_pnl_gbp", "pnl_change_gbp", "near_stop_count", "grace_ending_count")) {
      const since = v.pnl_change_since ? formatValue("pnl_change_since", v.pnl_change_since) : "last reading";
      return `${formatValue("open_positions", v.open_positions)} open · ${formatValue("unrealised_pnl_gbp", v.unrealised_pnl_gbp)} unrealised · ${formatValue("pnl_change_gbp", v.pnl_change_gbp)} since ${since} · ${formatValue("near_stop_count", v.near_stop_count)} near stop · ${formatValue("grace_ending_count", v.grace_ending_count)} grace ending`;
    }
    return has(v, "open_positions") ? `${formatValue("open_positions", v.open_positions)} open position(s)` : null;
  },
};

export function labelFor(key) {
  if (VALUE_LABELS[key]) return VALUE_LABELS[key];
  // Fallback: title-case the snake_case key
  return key.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

export function formatValue(key, value, currency = "USD") {
  const k = key.toLowerCase();
  if (k === "spy_risk_on" || k === "ftse_risk_on") return regimeText(value);
  if (value === null || value === undefined) return "—";
  if (k === "pnl_change_since") return dayLabel(value);
  // Counts are plain numbers, even when the key names a price (stale_price_count).
  if (k.endsWith("_count")) return String(value);
  // Daily summary money is GBP whatever the row's symbol (ST-26).
  if ((k === "unrealised_pnl_gbp" || k === "pnl_change_gbp") && typeof value === "number") {
    return formatCurrency(value, { currency: "GBP", signed: true });
  }
  if (typeof value === "number") {
    if (k.includes("_price") || k === "price" || k === "total_pnl") return formatCurrency(value, { currency, signed: k === "total_pnl" });
    if (k.includes("_pct") || k.endsWith("pct")) return formatPercent(value);
  }
  if (typeof value === "boolean") return value ? "Yes" : "No";
  return String(value);
}

export function compactValues(obj, ruleType, symbol) {
  if (!obj || typeof obj !== "object") return "—";
  const currency = currencyForSymbol(symbol);
  const text = COMPACT_TEXT[ruleType]?.(obj, currency);
  if (text) return text;
  const keys = Object.keys(obj);
  if (keys.length === 0) return "—";
  return keys
    .slice(0, 3)
    .map((k) => `${labelFor(k)} ${formatValue(k, obj[k], currency)}`)
    .join(" · ");
}

export function formatValuesExpanded(obj, symbol) {
  if (!obj || typeof obj !== "object") return [];
  const currency = currencyForSymbol(symbol);
  const labelWidth = Math.max(...Object.keys(obj).map((k) => labelFor(k).length));
  return Object.entries(obj).map(([k, v]) => ({
    label: labelFor(k).padEnd(labelWidth, " "),
    value: formatValue(k, v, currency),
    isNegative: k === "gap_pct" && typeof v === "number" && v < 0,
  }));
}
