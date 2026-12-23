import { Fragment, useState, useEffect, useMemo, useRef } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useEarnings } from "../hooks/useEarnings";
import { useGapRisk } from "../hooks/useGapRisk";
import { isEarningsUnavailable } from "../lib/earningsDataStatus";
import EarningsUnknown from "../components/shared/EarningsUnknown";
import { useIsMobile } from "../hooks/use-mobile";
import { base44, api, apiFetch } from "../api/base44Client";
import {
  LayoutGrid,
  List,
  BookOpen,
  Plus,
  Edit2,
  LogOut,
  TrendingUp,
  TrendingDown,
  FolderOpen,
  AlertTriangle,
  X,
  ArrowUpDown,
  Zap,
  Clock,
  Check,
  ChevronDown,
  ChevronRight,
} from "lucide-react";

import DataState from "../components/ui/DataState";
import { Button } from "../components/ui/button";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import PositionCard from "../components/positions/PositionCard";
import PositionModal from "../components/positions/PositionModal";
import ExitModal from "../components/positions/ExitModal";
import DailyMonitor from "../components/monitor/DailyMonitor";
import TradeReflectionModal from "../components/trades/TradeReflectionModal";
import { formatCurrency, formatPercent, formatR, currencyForMarket } from "../lib/format";
import ComplianceRecheckModal from "../components/positions/ComplianceRecheckModal";
import TrailingStopExplainerIcon from "../components/positions/TrailingStopExplainerIcon";
import GracePeriodView, { graceRows } from "../components/positions/GracePeriodView";
import { StopProvenanceLine, StopDetailsTrigger, StopFrozenIndicator, isStopFrozen } from "../components/positions/StopProvenance";
import {
  URGENCY_TIER,
  getUrgencyTier,
  sortByUrgency,
  isInGrace,
  stopDistancePct,
  stopDistanceClass,
  formatStopDistance,
} from "../lib/positionUrgency";
import {
  DataTable,
  TableHeader,
  TableHead,
  TableBody,
  TableRow,
  TableCell,
} from "../components/ui/DataTable";
import { cn } from "../lib/utils";
import { friendlyErrorMessage } from "../lib/apiError";
import { differenceInDays, addDays, format } from "date-fns";
import { getReviewCadenceState } from "../lib/reviewCadence";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { createPageUrl } from "../utils";
import {
  useMetricsLastSyncAt,
  isMetricsStale,
  stalenessText,
  formatAbsoluteTime,
} from "../components/analytics/MetricsStalenessIndicator";
import StrategyCompliancePanel from "../components/positions/StrategyCompliancePanel";
import PaperAccountPanel from "../components/positions/PaperAccountPanel";
import AiChatWidget from "../components/AiChatWidget";
import { toast } from "sonner";
import { GRACE_PERIOD_DAYS, ATR_PERIOD_DAYS } from "../constants/strategy";
import StaleMarker, { STALE_EXPLANATION_POSITIONS } from "../components/ui/StaleMarker";
import SplitConfirmDialog, { SplitDetectedButton, splitPausedLine } from "../components/positions/SplitConfirmDialog";
import { isSplitPending } from "../lib/exitCondition";
import { nextRebalanceText, rankingDetailText } from "../lib/monthEndRanking";
import OutsideRankingMarker from "../components/positions/OutsideRankingMarker";
import OpenR from "../components/positions/OpenR";
import { FOCUS_RING } from "../lib/focusRing";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// ST-22 (BLG-FE-207, v9.12): deep-link highlight hold, then removed with no
// transition (grace-panel-position-link decision record §2.3).
const POSITION_HIGHLIGHT_MS = 2000;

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

// ---------------------------------------------------------------------------
// Grace period alerts (trade plan summary per in-grace position)
// ST-04 (BLG-FE-257, v9.17): the per-position grace detail is GracePeriodView
// (src/components/positions/GracePeriodView.js). The alert cards and their
// grace_alert_dismissed_* session keys are gone.
// ---------------------------------------------------------------------------

