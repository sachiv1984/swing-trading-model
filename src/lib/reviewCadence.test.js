// positions.md §Last Reviewed Column, suppression rule (v2.46).
import { getReviewCadenceState, isGraceAlertSuppressed } from "./reviewCadence";

const daysAgo = (n) => new Date(Date.now() - n * 24 * 60 * 60 * 1000).toISOString();

describe("isGraceAlertSuppressed", () => {
  test.each([
    ["GRACE", 1, true],
    ["GRACE", 2, true],
    ["GRACE", 3, false],
    ["GRACE", null, false],
    ["LOSING", 1, false],
  ])("%s with %p days left → %p", (position_state, grace_days_remaining, expected) => {
    expect(isGraceAlertSuppressed({ position_state, grace_days_remaining, holding_days: 15 })).toBe(expected);
  });
});

describe("getReviewCadenceState", () => {
  const overdue = { position_state: "GRACE", grace_days_remaining: null, holding_days: 15, entry_date: daysAgo(15), last_reviewed_at: null };

  test("grace ended but the state not yet recomputed: the overdue review is highlighted", () => {
    expect(getReviewCadenceState(overdue, false)).toMatchObject({ label: "Not yet reviewed", flagged: true });
  });

  test("not highlighted while the drawdown review is active, or in the last days of grace", () => {
    expect(getReviewCadenceState(overdue, true).flagged).toBe(false);
    expect(getReviewCadenceState({ ...overdue, grace_days_remaining: 2 }, false).flagged).toBe(false);
  });
});
