export const REGIME_RISK_ON = "risk_on";
export const REGIME_RISK_OFF = "risk_off";
export const REGIME_UNKNOWN = "unknown";

const RULING_SENTENCE = "New entries in this market are blocked until it is measured.";

export function regimeStatusOf(index) {
  if (index?.regime_status) return index.regime_status;
  if (index?.is_risk_on === true) return REGIME_RISK_ON;
  if (index?.is_risk_on === false) return REGIME_RISK_OFF;
  return REGIME_UNKNOWN;
}

export function unknownRegimeExplanation(market) {
  return `${market} market regime could not be measured: index data is unavailable. ${RULING_SENTENCE}`;
}

// ST-05 (EPIC-01, v9.19, BLG-FE-310): display label for a stored regime value
// (trade_plan.md §Regime at Entry Display). The stored value is never changed.
// risk_on / risk_off / unknown (any case, trimmed) become "Risk-on", "Risk-off",
// "Unknown" ("Unknown" by ruling 2026-12-10), followed by " ({market})" when the
// plan has a market; empty or null shows "—"; any other text shows as stored.
const REGIME_LABELS = { [REGIME_RISK_ON]: "Risk-on", [REGIME_RISK_OFF]: "Risk-off", [REGIME_UNKNOWN]: "Unknown" };

export function regimeLabel(value, market) {
  if (value == null) return "—";
  const text = String(value).trim();
  if (text === "") return "—";
  const key = text.toLowerCase();
  const label = Object.prototype.hasOwnProperty.call(REGIME_LABELS, key) ? REGIME_LABELS[key] : null;
  if (!label) return String(value);
  const m = market == null ? "" : String(market).trim();
  return m ? `${label} (${m.toUpperCase()})` : label;
}