// ST-03 (BLG-FE-262, v9.17): the warning strip runs this query, so the alerts
// are loaded before the grace entry is opened and can activate the entry when
// GET /positions is slow or fails.
// ST-30 (BLG-BE-215, v9.20): ?all=true returns every in-grace position, not only
// those with 2 days or fewer, so GracePeriodView has the plan line for every row
// (positions.md §Grace Period View; DEV-EPIC01-ST04-01 resolved).
function useGracePeriodAlerts() {
  const { data = [], isLoading } = useQuery({
    queryKey: ["gracePeriodAlerts", "all"],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/positions/grace-period-alerts?all=true`);
      const json = await res.json();
      return json.data || [];
    },
    staleTime: 60000,
  });
  return { alerts: data, isLoading };
}

// ---------------------------------------------------------------------------
// ST-03 (IT-03) — Trail Stop modal
// ST-10 (BLG-BE-159, v9.12): read-only. The Strategy Rules & System Intent Owner
// ruled (ESC-EXEC-20261013-06, Branch B) that a user may not set or raise a stop
// manually, so the modal compares the stored stop with the ATR trail and offers no
// apply action. It never proposes a lower stop (strategy_rules.md §7.3).
// Spec: positions.md v2.18 §Trail Stop Action.
// ---------------------------------------------------------------------------

function TrailStopModal({ position, onClose }) {
  const isEligible = position?.lifecycle_state === "PROFITABLE" || position?.lifecycle_state === "EXIT ZONE";
  const hasStop = position?.current_stop != null || position?.stop_price_native != null || position?.stop_price != null;
  // ST-02 (BLG-BE-103, v8.9): fallback before trailData loads — stop_price_native matches
  // currencySymbol (native); stop_price is GBP-converted and was the wrong basis here too.
  const stopValue = position?.current_stop ?? position?.stop_price_native ?? position?.stop_price;

  const modalCurrency = currencyForMarket(position?.market);

  const { data: trailData, isLoading, isError } = useQuery({
    queryKey: ["stopTrail", position?.id],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/positions/${position.id}/stop-trail`);
      if (!res.ok) throw new Error("Trail calculation failed");
      const json = await res.json();
      return json.data || json;
    },
    enabled: !!position?.id && isEligible && hasStop,
  });

  useEffect(() => {
    const onKeyDown = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onClose]);

  const atrTrailStop = trailData?.atr_trail_stop;
  const trailDiff = trailData?.trail_difference;
  const trailR = trailData?.trail_r_terms;
  const isNegativeDiff = trailDiff != null && trailDiff < 0;
  const noRaise = trailDiff != null && trailDiff <= 0;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" role="dialog" aria-modal="true" aria-labelledby="trail-stop-modal-title">
      <div className="w-full max-w-md rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 p-6 space-y-4 mx-4">
        <div className="flex items-center justify-between">
          <div>
            {/* ST-17 (BLG-FE-218, v9.15): read-only wording per positions.md v2.22 §Trail Stop Action */}
            <h2 id="trail-stop-modal-title" className="text-lg font-semibold text-app-fg">View Trail — {position?.ticker}</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400">ATR-based stop trail calculation</p>
          </div>
          <button onClick={onClose} aria-label="Close" className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"><X className="w-5 h-5" /></button>
        </div>

        {isLoading && (
          <div className="space-y-3 animate-pulse">
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-3/4" />
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-2/3" />
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-1/2" />
          </div>
        )}

        {isError && (
          <div className="text-sm text-app-negative">Unable to load trail calculation. Please try again.</div>
        )}

        {!isLoading && !isError && trailData && (
          <dl className="space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-600 dark:text-slate-400">Current Stop</dt>
              <dd className="text-app-fg font-medium">{formatCurrency(trailData.current_stop ?? stopValue ?? 0, { currency: modalCurrency })}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600 dark:text-slate-400">ATR Trail Stop</dt>
              <dd className="text-app-fg font-medium">{formatCurrency(atrTrailStop, { currency: modalCurrency })}</dd>
            </div>
            {trailDiff != null && (
              <div className="flex justify-between">
                <dt className="text-slate-600 dark:text-slate-400">Difference vs current stop</dt>
                <dd className={cn("font-medium", isNegativeDiff ? "text-amber-700 dark:text-amber-400" : "text-app-positive")}>
                  {formatCurrency(trailDiff, { currency: modalCurrency, signed: true })}
                  {trailR != null && <span className="text-slate-600 dark:text-slate-400 ml-1">({formatR(trailR)})</span>}
                </dd>
              </div>
            )}
          </dl>
        )}

        {!isLoading && !isError && trailData && (
          <div className="space-y-2">
            <p className="text-xs text-slate-600 dark:text-slate-400">
              {/* ST-06 (BLG-BE-173, v9.15): no literal multiplier; the value is the §7.2 stop with the breakeven floor */}
              ATR trail stop = current price − (profit multiplier × {ATR_PERIOD_DAYS}-day ATR), never below your entry price. This is the strategy's stop for a profitable position.
            </p>
            {noRaise && (
              <p data-testid="trail-stop-no-raise-note" className="text-xs text-slate-600 dark:text-slate-400">
                The ATR trail stop is at or below your current stop. Stops never move down, so there is nothing to apply.
              </p>
            )}
            <p data-testid="trail-stop-readonly-note" className="text-xs text-slate-600 dark:text-slate-400">
              The system updates stops automatically when positions load and each night. This view is for reference only.
            </p>
          </div>
        )}

        <div className="flex justify-end pt-2">
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  );
}

const LIFECYCLE_BADGE_COLOURS = {
  GRACE: "bg-blue-600",
  PROFITABLE: "bg-green-700",
  LOSING: "bg-red-600",
  "EXIT ZONE": "bg-violet-600",
  UNKNOWN: "bg-gray-500",
};

