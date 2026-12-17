import { useState } from "react";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../ui/tabs";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ScatterChart, Scatter, ReferenceLine, Line, ComposedChart } from "recharts";
import { formatCurrency, formatPercent } from "../../lib/format";
import { extremesSummary, joinSummary } from "../../lib/chartSummary";
import ChartDataToggle from "../ui/ChartDataToggle";

// ST-03 (EPIC-01, v9.20, BLG-FE-350): each tab's chart has a name ("Time-Based
// Analysis: {tab}"), a one-sentence summary and "Show data" (design_system.md
// §Accessibility). Days and holding periods with no trades are left out of the
// summary, so an empty bar is never named the lowest.
const NAME = "Time-Based Analysis";
const gbp = (v) => formatCurrency(v, { signed: true });
const withTrades = (rows) => (rows || []).filter((r) => r.trades > 0);
const monthLabel = (ym) => {
  const [y, m] = String(ym).split("-");
  const d = new Date(Number(y), Number(m) - 1, 1);
  return Number.isNaN(d.getTime()) ? String(ym) : d.toLocaleString("en-GB", { month: "short", year: "numeric" });
};

function entrySummary(points) {
  const pts = (points || []).filter((p) => typeof p.pnl === "number" && Number.isFinite(p.pnl));
  if (pts.length === 0) return null;
  const uk = pts.filter((p) => p.market === "UK").length;
  const us = pts.filter((p) => p.market === "US").length;
  const lo = Math.min(...pts.map((p) => p.pnl));
  const hi = Math.max(...pts.map((p) => p.pnl));
  const trades = pts.length === 1 ? "1 trade" : `${pts.length} trades`;
  const range = lo === hi ? `P&L ${gbp(lo)}` : `P&L from ${gbp(lo)} to ${gbp(hi)}`;
  return `Entry price against P&L for ${trades} (${uk} UK, ${us} US): ${range}.`;
}

