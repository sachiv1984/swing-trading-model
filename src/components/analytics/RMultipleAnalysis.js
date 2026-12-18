import { useState } from "react";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { TrendingUp, ChevronDown, ChevronUp, ArrowUpDown } from "lucide-react";
import { Badge } from "../ui/badge";
import { formatPercent, formatR } from "../../lib/format";
import { signTone } from "../../lib/signTone";
import { distributionSummary } from "../../lib/chartSummary";
import ChartDataToggle from "../ui/ChartDataToggle";

// ST-03 (EPIC-01, v9.20, BLG-FE-350): text alternative for the Distribution chart.
const CHART_NAME = "R-Multiple Analysis: Distribution";

export default function RMultipleAnalysis({ trades }) {
  const [expandedTags, setExpandedTags] = useState(false);
  const [tagSortBy, setTagSortBy] = useState("avgR");
  const [tagSortDir, setTagSortDir] = useState("desc");

  // Calculate R-multiple for each trade
  const calculateRMultiples = () => {
    return trades
      .filter(t => t.stop_price && t.entry_price && t.exit_price)
      .map(t => {
        const risk = Math.abs(t.entry_price - t.stop_price);
        const pnl = t.exit_price - t.entry_price;
        const rMultiple = risk === 0 ? 0 : pnl / risk;
        return { ...t, rMultiple };
      });
  };

  const tradesWithR = calculateRMultiples();

  // Check if we have valid data
  if (tradesWithR.length === 0) {
    return (
      <div className="rounded-2xl bg-app-raised border border-app-line backdrop-blur-sm p-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-app-fg">R-Multiple Analysis</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">Risk-adjusted returns</p>
          </div>
        </div>
        <div className="mt-4 p-4 bg-amber-500/10 border border-amber-500/30 rounded-lg">
          <p className="text-sm text-app-warning">R-Multiple requires stop prices to be defined for all trades</p>
        </div>
      </div>
    );
  }

  if (tradesWithR.length < 10) {
    return (
      <div className="rounded-2xl bg-app-raised border border-app-line backdrop-blur-sm p-6">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-app-fg">R-Multiple Analysis</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">Risk-adjusted returns</p>
          </div>
        </div>
        <div className="mt-4 p-4 bg-amber-500/10 border border-amber-500/30 rounded-lg">
          <p className="text-sm text-app-warning">Need 10+ trades for meaningful R-Multiple analysis ({tradesWithR.length} trades found)</p>
        </div>
      </div>
    );
  }

  // Calculate distribution
  const buckets = [
    { label: "-3R+", min: -Infinity, max: -2, count: 0 },
    { label: "-2R to -1R", min: -2, max: -1, count: 0 },
    { label: "-1R to 0R", min: -1, max: 0, count: 0 },
    { label: "0R to 1R", min: 0, max: 1, count: 0 },
    { label: "1R to 2R", min: 1, max: 2, count: 0 },
    { label: "2R to 3R", min: 2, max: 3, count: 0 },
    { label: "3R+", min: 3, max: Infinity, count: 0 }
  ];

  tradesWithR.forEach(t => {
    const bucket = buckets.find(b => t.rMultiple >= b.min && t.rMultiple < b.max);
    if (bucket) bucket.count++;
  });

  // Calculate statistics
  const avgR = tradesWithR.reduce((sum, t) => sum + t.rMultiple, 0) / tradesWithR.length;
  const winners = tradesWithR.filter(t => t.rMultiple > 0);
  const losers = tradesWithR.filter(t => t.rMultiple <= 0);
  const avgWinner = winners.length > 0 ? winners.reduce((sum, t) => sum + t.rMultiple, 0) / winners.length : 0;
  const avgLoser = losers.length > 0 ? losers.reduce((sum, t) => sum + t.rMultiple, 0) / losers.length : 0;
  const bestTrade = tradesWithR.reduce((max, t) => t.rMultiple > max.rMultiple ? t : max);
  const worstTrade = tradesWithR.reduce((min, t) => t.rMultiple < min.rMultiple ? t : min);
  const winRate = (winners.length / tradesWithR.length) * 100;

  // Calculate tag performance
  const calculateTagData = () => {
    const tagMap = {};
    tradesWithR.forEach(trade => {
      if (trade.tags && Array.isArray(trade.tags)) {
        trade.tags.forEach(tag => {
          if (!tagMap[tag]) {
            tagMap[tag] = { count: 0, totalR: 0, wins: 0 };
          }
          tagMap[tag].count += 1;
          tagMap[tag].totalR += trade.rMultiple;
          if (trade.rMultiple > 0) tagMap[tag].wins += 1;
        });
      }
    });

    return Object.entries(tagMap).map(([tag, data]) => ({
      tag,
      avgR: data.totalR / data.count,
      count: data.count,
      winRate: (data.wins / data.count) * 100
    }));
  };

  const tagData = calculateTagData();
  const sortedTagData = [...tagData].sort((a, b) => {
    let comparison = 0;
    if (tagSortBy === "avgR") comparison = a.avgR - b.avgR;
    else if (tagSortBy === "count") comparison = a.count - b.count;
    else if (tagSortBy === "winRate") comparison = a.winRate - b.winRate;
    return tagSortDir === "desc" ? -comparison : comparison;
  });

  const handleTagSort = (column) => {
    if (tagSortBy === column) {
      setTagSortDir(tagSortDir === "desc" ? "asc" : "desc");
    } else {
      setTagSortBy(column);
      setTagSortDir("desc");
    }
  };

  const getBarColor = (label) => {
    if (label.includes("-3R") || label === "-2R to -1R") return "#ef4444";
    if (label === "-1R to 0R") return "#f97316";
    if (label === "0R to 1R") return "#64748b";
    if (label === "1R to 2R") return "#06b6d4";
    if (label === "2R to 3R") return "#10b981";
    return "#059669";
  };

  const getAvgRColor = (r) => {
    if (r >= 1) return "text-app-positive";
    if (r >= 0.5) return "text-app-warning";
    return "text-slate-600 dark:text-slate-400";
  };

  const CustomBarTooltip = ({ active, payload, label, total }) => {
    if (!active || !payload?.length) return null;
    const count = payload[0].value;
    const pct = total > 0 ? Math.round((count / total) * 100) : 0;
    return (
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-3 shadow-xl">
        <p className="text-sm font-semibold text-app-fg mb-1">{label}</p>
        <p className="text-sm text-slate-700 dark:text-slate-300">{count} trade{count !== 1 ? "s" : ""}</p>
        <p className="text-xs text-slate-600 dark:text-slate-400">{pct}% of closed trades</p>
      </div>
    );
  };

  return (
    <div className="rounded-2xl bg-app-raised border border-app-line backdrop-blur-sm overflow-hidden">
      <div className="p-6 border-b border-app-line">
        <div className="flex items-center gap-3 mb-2">
          <div className="p-2 rounded-lg bg-gradient-to-br from-emerald-500 to-teal-600">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-app-fg">R-Multiple Analysis</h3>
            <p className="text-sm text-slate-600 dark:text-slate-400">Risk-adjusted return distribution</p>
          </div>
        </div>
      </div>

      <div className="p-6 grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Distribution Chart */}
        <div>
          <h4 className="text-sm font-medium text-slate-600 dark:text-slate-400 mb-4">Distribution</h4>
          <ResponsiveContainer width="100%" height={280}>
            <BarChart
              data={buckets}
              title={CHART_NAME}
              desc={distributionSummary({ what: "R-multiple distribution", points: buckets, label: (b) => b.label, count: (b) => b.count }) ?? undefined}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" opacity={0.3} />
              <XAxis 
                dataKey="label" 
                stroke="#64748b"
                tick={{ fill: '#94a3b8', fontSize: 11 }}
                angle={-45}
                textAnchor="end"
                height={80}
              />
              <YAxis 
                stroke="#64748b"
                tick={{ fill: '#94a3b8', fontSize: 12 }}
              />
              <Tooltip content={(props) => <CustomBarTooltip {...props} total={tradesWithR.length} />} />
              <Bar dataKey="count" label={{ position: 'top', fill: '#94a3b8', fontSize: 11 }}>
                {buckets.map((entry, index) => (
                  <Cell key={index} fill={getBarColor(entry.label)} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
          <ChartDataToggle
            name={CHART_NAME}
            testId="r-multiple-analysis-data"
            columns={[
              { key: "label", header: "R range" },
              { key: "count", header: "Trades", align: "right" },
              {
                key: "pct", header: "% of closed trades", align: "right",
                format: (_, b) => `${tradesWithR.length > 0 ? Math.round((b.count / tradesWithR.length) * 100) : 0}%`,
              },
            ]}
            rows={buckets}
          />
        </div>

        {/* Statistics Grid */}
        <div>
          <h4 className="text-sm font-medium text-slate-600 dark:text-slate-400 mb-4">Statistics</h4>
          <div className="grid grid-cols-2 gap-4">
            {/* Average R */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              <div className={`text-3xl font-bold ${getAvgRColor(avgR)}`}>
                {formatR(avgR)}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">Per trade</div>
            </div>

            {/* Best Trade */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              {/* Coloured by sign: if every trade lost, the best is still a loss (BLG-FE-349). */}
              <div className={`text-3xl font-bold ${signTone(bestTrade.rMultiple)}`}>
                {formatR(bestTrade.rMultiple)}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">Max R • {bestTrade.ticker}</div>
            </div>

            {/* Worst Trade */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              <div className={`text-3xl font-bold ${signTone(worstTrade.rMultiple)}`}>
                {formatR(worstTrade.rMultiple)}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">{worstTrade.rMultiple < 0 ? "Max loss" : "Lowest R"} • {worstTrade.ticker}</div>
            </div>

            {/* Win Rate */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              <div className="text-3xl font-bold text-cyan-700 dark:text-cyan-400">
                {formatPercent(winRate, { dp: 0 })}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">Profitable trades</div>
            </div>

            {/* Avg Winner */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              <div className="text-3xl font-bold text-app-positive">
                {formatR(avgWinner)}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">When profitable</div>
            </div>

            {/* Avg Loser */}
            <div className="bg-app-raised rounded-lg p-4 border border-slate-200 dark:border-slate-700/30">
              <div className="text-3xl font-bold text-app-negative">
                {formatR(avgLoser)}
              </div>
              <div className="text-xs text-slate-600 dark:text-slate-400 mt-1">When stopped</div>
            </div>
          </div>
        </div>
      </div>

      {/* R-Multiple by Tag */}
      {tagData.length > 0 && (
        <div className="border-t border-app-line">
          <button
            onClick={() => setExpandedTags(!expandedTags)}
            className="w-full p-4 flex items-center justify-between hover:bg-slate-100 dark:hover:bg-slate-800/30 transition-colors"
          >
            <span className="text-sm font-medium text-slate-700 dark:text-slate-300">R-Multiple by Tag</span>
            {expandedTags ? <ChevronUp className="w-4 h-4 text-app-muted" /> : <ChevronDown className="w-4 h-4 text-app-muted" />}
          </button>
          
          {expandedTags && (
            <div className="px-4 pb-4 overflow-x-auto">
              {/* ST-12 (BLG-FE-94, EPIC-04, v8.5): overflow-x-auto added --
                  per analytics.md's "All tables support horizontal scroll
                  on small screens" spec, missing here (4 sibling table
                  components already had it). */}
              <table className="w-full">
                <thead className="bg-app-raised">
                  <tr>
                    <th className="px-4 py-3 text-left text-xs font-medium text-slate-600 dark:text-slate-400 uppercase">Tag</th>
                    <th 
                      className="px-4 py-3 text-right text-xs font-medium text-slate-600 dark:text-slate-400 uppercase cursor-pointer hover:text-slate-700 dark:hover:text-slate-300"
                      onClick={() => handleTagSort("avgR")}
                    >
                      <div className="flex items-center justify-end gap-1">
                        Avg R
                        <ArrowUpDown className="w-3 h-3" />
                      </div>
                    </th>
                    <th 
                      className="px-4 py-3 text-right text-xs font-medium text-slate-600 dark:text-slate-400 uppercase cursor-pointer hover:text-slate-700 dark:hover:text-slate-300"
                      onClick={() => handleTagSort("count")}
                    >
                      <div className="flex items-center justify-end gap-1">
                        Count
                        <ArrowUpDown className="w-3 h-3" />
                      </div>
                    </th>
                    <th 
                      className="px-4 py-3 text-right text-xs font-medium text-slate-600 dark:text-slate-400 uppercase cursor-pointer hover:text-slate-700 dark:hover:text-slate-300"
                      onClick={() => handleTagSort("winRate")}
                    >
                      <div className="flex items-center justify-end gap-1">
                        Win Rate
                        <ArrowUpDown className="w-3 h-3" />
                      </div>
                    </th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200 dark:divide-slate-700/30">
                  {sortedTagData.map((item, idx) => (
                    <tr key={idx} className="hover:bg-slate-100 dark:hover:bg-slate-800/20">
                      <td className="px-4 py-3">
                        <Badge className="bg-violet-500/20 text-violet-800 dark:text-violet-300 border-violet-500/30">
                          {item.tag}
                        </Badge>
                      </td>
                      <td className={`px-4 py-3 text-right text-sm font-medium ${getAvgRColor(item.avgR)}`}>
                        {formatR(item.avgR)}
                      </td>
                      <td className="px-4 py-3 text-right text-sm text-slate-700 dark:text-slate-300">
                        {item.count}
                      </td>
                      <td className="px-4 py-3 text-right text-sm text-slate-700 dark:text-slate-300">
                        {formatPercent(item.winRate, { dp: 0 })}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
