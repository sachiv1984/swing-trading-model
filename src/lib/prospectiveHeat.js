// ST-01 (EPIC-01, v9.22, BLG-FE-378): rules of the Prospective Heat Calculator
// (risk_dashboard.md §7). Plain functions so they can be tested on their own.

/** Market a typed ticker belongs to: UK when it ends in ".L", otherwise US. */
export function marketForTicker(ticker) {
  return (ticker || "").trim().toUpperCase().endsWith(".L") ? "UK" : "US";
}

// Bands of metrics_definitions.md §Portfolio Heat Display Thresholds, tested on
// the value the API returned, not on the rounded text.
export function heatLevel(percent) {
  if (typeof percent !== "number" || Number.isNaN(percent)) return null;
  if (percent >= 30) return "Extreme";
  if (percent >= 20) return "High";
  if (percent >= 10) return "Moderate";
  return "Low";
}

// The `error` texts portfolio_endpoints.md lists for `valid: false`.
const REASONS = {
  "stop_price must be less than entry_price": "the stop price must be below the entry price",
  "shares must be greater than 0": "shares and prices must be above zero",
  "entry_price and stop_price must be greater than 0": "shares and prices must be above zero",
  "portfolio value is zero; cannot calculate heat": "the portfolio has no value yet",
};

/** Plain-word reason for a `valid: false` answer; an unknown text is shown as sent. */
export function heatErrorReason(error) {
  return REASONS[error] ?? (error || "the reason was not given");
}
