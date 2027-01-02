**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.48
**Last Updated:** 2027-01-02 (ST-59, EPIC-04, v9.23, BLG-BE-214 — closed and abandoned plans are final on the page; a refused abandon says so); prior — 2026-12-31 (v9.23 design gate — stored-stop wording by source; checklist locks at entry; regime fill only before entry; index after a load failure); prior — 2026-12-30 (ST-87, EPIC-07, v9.22, BLG-QA-254 — §2: "Plan this" keeps the stored ticker form); prior history retained — see prior entries in version control
**Design Source (v1.42 additions):** docs/design/2026-12-29__release-v9.22/pre-entry-checks/decision_record.md, docs/design/2026-12-29__release-v9.22/plan-path/decision_record.md, docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md
**Design Source (v1.22 snapshot, Plan this, suggested size):** docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/decision_record.md, docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md
**Design Source (v1.16 setup_type copy fix):** docs/design/2026-09-23__release-v9.7/trade-plan-clone-setup-type/decision_record.md
**Design Source (v1.15 clone as new plan):** docs/design/2026-09-21__release-v9.6/trade-plan-clone/decision_record.md
**Design Source (v1.15 stale plan marker):** docs/design/2026-09-21__release-v9.6/trade-plan-stale-marker/decision_record.md
**Design Source (v1.7 what-if sizing preview):** docs/design/2026-08-17__release-v8.9/what-if-sizing-risk-simulator/ux_spec.md
**Design Source (v1.7 concentration-aware sizing display):** docs/design/2026-08-17__release-v8.9/correlation-sector-concentration-sizing/decision_record.md
**Design Source (v1.5 invalidation condition):** docs/design/2026-08-12__release-v8.7/thesis-invalidation-condition/decision_record.md
**Design Source (v1.5 link confirmation toast):** docs/design/2026-08-12__release-v8.7/trade-plan-link-confirmation-toast/decision_record.md
**Design Source (v1.4 setup thesis digest):** docs/design/2026-08-11__release-v8.6/ai-thesis-digest-order-placement/ux_spec.md
**Design Source (v1.3 checklist keyboard accessibility):** docs/design/2026-07-30__release-v8.0/entry-checklist-keyboard-accessibility/decision_record.md
**Design Source (v1.3 abandon modal focus trap):** docs/design/2026-07-30__release-v8.0/abandon-modal-focus-trap/decision_record.md
**Design Source (v1.2 print/export PDF):** docs/design/2026-07-20__release-v7.6/print-pdf-export/ux_spec.md
**Design Source (v1.1 bulk actions):** docs/design/2026-07-17__release-v7.5/bulk-actions-toolbar/ux_spec.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source (v1.0 Start Trade from Plan):** docs/design/2026-07-15__release-v7.2/start-trade-from-plan/ux_spec.md (BLG-FE-109)
**Design Source (v0.1):** docs/design/2026-04-29__release-v3.1/trade-plan/ux_spec.md (v3.1 — artefact reference only; file not present in repo)
**Design Source (v0.2 checklist):** docs/design/2026-05-05__release-v3.2/pre-trade-entry-checklist/ux_spec.md
**Design Source (v0.3 abandonment + badges):** docs/design/2026-05-09__release-v3.3/trade-plan-quick-wins/ux_spec.md §A, §B
**Design Source (v0.5 signal context panel):** docs/design/2026-05-18__release-v3.7/signal-context-panel/ux_spec.md
**Design Source (v0.6 quality score):** docs/design/2026-05-18__release-v3.7/quality-score-display/ux_spec.md
**Design Source (v0.7 quality score v2):** docs/design/2026-05-21__release-v3.9/setup-quality-score-v2/ux_spec.md
**Design Source (v0.8 thesis feedback):** docs/design/2026-07-02__release-v6.5/thesis-feedback-mechanism/ux_spec.md
**Design Source (v0.9 tags):** docs/design/2026-07-08__release-v6.8/trade-tagging/ux_spec.md
**API contract:** docs/specs/api_contracts/trade_plan_endpoints.md
**v0.4 Sign-off:** Head of Specs Team — 2026-05-14 (BLG-SPEC-28: §6.2 pre-population rules correction)

---

# trade_plan.md — Trade Plan

**Purpose:** The Trade Plan pages cover the trade plan list, creation/edit form, and detail view. Trade Plans capture the pre-trade rationale (ticker, stop level, risk/reward notes, entry checklist) for a prospective or active position. Introduced in v3.1 (PT-01); entry checklist added in v3.2 (PT-05).

---

## 1. Purpose and User Goals

Users should be able to:

- Create a trade plan before opening a position (pre-trade rationale capture)
- Record stop level, risk/reward notes, and complete the pre-trade entry checklist
- View all trade plans and their status
- Edit and update a trade plan as conditions evolve
- Navigate to the research view for the plan's ticker

---

## 2. Navigation and Routes

| Route | Purpose |
|-------|---------|
| `/trade-plans` | Trade plan list |
| `/trade-plans/new` | Create new trade plan (form) |
| `/trade-plans/new?ticker={ticker}` | Create new trade plan pre-populated with ticker |
| `/trade-plans/new?clone_from={id}` | Create new trade plan pre-populated from an existing plan (v1.15 — §4.5) |
| `/TradePlan?ticker={ticker}&market={market}&entry_price={price}[&signal_id={id}]` | "Plan this" from Signals or Screener (v1.22, ST-07). Pre-fills Ticker, Market and Planned Entry Price. `signal_id` selects the Signal Context signal (§5a.1). Applies to the new-plan form only, and never overwrites a typed value. The live route is `/TradePlan` (`navigation.md` v2.0 §Page Placement), and these parameters are read by `TradePlan.js` `useSearchParams`. |
| `/trade-plans/{id}` | Trade plan detail view |
| `/trade-plans/{id}/edit` | Edit trade plan |

**Ticker form (v1.46, ruling 2026-12-30, Frontend Specifications & UX Documentation Owner).** "Plan this" passes `ticker` exactly as the signal or screener row stores it. A UK share therefore keeps its `.L` suffix (`ticker=BP.L&market=UK`), the form's title reads "BP.L — UK", and the plan is saved under that ticker. Signals and Screener show the share without the suffix. The Signal Context match (§5a.1) uses the stored form.

- Top-level nav item: **"Trade Plans"**
- Page title (list): **"Trade Plans"**
- Page title (detail): **"{TICKER} — Trade Plan"**

---

## 3. API Reference

| Endpoint | Purpose |
|----------|---------|
| `GET /trade-plans` | List all trade plans (supports `?ticker={ticker}` filter) |
| `POST /trade-plans` | Create new trade plan |
| `GET /trade-plans/{id}` | Fetch single trade plan |
| `PUT /trade-plans/{id}` | Update trade plan (full replace) |
| `DELETE /trade-plans/{id}` | Delete trade plan |
| `GET /trade-plans/tags` | *(v0.9 — ST-05)* Tag autocomplete source for the Trade Plan Tag Editor (§5c) |

Canonical contract: `docs/specs/api_contracts/trade_plan_endpoints.md`

---

## 4. Trade Plan List

### 4.1 Page Header

- H1: **"Trade Plans"**
- Right-aligned: **"+ New Trade Plan"** button (primary action)

### 4.2 List Layout

One row per trade plan. Default sort: most recently updated first. Abandoned plans are marked by their "Abandoned" status badge; the row is not faded (v1.29, ST-08: opacity 0.7 failed WCAG AA in the light theme).

| Column | Source | Notes |
|--------|--------|-------|
| Ticker | `ticker` | Uppercase |
| Status | `status` | Badge per §9 Status Badge Scheme. Un-actioned plans older than 14 days also show the stale marker beneath the badge (§4.6, v1.15) |
| R Target | `r_target` | `{N}R` or `—` if null |
| Notes | `setup_thesis` | Truncated to ~60 chars; `—` if empty |
| Updated | `updated_at` | Relative timestamp |
| Actions | — | "View" link + "Edit" link (Edit hidden for abandoned plans) + "Clone" link (v1.15 — shown for every status, see §4.5) |

**Narrow-width behaviour (v1.17, ST-05, BLG-SPEC-158):** there is no card/stacked alternative — `src/pages/TradePlans.js` renders a single plain `<table>` inside an `overflow-x-auto` wrapper at every viewport width. Below `md` (768px) the user scrolls horizontally to reach columns past the viewport; no column is hidden or reprioritised.

### 4.3 Empty State

- Heading: **"No trade plans yet"**
- Body: "Create a trade plan before opening your next position."
- **"+ New Trade Plan"** button

### 4.4 Entry Points to Trade Plan Form

Per v3.1 design gate decision:
- Positions table: "Plan" button in Actions column
- Watchlist: "Plan" button in Actions column
- Research view: "Create Trade Plan" CTA (when no plan exists for the ticker)
- Direct URL: `/trade-plans/new`

### 4.5 Clone as New Plan (v1.15 — ST-01 BLG-FEAT-96)

**Design source:** docs/design/2026-09-21__release-v9.6/trade-plan-clone/decision_record.md

**Entry points:** a **"Clone"** text link in each list row's Actions column, and a **"Clone"** secondary (outline) button in the detail view header (§7). Shown for **every** status, including `abandoned` and `closed`. `aria-label`: `"Clone {TICKER} plan"`.

**Behaviour:** navigates to `/trade-plans/new?clone_from={plan_id}`; the creation form (§5) opens pre-populated from the source plan. **Nothing is persisted until "Save Trade Plan"** — "Cancel" discards. No new endpoint (the source is read via the existing detail read).

**Banner:** above the form fields, `StandingAlert` Info tone, non-dismissible, `data-testid="clone-banner"`: `"Cloned from {TICKER} plan ({source created date}). Nothing is saved until you click Save Trade Plan."`

