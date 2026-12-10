import { useState, useEffect, useLayoutEffect, useCallback } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { createPageUrl } from "./utils";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard,
  Briefcase,
  PlusCircle,
  History,
  Settings,
  Menu,
  X,
  Sun,
  Moon,
  TrendingUp,
  Zap,
  Activity,
  ShieldAlert,
  Bell,
  Eye,
  CalendarDays,
  ChevronRight,
  ScanSearch,
  Search,
  Wallet,
  RotateCcw,
  BookOpen,
  ClipboardList,
  NotebookPen,
} from "lucide-react";
import { Button } from "./components/ui/button";
import { cn } from "./lib/utils";
import { formatCurrency } from "./lib/format";
import { apiFetch, api } from "./api/base44Client";
import CommandPalette, { OPEN_COMMAND_PALETTE_EVENT } from "./components/CommandPalette";
import { PAGE_LABELS, documentTitle } from "./lib/pageLabels";
import { formatReleaseVersion } from "./lib/releaseVersion";
import CashManagementModal from "./components/cash/CashManagementModal";
import { toast } from "sonner";

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

// Pages whose visit clears the alert badge (navigation.md §Alert Badge Integration).
const NOTIFICATIONS_PAGES = ["notifications", "NotificationPreferences"];

// Keyboard shortcuts: keys available on each page (ST-11)
const PAGE_SHORTCUTS = {
  Positions:     [{ key: "n", label: "New position" }, { key: "r", label: "Refresh" }],
  TradeHistory:  [{ key: "n", label: "New position" }, { key: "r", label: "Refresh" }],
  Screener:      [{ key: "w", label: "Add to watchlist" }, { key: "r", label: "Refresh" }],
  Watchlist:     [{ key: "w", label: "Add to watchlist" }, { key: "r", label: "Refresh" }],
};
const DEFAULT_SHORTCUTS = [{ key: "r", label: "Refresh" }];

// Sidebar areas — navigation.md v2.0 §Areas / §Page Placement (ST-01,
// EPIC-01, v9.16, BLG-FE-250). Five job-based areas replace the v1.x feature
// groups (Trading, Analytics, Tools, System). Labels come from
// src/lib/pageLabels.js (glossary.md §UI Labels). Dashboard is now the first
// entry in Today rather than an ungrouped link above the groups.
const NAV_AREAS = [
  {
    label: "Today",
    key: "today",
    items: [
      { name: PAGE_LABELS.DashboardHome, icon: LayoutDashboard, page: "DashboardHome" },
      { name: PAGE_LABELS.notifications, icon: Bell, page: "notifications", alertBadge: true },
    ],
  },
  {
    label: "Portfolio",
    key: "portfolio",
    items: [
      { name: PAGE_LABELS.Positions,     icon: Briefcase,   page: "Positions" },
      { name: PAGE_LABELS.TradeEntry,    icon: PlusCircle,  page: "TradeEntry" },
      { name: PAGE_LABELS.RiskDashboard, icon: ShieldAlert, page: "RiskDashboard" },
    ],
  },
  {
    label: "Find trades",
    key: "find",
    items: [
      { name: PAGE_LABELS.Signals,        icon: Zap,           page: "Signals" },
      { name: PAGE_LABELS.Screener,       icon: ScanSearch,    page: "Screener" },
      { name: PAGE_LABELS.Watchlist,      icon: Eye,           page: "Watchlist" },
      { name: PAGE_LABELS.Research,       icon: BookOpen,      page: "Research" },
      { name: PAGE_LABELS.TradePlans,     icon: ClipboardList, page: "TradePlans" },
    ],
  },
  {
    label: "Review",
    key: "review",
    items: [
      { name: PAGE_LABELS.TradeHistory,         icon: History,      page: "TradeHistory" },
      { name: PAGE_LABELS.Performance,          icon: TrendingUp,   page: "Performance" },
      { name: PAGE_LABELS.Replay,               icon: RotateCcw,    page: "Replay" },
      { name: PAGE_LABELS.Journal,              icon: NotebookPen,  page: "Journal" },
      { name: PAGE_LABELS.WeeklyDigest,         icon: CalendarDays, page: "WeeklyDigest" },
    ],
  },
  {
    label: "Settings",
    key: "settings",
    items: [
      { name: PAGE_LABELS.Settings,     icon: Settings, page: "Settings" },
      { name: PAGE_LABELS.SystemStatus, icon: Activity, page: "SystemStatus" },
    ],
  },
];

