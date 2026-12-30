// ST-19 (BLG-QA-262, EPIC-04, v9.18): table-driven unit tests for the urgency
// order (positions.md §Decision-First Table). Each input is tried as null,
// missing, a numeric string, a non-numeric string, 0 and a negative number.
import {
  URGENCY_TIER,
  NEAR_STOP_PCT,
  isInGrace,
  stopDistancePct,
  stopDistanceR,
  getUrgencyTier,
  sortByUrgency,
  compareByUrgency,
  stopDistanceClass,
  formatStopDistance,
  graceDayNumber,
  isGraceAtOrBelowStop,
  isPastGrace,
} from "./positionUrgency";
import { isPostGraceStopBreach } from "./exitCondition";

// A US position out of grace: GBP fields for the breach test, and the server's
// stop_distance_pct and stop_distance_r (native ÷ 1.30 FX = GBP). Unless a case sets
// it, stop_distance_pct follows the case's price and stop, as the server's would.
function serverPct(price, stop) {
  const [p, s] = [Number(price), Number(stop)];
  return p > 0 && s > 0 ? Math.round(((p - s) / p) * 10000) / 100 : null;
}

function pos(overrides = {}) {
  const p = {
    ticker: "AAA",
    market: "US",
    grace_period: false,
    risk_off_exit: false,
    current_price: 100,
    current_trailing_stop: 90,
    current_price_native: 130,
    current_trailing_stop_native: 117,
    entry_price: 120,
    initial_stop: 110,
    stop_distance_r: 1.3,
    ...overrides,
  };
  return { stop_distance_pct: serverPct(p.current_price, p.current_trailing_stop), ...p };
}

function without(field) {
  const p = pos();
  delete p[field];
  return p;
}

// ST-06 (BLG-SPEC-232, v9.22): the server's figure as sent
// (tests/test_positions_open_r.py covers the calculation).
describe("stopDistancePct", () => {
  test.each([
    [10, 10],
    [0, 0],
    [-2.04, -2.04],
    [null, null],
    [undefined, null],
    ["10", null],
    [NaN, null],
  ])("stop_distance_pct = %p → %p", (value, expected) => {
    expect(stopDistancePct(pos({ stop_distance_pct: value }))).toBe(expected);
  });

  test("is never worked out from the GBP prices", () => {
    expect(stopDistancePct(pos({ stop_distance_pct: 4.2, current_price: 100, current_trailing_stop: 90 }))).toBe(4.2);
  });

  test("split pending → null", () => {
    expect(stopDistancePct(pos({ split_pending: { ratio_label: "2:1" } }))).toBeNull();
  });

  test.each([[null], [undefined], [{}]])("position %p → null", (p) => {
    expect(stopDistancePct(p)).toBeNull();
  });
});

describe("stopDistanceR", () => {
  // The value is computed on the server: tests/test_positions_open_r.py.
  test.each([
    ["the server value", { stop_distance_r: 1.3 }, 1.3],
    ["zero", { stop_distance_r: 0 }, 0],
    ["negative, below the stop", { stop_distance_r: -0.5 }, -0.5],
    ["null", { stop_distance_r: null }, null],
    ["missing", { stop_distance_r: undefined }, null],
    ["split pending", { stop_distance_r: 1.3, split_pending: { ratio_label: "2:1" } }, null],
  ])("%s", (_label, overrides, expected) => {
    expect(stopDistanceR(pos(overrides))).toBe(expected);
  });
});

describe("isInGrace", () => {
  test.each([
    [true, true],
    [false, false],
  ])("grace_period = %p → %p", (value, expected) => {
    expect(isInGrace(pos({ grace_period: value }))).toBe(expected);
  });
  // Only true is "in grace" (ST-05, v9.22). GET /positions always sends a boolean.
  test.each([[null], [undefined], ["true"], [1]])("grace_period = %p → false", (value) => {
    expect(isInGrace(pos({ grace_period: value }))).toBe(false);
  });
});

