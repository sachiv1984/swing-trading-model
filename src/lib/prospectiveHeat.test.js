import { heatErrorReason, heatLevel, marketForTicker } from "./prospectiveHeat";

describe("marketForTicker", () => {
  test.each([
    ["AAPL", "US"],
    ["VOD.L", "UK"],
    ["vod.l", "UK"],
    [" VOD.L ", "UK"],
    ["VOD.", "US"],
    ["L", "US"],
    ["BRK.B", "US"],
    ["", "US"],
    [null, "US"],
    [undefined, "US"],
  ])("%p is %s", (ticker, expected) => expect(marketForTicker(ticker)).toBe(expected));
});

describe("heatLevel", () => {
  test.each([
    [0, "Low"],
    [9.9, "Low"],
    [9.96, "Low"],
    [10, "Moderate"],
    [19.99, "Moderate"],
    [20, "High"],
    [29.99, "High"],
    [30, "Extreme"],
    [112.5, "Extreme"],
    [null, null],
    [undefined, null],
    [NaN, null],
  ])("%p is %p", (percent, expected) => expect(heatLevel(percent)).toBe(expected));
});

describe("heatErrorReason", () => {
  test.each([
    ["stop_price must be less than entry_price", "the stop price must be below the entry price"],
    ["shares must be greater than 0", "shares and prices must be above zero"],
    ["entry_price and stop_price must be greater than 0", "shares and prices must be above zero"],
    ["portfolio value is zero; cannot calculate heat", "the portfolio has no value yet"],
    ["something new", "something new"],
    [null, "the reason was not given"],
    [undefined, "the reason was not given"],
  ])("%p", (error, expected) => expect(heatErrorReason(error)).toBe(expected));
});
