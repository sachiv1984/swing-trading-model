import { AlertCircle, Loader2 } from "lucide-react";
import { Link } from "react-router-dom";
import { cn } from "../../../lib/utils";
import DataState from "../../ui/DataState";
import { useQuietDayFold } from "./QuietDay";

export default function DashboardCard({
  title,
  to,
  isLoading,
  error,
  empty,
  emptyIcon,
  emptyHeading,
  emptyBody,
  children,
  className,
  descriptions = [],
  foldKey,
  // ST-07 (BLG-FE-313, EPIC-01, v9.19): the title is a heading. Cards inside
  // Morning Briefing are h3 (the default); the four top-level cards (Open
  // Positions, Portfolio Heat, In Grace Today, Recent Activity) pass 2.
  // Ruling 2026-12-10, dashboard.md §Heading Outline. Tailwind's preflight
  // resets heading size, weight and margin, so the look is unchanged.
  headingLevel = 3,
}) {
  const Heading = headingLevel === 2 ? "h2" : "h3";
  if (process.env.NODE_ENV !== "production" && headingLevel !== 2 && headingLevel !== 3) {
    console.warn(`DashboardCard: headingLevel must be 2 or 3, got ${headingLevel}; using h3.`);
  }
  // dashboard.md v4.4 §3A (ST-09, BLG-UX-11): on the Dashboard, a card whose
  // data has loaded and is empty folds into the "Nothing to show" line.
  const hidden = useQuietDayFold(foldKey, { isLoading, error, empty });

  // ST-09 (BLG-FE-264, EPIC-03, v9.16): shell on the semantic colour tokens
  // (design_system.md v1.25 §Semantic Colour Tokens rule 5). The hover fill
  // keeps an explicit pair because tokens take no opacity modifier (rule 2).
  const content = (
    <div className={cn(
      "relative rounded-2xl bg-app-raised border border-app-line backdrop-blur-sm p-6 transition-all hover:border-slate-300 hover:bg-slate-50 dark:hover:border-slate-600/70 dark:hover:bg-slate-800/70 cursor-pointer h-full",
      className
    )}>
      <Heading className="text-xs text-app-muted uppercase tracking-wider mb-3">{title}</Heading>

      {isLoading && (
        <div className="flex justify-center py-4">
          <Loader2 className="w-5 h-5 animate-spin text-slate-500" />
        </div>
      )}

      {!isLoading && error && (
        <div className="flex items-center gap-2 text-app-negative">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span className="text-sm">Unable to load</span>
        </div>
      )}

      {!isLoading && !error && empty && (
        <DataState
          compact
          empty
          emptyIcon={emptyIcon}
          emptyHeading={emptyHeading}
          emptyBody={emptyBody}
        />
      )}

      {!isLoading && !error && !empty && children}
      {descriptions.map(({ id, text }) => (
        <span key={id} id={id} className="sr-only">{text}</span>
      ))}
    </div>
  );

  if (hidden) return null;

  const describedBy = descriptions.map(({ id }) => id).join(" ") || undefined;
  return to ? <Link to={to} className="block h-full" aria-describedby={describedBy}>{content}</Link> : content;
}
