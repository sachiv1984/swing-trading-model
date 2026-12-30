import { Inbox } from "lucide-react";
import DashboardCard from "./DashboardCard";
import { usePositionsQuery } from "../../../hooks/useSharedQueries";
import { isInGrace } from "../../../lib/positionUrgency";

export default function OpenPositionsCard() {
  // ST-14 (BLG-FE-316): the shared GET /positions query.
  const { data, isLoading, error } = usePositionsQuery();

  const positions = Array.isArray(data) ? data : [];
  const open = positions.filter(p => p.status === "open" || p.status === "ACTIVE" || p.status === "GRACE");
  const profitable = open.filter(p => (p.pnl ?? 0) > 0).length;
  const losing = open.filter(p => (p.pnl ?? 0) < 0).length;
  // dashboard.md v4.4 §4B (ST-10, BLG-FE-308): the one grace definition, over
  // the same GET /positions rows Card 3 and Positions to Watch count (that
  // endpoint returns open positions only).
  const grace = positions.filter(isInGrace).length;

  return (
    <DashboardCard
      foldKey="open-positions"
      headingLevel={2}
      title="Open Positions"
      to="/Positions"
      isLoading={isLoading}
      error={error}
      empty={open.length === 0}
      emptyIcon={<Inbox className="w-8 h-8 text-slate-600" />}
      emptyHeading="No open positions"
      emptyBody="Open a position to see it here."
    >
      <p className="text-4xl font-bold text-app-fg mb-2">{open.length}</p>
      <div className="flex flex-wrap gap-x-3 gap-y-1 text-sm text-app-muted">
        {profitable > 0 && <span className="text-app-positive">{profitable} profitable</span>}
        {losing > 0 && <span className="text-app-negative">{losing} losing</span>}
        {grace > 0 && <span className="text-app-warning">{grace} in grace</span>}
      </div>
    </DashboardCard>
  );
}
