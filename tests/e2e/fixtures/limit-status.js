'use strict';

/**
 * The two portfolio limit checks with nothing over a limit (ST-11, EPIC-01, v9.22).
 * A catch-all mock that answers them with `data: []` makes the Positions warning strip
 * say "Couldn't check…", because an answer with no data object is a failed check.
 */
const NO_DRAWDOWN = { threshold_breached: false, current_drawdown_pct: 1, threshold_pct: 10 };
const NO_CONCENTRATION = { any_breach: false, breaching_positions: [], breaching_sectors: [] };

/** The response body for either limit check's URL, or null for any other URL. */
function limitStatusBody(url) {
  if (url.includes('/portfolio/drawdown-status')) return { status: 'ok', data: NO_DRAWDOWN };
  if (url.includes('/portfolio/concentration-status')) return { status: 'ok', data: NO_CONCENTRATION };
  return null;
}

module.exports = { limitStatusBody };
