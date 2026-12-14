import { useState, useMemo } from "react";
import { Link } from "react-router-dom";
import { format } from "date-fns";
import { TrendingUp, TrendingDown, ChevronDown, ChevronRight, ArrowUpDown, ArrowUp, ArrowDown, Search } from "lucide-react";
import { DataTable, TableHeader, TableHead, TableBody, TableRow, TableCell } from "../ui/DataTable";
import { cn } from "../../lib/utils";
import PlanVsReality from "./PlanVsReality";
import TradeDebrief from "./TradeDebrief";
import TradeFxSplit from "./TradeFxSplit";
import { formatCurrency, formatPercent, formatR as formatRShared } from "../../lib/format";
import { exitReasonBadgeClass, exitReasonShortLabel } from "../../constants/exitReasons";
import { rulesLine, rulesState } from "../../lib/rulesFilter";

// ─────────────────────────────────────────────────────────────────────────────
// R-multiple helpers
// Spec: trade_history.md v1.1; metrics_definitions.md v1.5.7 (Tier 1, Visualisation-Only)
// Formula: R = (exit_price - entry_price) / (entry_price - stop_price)
// Returns null when stop_price is absent or zero (denominator would be zero).
// ─────────────────────────────────────────────────────────────────────────────

/**
 * Calculate R-multiple for a single trade chart entry.
 * @param {object} t — entry from trades_for_charts
 * @returns {number|null}
 */
function calcR(t) {
  if (!t) return null;
  const { entry_price, exit_price, stop_price } = t;
  if (!stop_price || stop_price === 0) return null;
  const denom = entry_price - stop_price;
  if (denom === 0) return null;
  return (exit_price - entry_price) / denom;
}

/**
 * Format R-multiple for display.
 * @param {number|null} r
 * @returns {string} e.g. "+2.31R" / "-0.87R" / "0.00R" / "—"
 */
function formatR(r) {
  // ST-06 (BLG-FE-182): delegates to the shared helper (typographic minus, signed, 2 dp).
  return formatRShared(r);
}

/**
 * Colour class for an R-multiple value.
 * Binary profit/loss — drawdown thresholds do NOT apply here.
 */
function rColour(r) {
  if (r === null) return "text-slate-600 dark:text-slate-400";
  if (r > 0)  return "text-emerald-700 dark:text-emerald-400";
  if (r < 0)  return "text-rose-700 dark:text-rose-400";
  return "text-slate-700 dark:text-slate-300";
}

// ─────────────────────────────────────────────────────────────────────────────
// Slippage helpers
// Spec: ST-14 — slippage_pct = (fill_price − entry_price) / entry_price * 100
// Negative = filled below market (favourable).
// ─────────────────────────────────────────────────────────────────────────────

function formatSlippage(pct) {
  // Small-magnitude cost metric: 2 dp, signed (design_system.md v1.21 §Number and Currency Formatting)
  return formatPercent(pct, { signed: true, dp: 2 });
}

function slippageColour(pct) {
  if (pct === null || pct === undefined) return "text-slate-600 dark:text-slate-400";
  if (pct < 0) return "text-emerald-700 dark:text-emerald-400";
  if (pct > 0) return "text-rose-700 dark:text-rose-400";
  return "text-slate-700 dark:text-slate-300";
}

// ─────────────────────────────────────────────────────────────────────────────
// Fee Drag helpers
// Spec: ST-09 — fee_drag_pct = exit_fees / gross_proceeds * 100
// Always non-negative. Amber tone — fee drag is always a cost.
// ─────────────────────────────────────────────────────────────────────────────

function formatFeeDrag(pct) {
  return formatPercent(pct, { signed: true, dp: 2 });
}

// ─────────────────────────────────────────────────────────────────────────────

const SORT_NONE = "none";
const SORT_ASC  = "asc";
const SORT_DESC = "desc";


