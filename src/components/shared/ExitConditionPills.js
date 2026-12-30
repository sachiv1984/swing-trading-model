// The RISK OFF and STOP REACHED pills (ST-05, BLG-FE-289, v9.22): one component
// each, used on Positions (table, cards, grid) and in the Dashboard's Today list.
// Display only (§13): a pill names a condition; the user decides on the exit.

const PILL = "inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white";

/**
 * `alert` is the Alerts column's version (positions.md §Alerts Column): it adds the
 * tooltip, the accessible name and data-testid="risk-off-badge".
 */
export function RiskOffPill({ alert = false }) {
  const alertProps = alert
    ? {
        title: "Risk-off regime: index below MA200 — consider exit",
        "aria-label": "Risk-off exit alert: regime signal indicates exit this position",
        "data-testid": "risk-off-badge",
      }
    : {};
  return (
    <span className={PILL} style={{ backgroundColor: "#1E40AF" }} {...alertProps}>
      RISK OFF
    </span>
  );
}

export function StopReachedPill() {
  return (
    <span className={PILL} style={{ backgroundColor: "#EA580C" }}>
      STOP REACHED
    </span>
  );
}
