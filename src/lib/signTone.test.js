import { signTone, POSITIVE_TONE, NEGATIVE_TONE, NEUTRAL_TONE } from "./signTone";

describe("signTone", () => {
  test.each([
    [78.74, POSITIVE_TONE],
    [0.01, POSITIVE_TONE],
    [-0.01, NEGATIVE_TONE],
    [-1000, NEGATIVE_TONE],
    [0, NEUTRAL_TONE],
    [-0, NEUTRAL_TONE],
    ["12.5", POSITIVE_TONE],
    ["-3", NEGATIVE_TONE],
    ["abc", NEUTRAL_TONE],
    ["", NEUTRAL_TONE],
    [null, NEUTRAL_TONE],
    [undefined, NEUTRAL_TONE],
    [NaN, NEUTRAL_TONE],
    [Infinity, NEUTRAL_TONE],
  ])("signTone(%p) is %p", (value, expected) => {
    expect(signTone(value)).toBe(expected);
  });
});
