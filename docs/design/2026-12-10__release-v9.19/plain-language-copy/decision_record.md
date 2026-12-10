**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-10__release-v9.19
**Stories:** ST-04 (BLG-UX-14), ST-05 (BLG-FE-310) — EPIC-01

# Decision Record — Strategy-Rule References in Visible Copy, and the Plain-Language Copy Fixes

## 1. Scope of this record

ST-04 sets one rule for § references in user-visible copy and sweeps the code to match it. ST-05 rewrites the strings the content review listed. ST-04 goes first, because both stories touch the same copy files and tests. Source: `docs/ux/site_structure_rereview_2026-11-17.md` §8.2 and §8.3 (C1, C4).

ST-04 records the rule in `glossary.md` §UI Labels or `design_system.md`; both files are outside this gate's write scope, so the story writes it. This record is the decision those files record. Page specs that quote a changed string are updated by this gate where the string is fixed here (§3), and by ST-04's sweep for § strings.

## 2. The § rule — Product Owner decision, 2026-12-10

**Decision: plain words in visible text; the § reference only in a tooltip.** The Product Owner chose this on 2026-12-10 from three options: drop § entirely; plain words with § in tooltips only; keep § as is. The Head of UX & Design records it with that date.

### 2.1 The rule

1. **Visible text** (headings, labels, pills, descriptions, helper text, empty states, buttons, table cells, toasts, PDF and CSV exports) contains no `§` and no "strategy rules §n" phrasing. It says what the rule does in plain words.
2. **A tooltip may carry the reference**, in the form "Strategy rule §7.2" (or "Strategy rules §7.1, §7.2"). Use the existing tooltip pattern the line already has; where a line has none, use the shared `Tooltip` primitive on a focusable trigger, so keyboard and screen-reader users can reach it (WCAG 1.4.13). A `title` attribute alone is not enough.
3. **Not covered by the rule:** code comments, test names, `data-testid` values, spec documents and stored values. None of them is user-visible.
4. **Exit-reason categories:** `src/constants/exitReasons.js` `SECTION_8_*` labels ("§8.1 Stop-loss trigger" and so on) are display constants, not stored values (§4.2). They become plain labels, with the § in a tooltip where they render.

### 2.2 Examples (from the 2026-12-10 grep)

| Today (visible) | After (visible) | Tooltip |
|-----------------|-----------------|---------|
| "Stop-loss (§8.1)" | "Stop-loss" | "Strategy rule §8.1" |
| "Risk-off (§8.2)" | "Market risk-off" | "Strategy rule §8.2" |
| "Manual (§8.3)" | "Manual" | "Strategy rule §8.3" |
| "§8.1 Stop-loss trigger" | "Stop-loss trigger" | "Strategy rule §8.1" |
| "Entry − 5× ATR (§5), using the fetched 14-day ATR…" | "Entry − 5× ATR, using the fetched 14-day ATR…" | "Strategy rule §5" |
| "Price − 2× ATR, never below entry (§7.2)" | "Price − 2× ATR, never below entry" | "Strategy rule §7.2" |
| "Grace period in calendar days. Stops are not enforced or recalculated during grace (§6)." | "Grace period in calendar days. Stops are not enforced or recalculated during grace." | "Strategy rule §6" |
| "Stops are not enforced during the 10-day grace period. See strategy rules §6." | "Stops are not enforced during the 10-day grace period." | "Strategy rule §6" |
| "Past grace with P&L at or below zero: wide stop (§7.2)…" | "Past grace with P&L at or below zero: wide stop…" | "Strategy rule §7.2" |

Numbers in the copy (5×, 14-day, 10-day) keep coming from `src/constants/strategy.js`; the sweep must not turn a constant into a literal.

### 2.3 The sweep

- **Scope:** every user-visible string in `src/` containing `§`. The re-review counted 84 instances in 15 files. The 2026-12-10 grep found `§` in 30 files, many of them comments only. The story's AC grep checks user-visible strings only.
- **`BLG-UX-06` and `BLG-UX-09`** copy parts are folded in (slice scope): the Positions state tooltips citing "§7.2"/"§6.3", and the Trade Plan "Suggested size: … (§4.1, …)".
- **Specs and tests:** any page spec or test that asserts an old string is updated in the same commit as the sweep.
- **AC check:** `grep` of user-visible strings in `src/` finds `§` only inside tooltip content.

## 3. Plain-language copy fixes

Each row is the §8.2 Change-column item or the BLG-FE-310 Problem item, with the new text fixed here. The § items in §8.2 (Positions state tooltips, Trade Entry "Entry − 5× ATR (§5)", Performance exit-condition labels, Risk Dashboard "See strategy rules §6") belong to ST-04 (§2), not to this table.

