import { useState, useEffect, useRef, useCallback } from "react";
import { useSearchParams, useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { apiFetch } from "../api/base44Client";
import { Button } from "../components/ui/button";
import { Dialog, DialogContent, DialogTitle } from "../components/ui/dialog";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import { hasPlannedShares } from "../lib/plannedShares";
import SectionIndex, { SECTION_SCROLL_MARGIN } from "../components/ui/SectionIndex";
import DataState from "../components/ui/DataState";
import EntryChecklist, { DEFAULT_CHECKLIST_ITEMS } from "../components/trades/EntryChecklist";
import { judgementComplete, positionSizeStatus, withSystemStatus } from "../lib/checklistStatus";
import SignalContextPanel, { buildSignalPrePopulation, getSuggestedStop, getSignalAtr } from "../components/trades/SignalContextPanel";
import { formatCurrency, currencyForMarket } from "../lib/format";
import { INITIAL_ATR_MULTIPLIER } from "../constants/strategy";
import SetupQualityScorePanel from "../components/trades/SetupQualityScorePanel";
import WhatIfSizingPreview, { isStopLevelValid } from "../components/trades/WhatIfSizingPreview";
import PreEntryValidationPanel from "../components/trades/PreEntryValidationPanel";
import { usePreEntryAckReset } from "../hooks/usePreEntryAckReset";
import { preEntrySubject } from "../lib/preEntryChecks";
import PlanSuggestedSize from "../components/trades/PlanSuggestedSize";
import { BookOpen, Save, ArrowLeft, AlertTriangle, ChevronDown, ChevronUp, Newspaper, Sparkles, X as XIcon, ThumbsUp, ThumbsDown, Tag as TagIcon, Rocket, Printer, Copy } from "lucide-react";
import { TradePlanStatusBadge, isStartTradeEligible } from "./TradePlans";
import { StandingAlert } from "../components/ui/StandingAlert";
import { toast } from "sonner";
import { format } from "date-fns";
import { regimeLabel, regimeStatusOf } from "../lib/regime";
import { FOCUS_RING } from "../lib/focusRing";
import ErrorSummary, { FieldError, fieldErrorProps } from "../components/ui/ErrorSummary";

// ST-05 (BLG-FE-342, v9.20; trade_plan.md §Validation and Error Summary).
const TICKER_FIELD_ID = "trade-plan-ticker";
const ABANDON_REASON_ID = "trade-plan-abandon-reason";
const ABANDON_FAILED = "The plan was not abandoned. Reload the page and try again.";
const SAVE_FAILED = "The plan was not saved. Try again in a moment.";
// apiFetch resolves on any HTTP status; a refusal must not read as a save.
const jsonOrThrow = (r) => {
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
};

const API_BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";

const SETUP_TYPES = [
  { value: "", label: "— Select setup type —" },
  { value: "Breakout", label: "Breakout" },
  { value: "Pullback to MA", label: "Pullback to MA" },
  { value: "Momentum Continuation", label: "Momentum Continuation" },
  { value: "Mean Reversion", label: "Mean Reversion" },
  { value: "Catalyst-driven", label: "Catalyst-driven" },
  { value: "Other", label: "Other" },
];

const STATUSES = [
  "draft",
  "research_pending",
  "research_complete",
  "entry_conditions_set",
  "active",
  "closed",
];

const STATUS_LABELS = {
  draft: "Draft",
  research_pending: "Research Pending",
  research_complete: "Research Complete",
  entry_conditions_set: "Entry Ready",
  active: "Active",
  closed: "Closed",
};

function relativeAge(isoString) {
  if (!isoString) return "";
  const diff = Date.now() - new Date(isoString).getTime();
  const mins = Math.floor(diff / 60000);
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.floor(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.floor(hrs / 24)}d ago`;
}

function NewsContextPanel({ ticker, market }) {
  const storageKey = `news-collapsed-${ticker}`;
  const [collapsed, setCollapsed] = useState(() => {
    try { return localStorage.getItem(storageKey) === "true"; } catch { return false; }
  });

  const { data: headlines = [], isFetched } = useQuery({
    queryKey: ["plan-news", ticker],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/news/${ticker}?limit=5`);
      const json = await res.json();
      return Array.isArray(json.data) ? json.data : [];
    },
    enabled: !!ticker && market === "US",
    staleTime: 5 * 60 * 1000,
  });

  if (market !== "US" || !ticker) return null;
  if (isFetched && headlines.length === 0) return null;

  const toggle = () => {
    const next = !collapsed;
    setCollapsed(next);
    try { localStorage.setItem(storageKey, String(next)); } catch {}
  };

  return (
    <div data-testid="news-context-panel" className="rounded-xl border border-app-line bg-slate-50 dark:bg-slate-800/30 overflow-hidden">
      <button
        type="button"
        onClick={toggle}
        className="w-full flex items-center justify-between px-4 py-2.5 text-sm font-medium text-slate-700 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-700/30 transition-colors"
        data-testid="news-panel-toggle"
      >
        <div className="flex items-center gap-2">
          <Newspaper size={14} className="text-app-muted" />
          <span>News Context</span>
          {headlines.length > 0 && (
            <span className="text-xs text-slate-600 dark:text-slate-400">{headlines.length} headlines</span>
          )}
        </div>
        {collapsed ? <ChevronDown size={14} className="text-app-muted" /> : <ChevronUp size={14} className="text-app-muted" />}
      </button>
      {!collapsed && headlines.length > 0 && (
        <ul className="divide-y divide-slate-200 dark:divide-slate-700/30 px-4 pb-3" data-testid="news-headline-list">
          {headlines.map((item, i) => (
            <li key={i} className="py-2 space-y-0.5">
              <p className="text-sm text-slate-800 dark:text-slate-200 leading-snug">{item.title || item.headline}</p>
              <div className="flex items-center gap-2 text-xs text-slate-600 dark:text-slate-400">
                {(item.source || item.author) && <span>{item.source || item.author}</span>}
                <span>{relativeAge(item.created_at || item.updated_at)}</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function generateThesisTemplate({ setupType, ticker, market, signal, headlines }) {
  const parts = [];
  const setupLabel = setupType || "Technical";
  parts.push(`**${setupLabel} setup on ${ticker} (${market})**`);

  if (signal) {
    const score = signal.signal_score != null ? ` Signal score ${(signal.signal_score * 100).toFixed(0)}%.` : "";
    const atr = signal.atr != null ? ` ATR ${signal.atr.toFixed(2)}.` : "";
    parts.push(`Signal metrics:${score}${atr}`);
  }

  if (setupType === "Momentum Continuation") {
    parts.push("Price is extending a trend from a prior base. Looking for continuation on volume expansion.");
  } else if (setupType === "Breakout") {
    parts.push("Price is breaking above a key resistance level. Seeking confirmation of volume and follow-through.");
  } else if (setupType === "Pullback to MA") {
    parts.push("Price has pulled back to a moving average in a broader uptrend. Watching for reversal candle.");
  } else if (setupType === "Mean Reversion") {
    parts.push("Price has extended from the mean. Expecting reversion with defined risk at extremes.");
  } else if (setupType === "Catalyst-driven") {
    parts.push("A specific catalyst is the thesis driver. Entry contingent on catalyst confirmation.");
  }

  if (headlines && headlines.length > 0) {
    const topTwo = headlines.slice(0, 2).map((h) => `"${(h.title || h.headline || "").slice(0, 80)}"`).join("; ");
    parts.push(`Recent news: ${topTwo}.`);
  }

  parts.push("[Edit this draft to add your specific entry trigger and risk parameters.]");
  return parts.join("\n\n");
}

// trade_plan.md v1.30 §6.2 (ST-12): only "Pre-trade research reviewed" is
// pre-ticked (r_target set). The v0.2 stop_defined pre-tick from
// early_exit_conditions is retired: Stop level defined is a status now.
function buildPrePopulatedItems(plan) {
  return DEFAULT_CHECKLIST_ITEMS.map((item) => ({
    ...item,
    checked: item.id === "research_reviewed" && plan.r_target != null,
  }));
}

const EMPTY_FORM = {
  ticker: "",
  market: "US",
  position_id: null,
  setup_type: null,
  setup_thesis: "",
  entry_rationale: "",
  regime_context_at_entry: "",
  r_target: "",
  early_exit_conditions: "",
  confirmation_criteria: "",
  invalidation_condition: "",
  checklist_completed: false,
  checklist_items: DEFAULT_CHECKLIST_ITEMS.map((i) => ({ ...i })),
  status: "draft",
  pre_entry_override_acknowledged: false,
  thesis_feedback: null,
  planned_quantity: "",
  planned_entry_price: "",
  planned_stop_price: "",
  trade_tags: [],
  // ST-07 (BLG-FE-143, EPIC-03, v8.5): populated only from the real Claude
  // "Improve with AI" response (POST /trade-plans/generate-plan) -- never
  // from generateThesisTemplate(), which is a local, deterministic string
  // builder, not an AI call. Cleared on any manual edit to a narrative
  // field (setNarrativeField below) so a saved plan's version fields only
  // ever reflect content that was directly AI-generated, never edited.
  thesis_model_version: null,
  thesis_prompt_version: null,
  // ST-09 (BLG-BE-84, EPIC-02, v8.8): set only via the alert-notification-
  // to-trade-plan UI path (NotificationRow.js "Create Trade Plan" CTA);
  // null for plans created any other way. Ignored server-side on PUT
  // (TradePlanUpdate has no such field) so it's harmless to leave in the
  // update payload too.
  triggered_by_price_alert_id: null,
};

// ST-05 (BLG-FEAT-52): Tag Rules per journal_components.md §3/§4, reused for trade_tags
const TRADE_TAG_MAX_LENGTH = 20;
const TRADE_TAG_MAX_COUNT = 10;

// ST-81 (BLG-AI-53, v9.22): trade_plan.md §5b.2 — the sections an AI draft can
// fill, by form label and in form order.
const AI_SECTION_LABELS = [
  ["regime_context_at_entry", "Regime at Entry"],
  ["setup_thesis", "Setup Thesis"],
  ["entry_rationale", "Entry Rationale"],
  ["confirmation_criteria", "Confirmation Criteria"],
  ["early_exit_conditions", "Early Exit Conditions"],
];
const sectionList = (names) => {
  const labels = AI_SECTION_LABELS.filter(([name]) => names.includes(name)).map(([, label]) => label);
  return [labels.slice(0, -1).join(", "), ...labels.slice(-1)].filter(Boolean).join(" and ");
};

// ST-14 (BLG-FE-282, v9.17): trade_plan.md §5f stored-stop line. The §5 stop is
// Planned Entry − INITIAL_ATR_MULTIPLIER × the linked signal's ATR in its own currency
// (getSignalAtr: a US signal's atr_value is GBP, so its ATR is derived from initial_stop). Shown under the
// suggested size line when both are known and the planned stop differs by more than 0.005.
// Advisory only: it changes no field and does not resize. "about" and the signal's ATR are
// named because Trade Entry computes the stop from the ATR at entry time, which may have
// moved since the signal ran (wording ruling 2026-11-13, Frontend Specifications & UX
// Documentation Owner).
function PlanStoredStopNote({ entryPrice, stopPrice, atrValue, market }) {
  const entry = parseFloat(entryPrice);
  const stop = parseFloat(stopPrice);
  const atr = atrValue == null || atrValue === "" ? NaN : Number(atrValue);
  if (!(entry > 0) || !(stop > 0) || !(atr > 0)) return null;
  const sectionFiveStop = entry - INITIAL_ATR_MULTIPLIER * atr;
  if (!(sectionFiveStop > 0) || Math.abs(stop - sectionFiveStop) <= 0.005) return null;
  const currency = currencyForMarket(market);
  return (
    <p data-testid="plan-stored-stop-note" className="text-sm text-app-warning">
      Trade Entry will store a stop of about {formatCurrency(sectionFiveStop, { currency })} (entry − {INITIAL_ATR_MULTIPLIER}×ATR,
      using the signal&apos;s ATR of {formatCurrency(atr, { currency })}).
      {" "}The suggested size above uses your stop of {formatCurrency(stop, { currency })}.
    </p>
  );
}

// ST-07 (BLG-FE-263, v9.17): trade_plan.md §5g — each group of fields is a
// <section> with a visible heading, the target of the section index.
const PLAN_SECTIONS = [
  { id: "basics", label: "Basics" },
  { id: "setup", label: "Signal and setup" },
  { id: "entry", label: "Entry, stop and size" },
  { id: "thesis", label: "Thesis" },
  { id: "rules", label: "Rules" },
  { id: "sizing", label: "What-if sizing" },
  { id: "checklist", label: "Checklist" },
];

function PlanSection({ id, hidden = false, children }) {
  const { label } = PLAN_SECTIONS.find((s) => s.id === id);
  return (
    <section id={id} hidden={hidden} aria-labelledby={`plan-section-${id}`} className={`space-y-6 ${SECTION_SCROLL_MARGIN}`}>
      <h2
        id={`plan-section-${id}`}
        className={`text-sm font-semibold text-app-fg border-b border-app-line pb-2 rounded-sm ${FOCUS_RING}`}
      >
        {label}
      </h2>
      {children}
    </section>
  );
}

function Field({ label, labelId, htmlFor, children }) {
  return (
    <div className="space-y-1">
      {/* ST-03 (EPIC-02, v9.2, BLG-FE-171): labelId, when supplied, lets a
          child control reference this label via aria-labelledby instead of
          duplicating its text in a separate aria-label string. */}
      <label id={labelId} htmlFor={htmlFor} className="text-xs font-medium text-slate-600 dark:text-slate-400 uppercase tracking-wide">{label}</label>
      {children}
    </div>
  );
}

function TextArea({ value, onChange, placeholder, rows = 3 }) {
  return (
    <textarea
      className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg placeholder-slate-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring resize-none"
      rows={rows}
      value={value}
      onChange={onChange}
      placeholder={placeholder}
    />
  );
}

function TextInput({ value, onChange, placeholder, type = "text", ...rest }) {
  return (
    <input
      type={type}
      className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg placeholder-slate-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
      value={value}
      onChange={onChange}
      placeholder={placeholder}
      {...rest}
    />
  );
}

export default function TradePlan() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const positionId = searchParams.get("position_id");
  const ticker = searchParams.get("ticker") || "";
  const market = searchParams.get("market") || "US";
  const editId = searchParams.get("edit");
  // ST-01 (EPIC-01, v9.6, BLG-FEAT-96): pre-populate a NEW plan from an existing one.
  // Ignored when ?edit= is present (editing takes precedence).
  const cloneFromId = editId ? null : searchParams.get("clone_from");
  const priceAlertId = searchParams.get("price_alert_id"); // ST-09, BLG-BE-84, EPIC-02, v8.8
  // ST-07 (BLG-FE-255, EPIC-02, v9.16): "Plan this" route parameters (trade_plan.md v1.22 §2).
  // New-plan form only: entry_price pre-fills Planned Entry Price, signal_id picks the
  // Signal Context signal (§5a.1). Neither applies in edit mode or when cloning.
  const isPlanThisForm = !editId && !cloneFromId;
  const entryPriceParam = searchParams.get("entry_price");
  const prefillEntryPrice =
    isPlanThisForm && entryPriceParam && Number(entryPriceParam) > 0 ? entryPriceParam : "";
  const signalIdParam = isPlanThisForm ? searchParams.get("signal_id") : null;

  const [form, setForm] = useState({
    ...EMPTY_FORM,
    ticker,
    market,
    position_id: positionId || null,
    triggered_by_price_alert_id: priceAlertId || null,
    planned_entry_price: prefillEntryPrice,
  });
  const [saved, setSaved] = useState(false);
  const [isAiDraft, setIsAiDraft] = useState(false);
  // isClaudeDraft: true only for "Improve with AI" (Claude Haiku 4.5) output — the
  // pre-existing "Generate thesis" button is a client-side template fill (isAiDraft
  // also true there) with no model call, so it must never trigger the feedback
  // control (ux_spec.md "Trigger Condition" note, ST-07/BLG-FE-46, v6.5).
  const [isClaudeDraft, setIsClaudeDraft] = useState(false);
  // ST-05 (BLG-FE-271, v9.16): the panel's dated result, sent on save (trade_plan.md §5e).
  const [preEntrySnapshot, setPreEntrySnapshot] = useState(null);
  // §5e acknowledgement reset, shared with Trade Entry.
  const clearPreEntryAck = useCallback(
    () => setForm((prev) => (prev.pre_entry_override_acknowledged ? { ...prev, pre_entry_override_acknowledged: false } : prev)),
    [],
  );
  const {
    resetReason: ackResetReason,
    onResult: onAckResult,
    onTicked: onAckTicked,
    startFrom: startAckFrom,
  } = usePreEntryAckReset({
    ticked: form.pre_entry_override_acknowledged,
    subject: preEntrySubject(form.ticker, form.market),
    clearTick: clearPreEntryAck,
  });
  const handlePreEntryResult = useCallback((snapshot) => {
    setPreEntrySnapshot(snapshot);
    onAckResult(snapshot);
  }, [onAckResult]);
  // ST-08 (BLG-FE-256, v9.16): §5f — the suggestion pre-fills Planned Shares only until
  // the user types there. In edit mode a stored planned_quantity counts as typed.
  const [sharesTyped, setSharesTyped] = useState(false);
  // ST-14 (BLG-FE-282, v9.17): §5a.3 — once the user has typed in Planned Stop Price
  // (including clearing it), the signal pre-fill never writes it.
  const stopTyped = useRef(false);
  const prefilledStop = useRef(null); // { value, ticker } of the untouched §5a.3 pre-fill
  const [feedbackJustGiven, setFeedbackJustGiven] = useState(false);
  const hasUnsavedAiChanges = useRef(false);
  const [isAiLoading, setIsAiLoading] = useState(false);
  // BLG-FE-287: "Improve with AI" got no draft back; shown until the next attempt.
  const [aiDraftFailed, setAiDraftFailed] = useState(false);
  // ST-81 (BLG-AI-53): sections whose AI text didn't pass the server's check.
  const [aiWithheld, setAiWithheld] = useState([]);
  const withheldSections = sectionList(aiWithheld);
  const thesisText = useRef(""); // the current text, for the handler that awaits the draft
  thesisText.current = form.setup_thesis?.trim() || "";
  const [showAbandonModal, setShowAbandonModal] = useState(false);
  const [abandonReason, setAbandonReason] = useState("");
  const [abandonReasonTouched, setAbandonReasonTouched] = useState(false);
  const abandonTriggerRef = useRef(null);

  const { data: healthData, isError: healthError } = useQuery({
    queryKey: ["market-status"],
    queryFn: () =>
      apiFetch(`${API_BASE}/market/status`).then((r) => r.json()),
    staleTime: 60000,
  });

  // ST-05 (BLG-FE-310, v9.19; review fixes): the regime shown, and the market it
  // was measured for. A stored value keeps the saved plan's market even if the
  // Market select changes; today's value is measured for the selected market.
  // While an edited plan loads, today's regime is not shown in its place.
  const regimeShownFor = (fromHealth) => {
    const stored = form.regime_context_at_entry;
    if (stored) {
      const fromSaved = existingPlan && existingPlan.regime_context_at_entry === stored;
      return [stored, fromSaved ? existingPlan.market || form.market : form.market];
    }
    if (editId && loadingExisting) return ["", form.market];
    return [fromHealth, form.market];
  };

  const regimeFromHealth = (() => {
    if (healthData?.data?.regime_status) return healthData.data.regime_status;
    if (healthData?.regime_status) return healthData.regime_status;
    const isUK = (form.market || "US").toUpperCase() === "UK";
    const indicator = isUK ? healthData?.data?.ftse : healthData?.data?.spy;
    if (indicator != null) return regimeStatusOf(indicator);
    return "";
  })();

  const { data: existingPlan, isLoading: loadingExisting } = useQuery({
    queryKey: ["tradePlan", editId],
    queryFn: () =>
      apiFetch(`${API_BASE}/trade-plans/${editId}`).then((r) => r.json()).then((res) => res.data),
    enabled: !!editId,
  });
  const [regimeShown, regimeMarket] = regimeShownFor(regimeFromHealth);

  // ST-05 (BLG-FEAT-91): defaultRiskPercent for WhatIfSizingPreview — same
  // settings source as PositionSizingWidget (TradeEntry.js).
  const { data: settingsData } = useQuery({
    queryKey: ["settings"],
    queryFn: () =>
      apiFetch(`${API_BASE}/settings`).then((r) => r.json()).then((res) => res.data),
  });
  const defaultRiskPercent = settingsData?.[0]?.default_risk_percent ?? 1.0;

  // §5g: the ?section= jump waits until an edited or cloned plan is in the
  // form, so the populated fields do not move the section after the jump.
  const [formPopulated, setFormPopulated] = useState(!editId && !cloneFromId);

  useEffect(() => {
    if (existingPlan && !hasUnsavedAiChanges.current) {
      const existingItems = Array.isArray(existingPlan.checklist_items) ? existingPlan.checklist_items : [];
      // §6.5 (ST-12): a plan saved from v9.18 carries "auto" on its system items,
      // so its judgement ticks (even both unticked) are the trader's choices and
      // are kept; only an untouched legacy checklist is pre-populated.
      const hasUserState = existingItems.some((i) => i.checked || i.auto === true);
      const checklistItems = hasUserState
        ? existingItems
        : buildPrePopulatedItems(existingPlan);
      setForm({
        ticker: existingPlan.ticker || ticker,
        market: existingPlan.market || market,
        position_id: existingPlan.position_id || positionId || null,
        setup_type: existingPlan.setup_type || null,
        setup_thesis: existingPlan.setup_thesis || "",
        entry_rationale: existingPlan.entry_rationale || "",
        regime_context_at_entry: existingPlan.regime_context_at_entry || "",
        r_target: existingPlan.r_target != null ? String(existingPlan.r_target) : "",
        planned_quantity: existingPlan.planned_quantity != null ? String(existingPlan.planned_quantity) : "",
        planned_entry_price: existingPlan.planned_entry_price != null ? String(existingPlan.planned_entry_price) : "",
        planned_stop_price: existingPlan.planned_stop_price != null ? String(existingPlan.planned_stop_price) : "",
        early_exit_conditions: existingPlan.early_exit_conditions || "",
        confirmation_criteria: existingPlan.confirmation_criteria || "",
        invalidation_condition: existingPlan.invalidation_condition || "",
        checklist_items: checklistItems,
        checklist_completed: judgementComplete(checklistItems),
        status: existingPlan.status || "draft",
        thesis_feedback: existingPlan.thesis_feedback || null,
        trade_tags: Array.isArray(existingPlan.trade_tags) ? existingPlan.trade_tags : [],
        // ST-07: carry the persisted values forward so re-saving an
        // already-AI-generated, unedited plan doesn't lose them.
        thesis_model_version: existingPlan.thesis_model_version || null,
        thesis_prompt_version: existingPlan.thesis_prompt_version || null,
        // ST-05 (BLG-FE-271, v9.16): load the stored acknowledgement so a
        // re-save sends the box's real state, not a stale stored true.
        pre_entry_override_acknowledged: !!existingPlan.pre_entry_override_acknowledged,
      });
      // ST-12: the stored acknowledgement stands only if the first result has the
      // stored snapshot's key (§5e); a plan saved without a snapshot never matches.
      startAckFrom(
        existingPlan.pre_entry_validation_snapshot,
        preEntrySubject(existingPlan.ticker || ticker, existingPlan.market || market),
      );
      setIsClaudeDraft(!!existingPlan.is_ai_draft);
      if (existingPlan.planned_quantity != null) setSharesTyped(true);
    }
    if (existingPlan) setFormPopulated(true);
  }, [existingPlan]); // eslint-disable-line react-hooks/exhaustive-deps

  // ST-01 (EPIC-01, v9.6, BLG-FEAT-96): clone-as-new-plan. Reads the source via the
  // existing detail read (no new endpoint); nothing is persisted until the user
  // saves. Copy/reset table: docs/design/2026-09-21__release-v9.6/trade-plan-clone/decision_record.md §2.3
  const { data: cloneSource, isError: cloneLoadFailed } = useQuery({
    queryKey: ["tradePlanClone", cloneFromId],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/trade-plans/${cloneFromId}`);
      if (!res.ok) throw new Error("clone source unavailable");
      const json = await res.json();
      if (!json?.data) throw new Error("clone source unavailable");
      return json.data;
    },
    enabled: !!cloneFromId,
    retry: false,
  });

  useEffect(() => {
    if (!cloneSource) return;
    const srcItems = Array.isArray(cloneSource.checklist_items) ? cloneSource.checklist_items : [];
    // Checklist TEMPLATE only: keep the items, reset every completion state to unchecked.
    const checklistItems = srcItems.length > 0
      ? srcItems.map((i) => ({ ...i, checked: false }))
      : DEFAULT_CHECKLIST_ITEMS.map((i) => ({ ...i }));
    // Deliberately NOT copied: id/created_at/updated_at, position_id (would corrupt the
    // SI-02 linked-plan count), price-level fields, AI feedback/version state, abandonment
    // data, Setup Quality Score. status resets to the lifecycle's only entry state, draft.
    setForm({
      ...EMPTY_FORM,
      ticker: cloneSource.ticker || "",
      market: cloneSource.market || "US",
      // ST-02 (EPIC-02, v9.7, BLG-FE-186): setup_type is Copied (trade_plan.md §4.5, v1.16), including null.
      // It must be set here, before the watchlisted-signal pre-population effect below runs, so its
      // `prev.setup_type || "Momentum Continuation"` guard sees the copied value and does not overwrite it.
      setup_type: cloneSource.setup_type || null,
      setup_thesis: cloneSource.setup_thesis || "",
      invalidation_condition: cloneSource.invalidation_condition || "",
      r_target: cloneSource.r_target != null ? String(cloneSource.r_target) : "",
      trade_tags: Array.isArray(cloneSource.trade_tags) ? cloneSource.trade_tags : [],
      checklist_items: checklistItems,
      checklist_completed: false,
      status: "draft",
      position_id: null,
    });
    setFormPopulated(true);
  }, [cloneSource]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (cloneLoadFailed) setFormPopulated(true);
  }, [cloneLoadFailed]);

  useEffect(() => {
    if (cloneLoadFailed) {
      toast.warning("Couldn't load that plan to clone. Starting a blank plan.", { duration: 6000 });
    }
  }, [cloneLoadFailed]);

  // ST-05 (BLG-FEAT-52): trade-plan tag autocomplete source
  const [tagInput, setTagInput] = useState("");
  const [showTagSuggestions, setShowTagSuggestions] = useState(false);
  const { data: existingTradeTags = [] } = useQuery({
    queryKey: ["trade-plan-tags"],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/trade-plans/tags`);
      const json = await res.json();
      return Array.isArray(json.data) ? json.data : [];
    },
    staleTime: 60 * 1000,
  });

  const handleAddTradeTag = (rawTag) => {
    if (form.trade_tags.length >= TRADE_TAG_MAX_COUNT) return;
    const clean = rawTag.trim().toLowerCase().replace(/\s+/g, "-");
    if (!clean || clean.length > TRADE_TAG_MAX_LENGTH || !/^[a-z0-9-]+$/.test(clean)) return;
    if (form.trade_tags.includes(clean)) return;
    setForm((prev) => ({ ...prev, trade_tags: [...prev.trade_tags, clean] }));
    setTagInput("");
    setShowTagSuggestions(false);
  };

  const handleRemoveTradeTag = (tagToRemove) => {
    setForm((prev) => ({ ...prev, trade_tags: prev.trade_tags.filter((t) => t !== tagToRemove) }));
  };

  const handleTradeTagInputKeyDown = (e) => {
    if (e.key === "Enter" && tagInput.trim()) {
      e.preventDefault();
      handleAddTradeTag(tagInput.trim());
    }
  };

  const { data: newsForGenerator = [] } = useQuery({
    queryKey: ["plan-news", form.ticker],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/news/${form.ticker}?limit=5`);
      const json = await res.json();
      return Array.isArray(json.data) ? json.data : [];
    },
    enabled: !!form.ticker && form.market === "US",
    staleTime: 5 * 60 * 1000,
  });

  const { data: watchlistedSignals = [] } = useQuery({
    queryKey: ["signals-watchlisted"],
    queryFn: () =>
      apiFetch(`${API_BASE}/signals?status=watchlisted`)
        .then((r) => r.json())
        .then((res) => (Array.isArray(res.data) ? res.data : [])),
    enabled: !!form.ticker && !editId,
    staleTime: 30000,
  });

  // ST-07 (BLG-FE-255, v9.16): with signal_id ("Plan this" from Signals), §5a.1 uses that
  // signal for any status except dismissed. GET /signals has every status; there is no
  // single-signal GET. If the fetch fails or the signal is missing or dismissed, the
  // watchlisted lookup below applies unchanged.
  const {
    data: signalById,
    isLoading: signalByIdLoading,
    isError: signalByIdFailed,
  } = useQuery({
    queryKey: ["signal-by-id", signalIdParam],
    queryFn: async () => {
      const res = await apiFetch(`${API_BASE}/signals`);
      if (!res.ok) throw new Error("signals unavailable");
      const json = await res.json();
      const list = Array.isArray(json) ? json : Array.isArray(json?.data) ? json.data : [];
      return list.find((s) => String(s.id) === String(signalIdParam)) || null;
    },
    enabled: !!signalIdParam,
    retry: false,
    staleTime: 30000,
  });
  const usesSignalId =
    !!signalIdParam && !signalByIdFailed && (signalByIdLoading || (!!signalById && signalById.status !== "dismissed"));

  const watchlistedMatch = watchlistedSignals.find(
    (s) => s.ticker === form.ticker || s.ticker === form.ticker + ".L" || s.ticker.replace(/\.L$/, "") === form.ticker
  ) || null;
  // BLG-FE-295 (v9.17, PR #2260 review): the "Plan this" signal belongs to its ticker. If the
  // trader changes the ticker, the signal no longer describes the plan, so the Signal Context
  // panel and the §5f stored-stop line are hidden (case and the .L suffix are ignored).
  const baseTicker = (t) => String(t || "").trim().toUpperCase().replace(/\.L$/, "");
  const signalMatchesTicker = (s) => !!s && baseTicker(s.ticker) === baseTicker(form.ticker);
  const linkedSignal = usesSignalId
    ? (signalMatchesTicker(signalById) ? signalById : null)
    : watchlistedMatch;

  const prePopApplied = useRef(false);
  useEffect(() => {
    if (!editId && linkedSignal && !prePopApplied.current) {
      prePopApplied.current = true;
      const { setupThesis, entryRationale, confirmationCriteria } = buildSignalPrePopulation(linkedSignal, form.market);
      // ST-14 (BLG-FE-282, v9.17): §5a.3 — Stop Level from the panel's "Suggested stop",
      // 2 dp in the plan currency; never over a value already set or typed. Only for the
      // ticker the form opened with ("on initial form load"), so a signal matched while
      // the user is typing another ticker never sets a risk value (DoQ review finding 1).
      const suggestedStop = getSuggestedStop(linkedSignal);
      const openedTicker = (ticker || "").toUpperCase();
      const stopValue =
        openedTicker && (form.ticker || "").toUpperCase() === openedTicker &&
        !stopTyped.current && suggestedStop != null && suggestedStop > 0
          ? String(Math.round(suggestedStop * 100) / 100)
          : null;
      setForm((prev) => {
        const keep = prev.planned_stop_price !== "" && prev.planned_stop_price != null;
        if (!keep && stopValue != null) prefilledStop.current = { value: stopValue, ticker: prev.ticker };
        return {
        ...prev,
        planned_stop_price: keep || stopValue == null ? prev.planned_stop_price : stopValue,
        setup_type: prev.setup_type || "Momentum Continuation",
        setup_thesis: prev.setup_thesis || setupThesis,
        entry_rationale: prev.entry_rationale || entryRationale,
        confirmation_criteria: prev.confirmation_criteria || confirmationCriteria,
        };
      });
    }
  }, [linkedSignal]); // eslint-disable-line react-hooks/exhaustive-deps

  // ST-14 (DoQ review finding 1): a pre-filled stop belongs to the ticker it came from.
  // If the ticker changes while the stop is still the untouched pre-fill, clear it.
  useEffect(() => {
    const filled = prefilledStop.current;
    if (!filled || form.ticker === filled.ticker) return;
    prefilledStop.current = null;
    if (stopTyped.current) return;
    setForm((prev) => (prev.planned_stop_price === filled.value ? { ...prev, planned_stop_price: "" } : prev));
  }, [form.ticker]);

  const { data: existingByPosition } = useQuery({
    queryKey: ["tradePlanByPosition", positionId],
    queryFn: () =>
      apiFetch(`${API_BASE}/trade-plans/by-position/${positionId}`)
        .then((r) => r.json())
        .then((res) => res.data?.[0] || null),
    enabled: !!positionId && !editId,
  });

  // ST-22 (BLG-API-06, EPIC-03, v9.11): double-submit guard. POST /trade-plans
  // has no uniqueness rule (several plans per ticker is legitimate), so the
  // client prevents a duplicate: a synchronous in-flight flag stops a second
  // click that lands before React re-renders the disabled button, and after a
  // successful create the page switches to updating that plan.
  const submitInFlight = useRef(false);
  const [createdId, setCreatedId] = useState(null);
  // §10.1 (ST-22, BLG-FE-284, v9.22): "Start Trade from Plan" hands over the saved
  // plan: the last update's answer, else the plan as loaded. A plan just created on
  // this page is loaded for it; no button while that runs or if it fails.
  const [updatedPlan, setUpdatedPlan] = useState(null);
  const { data: createdPlan } = useQuery({
    queryKey: ["tradePlanCreated", createdId], // own key: the edit form must not open from this copy
    queryFn: () => apiFetch(`${API_BASE}/trade-plans/${createdId}`).then(jsonOrThrow).then((res) => res.data),
    enabled: !!createdId && !editId,
    retry: false,
  });
  const savedPlan =
    updatedPlan?.id === (editId || createdId) ? updatedPlan : editId ? existingPlan : createdPlan;
  const [saveAttempted, setSaveAttempted] = useState(false);
  const [saveError, setSaveError] = useState(null);
  const [focusSummary, setFocusSummary] = useState(0);
  const summaryRef = useRef(null);
  useEffect(() => {
    if (focusSummary && summaryRef.current) summaryRef.current.focus();
  }, [focusSummary]);
  const abandonReasonRef = useRef(null);

  const createMutation = useMutation({
    mutationFn: (data) =>
      apiFetch(`${API_BASE}/trade-plans`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      }).then(jsonOrThrow),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ["tradePlans"] });
      queryClient.invalidateQueries({ queryKey: ["gracePeriodAlerts"] }); // ST-30: plan line in the grace view
      if (res?.data?.id) setCreatedId(res.data.id);
      setSaveError(null);
      setSaved(true);
    },
    onError: () => { setSaved(false); setSaveError(SAVE_FAILED); },
    onSettled: () => {
      submitInFlight.current = false;
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ id, data }) =>
      apiFetch(`${API_BASE}/trade-plans/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
      }).then(jsonOrThrow),
    onSuccess: (res, { id }) => {
      queryClient.invalidateQueries({ queryKey: ["tradePlans"] });
      queryClient.invalidateQueries({ queryKey: ["gracePeriodAlerts"] }); // ST-30: plan line in the grace view
      if (res?.data?.id === id) setUpdatedPlan(res.data);
      // The plan may have closed while this form was open.
      if (res?.data?.status) setForm((prev) => ({ ...prev, status: res.data.status }));
      hasUnsavedAiChanges.current = false;
      setSaveError(null);
      setSaved(true);
    },
    onError: () => { setSaved(false); setSaveError(SAVE_FAILED); },
    onSettled: () => {
      submitInFlight.current = false;
    },
  });

  const abandonMutation = useMutation({
    mutationFn: ({ id, reason }) =>
      apiFetch(`${API_BASE}/trade-plans/${id}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ status: "abandoned", abandonment_reason: reason }),
      }).then(jsonOrThrow),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ["tradePlans"] });
      queryClient.invalidateQueries({ queryKey: ["gracePeriodAlerts"] }); // ST-30: plan line in the grace view
      setShowAbandonModal(false);
      setAbandonReason("");
      if (res.data) {
        setForm((prev) => ({ ...prev, status: "abandoned" }));
      }
    },
  });

  const set = (field) => (e) =>
    setForm((prev) => ({ ...prev, [field]: e.target.value }));

  // ST-07 (BLG-FE-143, EPIC-03, v8.5): narrative fields are the ones
  // generate-plan populates with AI content (setup_thesis, entry_rationale,
  // confirmation_criteria, early_exit_conditions). A manual edit to any of
  // them means the saved content is no longer purely AI-generated, so the
  // thesis_model_version/thesis_prompt_version must be cleared -- same
  // signal setup_thesis's own onChange already used for isAiDraft/
  // isClaudeDraft (below), extended to also clear the version fields.
  const setNarrativeField = (field) => (e) => {
    setForm((prev) => ({
      ...prev,
      [field]: e.target.value,
      thesis_model_version: null,
      thesis_prompt_version: null,
    }));
    if (isAiDraft) setIsAiDraft(false);
    if (isClaudeDraft) setIsClaudeDraft(false);
  };

  const handleChecklistToggle = (idx) => {
    setForm((prev) => {
      const items = prev.checklist_items.map((item, i) =>
        i === idx ? { ...item, checked: !item.checked } : item
      );
      return { ...prev, checklist_items: items, checklist_completed: judgementComplete(items) };
    });
  };

  const handleSubmit = () => {
    if (submitInFlight.current) return;
    if (!(form.ticker || "").trim()) {
      setSaveAttempted(true);
      setFocusSummary((n) => n + 1);
      return;
    }
    setSaveError(null);
    submitInFlight.current = true;
    const toNum = (v, parse) => (v === "" || v == null ? null : (n => isNaN(n) ? null : n)(parse(v)));
    // §6.5 (ST-12): the two system items are saved with "auto": true and
    // checked = their status; checklist_completed covers the judgement items
    // (ESC-EXEC-20261126-01).
    const checklistItems = withSystemStatus(form.checklist_items, {
      sizeStatus: positionSizeStatus(preEntrySnapshot),
      stopValue: form.planned_stop_price,
    });
    const payload = {
      ...form,
      checklist_items: checklistItems,
      checklist_completed: judgementComplete(checklistItems),
      regime_context_at_entry: form.regime_context_at_entry || regimeFromHealth || null,
      r_target: toNum(form.r_target, parseFloat),
      planned_quantity: toNum(form.planned_quantity, v => parseInt(v, 10)),
      planned_entry_price: toNum(form.planned_entry_price, parseFloat),
      planned_stop_price: toNum(form.planned_stop_price, parseFloat),
      is_ai_draft: isClaudeDraft,
      // ST-05 (BLG-FE-271, v9.16): trade_plan.md v1.22 §5e — the dated result
      // the Pre-Entry Validation panel holds, or null when it holds none. Trade
      // Entry reads it with the acknowledgement below (position_form.md v1.14).
      pre_entry_validation_snapshot: preEntrySnapshot,
      pre_entry_override_acknowledged: !!form.pre_entry_override_acknowledged,
    };
    // ST-29 (BLG-FE-277, v9.20; §5e v1.37, Frontend Specifications owner ruling
    // 2026-12-22): on edit, null asks PUT to clear the stored snapshot, so send it
    // only when Planned Shares is empty. While the check is loading or has failed,
    // leave the field out and the stored result is kept. This applies to every
    // update: an opened plan (editId) and one created earlier on this page
    // (createdId), whose "Update Plan" is a PUT too (BLG-FE-361, PR #2408 review).
    const targetId = editId || createdId;
    if (targetId && !preEntrySnapshot && hasPlannedShares(form.planned_quantity)) {
      delete payload.pre_entry_validation_snapshot;
    }
    // ST-59: a status the user did not change is not sent, so a plan that closed while
    // this form was open still saves its other fields.
    if (targetId && payload.status === savedPlan?.status) delete payload.status;
    if (targetId) {
      updateMutation.mutate({ id: targetId, data: payload });
    } else {
      createMutation.mutate(payload);
    }
  };

  const isPending = createMutation.isPending || updateMutation.isPending;
  // Derive abandonment state from the fetched plan OR form state (onSuccess removed in RQ v5)
  const isAbandoned = existingPlan?.status === "abandoned" || form.status === "abandoned";
  // closed and abandoned are final (ST-59, BLG-BE-214, v9.23): no status control changes them.
  const isStatusFinal = isAbandoned || savedPlan?.status === "closed";
  const abandonReasonValid = abandonReason.trim().length >= 10;
  const tickerError = saveAttempted && !(form.ticker || "").trim() ? "Enter a ticker to save the plan." : null;
  const planErrors = tickerError ? [{ fieldId: TICKER_FIELD_ID, message: tickerError }] : [];
  const abandonReasonError = abandonReasonTouched && !abandonReasonValid ? "Enter a reason of at least 10 characters." : null;
  // §5g: a section with no rendered field is left out. Only What-if sizing can
  // be empty: WhatIfSizingPreview renders nothing until the stop is a positive
  // number (its own §5d.1 gate, same parse).
  const sizingVisible = isStopLevelValid(form.planned_stop_price);
  const planSections = PLAN_SECTIONS.filter((s) => s.id !== "sizing" || sizingVisible);

  return (
    <div className="space-y-6">
      <PageHeader
        title={PAGE_LABELS.TradePlan}
        parent={{ label: PAGE_LABELS.TradePlans, to: "/TradePlans" }}
        description={
          <div className="flex items-center gap-2 flex-wrap">
            <span>{form.ticker ? `${form.ticker} — ${form.market}` : "Document your pre-trade reasoning"}</span>
            {(existingPlan?.status || form.status) && (
              <TradePlanStatusBadge status={existingPlan?.status || form.status} />
            )}
          </div>
        }
        actions={
          <div className="flex items-center gap-2">
            {savedPlan?.id && isStartTradeEligible(savedPlan) && !isAbandoned && (
              <Button
                variant="outline"
                size="sm"
                data-testid="start-trade-from-plan-btn"
                onClick={() =>
                  navigate("/TradeEntry", {
                    state: {
                      trade_plan_prefill: {
                        id: savedPlan.id,
                        ticker: savedPlan.ticker,
                        market: savedPlan.market || "US",
                        entry_price: savedPlan.planned_entry_price,
                        stop_price: savedPlan.planned_stop_price,
                        quantity: savedPlan.planned_quantity,
                      },
                    },
                  })
                }
                className="border-emerald-500/40 text-app-positive hover:bg-emerald-500/10 hover:text-emerald-800 dark:hover:text-emerald-300"
              >
                <Rocket className="w-4 h-4 mr-1" />
                Start Trade from Plan
              </Button>
            )}
            {editId && !isStatusFinal && (
              <Button
                ref={abandonTriggerRef}
                variant="outline"
                size="sm"
                onClick={() => { abandonMutation.reset(); setShowAbandonModal(true); }}
                className="border-amber-500/50 text-app-warning hover:bg-amber-500/10 hover:text-amber-800 dark:hover:text-amber-300"
              >
                <AlertTriangle className="w-4 h-4 mr-1" />
                Abandon Plan
              </Button>
            )}
            {editId && existingPlan && (
              <Button
                variant="outline"
                size="sm"
                data-testid="clone-plan-btn"
                aria-label={`Clone ${existingPlan.ticker} plan`}
                onClick={() => navigate(`/TradePlan?clone_from=${existingPlan.id}`)}
                className="border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <Copy className="w-4 h-4 mr-1" />
                Clone
              </Button>
            )}
            {editId && existingPlan && (
              <Button
                variant="outline"
                size="sm"
                data-testid="print-export-pdf-btn"
                onClick={() => window.print()}
                className="border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <Printer className="w-4 h-4 mr-1" />
                Print / Export PDF
              </Button>
            )}
            <Button
              variant="ghost"
              size="sm"
              onClick={() => navigate(-1)}
              className="text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
            >
              <ArrowLeft className="w-4 h-4 mr-1" />
              Back
            </Button>
          </div>
        }
      />

      {positionId && existingByPosition && !editId && (
        <div className="rounded-xl bg-amber-500/10 border border-amber-500/30 px-4 py-3 text-sm text-amber-800 dark:text-amber-300">
          An existing trade plan was found for this position.{" "}
          <button
            className="underline hover:text-amber-800 dark:hover:text-amber-200"
            onClick={() =>
              navigate(`/TradePlan?edit=${existingByPosition.id}&position_id=${positionId}&ticker=${form.ticker}&market=${form.market}`)
            }
          >
            Edit it instead
          </button>
        </div>
      )}

      {saved && (
        <div className="rounded-xl bg-emerald-500/10 border border-emerald-500/30 px-4 py-3 text-sm text-emerald-800 dark:text-emerald-300">
          Trade plan saved successfully.
        </div>
      )}

      {cloneSource && !saved && (
        <div data-testid="clone-banner">
          <StandingAlert
            severity="info"
            dismissible={false}
            message={`Cloned from ${cloneSource.ticker} plan (${
              cloneSource.created_at && !isNaN(new Date(cloneSource.created_at))
                ? format(new Date(cloneSource.created_at), "d MMM yyyy")
                : "date unknown"
            }). Nothing is saved until you click Save Plan.`}
          />
        </div>
      )}

      {isAbandoned && (existingPlan?.abandonment_reason || form.abandonment_reason) && (
        <div className="rounded-xl bg-red-500/10 border border-red-500/30 px-4 py-3 text-sm text-red-800 dark:text-red-300">
          <span className="font-medium">Reason for abandoning: </span>
          {existingPlan?.abandonment_reason || form.abandonment_reason}
        </div>
      )}

      <div className="space-y-4 lg:space-y-0 lg:grid lg:grid-cols-[minmax(0,1fr)_12rem] lg:gap-6 print:block">
      <SectionIndex sections={planSections} className="lg:order-2" ready={formPopulated} />
      <div className="lg:order-1 min-w-0 rounded-2xl bg-app-card border border-app-line p-6 space-y-8">

        <ErrorSummary errors={planErrors} summaryRef={summaryRef} testId="trade-plan-error-summary" />

        <PlanSection id="basics">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Field label="Ticker" htmlFor={TICKER_FIELD_ID}>
            <TextInput
              id={TICKER_FIELD_ID}
              value={form.ticker}
              onChange={set("ticker")}
              placeholder="e.g. AAPL"
              {...fieldErrorProps(TICKER_FIELD_ID, tickerError)}
            />
            <FieldError fieldId={TICKER_FIELD_ID} message={tickerError} />
          </Field>
          <Field label="Market" labelId="trade-plan-market-label">
            <select
              aria-labelledby="trade-plan-market-label"
              className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              value={form.market}
              onChange={set("market")}
            >
              <option value="US">US</option>
              <option value="UK">UK</option>
            </select>
          </Field>
          <Field label="Status" labelId="trade-plan-status-label">
            <select
              aria-labelledby="trade-plan-status-label"
              className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:opacity-50"
              value={form.status}
              onChange={set("status")}
              disabled={isStatusFinal}
            >
              {STATUSES.map((s) => (
                <option key={s} value={s}>{STATUS_LABELS[s] || s}</option>
              ))}
              {isAbandoned && <option value="abandoned">Abandoned</option>}
            </select>
          </Field>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Field label="R Target">
            <TextInput
              type="number"
              value={form.r_target}
              onChange={set("r_target")}
              placeholder="e.g. 2.5"
            />
          </Field>
          <Field label="Regime at Entry">
            <div className="px-3 py-2 text-sm bg-app-raised border border-slate-200 dark:border-slate-700 rounded-lg text-slate-700 dark:text-slate-300 min-h-[38px] flex items-center">
              {/* ST-05 (BLG-FE-310, v9.19): a label, not the stored code (trade_plan.md §Regime at Entry Display). */}
              {regimeShown
                ? regimeLabel(regimeShown, regimeMarket)
                : (editId && loadingExisting) || !(healthData || healthError)
                  ? <span className="text-slate-600 dark:text-slate-400 italic">loading…</span>
                  : "—"}
            </div>
          </Field>
        </div>

        {/* Trade Plan Tags — ST-05 (v6.8, BLG-FEAT-52). Independent from position/journal
            tags (journal_components.md); data-only field on trade_plans.trade_tags. */}
        <Field label={`Tags (${form.trade_tags.length}/${TRADE_TAG_MAX_COUNT})`}>
          <div className="space-y-2" data-testid="trade-plan-tags">
            {form.trade_tags.length > 0 ? (
              <div className="flex flex-wrap gap-2">
                {form.trade_tags.map((tag) => (
                  <span
                    key={tag}
                    className="inline-flex items-center gap-1 px-3 py-1 rounded-full text-xs font-medium bg-cyan-500/20 text-cyan-800 dark:text-cyan-400 border border-cyan-500/30"
                  >
                    {tag}
                    {!isAbandoned && (
                      <button
                        type="button"
                        data-testid={`trade-plan-tag-remove-${tag}`}
                        onClick={() => handleRemoveTradeTag(tag)}
                        className="hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors"
                        aria-label={`Remove tag ${tag}`}
                      >
                        <XIcon className="w-3 h-3" />
                      </button>
                    )}
                  </span>
                ))}
              </div>
            ) : (
              <p className="text-sm text-slate-600 dark:text-slate-400 italic">No tags</p>
            )}

            {!isAbandoned && form.trade_tags.length < TRADE_TAG_MAX_COUNT && (
              <div className="relative">
                <div className="relative">
                  <TagIcon className="w-4 h-4 text-app-muted absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    data-testid="trade-plan-tag-input"
                    type="text"
                    value={tagInput}
                    onChange={(e) => {
                      setTagInput(e.target.value);
                      setShowTagSuggestions(e.target.value.length > 0);
                    }}
                    onFocus={() => setShowTagSuggestions(tagInput.length > 0)}
                    onBlur={() => setTimeout(() => setShowTagSuggestions(false), 200)}
                    onKeyDown={handleTradeTagInputKeyDown}
                    placeholder="Type to add tags…"
                    className="w-full pl-9 pr-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg placeholder-slate-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                  />
                </div>
                {showTagSuggestions && (
                  <div className="absolute z-10 mt-1 w-full max-h-40 overflow-y-auto rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 shadow-lg">
                    {existingTradeTags
                      .filter((t) => t.toLowerCase().includes(tagInput.toLowerCase()) && !form.trade_tags.includes(t))
                      .map((t) => (
                        <button
                          type="button"
                          key={t}
                          onClick={() => handleAddTradeTag(t)}
                          className="block w-full text-left px-3 py-2 text-sm text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
                        >
                          {t}
                        </button>
                      ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </Field>
        </PlanSection>

        <PlanSection id="setup">
        {!editId && <SignalContextPanel signal={linkedSignal} market={form.market} />}

        <Field label="Setup Type" labelId="trade-plan-setup-type-label">
          <select
            data-testid="setup-type-select"
            aria-labelledby="trade-plan-setup-type-label"
            className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
            value={form.setup_type || ""}
            onChange={(e) => setForm((prev) => ({ ...prev, setup_type: e.target.value || null }))}
          >
            {SETUP_TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </Field>

        {/* Setup Quality Score — ST-09 (v6.1) */}
        <SetupQualityScorePanel ticker={form.ticker} />

        <NewsContextPanel ticker={form.ticker} market={form.market} />
        </PlanSection>

        <PlanSection id="entry">

        {/* Pre-Entry Validation — ST-03 / ST-16. ST-08 (BLG-FE-256, v9.16): trade_plan.md v1.22 §5f
            field order — Entry | Stop, then the suggested size, then Planned Shares, then the panel. */}
        <div className="grid grid-cols-2 gap-3">
          <Field label="Planned Entry Price (optional)">
            <TextInput
              type="number"
              data-testid="planned-entry-price-input"
              value={form.planned_entry_price}
              onChange={set("planned_entry_price")}
              placeholder="e.g. 150.00"
            />
          </Field>
          <Field label="Planned Stop Price (optional)">
            <TextInput
              type="number"
              data-testid="planned-stop-price-input"
              value={form.planned_stop_price}
              onChange={(e) => {
                stopTyped.current = true;
                set("planned_stop_price")(e);
              }}
              placeholder="e.g. 142.00"
            />
          </Field>
        </div>
        <PlanSuggestedSize
          ticker={form.ticker}
          market={form.market}
          entryPrice={form.planned_entry_price}
          stopPrice={form.planned_stop_price}
          riskPercent={defaultRiskPercent}
          shares={form.planned_quantity}
          sharesTyped={sharesTyped}
          onPrefill={(v) => setForm((prev) => ({ ...prev, planned_quantity: v }))}
          onUse={(v) => setForm((prev) => ({ ...prev, planned_quantity: v }))}
        />
        <PlanStoredStopNote
          entryPrice={form.planned_entry_price}
          stopPrice={form.planned_stop_price}
          atrValue={getSignalAtr(linkedSignal)}
          market={form.market}
        />
        <Field label="Planned Shares (for pre-entry checks)">
          <TextInput
            type="number"
            data-testid="planned-quantity-input"
            value={form.planned_quantity}
            onChange={(e) => {
              setSharesTyped(true);
              set("planned_quantity")(e);
            }}
            placeholder="e.g. 50"
          />
        </Field>
        <PreEntryValidationPanel
          ticker={form.ticker}
          market={form.market}
          quantity={form.planned_quantity}
          entryPrice={form.planned_entry_price}
          stopPrice={form.planned_stop_price}
          overrideAcknowledged={form.pre_entry_override_acknowledged}
          onOverrideChange={(val) => {
            setForm((prev) => ({ ...prev, pre_entry_override_acknowledged: val }));
            if (val) onAckTicked();
          }}
          onResultChange={handlePreEntryResult}
          acknowledgementResetReason={ackResetReason}
        />
        </PlanSection>

        <PlanSection id="thesis">
        <div className="space-y-1">
          <div className="flex items-center justify-between">
            <label className="text-xs font-medium text-slate-600 dark:text-slate-400 uppercase tracking-wide">Setup Thesis</label>
            <div className="flex items-center gap-2">
              {isAiDraft && (
                <span data-testid="ai-draft-badge" className="inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs bg-violet-500/20 text-violet-800 dark:text-violet-300 border border-violet-500/30">
                  <Sparkles size={10} />
                  AI draft
                </span>
              )}
              <button
                type="button"
                data-testid="generate-thesis-btn"
                onClick={() => {
                  const draft = generateThesisTemplate({
                    setupType: form.setup_type,
                    ticker: form.ticker,
                    market: form.market,
                    signal: linkedSignal,
                    headlines: newsForGenerator,
                  });
                  // ST-07: this is a client-side template fill, not a Claude
                  // call -- clear any prior thesis_model_version/
                  // thesis_prompt_version so a save after this never records
                  // AI-generation metadata for content Claude didn't produce.
                  setForm((prev) => ({
                    ...prev,
                    setup_thesis: draft,
                    thesis_feedback: null,
                    thesis_model_version: null,
                    thesis_prompt_version: null,
                  }));
                  setIsAiDraft(true);
                  setIsClaudeDraft(false);
                }}
                className="flex items-center gap-1 text-xs text-violet-700 dark:text-violet-400 hover:text-violet-800 dark:hover:text-violet-300 transition-colors"
                title="Generate thesis from setup type and signal data"
              >
                <Sparkles size={12} />
                Generate thesis
              </button>
              {/* ST-12 (BLG-OPS-213, v9.16): no client-side key check. The
                  backend holds ANTHROPIC_API_KEY; POST /trade-plans/generate-plan
                  answers available:false without it, and the message below
                  shows (BLG-FE-287). */}
              {form.ticker && (
                <button
                  type="button"
                  data-testid="improve-with-ai-btn"
                  disabled={isAiLoading}
                  className="flex items-center gap-1 text-xs text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  onClick={async () => {
                    setIsAiLoading(true);
                    setAiDraftFailed(false);
                    setAiWithheld([]);
                    let drafted = false;
                    try {
                      const res = await apiFetch(`${API_BASE}/trade-plans/generate-plan`, {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                          ticker: form.ticker,
                          market: form.market,
                          setup_type: form.setup_type,
                          signal_data: linkedSignal || null,
                          planned_entry_price: form.planned_entry_price !== "" ? parseFloat(form.planned_entry_price) : null,
                          planned_stop_price: form.planned_stop_price !== "" ? parseFloat(form.planned_stop_price) : null,
                          planned_quantity: form.planned_quantity !== "" ? parseInt(form.planned_quantity, 10) : null,
                          r_target: form.r_target !== "" ? parseFloat(form.r_target) : null,
                        }),
                      });
                      const json = await res.json();
                      const d = json?.data;
                      if (d?.available && d?.fields) {
                        const f = d.fields;
                        const withheld = d.withheld_fields || [];
                        setForm((prev) => {
                          const updatedChecklist = linkedSignal
                            ? prev.checklist_items.map((item) =>
                                item.id === "signal_confirmed" ? { ...item, checked: true } : item
                              )
                            : prev.checklist_items;
                          return {
                            ...prev,
                            ...(f.setup_thesis ? { setup_thesis: f.setup_thesis } : {}),
                            ...(f.entry_rationale ? { entry_rationale: f.entry_rationale } : {}),
                            ...(f.confirmation_criteria ? { confirmation_criteria: f.confirmation_criteria } : {}),
                            ...(f.early_exit_conditions ? { early_exit_conditions: f.early_exit_conditions } : {}),
                            ...(f.regime_context_at_entry ? { regime_context_at_entry: f.regime_context_at_entry } : {}),
                            ...(f.r_target != null ? { r_target: f.r_target } : {}),
                            checklist_items: updatedChecklist,
                            thesis_feedback: null,
                            // ST-07 (BLG-FE-143): this IS the real Claude
                            // path -- record what generated it so a save
                            // right after this (no further manual edits)
                            // persists genuine AI-generation provenance.
                            // ST-81: not when a withheld section keeps text
                            // this version didn't write (the trader's own, or
                            // an earlier version's).
                            ...(withheld.some((name) => prev[name]?.trim()) &&
                            !(prev.thesis_model_version === d.model_version && prev.thesis_prompt_version === d.prompt_version)
                              ? { thesis_model_version: null, thesis_prompt_version: null }
                              : {
                                  thesis_model_version: d.model_version || null,
                                  thesis_prompt_version: d.prompt_version || null,
                                }),
                          };
                        });
                        // A withheld thesis keeps what the form held, so it
                        // keeps its label too: none on the trader's own text.
                        const thesisKept = withheld.includes("setup_thesis");
                        setIsAiDraft((prev) => (thesisKept ? prev : true));
                        setIsClaudeDraft((prev) => (thesisKept && thesisText.current ? prev : true));
                        setFeedbackJustGiven(false);
                        hasUnsavedAiChanges.current = true;
                        setAiWithheld(withheld);
                        drafted = true;
                      }
                    } catch (_) {
                      // Shown by the message below.
                    }
                    setAiDraftFailed(!drafted);
                    setIsAiLoading(false);
                  }}
                >
                  <Sparkles size={12} />
                  {isAiLoading ? "Generating…" : "Improve with AI"}
                </button>
              )}
            </div>
          </div>
          {aiDraftFailed && (
            <p role="alert" data-testid="ai-draft-error" className="text-sm text-rose-700 dark:text-rose-400">
              AI drafting is unavailable right now. The form was not changed.
            </p>
          )}
          {withheldSections && (
            <p role="status" data-testid="ai-draft-withheld" className="text-xs text-app-warning">
              The AI's text for {withheldSections} didn't pass its check, so that part of the form was not changed.
            </p>
          )}
          {isClaudeDraft && form.setup_thesis?.trim() && (
            <div className="flex items-center gap-3" data-testid="thesis-feedback-control">
              {form.thesis_feedback && feedbackJustGiven ? (
                <span className="text-xs text-slate-600 dark:text-slate-400" data-testid="thesis-feedback-confirmation">
                  Thanks — feedback recorded.
                </span>
              ) : (
                <>
                  <button
                    type="button"
                    data-testid="thesis-feedback-useful"
                    disabled={!!form.thesis_feedback}
                    aria-pressed={form.thesis_feedback === "useful"}
                    onClick={() => {
                      setForm((prev) => ({ ...prev, thesis_feedback: "useful" }));
                      setFeedbackJustGiven(true);
                      setTimeout(() => setFeedbackJustGiven(false), 2000);
                    }}
                    className={`flex items-center gap-1 text-xs transition-colors disabled:cursor-not-allowed ${
                      form.thesis_feedback === "useful" ? "text-app-positive" : "text-slate-600 dark:text-slate-400 hover:text-slate-600 dark:hover:text-slate-600 dark:text-slate-400"
                    }`}
                  >
                    <ThumbsUp size={12} />
                    Useful
                  </button>
                  <button
                    type="button"
                    data-testid="thesis-feedback-not-useful"
                    disabled={!!form.thesis_feedback}
                    aria-pressed={form.thesis_feedback === "not_useful"}
                    onClick={() => {
                      setForm((prev) => ({ ...prev, thesis_feedback: "not_useful" }));
                      setFeedbackJustGiven(true);
                      setTimeout(() => setFeedbackJustGiven(false), 2000);
                    }}
                    className={`flex items-center gap-1 text-xs transition-colors disabled:cursor-not-allowed ${
                      form.thesis_feedback === "not_useful" ? "text-app-negative" : "text-slate-600 dark:text-slate-400 hover:text-slate-600 dark:hover:text-slate-600 dark:text-slate-400"
                    }`}
                  >
                    <ThumbsDown size={12} />
                    Not useful
                  </button>
                </>
              )}
            </div>
          )}
          <textarea
            data-testid="setup-thesis-textarea"
            className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg placeholder-slate-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring resize-none"
            rows={3}
            value={form.setup_thesis}
            onChange={setNarrativeField("setup_thesis")}
            placeholder="Describe the setup — what technical or fundamental condition makes this a candidate?"
          />
        </div>
        </PlanSection>

        <PlanSection id="rules">
        <Field label="Entry Rationale">
          <TextArea
            rows={3}
            value={form.entry_rationale}
            onChange={setNarrativeField("entry_rationale")}
            placeholder="Why enter now? What specific trigger confirms the thesis?"
          />
        </Field>

        <Field label="Confirmation Criteria">
          <TextArea
            rows={2}
            value={form.confirmation_criteria}
            onChange={setNarrativeField("confirmation_criteria")}
            placeholder="What must be true before pressing the button? (e.g. volume > 1.5× avg, no earnings within 5 days)"
          />
        </Field>

        <Field label="Early Exit Conditions">
          <TextArea
            rows={2}
            value={form.early_exit_conditions}
            onChange={setNarrativeField("early_exit_conditions")}
            placeholder="Under what conditions would you exit before the stop is hit?"
          />
        </Field>

        <Field label="Invalidation Condition">
          <TextArea
            rows={2}
            data-testid="invalidation-condition-input"
            value={form.invalidation_condition}
            onChange={set("invalidation_condition")}
            placeholder="What would prove this thesis wrong? (optional)"
          />
        </Field>

        </PlanSection>

        {/* What-If Sizing Preview — ST-05 (v8.9, BLG-FEAT-91), trade_plan.md §5d */}
        {/* Hidden, not unmounted, while the stop is not a positive number, so
            the panel's own entry price, FX override and collapse state survive
            a stop edit that passes through "" or "0." (review finding). */}
        <PlanSection id="sizing" hidden={!sizingVisible}>
          <WhatIfSizingPreview
            ticker={form.ticker}
            market={form.market}
            stopLevel={form.planned_stop_price}
            defaultRiskPercent={defaultRiskPercent}
          />
        </PlanSection>

        <PlanSection id="checklist">
        <Field label="Pre-Entry Checklist">
          <EntryChecklist
            items={form.checklist_items}
            ticker={form.ticker}
            onToggle={handleChecklistToggle}
            sizeStatus={positionSizeStatus(preEntrySnapshot)}
            stopValue={form.planned_stop_price}
            market={form.market}
          />
        </Field>
        </PlanSection>

        {!isAbandoned && (
          <div className="flex flex-col items-end gap-2">
            {saveError && (
              <p role="alert" data-testid="trade-plan-save-error" className="text-sm text-rose-700 dark:text-rose-400">
                {saveError}
              </p>
            )}
            <Button
              onClick={handleSubmit}
              disabled={isPending}
            >
              <Save className="w-4 h-4 mr-2" />
              {isPending ? "Saving…" : (editId || createdId) ? "Update Plan" : "Save Plan"}
            </Button>
          </div>
        )}
      </div>
      </div>

      {/* Abandon modal — Radix Dialog primitive for focus trap/restoration (ST-07, BLG-FE-136, EPIC-02, v8.0) */}
      <Dialog
        open={showAbandonModal}
        onOpenChange={(open) => {
          if (!open && !abandonMutation.isPending) {
            setShowAbandonModal(false);
            setAbandonReason("");
            setAbandonReasonTouched(false);
          }
        }}
      >
        <DialogContent
          className="w-full max-w-md !rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 p-6 space-y-4 mx-4"
          onCloseAutoFocus={(e) => {
            // Radix's default onCloseAutoFocus focuses context.triggerRef, which is only
            // populated by <DialogTrigger> — this modal is opened via a plain Button (not
            // DialogTrigger) so that ref is never set. Focus the actual trigger button
            // directly instead, per the decision record's focus-restoration requirement.
            e.preventDefault();
            abandonTriggerRef.current?.focus();
          }}
        >
          <div className="flex items-center gap-3">
            <AlertTriangle className="w-5 h-5 text-app-warning flex-shrink-0" />
            <DialogTitle className="text-lg font-semibold text-app-fg">
              Abandon trade plan for {form.ticker}?
            </DialogTitle>
          </div>
          <p className="text-sm text-slate-600 dark:text-slate-400">
            This plan will be marked as abandoned. You will not be prompted to enter this position again based on this plan.
          </p>
          <div className="space-y-1">
            <label htmlFor={ABANDON_REASON_ID} className="text-xs font-medium text-slate-600 dark:text-slate-400 uppercase tracking-wide">
              Reason for abandoning <span className="text-app-negative">*</span>
            </label>
            <textarea
              id={ABANDON_REASON_ID}
              ref={abandonReasonRef}
              {...fieldErrorProps(ABANDON_REASON_ID, abandonReasonError)}
              rows={3}
              className="w-full px-3 py-2 text-sm bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 rounded-lg text-app-fg placeholder-slate-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring resize-none"
              placeholder="Describe why you're abandoning this plan (min 10 characters)"
              value={abandonReason}
              onChange={(e) => setAbandonReason(e.target.value)}
              onBlur={() => setAbandonReasonTouched(true)}
            />
            <FieldError fieldId={ABANDON_REASON_ID} message={abandonReasonError} className="mt-0" />
            {abandonMutation.isError && (
              <p role="alert" data-testid="abandon-error" className="text-sm text-app-negative">{ABANDON_FAILED}</p>
            )}
          </div>
          <div className="flex gap-3 justify-end">
            <Button
              variant="ghost"
              onClick={() => { setShowAbandonModal(false); setAbandonReason(""); setAbandonReasonTouched(false); }}
              className="text-slate-600 dark:text-slate-400"
            >
              Cancel
            </Button>
            <Button
              disabled={abandonMutation.isPending}
              onClick={() => {
                // Single-field dialog: no summary; the message shows and the field takes focus.
                if (!abandonReasonValid) {
                  setAbandonReasonTouched(true);
                  abandonReasonRef.current?.focus();
                  return;
                }
                abandonMutation.mutate({ id: editId, reason: abandonReason.trim() });
              }}
              // ST-25 (BLG-FE-221, v9.13): cn() merges with tailwind-merge, so the
              // amber-700 fill replaces Button's default bg-primary without `!`.
              className="bg-amber-700 hover:bg-amber-800 text-white border-0"
            >
              {abandonMutation.isPending ? "Abandoning…" : "Abandon Plan"}
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
