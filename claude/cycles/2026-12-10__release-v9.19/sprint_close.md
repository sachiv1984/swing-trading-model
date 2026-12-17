Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-17
Cycle: 2026-12-10__release-v9.19

---

# Sprint Close Record — 2026-12-10__release-v9.19

## Sprint Goal

Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.

## Items Done

41 of the 42 in-scope ST items are merged to `main` across 6 EPICs and 6 PRs. ST-35 was returned to the backlog in flight (below). The count matches the sealed `sprint_backlog.md` ("Scope confirmed: 42 stories across 6 EPICs in a single sprint; none deferred, none conditional"), and every `### ST-xx` in `stage4_backlog_slice.md` (ST-01 to ST-42) has an `execution_state.json` entry. EPICs are listed in merge order.

### EPIC-01 — Site Structure & Usability Phase 4, Stage 3: Clarity (build-and-ship) (PR #2360, merged 2026-12-11T14:38:50Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-01 | Say in the app what it is for, explain its core terms, and use one product name | autonomous | `80c24329` | `docs/specs/frontend/pages/help.md#3. Layout`; `docs/specs/frontend/pages/navigation.md#How This Works Route`; `docs/specs/frontend/pages/navigation.md#Browser Tab Title`; `docs/reference/glossary.md#UI Labels`; `tests/e2e/help-page.spec.js`; `tests/test_product_name.py` |
| ST-02 | Fix or remove the sidebar "Docs" link that points nowhere | autonomous | `80c24329` | `docs/specs/frontend/pages/navigation.md#Sidebar Footer and Height`; `tests/e2e/help-page.spec.js` |
| ST-03 | Tell the user where their data goes, and fix two misleading labels | autonomous | `ce5bc56c` | `docs/specs/frontend/pages/help.md#3.4 Where your data goes`; `docs/specs/frontend/pages/dashboard.md#Advisory Label`; `docs/specs/frontend/pages/positions.md#Ask the AI Widget`; `docs/specs/frontend/pages/trade_history.md`; `docs/specs/frontend/pages/reports.md`; `docs/specs/frontend/pages/ticker_universe.md#7. Deactivate Action`; `tests/e2e/help-page.spec.js`; `tests/e2e/epic02-v62-ai-briefing-chat.spec.js` |
| ST-04 | Decide one rule for strategy-rule references (§) in user-visible copy | autonomous | `6c079c9a` | `docs/reference/glossary.md#Strategy-rule references`; `docs/specs/frontend/pages/trade_plan.md`; `docs/specs/frontend/pages/positions.md`; `docs/specs/api_contracts/position_endpoints.md`; `src/uiCopyRuleReferences.test.js`; `tests/test_ui_rule_references_backend.py` |
| ST-05 | Plain-language copy fixes found by the content review | autonomous | `c69c4f7e` | `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md#3`; `docs/specs/frontend/pages/trade_plan.md#Regime at Entry Display`; `tests/e2e/plain-language-copy.spec.js`; `src/lib/regime.test.js` |
| ST-06 | Adopt one written standard for error messages | delegated_decision | `c047de7a` | `docs/specs/frontend/design_system.md#Error Messages` |
| ST-07 | Mark up the Dashboard's section titles as headings | autonomous | `4daf0afc` | `docs/specs/frontend/pages/dashboard.md#Heading Outline`; `tests/e2e/dashboard-heading-outline.spec.js` |
| ST-08 | Give custom controls a visible focus ring and respect reduced motion | autonomous | `1fc07fb9` | `docs/specs/frontend/design_system.md#Hover & Focus States`; `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md#2`; `tests/e2e/focus-ring-and-reduced-motion.spec.js`; `src/lib/focusRing.test.js` |
| ST-09 | Replace the decorative gradient buttons with one solid primary button | autonomous | `609caf66` | `docs/specs/frontend/design_system.md#Buttons`; `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md#5`; `tests/e2e/primary-button-solid.spec.js` |
| ST-10 | Use tabular (fixed-width) numerals for every price, P&L, R and % figure | autonomous | `36cb3268` | `docs/specs/frontend/design_system.md#Typography`; `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md#6`; `tests/e2e/tabular-numerals.spec.js` |
| ST-11 | Widen the CI accessibility scan to WCAG 2.2 rules, dialogs and transient states | autonomous | `2adabc42` | `docs/specs/frontend/design_system.md#Accessibility`; `tests/e2e/accessibility-axe-scan.spec.js` |
| ST-12 | Run one manual keyboard, screen-reader and reflow pass against WCAG 2.2 AA | autonomous | `3680224a` | `docs/qa/wcag22_manual_pass_v9.19.md`; `docs/specs/frontend/design_system.md#Accessibility` |