| Copied | Reset / not copied |
|--------|--------------------|
| `ticker` (editable), `market` | `id`, `created_at`, `updated_at` — fresh on save |
| `setup_thesis`, `invalidation_condition` | `status` → **`draft`** (the lifecycle's only entry state) |
| `r_target` | **`position_id` — never copied** (would corrupt the SI-02 linked-plan count) |
| `setup_type` (v1.16, ST-02, BLG-FE-186) — copied unchanged, including `null` | Price-level fields (stop level, planned entry/stop prices) |
| Tags (§5c) | Checklist completion state (all items reset unchecked); abandonment reason/timestamp; Setup Quality Score; AI thesis feedback state |
| Checklist **template** (items only) | |

**`setup_type` ordering (v1.16):** the watchlisted-signal auto-fill pre-population (§5a) only fills `setup_type` when it is not already set (`prev.setup_type || "Momentum Continuation"`). Because clone copies the source's `setup_type` first, a copied value always wins over the auto-fill default — this ordering is intentional and must be preserved by any future refactor of either code path. Design source: `docs/design/2026-09-23__release-v9.7/trade-plan-clone-setup-type/decision_record.md`.

**Failure:** if the source cannot be loaded, the form opens blank and a Warning toast (6s) shows `"Couldn't load that plan to clone. Starting a blank plan."`

> **Status vocabulary note:** no `planned` status exists. `trade_plans.status` is `draft | research_pending | research_complete | entry_conditions_set | active | closed | abandoned` (§9; `data_model.md` §Position & Trade Plan Lifecycle State Diagram). Any reference to a "planned" plan in a backlog item means `draft`.

### 4.6 Stale Plan Marker (v1.15 — ST-02 BLG-FE-180)

**Design source:** docs/design/2026-09-21__release-v9.6/trade-plan-stale-marker/decision_record.md

A **display-only** marker on list rows for plans that have not been acted on. Same visual language as the Watchlist staleness indicator (`watchlist.md` §Staleness Indicator).

| Aspect | Spec |
|--------|------|
| Applies to | `status` ∈ `draft`, `research_pending`, `research_complete`, `entry_conditions_set` — never `active`, `closed`, `abandoned` |
| Age | `N = floor((now − updated_at) / 24h)`; marker shown when **`N > 14`** (first appears at 15). Threshold is one named constant, `STALE_PLAN_THRESHOLD_DAYS = 14`; not user-editable |
| Text | `"Stale ({N} days)"` with a `Clock` icon prefix |
| Style | `text-amber-700 dark:text-amber-400` (v1.29, ST-08: was `text-amber-600`, 3.19:1 on white); plain text + icon, **not** a filled pill (stays distinct from the filled amber `research_pending` badge in §9) |
| Placement | Status column, beneath (wide: beside) the status badge; the badge itself is unchanged |
| `aria-label` / `title` | `"Last updated {N} days ago — plan is stale"` / `"Last updated {absolute date}. Display only — nothing happens automatically."` |
| `data-testid` | `stale-plan-marker` |

**No automatic action** (`strategy_rules.md` §3): no auto-abandon, no sweep, and no "Keep" button (unlike the Watchlist).

---

## 5. Trade Plan Creation and Edit Form

### 5.1 Form Fields

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| Ticker symbol | Text | Yes | Uppercase-enforced; read-only on edit |
| Market | Radio: UK / US | Yes | |
| Status | Select | Yes | Draft / Active / Closed (Abandoned is set via Abandon action — not in this dropdown) |
| Stop Level | Numeric | No | Positive decimal; native currency |
| R Target | Numeric | No | R-multiple target (e.g. `2.5`); used for pre-population of CHK-04 (`r_target` non-null) |
| Invalidation Condition | Textarea | No | v1.5 — ST-01, BLG-FEAT-84. Placeholder: "What would prove this thesis wrong? (optional)". Manually authored — deliberately excluded from §5b's "Improve with AI" population list (see design source). Hidden entirely in the detail view when blank (§7). |
| Tags | Component (Tag Editor) | No | See §5c |
| Pre-Trade Checklist | Component | No | See §6 |

### 5.2 Actions (Form Footer)

- **"Save Trade Plan"** (primary) — `POST /trade-plans` (new) or `PUT /trade-plans/{id}` (edit)
- **"Cancel"** (secondary) — returns to previous page without saving

---

## 5c. Trade Plan Tags (v0.9 — ST-05 BLG-FEAT-52)

**Design source:** docs/design/2026-07-08__release-v6.8/trade-tagging/ux_spec.md

Independent tag field on `trade_plans` (`trade_tags`) — data-independent from the existing position/journal tags documented in `journal_components.md` (`GET /positions/tags`); same components reused for visual consistency only.

**Edit form / creation form:** Tag Editor (Autocomplete Input) — `journal_components.md` §4 behaviour unchanged (Enter to add, click X to remove, lowercase/hyphen validation, max 20 chars, dedup, tag limit). Autocomplete source: `GET /trade-plans/tags`.

**Detail view (read-only):** Tag List pill display, positioned directly below the core plan fields and above the Pre-Trade Checklist (§6) read-only section. Empty state: "No tags" (muted).

> **§13 Compliance:** Display-only classification field. No automated action taken on tag values.

**Playwright coverage required:** tag add/remove on the edit form (ST-05 AC-05).

---

## 5a. Signal Context Panel (v3.7 — BLG-FE-34)

**Design source:** docs/design/2026-05-18__release-v3.7/signal-context-panel/ux_spec.md

> **§13 Compliance:** Read-only reference panel. No automated position entry or trade recommendation. Pre-population is advisory; the user may edit or clear all pre-populated values.

The Signal Context panel is shown **in the trade plan creation form only**, below the core plan fields (§5.1) and above the Pre-Trade Entry Checklist (§6). It is hidden in edit mode (does not overwrite existing saved values).

### 5a.1 Presence Condition

Shown when a linked signal exists for the trade plan ticker: a signal record where `ticker` matches and `status = "watchlisted"`.

**v1.22 (ST-07, BLG-FE-255):** when the form was opened with `signal_id` ("Plan this" from Signals), the linked signal is that signal, for any status except `dismissed`, and the watchlisted lookup is skipped. If the fetch fails, the signal is not found, or its status is `dismissed`, the form uses the watchlisted lookup above, as if no `signal_id` were given (v1.23). *(v1.27, BLG-FE-295:)* if the trader then changes the ticker so it no longer matches the signal's (ignoring case and `.L`), the form has no linked signal: the panel and the §5f stored-stop line are hidden until the ticker matches again.

When no linked signal exists: panel is hidden entirely. No placeholder shown. No regression to current form behaviour.

### 5a.2 Panel Content

**Panel header:** "Signal Context" (read-only section, visually distinct — muted background, e.g. `bg-gray-50`)

| Field | Label | Format |
|-------|-------|--------|
| Signal rank | "Rank" | `#N` |
| Momentum % | "Momentum" | `+X.X%` (green) or `−X.X%` (red) |
| Price vs 200-day MA | "vs 200-day MA" | `X.X% above` or `X.X% below` |
| Regime | "Regime" | "On" (green badge) / "Off" (amber badge) |
| ATR (14d) | "ATR (14d)" | Currency-formatted, in the signal's native currency: `(current_price − initial_stop) / 5` when `initial_stop` is present (both markets), else UK `atr_value`, because a US signal's `atr_value` is GBP and a UK one is rounded to 4 dp against a 2 dp price (`signal_endpoints.md` v1.13). Not shown when it cannot be derived. *(v1.27, BLG-FE-296)* |
| Suggested stop | "Suggested stop" | Currency-formatted; sub-label "entry − 5×ATR" |

### 5a.3 Pre-Population Rules (creation form only)

On initial form load (new trade plan from signal context):

- **`setup_thesis`** pre-filled with: `"Rank {N} {market} momentum candidate. {momentum context.} Price {above/below} 200-day MA by {x.x}%. Regime {on/off}."` (user-editable; corrected from a stale `risk_reward_notes` reference — no such field exists in `src/pages/TradePlan.js`, confirmed via grep)
- **Stop Level** pre-filled with suggested stop: `entry_price − (5 × atr)` (user-editable; not overwritten if already set)
  - *v1.25 (ST-14, BLG-FE-282) — precise rule:* Planned Stop Price is filled with the value the Signal Context panel shows as "Suggested stop", from one shared helper `getSuggestedStop(signal)` (the signal's `initial_stop`, else `current_price − INITIAL_ATR_MULTIPLIER ×` the signal's native ATR — UK `atr_value`; a US signal without `initial_stop` has no native ATR and gets no pre-fill), rounded to 2 dp in the plan currency. It applies to both linked-signal routes ("Plan this" `signal_id` and the watchlisted lookup). Once the user has typed in the field (including clearing it), it is never overwritten, and a later entry-price change does not move it. *(v1.27:)* it applies only to the signal of the ticker the form opened with, and if the ticker is then changed while the stop is still the untouched pre-fill, the stop is cleared; a typed stop is kept. Design source: `docs/design/2026-11-11__release-v9.17/trade-plan-found-defects/decision_record.md` §4.1.

Pre-population does not apply in edit mode. Existing user-set values are never overwritten.

### 5a.4 Error / Loading States

- If signal fetch fails: panel hidden silently; no error shown; form submission unaffected
- While loading: single-line skeleton placeholder
- If no linked signal: panel hidden (not an error)

---

## 5b. Claude Thesis Generation & Feedback (v0.8 — ST-07 BLG-FE-46)

**Design source:** docs/design/2026-07-02__release-v6.5/thesis-feedback-mechanism/ux_spec.md

> **§13 Compliance:** Generated content is advisory only. The trader may use, edit, or discard it; nothing here gates trade entry or is treated as a recommendation.

Shown in the Setup Thesis field header row (creation and edit form), alongside the local template button:

- **"Generate thesis"** (`generate-thesis-btn`) — client-side template fill from setup type/signal/headlines; no model call.
- **"Improve with AI"** (`improve-with-ai-btn`, shown when a ticker is set; without a backend key the call answers `available: false` and the form is unchanged, §5b.2) — calls `POST /trade-plans/generate-plan` (Claude Haiku 4.5; see `docs/specs/api_contracts/ai_thesis_generation.md`), populating Setup Thesis, Entry Rationale, Confirmation Criteria, Early Exit Conditions, Regime Context, and R-Target. Sets `isAiDraft = true` and shows the **"AI draft"** badge (violet, `Sparkles` icon).

### 5b.1 Feedback Control

When an AI draft is present (`isAiDraft = true`, Claude-generated — see spec correction note below), a `👍 Useful` / `👎 Not useful` control renders beneath the field label row. Selecting an option highlights it (`emerald-400` / `rose-400`), disables both options, and shows a transient "Thanks — feedback recorded." confirmation. The control is single-shot per generation: editing the thesis textarea clears `isAiDraft` and hides the control; a fresh "Improve with AI" call re-shows it in the un-rated state.

**Spec correction:** `isAiDraft` was previously set by both the local template button and the Claude-backed button, conflating the two. The feedback control must only ever appear for genuine Claude output — implementation distinguishes this via a Claude-specific draft flag, not the shared `isAiDraft` flag alone. See the design source for full rationale.

Feedback is saved with the plan, in `trade_plans.thesis_feedback` (`data_model.md` DS-09), through `POST /trade-plans` or `PUT /trade-plans/{id}`. No metric reads it: Thesis Adoption Rate was retired on 2026-12-29 (`metrics_definitions.md`).

### 5b.2 States

*(v1.42, ST-81, BLG-AI-53)* **A section that fails the draft check.** The server checks each drafted section for wording that calls the planned entry a breakout, support or resistance level, that adds a closing-price rule to the stop, or *(v1.45, ST-82)* that suggests changing stops, sizing or setups. If any fails, it asks the AI once more. A section that still fails comes back `null` and is named in `withheld_fields`; the form keeps what that field held. Below the field label row (`role="status"`, `text-xs text-app-warning`, `data-testid="ai-draft-withheld"`): "The AI's text for {sections} didn't pass its check, so that part of the form was not changed." Sections by their form labels, in form order, joined with commas and "and". The message clears on the next click of the button. *(v1.45)* A withheld Setup Thesis keeps the label it had: the trader's own text gets no "AI draft" badge or feedback control and is saved with `is_ai_draft: false`; an unedited earlier AI draft keeps them. When a withheld field holds the trader's own text, or a draft from another prompt or model version, the plan is saved with no AI model or prompt version, the same as after a manual edit. If every section fails, the answer is `available: false` and the existing message shows. Design source: `docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md` §3.

| State | Behaviour |
|-------|-----------|
| No AI draft | Feedback control not rendered |
| AI draft present, unrated | Both options shown, clickable |
| Feedback given | Selected option highlighted, both disabled, transient confirmation text |
| Thesis edited after feedback | Control hidden (existing `isAiDraft → false` on edit) |
| Draft regenerated | Feedback control resets to unrated |
| No draft came back (v1.40, BLG-FE-287) | Any answer without a draft (`available: false`, an HTTP error, no connection) shows "AI drafting is unavailable right now. The form was not changed." below the field label row (`role="alert"`, `ai-draft-error`). The form is unchanged. The message clears on the next click of the button |

**Regime (v1.40, BLG-BE-256):** the page sends no regime with the request, so the draft's Regime Context is `null` and the form keeps the app's own regime. Before v1.40 the model's guess replaced it on save.

---

## 5d. What-If Sizing Preview (v1.7 — ST-05 BLG-FEAT-91)

**Design source:** docs/design/2026-08-17__release-v8.9/what-if-sizing-risk-simulator/ux_spec.md

> **§13 Compliance:** Display-only, advisory preview of a deterministic sizing calculation. No automated action, no write. The trader may use or ignore the preview; nothing here gates or modifies plan submission.

Collapsible **"What-If Sizing Preview"** panel shown in the Trade Plan creation and edit forms, positioned below the Signal Context panel (§5a, when present) and Claude Thesis Generation section (§5b), above the Pre-Trade Entry Checklist (§6).

### 5d.1 Presence Condition

Panel is hidden entirely (no placeholder) until **Stop Level** (§5.1, `planned_stop_price`) has a valid positive value — see `DEV-v8.9-ST05-01` in Known Deviations for why this is Stop Level alone rather than "both Planned Entry Price and Stop Level" (Planned Entry Price is itself an input inside this panel, so gating the panel's own visibility on it would make it unreachable). Once visible, the panel shows an empty **Planned Entry Price** input (new, panel-local field — see §5d.2); the calculation/output section (§5d.3) renders only once both Planned Entry Price and Stop Level are valid.

### 5d.2 Inputs

| Field | Source | Persisted to `trade_plans`? |
|-------|--------|------------------------------|
| Stop Level | Existing §5.1 field | Yes (unchanged) |
| Planned Entry Price | New, panel-local numeric input | **No** — never included in the `POST /trade-plans` / `PUT /trade-plans/{id}` payload |
| Risk % | Defaults from settings (same `defaultRiskPercent` source as `PositionSizingWidget`, §10.7); user-adjustable within the panel, session-local | No |
| FX rate — USD per £1 (GBP/USD) | New, panel-local numeric input, **US-market plans only** (hidden for UK) — same label/step convention as Trade Entry's FX field (ST-10, BLG-FE-164, v9.0). **v1.21 (ST-03, BLG-FE-246):** label "FX rate — USD per £1 (GBP/USD)" with the hint "How many US dollars £1 buys.", as every FX input (`position_form.md` §FX Rate); replaces "FX Rate (USD/GBP)". Empty by default (placeholder "Live rate") — when empty, `POST /portfolio/size` uses the live rate; when set, overrides it. See §5d.3 reproducibility note. | No |

### 5d.3 Calculation and Output

Debounced 300ms after any input change. Calls `POST /portfolio/size` — the same endpoint used by `PositionSizingWidget` (§10.7), not a separate calculation path, so a plan later started via §10 "Start Trade from Plan" (which pre-fills `stop_price` from `plan.stop_level`) reproduces an identical suggested size when the same entry price is entered at order time — **for UK-market plans unconditionally, and for US-market plans provided the FX Rate override (§5d.2) is set to the same value used at order entry.**

**Reproducibility gap, corrected (ST-10, BLG-FE-164, v9.0):** for a US-market plan, `suggested_shares` and R at Risk both depend on the FX rate used server-side (`raw_shares = risk_amount × fx_rate_used / stop_distance`, `strategy_rules.md` §4.1.3 as corrected by ST-09, v9.14). Without the §5d.2 FX Rate override set, `POST /portfolio/size` uses whatever the *live* market FX rate is at the moment of the call — this can differ between the What-If preview (creation/edit time) and the actual order entry (`TradeEntry.js`, potentially minutes, hours, or days later), even with an identical entry price, so the preview's suggested size is not guaranteed to reproduce exactly at order time. Setting the FX Rate override pins the same rate both panels compute against, restoring exact reproducibility — this is the override's purpose, not merely a convenience. Left unset, the preview remains a best-effort estimate using the rate available at preview time (same accepted limitation `TradeEntry.js` itself has always had for its own FX Rate field).

| Element | Source | Format |
|---------|--------|--------|
| Suggested Position Size | `suggested_shares` | "{N} shares" |
| R at Risk | Derived: `(plannedEntryPrice − stopLevel) × suggested_shares`, then GBP-converted for US-market plans via the response's `fx_rate_used` — same convention as `TradeEntry.js`'s own "Total Risk" row (`costs.totalRisk`, `totalRiskNative / fx_rate` for US) | GBP, `£X.XX` — always GBP-basis (not native currency; corrects the original design-gate wording, which said "Native currency" but the only shipped precedent for this exact figure is GBP-basis) |
| Portfolio Heat Impact | `heat_impact_percent` (confirmed at implementation, ST-05 — reuses `GET /portfolio/prospective-heat`'s calculation via `services/portfolio_service.py::calculate_prospective_heat`; `null` renders as "—") | "+X.X% heat" |
| Concentration reason | `concentration_reason` (§10.7) | Amber inline note, same treatment as §10.7 |

**Loading:** inline skeleton on the three result rows only; inputs remain interactive. **Error / invalid inputs:** same `AMBER_MESSAGES` / `SYSTEM_MESSAGES` conventions as §10.7 (e.g. "Stop price must be below entry price").

### 5d.4 No Persistence Guarantee

Nothing in this panel triggers `POST /trade-plans` or `PUT /trade-plans/{id}`. Planned Entry Price, the panel's Risk % override, and the FX Rate override (§5d.2) are never part of the Save Trade Plan payload (§5.2) — `trade_plans` has no `entry_price` or `fx_rate` column (`docs/specs/data_model.md`), so this holds by construction.

---

## 5e. Pre-Entry Snapshot on Save

*Added v1.22 (ST-05, BLG-FE-271).*

**Design source:** `docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/decision_record.md`

When a plan is saved (create or edit) and the Pre-Entry Validation panel holds a result, the save payload includes:

```json
"pre_entry_validation_snapshot": {
  "captured_at": "<ISO-8601 UTC, when the result was received>",
  "advisory_status": "pass | warn | fail",
  "checks": [ { "rule": "...", "status": "...", "detail": "..." } ],
  "inputs": { "quantity": 50, "entry_price": 150.0, "stop_price": 142.0 }
}
```

On create (the first save, a `POST`), if the panel has no result (shares not entered, still loading, or endpoint error), the field is `null`. On edit, which includes every later "Update Plan" on the page where the plan was created (a `PUT`), the snapshot is replaced with the current result, or cleared when Planned Shares is empty *(v1.37 — ST-29, BLG-FE-277; Frontend Specifications & UX Documentation Owner ruling 2026-12-22)*. While the panel is still loading or its endpoint has failed, an edit sends no `pre_entry_validation_snapshot` and the stored result is kept. A plan linked to a position never has its snapshot cleared, only replaced: it is that trade's pre-entry evidence (`trade_plan_endpoints.md` v0.24). Before v1.22 the form never sent this field. Trade Entry reads the snapshot, with the plan's `pre_entry_override_acknowledged`, to decide whether to re-run the checks (`components/position_form.md` v1.14 §Pre-Entry Checks; 24-hour age).

The Trade Plan acknowledgement stays advisory. It does not disable Save.

**Acknowledgement reset (v1.25 — ST-12, BLG-FE-278).** Design source: `docs/design/2026-11-11__release-v9.17/trade-plan-found-defects/decision_record.md` §2.

- The **result key** is `advisory_status` plus the set of `{rule, status}` pairs in `checks` (not `detail`, not `captured_at`).
- When the key changes and the new status is `warn` or `fail`, the box is unticked. On `pass` the box is hidden and saved as `false`.
- *(v1.27, BLG-FE-298; Head of UX & Design recommendation, user ruling 2026-11-16)* The note under the box (`text-xs text-app-warning`, `data-testid="acknowledgement-reset-note"`, `data-reason`) shows only when the reset clears a tick: the box was ticked, a stored tick was loaded, or a tick was cleared by an earlier `pass`. If the key changed: "The check results changed, so your tick was cleared. Review them and tick again to acknowledge." (`data-reason="changed"`). If nothing was ticked, no note: the unticked box and the visible WARN/FAIL already ask for it. The note stays until the box is ticked or the result returns to `pass`.
- *(v1.44, ST-18; the user, 2026-12-30)* Changing the ticker or market always clears a tick, even if the new result is the same: "You changed the ticker or market, so your tick was cleared. Review the results and tick again to acknowledge." (`data-reason="stock"`).
- On edit, the stored acknowledgement shows only if the first result's key equals the stored snapshot's key; otherwise the box starts unticked, with the "changed" note if the plan was stored ticked.
- On edit, a plan saved without a snapshot never matches its first result. If it was stored ticked, the box starts unticked with: "This plan was saved before check results were kept, so your tick was cleared. Review the results and tick again to acknowledge." (`data-reason="no-snapshot"`). If not, the box starts unticked with no note.
- Storage (v1.26): `pre_entry_override_acknowledged` is set `false` whenever the key changes (clear on change; RISK-05 option (a), Strategy Rules & System Intent Owner, 2026-11-12). The snapshot carries no acknowledgement of its own, and Trade Entry's read path is unchanged (`components/position_form.md` v1.14 §Pre-Entry Checks).
- Scope *(v1.42, ST-18, BLG-FE-269)*: the same reset, result key and "changed" note apply on Trade Entry (`components/position_form.md` v1.19 §Pre-Entry Checks). `data-reason="no-snapshot"` stays on this form only.
- **Open while needed** *(v1.42, ST-18)*: while a WARN or FAIL result is not acknowledged, the panel is open and shows no collapse toggle. Once the box is ticked or the result passes, the toggle returns and the panel stays as it is. The acknowledgement stays advisory here: it never blocks Save.

## 5f. Suggested Size Before Shares

*Added v1.22 (ST-08, BLG-FE-256).*

**Design source:** `docs/design/2026-11-06__release-v9.16/signal-to-plan-flow/decision_record.md` §2.2

> **§13 Compliance:** Deterministic §4.1 sizing shown as advice. It pre-fills an editable field and never saves or gates anything (as §10.6a).

**Field order** in the pre-entry block of the creation and edit forms:
1. Planned Entry Price | Planned Stop Price
2. Suggested size line
3. Planned Shares (for pre-entry checks)
4. Pre-Entry Validation panel

**Suggested size line** (`data-testid="plan-suggested-size"`): shown once entry and stop are both valid positive numbers. Before then, there is no line and no placeholder. It calls `POST /portfolio/size` (debounced 300 ms), with the settings default risk %, and with the live FX rate for US plans.

| State | Display |
|-------|---------|
| Loading | One-line skeleton |
| Valid, cash sufficient | "Suggested size: {N} shares ({risk}% risk)", `text-sm text-slate-800 dark:text-slate-200` |
| Invalid or cash-insufficient | §10.6a `AMBER_MESSAGES` / `SYSTEM_MESSAGES` text and colours |

**Pre-fill:** on a valid, cash-sufficient result, Planned Shares is set to `suggested_shares`, floored to whole shares, as long as the user has not typed in it. After the user edits it, the line stays but stops writing. In edit mode a stored `planned_quantity` counts as typed. When the field's value differs from the suggestion, a **"Use suggested size"** button under the line copies the suggestion in.

**Stored-stop line (v1.25 — ST-14, BLG-FE-282).** The §5 stop for the plan is Planned Entry Price − `INITIAL_ATR_MULTIPLIER` × the linked signal's ATR **in its native currency** (`getSignalAtr`: `(current_price − initial_stop) / 5` when `initial_stop` is present, in both markets, so an untouched pre-fill at the signal's price never shows the line; else UK `atr_value`; a US signal's `atr_value` is stored in GBP — `signal_endpoints.md` v1.13). *(v1.27, PR #2260 review P2: the first build used the GBP `atr_value` against a USD entry.)* When both are known and Planned Stop Price differs from it by more than 0.005, a line under the suggested size line reads: "Trade Entry will store a stop of about {§5 stop} (entry − 5×ATR, using the signal's ATR of {atr_value}). The suggested size above uses your stop of {typed stop}." *(v1.47, ST-28, BLG-FE-297: the last sentence names the source: "the signal's stop of" for an untouched pre-fill, "your stop of" once typed or changed, "this plan's stop of" for an unedited saved or copied plan)* (`text-sm text-app-warning`, `data-testid="plan-stored-stop-note"`, values via `formatCurrency` in the plan currency). *(v1.27: "about" and the signal's ATR added because Trade Entry computes the stop from the ATR fetched or typed at entry time, which can differ from the signal's stored `atr_value`; wording ruling 2026-11-13, Frontend Specifications & UX Documentation Owner, the user in session.)* Absent when they match or no ATR is known. Advisory: it changes no field, does not resize, does not block Save. Design source: `docs/design/2026-11-11__release-v9.17/trade-plan-found-defects/decision_record.md` §4.2.

§5d What-If Sizing Preview is unchanged.

## 5g. Section Index

*Added v1.25 (ST-07, BLG-FE-263).* **Design source:** `docs/design/2026-11-11__release-v9.17/long-page-section-index/decision_record.md`

The create and edit form uses the shared `SectionIndex` (`src/components/ui/SectionIndex.js`): a sticky "On this page" column at `lg` and up, a sticky sideways-scrolling pill row below `lg`. Instant jump (no smooth scroll), focus moves to the section heading, `?section={id}` updated by replace and honoured on load unless the user scrolls the page or uses a control on it first (`analytics.md` §19.1; v1.43, ST-30), current section marked `aria-current` via `IntersectionObserver`. Fields are not reordered. Sections:

| id | Label | Contents |
|----|-------|----------|
| `basics` | Basics | Ticker, Market, Status, R Target, Regime at Entry, Tags |
| `setup` | Signal and setup | Signal Context (new plans), Setup Type, Setup Quality Score, News Context |
| `entry` | Entry, stop and size | Planned Entry/Stop, suggested size and stored-stop lines, Planned Shares, Pre-Entry Validation |
| `thesis` | Thesis | Setup Thesis and its AI controls (§5b) |
| `rules` | Rules | Entry Rationale, Confirmation Criteria, Early Exit Conditions, Invalidation Condition |
| `sizing` | What-if sizing | §5d |
| `checklist` | Checklist | §6 Pre-Entry Checklist |

A plan that cannot be loaded still has a working index, so `?section=` jumps once the error shows *(v1.47, ST-19, BLG-FE-302)*. A section with no rendered field is left out of the index. The list view and the read-only detail view have no index. `data-testid="section-index"`, links `section-link-{id}`.

**Build notes (v1.28, ST-07, BLG-FE-263, built 2026-11-16):** Each section is a `<section>` with a visible `<h2>` (the jump and focus target). What-if sizing is the only section that can be empty: it and its index link appear only while Planned Stop Price is a positive number, the §5d.1 gate of the panel itself. The headings use the card's existing light-on-dark text until ST-08 moves the form card onto the semantic tokens. The section the user jumped to (by a link or `?section=`) stays current while its heading is on screen, because a section near the end of the page cannot scroll its heading into the top quarter; otherwise the "most recently crossed" rule applies. `?section=` on load waits until the page's data has loaded, so late content does not move the section after the jump. Below `lg` the row is sticky at `top-16`, under the fixed 64 px mobile header; sections use `scroll-margin-top` to clear it. Tests: `tests/e2e/section-index.spec.js` (SC-SIX-01 to SC-SIX-05).

---

## 6. Pre-Trade Entry Checklist (v3.2 — PT-05; split v1.30 — ST-12, BLG-UX-19)

> **§13 Compliance (amended v1.30):** Reviewed under `docs/specs/compliance/pt05_entry_checklist_s13_review.md`. From v1.30, two items show a deterministic status instead of a tick: "Position size checks" (the existing §4.2.2, §4.2.4 and §4.2.5 pre-entry checks, reviewed under SI-01) and "Stop level defined" (a form field). Both are advisory (`strategy_rules.md` §4.2.6), gate nothing and make no recommendation, so no new §13 review is needed. Strategy Rules & System Intent Owner confirmation: 2026-11-24, given in session by the user holding the role, before the build (ST-12, `ESC-EXEC-20261124-02`). The human-judgement items stay human-confirmed and are recorded as before.

**Design source (v1.30):** `docs/design/2026-11-18__release-v9.18/trade-plan-checklist-status/decision_record.md`

The checklist is embedded as a grouped section within the Trade Plan creation and edit forms, below the core plan fields.

### 6.1 Section Header

"Pre-Trade Checklist", with two groups: **Checked by the system** (`data-testid="checklist-system"`) and **Your judgement** (`data-testid="checklist-human"`).

### 6.2 Checklist Items

| Item ID | Label | Group | Behaviour |
|---------|-------|-------|-----------|
| CHK-01 | Strategy signal confirmed | Your judgement | Tick. Never auto-checked |
| CHK-02 | Position size checks *(v1.30; was "Position size within heat limits": `strategy_rules.md` has no heat limit to check, Product Owner decision 2026-11-18)* | Checked by the system | Status: worst of `cash_constraint`, `sector_concentration`, `sizing_validity` in the Pre-Entry Validation result (fail > warn > pass; `skipped` ignored) |
| CHK-03 | Stop level defined | Checked by the system | Status: Stop Level (`planned_stop_price`) holds a positive number. The v0.2 pre-tick from `early_exit_conditions` is retired |
| CHK-04 | Pre-trade research reviewed | Your judgement | Tick. Pre-ticked if `r_target` is non-null (unchanged); the user may untick |

**System status text** (no checkbox; not focusable; cannot be ticked; follows the inputs as they change):

| Item | State | Text |
|------|-------|------|
| CHK-02 | pass | "✓ Pass" (`text-app-positive`) |
| CHK-02 | warn | "! Warning — see Pre-Entry Checks" (`text-app-warning`) |
| CHK-02 | fail | "✗ Fail — see Pre-Entry Checks" (`text-app-negative`) |
| CHK-02 | no result (shares not entered, loading, error, all three skipped) | "Not checked yet" (`text-app-muted`) |
| CHK-03 | set | "✓ Set: {stop} {currency}" (`currencyForMarket`) |
| CHK-03 | not set (empty, 0, negative, not a number) | "✗ Not set" |

The glyph and word always accompany the colour. Worked examples: decision record §5.

**Counter:** "{n} / 2 confirmed" over the two judgement items; "Both confirmed" when both are ticked (was "{n} / 4 complete" / "All complete").

**Pause point unchanged:** the §5e acknowledgement stays the deliberate pause before "Create Position". The checklist never disables Save (§4.2.6).

**Test scenario cross-reference:** `tests/e2e/entry-checklist.spec.js` (SC-CL-01 through SC-CL-05) covers pre-population. SC-CL scenarios for CHK-03's retired pre-tick are rewritten by ST-12 to the status rule.

**Keyboard accessibility (v1.3 — ST-06, BLG-FE-135):** each judgement item is a real `<button role="checkbox" aria-checked={item.checked}>` (or equivalent `tabIndex`/`role`/`aria-checked`/`onKeyDown` handling): reachable via Tab in list order, toggled with Space or Enter, `aria-checked` reflects state. System items are plain text and not in the tab order. Design source: `docs/design/2026-07-30__release-v8.0/entry-checklist-keyboard-accessibility/decision_record.md`.

| ID | Behaviour | Test |
|----|-----------|------|
| CL-10 | "Position size checks" and "Stop level defined" show automatic status that follows the inputs and cannot be ticked by hand | Playwright (ST-12) |
| CL-11 | The two judgement items stay tickable; an existing plan saved with ticks loads them unchanged | Playwright + unit test (ST-12) |

### 6.3 "Review Research" Link

- Label: "Review research →"
- Target: `/research/{ticker}` for the plan's ticker
- Visible only when the plan has a ticker set
- Present in both creation and edit modes

### 6.4 Read-Only State (Detail View)

In the trade plan detail view (not editing):
- Checklist items shown as read-only indicators (no interactive checkboxes)
- *(v1.30)* System items show the status computed from the plan's stored `pre_entry_validation_snapshot` and Stop Level, captioned "As checked when the plan was saved, {d MMM HH:mm}"; with no snapshot, CHK-02 reads "Not checked when saved"
- "Review research" link remains active

### 6.5 Persistence

**Locked at entry (v1.47, ST-30, BLG-BE-237; Product Owner decision 2026-12-31).** Once the plan is linked to a position, the checklist is read-only, with "Locked when the position was opened." under the header (`data-testid="checklist-locked"`). Save leaves it out. If a request carries a checklist, the server keeps the stored one when the judgement ticks match and returns 400 "The checklist is locked once a position is linked." when they differ. The rest of the plan stays editable. Rules followed is therefore judged on the checklist as it stood at entry. Design source: `docs/design/2026-12-31__release-v9.23/trade-plan-records/decision_record.md` §3.

Checklist state stored as `checklist` array on the trade plan record. Submitted with `POST /trade-plans` and `PUT /trade-plans/{id}`.

*(v1.30)* The array keeps its four entries and ids (`signal_confirmed`, `heat_limit_checked`, `stop_defined`, `research_reviewed`). On save, `heat_limit_checked.checked` = CHK-02 is pass and `stop_defined.checked` = CHK-03 is set, each with `"auto": true`; judgement items save their tick. On load, the saved `checked` of the two system items is ignored for display (recomputed) but kept. ST-12 checks every reader of `checklist` against a legacy row (all four ticked, no snapshot).

*(v1.31, ST-12, built 2026-11-26; `ESC-EXEC-20261126-01`, Product Owner and Head of UX & Design, 2026-11-26)* The backend's `checklist_skipped` red flag counts only judgement items — not items saved with `"auto": true`, and never the two system ids, so a pre-v9.18 plan re-saved with only the old heat tick unticked writes nothing — so it fires only when a judgement item is unticked (`red_flag_journal.md` contract v1.2.0). `checklist_completed` is saved as "both judgement items ticked". Readers checked against the legacy row: the form load (judgement ticks kept; the stored system ticks ignored for display), the Research read-only view, `trade_plans.py` `_unchecked_count` (changed as above) and the Red flags tab's context text (unchanged); `checklist_completed` has no other reader.

**Build notes (v1.31, ST-12):** the rules are in `src/lib/checklistStatus.js` (`positionSizeStatus`, `stopLevel`, `withSystemStatus`, `judgementComplete`) with unit tests. The status rows have test ids `entry-checklist-status-{id}` and `-text`; the read-only caption is `checklist-captured-at`; the counter is `checklist-counter`. The section's field label stays "Pre-Entry Checklist" as built (§6.1's header wording is not changed by this story). The read-only caption sits under the Position size checks row only, because it dates the stored check result; the Stop row reads the plan's current Stop Level. In the edit form the size status, like the panel, shows "Not checked yet" until the panel returns a result for the plan's shares (§6.2), and the save sends only that live result. A plan saved from v9.18 carries `auto` on its system items, so reopening it keeps its judgement ticks as saved (no `r_target` pre-tick); only an untouched legacy checklist is pre-populated. The Stop Level is parsed as the form saves it (`parseFloat`, positive), the same rule as What-if sizing's `isStopLevelValid`. Tests: `tests/e2e/entry-checklist.spec.js` SC-CL-12 to SC-CL-15 (CL-10, CL-11), SC-CL-04 rewritten to the stop status.

---

## 7. Trade Plan Detail View

- Shows all plan fields in read-only layout
- Tags shown as pill list below core fields, above Pre-Trade Checklist (§5c)
- Pre-trade checklist shown in read-only state (§6.4)
- Setup Quality Score shown (§7a) if EPIC-02 (PT-04) is in scope
- Action buttons: **"Edit"** (primary) + **"Abandon"** (amber outlined — see §8) + **"Delete"** (destructive, with confirmation) + **"Print / Export PDF"** (see §7c) + **"Clone"** (secondary/outline, all statuses — see §4.5, v1.15)
- **"Review research"** link present if ticker is set
- When `status = 'abandoned'`: "Abandon" and "Edit" buttons hidden; abandonment reason shown (see §8.3)

---

## 7a. Setup Quality Score (v3.9 — PT-04, conditional EPIC-05 gate)

**Design source:** docs/design/2026-05-21__release-v3.9/setup-quality-score-v2/ux_spec.md
**Supersedes:** v3.7 design (docs/design/2026-05-18__release-v3.7/quality-score-display/ux_spec.md)

**Gate condition:** This section activates only when EPIC-05 is confirmed in scope (Product Owner confirms 20+ closed trades at sprint planning). If gate not confirmed: section not implemented.

> **§13 Compliance:** Display-only score labelled as historical reference ("based on your own trade history"). Not a prediction or recommendation. No automated actions.

### Trade Plan Detail View

Displayed below status badge and core fields, above the Pre-Trade Checklist read-only section.

| Element | Source | Display |
|---------|--------|---------|
| Score badge | `GET /trade-plans/setup-quality-score?ticker={plan.ticker}` → `score` | `{N}/100` + qualitative label pill |
| Qualitative label | `score` | Excellent (≥80, green) / Good (60–79, blue) / Fair (40–59, amber) / Low (<40, red) |
| Gate not met | `gate_not_met: true` | "Insufficient trade history (< 20 trades)" — no badge |
| Sub-label | — | "Based on your own trade history" (muted) |
| Expandable detail | Click badge / info icon | Panel shows: "{N} matching trades found", "{X}% win rate", "{X.X}R average profit" |

**Loading:** inline skeleton placeholder. **Error:** section hidden silently (does not block page).

---

## 7b. Setup Quality Score — Creation Form (v3.9)

**Design source:** docs/design/2026-05-21__release-v3.9/setup-quality-score-v2/ux_spec.md

**Gate condition:** Same as §7a — only when EPIC-05 in scope.

Shown in the Trade Plan creation form (`/trade-plans/new`) as a read-only panel:
- Hidden when ticker field is empty (initial state)
- Displayed after ticker is entered; refetches on ticker change (debounced 500ms)
- Same badge layout and expandable detail as §7a
- Endpoint: `GET /trade-plans/setup-quality-score?ticker={formTicker}`

---

## 7c. Print / Export PDF (v7.6 — ST-01, BLG-FE-119)

**Design source:** docs/design/2026-07-20__release-v7.6/print-pdf-export/ux_spec.md

A **"Print / Export PDF"** action (outline button, `Printer` icon) is shown in the `PageHeader` actions, alongside "Start Trade from Plan" / "Abandon Plan" / "Back", only in the detail view of an existing, loaded plan (`editId && existingPlan`) — not shown on the creation form.

`onClick` calls `window.print()`. No new backend endpoint — output is produced by a shared global print stylesheet (`@media print`), not server-side PDF rendering. The print stylesheet hides the app nav/sidebar and the `PageHeader` actions themselves (none of the action buttons are meaningful on paper), and forces a white background / dark text regardless of the active theme. Printed output shows: page title/description (ticker, market, status badge) and all read-only detail-view content — core fields, tags (§5c), pre-trade checklist read-only state (§6.4), Setup Quality Score if present (§7a).

---

## 8. States

| State | Behaviour |
|-------|-----------|
| Loading (list) | Skeleton rows |
| Loading (detail/form) | Skeleton form fields |
| Error | Inline error message + Retry |
| Empty (list) | See §4.3 |

---

## 8. Trade Plan Abandonment (v3.3 — ST-17 BLG-FEAT-21)

**Design source:** docs/design/2026-05-09__release-v3.3/trade-plan-quick-wins/ux_spec.md §A

### 8.1 Trigger

"Abandon" action button shown in Trade Plan detail view below "Edit":
- Style: secondary, amber outlined (warning-adjacent — not primary; not red)
- Refused by the backend (400) while the plan is linked to an open position
- Hidden when `status = 'closed'` or `'abandoned'`; the Status select is disabled for both, because they are final (v1.48, ST-59, BLG-BE-214)
- **Refused or failed (v1.48):** the dialog stays open with the reason kept and shows "The plan was not abandoned. Reload the page and try again." (`role="alert"`)
- **Update Plan (v1.48)** sends `status` only when the user changed it, so a plan that closed while the form was open still saves its other fields

### 8.2 Abandonment Modal

**Title:** "Abandon trade plan for {TICKER}?"

**Body text:** "This plan will be marked as abandoned. You will not be prompted to enter this position again based on this plan."

**Required field:** Abandonment reason (textarea, 3 rows, min 10 chars). Inline validation on blur. Confirmation button disabled until valid.

**Actions:**
- "Abandon Plan" (primary, amber: `bg-amber-700 hover:bg-amber-800 text-white`; v1.18, ST-24: was `bg-amber-600 hover:bg-amber-500`, where white text measured 3.19:1 and lower on hover) — submits `PUT /trade-plans/{id}` with `{status: 'abandoned', abandonment_reason: <text>}`
- "Cancel" (secondary) — closes modal; no change

**Focus management (v1.3 — ST-07, BLG-FE-136):** Implemented via the existing Radix-based `src/components/ui/dialog.js` `Dialog` primitive (replacing the prior hand-rolled overlay), giving this modal the same focus-trap behaviour as every other dialog in the app: focus moves into the modal on open, Tab/Shift+Tab cycle only among elements inside it, Escape closes without saving, and focus returns to the triggering "Abandon" button on close. Title, body copy, validation, and actions unchanged. Design source: `docs/design/2026-07-30__release-v8.0/abandon-modal-focus-trap/decision_record.md`.

### 8.3 Abandoned Plan Display

In the detail view when `status = 'abandoned'`:
- Status badge: Abandoned (red — §9)
- Read-only field below status: "Reason for abandoning: {abandonment_reason}"
- "Abandon" and "Edit" hidden; "Delete" remains
- List view row: "Abandoned" status badge; no row fade (v1.29, ST-08)

---

## 9. Status Badge Scheme (v3.3 — ST-17 BLG-FE-30)

**Design source:** docs/design/2026-05-09__release-v3.3/trade-plan-quick-wins/ux_spec.md §B

Applied in Trade Plan List and Trade Plan Detail View:

| Status | Badge Label | Colour | Hex |
|--------|------------|--------|-----|
| `draft` | Draft | Grey | `#6B7280` |
| `research_pending` | Research Pending | Amber | `#B45309` (amber-700) (v1.18, ST-24, BLG-FE-210: was `#D97706`/`bg-amber-600`, white text 3.19:1, below WCAG AA; `bg-amber-700` is 5.02:1. Same rule as `BLG-FE-165`, v9.1) |
| `research_complete` | Research Complete | Blue | `#2563EB` |
| `entry_conditions_set` | Entry Ready | Purple | `#7C3AED` |
| `active` | Active | Green | `#16A34A` |
| `closed` | Closed | Slate (muted) | `#94A3B8` |
| `abandoned` | Abandoned | Red | `#DC2626` |

All badges: filled pill, white text. Contrast ≥ 4.5:1 (WCAG AA) for all combinations.

**Lifecycle diagram:** `docs/specs/data_model.md §Position & Trade Plan Lifecycle State Diagram` (ST-29, BLG-SPEC-142, v9.5) is canonical for the `status` state machine these badges display — do not restate the transition rules here.

---

## 10. Start Trade from Plan (v7.2 — ST-03 BLG-FE-109)

**Design source:** docs/design/2026-07-15__release-v7.2/start-trade-from-plan/ux_spec.md
**Depends on:** ST-02 pre-implementation readiness pass (BLG-SPEC-89)

> **§13 Compliance:** Display-only linkage convenience. The trader confirms or edits every field before submitting a trade via the existing manual entry form; no automated trade execution or recommendation is introduced.

### 10.1 Entry Points

A **"Start Trade from Plan"** action is offered *(v1.42, ST-22, BLG-FE-284: the shipped label and `Rocket` icon; the spec said "Start Trade" and `TrendingUp`)*:

- **Detail view:** outline button in the `PageHeader` actions row (left of "Abandon Plan"/"Edit"/"Back"), icon `Rocket`, label "Start Trade from Plan", `data-testid="start-trade-from-plan-btn"`.
- **Right after a new plan is saved** *(v1.42, ST-22)*: the same button shows on the create page once the save succeeds. The page loads the saved plan (`GET /trade-plans/{id}`) and uses the edit page's rules for it, so the button needs an eligible status and hands over the **saved** values, not unsaved edits. While that load runs there is no button; if it fails, there is no button and the plan is still saved.
- **List view:** ghost icon button in the Actions column (`h-7 w-7`, matches existing Edit/Delete icon-button pattern), icon `Rocket`, positioned first.

**Visibility:** shown only when `status` is `draft`, `research_pending`, `research_complete`, or `entry_conditions_set`. Hidden when `status` is `active` (a position already exists for this plan), `closed`, or `abandoned` — extends the same logic already used to hide the "Abandon" action (§8.1).

### 10.2 Hand-off to Trade Entry

Clicking "Start Trade" navigates to `/TradeEntry` passing `location.state.trade_plan_prefill` — a sibling pattern to the existing `watchlist_prefill` mechanism:

```js
{ trade_plan_id: plan.id, ticker: plan.ticker, market: plan.market, stop_price: plan.stop_level ?? "" }
```

`ticker`, `market`, and `stop_price` pre-populate the entry form (editable); `entry_price`, `shares`, `fill_price`, `fx_rate`, and `atr_value` are not pre-filled — the trader enters live fill terms at execution time, unchanged from the manual flow. `trade_plan_id` is carried in component state (not a visible/editable field) and included automatically in the trade-creation payload on submit — no additional user action required. A non-editable "Linked to trade plan" indicator pill renders below the ticker field for confirmation.

### 10.3 Manual Entry — Optional Linking

Trades started by direct navigation to `/TradeEntry` (no `trade_plan_prefill` state) are unaffected — no indicator, no `trade_plan_id` in the payload. Once a ticker is entered manually, an optional **"Link to trade plan (optional)"** select appears, populated from `GET /trade-plans?ticker={ticker}` filtered to the same non-terminal, non-active statuses as §10.1. The field does not render at all when no eligible plan exists for the ticker (same "hidden entirely when absent" convention as the Signal Context panel, §5a). Selecting a plan sets `trade_plan_id` and shows the same indicator; ticker/market remain read-only in this path since they drove the query.

### 10.4 Regression Risk

No existing `TradeEntry.js` required-field validation (`ticker`, `shares`, `entry_price`) changes — `trade_plan_id` and the optional link selector are additive, outside the existing validity check. The Signal Context panel (§5a, keyed to a linked *signal*) is unrelated and unaffected; both panels may render simultaneously if applicable.

### 10.5 Setup Thesis Digest at Order Placement (v1.4 — ST-02 BLG-FEAT-56)

**Design source:** docs/design/2026-08-11__release-v8.6/ai-thesis-digest-order-placement/ux_spec.md

> **§13 Compliance:** Reuses the already-cleared Claude thesis generation surface (`docs/specs/api_contracts/ai_thesis_generation.md` §13 compliance note). Advisory text only, operator-reviewed; no automated trade decision; does not gate, block, or modify order submission.

A collapsible **"Setup Thesis Digest"** panel renders in `TradeEntry.js`, directly below the "Linked to trade plan" indicator (§10.2) and above the order form fields. **No new AI call is made at order placement** — the panel surfaces the linked plan's already-generated `setup_thesis` content (from the existing "Improve with AI" flow, §5b), not a fresh inference call.

**Visibility:** renders only when `trade_plan_id` is present (via either §10.2's automatic hand-off or §10.3's manual link) **and** the linked plan has non-empty `setup_thesis` and/or `early_exit_conditions` content. Otherwise, does not render at all — same "hidden entirely when absent" convention as §10.3's optional link selector.

**Contents:**
- Header "Setup Thesis Digest" with collapse/expand chevron (default: expanded); violet "AI draft" badge (§5b convention) shown only when the source plan's `isAiDraft` was `true` at generation time.
- **Setup Thesis** — the plan's `setup_thesis`, truncated to 2–3 sentences if longer.
- **Key Risk Factors** — up to 4 bullets synthesised from the plan's `early_exit_conditions` and `confirmation_criteria` fields (2 from each, prioritising non-empty ones). Section omitted if both fields are empty.
- **"View full plan →"** text link to the plan's detail view. No edit affordance — read-only.

**Collapse state:** session-only (not persisted to `localStorage` — distinct from the Behavioural Drift panel's persisted collapse, §20 `analytics.md`, since this panel is seen once per order rather than revisited across sessions).

### 10.6 Post-Submission Link Confirmation (v1.5 — ST-02 BLG-FE-158)

**Design source:** docs/design/2026-08-12__release-v8.7/trade-plan-link-confirmation-toast/decision_record.md

On a successful `POST /portfolio/position` response, a `sonner` toast reports the actual linkage outcome — covering both the pre-visible link paths (§10.1–§10.3) and the best-effort ticker/market auto-link (`BLG-BE-46`), whose outcome is only knowable from the response:

- `trade_plan_linked: true` → success toast: **"Linked to trade plan for {ticker}."** (`{ticker}` is the already-submitted ticker, no additional fetch).
- `trade_plan_linked: false` → neutral toast (not error — an expected outcome, not a failure): **"No matching plan found — logged unlinked."**

Fires alongside (not instead of) any existing position-created confirmation; default `sonner` duration, no override. Not a `StandingAlert` — this is a one-time, non-actionable, informational outcome of a completed action, not a condition requiring sustained user awareness (per `design_system.md`'s Toast vs `StandingAlert` distinction).

> **§13 Compliance:** Display-only surfacing of an already-computed, already-persisted linkage outcome. No new decision logic; does not gate or affect position creation either way.

### 10.6a Position Sizing Widget — Baseline (v1.12 — ST-25 BLG-SPEC-132)

**Component:** `src/components/trades/PositionSizingWidget.js`, embedded in `TradeEntry.js`, invoked via §10's "Start Trade from Plan" hand-off. Shares its debounced-fetch/session-persistence mechanics with the §5d What-If Sizing Preview panel via the extracted `src/hooks/usePositionSizingFetch.js` hook (ST-06, BLG-TECH-14, v9.1 EPIC-01) — the two components are separate instances (own session key, own timing flag — see below) but not a duplicated implementation.

> **§13 Compliance:** Deterministic, rule-based advisory suggestion the trader may still override (Shares field remains manually editable elsewhere on the page). No automated action; the widget itself creates or mutates nothing.

**Fields:**

| Field | Type | Source | Notes |
|-------|------|--------|-------|
| Risk % | Numeric input, `step="0.01"`, `min="0.01"`, `max="100"` | `useSessionRiskPercent(SESSION_KEY, defaultRiskPercent)` — session key `widget_risk_percent` | On mount, reads the last-used value from `sessionStorage` first; falls back to `defaultRiskPercent` (from settings) only when no session value exists yet. Persists on every change; cleared automatically when the tab closes. Distinct session key from the §5d panel's own (`what_if_preview_risk_percent`) so the two panels' Risk % values don't cross-couple. |
| Suggested Shares | Read-only display (`{N}` to 4 decimal places, or `—`) | `POST /portfolio/size` response `suggested_shares` | Loading: spinner. Invalid or `suggested_shares == null`: `—`. Valid but cash-insufficient: value shown struck-through, 60% opacity. |
| Concentration reason (conditional) | Inline note | `POST /portfolio/size` response `concentration_reason` | See §10.7 below — same field, documented there since it was that story's own addition. |
| Status message (conditional) | Inline note, one of: amber (user-input problem), grey (system/affordability), or a "Use suggested shares" button | Derived from `sizingResult.valid`/`cash_sufficient`/`reason` | See "Status Derivation" below. |

**Non-field props** (not rendered directly, drive the request body): `entryPrice`, `stopPrice`, `market`, `fxRate` (US-market only), `shares` (current Shares field value, read via ref to avoid stale-closure issues inside the debounce timer), `onSharesChange` (callback — the widget can auto-fill or explicitly set the Shares field but never renders its own shares input), `ticker` (enables concentration-aware sizing, §10.7).

**Debounce behaviour:** 300ms after any of `entryPrice`, `stopPrice`, `market`, `fxRate`, `riskPercent`, or `ticker` changes (via `useDebouncedSizing`). Uses the `checkBeforeDebounce: false` (default) timing variant: the loading spinner shows immediately on any dependency change, and the readiness check (`entryPrice`/`stopPrice` both non-empty) happens 300ms later inside the debounce callback — so an invalid/empty input briefly shows the spinner before clearing, a pre-existing timing behaviour preserved exactly by the ST-06 hook extraction (not a design choice made fresh for this subsection). This differs from the §5d What-If Sizing Preview panel, which uses `checkBeforeDebounce: true` (readiness checked synchronously, no loading flash) — the two panels' timing was already different before consolidation and the hook keeps both as-is rather than silently harmonising them.

**Request body** (`POST /portfolio/size`, per `docs/specs/api_contracts/portfolio_endpoints.md`):
```json
{
  "entry_price": <entryPrice>,
  "stop_price": <stopPrice>,
  "risk_percent": <parseFloat(riskPercent) || 0>,
  "market": <market>,
  "fx_rate": <fxRate, only if market === "US" and fxRate is set>,
  "ticker": <ticker, only if set — enables concentration-aware sizing, §10.7>
}
```
Idempotent per the contract's own definition — safe to call repeatedly on every debounced keystroke; does not mutate portfolio state, cash balances, or position records.

**Auto-fill behaviour:** on a successful, valid response with `cash_sufficient: true`, the widget auto-fills the Shares field with `suggested_shares` — but only when the Shares field is currently empty (checked via the `shares` ref, not the `shares` prop directly, to avoid a stale closure inside the debounce timer). Once the trader has entered any Shares value, later recalculations no longer auto-overwrite it; the trader can still explicitly click "Use suggested shares" to adopt the current suggestion at any time (see Status Derivation below).

**Status Derivation** (mutually exclusive, evaluated in this order once a response is available):
1. **Valid, cash-insufficient (grey):** `"Max affordable: {N} shares"` (`max_affordable_shares` from the response).
2. **Valid, cash-sufficient, Shares already filled, not yet adopted this response (button):** "Use suggested shares" button — clicking it fills Shares with `suggested_shares` and marks the suggestion as adopted (resets on the next debounced response).
3. **Valid, cash-sufficient, Shares empty or already adopted (none):** no status line — the auto-fill above already covers this case, or there is nothing actionable to surface.
4. **Invalid, user-input reason** (`INVALID_RISK_PERCENT`, `INVALID_ENTRY_PRICE`, `INVALID_STOP_PRICE`, and from v1.42 `INVALID_FX_RATE`, "Enter an exchange rate above zero" — amber): the specific `AMBER_MESSAGES` text for that reason, e.g. `"Risk % must be greater than 0"`.
5. **Invalid, system reason** (`INVALID_STOP_DISTANCE`, `NO_PORTFOLIO_VALUE_SNAPSHOT` — grey): the specific `SYSTEM_MESSAGES` text for that reason, e.g. `"Stop price must be below entry price"`.
6. **No response yet, or an unrecognised `reason` value:** nothing rendered.

**Known Deviations:** None — this subsection documents the widget as currently implemented; no divergence from any prior canonical description found (none existed before this subsection).

---

### 10.7 Position Sizing Widget — Concentration-Aware Sizing (v1.7 — ST-04 BLG-BE-104)

**Design source:** docs/design/2026-08-17__release-v8.9/correlation-sector-concentration-sizing/decision_record.md

> **§13 Compliance:** Deterministic, rule-based reduction to an advisory suggested value the trader may still override (shares field remains manually editable). No automated action.

**Scope note:** this subsection documents only the concentration-reason addition. See §10.6a immediately above for the widget's baseline fields, debounce behaviour, and `POST /portfolio/size` contract (added ST-25, BLG-SPEC-132 — resolves this scope note's own prior "filed as spec debt" forward reference).

`POST /portfolio/size` response gains two fields: `concentration_adjusted` (boolean) and `concentration_reason` (string | null) — reflecting existing open-position sector concentration in the suggested size, not just the candidate ticker's own volatility.

When `concentration_reason` is non-null, an inline note renders directly beneath the widget's "Suggested: {N} shares" result line: `AlertTriangle` icon (amber), reason text verbatim (amber, `text-xs`). No dismiss affordance — re-evaluates on every debounced recalculation, disappears automatically when concentration no longer applies. When null: no layout change, nothing rendered (same "hidden entirely when absent" convention used elsewhere on this page, e.g. §5a, §10.3).

This same field pair and display treatment applies identically in the §5d What-If Sizing Preview panel, since both call sites consume the same `POST /portfolio/size` endpoint.

---

## 11. Bulk Actions (v7.5 — ST-03 BLG-FE-117)

**Design source:** docs/design/2026-07-17__release-v7.5/bulk-actions-toolbar/ux_spec.md
**Depends on:** docs/specs/blg_fe_117_pre_implementation_readiness_pass.md (batch-mutation endpoint pattern, §13 pre-check PASS)

### Row Selection

A checkbox is added as the first column of the Trade Plan List (§4). The header row gains a header checkbox: checked selects all rows in the current filtered/visible view. Selected rows render with a subtle persistent background tint.

### Bulk-Action Toolbar

Renders above the list only when 1+ rows are selected (no "0 selected" state — toolbar presence is the indicator). Actions: **Bulk Tag**, **Bulk Archive**, **Bulk Delete**.

**Bulk Archive** maps to the existing Abandonment transition (§8) applied to each selected plan — reuses existing single-plan abandonment semantics, not a new status. Any selected plan with `status = 'active'` or `'closed'` (v1.48, ST-59) is excluded from the archive action; the toolbar shows `"{N} active plan(s) excluded — cannot be archived."`, or `"{N} active and {M} closed plan(s) excluded — cannot be archived."`, and archives only the eligible subset.

### Bulk Tag

Inline expand with the existing Tag Editor (§5c), reusing its validation rules. Tags are added to (not replacing) each selected plan's existing `trade_tags`. Submits to the trade-plan bulk-tag endpoint with `{ ids, tags }`.

### Bulk Delete / Bulk Archive — Confirmation

Both destructive. Confirmation dialog: `"{Delete / Archive} {N} selected trade plan(s)?"` — primary destructive button confirms and fires `DELETE /trade-plans/bulk` (`{ ids }`) or the bulk-archive equivalent; "Cancel" dismisses (selection retained).

### Partial-Failure Feedback

Batch response returns `{ succeeded: [...], failed: [{id, reason}] }`. All-succeeded: toast `"{N} plans updated."`, rows updated/removed, selection cleared. Partial failure: toast `"{N} succeeded, {M} failed."` with expandable per-row detail (IDs + reasons) — never a single opaque message.

### §13 Compliance

User-initiated batch of the same manual mutations already available one plan at a time (tag, abandon, delete). No new automated decision-making.

---

## Known Deviations

| ID | Description | Canonical requirement | Priority | Target resolution | Owner | Backlog reference |
|----|-------------|----------------------|----------|-------------------|-------|------------------|
| DEV-01 | v3.1 design gate claimed creation of this spec at v0.1, but the file was not committed to the repository. Recovered at v3.2 design gate. | Spec must exist at committed path | P2 | Resolved — file created at v3.2 design gate | Head of Specs Team | N/A |
| DEV-v3.4-01 | EPIC-03 ST-10 (v3.4): React Query v5 removed `onSuccess` from `useQuery`. `isAbandoned` derived from `existingPlan?.status` (query data) rather than a post-fetch callback. Functional behaviour — abandonment state derived correctly on initial load — matches spec §8.1 intent. Codebase scan for other `onSuccess` usages tracked in BLG-SPEC-31. | §8.1: isAbandoned derived from onSuccess callback | P3 | Resolved — v3.5 (BLG-SPEC-31 ✅ COMPLETE, ST-09, 2026-05-15: codebase scan done, 1 fix in TradePlan.js, SC-TP-08 Playwright 9/9). Status corrected 2026-10-15 | Head of Engineering | BLG-SPEC-31 |
| DEV-v9.16-ST05-01 | ST-05 (EPIC-02, v9.16, BLG-FE-271): §5e says an edited plan's snapshot is "replaced with the current result, or cleared if there is none". The form sends `pre_entry_validation_snapshot: null` when it has no result, but `PUT /trade-plans/{id}` treats `null` as "leave unchanged" for every field (`trade_plan_endpoints.md` v0.23). The stored snapshot is therefore replaced but never cleared on edit. Trade Entry may show the on-plan line from the earlier result for up to 24 hours. This affects only a plan edited with no panel result (shares cleared, still loading, or endpoint error). | §5e: on edit, the snapshot is cleared when the panel has no result | P3 | Resolved — v9.20 (ST-29, EPIC-05): an edit with Planned Shares empty clears the snapshot (`PUT` explicit `null`, `trade_plan_endpoints.md` v0.24); §5e narrowed by owner ruling 2026-12-22 (loading/error keep it; linked plans replace-only); backend tests and Playwright SC-TPAR-10, SC-TPAR-11 | Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | BLG-FE-277 |
| DEV-v8.9-ST05-02 | ST-05 (EPIC-02, v8.9, BLG-FEAT-91): §5d.3's original "R at Risk... FX-converted for US market same as §10.7" was implemented literally as a raw `(entry − stop) × shares` with **no** FX conversion applied for any market — caught by Frontend Specifications & UX Documentation Owner sign-off review (2026-08-18), same class of currency-basis bug already fixed once this cycle (ST-02, BLG-BE-103, commit `275b6e4f`). Also, "Native currency" was itself imprecise: the cited precedent (`TradeEntry.js`'s "Total Risk" row, `costs.totalRisk`) is always GBP-basis, not native-currency. Fixed same-day, same story: `WhatIfSizingPreview.js` now reads `sizingResult.fx_rate_used` (always returned by `POST /portfolio/size`) and divides by it for US-market plans, matching `TradeEntry.js`'s exact convention; `£` symbol added; §5d.3's Format column corrected to "GBP" throughout. | §5d.3: R at Risk FX-converted for US market, native currency | P2 | Resolved — same commit (ST-05) | Frontend Specifications & UX Documentation Owner | N/A |
| DEV-v8.9-ST05-01 | ST-05 (EPIC-02, v8.9, BLG-FEAT-91): §5d.1's literal presence-gate wording ("hidden entirely until both Planned Entry Price and Stop Level have valid positive values") is self-contradictory as written — Planned Entry Price is itself an input *inside* this panel (§5d.2), so a panel hidden until its own field is filled could never be filled through normal use. Implemented gating on Stop Level (`planned_stop_price`, an existing external form field) alone: once a valid stop is set, the panel appears with an empty Planned Entry Price input; the calculation/output section still renders only once both inputs are valid, preserving the spec's evident intent (no result shown from one input alone) without the unsatisfiable literal condition. | §5d.1: hidden until both Planned Entry Price and Stop Level valid | P3 | Resolved — implemented per corrected reading, same commit (ST-05) | Frontend Specifications & UX Documentation Owner | N/A |
| DEV-v9.16-ST12-01 | ST-12 (EPIC-04, v9.16, BLG-OPS-213): the "Improve with AI" button (`improve-with-ai-btn`) shows whenever a ticker is set. The client-side `HAS_AI` check read `REACT_APP_ANTHROPIC_API_KEY`, which put a copy of the key in the public Pages bundle; it was removed as the design-gate addendum (`stage4_backlog_slice_addendum.md` §ST-12) allows. Without a backend `ANTHROPIC_API_KEY`, `POST /trade-plans/generate-plan` answers `available: false` and the form is unchanged. Production behaviour is the same (the Pages build had the key). **Resolved v9.22** (v1.43, ST-24): §5b now states the shipped rule. | §5b: button "shown only when `HAS_AI` and a ticker is set" (corrected) | P3 | Resolved v9.22 (BLG-SPEC-229) | Frontend Specifications & UX Documentation Owner | BLG-SPEC-229 |
| DEV-v9.16-ST27-01 | **RESOLVED (v9.17, ST-14, BLG-FE-282):** new plans with a linked signal pre-fill Stop Level from the Signal Context panel's suggested stop via the shared `getSuggestedStop()` helper, and §5f's stored-stop line states the stop Trade Entry will store when the typed stop differs (`tests/e2e/trade-plan-stop-prefill.spec.js`). Found by ST-27 (EPIC-06, v9.16, BLG-FE-39), Arc 2 user journey map F-03; pre-existing, not introduced by a v9.16 story. `TradePlan.js`'s signal pre-population fills the thesis, entry rationale and confirmation criteria but not Stop Level, so the field stays empty while the Signal Context panel shows "Suggested stop". §5f's suggested size is then computed from whatever stop the user types, while Trade Entry stores entry − 5×ATR. Accepted P2 by the Product Owner and Director of Quality, 2026-11-11T15:13:05Z. Entry added by post-ship closure `2026-11-06__release-v9.16` STEP 5 (routed from Delivery Verification §4). | §5a.3: Stop Level pre-filled with `entry_price − (5 × atr)` on a new plan from signal context | P2 | Resolved — v9.17 (ST-14, BLG-FE-282) | Frontend Specifications & UX Documentation Owner | BLG-FE-282 |
| DEV-v8.6-ST02-01 | ST-02 (EPIC-01, v8.6, BLG-FEAT-56): §10.5's Setup Thesis Digest panel ships without the spec'd violet "AI draft" badge. `isAiDraft` is ephemeral client-only form state in `TradePlan.js` (`useState`, never persisted to `trade_plans`) — there is no server-side field for `TradeEntry.js` to read the source plan's AI-origin from at order-placement time. The digest still renders (thesis + risk factors + link), just without the badge, per ux_spec.md §4's own "panel still renders, simply without the badge" edge-case note. **Disposition (agent-mediated, on behalf of Product Owner, 2026-08-11 — per explicit user direction; ratified as the standing decision 2026-08-12, see `qa_evidence_EPIC-01.md`'s Ratification note):** Accepted as shippable. ST-02's actual AC ("digest renders using the existing Claude thesis generation service") is fully met; the badge is a design-spec visual cue one level below the committed AC, cosmetic-only (digest content is identical either way), and its root cause (isAiDraft never persisted) is a pre-existing gap properly scoped out to BLG-BE-95 rather than expanding this story. **RESOLVED (v8.7, ST-03, BLG-BE-95):** `is_ai_draft` column persisted on `trade_plans` (mirrors `isClaudeDraft` — real "Improve with AI" generation only); `SetupThesisDigestPanel` now reads it and shows the badge when true (AC-03, `qa_evidence_EPIC-01.md`, Pass) — root cause closed, badge reachable. | §10.5 (ux_spec.md §2): badge shown when source plan's isAiDraft was true at generation time | P3 | Resolved — v8.7 (ST-03, BLG-BE-95) | Head of Engineering | BLG-BE-95 |

---

## Regime at Entry Display

**Filling an empty value (v1.47, ST-29, BLG-FE-343; Product Owner ruling 2026-12-31).** Editing a plan may fill an empty regime with today's only before entry. Once the plan is linked to a position, closed or abandoned, an empty regime stays empty and shows "—". The field always shows what Save writes; one helper decides both.

*Added v1.32 (ST-05, BLG-FE-310).*

**Design source:** `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 5, §4.3.

The stored `regime_context_at_entry` value is unchanged; only its display changes. One label function in `src/lib/regime.js`:

| Stored value | Plan market | Shows |
|--------------|-------------|-------|
| `risk_on` (any case) | US | Risk-on (US) |
| `risk_off` (any case) | UK | Risk-off (UK) |
| `risk_on` | null | Risk-on |
| `unknown` (any case) *(v1.34)* | UK | Unknown (UK) |
| `""` or null | any | — |
| any other text | any | the text as stored |

*(v1.34, ST-05, EPIC-01, v9.19)* `unknown` gets a label too: the page itself produces and saves it when index data is unavailable (`regimeStatusOf`), so as stored text it would show the raw code. Ruling: Frontend Specifications & UX Documentation Owner (the user in session), 2026-12-10. The value is trimmed and matched in any case. While `GET /market/status` loads and nothing is stored, the field shows "loading…"; once it has answered (or failed) with no value, it shows "—".

## Validation and Error Summary (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md` §2, §3.2 (approved 2026-12-17). Standard: `design_system.md` §Error Messages 1–4.

- **Save Plan / Update Plan stays enabled** except while a request is in flight. A blocked submit shows the shared `ErrorSummary` ("There is a problem", one link per invalid field, `role="alert"`, focused on submit) at the top of the form, and each invalid field's message below it with `aria-invalid="true"` and `aria-describedby="{field id}-error"`.
- **Messages:**

| Field | Condition | Message |
|-------|-----------|---------|
| Ticker | empty | "Enter a ticker to save the plan." |
| Abandon reason (abandon dialog, single field, no summary) | fewer than 10 characters | "Enter a reason of at least 10 characters." |

- Any other guard that disables Save today gets a row here, in this pattern, before it is built (the slice names four guards; the story lists them).
- **The four guards (listed in ST-05, 2026-12-17):** Save Plan was disabled when the ticker was empty or a save was in flight; Abandon Plan was disabled when the reason had fewer than 10 characters or the abandon request was in flight. The two in-flight guards stay (`design_system.md` §Error Messages 2); the two input guards are the two rows above. No other guard disables Save.
- **Server refusal:** field messages inline with the summary when the server names fields; otherwise above the Save button with `role="alert"`: "The plan was not saved. Try again in a moment." What the user typed is kept.
- **Build notes (ST-05, v9.20):** the Ticker input has id `trade-plan-ticker` and its label is tied to it. Save Plan / Update Plan is disabled only while saving. A save the server refuses (any non-2xx answer) or a network failure shows the "not saved" line; before ST-05 a refusal read as a save. The server does not name fields for a plan save today, so the line is the only refusal message. In the abandon dialog, Abandon Plan stays enabled: pressed with a short reason, it shows the message under the reason (`aria-invalid`, `aria-describedby`) and focuses the field; the message also shows when the field loses focus, as before.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.48 | 2027-01-02 | ST-59 (EPIC-04, v9.23, BLG-BE-214): no Abandon button and a disabled Status select on a closed plan; a refused abandon keeps the dialog open with a message; an update sends `status` only when it changed; the archive note counts closed plans. |
| 1.47 | 2026-12-31 | v9.23 design gate: stored-stop wording by source; checklist locks at entry; regime fill only before entry; index after a load failure. Design sources: `docs/design/2026-12-31__release-v9.23/trade-plan-records/decision_record.md`, `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.46 | 2026-12-30 | ST-87 (EPIC-07, v9.22, BLG-QA-254, `DEL-20261230-05`): §2 states the ticker form "Plan this" passes for a UK share (`.L` kept). It records what the page already does; no behaviour change. Playwright: SC-PT-08, SC-PT-09, SC-PT-09b. |
| 1.45 | 2026-12-30 | ST-81 and ST-82 (EPIC-06, v9.22): §5b.2 built. The draft check also covers wording that suggests changing stops, sizing or setups (`DEL-20261230-03`), with the same message. Playwright: SC-TP-39 to SC-TP-43. |
| 1.44 | 2026-12-30 | ST-18 (EPIC-02, v9.22, PR #2642 review): §5e: a new ticker or market clears the pre-entry tick, with its own note |
| 1.43 | 2026-12-30 | ST-24 (EPIC-02, v9.22, BLG-SPEC-229): §5b says the "Improve with AI" button shows whenever a ticker is set; `DEV-v9.16-ST12-01` resolved. (ST-30) §5g: a user who scrolls before the `?section=` jump keeps their place. No other change. |
| 1.42 | 2026-12-29 | v9.22 design gate. (ST-18) §5e: reset shared with Trade Entry; panel stays open while unacknowledged. (ST-22) §10.1: action offered right after a new plan is saved; shipped label and icon. (ST-81) §5b.2: a drafted section that fails its check leaves its field unchanged, with a message |
| 1.41 | 2026-12-29 | ST-71 (EPIC-07, v9.21, BLG-SPEC-211): §5b.1 says where feedback is really saved, and that no metric reads it. No UI change. |
| 1.40 | 2026-12-29 | BLG-FE-287 and BLG-BE-256 (hotfix, v9.21): §5b.2 gains the "no draft came back" message, and the draft no longer replaces the app's regime. |
| 1.39 | 2026-12-22 | BLG-FE-361 (PR #2408 review, EPIC-05, v9.20): §5e says that "Update Plan" after a first save on the create page follows the edit rules (a `PUT`), as the form now does. No rule change. |
| 1.38 | 2026-12-22 | ST-29 QA review (EPIC-05, v9.20): §5e's opening sentence scoped to create; on edit the rules after it apply (null only when Planned Shares is empty; omitted while loading or failed). Wording only, no rule change. |
| 1.37 | 2026-12-22 | ST-29, EPIC-05, v9.20, BLG-FE-277: §5e's clear-on-edit is built and narrowed by owner ruling (2026-12-22): cleared only when Planned Shares is empty; while loading or after an error the stored result is kept; a linked plan's snapshot is replace-only. Known Deviations DEV-v9.16-ST05-01 resolved. No UI change. |
| 1.36 | 2026-12-17 | ST-05 (EPIC-01, v9.20, BLG-FE-342): §Validation and Error Summary built: the four guards listed (two input guards become messages, two in-flight guards stay), build notes (ticker id, refusal handling, abandon dialog). Playwright: SC-TP-04, SC-E03-14, SC-E03-15b, `tests/e2e/form-error-summary.spec.js`. |
| 1.35 | 2026-12-17 | v9.20 design gate — ST-05 (BLG-FE-342, P2 part): §Validation and Error Summary. Design source: `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 1.34 | 2026-12-10 | ST-05 (EPIC-01, v9.19, BLG-FE-310): §Regime at Entry Display gains the `unknown` row ("Unknown", ruling 2026-12-10) and the loading and failed-status states. Built in `src/lib/regime.js` `regimeLabel`. |
| 1.33 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): Suggested-size line drops "§4.1" (BLG-UX-09 copy part); stored-stop line drops "; §5". Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 1.32 | 2026-12-10 | v9.19 design gate (ST-05, BLG-FE-310): new §Regime at Entry Display: `risk_on`/`risk_off` show as "Risk-on"/"Risk-off" with the plan's market, case-insensitive; other values as stored; empty shows "—". Stored value unchanged. Design source: `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 5, §4.3 |
| 1.31 | 2026-11-26 | ST-12 (EPIC-02, v9.18, BLG-UX-19): §6 built. §6.5: `checklist_skipped` counts judgement items only (`ESC-EXEC-20261126-01`); `checklist_completed` = both judgement items ticked; build notes. Strategy Rules & System Intent Owner confirmation of the §6 §13-note amendment recorded 2026-11-24 (`ESC-EXEC-20261124-02`). |
| 1.30 | 2026-11-18 | v9.18 design gate. (ST-12, BLG-UX-19) §6 split into "Checked by the system" (CHK-02 renamed "Position size checks", from the cash, sector and sizing pre-entry checks — Product Owner decision, since no heat limit exists; CHK-03 from the Stop Level field) and "Your judgement" (CHK-01, CHK-04, ticks). Counter over judgement items; §6.4 detail view status from the stored snapshot; §6.5 storage keeps four entries with `auto`; §13 note amended (owner confirmation in ST-12). CL-10, CL-11. Design source: `docs/design/2026-11-18__release-v9.18/trade-plan-checklist-status/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 1.29 | 2026-11-17 | ST-08 (EPIC-03, v9.17, BLG-FE-265), semantic colour token sweep: §List View and §Abandon: abandoned rows are no longer shown at opacity 0.7, which put row text at 3.6:1 and the white-on-red "Abandoned" badge at 3.2:1 in the light theme; the badge marks the state (Head of UX & Design and Product Owner ruling in session, 2026-11-17). Stale-plan marker style `text-amber-600` → `text-amber-700 dark:text-amber-400` (amber-600 is 3.19:1 on white, design_system.md §Light-Theme Colour Tokens rule 3). |
| 1.28 | 2026-11-16 | ST-07 (EPIC-02, v9.17, BLG-FE-263): §5g built. Build notes added: section headings, What-if sizing listed only while its panel renders, the jumped-to section stays current near the end of the page, the load-time jump waits for data, sticky offset under the mobile header. No change to the section list or labels. |
| 1.27 | 2026-11-13 | ST-14 (EPIC-05, v9.17, BLG-FE-282): §5a.3 Stop Level pre-fill built from the shared `getSuggestedStop()` helper (signal `initial_stop`, else `current_price − 5 × atr_value`, 2 dp); a typed or cleared value is never overwritten; it applies only to the opened ticker's signal, and an untouched pre-fill is cleared if the ticker changes (agent-mediated DoQ review finding); edit mode does not pre-fill. §5f stored-stop line built; its wording now reads "about" and names the signal's ATR, because Trade Entry computes the stop from the ATR at entry time (ruling 2026-11-13, Frontend Specifications & UX Documentation Owner, the user in session). Known Deviations `DEV-v9.16-ST27-01` marked resolved. The §5 stop and the Signal Context "ATR (14d)" use the signal's native ATR (a US `atr_value` is GBP; PR #2260 review P2, BLG-FE-296). §5a.1: a "Plan this" signal whose ticker no longer matches the form's is not linked (BLG-FE-295). §5e: the reset note shows only when a tick is cleared, with "changed" and "no-snapshot" wording (BLG-FE-298, Head of UX & Design recommendation, user ruling 2026-11-16; SC-TPAR-06..09). Playwright: `tests/e2e/trade-plan-stop-prefill.spec.js` (SC-TPSP-01..09). |
| 1.26 | 2026-11-13 | ST-12 (EPIC-05, v9.17, BLG-FE-278): §5e acknowledgement reset built. Storage is option (a), clear `pre_entry_override_acknowledged` on a key change (RISK-05, Strategy Rules & System Intent Owner, 2026-11-12); option (b) deleted. A plan saved without a snapshot starts unticked with the note on edit. The reset lives in the Trade Plan form; Trade Entry's tick does not reset (`BLG-FE-269` AC 1 stays open). Playwright: `tests/e2e/trade-plan-ack-reset.spec.js` (SC-TPAR-01..05). |
| 1.25 | 2026-11-11 | v9.17 design gate. (ST-07, BLG-FE-263) new §5g Section Index on the create and edit form (design source `docs/design/2026-11-11__release-v9.17/long-page-section-index/decision_record.md`). (ST-12, BLG-FE-278) §5e: the acknowledgement box unticks with a note when the result key (`advisory_status` and `{rule, status}` pairs) changes to WARN/FAIL; storage option (clear on change, or snapshot-bound) is the Strategy Rules & System Intent Owner's (RISK-05). (ST-14, BLG-FE-282) §5a.3 stop pre-fill uses the Signal Context panel's suggested-stop helper and never overwrites a typed value; §5f gains the stored-stop line. Design source `docs/design/2026-11-11__release-v9.17/trade-plan-found-defects/decision_record.md`. Approved: Head of UX & Design and Product Owner, 2026-11-11. |
| 1.24 | 2026-11-11 | Post-ship closure `2026-11-06__release-v9.16` STEP 5 (deviation compliance only): Known Deviations row `DEV-v9.16-ST27-01` added for the pre-existing §5a.3 Stop Level pre-fill gap found by ST-27 and tracked by `BLG-FE-282` (P2, accepted). Routed from Delivery Verification §4. No requirement change. |
| 1.23 | 2026-11-09 | ST-07 (EPIC-02, v9.16, BLG-FE-255). §5a.1: a `signal_id` whose signal is not found or is `dismissed` falls back to the watchlisted lookup, as a failed fetch already did, so the page behaves as the Screener path does. Clarification, no behaviour change. Recommended by the Frontend Specifications & UX Documentation Owner (agent-mediated, §5.3) after the EPIC-02 DoQ review; edited on user direction, 2026-11-09. |
| 1.22 | 2026-11-06 | v9.16 design gate. (ST-05, EPIC-02, BLG-FE-271) new §5e: plan save sends a dated `pre_entry_validation_snapshot`, which the form never sent before. (ST-07, BLG-FE-255) §2 "Plan this" route parameters `entry_price` and `signal_id`, and §5a.1 `signal_id` presence. (ST-08, BLG-FE-256) new §5f: Entry and Stop move above Planned Shares, and a suggested-size line pre-fills shares until the user edits them. Design sources: `docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/` and `…/signal-to-plan-flow/`. |
| 1.21 | 2026-11-03 | v9.15 design gate — (ST-03, EPIC-01, BLG-FE-246) §5d.2 FX input label "FX rate — USD per £1 (GBP/USD)" with hint, as every FX input; replaces "FX Rate (USD/GBP)". Design source: `docs/design/2026-11-03__release-v9.15/trade-entry-fx-rate/decision_record.md`. |
| 1.20 | 2026-10-30 | ST-09 (EPIC-02, v9.14, BLG-BE-190): the reproducibility note's server-side formula now reads `raw_shares = risk_amount × fx_rate_used / stop_distance`, matching `strategy_rules.md` v1.21 §4.1.3. It quoted the inverted formula the code used before. Wording only. |
| 1.19 | 2026-10-15 | Known Deviations: `DEV-v3.4-01`'s Target resolution corrected from "v3.5" to "Resolved — v3.5". Its tracking item `BLG-SPEC-31` was COMPLETE in v3.5 (ST-09, 2026-05-15), but the row was never updated (deviation consolidation review 2026-10-07 Finding 3; post-ship closure `2026-10-12__release-v9.12` §6 row 5). No requirement change. Edited on user direction for the Frontend Specifications & UX Documentation Owner. |
| 1.18 | 2026-10-12 | v9.12 design gate — (ST-24, EPIC-03, BLG-FE-210) §9 `research_pending` badge `#D97706` → `#B45309`; the "Abandon Plan" button becomes `bg-amber-700 hover:bg-amber-800` (was `bg-amber-600 hover:bg-amber-500`). White text 3.19:1 → 5.02:1. Same rule as `BLG-FE-165`; no new decision record. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 1.17 | 2026-09-28 | ST-05 (BLG-SPEC-158, EPIC-01, v9.8): §4.2 List Layout gains a narrow-width behaviour statement — no card/stacked alternative exists, the list scrolls horizontally below `md` (768px), no column is hidden. Corrected "One card or row per trade plan" to "One row per trade plan" (no card view exists). Documentation-only; no implementation change. |
| 1.16 | 2026-09-23 | v9.7 design gate — ST-02 (EPIC-02, BLG-FE-186): §4.5's Copied/Reset table gains `setup_type` (copied unchanged, including `null`) and a footnote establishing that a copied value always wins over the watchlisted-signal auto-fill default. Fixes a bug where cloning a plan whose ticker also carries a live watchlisted signal silently overwrote the source's Setup Type. Design source: `docs/design/2026-09-23__release-v9.7/trade-plan-clone-setup-type/decision_record.md`. Authority: Head of Specs Team. |
| 1.15 | 2026-09-21 | v9.6 design gate — ST-01 (EPIC-01, BLG-FEAT-96): new §4.5 Clone as New Plan (list-row link + detail-header button, `?clone_from=` route, copy/reset field table, banner, failure toast) and the §2 route row; corrects the sealed slice's non-existent `planned` status to `draft`. ST-02 (EPIC-01, BLG-FE-180): new §4.6 Stale Plan Marker (pre-entry statuses, `updated_at` age > 14 days, Clock + amber text matching the Watchlist staleness language, display-only). §4.2 Status/Actions columns and §7 action buttons updated. Design sources under `docs/design/2026-09-21__release-v9.6/`. **Note:** rows for 1.13 and 1.14 were not appended to this table by the v9.5 stories (only the header `Last Updated` was) — recoverable via version control. Authority: Head of Specs Team. |
| 1.12 | 2026-09-07 | ST-25 (EPIC-04, v9.1, BLG-SPEC-132): new §10.6a Position Sizing Widget Baseline — fields (Risk %, Suggested Shares, session-persistence via `useSessionRiskPercent`), debounce behaviour (300ms, `checkBeforeDebounce: false` timing variant, shared with §5d via `usePositionSizingFetch.js` per ST-06/BLG-TECH-14), the `POST /portfolio/size` request body, auto-fill behaviour, and full status-derivation order. Resolves §10.7's own "baseline... filed as spec debt" forward reference, live since the `2026-08-17__release-v8.9` design gate. Authority: Frontend Specifications & UX Documentation Owner. |
| 1.11 | 2026-09-07 | ST-24 (EPIC-04, v9.1, BLG-SPEC-131): §5.1's stale "Risk/Reward Notes" field row corrected to "R Target" (the live `r_target`-bound field, confirmed via `src/pages/TradePlan.js`) — no such field as `risk_reward_notes` has ever existed in the live form (matching the `1.6` entry's earlier finding for a different reference). §4.2's List Layout table corrected to match `src/pages/TradePlans.js`'s actual columns (`["Ticker", "Status", "R Target", "Notes", "Updated", "Actions"]`): "Notes" sourced from `setup_thesis` (not `risk_reward_notes`), a non-existent "Stop Level" column removed (no such column exists in the live list). §5a.3's pre-population claim corrected: pre-fills `setup_thesis` (via `buildSignalPrePopulation` in `SignalContextPanel.js`), not `risk_reward_notes`. Authority: Head of Specs Team. |
| 1.10 | 2026-08-21 | ST-10 (EPIC-02, v9.0, BLG-FE-164): §5d.2 adds a panel-local FX Rate override input (US-market only); §5d.3's reproducibility claim corrected to depend on setting it. *(Backfilled into this table at v1.11 — was recorded in the header's own Last Updated field but not added here at the time.)* |
| 1.9 | 2026-08-18 | ST-05 (EPIC-02, v8.9, BLG-FEAT-91) sign-off review fix: filed `DEV-v8.9-ST05-02` — §5d.3's "R at Risk" was implemented with no FX conversion for any market, contradicting its own "FX-converted for US market" wording (caught by Frontend Specifications & UX Documentation Owner review; same class of bug as ST-02/BLG-BE-103 earlier this cycle). Fixed: reads `fx_rate_used` from the `POST /portfolio/size` response, divides by it for US-market plans (matching `TradeEntry.js`'s `costs.totalRisk` precedent exactly), `£` symbol added. Format column corrected from "Native currency" to "GBP" (the cited precedent was always GBP-basis). Authority: Frontend Specifications & UX Documentation Owner. |
| 1.8 | 2026-08-18 | ST-05 (EPIC-02, v8.9, BLG-FEAT-91) implementation-time correction: filed `DEV-v8.9-ST05-01` and rewrote §5d.1's presence-gate wording — the design gate's literal "hidden until both Planned Entry Price and Stop Level valid" was self-contradictory (Planned Entry Price lives inside the gated panel). Panel now gates on Stop Level alone; the output section still requires both inputs. §5d.3's output table also gains `heat_impact_percent` as the confirmed backend field name (was "confirm at implementation" placeholder) — extracted to `services/portfolio_service.py::calculate_prospective_heat`, shared with `GET /portfolio/prospective-heat`. No visual/behavioural change beyond the presence-gate fix. Authority: Frontend Specifications & UX Documentation Owner. |
| 1.7 | 2026-08-17 | v8.9 design gate — added §5d What-If Sizing Preview (ST-05, BLG-FEAT-91): collapsible panel on the creation/edit form, ephemeral Planned Entry Price input (never persisted — `trade_plans` has no `entry_price` column), reuses `POST /portfolio/size` (same endpoint as §10.7) so preview values match order-time results; shows suggested size, R at risk, heat impact, concentration reason. Added §10.7 Position Sizing Widget concentration-aware sizing (ST-04, BLG-BE-104): `POST /portfolio/size` response gains `concentration_adjusted`/`concentration_reason`; amber inline note when non-null, hidden entirely when null; documents the concentration addition only — baseline widget documentation flagged as separate spec debt. Design sources: what-if-sizing-risk-simulator/ux_spec.md, correlation-sector-concentration-sizing/decision_record.md. Approved: Product Owner 2026-08-17. Design gate: 2026-08-17__release-v8.9. Head of Specs Team confirmed. |
| 1.6 | 2026-08-17 | ST-27 (BLG-SPEC-129, EPIC-06, v8.8): corrected the `1.5` entry below's stale anchor — "placed after Risk/Reward Notes" → "placed after Early Exit Conditions". No such field as "Risk/Reward Notes" exists in `src/pages/TradePlan.js` (confirmed via grep — zero `risk_reward_notes` binding); the anchor was wrong at the time it was written. Product Owner agent-mediated sign-off (v8.7) had already confirmed Invalidation Condition's actual implemented placement is grouped with Confirmation Criteria / Early Exit Conditions, not the non-existent field — this entry corrects the changelog's own description to match. No functional/UI change; documentation correction only. Authority: Head of Specs Team. |
| 1.5 | 2026-08-12 | v8.7 design gate — added §5.1 Invalidation Condition field (ST-01, BLG-FEAT-84): optional manually-authored textarea, placed after Early Exit Conditions (corrected — see `1.6` above), deliberately excluded from §5b's "Improve with AI" population list, hidden entirely in detail view when blank. Added §10.6 Post-Submission Link Confirmation (ST-02, BLG-FE-158): `sonner` toast reporting `trade_plan_linked`/`trade_plan_id` from the `POST /portfolio/position` response — success toast naming the linked ticker when `true`, neutral "no matching plan found — logged unlinked" toast when `false`; covers the auto-link path (`BLG-BE-46`) not previously visible pre-submit. Design sources: thesis-invalidation-condition/decision_record.md, trade-plan-link-confirmation-toast/decision_record.md. Approved: Product Owner 2026-08-12. Design gate: 2026-08-12__release-v8.7. Head of Specs Team confirmed. |
| 1.4 | 2026-08-11 | v8.6 design gate — added §10.5 Setup Thesis Digest at Order Placement (ST-02, BLG-FEAT-56): collapsible "Setup Thesis Digest" panel in `TradeEntry.js`, below the "Linked to trade plan" indicator (§10.2); reuses the linked plan's already-generated `setup_thesis` (no new AI call at order placement); "Key Risk Factors" synthesised from `early_exit_conditions`/`confirmation_criteria`; read-only, link to full plan; hidden entirely when no plan linked or no thesis content. §13 compliant (reuses `ai_thesis_generation.md`'s already-cleared generation surface). Design source: ai-thesis-digest-order-placement/ux_spec.md. Approved: Product Owner 2026-08-11. Design gate: 2026-08-11__release-v8.6. Head of Specs Team confirmed. |
| 1.3 | 2026-07-30 | v8.0 design gate — accessibility/interaction fixes to two existing components, visual design unchanged: §6.2 Pre-Trade Entry Checklist `CheckItem` gains real keyboard semantics (`role="checkbox"`, `aria-checked`, Tab-reachable, Space/Enter toggle — ST-06, BLG-FE-135); §8.2 Abandonment Modal migrated to the existing Radix `Dialog` primitive for focus-trap/restoration (ST-07, BLG-FE-136). Design sources: entry-checklist-keyboard-accessibility/decision_record.md, abandon-modal-focus-trap/decision_record.md. Approved: Product Owner 2026-07-30. Design gate: 2026-07-30__release-v8.0. Head of Specs Team confirmed. |
| 1.2 | 2026-07-20 | v7.6 design gate — added §7c Print / Export PDF (ST-01, BLG-FE-119): "Print / Export PDF" outline button in the detail-view PageHeader actions, `window.print()`-based (shared global print stylesheet, no new backend endpoint); §7 action buttons row updated. Design source: print-pdf-export/ux_spec.md. Approved: Product Owner 2026-07-20. Design gate: 2026-07-20__release-v7.6. Head of Specs Team confirmed. |
| 1.1 | 2026-07-17 | v7.5 design gate — added §11 Bulk Actions (ST-03, BLG-FE-117): row checkboxes on the list, bulk-action toolbar (renders only when 1+ selected), Bulk Tag (reuses §5c Tag Editor), Bulk Archive (reuses §8 Abandonment, active plans excluded), Bulk Delete (destructive, confirmation required), per-row partial-failure feedback. New bulk-mutation endpoints. Design source: bulk-actions-toolbar/ux_spec.md. Approved: Product Owner 2026-07-17. Design gate: 2026-07-17__release-v7.5. Head of Specs Team confirmed. |
| 1.0 | 2026-07-15 | v7.2 design gate — added §10 Start Trade from Plan (ST-03, BLG-FE-109): "Start Trade" action on detail view (primary button) and list view (icon button), visible only for non-active/non-terminal plans; hands off to `/TradeEntry` via a new `trade_plan_prefill` navigation-state object (sibling to existing `watchlist_prefill`) pre-filling ticker/market/stop; `trade_plan_id` carried automatically, non-editable "Linked to trade plan" indicator shown; manual entry gains an optional "Link to trade plan" selector when an eligible plan exists for the entered ticker. No change to existing required-field validation. Depends on ST-02 readiness pass (BLG-SPEC-89). Design source: start-trade-from-plan/ux_spec.md. Approved: Product Owner 2026-07-15. Head of Specs Team confirmed. |
| 0.9 | 2026-07-08 | v6.8 design gate — added §5c Trade Plan Tags (ST-05, BLG-FEAT-52): new independent `trade_tags` field on `trade_plans` (data-independent from existing position/journal tags), Tag Editor on edit form, Tag List (read-only) on detail view, new `GET /trade-plans/tags` autocomplete endpoint. Reuses `journal_components.md` §4 Tag Editor and §1-equivalent pill display for visual consistency only. §5.1 form fields table and §7 detail view updated. Design source: trade-tagging/ux_spec.md. Approved: Product Owner 2026-07-08. Head of Specs Team confirmed. |
| 0.8 | 2026-07-02 | v6.5 design gate — added §5b Claude Thesis Generation & Feedback (ST-07, BLG-FE-46): documents the previously-unspecified "Improve with AI" button (Claude Haiku 4.5, `POST /trade-plans/generate-plan`) and a new 👍/👎 feedback control on generated drafts, single-shot per generation, feeding `thesis_adoption_rate` (ST-08). Notes a spec correction: the shared `isAiDraft` flag conflates the local template button and the Claude-backed button — implementation must gate the feedback control on a Claude-specific signal. Design source: thesis-feedback-mechanism/ux_spec.md. Approved: Product Owner 2026-07-02. Head of Specs Team confirmed. |
| 0.7 | 2026-05-21 | v3.9 design gate — updated §7a Setup Quality Score (ST-14, conditional EPIC-05): endpoint changed to ticker-based `GET /trade-plans/setup-quality-score?ticker={plan.ticker}`; qualitative labels added (Excellent/Good/Fair/Low); expandable detail panel (matching_trades, win_rate, average_R); gate_not_met message replaces "N/A" text. Added §7b: score panel in creation form (shown after ticker entered, debounced refetch). Design source: setup-quality-score-v2/ux_spec.md. Approved: Product Owner 2026-05-21. Head of Specs Team confirmed. |
| 0.6 | 2026-05-18 | v3.7 design gate — added §7a Setup Quality Score (PT-04: score display on detail view, 0–100 or "N/A — insufficient history", §13 compliant). Conditional on EPIC-02 gate. Design source: quality-score-display/ux_spec.md. Approved: Product Owner 2026-05-18. |
| 0.5 | 2026-05-18 | v3.7 design gate — added §5a Signal Context Panel (BLG-FE-34: read-only signal data panel in creation form; pre-population of rationale and stop fields; conditional on linked signal). Design source: signal-context-panel/ux_spec.md. Approved: Product Owner 2026-05-18. |
| 0.4 | 2026-05-14 | BLG-SPEC-28 (ST-13, v3.4) — corrected §6.2 pre-population rules: CHK-03 uses `early_exit_conditions` (not `stop_level`); CHK-04 uses `r_target` (not `risk_reward_notes`). Added rationale note and test scenario cross-reference. Authority: Head of Specs Team. |
| 0.3 | 2026-05-09 | v3.3 design gate — added §8 Trade Plan Abandonment (BLG-FEAT-21: abandon action, modal, abandoned display); added §9 Status Badge Scheme (BLG-FE-30: 7-state badge set including Abandoned). Design source: trade-plan-quick-wins/ux_spec.md §A, §B. Approved: Product Owner 2026-05-09. |
| 0.2 | 2026-05-05 | v3.2 design gate — added Pre-Trade Entry Checklist section (§6) for EPIC-02 (ST-05, ST-06). Design source: pre-trade-entry-checklist/ux_spec.md. Also: initial file creation (recovering v3.1 gap — trade_plan.md v0.1 was stated as created in v3.1 design gate but not committed). |
| 0.1 | 2026-04-29 | Initial spec intent — v3.1 design gate (ST-03 — Trade Plan creation flow + detail view). File not committed at the time; recovered at v3.2. |