// navigation.md §Default Expansion: Today and Portfolio, plus the active area.
const DEFAULT_EXPANDED_AREAS = ["today", "portfolio"];

// navigation.md §Active Item: a page without a sidebar entry highlights its
// parent's entry. /notifications/history already renders under the
// "notifications" Layout key (App.js); /research/:ticker under "Research".
const NAV_PARENT_PAGE = {
  TradePlan: "TradePlans",
  NotificationPreferences: "notifications",
  NotificationsHistory: "notifications",
  // navigation.md v2.5 (ST-08, BLG-FE-323): Ticker Universe is a Settings detail page.
  TickerUniverse: "Settings",
};

function navPageFor(pageName) {
  return NAV_PARENT_PAGE[pageName] || pageName;
}

function getActiveAreaKey(pageName) {
  const navPage = navPageFor(pageName);
  const area = NAV_AREAS.find((a) => a.items.some((item) => item.page === navPage));
  return area ? area.key : null;
}

function buildDefaultCollapse(pageName) {
  const activeKey = getActiveAreaKey(pageName);
  return NAV_AREAS.reduce(
    (acc, a) => ({
      ...acc,
      [a.key]: !(DEFAULT_EXPANDED_AREAS.includes(a.key) || a.key === activeKey),
    }),
    {}
  );
}