### EPIC-02 — Site Structure & Usability Phase 4, Stage 4: Speed and Polish (build-and-ship) (PR #2361, merged 2026-12-14T09:30:48Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-13 | Split the JavaScript bundle by route and drop duplicate libraries to meet the performance budget | autonomous | `d6d2db42` | `docs/specs/frontend/pages/navigation.md#Route Loading`; `docs/specs/frontend/performance_budget.md#3.3 JavaScript Bundle Size`; `docs/specs/frontend/design_system.md#Toast Notification Timing`; `docs/specs/frontend/pages/notifications.md`; `docs/specs/frontend/pages/reports.md`; `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` |
| ST-14 | Stop the Dashboard fetching the same data several times on load | autonomous | `1c1c54a4` | `docs/specs/frontend/pages/dashboard.md#Shared Requests and Caching` |
| ST-15 | Stop page headers starting invisible, so they do not delay the largest paint | autonomous | `f8f58e42` | `docs/specs/frontend/design_system.md` |
| ST-16 | Stop publishing the front-end source map on GitHub Pages | autonomous | `99a4a4bc` | `docs/operations/credential_policy.md` |
| ST-17 | Remove the legacy placeholder data written to localStorage on every load | autonomous | `a8d626a1` | — |
| ST-18 | Separate price movement from currency movement in US trade P&L | delegated_decision | `1028f2fc` | `docs/specs/metrics_definitions.md`; `docs/specs/api_contracts/trade_endpoints.md`; `docs/specs/api_contracts/analytics_endpoints.md`; `docs/reference/openapi.yaml`; `docs/specs/frontend/pages/trade_history.md`; `docs/specs/frontend/pages/performance.md` |
| ST-19 | Show on Positions whether each position is getting closer to its stop | autonomous | `af5cf7b5` | `docs/specs/frontend/pages/positions.md` |
| ST-20 | Test the phone path: 320 px reflow on every route, and the Telegram-link → Dashboard journey on a mobile profile | autonomous | `6b4207ee` | `docs/specs/frontend/pages/dashboard.md`; `docs/specs/frontend/pages/navigation.md`; `docs/specs/frontend/pages/positions.md` |

### EPIC-06 — Governance Process Fixes (PR #2362, merged 2026-12-14T12:15:09Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-38 | Commit execution_state.json to main with the Executing status at sprint start | autonomous | `f1eeaba6` | `claude/system/execution_prompt.md#STEP 0 — Initialise Execution State (Hard Requirement; first write)` |
| ST-39 | Fail future-dated and round-number timestamps in the execution state consistency check | autonomous | `0960e6c5` | `claude/system/execution_prompt.md#9.2 State Update Rule (Hard Requirement)`; `scripts/check_execution_state_consistency.py`; `tests/test_check_execution_state_consistency.py` |
| ST-40 | Give Release Planning a seating tier for items a rebalance commits outside a programme phase | autonomous | `7fd1225c` | `claude/system/release_planning_prompt.md#1.4c Canonical Over-Capacity Ready-Pool Selection Method (Mandatory when the ready pool exceeds the confirmed capacity band)`; `claude/system/roadmap_prompt.md#STEP 8.1 — Empty Now Horizon Gate (Soft Gate — Any Rebalance)` |
| ST-41 | Check at commit time that every backlog ID the diff mentions exists | autonomous | `c3482153` | `scripts/check_staged_backlog_ids.py`; `tests/test_check_staged_backlog_ids.py`; `.githooks/pre-commit`; `.claude/skills/backlog-add/SKILL.md#Step 1 — Scan existing IDs` |
| ST-42 | Decide whether the strategy-copy lint should fail CI, and whether the 200-day MA belongs in the constants module | autonomous | `d853d663` | `.github/workflows/strategy-copy.yml`; `scripts/check_strategy_copy.py`; `src/constants/strategy.js`; `tests/test_check_strategy_copy.py` |

