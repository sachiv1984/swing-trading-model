import { useState, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { base44 } from "../api/base44Client";
import { motion } from "framer-motion";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import OnwardLink from "../components/ui/OnwardLink";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import { Save, Loader2, CheckCircle2, Sliders, CreditCard, Palette, TrendingUp, ShieldAlert, DollarSign } from "lucide-react";
import { api } from "../api/base44Client";
import { toast } from "sonner";
import { cn } from "../lib/utils";
import AiSpendTrendChart from "../components/charts/AiSpendTrendChart";
import SettingsLastChange from "../components/settings/SettingsLastChange";
import { GRACE_PERIOD_DAYS, ATR_PERIOD_DAYS, INITIAL_ATR_MULTIPLIER, PROFIT_ATR_MULTIPLIER } from "../constants/strategy";

// ST-01 (BLG-BE-138, v9.10, ruling (a)): fixed by strategy_rules.md §11, not user settings.
const FIXED_STRATEGY_FIELDS = ["min_hold_days", "atr_period", "atr_multiplier_initial", "atr_multiplier_trailing"];

// Numbers stay as typed until Save (BLG-FE-371): converting on each keystroke
// turned ".5" into 5 and refilled a field the user had just emptied.
const NUMBER_FIELDS = [
  "default_risk_percent",
  "uk_commission",
  "us_commission",
  "stamp_duty_rate",
  "fx_fee_rate",
  "concentration_position_threshold_pct",
  "concentration_sector_threshold_pct",
  "min_trades_for_analytics",
];

const FieldError = ({ message }) =>
  message ? <p className="text-xs text-red-700 dark:text-red-400">{message}</p> : null;

// Defined outside Settings (BLG-FE-371): defined inside, it was a new component on
// every render, so each change rebuilt the cards and the field being typed in.
const SectionCard = ({ icon: Icon, title, iconColor, children }) => (
  <motion.div
    initial={{ opacity: 0, y: 20 }}
    animate={{ opacity: 1, y: 0 }}
    className="rounded-2xl bg-app-card border border-app-line p-6"
  >
    <div className="flex items-center gap-3 mb-6">
      <div className={cn("p-2.5 rounded-xl", iconColor)}>
        <Icon className="w-5 h-5" />
      </div>
      {/* ST-02 (EPIC-02, v9.2, BLG-FE-170): was h3, skipping h2 under
          PageHeader's h1 -- axe-core heading-order finding. Tag bumped to
          h2; className unchanged, so no visual/layout change. */}
      <h2 className="font-semibold text-app-fg">{title}</h2>
    </div>
    {children}
  </motion.div>
);

export default function Settings() {
  const queryClient = useQueryClient();
  const [formData, setFormData] = useState(null);
  const [saved, setSaved] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({});  // DEF-004: inline field error state

  const { data: settings, isLoading } = useQuery({
    queryKey: ["settings"],
    queryFn: () => base44.entities.Settings.list(),
  });

  // ST-07 (EPIC-07, v7.6, BLG-FEAT-77): independent query so a slow/failed
  // cost fetch never blocks the rest of the Settings page from being usable.
  const { data: monthlyCostData, isLoading: monthlyCostLoading, isError: monthlyCostError } = useQuery({
    queryKey: ["ai-monthly-cost"],
    queryFn: () => api.ai.monthlyCost(),
  });

  // ST-06 (EPIC-06, v7.8, BLG-FEAT-82): independent query, same pattern as
  // monthly cost above — a slow/failed trend fetch doesn't affect the
  // current-month figure or the rest of Settings (each has its own query).
  const { data: spendTrendData, isLoading: spendTrendLoading, isError: spendTrendError } = useQuery({
    queryKey: ["ai-spend-trend"],
    queryFn: () => api.ai.spendTrend(),
  });

  const defaults = {
    min_hold_days: GRACE_PERIOD_DAYS,
    atr_multiplier_initial: INITIAL_ATR_MULTIPLIER,
    atr_multiplier_trailing: PROFIT_ATR_MULTIPLIER,
    atr_period: ATR_PERIOD_DAYS,
    default_risk_percent: 1.0,       // NEW — pre-populates position sizing calculator
    default_currency: "GBP",
    theme: "dark",
    uk_commission: 9.95,
    us_commission: 0,
    stamp_duty_rate: 0.005,
    fx_fee_rate: 0.0015,
    min_trades_for_analytics: 10,
    concentration_position_threshold_pct: 15,
    concentration_sector_threshold_pct: 30,
  };

  // Dependency array is [settings] only — adding formData causes an infinite loop
  useEffect(() => {
    if (formData) return;

    if (settings?.[0]) {
      setFormData({ ...defaults, ...settings[0] });
    } else if (settings && settings.length === 0) {
      setFormData(defaults);
    }
  }, [settings]);

  const saveMutation = useMutation({
    mutationFn: async (data) => {
      if (data.id) {
        return base44.entities.Settings.update(data.id, data, { requestSource: "settings_page" });
      } else {
        return base44.entities.Settings.create(data, { requestSource: "settings_page" });
      }
    },
    onSuccess: (data) => {
      queryClient.invalidateQueries({ queryKey: ["settings"] });
      // Capture the id returned on first-time create so subsequent saves use update
      setFormData(prev => ({ ...prev, id: data.id }));
      setFieldErrors({});  // DEF-004: clear any previous field errors on successful save
      setSaved(true);
      toast.success("Settings saved successfully");
      setTimeout(() => setSaved(false), 2000);
    },
    // DEF-004: surface backend validation errors to the user
    onError: (error) => {
      const detail = error?.data?.detail;

      // Pydantic returns an array of validation errors — parse field-level messages
      if (Array.isArray(detail)) {
        const errors = {};
        detail.forEach((err) => {
          // loc is e.g. ["body", "default_risk_percent"] — take the last element as field name
          const field = err.loc?.[err.loc.length - 1];
          if (field) {
            errors[field] = err.msg?.replace("Value error, ", "") ?? "Invalid value";
          }
        });
        setFieldErrors(errors);
        toast.error("Please fix the errors below before saving", { duration: 8000 });
      } else {
        // Fallback for non-Pydantic errors
        setFieldErrors({});
        toast.error(
          typeof detail === "string"
            ? detail
            : "Failed to save settings — please check your values and try again",
          { duration: 8000 }
        );
      }
    },
  });

  const handleChange = (field, value) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
    // DEF-004: clear field error when user edits that field
    if (fieldErrors[field]) {
      setFieldErrors((prev) => ({ ...prev, [field]: undefined }));
    }
  };

  const handleSave = () => {
    const payload = { ...formData };
    FIXED_STRATEGY_FIELDS.forEach((f) => delete payload[f]);
    delete payload.last_change;  // ST-26: read-only, from GET /settings
    const errors = {};
    NUMBER_FIELDS.forEach((f) => {
      if (typeof payload[f] !== "string") return;  // not edited
      const number = parseFloat(payload[f]);
      if (Number.isNaN(number)) errors[f] = "Enter a number.";
      payload[f] = f === "min_trades_for_analytics" ? Math.trunc(number) : number;
    });
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      toast.error("Please fix the errors below before saving", { duration: 8000 });
      return;
    }
    saveMutation.mutate(payload);
  };

  if (isLoading || !formData) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 className="w-8 h-8 animate-spin text-app-muted" />
      </div>
    );
  }

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <PageHeader
        title={PAGE_LABELS.Settings}
        onward={{ label: PAGE_LABELS.NotificationPreferences, to: "/notifications/preferences" }}
        description="Set fees, risk limits and preferences. Strategy parameters are shown for reference."
        actions={
          <div className="flex flex-wrap items-center justify-end gap-3 w-full sm:w-auto">
            {/* ST-26 (BLG-SEC-41, v9.12): last-change line, from the refetched settings (settings.md §Last Change Line) */}
            <SettingsLastChange lastChange={settings?.[0]?.last_change ?? null} />
            <Button
              onClick={handleSave}
              disabled={saveMutation.isPending}
            >
              {saveMutation.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                  Saving...
                </>
              ) : saved ? (
                <>
                  <CheckCircle2 className="w-4 h-4 mr-2" />
                  Saved!
                </>
              ) : (
                <>
                  <Save className="w-4 h-4 mr-2" />
                  Save Settings
                </>
              )}
            </Button>
          </div>
        }
      />

      {/* Strategy Parameters */}
      <SectionCard
        icon={Sliders}
        title="Strategy Parameters"
        iconColor="bg-cyan-500/20 text-cyan-800 dark:text-cyan-400"
      >
        <div className="space-y-6">
          {/* ST-20 (BLG-FE-201, v9.12): each helper line states the rule in force
              (strategy_rules.md §5–§7.2); numbers come from the constants module
              (settings.md v1.9 §1). */}
          <p data-testid="strategy-params-fixed-caption" className="text-xs text-slate-600 dark:text-slate-400">
            These parameters are fixed by the strategy rules and are shown for reference.
          </p>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2" data-testid="strategy-param-min-hold-days">
              <p className="text-sm text-slate-600 dark:text-slate-400">Minimum Hold Days</p>
              <p className="text-sm font-medium text-slate-900 dark:text-white">{GRACE_PERIOD_DAYS}</p>
              <p className="text-xs text-slate-600 dark:text-slate-400">Grace period in calendar days. Stops are not enforced or recalculated during grace.</p>
            </div>
            <div className="space-y-2" data-testid="strategy-param-atr-period">
              <p className="text-sm text-slate-600 dark:text-slate-400">ATR Period</p>
              <p className="text-sm font-medium text-slate-900 dark:text-white">{ATR_PERIOD_DAYS}</p>
              <p className="text-xs text-slate-600 dark:text-slate-400">Lookback for the ATR calculation, in days.</p>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2" data-testid="strategy-param-atr-multiplier-initial">
              <p className="text-sm text-slate-600 dark:text-slate-400">Initial Stop (ATR Multiple)</p>
              <p className="text-sm font-medium text-slate-900 dark:text-white">{INITIAL_ATR_MULTIPLIER.toFixed(1)}</p>
              <p className="text-xs text-slate-600 dark:text-slate-400">Stop = price − {INITIAL_ATR_MULTIPLIER}×ATR for new and losing positions.</p>
            </div>
            <div className="space-y-2" data-testid="strategy-param-atr-multiplier-trailing">
              <p className="text-sm text-slate-600 dark:text-slate-400">Trailing Stop (ATR Multiple)</p>
              <p className="text-sm font-medium text-slate-900 dark:text-white">{PROFIT_ATR_MULTIPLIER.toFixed(1)}</p>
              <p className="text-xs text-slate-600 dark:text-slate-400">Stop = price − {PROFIT_ATR_MULTIPLIER}×ATR for profitable positions, never below entry.</p>
            </div>
          </div>

          {/* Row 3 — Default Risk % */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="settings-default-risk-percent" className="text-slate-600 dark:text-slate-400">Default Risk % Per Trade</Label>
              <Input
                id="settings-default-risk-percent"
                type="number"
                step="0.1"
                min="0.01"
                max="100"
                value={formData.default_risk_percent}
                onChange={(e) => handleChange("default_risk_percent", e.target.value)}
                className={cn(
                  "bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg",
                  fieldErrors.default_risk_percent && "border-red-500 focus:border-red-500"
                )}
              />
              {/* DEF-004: show inline error if backend rejected the value */}
              {fieldErrors.default_risk_percent ? (
                <p className="text-xs text-red-700 dark:text-red-400">{fieldErrors.default_risk_percent}</p>
              ) : (
                <p className="text-xs text-slate-600 dark:text-slate-400">Pre-populates the position sizing calculator</p>
              )}
            </div>
          </div>
        </div>
      </SectionCard>

      {/* Commission & Fees */}
      <SectionCard
        icon={CreditCard}
        title="Commission & Fees"
        iconColor="bg-violet-500/20 text-violet-800 dark:text-violet-400"
      >
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="settings-uk-commission" className="text-slate-600 dark:text-slate-400">UK Commission (£)</Label>
              <Input
                id="settings-uk-commission"
                type="number"
                step="0.01"
                value={formData.uk_commission}
                onChange={(e) => handleChange("uk_commission", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.uk_commission} />
            </div>
            <div className="space-y-2">
              <Label htmlFor="settings-us-commission" className="text-slate-600 dark:text-slate-400">US Commission ($)</Label>
              <Input
                id="settings-us-commission"
                type="number"
                step="0.01"
                value={formData.us_commission}
                onChange={(e) => handleChange("us_commission", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.us_commission} />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="settings-stamp-duty-rate" className="text-slate-600 dark:text-slate-400">UK Stamp Duty Rate</Label>
              <Input
                id="settings-stamp-duty-rate"
                type="number"
                step="0.001"
                value={formData.stamp_duty_rate}
                onChange={(e) => handleChange("stamp_duty_rate", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.stamp_duty_rate} />
              <p className="text-xs text-slate-600 dark:text-slate-400">Default: 0.005 (0.5%)</p>
            </div>
            <div className="space-y-2">
              <Label htmlFor="settings-fx-fee-rate" className="text-slate-600 dark:text-slate-400">US FX Fee Rate</Label>
              <Input
                id="settings-fx-fee-rate"
                type="number"
                step="0.0001"
                value={formData.fx_fee_rate}
                onChange={(e) => handleChange("fx_fee_rate", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.fx_fee_rate} />
              <p className="text-xs text-slate-600 dark:text-slate-400">Default: 0.0015 (0.15%)</p>
            </div>
          </div>
        </div>
      </SectionCard>

      {/* Preferences */}
      <SectionCard
        icon={Palette}
        title="Preferences"
        iconColor="bg-fuchsia-500/20 text-fuchsia-800 dark:text-fuchsia-400"
      >
        <div className="grid grid-cols-2 gap-4">
          <div className="space-y-2">
            {/* ST-03 (EPIC-02, v9.2, BLG-FE-171): id + aria-labelledby
                replaces the duplicate aria-label string below. */}
            <Label id="settings-default-currency-label" className="text-slate-600 dark:text-slate-400">Default Currency</Label>
            <Select
              value={formData.default_currency}
              onValueChange={(value) => handleChange("default_currency", value)}
            >
              <SelectTrigger aria-labelledby="settings-default-currency-label" className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <SelectItem value="GBP">GBP (£)</SelectItem>
                <SelectItem value="USD">USD ($)</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <Label id="settings-theme-label" className="text-slate-600 dark:text-slate-400">Theme</Label>
            <Select
              value={formData.theme}
              onValueChange={(value) => handleChange("theme", value)}
            >
              <SelectTrigger aria-labelledby="settings-theme-label" className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700">
                <SelectItem value="dark">Dark</SelectItem>
                <SelectItem value="light">Light</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>
        {/* settings.md v1.11 §3 (ST-08, BLG-FE-323, v9.18): Ticker Universe is a
            Settings detail page with no sidebar entry; this row reaches it. */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-app-line pt-4" data-testid="settings-screener-universe">
          <div>
            <p className="text-sm font-medium text-app-fg">Screener universe</p>
            <p className="text-sm text-app-muted">The tickers the screener scans each night.</p>
          </div>
          <OnwardLink to="/settings/ticker-universe" label={PAGE_LABELS.TickerUniverse} testId="settings-ticker-universe-link" />
        </div>
      </SectionCard>

      {/* Risk Limits */}
      <SectionCard
        icon={ShieldAlert}
        title="Risk Limits"
        iconColor="bg-amber-500/20 text-amber-800 dark:text-amber-400"
      >
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label htmlFor="settings-concentration-position-threshold-pct" className="text-slate-600 dark:text-slate-400">Position Concentration Limit (%)</Label>
              <Input
                id="settings-concentration-position-threshold-pct"
                type="number"
                step="1"
                min="1"
                max="100"
                value={formData.concentration_position_threshold_pct ?? 15}
                onChange={(e) => handleChange("concentration_position_threshold_pct", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.concentration_position_threshold_pct} />
              <p className="text-xs text-slate-600 dark:text-slate-400">Alert when 1 position exceeds this % of total portfolio heat (default: 15%)</p>
            </div>
            <div className="space-y-2">
              <Label htmlFor="settings-concentration-sector-threshold-pct" className="text-slate-600 dark:text-slate-400">Sector Concentration Limit (%)</Label>
              <Input
                id="settings-concentration-sector-threshold-pct"
                type="number"
                step="1"
                min="1"
                max="100"
                value={formData.concentration_sector_threshold_pct ?? 30}
                onChange={(e) => handleChange("concentration_sector_threshold_pct", e.target.value)}
                className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
              />
              <FieldError message={fieldErrors.concentration_sector_threshold_pct} />
              <p className="text-xs text-slate-600 dark:text-slate-400">Alert when 1 sector exceeds this % of total portfolio heat (default: 30%)</p>
            </div>
          </div>
        </div>
      </SectionCard>

      {/* Analytics */}
      <SectionCard
        icon={TrendingUp}
        title="Analytics"
        iconColor="bg-emerald-500/20 text-emerald-800 dark:text-emerald-400"
      >
        <div className="space-y-2">
          <Label htmlFor="settings-min-trades-for-analytics" className="text-slate-600 dark:text-slate-400">Minimum Trades for Analytics</Label>
          <Input
            id="settings-min-trades-for-analytics"
            type="number"
            step="1"
            min="1"
            value={formData.min_trades_for_analytics ?? 10}
            onChange={(e) => handleChange("min_trades_for_analytics", e.target.value)}
            className="bg-app-raised border-slate-200 dark:border-slate-700 text-app-fg"
          />
          <FieldError message={fieldErrors.min_trades_for_analytics} />
          <p className="text-xs text-slate-600 dark:text-slate-400">Minimum number of closed trades required to display analytics</p>
        </div>
      </SectionCard>

      {/* AI Usage & Costs — ST-07 (EPIC-07, v7.6, BLG-FEAT-77). Read-only,
          does not participate in the Save Settings mutation. */}
      <SectionCard
        icon={DollarSign}
        title="Claude API Usage & Costs"
        iconColor="bg-amber-500/20 text-amber-800 dark:text-amber-400"
      >
        <p className="text-xs text-slate-600 dark:text-slate-400 mb-3">Claude API spend for the current calendar month</p>
        {monthlyCostLoading ? (
          <div className="h-6 w-24 rounded bg-app-raised animate-pulse" />
        ) : monthlyCostError ? (
          <p className="text-sm text-slate-600 dark:text-slate-400">AI cost data unavailable</p>
        ) : (
          <p className="text-lg font-semibold text-app-fg">
            ${(monthlyCostData?.total_cost_usd ?? 0).toFixed(2)}
          </p>
        )}

        {/* ST-06 (EPIC-06, v7.8, BLG-FEAT-82): AI spend trend chart — each
            state (loading/error/ready) is independent of the current-month
            figure above, per ux_spec.md §5. */}
        {spendTrendLoading ? (
          <div className="mt-4 h-[180px] rounded bg-app-raised animate-pulse" data-testid="ai-spend-trend-loading" />
        ) : spendTrendError ? (
          <p className="mt-4 text-sm text-slate-600 dark:text-slate-400" data-testid="ai-spend-trend-error">
            AI spend trend unavailable
          </p>
        ) : (
          <AiSpendTrendChart data={spendTrendData} />
        )}
      </SectionCard>
    </div>
  );
}
