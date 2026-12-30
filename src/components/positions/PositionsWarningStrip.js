import { useState, useEffect, useMemo, useRef } from "react";
import { useQuery } from "@tanstack/react-query";
import { useConcentrationStatus, useDrawdownStatus } from "../../hooks/usePortfolioLimitStatus";
import { apiFetch } from "../../api/base44Client";
import { AlertCircle, AlertTriangle, X, Clock } from "lucide-react";
import { formatPercent } from "../../lib/format";
import GracePeriodView from "./GracePeriodView";
import { graceRows, standInGraceRows } from "../../lib/graceView";
import { addDays, format } from "date-fns";
import { Link } from "react-router-dom";
import { createPageUrl } from "../../utils";
import { useMetricsLastSyncAt, isMetricsStale, stalenessText, formatAbsoluteTime } from "../analytics/MetricsStalenessIndicator";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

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

// ST-11 (BLG-SPEC-244, v9.22): a check that could not run says so, in its warning's
// place in the order, instead of looking like "no warning". Retry asks that source only.
function FailedCheckEntry({ kind, text, retryName, onRetry }) {
  return (
    <li data-testid={`warning-entry-${kind}-failed`} className="px-4 py-3">
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <AlertCircle className="w-4 h-4 flex-shrink-0 text-app-muted" aria-hidden="true" />
        <span className="flex-1 min-w-0 text-sm text-app-muted">{text}</span>
        <button
          type="button"
          onClick={onRetry}
          aria-label={retryName}
          className="text-xs font-medium text-app-muted hover:text-app-fg underline-offset-2 hover:underline"
        >
          Retry
        </button>
      </div>
    </li>
  );
}

/**
 * `positionsUnavailable`: GET /positions is loading or has failed, so the grace
 * entry uses the grace-period alerts instead (positions.md §Grace Period View).
 */
export default function PositionsWarningStrip({ positions, positionsUnavailable = false, graceDeepLink }) {
  const drawdownQuery = useDrawdownStatus();
  const concentrationQuery = useConcentrationStatus();
  const drawdown = drawdownQuery.data;
  const concentration = concentrationQuery.data;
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

  const graceSource = useMemo(
    () => (positionsUnavailable ? standInGraceRows(graceAlerts) : graceRows(positions, graceAlerts)),
    [positions, positionsUnavailable, graceAlerts]
  );
  const graceDays = graceSource.map((p) => p.grace_days_remaining).filter((d) => d !== null && d >= 1);
  // grace_days_remaining = 1 is the last day ("Grace ends today", Day 10 of 10),
  // so the end date is today + (days remaining − 1).
  const nextGraceEnd = graceDays.length ? addDays(new Date(), Math.min(...graceDays) - 1) : null;
  const concentrationBreaches =
    (concentration?.breaching_positions?.length || 0) + (concentration?.breaching_sectors?.length || 0);

  const entries = [];
  if (drawdownQuery.failed) {
    entries.push({
      kind: "drawdown",
      failed: true,
      text: "Couldn't check the drawdown limit.",
      retryName: "Retry drawdown check",
      onRetry: () => drawdownQuery.refetch(),
    });
  } else if (drawdown?.threshold_breached && !drawdownDismissed) {
    entries.push({
      kind: "drawdown",
      icon: <AlertTriangle className={WARNING_ICON_CLASS} aria-hidden="true" />,
      summary: `Drawdown review: ${formatPercent(drawdown.current_drawdown_pct)} against a ${formatPercent(drawdown.threshold_pct)} threshold`,
      content: <DrawdownReviewContent data={drawdown} onDismiss={() => setDrawdownDismissed(true)} />,
    });
  }
  if (concentrationQuery.failed) {
    entries.push({
      kind: "concentration",
      failed: true,
      text: "Couldn't check the concentration limits.",
      retryName: "Retry concentration check",
      onRetry: () => concentrationQuery.refetch(),
    });
  } else if (concentration?.any_breach) {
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
  // ST-10 (BLG-SPEC-236, v9.22): only real warnings, so data under 4 hours old says nothing here.
  if (lastSyncAt && isMetricsStale(lastSyncAt)) {
    entries.push({
      kind: "staleness",
      icon: <AlertTriangle className={WARNING_ICON_CLASS} aria-hidden="true" />,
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
        {entries.map((e) => (e.failed ? (
          <FailedCheckEntry key={e.kind} kind={e.kind} text={e.text} retryName={e.retryName} onRetry={e.onRetry} />
        ) : (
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
        )))}
      </ul>
    </section>
  );
}