| # | Page and location | Old string | New string | Spec updated (this gate) |
|---|-------------------|-----------|-----------|--------------------------|
| 1 | Dashboard `PageHeader` description (`DashboardHome.js`) | "Session summary — live data" | "What the strategy says to do today" | `dashboard.md` v4.9 §Page Title |
| 2 | Dashboard AI briefing empty state (`AiDailyBriefing.js`) | "Click Regenerate to generate…" (the full sentence) | "Regenerate to get today's summary." | `dashboard.md` v4.9 §5 States |
| 3 | Dashboard Gate Progress strip (`GateProgressStrip.js:42`; met state `:21`) | "{closed}/{threshold} closed trades · {n} more to unlock quality insights"; met: "Quality insights unlocked ✓" | "{closed}/{threshold} closed trades · {n} more before there are enough to judge results"; met: "Enough closed trades to judge results ✓" | `dashboard.md` v4.9 §6 |
| 4 | Trade Entry `PageHeader` description (`TradeEntry.js`) | "Add a new trade to your portfolio" | "Record a new position" | none quotes it |
| 5 | Trade Plan "Regime at Entry" value (`TradePlan.js` ~976) | the raw stored value, e.g. `risk_on` | a label: `risk_on` → "Risk-on", `risk_off` → "Risk-off", then " ({market})" when the plan has a market, e.g. "Risk-on (US)". Any other non-empty value is shown as stored; empty or null shows "—" | `trade_plan.md` v1.32 |
| 6 | Performance › Reports, collapsible heading (`ReportViews.js:518`) | "SI-02 Gate Status" | "Trades needed to judge results" | `reports.md` v0.30 |
| 7 | Risk Dashboard fallback note (`RiskDashboard.js:104`) | "Live heat unavailable — showing entity data fallback." | "Live heat unavailable — showing the last saved figures." | none quotes it |
| 8 | Settings `PageHeader` description (`Settings.js`) | "Configure your strategy parameters and preferences" | "Set fees, risk limits and preferences. Strategy parameters are shown for reference." | `settings.md` v1.12 |
| 9 | Strategy Benchmark description (`StrategyBenchmark.js`) | "Compare live trading vs backtest" | "How your live trades compare with the backtest of the same rules" | `strategy_benchmark.md` v0.13 |
| 10 | Research page description (`Research.js:180`) | "Pre-trade research" | "Everything about one ticker in one place, before you plan a trade" | none quotes it |
| 11 | Performance print export headings (`AnalyticsSection.js:64`, `:97`) | "Executive Summary", "Key Insights" | "Summary", "What stands out" | `performance.md` v1.4 (§2 Exports; `analytics.md` is superseded and describes the old in-app page) |

Notes:
- **Row 5 is display only.** `regime_context_at_entry` keeps its stored value; only the label changes. Both readers of the value, Trade Plan view/edit and the plan's PDF/print if any, use one label function. `src/lib/regime.js` already holds regime helpers and is the place for it.
- **Row 11 covers the export only.** The in-app "Key Insights" card heading (`KeyInsightsCard.js:70`) is not in Problem and stays.
- **The Screener button's `title="Pre-trade research"`** (`Screener.js:546`) is a tooltip on a button labelled "Research", not a page description. It stays.
- **Why "judge results", not a named insight (rows 3 and 6):** the gate is a sufficiency bar (20 closed trades, 20 linked to a plan, plan adherence ≥ 50%; `reports.md` §SI-02 Gate Status). No page lists which insights it unlocks, so the copy states what the gate measures rather than naming a feature. The section label "Gate Progress" is unchanged.
- **AC:** none of the old strings in rows 1–11 renders (Playwright or unit tests), and the regime shows as a label.

## 4. Pre-approval checks (design gate STEP 2.2)

### 4.1 Data sources

| Field shown | View and population | Source | Whole population? | Gap |
|-------------|--------------------|--------|-------------------|-----|
| Regime at Entry label | Trade Plan, every plan | `GET /trade-plans/{id}` `regime_context_at_entry`, written at plan save from `GET /health` `regime_status` or the market indicator (`TradePlan.js` ~405–410, ~784) | Yes: every plan carries the field, possibly empty | None |
| Gate strip counts | unchanged source (`GateProgressStrip.js`) | unchanged | — | — |

### 4.2 Writers

| Claim | Writers found | Holds? |
|-------|---------------|--------|
| "Exit-reason § labels are display only, not stored" | Stored exit-reason values are the six `EXIT_REASON_*` strings (`src/constants/exitReasons.js:9–14`, `backend/exit_reasons.py`), none containing `§`; `SECTION_8_*` (`exitReasons.js:16–18`) is used only for labels and category grouping in the front end | Yes: no migration (ST-04 AC "stored exit-reason values are unchanged") |
| "`regime_context_at_entry` holds `risk_on`/`risk_off`" | `TradePlan.js:784` writes the form value or `regimeFromHealth` (`regime_status` or `regimeStatusOf(indicator)`); the form field defaults to `""` (`:176`) and is user-editable on edit (`:451`) | Partly: free text is possible, so row 5 shows any other value as stored |

### 4.3 Worked examples — Regime at Entry label (row 5)

| `regime_context_at_entry` | plan `market` | Trade Plan shows |
|---------------------------|---------------|------------------|
| `risk_on` | US | Risk-on (US) |
| `risk_off` | UK | Risk-off (UK) |
| `risk_on` | null | Risk-on |
| `""` or null | US | — |
| `"choppy, near MA"` (free text) | US | choppy, near MA |
| `RISK_ON` (case variant) | US | Risk-on (US): the mapping is case-insensitive |

Only one surface shows the value, so no two surfaces can disagree.

### 4.4 Dependent states

None in scope: no rule depends on another component's state.

### 4.5 Callers

| Changed | Callers | Covered |
|---------|---------|---------|
| `SECTION_8_*` constants (`exitReasons.js:16–18`) | `EXIT_REASONS` map in the same file (`:36–41`) and its readers; listed by the ST-04 sweep grep | ST-04 sweep |
| A new regime label function in `src/lib/regime.js` | `TradePlan.js` Regime at Entry only | Row 5 |

## 5. Approval

- **Head of UX & Design:** approved 2026-12-10 (agent-mediated, Design Gate Engine). The § rule is the Product Owner's decision of 2026-12-10.
- **Product Owner:** artefact approval recorded in `claude/cycles/2026-12-10__release-v9.19/design_gate.md`.
