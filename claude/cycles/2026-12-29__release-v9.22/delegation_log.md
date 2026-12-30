Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# Delegation Log — 2026-12-29__release-v9.22

## DEL-20261229-01

- **ST Item:** ST-57 — Keep the scheduled trading jobs running within the private repository's CI allowance
- **EPIC:** EPIC-04
- **Classification:** delegated_backend (owner account page)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2575
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-04
- **Delegated at:** 2026-12-29T20:19:10Z
- **What is needed:** Read GitHub's billing page (Settings, Billing and plans, Usage) for the plan's included minutes and storage and December's used figures. The engine cannot sign in.
- **Spec reference:** `docs/ops/scheduled_workflows_inventory.md`, "If the repository becomes private"
- **Unblock criteria:** the figures recorded in that section. Non-blocking: the repository is public, so minutes and storage are not billed.
- **Status:** Unblocked. Cleared 2026-12-29T21:42:41Z: the owner read the page in session on 2026-12-29 (free plan; $162.69 in November and $131.49 in December before discounts, $0 billed)

## DEL-20261229-02

- **ST Item:** ST-58 and ST-61 — make their checks required on `main`
- **EPIC:** EPIC-04
- **Classification:** delegated_backend (owner repository setting)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issues:** #2576, #2579
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-04
- **Delegated at:** 2026-12-29T20:48:29Z
- **What is needed:** after EPIC-04 merges and both checks have passed on a pull request, add these two names to `main`'s required status checks: `Pytest Phase B (integration — real Postgres service)` and `Requirements resolve on pinned Python (ST-37)`. Open pull requests branched before the merge must take in `main` first, or they wait for a check they do not have.
- **Spec reference:** `docs/ops/ci_pipeline_baseline.md` §13
- **Unblock criteria:** both names are read back from GitHub's branch protection. Post-merge (BLG-OPS-250, BLG-OPS-230); it does not block the merge.
- **Status:** Unblocked. Cleared 2026-12-29T21:46:41Z: the owner added both checks; both names read back from GitHub's branch protection

## DEL-20261229-03

- **ST Item:** ST-55 — Align the settings table's live defaults for the fixed strategy columns
- **EPIC:** EPIC-03
- **Classification:** delegated_backend (owner database change)
- **Assigned to:** Data Model & Domain Schema Owner (the user)
- **GitHub Issue:** #2573
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-03
- **Delegated at:** 2026-12-29T23:04:53Z
- **What is needed:** run the Up statement of `data_model.md` DS-52 in the Supabase SQL editor, on staging and then production, then its verification query on each.
- **Spec reference:** `docs/specs/data_model.md` DS-52
- **Unblock criteria:** the verification query returns 10, 5.0 and 2.0 on both, and `check_data_model_drift.py` reports no `settings` default mismatch. Post-merge (BLG-SPEC-247); it does not block the merge.
- **Status:** Unblocked. Cleared 2026-12-30: the owner ran DS-52 and its verification query on staging, then production; both returned 10, 5.0 and 2.0

## DEL-20261230-01

