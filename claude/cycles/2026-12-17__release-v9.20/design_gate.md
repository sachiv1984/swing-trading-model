**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-17
**Cycle:** 2026-12-17__release-v9.20

# Design Gate Record — 2026-12-17__release-v9.20

## Gate Status: PASSED

Completed: 2026-12-17
PMO Lead: confirmed
Head of UX & Design: confirmed (agent-mediated, Design Gate Engine)
Product Owner: confirmed (the user, in session, 2026-12-17). The Product Owner made three decisions and approved all six artefacts:
- **ST-26:** the day's change is the change in deposit-adjusted total P&L since the latest snapshot dated before today.
- **ST-28:** the "Rebalance Exit" badge is teal.
- **ST-03:** a collapsed "Show data" toggle under each chart.
- **Classifications accepted:** ST-07 Design Pre-Approved (already shipped); ST-09 Design Not Applicable, with a condition (addendum).

All 36 items are classified and cleared. None is blocked.

| Classification | Count | Items |
|----------------|-------|-------|
| Design Required | 10 | ST-01, ST-02, ST-03, ST-04, ST-05, ST-16, ST-17, ST-25, ST-26, ST-28 |
| Design Pre-Approved | 3 | ST-07, ST-29, ST-30 |
| Design Not Applicable | 23 | ST-06, ST-08, ST-09, ST-10, ST-11, ST-12, ST-13, ST-14, ST-15, ST-18, ST-19, ST-20, ST-21, ST-22, ST-23, ST-24, ST-27, ST-31, ST-32, ST-33, ST-34, ST-35, ST-36 |

