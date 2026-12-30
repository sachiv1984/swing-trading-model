import { preEntryResultKey, preEntrySubject, fieldsDifferentFromPlan, getPlanPreEntryRow } from "./preEntryChecks";

const LINKED = Date.parse("2026-12-30T12:00:00Z");
const hoursBefore = (h) => new Date(LINKED - h * 3600 * 1000).toISOString();
const plan = (overrides = {}, snap = {}) => ({
  pre_entry_override_acknowledged: null,
  pre_entry_validation_snapshot: {
    captured_at: hoursBefore(1),
    advisory_status: "pass",
    checks: [],
    inputs: { quantity: 100, entry_price: 200, stop_price: 180 },
    ...snap,
  },
  ...overrides,
});
const SAME = { quantity: "100", entry_price: "200.00", stop_price: 180 };

describe("preEntryResultKey", () => {
  const a = { rule: "regime_gate", status: "pass", detail: "x" };
  const b = { rule: "cash_constraint", status: "warn", detail: "y" };
  test("ignores order and detail text", () => {
    expect(preEntryResultKey({ advisory_status: "warn", checks: [a, b] })).toBe(
      preEntryResultKey({ advisory_status: "warn", checks: [{ ...b, detail: "z" }, a] }),
    );
  });
  test("changes when a second rule warns", () => {
    expect(preEntryResultKey({ advisory_status: "warn", checks: [a, b] })).not.toBe(
      preEntryResultKey({ advisory_status: "warn", checks: [{ ...a, status: "warn" }, b] }),
    );
  });
  test.each([[null], [undefined], [{}], [{ advisory_status: null, checks: [a] }]])("%j is not a result", (snapshot) => {
    expect(preEntryResultKey(snapshot)).toBeNull();
  });
  test("a missing checks list still gives a key", () => {
    expect(preEntryResultKey({ advisory_status: "pass" })).toBe("pass|");
  });
});

describe("fieldsDifferentFromPlan", () => {
  const keys = (planned, entered) => fieldsDifferentFromPlan(planned, entered).map((f) => f.key);
  test.each([
    [100, 105, false],
    [100, 95, false],
    [100, 106, true],
    [100, 94, true],
    [1, 1.05, false], // (1.05 - 1) / 1 is a little over 0.05 in binary
    [200, 210, false],
    [200, 210.01, true],
    [100, "106", true],
    [100, "", false],
    [100, null, false],
    [100, undefined, false],
    [100, "abc", false],
    [100, 0, false],
    [100, -5, false],
    [null, 100, false],
    [0, 100, false],
  ])("planned %p, entered %p: different = %p", (planned, entered, different) => {
    expect(keys({ quantity: planned }, { quantity: entered })).toEqual(different ? ["quantity"] : []);
  });
  test("missing inputs on either side", () => {
    expect(keys(undefined, SAME)).toEqual([]);
    expect(keys({ quantity: 100 }, undefined)).toEqual([]);
  });
});

describe("getPlanPreEntryRow", () => {
  const row = (p, entered = SAME) => getPlanPreEntryRow(p, LINKED, entered);

  test("no plan, no snapshot or no captured_at: the panel, with no reason", () => {
    const shown = { showPanel: true, reason: null, onPlanText: null };
    expect(row(null)).toEqual(shown);
    expect(row({ pre_entry_validation_snapshot: null })).toEqual(shown);
    expect(row(plan({}, { captured_at: null }))).toEqual(shown);
  });

  test.each([
    [{ quantity: 106 }, "Your shares differ from the linked plan by more than 5%, so the checks have been run again."],
    [{ entry_price: 210.01 }, "Your entry price differs from the linked plan by more than 5%, so the checks have been run again."],
    [{ stop_price: 150 }, "Your stop differs from the linked plan by more than 5%, so the checks have been run again."],
    [{ quantity: 50, stop_price: 150 }, "Your shares and stop differ from the linked plan by more than 5%, so the checks have been run again."],
    [
      { quantity: 50, entry_price: 300, stop_price: 150 },
      "Your shares, entry price and stop differ from the linked plan by more than 5%, so the checks have been run again.",
    ],
  ])("%j shows the panel and names the fields", (change, reason) => {
    expect(row(plan(), { ...SAME, ...change })).toEqual({ showPanel: true, reason, onPlanText: null });
    // The numbers are tested before the acknowledgement rows.
    const acknowledged = plan({ pre_entry_override_acknowledged: true }, { advisory_status: "warn" });
    expect(row(acknowledged, { ...SAME, ...change }).reason).toBe(reason);
  });

  test("exactly 24 hours old is fresh; older shows the age line, even with different numbers", () => {
    expect(row(plan({}, { captured_at: hoursBefore(24) })).showPanel).toBe(false);
    const stale = plan({}, { captured_at: new Date(LINKED - 24 * 3600 * 1000 - 60000).toISOString() });
    expect(row(stale, { ...SAME, quantity: 110 }).reason).toBe(
      "The linked plan's checks are more than a day old, so they have been run again.",
    );
  });

  test("within 5%: the plan's own row applies", () => {
    expect(row(plan()).onPlanText).toBe("Pre-entry checks were run on the linked plan.");
    expect(row(plan(), { ...SAME, quantity: "" }).showPanel).toBe(false);
    expect(row(plan({ pre_entry_override_acknowledged: true }, { advisory_status: "fail" })).onPlanText).toBe(
      "Pre-entry checks were run on the linked plan, and their warnings were acknowledged there.",
    );
    expect(row(plan({}, { advisory_status: "warn" })).reason).toBe(
      "The linked plan's checks had warnings that were not acknowledged.",
    );
  });
});

describe("preEntrySubject", () => {
  test.each([
    ["case and spaces do not matter", ["aapl ", "US"], ["AAPL", "US"], true],
    ["another ticker", ["AAPL", "US"], ["MSFT", "US"], false],
    ["another market", ["GSK", "UK"], ["GSK", "US"], false],
    ["missing values", [undefined, null], ["", undefined], true],
  ])("%s", (_name, a, b, same) => expect(preEntrySubject(...a) === preEntrySubject(...b)).toBe(same));
});
