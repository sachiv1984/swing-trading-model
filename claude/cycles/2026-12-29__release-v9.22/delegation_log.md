Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-31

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

## DEL-20261230-08

- **ST Item:** ST-110 — Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** Head of Specs Team; PMO Lead (the user)
- **GitHub Issue:** #2628
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-08
- **Delegated at:** 2026-12-30T18:07:20Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** whether a non-blocking escalation open 72 hours or more halts the engine.
- **Spec reference:** `shared_standards.md` §4, §16.4, §16.4.1
- **Unblock criteria:** a dated ruling, recorded before the text is changed.
- **Status:** Unblocked in-session. Ruled 2026-12-30: a non-blocking escalation never halts. It is surfaced at every `run sprint`, raises the daily reminder issue and still stops the next release from opening

## DEL-20261230-09

- **ST Item:** ST-111 — Use one disposition set across the three escalation SLA checks
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** PMO Lead; Head of Specs Team (the user)
- **GitHub Issue:** #2629
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-08
- **Delegated at:** 2026-12-30T18:07:20Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** which dispositions count as overdue, and where a `Deferred` record lives.
- **Spec reference:** `shared_standards.md` §4
- **Unblock criteria:** a dated ruling, recorded before the text is changed.
- **Status:** Unblocked in-session. Ruled 2026-12-30: only `Open` counts. A `Deferred` record lives in `deferred_escalations`, never in `open_escalations`

## DEL-20261230-10

- **ST Item:** ST-115, ST-116 — Heading rule for DEV-xxx deviation headings and data_model.md DS-nn migration headings
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** Head of Specs Team; Data Model & Domain Schema Owner (the user)
- **GitHub Issue:** #2633, #2634
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-08
- **Delegated at:** 2026-12-30T18:07:20Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** whether `DEV-*` and `DS-nn` IDs may stand in headings.
- **Spec reference:** CLAUDE.md §2; `shared_standards.md` §3
- **Unblock criteria:** a dated ruling, recorded before the text is changed.
- **Status:** Unblocked in-session. Ruled 2026-12-30: allow both, under one written exception: an ID may stand in a heading when it names the record that section holds. Story, epic, task and backlog IDs stay banned. No heading is renamed

## DEL-20261230-11

- **ST Item:** ST-118 — Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** Product Owner (the user)
- **GitHub Issue:** #2636
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-08
- **Delegated at:** 2026-12-30T18:07:20Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** a priority for each of the 12 items, or a reason to keep P1.
- **Spec reference:** `claude/backlog/backlog.md`, the 12 items named in BLG-GOV-428
- **Unblock criteria:** a dated ruling, recorded before the text is changed.
- **Status:** Unblocked in-session. Ruled 2026-12-30: back to their levels of July: BLG-FE-43 to P2; BLG-FE-45, 54, 58, 59, 62, 63, 68, 69, 70 and 71 to P3; BLG-FEAT-73 to P2 while parked (a new level: it has been P1 since it was filed on 2026-07-12). `groom backlog` may not change a priority, so a rebalance or an edit that the Product Owner directs writes the fields

## DEL-20261230-12

- **ST Item:** ST-119 — Review whether the 40% Skill-Silo ceiling still discriminates
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** Head of Specs Team; Metrics Definitions & Analytics Owner (the user)
- **GitHub Issue:** #2637
- **Branch:** exec/2026-12-29__release-v9.22/EPIC-08
- **Delegated at:** 2026-12-30T18:07:20Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** keep the 40% ceiling, recalibrate it, or key the sustained-failure clause on direction.
- **Spec reference:** `roadmap_prompt.md` STEP 7.1; `roadmap_prompt_appendix.md` Part B §STEP 7.1
- **Unblock criteria:** a dated ruling, recorded before the text is changed.
- **Status:** Unblocked in-session. Ruled 2026-12-30: key on direction, with a 60% limit. The 40% alert stays. The mandatory clause fires after 3 consecutive readings above 40% that each fail to fall by at least 1 point, or after 3 consecutive readings above 60%

## DEL-20261231-01

- **ST Item:** ST-44, ST-53, ST-54, ST-60, ST-69, ST-76 — in-story rulings that were given in session but not logged here at the time
- **EPIC:** EPIC-03 (ST-44, ST-53, ST-54); EPIC-04 (ST-60); EPIC-05 (ST-69, ST-76)
- **Classification:** delegated_decision
- **Assigned to:** the user, as the owner named for each ruling below
- **GitHub Issue:** each story's own issue (`execution_state.json`)
- **Branch:** the EPIC-03, EPIC-04 and EPIC-05 branches
- **Delegated at:** 2026-12-29 (ST-44, ST-53, ST-54, ST-60) and 2026-12-30 (ST-69, ST-76); times not recorded. This entry was written at sprint close, 2026-12-31T08:03:17Z
- **What is needed:** the ruling that each story's sealed plan asks for before the build.
- **Spec reference:** `sprint_backlog.md`, Outstanding Actions at Planning Seal, "In-story rulings before build"
- **Unblock criteria:** a dated ruling recorded in `execution_state.json`.
- **Status:** Unblocked in-session. ST-44 (Strategy Rules & System Intent Owner): an unknown regime counts as a violation. ST-53 (Data Model & Domain Schema Owner): document the window. ST-54 (same owner): the plan's planned entry only, no signal fallback. ST-60 (Director of Quality): agreed, with conditions. ST-69 (Cybersecurity & Trust Lead): 12 months, and at once on suspected compromise. ST-76 (FinOps & Resource Architect; Product Owner): signal generation is its own area
