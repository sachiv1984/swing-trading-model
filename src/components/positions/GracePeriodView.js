/**
 * GracePeriodView — ST-04 (BLG-FE-257, EPIC-01, v9.17)
 *
 * The only component in the app that renders per-position grace detail. It is
 * the expanded content of the Positions warning strip's grace entry; Dashboard
 * Card 3 and the Risk Dashboard Grace panel show a count and link here
 * (/Positions?grace=open).
 *
 * Spec: docs/specs/frontend/pages/positions.md v2.45 §Grace Period View
 * Design: docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md §5
 *
 * Lists every open position in grace (grace_period === true from GET /positions),
 * joined to GET /positions/grace-period-alerts for the trade plan summary.
 * Order: grace_days_remaining ascending, then ticker A–Z. No dismiss.
 * Display-only (§13): no recommendation; the user decides.
 */

import { Link } from "react-router-dom";
import { cn } from "../../lib/utils";
import { createPageUrl } from "../../utils";
import { GRACE_PERIOD_DAYS } from "../../constants/strategy";
import { graceDayNumber } from "../../lib/positionUrgency";
import { graceSentence } from "../../lib/graceView";

const hasDays = (d) => d !== null && d !== undefined;

function GraceRow({ row }) {
  const daysLeft = row.grace_days_remaining;
  const day = graceDayNumber(daysLeft);
  const urgent = hasDays(daysLeft) && daysLeft <= 2;
  const tp = row.trade_plan_summary;
  return (
    <li
      data-testid={`grace-row-${row.id}`}
      className={cn(
        "rounded-lg border border-app-line border-l-4 px-4 py-3",
        urgent ? "border-l-amber-500" : "border-l-transparent"
      )}
    >
      <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
        <Link
          to={`${createPageUrl("Positions")}?position=${encodeURIComponent(row.id)}`}
          className="font-semibold text-app-fg underline-offset-2 hover:underline"
          aria-label={`Open ${row.ticker} on Positions`}
        >
          {row.ticker}
        </Link>
        {day !== null && (
          <span
            data-testid="grace-alert-day-label"
            className={cn("text-xs font-medium", urgent ? "text-app-warning" : "text-app-muted")}
          >
            Day {day} of {GRACE_PERIOD_DAYS}
          </span>
        )}
      </div>
      <p className="text-sm text-app-fg mt-1">{graceSentence(daysLeft)}</p>
      {!row.planKnown ? null : tp ? (
        <div className="mt-2 text-xs text-app-fg space-y-0.5" data-testid="grace-row-plan">
          {tp.setup_thesis && (
            <div>
              <span className="text-app-muted">Thesis: </span>
              "{tp.setup_thesis.slice(0, 120)}{tp.setup_thesis.length > 120 ? "…" : ""}"
            </div>
          )}
          {tp.stop_level != null && <div><span className="text-app-muted">Stop: </span>{tp.stop_level}</div>}
          {tp.r_target != null && <div><span className="text-app-muted">R-target: </span>{tp.r_target}R</div>}
        </div>
      ) : (
        <p className="text-xs text-app-muted mt-1">No trade plan linked.</p>
      )}
      {row.trade_plan_id && (
        <Link
          to={`/TradePlan?edit=${encodeURIComponent(row.trade_plan_id)}&ticker=${encodeURIComponent(row.ticker)}`}
          className="inline-block mt-2 text-xs text-app-fg underline hover:no-underline"
        >
          View Trade Plan<span aria-hidden="true"> →</span>
        </Link>
      )}
    </li>
  );
}

export default function GracePeriodView({ rows }) {
  return (
    <ul data-testid="grace-period-view" className="space-y-2">
      {rows.map((row) => <GraceRow key={row.id} row={row} />)}
    </ul>
  );
}
