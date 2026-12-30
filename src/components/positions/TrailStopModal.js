import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "../../api/base44Client";
import { X } from "lucide-react";
import { Button } from "../ui/button";
import { formatCurrency, formatR, currencyForMarket } from "../../lib/format";
import { cn } from "../../lib/utils";
import { ATR_PERIOD_DAYS } from "../../constants/strategy";

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

// ---------------------------------------------------------------------------
// ST-03 (IT-03) — Trail Stop modal
// ST-10 (BLG-BE-159, v9.12): read-only. The Strategy Rules & System Intent Owner
// ruled (ESC-EXEC-20261013-06, Branch B) that a user may not set or raise a stop
// manually, so the modal compares the stored stop with the ATR trail and offers no
// apply action. It never proposes a lower stop (strategy_rules.md §7.3).
// Spec: positions.md v2.18 §Trail Stop Action.
// ---------------------------------------------------------------------------

export default function TrailStopModal({ position, onClose }) {
  const isEligible = position?.lifecycle_state === "PROFITABLE" || position?.lifecycle_state === "EXIT ZONE";
  const hasStop = position?.current_stop != null || position?.stop_price_native != null || position?.stop_price != null;
  // ST-02 (BLG-BE-103, v8.9): fallback before trailData loads — stop_price_native matches
  // currencySymbol (native); stop_price is GBP-converted and was the wrong basis here too.
  const stopValue = position?.current_stop ?? position?.stop_price_native ?? position?.stop_price;

  const modalCurrency = currencyForMarket(position?.market);

  const { data: trailData, isLoading, isError } = useQuery({
    queryKey: ["stopTrail", position?.id],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/positions/${position.id}/stop-trail`);
      if (!res.ok) throw new Error("Trail calculation failed");
      const json = await res.json();
      return json.data || json;
    },
    enabled: !!position?.id && isEligible && hasStop,
  });

  useEffect(() => {
    const onKeyDown = (e) => { if (e.key === "Escape") onClose(); };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [onClose]);

  const atrTrailStop = trailData?.atr_trail_stop;
  const trailDiff = trailData?.trail_difference;
  const trailR = trailData?.trail_r_terms;
  const isNegativeDiff = trailDiff != null && trailDiff < 0;
  const noRaise = trailDiff != null && trailDiff <= 0;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60" role="dialog" aria-modal="true" aria-labelledby="trail-stop-modal-title">
      <div className="w-full max-w-md rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 p-6 space-y-4 mx-4">
        <div className="flex items-center justify-between">
          <div>
            {/* ST-17 (BLG-FE-218, v9.15): read-only wording per positions.md v2.22 §Trail Stop Action */}
            <h2 id="trail-stop-modal-title" className="text-lg font-semibold text-app-fg">View Trail — {position?.ticker}</h2>
            <p className="text-xs text-slate-600 dark:text-slate-400">ATR-based stop trail calculation</p>
          </div>
          <button onClick={onClose} aria-label="Close" className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"><X className="w-5 h-5" /></button>
        </div>

        {isLoading && (
          <div className="space-y-3 animate-pulse">
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-3/4" />
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-2/3" />
            <div className="h-5 bg-slate-200 dark:bg-slate-700 rounded w-1/2" />
          </div>
        )}

        {isError && (
          <div className="text-sm text-app-negative">Unable to load trail calculation. Please try again.</div>
        )}

        {!isLoading && !isError && trailData && (
          <dl className="space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-600 dark:text-slate-400">Current Stop</dt>
              <dd className="text-app-fg font-medium">{formatCurrency(trailData.current_stop ?? stopValue ?? 0, { currency: modalCurrency })}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-600 dark:text-slate-400">ATR Trail Stop</dt>
              <dd className="text-app-fg font-medium">{formatCurrency(atrTrailStop, { currency: modalCurrency })}</dd>
            </div>
            {trailDiff != null && (
              <div className="flex justify-between">
                <dt className="text-slate-600 dark:text-slate-400">Difference vs current stop</dt>
                <dd className={cn("font-medium", isNegativeDiff ? "text-amber-700 dark:text-amber-400" : "text-app-positive")}>
                  {formatCurrency(trailDiff, { currency: modalCurrency, signed: true })}
                  {trailR != null && <span className="text-slate-600 dark:text-slate-400 ml-1">({formatR(trailR)})</span>}
                </dd>
              </div>
            )}
          </dl>
        )}

        {!isLoading && !isError && trailData && (
          <div className="space-y-2">
            <p className="text-xs text-slate-600 dark:text-slate-400">
              {/* ST-06 (BLG-BE-173, v9.15): no literal multiplier. ST-14 (BLG-FE-270, v9.22): covers a
                  price that has fallen below entry since the PROFITABLE state was stored. */}
              ATR trail stop = current price − (ATR multiplier × {ATR_PERIOD_DAYS}-day ATR). The multiplier depends on whether the position is in profit or at a loss. In profit, the stop is never below your entry price.
            </p>
            {noRaise && (
              <p data-testid="trail-stop-no-raise-note" className="text-xs text-slate-600 dark:text-slate-400">
                The ATR trail stop is at or below your current stop. Stops never move down, so there is nothing to apply.
              </p>
            )}
            <p data-testid="trail-stop-readonly-note" className="text-xs text-slate-600 dark:text-slate-400">
              The system updates stops automatically when positions load and each night. This view is for reference only.
            </p>
          </div>
        )}

        <div className="flex justify-end pt-2">
          <Button variant="outline" onClick={onClose}>
            Close
          </Button>
        </div>
      </div>
    </div>
  );
}