export default function Layout({ children, currentPageName }) {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  // ST-11 (BLG-FE-93, EPIC-04, v8.5): lazy-initialise from localStorage
  // directly instead of defaulting to "dark" and correcting in a mount
  // effect. Persistence itself was already correct (localStorage survives
  // indefinitely; a storage-clearing event cleanly falls back to "dark"
  // via `|| "dark"`) -- the gap found by this story's audit was a
  // flash-of-wrong-theme on every load/reload when the persisted theme is
  // "light": the old default state briefly rendered dark before the mount
  // effect corrected it. Reading synchronously at initial-render time
  // removes the flash entirely.
  const [theme, setTheme] = useState(() => localStorage.getItem("theme") || "dark");
  const location = useLocation();
  const navigate = useNavigate();

  // ST-14 (BLG-FE-266, v9.15): the footer version comes from the same source
  // as the Dashboard What's New panel (api.changelog.latest(); same query key,
  // so the two share one cached request). No text while loading or when absent.
  const { data: latestRelease } = useQuery({
    queryKey: ["home-whats-new"],
    queryFn: () => api.changelog.latest(),
    retry: 1,
  });
  const footerVersion = formatReleaseVersion(latestRelease?.version);

  // ST-13 (BLG-FE-249, v9.15): one browser-tab title per page, set here on
  // every route change from the shared label source (navigation.md §Browser Tab Title).
  useEffect(() => {
    document.title = documentTitle(currentPageName, location.pathname);
  }, [currentPageName, location.pathname]);

  // ST-06 (BLG-FE-145, EPIC-03, v8.5) follow-up, found live via that story's
  // own new Playwright tests failing in real CI: tailwind.config.js's
  // darkMode: ["class"] requires an ANCESTOR element carrying the literal
  // "dark" class for any dark: variant to apply -- but that class was only
  // ever applied to this component's own wrapper <div> below, never to
  // document.documentElement. Radix's DialogPortal (src/components/ui/dialog.js)
  // renders its content into document.body, OUTSIDE this wrapper's DOM
  // subtree -- so every dark: variant and every CSS custom property that
  // differs between :root and .dark (src/index.css) has always resolved to
  // its LIGHT value inside every Dialog-based component app-wide (14+
  // consumers: CommandPalette, ExportModal, WatchlistModal,
  // etc. — ST-16, EPIC-03, v8.8: PositionEntryModal removed as dead code,
  // dropped from this example list), regardless of the user's actual theme
  // setting. Syncing the class onto documentElement (an ancestor of every
  // portal, since portals still mount under <body>/<html>) fixes this for
  // all of them at the root cause, not just this story's own call sites.
  // (No separate mount effect re-reads localStorage here -- ST-11's lazy
  // useState initialiser above already handles that synchronously.)
  //
  // ST-08 (BLG-FE-153, EPIC-03, v8.6): useLayoutEffect (not useEffect) --
  // this DOM class sync must complete before the browser paints, or a theme
  // toggle (or a re-mount where `theme` differs from documentElement's
  // current class) can flash the wrong theme for one frame. useEffect fires
  // after paint; useLayoutEffect fires synchronously before it.
  useLayoutEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
  }, [theme]);

  const toggleTheme = () => {
    const newTheme = theme === "dark" ? "light" : "dark";
    setTheme(newTheme);
    localStorage.setItem("theme", newTheme);
  };

  // ST-01 (EPIC-01, BLG-FE-115): mouse fallback for the global command palette
  const openCommandPalette = () => {
    window.dispatchEvent(new CustomEvent(OPEN_COMMAND_PALETTE_EVENT));
  };
  const isMac = typeof navigator !== "undefined" && /Mac/i.test(navigator.platform || "");

  // Head of UX & Design decision (P1 follow-up, this session): cash management
  // (deposit/withdraw) was reachable only from the old widget-based Dashboard.js
  // ("Cash Balance" tile), which DashboardHome.js (EPIC-03/ST-05, dashboard.md v2.0)
  // replaced without carrying the feature forward — CashManagementModal and
  // POST /cash/transaction were left fully working but unreachable from the shipped
  // UI. Mounted globally here (not as a DashboardHome card or a Trade-Entry-local
  // button) because it's an account-level action, not a page-scoped one: the
  // triggering P1 was a user hitting "Insufficient funds" mid Trade Entry with no
  // way to resolve it without abandoning the form. A header-triggered overlay stays
  // reachable from every page, including mid-form, without navigating away.
  const [cashModalOpen, setCashModalOpen] = useState(false);
  const { data: portfolioForCashModal } = useQuery({
    queryKey: ["portfolioApi"],
    queryFn: async () => {
      try {
        const result = await api.portfolio.get();
        return result || null;
      } catch {
        return null;
      }
    },
    staleTime: 60 * 1000,
  });
  const { data: cashTransactionsForModal } = useQuery({
    queryKey: ["cashTransactions"],
    queryFn: async () => {
      try {
        // Bug fix (found via CI, this session): `|| []` only guards null/undefined,
        // not "wrong shape". A response of {status:'ok', data: {}} (an object, not
        // an array -- e.g. several existing test spec files' catch-all route mocks
        // return exactly this shape for any unstubbed endpoint) is truthy, so `|| []`
        // never fires, and CashManagementModal.js's `transactions?.slice(0, 5)` then
        // throws "transactions.slice is not a function", crashing the whole React
        // tree via the dev error overlay -- reproduced locally via arc5-compliance-
        // section.spec.js failing in CI (unrelated page, broken because this query
        // now fires globally on every page mount).
        const result = await api.cash.getTransactions("DESC");
        return Array.isArray(result) ? result : [];
      } catch {
        return [];
      }
    },
    staleTime: 30 * 1000,
  });

  const isActive = (pageName) => navPageFor(currentPageName) === pageName;

  // Collapse state — persisted in sessionStorage for the session
  // (navigation.md §Default Expansion and Collapse). Stored values are merged
  // over the defaults so a value saved under the v1.x group keys cannot leave
  // a v2 area undefined.
  const [groupCollapse, setGroupCollapse] = useState(() => {
    const defaults = buildDefaultCollapse(currentPageName);
    try {
      const stored = sessionStorage.getItem("nav-group-collapse");
      if (stored) {
        const parsed = JSON.parse(stored);
        const merged = { ...defaults };
        for (const area of NAV_AREAS) {
          if (typeof parsed?.[area.key] === "boolean") merged[area.key] = parsed[area.key];
        }
        // The active area is always expanded
        const activeKey = getActiveAreaKey(currentPageName);
        if (activeKey) merged[activeKey] = false;
        return merged;
      }
    } catch {}
    return defaults;
  });

  // Expand the active area automatically on page change
  useEffect(() => {
    const activeKey = getActiveAreaKey(currentPageName);
    if (!activeKey) return;
    setGroupCollapse((prev) => {
      if (!prev[activeKey]) return prev;
      const next = { ...prev, [activeKey]: false };
      try { sessionStorage.setItem("nav-group-collapse", JSON.stringify(next)); } catch {}
      return next;
    });
  }, [currentPageName]);

  const toggleGroup = (key) => {
    if (key === getActiveAreaKey(currentPageName)) return; // active area cannot collapse
    setGroupCollapse((prev) => {
      const next = { ...prev, [key]: !prev[key] };
      try { sessionStorage.setItem("nav-group-collapse", JSON.stringify(next)); } catch {}
      return next;
    });
  };

  const isDark = theme === "dark";
  // "How this works" footer link (ST-02, v9.19). The inline focus ring is a
  // stand-in until ST-08's shared FOCUS_RING replaces it; hover darkens in
  // light (the old "Docs" hover:text-slate-400 was ~2.6:1 on white).
  const helpLinkClass = cn(
    "rounded transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-cyan-500",
    isDark ? "hover:text-slate-200" : "hover:text-slate-900"
  );

  // ST-10 (BLG-FE-05): unacknowledged alert count — fetched once on mount, cleared on Alerts page visit
  const [alertCount, setAlertCount] = useState(0);

  useEffect(() => {
    const lastVisit = sessionStorage.getItem("alerts-last-visit");
    apiFetch(`${API_BASE_URL}/alerts/history`)
      .then((r) => (r.ok ? r.json() : null))
      .then((json) => {
        if (!json?.data?.evaluations) return;
        const evals = json.data.evaluations;
        const count = lastVisit
          ? evals.filter((e) => e.evaluation_timestamp > lastVisit).length
          : evals.length;
        setAlertCount(count);
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (NOTIFICATIONS_PAGES.includes(currentPageName)) {
      sessionStorage.setItem("alerts-last-visit", new Date().toISOString());
      setAlertCount(0);
    }
  }, [currentPageName]);

  // ST-11: Global keyboard shortcuts
  const handleKeyDown = useCallback(
    (e) => {
      const tag = document.activeElement?.tagName?.toUpperCase();
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.metaKey || e.ctrlKey || e.altKey) return;

      if (e.key === "r") {
        e.preventDefault();
        window.dispatchEvent(new CustomEvent("app:refresh"));
      } else if (e.key === "n" && (currentPageName === "Positions" || currentPageName === "TradeHistory")) {
        e.preventDefault();
        navigate(createPageUrl("TradeEntry"));
      } else if (e.key === "w" && (currentPageName === "Screener" || currentPageName === "Watchlist")) {
        e.preventDefault();
        window.dispatchEvent(new CustomEvent("app:add-to-watchlist"));
      }
    },
    [currentPageName, navigate]
  );

  useEffect(() => {
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [handleKeyDown]);

  // ST-01 (EPIC-01, BLG-FE-115): first-session-only dismissible tooltip
  // pointing at the command palette affordance — per ux_spec.md §5.
  useEffect(() => {
    let seen;
    try {
      seen = localStorage.getItem("command-palette-tooltip-seen");
    } catch {
      seen = "true"; // no storage access — don't surface the hint
    }
    if (seen) return;
    const markSeen = () => {
      try { localStorage.setItem("command-palette-tooltip-seen", "true"); } catch {}
    };
    const timer = setTimeout(() => {
      toast.info("Press ⌘K (or Ctrl K) to search pages, tickers, and trade plans.", {
        onDismiss: markSeen,
        onAutoClose: markSeen,
      });
    }, 1200);
    return () => clearTimeout(timer);
  }, []);

  const renderNavGroups = (onItemClick) => (
    <div className="space-y-1">
      {NAV_AREAS.map((group) => {
        const isCollapsed = groupCollapse[group.key];
        const isActiveGroup = group.key === getActiveAreaKey(currentPageName);
        // navigation.md §Alert Badge Integration: the count shows on the Today
        // header while Today is collapsed, otherwise on the Notifications entry.
        const showBadge =
          group.items.some((item) => item.alertBadge) && isCollapsed && alertCount > 0;

        return (
          <div key={group.key}>
            {/* Group header */}
            <button
              type="button"
              onClick={() => toggleGroup(group.key)}
              disabled={isActiveGroup}
              aria-expanded={!isCollapsed}
              data-testid={`nav-area-${group.key}`}
              className={cn(
                "w-full flex items-center justify-between px-4 py-2 mt-2 rounded-lg transition-all",
                isActiveGroup
                  ? "cursor-default"
                  : isDark
                    ? "hover:bg-slate-800/40 cursor-pointer"
                    : "hover:bg-slate-100/80 cursor-pointer"
              )}
            >
              <div className="flex items-center gap-2">
                <span
                  className={cn(
                    "text-[10px] font-semibold tracking-[0.15em] uppercase",
                    "font-variant-numeric-tabular",
                    isDark ? "text-slate-400" : "text-slate-600"
                  )}
                  style={{ fontVariant: "small-caps" }}
                >
                  {group.label}
                </span>
                {showBadge && (
                  <span className="inline-flex items-center justify-center min-w-[16px] h-4 px-1 rounded-full bg-red-600 text-white text-[9px] font-bold leading-none">
                    {alertCount > 99 ? "99+" : alertCount}
                  </span>
                )}
              </div>
              <motion.div
                animate={{ rotate: isCollapsed ? 0 : 90 }}
                transition={{ duration: 0.18, ease: "easeInOut" }}
              >
                <ChevronRight
                  className={cn(
                    "w-3 h-3",
                    isDark ? "text-slate-600" : "text-slate-400"
                  )}
                />
              </motion.div>
            </button>

            {/* Group items */}
            <AnimatePresence initial={false}>
              {!isCollapsed && (
                <motion.div
                  key="items"
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: "auto", opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.2, ease: "easeInOut" }}
                  className="overflow-hidden"
                >
                  <div className="mt-0.5 space-y-0.5 pb-1">
                    {group.items.map((item) => {
                      const Icon = item.icon;
                      const active = isActive(item.page);
                      const showItemBadge = item.alertBadge && alertCount > 0;
                      return (
                        <Link
                          key={item.name}
                          to={createPageUrl(item.page)}
                          onClick={onItemClick}
                          aria-current={active ? "page" : undefined}
                          className={cn(
                            "flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-all ml-3 border-l-2",
                            active
                              ? isDark
                                ? "bg-gradient-to-r from-cyan-500/20 to-violet-500/20 text-cyan-400 border-l-cyan-500/60 shadow-sm shadow-cyan-500/10"
                                : "bg-gradient-to-r from-cyan-500/10 to-violet-500/10 text-cyan-600 border-l-cyan-500/40"
                              : isDark
                                ? "text-slate-400 hover:text-white hover:bg-slate-800/50 border-l-slate-700/40"
                                : "text-slate-600 hover:text-slate-900 hover:bg-slate-100 border-l-slate-200"
                          )}
                        >
                          <span className="relative shrink-0">
                            <Icon className="w-4 h-4" />
                            {showItemBadge && (
                              <span className="absolute -top-1.5 -right-1.5 min-w-[14px] h-3.5 px-0.5 rounded-full bg-red-600 text-white text-[8px] font-bold leading-[14px] text-center">
                                {alertCount > 99 ? "99+" : alertCount}
                              </span>
                            )}
                          </span>
                          {item.name}
                        </Link>
                      );
                    })}
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        );
      })}
    </div>
  );

  return (
    <div
      className={cn(
        "min-h-screen transition-colors duration-300",
        isDark ? "dark bg-slate-950 text-white" : "bg-slate-100 text-slate-900"
      )}
    >
      {/* Gradient background effects */}
      <div className="fixed inset-0 overflow-hidden pointer-events-none">
        <div
          className={cn(
            "absolute -top-40 -right-40 w-96 h-96 rounded-full blur-3xl",
            isDark ? "bg-cyan-500/10" : "bg-cyan-500/20"
          )}
        />
        <div
          className={cn(
            "absolute top-1/2 -left-40 w-96 h-96 rounded-full blur-3xl",
            isDark ? "bg-violet-500/10" : "bg-violet-500/15"
          )}
        />
        <div
          className={cn(
            "absolute -bottom-40 right-1/3 w-96 h-96 rounded-full blur-3xl",
            isDark ? "bg-fuchsia-500/10" : "bg-fuchsia-500/15"
          )}
        />
      </div>

      {/* Mobile Header */}
      <header
        className={cn(
          "lg:hidden fixed top-0 left-0 right-0 z-50 border-b backdrop-blur-xl print-hide",
          isDark
            ? "border-slate-800/50 bg-slate-950/80"
            : "border-slate-200 bg-white/80"
        )}
      >
        <div className="flex items-center justify-between px-4 h-16">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-cyan-400 via-violet-500 to-fuchsia-500 flex items-center justify-center shadow-lg shadow-violet-500/25">
              <TrendingUp className="w-5 h-5 text-white" />
            </div>
            {/* text-sm below sm: at 320 px the name has ~108 px and must wrap,
                not truncate, inside the 64 px header (ST-01, v9.19). */}
            <span className="min-w-0 font-bold text-sm sm:text-lg leading-tight bg-gradient-to-r from-cyan-400 to-violet-400 bg-clip-text text-transparent">
              Momentum Trading Assistant
            </span>
          </div>
          <div className="flex items-center gap-2">
            <Button
              variant="ghost"
              size="icon"
              onClick={openCommandPalette}
              aria-label="Open command palette"
              data-testid="command-palette-trigger-mobile"
              className={cn(
                "h-9 w-9",
                isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
              )}
            >
              <Search className="w-5 h-5" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              data-testid="cash-management-trigger-mobile"
              aria-label="Manage cash"
              onClick={() => setCashModalOpen(true)}
              className={cn(
                "h-9 w-9",
                isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
              )}
            >
              <Wallet className="w-5 h-5" />
            </Button>
            <Button
              variant="ghost"
              size="icon"
              data-testid="theme-toggle-mobile"
              aria-label="Toggle theme"
              onClick={toggleTheme}
              className={cn(
                "h-9 w-9",
                isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
              )}
            >
              {isDark ? <Sun className="w-5 h-5" /> : <Moon className="w-5 h-5" />}
            </Button>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
              data-testid="mobile-menu-trigger"
              className={cn(
                "h-9 w-9",
                isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
              )}
            >
              <Menu className="w-5 h-5" />
            </Button>
          </div>
        </div>
      </header>

      {/* Mobile Sidebar Overlay */}
      <AnimatePresence>
        {sidebarOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setSidebarOpen(false)}
              className="lg:hidden fixed inset-0 z-50 bg-black/60 backdrop-blur-sm"
            />
            <motion.aside
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 300 }}
              className={cn(
                "lg:hidden fixed top-0 right-0 bottom-0 z-50 w-72 border-l print-hide",
                isDark
                  ? "bg-slate-900 border-slate-800"
                  : "bg-white border-slate-200"
              )}
            >
              <div
                className={cn(
                  "flex items-center justify-between p-4 border-b",
                  isDark ? "border-slate-800" : "border-slate-200"
                )}
              >
                <span
                  className={cn(
                    "font-semibold",
                    isDark ? "text-white" : "text-slate-900"
                  )}
                >
                  Menu
                </span>
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => setSidebarOpen(false)}
                  className={
                    isDark
                      ? "text-slate-400 hover:text-white"
                      : "text-slate-600 hover:text-slate-900"
                  }
                >
                  <X className="w-5 h-5" />
                </Button>
              </div>

              {/* Mobile drawer: same areas, order and default expansion as desktop */}
              <nav className="p-4 space-y-1 overflow-y-auto h-[calc(100%-65px)]" data-testid="mobile-sidebar-nav">
                {renderNavGroups(() => setSidebarOpen(false))}
                {/* The sidebar footer's "How this works" link, also in the drawer
                    (ST-02, v9.19), so phone users reach /Help without the palette. */}
                <div
                  className={cn(
                    "pt-3 mt-3 border-t text-xs",
                    isDark ? "border-slate-800 text-slate-400" : "border-slate-200 text-slate-600"
                  )}
                >
                  <Link
                    to={createPageUrl("Help")}
                    onClick={() => setSidebarOpen(false)}
                    data-testid="mobile-sidebar-footer-help"
                    className={helpLinkClass}
                  >
                    {PAGE_LABELS.Help}
                  </Link>
                </div>
              </nav>
            </motion.aside>
          </>
        )}
      </AnimatePresence>

      {/* Desktop Sidebar */}
      <aside
        className={cn(
          "hidden lg:flex flex-col fixed top-0 left-0 bottom-0 w-64 backdrop-blur-xl border-r z-40 print-hide",
          isDark
            ? "bg-slate-900/50 border-slate-800/50"
            : "bg-white/70 border-slate-200"
        )}
      >
        {/* Logo. min-h-16, not h-16: the product name wraps, and with wider
            fonts it takes three lines, so the bar grows rather than letting
            the name spill out (ST-01, v9.19). */}
        <div
          data-testid="sidebar-brand"
          className={cn(
            "flex items-center gap-3 px-6 min-h-16 py-2 border-b shrink-0",
            isDark ? "border-slate-800/50" : "border-slate-200"
          )}
        >
          <div className="w-10 h-10 shrink-0 rounded-xl bg-gradient-to-br from-cyan-400 via-violet-500 to-fuchsia-500 flex items-center justify-center shadow-lg shadow-violet-500/25">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <span className="min-w-0 font-bold text-lg leading-tight bg-gradient-to-r from-cyan-400 to-violet-400 bg-clip-text text-transparent">
            Momentum Trading Assistant
          </span>
        </div>

        {/* ST-01 (EPIC-01, BLG-FE-115): command palette search affordance */}
        <div className="px-4 pt-4">
          <button
            type="button"
            onClick={openCommandPalette}
            aria-label="Open command palette"
            data-testid="command-palette-trigger-desktop"
            className={cn(
              "w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm transition-all border",
              isDark
                ? "bg-slate-800/40 border-slate-800/60 text-slate-400 hover:text-white hover:bg-slate-800/70"
                : "bg-slate-100/80 border-slate-200 text-slate-600 hover:text-slate-900 hover:bg-slate-200/70"
            )}
          >
            <Search className="w-4 h-4 shrink-0" />
            <span className="flex-1 text-left">Search…</span>
            <kbd
              className={cn(
                "inline-flex items-center justify-center px-1.5 h-5 rounded text-[10px] font-mono font-semibold border shrink-0",
                isDark
                  ? "bg-slate-900/60 border-slate-700 text-slate-400"
                  : "bg-white border-slate-300 text-slate-600"
              )}
            >
              {isMac ? "⌘K" : "Ctrl K"}
            </kbd>
          </button>
        </div>

        {/* Global cash management — account-level action, reachable from every
            page (see Head of UX & Design note on cashModalOpen above) */}
        <div className="px-4 pt-2">
          <button
            type="button"
            onClick={() => setCashModalOpen(true)}
            aria-label="Manage cash"
            data-testid="cash-management-trigger-desktop"
            className={cn(
              "w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all border",
              isDark
                ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400 hover:bg-emerald-500/20"
                : "bg-emerald-50 border-emerald-200 text-emerald-700 hover:bg-emerald-100"
            )}
          >
            <Wallet className="w-4 h-4 shrink-0" />
            <span className="flex-1 text-left">Manage Cash</span>
            {portfolioForCashModal?.cash_balance != null && (
              <span className="text-xs">
                {formatCurrency(portfolioForCashModal.cash_balance)}
              </span>
            )}
          </button>
        </div>

        {/* Navigation — scrollable */}
        <nav className="flex-1 overflow-y-auto px-4 py-4 space-y-1" data-testid="desktop-sidebar-nav">
          {/* Collapsible areas (navigation.md v2.0 §Areas) */}
          {renderNavGroups(null)}
        </nav>

        {/* Footer */}
        <div
          className={cn(
            "p-4 border-t shrink-0",
            isDark ? "border-slate-800/50" : "border-slate-200"
          )}
        >
          <div className="flex items-center justify-between mb-4">
            <span
              className={cn(
                "text-xs",
                isDark ? "text-slate-400" : "text-slate-600"
              )}
            >
              Theme
            </span>
            <Button
              variant="ghost"
              size="sm"
              data-testid="theme-toggle-desktop"
              aria-label="Toggle theme"
              onClick={toggleTheme}
              className={cn(
                "h-8 gap-2",
                isDark
                  ? "text-slate-400 hover:text-white hover:bg-slate-800"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-200"
              )}
            >
              {isDark ? (
                <>
                  <Sun className="w-4 h-4" />
                  Light
                </>
              ) : (
                <>
                  <Moon className="w-4 h-4" />
                  Dark
                </>
              )}
            </Button>
          </div>
          {/* Keyboard shortcut hints */}
          {(() => {
            const shortcuts = PAGE_SHORTCUTS[currentPageName] || DEFAULT_SHORTCUTS;
            return (
              <div className="mb-3 space-y-1">
                {shortcuts.map(({ key, label }) => (
                  <div key={key} className="flex items-center justify-between">
                    <span className={cn("text-xs", isDark ? "text-slate-400" : "text-slate-600")}>
                      {label}
                    </span>
                    <kbd
                      className={cn(
                        "inline-flex items-center justify-center w-5 h-5 rounded text-[10px] font-mono font-semibold border",
                        isDark
                          ? "bg-slate-800 border-slate-700 text-slate-400"
                          : "bg-slate-100 border-slate-300 text-slate-600"
                      )}
                    >
                      {key}
                    </kbd>
                  </div>
                ))}
              </div>
            );
          })()}
          <div
            className={cn(
              "flex items-center justify-between text-xs",
              isDark ? "text-slate-400" : "text-slate-600"
            )}
          >
            <span data-testid="sidebar-footer-version">{footerVersion || ""}</span>
            {/* navigation.md v2.8 §Sidebar Footer (ST-02, BLG-FE-309, v9.19):
                the dead "Docs" link (href="#") is an internal link to the
                "How this works" view. */}
            <Link
              to={createPageUrl("Help")}
              data-testid="sidebar-footer-help"
              className={helpLinkClass}
            >
              {PAGE_LABELS.Help}
            </Link>
          </div>
        </div>
      </aside>

      {/* Main Content */}
      <main
        className={cn(
          "lg:ml-64 min-h-screen pt-16 lg:pt-0 relative",
          isDark ? "bg-slate-950" : "bg-slate-100"
        )}
      >
        <div className="p-4 lg:p-8 max-w-7xl mx-auto">{children}</div>
      </main>

      {/* ST-01 (EPIC-01, BLG-FE-115): global command palette — mounted once, present on every page */}
      <CommandPalette />

      {/* Global cash management modal — mounted once, present on every page (see
          Head of UX & Design note above cashModalOpen) */}
      <CashManagementModal
        open={cashModalOpen}
        onClose={() => setCashModalOpen(false)}
        portfolio={portfolioForCashModal}
        transactions={cashTransactionsForModal}
      />
    </div>
  );
}
