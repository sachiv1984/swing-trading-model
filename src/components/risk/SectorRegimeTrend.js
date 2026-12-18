import { useQuery } from "@tanstack/react-query";
import { api } from "../../api/base44Client";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { formatPercent } from "../../lib/format";
import ChartDataToggle from "../ui/ChartDataToggle";

// ST-03 (EPIC-01, v9.20, BLG-FE-350): text alternative (design_system.md
// §Accessibility). Summary: the range of weeks and the largest sector in the
// latest week; the table has one column per sector plus the two regimes.
const CHART_NAME = "Sector & Regime Exposure Trend";

export function sectorTrendSummary(weeks) {
  const ws = (weeks || []).filter((w) => w && w.week_start);
  if (ws.length === 0) return null;
  const last = ws[ws.length - 1];
  const top = (last.sectors || []).reduce(
    (best, s) => (typeof s.exposure_pct === "number" && (best === null || s.exposure_pct > best.exposure_pct) ? s : best),
    null,
  );
  const headline = top ? `largest sector in the latest week ${top.sector_name} at ${formatPercent(top.exposure_pct)}` : "no sector exposure";
  if (ws.length === 1) return `Sector exposure for the week of ${last.week_start}: ${headline}.`;
  return `Sector exposure by week from ${ws[0].week_start} to ${last.week_start}: ${headline}.`;
}

const DEFAULT_TREND_WEEKS = 12;
const SECTOR_COLOURS = ["#3b82f6", "#10b981", "#f59e0b", "#8b5cf6", "#ec4899"];
const OTHER_COLOUR = "#64748b";

function colourForSector(index, name) {
  if (name === "Other") return OTHER_COLOUR;
  return SECTOR_COLOURS[index % SECTOR_COLOURS.length];
}

function reshapeWeeksForChart(weeks) {
  return weeks.map((w) => {
    const row = { week_start: w.week_start };
    for (const s of w.sectors) {
      row[s.sector_name] = s.exposure_pct;
    }
    return row;
  });
}

function SectorTrendTooltip({ active, payload, label }) {
  if (!active || !payload || payload.length === 0) return null;
  return (
    <div className="rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 px-4 py-3 shadow-xl text-sm">
      <p className="font-semibold text-app-fg mb-1">{label}</p>
      {payload.map((p) => (
        <p key={p.dataKey} className="text-slate-700 dark:text-slate-300">
          {p.dataKey}: <span className="font-medium text-app-fg">{formatPercent(p.value)}</span>
        </p>
      ))}
    </div>
  );
}

const REGIME_SEGMENT = {
  on: { tone: "bg-emerald-500/70", text: "risk-on" },
  off: { tone: "bg-amber-500/70", text: "risk-off" },
  unknown: { tone: "bg-slate-400/60", text: "unknown (index data unavailable)" },
};

function regimeSegment(value) {
  if (value == null) return REGIME_SEGMENT.unknown;
  return value ? REGIME_SEGMENT.on : REGIME_SEGMENT.off;
}

function RegimeRow({ label, weeks, field }) {
  return (
    <div className="flex items-center gap-2" data-testid={`regime-row-${field}`}>
      <span className="text-xs text-slate-600 dark:text-slate-400 w-8 shrink-0">{label}</span>
      <div className="flex gap-0.5 flex-1">
        {weeks.map((w) => {
          const segment = regimeSegment(w[field]);
          return (
            <div
              key={w.week_start}
              className={`h-4 flex-1 rounded-sm ${segment.tone}`}
              title={`${w.week_start}: ${label} ${segment.text}`}
              aria-label={`${label} regime ${segment.text} for week of ${w.week_start}`}
            />
          );
        })}
      </div>
    </div>
  );
}

function RegimeTrendStrip({ weeks }) {
  return (
    <div className="flex flex-col gap-1.5 mt-4">
      <RegimeRow label="US" weeks={weeks} field="regime_us" />
      <RegimeRow label="UK" weeks={weeks} field="regime_uk" />
    </div>
  );
}