### EPIC-04 — Data Retention, Discoverability and Production Operations (PR #2363, merged 2026-12-14T17:17:02Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-26 | Add noindex and a disallow-all robots.txt to the front end | autonomous | `cc8c49e8` | `docs/operations/credential_policy.md#1.1 Frontend API Key: Write Scope and Accepted Risk`; `tests/test_public_noindex.py` |
| ST-27 | Red flag events retention policy | autonomous | `67320301` | `docs/ops/red_flag_events_retention_policy.md#3. Retention Policy`; `docs/ops/red_flag_events_retention_policy.md#1. Purpose and Gate` |
| ST-28 | Red flag events table archiving strategy | autonomous | `67320301` | `docs/ops/red_flag_events_retention_policy.md#4. Archiving Strategy`; `docs/ops/red_flag_events_retention_policy.md#1. Purpose and Gate` |
| ST-29 | Stop the weekly market-data volume check timing out on the production report | autonomous | `3a844890` | `docs/ops/data_pipeline_cost_baseline.md#5`; `scripts/check_market_data_volume.py`; `.github/workflows/market-data-volume-check.yml`; `tests/test_market_data_volume_check.py` |
| ST-30 | Confirm the v9.18 tables exist on production after deploy | autonomous | `a4b884a7` | `docs/specs/data_model.md#DS-42 — Add position_split_adjustments (v2.72, 2026-11-23)`; `docs/specs/data_model.md#DS-43 — Add loop_events (v2.73, 2026-11-27)` |
| ST-31 | Populate the cost-by-feature-area report with a full month of production data | delegated_backend | `adbdbdc8` | `docs/ops/cost_by_feature_area.md#5. Producing the Monthly Table`; `docs/ops/cost_by_feature_area.md#6. Monthly Figures` |

### EPIC-03 — AI Output and Trade Data Correctness (PR #2365, merged 2026-12-15T17:55:57Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-21 | INTC 2026-09-08 trade appears twice in trade history | delegated_backend | `065cd63a` | `docs/ops/intc_duplicate_trade_history_20261215.md`; `docs/specs/data_model.md (DS-44)`; `docs/specs/api_contracts/position_endpoints.md (v2.26.0)`; `docs/reference/openapi.yaml (v3.59.0)`; `docs/specs/frontend/pages/positions.md (v2.34)`; `docs/specs/api_contracts/backend_engineering_patterns.md (v1.8)` |
| ST-22 | Debrief "R achieved" uses the position's starting stop but is compared with the plan's R target | delegated_decision | `1e419b6a` | `claude/cycles/2026-12-10__release-v9.19/delegation_log.md#DEL-20261215-02`; `docs/specs/metrics_definitions.md#debrief-r-achieved-against-the-plan-target (v1.41.0)`; `docs/specs/api_contracts/trade_endpoints.md (v2.9.0)` |
| ST-23 | Debrief number check leaves out the focus sentence on every trade that went to plan | delegated_backend | `39cbca10` | `claude/cycles/2026-12-10__release-v9.19/delegation_log.md#DEL-20261215-03`; `docs/ops/debrief_numeric_check_failures_20261215.md`; `docs/specs/api_contracts/trade_endpoints.md (v2.9.0)` |
| ST-24 | Dashboard briefing "Ask the AI" sends the summary as a string, so every question is rejected | autonomous | `b5218702` | `docs/specs/api_contracts/ai_endpoints.md`; `docs/specs/frontend/pages/dashboard.md` |
| ST-25 | Review a sample of real output soon after any change to AI-generated text ships | autonomous | `ad8a5c96` | `claude/strategy/strategy_rules.md`; `claude/system/post_ship_closure.md`; `docs/governance/ai_output_review.md` |

