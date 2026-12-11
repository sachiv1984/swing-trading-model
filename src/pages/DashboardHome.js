import { useQueryClient } from "@tanstack/react-query";
import OpenPositionsCard from "../components/dashboard/home/OpenPositionsCard";
import PortfolioHeatCard from "../components/dashboard/home/PortfolioHeatCard";
import GracePeriodCard from "../components/dashboard/home/GracePeriodCard";
import RecentActivityCard from "../components/dashboard/home/RecentActivityCard";
import MorningBriefing from "../components/dashboard/home/MorningBriefing";
import GateProgressStrip from "../components/dashboard/home/GateProgressStrip";
import AiDailyBriefing from "../components/dashboard/home/AiDailyBriefing";
import { PAGE_LABELS } from "../lib/pageLabels";
import WhatsNewCard from "../components/dashboard/home/WhatsNewCard";
import TodayList, { TODAY_QUERY_KEYS } from "../components/dashboard/home/TodayList";
import { NothingToShowLine, QuietDayProvider, useQuietDay } from "../components/dashboard/home/QuietDay";
import { BRIEFING_PANEL_KEYS, STATUS_ROW_KEYS, mdGridCols, shownCount } from "../lib/quietDay";

// Query keys the Dashboard's Retry refetches. ST-14 (BLG-FE-316, v9.19): the
// positions and signals cards share one query each (hooks/useSharedQueries),
// so those two keys replace six per-card keys.
const DASHBOARD_QUERY_KEYS = [
  ...TODAY_QUERY_KEYS, // ["today-market-status"], ["positions"], ["signals"]
  ["home-portfolio-heat"],
  ["home-recent-activity"],
  ["morning-red-flags"],
  ["morning-compliance-7d"],
  ["morning-compliance-30d"],
  ["home-whats-new"],
  // Missing from the list before v9.19 (ST-14 review): the per-ticker earnings
  // lookups (prefix match) and the gate progress strip.
  ["morning-earnings"],
  ["home-gate-metrics"],
];
export default function DashboardHome() {
  return (
    <QuietDayProvider>
      <DashboardHomeContent />
    </QuietDayProvider>
  );
}

function DashboardHomeContent() {
  const queryClient = useQueryClient();
  // dashboard.md v4.4 §3A (ST-09, BLG-UX-11): containers whose elements have
  // all folded are hidden (kept mounted, so their queries keep running), and
  // the Cards 1–3 row re-flows to the cards still shown.
  const { folded, revealed } = useQuietDay();
  const briefingShown = shownCount(BRIEFING_PANEL_KEYS, folded, revealed);
  const statusRowShown = shownCount(STATUS_ROW_KEYS, folded, revealed);

  const handleRetry = () => {
    DASHBOARD_QUERY_KEYS.forEach(queryKey => queryClient.invalidateQueries({ queryKey }));
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-white tracking-tight">{PAGE_LABELS.DashboardHome}</h1>
        <p className="text-sm text-slate-600 dark:text-slate-400 mt-1">What the strategy says to do today</p>
      </div>

      {/* ST-06 (BLG-FE-254, EPIC-02, v9.16): dashboard.md v4.0 §1B — the Today list
          is first under the page title. It absorbs Card 4 (Signal Status) and the
          Morning Briefing's Exit Conditions Met row. */}
      <TodayList />

      {/* §3A: folded elements' names, directly below the Today list. */}
      <NothingToShowLine />

      {/* ST-03 (EPIC-01, v7.3): briefing section — visually distinguished from the
          status-card grid below via an accent border/tint, and placed first so
          it is visible on page load without scrolling past other cards. */}
      <div
        data-testid="dashboard-briefing-panel"
        className={briefingShown === 0 ? "hidden" : "rounded-2xl border border-indigo-500/30 bg-indigo-500/5 dark:bg-indigo-500/10 p-4 md:p-6 space-y-4"}
      >
        <MorningBriefing />
        <AiDailyBriefing />
      </div>

      {/* Top row: Open Positions, Portfolio Heat, In Grace Today */}
      <div data-testid="dashboard-status-row" className={statusRowShown === 0 ? "hidden" : `grid grid-cols-1 ${mdGridCols(statusRowShown)} gap-4`}>
        <OpenPositionsCard />
        <PortfolioHeatCard />
        <GracePeriodCard />
      </div>

      {/* Bottom row (v4.0): Recent Activity alone, full width — Card 4 moved into the Today list */}
      <div className={shownCount(["recent-activity"], folded, revealed) === 0 ? "hidden" : "grid grid-cols-1 gap-4"}>
        <RecentActivityCard />
      </div>

      {/* Trade gate proximity strip — hidden silently on error */}
      <GateProgressStrip />

      {/* ST-01 (EPIC-01, v7.8, BLG-FE-128): in-app "What's New" panel — dashboard.md §6A */}
      <WhatsNewCard />

      {/* All-endpoints-failed retry (spec §5) — hidden by default, shown via retry button */}
      <div className="hidden" id="dashboard-retry-root">
        <button
          onClick={handleRetry}
          className="mt-4 px-4 py-2 bg-slate-200 dark:bg-slate-700 hover:bg-slate-300 dark:hover:bg-slate-600 text-slate-800 dark:text-slate-200 rounded-lg text-sm"
        >
          Retry
        </button>
      </div>
    </div>
  );
}
