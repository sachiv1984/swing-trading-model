// ST-18 (EPIC-02, v9.19, BLG-FEAT-102): toSummary maps the US price and currency
// split from GET /analytics/metrics summary without computing anything.
import { toSummary } from "./performanceMetrics";

describe("toSummary usSplit", () => {
  it("maps the five summary fields", () => {
    const s = toSummary({ summary: {
      us_price_effect_gbp: 160, us_fx_effect_gbp: -36.92, us_fees_gbp: 9,
      us_split_trade_count: 1, us_split_excluded_count: 2,
    } });
    expect(s.usSplit).toEqual({ price: 160, fx: -36.92, fees: 9, tradeCount: 1, excludedCount: 2 });
  });

  it("keeps null sums null, never 0", () => {
    const s = toSummary({ summary: {
      us_price_effect_gbp: null, us_fx_effect_gbp: null, us_fees_gbp: null,
      us_split_trade_count: 0, us_split_excluded_count: 1,
    } });
    expect(s.usSplit.price).toBeNull();
    expect(s.usSplit.excludedCount).toBe(1);
  });

  it("treats a response without the fields (older server) as no US trades", () => {
    expect(toSummary({ summary: { total_pnl: 5 } }).usSplit).toEqual({
      price: null, fx: null, fees: null, tradeCount: 0, excludedCount: 0,
    });
    expect(toSummary(undefined).usSplit.tradeCount).toBe(0);
  });
});