describe("getUrgencyTier", () => {
  test.each([
    ["risk-off, healthy price", { risk_off_exit: true }, URGENCY_TIER.EXIT_CONDITION],
    ["risk-off and breached", { risk_off_exit: true, current_price: 80 }, URGENCY_TIER.EXIT_CONDITION],
    ["risk-off in grace", { risk_off_exit: true, grace_period: true }, URGENCY_TIER.EXIT_CONDITION],
    ["post-grace breach", { current_price: 80 }, URGENCY_TIER.STOP_REACHED],
    ["price exactly at the stop", { current_price: 90 }, URGENCY_TIER.STOP_REACHED],
    ["3% above the stop", { current_price: 92.78 }, URGENCY_TIER.NEAR_STOP],
    ["exactly 5% (price 100, stop 95)", { current_trailing_stop: 95 }, URGENCY_TIER.NEAR_STOP],
    ["just under 5% (price 100, stop 95.01)", { current_trailing_stop: 95.01 }, URGENCY_TIER.NEAR_STOP],
    ["just over 5% (price 100, stop 94.99)", { current_trailing_stop: 94.99 }, URGENCY_TIER.OTHER],
    ["just over 5% above the stop", { current_price: 94.8 }, URGENCY_TIER.OTHER],
    ["10% above the stop", {}, URGENCY_TIER.OTHER],
    ["in grace and breached (stop not enforced)", { grace_period: true, current_price: 80 }, URGENCY_TIER.OTHER],
    ["in grace and near", { grace_period: true, current_price: 92 }, URGENCY_TIER.OTHER],
    ["risk_off_exit as the string \"true\"", { risk_off_exit: "true" }, URGENCY_TIER.OTHER],
    ["risk_off_exit null", { risk_off_exit: null }, URGENCY_TIER.OTHER],
    ["price null", { current_price: null }, URGENCY_TIER.OTHER],
    ["price 0", { current_price: 0 }, URGENCY_TIER.OTHER],
    ["price as numeric string, breached", { current_price: "80" }, URGENCY_TIER.STOP_REACHED],
    ["price non-numeric string", { current_price: "abc" }, URGENCY_TIER.OTHER],
    ["stop null", { current_trailing_stop: null }, URGENCY_TIER.OTHER],
    ["stop 0", { current_trailing_stop: 0 }, URGENCY_TIER.OTHER],
    ["stop as numeric string, near", { current_trailing_stop: "97" }, URGENCY_TIER.NEAR_STOP],
  ])("%s → tier %p", (_label, overrides, tier) => {
    expect(getUrgencyTier(pos(overrides))).toBe(tier);
  });

  test("the near-stop band is the Risk Dashboard's 5%", () => {
    expect(NEAR_STOP_PCT).toBe(5);
  });

  test.each([[null], [undefined], [{}]])("position %p → tier 4", (p) => {
    expect(getUrgencyTier(p)).toBe(URGENCY_TIER.OTHER);
  });

  // ST-05 (BLG-FE-289, v9.22): the BREACH badge and the tier both call
  // isPostGraceStopBreach, which needs grace_period === false. An unknown grace state
  // shows no breach and ranks tier 4, so it never suggests an exit.
  test.each([
    ["null, breached", { grace_period: null, current_price: 80 }],
    ["missing, breached", { grace_period: undefined, current_price: 80 }],
    ["null, 3% above the stop", { grace_period: null, current_price: 92.78 }],
    ["null, 10% above the stop", { grace_period: null }],
  ])("grace_period %s → no breach, tier 4", (_label, overrides) => {
    expect(isPostGraceStopBreach(pos(overrides))).toBe(false);
    expect(getUrgencyTier(pos(overrides))).toBe(URGENCY_TIER.OTHER);
  });

  test.each([
    ["negative price", { current_price: -1 }],
    ["negative stop", { current_trailing_stop: -1 }],
  ])("%s → tier 4", (_label, overrides) => {
    expect(getUrgencyTier(pos(overrides))).toBe(URGENCY_TIER.OTHER);
  });
});

