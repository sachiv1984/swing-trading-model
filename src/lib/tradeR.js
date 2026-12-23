// R-multiple of a closed trade, for Trade History's R column.
// Spec: trade_history.md §R-Multiple Column; metrics_definitions.md §R-Multiple
// (Visualisation-Only): R = (exit_price - entry_price) / (entry_price - stop_price).
// Null when stop_price is absent or zero, or equals the entry price.
export function calcTradeR(trade) {
  if (!trade) return null;
  const { entry_price, exit_price, stop_price } = trade;
  if (!stop_price) return null;
  const risk = entry_price - stop_price;
  return risk === 0 ? null : (exit_price - entry_price) / risk;
}

// Profit/loss colour for a closed trade's R and for Open R.
export function rColour(r) {
  if (r === null) return "text-slate-600 dark:text-slate-400";
  if (r > 0) return "text-emerald-700 dark:text-emerald-400";
  if (r < 0) return "text-rose-700 dark:text-rose-400";
  return "text-slate-700 dark:text-slate-300";
}
