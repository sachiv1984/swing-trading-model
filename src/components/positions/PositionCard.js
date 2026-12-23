import { useState } from "react";
import { motion } from "framer-motion";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { TrendingUp, TrendingDown, Edit2, LogOut, Zap, AlertTriangle, Clock, Check } from "lucide-react";
import { Button } from "../ui/button";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "../ui/dialog";
import { cn } from "../../lib/utils";
import { differenceInDays } from "date-fns";
import { getReviewCadenceState } from "../../lib/reviewCadence";
import { useGapRisk } from "../../hooks/useGapRisk";
import { isEarningsUnavailable } from "../../lib/earningsDataStatus";
import EarningsUnknown from "../shared/EarningsUnknown";
import { apiFetch } from "../../api/base44Client";
import { toast } from "sonner";
import TrailingStopExplainerIcon from "./TrailingStopExplainerIcon";
import { StopProvenanceLine, StopDetailsTrigger } from "./StopProvenance";
import { formatCurrency, formatPercent, currencyForMarket } from "../../lib/format";
import StaleMarker, { STALE_EXPLANATION_POSITIONS } from "../ui/StaleMarker";
import { SplitDetectedButton, splitPausedLine } from "./SplitConfirmDialog";
import { isSplitPending } from "../../lib/exitCondition";
import OpenR from "./OpenR";
import OutsideRankingMarker from "./OutsideRankingMarker";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// v9.10 ST-14 (BLG-BE-136): earnings is the only trigger (US positions, after
// today and on or before the next trading day; ST-13 ruling). The weekend_hold
// trigger and its label were removed under §13 Binding Condition 6.
const GAP_RISK_REASON_LABELS = {
  earnings: "Earnings due by next trading session",
};

// ST-02 (v6.9, BLG-FEAT-65) — Gap Risk badge
function GapRiskCardBadge({ gapRisk, ticker, positionId }) {
  const reasonText = (gapRisk.reasons || []).map((r) => GAP_RISK_REASON_LABELS[r] || r).join(" + ");
  const statText = gapRisk.insufficient_history
    ? "insufficient history"
    : `±${gapRisk.avg_gap_pct}% avg (${gapRisk.event_count} events)`;
  const tooltipText = `Gap Risk — ${ticker}\n${reasonText}\nAvg gap: ${statText}`;
  const descId = `gap-risk-card-desc-${positionId}`;

  return (
    <span
      tabIndex={0}
      title={tooltipText}
      aria-describedby={descId}
      aria-label={`Gap risk flag: ${reasonText}, average gap ${statText}`}
      className="inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white"
      style={{ backgroundColor: "#B45309" }}
      data-testid="gap-risk-badge"
    >
      GAP RISK
      <span id={descId} className="sr-only">{tooltipText}</span>
    </span>
  );
}

// ST-02 (v7.0, BLG-FE-102) — RISK OFF badge, Grid View parity with Table View
function RiskOffCardBadge() {
  return (
    <span
      className="inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white"
      style={{ backgroundColor: "#1E40AF" }}
      title="Risk-off regime: index below MA200 — consider exit"
      aria-label="Risk-off exit alert: regime signal indicates exit this position"
      data-testid="risk-off-badge"
    >
      RISK OFF
    </span>
  );
}

// ST-01/ST-02/ST-05 (v7.0) — dedicated alert row: below header, above stat tiles.
// Stacks RISK OFF above GAP RISK per positions.md §Alerts Column "Stacked-state spacing"
// (4px min gap, RISK OFF above GAP RISK) — same rule Table View's AlertsCell already applies.
function PositionCardAlertsRow({ position }) {
  const { data: gapRisk, loading: gapRiskLoading } = useGapRisk(position.id, position.market);
  const riskOffExit = position.risk_off_exit === true;
  const showGap = !gapRiskLoading && gapRisk?.flagged;
  // ST-33 (BLG-FE-294, v9.18): the gap-risk earnings input failed. Muted
  // missing-data text, never the GAP RISK badge or wording.
  const showUnknown = !gapRiskLoading && !showGap && isEarningsUnavailable(gapRisk);

  if (!riskOffExit && !showGap && !showUnknown) return null;

  return (
    <div className="flex flex-col gap-1 mb-3" data-testid="grid-alerts-row">
      {riskOffExit && <RiskOffCardBadge />}
      {showGap && <GapRiskCardBadge gapRisk={gapRisk} ticker={position.ticker} positionId={position.id} />}
      {showUnknown && <EarningsUnknown label="Earnings: unknown" testId="gap-risk-earnings-unknown" />}
    </div>
  );
}