### EPIC-05 — Position, Test Reliability and Metric Fixes (PR #2364, merged 2026-12-16T08:06:11Z)

| ST | Title | Classification | Commit SHA | Spec reference(s) |
|----|-------|----------------|------------|--------------------|
| ST-32 | Tell the user when a stock split is detected on a held position | autonomous | `1d410117` | `docs/specs/frontend/pages/notifications.md#Split to Confirm Row`; `docs/specs/frontend/pages/dashboard.md#Groups and order`; `docs/specs/frontend/pages/positions.md#Split Deep Link`; `docs/specs/api_contracts/alerts_endpoints.md#Alert types`; `docs/specs/data_model.md#DS-45 — split_to_confirm alert type: CHECK extensions and one-per-split index (v2.75, 2026-12-14)`; `tests/test_split_to_confirm_notice.py`; `tests/test_split_to_confirm_notice_postgres.py`; `tests/e2e/split-to-confirm-notice.spec.js`; `tests/e2e/dashboard-today-list.spec.js` |
| ST-33 | Make Trade History restore the stored rules option every time | autonomous | `7d084f4a` | `docs/specs/frontend/pages/trade_history.md#Rules Filter`; `docs/testing/flaky_test_quarantine_process.md#Released from quarantine`; `src/lib/rulesFilter.test.js`; `tests/e2e/rules-filter.spec.js` |
| ST-34 | Triage page-content incomplete colour-contrast on the non-strict axe scans and widen the strict set | autonomous | `eb4a2314` | `docs/specs/frontend/design_system.md#Semantic Colour Tokens`; `docs/specs/frontend/pages/reflections.md`; `docs/testing/axe_incomplete_contrast_triage.md`; `tests/e2e/accessibility-axe-scan.spec.js` |
| ST-36 | "Alerts Dismissed (7d)" computation differs from its definition | autonomous | `d6a1e832` | `docs/specs/metrics_definitions.md#Weekly Digest Alert Counts`; `docs/specs/api_contracts/digest_endpoints.md#GET /digest/weekly`; `tests/test_weekly_digest_postgres.py` |
| ST-37 | numpy 2.5 needs Python 3.12; check pinned bumps resolve on the pinned Python before they land | autonomous | `5aa15c56` | `docs/ops/dependency_upgrade_cadence.md#Review Procedure`; `docs/ops/dependency_upgrade_cadence.md#Held Pins`; `tests/test_requirements_resolve_pinned_python.py` |

## Items Returned to Backlog

| ST | Title | Reason | Backlog reference |
|----|-------|--------|-------------------|
| ST-35 | Repeat the Stop Freshness manual check with stamped positions | Returned in flight on 2026-12-14, with the user's approval of the read-only staging reads and of the deferral. Both open staging positions (BARC.L, LGEN.L) still had a NULL `stop_calculated_at` at 2026-12-14T19:41:23Z, so there was no age to compare, and `GET /positions/stop-freshness` on staging timed out after 90 s. The return note was written to the backlog item in the same commit (LL-v9.15-P3-02). | `BLG-QA-229` (return note in `backlog.md`) |

## Items Delegated and Outstanding

All four delegation records reached a terminal state in-cycle. The three Human-Delegations planned at seal (ST-21, ST-23, ST-31) each have a terminal outcome:

| Delegation | Story | Outcome |
|------------|-------|---------|
| `DEL-20261214-01` | ST-31 (November 2026 production cost read) | Unblocked in session: read-only Supabase MCP connection supplied by the user; AC 1 met at `adbdbdc8` |
| `DEL-20261215-01` | ST-21 AC 2 (production duplicate-row delete) | Resolved 2026-12-15T14:23:14Z: the user ran the guarded delete; read-only check confirms one row |
| `DEL-20261215-02` | ST-22 (R-basis ruling) | Resolved 2026-12-15T13:51:02Z |
| `DEL-20261215-03` | ST-23 AC 3 (regenerate six production debriefs) | Resolved 2026-12-17: 5 of 6 show a focus sentence; AC 3 met |

