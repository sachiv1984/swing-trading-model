import {
  monthEndRebalanceText, nextRebalanceText, outsideRankingExplanation, rankingDetailText,
} from "./monthEndRanking";
import { isOutsideRanking } from "./exitCondition";

const position = (over = {}) => ({
  ticker: "MSFT", market: "US", grace_period: false, risk_off_exit: false,
  current_price: 100, current_trailing_stop: 80, split_pending: null,
  in_top_ranking: false, momentum_rank: null, ranking_run_date: "2026-12-29",
  next_rebalance_date: "2026-12-31", trading_days_to_rebalance: 2, ...over,
});
const breach = { current_price: 80 };
const split = { split_pending: { ratio_label: "2:1" } };
const noRun = { in_top_ranking: null, ranking_run_date: null };

describe("isOutsideRanking and the expanded row", () => {
  test.each([
    ["in the ranking", { in_top_ranking: true, momentum_rank: 1 }, false, "In ranking (29 Dec run)"],
    ["outside", {}, true, "Outside ranking (29 Dec run)"],
    ["outside, in grace below its stop", { ...breach, grace_period: true }, true, "Outside ranking (29 Dec run)"],
    ["no run", noRun, false, "Not available"],
    ["fields missing", { in_top_ranking: undefined }, false, "Not available"],
    ["risk-off", { risk_off_exit: true }, false, "Outside ranking — risk-off applies"],
    ["stop reached", breach, false, "Outside ranking — stop reached applies"],
    ["risk-off and stop reached", { ...breach, risk_off_exit: true }, false, "Outside ranking — risk-off applies"],
    ["split pending", split, false, "Outside ranking — split to confirm applies"],
    ["split pending, below its stop", { ...split, ...breach }, false, "Outside ranking — split to confirm applies"],
  ])("%s", (_name, over, outside, text) => {
    expect(isOutsideRanking(position(over))).toBe(outside);
    expect(rankingDetailText(position(over))).toBe(text);
  });

  test("no position", () => {
    expect(isOutsideRanking(null)).toBe(false);
    expect(rankingDetailText(null)).toBe("Not available");
  });
});

test("the explanation names the run date and the next rebalance date", () => {
  expect(outsideRankingExplanation(position())).toBe(
    "Not in the latest momentum ranking (29 Dec 2026 run): the top 5 tickers by 12-month momentum that are above their " +
    "200-day average in a risk-on market. If it is still outside on 31 Dec 2026, it meets the month-end rebalance exit condition."
  );
});

const uk = (over) => position({ market: "UK", ticker: "GSK", ...over });

test.each([
  ["no positions", [], null],
  ["no date", [position({ next_rebalance_date: undefined })], null],
  ["one market", [position()], "Next month-end rebalance: Thu 31 Dec 2026"],
  ["two markets, same date", [uk(), position()], "Next month-end rebalance: Thu 31 Dec 2026"],
  ["two markets, different dates",
    [uk({ next_rebalance_date: "2026-08-28" }), position({ next_rebalance_date: "2026-08-31" })],
    "Next month-end rebalance: US Mon 31 Aug · UK Fri 28 Aug"],
])("header: %s", (_name, positions, expected) => {
  expect(nextRebalanceText(positions)).toBe(expected);
});

const PREV = "2026-12-28";
const DUE = "Month-end rebalance on 31 Dec: ";

test.each([
  ["two trading days left", [position()], `${DUE}1 holding outside the ranking`],
  ["three left", [position({ trading_days_to_rebalance: 3 })], null],
  ["on the day", [position({ trading_days_to_rebalance: 0 })], `${DUE}1 holding outside the ranking`],
  ["two holdings", [position(), position()], `${DUE}2 holdings outside the ranking`],
  ["in the ranking", [position({ in_top_ranking: true })], null],
  ["no run", [position(noRun)], null],
  ["no window field", [position({ trading_days_to_rebalance: undefined })], null],
  ["only the in-grace one counts",
    [position({ risk_off_exit: true }), position(breach), position(split), position({ ...breach, grace_period: true })],
    `${DUE}1 holding outside the ranking`],
  ["ranking from the previous weekday", [position({ ranking_run_date: PREV })], `${DUE}1 holding outside the ranking`],
  ["older ranking", [position({ ranking_run_date: "2026-12-21" })],
    `${DUE}1 holding outside the ranking (ranking from 21 Dec)`],
  ["different dates",
    [position({ next_rebalance_date: "2026-08-31", trading_days_to_rebalance: 1 }),
      uk({ next_rebalance_date: "2026-08-28", trading_days_to_rebalance: 0 })],
    "Month-end rebalance on 28 Aug (UK) and 31 Aug (US): 2 holdings outside the ranking"],
  ["the uncounted market's date is not shown",
    [position({ next_rebalance_date: "2026-08-31", trading_days_to_rebalance: 1 }),
      uk({ next_rebalance_date: "2026-08-28", trading_days_to_rebalance: 0, in_top_ranking: true })],
    "Month-end rebalance on 31 Aug: 1 holding outside the ranking"],
])("Today list: %s", (_name, positions, expected) => {
  expect(monthEndRebalanceText(positions, PREV)).toBe(expected);
});
