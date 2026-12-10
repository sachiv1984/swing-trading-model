**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-10
**Cycle:** 2026-12-10__release-v9.19

# Design Gate Record — 2026-12-10__release-v9.19

## Gate Status: PASSED

Completed: 2026-12-10
PMO Lead: confirmed
Head of UX & Design: confirmed (agent-mediated, Design Gate Engine)
Product Owner: confirmed (the user, in session, 2026-12-10). The Product Owner made four decisions and approved every artefact:
- **ST-01:** product name "Momentum Trading Assistant".
- **ST-04:** plain words in visible copy; the § reference only in a tooltip.
- **ST-03:** chat name "Ask the AI" (also as AI Compliance & Governance Officer).
- **ST-19:** decide and record only; not built in v9.19.
- **Approved, with the artefacts:** three calls made in the Head of UX & Design role. ST-09's primary button is the neutral default variant. ST-32's alert defaults to Telegram On. ST-15's `PageHeader` has no entrance animation.

All 42 items are classified and cleared. None is blocked.

| Classification | Count | Items |
|----------------|-------|-------|
| Design Required | 13 | ST-01, ST-02, ST-03, ST-04, ST-05, ST-08, ST-09, ST-10, ST-13, ST-15, ST-18, ST-19, ST-32 |
| Design Pre-Approved | 4 | ST-07, ST-14, ST-24, ST-34 |
| Design Not Applicable | 25 | ST-06, ST-11, ST-12, ST-16, ST-17, ST-20, ST-21, ST-22, ST-23, ST-25, ST-26, ST-27, ST-28, ST-29, ST-30, ST-31, ST-33, ST-35, ST-36, ST-37, ST-38, ST-39, ST-40, ST-41, ST-42 |

