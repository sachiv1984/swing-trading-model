import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useEarnings } from "../../hooks/useEarnings";
import { useGapRisk } from "../../hooks/useGapRisk";
import { isEarningsUnavailable } from "../../lib/earningsDataStatus";
import EarningsUnknown from "../shared/EarningsUnknown";
import { apiFetch } from "../../api/base44Client";
import { BookOpen, Edit2, LogOut, TrendingUp, TrendingDown, ArrowUpDown, Zap, Clock, Check } from "lucide-react";
import { Button } from "../ui/button";
import { formatCurrency, formatPercent } from "../../lib/format";
import { StopProvenanceLine, StopDetailsTrigger, StopFrozenIndicator, isStopFrozen } from "./StopProvenance";
import {
  URGENCY_TIER,
  getUrgencyTier,
  isInGrace,
  stopDistancePct,
  stopDistanceClass,
  formatStopDistance,
} from "../../lib/positionUrgency";
import { cn } from "../../lib/utils";
import { differenceInDays } from "date-fns";
import { getReviewCadenceState } from "../../lib/reviewCadence";
import { toast } from "sonner";
import { GRACE_PERIOD_DAYS } from "../../constants/strategy";
import StaleMarker, { STALE_EXPLANATION_POSITIONS } from "../ui/StaleMarker";
import { SplitDetectedButton, splitPausedLine } from "./SplitConfirmDialog";
import { isSplitPending } from "../../lib/exitCondition";
import { rankingDetailText } from "../../lib/monthEndRanking";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// ---------------------------------------------------------------------------
// ST-01 (IT-01) — Lifecycle state badge
// ---------------------------------------------------------------------------

// ST-19 (BLG-SPEC-202, v9.17): PROFITABLE and EXIT ZONE tooltips state no R multiple
// (RISK-05 option (b); strategy_rules.md defines none). Design record §7.
const LIFECYCLE_CONFIG = {
  GRACE:      { label: "GRACE",      bg: "bg-blue-600",   tip: `The stop is tracked but not enforced until the grace period ends (${GRACE_PERIOD_DAYS} calendar days, §6).` },
  LOSING:     { label: "LOSING",     bg: "bg-red-600",    tip: "Past grace with P&L at or below zero: wide stop (§7.2). Becomes PROFITABLE when the price rises above entry." },
  PROFITABLE: { label: "PROFITABLE", bg: "bg-green-700",  tip: "Advances to Exit Zone when the price is well above the initial risk taken. The app's lifecycle labels mark this; it is not a strategy rule." },
  "EXIT ZONE":{ label: "EXIT ZONE",  bg: "bg-violet-600", tip: "The price is well above the initial risk taken. Review the stop or exit." },
  UNKNOWN:    { label: "UNKNOWN",    bg: "bg-gray-500",   tip: "No lifecycle state is available for this position." },
};

// ST-12 (BLG-FE-196, v9.10): UNKNOWN tooltip by the backend's lifecycle_reason
// (positions.md §Grace Precedence and UNKNOWN Reasons). ST-11 (v9.10) removed
// flat_after_grace: post-grace states follow strategy_rules.md §9's P&L sign.
const UNKNOWN_REASON_TIPS = {
  missing_data: "No lifecycle state: price or entry data is missing for this position.",
};

function LifecycleBadge({ state, daysInState, graceDaysRemaining, lifecycleReason }) {
  const cfg = LIFECYCLE_CONFIG[state] || LIFECYCLE_CONFIG.UNKNOWN;
  // ST-12: GRACE shows calendar days of grace left, not days in state.
  const hasGraceDays = state === "GRACE" && graceDaysRemaining != null;
  const label = hasGraceDays ? `GRACE — ${graceDaysRemaining}d left` : cfg.label;
  let tip = cfg.tip;
  let ariaLabel = `Position state: ${state}${daysInState != null ? `, ${daysInState} days in state` : ""}`;
  if (state === "GRACE") {
    tip = hasGraceDays
      ? `Grace period: ${graceDaysRemaining} calendar day${graceDaysRemaining !== 1 ? "s" : ""} left. ${cfg.tip}`
      : `Grace period. ${cfg.tip}`;
    ariaLabel = hasGraceDays
      ? `Position state: GRACE, ${graceDaysRemaining} calendar days of grace left`
      : "Position state: GRACE";
  } else if (!LIFECYCLE_CONFIG[state] || state === "UNKNOWN") {
    tip = UNKNOWN_REASON_TIPS[lifecycleReason] || LIFECYCLE_CONFIG.UNKNOWN.tip;
  }
  return (
    <span
      data-testid="lifecycle-badge"
      className={cn("inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold text-white whitespace-nowrap", cfg.bg)}
      title={tip}
      aria-label={ariaLabel}
    >
      {label}
    </span>
  );
}

