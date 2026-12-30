import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { Button } from "../ui/button";
import { Badge } from "../ui/badge";
import { TrendingUp, TrendingDown, Bookmark, Award, CheckCircle2, Lock, XCircle, BookmarkCheck } from "lucide-react";
import { cn } from "../../lib/utils";
import { planThisUrl, PLAN_THIS_SIGNAL_STATUSES } from "../../lib/planThis";
import { formatCurrency, formatPercent, currencyForMarket } from "../../lib/format";

// ST-07 (BLG-FE-255, EPIC-02, v9.16): signals.md v0.9 §"Plan this" Action —
// secondary button after the primary CTA; opens an unsaved Trade Plan.
function PlanThisButton({ signal, className }) {
  if (!PLAN_THIS_SIGNAL_STATUSES.includes(signal.status)) return null;
  return (
    <Button
      asChild
      variant="outline"
      className={cn("border-slate-300 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 h-11 px-4", className)}
    >
      <Link
        to={planThisUrl({ ticker: signal.ticker, market: signal.market, price: signal.current_price, signalId: signal.id })}
        aria-label={`Plan this: ${signal.ticker}`}
        data-testid={`signal-plan-this-${signal.ticker}`}
      >
        Plan this
      </Link>
    </Button>
  );
}

export default function SignalCard({ signal, onAddToWatchlist, onDismiss, isAddingToWatchlist }) {
  const isUS = signal.market === "US";
  const isNew = signal.status === "new";
  const isEntered = signal.status === "entered";
  const isAlreadyHeld = signal.status === "already_held";
  const isDismissed = signal.status === "dismissed";
  const isWatchlisted = signal.status === "watchlisted";
  const isAllocationInsufficient = signal.status === "allocation_insufficient";

  const rankColors = {
    1: "from-yellow-500/20 to-amber-500/20 border-yellow-500/50 shadow-yellow-500/10",
    2: "dark:from-slate-300/20 dark:to-slate-400/20 border-slate-400/50 shadow-slate-400/10",
    3: "dark:from-slate-600/20 dark:to-slate-700/20 border-slate-300 dark:border-slate-600/40 shadow-slate-600/10",
    4: "dark:from-slate-600/20 dark:to-slate-700/20 border-slate-300 dark:border-slate-600/40 shadow-slate-600/10",
    5: "dark:from-slate-600/20 dark:to-slate-700/20 border-slate-300 dark:border-slate-600/40 shadow-slate-600/10"
  };

  const statusConfig = {
    new: {
      label: "New Signal",
      color: "bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 border-cyan-500/40"
    },
    entered: {
      label: "Entered",
      color: "bg-emerald-500/20 text-emerald-800 dark:text-emerald-400 border-emerald-500/40",
      icon: CheckCircle2
    },
    already_held: {
      label: "Already Held",
      color: "bg-slate-500/20 text-app-muted border-slate-300 dark:border-slate-500/40",
      icon: Lock
    },
    dismissed: {
      label: "Dismissed",
      color: "bg-red-500/20 text-red-800 dark:text-red-400 border-red-500/40",
      icon: XCircle
    },
    watchlisted: {
      label: "Added to Watchlist",
      color: "bg-violet-500/20 text-violet-800 dark:text-violet-400 border-violet-500/40",
      icon: BookmarkCheck
    },
    allocation_insufficient: {
      label: "Cannot Size",
      color: "bg-orange-500/20 text-orange-800 dark:text-orange-400 border-orange-500/40"
    },
    exit_rebalance: {
      label: "Month-End Exit",
      color: "bg-amber-500/20 text-amber-800 dark:text-amber-400 border-amber-500/40",
      icon: TrendingDown
    }
  };

  const status = statusConfig[signal.status] || statusConfig.new;
  const StatusIcon = status.icon;

  // Format shares display (show 2 decimal places for fractional)
  const formatShares = (shares) => {
    if (shares % 1 === 0) {
      return shares.toString(); // Whole number
    }
    return shares.toFixed(2); // Fractional with 2 decimals
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={(isNew || isWatchlisted) ? { scale: 1.02, y: -4 } : {}}
      transition={{ type: "spring", stiffness: 300, damping: 20 }}
      className={cn(
        "p-5 rounded-2xl border-2 backdrop-blur-sm transition-all",
        // ST-08 (v9.17): no fade for non-new signals; the status badge marks the
        // state (the same ruling as Trade Plans abandoned rows: a 60-80% fade
        // put the card text below WCAG AA in the light theme).
        isAllocationInsufficient && "border-orange-500/40",
        (isNew || isWatchlisted) && "hover:shadow-2xl",
        `bg-gradient-to-br ${rankColors[signal.rank] || rankColors[5]}`
      )}
    >
      {/* Header: Rank + Ticker + Status. ST-04 (v9.20, BLG-FE-347): wraps, so the
          status badge drops below a long ticker at 320 px instead of pushing
          the card sideways. */}
      <div className="flex flex-wrap items-start justify-between gap-2 mb-4">
        <div className="flex min-w-0 items-center gap-3">
          <div className={cn(
            "flex items-center justify-center w-12 h-12 rounded-xl font-bold text-lg shadow-lg",
            signal.rank === 1 && "bg-gradient-to-br from-yellow-400 to-amber-500 text-slate-900",
            signal.rank === 2 && "bg-white dark:bg-gradient-to-br dark:from-slate-300 dark:to-slate-400 text-slate-900",
            signal.rank >= 3 && "bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300"
          )}>
            {signal.rank === 1 ? <Award className="w-6 h-6" /> : signal.rank}
          </div>
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h3 className="text-3xl font-bold text-app-fg">{signal.ticker.replace(".L", "")}</h3>
              <span className="text-2xl">{isUS ? "🇺🇸" : "🇬🇧"}</span>
            </div>
            <p className="text-sm text-app-muted font-medium">{signal.market} Market</p>
          </div>
        </div>
        <Badge className={cn("border", status.color)}>
          {StatusIcon && <StatusIcon className="w-3 h-3 mr-1" />}
          {status.label}
        </Badge>
      </div>

      {/* Key Metrics Grid */}
      <div className="grid grid-cols-3 gap-3 mb-4">
        <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900/40 border border-app-line">
          <p className="text-xs text-app-muted mb-1">Momentum</p>
          <div className="flex items-center gap-1">
            <TrendingUp className="w-4 h-4 text-app-positive" />
            <p className="text-lg font-bold text-app-positive">
              {formatPercent(signal.momentum_percent, { signed: true })}
            </p>
          </div>
        </div>
        <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900/40 border border-app-line">
          <p className="text-xs text-app-muted mb-1">Price</p>
          <p className="text-lg font-bold text-app-fg">{formatCurrency(signal.current_price, { currency: currencyForMarket(signal.market) })}</p>
        </div>
        <div className="p-3 rounded-lg bg-slate-50 dark:bg-slate-900/40 border border-app-line">
          <p className="text-xs text-app-muted mb-1">Stop</p>
          <p className="text-lg font-bold text-app-negative">{formatCurrency(signal.initial_stop, { currency: currencyForMarket(signal.market) })}</p>
        </div>
      </div>

      {/* Position Details - Only for NEW signals */}
      {isNew && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: "auto" }}
          className="mb-4"
        >
          <div className="p-4 rounded-xl bg-gradient-to-br from-cyan-500/10 to-violet-500/10 border border-cyan-500/30">
            <p className="text-xs font-semibold text-cyan-700 dark:text-cyan-400 mb-3">POSITION DETAILS</p>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-xs text-app-muted mb-1">Suggested Shares</p>
                <p className="text-xl font-bold text-app-fg">{formatShares(signal.suggested_shares)}</p>
              </div>
              <div>
                <p className="text-xs text-app-muted mb-1">Total cost (incl. fees)</p>
                <p className="text-xl font-bold text-app-fg">{formatCurrency(signal.total_cost)}</p>
              </div>
            </div>
            <div className="mt-3 pt-3 border-t border-app-line">
              <p className="text-sm text-slate-700 dark:text-slate-300">
                Buy <span className="font-bold text-cyan-700 dark:text-cyan-400">{formatShares(signal.suggested_shares)} shares</span> at{" "}
                <span className="font-bold text-app-fg">{formatCurrency(signal.current_price, { currency: currencyForMarket(signal.market) })}</span>
              </p>
              <p className="text-xs text-app-muted mt-1">
                Stop distance: <span className="text-app-negative font-mono">{formatCurrency(signal.current_price - signal.initial_stop, { currency: currencyForMarket(signal.market) })}</span>
              </p>
              {signal.reason && (
                <p className="text-xs text-amber-700 dark:text-amber-400/80 mt-2">⚠ {signal.reason}</p>
              )}
            </div>
          </div>
        </motion.div>
      )}

      {/* Action Buttons - Only for NEW signals */}
      {/* ST-04 (EPIC-01, v9.20, BLG-FE-357): below sm the actions stack, full width,
          Add to Watchlist first, so a 320 px phone does not scroll sideways (1.4.10). */}
      {isNew && (
        <div className="flex flex-col gap-2 sm:flex-row">
          <Button
            onClick={() => onAddToWatchlist(signal)}
            disabled={isAddingToWatchlist}
            data-testid="add-to-watchlist-btn"
            className="flex-1 font-semibold h-11"
          >
            <Bookmark className="w-5 h-5 mr-2" />
            {isAddingToWatchlist ? "Adding…" : "Add to Watchlist"}
          </Button>
          <PlanThisButton signal={signal} />
          <Button
            onClick={() => onDismiss(signal.id)}
            variant="outline"
            className="border-slate-200 dark:border-slate-700 text-app-muted hover:text-app-fg hover:bg-slate-100 dark:hover:bg-slate-800 h-11 px-6"
          >
            Dismiss
          </Button>
        </div>
      )}

      {/* Watchlisted state */}
      {/* "Plan this" sits beside the banner; below sm it stacks (signals.md §"Plan this" Action) */}
      {isWatchlisted && (
        <div className="flex flex-col gap-2 sm:flex-row sm:items-stretch">
          <div
            data-testid={`signal-watchlisted-banner-${signal.ticker}`}
            className="flex flex-1 min-w-0 items-center justify-between gap-2 py-2 px-4 rounded-lg bg-violet-500/10 border border-violet-500/30"
          >
            <p className="text-sm text-violet-700 dark:text-violet-400 font-medium">◉ Added to Watchlist</p>
            <Link
              to="/Watchlist"
              data-testid="view-in-watchlist-link"
              className="text-sm text-violet-700 dark:text-violet-400 hover:text-violet-800 dark:hover:text-violet-300 underline font-medium"
            >
              View in Watchlist →
            </Link>
          </div>
          <PlanThisButton signal={signal} className="sm:h-auto sm:min-h-11" />
        </div>
      )}

      {/* Info messages for non-NEW, non-watchlisted signals */}
      {isEntered && (
        <div className="text-center py-2 px-4 rounded-lg bg-emerald-500/10 border border-emerald-500/30">
          <p className="text-sm text-app-positive font-medium">✓ Position successfully added</p>
        </div>
      )}

      {isAlreadyHeld && (
        <div className="text-center py-2 px-4 rounded-lg bg-slate-100 dark:bg-slate-700/30 border border-slate-300 dark:border-slate-600/30">
          <p className="text-sm text-app-muted">◉ You already hold this position</p>
        </div>
      )}

      {isDismissed && (
        <div className="text-center py-2 px-4 rounded-lg bg-red-500/10 border border-red-500/30">
          <p className="text-sm text-red-700 dark:text-red-400">✗ Signal dismissed</p>
        </div>
      )}

      {isAllocationInsufficient && (
        <div className="py-2 px-4 rounded-lg bg-orange-500/10 border border-orange-500/30">
          <p className="text-sm text-orange-700 dark:text-orange-400 font-medium">⚠ Allocation insufficient</p>
          {signal.reason && (
            <p className="text-xs text-orange-800 dark:text-orange-300/80 mt-1">{signal.reason}</p>
          )}
        </div>
      )}
    </motion.div>
  );
}