describe("sortByUrgency and compareByUrgency", () => {
  test.each([[null], [undefined], [[]]])("%p → []", (input) => {
    expect(sortByUrgency(input)).toEqual([]);
  });

  test("tier, then distance ascending, then ticker; grace and missing distances last in tier 4", () => {
    const rows = [
      pos({ ticker: "HEALTHY", current_price: 120 }),
      pos({ ticker: "GRACE", grace_period: true, current_price: 91 }),
      pos({ ticker: "NOPRICE", current_price: null }),
      pos({ ticker: "NEAR", current_price: 93 }),
      pos({ ticker: "RISKOFF", risk_off_exit: true }),
      pos({ ticker: "BREACH", current_price: 85 }),
      pos({ ticker: "OK2", current_price: 110 }),
      pos({ ticker: "OK1", current_price: 110 }),
    ];
    expect(sortByUrgency(rows).map((p) => p.ticker)).toEqual([
      "RISKOFF",
      "BREACH",
      "NEAR",
      "OK1",
      "OK2",
      "HEALTHY",
      "GRACE",
      "NOPRICE",
    ]);
  });

  // ST-07 (BLG-SPEC-233, v9.22): design record positions-stop-cells §5 examples.
  test("in tier 4, in-grace positions at or below their stop come first, fewest days first", () => {
    const grace = (ticker, days, current_price) => pos({ ticker, grace_period: true, grace_days_remaining: days, current_price });
    const rows = [
      pos({ ticker: "OK", current_price: 110 }),
      grace("ABOVE", 1, 95),
      grace("NODAYS", null, 85),
      grace("FIVEB", 5, 85),
      grace("FIVEA", 5, 90),
      grace("LAST", 1, 85),
      grace("RISK", 1, 85),
      pos({ ticker: "NEAR", current_price: 93 }),
    ];
    rows[6].risk_off_exit = true;
    expect(sortByUrgency(rows).map((p) => p.ticker)).toEqual([
      "RISK", "NEAR", "LAST", "FIVEA", "FIVEB", "NODAYS", "OK", "ABOVE",
    ]);
  });

  test("does not mutate its input", () => {
    const rows = [pos({ ticker: "B" }), pos({ ticker: "A" })];
    sortByUrgency(rows);
    expect(rows.map((p) => p.ticker)).toEqual(["B", "A"]);
  });

  test("compareByUrgency agrees with sortByUrgency", () => {
    const rows = [pos({ ticker: "B", current_price: 85 }), pos({ ticker: "A" }), pos({ ticker: "C", risk_off_exit: true })];
    expect([...rows].sort(compareByUrgency)).toEqual(sortByUrgency(rows));
  });

  test("a missing ticker sorts as an empty string, not \"undefined\"", () => {
    const rows = [pos({ ticker: "A" }), pos({ ticker: undefined })];
    expect(sortByUrgency(rows)[0].ticker).toBeUndefined();
  });
});

describe("stopDistanceClass", () => {
  test.each([
    [null, "text-app-muted"],
    [undefined, "text-app-muted"],
    [-3, "text-app-negative"],
    [0, "text-app-negative"],
    [5, "text-app-negative"],
    [4.99, "text-app-negative"],
    [5.01, "text-app-warning"],
    [14.99, "text-app-warning"],
    [15, "text-app-warning"],
    [15.01, "text-app-fg"],
  ])("%p → %s", (pct, cls) => {
    expect(stopDistanceClass(pct)).toBe(cls);
  });
});

describe("formatStopDistance", () => {
  test.each([
    ["both parts", {}, "1.3R · 10.0%"],
    ["no R", { stop_distance_r: null }, "— · 10.0%"],
    ["no percentage", { stop_distance_pct: null }, "1.3R · —"],
    ["neither part", { current_price: null, stop_distance_r: null }, "—"],
    ["breached", { current_price: 80, stop_distance_r: -1.3 }, "-1.3R · -12.5%"],
  ])("%s → %s", (_label, overrides, text) => {
    expect(formatStopDistance(pos(overrides))).toBe(text);
  });

  // BLG-FE-292 AC. The server sends a 0 stop only when there is no initial stop either.
  test("a 0 stop shows \"—\"", () => {
    expect(formatStopDistance(pos({ current_trailing_stop: 0, stop_distance_r: null }))).toBe("—");
  });
});

describe("isPastGrace", () => {
  test.each([[false, true], [true, false], [null, false], [undefined, false], [0, false], ["false", false]])("grace_period = %p → %p", (value, expected) => {
    expect(isPastGrace(pos({ grace_period: value }))).toBe(expected);
  });
  test.each([[null], [undefined]])("position %p → false", (p) => {
    expect(isPastGrace(p)).toBe(false);
  });
});

describe("graceDayNumber", () => {
  test.each([[10, 1], [3, 8], [2, 9], [1, 10], [0, 10], [null, null], [undefined, null]])("%p left → %p", (days, n) => {
    expect(graceDayNumber(days)).toBe(n);
  });
});

describe("isGraceAtOrBelowStop", () => {
  test.each([
    ["in grace, below", { grace_period: true, current_price: 80 }, true],
    ["in grace, exactly at the stop", { grace_period: true, current_price: 90 }, true],
    ["in grace, above", { grace_period: true }, false],
    ["past grace, below", { current_price: 80 }, false],
    ["in grace, below, split pending", { grace_period: true, current_price: 80, split_pending: { ratio_label: "2:1" } }, false],
    ["in grace, no stop", { grace_period: true, current_trailing_stop: null }, false],
  ])("%s → %p", (_label, overrides, expected) => {
    expect(isGraceAtOrBelowStop(pos(overrides))).toBe(expected);
  });
});
