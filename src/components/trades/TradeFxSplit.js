/**
 * "Price and currency" block in the Trade History expanded row, US trades only.
 *
 * ST-18 (EPIC-02, v9.19, BLG-FEAT-102). trade_history.md §Price and Currency Effect;
 * metrics_definitions.md §Price and Currency Effect (US Trades). Every figure comes
 * from GET /trades (price_effect_gbp, fx_effect_gbp, fees_gbp, pnl): the browser does
 * no arithmetic, so the lines add up exactly as the server defines them.
 */
import { formatCurrency } from "../../lib/format";
import { cn } from "../../lib/utils";

function toneOf(value) {
  const n = Number(value);
  if (!Number.isFinite(n) || Math.abs(n) < 0.005) return "text-slate-700 dark:text-slate-300";
  return n > 0 ? "text-app-positive" : "text-app-negative";
}

function Line({ id, label, value, className }) {
  return (
    <div data-testid={`trade-fx-split-${id}`} className="flex items-baseline justify-between gap-6 py-0.5">
      <span className="text-sm text-slate-600 dark:text-slate-400">{label}</span>
      <span className={cn("text-sm font-medium tabular-nums", className)}>{value}</span>
    </div>
  );
}

export default function TradeFxSplit({ trade }) {
  if (trade?.market !== "US") return null;

  const available = trade.price_effect_gbp != null && trade.fx_effect_gbp != null && trade.fees_gbp != null;

  return (
    <div className="space-y-2.5" data-testid="trade-fx-split" data-trade-id={trade.id}>
      <div className="flex items-center gap-2">
        <div className="w-2 h-2 rounded-full bg-sky-400" />
        <h4 className="text-xs font-semibold uppercase tracking-wider text-sky-700 dark:text-sky-400">Price and currency</h4>
      </div>
      {available ? (
        <div className="w-full max-w-sm bg-slate-100 dark:bg-slate-800/50 rounded-xl p-4 border border-slate-200 dark:border-slate-700/30">
          <p className="text-xs text-app-muted mb-2">
            Currency move is the effect of the pound–dollar rate changing between entry and exit.
          </p>
          <Line id="price" label="Price move" value={formatCurrency(trade.price_effect_gbp, { signed: true })} className={toneOf(trade.price_effect_gbp)} />
          <Line id="currency" label="Currency move" value={formatCurrency(trade.fx_effect_gbp, { signed: true })} className={toneOf(trade.fx_effect_gbp)} />
          <Line id="fees" label="Fees" value={formatCurrency(-Number(trade.fees_gbp), { signed: true })} className="text-app-muted" />
          <div className="border-t border-slate-300 dark:border-slate-600 mt-1.5 pt-1.5">
            <Line id="pnl" label="P&L" value={formatCurrency(trade.pnl, { signed: true })} className={toneOf(trade.pnl)} />
          </div>
        </div>
      ) : (
        <p className="text-sm text-app-muted" data-testid="trade-fx-split-unavailable">
          Price and currency: not available — this trade has no entry exchange rate.
        </p>
      )}
    </div>
  );
}
