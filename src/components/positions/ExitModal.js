import { useEffect, useId, useMemo, useRef, useState } from "react";
import {Dialog,DialogContent,DialogHeader,DialogTitle,DialogFooter,DialogDescription,} from "../ui/dialog";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { Label } from "../ui/label";
import { Textarea } from "../ui/textarea";
import {Select,SelectContent,SelectItem,SelectTrigger,SelectValue,} from "../ui/select";
import { AlertTriangle, Info } from "lucide-react";
import { getExitCondition, exitPreselectNote } from "../../lib/exitCondition";
import { EXIT_REASONS, EXIT_REASON_VALUES, EXIT_REASON_MANUAL } from "../../constants/exitReasons";
import { useQuery } from "@tanstack/react-query";
import { base44 } from "../../api/base44Client";
import { cn } from "../../lib/utils";
import { formatCurrency, formatPercent, currencyForMarket } from "../../lib/format";
import { todayLocal } from "../../lib/localDate";
import { exitFailureKind, newExitIdempotencyKey } from "../../lib/exitIdempotencyKey";
import ErrorSummary, { FieldError, fieldErrorProps } from "../ui/ErrorSummary";

// Optional props (v9.13 ST-01, positions.md §Daily Position Monitor Exit Queue):
//   preselect — { reason, note }: explicit Exit Reason pre-selection that
//               overrides getExitCondition() for this open (Monitor queue).
//   queue     — { index, total }: 1-based queue position; the description
//               shows "Exit {i} of {n}…" when total > 1.
// If onConfirm returns a promise, the modal waits for it: the button reads
// "Exiting…" while in flight, and a rejection keeps the modal open with an
// inline error so the user can retry.
export default function ExitModal({ position, open, onClose, onConfirm, preselect = null, queue = null }) {
  // ST-02 (BLG-FE-312, v9.18): label/input ids are per instance, because
  // ExitModal is mounted by both Positions and DailyMonitor.
  const fieldId = useId();
  // Unconditional hooks
  const [exitData, setExitData] = useState({
    shares: "",
    exit_price: "",
    exit_reason: EXIT_REASON_MANUAL,
    exit_fx_rate: 1,
    exit_date: todayLocal(),
    exit_note: "" // ✅ NEW: Exit note field
  });
  const [preselectedReason, setPreselectedReason] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  // ST-21 (BLG-BE-228, v9.19): one key per open, sent with every submit from
  // it, so a repeated submit (a double click, a retry after a lost response)
  // is recorded once (position_endpoints.md, POST /positions/{id}/exit).
  const [idempotencyKey, setIdempotencyKey] = useState(() => newExitIdempotencyKey());
  const uncertainSeen = useRef(false);
  // ST-05 (BLG-FE-342, v9.20; form-errors decision record §3.1): Confirm Exit
  // stays enabled; a blocked submit shows the messages and the summary, then
  // they update live as the user types.
  const [attempted, setAttempted] = useState(false);
  const [focusSummary, setFocusSummary] = useState(0);
  const summaryRef = useRef(null);
  useEffect(() => {
    if (focusSummary && summaryRef.current) summaryRef.current.focus();
  }, [focusSummary]);

  // Seed/reset when position changes
  useEffect(() => {
    if (!position) return;
    setSubmitting(false);
    setSubmitError(null);
    setAttempted(false);
    setIdempotencyKey(newExitIdempotencyKey());
    uncertainSeen.current = false;
    const preselected = preselect?.reason || getExitCondition(position).reason;
    setPreselectedReason(preselected);
    setExitData({
      shares: String(position.shares ?? ""),
      // Use current_price_native for display (shows USD for US stocks, GBP for UK)
      exit_price: String(
        position.current_price_native ?? position.current_price ?? ""
      ),
      exit_reason: preselected || EXIT_REASON_MANUAL,
      exit_fx_rate:
        position.market === "US"
          ? position.live_fx_rate ?? position.fx_rate ?? 1.27
          : 1,
      exit_date: todayLocal(),
      exit_note: "" // ✅ NEW: Reset exit note
    });
    // preselect is read only when the position changes (a new open).
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [position]);

  // Load settings
  const { data: settings } = useQuery({
    queryKey: ["settings"],
    queryFn: () => base44.entities.Settings.list(),
    // No initialData: with the app-wide 30 s staleTime (v9.19 ST-14) a seeded
    // [] would count as fresh and GET /settings would never run.
  });

  const settingsData = useMemo(() => {
    return settings && settings[0]
      ? settings[0]
      : {
          uk_commission: 9.95,
          us_commission: 0,
          stamp_duty_rate: 0.005,
          fx_fee_rate: 0.0015,
        };
  }, [settings]);

  // Derived values (guarded)
  const currencySymbol = position && position.market === "UK" ? "£" : "$";
  const exitCurrency = position ? currencyForMarket(position.market) : "GBP";

  const exitPrice = Number(exitData.exit_price) || 0;
  const exitShares = Number(exitData.shares) || 0;
  const exitFxRate = Number(exitData.exit_fx_rate) || 1;

  // Validation logic
  const isValidShares =
    !!position && exitShares > 0 && exitShares <= Number(position.shares || 0);
  const isValidPrice = exitPrice > 0;
  const rawFxRate = Number(exitData.exit_fx_rate);
  const isValidFxRate =
    !position || position.market !== "US" ||
    (String(exitData.exit_fx_rate).trim() !== "" && Number.isFinite(rawFxRate) && rawFxRate > 0);
  const canSubmit = !!position && isValidShares && isValidPrice && isValidFxRate && !submitting;

  const sharesId = `${fieldId}-shares`;
  const priceId = `${fieldId}-price`;
  const fxId = `${fieldId}-fx-rate`;
  const fieldErrors = {
    [sharesId]: position && !isValidShares ? `Enter between 0.01 and ${position.shares} shares.` : null,
    [priceId]: position && !isValidPrice ? "Enter an exit price above 0." : null,
    [fxId]: position && !isValidFxRate ? "Enter the FX rate (USD per £1) to save a US exit." : null,
  };
  const shownError = (id) => (attempted ? fieldErrors[id] : null);
  const summaryErrors = attempted
    ? [sharesId, priceId, fxId].filter((id) => fieldErrors[id]).map((id) => ({ fieldId: id, message: fieldErrors[id] }))
    : [];

  // === EXIT PROCEEDS CALCULATION ===
  
  // For US stocks: Calculate in USD first, then convert to GBP
  // For UK stocks: Calculate directly in GBP
  let grossProceeds, commission, fxFee, netProceeds, netProceedsGBP;
  
  if (position && position.market === "US") {
    // US Stock Exit Calculation
    // 1. Calculate gross proceeds in USD
    grossProceeds = exitPrice * exitShares; // USD
    
    // 2. Commission (from settings, usually $0 for US stocks)
    commission = Number(settingsData.us_commission || 0); // USD
    
    // 3. FX Fee: 0.15% of gross proceeds in USD
    fxFee = grossProceeds * Number(settingsData.fx_fee_rate || 0.0015); // USD
    
    // 4. Net proceeds in USD
    const netProceedsUSD = grossProceeds - commission - fxFee; // USD
    
    // 5. Convert to GBP using user's FX rate
    netProceedsGBP = netProceedsUSD / exitFxRate; // GBP
    
    // For display purposes
    netProceeds = netProceedsUSD; // Keep USD for breakdown display
    
  } else if (position) {
    // UK Stock Exit Calculation
    grossProceeds = exitPrice * exitShares; // GBP
    commission = Number(settingsData.uk_commission || 0); // GBP
    fxFee = 0; // No FX fee for UK stocks
    netProceeds = grossProceeds - commission; // GBP
    netProceedsGBP = netProceeds; // Already in GBP
  }

  // === ENTRY COST CALCULATION - FIXED FOR MISSING total_cost ===
  
  // CRITICAL: position object doesn't have total_cost field!
  // We need to calculate it from entry_price and shares
  
  let totalPositionCost = 0;
  
  if (position) {
    if (position.total_cost !== undefined) {
      // If total_cost exists, use it
      totalPositionCost = Number(position.total_cost);
    } else {
      // Calculate entry cost from entry_price, shares, and fees
      const entryPrice = Number(position.entry_price || 0); // In native currency
      const shares = Number(position.shares || 0);
      const entryFxRate = Number(position.fx_rate || 1);
      
      if (position.market === "US") {
        // US Stock: entry_price is in USD, need to convert to GBP
        const grossCostUSD = entryPrice * shares;
        const entryCommission = Number(settingsData.us_commission || 0);
        const entryFxFee = grossCostUSD * Number(settingsData.fx_fee_rate || 0.0015);
        const totalCostUSD = grossCostUSD + entryCommission + entryFxFee;
        
        // Convert to GBP using ENTRY fx_rate
        totalPositionCost = totalCostUSD / entryFxRate;
      } else {
        // UK Stock: entry_price is in GBP
        const grossCostGBP = entryPrice * shares;
        const entryCommission = Number(settingsData.uk_commission || 0);
        const stampDuty = grossCostGBP * Number(settingsData.stamp_duty_rate || 0.005);
        totalPositionCost = grossCostGBP + entryCommission + stampDuty;
      }
    }
  }
  
  const totalPositionShares = position ? Number(position.shares || 0) : 0;
  
  console.log('Entry cost calculation:', {
    totalPositionCost,
    totalPositionShares,
    exitShares,
    entryPrice: position?.entry_price,
    entryFxRate: position?.fx_rate,
    market: position?.market,
    calculatedFromFields: !position?.total_cost
  });
  
  // Calculate cost per share (this includes all entry fees distributed across shares)
  const costPerShare = totalPositionShares > 0 
    ? totalPositionCost / totalPositionShares 
    : 0;
  
  // Calculate entry cost for just the shares being exited
  const entryCostForExitShares = costPerShare * exitShares;

  // === P&L CALCULATION ===
  
  // P&L = Net Proceeds (GBP) - Entry Cost (GBP)
  const pnl = netProceedsGBP - entryCostForExitShares;
  const pnlPercent =
    entryCostForExitShares > 0
      ? (pnl / entryCostForExitShares) * 100
      : 0;

  // Actions - FIX: Ensure proper number conversion and validation
  const handleConfirm = async () => {
    if (!position || submitting) return;
    if (!canSubmit) {
      setAttempted(true);
      setFocusSummary((n) => n + 1);
      return;
    }
    
    // Parse and validate numbers explicitly
    const parsedShares = parseFloat(exitData.shares);
    const parsedPrice = parseFloat(exitData.exit_price);
    const parsedFxRate = parseFloat(exitData.exit_fx_rate);
    
    // Double check validation
    if (isNaN(parsedShares) || parsedShares <= 0) {
      console.error("Invalid shares:", exitData.shares);
      return;
    }
    
    if (isNaN(parsedPrice) || parsedPrice <= 0) {
      console.error("Invalid price:", exitData.exit_price);
      return;
    }
    
    // Build payload
    const exitPayload = {
      position_id: position.id,
      idempotency_key: idempotencyKey,
      shares: parsedShares,
      exit_price: parsedPrice,
      exit_reason: exitData.exit_reason,
      exit_date: exitData.exit_date,
      exit_note: exitData.exit_note || null // ✅ NEW: Include exit note
    };

    // Only include exit_fx_rate if it's a US position and has a valid value
    if (position.market === "US") {
      if (isNaN(parsedFxRate) || parsedFxRate <= 0) {
        console.error("Invalid FX rate for US position:", exitData.exit_fx_rate);
        return;
      }
      exitPayload.exit_fx_rate = parsedFxRate;
    }

    console.log("Sending exit payload:", exitPayload);
    const result = onConfirm(exitPayload);
    if (!result || typeof result.then !== "function") return;

    setSubmitting(true);
    setSubmitError(null);
    try {
      await result;
    } catch (error) {
      const detail = error?.data?.detail;
      if (exitFailureKind(error) === "uncertain") uncertainSeen.current = true;
      setSubmitError({
        ticker: position.ticker,
        detail: typeof detail === "string" && detail.trim() ? detail : null,
        // After an uncertain failure in this open, a later 4xx (e.g. "already
        // closed") can follow a recorded exit, so "Nothing was changed" is
        // never claimed again in this open.
        kind: uncertainSeen.current && exitFailureKind(error) === "certain" ? "uncertain" : exitFailureKind(error),
      });
    } finally {
      setSubmitting(false);
    }
  };

  const preselectNote = preselect?.note || (position ? exitPreselectNote(position) : null);

  return (
    <Dialog open={open} onOpenChange={onClose}>
      {/* GRID SHELL so the body row always scrolls */}
      <DialogContent className="bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white max-w-md max-h-[90vh] grid grid-rows-[auto_1fr_auto]">
        {/* Row 1: Header */}
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2 text-rose-700 dark:text-rose-400">
            <AlertTriangle className="w-5 h-5" />
            Exit Position
          </DialogTitle>
          <DialogDescription className="text-slate-600 dark:text-slate-400">
            {position && queue && queue.total > 1 ? (
              <span data-testid="exit-queue-progress">
                Exit {queue.index} of {queue.total} from the Daily Position Monitor. You are about to close your position in {position.ticker}.
              </span>
            ) : position ? (
              <>You are about to close your position in {position.ticker}</>
            ) : (
              <>No position selected</>
            )}
          </DialogDescription>
        </DialogHeader>

        {/* Row 2: Scrollable body */}
        <div className="space-y-4 py-4 overflow-y-auto min-h-0">
          {!position ? null : (
            <>
              {submitError && (
                <div
                  role="alert"
                  data-testid="exit-error"
                  className="flex items-start gap-2 p-3 rounded-lg border text-sm text-rose-700 dark:text-rose-400 bg-rose-50 dark:bg-rose-500/10 border-rose-200 dark:border-rose-500/30"
                >
                  <AlertTriangle className="w-4 h-4 mt-0.5 shrink-0" aria-hidden="true" />
                  <div>
                    {submitError.kind === "reused" && (
                      <p>An exit for {submitError.ticker} was already recorded from this dialog, with different details. Close this dialog and check Positions before recording another exit.</p>
                    )}
                    {submitError.kind === "certain" && (
                      <p>Could not record the exit for {submitError.ticker}. Nothing was changed for this position.</p>
                    )}
                    {submitError.kind === "uncertain" && (
                      <p>The exit for {submitError.ticker} may not have been recorded. Confirm again to finish it: an exit already recorded will not be recorded twice.</p>
                    )}
                    {submitError.detail && submitError.kind !== "reused" && <p>{submitError.detail}</p>}
                  </div>
                </div>
              )}

              <ErrorSummary errors={summaryErrors} summaryRef={summaryRef} testId="exit-error-summary" />

              {/* Top summary */}
              <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700/50 grid grid-cols-3 gap-3 text-center">
                <div>
                  <div className="text-xs text-slate-600 dark:text-slate-400">Ticker</div>
                  <div className="font-medium text-slate-900 dark:text-white">{position.ticker}</div>
                </div>
                <div>
                  <div className="text-xs text-slate-600 dark:text-slate-400">Total Shares</div>
                  <div className="font-medium text-slate-900 dark:text-white">{position.shares}</div>
                </div>
                <div>
                  <div className="text-xs text-slate-600 dark:text-slate-400">Entry Price</div>
                  <div className="font-medium text-slate-900 dark:text-white">
                    {formatCurrency(Number(position.entry_price || 0), { currency: exitCurrency })}
                  </div>
                </div>
              </div>

              {/* Form */}
              <div className="space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <Label htmlFor={`${fieldId}-shares`} className="text-xs text-slate-600 dark:text-slate-400">Shares to Exit</Label>
                    <Input
                      id={sharesId}
                      {...fieldErrorProps(sharesId, shownError(sharesId))}
                      type="number"
                      step="0.01"
                      min="0.01"
                      max={position.shares}
                      value={exitData.shares}
                      onChange={(e) =>
                        setExitData({ ...exitData, shares: e.target.value })
                      }
                      className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white h-9"
                    />
                    <FieldError fieldId={sharesId} message={shownError(sharesId)} />
                  </div>
                  <div className="space-y-1">
                    <Label htmlFor={`${fieldId}-price`} className="text-xs text-slate-600 dark:text-slate-400">
                      Exit Price ({currencySymbol})
                    </Label>
                    <Input
                      id={priceId}
                      {...fieldErrorProps(priceId, shownError(priceId))}
                      type="number"
                      step="0.01"
                      min="0.01"
                      value={exitData.exit_price}
                      onChange={(e) =>
                        setExitData({ ...exitData, exit_price: e.target.value })
                      }
                      className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white h-9"
                    />
                    <FieldError fieldId={priceId} message={shownError(priceId)} />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-3">
                  <div className="space-y-1">
                    <Label htmlFor={`${fieldId}-date`} className="text-xs text-slate-600 dark:text-slate-400">Exit Date</Label>
                    <Input
                      id={`${fieldId}-date`}
                      type="date"
                      value={exitData.exit_date}
                      onChange={(e) =>
                        setExitData({ ...exitData, exit_date: e.target.value })
                      }
                      className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white h-9"
                    />
                  </div>
                  {position.market === "US" ? (
                    <div className="space-y-1">
                      {/* ST-03 (BLG-FE-246, v9.15): one FX label and hint on every FX input */}
                      <Label htmlFor={`${fieldId}-fx-rate`} className="text-xs text-slate-600 dark:text-slate-400">FX rate — USD per £1 (GBP/USD)</Label>
                      <Input
                        id={fxId}
                        {...fieldErrorProps(fxId, shownError(fxId), `${fieldId}-fx-rate-hint`)}
                        type="number"
                        step="0.0001"
                        min="0.0001"
                        value={exitData.exit_fx_rate}
                        onChange={(e) =>
                          setExitData({
                            ...exitData,
                            exit_fx_rate: e.target.value,
                          })
                        }
                        className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white h-9"
                      />
                      <p id={`${fieldId}-fx-rate-hint`} data-testid="fx-rate-hint" className="text-xs text-slate-600 dark:text-slate-400">How many US dollars £1 buys.</p>
                      <FieldError fieldId={fxId} message={shownError(fxId)} />
                    </div>
                  ) : null}
                </div>

                <div className="space-y-1">
                  <Label htmlFor={`${fieldId}-reason`} className="text-xs text-slate-600 dark:text-slate-400">Exit Reason</Label>
                  <Select
                    value={exitData.exit_reason}
                    onValueChange={(value) =>
                      setExitData({ ...exitData, exit_reason: value })
                    }
                  >
                    <SelectTrigger id={`${fieldId}-reason`} data-testid="exit-reason-select" className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-slate-900 dark:text-white h-9">
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent className="bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                      {EXIT_REASON_VALUES.map((value) => (
                        <SelectItem key={value} value={value}>{EXIT_REASONS[value].label}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  {preselectedReason && exitData.exit_reason === preselectedReason && (
                    <p
                      data-testid="exit-reason-preselect-note"
                      className="flex items-start gap-1 text-xs text-slate-600 dark:text-slate-400"
                    >
                      <Info className="w-3 h-3 mt-0.5 shrink-0" aria-hidden="true" />
                      <span>{preselectNote}</span>
                    </p>
                  )}
                </div>

                {/* ✅ NEW: Exit Note Field */}
                <div className="space-y-1">
                  <Label htmlFor={`${fieldId}-note`} className="text-xs text-slate-600 dark:text-slate-400">Exit Note (Optional)</Label>
                  <Textarea
                    id={`${fieldId}-note`}
                    value={exitData.exit_note}
                    onChange={(e) => {
                      if (e.target.value.length <= 500) {
                        setExitData({ ...exitData, exit_note: e.target.value });
                      }
                    }}
                    placeholder="How did the trade play out? What did you learn?"
                    className="bg-slate-100 dark:bg-slate-800/50 border-slate-200 dark:border-slate-700 text-app-fg placeholder:text-slate-600 dark:placeholder:text-slate-400 focus:border-cyan-500/50 resize-none"
                    rows={3}
                  />
                  <div className="flex justify-end">
                    <span className={cn(
                      "text-xs",
                      exitData.exit_note.length > 450 ? "text-rose-700 dark:text-rose-400" : "text-slate-600 dark:text-slate-400"
                    )}>
                      {exitData.exit_note.length}/500
                    </span>
                  </div>
                </div>
              </div>

              {/* Breakdown */}
              {exitData.exit_price && exitData.shares ? (
                <div className="p-3 rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700/50 space-y-2">
                  {/* ST-34 (BLG-QA-281): solid in dark (was slate-800/50) so axe can decide
                      the fee text when it is scrolled out of view (slate-400 5.71:1). */}
                  <p className="text-xs font-semibold text-slate-700 dark:text-slate-300 mb-2">
                    Exit Cost Breakdown
                  </p>

                  <div className="space-y-1.5 text-xs">
                    <div className="flex justify-between">
                      <span className="text-slate-600 dark:text-slate-400">
                        Gross Value {position.market === "US" ? "(USD)" : ""}
                      </span>
                      <span className="text-slate-900 dark:text-white">
                        {formatCurrency(grossProceeds, { currency: exitCurrency })}
                      </span>
                    </div>

                    {/* ALWAYS show commission (even if $0.00) */}
                    <div className="flex justify-between">
                      <span className="text-slate-600 dark:text-slate-400">Commission</span>
                      <span className={commission > 0 ? "text-rose-700 dark:text-rose-400" : "text-slate-600 dark:text-slate-400"}>
                        {commission > 0 ? "-" : ""}
                        {formatCurrency(commission, { currency: exitCurrency })}
                      </span>
                    </div>

                    {/* Show FX fee for US stocks */}
                    {position.market === "US" && (
                      <div className="flex justify-between">
                        <span className="text-slate-600 dark:text-slate-400">FX Fee (0.15%)</span>
                        <span className="text-rose-700 dark:text-rose-400">
                          -{formatCurrency(fxFee, { currency: "USD" })}
                        </span>
                      </div>
                    )}

                    {/* For US stocks, show USD net proceeds before conversion */}
                    {position.market === "US" && (
                      <>
                        <div className="flex justify-between">
                          <span className="text-slate-600 dark:text-slate-400">
                            Net Proceeds (USD)
                          </span>
                          <span className="text-slate-900 dark:text-white">
                            {formatCurrency(netProceeds, { currency: "USD" })}
                          </span>
                        </div>
                        {/* ST-34 review: no opacity (opacity-75 put this row at 3.8:1 in both themes). */}
                        <div className="flex justify-between text-xs">
                          <span className="text-slate-600 dark:text-slate-400">
                            @ 1.{(exitFxRate - 1).toFixed(4).substring(2)}
                          </span>
                          <span className="text-slate-600 dark:text-slate-400">
                            ÷ {exitFxRate.toFixed(4)} = GBP
                          </span>
                        </div>
                      </>
                    )}
                    
                    <div className="flex justify-between pt-1.5 border-t border-slate-200 dark:border-slate-700 font-medium">
                      <span className="text-slate-700 dark:text-slate-300">Net Proceeds (GBP)</span>
                      <span className="text-slate-900 dark:text-white">
                        {formatCurrency(netProceedsGBP)}
                      </span>
                    </div>
                  </div>

                  <div className="space-y-1.5 pt-2 border-t-2 border-slate-200 dark:border-slate-700 text-xs">
                    <div className="flex justify-between">
                      <span className="text-slate-600 dark:text-slate-400">Entry Cost (incl. fees)</span>
                      <span className="text-slate-900 dark:text-white">
                        {formatCurrency(entryCostForExitShares)}
                      </span>
                    </div>
                    <div className="flex justify-between font-bold pt-1.5 border-t border-slate-200 dark:border-slate-700">
                      <span className={pnl > 0 ? "text-emerald-700 dark:text-emerald-400" : pnl < 0 ? "text-rose-700 dark:text-rose-400" : "text-slate-700 dark:text-slate-300"}>
                        Realized P&L
                      </span>
                      <span className={pnl > 0 ? "text-emerald-700 dark:text-emerald-400" : pnl < 0 ? "text-rose-700 dark:text-rose-400" : "text-slate-700 dark:text-slate-300"}>
                        {formatCurrency(pnl, { signed: true })} ({formatPercent(pnlPercent, { signed: true })})
                      </span>
                    </div>
                  </div>
                </div>
              ) : null}
            </>
          )}
        </div>

        {/* Row 3: Footer */}
        <DialogFooter>
          <Button
            variant="ghost"
            onClick={onClose}
            className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800"
          >
            Cancel
          </Button>
          <Button
            onClick={handleConfirm}
            className="bg-rose-600 hover:bg-rose-700 text-white"
            disabled={submitting}
          >
            {submitting ? "Exiting…" : "Confirm Exit"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
