import { useState, useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { api, apiFetch } from "../api/base44Client";
import { Loader2, Filter, TrendingUp, TrendingDown, Calendar, Tag, X, Download, ChevronDown, ChevronUp, Sparkles } from "lucide-react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Input } from "../components/ui/input";
import { Button } from "../components/ui/button";
import { cn } from "../lib/utils";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import StatsCard from "../components/ui/StatsCard";
import TradeHistoryTable from "../components/trades/TradeHistoryTable";
import SavedFiltersControl from "../components/trades/SavedFiltersControl";
import CalendarView from "../components/trades/CalendarView";
import TradeReflectionModal from "../components/trades/TradeReflectionModal";
import { formatCurrency, formatPercent } from "../lib/format";
import { motion } from "framer-motion";
import { localDateString } from "../lib/localDate";
import { RULES_OPTIONS, effectiveRules, matchesRules, parseRulesParam, rulesCounts, rulesToRestore } from "../lib/rulesFilter";
import { AiDataNote } from "../components/shared/AiDisclaimer";
import AiText from "../components/ai/AiText";
import { FOCUS_RING } from "../lib/focusRing";

// ST-04 (BLG-FE-118, EPIC-04, v7.5): ephemeral, device-local active-filter
// persistence — reuses the BLG-FE-40 versioned-localStorage-envelope pattern
// already implemented for RedFlagJournal.js. Distinct from named saved
// presets (server-side saved_filters rows, SavedFiltersControl.js).
const FILTER_STORAGE_KEY = "tradeHistory.filters";
const FILTER_STORAGE_VERSION = 1;

function loadStoredFilters() {
  try {
    const raw = localStorage.getItem(FILTER_STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    if (!parsed || parsed.version !== FILTER_STORAGE_VERSION || !parsed.data) {
      localStorage.removeItem(FILTER_STORAGE_KEY);
      return null;
    }
    return parsed.data;
  } catch {
    try {
      localStorage.removeItem(FILTER_STORAGE_KEY);
    } catch {
      // ignore — localStorage unavailable (e.g. private browsing)
    }
    return null;
  }
}

export default function TradeHistory() {
  const [filters, setFilters] = useState(
    () => loadStoredFilters()?.filters ?? { market: "all", result: "all", dateFrom: "", dateTo: "" }
  );
  const [selectedTags, setSelectedTags] = useState(
    () => loadStoredFilters()?.selectedTags ?? []
  );
  const [showTagDropdown, setShowTagDropdown] = useState(false);
  const [csvExporting, setCsvExporting] = useState(false);
  const [aiSummaryOpen, setAiSummaryOpen] = useState(false);
  const [aiSummary, setAiSummary] = useState(null);
  const [aiMessage, setAiMessage] = useState(null);
  const [aiLoading, setAiLoading] = useState(false);
  const [aiGenerated, setAiGenerated] = useState(false);
  const [view, setView] = useState("table");


  const API_URL = process.env.REACT_APP_API_URL || "http://localhost:8000";

  // ── Primary trades query ────────────────────────────────────────────────────
  const { data: tradesData, isLoading } = useQuery({
    queryKey: ["trades"],
    queryFn: () => api.trades.list(),
    retry: false,
  });

  // ── BLG-FEAT-02: Analytics metrics for R-multiple join ──────────────────────
  // Provides trades_for_charts carrying stop_price per trade (D2a).
  // Non-blocking: if this call fails the trade table still renders,
  // R-multiple column degrades to "—" for all rows (R-05).
  const { data: analyticsMetrics } = useQuery({
    queryKey: ["analyticsMetrics"],
    queryFn: async () => {
      try {
        const response = await apiFetch(`${API_URL}/analytics/metrics`);
        if (!response.ok) {
          console.warn("Analytics metrics unavailable for R-multiple column:", response.status);
          return null;
        }
        const result = await response.json();
        return result.data || null;
      } catch (error) {
        console.error("Failed to load analytics metrics (R-multiple will show —):", error);
        return null;
      }
    },
    staleTime: 5 * 60 * 1000,
    retry: false,
  });

  const trades = tradesData?.trades || [];

  // ST-04 (EPIC-01, v9.6, BLG-FEAT-98): re-entry point for the Reflection Reminder's
  // "Write reflection" link (/TradeHistory?reflect={trade_id}). Opens the EXISTING
  // TradeReflectionModal (it pre-populates from any saved reflection and treats "none
  // saved" as empty), then removes the param with `replace` so Back does not reopen it.
  // An unknown/foreign trade_id is ignored silently (no modal, no toast).
  const [searchParams, setSearchParams] = useSearchParams();
  const reflectId = searchParams.get("reflect");
  // ST-03 (EPIC-01, v9.16, BLG-FE-252): ?ticker= filter — the Red Flag Journal's
  // onward link opens Trade History filtered to the flagged trade's ticker
  // (navigation.md §Onward Links). Matches with or without the UK ".L" suffix.
  const tickerParam = (searchParams.get("ticker") || "").trim().toUpperCase();
  const tickerParamBase = tickerParam.replace(/\.L$/, "");
  // trade_history.md v1.18 §Rules Filter (ST-13, BLG-FE-320): the rules option
  // lives in ?rules=followed|broken|unknown (absent = All), set by replace.
  // It is kept with the other device-local filters (ST-13 review): ?rules= wins;
  // with none, the stored option is restored once on arrival. An envelope saved
  // before v9.18 has no `rules` (All).
  // ST-33 (BLG-FE-339, EPIC-05, v9.19): the restore is held in state from the first
  // render until the URL carries it, so the page shows it at once and the save
  // effect never writes All over it (the race SC-RF-08 caught). Every URL update
  // starts from the live URL, not this render's params: react-router 7 hands a
  // functional update the params of the render it was made in, so two updates in
  // one commit (the restore and the ?reflect= cleanup) would drop each other's
  // change. HashRouter writes the hash synchronously, so it is always current.
  const urlRules = searchParams.get("rules");
  const [pendingRestore, setPendingRestore] = useState(() => rulesToRestore(urlRules, loadStoredFilters()?.rules));
  const rulesFilter = effectiveRules(urlRules, pendingRestore);
  const updateSearchParams = (change) =>
    setSearchParams((prev) => {
      // A hash route with no "?" has no params (prev may still hold removed ones).
      const hash = typeof window !== "undefined" ? window.location.hash : "";
      const at = hash.indexOf("?");
      let next;
      if (hash.startsWith("#/")) next = new URLSearchParams(at >= 0 ? hash.slice(at + 1) : "");
      else next = new URLSearchParams(prev);
      change(next);
      return next;
    }, { replace: true });
  const setRulesFilter = (value) => {
    setPendingRestore(null);
    updateSearchParams((next) => {
      if (value === "all") next.delete("rules");
      else next.set("rules", value);
    });
  };
  // Until the URL carries the restore, (re)apply it; once it does, drop the hold.
  // Re-applying (not one attempt on mount) keeps the page and the URL in step.
  useEffect(() => {
    if (urlRules) {
      if (pendingRestore) setPendingRestore(null);
    } else if (pendingRestore) {
      updateSearchParams((next) => { if (!next.get("rules")) next.set("rules", pendingRestore); });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [urlRules, pendingRestore]);
  useEffect(() => {
    try {
      localStorage.setItem(
        FILTER_STORAGE_KEY,
        JSON.stringify({ version: FILTER_STORAGE_VERSION, data: { filters, selectedTags, rules: rulesFilter } })
      );
    } catch {
      // ignore — localStorage unavailable (e.g. private browsing)
    }
  }, [filters, selectedTags, rulesFilter]);
  const clearTickerParam = () => updateSearchParams((next) => next.delete("ticker"));
  const [reflectionTrade, setReflectionTrade] = useState(null);
  useEffect(() => {
    if (!reflectId || isLoading) return;
    const match = trades.find((t) => String(t.id) === reflectId);
    if (match) setReflectionTrade(match);
    updateSearchParams((next) => next.delete("reflect"));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [reflectId, isLoading, tradesData]);

  // trades_for_charts: source for R-multiple join by trade id.
  // Safe-defaults to [] so TradeHistoryTable always receives a valid array.
  const tradesForCharts = analyticsMetrics?.trades_for_charts ?? [];

  // ── Tag helpers ─────────────────────────────────────────────────────────────
  const availableTags =
    Array.isArray(trades)
      ? trades
          .flatMap((t) => t.tags || [])
          .filter((tag, i, self) => self.indexOf(tag) === i)
          .sort()
      : [];

  const handleTagToggle = (tag) => {
    setSelectedTags((prev) =>
      prev.includes(tag) ? prev.filter((t) => t !== tag) : [...prev, tag]
    );
  };

  // ── Filter logic ─────────────────────────────────────────────────────────────
  const otherFilteredTrades = trades.filter((trade) => {
    if (tickerParamBase && (trade.ticker || "").toUpperCase().replace(/\.L$/, "") !== tickerParamBase) return false;
    if (filters.market !== "all" && trade.market?.toUpperCase() !== filters.market) return false;
    // ST-15 (BLG-FE-239, v9.15): a win is pnl > 0 (metrics_definitions.md §Win Rate),
    // so a break-even trade is neither a win nor a loss.
    if (filters.result === "win" && !(trade.pnl > 0)) return false;
    if (filters.result === "loss" && trade.pnl >= 0) return false;
    if (filters.dateFrom && trade.exit_date < filters.dateFrom) return false;
    if (filters.dateTo && trade.exit_date > filters.dateTo) return false;
    if (selectedTags.length > 0) {
      if (!trade.tags || !selectedTags.some((tag) => trade.tags.includes(tag))) return false;
    }
    return true;
  });
  // The rules option AND-combines with the others; the summary counts are over
  // the trades the other filters leave (§Rules Filter).
  const rulesSummary = rulesCounts(otherFilteredTrades);
  const filteredTrades = otherFilteredTrades.filter((trade) => matchesRules(trade, rulesFilter));
  const anyFilterActive =
    filters.market !== "all" || filters.result !== "all" || !!filters.dateFrom || !!filters.dateTo ||
    selectedTags.length > 0 || rulesFilter !== "all" || !!tickerParamBase;
  const clearAllFilters = () => {
    setFilters({ market: "all", result: "all", dateFrom: "", dateTo: "" });
    setSelectedTags([]);
    setPendingRestore(null);
    updateSearchParams((next) => {
      next.delete("rules");
      next.delete("ticker");
    });
  };

  // ── Summary stats ─────────────────────────────────────────────────────────
  const totalPnL = filteredTrades.reduce((sum, t) => sum + (t.pnl || 0), 0);
  // ST-15 (BLG-FE-239, v9.15): §Win Rate counts pnl > 0 as a win; a pnl = 0 trade is
  // in total_trades but in neither Avg Win nor Avg Loss (§Risk/Reward Ratio).
  const winningTrades = filteredTrades.filter((t) => t.pnl > 0);
  const losingTrades = filteredTrades.filter((t) => t.pnl < 0);
  const winRate =
    filteredTrades.length > 0 ? (winningTrades.length / filteredTrades.length) * 100 : 0;
  const avgWin =
    winningTrades.length > 0
      ? winningTrades.reduce((sum, t) => sum + t.pnl, 0) / winningTrades.length
      : 0;
  const avgLoss =
    losingTrades.length > 0
      ? losingTrades.reduce((sum, t) => sum + t.pnl, 0) / losingTrades.length
      : 0;

  // ── ST-08 (EPIC-04): AI Journal Summary ────────────────────────────────────
  // POST /ai/journal-summary — display-only per SRB-v1.7. Never feeds signals.
  const handleGenerateSummary = async () => {
    if (aiLoading || filteredTrades.length === 0) return;
    setAiLoading(true);
    try {
      const response = await apiFetch(`${API_URL}/ai/journal-summary`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ trade_ids: filteredTrades.map((t) => t.id) }),
      });
      if (!response.ok) {
        setAiSummary(null);
        setAiMessage("Journal summary request failed. Please try again.");
      } else {
        const data = await response.json();
        setAiSummary(data.summary || null);
        setAiMessage(data.message || null);
      }
    } catch {
      setAiSummary(null);
      setAiMessage("Unable to reach the server. Please check your connection.");
    } finally {
      setAiLoading(false);
      setAiGenerated(true);
    }
  };

  // ── BLG-FEAT-07: CSV Export ─────────────────────────────────────────────────
  // Spec: trade_history.md v1.1 §CSV export button; trade_endpoints.md v1.8.4
  // Triggers GET /trades/export/csv — browser-native download via anchor injection.
  // No client-side CSV generation (F-29 requirement, old ExportModal.js prototype discarded).
  const handleCsvExport = async () => {
    if (csvExporting) return;
    setCsvExporting(true);
    try {
      const response = await apiFetch(`${API_URL}/trades/export/csv`, {
        method: "GET",
        headers: { Accept: "text/csv" },
      });

      if (!response.ok) {
        const errText = await response.text().catch(() => "Unknown error");
        console.error("CSV export failed:", response.status, errText);
        alert(`Export failed (${response.status}). Please try again.`);
        return;
      }

      // Read the CSV blob and trigger a browser-native download.
      // Content-Disposition: attachment; filename="trade_history.csv" is set
      // by the server, but we set the filename explicitly here as a fallback.
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = "trade_history.csv";
      document.body.appendChild(anchor);
      anchor.click();
      document.body.removeChild(anchor);
      URL.revokeObjectURL(url);
    } catch (error) {
      console.error("CSV export error:", error);
      alert("Export failed. Check your connection and try again.");
    } finally {
      setCsvExporting(false);
    }
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title={PAGE_LABELS.TradeHistory}
        description="Review your closed positions and performance"
        actions={
          /* BLG-FEAT-07: CSV Export button in page header area (F-28).
             Spec: triggers GET /trades/export/csv, browser-native download. */
          <Button
            onClick={handleCsvExport}
            disabled={csvExporting}
            variant="outline"
            className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg hover:bg-slate-200 dark:hover:bg-slate-700 disabled:opacity-50"
          >
            {csvExporting ? (
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
            ) : (
              <Download className="w-4 h-4 mr-2" />
            )}
            {csvExporting ? "Exporting…" : "Export CSV"}
          </Button>
        }
      />

      {tickerParamBase && (
        <div
          data-testid="trade-history-ticker-filter"
          className="flex items-center gap-2 text-sm text-slate-700 dark:text-slate-300"
        >
          {view === "calendar" ? (
            // GET /reports/daily-pnl has no ticker filter (§Calendar View, ST-26, BLG-FE-276)
            <span>
              Calendar shows all tickers. <span className="font-mono font-semibold">{tickerParamBase}</span> filters the table only.
            </span>
          ) : (
            <span>
              Showing trades for <span className="font-mono font-semibold">{tickerParamBase}</span>
            </span>
          )}
          <Button
            variant="ghost"
            size="sm"
            onClick={clearTickerParam}
            data-testid="trade-history-ticker-filter-clear"
            className="h-7 px-2 text-xs"
          >
            Show all trades
          </Button>
        </div>
      )}

      {isLoading ? (
        <div className="flex items-center justify-center py-20">
          <Loader2 className="w-8 h-8 animate-spin text-app-muted" />
        </div>
      ) : (
        <>
          {/* Summary stats row */}
          {/* ST-09: 7-card summary bar — 4 per row wrapping to 4+3, preserving original card design */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <StatsCard
              title="Total Trades"
              value={filteredTrades.length}
              subtitle={`${winningTrades.length}W / ${losingTrades.length}L`}
              icon={TrendingUp}
              gradient="cyan"
            />
            <StatsCard
              title="Win Rate"
              value={formatPercent(winRate)}
              trend={winRate >= 50 ? "up" : "down"}
              icon={winRate >= 50 ? TrendingUp : TrendingDown}
              gradient={winRate >= 50 ? "emerald" : "rose"}
            />
            <StatsCard
              title="Total P&L"
              value={formatCurrency(totalPnL, { currency: "GBP", signed: true })}
              trend={totalPnL >= 0 ? "up" : "down"}
              icon={totalPnL >= 0 ? TrendingUp : TrendingDown}
              gradient={totalPnL >= 0 ? "emerald" : "rose"}
            />
            <StatsCard
              title="Avg Winner"
              value={formatCurrency(avgWin, { currency: "GBP", signed: true })}
              trend="up"
              icon={TrendingUp}
              gradient="emerald"
            />
            <StatsCard
              title="Avg Loser"
              value={formatCurrency(-Math.abs(avgLoss), { currency: "GBP", signed: true })}
              trend="down"
              icon={TrendingDown}
              gradient="rose"
            />
            <StatsCard
              title="Avg Entry Dev."
              value={formatPercent(tradesData?.avg_slippage_pct, { signed: true, dp: 2 })}
              trend={tradesData?.avg_slippage_pct != null ? (tradesData.avg_slippage_pct <= 0 ? "up" : "down") : "neutral"}
              icon={tradesData?.avg_slippage_pct != null ? (tradesData.avg_slippage_pct <= 0 ? TrendingUp : TrendingDown) : TrendingUp}
              gradient={tradesData?.avg_slippage_pct != null ? (tradesData.avg_slippage_pct <= 0 ? "emerald" : "rose") : "violet"}
            />
            <StatsCard
              title="Avg Fee Drag"
              value={formatPercent(tradesData?.avg_fee_drag_pct, { signed: true, dp: 2 })}
              icon={TrendingDown}
              gradient="amber"
              tooltip="Average Fee Drag = Total exit fees / Gross proceeds × 100. Higher % means a greater proportion of gross proceeds consumed by fees."
            />
          </div>

          {/* Filters panel */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="rounded-2xl bg-app-raised border border-app-line p-6 space-y-4"
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2 text-slate-600 dark:text-slate-400">
                <Filter className="w-4 h-4" />
                <span className="text-sm font-medium">Filters</span>
              </div>
              {/* ST-04 (BLG-FE-118, EPIC-04, v7.5): Table / Calendar view toggle */}
              <div className="flex gap-1 rounded-lg bg-slate-50 dark:bg-slate-900/50 p-1">
                <button
                  onClick={() => setView("table")}
                  className={cn(
                    "px-3 py-1 rounded-md text-xs font-medium transition-colors",
                    view === "table" ? "bg-cyan-500/20 text-cyan-800 dark:text-cyan-400" : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                  )}
                >
                  Table
                </button>
                <button
                  onClick={() => setView("calendar")}
                  className={cn(
                    "px-3 py-1 rounded-md text-xs font-medium transition-colors",
                    view === "calendar" ? "bg-cyan-500/20 text-cyan-800 dark:text-cyan-400" : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                  )}
                >
                  Calendar
                </button>
              </div>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <Select
                value={filters.market}
                onValueChange={(value) => setFilters({ ...filters, market: value })}
              >
                <SelectTrigger aria-label="Market" className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg">
                  <SelectValue placeholder="Market" />
                </SelectTrigger>
                <SelectContent className="bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                  <SelectItem value="all">All Markets</SelectItem>
                  <SelectItem value="UK">UK</SelectItem>
                  <SelectItem value="US">US</SelectItem>
                </SelectContent>
              </Select>

              <Select
                value={filters.result}
                onValueChange={(value) => setFilters({ ...filters, result: value })}
              >
                <SelectTrigger aria-label="Result" className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg">
                  <SelectValue placeholder="Result" />
                </SelectTrigger>
                <SelectContent className="bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                  <SelectItem value="all">All Results</SelectItem>
                  <SelectItem value="win">Winners</SelectItem>
                  <SelectItem value="loss">Losers</SelectItem>
                </SelectContent>
              </Select>

              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-app-muted" />
                <Input
                  type="date"
                  value={filters.dateFrom}
                  onChange={(e) => setFilters({ ...filters, dateFrom: e.target.value })}
                  className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg pl-10"
                  placeholder="From"
                />
              </div>

              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-app-muted" />
                <Input
                  type="date"
                  value={filters.dateTo}
                  onChange={(e) => setFilters({ ...filters, dateTo: e.target.value })}
                  className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg pl-10"
                  placeholder="To"
                />
              </div>
            </div>

            {/* Rules filter — trade_history.md v1.18 §Rules Filter (ST-13, BLG-FE-320) */}
            <div className="flex flex-wrap items-center gap-2" data-testid="rules-filter" role="group" aria-label="Rules">
              <span className="text-sm text-slate-600 dark:text-slate-400">Rules</span>
              <div className="inline-flex rounded-lg border border-app-line bg-app-raised p-0.5">
                {RULES_OPTIONS.map((opt) => (
                  <button
                    key={opt.value}
                    type="button"
                    aria-pressed={rulesFilter === opt.value}
                    onClick={() => setRulesFilter(opt.value)}
                    data-testid={`rules-filter-${opt.value}`}
                    className={cn(
                      `px-3 py-1 text-sm rounded-md transition-colors ${FOCUS_RING}`,
                      rulesFilter === opt.value ? "bg-app-surface text-app-fg font-medium" : "text-slate-600 dark:text-slate-400 hover:text-app-fg"
                    )}
                  >
                    {opt.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Tag filter */}
            {availableTags.length > 0 && (
              <div className="space-y-2">
                <div className="relative">
                  <button
                    onClick={() => setShowTagDropdown(!showTagDropdown)}
                    className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 transition-colors"
                  >
                    <Tag className="w-4 h-4" />
                    Filter by tag
                    {selectedTags.length > 0 && (
                      <span className="px-1.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 text-xs">
                        {selectedTags.length}
                      </span>
                    )}
                  </button>
                  {showTagDropdown && (
                    <div className="absolute top-full left-0 mt-1 z-10 min-w-48 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shadow-xl p-2">
                      {availableTags.map((tag) => (
                        <button
                          key={tag}
                          onClick={() => handleTagToggle(tag)}
                          className={cn(
                            "w-full text-left px-3 py-2 rounded-lg text-sm transition-colors",
                            selectedTags.includes(tag)
                              ? "bg-cyan-500/20 text-cyan-800 dark:text-cyan-400"
                              : "text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
                          )}
                        >
                          {tag}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
                {selectedTags.length > 0 && (
                  <div className="flex flex-wrap gap-2">
                    {selectedTags.map((tag) => (
                      <span
                        key={tag}
                        className="inline-flex items-center gap-1.5 px-3 py-1 text-xs rounded-full bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 border border-cyan-500/30"
                      >
                        {tag}
                        <button onClick={() => handleTagToggle(tag)}>
                          <X className="w-3 h-3" />
                        </button>
                      </span>
                    ))}
                  </div>
                )}
              </div>
            )}
          </motion.div>

          {/* Saved Filter Presets — ST-04 (BLG-FE-118, EPIC-04, v7.5) — directly below Filters */}
          <SavedFiltersControl
            hasActiveFilters={
              filters.market !== "all" ||
              filters.result !== "all" ||
              !!filters.dateFrom ||
              !!filters.dateTo ||
              selectedTags.length > 0 ||
              rulesFilter !== "all"
            }
            currentFilterState={{ ...filters, tags: selectedTags, rules: rulesFilter }}
            onApply={(filterState) => {
              setFilters({
                market: filterState.market ?? "all",
                result: filterState.result ?? "all",
                dateFrom: filterState.dateFrom ?? "",
                dateTo: filterState.dateTo ?? "",
              });
              setSelectedTags(filterState.tags ?? []);
              // §Rules Filter: saved with presets like the other filters
              // (a preset saved before v9.18 has no rules value: All).
              setRulesFilter(parseRulesParam(filterState.rules));
            }}
          />

          {/* AI Journal Summary — ST-08 (EPIC-04). Display-only per SRB-v1.7. */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="rounded-2xl bg-app-raised border border-app-line overflow-hidden"
            data-testid="ai-journal-summary-section"
          >
            {/* ST-01 (BLG-FE-311, v9.18): the header row still opens and
                closes on a click anywhere, but the control itself is the
                title button, reachable with Tab and exposing aria-expanded.
                The Generate button stays a sibling, not nested inside it. */}
            <div
              className="flex items-center justify-between p-6 cursor-pointer select-none"
              onClick={() => setAiSummaryOpen(!aiSummaryOpen)}
            >
              <button
                type="button"
                aria-expanded={aiSummaryOpen}
                aria-controls="ai-journal-summary-panel"
                onClick={(e) => { e.stopPropagation(); setAiSummaryOpen(!aiSummaryOpen); }}
                className="flex items-center gap-2 rounded text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
                data-testid="ai-journal-summary-toggle"
              >
                <Sparkles className="w-4 h-4 text-cyan-700 dark:text-cyan-400" aria-hidden="true" />
                <span className="text-sm font-medium text-slate-700 dark:text-slate-300">AI Journal Summary</span>
                <span className="text-xs text-slate-600 dark:text-slate-400 hidden sm:inline">AI-generated themes across your journal entries.</span>
              </button>
              <div className="flex items-center gap-3">
                {aiSummaryOpen && (
                  <Button
                    onClick={(e) => { e.stopPropagation(); handleGenerateSummary(); }}
                    disabled={aiLoading || filteredTrades.length === 0}
                    variant="outline"
                    size="sm"
                    className="bg-slate-100 dark:bg-slate-700/50 border-slate-300 dark:border-slate-600 text-slate-800 dark:text-slate-200 hover:bg-slate-200 dark:hover:bg-slate-700 disabled:opacity-50 text-xs"
                    data-testid="ai-journal-summary-generate-btn"
                  >
                    {aiLoading ? (
                      <Loader2 className="w-3 h-3 mr-1.5 animate-spin" />
                    ) : (
                      <Sparkles className="w-3 h-3 mr-1.5" />
                    )}
                    {aiSummary ? "Refresh Summary" : "Generate Summary"}
                  </Button>
                )}
                {aiSummaryOpen
                  ? <ChevronUp className="w-4 h-4 text-app-muted" aria-hidden="true" />
                  : <ChevronDown className="w-4 h-4 text-app-muted" aria-hidden="true" />
                }
              </div>
            </div>

            {aiSummaryOpen && (
              <div id="ai-journal-summary-panel" className="px-6 pb-6 space-y-3">
                <div className="flex items-start gap-2 px-4 py-3 rounded-lg bg-amber-500/10 border border-amber-500/30">
                  <span className="text-amber-800 dark:text-amber-300 text-xs font-medium">
                    AI-generated summary — for reference only. Not a trading recommendation.
                  </span>
                </div>
                {/* trade_history.md v1.21 (ST-03): the AI data note, not while generating */}
                {!aiLoading && <AiDataNote kind="generate" />}
                <div className="rounded-xl bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-700/30 p-4 min-h-[80px] max-h-64 overflow-y-auto">
                  {aiLoading ? (
                    <div className="flex items-center justify-center py-6" data-testid="ai-journal-summary-loading">
                      <Loader2 className="w-5 h-5 animate-spin text-app-muted" />
                    </div>
                  ) : aiSummary ? (
                    <p className="text-slate-700 dark:text-slate-300 text-sm leading-relaxed whitespace-pre-wrap" data-testid="ai-journal-summary-content"><AiText text={aiSummary} /></p>
                  ) : aiGenerated ? (
                    <p className="text-slate-600 dark:text-slate-400 text-sm" data-testid="ai-journal-summary-error">{aiMessage || "Summary unavailable. Please try again later."}</p>
                  ) : (
                    <p className="text-slate-600 dark:text-slate-400 text-sm" data-testid="ai-journal-summary-placeholder">Click &apos;Generate Summary&apos; to get an AI overview of your journal entries.</p>
                  )}
                </div>
              </div>
            )}
          </motion.div>

          {/* ST-04 (BLG-FE-118, EPIC-04, v7.5): Table / Calendar view content */}
          {view === "calendar" ? (
            <CalendarView
              hasAnyClosedTrades={trades.length > 0}
              onDaySelect={(date) => {
                const dateStr = localDateString(date);
                setFilters({ ...filters, dateFrom: dateStr, dateTo: dateStr });
                setView("table");
              }}
            />
          ) : (
            <>
              {/* §Rules Filter summary counts, over the trades the other filters leave;
                  each number selects its option. */}
              {trades.length > 0 && (
                <p className="text-sm text-slate-600 dark:text-slate-400" data-testid="rules-summary">
                  {[
                    ["followed", rulesSummary.followed, "followed"],
                    ["broken", rulesSummary.broken, "broken"],
                    ["unknown", rulesSummary.unknown, "not known"],
                  ].map(([value, count, word], i) => (
                    <span key={value}>
                      {i > 0 && " · "}
                      <button
                        type="button"
                        onClick={() => setRulesFilter(value)}
                        aria-label={`Show ${count} ${word === "not known" ? "not known" : `rules ${word}`} trades`}
                        data-testid={`rules-summary-${value}`}
                        className={`font-medium text-app-fg underline-offset-2 hover:underline rounded-sm ${FOCUS_RING}`}
                      >
                        {count}
                      </button>{" "}
                      {word}
                    </span>
                  ))}
                </p>
              )}

              {/* Trade table — BLG-FEAT-02: tradesForCharts passed for R-multiple join */}
              {filteredTrades.length === 0 && trades.length > 0 && anyFilterActive ? (
                <div className="rounded-2xl bg-app-raised border border-app-line p-12 text-center space-y-3" data-testid="trades-filtered-empty">
                  <p className="text-slate-600 dark:text-slate-400">No trades match these filters.</p>
                  <Button variant="outline" onClick={clearAllFilters}>Clear filters</Button>
                </div>
              ) : (
                <TradeHistoryTable trades={filteredTrades} tradesForCharts={tradesForCharts} />
              )}

              {filteredTrades.length > 0 && (
                <p className="text-center text-sm text-slate-600 dark:text-slate-400">
                  Showing {filteredTrades.length} of {trades.length} trades
                </p>
              )}
            </>
          )}
        </>
      )}

      {/* ST-04 (BLG-FEAT-98): opened via /TradeHistory?reflect={trade_id} */}
      <TradeReflectionModal
        trade={reflectionTrade}
        open={!!reflectionTrade}
        onClose={() => setReflectionTrade(null)}
      />
    </div>
  );
}
