// ST-03 (EPIC-01, v9.20, BLG-FE-350): chart summary sentences. Expected
// strings are written by hand from the decision record's pattern
// (chart-text-alternatives §3.2), not copied from the code's output.
import { rangeSummary, extremesSummary, distributionSummary, joinSummary } from "./chartSummary";

const money = (v) => `£${v}`;
const pct = (v) => `${v}%`;

describe("rangeSummary", () => {
  const base = { what: "Cumulative P&L", label: (p) => p.d, value: (p) => p.v, format: money };

  test.each([
    ["no points", [], null],
    ["null points", null, null],
    ["only missing values", [{ d: "1 Jan", v: null }, { d: "2 Jan", v: "abc" }], null],
    ["one point", [{ d: "3 Dec", v: 40 }], "Cumulative P&L on 3 Dec: £40."],
    ["one point of 0", [{ d: "3 Dec", v: 0 }], "Cumulative P&L on 3 Dec: £0."],
    ["numeric string", [{ d: "3 Dec", v: "12.5" }], "Cumulative P&L on 3 Dec: £12.5."],
    [
      "several points, high in the middle",
      [{ d: "1 Jan", v: 0 }, { d: "2 Jan", v: 90 }, { d: "3 Jan", v: 60 }],
      "Cumulative P&L from 1 Jan to 3 Jan: £0 to £60, a high of £90 on 2 Jan.",
    ],
    [
      "negative values",
      [{ d: "1 Jan", v: -10 }, { d: "2 Jan", v: -50 }],
      "Cumulative P&L from 1 Jan to 2 Jan: £-10 to £-50, a high of £-10 on 1 Jan.",
    ],
    [
      "a gap is skipped, not read as 0",
      [{ d: "1 Jan", v: 5 }, { d: "2 Jan", v: undefined }, { d: "3 Jan", v: 7 }],
      "Cumulative P&L from 1 Jan to 3 Jan: £5 to £7, a high of £7 on 3 Jan.",
    ],
    [
      "a tie keeps the first",
      [{ d: "1 Jan", v: 9 }, { d: "2 Jan", v: 9 }],
      "Cumulative P&L from 1 Jan to 2 Jan: £9 to £9, a high of £9 on 1 Jan.",
    ],
  ])("%s", (_, points, expected) => {
    expect(rangeSummary({ ...base, points })).toBe(expected);
  });

  test("a low extreme names the worst point", () => {
    expect(rangeSummary({
      what: "Drawdown below peak equity", label: (p) => p.d, value: (p) => p.v, format: pct, extreme: "low",
      points: [{ d: "1 Jan", v: 0 }, { d: "2 Jan", v: -12.5 }, { d: "3 Jan", v: -3 }],
    })).toBe("Drawdown below peak equity from 1 Jan to 3 Jan: 0% to -3%, a low of -12.5% on 2 Jan.");
  });
});

describe("extremesSummary", () => {
  const base = { what: "Win rate by month", label: (p) => p.m, value: (p) => p.v, format: pct, unit: "month", units: "months" };

  test.each([
    ["no points", [], null],
    ["one point", [{ m: "Mar 26", v: 80 }], "Win rate by month for 1 month: 80% in Mar 26."],
    [
      "two points",
      [{ m: "Mar 26", v: 80 }, { m: "Oct 26", v: 20 }],
      "Win rate by month for 2 months: highest 80% in Mar 26, lowest 20% in Oct 26.",
    ],
    [
      "all equal",
      [{ m: "Mar 26", v: 50 }, { m: "Apr 26", v: 50 }, { m: "May 26", v: 50 }],
      "Win rate by month for 3 months: 50% in each.",
    ],
    [
      "zero and missing",
      [{ m: "Mar 26", v: 0 }, { m: "Apr 26", v: null }, { m: "May 26", v: 100 }],
      "Win rate by month for 2 months: highest 100% in May 26, lowest 0% in Mar 26.",
    ],
  ])("%s", (_, points, expected) => {
    expect(extremesSummary({ ...base, points })).toBe(expected);
  });

  test("a preposition other than 'in'", () => {
    expect(extremesSummary({
      what: "Average P&L by day of week", label: (p) => p.d, value: (p) => p.v, format: money,
      unit: "day", units: "days", prep: "on", points: [{ d: "Mon", v: 10 }, { d: "Fri", v: -4 }],
    })).toBe("Average P&L by day of week for 2 days: highest £10 on Mon, lowest £-4 on Fri.");
  });
});

describe("distributionSummary", () => {
  const base = { what: "R-multiple distribution", label: (p) => p.r, count: (p) => p.c };

  test.each([
    ["no buckets", [], null],
    ["all zero", [{ r: "0R to 1R", c: 0 }, { r: "1R to 2R", c: 0 }], null],
    ["one trade", [{ r: "0R to 1R", c: 0 }, { r: "1R to 2R", c: 1 }], "R-multiple distribution for 1 trade across 2 ranges: most in 1R to 2R (1)."],
    ["one range", [{ r: "1R to 2R", c: 3 }], "R-multiple distribution for 3 trades across 1 range: most in 1R to 2R (3)."],
    [
      "a tie names the first in order",
      [{ r: "-1R to 0R", c: 4 }, { r: "0R to 1R", c: 4 }, { r: "1R to 2R", c: 2 }],
      "R-multiple distribution for 10 trades across 3 ranges: most in -1R to 0R (4).",
    ],
  ])("%s", (_, points, expected) => {
    expect(distributionSummary({ ...base, points })).toBe(expected);
  });
});

describe("joinSummary", () => {
  test("skips empty parts", () => {
    expect(joinSummary("A.", null, "", "B.")).toBe("A. B.");
    expect(joinSummary(null)).toBe("");
  });
});