// ST-03 (BLG-FE-262, v9.17): expanded content of the warning strip's drawdown
// entry, unchanged apart from role="alert" (removed). Dismiss hides the entry.
function DrawdownReviewContent({ data, onDismiss }) {
  const stateColours = {
    GRACE: "bg-blue-600",
    PROFITABLE: "bg-green-700",
    LOSING: "bg-red-600",
    "EXIT ZONE": "bg-violet-600",
    UNKNOWN: "bg-gray-500",
  };

  const statesByCount = Object.entries(data.positions_by_state || {}).filter(([, count]) => count > 0);

  return (
    <div className="rounded-lg bg-amber-50 border border-amber-300 p-4">
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2">
          <AlertTriangle className="w-5 h-5 text-amber-700 flex-shrink-0" aria-hidden="true" />
          <span className="font-semibold text-amber-900">Portfolio Drawdown Review</span>
        </div>
        <button
          onClick={onDismiss}
          aria-label="Dismiss drawdown review prompt"
          className="text-amber-700 hover:text-amber-900 transition-colors flex-shrink-0"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
      <div className="mt-3 grid grid-cols-2 sm:grid-cols-4 gap-3">
        {[
          { label: "Current Drawdown", value: formatPercent(data.current_drawdown_pct), amber: true },
          { label: "Threshold", value: formatPercent(data.threshold_pct) },
          { label: "Portfolio Heat", value: formatPercent(data.portfolio_heat_pct) },
          { label: "Regime", value: data.regime_status || "—" },
        ].map(({ label, value, amber }) => (
          <div key={label} className="bg-amber-100/60 rounded p-2">
            <p className="text-amber-700 text-xs font-medium">{label}</p>
            <p className={`text-sm font-bold mt-0.5 ${amber ? "text-amber-700" : "text-amber-900"}`}>{value}</p>
          </div>
        ))}
      </div>
      {statesByCount.length > 0 && (
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className="text-xs text-amber-700 font-medium">Positions by state:</span>
          {statesByCount.map(([state, count]) => (
            <span
              key={state}
              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs text-white font-medium ${stateColours[state] || "bg-gray-500"}`}
            >
              {state} <span className="opacity-80">{count}</span>
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

// ST-03 (BLG-FE-262, v9.17): expanded content of the warning strip's
// concentration entry, unchanged apart from role="alert" (removed).
function ConcentrationLimitsContent({ data }) {
  const { breaching_positions = [], breaching_sectors = [] } = data;

  return (
    <div className="rounded-lg bg-amber-50 border border-amber-300 p-4">
      <div className="flex items-center gap-2">
        <AlertTriangle className="w-5 h-5 text-amber-700 flex-shrink-0" aria-hidden="true" />
        <span className="font-semibold text-amber-900">Concentration Limits</span>
      </div>
      {breaching_positions.length > 0 && (
        <div className="mt-3">
          <p className="text-xs text-amber-700 font-medium mb-1.5">
            Positions exceeding limit ({data.position_threshold_pct}% of portfolio heat):
          </p>
          <ul className="space-y-1">
            {breaching_positions.map((p) => (
              <li key={p.ticker} className="text-sm text-amber-900">
                <span className="font-semibold">{p.ticker}</span>
                {" — "}{formatPercent(p.heat_pct)} of heat{" "}
                <span className="text-amber-700 text-xs">(limit: {p.limit_pct}%)</span>
              </li>
            ))}
          </ul>
        </div>
      )}
      {breaching_sectors.length > 0 && (
        <div className="mt-3">
          <p className="text-xs text-amber-700 font-medium mb-1.5">
            Sectors exceeding limit ({data.sector_threshold_pct}% concentration):
          </p>
          <ul className="space-y-1">
            {breaching_sectors.map((s) => (
              <li key={s.sector} className="text-sm text-amber-900">
                <span className="font-semibold">{s.sector}</span>
                {" — "}{formatPercent(s.concentration_pct)}{" "}
                <span className="text-amber-700 text-xs">(limit: {s.limit_pct}%)</span>
              </li>
            ))}
          </ul>
        </div>
      )}
      <Link
        to={createPageUrl("Settings")}
        className="mt-3 inline-block text-xs text-amber-700 underline hover:text-amber-900"
        aria-label="Review portfolio concentration limit settings"
      >
        Review Settings
      </Link>
    </div>
  );
}

// ---------------------------------------------------------------------------
// ST-03 (BLG-FE-262, v9.17) — Warning strip
// One strip replaces the four banners above the view content (positions.md
// §Warning Strip; design record positions-decision-first §6). One entry per
// active warning in fixed order, each a summary line with Show/Hide details.
// Summaries read each warning's existing query: no new API call. Display-only (§13).
// ---------------------------------------------------------------------------

const WARNING_ICON_CLASS = "w-4 h-4 flex-shrink-0 text-amber-600 dark:text-amber-400";

function WarningEntry({ kind, icon, summary, open, onToggle, entryRef, children }) {
  const detailId = `warning-detail-${kind}`;
  return (
    <li ref={entryRef} data-testid={`warning-entry-${kind}`} className="px-4 py-3">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        {icon}
        <span className="flex-1 min-w-0 text-sm text-app-fg" data-testid="warning-summary">{summary}</span>
        <button
          type="button"
          onClick={() => onToggle(kind)}
          aria-expanded={open}
          aria-controls={open ? detailId : undefined}
          className="text-xs font-medium text-app-muted hover:text-app-fg underline-offset-2 hover:underline"
        >
          {open ? "Hide details" : "Show details"}
        </button>
      </div>
      {open && (
        <div id={detailId} className="mt-3">
          {children}
        </div>
      )}
    </li>
  );
}

function plural(n, one, many) {
  return `${n} ${n === 1 ? one : many}`;
}

function PositionsWarningStrip({ positions, graceDeepLink }) {
  const { data: drawdown } = useQuery({
    queryKey: ["drawdown-status"],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/portfolio/drawdown-status`);
      const json = await res.json();
      return json?.data || {};
    },
    staleTime: 2 * 60 * 1000,
  });
  const { data: concentration } = useQuery({
    queryKey: ["concentration-status"],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/portfolio/concentration-status`);
      const json = await res.json();
      return json?.data || {};
    },
    staleTime: 2 * 60 * 1000,
  });
  const lastSyncAt = useMetricsLastSyncAt();
  const { alerts: graceAlerts } = useGracePeriodAlerts();

  // Session-only, as DrawdownReviewPrompt's dismiss was.
  const [drawdownDismissed, setDrawdownDismissed] = useState(false);
  const [openKinds, setOpenKinds] = useState(() => new Set(graceDeepLink ? ["grace"] : []));
  const toggle = (kind) =>
    setOpenKinds((prev) => {
      const next = new Set(prev);
      if (next.has(kind)) next.delete(kind);
      else next.add(kind);
      return next;
    });

  // ST-04 (BLG-FE-257): the grace rows are the in-grace positions joined to the
  // grace-period alerts; when GET /positions has none (loading or failed), the
  // alerts alone supply them.
  const graceSource = useMemo(() => graceRows(positions, graceAlerts), [positions, graceAlerts]);
  // A row at 0 days has already ended ("Grace period has ended"), so it does not
  // set the next end date.
  const graceDays = graceSource.map((p) => p.grace_days_remaining).filter((d) => d !== null && d !== undefined && d >= 1);
  // grace_days_remaining = 1 is the last day ("Grace ends today", Day 10 of 10),
  // so the end date is today + (days remaining − 1).
  const nextGraceEnd = graceDays.length ? addDays(new Date(), Math.min(...graceDays) - 1) : null;
  const concentrationBreaches =
    (concentration?.breaching_positions?.length || 0) + (concentration?.breaching_sectors?.length || 0);

  const entries = [];
  if (drawdown?.threshold_breached && !drawdownDismissed) {
    entries.push({
      kind: "drawdown",
      icon: <AlertTriangle className={WARNING_ICON_CLASS} aria-hidden="true" />,
      summary: `Drawdown review: ${formatPercent(drawdown.current_drawdown_pct)} against a ${formatPercent(drawdown.threshold_pct)} threshold`,
      content: <DrawdownReviewContent data={drawdown} onDismiss={() => setDrawdownDismissed(true)} />,
    });
  }
  if (concentration?.any_breach) {
    entries.push({
      kind: "concentration",
      icon: <AlertTriangle className={WARNING_ICON_CLASS} aria-hidden="true" />,
      summary: concentrationBreaches > 0
        ? `Concentration limit exceeded: ${plural(concentrationBreaches, "breach", "breaches")}`
        : "Concentration limit exceeded",
      content: <ConcentrationLimitsContent data={concentration} />,
    });
  }
  if (graceSource.length > 0) {
    entries.push({
      kind: "grace",
      icon: <Clock className={WARNING_ICON_CLASS} aria-hidden="true" />,
      summary: `${plural(graceSource.length, "position", "positions")} in grace${nextGraceEnd ? ` · next ends ${format(nextGraceEnd, "dd MMM")}` : ""}`,
      content: <GracePeriodView rows={graceSource} />,
    });
  }
  if (lastSyncAt) {
    const stale = isMetricsStale(lastSyncAt);
    entries.push({
      kind: "staleness",
      icon: stale
        ? <AlertTriangle className={WARNING_ICON_CLASS} aria-hidden="true" />
        : <Clock className="w-4 h-4 flex-shrink-0 text-app-muted" aria-hidden="true" />,
      summary: <span title={formatAbsoluteTime(lastSyncAt)}>{stalenessText(lastSyncAt)}</span>,
      content: <p className="text-sm text-app-muted">{formatAbsoluteTime(lastSyncAt)}</p>,
    });
  }

  // ?grace=open opens the grace entry and brings it into view (instant).
  // It scrolls once per arrival, not again when a refetch changes the entries.
  const graceRef = useRef(null);
  const graceScrolledRef = useRef(false);
  const graceActive = graceSource.length > 0;
  useEffect(() => {
    if (graceDeepLink) setOpenKinds((prev) => (prev.has("grace") ? prev : new Set(prev).add("grace")));
    else graceScrolledRef.current = false;
  }, [graceDeepLink]);
  useEffect(() => {
    if (graceDeepLink && graceActive && !graceScrolledRef.current && graceRef.current) {
      graceRef.current.scrollIntoView({ block: "start", behavior: "auto" });
      graceScrolledRef.current = true;
    }
  }, [graceDeepLink, graceActive]);

  if (entries.length === 0) return null;

  return (
    <section
      role="region"
      aria-label="Warnings"
      data-testid="positions-warning-strip"
      className="bg-app-raised border border-app-line rounded-xl"
    >
      <ul className="divide-y divide-app-line">
        {entries.map((e) => (
          <WarningEntry
            key={e.kind}
            kind={e.kind}
            icon={e.icon}
            summary={e.summary}
            open={openKinds.has(e.kind)}
            onToggle={toggle}
            entryRef={e.kind === "grace" ? graceRef : undefined}
          >
            {e.content}
          </WarningEntry>
        ))}
      </ul>
    </section>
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

function ActionNeeded({ position, onConfirmSplit }) {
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

function StopDistance({ position }) {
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
function StopValue({ position, currency }) {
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

function PriceValue({ position, currency }) {
  const displayCurrentPrice = position.current_price_native || position.current_price;
  return (
    <>
      {formatCurrency(displayCurrentPrice || null, { currency })}
      {position.price_is_stale === true && <StaleMarker explanation={STALE_EXPLANATION_POSITIONS} />}
    </>
  );
}

function PnlPercent({ position }) {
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

function MarketPill({ market }) {
  return (
    <span className="text-xs px-2 py-0.5 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700">
      {market}
    </span>
  );
}

function DetailItem({ label, children }) {
  return (
    <div className="min-w-0">
      <dt className="text-xs text-app-muted">{label}</dt>
      <dd className="mt-0.5 text-sm text-app-fg">{children}</dd>
    </div>
  );
}

// The expanded row's label/value grid (design record §3.2): every field the
// default columns leave out, 2 columns below lg and 4 at lg.
function PositionDetailGrid({ position, currency, drawdownActive }) {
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
function PositionActions({ position, onEdit, onExit, onTrail, onRecheck, onTradePlan, buttonClassName = "h-8 w-8" }) {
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

function ExpandChevron({ position, expanded, onToggle }) {
  return (
    <button
      type="button"
      onClick={() => onToggle(String(position.id))}
      aria-expanded={expanded}
      aria-controls={`position-detail-${position.id}`}
      aria-label={`Show details for ${position.ticker}`}
      data-testid="position-expand"
      className="inline-flex items-center justify-center h-8 w-8 rounded-lg text-app-muted hover:text-app-fg hover:bg-slate-100 dark:hover:bg-slate-800"
    >
      {expanded ? <ChevronDown className="w-4 h-4" aria-hidden="true" /> : <ChevronRight className="w-4 h-4" aria-hidden="true" />}
    </button>
  );
}

// ST-02 (BLG-FE-261, v9.17): the Table view below md (< 768 px) renders one
// decision card per position instead of the table, in the same urgency order
// and with the same leading fields (positions.md §Responsive Behavior; design
// record §4). Details opens the expanded row's grid (2 columns); the row's
// action buttons sit in the card footer, always visible, 44 × 44 px minimum.
function PositionDecisionCard({ position, expanded, highlighted, onToggle, drawdownActive, actionProps }) {
  const currency = currencyForMarket(position.market);
  const detailId = `position-detail-${position.id}`;
  return (
    <li
      data-position-id={position.id}
      data-testid="position-decision-card"
      data-highlighted={highlighted ? "true" : undefined}
      className={cn(
        "min-w-0 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900/50",
        highlighted && "ring-2 ring-cyan-500"
      )}
    >
      <div className="p-4 space-y-3">
        <div className="flex items-start justify-between gap-3">
          <div className="min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-semibold text-slate-900 dark:text-white">{position.ticker}</span>
              <MarketPill market={position.market} />
            </div>
            <OutsideRankingMarker position={position} />
          </div>
          <ActionNeeded position={position} onConfirmSplit={actionProps?.onConfirmSplit} />
        </div>

        <dl className="grid grid-cols-3 gap-3">
          <DetailItem label="Price">
            <span className="text-slate-700 dark:text-slate-300">
              <PriceValue position={position} currency={currency} />
            </span>
          </DetailItem>
          <DetailItem label="Stop">
            <span className="text-app-negative font-medium">
              <StopValue position={position} currency={currency} />
            </span>
          </DetailItem>
          <DetailItem label="To stop">
            <StopDistance position={position} />
          </DetailItem>
        </dl>

        <div className="flex items-center justify-between gap-3">
          <div className="flex flex-wrap items-baseline gap-x-4 gap-y-1">
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs text-app-muted">P&amp;L</span>
              <PnlPercent position={position} />
            </div>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs text-app-muted">Open R</span>
              <OpenR position={position} />
            </div>
          </div>
          <button
            type="button"
            onClick={() => onToggle(String(position.id))}
            aria-expanded={expanded}
            aria-controls={detailId}
            aria-label={`Show details for ${position.ticker}`}
            data-testid="position-card-details"
            className="inline-flex items-center gap-1 min-h-[44px] px-3 rounded-lg text-sm text-app-muted hover:text-app-fg hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            {expanded ? <ChevronDown className="w-4 h-4" aria-hidden="true" /> : <ChevronRight className="w-4 h-4" aria-hidden="true" />}
            Details
          </button>
        </div>
      </div>

      {/* Details: the expanded row's grid, 2 columns; no animation (design record §3.2, §4) */}
      {expanded && (
        <div
          id={detailId}
          data-testid="position-detail"
          data-detail-for={position.ticker}
          className="border-t border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-800/20 px-4 py-3"
        >
          <PositionDetailGrid position={position} currency={currency} drawdownActive={drawdownActive} />
        </div>
      )}

      <div className="border-t border-slate-200 dark:border-slate-800 px-2 py-1" data-testid="position-card-actions">
        <PositionActions position={position} buttonClassName="h-11 w-11" {...actionProps} />
      </div>
    </li>
  );
}

// ST-05 (BLG-FE-222, v9.15): the ?exit= and ?position= deep links use the
// same open-position test.
const isOpenPosition = (p) => p.status === "open";

export default function Positions() {
  const [viewMode, setViewMode] = useState("grid");
  const [editingPosition, setEditingPosition] = useState(null);
  const [exitingPosition, setExitingPosition] = useState(null);
  // ST-27 (BLG-BE-223, v9.18): the position whose detected split is being confirmed.
  const [splitConfirmPosition, setSplitConfirmPosition] = useState(null);
  const splitTriggerRef = useRef(null);
  const openSplitConfirm = (position, trigger) => {
    splitTriggerRef.current = trigger || null;
    setSplitConfirmPosition(position);
  };
  const [reflectionTrade, setReflectionTrade] = useState(null);
  const [trailStopPosition, setTrailStopPosition] = useState(null);
  const [recheckingPosition, setRecheckingPosition] = useState(null);
  // ST-02 (BLG-FE-261, v9.17): below md the Table view renders decision cards.
  const isNarrow = useIsMobile();

  const navigate = useNavigate();
  const location = useLocation();
  const queryClient = useQueryClient();

  // ST-15 (v7.0, BLG-FEAT-68): shares the queryKey with DrawdownReviewPrompt's
  // own useQuery — react-query dedupes identical keys, no extra network cost.
  const { data: drawdownStatus } = useQuery({
    queryKey: ["drawdown-status"],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/portfolio/drawdown-status`);
      const json = await res.json();
      return json?.data || {};
    },
    staleTime: 2 * 60 * 1000,
  });
  const drawdownActive = drawdownStatus?.threshold_breached === true;

  const { data: positions, isLoading, isError, refetch } = useQuery({
    queryKey: ["positions"],
    queryFn: async () => {
      const result = await base44.entities.Position.list("-entry_date");
      console.log("Positions query result:", result);
      return result;
    },
  });

  // ST-08 (BLG-FE-198, v9.10): /#/Positions?exit={id} opens the exit dialog for
  // that open position, then drops the parameter. Unknown or not-open ids are ignored.
  useEffect(() => {
    const exitId = new URLSearchParams(location.search).get("exit");
    if (!exitId || !Array.isArray(positions)) return;
    const target = positions.find((p) => String(p.id) === exitId && isOpenPosition(p));
    if (target) setExitingPosition(target);
    navigate(location.pathname, { replace: true });
  }, [location.search, location.pathname, positions, navigate]);

  // ST-22 (BLG-FE-207, v9.12): /#/Positions?position={id} brings that open
  // position into view in the current Table or Grid view, highlights it for
  // POSITION_HIGHLIGHT_MS, then drops the parameter (positions.md §Position
  // Deep Link). An id that is not in the list is ignored. Navigation only (§13).
  const [highlightedPositionId, setHighlightedPositionId] = useState(null);
  // ST-01 (BLG-FE-260, v9.17): expanded rows; several may be open; not persisted.
  const [expandedIds, setExpandedIds] = useState(() => new Set());
  const toggleExpanded = (id) =>
    setExpandedIds((prev) => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id);
      else next.add(id);
      return next;
    });
  useEffect(() => {
    const positionId = new URLSearchParams(location.search).get("position");
    if (!positionId || !Array.isArray(positions)) return;
    const target = positions.find((p) => String(p.id) === positionId && isOpenPosition(p));
    if (target) {
      setHighlightedPositionId(String(target.id));
      // ST-01 (BLG-FE-260, v9.17): the deep link also opens that row's details.
      setExpandedIds((prev) => new Set(prev).add(String(target.id)));
    }
    navigate(location.pathname, { replace: true });
  }, [location.search, location.pathname, positions, navigate]);

  // ST-32 (BLG-BE-231, v9.19): /#/Positions?split={id} (positions.md §Split Deep
  // Link). An open position with a pending split opens its SplitConfirmDialog; on
  // close, focus returns to the row's "Split detected — confirm adjustment" button.
  // A split already confirmed acts as ?position= (row highlighted and expanded).
  // Unknown or closed: ignored. The parameter is then dropped (replace navigation).
  useEffect(() => {
    const splitId = new URLSearchParams(location.search).get("split");
    if (!splitId || !Array.isArray(positions)) return;
    const target = positions.find((p) => String(p.id) === splitId && isOpenPosition(p));
    if (target && isSplitPending(target)) {
      const row = document.querySelector(`[data-position-id="${CSS.escape(String(target.id))}"]`);
      const trigger = row?.querySelector(`[data-testid="split-detected-${CSS.escape(target.ticker)}"]`);
      openSplitConfirm(target, trigger);
    } else if (target) {
      setHighlightedPositionId(String(target.id));
      setExpandedIds((prev) => new Set(prev).add(String(target.id)));
    }
    navigate(location.pathname, { replace: true });
    // openSplitConfirm only sets state and a ref; it is not a dependency.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [location.search, location.pathname, positions, navigate]);

  useEffect(() => {
    if (!highlightedPositionId) return undefined;
    const selector = `[data-position-id="${CSS.escape(highlightedPositionId)}"]`;
    const reduceMotion = window.matchMedia?.("(prefers-reduced-motion: reduce)").matches;
    const scrollToTarget = () => {
      const el = document.querySelector(selector);
      if (el) el.scrollIntoView({ block: "center", behavior: reduceMotion ? "auto" : "smooth" });
    };
    scrollToTarget();
    // ST-32 (BLG-QA-231, v9.20): one scroll at highlight time could end off target
    // when the layout above the card changed afterwards (rows expanding, data
    // arriving, the card remounting), leaving the highlighted card out of view.
    // While the highlight lasts, re-query the card on each layout change and bring
    // it back if it has left the viewport. Any user scroll input ends this, so
    // the page never pulls the user back after they scroll away (code review).
    let observer;
    const USER_SCROLL_EVENTS = ["wheel", "touchstart", "keydown"];
    const stopFollowing = () => {
      observer?.disconnect();
      USER_SCROLL_EVENTS.forEach((type) => window.removeEventListener(type, stopFollowing));
    };
    if (typeof ResizeObserver === "function") {
      observer = new ResizeObserver(() => {
        const el = document.querySelector(selector);
        if (!el) return;
        const rect = el.getBoundingClientRect();
        if (rect.bottom <= 0 || rect.top >= window.innerHeight) scrollToTarget();
      });
      observer.observe(document.body);
      USER_SCROLL_EVENTS.forEach((type) => window.addEventListener(type, stopFollowing, { passive: true }));
    }
    const timer = setTimeout(() => setHighlightedPositionId(null), POSITION_HIGHLIGHT_MS);
    return () => {
      clearTimeout(timer);
      stopFollowing();
    };
  }, [highlightedPositionId]);

  // FIXED: Exit mutation now accepts exitData directly from ExitModal
  const exitMutation = useMutation({
    mutationFn: (exitData) => {
      // exitData contains:
      // { position_id, shares, exit_price, exit_date, exit_reason, fx_rate }
      console.log("Exit mutation received:", exitData);

      // Pass the entire exitData object - base44Client handles it
      return base44.entities.Position.exit(exitData);
    },
    onSuccess: async (data) => {
      console.log("Exit successful:", data);

      // Aggressive cache invalidation
      queryClient.invalidateQueries({ queryKey: ["positions"] });
      queryClient.invalidateQueries({ queryKey: ["portfolio"] });
      // ST-30 (v9.20): the grace view lists every in-grace position (?all=true), so
      // refresh its alerts when a position closes or a plan links (code review).
      queryClient.invalidateQueries({ queryKey: ["gracePeriodAlerts"] });
      // Bug fix (same class as TradeEntry.js's add-position handler, found in the
      // same pass): "portfolio" is this file's own key, but Layout.js's global
      // "Manage Cash" trigger and Dashboard.js both key their cash-balance query
      // "portfolioApi" -- exiting a position (which credits cash back) never
      // refreshed those displays without a full page reload.
      queryClient.invalidateQueries({ queryKey: ["portfolioApi"] });
      queryClient.invalidateQueries({ queryKey: ["trades"] });

      // Optional refetch
      queryClient.refetchQueries({ queryKey: ["positions", "open"] });
      queryClient.refetchQueries({ queryKey: ["portfolio"] });
      queryClient.refetchQueries({ queryKey: ["portfolioApi"] });

      setExitingPosition(null);

      // Trigger reflection modal: fetch the most recent trade to get trade ID and backend data
      try {
        const tradesResult = await api.trades.list();
        const trades = tradesResult?.trades || [];
        if (trades.length > 0) {
          setReflectionTrade(trades[0]);
        }
      } catch (e) {
        // Non-critical — skip reflection modal if trade fetch fails
      }
    },
    // ST-21 (BLG-BE-228, v9.19): the ExitModal shows a failed exit inline
    // (handleExit returns the promise), so there is no alert here.
    onError: (error) => {
      console.error("Exit failed:", error);
      // The exit may have been recorded (a lost response): show the current state.
      queryClient.invalidateQueries({ queryKey: ["positions"] });
      queryClient.invalidateQueries({ queryKey: ["portfolio"] });
      queryClient.invalidateQueries({ queryKey: ["gracePeriodAlerts"] });
    },
  });

  // ✅ FIXED: Updated handleSave to only update notes and tags
  const handleSave = async (position) => {
    try {
      await base44.entities.Position.updateNote(
        position.id,
        position.entry_note || ""
      );

      await base44.entities.Position.updateTags(position.id, position.tags || []);

      queryClient.invalidateQueries({ queryKey: ["positions"] });
      setEditingPosition(null);
    } catch (error) {
      console.error("Failed to save position:", error);
      alert(`Failed to save changes: ${friendlyErrorMessage(error)}`);
    }
  };

  // FIXED: handleExit passes exitData through to mutation
  // ST-03 (BLG-FE-232, v9.21): a failed guard rejects, so ExitModal shows it in
  // its inline error instead of a browser alert. Nothing was sent, so the error
  // has the 4xx shape and reads "Nothing was changed for this position."
  const handleExit = async (exitData) => {
    console.log("handleExit called with:", exitData);

    let invalid = null;
    if (!exitData.position_id) invalid = "Invalid position data";
    else if (!(exitData.shares > 0)) invalid = "Invalid number of shares";
    else if (!(exitData.exit_price > 0)) invalid = "Invalid exit price";
    if (invalid) throw Object.assign(new Error(invalid), { status: 400, data: { detail: invalid } });

    // ST-21 (BLG-BE-228, v9.19): return the promise, so ExitModal disables its
    // button ("Exiting…") while the request runs. With mutate() the button
    // stayed live and a second click recorded the INTC exit twice.
    return exitMutation.mutateAsync(exitData);
  };

  const allPositions = positions || [];
  // ST-01 (BLG-FE-260, v9.17): the Table and Grid views follow the urgency order
  // (src/lib/positionUrgency.js). A deep link does not change it.
  // The Daily Position Monitor keeps the API order (newest entry first); it is not
  // part of the decision-first table.
  const openPositionsByEntry = useMemo(() => allPositions.filter((p) => p.status === "open"), [positions]); // eslint-disable-line react-hooks/exhaustive-deps
  const openPositions = useMemo(() => sortByUrgency(openPositionsByEntry), [positions]); // eslint-disable-line react-hooks/exhaustive-deps
  const nextRebalance = nextRebalanceText(openPositions);
  const openTradePlan = (position) =>
    navigate(`/TradePlan?position_id=${position.id}&ticker=${position.ticker}&market=${position.market}`);

  return (
    <div className="space-y-6">
      <PageHeader
        title={PAGE_LABELS.Positions}
        description={
          <>
            {`${openPositions.length} active position${openPositions.length !== 1 ? "s" : ""}`}
            {nextRebalance && (
              <>
                {" · "}
                <span data-testid="next-rebalance-date">{nextRebalance}</span>
              </>
            )}
          </>
        }
        actions={
          // ST-12 follow-up (v9.15): wraps at phone width now that the header
          // also carries the Daily Monitor button.
          <div className="flex flex-wrap items-center justify-end gap-3">
            <div className="flex items-center rounded-xl bg-app-raised border border-app-line p-1">
              <Button
                aria-label="Grid view"
                aria-pressed={viewMode === "grid"}
                variant="ghost"
                size="sm"
                onClick={() => setViewMode("grid")}
                className={cn(
                  "h-8 w-8 p-0 rounded-lg border",
                  FOCUS_RING,
                  viewMode === "grid"
                    ? "bg-secondary text-secondary-foreground border-primary"
                    : "border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                )}
              >
                <LayoutGrid className="w-4 h-4" />
              </Button>

              <Button
                aria-label="Table view"
                aria-pressed={viewMode === "table"}
                variant="ghost"
                size="sm"
                onClick={() => setViewMode("table")}
                className={cn(
                  "h-8 w-8 p-0 rounded-lg border",
                  FOCUS_RING,
                  viewMode === "table"
                    ? "bg-secondary text-secondary-foreground border-primary"
                    : "border-transparent text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                )}
              >
                <List className="w-4 h-4" />
              </Button>
            </div>

            {/* journal.md §5 (ST-05, BLG-FE-258, v9.17): the journal view moved
                to the Journal page's Position notes section. */}
            <Link
              to="/Journal?section=notes"
              data-testid="positions-notes-link"
              className="text-sm font-medium text-cyan-700 hover:text-cyan-900 dark:text-cyan-400 dark:hover:text-cyan-300 transition-colors"
            >
              Position notes
            </Link>

            {/* ST-12 (BLG-FE-247, v9.15): Daily Position Monitor entry point,
                moved here from the removed legacy Dashboard (ESC-EXEC-20261104-05 (a)). */}
            <DailyMonitor positions={openPositionsByEntry} isLoading={isLoading} />

            <Link to={createPageUrl("TradeEntry")}>
              <Button>
                <Plus className="w-4 h-4 mr-2" />
                New Position
              </Button>
            </Link>
          </div>
        }
      />

      {/* ST-03 (BLG-FE-262, v9.17): one warning strip replaces the metrics
          staleness indicator, drawdown review prompt, concentration limits
          warning and grace period alert zone. */}
      <PositionsWarningStrip
        positions={openPositionsByEntry}
        graceDeepLink={new URLSearchParams(location.search).get("grace") === "open"}
      />

      {/* ST-12 (BLG-FE-02): DataState standardised loading/empty/error — Table/Grid views */}
      <DataState
        loading={isLoading}
        error={isError}
        onRetry={refetch}
        className="min-h-[300px]"
        empty={!isLoading && !isError && openPositions.length === 0}
        emptyIcon={<FolderOpen className="w-10 h-10 text-app-muted" />}
        emptyHeading="No open positions"
        emptyBody="Enter a trade to see your positions here."
        emptyAction={
          <Link to={createPageUrl("TradeEntry")}>
            <Button>
              <Plus className="w-4 h-4 mr-2" />
              Enter First Position
            </Button>
          </Link>
        }
      >
        {viewMode === "grid" ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {openPositions.map((position) => (
            <PositionCard
              key={position.id}
              position={position}
              onEdit={setEditingPosition}
              onExit={setExitingPosition}
              onRecheck={setRecheckingPosition}
              onConfirmSplit={openSplitConfirm}
              drawdownActive={drawdownActive}
              highlighted={highlightedPositionId === String(position.id)}
            />
          ))}
        </div>
      ) : (
        <div className="space-y-2">
          {/* ST-01 (BLG-FE-260, v9.17): the order is the urgency order; headers are not sortable */}
          <p data-testid="urgency-caption" className="text-xs text-app-muted">
            Sorted by what needs attention first
          </p>
          {isNarrow ? (
          <ul className="space-y-3" data-testid="position-decision-cards">
            {openPositions.map((position) => {
              const id = String(position.id);
              return (
                <PositionDecisionCard
                  key={position.id}
                  position={position}
                  expanded={expandedIds.has(id)}
                  highlighted={highlightedPositionId === id}
                  onToggle={toggleExpanded}
                  drawdownActive={drawdownActive}
                  actionProps={{
                    onEdit: setEditingPosition,
                    onExit: setExitingPosition,
                    onTrail: setTrailStopPosition,
                    onRecheck: setRecheckingPosition,
                    onTradePlan: openTradePlan,
                    onConfirmSplit: openSplitConfirm,
                  }}
                />
              );
            })}
          </ul>
          ) : (
          // Narrower cells than the shared table's: nine columns fit a 1280px page.
          <DataTable className="[&_th]:px-4 [&_td]:px-4">
            <TableHeader>
              <TableHead className="w-12 px-3"><span className="sr-only">Details</span></TableHead>
              <TableHead>Ticker</TableHead>
              <TableHead>Price</TableHead>
              <TableHead title="Current trailing stop (computed)">
                <span className="inline-flex items-center gap-1">
                  Stop
                  <TrailingStopExplainerIcon />
                </span>
              </TableHead>
              <TableHead title="Distance from the price to the trailing stop, in R and %">To stop</TableHead>
              <TableHead className="text-right">P&amp;L %</TableHead>
              <TableHead className="text-right" title="Profit or loss since entry as a multiple of the initial risk (entry to initial stop)">Open R</TableHead>
              <TableHead>Action needed</TableHead>
              <TableHead>Actions</TableHead>
            </TableHeader>

            <TableBody>
              {openPositions.map((position) => {
                // ST-06 (BLG-FE-182): all cells below format via src/lib/format.js
                const currency = currencyForMarket(position.market);
                const id = String(position.id);
                const expanded = expandedIds.has(id);
                const highlighted = highlightedPositionId === id;

                return (
                  <Fragment key={position.id}>
                    <TableRow
                      data-position-id={position.id}
                      data-testid="position-row"
                      data-highlighted={highlighted ? "true" : undefined}
                      className={highlighted ? "ring-2 ring-cyan-500" : undefined}
                    >
                      <TableCell className="w-12 px-3">
                        <ExpandChevron position={position} expanded={expanded} onToggle={toggleExpanded} />
                      </TableCell>

                      <TableCell>
                        <div className="flex items-center gap-2">
                          <span className="font-semibold text-slate-900 dark:text-white">
                            {position.ticker}
                          </span>
                          <MarketPill market={position.market} />
                        </div>
                        <OutsideRankingMarker position={position} />
                      </TableCell>

                      <TableCell className="text-slate-700 dark:text-slate-300">
                        <PriceValue position={position} currency={currency} />
                      </TableCell>

                      <TableCell className="text-app-negative font-medium">
                        <StopValue position={position} currency={currency} />
                      </TableCell>

                      <TableCell>
                        <StopDistance position={position} />
                      </TableCell>

                      <TableCell className="text-right">
                        <PnlPercent position={position} />
                      </TableCell>

                      <TableCell className="text-right">
                        <OpenR position={position} />
                      </TableCell>

                      <TableCell>
                        <ActionNeeded position={position} onConfirmSplit={openSplitConfirm} />
                      </TableCell>

                      <TableCell>
                        <PositionActions
                          position={position}
                          onEdit={setEditingPosition}
                          onExit={setExitingPosition}
                          onTrail={setTrailStopPosition}
                          onRecheck={setRecheckingPosition}
                          onTradePlan={openTradePlan}
                        />
                      </TableCell>
                    </TableRow>
                    {/* Expanded row: no animation (design record §3.2) */}
                    {expanded && (
                      <tr
                        id={`position-detail-${position.id}`}
                        data-testid="position-detail"
                        data-detail-for={position.ticker}
                        className="bg-slate-50/60 dark:bg-slate-800/20"
                      >
                        <td colSpan={9} className="px-6 py-4">
                          <PositionDetailGrid position={position} currency={currency} drawdownActive={drawdownActive} />
                        </td>
                      </tr>
                    )}
                  </Fragment>
                );
              })}
            </TableBody>
          </DataTable>
          )}
        </div>
      )}
      </DataState>

      {/* ST-01 (BLG-FEAT-11): Strategy Compliance Panel — Table View only; display-only §13.3 */}
      {viewMode === "table" && openPositions.length > 0 && (
        <StrategyCompliancePanel />
      )}

      {/* ST-03 (IT-06): Paper Account Panel — Table View only; §13 display-only */}
      {viewMode === "table" && <PaperAccountPanel />}

      <PositionModal
        position={editingPosition}
        open={!!editingPosition}
        onClose={() => setEditingPosition(null)}
        onSave={handleSave}
      />

      <SplitConfirmDialog
        position={splitConfirmPosition}
        open={!!splitConfirmPosition}
        onClose={() => setSplitConfirmPosition(null)}
        returnFocusTo={splitTriggerRef.current}
      />

      <ExitModal
        position={exitingPosition}
        open={!!exitingPosition}
        onClose={() => setExitingPosition(null)}
        onConfirm={handleExit}
      />

      <TradeReflectionModal
        trade={reflectionTrade}
        open={!!reflectionTrade}
        onClose={() => setReflectionTrade(null)}
      />

      {/* ST-03 (IT-03): Trail Stop modal */}
      {trailStopPosition && (
        <TrailStopModal
          position={trailStopPosition}
          onClose={() => setTrailStopPosition(null)}
        />
      )}

      {/* ST-01 (v6.9, BLG-FEAT-64): Compliance Recheck modal */}
      <ComplianceRecheckModal
        position={recheckingPosition}
        open={!!recheckingPosition}
        onClose={() => setRecheckingPosition(null)}
      />

      {/* ST-09 (EPIC-02, v6.2): Ask the AI (named AI Trade Advisor until v9.19 ST-03) — fixed floating widget, display-only advisory */}
      <AiChatWidget />
    </div>
  );
}
