import { graceDay, compactValues, labelFor } from "./alertHistoryValues";

// ST-25 (BLG-BE-183, v9.20): Alert History numbers the entry day as Day 1,
// as Positions does (notifications.md v0.19; decision record §2.3, §2.5).
describe("graceDay", () => {
  test.each([
    [0, 1],
    [8, 9],
    [9, 10],
    [10, 11],
    ["8", 9],
    [" 9 ", 10],
    ["abc", "abc"],
    ["", ""],
    ["-1", "-1"],
    [null, null],
    [undefined, undefined],
    [NaN, NaN],
    [true, true],
  ])("graceDay(%p) is %p", (value, expected) => {
    expect(graceDay(value)).toEqual(expected);
  });
});

describe("compactValues for grace_period_warning", () => {
  test.each([
    // holding_days 8 and 9 are the two days the warning fires.
    [{ holding_days: 8, min_hold_days: 10, days_remaining: 2 }, "Day 9 of 10 · 2 day(s) left"],
    [{ holding_days: 9, min_hold_days: 10, days_remaining: 1 }, "Day 10 of 10 · 1 day(s) left"],
    // v9.20 rows also carry grace_day; the text still comes from holding_days.
    [{ holding_days: 8, min_hold_days: 10, days_remaining: 2, grace_day: 9 }, "Day 9 of 10 · 2 day(s) left"],
    [{ holding_days: 0, min_hold_days: 10, days_remaining: 10 }, "Day 1 of 10 · 10 day(s) left"],
    [{ holding_days: null, min_hold_days: 10, days_remaining: 2 }, "Day — of 10 · 2 day(s) left"],
  ])("%p reads %p", (values, expected) => {
    expect(compactValues(values, "grace_period_warning", "VOD.L")).toBe(expected);
  });

  test("a row missing a key falls back to the generic text", () => {
    expect(compactValues({ holding_days: 8 }, "grace_period_warning", "AAPL")).toBe("Days held 8");
  });
});

describe("labelFor", () => {
  test.each([
    ["grace_day", "Grace day"],
    ["holding_days", "Days held"],
    ["days_remaining", "Days left"],
    ["some_new_key", "Some New Key"],
  ])("labelFor(%p) is %p", (key, expected) => {
    expect(labelFor(key)).toBe(expected);
  });
});
