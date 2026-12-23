// Month-end ranking text for Positions and the Dashboard Today list (ST-01,
// BLG-FEAT-105, v9.21). Specs: positions.md §Month-End Ranking, dashboard.md §1B
// group 4. Display only (§13): it states an existing §8.4 test. Every date comes
// from GET /positions; none is computed here.
import { format } from "date-fns";
import { getExitCondition, isOutsideRanking, isSplitPending } from "./exitCondition";

// The last three trading days of the month: the day itself and the two before it.
const REBALANCE_WINDOW_TRADING_DAYS = 2;

const day = (isoDate, pattern) => format(new Date(`${isoDate}T00:00:00`), pattern);

export function outsideRankingExplanation(position) {
  return `Not in the latest momentum ranking (${day(position.ranking_run_date, "d MMM yyyy")} run): the top 5 tickers by ` +
    "12-month momentum that are above their 200-day average in a risk-on market. If it is still outside on " +
    `${day(position.next_rebalance_date, "d MMM yyyy")}, it meets the month-end rebalance exit condition.`;
}

// The expanded row's "Momentum ranking" value.
export function rankingDetailText(position) {
  if (position?.in_top_ranking == null) return "Not available";
  const run = `(${day(position.ranking_run_date, "d MMM")} run)`;
  if (position.in_top_ranking) return `In ranking ${run}`;
  if (isOutsideRanking(position)) return `Outside ranking ${run}`;
  let governs = "stop reached";
  if (isSplitPending(position)) governs = "split to confirm";
  else if (getExitCondition(position).riskOff) governs = "risk-off";
  return `Outside ranking — ${governs} applies`;
}

// The first next_rebalance_date seen for each market, e.g. { US: "2026-12-31" }.
function datesByMarket(positions) {
  const dates = {};
  for (const p of positions) {
    if (p.next_rebalance_date && !dates[p.market]) dates[p.market] = p.next_rebalance_date;
  }
  return dates;
}

const datesDiffer = (dates) => new Set(Object.values(dates)).size > 1;

// The Positions header line, or null with no open position (or no date).
export function nextRebalanceText(positions) {
  const dates = datesByMarket(positions);
  const [first] = Object.values(dates);
  if (!first) return null;
  const when = datesDiffer(dates)
    ? `US ${day(dates.US, "EEE d MMM")} · UK ${day(dates.UK, "EEE d MMM")}`
    : day(first, "EEE d MMM yyyy");
  return `Next month-end rebalance: ${when}`;
}

// The Today list's one row, or null when nothing is due. `previousWeekday`
// (YYYY-MM-DD, UTC) decides whether the ranking is old enough to say so.
export function monthEndRebalanceText(positions, previousWeekday) {
  const due = positions.filter(
    (p) => isOutsideRanking(p) && p.trading_days_to_rebalance != null &&
      p.trading_days_to_rebalance <= REBALANCE_WINDOW_TRADING_DAYS
  );
  if (due.length === 0) return null;
  const dates = datesByMarket(due);
  const when = datesDiffer(dates)
    ? `${day(dates.UK, "d MMM")} (UK) and ${day(dates.US, "d MMM")} (US)`
    : day(Object.values(dates)[0], "d MMM");
  const runDate = due[0].ranking_run_date;
  const stale = runDate < previousWeekday ? ` (ranking from ${day(runDate, "d MMM")})` : "";
  return `Month-end rebalance on ${when}: ${due.length} holding${due.length === 1 ? "" : "s"} outside the ranking${stale}`;
}
