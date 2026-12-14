import { Link } from "react-router-dom";
import { ShieldAlert, Clock, TrendingDown, BarChart2, Bell, NotebookPen, AlertTriangle, Split } from "lucide-react";
import { cn } from "../../lib/utils";
import { createPageUrl } from "../../utils";
import { formatDistanceToNow } from "date-fns";

const ICON_MAP = {
  stop_loss_approach: { Icon: ShieldAlert, color: "text-rose-700 dark:text-rose-400", bg: "bg-rose-500/10" },
  grace_period_warning: { Icon: Clock, color: "text-amber-700 dark:text-amber-400", bg: "bg-amber-500/10" },
  market_regime_change: { Icon: TrendingDown, color: "text-violet-700 dark:text-violet-400", bg: "bg-violet-500/10" },
  daily_portfolio_summary: { Icon: BarChart2, color: "text-cyan-700 dark:text-cyan-400", bg: "bg-cyan-500/10" },
  custom_price_alert: { Icon: Bell, color: "text-amber-700 dark:text-amber-400", bg: "bg-amber-500/10" },
  // ST-04 (EPIC-01, v9.6, BLG-FEAT-98): journal/pencil glyph in the existing icon slot.
  reflection_reminder: { Icon: NotebookPen, color: "text-emerald-700 dark:text-emerald-400", bg: "bg-emerald-500/10" },
  // ST-32 (EPIC-05, v9.19, BLG-BE-231): a detected split pauses the stop; the amber slot
  // the grace and price alerts already use.
  split_to_confirm: { Icon: Split, color: "text-amber-700 dark:text-amber-400", bg: "bg-amber-500/10" },
};

function relativeTime(iso) {
  try {
    return formatDistanceToNow(new Date(iso), { addSuffix: true });
  } catch {
    return iso;
  }
}

export default function NotificationRow({ notification, onMarkRead }) {
  const { Icon, color, bg } = ICON_MAP[notification.alert_type] || {
    Icon: ShieldAlert,
    color: "text-slate-600 dark:text-slate-400",
    bg: "bg-slate-500/10",
  };

  return (
    <div
      data-testid="notification-row"
      className={cn(
        "flex gap-4 px-6 py-5 transition-all",
        !notification.read && "border-l-2 border-cyan-400"
      )}
    >
      {/* Icon */}
      <div className={cn("shrink-0 h-8 w-8 rounded-lg flex items-center justify-center", bg)}>
        <Icon className={cn("w-4 h-4", color)} />
      </div>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-4">
          <div className="min-w-0">
            <p className="text-sm font-medium text-slate-900 dark:text-white truncate">{notification.title}</p>
            <p className="text-xs text-slate-600 dark:text-slate-400 mt-0.5 truncate">{notification.message}</p>
            {/* ST-03 (BLG-FE-318, v9.18): only a not_sent row says so (notifications.md v0.13);
                sent, not_requested and pending show nothing. */}
            {notification.delivery_status === "not_sent" && (
              <p
                data-testid="notification-not-sent"
                className="mt-1 flex items-center gap-1 text-xs text-app-warning"
              >
                <AlertTriangle className="w-3 h-3 shrink-0" aria-hidden="true" />
                {notification.delivery_reason === "telegram_not_configured"
                  ? "Not sent: Telegram not configured"
                  : "Not sent: Telegram delivery failed"}
              </p>
            )}
          </div>
          <span
            className="text-xs text-slate-600 dark:text-slate-400 shrink-0 mt-0.5 cursor-default"
            title={notification.created_at}
          >
            {relativeTime(notification.created_at)}
          </span>
        </div>

        <div className="mt-2 flex items-center gap-3">
          {!notification.read && (
            <button
              onClick={onMarkRead}
              className="text-xs text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors"
            >
              Mark as read
            </button>
          )}
          {/* ST-09 (BLG-BE-84, EPIC-02, v8.8): alert-notification-to-trade-plan
              UI path — passes the triggering price_alerts row's id through so
              the created plan records real alert-to-trade provenance
              (data_model.md DS-15). Only shown when the notification carries
              both a ticker and the alert's id (custom_price_alert context). */}
          {notification.alert_type === "custom_price_alert" &&
            notification.context?.ticker &&
            notification.context?.price_alert_id && (
              <Link
                to={
                  `${createPageUrl("TradePlan")}?ticker=${encodeURIComponent(notification.context.ticker)}` +
                  // price_alerts has no market column (ticker-only) — infer
                  // from the same .L-suffix convention used elsewhere
                  // (e.g. routers/research.py::get_research).
                  `&market=${notification.context.ticker.toUpperCase().endsWith(".L") ? "UK" : "US"}` +
                  `&price_alert_id=${encodeURIComponent(notification.context.price_alert_id)}`
                }
                className="text-xs text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors"
              >
                Create Trade Plan
              </Link>
            )}
          {/* ST-04 (EPIC-01, v9.6, BLG-FEAT-98): re-entry to the reflection modal. Trade
              History opens the existing TradeReflectionModal for ?reflect={trade_id}.
              Design: docs/design/2026-09-21__release-v9.6/reflection-reminder/decision_record.md §2.2 */}
          {notification.alert_type === "reflection_reminder" && notification.context?.trade_id && (
            <Link
              to={`${createPageUrl("TradeHistory")}?reflect=${encodeURIComponent(notification.context.trade_id)}`}
              className="text-xs text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors"
            >
              Write reflection
            </Link>
          )}
          {/* ST-32 (EPIC-05, v9.19, BLG-BE-231): notifications.md §Split to Confirm Row.
              Positions opens the split dialog for ?split={position_id} while the split is
              pending, and highlights the row once it is confirmed (positions.md §Split Deep Link). */}
          {notification.alert_type === "split_to_confirm" && notification.context?.position_id && (
            <Link
              to={`${createPageUrl("Positions")}?split=${encodeURIComponent(notification.context.position_id)}`}
              data-testid="notification-split-link"
              className="text-xs text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors"
            >
              Review on Positions
            </Link>
          )}
          {notification._error && (
            <span className="text-xs text-rose-700 dark:text-rose-400">Failed to mark as read.</span>
          )}
        </div>
      </div>
    </div>
  );
}
