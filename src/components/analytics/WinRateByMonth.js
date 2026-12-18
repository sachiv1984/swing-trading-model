import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { formatPercent } from "../../lib/format";
import { extremesSummary } from "../../lib/chartSummary";
import ChartDataToggle from "../ui/ChartDataToggle";

const CHART_NAME = "Win Rate by Month";

// WinRateByMonth - Component 12 (BLG-FEAT-05)
// Source: monthly_data from GET /analytics/metrics
// Fields: winRate, tradeCount (camelCase - toCamelCase applied by PerformanceAnalytics)
// Y-axis: fixed 0-100%. Reference line at 50%. Returns null when empty.

const BAR_ABOVE = "#34d399";
const BAR_BELOW = "#fb7185";

function barColour(winRate) {
  return winRate > 50 ? BAR_ABOVE : BAR_BELOW;
}

function formatMonth(monthStr) {
  if (!monthStr) return "";
  try {
    const [year, month] = monthStr.split("-");
    const d = new Date(Number(year), Number(month) - 1, 1);
    return d.toLocaleString("en-GB", { month: "short" }) + " " + String(year).slice(2);
  } catch {
    return monthStr;
  }
}

function WinRateTooltip({ active, payload, label }) {
  if (!active || !payload || payload.length === 0) return null;
  const d = payload[0].payload;
  return (
    <div className="rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 px-4 py-3 shadow-xl text-sm">
      <p className="font-semibold text-app-fg mb-1">{label}</p>
      <p className="text-slate-700 dark:text-slate-300">
        Win rate: <span className="font-medium text-app-fg">{formatPercent(d.winRate)}</span>
      </p>
      <p className="text-slate-600 dark:text-slate-400 text-xs mt-0.5">
        {d.tradeCount} trade{d.tradeCount !== 1 ? "s" : ""}
      </p>
    </div>
  );
}

export default function WinRateByMonth({ monthlyData = [] }) {
  if (!monthlyData || monthlyData.length === 0) return null;

  const chartData = monthlyData.map((d) => ({
    ...d,
    label: formatMonth(d.month),
    winRate: Math.max(0, Math.min(100, Number(d.winRate ?? 0))),
    // ST-03 (v9.20): AnalyticsSection.getMonthlyData() sends `trades`, not
    // `tradeCount`; the tooltip read "undefined trades" and the table "—".
    tradeCount: d.tradeCount ?? d.trades,
  }));
  // ST-03 (EPIC-01, v9.20, BLG-FE-350): text alternative.
  const summary = extremesSummary({
    what: "Win rate by month", points: chartData, label: (d) => d.label, value: (d) => d.winRate,
    format: (v) => formatPercent(v), unit: "month", units: "months",
  });

  return (
    <div className="rounded-2xl bg-app-raised border border-app-line p-6 backdrop-blur-sm">
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-app-fg">Win Rate by Month</h3>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
          Monthly win rate with 50% break-even reference
        </p>
      </div>

      <ResponsiveContainer width="100%" height={260}>
        <BarChart
          data={chartData}
          title={CHART_NAME}
          desc={summary ?? undefined}
          margin={{ top: 8, right: 16, left: 0, bottom: 4 }}
          barCategoryGap="30%"
        >
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />

          <XAxis
            dataKey="label"
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={{ stroke: "#334155" }}
            tickLine={false}
          />

          <YAxis
            domain={[0, 100]}
            tickFormatter={(v) => `${v}%`}
            tick={{ fill: "#94a3b8", fontSize: 12 }}
            axisLine={false}
            tickLine={false}
            width={42}
          />

          <Tooltip content={<WinRateTooltip />} cursor={{ fill: "rgba(255,255,255,0.04)" }} />

          <ReferenceLine y={50} stroke="#64748b" strokeDasharray="4 4" strokeWidth={1.5} />

          <Bar dataKey="winRate" radius={[4, 4, 0, 0]} maxBarSize={48}>
            {chartData.map((entry, index) => (
              <Cell key={`cell-${index}`} fill={barColour(entry.winRate)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <ChartDataToggle
        name={CHART_NAME}
        testId="win-rate-by-month-data"
        columns={[
          { key: "label", header: "Month" },
          { key: "winRate", header: "Win rate", format: (v) => formatPercent(v), align: "right" },
          { key: "tradeCount", header: "Trades", align: "right" },
        ]}
        rows={chartData}
      />
    </div>
  );
}