// ST-15 (v7.0, BLG-FEAT-68) — Position review cadence nudge. The flag rule is
// shared with Positions.js's Table View (src/lib/reviewCadence.js, ST-14, v9.14).
function useMarkReviewedMutation() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (positionId) =>
      apiFetch(`${API_BASE}/positions/${positionId}/mark-reviewed`, { method: "PATCH" }).then((r) => r.json()),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["positions"] });
    },
    onError: () => {
      toast.error("Failed to mark position as reviewed. Please try again.", { duration: 8000 });
    },
  });
}

function LastReviewedRow({ position, drawdownActive }) {
  const { label, flagged, ariaLabel } = getReviewCadenceState(position, drawdownActive);
  const markReviewed = useMarkReviewedMutation();

  return (
    <div className="flex items-center justify-between gap-2 pb-3 mb-1" data-testid="last-reviewed-row">
      <div className="flex items-center gap-1.5">
        {flagged && <Clock className="w-3 h-3 text-amber-700 dark:text-amber-400 flex-shrink-0" aria-hidden="true" />}
        <span
          className={cn("text-xs", flagged ? "text-amber-700 dark:text-amber-400" : "text-slate-600 dark:text-slate-400")}
          aria-label={ariaLabel}
        >
          {label}
        </span>
      </div>
      <button
        onClick={() => markReviewed.mutate(position.id)}
        disabled={markReviewed.isPending}
        title="Mark Reviewed"
        aria-label={`Mark ${position.ticker} as reviewed`}
        data-testid="mark-reviewed-button"
        className="text-app-muted hover:text-emerald-700 dark:hover:text-emerald-400 disabled:opacity-40"
      >
        <Check className="w-3.5 h-3.5" />
      </button>
    </div>
  );
}