function CardShell({ children }) {
  return (
    <div className="bg-white dark:bg-slate-900 rounded-xl p-4 border border-slate-200 dark:border-slate-800">
      <h2 className="text-sm font-medium text-slate-700 dark:text-slate-300 mb-3">Sector &amp; Regime Exposure Trend</h2>
      {children}
    </div>
  );
}

function SectorTrendChart({ weeks }) {
  const chartData = reshapeWeeksForChart(weeks);
  const sectorNames = weeks.length > 0 ? weeks[weeks.length - 1].sectors.map((s) => s.sector_name) : [];

  return (
    <ResponsiveContainer width="100%" height={220}>
      <AreaChart
        data={chartData}
        margin={{ top: 8, right: 8, left: 0, bottom: 4 }}
        title={CHART_NAME}
        desc={sectorTrendSummary(weeks) ?? undefined}
      >
        <CartesianGrid strokeDasharray="3 3" stroke="#334155" vertical={false} />
        <XAxis
          dataKey="week_start"
          tick={{ fill: "#94a3b8", fontSize: 11 }}
          axisLine={{ stroke: "#334155" }}
          tickLine={false}
        />
        <YAxis
          tickFormatter={(v) => `${v}%`}
          tick={{ fill: "#94a3b8", fontSize: 12 }}
          axisLine={false}
          tickLine={false}
          width={44}
        />
        <Tooltip content={<SectorTrendTooltip />} />
        <Legend wrapperStyle={{ fontSize: 12, color: "#94a3b8" }} />
        {sectorNames.map((name, i) => (
          <Area
            key={name}
            type="monotone"
            dataKey={name}
            stackId="sectors"
            stroke={colourForSector(i, name)}
            fill={colourForSector(i, name)}
            fillOpacity={0.5}
          />
        ))}
      </AreaChart>
    </ResponsiveContainer>
  );
}

function SectorTrendData({ weeks }) {
  const sectorNames = weeks.length > 0 ? weeks[weeks.length - 1].sectors.map((s) => s.sector_name) : [];
  const rows = reshapeWeeksForChart(weeks).map((r, i) => ({
    ...r,
    regime_us: regimeSegment(weeks[i].regime_us).text,
    regime_uk: regimeSegment(weeks[i].regime_uk).text,
  }));
  const pct = (v) => (typeof v === "number" ? formatPercent(v) : "—");
  return (
    <ChartDataToggle
      name={CHART_NAME}
      testId="sector-regime-trend-data"
      columns={[
        { key: "week_start", header: "Week of" },
        ...sectorNames.map((name) => ({ key: name, header: name, format: pct, align: "right" })),
        { key: "regime_us", header: "US regime" },
        { key: "regime_uk", header: "UK regime" },
      ]}
      rows={rows}
    />
  );
}

export default function SectorRegimeTrend() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["sector-regime-trend"],
    queryFn: () => api.portfolio.sectorRegimeTrend(DEFAULT_TREND_WEEKS),
    staleTime: 60_000,
  });

  if (isLoading) {
    return (
      <CardShell>
        <div className="h-48 rounded-lg bg-slate-100 dark:bg-slate-800 animate-pulse" />
      </CardShell>
    );
  }

  if (isError) {
    return (
      <CardShell>
        <p className="text-sm text-slate-600 dark:text-slate-400">Unable to load exposure trend.</p>
      </CardShell>
    );
  }

  if (data?.insufficient_history) {
    const weeksAvailable = data?.weeks_available ?? 0;
    return (
      <CardShell>
        <p className="text-sm text-slate-600 dark:text-slate-400">
          Not enough history yet to show a trend (8 weeks of data required; {weeksAvailable} available).
        </p>
      </CardShell>
    );
  }

  const weeks = data?.weeks ?? [];
  return (
    <CardShell>
      <SectorTrendChart weeks={weeks} />
      <RegimeTrendStrip weeks={weeks} />
      <SectorTrendData weeks={weeks} />
    </CardShell>
  );
}