**Classification notes:**
- **ST-17 is Design Required for wording.** The debrief summary is deterministic text the user reads; the stop-hit rule has a threshold, so it needs worked examples (STEP 2.2).
- **ST-25 and ST-26 are Design Required.** They change notification text shown in the feed, Telegram, email and Alert History, and ST-26 adds new figures.
- **ST-07 is Pre-Approved.** The no-match state shipped at v9.17 (`journal.md` v1.1; `journal.spec.js:327`); the story verifies and closes (addendum).
- **ST-29 is Pre-Approved.** It implements `trade_plan.md` §5e as written, or the spec owner amends §5e (its own AC). No new UI.
- **ST-30 is Pre-Approved.** It implements `positions.md` §Grace Period View as written (closing `DEV-EPIC01-ST04-01`). The data source is the story's own scope: `GET /positions/grace-period-alerts` returns only positions with `grace_days_remaining <= 2` (`main.py:1979–1981`), narrower than the view's list, and ST-30 adds the option or field that covers every in-grace position.
- **ST-09 is Not Applicable, with a condition** (addendum): the sign-in screen is the provider's. If the layer changes what the app shows when access expires, that state comes back to the Head of UX & Design.
- **Not Applicable but touching UI tests or AI text:** ST-06 (journey test reliability), ST-08 (colour assertions), ST-31 and ST-32 (Playwright), ST-12 (dead client code, no visible change), ST-14 and ST-15 (AI prompt inputs; the text the user reads is model output, governed by §13, not layout), ST-27 (`GET /health` field; System Status does not display it).

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| ST-01 (BLG-FE-345) | Keyboard sortable headers | Design Required | Changed interaction and focus appearance on four tables | `docs/design/2026-12-17__release-v9.20/keyboard-and-reflow/decision_record.md` §2 (new) | `pages/trade_history.md` v1.23 → v1.24; `pages/screener_results.md` v1.12 → v1.13; `pages/performance.md` v1.6 → v1.7 (§Keyboard Sorting) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-02 (BLG-FE-351) | Trade History rows expand from the keyboard | Design Required | New control (chevron button) | `keyboard-and-reflow` §3 | `pages/trade_history.md` v1.24 (§Keyboard Sorting and Row Expansion) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-03 (BLG-FE-350) | Every chart has a text alternative | Design Required | New "Show data" control and table; summary wording rule | `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md` (new) | `pages/performance.md` v1.7; `pages/risk_dashboard.md` v0.1.16 → v0.1.17; `pages/settings.md` v1.13 → v1.14; `pages/strategy_benchmark.md` v0.13 → v0.14 (§Chart Text Alternatives); rule in `design_system.md` §Accessibility in-story (slice AC 2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-04 (BLG-FE-357) | Signals card and Performance rows at 320 px | Design Required | Changed layout below `sm` | `keyboard-and-reflow` §4 | `pages/signals.md` v0.10 → v0.11; `pages/performance.md` v1.7 (§320 px Reflow) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-05 (BLG-FE-342, P2 part) | Exit dialog, Trade Plan, Trade Entry error messages | Design Required | New error summary; changed messages and submit behaviour | `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md` (new) | `pages/trade_plan.md` v1.34 → v1.35 (§Validation and Error Summary); `components/exit_modal.md` and `components/position_form.md` in-story (addendum) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-06 (BLG-QA-287) | Daily Position Monitor journey reliability | Design Not Applicable | Test reliability. If the cause is a real obscured row, the fix is filed as its own item (slice scope) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-07 (BLG-FE-229) | Trade Reflections no-match message | Design Pre-Approved | Already shipped at v9.17; verify and close | N/A | `pages/journal.md` v1.3 (locked: §Reflections filtered empty state, v1.1) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-08 (BLG-QA-232) | Assert the ST-25 colour changes | Design Not Applicable | Tests of existing colours | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-09 (BLG-SEC-48) | Access control in front of the site and API | Design Not Applicable | Provider sign-in; no app screen changes | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-10 (BLG-SEC-51) | Supabase MCP sign-in in the credential register | Design Not Applicable | Policy document | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-11 (BLG-BE-247) | Row-level security on runtime tables | Design Not Applicable | Database and CI | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-12 (BLG-FE-230) | Remove dead client methods and bearer path | Design Not Applicable | No visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-13 (BLG-OPS-231) | Secret scan before a PR opens | Design Not Applicable | Tooling and governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-14 (BLG-AI-41) | Label the debrief prompt's numbers | Design Not Applicable | AI prompt inputs. Covered §13 review: ST-06 debrief (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-15 (BLG-AI-42) | Market regime in the chat context | Design Not Applicable | AI prompt context. Covered §13 review: BLG-FEAT-50/51 (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-16 (BLG-BE-245) | Plan vs Reality R on the plan's stop | Design Required | Changed figures and a new basis line in the panel | `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` §2 (new) | `pages/trade_history.md` v1.24 (§Plan vs Reality R Basis); `metrics_definitions.md` and `trade_endpoints.md` in-story | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-17 (BLG-BE-246) | Debrief summary "stop was hit" | Design Required | Changed summary wording; threshold rule | `trade-figures` §3 | `pages/trade_history.md` v1.24 (§Debrief Summary Stop Wording); tolerance in `metrics_definitions.md` in-story | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-18 (BLG-AI-30) | Journal summary check: form (6) and reported speech | Design Not Applicable | Backend output check; no AI call changes. Covered §13 review: journal summary (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-19 (BLG-AI-31) | Journal summary check: "cut" and sentence ends | Design Not Applicable | As ST-18 | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-20 (BLG-OPS-226) | Yahoo failure rise | Design Not Applicable | Operations | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-21 (BLG-OPS-227) | Hosting docs and free-instance wake-up | Design Not Applicable | Documents and workflows | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-22 (BLG-OPS-53) | Log retention policy | Design Not Applicable | Policy document | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-23 (BLG-OPS-208) | Quarterly storage snapshot | Design Not Applicable | Workflow | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-24 (BLG-SPEC-208) | First live drift run | Design Not Applicable | Data model check | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-25 (BLG-BE-183) | Grace warning day numbering | Design Required | Changed notification text on five surfaces; preference copy | `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` §2 (new) | `pages/notifications.md` v0.18 → v0.19 (§Grace Period Warning Message; preference, rule and Alert History rows) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-26 (BLG-BE-184) | Daily Portfolio Summary figures | Design Required | New figures in a notification; Product Owner definition | `notification-content` §3 | `pages/notifications.md` v0.19 (§Daily Portfolio Summary Message; Alert History row) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-27 (BLG-BE-185) | Log failed red-flag override writes | Design Not Applicable | Logging and a `GET /health` field | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-28 (BLG-SPEC-206) | "Rebalance Exit" exit reason | Design Required | New badge colour, select option and pre-selection | `docs/design/2026-12-17__release-v9.20/rebalance-exit-reason/decision_record.md` (new) | `pages/trade_history.md` v1.24 (§Exit Reason Labels and Badges row); `components/exit_modal.md` in-story | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-29 (BLG-FE-277) | Trade Plan edit clears the stored snapshot | Design Pre-Approved | Implements the spec as written, or the owner amends it | N/A | `pages/trade_plan.md` v1.35 (locked: §5e, unchanged since v1.34) | ✅ Cleared | Head of UX & Design |
| ST-30 (BLG-BE-215) | Grace view plan link for every in-grace position | Design Pre-Approved | Implements the spec as written; the data-source gap is the story's own scope | N/A | `pages/positions.md` v2.34 (locked: §Grace Period View) | ✅ Cleared | Head of UX & Design |
| ST-31 (BLG-QA-230) | Playwright for 15 state-changing actions | Design Not Applicable | Tests | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-32 (BLG-QA-231) | Grace-panel deep-link flaky test | Design Not Applicable | Test reliability | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-33 (BLG-GOV-435) | Execution state checks | Design Not Applicable | Tooling and governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-34 (BLG-GOV-200) | Skill-Silo rolling average | Design Not Applicable | Tooling and governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-35 (BLG-GOV-201) | QA evidence template | Design Not Applicable | Governance template | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-36 (BLG-SPEC-245) | Register the Help page spec | Design Not Applicable | Specs index | N/A | N/A | ✅ Cleared | Head of UX & Design |

## §13 Boundary Pre-Check

**AI-calling items: no flags.** No item introduces a new AI-calling endpoint, so the AI endpoint security checklist is not triggered. Items touching an existing AI call or its output, each with a covering §13 review:
- **ST-14 and ST-17:** the post-trade debrief (prompt labels; prompt input for the stop). Covered by `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` (CONDITIONAL; Condition 2, numbers sourced from the inputs). ST-14's restated AC cites §13.2's AI-text sentence and the §13.5 ST-06 debrief row; neither story changes Condition 2.
- **ST-15:** the chat (`POST /ai/chat`) gains regime context. Covered by `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`. The restated AC cites §13.2 and the §13.5 BLG-FEAT-50/51 row and states that no §13 clause names the market regime or the risk-off flag; the post-release review (STEP 12.7) applies.
- **ST-18 and ST-19:** the journal summary's deterministic output check; no AI call changes. Covered by `docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`. The restated ACs cite §13.2 and the §13.5 AI journal summary row.

**Non-AI §13 notes** (recorded, not blocking):
- **ST-26:** numeric facts about the user's own portfolio; no narrative text (AC 2) and no suggestion to act. "Near its stop" counts positions under the user's own alert threshold.
- **ST-28:** the new value names the §8.4 exit the strategy already defines; it recommends nothing.

## Blocked Items

None.

## Pre-Approval Checks

The full tables are in each design record. The record's section is cited for each item below, with what the check found and how each gap is closed. Every gap is closed by a story in the slice or by an artefact or spec change; filing a backlog item closed none.

### ST-01, ST-02, ST-04 — Keyboard sorting, row expansion, 320 px reflow

`keyboard-and-reflow` §5.
- **Data sources:** none in scope.
- **Writers:** "Alert History already uses the button pattern" holds (`NotificationsHistory.js:177–193`); "the Screener has one `SortHeader`" holds (`Screener.js:416`, `:1115`).
- **Worked examples:** none in scope; no value on two surfaces, no threshold.
- **Dependent states:** `aria-sort` × ascending / descending / none; chevron × expandable or not, open or closed; reflow × below and at/above `sm`.
- **Callers:** the four sortable tables (`Screener.js:416`; `TradeHistoryTable.js:268–270`; `ReportViews.js:343–349`; `TagPerformance.js:95, 104, 113`). All covered.

### ST-03 — Chart text alternatives

`chart-text-alternatives` §4–§5.
- **Data sources:** none new; summaries and tables use the props each chart already gets.
- **Writers:** "no chart passes `title`, `desc` or `aria-label`" holds (grep of the 9 files).
- **Worked examples:** summary for 0, 1 and many points. One surface per chart.
- **Dependent states:** chart × loading, empty, error, ready; toggle × open, closed.
- **Callers:** 12 rendered charts in 9 files, all listed. **Count corrected:** 12 charts, not the slice note's 18 files (addendum).

### ST-05 — Form error messages

`form-errors` §4.
- **Data sources:** none in scope.
- **Writers:** each claim about today's guards holds: `ExitModal.js:106`, `:589`; `TradePlan.js:1425`; `TradeEntry.js:285`, `:950`.
- **Worked examples:** Exit shares at 0, 0.01, held, held + 1, empty; exit price 0, 0.01, empty.
- **Dependent states:** summary × no error, one, several, all fixed; submit × idle, in flight; FX row × UK, US.
- **Callers:** `ErrorSummary` is new; three forms. `ExitModal` shared with ST-28 and `TradePlan.js` with ST-29 (slice sequencing). **Gap closed by artefact change:** the Exit dialog and Trade Entry specs are component specs outside this gate's write scope, so they are updated in-story before the build (addendum).

### ST-16, ST-17 — Plan vs Reality basis and debrief stop wording

`trade-figures` §2.5, §3.3, §4.
- **Data sources:** `r_basis` and `r_stop` added to `GET /trades/{trade_id}/plan-vs-reality` (`trade_endpoints.md:303`) in-story, with `openapi.yaml`; the endpoint serves every trade the panel shows.
- **Writers — gap, closed by the story's AC 3 decision branch:** "the panel's figures are stored in `trade_history.plan_vs_reality` when a trade closes" is contradicted: no writer or reader in `backend/`, `scripts/` or workflows (`database.py:2326` only adds the column); the endpoint computes on read (`plan_vs_reality_service.py:162`) (addendum).
- **Worked examples:** ST-16, 8 rows on the panel and the debrief (MU, no plan, plan stop null / at / above entry, no target, abandoned plan, two plans). ST-17, 7 rows (DELL, at stop, at and just above the tolerance, INTC, null stop, non-stop exit). No date rule.
- **Dependent states:** basis line × `r_basis`; panel states unchanged.
- **Callers — gap, closed in-story:** the panel and the debrief choose different plans (`plan_vs_reality_service.py:157–158` vs `debrief_service.py:641–644`); ST-16 moves the panel to the debrief's choice through one shared helper, as AC 4 needs (addendum). `compute_plan_vs_reality()` 1 caller; `derive_trade_figures()` 2; `_build_summary_text()` 1; reader `PlanVsReality.js:87`. The tolerance applies to both stop sentences (addendum).

### ST-25, ST-26 — Grace numbering and daily summary

`notification-content` §2.5, §3.2–§3.6, §4.
- **Data sources — gap, closed by artefact change (Product Owner decision):** no existing computation gives "the day's change"; defined from `get_portfolio_summary().total_pnl` and the latest snapshot before today (addendum). The other fields come from existing code over every open position.
- **Writers:** "grace warnings are written only by `evaluate_alerts()`" holds (`alerts_service.py:829–870`); "snapshots daily at 16:00 UTC" holds (`daily-snapshot.yml:6` → `main.py:941` → `portfolio_service.py:379`).
- **Worked examples:** grace, 11 rows across the feed/Telegram/email, Alert History, Positions badge, grace view and grace-period-alerts list, with time boundaries (next-day read, weekend, UTC midnight, stale, position closed). Run-date source: server `date.today()`, shared by all. Daily summary change, 8 rows (normal, quiet weekend, Saturday manual run, after UTC midnight, stale 8 days, first day, today's snapshot present, price provider down). Run-date source: server `date.today()`; snapshot 16:00 UTC, alerts 21:30 UTC (`alert-evaluation.yml:10`).
- **Dependent states:** near-stop count × stop-approach rule enabled / disabled / missing, split pending; delivery × preference on / off.
- **Callers — gap, closed by artefact change:** Alert History (`alertHistoryValues.js:42`, read by `NotificationsHistory.js`) shows the grace day and was not named by the item; it reads `holding_days + 1` (`notifications.md` v0.19; addendum). `_build_email()` and `_send_via_telegram()` send `message`. `get_portfolio_summary()` gains a caller; existing callers (`main.py:708`, `portfolio_service.py:352`, `:408`) unchanged.

### ST-28 — Rebalance Exit

`rebalance-exit-reason` §5.
- **Data sources:** `trade_history.exit_reason` on `GET /trades`, every closed trade (unchanged field).
- **Writers:** "a stored exit reason comes from the user's exit" holds: the exit path; `portfolio_setup.py:218` (legacy, "Manual Exit"); `position_service.py:706` is an analyze action, not stored; the month-end workflow writes `exit_rebalance` signals only (`rebalance-exit.yml:44` → `main.py:911`).
- **Worked examples:** Rebalance Exit, unknown value, null.
- **Dependent states:** Exit dialog pre-selection × opened from a rebalance signal / elsewhere.
- **Callers:** `exitReasons.js` and `backend/exit_reasons.py` consumers, and the two named tests. Covered.

## Notes

### Invocation

Invoked as "run design gate v9.20". The prompt's exact form is `run design-gate --cycle <cycle_id>`; the request was read as `run design-gate --cycle 2026-12-17__release-v9.20`, the only active cycle (state `Release_Planning_Complete`). Recorded so the next run uses the exact form.

### Post-gate-correction addendum

`claude/cycles/2026-12-17__release-v9.20/stage4_backlog_slice_addendum.md` was created with 8 entries: ST-07, ST-03, ST-05, ST-09, ST-16, ST-17, ST-25 and ST-26. Sprint Planning and Sprint Execution must read it with the sealed slice. No entry changes scope. ST-07's entry records that the AC is already met; Sprint Planning may lower its 0.25d estimate.

### Artefacts produced and specs updated

- **Design artefacts:** 6 decision records under `docs/design/2026-12-17__release-v9.20/`:
  - `keyboard-and-reflow` (ST-01, ST-02, ST-04)
  - `chart-text-alternatives` (ST-03)
  - `form-errors` (ST-05)
  - `trade-figures` (ST-16, ST-17)
  - `notification-content` (ST-25, ST-26)
  - `rebalance-exit-reason` (ST-28)
- **Frontend specs:** 9 updated, each logged in `prompt_change_log.md`:
  - `trade_history.md` 1.23→1.24
  - `screener_results.md` 1.12→1.13
  - `performance.md` 1.6→1.7
  - `signals.md` 0.10→0.11
  - `risk_dashboard.md` 0.1.16→0.1.17
  - `settings.md` 1.13→1.14
  - `strategy_benchmark.md` 0.13→0.14
  - `trade_plan.md` 1.34→1.35
  - `notifications.md` 0.18→0.19

### Decisions still open before or during the build (not design-gate items)

- **ST-17:** the Metrics Definitions & Analytics Owner sets the stop tolerance `T` in `metrics_definitions.md` before the code change (slice scope; 2% suggested).
- **ST-18, ST-19:** the AI Compliance & Governance Officer's rulings, before the code change (their ACs).
- **ST-29:** named PUT exception or amend §5e (its scope).
- **ST-30:** an option on `GET /positions/grace-period-alerts` or fields on `GET /positions` (its scope).
- **ST-21:** stay on the free plan, and the wake-up rule (FinOps & Resource Architect).

### Obligations passed to Sprint Execution (outside this gate's write scope)

- **New API fields:** `GET /trades/{trade_id}/plan-vs-reality` `r_basis`, `r_stop` (ST-16), in its contract and `openapi.yaml` in the same commit. Notification `context` keys for `grace_period_warning` (`grace_day`) and `daily_portfolio_summary` (ST-25, ST-26) in `alerts_endpoints.md`. ST-27's `GET /health` field and ST-30's route change follow their own slice rules. No other new route.
- **ST-03:** write the chart rule into `design_system.md` §Accessibility with its approval date (2026-12-17) (AC 2).
- **ST-05:** update `components/exit_modal.md` and `components/position_form.md` with the `form-errors` text before the build.
- **ST-28:** `components/exit_modal.md` (option and pre-selection); `data_model.md` §3 DS constraint; `metrics_definitions.md` §Exit Condition Category; the badge in `exitReasons.js` per `rebalance-exit-reason` §3.
- **ST-25:** add `GRACE_WARNING_DAYS` to `src/constants/strategy.js`; update the `alerts_service.py:8` header comment ("days 8+9").
- **ST-16:** update `metrics_definitions.md` and the trade contract (slice scope), naming the shared plan-choice helper.

### Observations for filing (outside this gate's write scope; `/backlog-add` at Sprint Planning)

- **Story IDs in page-spec headings:** several existing page-spec headings carry story or ticket IDs (for example `trade_history.md` "Plan vs Reality (v3.5 — ST-06 PO-01)", "Exit Reason Labels and Badges (v1.16 — ST-03, BLG-FE-227)"), which CLAUDE.md §2 forbids in headings. The sections this gate added carry none. A sweep that moves the IDs into the body text is about 0.25 day.
- **Unused `trade_history.plan_vs_reality` column:** nothing writes or reads it. Dropping it (with a DS entry) or documenting it as unused in `data_model.md` would stop the next reader assuming it is a cache.