- **ST Item:** ST-74 — Confirm Render's log retention on the free plan
- **EPIC:** EPIC-05
- **Classification:** delegated_backend (owner's Render dashboard)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2592
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-05
- **Delegated at:** 2026-12-30 (asked in session, about 13:08 UTC; logged 2026-12-30T13:21:56Z)
- **What is needed:** read the log retention shown for the production and staging services in the Render dashboard.
- **Spec reference:** `docs/ops/render_log_retention_policy.md` §2
- **Unblock criteria:** the figure for both services.
- **Status:** Unblocked in-session. Cleared 2026-12-30: the owner read 7 days on both

## DEL-20261230-02

- **ST Item:** ST-79 — Chat: always say when a position's stop has been breached
- **EPIC:** EPIC-06
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2597
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-06
- **Delegated at:** 2026-12-30T14:33:49Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** confirm the wording of the `stop_breach` note.
- **Spec reference:** `pages/positions.md` §App-Written Notes; design record `ai-notes-and-drafts/decision_record.md` §2
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Status:** Unblocked in-session. Ruled 2026-12-30: wording confirmed as designed. After grace: "{TICKER}'s price is at or below its stop." In grace: the same, then "Stops are not enforced during the grace period."

## DEL-20261230-03

- **ST Item:** ST-82 — Give AI trade-plan generation its own §13 review and decide whether it needs an output check
- **EPIC:** EPIC-06
- **Classification:** delegated_decision
- **Assigned to:** Strategy Rules & System Intent Owner; AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2600
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-06
- **Delegated at:** 2026-12-30T14:33:49Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** the §13 determination for `POST /trade-plans/generate-plan`, and yes or no on running the shared §13.2 trading-change check on its reply.
- **Spec reference:** `strategy_rules.md` §13.1 to §13.3, §13.5
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Status:** Unblocked in-session. Ruled 2026-12-30: compliant with conditions, and yes: each drafted section passes the shared check, reusing the ST-81 retry and withhold path. Confirmed again 2026-12-30T14:59Z after a correction to the question: Plan vs Reality reads the saved Early Exit Conditions text for a post-trade label. The determination stands, and the review records that reader

## DEL-20261230-04

- **ST Item:** ST-81 — Stop "Improve with AI" describing the planned entry as a breakout level
- **EPIC:** EPIC-06
- **Classification:** autonomous (go-ahead for a paid check)
- **Assigned to:** Product Owner (the user)
- **GitHub Issue:** #2599
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-06
- **Delegated at:** 2026-12-30T14:33:49Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** go-ahead for the 10 paid model calls of AC 2 on staging.
- **Spec reference:** `ai_thesis_generation.md`
- **Unblock criteria:** a yes or no.
- **Status:** Unblocked in-session. Go-ahead given 2026-12-30: run them once the EPIC is merged and deployed to staging (about 2 US cents). Tracked by BLG-AI-53 until then

## DEL-20261230-05

- **ST Item:** ST-87 — Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form
- **EPIC:** EPIC-07
- **Classification:** delegated_decision
- **Assigned to:** Frontend Specifications & UX Documentation Owner (the user)
- **GitHub Issue:** #2605
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-07
- **Delegated at:** 2026-12-30T16:30:08Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** which ticker form "Plan this" passes for a UK share.
- **Spec reference:** `docs/specs/frontend/pages/trade_plan.md` §2
- **Unblock criteria:** a dated ruling, recorded before the tests are written.
- **Status:** Unblocked in-session. Ruled 2026-12-30: keep the stored form (`BP.L`, market UK). No code change

## DEL-20261230-06

- **ST Item:** ST-90 — Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17
- **EPIC:** EPIC-07
- **Classification:** delegated_qa
- **Assigned to:** QA & Testing Owner (the user)
- **GitHub Issue:** #2608
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-07
- **Delegated at:** 2026-12-30T16:30:08Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** go-ahead for the engine to run the staging check, and to add test positions if none fits.
- **Spec reference:** `docs/specs/frontend/pages/positions.md`; backlog item BLG-QA-257
- **Unblock criteria:** a yes or no.
- **Status:** Unblocked in-session. Go-ahead given 2026-12-30: read staging first; add up to two back-dated US positions marked "QA ST-90" only if no existing one fits

## DEL-20261230-07

- **ST Item:** ST-91 — Run the Arc 2 protocol's backend write-through checks on staging once
- **EPIC:** EPIC-07
- **Classification:** delegated_qa
- **Assigned to:** QA Lead; QA & Testing Owner (the user)
- **GitHub Issue:** #2609
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-07
- **Delegated at:** 2026-12-30T16:30:08Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** go-ahead for the engine to write test rows on staging and read the result rows.
- **Spec reference:** `docs/qa/arc2_e2e_qa_protocol.md` §5.1
- **Unblock criteria:** a yes or no.
- **Status:** Unblocked in-session. Go-ahead given 2026-12-30: write through the staging app or API only, mark every row "QA ST-91", read result rows with read-only queries, and leave the rows in place. Production is not touched