export default function TimeBasedCharts({ dayOfWeekData, monthlyData, holdingPeriodData, entryExitData }) {
  const [activeTab, setActiveTab] = useState("day");

  const daySummary = extremesSummary({
    what: "Average P&L by exit day", points: withTrades(dayOfWeekData), label: (d) => d.day, value: (d) => d.avgPnl,
    format: gbp, unit: "day with trades", units: "days with trades", prep: "on",
  });
  const months = monthlyData || [];
  const monthSummary = joinSummary(
    extremesSummary({
      what: "Monthly P&L", points: months, label: (d) => monthLabel(d.month), value: (d) => d.pnl,
      format: gbp, unit: "month", units: "months",
    }),
    months.length > 0 ? `Cumulative P&L ends at ${gbp(months[months.length - 1].cumulative)}.` : null,
  ) || null;
  const holdingSummary = extremesSummary({
    what: "Average P&L by holding period", points: withTrades(holdingPeriodData), label: (d) => d.period, value: (d) => d.avgPnl,
    format: gbp, unit: "holding period with trades", units: "holding periods with trades",
  });
  const entrySummaryText = entrySummary(entryExitData);

  return (
    <div className="rounded-2xl bg-app-raised border border-app-line p-6 backdrop-blur-sm">
      <h3 className="text-lg font-semibold text-app-fg mb-6">Time-Based Analysis</h3>
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        {/* ST-06 (v9.17, performance.md §9): scrolls inside itself so the four
            tabs do not widen the page at 390 px. */}
        <TabsList className="bg-slate-50 dark:bg-slate-900/50 mb-6 max-w-full overflow-x-auto justify-start">
          <TabsTrigger value="day">Day of Week</TabsTrigger>
          <TabsTrigger value="month">Monthly</TabsTrigger>
          <TabsTrigger value="holding">Holding Period</TabsTrigger>
          <TabsTrigger value="entry">Entry Analysis</TabsTrigger>
        </TabsList>

        <TabsContent value="day" className="space-y-4">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={dayOfWeekData} title={`${NAME}: Day of Week`} desc={daySummary ?? undefined}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="day" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                labelStyle={{ color: '#f8fafc' }}
              />
              <ReferenceLine y={0} stroke="#64748b" />
              <Bar dataKey="avgPnl" fill="#06b6d4" name="Avg P&L" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
          <ChartDataToggle
            name={`${NAME}: Day of Week`}
            testId="time-day-data"
            columns={[
              { key: "day", header: "Exit day" },
              { key: "avgPnl", header: "Avg P&L", format: (v, r) => (r.trades > 0 ? gbp(v) : "—"), align: "right" },
              { key: "trades", header: "Trades", align: "right" },
            ]}
            rows={dayOfWeekData}
          />
          {/* ST-12 (BLG-FE-94, EPIC-04, v8.5): grid-cols-3 sm:grid-cols-5 --
              a fixed 5-column grid with no mobile breakpoint left each cell
              (day label + trade count) too narrow on common mobile
              viewports (~69px at 375px width). analytics.md's Responsive
              Behavior section doesn't name this specific grid, but the
              page-wide "no fixed multi-column grid without a mobile
              breakpoint" pattern applies -- confirmed against the 5 other
              grids in this component/page family, all of which already
              collapse on mobile. */}
          <div className="grid grid-cols-3 sm:grid-cols-5 gap-2 text-xs text-center">
            {dayOfWeekData.map((day, idx) => (
              <div key={idx} className="p-2 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                <p className="text-slate-600 dark:text-slate-400">{day.day}</p>
                <p className="text-app-fg font-semibold">{day.trades} trades</p>
              </div>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="month" className="space-y-4">
          <ResponsiveContainer width="100%" height={300}>
            <ComposedChart data={monthlyData} title={`${NAME}: Monthly`} desc={monthSummary ?? undefined}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="month" stroke="#94a3b8" angle={-45} textAnchor="end" height={80} />
              <YAxis yAxisId="left" stroke="#94a3b8" />
              <YAxis yAxisId="right" orientation="right" stroke="#8b5cf6" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                labelStyle={{ color: '#f8fafc' }}
              />
              <ReferenceLine y={0} stroke="#64748b" yAxisId="left" />
              <Bar yAxisId="left" dataKey="pnl" fill="#06b6d4" name="Monthly P&L" radius={[8, 8, 0, 0]} />
              <Line yAxisId="right" type="monotone" dataKey="cumulative" stroke="#8b5cf6" strokeWidth={2} name="Cumulative P&L" />
            </ComposedChart>
          </ResponsiveContainer>
          <ChartDataToggle
            name={`${NAME}: Monthly`}
            testId="time-month-data"
            columns={[
              { key: "month", header: "Month", format: (v) => monthLabel(v) },
              { key: "pnl", header: "Monthly P&L", format: (v) => gbp(v), align: "right" },
              { key: "cumulative", header: "Cumulative P&L", format: (v) => gbp(v), align: "right" },
              { key: "trades", header: "Trades", align: "right" },
            ]}
            rows={monthlyData}
          />
        </TabsContent>

        <TabsContent value="holding" className="space-y-4">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={holdingPeriodData} title={`${NAME}: Holding Period`} desc={holdingSummary ?? undefined}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey="period" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                labelStyle={{ color: '#f8fafc' }}
              />
              <ReferenceLine y={0} stroke="#64748b" />
              <Bar dataKey="avgPnl" fill="#10b981" name="Avg P&L" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
          <ChartDataToggle
            name={`${NAME}: Holding Period`}
            testId="time-holding-data"
            columns={[
              { key: "period", header: "Holding period" },
              { key: "avgPnl", header: "Avg P&L", format: (v, r) => (r.trades > 0 ? gbp(v) : "—"), align: "right" },
              { key: "trades", header: "Trades", align: "right" },
              { key: "winRate", header: "Win rate", format: (v, r) => (r.trades > 0 ? formatPercent(Number(v), { dp: 0 }) : "—"), align: "right" },
            ]}
            rows={holdingPeriodData}
          />
          <div className="grid grid-cols-3 sm:grid-cols-5 gap-2 text-xs text-center">
            {holdingPeriodData.map((period, idx) => (
              <div key={idx} className="p-2 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                <p className="text-slate-600 dark:text-slate-400">{period.period}</p>
                <p className="text-app-fg font-semibold">{period.trades} trades</p>
                <p className="text-slate-600 dark:text-slate-400">{period.winRate}% win</p>
              </div>
            ))}
          </div>
        </TabsContent>

        <TabsContent value="entry" className="space-y-4">
          <ResponsiveContainer width="100%" height={300}>
            <ScatterChart title={`${NAME}: Entry Analysis`} desc={entrySummaryText ?? undefined}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis type="number" dataKey="entryPrice" name="Entry Price" stroke="#94a3b8" />
              <YAxis type="number" dataKey="pnl" name="P&L" stroke="#94a3b8" />
              <Tooltip
                cursor={{ strokeDasharray: '3 3' }}
                contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #334155', borderRadius: '8px' }}
                labelStyle={{ color: '#f8fafc' }}
              />
              <ReferenceLine y={0} stroke="#64748b" />
              <Scatter name="UK" data={entryExitData.filter(d => d.market === 'UK')} fill="#06b6d4" />
              <Scatter name="US" data={entryExitData.filter(d => d.market === 'US')} fill="#8b5cf6" />
            </ScatterChart>
          </ResponsiveContainer>
          <ChartDataToggle
            name={`${NAME}: Entry Analysis`}
            testId="time-entry-data"
            columns={[
              { key: "ticker", header: "Ticker" },
              { key: "market", header: "Market" },
              { key: "entryPrice", header: "Entry price", format: (v) => (typeof v === "number" ? v.toFixed(2) : "—"), align: "right" },
              { key: "pnl", header: "P&L", format: (v) => gbp(v), align: "right" },
            ]}
            rows={entryExitData}
          />
          <div className="flex items-center justify-center gap-6 text-xs">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-cyan-500" />
              <span className="text-slate-600 dark:text-slate-400">UK Market</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-violet-500" />
              <span className="text-slate-600 dark:text-slate-400">US Market</span>
            </div>
          </div>
        </TabsContent>
      </Tabs>
    </div>
  );
}