// ST-01 (BLG-FE-260, v9.17): rendered in the expanded row's label/value grid,
// so it returns the value only (no table cell).
function PositionEarningsValue({ ticker, market }) {
  const { data, loading } = useEarnings(ticker, market);
  if (loading) return <span className="text-app-muted text-xs">…</span>;
  // ST-33 (BLG-FE-294, v9.18; positions.md §Earnings Unknown): a failed lookup.
  // The row already carries the "Earnings" label, so the value is "Unknown"
  // (Product Owner ruling 2026-11-24; the Alerts cell keeps "Earnings: unknown").
  if (isEarningsUnavailable(data)) return <EarningsUnknown />;
  if (!data || data.days_until_earnings == null) return <span className="text-app-muted text-xs">—</span>;
  const days = data.days_until_earnings;
  if (days < 0) return <span className="text-app-muted text-xs">—</span>;
  if (days === 0) return (
    <span className="text-xs font-medium px-2 py-0.5 rounded bg-amber-500/15 text-amber-800 dark:text-amber-400 border border-amber-500/25" title={data.next_earnings_date}>
      Today
    </span>
  );
  const isNear = days <= 5;
  return (
    <span
      className={`text-xs font-medium px-2 py-0.5 rounded ${isNear ? "bg-amber-500/15 text-amber-800 dark:text-amber-400 border border-amber-500/25" : "text-slate-600 dark:text-slate-400"}`}
      title={data.next_earnings_date}
    >
      {isNear ? `⚠ ${days}d` : `${days}d`}
    </span>
  );
}

// ---------------------------------------------------------------------------
// ST-02 (v6.9, BLG-FEAT-65) — Gap Risk badge, stacked in the Alerts column
// ---------------------------------------------------------------------------

// v9.10 ST-14 (BLG-BE-136): earnings is the only trigger (US positions, after
// today and on or before the next trading day; ST-13 ruling). The weekend_hold
// trigger and its label were removed under §13 Binding Condition 6.
const GAP_RISK_REASON_LABELS = {
  earnings: "Earnings due by next trading session",
};

