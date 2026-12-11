import { regimeLabel } from "./regime";

// trade_plan.md §Regime at Entry Display (v1.32, plus the 2026-12-10 "Unknown" ruling).
describe("regimeLabel", () => {
  test.each([
    ["risk_on", "US", "Risk-on (US)"],
    ["risk_off", "UK", "Risk-off (UK)"],
    ["RISK_ON", "US", "Risk-on (US)"],
    [" Risk_Off ", "us", "Risk-off (US)"],
    ["unknown", "UK", "Unknown (UK)"],
    ["UNKNOWN", null, "Unknown"],
    ["risk_on", null, "Risk-on"],
    ["risk_on", undefined, "Risk-on"],
    ["risk_on", "", "Risk-on"],
    ["risk_on", "  ", "Risk-on"],
    ["", "US", "—"],
    ["   ", "US", "—"],
    [null, "US", "—"],
    [undefined, null, "—"],
    ["Risk-on market, tech leading", "US", "Risk-on market, tech leading"],
    ["risk_on_strong", "US", "risk_on_strong"],
    [0, "US", "0"],
    ["constructor", "US", "constructor"],
    ["toString", null, "toString"],
    ["__proto__", "UK", "__proto__"],
  ])("regimeLabel(%p, %p) → %p", (value, market, expected) => {
    expect(regimeLabel(value, market)).toBe(expected);
  });
});
