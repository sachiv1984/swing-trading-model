import { useState, useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import NotificationTabBar from "../components/notifications/NotificationTabBar";
import PreferenceRow from "../components/notifications/PreferenceRow";
import AlertThresholdsSection from "../components/notifications/AlertThresholdsSection";
import CustomPriceAlertsSection from "../components/notifications/CustomPriceAlertsSection";
import { apiFetch } from "../api/base44Client";
import { createPageUrl } from "../utils";
import { GRACE_WARNING_DAYS } from "../constants/strategy";

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

const ALERT_META = {
  stop_loss_approach: {
    label: "Stop Loss Approach",
    description: "Notify when current stop is within threshold % of price",
  },
  grace_period_warning: {
    label: "Grace Period Warning",
    // ST-25 (BLG-BE-183, v9.20): no hard-coded day numbers (notifications.md v0.19).
    description: `Notify on the last ${GRACE_WARNING_DAYS} days of the grace period`,
  },
  market_regime_change: {
    label: "Market Regime Change",
    description: "Notify when market regime transitions to risk-off",
  },
  // ST-04 (EPIC-01, v9.6, BLG-FEAT-98): governs Telegram delivery only — the in-app feed row is
  // always created. Defaults Off (server-side) so a new type never starts messaging unasked.
  reflection_reminder: {
    label: "Reflection Reminder",
    description: "Send to Telegram when a closed trade has no reflection after 48 hours",
  },
  // ST-32 (EPIC-05, v9.19, BLG-BE-231): notifications.md §Preferences row. Defaults On
  // (server-side): a detected split pauses the position's stop until confirmed.
  split_to_confirm: {
    label: "Split to Confirm",
    description: "Notify when a stock split is detected on a held position and its stop is paused",
  },
  daily_portfolio_summary: {
    label: "Daily Portfolio Summary",
    // v0.5, ST-02/EPIC-02/v7.7: differentiates this daily push notification
    // from the Weekly Digest page (a 7-day on-demand summary) via copy + cross-link.
    description: (
      <>
        Receive a daily digest of portfolio status. This is a daily notification — for a
        7-day summary view, see the{" "}
        <Link to={createPageUrl("WeeklyDigest")} className="text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 underline underline-offset-2">
          Weekly Digest
        </Link>{" "}
        page.
      </>
    ),
  },
};

export default function NotificationPreferences() {
  const [preferences, setPreferences] = useState(null);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [rowState, setRowState] = useState({});
  const debounceTimers = useRef({});

  useEffect(() => {
    apiFetch(`${API_BASE_URL}/notifications/preferences`)
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((json) => {
        setPreferences(json.data.preferences);
        setLoading(false);
      })
      .catch(() => {
        setLoadError(true);
        setLoading(false);
      });
  }, []);

  const handleToggle = (alertType, newValue) => {
    setPreferences((prev) =>
      prev.map((p) =>
        p.alert_type === alertType ? { ...p, email_enabled: newValue } : p
      )
    );
    setRowState((prev) => ({ ...prev, [alertType]: { saved: false, error: null } }));

    if (debounceTimers.current[alertType]) {
      clearTimeout(debounceTimers.current[alertType]);
    }
    debounceTimers.current[alertType] = setTimeout(() => {
      apiFetch(`${API_BASE_URL}/notifications/preferences`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ [alertType]: { email_enabled: newValue } }),
      })
        .then((r) => {
          if (!r.ok) throw new Error();
          setRowState((prev) => ({ ...prev, [alertType]: { saved: true, error: null } }));
          setTimeout(() => {
            setRowState((prev) => ({ ...prev, [alertType]: { saved: false, error: null } }));
          }, 2000);
        })
        .catch(() => {
          setPreferences((prev) =>
            prev.map((p) =>
              p.alert_type === alertType ? { ...p, email_enabled: !newValue } : p
            )
          );
          setRowState((prev) => ({
            ...prev,
            [alertType]: { saved: false, error: "Failed to save preference. Please try again." },
          }));
        });
    }, 150);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title={PAGE_LABELS.NotificationPreferences}
        parent={{ label: PAGE_LABELS.notifications, to: "/notifications" }}
        description="Choose which alerts are also sent to Telegram, and set custom thresholds."
      />

      <NotificationTabBar />

      {/* ST-03 (BLG-FE-318, v9.18): Section 1 "Telegram Alerts" (notifications.md v0.12).
          The API field stays email_enabled; it governs Telegram delivery. */}
      <section aria-labelledby="telegram-alerts-heading" className="rounded-2xl bg-gradient-to-br from-white dark:from-slate-900 to-slate-50 dark:to-slate-800 border border-slate-200 dark:border-slate-700/50 divide-y divide-slate-200 dark:divide-slate-700/50">
        <div className="flex items-center justify-between gap-4 px-6 py-4">
          <h2 id="telegram-alerts-heading" className="text-base font-semibold text-slate-900 dark:text-white">Telegram Alerts</h2>
          <span className="text-xs font-medium text-slate-600 dark:text-slate-400">Send to Telegram</span>
        </div>
        {loadError ? (
          <div className="p-6 text-rose-700 dark:text-rose-400 text-sm">
            Unable to load preferences. Please refresh.
          </div>
        ) : loading ? (
          Array.from({ length: 4 }).map((_, i) => (
            <div key={i} className="flex items-center justify-between px-6 py-5">
              <div className="space-y-2">
                <div className="h-4 w-48 bg-slate-300/60 dark:bg-slate-700 rounded animate-pulse" />
                <div className="h-3 w-72 bg-slate-300/60 dark:bg-slate-800 rounded animate-pulse" />
              </div>
              <div className="h-6 w-11 bg-slate-300/60 dark:bg-slate-700 rounded-full animate-pulse" />
            </div>
          ))
        ) : (
          preferences.map((pref) => {
            const meta = ALERT_META[pref.alert_type] || { label: pref.alert_type, description: "" };
            const state = rowState[pref.alert_type] || { saved: false, error: null };
            return (
              <PreferenceRow
                key={pref.alert_type}
                label={meta.label}
                description={meta.description}
                enabled={pref.email_enabled}
                saved={state.saved}
                error={state.error}
                onToggle={(val) => handleToggle(pref.alert_type, val)}
              />
            );
          })
        )}
      </section>

      <AlertThresholdsSection />

      <CustomPriceAlertsSection />
    </div>
  );
}
