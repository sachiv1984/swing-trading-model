import { useState } from "react";
import { ChevronDown, ChevronRight, Zap, Loader2 } from "lucide-react";
import { Button } from "../ui/button";
import { Input } from "../ui/input";
import { Label } from "../ui/label";
import { cn } from "../../lib/utils";
import { api } from "../../api/base44Client";
import { formatPercent } from "../../lib/format";
import { heatErrorReason, heatLevel, marketForTicker } from "../../lib/prospectiveHeat";

const EMPTY_FORM = { ticker: "", shares: "", entry_price: "", stop_price: "" };

const LEVEL_CLASSES = {
  Extreme:  "text-rose-800 dark:text-rose-400 bg-rose-500/20 border-rose-500/40",
  High:     "text-orange-800 dark:text-orange-400 bg-orange-500/20 border-orange-500/40",
  Moderate: "text-amber-800 dark:text-amber-400 bg-amber-500/20 border-amber-500/40",
  Low:      "text-emerald-800 dark:text-emerald-400 bg-emerald-500/20 border-emerald-500/40",
};

export default function ProspectiveHeatPanel() {
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState(EMPTY_FORM);
  // The market follows the ticker until the user picks one (risk_dashboard.md §7.3).
  const [chosenMarket, setChosenMarket] = useState(null);
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [requestFailed, setRequestFailed] = useState(false);

  const market = chosenMarket ?? marketForTicker(form.ticker);
  const currencySign = market === "UK" ? "£" : "$";

  // An answer belongs to the inputs it was worked out from.
  const clearAnswer = () => {
    setResult(null);
    setRequestFailed(false);
  };

  const handleReset = () => {
    setForm(EMPTY_FORM);
    setChosenMarket(null);
    setErrors({});
    clearAnswer();
  };

  const validate = () => {
    const e = {};
    if (!form.ticker.trim()) e.ticker = "Required";
    const shares = parseFloat(form.shares);
    if (isNaN(shares) || shares <= 0) e.shares = "Must be > 0";
    const entry = parseFloat(form.entry_price);
    if (isNaN(entry) || entry <= 0) e.entry_price = "Must be > 0";
    const stop = parseFloat(form.stop_price);
    if (isNaN(stop) || stop <= 0) e.stop_price = "Must be > 0";
    else if (stop >= entry) e.stop_price = "Must be less than entry price";
    return e;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validate();
    setErrors(errs);
    if (Object.keys(errs).length > 0) return;

    setLoading(true);
    clearAnswer();

    try {
      const data = await api.portfolio.prospectiveHeat(
        form.ticker.trim(),
        form.shares,
        form.entry_price,
        form.stop_price,
        market
      );
      if (!data) throw new Error("empty answer");
      setResult(data);
    } catch {
      setRequestFailed(true);
    } finally {
      setLoading(false);
    }
  };

  const heat = result?.valid ? result.prospective_heat_percent : null;
  const increase = result?.valid ? result.incremental_heat_percent : null;
  const level = heatLevel(heat);

  let errorText = null;
  if (requestFailed) errorText = "Unable to calculate — please try again";
  else if (result && !result.valid) errorText = `Couldn't calculate: ${heatErrorReason(result.error)}`;

  const field = (id, label, placeholder, type = "text") => (
    <div className="space-y-1">
      <Label htmlFor={id} className="text-xs text-slate-600 dark:text-slate-400">{label}</Label>
      <Input
        id={id}
        type={type === "number" ? "number" : "text"}
        step="any"
        min={type === "number" ? "0" : undefined}
        placeholder={placeholder}
        value={form[id]}
        disabled={loading}
        onChange={(e) => {
          // XSS: only alphanumeric / decimal for numeric fields
          const val = type === "number" ? e.target.value.replace(/[^0-9.]/g, "") : e.target.value.replace(/[^a-zA-Z0-9.]/g, "");
          setForm((f) => ({ ...f, [id]: val }));
          setErrors((ev) => { const n = { ...ev }; delete n[id]; return n; });
          clearAnswer();
        }}
        className={cn("bg-slate-50 dark:bg-slate-900/50 border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 text-sm h-9",
          errors[id] && "border-rose-500/70")}
      />
      {errors[id] && <p className="text-xs text-rose-700 dark:text-rose-400">{errors[id]}</p>}
    </div>
  );

  return (
    <div className="rounded-2xl bg-app-card border border-app-line overflow-hidden">
      <button
        onClick={() => setOpen((o) => !o)}
        className="w-full flex items-center gap-3 p-5 hover:bg-slate-100 dark:hover:bg-slate-800/30 transition-colors text-left"
      >
        <div className="p-2 rounded-lg bg-gradient-to-br from-cyan-500/30 to-violet-500/30">
          <Zap className="w-5 h-5 text-cyan-700 dark:text-cyan-400" />
        </div>
        <span className="text-sm font-medium text-slate-700 dark:text-slate-300">Prospective Heat Calculator</span>
        <span className="ml-auto">
          {open ? <ChevronDown className="w-4 h-4 text-app-muted" /> : <ChevronRight className="w-4 h-4 text-app-muted" />}
        </span>
      </button>

      {open && (
        <div className="px-5 pb-5 border-t border-slate-200 dark:border-slate-700/30">
          <form onSubmit={handleSubmit} className="mt-4 grid grid-cols-2 sm:grid-cols-5 gap-4">
            {field("ticker", "Ticker", "e.g. AAPL")}
            <div className="space-y-1">
              <Label htmlFor="heat-market" className="text-xs text-slate-600 dark:text-slate-400">Market</Label>
              <select
                id="heat-market"
                data-testid="heat-market"
                value={market}
                disabled={loading}
                onChange={(e) => {
                  setChosenMarket(e.target.value);
                  clearAnswer();
                }}
                className="w-full h-9 px-3 text-sm rounded-md bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-200 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:opacity-50"
              >
                <option value="US">US</option>
                <option value="UK">UK</option>
              </select>
            </div>
            {field("shares", "Shares", "100", "number")}
            {field("entry_price", `Entry Price (${currencySign})`, "150.00", "number")}
            {field("stop_price", `Stop Price (${currencySign})`, "140.00", "number")}
            <div className="col-span-2 sm:col-span-5 flex flex-wrap items-center gap-4 mt-1">
              <Button
                type="submit"
                disabled={loading}
                className="h-9 px-6"
              >
                {loading ? <Loader2 className="w-4 h-4 animate-spin" /> : "Calculate"}
              </Button>

              <Button type="button" variant="ghost" disabled={loading} onClick={handleReset} className="h-9 px-4">
                Reset
              </Button>

              {errorText && (
                <p role="alert" data-testid="heat-error" className="text-sm text-rose-700 dark:text-rose-400">{errorText}</p>
              )}

              {heat != null && (
                <div className="flex items-center gap-4 text-sm" data-testid="heat-result">
                  <div>
                    <span className="text-slate-600 dark:text-slate-400 text-xs">Projected heat</span>
                    <div className="flex items-center gap-2">
                      <p className="font-bold text-app-fg">{formatPercent(heat)}</p>
                      {level && (
                        <span className={`text-xs px-2 py-0.5 rounded-full border font-medium ${LEVEL_CLASSES[level]}`}>
                          {level}
                        </span>
                      )}
                    </div>
                  </div>
                  {increase != null && (
                    <div>
                      <span className="text-slate-600 dark:text-slate-400 text-xs">Heat increase</span>
                      <p className={cn("font-bold", increase > 0 ? "text-app-negative" : "text-app-fg")}>
                        {formatPercent(increase, { signed: true })}
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