**Classification notes:**
- **ST-08, ST-13 and ST-15 are Design Required under the §6 motion/timing rule.** ST-08 changes reduced-motion handling app-wide. ST-13 adds a route-loading state with a 200 ms delay before the skeleton. ST-15 removes the header entrance.
- **ST-04 and ST-05 are Design Required for wording.** The changes are copy only (FI-P3-02 allows code review for wording-only ACs), but the § rule is a site-wide copy decision and needs a recorded design decision.
- **ST-07 is Pre-Approved.** It applies `design_system.md` v1.28 §Design Direction's typography rule ("one heading scale, used semantically"); the heading styles and the visual baselines are unchanged.
- **ST-14 is Pre-Approved.** One query key per resource and a default `staleTime` remove repeat requests. React Query already shows cached data on return, so no loading, empty or error state changes. `staleTime` is a cache window, not a motion, debounce or delay-before-show parameter, so the §6 rule does not apply (as v9.18 ST-31).
- **ST-24 is Pre-Approved.** It makes the Dashboard briefing's existing "Ask the AI" control work as specified. No visible change beyond the answer appearing.
- **ST-34 is Pre-Approved.** Its contrast fixes use the existing tokens (`design_system.md` v1.28 §Semantic Colour Tokens, §Coloured Button Fills). Any fix that would need a new colour comes back to the Head of UX & Design as a filed item, not an in-story choice.
- **ST-06 is Not Applicable.** It writes an error-message standard into `design_system.md`, with its own dated Head of UX & Design approval (its AC). It changes no UI this release, and the later stories that apply the standard are classified at their own gates.
- **Not Applicable, but touching UI code or the UI test suite:** ST-11 (axe scan scope), ST-12 (manual QA pass), ST-16 (deploy setting), ST-17 (localStorage clean-up, nothing visible), ST-20 (Playwright projects) and ST-33 (restore race; the restored option is already specified in `trade_history.md` §Rules Filter).

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| ST-01 (BLG-UX-16) | Say in the app what it is for, explain its core terms, one product name | Design Required | New page; changed brand text; Product Owner name decision | `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §2–§3 (new) | `pages/help.md` v0.1 (new); `pages/navigation.md` v2.7 → v2.8 (§Browser Tab Title, §How This Works Route) | ✅ Cleared (`glossary.md` label and `design_system.md` §Overview in-story; addendum) | Head of UX & Design + Product Owner |
| ST-02 (BLG-FE-309) | Fix or remove the sidebar "Docs" link | Design Required | Changed navigation link | `app-identity-and-help` §4 | `pages/navigation.md` v2.8 (§Sidebar Footer and Height) | ✅ Cleared | Head of UX & Design |
| ST-03 (BLG-UX-18) | Tell the user where their data goes; fix two misleading labels | Design Required | New copy and section; renamed chat; changed confirmation | `app-identity-and-help` §5 | `pages/help.md` v0.1 (§3.4); `pages/positions.md` v2.31 → v2.32 (§Ask the AI Widget); `pages/dashboard.md` v4.8 → v4.9 (§5 Advisory Label); `pages/trade_history.md` v1.19 → v1.20; `pages/ticker_universe.md` v1.3 → v1.4 (§7) | ✅ Cleared | Head of UX & Design + Product Owner + AI Compliance & Governance Officer |
| ST-04 (BLG-UX-14) | Decide one rule for § references in user-visible copy | Design Required | Site-wide copy rule; Product Owner decision | `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §2 (new) | Rule recorded in `glossary.md`/`design_system.md` in-story (story AC 1); page specs quoting § strings updated by the sweep | ✅ Cleared (decision recorded in-story; addendum) | Head of UX & Design + Product Owner |
| ST-05 (BLG-FE-310) | Plain-language copy fixes | Design Required | Changed copy (wording only) | `plain-language-copy` §3 | `pages/dashboard.md` v4.9; `pages/trade_plan.md` v1.31 → v1.32; `pages/reports.md` v0.29 → v0.30; `pages/settings.md` v1.11 → v1.12; `pages/strategy_benchmark.md` v0.12 → v0.13; `pages/performance.md` v1.3 → v1.4 | ✅ Cleared | Head of UX & Design |
| ST-06 (BLG-SPEC-240) | Adopt one written standard for error messages | Design Not Applicable | Standard document; no UI change this release; Head of UX approval is its own AC | N/A | N/A (`design_system.md` in-story) | ✅ Cleared | Head of UX & Design |
| ST-07 (BLG-FE-313) | Mark up the Dashboard's section titles as headings | Design Pre-Approved | Semantic markup; styles and baselines unchanged | N/A | `design_system.md` v1.28 (locked: §Design Direction, Typography); `pages/dashboard.md` v4.9 | ✅ Cleared | Head of UX & Design |
| ST-08 (BLG-FE-314) | Visible focus ring and reduced motion | Design Required | Focus appearance; motion (§6 rule) | `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §2–§3 (new) | `design_system.md` focus rule in-story (slice scope); no page spec names the controls | ✅ Cleared (`design_system.md` half in-story) | Head of UX & Design |
| ST-09 (BLG-FE-321) | One solid primary button | Design Required | Changed button appearance across pages | `polish-and-motion` §5 | `design_system.md` §Buttons in-story (slice scope) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-10 (BLG-FE-322) | Tabular numerals for every figure | Design Required | Changed figure rendering | `polish-and-motion` §6 | `design_system.md` §Typography in-story (slice scope) | ✅ Cleared | Head of UX & Design |
| ST-11 (BLG-QA-269) | Widen the CI accessibility scan | Design Not Applicable | Test scope | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-12 (BLG-QA-270) | Manual keyboard, screen-reader and reflow pass | Design Not Applicable | QA run and record | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-13 (BLG-FE-315) | Split the bundle by route; one toast system | Design Required | New route-loading state with a delay (§6 rule); toast system consolidation | `polish-and-motion` §7–§8 | `pages/navigation.md` v2.8 (§Route Loading) | ✅ Cleared | Head of UX & Design |
| ST-14 (BLG-FE-316) | Stop the Dashboard fetching the same data several times | Design Pre-Approved | Fewer requests; states unchanged | N/A | `pages/dashboard.md` v4.9 (locked: §1B States, §2 Data Sources) | ✅ Cleared | Head of UX & Design |
| ST-15 (BLG-FE-317) | Page headers start visible | Design Required | Entrance animation removed (§6 rule) | `polish-and-motion` §4 | No page spec names the animation; `design_system.md` §Design Direction (Motion) already states it | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-16 (BLG-OPS-221) | Stop publishing the source map | Design Not Applicable | Deploy setting | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-17 (BLG-FE-319) | Remove legacy localStorage placeholder data | Design Not Applicable | Nothing visible | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-18 (BLG-FEAT-102) | Separate price movement from currency movement in US trade P&L | Design Required | New data displayed on two pages | `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md` (new) | `pages/trade_history.md` v1.20 (§Price and Currency Effect); `pages/performance.md` v1.4 (§5.1, §5.1a) | ✅ Cleared (metric definition in-story, before build; addendum) | Head of UX & Design |
| ST-19 (BLG-UX-20) | Show on Positions whether each position is getting closer to its stop | Design Required | New indicator (decided, not built) | `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §2 (new) | `pages/positions.md` v2.32 (§Stop Direction) | ✅ Cleared (not built: Product Owner decision; addendum) | Head of UX & Design + Product Owner |
| ST-20 (BLG-QA-272) | Test the phone path | Design Not Applicable | Tests | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-21 (BLG-BE-228) | INTC trade appears twice | Design Not Applicable | Data fix and write-path guard | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-22 (BLG-BE-226) | Debrief R achieved basis | Design Not Applicable | Figure basis; values change, not layout. Covered §13 review: ST-06 debrief (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-23 (BLG-AI-35) | Debrief number check drops the focus sentence | Design Not Applicable | Backend output check. Covered §13 review: `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` (CONDITIONAL) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-24 (BLG-FE-328) | Dashboard briefing "Ask the AI" request body | Design Pre-Approved | Restores specified behaviour. Covered §13 review: `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` | N/A | `pages/dashboard.md` v4.9 (locked: §5) | ✅ Cleared | Head of UX & Design |
| ST-25 (BLG-GOV-431) | Review real AI output after AI-text changes ship | Design Not Applicable | Governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-26 (BLG-SEC-49) | noindex and robots.txt | Design Not Applicable | No visible effect | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-27 (BLG-BE-24) | Red flag events retention policy | Design Not Applicable | Policy document | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-28 (BLG-OPS-41) | Red flag events archiving strategy | Design Not Applicable | Policy document | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-29 (BLG-OPS-223) | Weekly market-data volume check timeout | Design Not Applicable | Workflow | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-30 (BLG-OPS-224) | Confirm the v9.18 tables on production | Design Not Applicable | Production read | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-31 (BLG-OPS-201) | Populate the cost-by-feature-area report | Design Not Applicable | Report figures | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-32 (BLG-BE-231) | Tell the user when a stock split is detected | Design Required | New notification type, Today list group and deep link | `position-cues` §3 | `pages/dashboard.md` v4.9 (§1B group 2); `pages/notifications.md` v0.15 → v0.16 (§Split to Confirm Row); `pages/positions.md` v2.32 (§Split Deep Link) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-33 (BLG-FE-339) | Trade History restores the stored rules option | Design Not Applicable | Behaviour fix to specified behaviour | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-34 (BLG-QA-281) | Triage incomplete colour-contrast; widen the strict set | Design Pre-Approved | Fixes within existing tokens | N/A | `design_system.md` v1.28 (locked: §Semantic Colour Tokens, §Coloured Button Fills) | ✅ Cleared | Head of UX & Design |
| ST-35 (BLG-QA-229) | Repeat the Stop Freshness manual check | Design Not Applicable | Staging QA | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-36 (BLG-SPEC-205) | "Alerts Dismissed (7d)" definition | Design Not Applicable | Metric definition and computation | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-37 (BLG-TECH-24) | Pinned-Python resolve check | Design Not Applicable | CI | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-38 (BLG-GOV-430) | Commit execution_state.json at sprint start | Design Not Applicable | Governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-39 (BLG-GOV-432) | Timestamp checks in the state consistency script | Design Not Applicable | Tooling | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-40 (BLG-GOV-433) | Release Planning seating tier | Design Not Applicable | Governance prompt | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-41 (BLG-QA-279) | Commit-time backlog ID check | Design Not Applicable | Hook | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-42 (BLG-GOV-389) | Strategy-copy lint ruling | Design Not Applicable | CI and lint ruling | N/A | N/A | ✅ Cleared | Head of UX & Design |

## §13 Boundary Pre-Check

**AI-calling items: no flags.** No item introduces a new AI-calling endpoint, so the AI endpoint security checklist is not triggered. Four items touch an existing AI call, and each has a covering §13 review:
- **ST-22 and ST-23:** the post-trade debrief. Covered by `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` (CONDITIONAL; Condition 2, numbers sourced from the inputs). ST-23's restated AC cites §13.2 and the §13.5 row; ST-23's fix keeps Condition 2.
- **ST-24:** the Dashboard briefing card's existing `POST /ai/chat` call. Covered by `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`. Fixing the request body changes which context is sent, within the contract's `context: Optional[dict]`, not the endpoint.
- **ST-03:** renames the chat and adds a data-flow line. No AI behaviour changes. The same BLG-FEAT-50/51 review covers it; removing "Advisor" strengthens the decision-support framing.

ST-25 is a governance step about AI output reviews. Its restated AC cites §13.2 and the §13.5 row.

**Non-AI §13 notes** (recorded, not blocking):
- **ST-32:** no §13 clause names stock splits; §13.1 and §13.2 apply (restated slice AC). The notice, the Today item and the feed link state the split and the paused stop and recommend nothing (`position-cues` §3.5).
- **ST-01, ST-03:** the help view and data note are factual. "It never places a trade or decides for you" restates the decision-support boundary.
- **ST-18:** arithmetic on the user's own trades; "Currency move" describes what happened and does not suggest hedging.
- **ST-19:** the indicator, when built, names its measure; no composite score (slice scope).

## Blocked Items

None.

## Pre-Approval Checks

The full tables are in each design record. The record's section is cited for each item below, with what the check found and how each gap is closed. Every gap is closed by a story in the slice or by an artefact or spec change. Filing a backlog item closed none.

### ST-01, ST-02, ST-03 — App identity, help view, data note

`app-identity-and-help` §7.
- **Data sources:** no new API field. Term numbers come from `src/constants/strategy.js`, and the data-flow table is checked against the backend services that send data. No gap.
- **Writers:** "alerts and digest go to Telegram" holds (no email sending in `backend/`); "AI features send portfolio details to Anthropic" holds. "Only the named surfaces call the AI" holds: five content-sending callers, plus `Settings.js` calling the cost endpoints, which send nothing to the provider.
- **Worked examples:** none in scope. No value shows on two surfaces and no rule has a threshold.
- **Dependent states:** the AI data note in the loading, ready/empty and error states of its host.
- **Callers:** `AiDisclaimer` has 3 callers, all covered. **Gap found and closed by artefact:** two AI surfaces (AI Journal Summary, Post-Trade Debrief) do not use `AiDisclaimer`; both get `AiDataNote` (`trade_history.md` v1.20). `APP_TITLE` and its three test files are covered. **Spec drift found and fixed:** `ticker_universe.md` §7 described a hard delete; v1.4 records the shipped soft delete.

### ST-04, ST-05 — § rule and copy fixes

`plain-language-copy` §4.
- **Data sources:** Regime at Entry comes from `regime_context_at_entry` on every plan. No gap.
- **Writers:** "§ exit-reason labels are not stored" holds (`exitReasons.js:9–18`, `backend/exit_reasons.py`), so no migration. **"`regime_context_at_entry` holds risk_on/risk_off" holds only partly:** it is free text on edit (`TradePlan.js:176`, `:451`, `:784`). Closed by artefact: other values show as stored (`trade_plan.md` v1.32).
- **Worked examples:** the Regime at Entry label, 6 rows (null, empty, free text, case variant). One surface, so no disagreement is possible.
- **Dependent states:** none in scope.
- **Callers:** `SECTION_8_*` and the new regime label function. Both covered.

### ST-08, ST-09, ST-10, ST-13, ST-15 — Polish and motion

`polish-and-motion` §9.
- **Data sources:** none in scope; no new figure.
- **Writers:** "only two Radix toast callers" holds (`Notifications.js:117`, `ReportViews.js:79`, `:104`, `:751`). "Only `Positions.js` reads reduced motion" holds. "`moment` only in `SystemStatus.js`" is re-checked in-story before removal.
- **Worked examples:** route-fallback timing at 0, 150, 200 (tie), 800 ms and never, for navigation (transition) and deep link (fallback). The run-date source does not apply.
- **Dependent states:** skeleton pulse × reduced motion; focus ring × input modality.
- **Callers:** `PageHeader` (every routed page; identical at rest), and the Radix `toast` call sites (all listed). Covered.

### ST-18 — US price and currency effect

`us-trade-fx-split` §6.
- **Data sources — gap, closed by ST-18 itself:** `GET /trades` and `GET /analytics/metrics` return no FX or split fields (quoted contract schemas). ST-18 adds them, with contract and `openapi.yaml` (addendum).
- **Writers:** "trade prices are native" holds for the live exit path (`position_service.py:1460`, `:1568–1569`). The legacy `portfolio_setup.py:209–210` path writes a GBP exit price into an in-memory portfolio. ST-18 confirms no such `trade_history` rows exist; any found are excluded and counted (addendum). "`pnl` = `net_proceeds` − `total_cost`" holds.
- **Worked examples:** 7 rows (worked example, equal rates, null entry rate, UK, price loss with currency gain, partial exit, empty period), each on both surfaces. Period membership follows `summary.total_pnl`'s filter. No date or "latest" rule.
- **Dependent states:** expanded/collapsed × market; Performance loading, error and ready.
- **Callers:** additive fields on `GET /trades` (`TradeHistory.js`, Performance readers, `csvExport.js`; `reports_service.py:269` reads the table directly) and on `GET /analytics/metrics`. The CSV export does not gain the columns (observation below).

### ST-19 — Stop direction

`position-cues` §2, §4.
- **Data sources — gap, closed by artefact change:** no stored earlier price or distance. The Product Owner decided to record and not build (`positions.md` v2.32 §Stop Direction); slice AC 2 does not apply (addendum).
- **Writers:** `previous_stop` is written only on a stop move (`position_service.py:136`).
- Worked examples, dependent states and callers: none in scope (not built).

### ST-32 — Split to confirm

`position-cues` §4.
- **Data sources:** `split_pending` on `GET /positions` covers every open position (quoted). `alert_type` gains `split_to_confirm` in `alerts_endpoints.md` and the `openapi.yaml` enum in-story.
- **Writers — gap, closed by artefact change:** the slice says the nightly run records new splits; four paths do (`main.py:864`; `alerts_service.py:659`, `position_service.py:464`, `:934` through `split_service.py:99`). The notice is written inside `detect_position_splits()` on a new row (`database.py:4438` `ON CONFLICT DO NOTHING RETURNING id`), once per split (addendum).
- **Worked examples:** 10 rows across Positions, Today list and Notifications: nightly vs 16:00 analyze first, weekend, a week stale, UTC midnight, confirmed, link after confirm, two positions, provider failure, closed position. No date window; `effective_date` from `split_pending`.
- **Dependent states:** Today group × positions loading, error, ready; `?split=` × pending, confirmed, absent.
- **Callers:** `detect_position_splits()` (all four paths), `PREFERENCE_TYPES`/`PREFERENCE_DEFAULTS`, the CHECK constraints, `TodayList.js` group order and TL tests, and the Positions deep-link handlers. All covered.

## Notes

### Post-gate-correction addendum

`claude/cycles/2026-12-10__release-v9.19/stage4_backlog_slice_addendum.md` was created with 7 entries: ST-32, ST-19, ST-18, ST-03, ST-01, ST-04 and ST-05. Sprint Planning and Sprint Execution must read it with the sealed slice. No entry changes scope. ST-19's entry records that AC 2 does not apply, by the Product Owner's decision; Sprint Planning may lower its 1d estimate.

### Artefacts produced and specs updated

- **Design artefacts:** 5 decision records under `docs/design/2026-12-10__release-v9.19/`:
  - `app-identity-and-help` (ST-01, ST-02, ST-03)
  - `plain-language-copy` (ST-04, ST-05)
  - `polish-and-motion` (ST-08, ST-09, ST-10, ST-13, ST-15)
  - `us-trade-fx-split` (ST-18)
  - `position-cues` (ST-19, ST-32)
- **Frontend specs:** 1 new and 11 updated, each logged in `prompt_change_log.md`:
  - `help.md` new, v0.1
  - `navigation.md` 2.7→2.8
  - `dashboard.md` 4.8→4.9
  - `positions.md` 2.31→2.32
  - `notifications.md` 0.15→0.16
  - `ticker_universe.md` 1.3→1.4
  - `trade_history.md` 1.19→1.20
  - `performance.md` 1.3→1.4
  - `reports.md` 0.29→0.30
  - `settings.md` 1.11→1.12
  - `strategy_benchmark.md` 0.12→0.13
  - `trade_plan.md` 1.31→1.32

### Decisions still open before or during the build (not design-gate items)

- **ST-04:** record the § rule, dated 2026-12-10, in `glossary.md` §UI Labels or `design_system.md` (AC 1).
- **ST-06:** Head of UX & Design dated approval of the error-message standard (its AC).
- **ST-18:** the Metrics Definitions & Analytics Canonical Owner writes and signs the §Price and Currency Effect definition in `metrics_definitions.md` before the build.
- **ST-22:** the R-achieved basis ruling, before the code change (its AC).
- **ST-24:** no context, or a dict the contract allows (its scope).

### Obligations passed to Sprint Execution (outside this gate's write scope)

- **New API fields:** `GET /trades` `price_effect_gbp`, `fx_effect_gbp`; `GET /analytics/metrics` `summary.us_*` (ST-18); the `alert_type` value `split_to_confirm` (ST-32). Each goes in its contract and `openapi.yaml` in the same commit. No new route, so `backend/routers/test.py` and the System Status count do not change.
- **ST-01:** `glossary.md` §UI Labels "How this works"; `design_system.md` §Overview product name; the three test files asserting "Position Manager" tab titles.
- **ST-08, ST-09, ST-10:** write the focus, button and numeral rules into `design_system.md` with the values in `polish-and-motion`.
- **ST-32:** extend both CHECK constraints the way `reflection_reminder` did, set `PREFERENCE_DEFAULTS["split_to_confirm"] = True`, and update `dashboard.md` TL tests that assert the group order or the quiet-day rule.
- **ST-13:** keep React Router's transition behaviour on navigation; Playwright check with throttled chunks (`polish-and-motion` §7).

### Observations for filing (outside this gate's write scope; `/backlog-add` at Sprint Planning)

- **ST-19 build:** two `positions` columns written by the nightly run, plus the Positions cue (`positions.md` v2.32 §Stop Direction). About 1 day; a DS migration.
- **CSV export:** the client CSV export (`csvExport.js`) and `GET /trades/export/csv` do not carry the price and currency split. Add the columns if the user wants them in exports.
- **Focus ring on primitives:** `components/ui/button.js` and the other primitives use a 1 px `ring-1`, which meets 1.4.11 but not 2.4.13 Focus Appearance (AAA), which the design direction adopts. Raising them to `FOCUS_RING` is a visual-baseline change outside BLG-FE-314.
- **Preference defaults:** `split_to_confirm` is the first preference type to default On since the "new types default Off" comment in `alerts_service.py`. Update that comment in ST-32, so the rule reads "default Off unless the type reports a paused safety control".
