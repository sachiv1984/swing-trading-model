import { computeOpenR } from "./openR";
import { calcTradeR, rColour } from "./tradeR";
import { formatR } from "./format";

const position = (over = {}) => ({ entry_price: 200, initial_stop: 180, open_r: -1.1, split_pending: null, ...over });
const SPLIT = { split_pending: { ratio_label: "2:1" } };

test.each([
  ["a gain", 0.85, "+0.85R"],
  ["a loss", -1.1, "−1.10R"],
  ["price at entry", 0, "0.00R"],
  ["inexact", 0.5308, "+0.53R"],
])("%s", (_name, open_r, expected) => {
  const { value, reason } = computeOpenR(position({ open_r }));
  expect(formatR(value)).toBe(expected);
  expect(reason).toBeNull();
});

test("the server's value wins when the row's rounded entry and stop are equal", () => {
  expect(computeOpenR(position({ entry_price: 0.51, initial_stop: 0.51, open_r: 1.2 }))).toEqual({ value: 1.2, reason: null });
});

test.each([
  ["split pending", SPLIT, "Split to confirm"],
  ["split pending and no stop", { ...SPLIT, initial_stop: null }, "Split to confirm"],
  ["null stop", { initial_stop: null, open_r: null }, "No initial stop"],
  ["zero stop", { initial_stop: 0, open_r: null }, "No initial stop"],
  ["stop at entry", { initial_stop: 200, open_r: null }, "Stop at or above entry"],
  ["stop above entry", { initial_stop: 210, open_r: null }, "Stop at or above entry"],
  ["no price", { open_r: null }, "No price"],
])("%s gives a reason", (_name, over, reason) => {
  expect(computeOpenR(position(over))).toEqual({ value: null, reason });
});

test("a missing position has no Open R", () => {
  expect(computeOpenR(undefined).value).toBeNull();
});

// The same cases and results as tests/test_positions_open_r.py: a closed trade's R
// equals its last Open R at the exit price.
test.each([
  [1000, 900, 1085, 0.85],
  [200, 180, 178, -1.1],
  [123.45, 111.11, 130, 0.5308],
  [0.5549, 0.5051, 0.6049, 1.004],
])("calcTradeR: entry %d, stop %d, exit %d", (entry_price, stop_price, exit_price, expected) => {
  expect(calcTradeR({ entry_price, stop_price, exit_price })).toBeCloseTo(expected, 4);
});

test("calcTradeR is null without a usable stop", () => {
  expect(calcTradeR(null)).toBeNull();
  expect(calcTradeR({ entry_price: 10, exit_price: 12, stop_price: null })).toBeNull();
  expect(calcTradeR({ entry_price: 10, exit_price: 12, stop_price: 10 })).toBeNull();
});

test("rColour follows the sign", () => {
  expect(rColour(1)).toContain("emerald");
  expect(rColour(-1)).toContain("rose");
  expect(rColour(0)).toContain("slate-700");
  expect(rColour(null)).toContain("slate-600");
});
