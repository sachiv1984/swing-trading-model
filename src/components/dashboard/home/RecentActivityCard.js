import { useQuery } from "@tanstack/react-query";
import { formatDistanceToNow } from "date-fns";
import { Activity } from "lucide-react";
import { api } from "../../../api/base44Client";
import DashboardCard from "./DashboardCard";
import { formatR } from "../../../lib/format";

function activityLabel(t) {
  if (t.exit_date || t.status === "closed") {
    const r = t.r_multiple != null ? t.r_multiple : null;
    return {
      label: `${t.ticker} closed`,
      detail: r != null ? `(${formatR(r)})` : "",
      date: t.exit_date ?? t.updated_date,
    };
  }
  // ST-09 (BLG-BE-205, v9.17): the "Stop updated" branch read stop_updated_date,
  // which no API sends. Stop moves are shown in the Today list's Stops moved
  // group (dashboard.md §1B).
  return { label: `${t.ticker} opened`, detail: "", date: t.entry_date ?? t.created_date };
}

export default function RecentActivityCard() {
  const { data, isLoading, error } = useQuery({
    queryKey: ["home-recent-activity"],
    queryFn: () => api.trades.list(),
    retry: 1,
  });

  const trades = Array.isArray(data) ? data : (data?.trades ?? data?.data ?? []);
  const recent = [...trades]
    .sort((a, b) => new Date(b.exit_date ?? b.updated_date ?? b.entry_date) - new Date(a.exit_date ?? a.updated_date ?? a.entry_date))
    .slice(0, 5);

  return (
    <DashboardCard
      foldKey="recent-activity"
      headingLevel={2}
      title="Recent Activity"
      to="/TradeHistory"
      isLoading={isLoading}
      error={error}
      empty={recent.length === 0}
      emptyIcon={<Activity className="w-8 h-8 text-slate-600" />}
      emptyHeading="No recent activity"
      emptyBody="Trades and stop updates will appear here."
    >
      <ul className="space-y-2">
        {recent.map((t, i) => {
          const { label, detail, date } = activityLabel(t);
          const ago = date ? formatDistanceToNow(new Date(date), { addSuffix: true }) : "";
          return (
            <li key={t.id ?? i} className="flex items-start justify-between gap-2">
              <span className="text-sm text-slate-800 dark:text-slate-200 truncate">
                {label} <span className="text-slate-600 dark:text-slate-400">{detail}</span>
              </span>
              <span className="text-xs text-slate-600 dark:text-slate-400 whitespace-nowrap shrink-0">{ago}</span>
            </li>
          );
        })}
      </ul>
    </DashboardCard>
  );
}