Post-merge ACs marked at seal that are still open (planned; the stories are graded on their in-sprint ACs, LL-v9.13-P3-03):

| Story | AC | Tracking item | Status |
|-------|----|---------------|--------|
| ST-38 | AC 2 (the next sprint start commits `execution_state.json` to `main` with `Executing`) | `BLG-GOV-430` | Open — met only at the next sprint's STEP 0 |
| ST-40 | AC 2 (Release Planning's next run seats an item under the new tier) | `BLG-GOV-433` | Open — met only at the next Release Planning run |

Post-merge or conditional trackers met in-cycle and bannered ✅ COMPLETE: `BLG-OPS-221` (ST-16), `BLG-BE-243` (ST-18 production check), `BLG-OPS-201` (ST-31), `BLG-AI-35` (ST-23 AC 3), `BLG-FE-328` (ST-24 AC 1, staging), `BLG-QA-285` (ST-12 listen-through), and at this close `BLG-BE-228` (ST-21), `BLG-OPS-223` (ST-29) and `BLG-QA-270` (ST-12), each citing its QA evidence record (LL-v9.16-P3-06).

## QA Evidence Logs Produced

| EPIC | File | Sign-off | Date |
|------|------|----------|------|
| EPIC-01 | `qa_evidence_EPIC-01.md` | Director of Quality (the user, in session) | 2026-12-11 |
| EPIC-02 | `qa_evidence_EPIC-02.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3) | 2026-12-14 |
| EPIC-03 | `qa_evidence_EPIC-03.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3); re-confirmed by the user 2026-12-15 | 2026-12-15 |
| EPIC-04 | `qa_evidence_EPIC-04.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3) | 2026-12-14 |
| EPIC-05 | `qa_evidence_EPIC-05.md` | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3), on the user's direction | 2026-12-15 |
| EPIC-06 | `qa_evidence_EPIC-06.md` | Sprint Execution Engine (autonomous class) | 2026-12-14 |

Every file has a `## Merge Gate Confirmations` section. Each PR was merged by the user, who holds the Director of Quality and Product Owner roles (confirmation by merge, `ESC-CLOSE-20261103-01`), and each Product Owner acceptance is also recorded in session.

## Process Notes

Rolled up from `execution_state.json` `process_notes` (15 entries) and this close:

- **Sprint start (2026-12-10T15:20:11Z):** `execution_state.json` was initialised from the slice and addendum, with all 42 stories, and committed to `main` with `Executing` (the v9.18 lesson, before ST-38 made it a STEP 0 rule). GitHub issues #2318–#2359 already existed from `sync gh`.
- **Merge order:** planned EPIC-01 → 06 → 04 → 03 → 05 → 02; actual EPIC-01 → 02 → 06 → 04 → 03 → 05. EPIC-02 merged second; EPIC-05 merged `main` in with a CLAUDE.md §8 conflict resolution at `e79924c4` after EPIC-03.
- **Orphaned post-merge commit checks:** run for every EPIC at its merge record or resume-sync and again at this close (`git log origin/main..origin/exec/2026-12-10__release-v9.19/EPIC-0n`). All six were empty; nothing to reconcile.
- **EPIC-01 status normalised late:** its PR merged 2026-12-11, but EPIC-01 and its 12 stories were set `merged` only on 2026-12-14T09:46:59Z (friction item 3).
- **ST-01/ST-02** were committed together in `80c24329`, using the two-story commit format.
- **ST-13** needed a test-only follow-up after its first Playwright run (22 failures from specs that checked a page straight after `domcontentloaded`, before the lazy route loaded).
- **ST-29** was proven by `workflow_dispatch` run 49287182058 against production (LL-v9.18-P3-05). It reported a real exceedance, filed as `BLG-OPS-226`.
- **At this close (2026-12-17):**
  - `ESC-EXEC-20261211-01` was in `execution_state.json` and the global mirror but missing from `execution_escalations.md`. It was appended before the seal, with a late-filing note (friction item 1).
  - The P1/P2 found-defect acceptance was missing for three EPIC-04 P2s and for two P2s filed after EPIC-03 merged. The user accepted all five as Product Owner and Director of Quality at 2026-12-17T11:26:41Z, recorded in `qa_evidence_EPIC-04.md` and `qa_evidence_EPIC-03.md` (friction item 2). EPIC-05's section now states it had no P1/P2 found defect.
