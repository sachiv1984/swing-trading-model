import { useQuery } from "@tanstack/react-query";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ReferenceLine, ResponsiveContainer, Cell } from "recharts";
import { TrendingUp, Loader2, AlertCircle } from "lucide-react";
import { api } from "../../api/base44Client";
import { formatPercent, formatR } from "../../lib/format";
import { distributionSummary } from "../../lib/chartSummary";
import ChartDataToggle from "../ui/ChartDataToggle";

// ST-03 (EPIC-01, v9.20, BLG-FE-350): text alternative.
const CHART_NAME = "R-Multiple Distribution";

const getBarColor = (range) => {
  if (!range) return "#64748b";
  if (range.startsWith("-")) return "#ef4444";
  if (range.startsWith("0")) return "#64748b";
  return "#10b981";
};

export default function RMultipleDistribution() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["r-multiple-distribution"],
    queryFn: () => api.analytics.rMultipleDistribution(),
    retry: 1,
  });

  return (
    <div className="rounded-2xl bg-app-raised border border-app-line backdrop-blur-sm overflow-hidden">
      <div className="p-6 border-b border-app-line">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-app-fg">R-Multiple Distribution</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">Canonical metric — server-side computed frequency of R-multiple outcomes</p>
          </div>
        </div>
      </div>

      <div className="p-6">
        {isLoading && (
          <div className="flex items-center justify-center py-16">
            <Loader2 className="w-8 h-8 animate-spin text-app-muted" />
          </div>
        )}

        {error && (
          <div className="flex items-center gap-2 p-4 bg-rose-500/10 border border-rose-500/30 rounded-lg text-rose-800 dark:text-rose-400">
            <AlertCircle className="w-4 h-4 shrink-0" />
            <p className="text-sm">Failed to load R-multiple distribution data.</p>
          </div>
        )}

        {!isLoading && !error && (!data?.buckets || data.buckets.length === 0) && (
          <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-lg">
            <p className="text-sm text-app-warning">Not enough closed trades for R-multiple distribution.</p>
          </div>
        )}

        {!isLoading && !error && data?.buckets?.length > 0 && (
          <div className="space-y-6">
            {/* Stat cards — fields: median_r, pct_above_1r, avg_winner_r, avg_loser_r */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
                <div className="text-xs text-slate-600 dark:text-slate-400 mb-1">Median R</div>
                <div className={`text-2xl font-bold ${data.median_r > 0 ? "text-cyan-700 dark:text-cyan-400" : data.median_r < 0 ? "text-app-negative" : "text-slate-700 dark:text-slate-300"}`}>
                  {data.median_r != null ? formatR(data.median_r) : "—"}
                </div>
              </div>
              <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
                <div className="text-xs text-slate-600 dark:text-slate-400 mb-1">% &gt; 1R</div>
                <div className="text-2xl font-bold text-app-positive">
                  {data.pct_above_1r != null ? formatPercent(data.pct_above_1r) : "—"}
                </div>
              </div>
              <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
                <div className="text-xs text-slate-600 dark:text-slate-400 mb-1">Avg Winner</div>
                <div className="text-2xl font-bold text-app-positive">
                  {data.avg_winner_r != null ? formatR(data.avg_winner_r) : "—"}
                </div>
              </div>
              <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
                <div className="text-xs text-slate-600 dark:text-slate-400 mb-1">Avg Loser</div>
                <div className="text-2xl font-bold text-app-negative">
                  {data.avg_loser_r != null ? formatR(data.avg_loser_r) : "—"}
                </div>
              </div>
            </div>

            {/* Histogram */}
            <ResponsiveContainer width="100%" height={260}>
              <BarChart
                data={data.buckets}
                margin={{ top: 8, right: 8, left: 0, bottom: 40 }}
                title={CHART_NAME}
                desc={distributionSummary({ what: "R-multiple distribution", points: data.buckets, label: (b) => b.range, count: (b) => b.count }) ?? undefined}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
                <XAxis
                  dataKey="range"
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 11 }}
                  angle={-40}
                  textAnchor="end"
                  height={60}
                />
                <YAxis
                  stroke="#64748b"
                  tick={{ fill: "#94a3b8", fontSize: 12 }}
                  allowDecimals={false}
                  label={{ value: "Frequency", angle: -90, position: "insideLeft", fill: "#64748b", fontSize: 11 }}
                />
                <Tooltip content={(() => {
                  const total = data.buckets.reduce((sum, b) => sum + b.count, 0);
                  return ({ active, payload, label }) => {
                    if (!active || !payload?.length) return null;
                    const count = payload[0].value;
                    const pct = total > 0 ? Math.round((count / total) * 100) : 0;
                    return (
                      <div style={{ backgroundColor: "#1e293b", border: "1px solid #334155", borderRadius: "8px", padding: "12px" }}>
                        <p style={{ color: "#e2e8f0", fontWeight: 600, marginBottom: 4 }}>{label}</p>
                        <p style={{ color: "#cbd5e1", fontSize: 14 }}>{count} trade{count !== 1 ? "s" : ""}</p>
                        <p style={{ color: "#94a3b8", fontSize: 12 }}>{pct}% of closed trades</p>
                      </div>
                    );
                  };
                })()}  />
                <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                  {data.buckets.map((entry, i) => (
                    <Cell key={i} fill={getBarColor(entry.range)} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
            <ChartDataToggle
              name={CHART_NAME}
              testId="r-multiple-distribution-data"
              className="!mt-2"
              columns={[
                { key: "range", header: "R range" },
                { key: "count", header: "Trades", align: "right" },
                {
                  key: "pct", header: "% of closed trades", align: "right",
                  format: (_, b) => {
                    const total = data.buckets.reduce((sum, x) => sum + x.count, 0);
                    return `${total > 0 ? Math.round((b.count / total) * 100) : 0}%`;
                  },
                },
              ]}
              rows={data.buckets}
            />
          </div>
        )}
      </div>
    </div>
  );
}