function GapRiskBadge({ ticker, gapRisk }) {
  const reasonText = (gapRisk.reasons || [])
    .map((r) => GAP_RISK_REASON_LABELS[r] || r)
    .join(" + ");
  const statText = gapRisk.insufficient_history
    ? "insufficient history"
    : `±${gapRisk.avg_gap_pct}% avg (${gapRisk.event_count} events)`;
  const tooltipText = `Gap Risk — ${ticker}\n${reasonText}\nAvg gap: ${statText}`;
  const descId = `gap-risk-desc-${ticker}`;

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

function AlertsCell({ position }) {
  const { data: gapRisk, loading: gapRiskLoading } = useGapRisk(position.id, position.market);
  const riskOffExit = position.risk_off_exit === true;

  // ST-03 (v7.1, BLG-FE-107): spec compliance fix — Table View had drifted to
  // an amber treatment since v6.2 (encoded as expected by the then-passing
  // SC-RO-02); positions.md §Alerts Column always specified blue-800
  // #1E40AF / "RISK OFF", which the v7.0 Grid View badge (PositionCard.js)
  // already correctly uses. Bringing Table View into compliance here
  // restores the hue-separation rationale (RISK OFF blue vs GAP RISK amber)
  // the v7.0 combined-badge differentiation decision record assumed for
  // both views. The unspecified ShieldAlert icon is dropped per the design
  // gate resolution (docs/design/2026-07-14__release-v7.1/table-view-badge-compliance/decision_record.md).
  const riskOffBadge = riskOffExit ? (
    <span
      className="inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white"
      style={{ backgroundColor: "#1E40AF" }}
      title="Risk-off regime: index below MA200 — consider exit"
      aria-label="Risk-off exit alert: regime signal indicates exit this position"
      data-testid="risk-off-badge"
    >
      RISK OFF
    </span>
  ) : null;

  const gapBadge = gapRiskLoading ? (
    <span className="inline-block h-4 w-20 rounded bg-slate-100 dark:bg-slate-700/50 animate-pulse" data-testid="gap-risk-skeleton" />
  ) : gapRisk?.flagged ? (
    <GapRiskBadge ticker={position.ticker} gapRisk={gapRisk} />
  ) : isEarningsUnavailable(gapRisk) ? (
    // ST-33 (BLG-FE-294, v9.18): the gap-risk earnings input failed. No data,
    // no flag: muted missing-data text, never the GAP RISK badge or wording.
    <EarningsUnknown label="Earnings: unknown" testId="gap-risk-earnings-unknown" />
  ) : null;

  if (!riskOffBadge && !gapBadge) {
    return <span className="text-app-muted text-xs">—</span>;
  }

  return (
    <div className="flex flex-col gap-1 items-start">
      {riskOffBadge}
      {gapBadge}
    </div>
  );
}

// ---------------------------------------------------------------------------
// ST-15 (v7.0, BLG-FEAT-68) — Position review cadence nudge (flag rule:
// src/lib/reviewCadence.js, shared with PositionCard, ST-14 v9.14)
// ---------------------------------------------------------------------------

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

function LastReviewedValue({ position, drawdownActive }) {
  const { label, flagged, ariaLabel } = getReviewCadenceState(position, drawdownActive);
  const markReviewed = useMarkReviewedMutation();

  return (
    <div className="flex items-center gap-1.5" data-testid="last-reviewed-cell">
      {flagged && <Clock className="w-3 h-3 text-amber-700 dark:text-amber-400 flex-shrink-0" aria-hidden="true" />}
      <span
        className={cn("text-xs", flagged ? "text-amber-700 dark:text-amber-400" : "text-slate-600 dark:text-slate-400")}
        aria-label={ariaLabel}
      >
        {label}
      </span>
      <button
        onClick={() => markReviewed.mutate(position.id)}
        disabled={markReviewed.isPending}
        title="Mark Reviewed"
        aria-label={`Mark ${position.ticker} as reviewed`}
        data-testid="mark-reviewed-button"
        className="text-app-muted hover:text-emerald-700 dark:hover:text-emerald-400 disabled:opacity-40 flex-shrink-0"
      >
        <Check className="w-3.5 h-3.5" />
      </button>
    </div>
  );
}

// ---------------------------------------------------------------------------
// ST-01 (BLG-FE-260, v9.17) — Decision-first table
// Spec: positions.md v2.25 §Decision-First Table. Design:
// docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md §2–§3.
// Display-only (§13): the urgency tiers reuse the §7/§8 tests and the Risk
// Dashboard's ≤ 5% band; "Action needed" reuses existing copy. Nothing submits an exit.
// ---------------------------------------------------------------------------

const NOT_ENFORCED_GRACE = "Not enforced (grace)";

function RiskOffPill() {
  return (
    <span
      className="inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white"
      style={{ backgroundColor: "#1E40AF" }}
    >
      RISK OFF
    </span>
  );
}

function StopReachedPill() {
  return (
    <span
      className="inline-flex items-center w-fit text-xs px-2 py-0.5 rounded-full font-medium text-white"
      style={{ backgroundColor: "#EA580C" }}
    >
      STOP REACHED
    </span>
  );
}

// ST-27 (BLG-BE-223, v9.18; positions.md §Split Detected State): the stop and
// to-stop cells while a detected split waits for confirmation.
const SPLIT_PAUSED = "Paused: split to confirm";

export function ActionNeeded({ position, onConfirmSplit }) {
  const tier = getUrgencyTier(position);
  let content;
  if (tier === URGENCY_TIER.SPLIT_TO_CONFIRM) content = <SplitDetectedButton position={position} onOpen={onConfirmSplit} />;
  else if (tier === URGENCY_TIER.EXIT_CONDITION) content = <RiskOffPill />;
  else if (tier === URGENCY_TIER.STOP_REACHED) content = <StopReachedPill />;
  else if (tier === URGENCY_TIER.NEAR_STOP) content = <span className="text-xs font-medium text-app-negative">Near stop</span>;
  else if (isInGrace(position) && position.grace_days_remaining === 1) content = <span className="text-xs text-app-warning">Grace ends today</span>;
  else content = <span className="text-app-muted">—</span>;
  return <div data-testid="action-needed">{content}</div>;
}

export function StopDistance({ position }) {
  if (isSplitPending(position)) {
    return <span data-testid="stop-distance" className="text-xs text-app-muted">{SPLIT_PAUSED}</span>;
  }
  if (isInGrace(position)) {
    return <span data-testid="stop-distance" className="text-xs text-app-muted">{NOT_ENFORCED_GRACE}</span>;
  }
  const pct = stopDistancePct(position);
  return (
    <span data-testid="stop-distance" className={cn("text-sm font-medium whitespace-nowrap", stopDistanceClass(pct))}>
      {formatStopDistance(position)}
    </span>
  );
}

// The Stop column: trailing stop (native) with the breach badge and frozen
// indicator; in grace "Not enforced (grace)". The value keeps its per-row
// stop details tooltip (positions.md §Stop Provenance Line).
export function StopValue({ position, currency }) {
  const displayStopPrice = position.stop_price_native || position.stop_price;
  const trailStopNative = position.current_trailing_stop_native;
  // GBP basis on both sides, as the breach test (ST-02, BLG-BE-103, v8.9).
  const trailStop = position.current_trailing_stop;
  const currentPriceGbp = position.current_price;
  const trailBreached = trailStop > 0 && currentPriceGbp > 0 && currentPriceGbp <= trailStop;

  if (isSplitPending(position)) {
    return <span className="text-xs text-app-muted font-normal" data-testid="stop-value">{SPLIT_PAUSED}</span>;
  }
  if (isInGrace(position)) {
    return (
      <span className="text-xs text-app-muted font-normal" data-testid="stop-value">
        <StopDetailsTrigger position={position} currency={currency}>
          {NOT_ENFORCED_GRACE}
        </StopDetailsTrigger>
      </span>
    );
  }
  return (
    <div className="flex flex-col gap-0.5 leading-tight" data-testid="stop-value">
      {/* flex-wrap: on a 390px decision card (ST-02) the badge drops below the value */}
      <div className="flex flex-wrap items-center gap-1.5">
        <StopDetailsTrigger position={position} currency={currency}>
          {trailStopNative > 0 ? formatCurrency(trailStopNative, { currency }) : formatCurrency(displayStopPrice, { currency })}
        </StopDetailsTrigger>
        {/* ST-09 (v7.0, BLG-FE-96): breach badge — visible when price <= trailing stop */}
        {trailBreached && (
          <span
            className="inline-flex items-center gap-0.5 text-xs px-1.5 py-0.5 rounded-full bg-orange-600 text-white font-medium"
            title="Trailing stop breach: current price is at or below trailing stop level"
            aria-label="Trailing stop breach: current price is at or below trailing stop level"
            data-testid="breach-badge"
          >
            ⚠ BREACH
          </span>
        )}
      </div>
      {isStopFrozen(position) && <StopFrozenIndicator />}
    </div>
  );
}

export function PriceValue({ position, currency }) {
  const displayCurrentPrice = position.current_price_native || position.current_price;
  return (
    <>
      {formatCurrency(displayCurrentPrice || null, { currency })}
      {position.price_is_stale === true && <StaleMarker explanation={STALE_EXPLANATION_POSITIONS} />}
    </>
  );
}

export function PnlPercent({ position }) {
  const isProfit = (position.pnl || 0) >= 0;
  const value = (
    <span className={cn("text-sm font-medium", isProfit ? "text-app-positive" : "text-app-negative")}>
      {formatPercent(position.pnl_percent || 0, { signed: true })}
    </span>
  );
  if (!isSplitPending(position)) return value;
  return (
    <span className="inline-flex flex-col items-end leading-tight" data-testid="pnl-pre-split">
      {value}
      <span className="text-xs text-app-muted">pre-split basis</span>
    </span>
  );
}

export function MarketPill({ market }) {
  return (
    <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
      {market}
    </span>
  );
}

export function DetailItem({ label, children }) {
  return (
    <div className="min-w-0">
      <dt className="text-xs text-app-muted">{label}</dt>
      <dd className="mt-0.5 text-sm text-app-fg">{children}</dd>
    </div>
  );
}

// The expanded row's label/value grid (design record §3.2): every field the
// default columns leave out, 2 columns below lg and 4 at lg.
export function PositionDetailGrid({ position, currency, drawdownActive }) {
  const pnl = position.pnl || 0;
  const isProfit = pnl >= 0;
  const daysHeld = differenceInDays(new Date(), new Date(position.entry_date));
  const state = position.lifecycle_state || position.position_state;
  return (
    <>
    {isSplitPending(position) && (
      <p className="text-sm text-app-warning mb-3" data-testid="split-paused-line">{splitPausedLine(position.split_pending)}</p>
    )}
    <dl className="grid grid-cols-2 lg:grid-cols-4 gap-x-6 gap-y-3">
      <DetailItem label="Entry price">{formatCurrency(position.entry_price, { currency })}</DetailItem>
      <DetailItem label="Initial stop">{formatCurrency(position.initial_stop, { currency })}</DetailItem>
      <DetailItem label="Shares">{position.shares}</DetailItem>
      <DetailItem label="P&L (GBP)">
        <span className={cn("inline-flex items-center gap-1.5 font-medium", isProfit ? "text-app-positive" : "text-app-negative")}>
          {isProfit ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
          {formatCurrency(pnl, { currency: "GBP", signed: true })}
        </span>
      </DetailItem>
      <DetailItem label="Days held">{daysHeld}</DetailItem>
      <DetailItem label="State">
        {state ? (
          <LifecycleBadge
            state={state}
            daysInState={position.days_in_state}
            graceDaysRemaining={position.grace_days_remaining}
            lifecycleReason={position.lifecycle_reason}
          />
        ) : (
          <span className="text-app-muted text-xs">—</span>
        )}
      </DetailItem>
      <DetailItem label="Grace">
        {position.grace_days_remaining !== null && position.grace_days_remaining !== undefined ? (
          <span className="text-xs font-medium px-2 py-1 rounded-lg bg-amber-500/15 text-amber-800 dark:text-amber-400 border border-amber-500/25 whitespace-nowrap">
            Day {(position.holding_days ?? 0) + 1} of {GRACE_PERIOD_DAYS}
          </span>
        ) : (
          <span className="text-app-muted">—</span>
        )}
      </DetailItem>
      <DetailItem label="Earnings"><PositionEarningsValue ticker={position.ticker} market={position.market} /></DetailItem>
      <DetailItem label="Alerts"><AlertsCell position={position} /></DetailItem>
      <DetailItem label="Last reviewed"><LastReviewedValue position={position} drawdownActive={drawdownActive} /></DetailItem>
      <DetailItem label="Momentum ranking">{rankingDetailText(position)}</DetailItem>
      <DetailItem label="Stop provenance">
        {isStopFrozen(position) ? <span className="text-app-muted text-xs">—</span> : <StopProvenanceLine position={position} currency={currency} />}
      </DetailItem>
    </dl>
    </>
  );
}

// The row's action buttons, unchanged (exit stays the user's click).
export function PositionActions({ position, onEdit, onExit, onTrail, onRecheck, onTradePlan, buttonClassName = "h-8 w-8" }) {
  const showTrail =
    position.lifecycle_state === "PROFITABLE" || position.lifecycle_state === "EXIT ZONE" ||
    position.position_state === "PROFITABLE" || position.position_state === "EXIT ZONE";
  return (
    <div className="flex items-center gap-2">
      <Button
        variant="ghost"
        size="icon"
        className={cn(buttonClassName, "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800")}
        aria-label={`Edit ${position.ticker}`}
        onClick={() => onEdit(position)}
      >
        <Edit2 className="w-4 h-4" />
      </Button>

      <Button
        variant="ghost"
        size="icon"
        title="Trade Plan"
        className={cn(buttonClassName, "text-cyan-700 dark:text-cyan-500/70 hover:text-cyan-800 dark:hover:text-cyan-400 hover:bg-cyan-500/10")}
        onClick={() => onTradePlan(position)}
      >
        <BookOpen className="w-4 h-4" />
      </Button>

      {/* ST-03 (IT-03): View Trail (renamed from Trail Stop, ST-10 Branch B) — shown for PROFITABLE/EXIT ZONE; disabled when no stop */}
      {showTrail && (
        <Button
          variant="ghost"
          size="icon"
          title={(!position.current_stop && !position.stop_price) ? "No stop is recorded for this position yet, so there is no trail to compare." : "View Trail"}
          aria-label="View Trail"
          disabled={!position.current_stop && !position.stop_price}
          className={cn(buttonClassName, "text-violet-700 dark:text-violet-400 hover:text-violet-800 dark:hover:text-violet-300 hover:bg-violet-500/10 disabled:opacity-40")}
          onClick={() => onTrail(position)}
        >
          <ArrowUpDown className="w-4 h-4" />
        </Button>
      )}

      {/* ST-01 (v6.9, BLG-FEAT-64): Recheck Compliance — on-demand SI-01 recheck */}
      <Button
        variant="ghost"
        size="icon"
        title="Recheck Compliance"
        aria-label={`Recheck compliance for ${position.ticker}`}
        data-testid="recheck-compliance-button"
        className={cn(buttonClassName, "text-amber-700 dark:text-amber-400/80 hover:text-amber-800 dark:hover:text-amber-300 hover:bg-amber-500/10")}
        onClick={() => onRecheck(position)}
      >
        <Zap className="w-4 h-4" />
      </Button>

      <Button
        variant="ghost"
        size="icon"
        className={cn(buttonClassName, "text-rose-700 dark:text-rose-400 hover:text-rose-800 dark:hover:text-rose-300 hover:bg-rose-500/10")}
        aria-label={`Exit ${position.ticker}`}
        onClick={() => onExit(position)}
      >
        <LogOut className="w-4 h-4" />
      </Button>
    </div>
  );
}