- **`spec_references` path check (LL-v9.10-P4-01):** every path resolves. Entries carrying a version suffix (e.g. `docs/specs/api_contracts/trade_endpoints.md (v2.9.0)`) resolve to the named file; no correction was needed.
- **`deviations_filed`:** `true` for all 41 merged stories. No correction was needed.

## Deviations Filed This Sprint

No canonical-spec `DEV-*` record was filed this sprint. Every merged story's deviation check finished with `deviations_filed = true`.

One story is graded `Pass_with_deviation`. None is P0. The severity matches the DoQ assessment in `qa_evidence_EPIC-01.md`. Each tracking item's own `**Priority:**` was read from `backlog.md` (LL-v9.12-P4-01). Found defects filed at P1 or P2 are also listed (LL-v9.13-P4-01), each with its PO and DoQ acceptance record (LL-v9.15-P4-02). No P1 was filed this cycle.

| Story | Grade | Gap or found defect | Deviation severity | Tracking item | Tracking item priority | PO + DoQ acceptance |
|-------|-------|---------------------|--------------------|---------------|------------------------|---------------------|
| ST-12 | Pass_with_deviation | Narrowed scope: the screen-reader walk became a listen-through, not run before merge | P3 | `BLG-QA-285` | P3 | n/a (P3). **Met 2026-12-17** (Windows Narrator on staging; bannered ✅ COMPLETE) |
| ST-12 | Pass_with_deviation | Found defects: sortable headers by keyboard; chart text alternatives; Trade History rows by keyboard | P2 | `BLG-FE-345`, `BLG-FE-350`, `BLG-FE-351` | P2, P2, P2 | PO and DoQ, 2026-12-11 (`qa_evidence_EPIC-01.md`). Pre-existing failures exposed by ST-12. v9.20. **Open.** |
| ST-06 | Pass | Found defect: the 12 core forms do not yet meet the new error-message standard | P2 | `BLG-FE-342` | P2 | PO and DoQ, 2026-12-11 (`qa_evidence_EPIC-01.md`). Existing behaviour; whole-app fix is L effort. v9.20. **Open.** |
| ST-20 | Pass | Found defect: Signals card and two Performance rows overflow at 320 px | P2 | `BLG-FE-357` | P2 | PO and DoQ, 2026-12-14 (`qa_evidence_EPIC-02.md`). Already on `main`; exposed by ST-20. v9.20. **Open.** |
| — (EPIC-02 PR #2361 CI) | — | Quarantined flakes: SC-RF-08 restore race; WCAG 2.2 Daily Position Monitor journey | P2 | `BLG-FE-339`, `BLG-QA-287` | P2, P2 | PO and DoQ, 2026-12-14 (`qa_evidence_EPIC-02.md`). Both fail on `main`; quarantine moves the signal to the item. **Open.** |
| ST-22 | Pass | Found defect: Plan vs Reality panel compares R on the initial stop with the plan target | P2 | `BLG-BE-245` | P2 | PO and DoQ, 2026-12-15 (`qa_evidence_EPIC-03.md`). Pre-existing; ST-22's ruling covered the debrief only. v9.20. **Open.** |
| ST-23 | Pass | Follow-up: label the debrief prompt's numbers | P2 | `BLG-AI-41` | P2 | PO and DoQ, 2026-12-15 (`qa_evidence_EPIC-03.md`). v9.20. **Open.** |
| ST-23 | Pass | Found defect (after merge, 2026-12-17): the debrief summary names an untrailed stop as hit | P2 | `BLG-BE-246` | P2 | PO and DoQ, 2026-12-17T11:26:41Z, at this close (`qa_evidence_EPIC-03.md`). Predates ST-23; AC 3 met. **Open.** |
| ST-24 | Pass | Found defect (after merge, 2026-12-17): the chat has no market regime and reads the raw risk-off flag | P2 | `BLG-AI-42` | P2 | PO and DoQ, 2026-12-17T11:26:41Z, at this close (`qa_evidence_EPIC-03.md`). Predates ST-24; AC 1 met. **Open.** |
| ST-29 | Pass | Found condition: Yahoo failures at 13 times the baseline | P2 | `BLG-OPS-226` | P2 | PO and DoQ, 2026-12-17T11:26:41Z, at this close (`qa_evidence_EPIC-04.md`). The new check working as designed. **Open.** |
| ST-29, ST-31 | Pass | Found defect: hosting docs say Render Starter; production is on the free plan | P2 | `BLG-OPS-227` | P2 | PO and DoQ, 2026-12-17T11:26:41Z, at this close (`qa_evidence_EPIC-04.md`). Predates this cycle. **Open.** |
| ST-31 | Pass | Follow-up: add the read-only Supabase MCP sign-in to the credential register | P2 | `BLG-SEC-51` | P2 | PO and DoQ, 2026-12-17T11:26:41Z, at this close (`qa_evidence_EPIC-04.md`). Register gap; no code defect. **Open.** |

`BLG-FE-349` (P2, gain shown in the loss colour) was fixed in-branch on EPIC-01 (`ebdd4ba3`) and is bannered.

## Open Escalations

None for this cycle. `ESC-EXEC-20261210-01` (ST-06) and `ESC-EXEC-20261211-01` (ST-18) are both Resolved. The only open escalation in `.claude_current_state.json` is `ESC-EXEC-20260910-01` (v9.3, Deferred, non-blocking). It belongs to no ST item in this cycle.

## Net Outcome vs Sprint Goal

**Met.** 41 of 42 stories shipped in about six days (first story commit 2026-12-10, last merge 2026-12-16T08:06:11Z):
- **Stage 3, Clarity (EPIC-01):** one product name, the "How this works" view and data note, plain-language copy, the error-message standard, focus rings and reduced motion, tabular numerals, and WCAG 2.2 CI scans with a dated per-criterion record.
- **Stage 4, Speed and polish (EPIC-02):** the route-split bundle within the performance budget, de-duplicated Dashboard requests, no source map published, and the price/FX split of US trade P&L, which shows on all 25 production US trades.
- **v9.18 defects (EPIC-03):** one row per exit, with the production duplicate removed; debrief R measured on the plan stop; the focus sentence restored on 5 of 6 production debriefs; the briefing chat answers on staging.
- **Other EPICs:** EPIC-04 and EPIC-05 closed the operations, retention and test-reliability items. EPIC-06 made the sprint-start state commit, timestamp checks and backlog-ID checks mechanical.

The one shortfall is ST-35, which needs stamped positions on staging; it is tracked by `BLG-QA-229`. Fourteen found P2s are open and accepted (table above), mostly v9.20 accessibility and AI-output follow-ups.

## System Status Report corrections

`docs/System_status_report.md` has no SC-* scenario count cells and no `execution_prompt.md` version reference, so STEP 5.1.B needed no correction. The `## Sprint: 2026-12-10__release-v9.19` section was added (STEP 5.3A).

## Verification Readiness Statement
| Field | Status |
|-------|--------|
| All spec references populated in execution_state.json | Yes |
| All P1–P3 deviations filed and backlog references updated | Yes |
| QA evidence logs complete and DoQ sign-off non-blank for all EPICs | Yes |