/**
 * TradeHistoryTable
 *
 * @param {object[]} trades         — from GET /trades
 * @param {object[]} tradesForCharts — from GET /analytics/metrics → trades_for_charts
 *                                    Used only for R-multiple (stop_price).
 *                                    Optional — column shows "—" for all rows when absent.
 */
// ST-10: Trade History-specific column header class override.
// Applies to all TableHead cells in this file only — DataTable.js default unchanged.
// px-2 overrides DataTable's px-6 to keep 10 columns from requiring horizontal scroll.
// whitespace-nowrap prevents multi-line headers (e.g. "Entry Date ↓").
const TH_CLASS = "font-semibold text-slate-700 dark:text-slate-300 tracking-wide px-2 whitespace-nowrap";
// TD_CLASS: matching compact horizontal padding for all data cells in this table.
const TD_CLASS = "px-2";

export default function TradeHistoryTable({ trades, tradesForCharts = [] }) {
  const [expandedRows, setExpandedRows] = useState(new Set());
  // ST-11: New sort states — Entry Date, Exit Date (default DESC), P&L, P&L%, Days Held
  const [entryDateSort, setEntryDateSort] = useState(SORT_NONE);
  const [exitDateSort,  setExitDateSort]  = useState(SORT_DESC);   // default: newest first
  const [pnlSort,       setPnlSort]       = useState(SORT_NONE);
  const [pnlPctSort,    setPnlPctSort]    = useState(SORT_NONE);
  const [daysHeldSort,  setDaysHeldSort]  = useState(SORT_NONE);
  // Existing sort states
  const [rSort, setRSort] = useState(SORT_NONE);
  const [slippageSort, setSlippageSort] = useState(SORT_NONE);
  const [feeDragSort, setFeeDragSort] = useState(SORT_NONE);

  // Build a lookup map: trade id → R-multiple value (or null)
  // Joined by trade id, as spec requires (D2a).
  const rMap = useMemo(() => {
    const map = new Map();
    (tradesForCharts || []).forEach(t => {
      if (t.id != null) map.set(String(t.id), calcR(t));
    });
    return map;
  }, [tradesForCharts]);

  const toggleRow = (id) => {
    setExpandedRows(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  const cycleRSort = () => {
    setRSort(prev =>
      prev === SORT_NONE ? SORT_ASC :
      prev === SORT_ASC  ? SORT_DESC :
      SORT_NONE
    );
  };

  const cycleSlippageSort = () => {
    setSlippageSort(prev =>
      prev === SORT_NONE ? SORT_ASC :
      prev === SORT_ASC  ? SORT_DESC :
      SORT_NONE
    );
  };

  const cycleFeeSort = () => {
    setFeeDragSort(prev =>
      prev === SORT_NONE ? SORT_ASC :
      prev === SORT_ASC  ? SORT_DESC :
      SORT_NONE
    );
  };

  // ST-11 cycle helpers
  const cycle = (setter) => setter(prev =>
    prev === SORT_NONE ? SORT_ASC :
    prev === SORT_ASC  ? SORT_DESC :
    SORT_NONE
  );

  // Apply sorts in priority order (last applied wins).
  // Spec (F-12): null/"—" values sort to the end in both directions.
  const displayTrades = useMemo(() => {
    let result = trades;

    // ST-11: Entry Date sort
    if (entryDateSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const cmp = a.entry_date < b.entry_date ? -1 : a.entry_date > b.entry_date ? 1 : 0;
        return entryDateSort === SORT_ASC ? cmp : -cmp;
      });
    }

    // ST-11: Exit Date sort (default SORT_DESC — most recent first)
    if (exitDateSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const cmp = a.exit_date < b.exit_date ? -1 : a.exit_date > b.exit_date ? 1 : 0;
        return exitDateSort === SORT_ASC ? cmp : -cmp;
      });
    }

    // ST-11: P&L GBP sort
    if (pnlSort !== SORT_NONE) {
      result = [...result].sort((a, b) =>
        pnlSort === SORT_ASC ? (a.pnl ?? 0) - (b.pnl ?? 0) : (b.pnl ?? 0) - (a.pnl ?? 0)
      );
    }

    // ST-11: P&L % sort
    if (pnlPctSort !== SORT_NONE) {
      result = [...result].sort((a, b) =>
        pnlPctSort === SORT_ASC
          ? (a.pnl_pct ?? 0) - (b.pnl_pct ?? 0)
          : (b.pnl_pct ?? 0) - (a.pnl_pct ?? 0)
      );
    }

    // ST-11: Days Held sort — null to end
    if (daysHeldSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const da = a.holding_days ?? null;
        const db = b.holding_days ?? null;
        if (da === null && db === null) return 0;
        if (da === null) return 1;
        if (db === null) return -1;
        return daysHeldSort === SORT_ASC ? da - db : db - da;
      });
    }

    // Existing: R-multiple sort
    if (rSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const ra = rMap.get(String(a.id ?? ""));
        const rb = rMap.get(String(b.id ?? ""));
        if (ra === null && rb === null) return 0;
        if (ra === null) return 1;
        if (rb === null) return -1;
        return rSort === SORT_ASC ? ra - rb : rb - ra;
      });
    }

    // Existing: Slippage sort
    if (slippageSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const sa = a.slippage_pct ?? null;
        const sb = b.slippage_pct ?? null;
        if (sa === null && sb === null) return 0;
        if (sa === null) return 1;
        if (sb === null) return -1;
        return slippageSort === SORT_ASC ? sa - sb : sb - sa;
      });
    }

    // Existing: Fee Drag sort
    if (feeDragSort !== SORT_NONE) {
      result = [...result].sort((a, b) => {
        const fa = a.fee_drag_pct ?? null;
        const fb = b.fee_drag_pct ?? null;
        if (fa === null && fb === null) return 0;
        if (fa === null) return 1;
        if (fb === null) return -1;
        return feeDragSort === SORT_ASC ? fa - fb : fb - fa;
      });
    }

    return result;
  }, [trades, entryDateSort, exitDateSort, pnlSort, pnlPctSort, daysHeldSort,
      rSort, rMap, slippageSort, feeDragSort]);

  if (!trades || trades.length === 0) {
    return (
      <div className="rounded-2xl bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800 border border-slate-200 dark:border-slate-700/50 p-12 text-center">
        <p className="text-slate-600 dark:text-slate-400">No trade history yet</p>
      </div>
    );
  }

  // Sort icon helper — returns an arrow icon component for a given sort state
  const SortIcon = ({ state, color = "text-cyan-700 dark:text-cyan-400" }) => {
    if (state === SORT_ASC)  return <ArrowUp   className={`w-3 h-3 ml-1 inline ${color}`} />;
    if (state === SORT_DESC) return <ArrowDown  className={`w-3 h-3 ml-1 inline ${color}`} />;
    return <ArrowUpDown className="w-3 h-3 ml-1 inline text-app-muted" />;
  };

  // Aliases for backwards compatibility with existing sort icons
  const RSortIcon       = () => <SortIcon state={rSort} />;
  const SlippageSortIcon = () => <SortIcon state={slippageSort} />;
  const FeeDragSortIcon  = () => <SortIcon state={feeDragSort} color="text-amber-700 dark:text-amber-400" />;

  return (
    <DataTable>
      {/* ST-10: Trade History-specific header override — font-semibold text-slate-300 tracking-wide */}
      <TableHeader>
        <TableHead className={TH_CLASS}>Ticker</TableHead>
        {/* ST-11: Entry Date — sortable */}
        <TableHead
          className={cn(TH_CLASS, "cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={() => cycle(setEntryDateSort)}
        >
          Entry Date <SortIcon state={entryDateSort} />
        </TableHead>
        {/* ST-11: Exit Date — sortable, default DESC (newest first) */}
        <TableHead
          className={cn(TH_CLASS, "cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={() => cycle(setExitDateSort)}
        >
          Exit Date <SortIcon state={exitDateSort} />
        </TableHead>
        {/* ST-11: P&L GBP — sortable */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={() => cycle(setPnlSort)}
        >
          P&L <SortIcon state={pnlSort} />
        </TableHead>
        {/* ST-11: P&L % — sortable */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={() => cycle(setPnlPctSort)}
        >
          % P&L <SortIcon state={pnlPctSort} />
        </TableHead>
        <TableHead className={TH_CLASS}>Exit Reason</TableHead>
        {/* ST-11: Days Held — analytical, hidden below 2xl */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={() => cycle(setDaysHeldSort)}
        >
          Days <SortIcon state={daysHeldSort} />
        </TableHead>
        {/* ST-14: Slippage column — analytical, hidden below 2xl */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={cycleSlippageSort}
          title="Entry deviation: fill price vs limit price at entry. Null when fill price not recorded."
        >
          Slippage <SlippageSortIcon />
        </TableHead>
        {/* ST-09: Fee Drag % column — analytical, hidden below 2xl */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={cycleFeeSort}
          title="Fee Drag % = Exit fees / Gross proceeds × 100. Measures the proportion of gross sale proceeds consumed by broker exit fees."
        >
          Fee Drag % <FeeDragSortIcon />
        </TableHead>
        {/* BLG-FEAT-02: R-Multiple column — analytical, hidden below 2xl */}
        <TableHead
          className={cn(TH_CLASS, "text-right cursor-pointer select-none hover:text-slate-900 dark:hover:text-white transition-colors")}
          onClick={cycleRSort}
        >
          R-Multiple <RSortIcon />
        </TableHead>
        {/* ST-03 (EPIC-02, v6.0): Net R column — visible only when trade has cost data */}
        <TableHead
          className={cn(TH_CLASS, "text-right")}
          title="Net-of-costs R-multiple: (P&L − commission − spread) / initial risk. Only shown when costs recorded."
        >
          Net R
        </TableHead>
      </TableHeader>

      <TableBody>
        {displayTrades.map((trade, idx) => {
          // trade_history.pnl can be null (BLG-BE-242): no P&L is shown as "—" in
          // a neutral tone with no arrow, not as a profit.
          const pnlKnown  = typeof trade.pnl === "number";
          const isProfit  = pnlKnown && trade.pnl >= 0;
          const pnlTone   = !pnlKnown
            ? "text-slate-600 dark:text-slate-400"
            : isProfit ? "text-emerald-700 dark:text-emerald-400" : "text-rose-700 dark:text-rose-400";
          const tradeId   = trade.id || idx;
          const isExpanded = expandedRows.has(tradeId);
          const hasNotes  = trade.entry_note || trade.exit_note;
          const hasTags   = trade.tags && trade.tags.length > 0;
          const hasExpandableContent = hasNotes || hasTags || !!trade.id;

          // R-multiple for this row
          const rVal    = rMap.get(String(tradeId)) ?? null;
          const rText   = formatR(rVal);
          const rClass  = rColour(rVal);

          return (
            <>
              <TableRow
                key={tradeId}
                onClick={() => hasExpandableContent && toggleRow(tradeId)}
                className={cn(hasExpandableContent && "cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors")}
              >
                {/* Ticker + market */}
                <TableCell className={TD_CLASS}>
                  <div className="flex items-center gap-2">
                    {hasExpandableContent && (
                      isExpanded
                        ? <ChevronDown  className="w-4 h-4 text-slate-600 dark:text-slate-400" />
                        : <ChevronRight className="w-4 h-4 text-slate-600 dark:text-slate-400" />
                    )}
                    <span className="font-medium text-slate-900 dark:text-white">{trade.ticker?.replace(".L", "")}</span>
                    <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
                      {trade.market}
                    </span>
                    {/* navigation.md §Onward Links (ST-03, BLG-FE-252): Research for
                        this trade's ticker. A separate icon link, so clicking the
                        ticker text still expands the row as before;
                        stopPropagation keeps the row toggle from firing. */}
                    {trade.ticker && (
                      <Link
                        to={`/research/${encodeURIComponent(trade.ticker)}`}
                        onClick={(e) => e.stopPropagation()}
                        data-testid="trade-ticker-research-link"
                        aria-label={`Research ${trade.ticker.replace(".L", "")}`}
                        title={`Research ${trade.ticker.replace(".L", "")}`}
                        className="inline-flex items-center justify-center w-6 h-6 rounded text-slate-500 hover:text-cyan-700 dark:hover:text-cyan-400 hover:bg-slate-100 dark:hover:bg-slate-800 dark:text-slate-400 print-hide"
                      >
                        <Search className="w-3.5 h-3.5" aria-hidden="true" />
                      </Link>
                    )}
                  </div>
                </TableCell>

                {/* Entry date */}
                <TableCell className={cn(TD_CLASS, "text-slate-600 dark:text-slate-400")}>
                  {format(new Date(trade.entry_date), "d MMM yy")}
                </TableCell>

                {/* Exit date */}
                <TableCell className={cn(TD_CLASS, "text-slate-600 dark:text-slate-400")}>
                  {format(new Date(trade.exit_date), "d MMM yy")}
                </TableCell>

                {/* P&L */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <div data-testid="trade-pnl-cell" className={cn("inline-flex items-center gap-1.5 font-medium", pnlTone)}>
                    {pnlKnown && (isProfit ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />)}
                    {formatCurrency(trade.pnl, { currency: "GBP", signed: true })}
                  </div>
                </TableCell>

                {/* % P&L */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <span data-testid="trade-pnl-pct-cell" className={cn("font-medium", pnlTone)}>
                    {formatPercent(trade.pnl_pct, { signed: true })}
                  </span>
                </TableCell>

                {/* Exit reason — primary, always visible */}
                <TableCell className={TD_CLASS}>
                  <span data-testid="exit-reason-badge" className={exitReasonBadgeClass(trade.exit_reason)}>
                    {exitReasonShortLabel(trade.exit_reason)}
                  </span>
                </TableCell>

                {/* Days Held — ST-11 — analytical, hidden below 2xl */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <span className="text-slate-600 dark:text-slate-400 tabular-nums">
                    {trade.holding_days != null ? trade.holding_days : "—"}
                  </span>
                </TableCell>

                {/* Slippage — ST-14 — analytical, hidden below 2xl */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <span className={cn("font-medium tabular-nums", slippageColour(trade.slippage_pct))}>
                    {formatSlippage(trade.slippage_pct)}
                  </span>
                </TableCell>

                {/* Fee Drag % — ST-09 — analytical, hidden below 2xl */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <span className={cn(
                    "font-medium tabular-nums",
                    trade.fee_drag_pct != null ? "text-amber-700 dark:text-amber-400" : "text-slate-600 dark:text-slate-400"
                  )}>
                    {formatFeeDrag(trade.fee_drag_pct)}
                  </span>
                </TableCell>

                {/* R-Multiple — BLG-FEAT-02 — analytical, hidden below 2xl */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  <span className={cn("font-medium tabular-nums", rClass)}>
                    {rText}
                  </span>
                </TableCell>

                {/* Net R — ST-03 (EPIC-02, v6.0) — visible only when cost data present */}
                <TableCell className={cn(TD_CLASS, "text-right")}>
                  {trade.net_r_multiple != null ? (
                    <span className={cn("font-medium tabular-nums", trade.net_r_multiple > 0 ? "text-emerald-700 dark:text-emerald-400" : trade.net_r_multiple < 0 ? "text-rose-700 dark:text-rose-400" : "text-slate-700 dark:text-slate-300")}>
                      {formatRShared(trade.net_r_multiple)}
                    </span>
                  ) : (
                    <span className="text-app-muted">—</span>
                  )}
                </TableCell>
              </TableRow>

              {/* Expanded journal row — colSpan 11 (ST-03 added Net R column) */}
              {isExpanded && hasExpandableContent && (
                <TableRow key={`${tradeId}-details`} className="bg-slate-50 dark:bg-slate-900/50 border-t-2 border-slate-200 dark:border-slate-700/50">
                  <TableCell colSpan={11} className="!p-0">
                    <div className="w-full px-6 py-5 space-y-5">
                      <div className="flex items-center gap-2 pb-3 border-b border-slate-200 dark:border-slate-700/50">
                        <div className="w-1 h-4 bg-gradient-to-b from-cyan-500 to-violet-500 rounded-full" />
                        <h3 className="text-sm font-semibold text-slate-700 dark:text-slate-300">Trade Journal</h3>
                      </div>

                      {/* trade_history.md v1.18 §Rules Filter (ST-13, BLG-FE-320): the
                          server's classification; the word always shows, colour is extra. */}
                      <p className="text-sm" data-testid={`trade-rules-line-${tradeId}`}>
                        <span className="font-semibold text-slate-700 dark:text-slate-300">Rules: </span>
                        <span className={rulesState(trade) === "broken" ? "text-app-negative" : "text-slate-700 dark:text-slate-300"}>
                          {rulesLine(trade)}
                        </span>
                      </p>

                      {trade.entry_note && (
                        <div className="space-y-2.5">
                          <div className="flex items-center gap-2">
                            <div className="w-2 h-2 rounded-full bg-cyan-400" />
                            <h4 className="text-xs font-semibold uppercase tracking-wider text-cyan-700 dark:text-cyan-400">Entry Analysis</h4>
                          </div>
                          <div className="w-full bg-slate-100 dark:bg-slate-800/50 rounded-xl p-4 border border-slate-200 dark:border-slate-700/30 shadow-lg">
                            <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed whitespace-pre-wrap">{trade.entry_note}</p>
                          </div>
                        </div>
                      )}

                      {trade.exit_note && (
                        <div className="space-y-2.5">
                          <div className="flex items-center gap-2">
                            <div className="w-2 h-2 rounded-full bg-rose-400" />
                            <h4 className="text-xs font-semibold uppercase tracking-wider text-rose-700 dark:text-rose-400">Exit Reflection</h4>
                          </div>
                          <div className="w-full bg-slate-100 dark:bg-slate-800/50 rounded-xl p-4 border border-slate-200 dark:border-slate-700/30 shadow-lg">
                            <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed whitespace-pre-wrap">{trade.exit_note}</p>
                          </div>
                        </div>
                      )}

                      <TradeFxSplit trade={trade} />

                      {hasTags && (
                        <div className="space-y-2.5">
                          <div className="flex items-center gap-2">
                            <div className="w-2 h-2 rounded-full bg-violet-400" />
                            <h4 className="text-xs font-semibold uppercase tracking-wider text-violet-700 dark:text-violet-400">Strategy Tags</h4>
                          </div>
                          <div className="flex flex-wrap gap-2">
                            {trade.tags.map((tag) => (
                              <span
                                key={tag}
                                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg bg-gradient-to-r from-cyan-500/10 to-violet-500/10 text-cyan-800 dark:text-cyan-300 border border-cyan-500/30 hover:border-cyan-400/50 transition-colors"
                              >
                                <span className="w-1 h-1 rounded-full bg-cyan-400" />
                                {tag}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {tradeId && <PlanVsReality tradeId={tradeId} />}
                      {tradeId && <TradeDebrief tradeId={tradeId} />}
                    </div>
                  </TableCell>
                </TableRow>
              )}
            </>
          );
        })}
      </TableBody>
    </DataTable>
  );
}