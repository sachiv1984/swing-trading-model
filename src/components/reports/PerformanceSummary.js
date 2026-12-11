import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, Target, Shield, DollarSign, Percent } from "lucide-react";
import { formatCurrency } from "../../lib/format";

// ST-18 (BLG-FEAT-102), performance.md §5.1a: the period's US price and
// currency split, read from GET /analytics/metrics summary (no browser maths).
export function UsFxSplit({ split }) {
  const included = split?.tradeCount ?? 0;
  const excluded = split?.excludedCount ?? 0;
  if (included + excluded === 0) return null;
  const figures = included > 0 && split.price != null && split.fx != null && split.fees != null;
  const tone = (v) => (Math.abs(v) < 0.005 ? "text-app-fg" : v > 0 ? "text-app-positive" : "text-app-negative");
  return (
    <div data-testid="perf-us-fx-split" className="mt-4 p-3 rounded-xl bg-app-raised dark:bg-slate-800 border border-slate-200 dark:border-slate-700/30">
      <p className="text-xs text-slate-600 dark:text-slate-400">US trades: price and currency</p>
      {figures && (
        <p data-testid="perf-us-fx-split-figures" className="text-sm font-semibold tabular-nums text-app-fg">
          Price move <span className={tone(split.price)}>{formatCurrency(split.price, { signed: true })}</span>
          {" · "}Currency move <span className={tone(split.fx)}>{formatCurrency(split.fx, { signed: true })}</span>
          {" · "}Fees <span className="text-app-muted">{formatCurrency(split.fees)}</span>
          {" · "}{included} US {included === 1 ? "trade" : "trades"}
        </p>
      )}
      {excluded > 0 && (
        <p data-testid="perf-us-fx-split-excluded" className="text-xs text-app-muted">
          {excluded === 1
            ? "1 US trade without an entry exchange rate is left out."
            : `${excluded} US trades without an entry exchange rate are left out.`}
        </p>
      )}
    </div>
  );
}

// Performance → Analytics (performance.md v1.1 §4): Best / Worst Trade rows
// removed; Best / Worst Trades lists them with detail.
export default function PerformanceSummary({ metrics, period }) {
  const netPnL = metrics.totalPnL - metrics.totalFees;
  const summaryItems = [
    {
      label: "Gross Profit",
      value: formatCurrency(metrics.grossProfit),
      icon: TrendingUp,
      color: "text-app-positive"
    },
    {
      label: "Gross Loss",
      value: formatCurrency(metrics.grossLoss),
      icon: TrendingDown,
      color: "text-app-negative"
    },
    {
      label: "Average Win",
      value: formatCurrency(metrics.avgWin),
      icon: Target,
      color: "text-cyan-700 dark:text-cyan-400"
    },
    {
      label: "Average Loss",
      value: formatCurrency(metrics.avgLoss),
      icon: Shield,
      color: "text-app-warning"
    },
    {
      label: "Total Fees",
      value: formatCurrency(metrics.totalFees),
      icon: DollarSign,
      color: "text-slate-600 dark:text-slate-400"
    },
    {
      label: "Net P&L",
      value: formatCurrency(netPnL),
      icon: Percent,
      color: netPnL > 0 ? "text-app-positive" : netPnL < 0 ? "text-app-negative" : "text-slate-700 dark:text-slate-300"
    }
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="rounded-2xl bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800 border border-app-line p-6"
    >
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-semibold text-app-fg">Performance Summary</h3>
          <p className="text-sm text-slate-600 dark:text-slate-400">{period}</p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-4">
        {summaryItems.map((item, idx) => {
          const Icon = item.icon;
          return (
            <div 
              key={idx}
              className="flex items-center gap-3 p-3 rounded-xl bg-app-raised border border-slate-200 dark:border-slate-700/30"
            >
              <div className={`p-2 rounded-lg bg-slate-100 dark:bg-slate-700/50 ${item.color}`}>
                <Icon className="w-4 h-4" />
              </div>
              <div>
                <p className="text-xs text-slate-600 dark:text-slate-400">{item.label}</p>
                <p className={`text-sm font-semibold ${item.color}`}>{item.value}</p>
              </div>
            </div>
          );
        })}
      </div>

      <UsFxSplit split={metrics.usSplit} />
    </motion.div>
  );
}
