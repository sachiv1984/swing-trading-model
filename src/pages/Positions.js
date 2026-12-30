import { useState, useEffect, useMemo, useRef } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { base44, api } from "../api/base44Client";
import { useDrawdownStatus } from "../hooks/usePortfolioLimitStatus";
import { LayoutGrid, List, Plus, FolderOpen } from "lucide-react";
import DataState from "../components/ui/DataState";
import { Button } from "../components/ui/button";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import PositionCard from "../components/positions/PositionCard";
import PositionModal from "../components/positions/PositionModal";
import ExitModal from "../components/positions/ExitModal";
import DailyMonitor from "../components/monitor/DailyMonitor";
import TradeReflectionModal from "../components/trades/TradeReflectionModal";
import ComplianceRecheckModal from "../components/positions/ComplianceRecheckModal";
import { sortByUrgency } from "../lib/positionUrgency";
import { cn } from "../lib/utils";
import { friendlyErrorMessage } from "../lib/apiError";
import { Link, useNavigate, useLocation } from "react-router-dom";
import { createPageUrl } from "../utils";
import StrategyCompliancePanel from "../components/positions/StrategyCompliancePanel";
import PaperAccountPanel from "../components/positions/PaperAccountPanel";
import AiChatWidget from "../components/AiChatWidget";
import SplitConfirmDialog from "../components/positions/SplitConfirmDialog";
import { isSplitPending } from "../lib/exitCondition";
import { nextRebalanceText } from "../lib/monthEndRanking";
import { FOCUS_RING } from "../lib/focusRing";
import PositionsDecisionTable from "../components/positions/PositionsDecisionTable";
import PositionsWarningStrip from "../components/positions/PositionsWarningStrip";
import TrailStopModal from "../components/positions/TrailStopModal";

// ST-22 (BLG-FE-207, v9.12): deep-link highlight hold, then removed with no
// transition (grace-panel-position-link decision record §2.3).
const POSITION_HIGHLIGHT_MS = 2000;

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

  const navigate = useNavigate();
  const location = useLocation();
  const queryClient = useQueryClient();

  // ST-15 (v7.0, BLG-FEAT-68): the warning strip's own query, one shared request.
  // ST-11 (BLG-SPEC-244, v9.22): a failed check never counts as an active drawdown,
  // even when an earlier answer is still cached.
  const { data: drawdownStatus, isError: drawdownFailed } = useDrawdownStatus();
  const drawdownActive = !drawdownFailed && drawdownStatus?.threshold_breached === true;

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
  // ST-05 (BLG-FE-289, v9.22): a position that has closed drops out of the expanded set.
  useEffect(() => {
    if (!Array.isArray(positions)) return;
    const openIds = new Set(openPositionsByEntry.map((p) => String(p.id)));
    setExpandedIds((prev) => {
      const kept = [...prev].filter((id) => openIds.has(id));
      return kept.length === prev.size ? prev : new Set(kept);
    });
  }, [positions, openPositionsByEntry]);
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
        positionsUnavailable={isLoading || isError}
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
          <PositionsDecisionTable
            positions={openPositions}
            expandedIds={expandedIds}
            onToggle={toggleExpanded}
            highlightedPositionId={highlightedPositionId}
            drawdownActive={drawdownActive}
            onEdit={setEditingPosition}
            onExit={setExitingPosition}
            onTrail={setTrailStopPosition}
            onRecheck={setRecheckingPosition}
            onTradePlan={openTradePlan}
            onConfirmSplit={openSplitConfirm}
          />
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