export default function PositionCard({ position, onEdit, onExit, onRecheck, onConfirmSplit, drawdownActive, highlighted = false }) {
  const [showNoteModal, setShowNoteModal] = useState(false);
  const pnl = position.pnl || 0;
  const pnlPercent = position.pnl_percent || 0;
  const isProfit = pnl >= 0;
  const daysHeld = differenceInDays(new Date(), new Date(position.entry_date));
  // ST-06 (BLG-FE-182): formatted via src/lib/format.js, same conventions as the Positions table
  const currency = currencyForMarket(position.market);

  // Use native prices for display
  const displayCurrentPrice = position.current_price_native || position.current_price;

  // ST-03 (BLG-FE-97): trailing stop value + breach indicator — same condition logic as Table View
  // ST-02 (BLG-BE-103, v8.9): trailBreached compares two GBP-basis values (trailStop vs
  // currentPriceGbp) — that comparison is currency-consistent and unaffected by this fix.
  // displayTrailStop is what actually renders next to currencySymbol (native, e.g. "$" for
  // US) — it must use the native-currency trailing stop, not the GBP-converted one, or a
  // US-market stop renders as a $-labelled GBP number (BLG-BE-103).
  const trailStop = position.current_trailing_stop;
  const trailStopNative = position.current_trailing_stop_native;
  const currentPriceGbp = position.current_price;
  // ST-27 (BLG-BE-223, v9.18): a pending split pauses the stop (positions.md §Split Detected State).
  const splitPending = isSplitPending(position);
  const trailBreached = !splitPending && trailStop > 0 && currentPriceGbp > 0 && currentPriceGbp <= trailStop;
  const displayTrailStop = trailStopNative > 0 ? trailStopNative : (position.stop_price_native || position.stop_price);

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      data-position-id={position.id}
      data-highlighted={highlighted ? "true" : undefined}
      className={cn(
        "relative overflow-hidden rounded-2xl border p-5 transition-colors",
        "bg-app-card backdrop-blur-sm",
        "border-app-line hover:border-slate-300 dark:hover:border-slate-600/50",
        // ST-22 (BLG-FE-207, v9.12): ?position={id} deep-link highlight (positions.md §Position Deep Link)
        highlighted && "ring-2 ring-cyan-500"
      )}
    >
      <div className="flex items-start justify-between mb-4">
        <div>
          <div className="flex items-center gap-2 flex-wrap">
            <h3 className="text-lg font-bold text-app-fg">{position.ticker}</h3>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
              {position.market}
            </span>
          </div>
          <OutsideRankingMarker position={position} />
          <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">
            {daysHeld} days held • {position.shares} shares
          </p>
        </div>
        <div className={cn(
          "flex items-center gap-1.5 px-3 py-1.5 rounded-xl",
          isProfit ? "bg-emerald-500/20" : "bg-rose-500/20"
        )}>
          {isProfit ? (
            <TrendingUp className="w-4 h-4 text-app-positive" />
          ) : (
            <TrendingDown className="w-4 h-4 text-app-negative" />
          )}
          <span className={cn(
            "text-sm font-semibold",
            // Text on a /20 tint takes the 800 shade in light (design_system.md §Page Colour Token Sweep rule 2).
            isProfit ? "text-emerald-800 dark:text-emerald-400" : "text-rose-800 dark:text-rose-400"
          )}>
            {formatPercent(pnlPercent, { signed: true })}
          </span>
          {splitPending && <span className="block text-xs text-app-muted text-right">pre-split basis</span>}
        </div>
      </div>

      {/* ST-01/ST-02/ST-05 (v7.0): dedicated alert row — RISK OFF stacked above GAP RISK when both apply */}
      <PositionCardAlertsRow position={position} />

      {splitPending && (
        <div className="mb-4 space-y-1" data-testid="split-detected-card-line">
          <SplitDetectedButton position={position} onOpen={onConfirmSplit} />
          <p className="text-xs text-app-muted">{splitPausedLine(position.split_pending)}</p>
        </div>
      )}

      <div className="grid grid-cols-2 gap-4 mb-4">
        <div className="p-3 rounded-xl bg-app-raised">
          <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Open R</p>
          <OpenR position={position} className="font-semibold" />
        </div>
        <div className="p-3 rounded-xl bg-app-raised">
          <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Entry</p>
          <p className="text-sm font-semibold text-app-fg">
            {formatCurrency(position.entry_price, { currency })}
          </p>
        </div>
        <div className="p-3 rounded-xl bg-app-raised">
          <p className="text-xs text-slate-600 dark:text-slate-400 mb-1">Current</p>
          <p className="text-sm font-semibold text-app-fg">
            {formatCurrency(displayCurrentPrice || null, { currency })}
            {position.price_is_stale === true && <StaleMarker explanation={STALE_EXPLANATION_POSITIONS} />}
          </p>
        </div>
        {/* ST-03 (BLG-FE-97): Trail Stop tile — Initial Stop subtext + trailing stop value + breach icon */}
        <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/20">
          <p className="text-xs text-slate-600 dark:text-slate-400 mb-1 flex items-center gap-1">
            <span>Init: {formatCurrency(position.initial_stop, { currency })}</span>
            <TrailingStopExplainerIcon />
          </p>
          <p className="text-sm font-semibold text-app-negative flex items-center gap-1">
            {/* ST-06 (BLG-FE-193, v9.10): per-row stop details tooltip */}
            {splitPending ? (
              <span className="text-xs font-normal text-app-muted" data-testid="stop-value">Paused: split to confirm</span>
            ) : (
              <StopDetailsTrigger position={position} currency={currency}>
                {formatCurrency(displayTrailStop, { currency })}
              </StopDetailsTrigger>
            )}
            {trailBreached && (
              <AlertTriangle
                className="w-3.5 h-3.5 flex-shrink-0"
                style={{ color: "#EA580C" }}
                aria-label="Trailing stop breach: current price is at or below trailing stop level"
                data-testid="trail-stop-breach-icon"
              />
            )}
          </p>
          {/* ST-06 (BLG-FE-193, v9.10): always-visible stop provenance line */}
          <StopProvenanceLine position={position} currency={currency} />
        </div>
      </div>

      {/* Note & Tags Preview */}
      {(position.entry_note || position.tags?.length > 0) && (
        <div className="mb-4 p-3 rounded-xl bg-slate-50 dark:bg-slate-800/30 border border-slate-200 dark:border-slate-700/30">
          {position.entry_note && (
            <button
              onClick={() => setShowNoteModal(true)}
              className="w-full text-left mb-2 text-sm text-slate-600 dark:text-slate-400 italic hover:text-slate-700 dark:hover:text-slate-300 transition-colors"
            >
              {position.entry_note.length > 80 
                ? `${position.entry_note.substring(0, 80)}...` 
                : position.entry_note}
            </button>
          )}
          {position.tags?.length > 0 && (
            <div className="flex flex-wrap gap-1.5">
              {position.tags.slice(0, 3).map((tag) => (
                <span
                  key={tag}
                  className="px-2 py-0.5 text-xs rounded-full bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 border border-cyan-500/30"
                >
                  {tag}
                </span>
              ))}
              {position.tags.length > 3 && (
                <span className="px-2 py-0.5 text-xs text-slate-600 dark:text-slate-400">
                  +{position.tags.length - 3} more
                </span>
              )}
            </div>
          )}
        </div>
      )}

      {/* ST-15 (v7.0, BLG-FEAT-68): card footer, after the alert-icon row, before Actions */}
      <div className="pt-4 border-t border-app-line">
        <LastReviewedRow position={position} drawdownActive={drawdownActive} />
      </div>

      <div className="flex items-center gap-2">
        <Button
          variant="ghost"
          size="sm"
          className="flex-1 text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800"
          onClick={() => onEdit(position)}
        >
          <Edit2 className="w-4 h-4 mr-2" />
          Edit
        </Button>
        {/* ST-01 (v6.9, BLG-FEAT-64): Recheck Compliance — grid card footer action */}
        <Button
          variant="ghost"
          size="sm"
          title="Recheck Compliance"
          aria-label={`Recheck compliance for ${position.ticker}`}
          data-testid="recheck-compliance-button"
          className="flex-1 text-amber-700 dark:text-amber-400/80 hover:text-amber-800 dark:hover:text-amber-300 hover:bg-amber-500/10"
          onClick={() => onRecheck(position)}
        >
          <Zap className="w-4 h-4 mr-2" />
          Recheck
        </Button>
        <Button
          variant="ghost"
          size="sm"
          className="flex-1 text-app-negative hover:text-rose-800 dark:hover:text-rose-300 hover:bg-rose-500/10"
          onClick={() => onExit(position)}
        >
          <LogOut className="w-4 h-4 mr-2" />
          Exit
        </Button>
      </div>
      
      {/* ST-34 (BLG-QA-281): the decorative corner glow is removed (Head of UX & Design
          ruling 2026-12-15): it tinted the Exit text to 4.34:1 and axe cannot decide
          contrast over a blurred layer. */}

      {/* Note Modal */}
      <Dialog open={showNoteModal} onOpenChange={setShowNoteModal}>
        <DialogContent className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-app-fg max-w-md">
          <DialogHeader>
            <DialogTitle className="text-cyan-700 dark:text-cyan-400">Trade Entry Note</DialogTitle>
          </DialogHeader>
          <div className="py-4">
            <p className="text-sm text-slate-700 dark:text-slate-300 leading-relaxed whitespace-pre-wrap">
              {position.entry_note}
            </p>
            {position.tags?.length > 0 && (
              <div className="mt-4 pt-4 border-t border-app-line">
                <p className="text-xs text-slate-600 dark:text-slate-400 mb-2">Tags:</p>
                <div className="flex flex-wrap gap-2">
                  {position.tags.map((tag) => (
                    <span
                      key={tag}
                      className="px-2 py-1 text-xs rounded-full bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 border border-cyan-500/30"
                    >
                      {tag}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </DialogContent>
      </Dialog>
    </motion.div>
  );
}
