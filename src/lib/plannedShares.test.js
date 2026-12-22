import { hasPlannedShares } from "./plannedShares";

// ST-29 (BLG-FE-277, v9.20): the same rule as PreEntryValidationPanel's hasInputs
// (!!quantity && Number(quantity) > 0), on the form's string or number value.
describe("hasPlannedShares", () => {
  test.each([
    [null, false],
    [undefined, false],
    ["", false],
    ["   ", false],
    ["0", false],
    [0, false],
    ["-5", false],
    ["abc", false],
    ["1", true],
    [1, true],
    ["100", true],
    ["2.5", true],
  ])("hasPlannedShares(%p) is %p", (value, expected) => {
    expect(hasPlannedShares(value)).toBe(expected);
  });
});
