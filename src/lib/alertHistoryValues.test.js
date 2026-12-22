import { graceDay, compactValues, labelFor, dayLabel, formatValue } from "./alertHistoryValues";
import { GRACE_WARNING_DAYS } from "../constants/strategy";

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

// ST-26 (BLG-BE-184, v9.20): daily summary rows (notifications.md v0.19
// §Alert History Values). Values are the writer's: GBP floats rounded to 2 dp,
// pnl_change_since an ISO date or null.
describe("compactValues for daily_portfolio_summary", () => {
  const full = {
    open_positions: 4,
    unrealised_pnl_gbp: 1234.56,
    pnl_change_gbp: -210,
    pnl_change_since: "2026-12-16",
    near_stop_count: 1,
    near_stop_threshold_pct: 5,
    grace_ending_count: 1,
  };
  test.each([
    [full, "4 open · +£1,234.56 unrealised · −£210.00 since Wed 16 Dec · 1 near stop · 1 grace ending"],
    [{ ...full, pnl_change_gbp: null, pnl_change_since: null }, "4 open · +£1,234.56 unrealised · — since last reading · 1 near stop · 1 grace ending"],
    [{ ...full, unrealised_pnl_gbp: null, pnl_change_gbp: null }, "4 open · — unrealised · — since Wed 16 Dec · 1 near stop · 1 grace ending"],
    [{ ...full, pnl_change_gbp: 0, unrealised_pnl_gbp: 0.004 }, "4 open · £0.00 unrealised · £0.00 since Wed 16 Dec · 1 near stop · 1 grace ending"],
    [{ ...full, open_positions: 0, unrealised_pnl_gbp: 0, near_stop_count: 0, grace_ending_count: 0 }, "0 open · £0.00 unrealised · −£210.00 since Wed 16 Dec · 0 near stop · 0 grace ending"],
    // A row written before v9.20.
    [{ open_positions: 3 }, "3 open position(s)"],
  ])("%p reads %p", (values, expected) => {
    // The summary has no ticker; money stays GBP whatever the symbol.
    expect(compactValues(values, "daily_portfolio_summary", null)).toBe(expected);
  });
});

describe("dayLabel", () => {
  test.each([
    ["2026-12-16", "Wed 16 Dec"],
    ["2026-12-12", "Sat 12 Dec"],
    ["2027-01-04", "Mon 4 Jan"],
    // Not the en-GB locale's "Sept": the message (alerts_service._day_label) says "Sep".
    ["2026-09-16", "Wed 16 Sep"],
    ["2026-12-16T10:00:00Z", "2026-12-16T10:00:00Z"],
    ["not a date", "not a date"],
    [null, null],
  ])("dayLabel(%p) is %p", (value, expected) => {
    expect(dayLabel(value)).toBe(expected);
  });
});

describe("labelFor daily summary keys", () => {
  test.each([
    ["unrealised_pnl_gbp", "Unrealised P&L (GBP)"],
    ["pnl_change_gbp", "Change (GBP)"],
    ["pnl_change_since", "Change since"],
    ["near_stop_count", "Near stop"],
    ["near_stop_threshold_pct", "Near-stop threshold"],
    ["grace_ending_count", `Grace ending ≤${GRACE_WARNING_DAYS} days`],
    ["stale_price_count", "Prices not updated"],
  ])("labelFor(%p) is %p", (key, expected) => {
    expect(labelFor(key)).toBe(expected);
  });
});

describe("formatValue for daily summary counts", () => {
  test.each([
    ["stale_price_count", 1, "1"],
    ["near_stop_count", 0, "0"],
    ["grace_ending_count", 2, "2"],
  ])("formatValue(%p, %p) is %p", (key, value, expected) => {
    expect(formatValue(key, value)).toBe(expected);
  });
});
