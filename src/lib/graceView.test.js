// ST-08 and ST-09 (BLG-SPEC-234, BLG-SPEC-235, EPIC-01, v9.22): the grace view's rows
// and sentence (positions.md §Grace Period View; design record
// docs/design/2026-12-29__release-v9.22/grace-and-warning-strip §5).
import { graceRows, graceSentence, standInGraceRows } from "./graceView";

const position = (id, ticker, days, grace_period = true) => ({ id, ticker, grace_period, grace_days_remaining: days });
const alert = (position_id, ticker, days, extra = {}) => ({
  position_id, ticker, grace_days_remaining: days, trade_plan_id: null, trade_plan_summary: null, ...extra,
});

describe("graceSentence", () => {
  const REVIEW = "Review your original thesis before the window closes.";
  // Built from the count, so check_strategy_copy.py does not read a countdown as the grace length.
  const endsIn = (when) => `Your grace period ends in ${when}. ${REVIEW}`;
  test.each([
    [10, endsIn("9 days")],
    [3, endsIn("2 days")],
    [2, endsIn("1 day")],
    [1, "Your grace period ends today. The trailing stop applies from the next session."],
    [null, `Your grace period is ending. ${REVIEW}`],
    [undefined, `Your grace period is ending. ${REVIEW}`],
  ])("%p left", (days, text) => {
    expect(graceSentence(days)).toBe(text);
  });
});

describe("graceRows", () => {
  test("lists exactly the positions in grace, fewest days first, then ticker", () => {
    const positions = [
      position("1", "ZED", 5), position("2", "ABC", 5), position("3", "OUT", null, false),
      position("4", "NIL", null), position("5", "END", 1), position("6", "UNK", 3, null),
    ];
    expect(graceRows(positions, []).map((r) => r.ticker)).toEqual(["END", "ABC", "ZED", "NIL"]);
  });

  test("drops an alert whose position is not in grace", () => {
    const rows = graceRows([position("1", "OUT", null, false)], [alert("1", "OUT", 0), alert("9", "GONE", 2)]);
    expect(rows).toEqual([]);
  });

  test("joins the plan by position id, not ticker", () => {
    const rows = graceRows(
      [position(1, "SAME", 3), position(2, "SAME", 4)],
      [alert("2", "SAME", 4, { trade_plan_id: "tp", trade_plan_summary: { r_target: 2 } })]
    );
    expect(rows.map((r) => [r.id, r.planKnown, r.trade_plan_id])).toEqual([[1, false, null], [2, true, "tp"]]);
  });

  test("no arguments → []", () => {
    expect(graceRows()).toEqual([]);
  });
});

describe("standInGraceRows", () => {
  test("keeps only alerts with 1 or more days left", () => {
    const rows = standInGraceRows([alert("1", "TWO", 2), alert("2", "ZERO", 0), alert("3", "NULL", null), alert("4", "ONE", 1)]);
    expect(rows.map((r) => r.ticker)).toEqual(["ONE", "TWO"]);
  });
});
