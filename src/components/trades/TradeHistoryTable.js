import { useState, useMemo } from "react";
import { Link } from "react-router-dom";
import { format } from "date-fns";
import { TrendingUp, TrendingDown, ChevronDown, ChevronRight, ArrowUpDown, ArrowUp, ArrowDown, Search } from "lucide-react";
import { DataTable, TableHeader, TableHead, TableBody, TableRow, TableCell } from "../ui/DataTable";
import SortableHeader, { sortState } from "../ui/SortableHeader";
import { FOCUS_RING } from "../../lib/focusRing";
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
  // ST-01 (EPIC-01, v9.20, BLG-FE-345; Product Owner ruling 2026-12-17): one
  // sorted column at a time, as on the Screener, Reports and Tag Performance
  // tables. Sorting a column clears the others, so the header just chosen
  // always decides the order. Each column cycles none -> ascending ->
  // descending -> none. With no column sorted the rows keep the API's order,
  // which is Exit Date newest first (the default sort).
  const [sort, setSort] = useState({ key: "exit_date", dir: SORT_DESC });
  const activateSort = (key) => setSort(prev => {
    if (prev.key !== key) return { key, dir: SORT_ASC };
    if (prev.dir === SORT_ASC) return { key, dir: SORT_DESC };
    return { key: null, dir: SORT_NONE };
  });
  const stateOf = (key) => sortState(sort.key === key, sort.dir);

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

  // Spec (F-12): null/"—" values sort to the end in both directions, for the
  // columns that already did so. P&L and % P&L keep their null-as-zero order.
  const displayTrades = useMemo(() => {
    if (!sort.key || sort.dir === SORT_NONE) return trades;
    const sign = sort.dir === SORT_ASC ? 1 : -1;
    const nullsLast = (get) => (a, b) => {
      const va = get(a) ?? null;
      const vb = get(b) ?? null;
      if (va === null && vb === null) return 0;
      if (va === null) return 1;
      if (vb === null) return -1;
      return sign * (va - vb);
    };
    const byString = (field) => (a, b) => {
      const cmp = a[field] < b[field] ? -1 : a[field] > b[field] ? 1 : 0;
      return sign * cmp;
    };
    const comparators = {
      entry_date:   byString("entry_date"),
      exit_date:    byString("exit_date"),
      pnl:          (a, b) => sign * ((a.pnl ?? 0) - (b.pnl ?? 0)),
      pnl_pct:      (a, b) => sign * ((a.pnl_pct ?? 0) - (b.pnl_pct ?? 0)),
      holding_days: nullsLast((t) => t.holding_days),
      r_multiple:   nullsLast((t) => rMap.get(String(t.id ?? ""))),
      slippage_pct: nullsLast((t) => t.slippage_pct),
      fee_drag_pct: nullsLast((t) => t.fee_drag_pct),
    };
    return [...trades].sort(comparators[sort.key]);
  }, [trades, sort, rMap]);

  if (!trades || trades.length === 0) {
    return (
      <div className="rounded-2xl bg-app-card border border-slate-200 dark:border-slate-700/50 p-12 text-center">
        <p className="text-slate-600 dark:text-slate-400">No trade history yet</p>
      </div>
    );
  }

  // Sort icon helper — returns an arrow icon for a column's sort state
  const SortIcon = ({ state, color = "text-cyan-700 dark:text-cyan-400" }) => {
    if (state === "ascending")  return <ArrowUp   className={`w-3 h-3 ml-1 inline ${color}`} />;
    if (state === "descending") return <ArrowDown  className={`w-3 h-3 ml-1 inline ${color}`} />;
    return <ArrowUpDown className="w-3 h-3 ml-1 inline text-app-muted" />;
  };

  // ST-01 (v9.20): every sortable header is a SortableHeader (keyboard button,
  // aria-sort on the sorted column). The cell padding moves onto the button.
  const sortHeader = (key, label, { right = false, title, color } = {}) => {
    const state = stateOf(key);
    return (
      <SortableHeader
        as={TableHead}
        label={label}
        state={state}
        onActivate={() => activateSort(key)}
        className={cn(TH_CLASS, right && "text-right")}
        buttonClassName="px-2 py-4"
        align={right ? "right" : "left"}
        title={title}
        icon={<SortIcon state={state} color={color} />}
        data-testid={`trade-history-sort-${key}`}
      />
    );
  };

  return (
    <DataTable>
      {/* ST-10: Trade History-specific header override — font-semibold text-slate-300 tracking-wide */}
      <TableHeader>
        <TableHead className={TH_CLASS}>Ticker</TableHead>
        {sortHeader("entry_date", "Entry Date")}
        {/* Exit Date — default sort, descending (newest first) */}
        {sortHeader("exit_date", "Exit Date")}
        {sortHeader("pnl", "P&L", { right: true })}
        {sortHeader("pnl_pct", "% P&L", { right: true })}
        <TableHead className={TH_CLASS}>Exit Reason</TableHead>
        {sortHeader("holding_days", "Days", { right: true })}
        {/* ST-14: Slippage column */}
        {sortHeader("slippage_pct", "Slippage", { right: true, title: "Entry deviation: fill price vs limit price at entry. Null when fill price not recorded." })}
        {/* ST-09: Fee Drag % column */}
        {sortHeader("fee_drag_pct", "Fee Drag %", { right: true, color: "text-amber-700 dark:text-amber-400", title: "Fee Drag % = Exit fees / Gross proceeds × 100. Measures the proportion of gross sale proceeds consumed by broker exit fees." })}
        {/* BLG-FEAT-02: R-Multiple column */}
        {sortHeader("r_multiple", "R-Multiple", { right: true })}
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
          const detailRowId = `trade-history-detail-${tradeId}`;
          const tickerLabel = trade.ticker?.replace(".L", "") ?? "";
          const exitLabel   = format(new Date(trade.exit_date), "d MMM yy");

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
                    {/* ST-02 (EPIC-01, v9.20, BLG-FE-351): the chevron is a disclosure
                        button (the Alert History pattern), so Tab reaches it and Enter
                        and Space open the Trade Journal row. It stops propagation, so
                        one mouse click toggles once; the row click still toggles. */}
                    {hasExpandableContent && (
                      <button
                        type="button"
                        aria-expanded={isExpanded}
                        aria-controls={detailRowId}
                        aria-label={`Show trade journal for ${tickerLabel}, exited ${exitLabel}`}
                        onClick={(e) => { e.stopPropagation(); toggleRow(tradeId); }}
                        data-testid="trade-row-toggle"
                        className={cn("inline-flex items-center justify-center w-6 h-6 -ml-1 rounded text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white", FOCUS_RING)}
                      >
                        {isExpanded
                          ? <ChevronDown  className="w-4 h-4" aria-hidden="true" />
                          : <ChevronRight className="w-4 h-4" aria-hidden="true" />}
                      </button>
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
                <TableRow key={`${tradeId}-details`} id={detailRowId} className="bg-slate-50 dark:bg-slate-900/50 border-t-2 border-slate-200 dark:border-slate-700/50">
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

                      {tradeId && <PlanVsReality tradeId={tradeId} market={trade.market} />}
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