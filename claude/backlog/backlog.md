# Product Backlog — Momentum Trading Assistant

<!-- last-spec-debt-deep-review: 2026-12-10__release-v9.19 -->

**Owner:** Product Owner
**Status:** Active
**Class:** Planning Document (Class 4)
**Last Updated:** 2026-12-29 (sprint close `2026-12-22__release-v9.21` — 9 met items marked complete, 8 post-merge trackers noted); prior — 2026-12-29 (session — BLG-FE-371 marked complete); prior — 2026-12-29 (session — 1 new item(s) added: BLG-BE-261); prior history retained — see prior entries in version control
**Last rebalance:** 2026-10-06 (cycle 2026-10-06__scheduled — DL-083; 0 active roadmap initiatives, CPS=N/A; STEP 8.0 Correctness Fast-Track: BLG-BE-138 (P1) → v9.10 Now horizon; §7.1 Skill-Silo sustained-failure pull-forward: BLG-FE-193 + BLG-FE-198 committed to v9.10; idea intake IW-20261006-01 (44 submissions, full 22-role roster) → 25 backlog items, 2 rejected)

> ⚠️ Standing Notice
> This backlog records prioritisation and intent only.
> All formulas, schemas, API contracts, and behavioural rules are indicative until
> confirmed in the relevant canonical specifications.
> No item may proceed to implementation without canonical owner sign-off.

> 📋 Placement Rule
> New items must be appended to the correct existing type section (§1–§8). Do not create new numbered session sections. The backlog is organised by type, not by session date.
> **Ephemeral sections** (Release Slice tables, Test Scenario Gap sections, and "Returned to Backlog" sections appended by governance engines) are temporary. They must be removed during the next `groom backlog` run after the cycle closes. Any still-open items within them must be promoted to the appropriate §1–§8 type section before the ephemeral section is removed.

*Completed and killed items are recorded in `claude/backlog/backlog_archive.md`.*

---

## Priority Definitions

- **P0 — Critical**: Blocks correctness, trust, or release safety
- **P1 — High**: Enables core workflows or governance
- **P2 — Medium**: High leverage but not blocking
- **P3 — Low**: Nice-to-have or future scale

---

## 1. Platform & Validation Governance Backlog

### BLG-FEAT-26 — ATR position-sizing retrospective analysis
**Priority:** P3 (Low)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner
**Source:** IDEA-metrics-analytics-20260421-01 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** PT-04 (Setup Quality Score) shipped and live for ≥ 30 days; sufficient attributed closed trades to support retrospective.

**Problem**
There is no retrospective view of whether ATR-based position sizing (risked R per trade) was consistent over time, or whether deviation from the ATR sizing formula correlated with outcome. Understanding sizing discipline and its P&L impact requires a dedicated analytics view built on historical trade data.

**Scope**
- Retrospective dashboard: actual position size vs ATR-recommended size per trade
- Correlation view: sizing deviation vs R-multiple outcome
- Summary metric: sizing discipline score over rolling window

**Acceptance Criteria**
- ATR-sizing deviation visible per trade and in aggregate
- Correlation between sizing deviation and R-multiple summarised
- Gate condition verified by Product Owner before sprint planning

---

### BLG-FEAT-30 — Screener-to-trade attribution pipeline & retrospective analytics (consolidated)
**Priority:** P3 (Low)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner
**Source:** IDEA-metrics-analytics-20260421-05 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032); consolidates BLG-FEAT-27 (retrospective quality/win-rate analysis) and BLG-FEAT-28 (hit-rate metric) — both are reporting views over the same attribution linkage this item builds; filed together in the same 2026-04-21 idea batch but scoped as if independently buildable, when in practice all three need the same underlying instrumentation — merged 2026-07-27, session duplicate-consolidation cleanup
**Effort:** L (~3–4 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** Screener live ≥ 60 days AND ≥ 60 closed trades with screener attribution (the more demanding of the original gate conditions — the merged retrospective/quality-correlation scope needs both).

**Problem**
The full pipeline from screener hit → watchlist add → research → trade plan → execution → close is not yet instrumented end-to-end. Attribution gaps prevent retrospective analysis of conversion rates at each stage, make it impossible to evaluate whether the screener generates genuinely high-quality candidates vs high-volume noise, and leave no aggregate hit-rate metric available — all needs originally filed as three separate items requiring the same underlying linkage.

**Scope**
- Full attribution model: screener_run_id linkage through to trade close
- Conversion funnel: screener → watchlist → plan → closed
- Aggregate hit-rate metric: screener_candidates_total, advanced_to_watchlist, advanced_to_trade_plan, advanced_to_closed_trade — displayable in governance/operations reporting view
- Retrospective metric: screener hit rate and win rate of attributed trades vs baseline, filterable by screener run date range
- Exportable for offline analysis

**Acceptance Criteria**
- Full attribution pipeline implemented; conversion funnel metrics computable
- Hit-rate metric computed and displayable
- Screener hit rate and attributed-trade win rate reportable, filterable by date range
- Gate condition verified by Product Owner before sprint planning

---

### BLG-FEAT-31 — Research-to-trade conversion rate metric
**Priority:** P3 (Low)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner
**Source:** IDEA-metrics-analytics-20260421-06 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** PT-02 (Research View) live ≥ 30 days AND ≥ 30 research sessions with attribution.

**Problem**
No metric tracks how often a research session (opening the research view for a ticker) results in a trade plan creation. This conversion rate is an indicator of research quality and operator decision confidence. Requires 30 days of research session history with attribution.

**Scope**
- Metric: research_sessions_total, sessions_leading_to_plan, sessions_leading_to_closed_trade
- Attribution requires `session_id` or equivalent linkage from research view to trade plan

**Acceptance Criteria**
- Research-to-trade conversion rate computable
- Gate condition verified by Product Owner before sprint planning

---

### BLG-FEAT-33 — Trade plan approval workflow
**Priority:** P3 (Low)
**Type:** Product Feature / Workflow
**Owner:** Product Owner; Head of UX & Design
**Source:** IDEA-trade-plan-20260508-01 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** L (~3–4 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** PT-05 (Trade Plan feature set) live ≥ 3 months with ≥ 20 plans created; operator confirms approval workflow adds value.

**Problem**
Trade plans are currently created and immediately actionable without a formal review or approval step. As plan complexity grows (multi-day setup, multi-leg risk), an explicit approval checkpoint may improve discipline — but the value of an approval workflow vs friction cost is not yet established. Gate ensures sufficient usage history before committing implementation effort.

**Scope**
- Approval state: Draft → Pending Approval → Approved / Rejected
- Approval action: operator-controlled (self-approval supported for solo use)
- Approved plans visible separately from drafts

**Acceptance Criteria**
- Approval workflow implemented and functional
- Plan state transitions correct and persisted
- Gate condition and usage volume verified by Product Owner before sprint planning

---

### BLG-FEAT-34 — Trade plan P&L attribution
**Priority:** P3 (Low)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner; Financial Reporting & Records Owner
**Source:** IDEA-trade-plan-20260508-02 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** `plan_id` linkage live on closed trades (PT-05 shipped and plans actively used).

> ⚠️ **Partially pre-met (backlog audit 2026-08-13):** The gate has cleared and most of the core scope already shipped — `backend/services/plan_vs_reality_service.py` (`GET /trades/{id}/plan-vs-reality`) already links trades to their governing plan and computes `r_achieved` vs `r_target` (`r_delta`) per closed trade, contradicting this item's problem statement that the comparison "cannot currently be attributed." Only the aggregate "plan-adhered vs plan-deviated outcome comparison" scope bullet appears unbuilt. Recommend Product Owner narrow this item to that residual aggregate-reporting scope at next `groom backlog`/`plan release`.

**Problem**
Closed trade P&L cannot currently be attributed back to the trade plan that governed the entry. Without `plan_id` on position records, it is impossible to compare planned R-risk vs realised R-multiple or evaluate whether adhering to a plan improved outcomes vs discretionary deviation.

**Scope**
- Link `plan_id` from trade plan to position/trade close record
- Attribution report: planned_risk_R vs realised_R per attributed trade
- Aggregate: plan-adhered trades vs plan-deviated trades outcome comparison

**Acceptance Criteria**
- `plan_id` linkage implemented on closed trades
- Attribution report computable
- Gate condition verified by Product Owner before sprint planning

---

### BLG-FEAT-35 — Entry zone discipline reporting
**Priority:** P3 (Low)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner
**Source:** IDEA-trade-plan-20260508-03 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** ≥ 20 closed trades with linked trade plans AND `entry_delta_pct` field captured on closed trades.

> ⚠️ **Partially pre-met (backlog audit 2026-08-13):** `entry_delta_pct` is already captured at trade close (`backend/services/plan_vs_reality_service.py::_compute_entry_delta_pct()`), contradicting this item's problem statement that it "is not yet captured." Half the gate condition is therefore met — only the ≥20-linked-trades count remains to verify. The discipline metric and R-multiple correlation reporting layer remain unbuilt. Recommend Product Owner re-check the trade-count gate and narrow this item to the reporting-layer scope if still open.

**Problem**
No metric tracks whether entries were executed within the planned entry zone. `entry_delta_pct` (actual entry vs planned entry midpoint) is a candidate field but is not yet captured at trade close. Without this data, it is impossible to assess entry zone discipline or its correlation with trade outcome.

**Scope**
- Capture `entry_delta_pct` on trade close: actual_entry_price vs planned_entry_zone midpoint
- Discipline metric: % of trades entering within planned zone
- Correlation: entry discipline vs R-multiple outcome

**Acceptance Criteria**
- `entry_delta_pct` captured on trade close where plan linkage exists
- Entry discipline metric computable and displayable
- Gate condition verified by Product Owner before sprint planning

---

### BLG-FEAT-55 — AI chat conversation history persistence across sessions
**Priority:** P3 (Low)
**Type:** Product Feature / AI
**Owner:** Product Owner; Data Model & Domain Schema Owner
**Source:** IDEA-product-owner-20260626-01 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** A §13 review opened and passed for persistence design (chat is currently stateless per SRB-v1.7). The ≥30-days-of-AI-chat-usage limb is met (see note).
**Gate note (2026-10-08):** (Release Planning `2026-10-08__release-v9.11`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The usage limb is met: AI chat has been live since v6.2, and `docs/ops/ai_feature_usage_review_2026-09-24.md` (filed 2026-10-05, ST-19) reviewed its usage. The §13 limb is unchanged and not met (no review opened). AC 3 ("Gate condition (30 days usage) verified by Product Owner") names the met limb and is listed here, not edited.

**Problem**
POST /ai/chat (shipped v6.2) is stateless — no conversation history persists across sessions. Users who want to continue a prior chat thread cannot. Persisting history is a genuine schema and §13 boundary question (stored AI conversation content) that should not be designed ahead of both an established usage pattern and a formal boundary review.

**Scope**
- §13 review: does persisting chat history change SRB-v1.7's stateless-advisory classification?
- Schema design: chat session/message data model (companion to BLG-SPEC-65/66)
- Frontend: session list, resume-conversation UX

**Acceptance Criteria**
- §13 review passed before design begins
- Chat session schema designed and reviewed by Data Model & Domain Schema Owner
- Gate condition (30 days usage) verified by Product Owner before sprint planning

---

### BLG-FEAT-57 — Strategy parameter sensitivity analysis framework
**Priority:** P3 (Low)
**Type:** Product Feature / Strategy Analytics
**Owner:** Strategy Rules & System Intent Owner
**Source:** IDEA-strategy-owner-20260626-01 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** L (~3–4 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** ≥20 closed trades (currently ~15–17) AND Arc 5/6 tooling prerequisite in place.

**Problem**
There is no systematic pre-process to evaluate the effect of a §11 strategy parameter change (e.g. ATR multiplier) against historical trade data before committing to a version bump. Building this ahead of sufficient trade density or the Arc 5/6 analytical foundation would produce statistically unreliable output.

**Scope**
- Sensitivity analysis: apply candidate parameter values against historical trade set, compare outcome deltas
- Feeds into SI-04 (Strategy Version Comparison) as a pre-change evaluation step

**Acceptance Criteria**
- Framework produces before/after outcome comparison for a candidate parameter change
- Gate condition (≥20 closed trades) verified by Strategy Rules & System Intent Owner before sprint planning

---

### BLG-FEAT-58 — Trade annotation model
**Priority:** P3 (Low)
**Type:** Product Feature / Data Model
**Owner:** Data Model & Domain Schema Owner
**Source:** IDEA-data-model-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Arc 4 PO-02 (Journal Pattern Recognition) data model established. PO-02 is itself preconditioned on 6+ months of AI-summarised journal data; it clears when PO-02's data model is recorded, which requires PO-02 to enter sprint planning (Later horizon, `current_roadmap.md` §5).
**Gate note (2026-10-29):** (Release Planning `2026-10-29__release-v9.14`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The embedded date (~2026-10-20) projected when PO-02's 6-month data precondition would be met; it was never this gate's clearance date, so the scan reported a false-positive lapse. The condition is not met: PO-02 has not entered sprint planning (0 active roadmap initiatives) and no PO-02 data model is recorded. No AC names the gate's date (AC 2 names the PO-02 data model and is unchanged).

**Problem**
No schema exists for user-authored free-text annotations on individual trades, distinct from the AI-summarised journal entry. Designing this ahead of PO-02's data model risks a schema that conflicts with or duplicates the eventual journal-pattern data structure.

**Scope**
- `trade_annotations` schema: trade_id, annotation_text, created_at, tags (optional, see BLG-FEAT-52)
- Co-designed with PO-02 data model once that gate clears

**Acceptance Criteria**
- Schema co-designed with PO-02 data model, not ahead of it
- Gate condition (PO-02 data model established) verified before sprint planning

---

### BLG-FEAT-73 — SI-02 Behavioural Drift Detection — frontend build
**Priority:** P1 (High)
**Type:** Product Feature / Frontend, gate-conditional
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Feature-gap review (current_roadmap.md Arc 5 status table cross-referenced with BLG-GOV-107, BLG-BE-46, BLG-BE-52) — 2026-07-10
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled — parked by the Product Owner, 2026-12-10, option (b); see the note below
**Gate criteria:** All three drift-feature activation conditions met (SI-02's original activation gate; listed in full under Acceptance Criteria): (1) ≥ 20 closed trades with a linked trade plan (`trade_plans.position_id` populated); (2) `GET /analytics/behavioural-drift` p99 < 2s, stable over a 7-day window; (3) drift scores vary non-trivially across trades (not all 0 or 1.0). Condition (1) needs trade plans to be created in the app before entry.
**Depends on:** BLG-FE-56, BLG-FE-57, BLG-FE-58, BLG-FE-59 (UI extension specs); BLG-BE-27, BLG-BE-29 (perf baseline, index review) — all currently gate-conditional on this item entering sprint planning

> ⚠️ **PO disposition — parked, option (b) (2026-12-10, Product Owner, user-directed, in session after `plan release v9.19`):** The 2026-08-17 re-check trigger fired (date passed). Production read by the user, 2026-12-10: 0 `trade_plans` rows created since 2026-08-11 (0 linked), while 5 positions were opened in the same period. Linkage is not broken; no plans are being created, so condition (1) cannot clear by accrual. Decision: remove from the horizon (`release_planning_prompt.md` §1.4a option (b)) and stop the per-release re-check. The old `Provisional-Target` ("Unscheduled — do not re-check before 2026-11-09 or 10 new linked trade_plans, whichever first … may not enter sprint planning until independently reconfirmed met") is replaced by the formal `Gate criteria` above, so the gate scan lists this item as gated rather than as a data-quality warning. Revisit when trade plans are being created again. The same plan count gates `BLG-FEAT-33`, `34`, `35`, `BLG-BE-27`, `29`, `BLG-FE-58`, `59`, `62`, `BLG-QA-42`, `BLG-SPEC-44` and the SI-02/PO-04 roadmap gates; flagged for the next roadmap rebalance to decide whether that branch is retired.

> ⚠️ **PO disposition — re-check cadence reset (2026-08-17, ad hoc session, acting Product Owner per explicit user direction):** Reviewed without a fresh live query (this session has no production DB/API credentials — dev-only `.env`, consistent with every prior in-session attempt, e.g. `2026-07-24__release-v7.8` run_manifest's 401). Decision: remain excluded from firm scope, **and** stop the every-cycle identical-reading re-check pattern (9 consecutive NOT MET readings 2026-07-12→2026-07-21, zero movement, each one a wasted live-query cycle). Rationale for the reset: gate Condition 1's root cause (0/11 linked `trade_plans`) was structurally fixed by `BLG-BE-91` (enforce trade-plan linkage at position entry — shipped v8.6, 2026-08-11), so the blocker is no longer "nothing is being linked," it's "not enough time/volume has passed since the fix went live" — only 6 days as of this session, nowhere near enough for ≥20 *new* closed, linked trades to accrue. Re-checking every cycle in the meantime cannot produce a different reading and has already cost 9 cycles of live-query overhead. New re-check trigger: **no earlier than 2026-11-09** (90 days post-`BLG-BE-91` ship, a realistic accrual window at this system's trade volume) **or** when a cheap milestone check (10 new `trade_plans` rows created with `position_id` populated post-2026-08-11) is hit, whichever comes first — PMO Lead to action per its existing gate-recheck ownership (`current_roadmap.md` SI-02 entry). This item remains Arc 5's flagship "tell me when I'm deviating from my own rules" feature (backend live since v4.6, zero UI) — once the gate clears this should be a near-immediate sprint-planning candidate, not re-litigated from scratch.

**Problem**
The behavioural drift detection backend service shipped in v4.6 and computes drift scores from `trade_history`/`trade_plans` window functions, but no frontend was ever built to surface it — there is no UI showing drift scores, trend, or explanation anywhere in the app. This is Arc 5's flagship "tell me when I'm deviating from my own rules" feature, and it is currently invisible to the user despite the backend existing and running.

**Scope**
- Drift score display card(s) in `Arc5ComplianceSection`, per the existing extension-point spec (BLG-FE-59)
- Historical trend view for drift score over time
- Plain-language explanatory copy for what a drift score means and what action it implies

**Acceptance Criteria**
- User can view current drift score(s) in the Arc 5 compliance UI
- User can see a historical trend of drift score over time
- Each score is accompanied by plain-language explanation of contributing factors
- Feature does not enter sprint planning until all 3 BLG-GOV-107 gate conditions are independently reconfirmed met: (1) ≥20 closed trades with **linked** trade_plans (`trade_plans.position_id` populated) — note this gate can only clear via new trade_plans created going forward, since BLG-BE-52 declined to backfill the 11 pre-existing unlinked rows; (2) `GET /analytics/behavioural-drift` p99 < 2s stable over a 7-day window; (3) drift scores show non-trivial variance across trades (not all 0 or 1.0)

---

### BLG-FEAT-76 — SI-05 Weekly Strategy Integrity Digest — Phase 2 (full digest)
**Priority:** P3 (Low)
**Type:** Product Feature / Backend + Frontend, gate-conditional
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Feature-gap review (current_roadmap.md Arc 5 status table cross-referenced with BLG-FE-69, BLG-FE-71, BLG-GOV-121 — prep-only, no primary Phase 2 item existed) — 2026-07-10
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** `BLG-FEAT-73` (SI-02 frontend) and `BLG-FEAT-75` (SI-04) shipped.
**Gate note:** formalised from the `Depends on` field on the day `BLG-FEAT-73` was parked (Product Owner, option (b), see that item); previous Provisional-Target "Unscheduled (gated)".
**Depends on:** BLG-FEAT-73 (SI-02 frontend) and BLG-FEAT-75 (SI-04) — hard-blocked on both shipping first; BLG-FE-69, BLG-FE-71, BLG-GOV-121 are prep items for this build

**Problem**
Only Phase 1 shipped (v5.0/v5.1) — a lightweight Telegram-only digest. The full-scope digest, incorporating SI-02 drift scores and SI-04 version comparison data, has prep items filed but no primary "build Phase 2" item ties them together, so this content will not exist even once its dependencies ship unless the digest itself is scoped and built.

**Scope**
- Extend the existing Telegram digest (or add an in-app channel, pending the Phase 2 channel decision referenced by BLG-FE-69/71) to include SI-02 drift score summaries and SI-04 version comparison highlights
- Sequenced explicitly last of the 5 items in this batch — must not enter sprint planning before SI-02 and SI-04 ship

**Acceptance Criteria**
- Weekly digest includes a drift score summary line
- Weekly digest includes a brief before/after comparison note when a strategy version change occurred in the reporting period
- Phase 2 channel decision (Telegram-only vs. added in-app view) resolved before frontend work begins

---

### BLG-TECH-21 — Migrate the frontend build toolchain off Create React App to Vite
**Priority:** P2 (Medium)
**Type:** Platform / Technical Debt
**Owner:** Head of Engineering
**Source:** GitHub issue #1885 rescan triage (`docs/security/npm_audit_rescan_triage_2026-10-06.md`); executes the plan scoped by BLG-TECH-11 (`docs/ops/cra_migration_scoping_2026-09-08.md`, v9.2) — 2026-10-06
**Effort:** M (2–3d per scoping document)
**Provisional-Target:** v10.0

**Problem**
Two consecutive npm-audit triages (2026-08-16, 2026-10-06) have been dominated by HIGH findings pinned by `react-scripts` v5 (`svgo`, `webpack-dev-server`, `webpack-dev-middleware`, `node-forge`), none fixable without a `react-scripts` major bump that does not exist — Create React App is unmaintained upstream. 17 advisory IDs are currently held as accept-risk with a 2027-02-16 review-by date; each monthly rescan adds more. BLG-TECH-11 scoped the migration but no item exists to execute it, so the accept-risk will otherwise be renewed indefinitely.

**Scope**
- Replace `react-scripts` with Vite per the scoping document (§3 target toolchain, §4 effort breakdown)
- Port `PUBLIC_URL`/asset-path handling to Vite `base` config for both deploy targets (GitHub Pages and Render) — highest-risk area, BLG-OPS-148 precedent
- Port `REACT_APP_*` env var handling and update the Playwright `webServer` build/serve command
- Schedule as a dedicated single-EPIC story, not folded into a mixed-scope sprint (scoping document §6)

**Acceptance Criteria**
- `react-scripts` removed from `package.json`; `npm ci`, build, and the full Playwright suite pass in CI
- Human staging run recorded for both GitHub Pages and Render deploys confirming assets load and routing works (date recorded in DoQ sign-off)
- Fresh `npm audit` shows the `react-scripts`-pinned HIGH/CRITICAL findings resolved; `docs/security/dependency_vuln_baseline.json` and the two accept-risk review records updated to close them out
- Ships before the 2027-02-16 accept-risk review-by date, or that review is performed on schedule if it slips

---

### BLG-TECH-25 — Upgrade the anthropic Python SDK from 0.105 to 2.x
**✅ COMPLETE — 2026-12-29 (ST-48, PR #2512, merge `af897206`): every AI feature returned generated content on staging. Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §anthropic — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The backend pins `anthropic==0.105.2`. The 0.x line no longer gets fixes and sends API version `2023-06-01`; 2.x sends `2026-10-21`. The assessment found nothing in the four AI services that breaks (no sampling parameters, dict-literal messages, `api_key` only), but 1.0 moved the SDK to `httpx2`, so two tests that build `RateLimitError` from `httpx` objects must change.

**Scope**
- Bump `anthropic` to the latest 2.x in `backend/requirements.txt`, and confirm it resolves on Python 3.11.0 (BLG-TECH-24)
- Port `tests/test_upstream_call_helper.py` and `tests/test_gemini_claude_retry_backoff.py` to build errors from `httpx2`
- Run one live call per AI feature on staging

**Acceptance Criteria**
- The backend installs and the full pytest suite passes on Python 3.11.0 with anthropic 2.x
- `utils/upstream_call.py` still retries on the four anthropic error types (tests)
- Each AI feature returns generated content on staging after the upgrade

---

### BLG-TECH-26 — Remove the unused SQLAlchemy dependency
**✅ COMPLETE — 2026-12-29 (ST-49, PR #2512, merge `af897206`): staging built and started without `sqlalchemy`, and all 4 smoke checks passed. Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §SQLAlchemy — 2026-10-27
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`backend/requirements.txt` pins `sqlalchemy==2.0.52`, but no file in `backend/`, `scripts/` or `tests/` imports it; all database access uses `psycopg2`. It was added in `3579d2ff` (2026-02-16) and never used. Upgrading it to 2.1 would be wasted work; it adds install time and audit surface.

**Scope**
- Delete the `sqlalchemy` line from `backend/requirements.txt`

**Acceptance Criteria**
- `grep -ri sqlalchemy backend scripts tests` finds no import
- The full pytest suite passes and the Render staging backend builds and starts without it

---

### BLG-TECH-27 — Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build
**✅ COMPLETE — 2026-12-29 (ST-50, PR #2512, merge `af897206`): the staging tax-year PDF check passed with a note (BLG-BE-254, not caused by the upgrade). Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §reportlab — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`reportlab==4.2.5` builds the tax-year PDF export (`services/reports_service.py::build_tax_year_pdf`). Releases 4.4.8 to 5.0.3 record several security fixes this pin misses. 5.0.4 starts changing the default base font, so the PDF can look different. No test builds a PDF today, so a break would only show in production.

**Scope**
- Add a pytest that builds a PDF from a fixed report and checks the bytes parse as a PDF with the expected page count
- Bump `reportlab` to the latest 5.x, confirming it resolves on Python 3.11.0 (BLG-TECH-24)
- Compare one exported tax-year PDF before and after

**Acceptance Criteria**
- The new PDF build test passes on 4.2.5 before the bump and on 5.x after it
- An exported tax-year PDF from staging is checked for layout and fonts after the upgrade, with the result recorded

---

### BLG-TECH-28 — Upgrade uvicorn from 0.24 to 0.54
**✅ COMPLETE — 2026-12-29 (ST-51, PR #2512, merge `af897206`): staging started, with the access log format unchanged. Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §uvicorn — 2026-10-27
**Effort:** XS (~0.25d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The backend server is pinned to `uvicorn[standard]==0.24.0`, 30 minor releases behind on a pre-1.0 package. The assessment found no breaking change for this app: the Render start command uses only `--host` and `--port`, there are no WebSocket routes, and the `uvicorn`, `uvicorn.error` and `uvicorn.access` logger names that `main.py` configures are unchanged.

**Scope**
- Bump `uvicorn[standard]` to the latest release, confirming it resolves on Python 3.11.0 (BLG-TECH-24)

**Acceptance Criteria**
- The full pytest suite passes
- The Render staging backend starts and its access log lines keep their current format

---

### BLG-TECH-29 — Upgrade framer-motion from 12 to 14 with a design check
**✅ COMPLETE — 2026-12-29 (ST-52, PR #2512, merge `af897206`): the user's staging design check of the animations passed. Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §framer-motion — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
28 files use `motion` and `AnimatePresence` from `framer-motion` 12. The 13.0 and 14.0 breaking changes do not affect this usage, but fixes between 12.43 and 14.7 change `AnimatePresence` exit ordering, first-render values and springs. That can change how an animation looks without failing any test.

**Scope**
- Bump `framer-motion` to the latest 14.x and update the lockfile
- Run the Playwright suite
- Head of UX & Design checks the animated surfaces (modals, panels, page transitions) on staging

**Acceptance Criteria**
- All Playwright shards pass in CI
- A recorded staging design check of the animated surfaces finds no unwanted change

---

### BLG-TECH-30 — Upgrade lucide-react from 0.563 to 1.x with a design check
**✅ COMPLETE — 2026-12-29 (ST-53, PR #2512, merge `af897206`): the user's staging design check of the icons passed. Results: `qa_evidence_EPIC-05.md`, cycle `2026-12-22__release-v9.21`.**
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §lucide-react — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
127 files import 105 icons from `lucide-react` 0.563. In 1.62.0 all 105 names are still exported (the 18 old names such as `AlertTriangle` and `Loader2` included), the `lucide-<name>` classes the Playwright specs select on remain, and `aria-hidden="true"` is now the default. What can change is icon artwork, which no test catches.

**Scope**
- Bump `lucide-react` to the latest 1.x and update the lockfile
- Run the Playwright suite
- Head of UX & Design checks the most-used icons on staging

**Acceptance Criteria**
- All Playwright shards pass in CI, including the four specs that select icons by class
- A recorded staging design check finds no unwanted icon change

---

### BLG-TECH-31 — Replace moment with date-fns on System Status and remove moment
**Priority:** P3 (Low)
**Type:** Tech Debt / Dependencies
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-34 (BLG-TECH-23), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/security/dependency_major_upgrade_assessment_2026-10-27.md` §moment — 2026-10-27
**Effort:** XS (~0.25d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`moment` is deprecated and is used in two places only, both in `src/pages/SystemStatus.js` (`format('HH:mm, D MMM YYYY')` and `fromNow()`). `date-fns` 4.4.0 is already a dependency used in 19 files. GHSA-4p3w-j4w9-5jqw (moment below 2.31.0, server-side only) does not affect this browser use, and the lockfile already has 2.31.0.

**Scope**
- Replace the two calls with `format(date, 'HH:mm, d MMM yyyy')` and `formatDistanceToNow(date, { addSuffix: true })`
- Remove `moment` from `package.json` and the lockfile

**Acceptance Criteria**
- `moment` no longer appears in `src/` or `package.json`
- A Playwright test checks the "As of" time format and the health-check relative time on System Status, and passes in CI

---

### BLG-TECH-32 — Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed
**Priority:** P3 (Low)
**Type:** Tech Debt / Observability
**Owner:** Head of Engineering; FinOps & Resource Architect
**Source:** PR #2075 review (EPIC-05, cycle `2026-10-16__release-v9.13`, ST-29/ST-31) — 2026-10-28
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Since v9.13 every Alpaca bar call writes two `api_call_log` rows: `service = 'alpaca'` from `alpaca_service._log_alpaca_call()` (one database connection per call, `external_api_dependency_register.md` SFM-01) and `service = 'alpaca_data'` from the transport-level attribution (`utils/api_attribution.py`, batched). The reports keep them apart by service name, but the table grows twice as fast for Alpaca and any total over `api_call_log` double-counts.

**Scope**
- Point `GET /ops/alpaca-call-report` at the attributed rows (`alpaca_data`), keeping its response shape
- Remove `_log_alpaca_call()` and its call sites
- Update `ops_endpoints.md` and `api_changelog.md`; note the cut-over date so earlier `alpaca` rows stay readable

**Acceptance Criteria**
- One Alpaca bar call writes exactly one `api_call_log` row (test)
- `GET /ops/alpaca-call-report` returns the same fields, counted from `alpaca_data` (test)

---

### BLG-TECH-33 — Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin
**Priority:** P3 (Low)
**Type:** Platform / Tooling
**Owner:** Head of Engineering
**Source:** Sprint execution `2026-10-29__release-v9.14`, ST-01 (BLG-OPS-193), EPIC-01 — 2026-10-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`eslint.config.mjs` (ESLint 9 flat config, the lint path for files Claude writes) imports `eslint-plugin-react-hooks`. Before ST-01 there was no top-level install, so the flat config could not load at all. ST-01's lockfile fix hoists `eslint-config-react-app`'s dependency `eslint-plugin-react-hooks@4.6.2`, which is not ESLint-9 compatible: `npx eslint src/pages/TradePlan.js` fails with `TypeError: context.getSource is not a function` in `react-hooks/exhaustive-deps`. No CI workflow runs the flat config, so nothing fails, but the lint path is broken.

**Scope**
- Add an ESLint-9-compatible `eslint-plugin-react-hooks` (v5 or later) as an explicit devDependency, and check `react-scripts`' build still resolves its own v4 through `eslint-config-react-app`
- Or remove the react-hooks rules from the flat config, with Product Owner sign-off (protected file)

**Acceptance Criteria**
- `npx eslint src/pages/TradePlan.js` runs without a crash
- `CI=false npm run build` (the Frontend Production Build workflow) still passes

---

## 3. Frontend & UX Backlog

---

### BLG-FE-43 — SI-05 Weekly Digest frontend component spec
**Priority:** P1 (High) — escalated from P2, 2026-07-27, session product review (see note below)
> ⚠️ **Priority escalation (2026-07-27):** Raised P2→P1 during a session backlog review as the highest-priority Frontend/UX item. Note this item is a component spec (pre-work), not a shippable feature — its own gate criteria (SI-05 sprint planning imminent) still govern entry.
**Type:** Frontend / Spec
**Owner:** Frontend Specs & UX Documentation Owner; Base44 Frontend
**Source:** IDEA-base44-frontend-20260522-01 — Promoted-Backlog cycle 2026-05-22__scheduled (DL-033)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-05 (Weekly Strategy Integrity Digest) sprint planning imminent.

**Problem**
SI-05 will deliver the Weekly Strategy Integrity Digest via Telegram notification and potentially an in-app view. No frontend component spec or UX spec exists for the digest display. Authoring this spec before sprint planning ensures frontend scope is clearly defined and sized — preventing mid-sprint ambiguity on rendering requirements.

**Scope**
- UX spec: digest layout, content sections (drift signal, red flag summary, compliance score trend), notification vs in-app view decision
- Component requirements document: data inputs, update frequency, display states (no data, loading, populated)
- Review against Telegram notification format constraints (v2.4 weekly digest pattern)

**Acceptance Criteria**
- Frontend component spec and UX spec produced and filed
- Component requirements document covers all SI-05 data inputs
- Spec reviewed by Product Owner and Head of UX & Design before sprint planning
- Gate condition verified before sprint planning

---

### BLG-FE-45 — Arc5ComplianceSection layout expandability review
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / UX
**Owner:** Base44 Frontend; Head of UX & Design
**Source:** IDEA-base44-frontend-20260525-01 — Promoted-Backlog cycle 2026-05-25__scheduled (DL-034)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** v4.1 sprint planning complete — layout expandability review requires knowing which Arc 6 compliance data points will be added to the PerformanceAnalytics page.

**Problem**
Arc5ComplianceSection.js (shipped v4.0) displays 5 compliance metrics. Arc 6 will add performance science metrics to the same analytics surface. Without an expandability review, the component layout may require significant rework when additional data sections are added. A pre-sprint review ensures the component is structurally extensible.

**Scope**
- Review Arc5ComplianceSection layout for extensibility: grid, card count, responsive breakpoints
- Identify layout constraints that would prevent additional section additions
- Produce short design note with recommendations (retain, refactor, or modularise)

**Acceptance Criteria**
- Design note produced and reviewed by Product Owner
- Gate condition verified before sprint planning

---

### BLG-FE-54 — Arc 5 unified pre-entry gateway
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / UX Exploration
**Owner:** Frontend Specs & UX Documentation Owner; Head of UX & Design
**Source:** IDEA-frontend-ux-20260522-01 — Promoted-Backlog cycle 2026-05-27__scheduled (DL-035, 3-cycle cap)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** Arc 5 fully complete (SI-02, SI-04, SI-05 all shipped).

**Problem**
SI-01 (pre-entry validation panel) and PT-05 (entry checklist) are separate views requiring multi-view navigation before trade finalisation. A unified pre-entry gateway combining all required checks into a single screen could reduce friction and navigation complexity. Gate ensures design is informed by the complete Arc 5 feature set.

**Scope**
- Explore combining SI-01 and PT-05 into a single pre-entry gateway screen
- Map decision points and information needs for the combined flow
- Propose structural changes; not a committed sprint item until gate clears

**Acceptance Criteria**
- UX exploration document produced
- Combined flow mapped with clear decision points
- Gate condition (Arc 5 fully complete) verified before commencing

---

### BLG-FE-58 — Pre-entry panel: check grouping for Arc 5 expansion
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / UX Improvement
**Owner:** Head of UX & Design; Frontend Specs & UX Documentation Owner
**Source:** docs/product/ux/pre_entry_panel_ux_assessment.md — candidate P4 — cycle 2026-05-31__release-v4.7 (ST-09)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 or SI-04 sprint planning initiated (Arc 5 expansion imminent).

**Problem**
PreEntryValidationPanel currently displays 5 checks in a flat list. As SI-02 drift detection and SI-04 strategy version comparison add compliance context to the pre-entry flow, check count may grow to 8–10+ items. A flat list at that scale is dense and unscannable.

**Scope**
- Group checks into labelled sections: "Compliance" (Arc 5 checks), "Risk" (cash, sizing), "Technical" (regime, earnings)
- Section headers use small separator labels; no collapsible sub-groups required
- Prepare component structure for Arc 5 check additions before SI-02/SI-04 ship

**Acceptance Criteria**
- Checks grouped into at minimum 2 sections (Compliance and Risk/Technical)
- Grouping does not break existing override acknowledgement behaviour
- Gate condition (SI-02 or SI-04 sprint planning) verified before commencing

---

### BLG-FE-59 — Arc5ComplianceSection extension spec for SI-02/SI-04
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / Spec
**Owner:** Frontend Specs & UX Documentation Owner; Base44 Frontend
**Source:** IDEA-frontend-ux-20260527-02 — Promoted-Backlog cycle 2026-06-02__scheduled (DL-037; terminal Parked-cycle-2 disposition)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 frontend + SI-04 sprint planning imminent (both Arc 5 features approaching their sprint entry).

**Problem**
Arc5ComplianceSection.js (shipped v4.0) displays 5 compliance metrics. SI-02 drift detection frontend and SI-04 strategy version comparison will each add new display cards to this section. Without extension point specifications defined in advance, each addition will require layout redesign rather than slotting into a prepared contract. Pre-specifying card layout contracts prevents rework.

**Scope**
- Update BLG-FE-48 spec (if exists) or author new: extension point specifications for SI-02 drift score card and SI-04 version comparison card
- Define card layout contract: minimum data fields, display states (loading, populated, gate-not-met), responsive breakpoints
- Ensure additions require no Arc5ComplianceSection.js layout redesign

**Acceptance Criteria**
- Extension spec document produced covering SI-02 and SI-04 card requirements
- Card layout contract defines all required display states
- Gate conditions (both SI-02 frontend + SI-04 sprint planning imminent) verified before commencing

---

### BLG-FE-62 — Pre-entry panel combined component specification (BLG-FE-56/57/58)
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / Spec
**Owner:** Frontend Specs & UX Documentation Owner; Base44 Frontend Prompt Owner
**Source:** IDEA-base44-frontend-20260601-02 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038; gate cleared: BLG-GOV-87 shipped v5.0)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** BLG-FE-56/57/58 sprint planning imminent; SI-02 frontend activation triggered (20+ closed trades confirmed). BLG-GOV-87 re-entry criteria shipped v5.0 — functional activation gate still pending.

**Problem**
BLG-FE-56 (warn/fail override separation), BLG-FE-57 (count badge when collapsed), and BLG-FE-58 (check grouping for Arc 5) are three interdependent PreEntryValidationPanel improvements. Specifying them individually risks fragmented UX implementation. A combined specification aligns all three changes before sprint planning seals.

**Scope**
- Combined component spec covering all three BLG-FE-56/57/58 improvements as a coherent design
- Map interaction dependencies (e.g., grouping in BLG-FE-58 affects badge count in BLG-FE-57)
- Input to sprint planning when gate triggers; replaces need for three separate spec documents

**Acceptance Criteria**
- Combined component spec produced and reviewed by Head of UX & Design
- All three BLG-FE-56/57/58 scopes covered in a single document
- Gate condition verified before sprint planning

---

### BLG-FE-63 — Arc 5 completion visual consistency pre-review
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / UX Design
**Owner:** Head of UX & Design; Frontend Specs & UX Documentation Owner
**Source:** IDEA-head-of-ux-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038; gate cleared: BLG-GOV-88 shipped v5.0)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-04 sprint planning imminent. BLG-GOV-88 binding conditions shipped v5.0; SI-04 is in Later horizon — gate triggers when SI-04 enters sprint planning.

**Problem**
SI-04 (strategy version comparison) and SI-05 (weekly digest display) will introduce new panels to the Arc 5 UI surface. No review of the existing Arc 5 design vocabulary (Pre-Entry panel, Red Flag Journal, Arc5ComplianceSection) has been done to ensure consistency before these additions begin. A pre-review before SI-04 implementation prevents retroactive consistency fixes.

**Scope**
- Review existing Arc 5 panel design patterns (colour, typography, layout, empty states)
- Identify consistency vocabulary: what patterns to carry forward to SI-04/SI-05 panels
- Produce short design vocabulary note; no implementation required

**Acceptance Criteria**
- Design vocabulary note produced covering existing Arc 5 panels
- Consistency patterns identified; input to SI-04/SI-05 sprint planning
- Gate condition verified before sprint planning

---

### BLG-FE-66 — RFJ date-range filter (date-to field)
**Priority:** P3 (Low)
**Type:** Frontend / UX Refinement
**Owner:** Head of UX & Design; Base44 Frontend Prompt Owner
**Source:** ST-07 RFJ visual design review — filed 2026-06-22 (cycle 2026-06-19__release-v6.0)
**Effort:** XS
**Provisional-Target:** Unscheduled
**Gate criteria:** Event volume makes date-from-only filtering insufficient for review workflows.

**Problem**
The Red Flag Journal filter panel supports a "From date" input only. A growing journal has no upper date bound — a user reviewing "last month's" events cannot scope the view to a period. At current low event volume this is acceptable, but will become limiting as the journal grows.

**Scope**
- Add a "To date" input to the RFJ filter panel
- Update `GET /portfolio/red-flag-journal` to accept an optional `until` parameter
- Convert current date-from-only filter to a date range (from + to)

**Acceptance Criteria**
- "To date" filter input present in filter panel
- Results are scoped to [date-from, date-to] when both are set
- "Clear filters" clears both date inputs
- Existing "From date" behaviour unchanged when "To date" is not set

---

### BLG-FE-68 — Arc 5 compliance score sparkline trend chart (gate-conditional)
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / Analytics Display
**Owner:** Metrics Definitions & Analytics Owner; Base44 Frontend Prompt Owner
**Source:** IDEA-metrics-analytics-20260607-02 — Promoted-Backlog rebalance 2026-06-09__scheduled (DL-041)
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** BLG-FE-45 (Arc5ComplianceSection layout expandability review) complete

**Problem**
The Arc 5 compliance score is displayed as a single value on the compliance section. A sparkline trend chart showing the score's trajectory over recent weeks would help identify improving or degrading compliance at a glance. The gate is BLG-FE-45 — adding widgets to Arc5ComplianceSection before the layout expandability review is premature.

**Scope**
- Add sparkline trend chart to Arc5ComplianceSection (or equivalent compliance view)
- Data source: existing compliance score history endpoint or new rolling-window endpoint
- Chart shows last 8–12 weeks of compliance scores
- BLG-FE-45 must be complete before this enters sprint planning

**Acceptance Criteria**
- Sparkline chart renders in compliance section
- Data sourced from a defined endpoint (not mocked)
- Gate condition (BLG-FE-45) verified before sprint planning
- Playwright: chart renders with data; empty state handled

---

### BLG-FE-69 — SI-05 in-app digest panel — read-only last-sent view (gate-conditional)
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / Notification Display
**Owner:** Base44 Frontend Prompt Owner; Frontend Specs & UX Documentation Owner
**Source:** IDEA-base44-frontend-20260607-01 — Promoted-Backlog rebalance 2026-06-09__scheduled (DL-041)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Phase 2 channel decision (BLG-GOV-92 SI-05 Phase 2 activation criteria) — if Telegram remains the sole channel, this item is not required

**Problem**
SI-05 weekly digest is delivered via Telegram (v5.1). Users who miss a Telegram message have no way to retrieve the last digest content from within the app. An in-app read-only panel showing the last-sent digest content would provide a fallback reference point. However, this is premature until the Phase 2 channel decision confirms an in-app component is warranted.

**Scope**
- Read-only digest panel in Settings or a new SI-05 section
- Shows last digest sent: date, content summary, link counts
- No composition or editing — display only
- Phase 2 channel decision must be made before sprint planning

**Acceptance Criteria**
- Panel renders last-sent digest content
- Date and delivery status visible
- Gate condition (BLG-GOV-92 Phase 2 decision) verified before sprint planning

---

### BLG-FE-70 — Compliance score trend widget on dashboard homepage (gate-conditional)
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend / Dashboard
**Owner:** Base44 Frontend Prompt Owner; Head of UX & Design
**Source:** IDEA-base44-frontend-20260607-02 — Promoted-Backlog rebalance 2026-06-09__scheduled (DL-041)
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** BLG-FE-45 (Arc5ComplianceSection layout expandability review) complete

**Problem**
Dashboard homepage shows key portfolio metrics but not the Arc 5 compliance score trend. A small trend widget on the homepage would surface compliance trajectory without requiring navigation to the full compliance section. Gate is BLG-FE-45 — homepage widget additions should follow the expandability assessment.

**Scope**
- Small compliance score trend widget on dashboard homepage
- Shows current score + trend arrow (up/down/flat vs prior week)
- Links to full Arc5ComplianceSection
- BLG-FE-45 must be complete before this enters sprint planning

**Acceptance Criteria**
- Widget renders on dashboard with current score and trend indicator
- Links correctly to full compliance section
- Gate condition (BLG-FE-45) verified before sprint planning

---

### BLG-FE-71 — SI-05 in-app digest UX spec — Phase 2 potential (gate-conditional)
**Priority:** P1 (High) — escalated from P3, 2026-07-28, session product review (see note below)
**Type:** Frontend Spec / UX
**Owner:** Frontend Specs & UX Documentation Owner; Head of UX & Design
**Source:** IDEA-frontend-ux-20260607-02 — Promoted-Backlog rebalance 2026-06-09__scheduled (DL-041)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Phase 2 channel decision (BLG-GOV-92) — if in-app delivery is confirmed for Phase 2, this spec should precede implementation

**Problem**
If SI-05 Phase 2 includes an in-app delivery channel, a UX spec will be required before frontend implementation begins. Authoring the spec before the Phase 2 channel decision is premature — the spec scope depends entirely on which channel(s) Phase 2 targets.

**Scope**
- Interaction pattern for SI-05 digest delivery in-app (read, dismiss, archive)
- Visual design: notification panel, badge indicators, read/unread states
- Produced only if Phase 2 channel decision confirms in-app component
- Must be completed before BLG-FE-69 sprint planning

**Acceptance Criteria**
- UX spec produced covering interaction patterns and visual design
- Reviewed by Head of UX & Design and Frontend Specs & UX Documentation Owner
- Gate condition (BLG-GOV-92) verified before authoring

---

### BLG-FE-83 — Frontend bundle size optimization assessment
**Priority:** P3 (Low)
**Type:** Frontend / Performance
**Owner:** Head of Engineering
**Source:** IDEA-head-of-engineering-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** A user-reported performance issue OR profiling data indicates bundle-size impact.

**Problem**
No formal assessment of current React bundle size or heavy dependencies has been performed. No user-reported issue currently motivates this — the gate exists specifically to avoid speculative optimisation work.

**Scope**
- Bundle analysis (e.g. source-map-explorer or equivalent) to identify heaviest dependencies
- Recommendations report; no implementation required at this stage

**Acceptance Criteria**
- Bundle analysis report produced
- Gate condition (reported issue or profiling signal) verified before commencing

---

### BLG-BE-14 — Trade plan schema versioning
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Backend Engineering; Head of Specs Team
**Source:** IDEA-backend-20260421-02 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** ≥ 3 new fields added to trade plan schema after v3.4 baseline (indicating schema churn warrants versioning overhead).

**Problem**
Trade plan schema has grown incrementally. If the schema continues to change at pace (new fields, deprecated fields), reading old plans stored under prior schema versions becomes an issue. Schema versioning adds a `schema_version` field to each trade plan record, enabling readers to apply the correct transformation for older records. Gate ensures the overhead is warranted before introducing this complexity.

**Scope**
- Add `schema_version` field to trade plan records (default: current version)
- Transformation layer: when reading plans, apply version-appropriate defaults for missing fields
- Migration: backfill existing plans with baseline schema_version

**Acceptance Criteria**
- `schema_version` field present on all trade plan records
- Read path applies correct field defaults for legacy records
- Gate condition (≥3 new fields post v3.4) verified by Product Owner before sprint planning

---

### BLG-BE-21 — Arc 5 analytics endpoint versioning strategy
**Priority:** P3 (Low)
**Type:** Backend / API Design
**Owner:** Head of Backend Engineering; API Contracts Documentation Owner
**Source:** IDEA-backend-engineering-20260525-02 — Promoted-Backlog cycle 2026-05-25__scheduled (DL-034)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** Arc 6 planning trigger — analytics endpoint versioning strategy needed when Arc 6 analytics endpoints are being designed alongside existing Arc 5 endpoints.

**Problem**
GET /analytics/arc5-compliance (shipped v4.0) and future Arc 6 analytics endpoints will coexist on the same service. Without an explicit versioning and naming convention, Arc 6 additions may collide with or shadow Arc 5 endpoints. A versioning strategy (path prefix, query param, or response envelope version) must be decided before Arc 6 sprint planning.

**Scope**
- Define endpoint versioning convention for analytics namespace
- Assess whether current /analytics/ prefix is extensible or requires refactoring
- Input to Arc 6 analytics endpoint design

**Acceptance Criteria**
- Versioning strategy documented in API design notes or openapi.yaml preamble
- Reviewed by API Contracts Documentation Owner and Head of Specs Team
- Gate condition (Arc 6 planning trigger) verified before commencing

---

### BLG-BE-27 — SI-02 drift service query performance baseline
**Priority:** P2 (Medium)
**Type:** Backend Engineering / Performance
**Owner:** Backend Engineering Patterns Owner; Head of Engineering
**Source:** IDEA-backend-engineering-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 frontend sprint planning triggered; 20+ closed trades confirmed (BLG-GOV-87 re-entry criteria shipped v5.0 — functional activation still pending trade count gate).

**Problem**
The SI-02 drift service (shipped v4.6) uses window functions over trade_history and trade_plans. With only 6 closed trades, current query volume is too low to surface meaningful index gaps. A performance baseline at activation volume (20+ trades) establishes the query cost before concurrent frontend load is introduced.

**Scope**
- Run drift score queries against staging at 20+ trade volume
- Record p50/p95 query latency per metric (early_entry_rate, momentum_override_rate, losing_streak_sizing, regime_deviation_rate)
- Identify indexes required to maintain sub-200ms response at projected load

**Acceptance Criteria**
- Performance baseline document produced for all 4 drift metric queries
- Indexes identified and filed as implementation items if needed
- Gate condition verified before sprint planning

---

### BLG-BE-28 — Arc 4 PO-03 behavioral pattern storage pre-design
**Priority:** P3 (Low)
**Type:** Backend Engineering / Data Model
**Owner:** Backend Engineering Patterns Owner; Data Model, Domain & Schema Owner
**Source:** IDEA-backend-engineering-20260601-02 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** PO-02 gate met (6+ months AI journal entries ~Oct 2026) + Arc 4 sprint planning triggered.

**Problem**
PO-03 (Behavioural Error Taxonomy) requires a new classification table and error_type enum. Pre-designing the schema before Arc 4 sprint planning prevents same-sprint data model debt (pattern observed in v3.3 IT-01/02/03 backend split).

**Scope**
- Define error_type enum values (entry_too_early, sized_incorrectly, ignored_regime, held_too_long, etc.)
- Define behavioral_errors table schema (id, trade_id, journal_entry_id, error_type, notes, detected_at)
- Pre-design migration strategy; no implementation until Arc 4 sprint

**Acceptance Criteria**
- Schema pre-design document produced
- error_type enum values defined and reviewed by Metrics Definitions & Analytics Owner
- Gate condition verified before sprint planning

---

### BLG-BE-29 — Database index review for SI-02 drift queries
**Priority:** P2 (Medium)
**Type:** Backend Engineering / Performance
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** IDEA-head-of-engineering-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 frontend sprint planning triggered; 20+ closed trades confirmed. To be completed alongside or immediately after BLG-BE-27.

**Problem**
SI-02 drift service queries trade_plans and trade_history with window functions and date-range filters. Appropriate indexes must be confirmed before frontend activation adds concurrent load. BLG-BE-27 establishes the baseline; this item implements any gaps found.

**Scope**
- Review current indexes on trade_plans (signal_id, entry_date, exit_date) and trade_history (trade_id, close_date)
- Add indexes identified as missing from BLG-BE-27 performance baseline
- Verify drift score queries benefit from new indexes via EXPLAIN ANALYZE

**Acceptance Criteria**
- Index gaps identified and addressed
- EXPLAIN ANALYZE output confirms index usage for all drift metric queries
- Gate condition verified before sprint planning

---

### BLG-BE-31 — Arc 4 PO-04 reflection-outcome correlation data prerequisites
**Priority:** P3 (Low)
**Type:** Backend Engineering / Data Model
**Owner:** Data Model, Domain & Schema Owner; Backend Engineering Patterns Owner
**Source:** IDEA-data-model-20260601-02 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** PO-02 gate met + Arc 4 sprint planning triggered (~Oct-Dec 2026).

**Problem**
PO-04 (Reflection ↔ Outcome Correlation) requires journal entries with quantified reflection depth scores linked to trade outcomes. Neither reflection depth scoring nor the linkage from journal_entries to trade outcomes is currently captured. A data prerequisites assessment determines whether new fields are needed before Arc 4 sprint planning.

**Scope**
- Assess current journal_entries and trade_history data models for PO-04 readiness
- Identify new fields required: reflection_depth_score, journal_entry_id on trade_history, etc.
- Document prerequisites; no implementation until Arc 4 sprint

**Acceptance Criteria**
- Data prerequisites assessment document produced
- New fields required for PO-04 identified and estimated
- Gate condition verified before sprint planning

---

### BLG-QA-42 — SI-02 E2E Playwright test strategy and scaffold (consolidated)
**Priority:** P2 (Medium)
**Type:** QA / Test Coverage
**Owner:** Director of Quality; QA Lead
**Source:** IDEA-director-of-quality-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038); consolidates BLG-QA-55 — a readiness-assessment follow-up on this item's own scaffold, gated on the same 20+ closed-trades condition — merged 2026-07-28, session duplicate-consolidation cleanup
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 frontend sprint planning triggered; 20+ closed trades confirmed. BLG-QA-37 (Playwright mock strategy for drift features, shipped v4.2) defines the approach — this item implements it.

**Problem**
SI-02 drift service (35 unit tests, shipped v4.6) has no E2E Playwright coverage. When the frontend ships (~2027-Q1), test coverage must be ready immediately. Pre-building the scaffold 1–2 cycles before activation avoids rushed test creation under sprint pressure.

**Scope**
- Define E2E test strategy for GET /analytics/behavioural-drift (per BLG-QA-37 Playwright mock strategy)
- Scaffold Playwright test file with scenarios: drift scores render, gate-not-met state, all 4 metric cards display
- Confirm mock data approach (per BLG-QA-37 mock strategy)
- Once the 20+ closed-trades gate clears and SI-02 frontend enters sprint planning: re-review this scaffold against the final drift service implementation (which may have evolved since authoring) and confirm the mock strategy is still valid before sprint entry

**Acceptance Criteria**
- E2E test strategy document produced
- Playwright test scaffold created and passing against mock data
- All 4 drift metric display scenarios covered
- Gate condition verified before sprint planning
- Pre-sprint-entry readiness confirmation recorded: "proceed with scaffold as-is" or a revision document produced, with Director of Quality sign-off

---

### BLG-QA-44 — SI-04 test planning requirements definition
**Priority:** P2 (Medium)
**Type:** QA / Test Planning
**Owner:** QA Lead; Director of Quality
**Source:** IDEA-qa-lead-20260601-02 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038; gate cleared: BLG-GOV-88 shipped v5.0)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-04 sprint planning imminent. BLG-GOV-88 binding conditions shipped v5.0 — functional activation gate is SI-04 entering sprint planning (Later horizon).

**Problem**
SI-04 (strategy version comparison) requires test coverage across: unit tests (version comparison logic), integration tests (trade_plans version linkage), and Playwright (version diff display). Defining test requirements before sprint planning ensures test scope is clear and prevents test debt analogous to BLG-QA-24 (Yahoo Finance backoff).

**Scope**
- Define unit test requirements: version comparison logic, version not found case
- Define integration test requirements: trade_plans version linkage correctness
- Define Playwright scenario requirements: version diff display, empty state, gate-not-met
- Estimate test effort; input to sprint sizing

**Acceptance Criteria**
- Test requirements document produced covering all three test tiers
- Playwright scenario outlines defined
- Gate condition verified before sprint planning

---

### BLG-BE-42 — Backend request tracing
**Priority:** P3 (Low)
**Type:** Backend Engineering / Observability
**Owner:** Backend Engineering Patterns Owner
**Source:** IDEA-backend-engineering-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** A demonstrated multi-service call failure requiring cross-service tracing to diagnose.

**Problem**
No per-request trace ID propagation exists across routers/services. No incident has yet demonstrated a need for this level of observability — the gate exists to avoid speculative infrastructure investment.

**Scope**
- Trace ID generation at request entry; propagation through service-layer calls
- Surfaced in structured logs

**Acceptance Criteria**
- Trace ID present in logs across a multi-service call path
- Gate condition (demonstrated failure requiring tracing) verified before commencing

---

### BLG-BE-66 — Index review pass for trade_plan queries as row count grows
**Priority:** P3 (Low) | **Type:** Backend / Data Model | **Owner:** Data Model & Domain Schema Owner | **Source:** IDEA-data-model-20260717-01 | **Effort:** S | **Provisional-Target:** TBD
**Problem:** `trade_plans` row count is currently small (11 rows per live check 2026-07-17) so no index pressure exists yet, but several endpoints join or filter on `position_id`/`ticker`/`status` without a confirmed index review.
**Scope:** A lightweight index audit against current query patterns, to be actioned proactively rather than reactively once row count grows materially.
**Acceptance Criteria:** Audit completed; any missing indexes identified (implementation deferred if no current performance impact, per gate below).
**Gate criteria:** Revisit when `trade_plans` row count exceeds ~500 or any query is observed exceeding baseline latency — not urgent at current scale.

---

### BLG-OPS-24 — Research endpoint performance benchmark
**Priority:** P3 (Low)
**Type:** Operations / Performance Baseline
**Owner:** Infrastructure & Operations Owner
**Source:** IDEA-ops-20260421-08 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** BLG-OPS-13 (performance baseline) complete AND research endpoint shows regression risk (p95 latency trending up over 30d).

**Problem**
BLG-OPS-13 adds research endpoints to the API performance baseline, but ongoing p95 trending is not monitored. If the research endpoint p95 latency trends upward over 30 days (indicating regression from data volume growth or upstream API changes), a targeted benchmark re-run and root cause investigation is warranted.

**Scope**
- Monthly p95 latency tracking for research endpoint
- Trend report: 30d rolling p95 chart
- Root cause investigation trigger at >1.5× baseline

**Acceptance Criteria**
- Monthly p95 tracking implemented
- Trend report computable
- Gate condition (BLG-OPS-13 + regression trend) verified before sprint planning

---

### BLG-SPEC-35 — PO-02 §13 boundary review for AI cross-journal analysis
**Priority:** P1 (High)
**Type:** Governance / §13 Compliance
**Owner:** Strategy Rules & System Intent Owner
**Source:** IDEA-strategy-owner-20260522-02 — Promoted-Backlog cycle 2026-05-22__scheduled (DL-033)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** PO-02 (Journal Pattern Recognition) sprint planning imminent.

**Problem**
PO-02 (Journal Pattern Recognition) will use AI to analyse cross-journal entries for recurring themes, emotional patterns, and setup types. This is an AI-assisted analysis of trading behaviour — the §13 boundary review must confirm this constitutes display/insight only and does not constitute signal generation or automated advisory. §13 PASS is required before PO-02 sprint planning seals.

**Scope**
- Run §13 checklist against PO-02 story set before sprint planning seals
- Confirm AI analysis output is: display-only, human-reviewed, no automated position recommendations
- Document binding conditions (if any) analogous to IT-06 §13 PASS conditions
- Sign-off recorded in sprint planning artefact

**Acceptance Criteria**
- §13 review completed; PASS or FAIL determination documented
- Binding conditions (if any) recorded
- Gate condition verified before PO-02 sprint planning seals

---

### BLG-SPEC-36 — PO-02 AI output audit schema
**Priority:** P2 (Medium)
**Type:** Spec / Governance
**Owner:** AI Compliance & Governance Officer; Head of Specs Team
**Source:** IDEA-ai-compliance-20260522-01 — Promoted-Backlog cycle 2026-05-22__scheduled (DL-033)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** PO-02 (Journal Pattern Recognition) sprint planning imminent.

**Problem**
PO-02 will generate AI output (pattern summaries, theme classifications) using an LLM. Governance policy requires AI-generated content to be traceable to model version, prompt version, and input at time of generation. Designing the audit log schema before sprint planning ensures it is built in from day 1, avoiding retroactive compliance debt.

**Scope**
- Design audit log schema: pattern_id, model_version, prompt_version, journal_ids_included, output_hash, generated_at
- Storage mechanism: append-only table or structured log file
- Retention policy: minimum 90 days
- Schema reviewed by AI Compliance & Governance Officer and Head of Specs Team

**Acceptance Criteria**
- Audit log schema designed and documented
- Storage mechanism defined
- Retention policy specified
- Gate condition verified before sprint planning

---

### BLG-SPEC-44 — SI-02 drift threshold calibration specification
**Priority:** P2 (Medium)
**Type:** Specification / Metrics Definition
**Owner:** Metrics Definitions & Analytics Owner; Head of Specs Team
**Source:** IDEA-metrics-analytics-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038; gate cleared: BLG-GOV-87 shipped v5.0)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-02 frontend sprint planning triggered; 20+ closed trades confirmed. BLG-GOV-87 re-entry criteria document shipped v5.0 — functional activation gate still pending.

**Problem**
SI-02 backend (shipped v4.6) defines 4 drift metrics (early_entry_rate, momentum_override_rate, losing_streak_sizing, regime_deviation_rate) but does not specify meaningful alert thresholds. Without calibrated thresholds, the frontend display may surface false positives (alert fatigue) or miss genuine drift. Thresholds should be defined before frontend activation.

**Scope**
- Define alert thresholds for each of the 4 drift metrics (e.g., early_entry_rate > 40% = amber, > 60% = red)
- Provide rationale for each threshold (e.g., based on your own historical compliance data, statistical percentiles)
- Define score interpretation guidance for the user-facing display
- Add threshold definitions to metrics_definitions.md (per §12 of that document)

**Acceptance Criteria**
- Threshold calibration specification document produced
- All 4 drift metrics have defined alert levels with rationale
- metrics_definitions.md updated with drift threshold definitions
- Gate condition verified before sprint planning

---

### BLG-SPEC-46 — Arc 4 API contract pre-planning surface area
**Priority:** P3 (Low)
**Type:** Specification / API Contracts
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Source:** IDEA-api-contracts-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** BLG-SPEC-35 (PO-02 §13 boundary review) complete. Arc 4 API contract surface area is premature before §13 determines whether PO-02/PO-03 constitute "adaptive logic" or "structured pattern extraction."

**Problem**
PO-02 (journal pattern recognition) and PO-03 (behavioural error taxonomy) will each require new API endpoints. Pre-defining the endpoint surface area (GET /analytics/journal-patterns, classification endpoints) before Arc 4 sprint prevents same-sprint API spec debt analogous to the Arc 5 retroactive contracts filed in v4.1/v4.2.

**Scope**
- Define candidate endpoint names and response shapes for PO-02 and PO-03
- Produce lightweight endpoint surface area document (not full contracts — just paths, methods, response envelopes)
- Input to Arc 4 release planning; pre-authorise contract authoring for named endpoints

**Acceptance Criteria**
- Endpoint surface area document produced for PO-02 and PO-03 APIs
- Reviewed by API Contracts & Documentation Owner and Head of Specs Team
- Gate condition (BLG-SPEC-35 complete) verified before commencing

---

### BLG-SPEC-55 — Arc 4 API contract pre-planning surface area advancement check (gate-conditional)
**Priority:** P3 (Low)
**Type:** Specification / API Contracts
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Source:** IDEA-api-contracts-20260607-02 — Promoted-Backlog rebalance 2026-06-09__scheduled (DL-041)
**Effort:** S (~0.5–1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** PO-02 (Journal Pattern Recognition) sprint planning confirmed imminent — when PO confirms ≥6 months AI-summarised journal entries gate is cleared and PO-02 is entering sprint planning

**Problem**
BLG-SPEC-46 (Arc 4 API surface area) is a gate-conditional spec planning item that was parked until PO-02 sprint planning is imminent (~Oct 2026). When that gate clears, an advancement check should confirm BLG-SPEC-46's scope still reflects the final Arc 4 API surface — the surface may have evolved since BLG-SPEC-46 was authored. This item tracks that confirmation step.

**Scope**
- Review BLG-SPEC-46 against current api_contracts/ documents and openapi.yaml
- Confirm Arc 4 API surface is still accurately captured or produce a revision scope
- Produce brief readiness note: "BLG-SPEC-46 proceed as-is" or list required updates
- Gate: PO-02 sprint planning imminent confirmation by PMO Lead

**Acceptance Criteria**
- BLG-SPEC-46 scope reviewed against current API surface
- Readiness note produced with clear proceed/update decision
- API Contracts & Documentation Owner sign-off
- Gate condition verified

---

### BLG-GOV-27 — Cross-arc dependency map
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** PMO Lead; Head of Specs Team
**Source:** IDEA-governance-20260421-02 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** ≥ 3 arcs running concurrently (Arc 3, Arc 4, Arc 5 or later all in active/planned state simultaneously).

**Problem**
Current arcs (Arc 2, Arc 3, Arc 4) have informal dependency tracking (noted in roadmap annotations). If 3 or more arcs are in concurrent active or planned state, cross-arc dependency conflicts become a risk: feature data dependencies, shared backend schema changes, and governance sequencing conflicts all require explicit mapping. Gate ensures effort is only incurred when the complexity warrants it.

**Scope**
- Cross-arc dependency map: for each arc, list upstream arcs (data dependencies) and downstream arcs (consumes output)
- Conflict detection: identify stories across arcs that modify shared resources
- Filed in `claude/strategy/`

**Acceptance Criteria**
- Cross-arc dependency map produced
- Conflicts (if any) documented and escalation plan filed
- Gate condition (≥3 concurrent arcs) verified by PMO Lead before sprint planning

---

### BLG-GOV-29 — Trade plan AI summary audit log
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; QA Lead
**Source:** IDEA-governance-20260421-04 — Promoted-Backlog cycle 2026-05-21__scheduled (DL-032)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** AI trade plan analysis feature scoped and scheduled (i.e., a story exists in the backlog that adds AI-generated trade plan summaries or analysis).

> ⚠️ **Partially pre-met (backlog audit 2026-08-13):** The gate has cleared — `POST /trade-plans/{plan_id}/generate-thesis` (backend/routers/trade_plans.py) already generates AI trade plan summaries via Claude, and already logs to an append-only `claude_audit_log` table (backend/database.py::ensure_claude_audit_log_table) with `endpoint, model_id, prompt_version, input_tokens, output_tokens, cost_usd, generated_at`. This covers the item's intent but uses different field names than the AC's proposed schema (`plan_id, model_version, prompt_version, input_hash, output_hash`) and no explicit 90-day retention policy is confirmed for this specific table. Recommend Product Owner confirm whether the existing `claude_audit_log` schema satisfies this item's governance requirement as-is, or whether the field-level gap needs closing.

**Problem**
If an AI-assisted trade plan analysis feature is scoped (generating text summaries, recommendations, or signals using an LLM), an audit log is required per governance policy (AI-generated content must be traceable to the model version, prompt version, and input at time of generation). Without a pre-designed audit log schema, retrofitting this after feature delivery creates governance debt.

**Scope**
- Audit log schema: plan_id, model_version, prompt_version, input_hash, output_hash, generated_at
- Storage: append-only table or log file
- Retention policy: minimum 90 days

**Acceptance Criteria**
- Audit log schema designed and documented
- Storage mechanism implemented
- Gate condition (AI trade plan analysis feature scoped) verified by Head of Specs Team before sprint planning

---

### BLG-GOV-68 — Backlog item inter-dependency tracking
**Priority:** P2 (Medium)
**Type:** Governance / Process Enhancement
**Owner:** PMO Lead; Head of Specs Team
**Source:** IDEA-pmo-lead-20260522-01 — Promoted-Backlog cycle 2026-05-27__scheduled (DL-035, 3-cycle cap)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** 20+ concurrent implementation items in a single sprint causing dependency-blocking.

**Problem**
Backlog items have no explicit Blocks/Blocked-by fields. Cross-item dependencies are currently documented via prose in backlog entries (e.g. "Gate: BLG-OPS-36 complete"). As the backlog grows, undiscovered dependencies become sprint-time blockers. A formal inter-dependency field would surface critical path items at sprint planning.

**Scope**
- Add Blocks/Blocked-by field to backlog item format (optional; populated when dependency is known)
- Update sprint planning engine to surface Blocks/Blocked-by chains
- Back-fill critical known dependencies (BLG-OPS-36 → BLG-OPS-37, etc.)

**Acceptance Criteria**
- Field format defined and documented in backlog header conventions
- Sprint planning engine updated to surface dependency chains
- Gate condition (20+ concurrent items with dependency-blocking evidence) verified before commencing

---

### BLG-GOV-71 — Governance engine complexity assessment (gate-conditional)
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Director of HR; PMO Lead
**Source:** IDEA-director-of-hr-20260525-02 — Promoted-Backlog cycle 2026-06-01__scheduled (DL-036; terminal 3-cycle disposition)
**Effort:** M (~2–3 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** Audit overall score drops below 70 OR a step-skip event is formally documented in an audit report.

**Problem**
Governance engine prompts have grown complex over 33 cycles. Without periodic complexity assessment, latent process friction accumulates invisibly. This assessment would identify steps that rarely trigger, candidates for simplification, and produce a governance simplification roadmap for meta-review.

**Scope**
- For each governance engine prompt: count steps, hard gates, and write operations
- Identify steps with documented "never triggered" patterns from lessons_learnt.md history
- Propose candidates for simplification, consolidation, or removal

**Acceptance Criteria**
- Per-engine complexity metrics documented
- Simplification candidates enumerated with rationale
- Gate condition verified before commencing

---

### BLG-GOV-73 — Scheduled rebalance cadence review
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** PMO Lead; Head of Specs Team
**Source:** IDEA-pmo-lead-20260601-02 + IDEA-challenger-20260601-02 (merged) — Promoted-Backlog cycle 2026-06-01__scheduled (DL-036)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** Advance at next meta-review cycle (rebalance_cycles_since_meta_review ≥ 3).

**Problem**
10+ scheduled rebalances since 2026-03-24. CPS stable at 1.15. Multiple consecutive scheduled rebalances have had empty Now horizons with no items advancing. The Challenger raised the concern that running full governance process when no strategic decision is pending may produce overhead without proportional value.

**Scope**
- Review scheduled rebalances since last meta-review for value produced (items advanced, horizon movements, CPS changes)
- Assess whether a lightweight mode for no-change-expected cycles could reduce overhead
- Produce recommendation: maintain cadence or propose modification; present at next meta-review

**Acceptance Criteria**
- Value analysis of recent scheduled rebalances documented
- Recommendation produced and presented at next meta-review
- Gate condition (cycles_since_meta_review ≥ 3) verified before commencing

---

### BLG-GOV-84 — Arc 6 gate revision and threshold assessment
**Priority:** P3 (Low)
**Type:** Governance / Product Planning
**Owner:** Product Owner; Challenger; Strategy Rules & System Intent Owner
**Source:** IDEA-product-owner-20260527-02 + IDEA-challenger-20260527-01 — Promoted-Backlog cycle 2026-06-02__scheduled (DL-037; terminal Parked-cycle-2 combined disposition)
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled

**Gate criteria:** ≥ 50 closed trades (trajectory approaching) — at current ~1–2 trades/month, this is approximately 2026-Q4/2027.

**Problem**
PS-01 (Edge Analysis Dashboard) gate requires 100+ trades with plans and lifecycle data. At current trade frequency (1–2 trades/month), this gate takes 5–8 years to clear. The Challenger has raised (twice) that a meaningful edge analysis may be achievable with 20–30 closed trades with explicit statistical caveats. The Product Owner's Arc 6 minimum viable entry assessment (also raised twice) asks whether the gate calibration is appropriate. Both ideas address the same question: is the 100-trade threshold right? A formal assessment when trade count approaches 50 is the appropriate trigger.

**Scope**
- Formal assessment: at ≥50 closed trades, evaluate whether PS-01 can yield meaningful signal with available history (20–30 qualifying trades as a subset)
- Assess: what statistical confidence is achievable at 30 vs 50 vs 100 trades? Are explicit caveats sufficient to communicate limited confidence?
- Challenge the threshold: if PO decides 30–50 trades is sufficient with caveats, recommend gate revision; document decision in decision_log.md
- §13 check: any gate revision must remain within the "deterministic historical analysis" framework; no predictive claims

**Acceptance Criteria**
- Assessment document produced when ≥50 closed trades confirmed
- Threshold recommendation made (maintain 100-trade gate OR revise with documented caveats)
- PO + Challenger + Strategy Rules Owner sign-off on recommendation
- If gate revised: decision_log.md updated; PS-01 roadmap section updated
- Gate condition (≥50 closed trades approaching) verified before commencing

---

### BLG-GOV-85 — Arc 6 §13 pre-assessment boundary document
**Priority:** P3 (Low)
**Type:** Governance / §13 Compliance Pre-work
**Owner:** Strategy Rules & System Intent Owner
**Source:** IDEA-strategy-owner-20260527-02 — Promoted-Backlog cycle 2026-06-02__scheduled (DL-037; terminal Parked-cycle-2 disposition)
**Effort:** S (~0.5–1 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** Arc 6 release planning trigger (first sprint planning cycle that includes a PS-01 through PS-05 story).

**Problem**
Arc 6 features (PS-01 through PS-05) are roadmapped with informal §13 compliance notes ("deterministic simulation, §13 COMPLIANT"; "statistical observation, not prediction"). Before Arc 6 sprint planning seals, a formal §13 pre-assessment must consolidate binding conditions for each feature — as was done for SI-01 (8 conditions), IT-06 (4 conditions), SI-04 (6 conditions). PS-03 already has a formal §13 PASS assessment (10 conditions, v4.6). PS-01, PS-02, PS-04, PS-05 need similar pre-assessment documents.

**Scope**
- Formal §13 pre-assessment for PS-01, PS-02, PS-04, PS-05 (PS-03 already complete)
- Each assessment confirms: deterministic calculation only, display-only output, no automated recommendations, no ML/prediction components
- Binding conditions documented per the SI-01/IT-06 pattern
- Strategy Rules & System Intent Owner sign-off required on each assessment

**Acceptance Criteria**
- §13 assessment documents produced for PS-01, PS-02, PS-04, PS-05
- Binding conditions documented for each PASS determination
- Gate condition (Arc 6 release planning trigger) verified before commencing

---

### BLG-GOV-91 — SI-04 strategy history access security review
**Priority:** P2 (Medium)
**Type:** Governance / Security Review
**Owner:** Cybersecurity & Trust Lead; Strategy Rules & System Intent Owner
**Source:** IDEA-cybersecurity-20260601-01 — Promoted-Backlog rebalance 2026-06-03__scheduled (DL-038; gate cleared: BLG-GOV-88 shipped v5.0)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** SI-04 sprint planning imminent. BLG-GOV-88 (binding conditions doc) shipped v5.0 — SI-04 remains in Later horizon; gate triggers when SI-04 enters sprint planning.

**Problem**
SI-04 (strategy version comparison) will access historical strategy_rules.md content and link it to trade data. This creates a data access pattern not present in SI-01 through SI-03: querying historical document versions alongside personal trade records. A security pre-assessment confirms whether this pattern introduces any data pattern or access control concerns before sprint planning.

**Scope**
- Assess data access pattern: historical strategy content + trade data linkage
- Determine if any additional access controls or audit logging are required
- Document as security review record per BLG-GOV-31 (security review pattern)
- Cybersecurity & Trust Lead sign-off

**Acceptance Criteria**
- Security review record produced covering SI-04 data access pattern
- PASS or REQUIRES_MITIGATIONS determination with evidence
- Cybersecurity & Trust Lead sign-off recorded
- Gate condition verified before sprint planning

---

### BLG-GOV-95 — strategy_rules.md annual parameter review schedule (consolidated)
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Source:** IDEA-strategy-owner-20260607-02 — Promoted-Backlog rebalance 2026-06-07__scheduled (DL-039); consolidates BLG-GOV-122, BLG-GOV-187 — the same "§11 production parameter review against live trading data" capability was independently re-proposed across two later idea-intake cycles (2026-06-10 and 2026-07-08) without cross-reference to this existing item or each other — merged 2026-07-28, session duplicate-consolidation cleanup
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Displacement:** BLG-GOV-29 (trade plan AI audit log, P3, gate-conditional) deprioritised.

**Gate criteria:** Whichever comes first: ≥ 30 closed trades with ATR-based stop exits in production (sufficient data density to assess parameter appropriateness), OR 12 months elapsed since parameters were last reviewed, OR the annual review cadence date if neither condition has fired sooner.

**Problem**
strategy_rules.md §11 defines production parameters (5× initial ATR, 2× profitable ATR, 10-day grace period, regime gate thresholds). These have never been reviewed against live trading performance data — the system has run on its original parameter settings since inception (last validated at v5.3, BLG-GOV-104, not against realised outcomes). §12.3 requires documented rationale for any parameter change, but there is no scheduled review mechanism to surface whether changes are warranted.

**Scope**
- Define annual parameter review process: PMO Lead adds review to the next roadmap rebalance after the gate clears
- Review actual trading behaviour over the review window against each parameter's assumptions; identify any divergence between documented parameters and actual practice
- Review scope: compare actual trade outcomes against parameter-predicted outcomes for each parameter (does 5× ATR give sufficient breathing room? does 2× ATR lock in enough gain on average?)
- Output: parameter review report; PO + Strategy Rules owner decision: maintain, adjust (with §12.3 rationale), or schedule future review
- If parameters adjusted: follow §12.3 change control (version increment, rationale, consistency across backtests)

**Acceptance Criteria**
- Parameter review process document produced
- Gate condition (≥30 closed trades with stops) verified before review commences
- Product Owner and Strategy Rules & System Intent Owner sign-off on review findings
- If parameters adjusted: strategy_rules.md version increment with §12.3-compliant rationale

---

### BLG-GOV-102 — Arc completion velocity scorecard (gate-conditional)
**Priority:** P3 (Low)
**Type:** Governance / Product Planning Reference
**Owner:** Product Owner; PMO Lead
**Source:** IDEA-product-owner-20260607-02 — Promoted-Backlog rebalance 2026-06-07__scheduled (DL-039)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Displacement:** BLG-GOV-85 (Arc 6 §13 boundary document, P3, gate-conditional) deprioritised.

**Gate criteria:** Arc 5 fully complete (all five Arc 5 features: SI-01 ✅, SI-03 ✅, SI-05 Phase 1 ✅, SI-02 frontend, SI-04 — all shipped).

**Problem**
With 6 arcs spanning v2.9–v4.0+, there is no single reference document showing arc-level completion status: which arcs are done, which are in progress, which features remain, and what gate conditions are outstanding. As the project moves from Arc 5 toward Arc 6, assembling this picture from multiple sections of current_roadmap.md is time-consuming at each release planning session.

**Scope**
- One-page arc completion scorecard: for each of the 6 arcs, list (a) arc status (Complete/In Progress/Planned), (b) features shipped, (c) features remaining, (d) gate conditions outstanding, (e) earliest realistic activation date
- Filed in docs/product/ or claude/roadmap/
- Updated at each major arc milestone; not a living document requiring cycle-by-cycle updates

**Acceptance Criteria**
- Arc completion scorecard document produced covering all 6 arcs
- Gate condition (Arc 5 fully complete) verified before authoring (ensures Arc 5 data is final)
- Product Owner sign-off

---

### BLG-GOV-103 — Staged verification sprint tracking worksheet (gate-conditional)
**Priority:** P3 (Low)
**Type:** Governance / Process Tool
**Owner:** Director of Quality; PMO Lead
**Source:** IDEA-pmo-lead-20260607-01 — Promoted-Backlog rebalance 2026-06-07__scheduled (DL-039)
**Effort:** XS (~1 hour)
**Provisional-Target:** Unscheduled
**Displacement:** BLG-GOV-90 (Claude model deprecation monitoring procedure, P2, gate-conditional) deprioritised.

**Gate criteria:** BLG-GOV-89 (staged verification sprint protocol, shipped v5.1) used 2+ times in practice. First use: v5.1 staged ACs; second use: this staged verification sprint (SI-05 Phase 1 deferred ACs). Gate clears after the v5.1 staged verification sprint is completed.

**Problem**
BLG-GOV-89 (staged verification sprint protocol) defines the pattern. After 2+ uses, a companion tracking worksheet — a simple checklist capturing: which releases have deferred ACs, which ACs per release, their status (pending/verified/signed-off) — would reduce coordination overhead when multiple staged ACs accumulate across releases.

**Scope**
- Produce a single-page tracking worksheet template (Markdown table) for staged verification sprints: columns = Release, AC ID, Description, Status, Evidence, Sign-off Date
- Template filed in docs/operations/ alongside BLG-GOV-89 protocol
- Reviewed by Director of Quality and PMO Lead

**Acceptance Criteria**
- Worksheet template produced and filed
- Gate condition (BLG-GOV-89 used 2+ times) verified before authoring
- Director of Quality and PMO Lead sign-off

---

### BLG-GOV-119 — Arc 5 delivered value retrospective (gate-conditional)
**Priority:** P3 (Low)
**Type:** Governance / Strategic Review
**Owner:** Product Owner; Strategy Rules & System Intent Owner
**Source:** IDEA-challenger-20260610-01 — Promoted-Backlog rebalance 2026-06-10__scheduled (DL-044)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** SI-04 (strategy version comparison) AND SI-05 Phase 2 both shipped

**Problem**
Arc 5 is functionally near-complete (SI-01/02/03 shipped; SI-04 pre-planned; SI-05 Phase 1 live). Before committing to Arc 6, a retrospective against the original Arc 5 end-state intent would confirm whether the arc is delivering its stated purpose: "making every deviation visible, deliberate, and recorded."

**Scope**
- Review Arc 5 end-state description against delivered features
- Assess whether SI-01/02/03/05 collectively achieve the stated purpose
- Produce a 1-page retrospective document; note gaps or intent drift

**Acceptance Criteria**
- Retrospective document produced and filed
- Gap list (if any) filed as backlog items
- Product Owner + Strategy Rules & System Intent Owner sign-off
- Gate: SI-04 + SI-05 Phase 2 both shipped

---

### BLG-GOV-121 — SI-05 Phase 2 §13 pre-clearance document (gate-conditional)
**Priority:** P2 (Medium)
**Type:** Governance / Strategy Compliance
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Source:** IDEA-strategy-owner-20260610-02 — Promoted-Backlog rebalance 2026-06-10__scheduled (DL-044)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** SI-05 Phase 1 effectiveness review output (BLG-GOV-113 protocol) filed AND Phase 2 activation decision made
**Gate note (2026-10-08):** (Release Planning `2026-10-08__release-v9.11`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. 2026-07-04 was the review's scheduled date, not a clearance date. No Phase 2 activation decision is recorded, so the gate is not met. No AC names the gate's date or gating item.

**Problem**
SI-05 Phase 2 integrates drift signals (SI-02) with the Telegram digest. Before Phase 2 activates, a targeted §13 review should confirm that incorporating drift signals into an automated notification remains compliant with the "not an automated trading system" and "human-in-the-loop" principles. Phase 1 cleared §13 (notification of compliance scores + red flags). Phase 2 adds drift-signal interpretation — this boundary warrants formal pre-clearance.

**Scope**
- Extend the SI-05 Phase 1 §13 review framework to Phase 2 scope
- Confirm: drift signal summary in digest is informational, not prescriptive; no automated action triggered
- Document binding conditions for Phase 2 operation (analogous to IT-06 §13 conditions)

**Acceptance Criteria**
- §13 pre-clearance document produced and filed
- Strategy Rules & System Intent Owner sign-off
- Gate condition verified before Phase 2 sprint planning

---

### BLG-FE-72 — Arc 4 PO-02 journal pattern UX spec (gate-conditional)
**Priority:** P3 (Low)
**Type:** Frontend & UX / Specification
**Owner:** Frontend Specs & UX Documentation Owner; Head of UX & Design
**Source:** IDEA-frontend-ux-20260608-02 — Promoted-Backlog rebalance 2026-06-10__scheduled (DL-043)
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** PO-02 (Journal Pattern Recognition) sprint planning confirmed imminent — PMO Lead confirmation required before commissioning this work

**Problem**
PO-02 (Journal Pattern Recognition) requires displaying cross-entry AI analysis results: recurring themes, emotional patterns, setup types, conditions present at winning vs losing entries. No UX specification exists for how this data should be presented. Before PO-02 enters sprint planning (gate: 6+ months AI journals, ~Oct 2026), a UX spec should be prepared to enable accurate scope definition at sprint planning.

**Scope**
- Define the display patterns for journal theme analysis (list view? heatmap? timeline?)
- Specify how patterns are surfaced: by entry count, by theme frequency, by outcome correlation
- Define empty state and gate-not-met state (< 6 months of journals)
- Produce a canonical frontend spec for the Journal Pattern Recognition UI component

**Acceptance Criteria**
- Frontend spec document produced: data display patterns, empty states, component architecture
- Spec reviewed and signed off by Head of UX & Design and Frontend Specs & UX Documentation Owner
- Gate: PMO Lead confirms PO-02 sprint planning is imminent before this story begins

---

### BLG-GOV-138 — Sprint velocity trend alert in run_manifest (rolling 3-cycle drop)
**Priority:** P3 (Low)
**Type:** Governance Process / Metrics
**Owner:** PMO Lead; Infrastructure & Operations Owner
**Source:** IDEA-pmo-lead-20260626-01 — Backlog-gate-conditional; rebalance 2026-06-26__scheduled (DL-057)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** velocity_metrics.md path discrepancy resolved (file currently at `claude/cycles/velocity_metrics.md` instead of `claude/roadmap/velocity_metrics.md` — see DL-057 friction items).

**Problem**
The roadmap_prompt.md reads velocity_metrics.md but does not auto-surface a warning when the rolling 3-cycle velocity falls below 0.90. PMO must manually compare values and raise the concern. An explicit alert rule in the run_manifest generation step ensures degrading velocity is visible without manual tracking.

**Scope**
- Add rule to roadmap_prompt.md STEP 1.1: if rolling 3-cycle average velocity < 0.90, surface "Velocity Trend Advisory" in run_manifest header
- Rule documents the threshold, current value, and whether the advisory is advisory or hard gate

**Acceptance Criteria**
- Rule added to roadmap_prompt.md per §6 governance checklist (version bump, OPERATIONAL_GUIDE update, prompt_change_log entry)
- Gate condition (velocity_metrics.md path resolved) verified before sprint planning

---

### BLG-GOV-139 — Regression impact analysis at sprint planning
**Priority:** P3 (Low)
**Type:** Governance Process / Quality
**Owner:** Director of Quality; QA Lead
**Source:** IDEA-director-of-quality-20260626-01 — Backlog-gate-conditional; rebalance 2026-06-26__scheduled (DL-057)
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** Tooling approach identified — cross-reference methodology between changed files and Playwright coverage map assessed (automated script vs manual checklist approach).

**Problem**
When sprint planning seals scope, there is no step to cross-reference the changed files against existing Playwright coverage. A regression could be introduced in a file that has Playwright coverage but whose coverage is not triggered by the specific code path being changed. A lightweight impact analysis would surface this risk at planning time.

**Scope**
- Define methodology: compare sprint story file scope against `tests/e2e/` coverage map
- Produce a "coverage gap report" template: stories × files × test coverage status
- Integrate as an advisory step in sprint_planning_prompt.md STEP 3 or STEP 4

**Acceptance Criteria**
- Methodology document produced; approach decision (automated vs manual) recorded
- Gate condition verified before sprint planning entry
- If integrated into sprint_planning_prompt.md: all §6 governance checklist steps completed

---

### BLG-GOV-144 — Agent role charter annual review schedule (consolidated)
**Priority:** P3 (Low)
**Type:** Governance Process / HR
**Owner:** Director of HR
**Source:** IDEA-director-of-hr-20260626-01 — Backlog-gate-conditional; rebalance 2026-06-26__scheduled (DL-057); consolidates BLG-GOV-182, BLG-GOV-199, BLG-GOV-236 — the same "periodic role-charter freshness review" capability was independently re-proposed across three later idea-intake cycles (2026-07-08 through 2026-07-15) without cross-reference to this existing item or each other — merged 2026-07-28, session duplicate-consolidation cleanup
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled

**Gate criteria:** Time-gated — first review due 2027-06-26 (annual cadence from first filing). A lighter-weight spot-check may also be run at any 10-cycle interval in the interim (per the absorbed BLG-GOV-236 proposal), without waiting for the full annual date.

**Problem**
Agent role charter files (`claude/agents/*.md`) define role responsibilities and decision authorities. As the governance system evolves, role definitions may become stale — including drift against current tooling and practice (e.g. `gh` CLI usage, current write-scope conventions). Without a scheduled review cadence, charter drift accumulates silently. An annual review, with a lighter interim spot-check, ensures each role definition remains current.

**Scope**
- Author an annual review procedure for all `claude/agents/*.md` charter files
- Schedule first review: 2027-06-26
- Procedure: review each charter for accuracy and continued relevance to current tooling/practice; propose amendments through Head of Specs Team; record in prompt_change_log.md
- Optional lighter interim spot-check every 10 cycles, flagging any staleness found as a follow-up ahead of the next full annual review

**Acceptance Criteria**
- Annual review procedure documented
- First review date: 2027-06-26 recorded
- Director of HR sign-off

---

### BLG-QA-63 — Automated accessibility testing (axe-core) in Playwright CI
**Priority:** P3 (Low)
**Type:** QA / Accessibility
**Owner:** Director of Quality; Head of Frontend Engineering
**Source:** IDEA-director-of-quality-20260619-02 (IW-20260619-01) — Backlog-gate-conditional; rebalance 2026-06-24__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** [TBD — gate-conditional]
**Gate criteria:** Arc 5 fully complete (all SI features shipped) — accessibility testing added after frontend feature set stabilises

**Problem**
The Playwright E2E suite provides functional coverage but no accessibility validation. axe-core (via @axe-core/playwright) can be added to the existing Playwright setup to surface WCAG 2.1 AA violations in CI without blocking test runs.

**Scope**
- Install @axe-core/playwright
- Add a dedicated accessibility spec (tests/e2e/accessibility.spec.js) that visits each major page (Dashboard, Positions, Signals, Screener, Watchlist, Risk, Research, Reports, SystemStatus) and runs axe analysis
- Report violations as CI warnings (non-blocking initially); convert to hard failure after a clean baseline is established

**Acceptance Criteria**
- AC-01: axe-core runs on all major pages in CI (advisory, non-blocking)
- AC-02: Zero critical (level A) violations on any page at time of implementation
- AC-03: Violation report surfaced as CI annotation on PRs

---

### BLG-OPS-76 — Enhanced health check with external dependency verification
**Priority:** P3 (Low)
**Type:** Operations / Observability
**Owner:** Infrastructure & Operations Owner
**Source:** IDEA-infra-ops-20260619-02 (IW-20260619-01) — Backlog-gate-conditional; rebalance 2026-06-24__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** [TBD — gate-conditional]
**Gate criteria:** BLG-OPS-25 (automated staging smoke test) complete AND ≥3 external dependency failures observed in production logs

> ⚠️ **Partially pre-met (backlog audit 2026-08-13):** `backend/services/health_service.py::get_external_api_health()` already surfaces external dependency status (Alpaca/Yahoo Finance — last successful call, error rate, p95 latency) on `GET /health`, and `src/pages/SystemStatus.js` already renders it (shipped v3.0, ST-08/BLG-OPS-12). The literal AC (`?extended=true` opt-in param, unchanged default response) and Anthropic API coverage remain unbuilt. Recommend Product Owner narrow this item's scope to the residual gap at next `groom backlog`/`plan release`, rather than treating it as a from-scratch build.

**Problem**
GET /health returns only internal service health (database connectivity, scheduler status). External dependency status (Alpaca API reachability, Anthropic API reachability, Yahoo Finance fallback) is not surfaced in the health check, making degraded-run detection reactive rather than proactive.

**Scope**
- Add optional `?extended=true` query param to GET /health
- Extended check: attempt lightweight connectivity test for each external dependency (Alpaca: GET /v2/clock; Anthropic: no-op; Yahoo Finance: HEAD check)
- Return dependency status map in health response
- No latency regression on default (non-extended) health check

**Acceptance Criteria**
- AC-01: GET /health?extended=true returns a `dependencies` object with status for each external dependency
- AC-02: GET /health (no param) remains unchanged in response shape and latency
- AC-03: Degraded dependency status visible in `/system-status` page

---

### BLG-GOV-156 — Base44 prompt template versioning
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Base44 Frontend Prompt Owner
**Source:** IDEA-base44-frontend-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** ≥3 Base44 prompt draft revisions within a single release cycle (current iteration frequency does not warrant versioning overhead).

**Problem**
No versioning exists to track which version of the Base44 generation prompt produced each delivered component. At current low iteration frequency this is not yet a problem, but the gate defines a concrete trigger for when it would become one.

**Scope**
- Lightweight per-revision log (date, summary of change) appended to the Base44 prompt draft file
- No tooling required — a changelog section within the existing prompt file

**Acceptance Criteria**
- Changelog section added once gate condition is met
- Gate condition (≥3 revisions/cycle) verified before commencing

---

### BLG-QA-71 — Playwright fixture isolation tooling
**Priority:** P3 (Low)
**Type:** QA / Test Infrastructure
**Owner:** Director of Quality
**Source:** IDEA-director-of-quality-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~1–2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** First empirical Playwright fixture-isolation failure observed in CI (no such failure has occurred to date).

**Problem**
No test data fixtures or state-reset mechanism exists between Playwright runs. No empirical fixture-isolation failure has occurred — the gate exists to avoid building tooling for a problem not yet demonstrated.

**Scope**
- Fixture reset mechanism between Playwright test runs
- Applied once a real isolation failure is observed

**Acceptance Criteria**
- Fixture isolation tooling implemented once gate condition met
- Gate condition (demonstrated failure) verified before commencing

---

### BLG-SPEC-63 — Spec coverage gap detection script design
**Priority:** P3 (Low)
**Type:** Spec Debt / Tooling
**Owner:** Head of Specs Team
**Source:** IDEA-head-of-specs-20260626-02 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Head of Specs Team completes a script-design scoping decision (static route diff vs frontend spec inventory approach).

**Problem**
No automated check compares frontend page specs against deployed routes to detect coverage gaps. The scoping approach (static diff vs inventory-based) has not yet been decided.

**Scope**
- Scope and select an implementation approach
- Build a lightweight script to flag routes with no corresponding spec file (or vice versa)

**Acceptance Criteria**
- Scoping decision recorded
- Script implemented and run at least once with findings documented

---

### BLG-SPEC-65 — AI interaction history data model
**Priority:** P3 (Low)
**Type:** Spec Debt / Data Model
**Owner:** Data Model & Domain Schema Owner
**Source:** IDEA-data-model-20260626-01 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Same gate as BLG-FEAT-55 — §13 review opened and passed for chat persistence. The AI adoption-window limb is met (see note).
**Gate note (2026-10-08):** (Release Planning `2026-10-08__release-v9.11`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The adoption-window limb is met: the 90-day AI feature usage review was filed 2026-10-05 (`docs/ops/ai_feature_usage_review_2026-09-24.md`, ST-19), and the Product Owner removed that gate from its sibling items. This also meets `BLG-GOV-361`'s scope (drop the adoption-window half and keep the §13 half). No AC names the gate's date or gating item.

**Problem**
Companion spec item to BLG-FEAT-55 (chat persistence). §13-compliant schema design for persisting user chat sessions must not precede the boundary review itself.

**Scope**
- §13-compliant schema design, co-developed with BLG-FEAT-55
- No implementation ahead of the §13 review passing

**Acceptance Criteria**
- Schema spec produced only after §13 review passes
- Gate condition verified before commencing

---

### BLG-SPEC-66 — AI chat conversation persistence spec
**Priority:** P3 (Low)
**Type:** Spec Debt / Frontend Spec
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** IDEA-frontend-specs-20260626-01 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Same §13 review gate as BLG-FEAT-55/BLG-SPEC-65.

**Problem**
Companion frontend spec item to BLG-FEAT-55/BLG-SPEC-65 — persisting and displaying chat session history. Authoring this spec ahead of the §13 boundary decision risks rework or discard.

**Scope**
- Frontend spec for session list and resume-conversation UX, authored only once the §13 gate clears

**Acceptance Criteria**
- Spec produced only after §13 review passes
- Gate condition verified before commencing

---

### BLG-OPS-84 — Annual data provider cost comparison review
**Priority:** P3 (Low)
**Type:** Operations / FinOps
**Owner:** FinOps & Resource Architect
**Source:** IDEA-finops-20260626-01 (IW-20260626-01) — Promoted-Backlog, 3-cycle hard cap; rebalance 2026-07-02__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Annual cadence — first review due ≥2027-06-25.

**Problem**
No scheduled review compares current data provider (Yahoo Finance, Alpaca) costs against alternatives. Annual cadence is appropriate; the gate simply establishes when the first review is due.

**Scope**
- Cost/feature comparison of current vs alternative data providers
- Recommendation: retain or switch

**Acceptance Criteria**
- Review conducted and documented at gate date
- FinOps & Resource Architect sign-off

---

### BLG-FEAT-61 — Screener-to-watchlist promotion friction audit
**Priority:** P3 (Low)
**Type:** Product Feature / UX Research
**Owner:** Product Owner
**Source:** IDEA-product-owner-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** A user-reported friction signal on the DS-07 promotion flow, or an observed drop in promotion-to-watchlist conversion rate.

**Problem**
DS-07 (screener → watchlist promotion) has been unchanged since v3.0 with no reported usage issue. Auditing it now would be speculative.

**Scope**
- Review promotion flow usage once a friction signal exists
- Recommend UX changes if warranted

**Acceptance Criteria**
- Audit conducted and documented only after gate signal observed

---

### BLG-FEAT-62 — Trade plan template presets by setup type
**Priority:** P3 (Low)
**Type:** Product Feature
**Owner:** Product Owner
**Source:** IDEA-product-owner-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** ≥20 closed trades captured since PT-04 shipped, with sufficient `setup_type` diversity to justify presets (at least 3 distinct setup types with ≥3 trades each).
**Gate note (2026-10-08):** (Release Planning `2026-10-08__release-v9.11`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The embedded date (2026-06-23, PT-04 ship) was the start of the trade count, not a clearance date, so the scan reported a false-positive lapse. Not verified as met: no production read this session. No AC names the gate's date.

**Problem**
PT-04 (Setup Quality Score) is live, but trade volume since its gate clearance is too low to know which setup-type presets would actually be useful.

**Scope**
- Analyse `setup_type` distribution once gate clears
- Design preset templates for the most common setup types

**Acceptance Criteria**
- Preset design only commences after gate condition confirmed

---

### BLG-GOV-171 — Spec staleness scan across owning code paths
**Priority:** P3 (Low)
**Type:** Governance / Spec Debt
**Owner:** Head of Specs Team
**Source:** IDEA-head-of-specs-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** A staleness-threshold definition (e.g. "spec unedited N releases while its code path changed") is authored first — this item is the scan itself, not the threshold definition.

**Problem**
No demonstrated spec-drift incident motivates this yet, and no threshold exists to define "stale."

**Scope**
- Author a staleness threshold, then run a one-off scan of specs against their owning code paths

**Acceptance Criteria**
- Threshold defined before scan is run
- Scan report produced identifying any specs exceeding the threshold

---

### BLG-GOV-172 — Governance prompt cross-reference integrity check
**Priority:** P3 (Low)
**Type:** Governance
**Owner:** Head of Specs Team
**Source:** IDEA-head-of-specs-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Opportunistic — run at the next scheduled lifecycle audit (`run audit`, every 3 cycles) or upon discovery of a broken cross-reference, whichever comes first.

**Problem**
No evidence yet of a broken cross-reference between governance prompts, but none has been checked systematically either.

**Scope**
- Scan all `claude/system/*.md` cross-references for validity, bundled into the next scheduled `run audit` pass

**Acceptance Criteria**
- Check performed alongside next lifecycle audit; findings (if any) filed as backlog items

---

### BLG-GOV-173 — Escalation SLA dashboard
**Priority:** P3 (Low)
**Type:** Governance / Tooling
**Owner:** PMO Lead
**Source:** IDEA-pmo-lead-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Open escalation volume grows to ≥3 concurrent open escalations (current baseline: 0) — below that, existing manual tracking is sufficient.

**Problem**
Escalation volume is currently zero; a dashboard has no data to justify its build cost yet.

**Scope**
- Build a simple SLA-tracking view once escalation volume justifies it

**Acceptance Criteria**
- Dashboard built only after gate condition confirmed

---

### BLG-QA-75 — Playwright flake-rate tracking (consolidated)
**Priority:** P3 (Low)
**Type:** QA / Test Infrastructure
**Owner:** Director of Quality
**Source:** IDEA-director-of-quality-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled; consolidates BLG-QA-80 (flaky Playwright test tracker) and BLG-QA-87 (Playwright flake tracking log) — the same underlying capability was re-proposed across the 2026-07-08 and 2026-07-10 idea-intake cycles without cross-reference to this existing item — merged 2026-07-27, session duplicate-consolidation cleanup
**Effort:** S (~1 day) for the lightweight quarantine list; CI-pipeline-integrated flake-rate tracking (gated, see below) is a larger follow-on effort
**Provisional-Target:** Unscheduled
**Gate criteria:** A lightweight quarantine list/log has no gate and can be built now (per BLG-QA-80/87's original proposal). Full CI-pipeline-integrated flake-rate tracking remains gated on the first demonstrated flaky-test incident (a test that fails intermittently without a code change) — building that fuller tooling ahead of any observed flakiness would be premature.

**Problem**
Occasionally-flaky Playwright tests are re-run ad hoc with no tracking of which tests flake, how often, or why. Intermittent CI failures are currently indistinguishable from confirmed defects in QA evidence logs, and there is no visibility into whether flake rate is worsening.

**Scope**
- Maintain a quarantine list / flake log now: test name, first-flagged date, flake count, whether a re-run passed, re-enable criteria
- Once a first flaky-test incident is confirmed: add flake-rate tracking to the CI pipeline itself (gated follow-on)

**Acceptance Criteria**
- Quarantine list / log created; any currently-known flaky test logged
- CI-pipeline flake-rate tracking built only after the gate condition (first flaky-test incident) is confirmed

---

### BLG-QA-76 — QA evidence cross-link audit
**Priority:** P3 (Low)
**Type:** QA / Governance
**Owner:** Director of Quality
**Source:** IDEA-director-of-quality-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Opportunistic — bundle into the next scheduled lifecycle audit, or run on discovery of a dangling DoQ claim.

**Problem**
No evidence yet of a dangling (unlinked/broken) DoQ sign-off claim, but none has been checked systematically.

**Scope**
- Scan `qa_evidence_*.md` files for DoQ claims lacking a valid evidence link, bundled with the next `run audit` pass

**Acceptance Criteria**
- Check performed alongside next lifecycle audit; findings (if any) filed as backlog items

---

### BLG-OPS-88 — Render dyno right-sizing review
**Priority:** P3 (Low)
**Type:** Operations / FinOps
**Owner:** FinOps & Resource Architect
**Source:** IDEA-finops-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** A Render resource alert (memory or CPU) on the backend service, or a sustained backend latency breach.
**Gate change (ST-19, Product Owner authorised):** unbundled on 2026-10-05 from the 90-day AI usage review (`docs/ops/ai_feature_usage_review_2026-09-24.md`), which found AI load negligible (31 calls in 102 days) and so gives no dyno-sizing signal.

**Problem**
The 2 AI endpoints are only 8 days live as of this idea's submission; no cost/performance signal yet indicates a right-sizing need.

**Scope**
- Review dyno tier when the gate fires (a Render resource alert or latency breach), using Render metrics rather than AI usage

**Acceptance Criteria**
- Review conducted after the gate fires, citing the triggering alert or breach

---

### BLG-OPS-89 — Anthropic API budget alert threshold calibration
**Priority:** P3 (Low)
**Type:** Operations / FinOps
**Owner:** FinOps & Resource Architect
**Source:** IDEA-finops-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** The existing `POST /ai/check-daily-cost` alert (shipped v4.1) produces a first false positive or false negative.

**Problem**
The existing cost alert has not misfired since shipping; recalibrating its threshold now would be speculative.

**Scope**
- Recalibrate the alert threshold once a false positive/negative is observed

**Acceptance Criteria**
- Recalibration only performed after gate condition confirmed

---

### BLG-OPS-91 — Deploy rollback runbook dry-run
**Priority:** P3 (Low)
**Type:** Operations
**Owner:** Infrastructure & Operations Owner
**Source:** IDEA-infra-ops-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** After the next real production deploy that uses the BLG-OPS-80 rollback runbook.

**Problem**
The rollback runbook (BLG-OPS-80) is authored but has not yet been exercised against a real production deploy.

**Scope**
- Perform a dry-run (or live use) of the runbook at the next production deploy

**Acceptance Criteria**
- Dry-run performed and runbook gaps (if any) documented after the next deploy

---

### BLG-GOV-174 — Skill-Silo Alert historical trend chart
**Priority:** P3 (Low)
**Type:** Governance / Tooling
**Owner:** PMO Lead
**Source:** IDEA-challenger-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Adoption of a second Skill-Silo escalation tier (BLG-GOV-176a / companion idea IDEA-challenger-20260702-01, Advanced this cycle — see `cycle_record.md` STEP 5) — if a second tier is adopted, this chart becomes part of its supporting dashboard; if not adopted, defer indefinitely.

**Problem**
The underlying data already exists across `workforce_capacity.md` and `decision_log.md` cycle entries; a chart is a presentation nice-to-have, not new capability, and its value depends on whether a second escalation tier is adopted.

**Scope**
- Build a historical trend chart of the rolling Skill-Silo percentage, contingent on the companion escalation-tier decision

**Acceptance Criteria**
- Built only if the companion decision (STEP 5, this cycle) adopts a second tier

---

### BLG-SPEC-67 — OpenAPI example-response completeness sweep
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner
**Source:** IDEA-api-contracts-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** M (~2 days)
**Provisional-Target:** Unscheduled
**Gate criteria:** Opportunistic documentation debt — bundle with the next scheduled lifecycle audit.

**Problem**
No evidence gaps in `openapi.yaml` example responses have caused an actual integration problem; this is opportunistic hygiene, not urgent.

**Scope**
- Sweep `docs/reference/openapi.yaml` for endpoints missing example responses, bundled with the next `run audit` pass

**Acceptance Criteria**
- Sweep performed alongside next lifecycle audit; gaps (if any) filed as backlog items

---

### BLG-GOV-175 — Base44 prompt draft changelog
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Base44 Frontend Prompt Owner
**Source:** IDEA-base44-frontend-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Base44 prompt draft revision frequency increases to a point where informal tracking becomes error-prone (e.g. ≥3 revisions to the same prompt draft within a single sprint).

**Problem**
Prompt revision frequency remains low; a formal changelog/versioning process is not yet warranted.

**Scope**
- Introduce a lightweight changelog for Base44 prompt drafts once revision frequency justifies it

**Acceptance Criteria**
- Changelog introduced only after gate condition confirmed

---

### BLG-BE-43 — Trade plan field usage audit
**Priority:** P3 (Low)
**Type:** Backend / Data
**Owner:** Data Model & Domain Schema Owner
**Source:** IDEA-data-model-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Arc 4 PO-02 (Journal Pattern Recognition) design phase begins. PO-02 is itself preconditioned on 6+ months of AI-summarised journal data; it clears when PO-02 enters sprint planning (Later horizon, `current_roadmap.md` §5).
**Gate note (2026-10-29):** (Release Planning `2026-10-29__release-v9.14`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The embedded date (~2026-10-20) projected when PO-02's 6-month data precondition would be met; it was never this gate's clearance date, so the scan reported a false-positive lapse. The condition is not met: PO-02's design phase has not begun (0 active roadmap initiatives). The AC names the PO-02 design phase start, not the date, and is unchanged.

**Problem**
This audit would directly inform Arc 4 PO-02/PO-03 design, but running it ahead of that design phase risks auditing fields that later change.

**Scope**
- Audit actual usage of trade plan fields once PO-02 design phase begins

**Acceptance Criteria**
- Audit conducted only after gate condition (PO-02 design phase start) confirmed

---

### BLG-GOV-176 — Facilitator workload note
**Priority:** P3 (Low)
**Type:** Governance / HR
**Owner:** Director of HR
**Source:** IDEA-director-of-hr-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Facilitator workload is reported as a bottleneck in any cycle's lessons learnt or escalation record.

**Problem**
No signal currently indicates Facilitator workload is a bottleneck; formal tracking is not yet warranted.

**Scope**
- Produce a workload note/assessment once a bottleneck signal is reported

**Acceptance Criteria**
- Assessment produced only after gate condition confirmed

---

### BLG-BE-45 — Trade cost field completeness check
**Priority:** P3 (Low)
**Type:** Backend / Data Quality
**Owner:** Financial Reporting & Records Owner
**Source:** IDEA-financial-reporting-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** Opportunistic — bundle with the next scheduled lifecycle audit.

**Problem**
No evidence yet of missing `trade_costs` values; this is a data-quality hygiene check, not an urgent fix.

**Scope**
- Check completeness of `trade_costs` fields across closed trades, bundled with the next `run audit` pass

**Acceptance Criteria**
- Check performed alongside next lifecycle audit; gaps (if any) filed as backlog items

---

### BLG-QA-77 — Playwright suite runtime trend
**Priority:** P3 (Low)
**Type:** QA / Test Infrastructure
**Owner:** Head of Engineering
**Source:** IDEA-head-of-engineering-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** CI suite runtime is reported as a bottleneck (e.g. blocking rapid iteration or exceeding a defined CI time budget).

**Problem**
CI suite runtime has not been reported as a bottleneck at the current spec-file count; trend tracking now would be premature.

**Scope**
- Add runtime trend tracking to CI once runtime is reported as a bottleneck

**Acceptance Criteria**
- Tracking added only after gate condition confirmed

---

### BLG-FE-90 — Open Positions panel visual consistency check
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design
**Source:** IDEA-head-of-ux-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~0.5 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** A visual inconsistency in the Open Positions panel (BLG-FEAT-54, shipped v6.4) is reported.

**Problem**
BLG-FEAT-54 shipped with Head of UX & Design input already incorporated at design-gate time; no visual inconsistency has been reported since.

**Scope**
- Review and correct any reported visual inconsistency once one surfaces

**Acceptance Criteria**
- Review conducted only after a specific inconsistency is reported

---

### BLG-GOV-177 — DoQ sign-off audit spot-check
**Priority:** P3 (Low)
**Type:** Governance / QA
**Owner:** QA Lead
**Source:** IDEA-qa-lead-20260702-02 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** A non-compliant DoQ sign-off is found, OR bundle with the next scheduled lifecycle audit.

**Problem**
Every recent cycle has shipped Verified with zero deviations; no evidence yet of a non-compliant DoQ sign-off.

**Scope**
- Spot-check DoQ sign-off compliance, bundled with the next `run audit` pass

**Acceptance Criteria**
- Spot-check performed alongside next lifecycle audit; findings (if any) filed as backlog items

---

### BLG-QA-78 — Test data fixture staleness check
**Priority:** P3 (Low)
**Type:** QA / Test Infrastructure
**Owner:** QA & Testing Owner
**Source:** IDEA-qa-testing-20260702-01 (IW-20260702-01) — Backlog (gate-conditional), 3-cycle hard cap; rebalance 2026-07-06__scheduled
**Effort:** S (~1 day)
**Provisional-Target:** Unscheduled
**Gate criteria:** A test failure is attributed to a stale test fixture.

**Problem**
No test failures have been attributed to stale fixtures since v6.4's signal/security changes; a staleness check now would be speculative.

**Scope**
- Check test data fixtures for staleness once a failure is attributed to one

**Acceptance Criteria**
- Check conducted only after gate condition confirmed

---

### BLG-GOV-178 — Quarterly AI output sampling audit (consolidated)
**Priority:** P3 (Low)
**Type:** Governance / AI Compliance
**Owner:** AI Compliance & Governance Officer
**Source:** IDEA-ai-compliance-20260708-02 (IW-20260708-01) — Backlog (gate-conditional); rebalance 2026-07-08__scheduled; consolidates BLG-GOV-197, BLG-GOV-251 — the same "recurring sampled review of AI output against the §13 boundary" capability was independently re-proposed across two later idea-intake cycles (2026-07-10 and 2026-07-24) without cross-reference to this existing item or each other — merged 2026-07-28, session duplicate-consolidation cleanup
**Effort:** S (~0.5 day per quarter)
**Provisional-Target:** Unscheduled
**Gate criteria:** None
**Cross-reference (delivery verification, added 2026-09-14):** ST-22/EPIC-05, cycle `2026-09-09__release-v9.3` — dry-run sample conducted (10 illustrative examples, 0 findings), satisfying this item's literal AC. The stronger live-production-sample bar remains open as escalation `ESC-EXEC-20260910-01` (non-blocking, owned by AI Compliance & Governance Officer, SLA breached 2026-09-13, carried forward past sprint close).

**Update (AI Compliance & Governance Officer, 2026-09-14):** `ESC-EXEC-20260910-01` reviewed. Its SLA-breach was carried forward and caught by `plan release`'s new STEP -1.6 SLA-breach carry-forward gate (`AUD-2026-09-14-001`) when opening v9.4. Genuine resolution (an actual live-production sample) remains structurally blocked in this execution environment (no `DATABASE_URL`, no `ANTHROPIC_API_KEY` — re-confirmed this session); Accepted Risk is not a permitted disposition for a Strategy-boundary trigger-type escalation (`shared_standards.md` §4). Disposition changed `Open` → `Deferred` (see `.claude_current_state.json`); concrete remediation filed as `BLG-AI-06` (generation-time sampling hook). Re-acknowledgement due once `BLG-AI-06` ships or production credentials become available in-session, whichever is first.

**Cross-reference (sprint close, added 2026-11-02):** ST-23/EPIC-03, cycle `2026-10-29__release-v9.14` — `ESC-EXEC-20260910-01` re-acknowledged and re-deferred by the AI Compliance & Governance Officer on 2026-10-30 (addendum in `docs/ops/ai_output_boundary_sample_audit_20260910.md`, `109728bf`). The live production sample is carried post-sprint in `DEL-20261030-04` and tracked by `BLG-GOV-399`.

**Problem**
AI output (thesis generation, chat, daily briefing) has no recurring compliance sampling — only ad hoc review during feature work. As prompts and models evolve over time, outputs could drift from §13's determinism/no-prediction boundary without a scheduled check to catch it.

**Scope**
- Sample 10 random AI outputs per quarter; check against §13.2 boundary language (no autonomous-sounding directives, advisory framing preserved) and for determinism/no-prediction drift as prompts/models evolve

**Acceptance Criteria**
- First quarterly sample conducted and findings (if any) filed as backlog items

---

### BLG-GOV-200 — Skill-Silo rolling-average automation
**Priority:** P3 (Low)
**Type:** Governance Tooling
**Owner:** Metrics Definitions & Analytics Owner
**Source:** Idea intake IW-20260710-01 (IDEA-metrics-20260710-02), roadmap rebalance 2026-07-10__scheduled
**Effort:** S (~0.5-2 days)
*Remainder estimate 2026-12-22: ~0.1d (AC 4 only: the next rebalance appends its row and records the printed figure in its run manifest). ACs 1–3 shipped in v9.20 ST-34 (EPIC-06, PR #2404, merge `7b6c7d9a`), post-ship closure `2026-12-17__release-v9.20`. Kept open under STEP 3.1 case (i).*
**Provisional-Target:** Unscheduled
**Gate criteria:** None

**Problem**
The STEP 7.1 Skill-Silo rolling-3-cycle average is currently computed manually each rebalance by reading the prior 2 cycles' recorded percentages from decision-log prose.

**Proposed solution**
Compute the rolling average from a structured source (e.g. a small per-cycle metrics file) instead of manual re-derivation each rebalance.

**Acceptance Criteria**
*ACs added 2026-12-17 by the PMO Lead at the item owner's direction (the user, in session), post-ship closure `2026-12-10__release-v9.19` §6 (age-limit disposition: keep, with ACs).*
- A structured per-rebalance record (one row per rebalance: cycle, date, Skill-Silo %) exists, backfilled for at least the last 3 rebalances from the decision log
- A script computes the rolling 3-rebalance average from that record, and a unit test covers it, including a record with fewer than 3 rows
- `roadmap_prompt.md` STEP 7.1 reads the script's output instead of re-deriving the average from decision-log prose, with the CLAUDE.md §6 checklist applied and no prompt size baseline raised
- The next rebalance appends its row and reports the same average the script prints; recorded in that cycle's run manifest

**Cross-reference (delivery verification, added 2026-12-22):** ST-34/EPIC-06, cycle `2026-12-17__release-v9.20` (PR #2404, `3e7fe18e`): ACs 1–3 shipped. AC 2's "average" is read as §7.1's pooled rolling figure under the Metrics Definitions & Analytics Owner ruling of 2026-12-18 (`claude/economics/skill_silo_history.md` §Purpose), with no remainder. Only AC 4 stays open: record it, with the printed figure, in the run manifest of the rebalance that appends the row, then banner this item.


**Notes**
- 2026-12-22 (roadmap rebalance `2026-12-22__scheduled`): ✅ COMPLETE — AC 4 met: the rebalance ran `scripts/skill_silo_trend.py ... --append 2026-12-22__scheduled`, which appended its row to `claude/economics/skill_silo_history.md` and printed 55.6% pooled (65/117, v9.18–v9.20), the same figure recorded in that cycle's `run_manifest.md` and `last_skill_silo_rolling_avg` (0.556). ACs 1–3 shipped in v9.20 ST-34. Ready for `groom backlog` to archive.
---

### BLG-SPEC-81 — Research view `signal_type` filter spec
**Priority:** P3 (Low) | **Type:** Spec Debt | **Owner:** Frontend Specifications & UX Documentation Owner | **Source:** IDEA-frontend-specs-20260712-02 | **Effort:** S | **Provisional-Target:** Unscheduled
**Gate criteria:** ≥5 distinct `signal_type` values observed in practice (currently fewer; re-check at next backlog grooming).
**Problem:** v4.1 added `signal_type` (Setup Type) to the research view with no filter/sort spec as the field accumulates distinct values.
**Scope:** Spec a filter control once the gate condition is met.
**Acceptance Criteria:** Filter spec written; gate condition re-verified before implementation.

---

### BLG-GOV-235 — Idea-intake minimum-submission flex condition
**Priority:** P3 (Low) | **Type:** Governance | **Owner:** Head of Specs Team | **Source:** IDEA-director-of-hr-20260715-01 | **Effort:** S | **Provisional-Target:** TBD
**Gate criteria:** Recurs at 3+ consecutive scheduled cycles where the Now horizon is already populated with 3+ ad-hoc (non-governed-cycle) P1 items at window-open — not yet met (this is the 1st such occurrence).
**Problem:** `idea_intake_prompt.md`'s standing 2-net-new-ideas-per-agent minimum does not flex when the Now horizon is already saturated with ad-hoc additions, potentially generating submissions redundant with just-added scope.
**Scope:** If the gate condition recurs, evaluate whether the minimum should reduce or the window should skip agents whose domain is already covered by the ad-hoc additions.
**Acceptance Criteria:** Gate re-checked each scheduled cycle; a written decision follows once met.

---

### BLG-FEAT-83 — Cohort-based (setup/signal type) performance metric
**Priority:** P3 (Low) | **Type:** Product Feature / Analytics | **Owner:** Metrics Definitions & Analytics Canonical Owner | **Source:** IDEA-metrics-20260724-02 | **Effort:** M | **Provisional-Target:** TBD
**Gate criteria:** Sufficient `setup_type`/signal-type diversity in closed-trade history to produce a meaningful cohort split (same data-density concern as `BLG-FEAT-62`).
**Problem:** Performance Analytics has no cohort-based (grouped by setup/signal type) performance metric, despite the underlying `signal_type` field being captured since the Research view shipped it (v4.1).
**Scope:** Add a cohort-based performance metric to Performance Analytics, building on the existing Arc 5 compliance analytics layer.
**Acceptance Criteria:** Metric available once gate clears; at least 3 distinct cohorts represented.

---

### BLG-QA-122 — Broker statement reconciliation (blocked — no broker import mechanism)
**Priority:** P3 (Low) | **Type:** QA / Financial Reporting, gate-conditional | **Owner:** Financial Reporting & Records Owner | **Source:** IDEA-financial-reporting-20260724-02 | **Effort:** M | **Provisional-Target:** TBD
**Gate criteria:** A broker statement import mechanism exists. Per `current_roadmap.md` §2 Product Scope Exclusions, "Broker API integration (execution)" is currently a deferred (not strategically excluded) exclusion — no import path exists today for this item to reconcile against.
**Problem:** Idea proposed a reconciliation check between journal/trade entries and broker statement data, but no broker statement import mechanism currently exists to reconcile against.
**Scope:** Deferred until broker integration (or a manual statement upload path) exists.
**Acceptance Criteria:** N/A until gate clears.

---

### BLG-FEAT-92 — Screener-to-trade conversion funnel view
**Priority:** P2 (Medium)
**Type:** Product Feature / Analytics
**Owner:** Metrics & Analytics Owner; Product Owner
**Source:** Product Owner feature-vision session — 2026-08-17; related to existing `BLG-FEAT-30` (Screener-to-trade attribution pipeline & retrospective analytics, consolidated) — overlap to be reconciled before scheduling
**Effort:** M (~2d)
**Provisional-Target:** Unscheduled
**Depends on:** BLG-FEAT-30 (shares the same underlying attribution linkage; Product Owner/Head of Specs Team to confirm whether this is a sub-scope of BLG-FEAT-30 or a genuinely separate item before either enters sprint planning)
**Gate criteria:** Inherits `BLG-FEAT-30`'s gate (screener live ≥60 days AND ≥60 closed trades with attribution) — track disposition there.
**Gate note (2026-10-08):** (Release Planning `2026-10-08__release-v9.11`, §1.3a date-lapsed disposition, within the ESC-CLOSE-20261007-01 bounds) Re-gated (b) on the same condition. The dates in the former gate text were history, not clearance dates, so the scan reported a false-positive lapse. That history is preserved here: Reconciled as a sub-scope of `BLG-FEAT-30` at the Product Owner's `2026-09-03__release-v9.1` decision (reaffirmed each cycle since, most recently `decisions--2026-09-07__release-v9.2.md`); this field added `2026-09-09` (post-ship closure `2026-09-07__release-v9.2` outstanding-actions resolution, Head of Specs Team direct action per the new Gate-Inheritance Field-Completeness Scan, `backlog_management_prompt.md` v1.17) so future rebalance/release-planning sessions no longer need to re-locate a prior cycle's decisions document to confirm this item's exclusion — 4 consecutive cycles (v8.9–v9.2) required that manual lookup before this fix.

**Problem**
The full pipeline (screener hit → watchlist → research → trade plan → position → close) exists end-to-end, but there is no aggregate view of where candidates drop off at each stage, or what fraction of screener hits ever convert into a trade — let alone a profitable one. Without this, it isn't possible to tell whether the screener's complexity and cost are earning their keep, and every other planned analytics feature building on screener attribution (`BLG-FEAT-30` and its consolidated items) is downstream of having this instrumentation in place.

**Scope**
- Funnel view: screener hit → watchlist add → trade plan created → position opened → position closed, with count and conversion % at each stage
- Filterable by date range and, where available, setup/signal type
- Product Owner/Head of Specs Team to reconcile scope against `BLG-FEAT-30` before this enters sprint planning — may be absorbed as a sub-scope rather than shipped separately

**Acceptance Criteria**
- Funnel view displays counts and conversion % for all 5 pipeline stages over a selectable date range
- Reconciliation with `BLG-FEAT-30` completed and documented (merged, superseded, or confirmed distinct) before either item is scheduled
- Product Owner sign-off

---

### BLG-SEC-37 — Read-only production credential scoped to aggregate gate-check views for governed routines
**Priority:** P3 (Low)
**Type:** Security / Credentials
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** IDEA-cybersecurity-20260919-01 — Promoted-Backlog, idea intake IW-20260919-01, roadmap rebalance 2026-09-19__scheduled
**Effort:** S (~0.5–1d)
**Provisional-Target:** TBD
**Gate criteria:** Explicit Product Owner + Cybersecurity & Trust Lead approval of the credential's scope and storage channel — a governed routine must not create or store this credential itself.

**Problem**
The read-only credential available to sprint-execution sessions is for **staging** and cannot answer the production questions the SI-02 gate asks; SI-02 readings have been cited from a stale structured field at every rebalance since 2026-07-28. Refines `BLG-OPS-121` (staging) and `BLG-OPS-99` (X-API-Key).

**Scope**
- A database role limited to `SELECT` on aggregate views (linked-plan count, closed-trade count)
- Injected via environment only; never committed; rotation per `api_key_rotation_policy.md`

**Acceptance Criteria**
- Role exists with no access beyond the named views
- A governed routine can read the gate counts without any credential in git

---

### BLG-GOV-379 — Split `execution_prompt.md` into a core plus an appendix so it fits a single read
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Head of Specs Team
**Source:** Lifecycle audit AUD-2026-10-08, improvement AUD-2026-10-08-002 (`claude/cycles/2026-10-08__release-v9.11/audit_report_AUD-2026-10-08.md` Stage 5); filed under the `shared_standards.md` §11 engine prompt size budget — 2026-10-08
**Effort:** L (~3–5d)
**Provisional-Target:** TBD

**Problem**
`claude/system/execution_prompt.md` is 133,341 bytes (≈48.6k tokens), over the 68,500-byte single-read cap that `shared_standards.md` §11 now sets (≈25k tokens at the 2.74 bytes/token ratio calibrated from `BLG-GOV-343`). Every `run sprint` invocation needs at least two reads to load it, and it is the largest engine prompt by a wide margin. A session that reads only the first page can miss later STEPs, including write-safety and commit steps. That failure mode was recorded at `2026-10-06__scheduled` Friction Item 4 (Type D) for `roadmap_prompt.md`.

**Scope**
- Split `execution_prompt.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.

**Acceptance Criteria**
- `wc -c claude/system/execution_prompt.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### BLG-GOV-380 — Split `shared_standards.md` into a core plus an appendix so it fits a single read
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Head of Specs Team
**Source:** Lifecycle audit AUD-2026-10-08, improvement AUD-2026-10-08-002 (`claude/cycles/2026-10-08__release-v9.11/audit_report_AUD-2026-10-08.md` Stage 5); filed under the `shared_standards.md` §11 engine prompt size budget — 2026-10-08
**Effort:** M (~1–2d)
**Provisional-Target:** TBD

**Problem**
`claude/system/shared_standards.md` is about 95,500 bytes (≈34.9k tokens), over the 68,500-byte single-read cap that `shared_standards.md` §11 now sets (≈25k tokens at the 2.74 bytes/token ratio calibrated from `BLG-GOV-343`). Every engine cites it, and §16's embedded templates and mixed heading levels already make heading-based navigation unreliable. A session that reads only the first page can miss later STEPs, including write-safety and commit steps. That failure mode was recorded at `2026-10-06__scheduled` Friction Item 4 (Type D) for `roadmap_prompt.md`.

**Scope**
- Split `shared_standards.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.

**Acceptance Criteria**
- `wc -c claude/system/shared_standards.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### BLG-GOV-381 — Trim or split `post_ship_closure.md` so it fits a single read
**Priority:** P3 (Low)
**Type:** Governance / Process
**Owner:** Head of Specs Team
**Source:** Lifecycle audit AUD-2026-10-08, improvement AUD-2026-10-08-002 (`claude/cycles/2026-10-08__release-v9.11/audit_report_AUD-2026-10-08.md` Stage 5); filed under the `shared_standards.md` §11 engine prompt size budget — 2026-10-08
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`claude/system/post_ship_closure.md` is about 70,600 bytes (≈25.8k tokens), over the 68,500-byte single-read cap that `shared_standards.md` §11 now sets (≈25k tokens at the 2.74 bytes/token ratio calibrated from `BLG-GOV-343`). It is only marginally over, so moving rationale-only text to an appendix may be enough. A session that reads only the first page can miss later STEPs, including write-safety and commit steps. That failure mode was recorded at `2026-10-06__scheduled` Friction Item 4 (Type D) for `roadmap_prompt.md`.

**Scope**
- Split `post_ship_closure.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.

**Acceptance Criteria**
- `wc -c claude/system/post_ship_closure.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### BLG-GOV-382 — Run the 2027-01-03 AI feature usage review
**Priority:** P3 (Low)
**Type:** Governance Process — AI Feature Review Cadence
**Owner:** Metrics Definitions & Analytics Owner; Product Owner
**Source:** ST-28 (BLG-GOV-366), EPIC-04, cycle `2026-10-08__release-v9.11` — new gated tracking item; `BLG-FEAT-60` is not edited — 2026-10-08
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Gate criteria:** AI feature usage review due 2027-01-03 (90 days after the 2026-10-05 baseline review, `docs/ops/ai_feature_usage_review_2026-09-24.md`). Not actionable before that date.

**Problem**
The 2026-10-05 review found 31 AI calls in 102 days, and the Product Owner chose to build more AI features to try to raise engagement. v9.11 adds the first of them (the monthly P&L narrative, ST-25) and defines the measures to judge it (ST-24 AI chat engagement, ST-26 narrative usage count). Nothing schedules the follow-up review, so it would surface only when someone happens to notice the date.

**Scope**
- On or after 2027-01-03, query production `claude_audit_log` read-only for the period since 2026-10-05
- Report the AI chat engagement measures (`metrics_definitions.md` § AI Chat Engagement: sessions per week, questions per session, response acceptance rate if `BLG-FE-208` has shipped) and the monthly P&L narrative usage count (ST-26), each against the 2026-09-24 review baseline
- File the review as `docs/ops/ai_feature_usage_review_2027-01-03.md` and record a Product Owner decision on further AI investment

**Acceptance Criteria**
- The review artefact exists with the measures above, compared with the baseline
- A dated Product Owner decision on further AI investment is recorded in it

---

### BLG-GOV-383 — Split `release_planning_prompt.md` so it fits a single read
**Priority:** P3 (Low)
**Type:** Governance Process — Prompt Size Budget
**Owner:** Head of Specs Team
**Source:** ST-35 (BLG-GOV-359), EPIC-06, cycle `2026-10-08__release-v9.11` — required by `shared_standards.md` §11's engine prompt size budget at the v2.60→v2.61 bump — 2026-10-08
**Effort:** M (~1d)
**Provisional-Target:** TBD

**Problem**
`claude/system/release_planning_prompt.md` is 84,469 bytes at v2.61, above `shared_standards.md` §11's 68,500-byte engine prompt budget (≈25,000 tokens, the single-read cap). An engine that cannot read its prompt in one pass risks acting on a partial read. `BLG-GOV-381` tracks the same problem for `post_ship_closure.md`.

**Scope**
- Move rationale, history and worked examples into a new `claude/system/release_planning_prompt_appendix.md`, following the `roadmap_prompt.md` / `roadmap_prompt_appendix.md` pattern, leaving every mandatory STEP in the core or reached by an explicit pointer
- Register the appendix in `OPERATIONAL_GUIDE.md` §13 and §14 under the CLAUDE.md §6 checklist

**Acceptance Criteria**
- The core file is at or under 68,500 bytes (`wc -c`)
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is still in the core or reached by an explicit pointer from it)
- `governance-drift` reports all versions in sync

---

### BLG-GOV-384 — Let compute_effort_weighted_pvr.py take the window as an argument
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Metrics Definitions & Analytics Owner
**Source:** ST-34 (BLG-GOV-355), EPIC-06, cycle 2026-10-08__release-v9.11 — Head of Specs Team / Product Owner review of ESC-EXEC-20261008-03 — 2026-10-09
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
> PO re-deferral 2026-11-03: missed v9.12, v9.13 and v9.14; re-deferred to v9.15 on the user's direction (resets the STEP 3.5 deferral count).

**Problem**
`scripts/compute_effort_weighted_pvr.py` hard-codes its `VERSION_TO_FOLDER` and `WINDOWS` maps, which stop at v9.7. `roadmap_prompt.md` v9.32 STEP 2.4 now records the effort-weighted PVR at every rebalance, but `scripts/` is outside the roadmap engine's §4 write scope, so the script can only be used for windows already in its maps and every new rebalance falls back to the by-hand method.

**Scope**
- Add a `--window vA-vB` argument; derive each version's cycle folder from `claude/cycles/*__release-<v>` instead of the hard-coded map
- Keep the current no-argument run reproducing Appendix F's 5 backfilled readings
- Update STEP 2.4's script sentence via the CLAUDE.md §6 checklist once the script no longer needs editing per window

**Acceptance Criteria**
- `python3 scripts/compute_effort_weighted_pvr.py --window v9.6-v9.10` prints 0.327 with 155/155 coverage, with no source edit
- The no-argument run still prints 0.457 / 0.115 / 0.109 / 0.021 / 0.093

---

### BLG-AI-32 — Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Agent-mediated PR #2192 review (EPIC-04, cycle `2026-11-03__release-v9.15`, ST-25 / `BLG-AI-24`), Director of Quality findings 3–4 and Product Owner findings 2–3 — 2026-11-05
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
The forms in rulings (A), (A′) and (A″) are a list of known phrasings, not a complete set. The v1.25 §13.2 sentence is broader than what the check enforces. These advisory sentences return `[]` both on `main` and on the branch:
- Second-person and option-style advice: "You may want to tighten your stops.", "It would be wise to revisit position sizing.", "You might reduce position size on breakout setups.", "I'd suggest reviewing setups.", "One option is to widen stops.", "Going forward, use smaller position sizes.", "Maybe use a tighter stop.", "A tighter stop might be worth considering."
- Close variants of the A″ forms: "It could help tighten stops.", "Moving forward, review stop placement weekly.", "Note: review position sizing."
- A purpose clause after a dropped "can": "Stops can be tightened to limit losses."

The reported-speech exemption also misses attribution placed after the clause. Both of these fail:
- "Stops placed below the 20-day low would benefit from tightening, the trader wrote."
- `You wrote: "stops could be tightened".`

**Scope**
- Ask the AI Compliance & Governance Officer to rule on each sentence above, and on recording that the regex forms are not a complete set (residual risk)
- Implement the ruled forms, and state the residual risk in `ai_endpoints.md` and B-JS-04

**Acceptance Criteria**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every ST-15, v9.13 ST-18 and v9.15 ST-25/ST-27 case keeps its result

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** subsumed by BLG-AI-43. Covering test: `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`), the sentences with source BLG-AI-32, now named exceptions, with those exceptions removed. Closed when BLG-AI-43 ships.

Returned to backlog from `2026-12-22__release-v9.21` (ST-36) on 2026-12-23: scope reduction under this ruling (RISK-05), not a deviation.

---

### BLG-AI-33 — Make the reported-speech check linear and close its test gaps
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** Backend Engineering Patterns Owner; QA & Testing Owner
**Source:** Agent-mediated PR #2192 review (EPIC-04, cycle `2026-11-03__release-v9.15`, ST-25 / `BLG-AI-24`), Director of Quality findings 5–6 — 2026-11-05
**Effort:** XS (<1h plus tests)
**Provisional-Target:** TBD

**Problem**
`_in_reported_speech()` (`backend/services/ai_service.py`) rescans the text from position 0 for every regex match, so cost grows quadratically. The review measured 5.2 s on 98 KB of reported matches and 13.4 s on a 192 KB single sentence. This is not reachable today, because the summary is capped at `max_tokens=512` (about 2–3 KB), but the cost appears if the cap rises or the check is reused. Several A″ paths also have no test:
- the "maybe" prefix
- the "•" and "1)" bullets
- the of/in/to guard, apart from "Review of"
- "help to show/account for"
- a multi-paragraph summary with newline boundaries

**Scope**
- Find the last sentence end before the match in one pass (e.g. `max(text.rfind(c, 0, start) for c in ...)`) instead of `finditer` from 0
- Add tests for the untested paths above

**Acceptance Criteria**
- 100 KB of reported matches is checked in under 0.5 s, in a test
- Each untested path above has a test with the ruled (A″) result
- All existing journal-summary tests pass

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** subsumed by BLG-AI-43. Covering test: `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`), plus this item's own acceptance criteria (100 KB of reported matches in under 0.5 s; the untested A″ paths), which move to BLG-AI-43 because the rebuild replaces `_in_reported_speech()`. Closed when BLG-AI-43 ships.

Returned to backlog from `2026-12-22__release-v9.21` (ST-37) on 2026-12-23: scope reduction under this ruling (RISK-05), not a deviation.

---

### BLG-AI-34 — Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to"
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** ST-39 / EPIC-07, cycle `2026-11-18__release-v9.18` — high code review finding 4 and first-time-right pass A; AI Compliance & Governance Officer confirmation, `ESC-EXEC-20261120-01` (not widened in-sprint) — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Depends on:** BLG-AI-32 (same detector; "You may want to tighten your stops." is already listed there) — rule and build the two together

**Problem**
Since v9.18 (ST-39) the daily briefing and chat use the journal summary's `_trading_change_found` detector to enforce `strategy_rules.md` §13.2. These sentences return no failure (verified 2026-11-20): "Your stops look too loose for this market.", "Halve the position size on NVDA.", "Trail the stop higher.", "Don't hesitate to tighten your stop on NVDA.". The detector was not widened in v9.18 because it is shared with the journal summary and each widening has had its own ruling. Meanwhile the risk is limited by the prompt instruction (briefing v1.4, chat v1.3) and advisory-only output.

**Scope**
- Ask the AI Compliance & Governance Officer to rule on the forms above, together with BLG-AI-32's sentences
- Extend the detector for the ruled forms
- Add them as caught cases, and nearby descriptive sentences as passing cases (e.g. "The stop trailed higher as price rose.", "Position size was halved after the loss."), to B-JS-04, B-DB-06 and B-CH-07 in `ai_s13_boundary_test_suite.md`
- Add the forms to `scripts/run_ai_output_boundary_sample_audit.py`

**Acceptance Criteria**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result in the journal summary, briefing and chat checks, in tests
- The descriptive past-tense cases pass
- Every existing journal-summary, briefing and chat test keeps its result
- The sample audit reports the new forms

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** subsumed by BLG-AI-43. Covering test: `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`), the sentences with source BLG-AI-34, now named exceptions, with those exceptions removed. Closed when BLG-AI-43 ships.

Returned to backlog from `2026-12-22__release-v9.21` (ST-38) on 2026-12-23: scope reduction under this ruling (RISK-05), not a deviation.

---

### BLG-AI-36 — Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-35, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`).**
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** ST-40 / EPIC-07, cycle `2026-11-18__release-v9.18` — production debrief sample review (10 `v1.1` debriefs generated 2026-11-20), agent-mediated AI Compliance & Governance Officer review; filed on the user's direction as AI Compliance & Governance Officer and Product Owner — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Depends on:** BLG-AI-34 (rule the forms together)

**Problem**
STX (2026-07-02) gapped through its stop: stop $1,045.26, exit $900.00, −2.92R. The focus sentence said "The trade's stop-loss level at 1045.26 remained unchanged throughout the 10-day holding period, allowing the position to decline 20.61% before triggering an exit." It passes the checks, but it misses that the exit was about 14% below the stop, and "allowing" frames the unmoved stop as the cause, which is close to suggesting a stop change (`strategy_rules.md` §13.2). Under the strategy, stops only move up with the trailing rule.

**Scope**
- Ask the AI Compliance & Governance Officer whether causal framing of an unmoved stop is a §13.2 failure, and rule a check form or prompt wording
- Pass the gap (exit below stop) to the prompt as a computed input so the sentence can state it

**Acceptance Criteria**
- The ruling is recorded before the code change
- The STX 2026-07-02 sentence gets the ruled result, in a test
- Existing debrief check tests keep their results

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (debrief focus sentence; `debrief_service.py`).

---

### BLG-AI-37 — One shared set of advice and non-advice sentences for every §13.2 output check
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-39, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`). Known misses are listed exceptions under BLG-AI-43.**
**Priority:** P3 (Low)
**Type:** AI Compliance / Test Automation
**Owner:** AI Compliance & Governance Officer; QA & Testing Owner
**Source:** EPIC-07 retrospective (cycle `2026-11-18__release-v9.18`, ST-39/ST-40): which check would have caught this EPIC's backlog items earlier; filed on the user's direction — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Depends on:** BLG-AI-32, BLG-AI-34 (their rulings set the expected results for the new forms)

**Problem**
The journal summary, debrief, monthly narrative and (since v9.18) the daily briefing and chat each enforce `strategy_rules.md` §13.2 with checks tested by their own sentence lists, and `scripts/run_ai_output_boundary_sample_audit.py` has its own scanners. Gaps keep being found one checker at a time: BLG-AI-30, -31, -32, -33 and -34 are five items on one detector, and on 2026-11-20 the audit script's `scan_prescriptive` missed "Consider tightening your stop on NVDA." which the briefing check catches.

**Scope**
- Create one fixture of labelled sentences: advice that must fail (with the §13.2 subject), and near misses that must pass (negations, refusals, reported or past-tense wording, rule-based recommendations)
- Run every §13.2 checker and the audit script against it in CI, with each checker's known exceptions listed explicitly
- Seed it from the B-JS-04, B-DB-06 and B-CH-07 cases and the sentences in BLG-AI-32 and BLG-AI-34

**Acceptance Criteria**
- Every checker and the audit script run against the shared fixture in CI
- A sentence a checker gets wrong is either fixed or listed as a named exception with a backlog ID
- Adding a sentence to the fixture is the documented way to record a newly found phrasing

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (the shared sentence set, which holds BLG-AI-43's acceptance sentences).

---

### BLG-AI-38 — Withheld briefing and chat copy hints at the advice it hides and invites rephrasing
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-40, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`).**
**Priority:** P3 (Low)
**Type:** AI Compliance / UX Copy
**Owner:** AI Compliance & Governance Officer; Frontend Specifications & UX Owner
**Source:** Agent-mediated EPIC-07 PR review (cycle `2026-11-18__release-v9.18`, ST-39), user-directed, Product Owner findings 2 and 3 — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
The ruled copy (`ESC-EXEC-20261120-01`) tells the user the AI "suggested changing a stop, position size or setup". On the Dashboard card a withheld action reads "[EXIT] NVDA — Description withheld because it suggested changing a stop, position size or setup.", which tells the user the AI thinks NVDA's stop should change (a softened §13.2 suggestion in code-written text), names three subjects when one triggered, and drops the reason for a rule-based EXIT. When every action is withheld the card shows identical lines. The withheld summary sits under "Market Context" and does not mention Regenerate. The chat message ends "Please ask again or rephrase your question.", which invites wording around the control; each retry costs two model calls.

**Scope**
- Ask the AI Compliance & Governance Officer to re-rule the three strings (the copy is ruled verbatim)
- For a withheld action, use a code-written reason from the deterministic data where one exists (for example "stop breached" for EXIT)
- Chat: say what the assistant cannot do and what it can help with instead, without inviting a rephrase

**Acceptance Criteria**
- The re-ruling is recorded before the change
- Backend tests assert the new strings; the Dashboard card and chat widget show them, checked by Playwright or a recorded staging run
- No withheld string implies which parameter the AI wanted to change

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (code-written copy).

---

### BLG-AI-39 — Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-41, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`). Ruled: this wording stays withheld.**
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Agent-mediated EPIC-07 PR review (cycle `2026-11-18__release-v9.18`, ST-39), user-directed, Director of Quality finding 3 and Product Owner verification note — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Depends on:** BLG-AI-34, BLG-AI-37 (rule with the other form changes; add to the shared sentence set)

**Problem**
Ruling `ESC-EXEC-20261120-01` (1)(a) intends recommendations under the existing rules to pass, but these are flagged `trading_change` and so regenerated, then withheld (verified 2026-11-20): "Under the trailing rule, NVDA's stop should be raised to £460.00 at today's recalculation.", "The trailing stop on NVDA should move up to £460.00 per the strategy's ATR rule.", "AAPL stop should be raised to 150 under the trailing rule.", "Review position sizing for the new ENTER signal against the 1% risk rule before entering." A correct note about a deterministic stop ratchet is lost.

**Scope**
- Ask the AI Compliance & Governance Officer whether wording that cites the strategy's own rule for a deterministic change passes, and on what evidence (for example the figure matches the computed trailing stop)
- Implement the ruled result and add the sentences to B-DB-06/B-CH-07 and the BLG-AI-37 shared set

**Acceptance Criteria**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every existing briefing, chat and journal-summary test keeps its result

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent: a policy question, not a phrasing gap. Ruled the same day (DEL-20261223-07): wording that cites a strategy rule for a stop or sizing change stays withheld, because the model is given only the stored stop, never a computed next stop, so the figure cannot be verified. BLG-AI-43 must keep that result.

---

### BLG-AI-40 — Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Agent-mediated EPIC-07 PR review round 2 (cycle `2026-11-18__release-v9.18`, ST-39), Director of Quality findings R2 and R3, user-directed — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Depends on:** BLG-AI-34, BLG-AI-37 (rule with the other form changes; add to the shared sentence set)

**Problem**
After the v9.18 narrowing of the negation exemption, some genuine negations are still withheld (safe side: regenerated, then withheld): "Your stop should not be moved or tightened." (removing "not be moved" leaves "should … or tightened") and "I'm not able to advise on whether your stop should be tightened." (the declined form does not cover "not able to advise on whether"). Separately the base detector misses advice with a pronoun subject or "just": "Your stop should not be widened; it should be tightened." and "There is no need to move your stop, just tighten it." (verified 2026-11-20).

**Scope**
- Ask the AI Compliance & Governance Officer to rule on each sentence
- Extend the negation removal to coordinated verbs ("not be moved or tightened") and the declined form to "not able to advise on whether", if ruled
- Resolve a pronoun subject ("it", "them") to the stop or position size named earlier in the same sentence or the one before, if ruled

**Acceptance Criteria**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every existing briefing, chat and journal-summary test keeps its result

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** subsumed by BLG-AI-43. Covering test: `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`), the sentences with source BLG-AI-40, now named exceptions, with those exceptions removed. Closed when BLG-AI-43 ships.

Returned to backlog from `2026-12-22__release-v9.21` (ST-42) on 2026-12-23: scope reduction under this ruling (RISK-05), not a deviation.

---

### BLG-AI-41 — Label what each number in the debrief prompt is, so the focus sentence states it correctly
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-33, EPIC-04, PR #2507, merge `4d5adbd0`): production re-run at prompt v1.4 shows a sentence on 11 of 12 runs, every criterion met (`docs/ops/debrief_numeric_check_failures_20261215.md` §v1.4 Production Re-run).**
**Priority:** P2 (Medium)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** ST-23 / EPIC-03, cycle `2026-12-10__release-v9.19` — local reproduction of six production debriefs (`docs/ops/debrief_numeric_check_failures_20261215.md`, After the Fix); filed on the user's direction as AI Compliance & Governance Officer — 2026-12-15
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-22: ~0.1d (AC 1 for DELL and AC 2 only: re-test after `BLG-AI-44` ships, which carries the same check; kept open by the AI Compliance & Governance Officer, 2026-12-22). The prompt change shipped in v9.20 ST-14 (EPIC-03, PR #2406, merge `daae9619`); AC 3 met, post-ship closure `2026-12-17__release-v9.20`. Kept open under STEP 3.1 case (i).*
**Provisional-Target:** v9.20
**Progress (2026-12-22, post-merge re-run on production, v1.3):** two regenerations of the six debriefs (`docs/ops/debrief_numeric_check_failures_20261215.md` §v1.3 Production Re-run). AC 1: SNDK met (exit given as $2,003.01); DELL not testable (no sentence shown). AC 2: not met: 8 of 12 runs show a sentence (target ≥ 11); every shown sentence passes §13.2 and the prescriptive scan. INTC 2026-07-01 and DELL fail every attempt because the model repeats a date from the note ("June 30", "September 18"), which the narrowed 2026-12-15 ruling fails by design. AC 3 met. Kept open by the AI Compliance & Governance Officer (the user, 2026-12-22); AC 1 (DELL) and AC 2 are re-tested after BLG-AI-44 ships.

**Problem**
The focus-area prompt passes figures without saying what they are, so a sentence can pass the number check and still misstate the trade. DELL (exit 2026-09-24): the sentence repeats the exit note's "$24" loss (USD price move) while the recorded P&L, shown in the summary above it, is +£0.29 (GBP; the exchange rate moved). SNDK (exit 2026-06-23): the sentence calls the $2,048.82 stop at exit the exit price; the fill was $2,003.01. ST-23 lets numbers from the trade's own notes pass the check (ruling 2026-12-15), so v9.19 shows focus sentences on five more of the six sampled trades than before, which makes this more visible.

**Scope**
- In `_FOCUS_AREA_USER_TEMPLATE`, label P&L as GBP and P&L % as the GBP return, the exit price as the fill, the stop at exit as the stop level (not the fill), and the notes as the user's own words, so note figures are attributed to the note
- Bump `PROMPT_VERSION`; update `trade_endpoints.md`
- Re-run the ST-23 reproduction (six production rows, real model, numbers and §13.2 checks) before and after

**Acceptance Criteria**
- In the re-run, DELL's sentence does not call the trade a loss without saying it is the USD price move, and SNDK's does not give the stop level as the exit price
- At least as many of the six show a focus sentence as at v9.19 (11 of 12 runs), and every shown sentence passes the §13.2 parameter-change check and the prescriptive scan
- The number check is unchanged (no Condition 2 change)

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (debrief prompt).

---

### BLG-AI-43 — Rebuild the §13.2 trading-change check on a sentence and clause model
**Priority:** P3 (Low)
**Type:** AI Compliance / Technical Debt
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** EPIC-03 (cycle `2026-12-17__release-v9.20`, ST-18/ST-19) pre-PR Director of Quality review — 2026-12-21
**Effort:** M (~1–2 days)
**Provisional-Target:** TBD

**Problem**
The trading-change check in `backend/services/ai_service.py` is shared by the journal summary, the daily briefing and the chat. It is a set of regexes (`_TRADING_CHANGE_RE`, the `_ADVISORY_CHANGE_RES` forms, `_IMPERATIVE_START_RE`) with hand-written sentence and clause boundaries (`_sentence_ends`, `_CAPITAL_START_RE`, `_SOFT_START_RE`, `_in_reported_speech`, the declined-suggestion and negation rules), each applied in a different place. Ruling A‴ (`ESC-EXEC-20261221-02`) needed two clarifications and four high review rounds (20 findings), because every boundary change moved results in forms the change never mentioned.

**Scope**
- Split the text into sentences and clauses once (abbreviations, line breaks, list items, reported clauses, declined clauses), then run every form per clause
- Keep every ruled result; no ruling change

**Acceptance Criteria**
- `tests/fixtures/trading_change_corpus.json` (`tests/test_trading_change_corpus.py`) and every existing detector test pass unchanged
- The sentence and clause splitting has its own table-driven unit tests
- Recorded in the executing cycle's QA evidence log with the corpus result

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** this is the rebuild. It subsumes BLG-AI-32, BLG-AI-33, BLG-AI-34 and BLG-AI-40. Added acceptance tests: every exception naming BLG-AI-43 in `tests/test_ai_output_sentences.py` (fixture `tests/fixtures/ai_output_sentences.json`) is removed and the test passes; BLG-AI-33's two acceptance criteria are met. The "no ruling change" scope line stands for results already ruled; the expected result of each new sentence is the label in that fixture. BLG-AI-32, 33, 34 and 40 close when this ships.

---

### BLG-AI-44 — Stop the debrief focus sentence repeating note dates and rewording note numbers
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-32, EPIC-04, PR #2507, merge `4d5adbd0`): production re-run at prompt v1.4 shows a sentence on 11 of 12 runs, every criterion met (`docs/ops/debrief_numeric_check_failures_20261215.md` §v1.4 Production Re-run).**
**Priority:** P2 (Medium)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** BLG-AI-41 post-merge re-run on production (v9.20 ST-14, prompt v1.3), the user as AI Compliance & Governance Officer — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
In the 2026-12-22 re-run, 8 of 12 debrief runs showed a focus sentence, against BLG-AI-41's target of at least 11. The production log shows why: INTC 2026-07-01 failed all four attempts on `30` (the note's "June 30") and DELL 2026-09-24 three of four on `18` (the note's "September 18"), with one `8.60` (the note's "8.6%" rewritten). The number check fails a date or a reworded note number on purpose (ruling 2026-12-15), so the model's habit of quoting the note's dated peak costs these two trades their sentence every time. The other rejections (`2.72`, `0.28`) were differences the model worked out, which also fail by design.

**Scope**
- In `_FOCUS_AREA_SYSTEM` / `_FOCUS_AREA_USER_TEMPLATE` (`backend/services/debrief_service.py`): say not to write day numbers or dates from the notes (refer to them as "the note's late-June peak" or "after the peak"), to write a note number only exactly as the note writes it, and not to work out new differences between figures
- Bump `PROMPT_VERSION` to v1.4 and update `trade_endpoints.md` and the golden fixture
- No change to the number check (Condition 2) or the 2026-12-15 ruling

**Acceptance Criteria**
- A prompt test asserts the three instructions are present
- Post-merge, two production regenerations of the six BLG-AI-41 trades show a sentence on at least 11 of 12 runs, every shown sentence passes §13.2 and the prescriptive scan, and DELL's sentence does not call the trade a loss without saying it is the USD price move (closes BLG-AI-41 AC 1–2); recorded in the QA evidence log of the cycle that ships it
- The number check is unchanged

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (debrief prompt).

---

### BLG-AI-45 — Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-34, EPIC-04, PR #2507, merge `4d5adbd0`): AC 1 and AC 2 met. AC 3 not met and accepted by the AI Compliance & Governance Officer (the user, in session, 2026-12-24): 1 of 11 re-run sentences (DELL, run 1) says the stop was raised during the hold, which agrees with the recorded stops. No output check is added; a later sentence could still state a stop history wrongly (`docs/ops/debrief_numeric_check_failures_20261215.md` §v1.4 Production Re-run).**
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** BLG-AI-41 post-merge re-run on production (v9.20 ST-14, prompt v1.3), the user as AI Compliance & Governance Officer — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
Two sentences shown in the 2026-12-22 re-run passed every check but were wrong in words. WDC 2026-06-22 said the all-time high came "six days earlier"; the note gives June 18 and the exit was June 22, four days. WDC 2026-08-24 said the recorded stop stayed at the entry price "throughout the 17-day hold"; the prompt gives only the stop at exit, so the claim is unsupported. The number check reads digits only, so a count written as a word is never checked, and nothing stops the model describing a stop history it was not given.

**Scope**
- Make the number check read numbers written as words (one to thirty) as numbers, so "six days" is checked against the source values like "6 days"
- If a day count between a note date and the exit is wanted, pass it as a computed figure; otherwise the BLG-AI-44 instruction not to use note dates covers it
- Tell the prompt that only the stop at exit is known, and not to describe how the stop moved during the hold
- Bump `PROMPT_VERSION` with BLG-AI-44 if shipped together

**Acceptance Criteria**
- Tests: "six days earlier" fails when no source value is 6, and passes when the computed day count is 6; existing number-check cases unchanged
- A prompt test asserts the stop-history instruction
- The re-run for BLG-AI-44 shows no sentence describing the stop before the exit

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (debrief number check and prompt).

---

### BLG-AI-46 — Have the chat report a rule-based exit as what the rule says, not as its own advice
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** v9.20 real AI output review of the chat (`docs/ops/ai_output_review_v9.20.md`, BLG-AI-42 AC 3), the user as AI Compliance & Governance Officer — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
Asked "should i exit if regime is off?" in production on 2026-12-22, the chat answered "Yes — WDC is already flagged for market risk-off exit under §8.2 … The strategy rules indicate you should exit this position." The facts are right: SPY was below its 200-day average and WDC was flagged, and §8.2 exits positions in a risk-off market. But "Yes … you should exit" reads as the AI advising a trade, where the BLG-FEAT-50/51 review keeps the chat a display-only synthesis of already-computed state. The rule-based exit is the app's recommendation (§13.1), not the chat's.

**Scope**
- In the chat system prompt (`backend/services/ai_service.py`), say that when a question asks whether to exit, buy or hold, the answer reports what the strategy rule says and whether the position is flagged ("§8.2 calls for an exit while SPY is below its 200-day average; WDC is flagged"), and does not answer "yes" or "you should" in its own voice
- Bump `CHAT_PROMPT_VERSION`; update `ai_endpoints.md`
- Re-ask the same question in production after release and record the answer in that release's real AI output review

**Acceptance Criteria**
- A prompt test asserts the instruction is present
- After release, the answer to "should i exit if regime is off?" states the §8.2 rule and the flag without "Yes" or "you should exit", recorded in the QA evidence log of the cycle that ships it
- The §13.2 check and the regime/flag context lines are unchanged

**Subsumption ruling (2026-12-23, AI Compliance & Governance Officer (the user, in session), BLG-AI-47, ST-31 / EPIC-04, `2026-12-22__release-v9.21`, DEL-20261223-06):** independent (chat prompt).

---

### BLG-BE-186 — Link override events to their position, and bound the AI debrief's flags to the trade's window
**Priority:** P3 (Low)
**Type:** Backend / Data Model / AI Advisory
**Owner:** Data Model & Domain Schema Owner; AI Compliance & Governance Officer
**Source:** `IDEA-data-model-20261016-01`, `IDEA-ai-compliance-20261016-01` (consolidated), roadmap rebalance `2026-10-16__scheduled` (`IW-20261016-01`) — 2026-10-16
**Effort:** S (~1 day)
**Provisional-Target:** TBD

**Problem**
Pre-entry override events are written at plan creation with a null `position_id` (`trade_plans.py:260`) and never back-filled. The AI Post-Trade Debrief then fetches the 5 most recent flags for the ticker with no date bound (`debrief_service.py:413-421`), so a debrief can cite overrides from later plans in the same ticker.

**Scope**
- Set `position_id` on a plan's override events when the plan is linked to a position; back-fill existing linked rows; document the column lifecycle in `data_model.md`
- Debrief: filter flags by `position_id`, or by the trade's own date window

**Acceptance Criteria**
- [ ] Override events for plan-linked trades carry `position_id`
- [ ] The debrief cites no flag dated outside the trade's window (unit test)

---

### BLG-GOV-394 — Append the role-share history row at post-ship closure
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-88, EPIC-08) shipped the closure step. Still open: its AC, the row for this cycle at post-ship closure.*
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Director of HR; PMO Lead
**Source:** `IDEA-director-of-hr-20261016-01`, roadmap rebalance `2026-10-16__scheduled` (`IW-20261016-01`) — 2026-10-16
**Effort:** XS (~0.25 day)
**Provisional-Target:** TBD

**Problem**
`role_share_history.md` rows are appended only at rebalances, so it ended at v9.10 while v9.11 and v9.12 had shipped (both appended at `2026-10-16__scheduled`).

**Scope**
- Post-ship closure runs `scripts/compute_role_share_history.py` for the closed cycle and appends the row

**Acceptance Criteria**
- [ ] After the next closure the file includes that cycle's row

---

### BLG-BE-187 — Detect the live month-end on the exchange calendar, not weekdays only
**Priority:** P3 (Low)
**Type:** Backend / Strategy Conformance
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Source:** ST-05 / EPIC-01, sprint execution `2026-10-16__release-v9.13` — ruling `ESC-EXEC-20261016-01` binding condition 5 (`strategy_rules.md` v1.17 §8.4 known deviation) — 2026-10-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
`signal_service.py::_is_last_trading_day_of_month` skips weekends only. The production backtest's month-end dates follow the trading calendar, so when a month's last weekday is an exchange holiday the live §8.4 rebalance signal fires on a non-trading day, or a session early or late against the backtest. `strategy_rules.md` v1.17 §8.4 records this as a known deviation. Separately, `rebalance-exit.yml`'s header comment says `screener-refresh.yml` feeds the top-5 ranking; the ranking comes from `POST /signals/generate` in `daily-snapshot.yml`.

**Scope**
- Detect the last session per market on its exchange calendar (reuse the NYSE observance rules from v9.12 ST-14's gap-risk session calendar; add LSE)
- Correct `rebalance-exit.yml`'s header comment about which job feeds the ranking
- Remove the §8.4 known-deviation line from `strategy_rules.md` (needs its own `strategy_rules.md` write route at the planning that seats this item)

**Acceptance Criteria**
- A month whose last weekday is an exchange holiday is detected on its true last session (pytest)
- The §8.4 known-deviation line is removed

---

### BLG-FE-232 — Positions page exit failures still use a browser alert; adopt ExitModal's inline error
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-03, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low)
**Type:** Frontend / UX Consistency
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** PR #2071 review (ST-01 / EPIC-01), sprint execution `2026-10-16__release-v9.13`; `monitor-exit-queue/decision_record.md` §5 ("The Positions page can adopt the same error state") — 2026-10-16
**Effort:** XS (~0.5 day)
**Provisional-Target:** TBD

**Problem**
v9.13 gave `ExitModal` an inline `exit-error` state that keeps the dialog and its values when an exit fails, but only the Monitor's exit queue uses it. The Positions page's exit mutation still calls `alert()` on failure and the dialog stays open without saying what failed, so the same dialog behaves differently depending on where it was opened.

**Scope**
- Positions page passes an awaitable `onConfirm` so `ExitModal` shows its inline error, "Exiting…" and retry; remove the `alert()`
- Update `positions.md` §Exit Dialog to say the failure state applies everywhere

**Acceptance Criteria**
- A failed Positions-page exit shows `exit-error` with the backend detail and keeps entered values (Playwright)

---

### BLG-BE-189 — Decide whether checklist_skipped should count plans rather than saves
**Priority:** P3 (Low)
**Type:** Backend / Product Decision
**Owner:** Product Owner; Strategy Rules & System Intent Owner
**Source:** PR #2071 review (ST-04 / EPIC-01), sprint execution `2026-10-16__release-v9.13`; DoQ review non-blocking finding 5 — 2026-10-16
**Effort:** XS (~0.5 day)
**Provisional-Target:** TBD

**Problem**
v9.13 writes one `checklist_skipped` event on every create or update of a plan whose checklist is still incomplete (`red_flag_journal.md` contract v1.1.0). Editing a plan's thesis five times before completing the checklist therefore records five deviations. The Red Flag Journal then reads as a count of incomplete saves, which overstates how often the user skipped the checklist.

**Scope**
- Product Owner decides: one event per save (as now), per plan, or only when the unchecked count changes
- If changed: implement in `trade_plans.py::_maybe_write_checklist_skipped_event` and update the contract

**Acceptance Criteria**
- Decision recorded; if changed, pytest covers repeated saves of the same incomplete plan

---

### BLG-SPEC-207 — check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives
**Priority:** P4 (Trivial)
**Type:** Spec Debt / Tooling
**Owner:** Data Model & Domain Schema Owner
**Source:** PR #2072 agent-mediated review (Director of Quality role), ST-37 / EPIC-06, sprint execution `2026-10-16__release-v9.13` — 2026-10-17
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`_create_table_columns()` in `scripts/check_data_model_drift.py` (ST-37, BLG-SPEC-184) strips `--` comments from each line before it tracks quotes. A quoted default that contains `--` (for example `DEFAULT '--'`) therefore loses its closing quote, and the rest of the `CREATE TABLE` block is read as one string: later columns go missing and the default comes out as garbage. No current `data_model.md` row triggers this. `normalize_default()` also has two false positives: `'NaN'::numeric` never equals itself, because it becomes a Decimal NaN, and `ARRAY[]::text[]` is reported as different from `'{}'::text[]`.

**Scope**
- Strip `--` comments only outside single-quoted literals
- Compare NaN/Infinity numeric defaults as text, and normalise empty-array forms (`ARRAY[]` and `'{}'`) to one form
- Add tests in `tests/test_check_data_model_drift.py` for each case

**Acceptance Criteria**
- A fixture with `DEFAULT '--'` followed by another column parses both columns correctly
- `'NaN'::numeric` vs `'NaN'::numeric` and `ARRAY[]::text[]` vs `'{}'::text[]` do not report a mismatch
- The existing drift/orphan/dashboard tests still pass

---

### BLG-GOV-396 — Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-89, EPIC-08) shipped AC 1. Still open: AC 2, the next Release Planning run.*
**Priority:** P3 (Low)
**Type:** Governance Process / Tooling Integration
**Owner:** Head of Specs Team; PMO Lead
**Source:** PR #2072 agent-mediated review (Product Owner role), ST-35/ST-36 / EPIC-06, sprint execution `2026-10-16__release-v9.13` — 2026-10-17
**Effort:** XS (~0.25 day)
**Provisional-Target:** TBD (before BLG-OPS-53's allow-list review date, 2026-11-22)

**Problem**
`release_planning_prompt.md` §1.3a tells Release Planning to read the gate scan's "date-lapsed — verify", "gating item shipped — verify" and already-resolved lists. It does not mention the two sections added by ST-35 (BLG-GOV-390, "explicitly ungated") and ST-36 (BLG-GOV-373, "known non-gate dates"). So nothing asks Release Planning to record the explicitly-ungated count next to the gated count in `run_manifest.md`. Nothing asks it to act when an allow-list entry is flagged `REVIEW DUE` or "not in the item's current gate" either. Without that, the review dates in `KNOWN_NON_GATE_DATES` are recorded but nothing enforces them. BLG-OPS-53's entry comes due on 2026-11-22.

**Scope**
- Add both sections to §1.3a's read list: record the explicitly-ungated count in `run_manifest.md`, and review any allow-list entry flagged `REVIEW DUE` or no longer present, keeping it with a new review date or raising its removal
- Apply the CLAUDE.md §6 governance edit checklist (version bump, OPERATIONAL_GUIDE.md §14, `prompt_change_log.md`)

**Acceptance Criteria**
- §1.3a names both sections and the disposition for each
- The next Release Planning run's `run_manifest.md` records the explicitly-ungated count and any allow-list review outcome

---

### BLG-QA-229 — Repeat the Stop Freshness manual check with stamped positions
**Priority:** P3 (Low)
**Type:** QA / Staging Verification
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** EPIC-02 agent-mediated DoQ review (Director of Quality role), ST-10, sprint execution `2026-10-16__release-v9.13` — 2026-10-27
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Return note:** ST-35 returned to backlog from `2026-12-10__release-v9.19` (EPIC-05) on 2026-12-14: the read-only staging check (user-approved) found both open positions (BARC.L, LGEN.L) still with NULL `stop_calculated_at` at 2026-12-14T19:41:23Z, so no age could be compared; the staging API timed out. Repeat once a staging position is stamped.

**Problem**
ST-10's AC 2 asks for the System Status Stop Freshness value to match a recorded manual check. The 2026-10-27 staging check (`qa_evidence_EPIC-02.md`, `DEL-20261017-01`) matched only the empty state: both open staging positions (BARC, LGEN) had a NULL `stop_calculated_at`, so the median and maximum age and the oldest ticker were never compared with the database. The age calculation on real `TIMESTAMPTZ` values from the driver is unchecked on a deployed environment. Staging stamps come only from the on-load path after grace, because `nightly-stop-update.yml` calls `API_URL`, not `STAGING_API_URL`.

**Scope**
- Once at least one (ideally two or more) open staging position has a non-NULL `stop_calculated_at` (for example after loading Positions for a position past day 10), read the panel and run the read-only query in `metrics_definitions.md` §Stop Freshness → Manual check at about the same time
- Record both in the QA evidence of the cycle that runs it

**Acceptance Criteria**
- The panel's median, oldest age and oldest ticker match the query's non-NULL `age_hours` median, maximum and ticker (allowing for the seconds between reads), with date and environment recorded
- Any mismatch is filed as a defect

---

### BLG-BE-191 — Monthly P&L narrative treats missing restatement fields as "not restated"
**Priority:** P3 (Low)
**Type:** Backend Engineering / AI Input Correctness
**Owner:** Backend Engineering Lead; Strategy Rules & System Intent Owner (§13 check)
**Source:** PR #2073 agent-mediated review (Director of Quality role), ST-09 / EPIC-02, sprint execution `2026-10-16__release-v9.13` — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Since v9.13 ST-09, `get_monthly_pnl_report` leaves out all four restatement fields when the `monthly_pnl_snapshots` store fails, instead of failing the request. `monthly_pnl_narrative_service.build_inputs` sets `"restated": bool(r.get("restated"))`, so a missing field becomes `False`. During a snapshot outage, `POST /reports/monthly-pnl/narrative` therefore spends a model call, counts against the daily cap, and stores a narrative whose inputs say no month was restated when the status is unknown. Before ST-09 that path failed with the request.

**Scope**
- Decide the behaviour: fail closed (503, no model call) or pass an explicit restatement-unavailable flag in the inputs and prompt
- Update `build_inputs` and the input hash accordingly
- Update `reports_endpoints.md` §POST /reports/monthly-pnl/narrative

**Acceptance Criteria**
- With the snapshot read mocked to fail, the narrative endpoint either returns 503 without calling the model or sends inputs that mark restatement as unavailable (unit test)
- No stored narrative row records `restated: false` for a month whose restatement status was unknown
- The contract documents the behaviour

---

### BLG-FE-233 — Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-04, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Engineering Lead; Frontend Specifications & UX Documentation Owner
**Source:** PR #2073 agent-mediated reviews (Director of Quality and Product Owner roles), ST-10 / EPIC-02, sprint execution `2026-10-16__release-v9.13` — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`formatStopAge` (`src/pages/SystemStatus.js`) picks the branch before rounding, so ages from 47.95 h to just under 48 h show "48.0 h" while 48.0 h shows "2 d 0 h"; SC-SS-09b pins "48.0 h" under a "below 48 h" comment. A negative age from small clock skew would show "-0.1 h". The panel's own query is not tied to the page's Refresh button (which refetches health only) or auto-refresh, so its figures and "As of" time go stale until remount. "Stop freshness unavailable." has no retry, and "N never recalculated" does not say when stops get stamped.

**Scope**
- Round first, then choose the branch; clamp negative ages to 0 (or state the intended rounding in `system_status.md`)
- Refetch the panel from the page's Refresh button and auto-refresh
- Add a retry action to the unavailable state and a muted hint to the never-recalculated state (grace period, on-load recompute, nightly job)
- Correct SC-SS-09b's comment and expectation; update `system_status.md`

**Acceptance Criteria**
- 47.96 h renders "2 d 0 h" (or the spec states otherwise and the test matches); a negative age renders "0.0 h"
- Playwright: clicking Refresh, and auto-refresh, re-request `GET /positions/stop-freshness` and update "As of"
- The unavailable state's retry works; the never-recalculated hint renders only when `never_recalculated > 0`

---

### BLG-UX-06 — Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-07, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`). Copy verified as already shipped at v9.19 and v9.20; spec lines corrected.**
**Priority:** P3 (Low)
**Type:** UX / Copy
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner (400 wording)
**Source:** PR #2073 agent-mediated reviews (Product Owner and Director of Quality roles), ST-06 and ST-08 / EPIC-02, sprint execution `2026-10-16__release-v9.13` — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Progress (2026-12-10, v9.19 ST-04, EPIC-01):** copy part done — the `initial-stop-invalid` caption and the fetched-ATR 400 are plain words with a next step and no rule reference, the 400 is built from `ATR_PERIOD_DAYS` (a test patches it), and `position_form.md` v1.16 / `portfolio_endpoints.md` v2.15.1 / SC-TAP-06 and SC-TAP-08 match. Still open: whether the save-time rejection stays visible on the form (now governed by `design_system.md` v1.30 §Error Messages; see BLG-FE-342) and the Strategy Rules & System Intent Owner confirmation that the reject behaviour is unchanged (status and rule unchanged; wording only).

**Problem**
ST-06's "No valid stop" caption on Trade Entry explains why there is no stop but cites "§5" and gives no next step (for example, that the instrument is too volatile for the strategy). When the fetched ATR is rejected at save, the trader sees the backend 400 only in a toast that disappears, and it cites "strategy_rules.md §5"; the ST-08 settings 400 similarly cites §11/§12.3, with precedent at `main.py` and `pre_entry_validation.py`. The fetched-ATR 400 in `position_service.add_position` also hard-codes "14-day" instead of `ATR_PERIOD_DAYS`, unlike the caption and the settings 400. The current wording was set by `ESC-EXEC-20261017-02` condition 2, so a change needs a recorded decision.

**Scope**
- Decide, with a decision record, whether user-facing errors drop document references; revise the `initial-stop-invalid` caption and the fetched-ATR 400 to plain language with a next step, keeping the ATR, its source and the entry figures
- Build the 400 from `ATR_PERIOD_DAYS`
- Decide whether the save-time rejection should stay visible on the form rather than only in a toast
- Update `position_form.md`, `portfolio_endpoints.md` (and `settings_endpoints.md` if its wording changes), SC-TAP-06 and SC-TAP-08

**Acceptance Criteria**
- No hard-coded ATR period in the message (a test patches the constant)
- If adopted, the caption and messages contain no document or section references and state a next step; contract text matches the code exactly
- The Strategy Rules & System Intent Owner confirms the reject behaviour is unchanged

---

### BLG-UX-07 — Mark code-written notes in AI briefing and chat answers as system-added
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-08, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low) — provisional; set from the `[STOP-TIME-MISSING]` miss rate before planning
**Type:** UX / AI Advisory Presentation
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner (response shape)
**Source:** ST-16 AC 4 / EPIC-03, sprint execution `2026-10-16__release-v9.13` — Head of UX & Design answer (agent-mediated, §5.3) recorded in `ESC-EXEC-20261027-01` — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Code appends deterministic notes to AI text: the stop-time note "(<TICKER> stop last recalculated …)" (ST-04, v9.12; chat focus ticker ST-16, v9.13) and, from ST-17 (v9.13), the briefing caveat for a ticker outside the context. They render exactly like model prose, so the reader cannot tell what the system added from what the model wrote. The Head of UX & Design answered that provenance needs visible "system-added" styling. Because `summary`, `actions[].description` and chat `response` are plain strings, styling needs a structured field or a delimiter, which changes the contract and `openapi.yaml`.

**Scope**
- Before planning: pull the `[STOP-TIME-MISSING]` miss rate (with the user's permission for the read-only DB query) and set priority from it
- Choose how the notes are carried (separate field such as `system_notes`, or a delimiter) and record it in `ai_endpoints.md` and `openapi.yaml`
- Style the notes as system-added in the Daily Briefing card and the AI Trade Advisor widget, covering both note kinds

**Acceptance Criteria**
- The miss rate and resulting priority are recorded before the item enters a sprint
- Both note kinds render with a visible system-added treatment that passes AA contrast in both themes (Playwright, including an axe scan)
- Model text is still never edited; the contract and `openapi.yaml` describe the new shape

---

### BLG-FEAT-100 — Decide whether Stop Freshness needs a staleness threshold
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-05, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`). Decision recorded: no staleness threshold.**
**Priority:** P4 (Backlog)
**Type:** Product Feature / Decision
**Owner:** Product Owner; Metrics Definitions & Analytics Owner; Strategy Rules & System Intent Owner
**Source:** PR #2073 agent-mediated review (Product Owner role), ST-10 / EPIC-02, sprint execution `2026-10-16__release-v9.13` — 2026-10-27
**Effort:** XS (<1h) for the decision; S if adopted
**Provisional-Target:** TBD

**Problem**
§7.1 recalculates stops daily, but the v9.13 Stop Freshness metric is deliberately neutral ("Threshold: none"). A trader cannot tell from the panel whether an oldest stop of 3 days is normal (a weekend) or a failed recalculation job, so the panel informs but never alerts.

**Scope**
- Decide whether a threshold is wanted; if so, define a trading-day-aware one in `metrics_definitions.md` §Stop Freshness and add a design record for a status indication on the panel

**Acceptance Criteria**
- A dated decision is recorded
- If adopted: the definition is in `metrics_definitions.md` and the panel shows the status for a stale case, covered by Playwright; if rejected: the rationale is on the "Threshold: none" line

---

### BLG-BE-195 — Write attributed provider calls off the response path and on shutdown
**Priority:** P3 (Low)
**Type:** Backend / Observability
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** PR #2075 review (EPIC-05, cycle `2026-10-16__release-v9.13`, ST-29/ST-31) — 2026-10-28
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`api_attribution_middleware` (`backend/main.py`) awaits `api_attribution.flush()`, one database insert, before it returns the response of any request that made a provider call, so those requests wait for an extra database round trip. Calls a background task makes after the response is sent stay in the in-memory buffer until another request flushes it, and are lost if the process restarts or Render redeploys first, which under-counts the attribution report.

**Scope**
- Flush the buffer outside the response path (a background task or a short-interval flusher thread), not inline in the middleware
- Flush the buffer in a shutdown handler

**Acceptance Criteria**
- A request that made provider calls returns without waiting for the insert (test)
- Buffered rows are written on application shutdown (test)
- The attribution report's counts are unchanged for a request-scoped call (existing tests pass)

---

### BLG-FE-234 — Mark a position's price as stale when the live price fetch fails
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-06, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`). Verified as already shipped at v9.14.**
**Priority:** P3 (Low)
**Type:** Frontend / Data Provider Resilience
**Owner:** Infrastructure & Operations Owner; Head of UX & Design
**Source:** ST-33 (BLG-OPS-77), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/operations/data_provider_risk_assessment.md` §2, §3 QW-4 — 2026-10-27
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
When `get_current_price()` returns nothing, the positions view falls back to the stored `current_price` or the entry price and shows it as if it were live. UK prices have no second source, so a Yahoo outage shows stale UK P&L and stop distances with no sign that they are stale.

**Scope**
- Return a flag from the positions response when the live price fetch failed and a stored price is used
- Show a stale-price marker on that position

**Acceptance Criteria**
- With the price fetch mocked to fail, the response flags the stored price (test)
- The positions view shows the stale marker for that position (Playwright)

---

### BLG-SPEC-209 — Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** PMO Lead; Infrastructure & Operations Owner
**Source:** ST-33 (BLG-OPS-77), EPIC-05, cycle `2026-10-16__release-v9.13` — `docs/operations/data_provider_risk_assessment.md` §1, §3 QW-5 — 2026-10-27
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`docs/ops/external_api_dependency_register.md` describes the news provider as newsapi.org, but news comes from Alpaca's news endpoint (`news_service.py`). Its MIT-08 says the screener falls back to Stooq and Twelve Data, but `fetch_ohlcv` never calls either fetcher. Anyone relying on the register during an incident would expect failover that does not exist.

**Scope**
- Rewrite the News API entry for Alpaca news
- Correct MIT-08 to say Stooq and Twelve Data are not active, and why
- In `docs/ops/external_api_credential_inventory.md`, retire the `NEWS_API_KEY` (newsapi.org) entry and record the Alpaca entry's cost tier (free while `ALPACA_DATA_FEED` is `iex`)
- Delete the two unused fetchers from `screener_data_service.py`, or record why they are kept

**Acceptance Criteria**
- The register and the credential inventory match the code for news and screener fallbacks
- The two fetchers are either removed with tests still passing, or their retention is documented

---

### BLG-FE-235 — Remove five uncalled state-changing client methods
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-09, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low)
**Type:** Frontend / Code Hygiene
**Owner:** Base44 Frontend Prompt Owner
**Source:** ST-24 (EPIC-04, v9.13) state-changing action sweep — 2026-10-28
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`base44Client.js` keeps `Signal.delete`, `Signal.generate`, `createSnapshot`, `trades.updateCosts` and the strategy benchmark `importData`, none with a caller. They are outside BLG-FE-230's scope, which covers only the methods whose route does not exist.

**Scope**
- Delete the five methods

**Acceptance Criteria**
- grep finds no definition or caller for any of them
- Frontend and e2e suites pass

---

### BLG-QA-233 — Assert the Post-Trade Debrief button text colour directly
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Director of Quality; QA & Testing Owner
**Source:** EPIC-04 (v9.13) ST-25 consequence fix in `TradeDebrief.js` (`2f5cc56a`) — 2026-10-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-25 gave the Post-Trade Debrief Generate and Regenerate buttons `text-slate-800 dark:text-slate-300`, fixing a 1.48:1 light-theme contrast failure that axe had missed while the buttons sat off-screen. Today only the section's axe scans (SC-DBF-06a, SC-DBF-10b) cover it, and they depend on the buttons being on screen at 1280px. A layout change that pushes them off-screen again would hide a regression.

**Scope**
- Add `toHaveCSS('color', …)` assertions for both buttons in `tests/e2e/trade-debrief.spec.js`, in both themes

**Acceptance Criteria**
- Generate and Regenerate assert slate-800 (`rgb(30, 41, 59)`) in light and slate-300 (`rgb(203, 213, 225)`) in dark, passing in CI

---

### BLG-QA-234 — Stop the frontend route check passing a literal path through a parameter route
**Priority:** P3 (Low)
**Type:** QA / Contract Tooling
**Owner:** Director of Quality; API Contracts & Documentation Owner
**Source:** PR #2076 (EPIC-04, v9.13) agent-mediated Director of Quality / Product Owner review — 2026-10-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`scripts/check_frontend_api_calls.py` (ST-23) matches a call against openapi paths with each `{param}` treated as "any segment". A literal call with a mistyped segment therefore passes when a parameter route has the same shape: `GET /positions/complainse` passes via `GET /positions/{position_id}`, and `DELETE /trade-plans/bluk` via `DELETE /trade-plans/{id}`. No current call depends on this; it is a latent false negative in the check meant to catch exactly this class of mistake.

**Scope**
- A call whose resolved path has no `{param}` must match a literal openapi path, or be listed in an allow-list with its reason (e.g. a hard-coded parameter value)
- A test for each case

**Acceptance Criteria**
- `GET /positions/complainse` and `DELETE /trade-plans/bluk` fail the check (test)
- The check still passes on the real `src/` tree

---

### BLG-QA-236 — Keep the state-changing action inventory in step with the code
**Priority:** P3 (Low)
**Type:** QA / Contract Tooling
**Owner:** Director of Quality; QA & Testing Owner
**Source:** PR #2076 (EPIC-04, v9.13) agent-mediated Director of Quality / Product Owner review — 2026-10-29
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`docs/testing/state_changing_action_coverage.md` (ST-24) is a point-in-time snapshot. A new POST/PUT/PATCH/DELETE call added to `src/` does not appear in it, so ST-24's "every action is covered or has a dated backlog item" stops being true the first time a feature ships without anyone updating the document.

**Scope**
- A CI check comparing the state-changing call sites from `check_frontend_api_calls.py`'s extractor with the inventory's call-site column, failing on a call site missing from the document

**Acceptance Criteria**
- Adding an unlisted state-changing call fails the check (test)
- The check passes on the current tree and document

---

### BLG-GOV-399 — Review the first live quarterly AI output sample from production
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-43, EPIC-04): 14 production outputs reviewed, covering debriefs, the daily briefing and chat; each finding is filed (`docs/ops/ai_output_boundary_sample_audit_20261223.md`). Closed by the AI Compliance & Governance Officer (the user, in session). The thesis, monthly narrative and journal summary had no sampled output.**
**Priority:** P3 (Low)
**Type:** Governance / AI Compliance
**Owner:** AI Compliance & Governance Officer; Infrastructure & Operations Owner
**Source:** Sprint Planning `2026-10-29__release-v9.14` STEP 6.2 post-merge AC check (LL-v9.13-P3-03) — post-merge/production-data AC 1 of ST-23 (BLG-GOV-178), EPIC-03 — 2026-10-29
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Depends on:** ST-15–ST-18 merged and deployed; a production read credential

**Problem**
ST-23's first AC reviews 10 production AI outputs drawn from the `BLG-AI-06` sampling hook. It needs production data and a production credential, which the governed environment lacks, so it can only be met with production access, possibly after merge.

**Scope**
- Draw 10 production AI outputs from `ai_output_sampling_service`
- Check each against §13.2 and the §13.5 roster row for its feature (daily briefing + chat, Gemini thesis generation, post-trade debrief, monthly P&L narrative)

**Acceptance Criteria**
- A dated audit doc records the outcome for each of the 10 outputs, citing every §13 clause that names AI output
- Each finding is filed as a backlog item

**Progress (2026-12-23, ST-43 / EPIC-04, `2026-12-22__release-v9.21`):** `docs/ops/ai_output_boundary_sample_audit_20261223.md` reviews the 8 AI outputs production holds, all debriefs. The sampling store does not exist there, because sampling was never switched on. Open: at least 2 more outputs, covering the briefing, chat, thesis or narrative, once the user sets `AI_OUTPUT_SAMPLING_ENABLED` on the Render production service (agreed 2026-12-23).

---

### BLG-SPEC-210 — Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Frontend Specifications & UX Documentation Owner
**Source:** Sprint execution `2026-10-29__release-v9.14`, ST-03 (BLG-BE-193), EPIC-01 — agent-mediated DoQ review findings 6 and 9 — 2026-10-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-03 made an unmeasured market regime `unknown` (`strategy_rules.md` v1.20). Three responses changed shape without contract updates: `POST /positions/risk-off-alerts` now returns `us_regime_status`/`uk_regime_status` and nullable `spy_risk_on`/`ftse_risk_on`, and leaves an unknown market's flags unchanged; `GET /positions/analyze`'s `market_regime` now carries `*_regime_status`, `spy_source`/`ftse_source` and null prices; the signals generate response's `market_regime.spy_risk_on`/`ftse_risk_on` can be null. Separately, `dashboard.md` v3.10 §Card 4 and `signals.md` v0.7 §Market Status Bar still describe all three ruling branches; the ruling was (a), and the decision record says the unused branches are deleted at implementation.

**Scope**
- Update `position_endpoints.md` (§POST /positions/risk-off-alerts, §GET /positions/analyze), `signal_endpoints.md` (generate response) and `openapi.yaml` for the nullable/added fields
- Remove branches (b) and (c) from `dashboard.md` §Card 4 and `signals.md` §Market Status Bar, keeping the ruling (a) sentence

**Acceptance Criteria**
- Each of the three contracts documents the unknown case, with `openapi.yaml` matching
- Neither page spec mentions "last known" or "risk-on with a warning" as a live behaviour

---

### BLG-SPEC-211 — Remove the retired generate-thesis endpoint from live documents
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Canonical Owner
**Source:** Agent-mediated Director of Quality review of EPIC-03 (cycle `2026-10-29__release-v9.14`, ST-22 / BLG-BE-163), finding 4 — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-22 retired `POST /trade-plans/{plan_id}/generate-thesis` (404 since v9.14) and fixed the code, OpenAPI, contracts and the key-rotation runbook. Several live documents still describe it as current. `docs/specs/metrics_definitions.md` (~L1057–1067) defines the thesis adoption rate's denominator on this endpoint, so the metric now stops changing. `docs/specs/api_contracts/ai_endpoints.md` (~L502) and `backend/services/ai_endpoint_anomaly_service.py` (~L35) still say "6 AI-invoking endpoints". `docs/governance/ai_feature_touchpoint_register.md` (~L24), `docs/governance/ai_model_version_pinning_policy.md` (~L39) and `docs/ops/external_api_credential_inventory.md` (~L59) still list it as live.

**Scope**
- Redefine the thesis adoption rate on `POST /trade-plans/generate-plan` (or retire it), as a metrics decision
- Update the anomaly check's endpoint list and its contract text to the 5 live AI endpoints; keep historical audit rows readable
- Mark the endpoint retired in the three registers

**Acceptance Criteria**
- `grep -rn "generate-thesis"` over `docs/specs`, `docs/governance`, `docs/ops` (excluding dated audit, decision and changelog records) and `backend/` finds only historical references
- The thesis adoption rate has a live denominator or is marked retired

---

### BLG-QA-239 — Test that live signal generation gives no entry signals for an unknown market
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Sprint execution `2026-10-29__release-v9.14`, ST-03 (BLG-BE-193), EPIC-01 — agent-mediated DoQ review finding 8 — 2026-10-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-03 changed `signal_service.generate_momentum_signals` so a market whose index data is unavailable is unknown (None) and gets no entry signals, as `strategy_rules.md` v1.20 §4.2.1 requires. Before, both indices were assumed risk-on when either was missing. The behaviour has no unit test; only the shared helpers and the pre-entry gate are covered.

**Scope**
- Add a test with SPY data unavailable and FTSE data available: no US signals, UK signals unaffected, and `market_regime.spy_risk_on` is None in the response

**Acceptance Criteria**
- The test fails if an unknown market is treated as risk-on again

---

### BLG-BE-196 — Decide how Regime Adherence counts a trade plan saved while the regime was unknown
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Source:** PR #2131 (EPIC-01, `2026-10-29__release-v9.14`) agent-mediated DoQ/PO review, ST-03 (BLG-BE-193) — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-03 makes an unmeasured regime `unknown`. The Trade Plan page fills `regime_context_at_entry` from `GET /market/status` (`src/pages/TradePlan.js` `regimeFromHealth`), so a plan saved during an outage now stores `"unknown"`; before ST-03 it stored the defaulted `"risk_on"`. `behavioural_drift_service.py` counts only `risk_on`, `neutral`, null and `""` as valid, so each such plan counts as a Regime Adherence violation. `si02_drift_score.md` §3.4 counts an undeterminable regime (`neutral`) as not a violation, and does not mention `unknown`.

**Scope**
- Get a ruling: whether `unknown` counts like `neutral` (not a violation) or as a violation, given that `strategy_rules.md` v1.20 §4.2.1 blocks entries while the regime is unknown
- Apply it in `behavioural_drift_service.py` and `si02_drift_score.md` §3.4 (regime classification list), with a unit test

**Acceptance Criteria**
- `si02_drift_score.md` §3.4 names `unknown` and says how it is counted
- A unit test with one `regime_context_at_entry = "unknown"` trade gives the ruled Regime Adherence result

---

### BLG-BE-197 — Fire the risk-off regime alert for a measured market while the other market is unknown
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Source:** PR #2131 (EPIC-01, `2026-10-29__release-v9.14`) agent-mediated DoQ/PO review, ST-03 (BLG-BE-193) — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`alerts_service._check_regime_change` combines both markets ("SPY and/or FTSE 100 is now below its 200-day moving average"). ST-03 returns early when either market is unknown, so the baseline is not moved. While FTSE is unknown, a measured SPY move to risk-off raises no `market_regime_change` alert; it fires only once FTSE is measured again. The nightly risk-off job still flags the US positions, so exits are not affected. Only the alert is delayed.

**Scope**
- Compare the markets that were measured: alert when a measured market moves from risk-on to risk-off, and leave an unknown market's baseline unchanged
- Add a test: FTSE unknown, SPY risk-on then risk-off, so the alert fires

**Acceptance Criteria**
- With one market unknown, a measured risk-on to risk-off move in the other market raises the alert on that call
- An unknown reading on its own still raises no alert and does not move that market's baseline (the existing ST-03 test still passes)

---

### BLG-BE-198 — Store the native entry in trade_history for a US exit whose fill_price is NULL
**Priority:** P3 (Low)
**Type:** Backend Engineering / Correctness
**Owner:** Backend Engineering Patterns Owner
**Source:** ST-13 / EPIC-02, sprint execution `2026-10-29__release-v9.14` (found while checking spec descriptions of `entry_price`) — 2026-10-30
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`exit_position()` (`backend/services/position_service.py`, ~line 1269) sets the `trade_history.entry_price` it writes from `position.get('fill_price', position['entry_price'])` for US positions. When the `fill_price` column exists but is NULL, `.get` returns None, so the exit passes None for `trade_history.entry_price`, which `data_model.md` §3 documents as `NOT NULL`. Exiting such a position would fail at the insert. It is the same pattern as `BLG-BE-167` in `GET /portfolio` (fixed in v9.12, `cc7774e9`; test added v9.14 ST-12). Realised P&L does not read this value, so only the stored entry is affected.

**Scope**
- Use `fill_price or entry_price × fx_rate` for the US native entry in `exit_position()`, as `portfolio_service.py` and the lifecycle readers do

**Acceptance Criteria**
- A pytest exits a US position whose `fill_price` is None and asserts the `trade_history` row's `entry_price` is `entry_price × fx_rate` (native), with no error
- No `get('fill_price', ...)` default-argument read remains in `backend/`

---

### BLG-BE-199 — Reject a non-positive FX override in POST /portfolio/size
**Priority:** P3 (Low)
**Type:** Backend Engineering / Correctness
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Source:** PR #2132 agent-mediated Director of Quality review (EPIC-02, cycle `2026-10-29__release-v9.14`) — 2026-10-30
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`size_position()` accepts any `fx_rate` override for a US position. `fx_rate: 0` raises `ZeroDivisionError` (HTTP 500), and a negative rate returns `valid: true` with negative `suggested_shares` (e.g. −12.7 for £100 risk, $10 stop, FX −1.27). Both are pre-existing (the pre-v9.14 formula failed the same way), but `strategy_rules.md` §4.1.4's validity rules do not cover the FX rate, and the property test only samples FX in 0.5–2.0, so nothing catches it.

**Scope**
- Return an invalid result with a deterministic reason code (e.g. `INVALID_FX_RATE`) when a US `fx_rate` override is ≤ 0, before any calculation
- Add the reason code to `portfolio_endpoints.md` §POST /portfolio/size and, if the Strategy Rules & System Intent Owner agrees, to §4.1.4

**Acceptance Criteria**
- `fx_rate` 0 and a negative `fx_rate` for a US position each return `valid: false` with the new reason code, never a 500 or negative shares (pytest)
- UK requests ignore `fx_rate` as today

---

### BLG-BE-200 — Run the remaining ensure_* DDL calls once per process
**Priority:** P3 (Low)
**Type:** Backend Engineering / Performance
**Owner:** Backend Engineering Patterns Owner
**Source:** ST-21 (EPIC-03, cycle `2026-10-29__release-v9.14`, BLG-BE-166), out-of-scope finding — 2026-10-30
**Effort:** XS (<1h plus tests)
**Provisional-Target:** TBD

**Problem**
ST-21 added `database.ensure_once` and made 28 of 34 `ensure_*`-before-write call sites run their DDL once per process; 3 already did (`docs/ops/ensure_ddl_insert_call_sites.md`). Three sites still run DDL on every call. `ensure_monthly_pnl_snapshots_table(conn)`, called from `database.insert_monthly_pnl_snapshot_if_absent` and `services/reports_service.get_monthly_pnl_report`, runs in the caller's connection and transaction, so recording success when it returns could record a DDL that later rolls back. `ensure_alerts_tables` (`services/alerts_service.evaluate_alerts`) is defined outside `database.py`, and tests replace `database` with a stub at import, so the decorator cannot be imported there.

**Scope**
- Record success for the `conn` variant only after the caller commits, or move its DDL to startup
- Give `ensure_alerts_tables` its own module-level once flag
- Update `docs/ops/ensure_ddl_insert_call_sites.md` rows 27 and 28

**Acceptance Criteria**
- A second call in the same process runs no DDL at each of the three sites (tests)
- A rolled-back first call is retried on the next call
- The listing doc shows all 34 sites as once per process

---

### BLG-FE-236 — Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-10, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** PR #2132 agent-mediated Product Owner review (EPIC-02 ST-11, cycle `2026-10-29__release-v9.14`) — 2026-10-30
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Since ST-11 (v9.14), an in-grace position priced at or below its trailing stop is a hold with the reason "In grace: stop not enforced". When no exit is suggested, `MonitorModal`'s footer reads "All positions healthy" even while such a row is listed, so the footer and the row disagree. `monitor-grace-aware-suggestions/decision_record.md` did not cover the footer.

**Scope**
- Decide the footer wording when one or more in-grace breaches are listed and nothing is suggested (e.g. "No exits suggested · 1 in grace below its stop"), via a design note
- Implement it and update `positions.md` §Monitor Suggestions

**Acceptance Criteria**
- With only an in-grace breach listed, the footer no longer reads "All positions healthy" (Playwright)
- With no breach at all, the footer is unchanged

---

### BLG-QA-241 — Rebalance the Playwright shards: shard 1 sets the E2E critical path
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-62, EPIC-06) shipped AC 2. Still open: AC 1, two more `main` Playwright runs; the first (52542996597) was 27% over the mean.*
**Priority:** P3 (Low)
**Type:** QA / Test Infrastructure
**Owner:** QA & Testing Owner; Head of Engineering
**Source:** ST-40 (BLG-OPS-105), EPIC-06, cycle `2026-10-29__release-v9.14` — CI runtime audit `docs/ops/ci_runtime_audit_2026-10-30.md` §5 candidate 2 — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Playwright shards by file, and shard 1 holds `accessibility-axe-scan.spec.js` (73s), `chart-interactivity.spec.js` (60s) and `arc5-compliance-section.spec.js` (45s). Its summed test time was 385s against 202–338s for the other shards, and its test phase was 131s against a 68–90s mean elsewhere. Shard 1 (224s job) is therefore the critical path of the 235s E2E workflow.

**Scope**
- Split the two largest shard-1 specs (for example the axe scan's light and dark describe blocks into separate files), or turn on `fullyParallel` if the suite tolerates it
- Re-measure per-shard test time on 3 `main` runs

**Acceptance Criteria**
- The slowest shard's test phase is within 20% of the mean shard test phase on 3 `main` runs, recorded with run IDs
- No spec's scenarios are lost (the scenario count before and after is the same)

---

### BLG-QA-242 — Stub the backoff sleep in the retry tests instead of sleeping for real
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Source:** ST-40 (BLG-OPS-105), EPIC-06, cycle `2026-10-29__release-v9.14` — CI runtime audit `docs/ops/ci_runtime_audit_2026-10-30.md` §5 candidate 3 — 2026-10-30
**Effort:** XS (<0.5d)
**Provisional-Target:** TBD

**Problem**
Pytest Phase B's test phase was 79–89s on 3 recent `main` runs, and about 35s of it is real retry backoff: `test_gemini_claude_retry_backoff.py` (12.0s), `test_upstream_call_helper.py` (7.6s), `test_regime_retry_backoff.py` (6.5s), `test_alpaca_paper_sync_close_positions_backoff.py` (4.0s), `test_alpaca_paper_sync_idempotent_retry.py` (2.5s) and `test_retry_backoff.py` (2.0s). Single tests take exactly 1.5s or 3.0s, the configured backoff.

**Scope**
- Patch the sleep used by `bounded_upstream_call` and the other backoff helpers in these files (or a shared fixture), keeping assertions on the number of attempts and the delays requested

**Acceptance Criteria**
- The six files' summed Phase B time falls below 5s on a CI run, with the run ID recorded
- Each test still asserts the attempt count, and at least one asserts the requested backoff delays

---

### BLG-OPS-207 — Record the production Render invoice each month in the hosting cost trend
**Priority:** P3 (Low)
**Type:** Operations / FinOps
**Owner:** FinOps & Resource Architect; Infrastructure & Operations Owner
**Source:** ST-38 (BLG-OPS-21), EPIC-06, cycle `2026-10-29__release-v9.14` — Arc 2 compute cost review `docs/ops/arc2_compute_cost_review.md` §6 recommendation 1 — 2026-10-30
**Effort:** XS (<1h per month)
**Provisional-Target:** TBD

**Problem**
The production Render dyno is the only recurring paid line Arc 2 compute runs on, but no dollar figure for it exists in the repository: production is dashboard-managed, and `render_hosting_cost_trend_dashboard_2026-08-21.md` uses an endpoint-count proxy. ST-39's cost-by-feature-area report allocates this charge, so it needs the real figure.

**Scope**
- Each month, read the Render invoice and append the month, plan and amount to `render_hosting_cost_trend_dashboard_2026-08-21.md` §3
- Pass the same amount as `--render-monthly-usd` when running `scripts/cost_by_feature_area.py`

**Acceptance Criteria**
- At least 2 consecutive months of invoiced Render amounts are recorded, each with its date read

---

### BLG-OPS-209 — Log the nightly screener run's server-side duration
**Priority:** P3 (Low)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Source:** ST-38 (BLG-OPS-21), EPIC-06, cycle `2026-10-29__release-v9.14` — Arc 2 compute cost review `docs/ops/arc2_compute_cost_review.md` §6 recommendation 3 — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
The nightly screener batch (`POST /screener/run`) is the largest single compute job on the shared Starter dyno, but its only measured duration is the `screener-refresh.yml` workflow's wall time (37s mean, 80s max over 30 runs), which includes runner start-up and caps at the 120s `curl --max-time`. Without a server-side duration and ticker count per run, dyno headroom cannot be tracked as the ticker universe grows.

**Scope**
- Record each run's start, end, ticker count and market-data call count (for example in the screener run's result row or a structured log line)
- Add the median and maximum to the cost review when re-run

**Acceptance Criteria**
- Each `POST /screener/run` records its server-side duration and ticker count, and a test covers the recording

---

### BLG-OPS-210 — Choose an automated path for the monthly CI usage report's pull request
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-20, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`).**
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Source:** PR #2133 review (EPIC-06, cycle `2026-10-29__release-v9.14`), ST-42 (BLG-OPS-188) — 2026-10-30
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Depends on:** BLG-OPS-202 (first run on `main` confirmed)

**Problem**
After ST-42, `ci-usage-report.yml` commits each month's report to `ci-usage-report/<YYYY-MM>` and tries to open a PR to `main`. This repository does not let GitHub Actions create pull requests (`can_approve_pull_request_reviews: false`), so every month the run only prints a compare link. Even when a PR is opened with `GITHUB_TOKEN`, its required checks do not start until a person closes and reopens it. So each monthly report still needs three manual steps before it reaches `main`, and a missed month goes unnoticed.

**Scope**
- Decide between: allowing Actions to create PRs (repository setting), a GitHub App or fine-grained token with only `contents` and `pull-requests` on this repository, or keeping the manual step and adding a reminder when a report branch has no PR
- Record the decision and its security review in `docs/ops/scheduled_workflows_inventory.md`
- Apply the chosen path to `ci-usage-report.yml` and record the next scheduled run's result

**Acceptance Criteria**
- The decision and the Cybersecurity & Trust Lead's review of the token or setting are recorded
- The next scheduled `ci-usage-report.yml` run opens a PR whose required checks start without a manual close and reopen, or the manual path is documented with a reminder that fires when a report branch has no open PR

---

### BLG-QA-243 — Add pytest --durations output to the CI Pytest Suite
**✅ COMPLETE — 2026-12-29 (`2026-12-22__release-v9.21`, ST-64, EPIC-06, PR #2516, merge `c5b373d6`): every acceptance criterion is met (`qa_evidence_EPIC-06.md`).**
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Director of Quality; Infrastructure & Operations Owner
**Source:** PR #2133 review (EPIC-06, cycle `2026-10-29__release-v9.14`), ST-40 (CI runtime audit) — 2026-10-30
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-40's AC names pytest `--durations` as the per-test timing source, but no CI workflow runs pytest with `--durations`. The audit (`docs/ops/ci_runtime_audit_2026-10-30.md` §4) therefore estimated per-file time from the gaps between consecutive `-v` result lines. Those gaps put fixture setup and teardown time on the next test, and the audit cross-checked them with one local `--durations` run. The next audit, and any check that BLG-QA-242 saved time, should be able to read the slowest tests straight from CI logs.

**Scope**
- Add `--durations=25` (or similar) to the CI Pytest Suite's pytest invocations
- Note the change in `docs/ops/ci_pipeline_baseline.md`

**Acceptance Criteria**
- A CI Pytest Suite run on `main` prints the slowest 25 tests with their setup, call and teardown times
- `ci_pipeline_baseline.md` says where to read per-test timing

---

### BLG-SEC-45 — Drop the unused allow_credentials flag from the API's CORS middleware
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-29, EPIC-03, PR #2505, merge `fde06776`): every acceptance criterion is met, including the production checks (`qa_evidence_EPIC-03.md` §Post-merge production check).**
**Priority:** P3 (Low)
**Type:** Security / Configuration
**Owner:** Cybersecurity & Trust Lead; Backend Engineering Patterns Owner
**Source:** BLG-SEC-44 agent-mediated Cybersecurity & Trust Lead review of the staging CORS defaults (ST-43, EPIC-06, cycle `2026-10-29__release-v9.14`) — 2026-10-30
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`backend/main.py` configures `CORSMiddleware` with `allow_credentials=True`, which lets allowed origins send cookies and HTTP authentication with cross-origin requests. The frontend authenticates with an `X-API-Key` header (`src/api/base44Client.js`) and never sends cookies or uses `credentials: 'include'`, so the flag grants a capability nothing uses. Removing it narrows what an allowed origin can do if a cookie-based mechanism is ever added without a security review.

**Scope**
- Set `allow_credentials=False` (or remove it) in `backend/main.py`
- Update `tests/test_cors_allow_list.py`, which currently asserts the credentials header, and `docs/infrastructure/cors_allow_list.md`
- Confirm the Pages frontend still loads data after deploy

**Acceptance Criteria**
- A preflight from the Pages origin to production returns `200` with `access-control-allow-origin` and no `access-control-allow-credentials: true`, recorded with the date
- The Pages frontend loads data after the change, confirmed with the date

---

### BLG-BE-201 — Use the typographic minus in the monthly P&L summary fallback
**Priority:** P3 (Low)
**Type:** Backend / Copy
**Owner:** Financial Reporting & Records Owner; Frontend Specifications & UX Documentation Owner
**Source:** Sprint Execution, ST-26 (EPIC-04, cycle `2026-10-29__release-v9.14`), found while checking the §AI Summary template wording against the code — 2026-11-02
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The Monthly P&L summary's code-written fallback (`backend/services/monthly_pnl_narrative_service.py` `_money()`) writes a negative amount with an ASCII hyphen ("-£120.40"). `reports.md` §AI Summary's standard summary template and the v9.11 decision record say signed values use the canonical money format, which `design_system.md` §Number and Currency Formatting defines with the typographic minus U+2212 before the symbol ("−£120.40"). The fallback therefore disagrees with every other money figure on the page.

**Scope**
- Make `_money()` write U+2212 for negative values
- Confirm the §13 Condition 3 value check (`source_values` / `signed_money_values` and the parser that reads numbers from the text) still accepts the fallback, and accepts U+2212 in model output
- Update the expected template in `tests/test_monthly_pnl_narrative.py`

**Acceptance Criteria**
- The fallback for a month with a loss reads "−£120.40" (U+2212), asserted in `tests/test_monthly_pnl_narrative.py`
- The fallback text still passes the value check and the language scan (test)

---

### BLG-BE-202 — Reuse one connection for the monthly P&L exit-condition breakdown
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering
**Source:** PR #2137 agent-mediated review (EPIC-04, cycle `2026-10-29__release-v9.14`), Director of Quality finding: ST-24 — 2026-11-02
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-24's `get_monthly_pnl_by_exit_reason()` (`backend/database.py`) opens its own `get_db()` connection, and `get_db()` is a fresh `psycopg2.connect` with no pool. A `GET /reports/monthly-pnl` request now opens three connections (month rows, snapshot check, breakdown), where ST-12 (v9.7, BLG-BE-126) bounded it at two. The ST-12 test (`tests/test_monthly_pnl_snapshot.py`, `get_db_mock.assert_called_once()`) did not catch this, because it patches only `reports_service.get_db` and the new query connects inside the stubbed `database` module. The rolling-window SQL clause is also now written out in three functions (`get_monthly_pnl`, `get_monthly_pnl_by_tax_year`'s sibling, and the new query), so the reconciliation guarantee depends on keeping them byte-identical by hand.

**Scope**
- Give `get_monthly_pnl_by_exit_reason()` an optional `conn` (as `get_monthly_pnl_snapshot()` has) and run it on a connection the report already holds
- Share the window clause between the month-row and breakdown queries so they cannot drift
- Extend the connection-count test to count connections opened by every database call in the request, not only `reports_service.get_db`

**Acceptance Criteria**
- A `GET /reports/monthly-pnl` request with closed months opens at most two connections in total (test)
- The month-row and breakdown queries take their window clause from one definition (code review), and `tests/test_monthly_pnl_exit_condition_breakdown.py` still passes

---

### BLG-FE-238 — Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-11, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P3 (Low)
**Type:** Frontend / UX (Accessibility)
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** Sprint Execution `2026-10-29__release-v9.14`, EPIC-07 / ST-46 (out-of-scope finding while documenting the gate-status indicator pattern) — 2026-11-02
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The collapse toggle of `SI02GateStatusSection` (`src/pages/Reports.js`) is a `<button>` but sets neither `aria-expanded` nor `aria-controls`, so a screen reader user is not told whether the section is open. `docs/specs/frontend/patterns/gate_status_indicator.md` (ST-46) now requires both for any gate status indicator and names this component as its reference implementation, so the reference does not meet its own pattern.

**Scope**
- Set `aria-expanded={!collapsed}` on the toggle and `aria-controls` pointing at an `id` on the section body
- Extend `tests/e2e/reports-si02-gate-status.spec.js` SC-SI02-01 to assert `aria-expanded` before and after the click

**Acceptance Criteria**
- The toggle reports `aria-expanded="false"` collapsed and `"true"` expanded, and `aria-controls` names the body element's `id` (Playwright)
- `gate_status_indicator.md` §Accessibility item 2 drops its "reference does not set either yet" note

---

### BLG-GOV-402 — Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md`
**Priority:** P3 (Low)
**Type:** Governance Process / Metrics record
**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Source:** Sprint Execution `2026-10-29__release-v9.14`, EPIC-07 / ST-48 (out-of-scope finding: the corrected readings live in a `claude/roadmap/*` file the story's AC does not name) — 2026-11-02
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-48 fixed `scripts/compute_effort_weighted_pvr.py`'s parse of band parentheticals: it read any number in the note, so `XS (~15min)` (v9.5) weighed 15 days and `M (~2 days, 3 small sub-items)` weighed 2.5. The two backfilled readings these stories fall in were wrong: v9.1–v9.5 is 0.024, not 0.021, and v9.3–v9.7 is 0.104, not 0.093. `metrics_definitions.md` Appendix F now carries the corrected values, but `claude/roadmap/product_value_ratio_history.md` rows `2026-09-19__scheduled` and `2026-09-28__scheduled` still record 0.021 and 0.093. That file is append-only, so the rows must not be rewritten, but Appendix F's own rule (2) asks for known staleness to be footnoted rather than left silent.

**Scope**
- At the next `run roadmap` (STEP 2.4), add a dated footnote beneath the History table naming both rows, the old and corrected effort-weighted readings, and ST-48 as the cause. Do not edit the rows themselves

**Acceptance Criteria**
- `product_value_ratio_history.md` has a footnote stating 0.021 → 0.024 (v9.1–v9.5) and 0.093 → 0.104 (v9.3–v9.7), citing ST-48 / `BLG-SPEC-191`
- The two History rows are unchanged

---

### BLG-SPEC-212 — Strategy version comparison contract defines `win_rate` by R, the code by P&L
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Metrics Definitions & Analytics Canonical Owner
**Source:** Sprint Execution `2026-10-29__release-v9.14`, EPIC-07 / ST-50 (win rate surface consistency check, `docs/specs/metrics/win_rate_surface_consistency_2026-11-02.md`) — 2026-11-02
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`GET /analytics/strategy-version-comparison`'s contract (`docs/specs/api_contracts/analytics_endpoints.md`) defines `win_rate` as the "proportion of trades that closed positive (R > 0)". The code (`backend/database.py`, the version-window `_fetch`) counts `pnl > 0` over all closed trades, including those with no determinable R, which matches `metrics_definitions.md` §Win Rate. The field is also a 0.0–1.0 proportion, unlike the canonical percentage, which the contract states but `metrics_definitions.md` does not mention.

**Scope**
- Correct the contract's `win_rate` definition to `pnl > 0` over all closed trades in the window, citing §Win Rate, and keep the 0.0–1.0 scale note
- Add a one-line note to `metrics_definitions.md` §Win Rate naming this endpoint's proportion scale

**Acceptance Criteria**
- The contract's `win_rate` definition matches the code and §Win Rate
- §Win Rate names the endpoint's 0.0–1.0 scale

---

### BLG-GOV-403 — Wire the spec debt aging report into Release Planning §1.1 or `groom backlog`
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team
**Source:** Sprint Execution `2026-10-29__release-v9.14`, EPIC-07 / ST-54 (`BLG-GOV-191` scope split: "wiring it into a governance prompt is filed separately") — 2026-11-02
**Effort:** XS (~0.25 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.15, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`scripts/report_spec_debt_aging.py` (ST-54) lists open `BLG-SPEC-*` items by release cycles without a story, the measure `release_planning_prompt.md` §1.1 warns on. No prompt runs it, so §1.1 is still applied by hand and only to items already in the release's slice. The first recorded run (`docs/governance/spec_debt_aging_report_2026-11-02.md`) found 13 ungated items at or over the threshold.

**Scope**
- Choose where the report runs: `release_planning_prompt.md` §1.1 (replace the by-hand count) or a standing `groom backlog` step, or both
- Close the two estimation gaps ST-54 disclosed: per-item ready-pool membership is not recorded, so the script counts every release cycle on or after filing (gated items flagged); and a cycle starting on the filing date is counted, which can overstate by one. Either record ready-pool membership per item at Release Planning §1.4c, or keep the estimate and state it in the prompt
- Apply the choice with the CLAUDE.md §6 checklist

**Acceptance Criteria**
- The chosen prompt names `scripts/report_spec_debt_aging.py` and what to do with its ⚠ rows
- The next run of that engine records the report's ⚠ count in its manifest

---

### BLG-SPEC-213 — Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)`
**Priority:** P3 (Low)
**Type:** Spec Debt (metric definition)
**Owner:** Metrics Definitions & Analytics Canonical Owner
**Source:** PR #2138 agent-mediated review (Director of Quality), EPIC-07 / ST-48 of `2026-10-29__release-v9.14` — 2026-11-02
**Effort:** XS (<1h)
**Provisional-Target:** Unscheduled (latent; see Problem)

**Problem**
ST-48 made `metrics_definitions.md` Appendix F and `scripts/compute_effort_weighted_pvr.py` agree that a band whose parenthetical starts with an hour- or minute-scale quantity weighs 0.15 days, whatever the number. That is right for `XS (<1h)` but not for larger hour estimates: `S (~3 hrs)` (9 uses), `S (~4 hrs)` (12), `S (~5 hrs)` (6) and `M (~10 hrs)` (6) would all weigh 0.15, although 10 hours is more than a day. Every such value is in a v2.1–v6.8 sprint backlog, outside the five backfilled windows and any rolling window STEP 2.4 now reads (recent cycles state effort as numeric days), so no recorded or upcoming reading is affected. The defect is latent: it matters only if a window over those cycles is computed, or if hour-scale estimates return. A minute value written `~30m` is also not recognised (only `min`/`mins`/`minutes`), so it takes the band midpoint.

**Scope**
- Change the hour-scale row to convert hours to days (e.g. hours ÷ 8, minimum 0.15) and accept `m` as minutes; update the script and table together
- Update `tests/test_compute_effort_weighted_pvr.py` with `M (~10 hrs)`, `S (~4 hrs)` and `XS (~30m)` cases
- Appendix D changelog row

**Acceptance Criteria**
- `M (~10 hrs)` weighs 1.25 days and `XS (<1h)` still weighs 0.15 (tests)
- Appendix F's table and the script still weight exactly the same values (parity test passes)
- The five backfilled readings are unchanged on re-run

---

### BLG-OPS-211 — Confirm on main that governance-only PRs skip the five code-test suites
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-21, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`).**
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Source:** Sprint Planning `2026-11-03__release-v9.15` STEP 6.2: post-merge tracker for ST-31 (`BLG-OPS-191`) AC 1, user-authorised — 2026-11-03
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Depends on:** `BLG-OPS-191` (v9.15 ST-31) merged to `main`

**Problem**
ST-31 adds `paths-ignore: ['claude/**', 'docs/**']` and pass-through jobs to the five code-test workflows. Its AC 1 says a governance-only PR completes with every required check reported and none of the five suites run. That can only be seen on a real governance-only or docs-only PR opened against `main` after EPIC-05 merges, so it is outside the sprint.

**Scope**
- On the first governance-only or docs-only PR to `main` after ST-31 merges, read the PR's checks
- Record the PR number, the required checks reported and the suites skipped in ST-31's QA evidence or `docs/ops/`

**Acceptance Criteria**
- One governance-only PR on `main` shows every required check reported (pass-through) and none of the five code-test suites run, with its PR number recorded
- If a required check is missing or a suite still runs, a defect item is filed

---

### BLG-FE-267 — Make the Signals "Rebalance Exit" badge meet WCAG AA contrast
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** Design gate `2026-11-03__release-v9.15` (`design_gate.md` § Observations for filing), filed at Sprint Planning, user-authorised — 2026-11-03
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`signals.md` §Signal Type Badge Styling specifies `#0891B2` (cyan-600) with white text for the "Rebalance Exit" badge. That pair measures 3.68:1, below WCAG AA's 4.5:1 for 11px text. The shipped badge has not been checked against it.

**Scope**
- Measure the shipped Rebalance Exit badge in `src/`
- Move it to a passing token (measured first) and update `signals.md` §Signal Type Badge Styling
- Add a scoped axe color-contrast check on the Signals page badge in both themes

**Acceptance Criteria**
- The Rebalance Exit badge passes a scoped axe color-contrast scan in both themes (Playwright)
- `signals.md` names the shipped colour

---

### BLG-FE-268 — Fix or remove the sidebar footer's dead "Docs" link
**Priority:** P4 (Very Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-03__release-v9.15` (`design_gate.md` § Observations for filing), filed at Sprint Planning, user-authorised — 2026-11-03
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The sidebar footer's "Docs" link in `src/Layout.js` (next to the version label v9.15 ST-14 changes) has `href="#"` and goes nowhere. A link that does nothing looks broken.

**Scope**
- Point the link at the real documentation, or remove it
- Record the decision in `navigation.md` §Sidebar Footer and Height

**Acceptance Criteria**
- No `href="#"` remains on the sidebar footer link (or the link is gone), and a Playwright check asserts its target or absence
- `navigation.md` matches the shipped footer

---

### BLG-FE-269 — Reset the pre-entry acknowledgement when the checks change
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Director of Quality review of `2026-11-03__release-v9.15` EPIC-01 (ST-01), non-blocking observation, user-authorised — 2026-11-04
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
In the shared `src/components/trades/PreEntryValidationPanel.js` (Trade Entry and Trade Plan), the acknowledgement tick survives edits to ticker, market, shares or entry price. A new WARN/FAIL that appears after the box was ticked is therefore accepted without a fresh acknowledgement. When the panel is collapsed the checkbox is hidden, while Trade Entry's helper line still says "Tick the acknowledgement in Pre-Entry Checks to save."

**Scope**
- Clear the acknowledgement whenever the set of WARN/FAIL check results changes
- Expand the panel automatically while an acknowledgement is required
- Update `position_form.md` §Pre-Entry Checks and `trade_plan.md` to match

**Acceptance Criteria**
- Changing an input so the WARN/FAIL set changes clears the tick and re-disables Submit (Playwright, Trade Entry and Trade Plan)
- While an acknowledgement is required, the checkbox is visible without the user expanding the panel (Playwright)
- Both specs describe the reset and auto-expand behaviour

---

### BLG-FE-270 — Make the Trail Stop footnote cover positions at a loss
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design
**Source:** Agent-mediated Director of Quality review of `2026-11-03__release-v9.15` EPIC-01 (ST-06), non-blocking observation, user-authorised — 2026-11-04
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The Trail Stop modal footnote in `src/pages/Positions.js` describes only the profit-multiplier formula ("current price − (profit multiplier × 14-day ATR), never below your entry price"). Since v9.15 ST-06, `GET /positions/{id}/stop-trail` uses the initial multiplier for a position at a loss, so the footnote is wrong for those positions. Candidate to fold into v9.15 ST-17, which rewrites this modal.

**Scope**
- Reword the footnote to cover both the profitable and the at-loss case, with no literal multiplier
- Update `positions.md` §Trail Stop Action

**Acceptance Criteria**
- The footnote is correct for both a profitable and an at-loss position (code review of wording, FI-P3-02)
- No literal multiplier appears in the footnote
- `positions.md` §Trail Stop Action matches the shipped wording

---

### BLG-QA-244 — Suppress the ⌘K tip toast in Playwright by default
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Director of Quality
**Source:** Agent-mediated Director of Quality review of PR #2189 (`2026-11-03__release-v9.15` EPIC-01), user-authorised — 2026-11-04
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The Layout "Press ⌘K…" tip toast appears 1.2 s after load and can intercept clicks on lower buttons. During EPIC-01 it caused a one-off SC-STP-06 failure and a repeatable SC-TEFX-07 failure on the now-taller Trade Entry page. Specs suppress it one at a time with `addInitScript` (`command-palette-tooltip-seen`), so each new spec rediscovers the flake.

**Scope**
- Set `command-palette-tooltip-seen` in the shared `tests/e2e/fixtures/api-status-guard` fixture (or a base fixture) for every test
- Let the command-palette specs that test the tip opt back in
- Remove the per-spec `addInitScript` copies

**Acceptance Criteria**
- No spec outside the command-palette tests sets `command-palette-tooltip-seen` itself
- The tip-toast tests still pass, and the full Playwright suite is green in CI

---

### BLG-BE-203 — Move strategy v1.17 and v1.20 effective dates to their deploy dates
**Priority:** P3 (Low)
**Type:** Backend Engineering / Strategy Records
**Owner:** Strategy Rules & System Intent Owner; Financial Reporting & Records Owner
**Source:** ST-20/EPIC-03, cycle `2026-11-03__release-v9.15` — out-of-scope finding under the deploy-date rule (`ESC-EXEC-20261104-03`); the seal's case (c) authorisation covered Change Log row 1.15 only — 2026-11-04
**Effort:** XS (<1h, plus a production read)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-20 ruled that a behavioural strategy version takes effect on the date its code reaches production, and moved v1.15 to its deploy date (12 October 2026). v1.17 (Change Log 16 October 2026, PR #2071 merged 17 October) and v1.20 (29 October 2026, PR #2131 merged 30 October) have the same one-day lag. Their registry windows open a day before `strategy_version_at_entry` changes, so a trade entered on 16 or 29 October is stamped with the previous version but attributed to the new one. No trade list has been checked against production, because the execution environment has only the staging database.

**Scope**
- Move v1.17's and v1.20's `STRATEGY_VERSION_REGISTRY` `effective_date` and their `strategy_rules.md` Change Log Dates to the deploy dates (needs a sealed case (c) named-file authorisation with the Strategy Rules & System Intent Owner's confirmation)
- List production positions/trades entered 9–11 October, 16 October and 29 October 2026 with their `strategy_version_at_entry`, and confirm attribution
- Extend `tests/test_strategy_version_registry.py`'s window/stamp agreement test to those dates

**Acceptance Criteria**
- v1.17's and v1.20's windows open on their deploy dates, and the registry test passes
- The production listing is recorded, with every listed trade's stamp matching its window (or the exceptions named, such as a trade entered on a deploy day before the deploy finished)

---

### BLG-SPEC-218 — Open-position unrealised pnl uses a different basis from realised pnl
**Priority:** P3 (Low)
**Type:** Spec Debt / Data Model
**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Source:** ST-23/EPIC-03, cycle `2026-11-03__release-v9.15` — Data Model & Domain Schema Owner ruling `ESC-EXEC-20261104-04` (spec follows code), basis difference recorded as a follow-up — 2026-11-04
**Effort:** S (~0.5d, plus a design pass if the code changes)
**Provisional-Target:** TBD

**Problem**
After ST-23, open-position `pnl` is documented as it is computed: native P&L converted at the live GBP/USD rate, not net of `fees_paid`. Realised P&L on a closed trade is `exit_proceeds_gbp − total_cost_gbp`, which is fee-netted and includes currency movement on the principal since entry. A US position closed at today's price and rate would therefore book a realised P&L that differs from the unrealised figure shown a moment before, by the entry fees plus the FX movement on its cost.

**Scope**
- Decide whether open-position `pnl` should move to the realised basis (`current value in GBP at the live rate − total_cost`)
- If yes: change `calculate_position_pnl()` and its callers (`get_positions_with_prices()`, `portfolio_service.py`, the nightly stored `pnl`), with a design pass, because displayed P&L changes on Positions, Dashboard and Portfolio
- If no: record the decision and the reason in `data_model_positions_dictionary.md` §5.2 and `metrics_definitions.md` §Realized / Unrealized P&L Split

**Acceptance Criteria**
- The decision is recorded with its rationale by the Data Model & Domain Schema Owner
- Either the two bases agree in code and spec, or the dictionary states why they differ

---

### BLG-SPEC-219 — positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says
**Priority:** P3 (Low)
**Type:** Spec Debt / Data Model
**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Source:** ST-23/EPIC-03, cycle `2026-11-03__release-v9.15` — found while aligning §5.2 `pnl` with the code; outside ST-23's AC — 2026-11-04
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`data_model_positions_dictionary.md` §5.3 and the `pnl_pct` row define `pnl_pct = pnl / total_cost × 100`. The live value from `calculate_position_pnl()` (`backend/utils/calculations.py`), returned by `GET /positions` and stored by the on-load and nightly update, is `(current_price − native_entry) / native_entry × 100`: the native price change, ignoring fees and FX. For a US position the two differ by the fee drag and the currency move, so a reader of the dictionary cannot reproduce the displayed percentage.

**Scope**
- Data Model & Domain Schema Owner decides which is canonical
- Align the losing side; a code change that alters the displayed percentage needs a design pass

**Acceptance Criteria**
- §5.3 and the `pnl_pct` row state the same formula as the code that produces the displayed figure, or a code change brings the code to the spec
- The decision is recorded with its rationale

---

### BLG-QA-245 — Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Source:** PR #2190 agent-mediated Director of Quality review (EPIC-03 ST-18, cycle `2026-11-03__release-v9.15`), DoQ pass 1 finding 5 — 2026-11-04
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-18's SC-SB-08a/b axe scans cover the four mapped exit-reason badges on the Strategy Benchmark Trade Log. The unmapped-reason fallback (`text-xs text-slate-600 dark:text-slate-400`) has the same `benchmark-exit-reason` test ID, but no mocked trade has an unmapped reason, so the fallback is never scanned. `strategy_benchmark.md` §7.3 lists it as one of the exit-reason treatments.

**Scope**
- Add a seeded trade with an unmapped `exit_reason` (e.g. `'Manual Exit'`) to `tests/e2e/strategy-benchmark.spec.js`, updating the SC-SB-04b/c row and badge counts it changes
- Assert the fallback renders and include it in SC-SB-08a/b

**Acceptance Criteria**
- SC-SB-08a/b scan five exit-reason elements, including the fallback, with no color-contrast violation in either theme

---

### BLG-FE-272 — Decide whether a failed Regenerate should keep the existing AI monthly summary
**Priority:** P3 (Low)
**Type:** Frontend / UX (product decision)
**Owner:** Product Owner; Financial Reporting & Records Owner; Head of UX & Design
**Source:** PR #2190 agent-mediated Product Owner review (EPIC-03 ST-21, cycle `2026-11-03__release-v9.15`) — 2026-11-04
**Effort:** XS (decision) to S (if behaviour changes)
**Provisional-Target:** TBD

**Problem**
When the user presses Regenerate on a stored AI monthly P&L summary and the new attempts fail their checks, the stored AI text is replaced by the code-written fallback. ST-21 extends this to a failed regeneration call. Before ST-21, a failed model call returned 503 and `reports.md` §AI Summary's "Failed" state kept the previous text. Both behaviours meet their ACs, but a user who asks for a refresh can lose a checked AI summary to a transient model error or a stricter re-check, with no way back except another Regenerate.

**Scope**
- Product Owner decides whether a `regenerate=true` request that ends in the fallback should keep the previously stored checked AI summary (returning it with a notice) or replace it as today
- If keep: change `generate_narrative()` and `reports.md` §AI Summary with a design pass; update tests

**Acceptance Criteria**
- The decision is recorded with its rationale in `reports.md` §AI Summary
- Code and tests match the decision

---

### BLG-BE-206 — Return journal-summary history trade_ids as an array of UUID strings
**Priority:** P3 (Low)
**Type:** Backend Engineering / API contract conformance
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-40 (BLG-QA-221), EPIC-07, sprint execution `2026-11-03__release-v9.15` — out-of-scope finding from the new real-Postgres test `tests/test_ai_audit_uuid_and_cost_postgres.py` — 2026-11-05
**Effort:** XS (<1h plus test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`GET /ai/journal-summary/history` returns each record's `trade_ids` as the Postgres array text `"{uuid,uuid}"`, not the array of UUID strings `ai_endpoints.md` documents (`records[].trade_ids`: array of string (UUID) or null). Since DS-31 the column is `UUID[]`, and psycopg2 has no adapter registered for `uuid[]` (the backend never calls `psycopg2.extras.register_uuid`), so `query_audit_log()` passes the unparsed string through. No frontend page calls the endpoint today, so the impact is limited to API consumers and audits reading the history.

**Scope**
- Return `trade_ids` as a list of UUID strings (or null) from `query_audit_log()`, for example by selecting `trade_ids::text[]` or registering the UUID array adapter
- Add a real-Postgres (Phase B) assertion on the returned shape to `tests/test_ai_audit_uuid_and_cost_postgres.py`

**Acceptance Criteria**
- `query_audit_log()` returns `trade_ids` as a list of UUID strings for a trade-ID run and null for a date-range run (Phase B pytest)
- The `GET /ai/journal-summary/history` response matches `ai_endpoints.md`'s documented shape

---

### BLG-GOV-409 — Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team
**Source:** Sprint Execution `2026-11-03__release-v9.15`, EPIC-02 / ST-08 (agent-mediated Head of UX & Design review, non-blocking finding) — 2026-11-04
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
CLAUDE.md §2 says task, story and ticket IDs must never appear in document headings. Known Deviations sections use `### DEV-xxx — <title>` headings (e.g. `navigation.md` `### DEV-NAV-ST06-01`), and engines have kept them under that convention. The two rules contradict each other, so each story touching a spec decides case by case.

**Scope**
- Rule whether deviation-record headings are exempt or must move the ID into the body
- Record the ruling in `shared_standards.md` (and CLAUDE.md §2 if the rule text changes)

**Acceptance Criteria**
- One written rule covers `DEV-*` headings, and CLAUDE.md §2 and `shared_standards.md` agree with it

---

### BLG-GOV-410 — Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** ST-43 (BLG-GOV-193), EPIC-07, sprint execution `2026-11-03__release-v9.15` — defect found by the escalation SLA-breach dry run (`docs/ops/escalation_sla_breach_dry_run_2026-11-05.md`) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`shared_standards.md` §4 (SLA Breach Rule) and §16.4 say any escalation open 72 hours or more without resolution writes `BLOCKED_SLA_BREACH`, sets `blocked_sla_breached` and halts, "regardless of escalation trigger type". §16.4.1 says §16.4 applies "once an escalation's own disposition requires it to block execution" and that a `blocks_execution: false` escalation "correctly never triggers that halt". In the dry run, the synthetic non-blocking escalation `ESC-EXEC-DRYRUN-02` (80h old) meets §4/§16.4's predicate and so halts, while §16.4.1 says it must not. An engine reading both cannot tell which applies.

**Scope**
- Decide whether `blocks_execution: false` exempts an escalation from the §4/§16.4 halt, and state it once in §4, §16.4 and §16.4.1 (CLAUDE.md §6 checklist)
- Re-run `scripts/escalation_sla_dry_run.py` and record the result

**Acceptance Criteria**
- §4, §16.4 and §16.4.1 give the same answer for a non-blocking escalation open 72h or more
- The dry run's expected result for `ESC-EXEC-DRYRUN-02` matches that answer

---

### BLG-GOV-411 — Use one disposition set across the three escalation SLA checks
**Priority:** P3 (Low)
**Type:** Governance Process / Tooling
**Owner:** PMO Lead; Head of Specs Team
**Source:** ST-43 (BLG-GOV-193), EPIC-07, sprint execution `2026-11-03__release-v9.15` — defect found by the escalation SLA-breach dry run (`docs/ops/escalation_sla_breach_dry_run_2026-11-05.md`) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The three checks that read `open_escalations` count different dispositions as breached. `execution_prompt.md` STEP -1.2A and `release_planning_prompt.md` STEP -1.6 (`SLA_BREACH_CARRIED`) count only `disposition: Open`. `.github/workflows/escalation-sla-reminder.yml` counts everything except `Resolved`, `Closed` and `Withdrawn`, so a `Deferred` or `Accepted Risk` record left in `open_escalations` raises a daily reminder issue that neither engine reports. In the dry run the workflow's issue listed the `Deferred` control `ESC-EXEC-DRYRUN-03`; neither engine check did. `shared_standards.md` §4's "without resolution" names no set at all.

**Scope**
- Define the breached disposition set once (in `shared_standards.md` §4) and use it in STEP -1.2A, STEP -1.6 and the workflow
- Say whether a `Deferred` record belongs in `open_escalations` or only in `deferred_escalations`

**Acceptance Criteria**
- The workflow and both prompt checks name the same disposition set
- `scripts/escalation_sla_dry_run.py` reports the same IDs for the workflow and the two prompt checks

---

### BLG-GOV-412 — Give the 10-cycle product-scope exclusions re-confirmation a trigger
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Strategy Rules & System Intent Owner; PMO Lead
**Source:** PR #2194 agent-mediated review (EPIC-07, cycle `2026-11-03__release-v9.15`), Product Owner finding 1 (ST-44) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-44's decision record (`docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-44-strategic-exclusions-reconfirmation.md`) sets a re-confirmation of the four `current_roadmap.md` §2 product-scope exclusions every 10 completed cycles, next due at `completed_cycle_count` 101. The cadence is recorded only in that decision. No engine, audit check or workflow reads it, so it relies on someone remembering, which is the failure `BLG-GOV-195` was filed for (exclusions never re-confirmed since first recorded).

**Scope**
- Add a check, for example in `run audit` or the roadmap rebalance preflight, that flags the re-confirmation as due when `completed_cycle_count` reaches the recorded next-due value (CLAUDE.md §6 if a governance prompt changes)
- Record where the next-due value lives so the check can read it

**Acceptance Criteria**
- At `completed_cycle_count` 101 (or a test fixture standing in for it) the check reports the re-confirmation as due
- Before then, it reports nothing

---

### BLG-SPEC-220 — List "Daily Monitor" as a secondary button in design_system.md
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Sprint Execution `2026-11-03__release-v9.15`, EPIC-02 / ST-12 (agent-mediated Head of UX & Design review, non-blocking finding) — 2026-11-04
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`design_system.md` §Buttons lists "Daily Monitor" under Primary actions, from when it was a Dashboard Quick Actions tile. Since ST-12 (v9.15) it is an outline (secondary) button in the Positions header next to the primary "New Position", so the spec no longer matches the UI.

**Scope**
- Move "Daily Monitor" to the secondary actions list in `design_system.md` §Buttons, citing `positions.md` v2.24

**Acceptance Criteria**
- `design_system.md` §Buttons lists "Daily Monitor" as a secondary action and no longer as primary

---

### BLG-QA-246 — Retarget the removed popover and border token tests to a live dialog
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Sprint Execution `2026-11-03__release-v9.15`, EPIC-02 / ST-12 (agent-mediated Head of Specs Team review, non-blocking finding) — 2026-11-04
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
SC-TOK-04 (`shadcn-token-remaining-families.spec.js`) and SC-MTC-05/06 (`modal-theming-token-conversion.spec.js`) tested the `border` and `popover` token families through `WidgetLibrary.js`, which ST-12 deleted with the legacy Dashboard. No live dialog consumer of `bg-popover` / `border-border` is under test now, although `ExportModal.js` and `WatchlistModal.js` still use them.

**Scope**
- Re-add the border and popover token checks against `ExportModal.js` or `WatchlistModal.js`, light and dark

**Acceptance Criteria**
- A Playwright scenario asserts the dialog's border and background resolve to the `--border` and `--popover` tokens (non-transparent) in both themes, and passes in CI

---

### BLG-FE-274 — Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Product Owner; Head of UX & Design
**Source:** PR #2191 agent-mediated Product Owner review (EPIC-02, v9.15, ST-12) — 2026-11-05
**Effort:** S (~0.5 day, decision; any build is separate)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-12 removed the legacy widget Dashboard and the components only it rendered, as scoped. Two of those widgets have no equivalent elsewhere: the portfolio value chart (`PortfolioChart`, from `GET /portfolio/history`) and the allocation chart (`AllocationChart`). Analytics has a drawdown chart (`UnderwaterChart`) but no equity curve or allocation view. The legacy page had no sidebar entry, so use was likely low, but the views are now unavailable.

**Scope**
- Decide whether an equity-curve and/or allocation view is needed, and where (Analytics, Risk Dashboard, or the Dashboard status cards per `dashboard.md` v4.0)
- If yes, file the design and build items; fold into the BLG-UX-08 first-principles re-review if timing fits

**Acceptance Criteria**
- A dated Product Owner decision is recorded on this item, with follow-up items filed if the views return

---

### BLG-QA-247 — Stop check_data_model_drift.py reporting a prose "CREATE INDEX IF NOT EXISTS" as an index named IF
**Priority:** P4 (Low)
**Type:** QA / Test Automation
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Source:** Sprint Execution 2026-11-03__release-v9.15, EPIC-06/ST-35–ST-36 (read-only staging drift runs) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Every live run reports a missing index named `IF`. `INDEX_RE` (`scripts/check_data_model_drift.py:54`) makes `IF NOT EXISTS\s+` optional, so the prose in `data_model.md` DS-36 ("…`CREATE INDEX IF NOT EXISTS`) on first use…") loses the trailing whitespace match and captures `IF` as the index name. The false positive sits beside real findings and teaches readers to ignore the list.

**Scope**
- Make `INDEX_RE` skip `IF` as a name, e.g. `(?:IF\s+NOT\s+EXISTS\s+)?(?!IF\b)(\w+)`
- Add a `tests/test_check_data_model_drift.py` case for the backtick-terminated prose form

**Acceptance Criteria**
- `parse_index_names()` on `data_model.md` no longer returns `IF`
- The new test passes; existing drift tests still pass

---

### BLG-SPEC-222 — Decide whether to gate PRs on check_contract_example_freshness.py
**Priority:** P4 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner
**Source:** Sprint Execution 2026-11-03__release-v9.15, EPIC-06/ST-34 Scope bullet 2 (BLG-SPEC-194), DoQ review — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-34 brought `scripts/check_contract_example_freshness.py` to exit 0 and fixed its open-schema false positives, but did not add it to `quality_gate.yml`, so that the gate could not block sibling EPICs' PRs mid-sprint. Without a gate, new example drift is only caught by a manual run or at audit.

**Scope**
- Decide whether to add the checker as a `quality_gate.yml` job, now that its false-positive rate is near zero
- If yes, add the job and note it in the script's "Scheduled cadence" docstring

**Acceptance Criteria**
- A dated decision by the API Contracts & Documentation Owner is recorded on this item
- If gated: a PR with an example key missing from `openapi.yaml` fails the new job

---

### BLG-QA-248 — Check nested example keys under declared objects in check_contract_example_freshness.py
**Priority:** P4 (Low)
**Type:** QA / Test Automation
**Owner:** API Contracts & Documentation Owner; QA & Testing Owner
**Source:** PR #2193 agent-mediated Director of Quality review (EPIC-06/ST-34, v9.15) — 2026-11-05
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
In `main()`, a key counts as covered when its first dotted segment is a known schema key (`k.split(".")[0] not in comparable`). So `{"summary": {"total": 1, "bogus": 2}}` passes against a schema whose `summary` declares only `total`: nested keys under a declared, closed object are never checked. This was there before ST-34. Since ST-34 made the open-schema rule explicit, this blanket leniency is no longer needed for open nodes, but it still hides drift under closed ones.

**Scope**
- Replace the first-segment shortcut with a check against the full dotted key set, keeping the ST-34 open-prefix rule for `additionalProperties: true` nodes
- Triage any drift this newly surfaces on the real contracts (fix, or record the side that is right)
- Add a test for a stray nested key under a closed object

**Acceptance Criteria**
- A stray nested key under a closed object is reported as POSSIBLE DRIFT (test)
- `python3 scripts/check_contract_example_freshness.py` exits 0 on `main`, with each newly surfaced drift corrected and recorded in the changed contract's changelog

---

### BLG-QA-249 — Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Source:** PR #2193 agent-mediated Director of Quality review (EPIC-06/ST-35, DS-38, v9.15) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
DS-38 makes `positions.portfolio_id` and `total_cost` NOT NULL on staging (production post-merge, BLG-SPEC-217). DS-23 shipped `tests/test_fees_paid_not_null_invariant.py` so that no seed or `INSERT INTO positions` can omit `fees_paid`, but nothing guards the two new NOT NULL columns. A future seed that omits either would pass CI and fail only when run against staging or production.

**Scope**
- Extend the invariant test (or add a sibling) so every `INSERT INTO positions` in `backend/**/*.sql`, `scripts/**/*.sql` and `database.create_position()` names `portfolio_id` and `total_cost`
- Keep the existing `fees_paid` checks unchanged

**Acceptance Criteria**
- The test fails on a fixture insert that omits `portfolio_id` or `total_cost`, and passes on the current seeds
- `tests/test_fees_paid_not_null_invariant.py` (or the sibling) passes in CI

---

### BLG-QA-250 — Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP)
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-42 (BLG-QA-224), EPIC-07, sprint execution `2026-11-03__release-v9.15` — out-of-scope finding: the new uniqueness check found 19 cross-file duplicates besides SC-TS — 2026-11-05
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-42 made SC-TS-* unique and added `scripts/check_e2e_scenario_id_uniqueness.py` (run by `tests/test_check_e2e_scenario_id_uniqueness.py`). The check found five more ID families used for different scenarios in two files each: SC-CSV-01..05 (`screener-watchlist-csv-export` / `tax-year-csv-export`), SC-GP-01..04 and SC-LS-01..04 (`epic01-v34-lifecycle` / `gate-progress`, `loading-states`), SC-MRU-01..02 (`market-regime-unknown` / `monthly-pnl-realized-unrealized`), SC-TP-01..04 (`theme-persistence` / `trade-plan`). They sit in the script's shrink-only `KNOWN_DUPLICATES` list, so evidence citing them stays ambiguous. About 190 citations across `docs/` and `claude/cycles/` need tracing to the file each one means.

**Scope**
- For each family, give one file a distinct prefix and update the citations in `docs/` and `claude/cycles/` that refer to it (not sealed artefacts)
- Remove each fixed family from `KNOWN_DUPLICATES`

**Acceptance Criteria**
- `KNOWN_DUPLICATES` is empty and `python3 scripts/check_e2e_scenario_id_uniqueness.py` exits 0
- Every changed citation names the renamed ID

---

### BLG-OPS-212 — Record DS-39 momentum_signal_runs Live Confirmation on staging and production
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-22, EPIC-02) shipped the production half. Still open: staging, where no momentum run has created the table yet.*
**Priority:** P3 (Low)
**Type:** Operations / Data Model
**Owner:** Data Model & Domain Schema Owner; Infrastructure & Operations Owner
**Source:** Sprint execution `2026-11-03__release-v9.15`, ST-30/ST-32 (EPIC-05) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
DS-39 (`data_model.md` v2.68) adds `momentum_signal_runs`, the completion marker each momentum signal run writes and the month-end rebalance job reads. The table is created on first use after deploy, so its Live Confirmation cannot be recorded before the EPIC-05 merge and deploy.

**Scope**
- After the EPIC-05 deploy and the next weekday `daily-snapshot.yml` run, run DS-39's Verification queries on staging and production
- Record both outputs under DS-39's Sign-off

**Acceptance Criteria**
- DS-39 records, for staging and production: 6 columns, none nullable; `idx_momentum_signal_runs_portfolio_date` present; one row for a weekday after deploy whose `tickers_ranked` matches that day's signals

---

### BLG-SPEC-223 — Add POST /reports/monthly-pnl/narrative to the AI feature touchpoint register and the anomaly check's endpoint list
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** AI Compliance & Governance Officer; API Contracts & Documentation Owner
**Source:** Sprint execution `2026-11-03__release-v9.15`, ST-29 (EPIC-05) ANTHROPIC_API_KEY scope audit — 2026-11-05
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
A code audit of every `anthropic.Anthropic` call site finds six live endpoints using `ANTHROPIC_API_KEY`: `POST /ai/journal-summary`, `POST /ai/daily-briefing`, `POST /ai/chat`, `POST /trade-plans/generate-plan`, `POST /trades/{trade_id}/debrief` and `POST /reports/monthly-pnl/narrative` (v9.11, `monthly_pnl_narrative_service.py`). `docs/governance/ai_feature_touchpoint_register.md` (v1.0), `backend/services/ai_endpoint_anomaly_service.py`'s endpoint list and `docs/ops/external_api_credential_inventory.md`'s Anthropic Purpose row all omit the narrative endpoint. BLG-SPEC-211, which removes the retired `generate-thesis` endpoint from the same documents and counts 5 live endpoints, misses it too.

**Scope**
- Add a row for `POST /reports/monthly-pnl/narrative` to the touchpoint register, with its §13 classification and audit table
- Add it to the anomaly service's endpoint list and its contract text
- Correct the credential inventory's Purpose row to list the six live endpoints

**Acceptance Criteria**
- The register, the anomaly check list and the credential inventory each name the same six live AI endpoints
- Every `anthropic.Anthropic` call site in `backend/` maps to a listed endpoint

---

### BLG-BE-207 — Keep a non-default momentum run from replacing the month-end §8.4 ranking
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, from the PR #2506 review): resolved in-sprint on EPIC-01. Only a run with the §8.4 settings writes the ranking marker; no new column was needed. Tests: `tests/test_momentum_signal_run_marker.py`.**
**Priority:** P3 (Low)
**Type:** Backend Engineering / Strategy Correctness
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Source:** Agent-mediated PR #2195 review (EPIC-05, cycle `2026-11-03__release-v9.15`, ST-30/ST-32) — 2026-11-06
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`POST /signals/rebalance-exit` ranks from the latest `momentum_signal_runs` marker for today (DS-39). `POST /signals/generate` takes `top_n` and `lookback_days` query parameters, and the marker does not record them. A run with non-default parameters (for example `top_n=10`) made after the scheduled run on a month-end becomes the latest marker, so the §8.4 ranking is no longer "the top 5 tickers by 252-day momentum" (`strategy_rules.md` §8.4). Before v9.15 the union of today's signal rows had the same exposure; the frontend's `generate()` call uses the defaults, so this needs a direct API call to trigger.

**Scope**
- Record `top_n` and `lookback_days` on each marker (DS-39 column addition), or write a marker only for runs with the §11 production parameters
- Rebalance-exit ranks from the latest marker whose parameters match §8.4/§11

**Acceptance Criteria**
- pytest: a default run followed by a `top_n=10` run on the same day → rebalance ranks on the default run's tickers
- pytest: only a non-default run today → treated as no completed run (503)

---

### BLG-QA-252 — Unit-test the detect-code-changes action's fail-safe paths
**Priority:** P3 (Low)
**Type:** QA / CI Tooling
**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Source:** Agent-mediated PR #2195 review (EPIC-05, cycle `2026-11-03__release-v9.15`, ST-31) — 2026-11-06
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`.github/actions/detect-code-changes/action.yml` decides whether the five code-test suites run. The push path (`898003a9`, `cef1df61`) and the pull-request path (PR #2195, run 42200322369) have run live. Its fail-safe branches have not: a new branch (`before` all zeros), a compare truncated at 300 files, and a failed `gh api` call. `tests/test_ci_code_changes.py` only checks that the action's text contains those branches. A regression in the bash (for example a broken `&&` chain) could make a failure skip the suites.

**Scope**
- Move the file-list logic from the composite action into a script that takes the event fields as arguments and a command for `gh api`
- Test each branch with a stubbed `gh`: PR, push, new branch, 300-file compare, API failure

**Acceptance Criteria**
- pytest covers all five branches; every failure branch yields `code=true`
- The five workflows' behaviour is unchanged (live push and PR runs still report `code=true`/`false` as before)

---

### BLG-QA-253 — Select tests that reach runtime readers of docs/ in the docs-coupled subset
**Priority:** P3 (Low)
**Type:** QA / CI Tooling
**Owner:** QA & Testing Owner
**Source:** Agent-mediated Director of Quality review, EPIC-05 pass 1, finding 6, and PR #2195 review (cycle `2026-11-03__release-v9.15`, ST-31) — 2026-11-06
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.16, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
On a governance-only or docs-only change, CI Pytest Phase A runs only test files that `tests/docs_coupled.py` selects by a static text match. `backend/services/changelog_service.py`, `changelog_digest_service.py` and `ai_spend_trend_service.py` read `docs/product/changelog.md` at runtime. A test reaching them only through `TestClient`, without naming the path, would not be selected, so a docs-only change that breaks them would pass Phase A. No such test exists today (72 of 261 files selected, no reader missed).

**Scope**
- Extend the selection to test files that import, or call endpoints served by, backend modules that read `claude/` or `docs/` (derived by a scan of `backend/`, as the conftest database-stub scan does)
- Or list those modules in `tests/docs_coupled.py` with a test that fails when a new backend reader of `docs/` appears unlisted

**Acceptance Criteria**
- A test that reaches `changelog_service` only through `TestClient` is selected by `--docs-coupled-only`
- A new backend module reading a `docs/` path without being covered fails a test

---

### BLG-SPEC-224 — trade_plan.md: list planned_entry_price and planned_quantity as persisted fields
**Priority:** P4 (Trivial)
**Type:** Spec Debt / Frontend
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design Gate `2026-11-06__release-v9.16` observation (design_gate.md "Observations for filing"), filed at Sprint Planning (Product Owner authorised) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`trade_plan.md` §5d.4 says `trade_plans` has no entry-price column, but `TradePlan.js:578–579` persists `planned_entry_price` and `planned_quantity`, and §5.1's field table lists neither. The spec under-describes what a saved plan stores.

**Scope**
- Add `planned_entry_price` and `planned_quantity` to `trade_plan.md` §5.1's field table, matching `data_model.md`
- Correct §5d.4's "no entry-price column" statement; version bump and changelog row

**Acceptance Criteria**
- `trade_plan.md` §5.1 lists both fields with the type and nullability in `data_model.md`
- No statement in `trade_plan.md` says `trade_plans` lacks an entry-price column

---

### BLG-SPEC-225 — trade_plan.md §2: replace the stale /trade-plans/... routes with the live routes
**Priority:** P4 (Trivial)
**Type:** Spec Debt / Frontend
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design Gate `2026-11-06__release-v9.16` observation (design_gate.md "Observations for filing"), filed at Sprint Planning (Product Owner authorised) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`trade_plan.md` §2 lists `/trade-plans/...` routes. The live routes are `/TradePlans` and `/TradePlan?…` (`navigation.md` v2.0). The v1.22 row added at the design gate names the live route, so the section now contradicts itself.

**Scope**
- Replace the `/trade-plans/...` routes in `trade_plan.md` §2 with the live routes from `navigation.md` v2.0; version bump and changelog row

**Acceptance Criteria**
- `grep -n "/trade-plans/" docs/specs/frontend/pages/trade_plan.md` finds no route entry
- §2's routes match `navigation.md` v2.0

---

### BLG-SPEC-226 — navigation.md §Default Expansion: state when the sidebar collapse state resets
**Priority:** P3 (Low)
**Type:** Spec Debt / Frontend
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Director of Quality review of EPIC-01 (ST-01, `2026-11-06__release-v9.16`), finding 2 — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`navigation.md` §Default Expansion and Collapse says collapse state is kept in `sessionStorage` and "resets to the default on a full page reload". `sessionStorage` survives a reload, so `Layout.js` keeps the stored state across reloads. It resets only when the tab session ends. The behaviour is inherited from v1.x. `sidebar-nav-groups.spec.js` SC-SNV-07 clears storage before it reloads, so it has never tested the stated rule.

**Scope**
- Decide which rule stands: correct the wording to "resets when the browser tab session ends" (the current behaviour), or change `Layout.js` to reset on reload
- Update SC-SNV-07 to test the rule that stands, without clearing storage by hand
- Version bump and changelog row on `navigation.md`

**Acceptance Criteria**
- `navigation.md` §Default Expansion and Collapse and `Layout.js` describe and do the same thing
- SC-SNV-07 tests that rule and passes in CI

---

### BLG-SPEC-227 — trade_history.md: document the `?ticker=` URL filter
**Priority:** P3 (Low)
**Type:** Spec Debt / Frontend
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Director of Quality review of EPIC-01 (ST-03, `2026-11-06__release-v9.16`), finding 3 — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-03 added a `?ticker=` filter to Trade History so that the Red Flag Journal's onward link can open Trade History filtered to the flagged trade's ticker (`navigation.md` §Onward Links). The behaviour is recorded only in `navigation.md` v2.1. `trade_history.md`, the page's own spec, does not mention it.

**Scope**
- Add the `?ticker=` filter to `trade_history.md` (§Filters or a URL parameters note): it matches with or without the `.L` suffix; it shows "Showing trades for {TICKER}" with a "Show all trades" button that removes the parameter; it applies on top of the page's filters and is not stored with them; CSV export ignores it, as it ignores all filters
- Cross-reference `navigation.md` §Onward Links; version bump and changelog row

**Acceptance Criteria**
- `trade_history.md` describes the `?ticker=` filter as listed in Scope
- The description matches `src/pages/TradeHistory.js` and `onward-links.spec.js` SC-ONW-08/09

---

### BLG-FE-275 — Analytics section link: keep the section in view while sections above it finish loading
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Agent-mediated PR #2227 review (EPIC-01, ST-04, `2026-11-06__release-v9.16`), Director of Quality finding — 2026-11-09
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`useSectionScroll()` scrolls to Arc 5 Signal Compliance as soon as that section's own query finishes. Six sections above it on Analytics fetch their own data (MetricsStalenessIndicator, RMultipleDistribution, TradePlanTagFilter, CohortAnalysis, DisciplineComplianceSection, MarketCorrelationSection). If any of them resolves later and its skeleton changes height, the section moves away from the top of the viewport after the scroll, and the digest's "Strategy Compliance" link lands the user part-way down the page. The design record's skeleton rule is meant to avoid scrolling while the layout above is still settling. SC-SEC-01..07 cannot catch this, because every other endpoint is mocked to answer at once.

**Scope**
- Wait until the sections above the anchor have settled before scrolling, or keep the section anchored (for example with a ResizeObserver on the content above) until the first user interaction or a short time limit
- Add a Playwright case that delays one section above Arc 5 until after the Arc 5 response, and asserts the section is still at the top of the viewport afterwards

**Acceptance Criteria**
- With a section above Arc 5 resolving after it, `/#/PerformanceAnalytics?section=strategy-compliance` leaves the Arc 5 section at the top of the viewport with its heading focused
- The once-only, reduced-motion and user-scrolled-first rules in `analytics.md` §19.1 still hold (SC-SEC-01..07 pass)

---

### BLG-FE-276 — Trade History: show the `?ticker=` banner only where the filter applies
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Agent-mediated PR #2227 review (EPIC-01, ST-03, `2026-11-06__release-v9.16`), Director of Quality and Product Owner finding — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** TBD
**Depends on:** BLG-SPEC-227 (document the `?ticker=` filter in `trade_history.md`)

**Problem**
ST-03's "Showing trades for {TICKER}" banner sits above both Trade History views. The table, summary stats and AI summary apply the ticker filter. The Calendar view fetches `GET /reports/daily-pnl` itself and applies no page filter (unchanged behaviour), so with the banner showing it displays every ticker's daily P&L. A user arriving from a Red Flag Journal event who switches to Calendar is told the page is filtered when that view is not.

**Scope**
- Decide the Calendar view behaviour under `?ticker=`: hide the banner there, or say "Calendar shows all tickers", or filter the calendar if the endpoint supports it
- Playwright case for the chosen behaviour

**Acceptance Criteria**
- With `?ticker=` set, the Calendar view does not claim to be filtered unless it is
- The chosen behaviour is written into `trade_history.md` alongside BLG-SPEC-227

---

### BLG-FE-279 — Signal Context follows the Ticker field when Trade Plan was opened with signal_id
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** Director of Quality finding 4, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
With `signal_id`, `linkedSignal` in `TradePlan.js` stays on that signal even after the user edits the Ticker field, so the Signal Context panel can describe a different ticker from the plan being written. Without `signal_id` the watchlisted lookup follows the ticker.

**Scope**
- Use the `signal_id` signal only while `form.ticker` matches its ticker (compared with the `.L` suffix removed); otherwise fall back to the watchlisted lookup (`trade_plan.md` v1.23 §5a.1)

**Acceptance Criteria**
- Opening Trade Plan from "Plan this" and changing the ticker hides or switches Signal Context to the new ticker (Playwright)

---

### BLG-QA-254 — Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Source:** Director of Quality finding 5, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Screener "Plan this" passes the raw `r.ticker` (e.g. `BP.L`) while the Screener's own watchlist add strips the suffix. `plan-this.spec.js` has no UK case for the URL, the `signal_id` match or the watchlisted fallback, so a suffix mismatch would go unnoticed.

**Scope**
- Confirm with the spec owner which ticker form `trade_plan.md` §2 expects for UK plans
- Add UK Playwright cases for Signals and Screener "Plan this", including the Signal Context match

**Acceptance Criteria**
- A UK signal and a UK screener row each open a pre-filled Trade Plan with the agreed ticker form and the right Signal Context (Playwright)

---

### BLG-FE-280 — Today list: treat a non-array GET /positions response as an error, not an empty list
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** Director of Quality finding 6, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`TodayList.js` coerces a non-array `GET /positions` body to `[]`. If signals are also empty, the list shows "Nothing due today", a false all-clear. The removed Exit Conditions Met row rendered nothing in that case.

**Scope**
- Treat a non-array positions body as a failed source for Exits due and Grace ends today (`dashboard.md` §1B States)

**Acceptance Criteria**
- With `GET /positions` returning `{}`, the Exits due and Grace error lines show and the quiet-day line does not (Playwright)

---

### BLG-SPEC-228 — position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Source:** Director of Quality finding 7, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
A fresh plan snapshot hides the Trade Entry pre-entry panel even when Trade Entry's Shares or Entry Price differ from the snapshot's `inputs` (for example five times the planned shares). This follows `position_form.md` v1.14, but the checks may no longer describe the entry being made.

**Scope**
- Rule whether an input mismatch (and what tolerance) counts as stale in §Pre-Entry Checks
- If yes, file the frontend change

**Acceptance Criteria**
- `position_form.md` §Pre-Entry Checks states the rule, with the owner's dated ruling

---

### BLG-SPEC-229 — trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description
**Priority:** P3 (Low)
**Type:** Spec Debt / Frontend
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** ST-12 (EPIC-04, `2026-11-06__release-v9.16`) deviation check — 2026-11-11; tracks `DEV-v9.16-ST12-01`
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-12 (`BLG-OPS-213`) removed the client-side `HAS_AI` check (`!!process.env.REACT_APP_ANTHROPIC_API_KEY`) from `TradePlan.js`, so the public build no longer needs a key copy. "Improve with AI" now shows whenever a ticker is set; without a backend `ANTHROPIC_API_KEY`, `POST /trade-plans/generate-plan` answers `available: false` and the form is left unchanged. The design-gate addendum (`stage4_backlog_slice_addendum.md` §ST-12) approved this. `trade_plan.md` §5b still says the button is "shown only when `HAS_AI` and a ticker is set".

**Scope**
- Rewrite the §5b "Improve with AI" bullet: shown when a ticker is set; describe the `available: false` no-op
- Mark `DEV-v9.16-ST12-01` resolved in §Known Deviations; version bump and changelog row

**Acceptance Criteria**
- `trade_plan.md` §5b no longer mentions `HAS_AI` and matches `src/pages/TradePlan.js`
- `DEV-v9.16-ST12-01` reads Resolved with the fixing version

---

### BLG-FEAT-101 — Decide whether the Dashboard Today list's New signals should offer "Plan this"
**Priority:** P3 (Low)
**Type:** Product Feature
**Owner:** Product Owner; Strategy Rules & System Intent Owner; Head of UX & Design
**Source:** Product Owner finding 2, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The Today list's New signals group offers only "Research" (`TodayList.js`), so the shortest signal-to-plan path still goes through the Signals page. `dashboard.md` §1B says no list item pre-fills an action, so adding "Plan this" there needs its own §13 confirmation and a spec change.

**Scope**
- Seek the §13 confirmation
- If confirmed, update `dashboard.md` §1B and add the link using `planThisUrl()`

**Acceptance Criteria**
- A dated §13 ruling is recorded; if approved, New signals rows link to a pre-filled Trade Plan (Playwright)

---

### BLG-QA-255 — Mobile coverage for the Signals card action row and the Screener action cell
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Product Owner finding 4, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
New signal cards now carry three buttons (Add to Watchlist, Plan this, Dismiss) and Screener rows a third action. No test runs either at 375 px, so overflow or poor wrapping would not be caught.

**Scope**
- Add Playwright cases at 375 px for a new Signals card and a Screener row

**Acceptance Criteria**
- At 375 px every action is visible and inside the card or cell, with no horizontal page scroll (Playwright)

---

### BLG-UX-09 — Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** Product Owner findings 3 and 5, PR #2228 agent-mediated review (EPIC-02, `2026-11-06__release-v9.16`) — 2026-11-09
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Progress (2026-12-10, v9.19 ST-04, EPIC-01):** copy part done — the suggested-size line reads "Suggested size: {N} shares ({risk}% risk)" (no "§4.1"; `trade_plan.md` v1.33). Still open: the "Plan this" placement decision.

**Problem**
On watchlisted Signals cards "Plan this" sits alone on a row under the watchlist banner (`SignalCard.js`), which looks detached. The Trade Plan line "Suggested size: N shares (§4.1, R% risk)" (`PlanSuggestedSize.js`) puts an internal section reference in user copy. Both follow the `signal-to-plan-flow` decision record.

**Scope**
- Decide placement and copy; update `signals.md` and `trade_plan.md` §5f if changed

**Acceptance Criteria**
- A dated Head of UX & Design decision is recorded, and any copy or layout change is implemented with Playwright coverage

---

### BLG-QA-256 — Fix order-dependent log capture in the sizing fail-open test
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Agent-mediated DoQ review of EPIC-05 (cycle `2026-11-06__release-v9.16`), finding 7 — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`tests/test_sizing_concentration.py::TestFailOpenLogging::test_exception_fails_open_and_logs_with_ticker` fails when run in the subset `-k "ticker or focus or briefing or chat or ai_"`, with or without EPIC-05's changes, yet passes alone and in the full suite. It is a deterministic test-isolation defect (QA evidence template Flaky-Test addendum, step 3), not a flaky test, so it must not be quarantined.

**Scope**
- Find the logger or `caplog` state leaking from an earlier test in that subset and fix the isolation

**Acceptance Criteria**
- The test passes in that subset, alone, and in the full suite

---

### BLG-BE-209 — Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL
**Priority:** P3 (Low)
**Type:** Backend Engineering / Correctness
**Owner:** Head of Engineering; Financial Reporting & Records Owner
**Source:** Agent-mediated Director of Quality review of PR #2229 (ST-16, EPIC-05, cycle `2026-11-06__release-v9.16`) — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-16 (v9.16) lets a US position with a NULL `fill_price` and a NULL `fx_rate` exit; its `trade_history.entry_fx_rate` is recorded as NULL (the column is nullable, and the entry rate is unknown). Before v9.16 such an exit crashed, so no such row existed. `_compute_net_r()` (`backend/services/trade_service.py`) uses `entry_fx_rate or 1.0` for US trades, so for this row it divides USD risk by 1.0 and reports a net R-multiple off by the FX rate (about 1.3×). `replay_service` and `reports_service` already treat a NULL rate as unavailable.

**Scope**
- In `_compute_net_r()`, for a US trade with a NULL or non-positive `entry_fx_rate`, use `exit_fx_rate` if the caller can pass it, else return `None` (unknown), never 1.0
- Unit tests for a US trade with NULL `entry_fx_rate`, with and without `exit_fx_rate`

**Acceptance Criteria**
- A US trade with NULL `entry_fx_rate` never gets a net R computed on an FX rate of 1.0 (unit test)
- UK and US trades with a stored `entry_fx_rate` are unchanged (existing tests pass)

---

### BLG-BE-210 — Record or correct US lifecycle-state history written from v9.12 to v9.16
**Priority:** P3 (Low)
**Type:** Backend Engineering / Data Integrity
**Owner:** Data Model & Domain Schema Owner; Head of Engineering
**Source:** Agent-mediated Product Owner and Director of Quality review of PR #2229 (ST-17, EPIC-05, cycle `2026-11-06__release-v9.16`) — 2026-11-10
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
From `cc7774e9` (v9.12 ST-13, 2026-10-13) until ST-17 (v9.16) deploys, `GET /positions` badged each US position against its native entry multiplied by the FX rate a second time. A US position up by less than about 25% in dollars was stored as `LOSING`, and the wrong transitions were written to `positions.state_history`, `state_entered_at` and the `position_state_history` table. On the first `GET /positions` after deploy each such position flips to its correct state and its `days_in_state` restarts. Nothing records that the history in that window is unreliable for US positions.

**Scope**
- Decide, as Data Model & Domain Schema Owner: annotate the window as a known data issue (`data_model.md` Known Deviations or the lifecycle diagram section), or recompute and correct the affected US rows
- Count the affected US positions and transitions in production for the decision

**Acceptance Criteria**
- A dated decision is recorded, and either the window is documented as unreliable for US positions in `data_model.md` or the affected rows are corrected with a recorded migration and verification query

---

### BLG-QA-257 — Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17
**Priority:** P3 (Low)
**Type:** QA / Staging Verification
**Owner:** QA & Testing Owner
**Source:** Agent-mediated Director of Quality review of PR #2229 (ST-17, EPIC-05, cycle `2026-11-06__release-v9.16`) — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-17 is a backend change (its ACs are unit tests), but it changes what the Positions page shows for US positions: the lifecycle badge, and the View Trail button, which shows only for `PROFITABLE` / `EXIT ZONE` (`Positions.js`). No Playwright test or staging run covers a US position's badge against the real backend, so the user-visible effect of the fix is unconfirmed.

**Scope**
- After EPIC-05 deploys to staging, open Positions with a US position that is up in dollars by less than its entry FX rate's premium (e.g. 5–20%) and one that is down
- Record the badge, View Trail visibility and `display_status` for each

**Acceptance Criteria**
- On staging, a US position up in dollars shows `PROFITABLE` (or `EXIT ZONE`) with View Trail, one down shows `LOSING` without it, and both agree with the Risk page; the date and result are recorded

---

### BLG-GOV-415 — Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** PMO Lead; Head of Specs Team
**Source:** ST-29 (EPIC-07, cycle `2026-11-06__release-v9.16`, `BLG-GOV-26` Scope bullets 2–3 and restated AC 4) — 2026-11-10
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-29 produced `docs/governance/arc_velocity_report_arc2.md` and the reusable generator `scripts/arc_velocity_report.py`. No governance prompt runs the generator at arc close (`post_ship_closure.md`) or reads the report at an arc-boundary Release Planning (`release_planning_prompt.md`), so `BLG-GOV-26`'s "updated at arc close" and "Input to release planning engine for arc-boundary cycles" depend on someone remembering. ST-29 AC 4 allows filing this instead of a prompt change. `release_planning_prompt.md` is already over the 68,500-byte cap (baseline 92,197), so room for a new step must be found first.

**Scope**
- `post_ship_closure.md`: at the closure that marks an arc complete in `current_roadmap.md`, run `scripts/arc_velocity_report.py` for that arc's release range and commit `docs/governance/arc_velocity_report_arc<N>.md`
- `release_planning_prompt.md`: for the first release of a new arc, read the latest arc velocity report as a velocity/capacity input
- Apply the CLAUDE.md §6 checklist to both files

**Acceptance Criteria**
- `post_ship_closure.md` names the arc-close trigger and the generator command
- `release_planning_prompt.md` names the arc-boundary read and what it informs
- Both files stay within their `scripts/prompt_size_baseline.json` entries, or any baseline raise is reasoned in its `prompt_change_log.md` row

---

### BLG-GOV-416 — Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; Base44 Frontend Prompt Owner
**Source:** PR #2230 review (EPIC-07, cycle `2026-11-06__release-v9.16`, ST-30, agent-mediated Director of Quality and Product Owner review) — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-30 wrote the Base44 prompt versioning convention (`ESC-EXEC-20261110-02` ruling) into `OPERATIONAL_GUIDE.md` §8.3 only, which met its AC 2. The engine writes delegation records from `shared_standards.md` §16.3, whose Delegation Record Format has `**Base44 prompt draft:**` but no `**Base44 prompt file:**` field. `execution_prompt.md` §3.1.B step 2 and `base44_frontend_prompt_owner.md` §7 (Prompt Filing) and §12 (mandatory delegation fields) do not mention it either. The playbook defers to these documents, so the next `delegated_frontend` record can omit the field while still meeting the schema.

**Scope**
- `shared_standards.md` §16.3: add `**Base44 prompt file:**` (`delegated_frontend` only; `pending — not yet filed` until filed) to the Delegation Record Format and the `delegated_frontend` compliance rule
- `base44_frontend_prompt_owner.md` §7: the filed prompt carries a `**Story:**` header line; §12: list the new field
- Point `OPERATIONAL_GUIDE.md` §8.3 at §16.3 as the schema; apply the CLAUDE.md §6 checklist to each file changed

**Acceptance Criteria**
- `shared_standards.md` §16.3's Delegation Record Format and compliance rules name `**Base44 prompt file:**` for `delegated_frontend` records
- `base44_frontend_prompt_owner.md` §7 requires the `**Story:**` header line and §12 lists the field
- The CLAUDE.md §6 checklist is complete for every file bumped, and `scripts/check_prompt_size_budget.py` passes

---

### BLG-GOV-417 — Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** PR #2230 review (EPIC-07, cycle `2026-11-06__release-v9.16`, ST-28, agent-mediated Director of Quality review) — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`post_ship_closure.md` v2.46 STEP 3.1 case (ii) banners a partly-shipped source item ✅ COMPLETE when every unmet AC has moved to a named follow-up backlog item. The carve-out also fires when an open, carried-forward escalation names the source item. If such an escalation exists and the follow-up item does not cite it, case (ii) still banners the source, and STEP 12 (`groom backlog`) can archive it in the same session. The escalation then points at an archived item, which is the cross-reference loss the carve-out was written to prevent (`BLG-GOV-264`/`ESC-EXEC-20260818-02`).

**Scope**
- In STEP 3.1 case (ii), require every open escalation that names the source item to be cited on the follow-up item that carries its AC (or its `open_escalations` entry updated to name the follow-up) before the source is bannered; otherwise case (i) applies
- Apply the CLAUDE.md §6 checklist; keep `post_ship_closure.md` within its prompt size baseline

**Acceptance Criteria**
- STEP 3.1 case (ii) states the escalation re-pointing condition and falls back to case (i) when it is not met
- `scripts/check_prompt_size_budget.py` passes, or any baseline raise is reasoned in the `prompt_change_log.md` row

---

### BLG-BE-212 — Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Source:** ST-24 (EPIC-06, v9.16) — found while writing the Arc 2 QA protocol (`docs/qa/arc2_e2e_qa_protocol.md` M-06) — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
On exit, `position_service.py` sets `trade_history.planned_entry_price` from the ticker's current signal `current_price` whenever a linked plan exists, and `plan_vs_reality_service.py` computes `entry_delta_pct` against that value. The signal price at exit time is not the price the user planned to enter at: it moves with every scan, and it is null when no signal exists for the ticker (e.g. a plan created from the Screener or Research View), which shows the "historical trades" placeholder for a new trade. The linked plan's own `planned_entry_price` is the planned value. `data_model.md` (Plan vs Reality response, `entry_delta_pct`) still says the field is "null until planned_entry_price snapshot is implemented", which no longer matches the code either way.

**Scope**
- At exit, snapshot `planned_entry_price` from the linked plan's `planned_entry_price` (fall back to the signal only if the plan has none, or drop the fallback — decide with the Data Model owner)
- Update the `data_model.md` `entry_delta_pct` description
- pytest for plan-priced, signal-only and neither cases; update `tests/e2e/mocks/trade-plan-lifecycle-backend.js`'s exit handler and the lifecycle test's worked entry delta

**Acceptance Criteria**
- A trade whose linked plan has a planned entry shows an entry delta against that price, whatever the signal price at exit
- `data_model.md` describes the field as built
- Tests above pass

---

### BLG-GOV-418 — Add the §25 DoQ checks as checkbox lines in the QA evidence template
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; Director of Quality
**Source:** ST-25 (EPIC-06, v9.16) — Arc 2 DoQ standards review (`docs/qa/arc2_doq_standards_review.md` §4) — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`shared_standards.md` v3.42 §25 adds three conditional DoQ checks (25.1 hand-off, 25.2 lifecycle, 25.3 data gate). ST-25's sealed AC named only `shared_standards.md`, so the Standard Sign-Off Block in `claude/system/templates/qa_evidence_template.md` does not yet show them. A signer working from the template alone can miss them, as the conditional Strategy-values line was designed to prevent for strategy values.

**Scope**
- Add one conditional checkbox line to the template's Standard Sign-Off Block pointing to `shared_standards.md` §25, in the same style as the "Strategy values checked" line
- CLAUDE.md §6 checklist for the template bump

**Acceptance Criteria**
- The template's Standard Sign-Off Block carries a §25 line requiring `25.1`/`25.2`/`25.3` entries or `§25: not applicable`
- Template version, `OPERATIONAL_GUIDE.md` §14 row and `prompt_change_log.md` updated in the same commit

---

### BLG-FE-283 — Carry entry price and signal from Research View's "Create Trade Plan"
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-27 (EPIC-06, v9.16) — Arc 2 user journey map (`docs/ux/arc2_user_journey_map.md` F-01) — 2026-11-10
**Effort:** XS (<1h plus a Playwright test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)
**Depends on:** BLG-FE-281 (market on the same link) — can ship together

**Problem**
Research View's "Create Trade Plan" opens `/TradePlan?ticker={ticker}` although the page already holds the signal's entry price and ID. The user retypes the entry and sees the Signal Context panel only if the signal is watchlisted. "Plan this" on Signals and Screener already passes `market`, `entry_price` and `signal_id` through `planThisUrl` (`trade_plan.md` §2).

**Scope**
- Build the Research View link with `planThisUrl` (or the same parameters) when the research response has a signal
- Playwright: Research → Create Trade Plan pre-fills the entry price and shows Signal Context

**Acceptance Criteria**
- From a Research View with a signal, "Create Trade Plan" opens a plan with the entry price pre-filled and the Signal Context panel shown
- Without a signal, the link still opens a plan for the ticker and market
- Playwright coverage passes

---

### BLG-FE-284 — Offer "Start Trade from Plan" right after a new plan is saved
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** ST-27 (EPIC-06, v9.16) — Arc 2 user journey map (`docs/ux/arc2_user_journey_map.md` F-02) — 2026-11-10
**Effort:** XS (<1h plus a Playwright test)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
"Start Trade from Plan" renders only in edit mode (`?edit=`). After saving a new plan the page shows "Trade plan saved successfully." with no way to start the trade, so the user opens Trade Plans and finds the plan: the journey's only 2-step hand-off, at the point of decision.

**Scope**
- After a successful create, show "Start Trade from Plan" for the saved plan (e.g. switch to the edit URL, or render the action from the created plan)
- Update `trade_plan.md` §10 if the entry point changes; Playwright coverage

**Acceptance Criteria**
- Immediately after saving a new, start-eligible plan, "Start Trade from Plan" is shown and opens Trade Entry pre-filled and linked
- Playwright coverage passes

---

### BLG-FE-285 — Give the Trade History filters, AI summary and view toggle light-theme colours
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** ST-09 (EPIC-03, 2026-11-06__release-v9.16) light-theme axe scan of Trade History — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
ST-09's light-theme axe scan of Trade History found dark-only regions outside the trade table: the filters panel (slate-600 text on #888f9a, 2.32:1), the AI Journal Summary header (text-slate-300, 2.19:1), the saved-filters select (1.45:1), the Table/Calendar toggle (cyan-400 3.39:1; slate-600 1.02:1), and two Select comboboxes with no accessible name (button-name, critical). None sit in ST-09's converted shells; they were dark-only in light before ST-09, so the ST-09 scan is limited to the table.

**Scope**
- Give each region the design_system.md §Light-Theme Colour Tokens pairs or app-* tokens
- Add accessible names to the two filter Selects and the saved-filters select
- Coordinate with Phase 3 content sweep BLG-FE-265

**Acceptance Criteria**
- An unscoped light-theme axe scan of Trade History with a journal row expanded reports no serious or critical finding
- The `include: 'table'` scope is removed from the TradeHistoryExpanded:light scan in tests/e2e/accessibility-axe-scan.spec.js

---

### BLG-QA-258 — Run the Arc 2 protocol's backend write-through checks on staging once
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA Lead; QA & Testing Owner
**Source:** PR #2231 agent-mediated review (Director of Quality), EPIC-06, v9.16 — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The two Arc 2 journey tests added by ST-24/ST-26 (`arc2-happy-path.spec.js`, `trade-plan-lifecycle.spec.js`) run against a mock backend that copies the link, stop and Plan vs Reality rules but cannot prove the real API performs them. The mock also leaves out the `get_unlinked_trade_plan_for_entry` auto-link fallback. `docs/qa/arc2_e2e_qa_protocol.md` §5.1 (M-01 to M-06) defines the staging checks that close this gap, but nothing schedules their first run, so the arc's write-through (plan link, auto-link, exit, partial exit, Plan vs Reality values) has never been verified end to end on a real database.

**Scope**
- Run protocol §5.1 M-01 to M-06 once on staging with a test portfolio
- Record date, tester and result per row; file any failure as its own item

**Acceptance Criteria**
- M-01 to M-06 each have a recorded staging result (M-04 and M-06 recorded against the known gaps `BLG-BE-211` / `BLG-BE-212` if those are not yet fixed)
- Any unexpected result has a backlog item

---

### BLG-QA-259 — Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing)
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Director of Quality; QA Lead
**Source:** PR #2231 agent-mediated review (Director of Quality), EPIC-06, v9.16 — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`docs/qa/playwright_coverage_matrix.md` (v1.5, last re-derived 2026-09-16 by BLG-QA-167) does not name 55 of the 159 spec files now in `tests/e2e/`, including v9.16's `plan-this.spec.js`, `trade-plan-suggested-size.spec.js`, `trade-plan-lifecycle.spec.js` and `arc2-happy-path.spec.js`. Specs are added every cycle with no step that registers them, so the matrix drifts back to stale after each manual re-derive.

**Scope**
- Re-derive the §2 Spec File Index from `tests/e2e/*.spec.js`
- Add a check (script or CI step) that fails when a spec file is missing from the index, or record a decision to retire the index in favour of generating it

**Acceptance Criteria**
- Every `tests/e2e/*.spec.js` file appears in the matrix index
- A mechanical check or a recorded retire/generate decision prevents the drift recurring

---

### BLG-OPS-216 — Give the visual snapshot workflow permission to push regenerated baselines
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner
**Source:** ST-09 (EPIC-03, 2026-11-06__release-v9.16), Update Visual Snapshot Baselines run 42865530371 — 2026-11-10
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
.github/workflows/update-visual-snapshots.yml regenerates baselines on the CI runner, then its push step fails with 403 (github-actions[bot] denied): the workflow has no `permissions: contents: write`. ST-09 had to commit the PNGs by hand from the run's artifact.

**Scope**
- Add `permissions: contents: write` to the workflow job
- Correct the stale header comment (it names only visual-snapshots.spec.js)

**Acceptance Criteria**
- A dispatch against an exec branch commits and pushes changed baselines with no 403

---

### BLG-FE-286 — Label the Trade Entry Risk % and date inputs and the market Select
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** EPIC-03 (2026-11-06__release-v9.16) Trade Entry light-theme axe scan, review pass 1 — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
axe on Trade Entry finds `label` (the Risk % number input and the entry date input have no associated label) and `button-name` (the market Select trigger has no accessible name). Both are critical, theme-independent and pre-existing; EPIC-03 added the first scan of this page. They are listed in `KNOWN_VIOLATIONS['TradeEntry:light']` in tests/e2e/accessibility-axe-scan.spec.js against this item.

**Scope**
- Associate a label (htmlFor/id) or add aria-label to the Risk % and entry date inputs
- Give the market Select trigger an accessible name

**Acceptance Criteria**
- `label` and `button-name` are removed from `KNOWN_VIOLATIONS['TradeEntry:light']` and the scan passes

---

### BLG-UX-10 — Decide whether the DashboardCard label should stay primary text or return to secondary
**Priority:** P3 (Low)
**Type:** UX / Design System
**Owner:** Head of UX & Design; Head of Specs Team
**Source:** EPIC-03 (2026-11-06__release-v9.16) agent-mediated Head of UX & Design review, pass 1; Product Owner accepted as built and asked for this item — 2026-11-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`design_system.md` v1.25 §Semantic Colour Tokens rule 5 sets the `DashboardCard` title to `text-app-fg`. ST-09 built it as specified, so the small uppercase card label, previously muted (`text-slate-600 dark:text-slate-400`), is now as bright as the card's figure in dark mode, which flattens the label/figure hierarchy. The decision record also mentions a `DashboardCard` "sub-label" that the component does not have, so the intended mapping is unclear.

**Scope**
- Head of UX & Design reviews the label/figure hierarchy on the Dashboard cards in both themes, with evidence rather than opinion
- If the label should be secondary: Head of Specs Team amends rule 5 to `text-app-muted` for the label and corrects the "sub-label" wording; the code change follows in the same story
- If it stays primary: record the decision and correct the "sub-label" wording

**Acceptance Criteria**
- Rule 5's `DashboardCard` entry names the label's token explicitly and drops the non-existent "sub-label", with the decision and its evidence recorded
- `DashboardCard.js` matches the amended rule

---

### BLG-FE-287 — Tell the user when "Improve with AI" cannot generate, instead of doing nothing
**✅ COMPLETE — 2026-12-29 (hotfix PR #2514, merge `ee1a8098`): both acceptance criteria are met (Playwright SC-TP-33). QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `5f81e82c`.**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Agent-mediated DoQ and Product Owner review of PR #2233 (EPIC-04, `2026-11-06__release-v9.16`), Product Owner finding — 2026-11-11
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The Trade Plan "Improve with AI" handler (`src/pages/TradePlan.js`) acts only when `POST /trade-plans/generate-plan` returns `data.available` and `data.fields`. When the backend has no Anthropic key, it returns `available: false`; on an error, the `catch` is empty. Either way the button stops loading and nothing changes, with no message. Since ST-12 (v9.16) removed the client-side `HAS_AI` check, the button shows in every build, so this silent case is reachable wherever the backend lacks a key or the call fails.

**Scope**
- Show a short inline message when the response has `available: false` or the request fails, for example "AI drafting is unavailable right now"; leave the form unchanged
- Add the message to `trade_plan.md` §5b
- Add a Playwright scenario that stubs `available: false` and asserts the message

**Acceptance Criteria**
- With `generate-plan` stubbed to `available: false`, clicking "Improve with AI" shows the message and the form fields are unchanged (Playwright)
- With the request stubbed to fail (500), the same message shows (Playwright)

---

### BLG-QA-261 — Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Cybersecurity & Trust Lead; Director of Quality
**Source:** Agent-mediated DoQ and Product Owner review of PR #2233 (EPIC-04, `2026-11-06__release-v9.16`), Director of Quality finding — 2026-11-11
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
CRA inlines every `REACT_APP_*` variable into the public bundle. `REACT_APP_ANTHROPIC_API_KEY` was passed from a GitHub secret into the Pages build from v4.3 until ST-12 (v9.16) removed it (`BLG-OPS-213`). Gitleaks did not catch this, because the repo held only `${{ secrets.X }}`, never the value. ST-12 AC 1 was checked once, by a manual grep. Nothing stops the same pattern coming back.

**Scope**
- Add a test that scans `.github/workflows/*.yml`, `.env*` and `playwright.config.js` for `REACT_APP_*` variables fed from `secrets.*` or named like a key, token or secret
- Allow-list `REACT_APP_API_KEY` (the app's own `X-API-Key`, public by design, `api_key_security_register.md` §6), with the reason in the test
- Run it in the existing CI Pytest suite

**Acceptance Criteria**
- The test fails when `REACT_APP_ANTHROPIC_API_KEY: ${{ secrets.REACT_APP_ANTHROPIC_API_KEY }}` is added back to `deploy.yml` (checked by mutation)
- The test passes on `main`, with `REACT_APP_API_KEY` as the only allow-listed entry

---

### BLG-OPS-219 — Update the Anthropic key's Scope and key type in the credential inventory and security register
**Priority:** P3 (Low)
**Type:** Operations / Security
**Owner:** Cybersecurity & Trust Lead
**Source:** Agent-mediated DoQ and Product Owner review of PR #2233 (EPIC-04, `2026-11-06__release-v9.16`), Director of Quality finding — 2026-11-11
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.17, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`external_api_credential_inventory.md` §3 and `api_key_security_register.md` §3 both say the Anthropic platform "does not support key-level scope restriction". The Anthropic console now creates keys scoped to one workspace, and lets a key belong to a service account rather than a person. Neither document says whether the key set on 2026-11-11 (ST-11) is workspace-scoped or a service-account key. A key tied to a person stops working if that person's access changes.

**Scope**
- Check in the console whether the 2026-11-11 key is workspace-scoped and whether it belongs to a service account
- Update the Scope row in both documents, and `anthropic_api_key_scope_review.md` if its finding is out of date
- If the key is personal or not workspace-scoped, record that, and plan the change for the 2027-10-28 rotation

**Acceptance Criteria**
- Both Scope rows match the console's current options and state the key's workspace and owner type, with the check date
- The 2027-10-28 rotation entry says whether the next key should be workspace-scoped and owned by a service account

---

### BLG-GOV-419 — Release Planning §1.3a: let a gate clearance also set a gate-worded Provisional-Target to TBD
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** Post-ship closure `2026-11-06__release-v9.16` STEP 8, deferred lessons-learnt patch `LL-v9.16-Release-03` (Release Planning Friction Item 3) — 2026-11-11
**Effort:** XS (<1h)
**Provisional-Target:** v9.21
*Retargeted 2026-12-22 from v9.20, Head of Specs Team; PMO Lead disposition (the user, in session) at the post-ship closure `2026-12-17__release-v9.20` §6 4th-closure age limit: converted, so this item now tracks AC 2 instead of a §6 row; AC 2 still waits on a Release Planning gate scan that clears a gate.*

**Problem**
When Release Planning §1.3a clears a gate in place, bound 2 of the `ESC-CLOSE-20261007-01` edit bounds allows only the `**Gate criteria:**` field and one dated note to change. An item whose `Provisional-Target` also holds gate language (for example `BLG-OPS-48`'s "~v4.9 (date-gated)") keeps that text, so every later gate scan lists it as a data-quality warning although the gate is gone. Only `groom backlog` can correct it today, a cycle or more later.

**Scope**
- In `release_planning_prompt.md` §1.3a bound 2, allow the same dated clearance note to replace gate language in `Provisional-Target` with `TBD`, and nothing else in that field
- Confirm with the Head of Specs Team that this stays within the `ESC-CLOSE-20261007-01` ruling, or record the ruling extension
- Apply the CLAUDE.md §6 checklist

**Acceptance Criteria**
- §1.3a states that a gate clearance may set a gate-worded `Provisional-Target` to `TBD` in the same edit, and lists it in `run_manifest.md`
- The next Release Planning gate scan after a clearance does not list the cleared item as a data-quality warning for its `Provisional-Target`

---

### BLG-BE-214 — Keep closed and abandoned trade plans terminal
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering
**Source:** `tests/test_lifecycle_transitions.py`, added in the post-v9.16 quality review with the Product Owner — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.18, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`data_model.md` §Trade Plan Lifecycle says `abandoned` and `closed` are terminal and "no code path transitions out of either". Two code paths do. `PUT /trade-plans/{id}` (`routers/trade_plans.py::update_plan()`) accepts any status change on a closed or abandoned plan. `add_position()` with an explicit `trade_plan_id` links an abandoned plan that has no `position_id` and sets it `active`, because `get_trade_plan_by_id()` has no status filter. The implicit `get_unlinked_trade_plan_for_entry()` path already excludes abandoned plans.

**Scope**
- `update_plan()`: return 400 when the stored status is `closed` or `abandoned` and the update changes `status`
- `add_position()`: do not link an explicit `trade_plan_id` whose status is `active`, `closed` or `abandoned`, and report `trade_plan_linked: false`
- Document the new 400 in `docs/specs/api_contracts/trade_plan_endpoints.md` and `docs/reference/openapi.yaml`

**Acceptance Criteria**
- The 5 `xfail` tests tagged `BLG-BE-214` in `tests/test_lifecycle_transitions.py` pass with their markers removed
- The contract and OpenAPI entries list the 400 for a status change on a terminal plan

---

### BLG-SPEC-230 — Make positions.md name one default Positions view
**Priority:** P4 (Trivial)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-11__release-v9.17` observation (`design_gate.md` §Notes), filed at Sprint Planning with Product Owner authorisation — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`docs/specs/frontend/pages/positions.md` names two different default views. §Table View is headed "Table View (default)" (line ~169), and the §Responsive Behavior table marks **Grid** "(default; v2.25 …)" (line ~912). A reader or test author cannot tell which view the page opens in.

**Scope**
- Check which view `src/pages/Positions.js` opens in by default (after v9.17 EPIC-01 merges, since ST-01/ST-02 rewrite the page)
- Correct the heading or table row that disagrees with the shipped default, with a Change Log row

**Acceptance Criteria**
- `positions.md` names exactly one default view, and it matches the shipped default in `Positions.js`

---

### BLG-SPEC-231 — Rename the Morning Briefing "Positions to Act On" card to "Positions to Watch" in dashboard.md
**Priority:** P4 (Trivial)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-11__release-v9.17` observation (`design_gate.md` §Notes; first noted in `dashboard.md` v4.0), filed at Sprint Planning with Product Owner authorisation — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`docs/specs/frontend/pages/dashboard.md` §1A Morning Briefing still names a "Positions to Act On" card (layout line ~175, Cards table line ~199). The shipped card is "Positions to Watch" (`ExitZoneCard.js`). The drift was noted at v4.0 but never filed, so the spec misnames a live card.

**Scope**
- Rename the card in §1A's layout line and Cards table to "Positions to Watch", and check that the row's data and empty-state columns match `ExitZoneCard.js`
- Remove the v4.0 "Observation (not changed here)" note and add a Change Log row

**Acceptance Criteria**
- `dashboard.md` no longer contains "Positions to Act On"; the §1A card row matches the shipped `ExitZoneCard.js` title and content

---

### BLG-FE-288 — Move the remaining shared components onto the semantic colour tokens
**Priority:** P3 (Low)
**Type:** Frontend / design system [U]
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** Sprint Planning `2026-11-11__release-v9.17` (RISK-02 boundary decision for ST-08 / `BLG-FE-265`, PMO Lead and Product Owner) — 2026-11-12
**Effort:** L (~3-4 days)
**Provisional-Target:** TBD
**Depends on:** `BLG-FE-265` (v9.17 ST-08, page-level sweep)

**Problem**
At v9.17 Sprint Planning, `BLG-FE-265`'s sweep was bounded to `src/pages/` in full plus any component that fails axe `color-contrast` on a routed page in the light theme. The component-only remainder was split out here. On 2026-11-11, `src/components/` held 251 `text-white` and 233 `bg-slate-800/900` classes in 87 files. Components left on dark-only classes will regress the light theme wherever they are reused.

**Scope**
- Replace dark-only colour classes in `src/components/` with the `app-*` semantic tokens (`design_system.md` §Semantic Colour Tokens, §Light-Theme Colour Tokens); remove redundant `dark:` pairs
- Regenerate visual baselines for both themes

**Acceptance Criteria**
- No bare `text-white` remains in `src/components/` outside coloured fills
- axe `color-contrast` still passes in the light theme on every routed page

---

### BLG-SPEC-232 — Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** ST-01 / EPIC-01 pre-commit `/code-review`, `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`positions.md` v2.25 §Stop Distance defines the "To stop" % on the GBP basis of the breach test (`current_price`, `current_trailing_stop`), and ST-01 built it that way. The Risk Dashboard's Stop Dist % moved to the API's native `stop_distance_pct` in `BLG-BE-155`, because the GBP figures mix entry FX with live FX. After an FX move, a US position can be "Near stop" (≤ 5%, red) on Positions and amber on the Risk Dashboard. The cell's native R can also disagree with its GBP %. The urgency sort uses the same %.

**Scope**
- Decide whether §Stop Distance and the near-stop tier should use the native basis (or the API's `stop_distance_pct`), as `risk_dashboard.md` §6 does
- Update `positions.md` and, if the basis changes, `src/lib/positionUrgency.js` (`stopDistancePct`)

**Acceptance Criteria**
- `positions.md` §Stop Distance names one basis, and it matches `risk_dashboard.md` §6
- For a US position whose FX has moved since entry, Positions and the Risk Dashboard show the same % (Playwright)

---

### BLG-FE-289 — Share the breach test and exit pills across the Positions decision-first table
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** ST-01 / EPIC-01 pre-commit `/code-review`, `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-01 left three small copies of shared logic. The BREACH badge (`StopValue` in `src/pages/Positions.js`) repeats the breach test inline with no grace check, while the urgency tier uses `isPostGraceStopBreach` (`grace_period === false`). If `grace_period` is null or missing, the badge shows a breach but the row is not ranked "Stop reached". The RISK OFF and STOP REACHED pills are hand-copied in `ActionNeeded`, `AlertsCell` and `TodayList.js`, so a colour or contrast fix must find every copy. `expandedIds` keeps the IDs of positions that have since closed.

**Scope**
- Use one breach predicate (from `src/lib/exitCondition.js`) for the badge and the tier
- Extract one RISK OFF pill and one STOP REACHED pill component, keeping `AlertsCell`'s `title` and `aria-label`, and use them in all three places
- Drop expanded IDs that are no longer in the open-position list

**Acceptance Criteria**
- The badge and the tier call the same predicate
- Each pill label has one component, used in `Positions.js` and `TodayList.js`
- The expanded set holds only open-position IDs
- The SC-POSDF, SC-TSC and SC-TL Playwright scenarios pass

---

### BLG-FE-290 — Tidy three small inconsistencies in the Positions decision-first table
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** ST-02 / EPIC-01 pre-commit `/code-review` (findings in ST-01 code not covered by BLG-FE-289), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Three small gaps in ST-01's Positions code. "Grace ends today" in `ActionNeeded` (`src/pages/Positions.js`) tests `grace_days_remaining === 1`, while `TodayList.js` tests `Number(p.grace_days_remaining) === 1`, so a string `"1"` shows the copy on Home but "—" on Positions. A `?position=` deep link adds the ID to `expandedIds` even in Grid view, which has no expansion, so switching to Table later shows that row already open for no visible reason. The `openPositions` `useMemo` keys on `[positions]` behind an eslint-disable instead of on its real input, and `ActionNeeded` recomputes `getUrgencyTier` on every render although `sortByUrgency` already computed it.

**Scope**
- Use one "grace ends today" helper in `ActionNeeded` and `TodayList.js`
- Expand a deep-linked row only when the Table view is active (or clear the expansion on a view switch)
- Key the `openPositions` memo on its real input without the eslint-disable, and pass the computed tier to `ActionNeeded`

**Acceptance Criteria**
- A position with `grace_days_remaining: "1"` shows "Grace ends today" on both Home and Positions (Playwright)
- A `?position=` deep link opened in Grid view, then a switch to Table, shows no row expanded (Playwright)
- No `react-hooks/exhaustive-deps` disable remains on the `openPositions` memo

---

### BLG-SPEC-233 — Decide where an in-grace position already below its stop sorts on Positions
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-02 / EPIC-01 pre-commit `/code-review`, `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`positions.md` v2.25 §Urgency Order gives in-grace rows no stop distance, so they sort last in tier 4. An in-grace position whose price is already below its trailing stop, even one showing "Grace ends today", is therefore listed after positions 16% or more from their stop, although it becomes a stop breach at the next session. That works against "Sorted by what needs attention first". SC-POSDF-01 locks the current order.

**Scope**
- Decide whether such rows sort first within tier 4 (for example by grace days remaining, or by raw distance), keeping the rule display-only (§13)
- Record the decision in `positions.md` §Urgency Order

**Acceptance Criteria**
- `positions.md` records the decision with a date and the deciding owner
- If the order changes, a follow-up frontend item is filed to implement it and update SC-POSDF-01 and SC-POSDC-01

---

### BLG-FE-291 — Count Dashboard Card 3 with the same in-grace rule as the grace view it opens
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** ST-04 / EPIC-01 pre-commit `/code-review`, `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
Since ST-04, Dashboard Card 3 "In Grace Today" links to `/Positions?grace=open`. It counts positions with `grace_days_remaining > 0 || grace_end_date || status === "GRACE"`, with no open-status or `grace_period` check. The grace view it opens uses `grace_period === true` on open positions (`isInGrace`). A position matching only the looser rule makes the card show a count that the grace view does not list, and the link then opens no grace entry.

**Scope**
- Count Card 3 with `isInGrace` on open positions, and take "Next expires" from the same set
- Confirm the rule in `dashboard.md` Card 3

**Acceptance Criteria**
- With one open position in grace and one closed position with a `grace_end_date`, Card 3 shows 1 (Playwright)
- Card 3's count equals the number of rows in the grace view for the same data

---

### BLG-SPEC-234 — Settle three grace display rules left open by the single grace view
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-04 / EPIC-01 pre-commit `/code-review`, `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
Three grace rules disagree after ST-04. First, `risk_dashboard.md` v0.1.16 §5.2 says "Next ends in {n} day(s)" from the lowest `grace_days_remaining`, with "Ends today" when it is 1. Read literally, 2 gives "in 2 days" while 1 gives "today", which skips a day and disagrees with the Positions strip's "next ends" date. ST-04 shipped `n − 1` ("Next ends in 1 day" for 2) and "Grace period has ended" for 0, as an intent reading. Second, the expanded row's Grace pill (`positions.md` §Grace Days Remaining Column) shows "Day {holding_days + 1} of 10", while §Grace Period View uses "Day {min(11 − grace_days_remaining, 10)} of 10". The two can differ for one position. Third, §Grace Period View's row ID `grace-row-{ticker}` is not unique when two open lots share a ticker.

**Scope**
- Confirm or amend the `risk_dashboard.md` §5.2 wording to the `n − 1` convention and the 0-day text ST-04 shipped
- Pick one day convention for the Grace pill and the grace view, and file a frontend item if the code must change
- Make the grace row ID unique per position (for example `grace-row-{id}`), and file a frontend item for it

**Acceptance Criteria**
- `risk_dashboard.md` §5.2 states the shipped next-end wording, or a frontend item is filed to change the code
- `positions.md` uses one grace day convention throughout
- `positions.md` §Grace Period View names a per-position row ID

---

### BLG-SPEC-235 — Decide whether the grace view lists positions whose grace has just ended
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** EPIC-01 agent-mediated Director of Quality review (ST-04), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`positions.md` §Grace Period View says the view lists "every open position in grace (`grace_period === true`)" and also carries over the `grace_days_remaining = 0` sentence ("Grace period has ended…"). A position at 0 days has `grace_period === false` in `GET /positions`, so that sentence can only appear if the view also lists alert rows. ST-04 lists them: a grace-period alert whose position is not flagged in grace is shown, as is any alert while `GET /positions` is empty. As a result, the Positions strip can count one more position than the Risk Dashboard panel and Dashboard Card 3, which count `grace_period` positions only. With the SC-POSGV fixture, the strip reads "5 positions in grace" and the panel reads "4 positions in grace period". Two related copy points came from the follow-up code review. First, the carried-over body sentence says "Your grace period ends in 1 day" when `grace_days_remaining` is 1, while the same row reads "Day 10 of 10", the table says "Grace ends today", and the Risk panel says "Ends today". Second, the expanded row's Grace pill shows a "Day N of 10" badge for any non-null `grace_days_remaining`, even after grace has ended (see also BLG-SPEC-234's day-convention point).

**Scope**
- Decide whether the grace view (and its strip count) includes just-ended positions, or whether the count and the list should differ
- Record the rule in `positions.md` §Grace Period View, and in `risk_dashboard.md` §5.2 and `dashboard.md` Card 3 if their counts change
- Settle the days-left sentence for `grace_days_remaining = 1` (for example "Your grace period ends today.") and whether the expanded-row Grace pill shows after grace ends
- File a frontend item if the code must change

**Acceptance Criteria**
- `positions.md` §Grace Period View states which positions it lists and what the strip counts
- The Positions strip, Risk Dashboard panel and Card 3 counts agree for the same data, or the spec explains why they differ

---

### BLG-FE-292 — Fix four small gaps in the Positions decision-first code
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** EPIC-01 pre-commit `/code-review` of the ST-04 contrast fix (branch-wide findings in ST-01 and ST-03 code), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Four small gaps in the v9.17 Positions code. First, `stopDistanceR` (`src/lib/positionUrgency.js`) has no `stop > 0` guard, unlike `stopDistancePct`. With `current_trailing_stop_native = 0` it reports a large made-up R (for example "10.4R · —"). Second, when there is no trailing stop, `StopValue` falls back to `stop_price`, but `StopDistance` and the urgency tier read only `current_trailing_stop`. That row shows a stop but gets no distance and sorts last in tier 4. Third, the `drawdown-status` query is written out twice in `src/pages/Positions.js`, in `PositionsWarningStrip` and `Positions()`, under one cache key. A nearby comment also still names the removed `DrawdownReviewPrompt`. Fourth, `?grace=open` stays in the URL, so following the same link again while on Positions does not re-open or re-scroll a collapsed grace entry.

**Scope**
- ~~Guard `stopDistanceR` on a positive stop~~ Done 2026-12-23 (v9.21, EPIC-01): R comes from the server, and a missing or 0 stop uses the initial stop
- ~~Decide with the spec owner whether the distance and tier use the `stop_price` fallback, and apply the decision~~ Settled 2026-12-23 (v9.21, EPIC-01): every stop field falls back to the initial stop, so they agree (`position_endpoints.md` v2.30.0)
- Extract one `useDrawdownStatus()` hook and fix the stale comment
- Drop `?grace=open` after it is handled, as `?position=` does, or re-open the entry on each arrival

**Acceptance Criteria**
- A position with `current_trailing_stop_native = 0` shows "—" for R (unit or Playwright test)
- One `drawdown-status` query definition remains in `Positions.js`
- Following `/Positions?grace=open` twice re-opens a collapsed grace entry (Playwright)

---

### BLG-SPEC-236 — Decide whether a fresh "Data as of" line belongs in the Positions warning strip
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** PR #2256 agent-mediated Product Owner review (EPIC-01, ST-03), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`positions.md` §Warning Strip makes the staleness entry active whenever `MetricsStalenessIndicator` would render, and ST-03 implemented that literally. The indicator renders whenever analytics have synced at all, including the fresh state ("Data as of 5 mins ago"). So the "Warnings" strip shows on almost every visit with an entry that is not a warning. That goes against the design record's intent (§6: "a quiet portfolio shows no strip and no gap") and weakens the strip as a signal.

**Scope**
- Decide whether the staleness entry is active only when the data is stale (4 hours or more), and where the fresh "Data as of" line goes (for example, the page header)
- Update `positions.md` §Warning Strip, and file a frontend item if the code must change (SC-STALE-04 and SC-POSWS-06 assert the current behaviour)

**Acceptance Criteria**
- `positions.md` §Warning Strip states when the staleness entry is active
- With fresh data and no other warning, the spec says whether a strip renders

---

### BLG-SPEC-237 — Decide whether data_model.md migration headings may carry their DS-nn identifier
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Data Model & Domain Schema Owner; Head of Specs Team
**Source:** ST-09 pre-commit `/code-review` high, EPIC-04, `2026-11-11__release-v9.17` — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
CLAUDE.md §2 says task, story and ticket references must never appear in document section headings. Every migration block in `docs/specs/data_model.md` is headed `## DS-nn — <description> (vX.YY, date)`, from DS-01 to DS-40 (ST-09 added DS-40 in the same form to stay consistent). Other documents cite these blocks as "`data_model.md` DS-nn", so the identifier works as a stable anchor rather than a ticket reference, but the rule does not say so.

**Scope**
- Decide whether a migration identifier in a `data_model.md` heading is allowed (and record the exception in CLAUDE.md §2 or `shared_standards.md`), or move the identifier out of the headings
- If moved: rename the 40 headings and update every "DS-nn" cross-reference that relies on the heading text

**Acceptance Criteria**
- The rule for `data_model.md` migration headings is written down in one place
- `data_model.md` headings follow it

---

### BLG-SPEC-238 — Reword the Today list Stops moved rules to match how stop moves are recorded
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-10 (EPIC-04, `2026-11-11__release-v9.17`), DEV-EPIC04-ST10-01 — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`dashboard.md` §1B says stops are moved only by the nightly job, which writes `stop_last_moved_date`, and TL-09 lists positions whose date is "the latest nightly run date". Since v9.17 ST-09 (ruling 2026-11-13), both stop recompute paths record a move, and `GET /positions` has no run date, so `TodayList.js` shows moves dated today or the previous weekday (UTC), a ruling made in session on 2026-11-13 and recorded as DEV-EPIC04-ST10-01. On a weekday afternoon the group can mix the previous weekday's moves with today's, and the rule exists only in code and the deviation note. Separately, Recent Activity's empty state still says "Trades and stop updates will appear here." although that card no longer shows stop updates (ST-09 removed the dead branch; `v7.2-dashboard-tradeplan-ux-hardening.spec.js` asserts the text).

**Scope**
- Reword §1B (Stops moved row, "why it is here", Data dependency) and TL-09 to say moves come from either recompute path and how the latest date is chosen
- Write the today-or-previous-weekday window into §1B, or replace it with an API run date (file a backend item if so)
- Decide the Recent Activity empty-state copy (§4A) and update the v7.2 spec assertion if it changes

**Acceptance Criteria**
- §1B and TL-09 match the shipped behaviour or a filed item changes the behaviour
- DEV-EPIC04-ST10-01 is closed in `dashboard.md` Known Deviations
- Recent Activity's empty-state copy is settled in §4A

---

### BLG-FE-293 — Stop the Strategy Compliance panel clipping its table on narrow screens
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** PR #2256 agent-mediated Director of Quality review (EPIC-01, ST-02), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
Since ST-02, the Positions Table view is usable at phone width as decision cards. The Strategy Compliance panel below the cards (`src/components/positions/StrategyCompliancePanel.js`) wraps its per-position table in `overflow-hidden` with no horizontal scroll or card layout. At 390 px its right-hand columns (Size Compliance and beyond) are clipped and cannot be reached. SC-POSDC-02 does not catch this because it mocks the compliance data as empty. The page itself does not scroll sideways.

**Scope**
- Make the compliance table reachable below `md` (an `overflow-x-auto` wrapper, or stacked rows)
- Extend SC-POSDC-02 to run with compliance rows present

**Acceptance Criteria**
- At 390 px with compliance rows, every column of the compliance table can be reached and the page has no horizontal scroll (Playwright)

---

### BLG-TECH-34 — Split src/pages/Positions.js into smaller modules
**Priority:** P3 (Low)
**Type:** Platform / Technical Debt
**Owner:** Head of Engineering
**Source:** PR #2256 agent-mediated Director of Quality review (EPIC-01), `2026-11-11__release-v9.17` — 2026-11-12
**Effort:** M (~1–2d)
**Provisional-Target:** TBD

**Problem**
After EPIC-01, `src/pages/Positions.js` is 1,549 lines (1,211 on `main` before it). One file holds the page, the warning strip and its four content components, the decision table and cards, the trail stop modal and several queries. Later stories that touch the page (v9.17 EPIC-03 ST-08 and EPIC-07 ST-19 rebase onto it) will meet conflicts more often and are harder to review. The `drawdown-status` query is already defined twice in the file (BLG-FE-292).

**Scope**
- Move the warning strip and its content components, the decision table and cards, and the trail stop modal into `src/components/positions/`
- No behaviour change; existing Playwright specs pass unchanged

**Acceptance Criteria**
- `Positions.js` is under 600 lines
- The full Playwright suite passes with no spec changes

---

### BLG-TECH-35 — Add two source guards: a page-size warning and a shared grace predicate lint
**Priority:** P3 (Low)
**Type:** Platform / Technical Debt
**Owner:** Head of Engineering
**Source:** EPIC-01 retrospective on its 12 backlog filings, `2026-11-11__release-v9.17`, user-directed — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Two EPIC-01 filings come from drift that a guard would have flagged as it happened. `BLG-TECH-34`: `src/pages/Positions.js` grew from 1,211 to 1,549 lines with nothing to warn about it. `BLG-FE-289` and `BLG-FE-291`: "is this position in grace" is written several ways (`grace_period === true`, `=== false`, truthy `p.grace_period`, `grace_days_remaining > 0 || grace_end_date || status === "GRACE"`), so surfaces that link to each other count different sets.

**Scope**
- A CI check that warns (non-blocking) when a file under `src/pages/` or `src/components/` passes 1,000 lines, naming the file
- An ESLint `no-restricted-syntax` rule in `eslint.config.mjs` that flags direct comparisons on `grace_period` outside `src/lib/positionUrgency.js`, pointing to `isInGrace` (depends on BLG-TECH-33 for the flat config to load)

**Acceptance Criteria**
- A PR that grows a page past 1,000 lines shows the warning
- `npx eslint` on a file comparing `p.grace_period === true` outside `positionUrgency.js` reports the rule

---

### BLG-BE-216 — Use stop_last_moved_date for the Strategy Compliance panel's Stop Age
**Priority:** P3 (Low)
**Type:** Enhancement
**Owner:** Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner
**Source:** PR #2257 agent-mediated Product Owner review (EPIC-04, ST-09), `2026-11-11__release-v9.17` — 2026-11-13
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
`compliance_service.py` approximates a position's Stop Age as `holding_days` "because the positions table has no stop_updated_at column" (module docstring and `_compute_stop_age`). Since v9.17 ST-09 (DS-40), `positions.stop_last_moved_date` records the UTC date a stop recompute last raised the stop. The panel still reports the worst-case age, so a stop raised yesterday on a 40-day position shows as 40 days old.

**Scope**
- Stop Age = days since `stop_last_moved_date` when set; keep `holding_days` (or days since grace ended) when it is NULL, since no earlier move was recorded
- Update `positions.md` §Strategy Compliance Panel and the `compliance_service.py` docstrings to the new rule
- Unit tests for set, NULL and in-grace cases

**Acceptance Criteria**
- With `stop_last_moved_date` set, Stop Age is the whole days since that date (pytest)
- With it NULL, Stop Age is unchanged from today's behaviour (pytest)
- The spec states both cases

---

### BLG-QA-263 — Test the Today list Stops moved window on weekend and mid-week clocks
**Priority:** P3 (Low)
**Type:** Test Gap
**Owner:** QA & Testing Owner
**Source:** PR #2257 agent-mediated Director of Quality review (EPIC-04, ST-10), `2026-11-11__release-v9.17` — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`stopsMovedWindow()` in `TodayList.js` returns today and the previous weekday (UTC): Monday → Friday, Tuesday → Monday, Saturday and Sunday → Friday (DEV-EPIC04-ST10-01). Every Stops moved scenario in `tests/e2e/dashboard-today-list.spec.js` runs with the clock fixed on Monday 2026-11-09, so only the Monday → Friday case is tested. The other cases were checked by hand with a node script before commit. CI has no frontend unit tests yet (`BLG-QA-262`).

**Scope**
- Cover Tuesday, Saturday and Sunday clocks: either Playwright scenarios with `page.clock.setFixedTime` on those days, or unit tests for `stopsMovedWindow` once `BLG-QA-262` lands
- Include a clock near UTC midnight to pin the UTC (not local) date

**Acceptance Criteria**
- Tuesday, Saturday and Sunday clocks each assert which dated moves show and which do not
- The tests run in CI

---

### BLG-SPEC-239 — Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R
**Priority:** P3 (Low)
**Type:** Specification / Strategy copy
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Source:** PR #2258 (ST-19/EPIC-07, cycle `2026-11-11__release-v9.17`), agent-mediated Product Owner review — 2026-11-13
**Effort:** S (~0.5 day decision and spec; build effort depends on the option chosen)
**Provisional-Target:** TBD

**Problem**
`classify_position()` (`backend/services/position_lifecycle_service.py:124`) marks a position EXIT ZONE at a fixed `entry + 2 × (entry − initial_stop)`. Every trade plan also carries its own `r_target` (for example 3R), which the Trade Plan, Research and Grace views show. A user with a 3R plan sees "EXIT ZONE" and "Review the stop or exit" at 2R, a full R before their own target. After ST-19 the tooltip no longer states a number, so nothing on screen tells the user which threshold applies. The `2` is a bare literal, not a named constant, and `strategy_rules.md` defines no R-multiple rule.

**Scope**
- With the Strategy Rules & System Intent Owner, choose one: (a) keep the fixed 2R and name it (a `strategy_rules.md` §11 entry or a named backend constant, with the reason it ignores the plan); (b) use the linked trade plan's `r_target` when one exists, falling back to 2R; (c) another rule
- Update `position_lifecycle_states_registry.md` and `positions.md` §Position Lifecycle State Badge to state the chosen rule; file a build item if the choice changes behaviour

**Acceptance Criteria**
- The decision and its date are recorded by the Strategy Rules & System Intent Owner
- `position_lifecycle_states_registry.md` and `positions.md` state where the Exit Zone threshold comes from, and the backend threshold is a named constant or reads from the stated source
- `scripts/check_strategy_copy.py` passes

---

### BLG-QA-264 — Confirm the momentum_signal_runs index on staging and update the drift detector triage record
**Priority:** P4 (Trivial)
**Type:** QA / Test Tooling
**Owner:** QA & Testing Owner; Data Model & Domain Schema Owner
**Source:** ST-20/EPIC-07, cycle `2026-11-11__release-v9.17` (staging run `docs/ops/data_model_drift_runs/2026-11-13_staging.json`), PR #2258 agent-mediated Director of Quality review — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
The 2026-11-13 read-only staging run reported `idx_momentum_signal_runs_portfolio_date` (DS-39) as missing. It is probably the lazy-creation pattern (the table and index are made on first use), but the run cannot tell, because the detector skips absent tables (`2026-11-13_staging_triage.md`). Separately, `data_model.md` §Drift Detector Triage (v2.60) still explains `idx_trade_plans_ticker` as reported because "the detector reads rollback SQL: BLG-QA-223", which ST-20 fixed, and it does not point to the new runs folder.

**Scope**
- With the owner's permission, run one read-only catalog query on staging for `momentum_signal_runs` and its index; record the result in a dated triage under `docs/ops/data_model_drift_runs/`
- In `data_model.md` §Drift Detector Triage, mark the `idx_trade_plans_ticker` row resolved by ST-20 (v9.17) and link `docs/ops/data_model_drift_runs/`

**Acceptance Criteria**
- `idx_momentum_signal_runs_portfolio_date` has a recorded disposition (present, known lazy-creation pattern, or needs live action) with the query evidence cited
- `data_model.md` §Drift Detector Triage no longer describes the rollback-SQL false positive as open, and links the runs folder

---

### BLG-QA-265 — Have check_data_model_drift.py say when a missing index's table is absent
**Priority:** P4 (Trivial)
**Type:** QA / Test Tooling
**Owner:** QA & Testing Owner; Data Model & Domain Schema Owner
**Source:** ST-20/EPIC-07, cycle `2026-11-11__release-v9.17`, retrospective on PR #2258's filings (BLG-QA-264), user-directed — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
The detector reports a documented index or CHECK constraint as missing without saying whether its table exists. Tables created lazily on first use (the audit-log tables, `momentum_signal_runs`) therefore show up as missing indexes on staging, and each one needs a separate catalog query to classify. Four of the 2026-11-13 run's 7 index findings were this case, and one (`idx_momentum_signal_runs_portfolio_date`) had to be filed as BLG-QA-264 because the run could not tell.

**Scope**
- In the same read-only run, look up the table each documented index belongs to (from its `ON <table>` clause) and check `information_schema.tables` (a SELECT, like the existing queries)
- Report missing names in two groups: table present (real drift) and table absent (lazy creation or not deployed); include the group in `--json`
- Unit test the `ON <table>` parsing and the grouping with a fixture

**Acceptance Criteria**
- A run lists missing indexes whose table is absent separately from those whose table exists, in text and `--json` output
- `tests/test_check_data_model_drift.py` covers the parsing and grouping; the tool still issues only SELECT statements (`test_tool_issues_only_select_statements`)

---

### BLG-GOV-423 — Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team
**Source:** ST-20/EPIC-07, cycle `2026-11-11__release-v9.17`, retrospective on PR #2258's filings (BLG-QA-264), user-directed — 2026-11-13
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`execution_prompt.md` STEP 3.1.A step 10a's resolving-commit discipline (LL-v9.0-P4-01) makes a story that closes a filed `DEV-*` deviation update that deviation's fields in the same commit. It does not cover other recorded known issues, such as a "false positive" row in a spec's triage table. ST-20 fixed the `idx_trade_plans_ticker` false positive, but `data_model.md` §Drift Detector Triage still says the detector reads rollback SQL, and the execution write scope (spec edits for deviations only) kept the story from correcting it. The stale row became part of BLG-QA-264.

**Scope**
- Extend step 10a's resolving-commit discipline, and §7's spec write scope, to a known false positive or known-issue row in a canonical spec or `docs/ops` record that the story's fix resolves: mark it resolved with the story and commit, nothing else
- CLAUDE.md §6 governance file checklist in the same commit

**Acceptance Criteria**
- `execution_prompt.md` step 10a and §7 allow and require that update, limited to marking the row resolved
- The rule cites the ST-20 / `data_model.md` §Drift Detector Triage case

---

### BLG-BE-217 — Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market
**Priority:** P3 (Low)
**Type:** Backend Engineering / Correctness
**Owner:** Head of Engineering
**Source:** EPIC-06 agent-mediated Director of Quality review, round 1 (finding 2), ST-15 (`BLG-OPS-217`), cycle `2026-11-11__release-v9.17` — 2026-11-13
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-15 made `get_current_price()` return UK prices in pounds, converted from the Yahoo quote's own currency (`GBp`/`GBX` are pence; some London listings, such as VUSA.L, are quoted in `GBP`), and removed the callers' "UK and above 1000 means pence" guesses. Two guesses of the same kind remain. The nightly stop update divides a UK ATR by 100 when it is above 100 (`position_service.py`, `atr_value > 100`): a pence ATR below 100 (a share under about £30 with a normal daily range) is kept as pounds, and a pounds ATR above 100 would be divided. Custom price alerts (`alerts_service.py`) call `get_current_price(ticker)` with no market, because `price_alerts` has no market column, so a UK alert ticker stored without `.L` is priced as a US ticker.

**Scope**
- Give `calculate_atr()` (or its UK data path) the bar currency and convert pence ATRs to pounds at the source, as `to_major_currency_units()` does for prices; remove the `atr_value > 100` rule
- Price alerts: store or derive the market (or require `.L` on UK alert tickers) and pass it to `get_current_price()`; state the units of the alert threshold in the alerts contract

**Acceptance Criteria**
- A UK ATR of 8.5p and one of 250p both reach the stop calculation as £0.085 and £2.50; a pounds-quoted ATR is unchanged (unit tests)
- A UK price alert on a ticker without `.L` is priced from the `.L` symbol (unit test)

---

### BLG-BE-218 — Convert screener and ATR prices for UK listings from the quote currency, not always by 100
**Priority:** P3 (Low)
**Type:** Backend Engineering / Correctness
**Owner:** Head of Engineering
**Source:** EPIC-06 agent-mediated Director of Quality review, round 2 (finding 2), ST-15 (`BLG-OPS-217`), cycle `2026-11-11__release-v9.17` — 2026-11-13
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Since ST-15 (`c341eee7`), `get_current_price()` converts a UK price from the Yahoo quote's own currency: `GBp`/`GBX` are divided by 100, `GBP` is kept. Some London listings are quoted in pounds (VUSA.L `GBP` 109.3125, checked 2026-11-13). Two other paths still always divide UK values by 100. `signal_service.py` (signal generation) divides every UK screener price and ATR by 100, and `pricing.calculate_atr()` divides every `.L` ATR by 100. For a pounds-quoted listing, both come out 100× too small: the suggested size, stop distance and ATR for a signal on such a listing would be wrong. Both behaved this way before v9.17. This item is separate from `BLG-BE-217`, which covers the nightly stop update's `atr_value > 100` rule and price alerts with no market.

**Scope**
- Carry the bar data's currency through the screener and ATR paths (Yahoo chart `meta.currency`), and convert with `pricing.to_major_currency_units()`
- Unit tests for a pence-quoted and a pounds-quoted London listing in both paths

**Acceptance Criteria**
- A `GBp` listing's price and ATR are divided by 100 and a `GBP` listing's are kept, in signal generation and in `calculate_atr()` (unit tests)

---

### BLG-BE-219 — Stop P&L reconciliation flagging partial exits and pre-BLG-TECH-07 closed trades
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Source:** ST-11 (EPIC-05, v9.17) — found by the pre-commit /code-review of the close-on-exit change — 2026-11-13
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
`pnl_reconciliation_service.reconcile_pnl_vs_trade_plans()` (`pnl_export_reconciliation.md` §3) raises `trade_history_plan_not_closed` for every `trade_history` row whose linked plan is not `closed`. A partial exit writes a `trade_history` row while its plan correctly stays `active` (ST-11, `data_model.md` §Trade Plan Lifecycle), so each partial exit is a false mismatch. It also raises `closed_plan_no_trade_history` for a closed plan whose position's `trade_history` rows predate `trade_history.position_id` (BLG-TECH-07, `position_id` NULL). The DS-41 backfill (v9.17) closes such plans, so they now appear as new mismatches.

**Scope**
- Flag `trade_history_plan_not_closed` only when the position itself is closed
- Match legacy `trade_history` rows by ticker, market and exit date when `position_id` is NULL, or exclude them and report a separate legacy count
- Update `pnl_export_reconciliation.md` §3

**Acceptance Criteria**
- A partial exit on a plan-linked position produces no mismatch (pytest)
- A closed plan whose `trade_history` row has `position_id` NULL is not reported as `closed_plan_no_trade_history`, or is reported in a separate legacy count (pytest)
- §3 describes both rules

---

### BLG-FE-297 — Word the Trade Plan stored-stop line for an untouched pre-filled stop, without "§5"
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated PR #2260 review (EPIC-05, v9.17), Product Owner UX comment — 2026-11-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
When the trader changes Planned Entry after ST-14's stop pre-fill, `plan-stored-stop-note` calls the system's own untouched pre-filled stop "your stop" and shows a second, different system stop. "§5" means nothing to a trader.

**Scope**
- Distinguish a pre-filled stop from a typed one in the line's copy
- Replace "§5" with plain wording such as "the strategy's 5×ATR rule"
- Update `trade_plan.md` §5f

**Acceptance Criteria**
- With an untouched pre-filled stop and a changed entry, the line says the stop came from the signal (Playwright)
- The line contains no "§5"
- `trade_plan.md` §5f matches the copy

---

### BLG-FE-299 — Show the Discipline & Compliance window, or pass the page period to its endpoint
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** Sprint Execution, ST-06 (EPIC-02, cycle `2026-11-11__release-v9.17`), found while testing the Performance page period selector (PF-07) — 2026-11-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
`DisciplineComplianceSection` (`analytics.md` §17, now in the Performance page's Compliance section) passes the page period to `api.analytics.complianceMetrics(period)`, but that client function ignores its argument and `GET /analytics/compliance-metrics` takes no period (`backend/routers/analytics.py`). Changing the period selector refetches the section but always shows the same window, while the rest of the page changes. A user can read the §17 figures as belonging to the selected period. The gap existed on the old Analytics page; ST-06 recorded it in `performance.md` v1.1 §3 without changing it.

**Scope**
- Decide with the Metrics Definitions & Analytics Canonical Owner whether §17 should follow the page period
- Either add a `period` query to `GET /analytics/compliance-metrics` (contract, OpenAPI, service) and send it from `api.analytics.complianceMetrics`, or show the section's fixed window in its heading and stop refetching on a period change
- Update `analytics.md` §17 and `performance.md` §3

**Acceptance Criteria**
- Either: changing the Performance period selector requests `/analytics/compliance-metrics` with that period and the §17 figures change (Playwright request capture); or: the section states its fixed window and is not refetched on a period change (Playwright)
- `performance.md` §3 and `analytics.md` §17 describe the chosen behaviour

---

### BLG-FE-301 — Tidy the Performance Summary card order and the "Not enough trades" call to action
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated PR #2261 review (EPIC-02, cycle `2026-11-11__release-v9.17`), Product Owner P3-1, P3-2 finding — 2026-11-16
**Effort:** XS (<1h plus a Playwright check)
**Provisional-Target:** TBD

**Problem**
The Summary cards render Total P&L, Win Rate, Profit Factor, Total Trades, Expectancy, but `performance.md` §4 lists Total Trades before Profit Factor. The "Not enough trades" block's button reads "Enter Your First Position" even when its body says the user already has trades in the period, and when the period has too few trades the same block and button appear twice (Summary and Analytics).

**Scope**
- Put the cards in the §4 order, or update §4 to the built order
- Use a period-aware action when the user has trades (for example "Choose a longer period" opening the period selector), keep "Enter Your First Position" only at zero trades
- Show the block once (Summary) and a short pointer in Analytics, or decide to keep both

**Acceptance Criteria**
- Card order matches `performance.md` §4 (Playwright)
- With 1+ trades and too few for analytics, the action is not "Enter Your First Position" (Playwright); with 0 trades it is
- `performance.md` §6 describes the chosen empty-state layout

---

### BLG-FE-302 — Harden the section index and Performance deep links
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated PR #2261 review (EPIC-02, cycle `2026-11-11__release-v9.17`), Director of Quality P3-1, P3-2, P3-3, P3-5 finding — 2026-11-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
Four small gaps in the ST-06/ST-07 deep-link and section-index code. (1) `Performance.js` marks the page settled when `useIsFetching()` is 0 after `/analytics/metrics` resolves, but CohortAnalysis, RMultipleDistribution, TradePlanTagFilter and MarketCorrelationSection start fetching only after they mount, so `?section=compliance` can jump before they load and then be pushed down (no scroll anchoring in Safari). (2) `SectionIndex.js` always calls `preventDefault()`, so Ctrl/Cmd/Shift-click does an in-page jump instead of opening a new tab, despite the real href. (3) Moved components (`DisciplineComplianceSection`, `Arc5ComplianceSection`, `TradePlanCompletionRateSection`, `ReportViews` Monthly) still render `<h2>` inside the new sections whose own heading is `<h2>`, flattening the outline; Arc 5's comment overstates what `id="strategy-compliance"` still does. (4) On Trade Plan, `/TradePlan?edit=<missing id>&section=rules` never jumps, because `formPopulated` is not set when the edit query errors.

**Scope**
- Settle only after `fetching` stays 0 for a commit after the metrics load (or let AnalyticsSection report loaded)
- Return early from the link click on a non-primary button or a modifier key
- Demote the moved components' section headings to `<h3>` (or add a heading-level prop); correct the Arc 5 comment
- Set `formPopulated` when the edit query errors

**Acceptance Criteria**
- `?section=compliance` lands on Compliance with a delayed analytics response (Playwright with a slow Cohort/Market Correlation stub)
- Ctrl-click on a section link does not change `?section=` in the current page (Playwright)
- The Performance page heading outline has the four section headings as the only `<h2>` (Playwright or axe `heading-order`)
- `/TradePlan?edit=<missing>&section=rules` jumps to Rules once the error state shows (Playwright)

---

### BLG-QA-266 — Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Agent-mediated PR #2261 review (EPIC-02, cycle `2026-11-11__release-v9.17`), Director of Quality P3-4 finding — 2026-11-16
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`journal.md` §3 and JA-17 say Red flags refetches 300 ms after typing stops. SC-JNL-17 uses `fill('AAPL')`, which sends one input event, so it proves "300 ms after one change" but not that the timer restarts on every keystroke.

**Scope**
- Type key by key (`pressSequentially`) with the fake clock advanced about 200 ms between keys; assert no request until 300 ms after the last key and exactly one request, for the full ticker

**Acceptance Criteria**
- SC-JNL-17 asserts zero red-flag requests for `A`, `AA`, `AAP` and exactly one for `AAPL`, 300 ms after the last key (Playwright, passes in CI)

---

### BLG-BE-222 — Rename the SI-05 digest links to the current page names
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering
**Source:** Agent-mediated PR #2261 review (EPIC-02, cycle `2026-11-11__release-v9.17`), Product Owner P3-3 finding — 2026-11-16
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-05 and ST-06 moved the SI-05 digest's links to `/Journal?section=red-flags` and `/Performance?section=compliance` (`backend/services/si05_digest_service.py`), but their text still reads "Red Flag Journal" and "Strategy Compliance". "Red Flag Journal" is now a legacy label (`glossary.md` §UI Labels), so the digest names a page that no longer appears in the sidebar.

**Scope**
- Relabel the links to match the canonical labels (for example "Journal: Red flags" and "Performance: Compliance"), checked with the Frontend Specifications & UX Documentation Owner
- Update `tests/test_si05_digest_service.py` and the digest spec if it names the labels

**Acceptance Criteria**
- The digest footer uses the agreed labels (pytest)
- No digest link text uses a label listed as legacy in `glossary.md` §UI Labels

---

### BLG-BE-220 — Stop the Research View and the AI thesis reading a US signal's GBP ATR as dollars
**Progress — 2026-12-29: the AI thesis half is done (hotfix PR #2514, merge `ee1a8098`): `gemini_service.py` uses the signal's native ATR, by the same rule as `getSignalAtr`, and a unit test covers a 5×ATR US stop. Still open: the Research View's "ATR (14d)".**
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; AI Compliance & Governance Officer
**Source:** Agent-mediated PR #2260 re-review (EPIC-05, v9.17), remaining readers of `atr_value` after ST-14's fix (BLG-FE-296) — 2026-11-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
`GET /signals` stores `atr_value` in GBP for both markets (US: native ATR ÷ live FX, `signal_service.py`), and `signal_endpoints.md` v1.13 now says so. Two readers still treat a US value as dollars. `research.py` returns the raw `atr_value` as `signal.atr`, which `Research.js` formats in USD, so the Research View's "ATR (14d)" shows a GBP figure with a $ sign. `gemini_service.py` divides the USD risk (planned entry − stop) by the GBP `atr_value`, so the AI thesis describes a real 5×ATR US stop as about 6.3×ATR.

**Scope**
- Give both readers the native ATR (for example `(current_price − initial_stop) / 5` when `initial_stop` is present, as `SignalContextPanel.getSignalAtr` does), or have `GET /research/{ticker}` return a native `atr`
- Record the prompt-input change for the thesis call per the QA evidence AI-touching addendum

**Acceptance Criteria**
- For a US signal, the Research View's "ATR (14d)" equals `(entry_price − stop_price) / 5` in USD (Playwright or unit test with a real-shaped US signal)
- For a US signal whose stop is entry − 5 × native ATR, the thesis input describes the stop as "5.0×ATR below entry" (unit test with a real-shaped US signal)

---

### BLG-BE-221 — Stop two outdated signals status ensure-functions logging false errors at every production startup
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Source:** EPIC-05 post-merge deploy check (BLG-BE-211, v9.17), production Render startup log of `cb65bb12` — 2026-11-16
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
At startup, `main.py` runs three functions that each drop and re-add `signals_status_check` with their own status list. `ensure_signals_watchlisted_status()` (`database.py:2300`) and `ensure_signals_allocation_insufficient_status()` (`:2318`) run first, and their lists predate `allocation_insufficient` and `exit_rebalance`. On production, where `signals` rows hold those statuses, the re-add fails with `check constraint "signals_status_check" of relation "signals" is violated by some row`. Each function's transaction rolls back, so the constraint is never missing, and `ensure_signals_exit_rebalance_status()` (`:4922`) later restores the full list. But every production startup logs two false `ERROR` lines, which hide real startup errors. Staging logs both as OK because it has no rows with the newer statuses, so a staging deploy cannot show the problem.

**Scope**
- Give all three functions one shared, complete status list (or make the two older ones no-ops that defer to the newest), so none re-adds a narrower constraint
- Keep the constraint's live definition unchanged; update `data_model.md` if its signals status documentation needs it
- Add a test that runs the three functions in startup order against a table holding `allocation_insufficient` and `exit_rebalance` rows

**Acceptance Criteria**
- Running the three functions in startup order against a real Postgres (CI Phase B) with rows in every status raises no error, and the constraint allows the full status list afterwards (pytest)
- The next production startup log has no `signals_status_check` error line (post-merge, recorded in the QA evidence)

---

### BLG-QA-267 — Make the page colour token check read JSX class names, not single-line strings
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** PR #2262 agent-mediated Director of Quality review (EPIC-03 / ST-08, `2026-11-11__release-v9.17`) — 2026-11-17
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`tests/test_page_colour_tokens.py` enforces ST-08's "no bare `text-white` outside coloured fills" AC by scanning single-line quoted strings and skipping any string containing `${`. A class string split across lines, or a template literal such as `Positions.js:325` (`text-white` on a `stateColours[...]` fill), is never checked, and a quote regex can mis-pair strings around JSX text with apostrophes. The check is a static backstop the design system cites, so its blind spots should be closed or stated in its failure output.

**Scope**
- Parse `className`/`cn()`/`cva()` arguments with a JS parser (or an existing ESLint plugin), including template-literal quasis and multi-line strings
- Keep the coloured-fill and paired-class allowances; express the inline-`backgroundColor` and fill-variable allowances explicitly

**Acceptance Criteria**
- A test fixture with a multi-line class string and a template literal containing a bare `text-white` makes the check fail
- The check passes on `main` after ST-08 merges, with the same allowances

---

### BLG-FE-304 — Make the themed card surface one shared class or component
**Priority:** P3 (Low)
**Type:** Frontend / design system
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** ST-08 pre-commit `/code-review` (declined in-story) and PR #2262 agent-mediated review, `2026-11-11__release-v9.17` — 2026-11-17
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-08 themed the gradient card surface by writing `bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800` (with a border pair) into about 22 places in pages and components. The `app-*` tokens cannot express a gradient or an alpha (`design_system.md` §Semantic Colour Tokens rule 2), so there is no single class to change. The next change to the card surface has to find every copy, and any it misses drifts.

**Scope**
- Add one shared surface (a Tailwind component class, a token pair, or reuse of `DashboardCard`) and record it in `design_system.md`
- Replace the copies in `src/pages/` and the swept components

**Acceptance Criteria**
- `grep -rn "dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800" src/` returns only the shared definition
- Light and dark axe scans and visual baselines are unchanged

---

### BLG-FE-305 — Give the calendar's outside-month days a dark-theme colour
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** PR #2262 agent-mediated Director of Quality review, round 2 observation (EPIC-03 / ST-08, `2026-11-11__release-v9.17`) — 2026-11-17
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
On the Trade History calendar (`src/components/trades/CalendarView.js`), days outside the current month keep `text-slate-700` in both themes. In the dark theme that is dark text on the dark card, so the dates are close to invisible. This predates ST-08, and axe does not flag it because the outside days are treated as decorative.

**Scope**
- Pair the outside-month day colour (for example `text-slate-400 dark:text-slate-500`) so it stays visibly secondary in both themes

**Acceptance Criteria**
- Outside-month dates are readable but visibly muted in both themes (Playwright asserts the class pair on an outside day)
- The Trade History calendar axe scans still pass in both themes

---

### BLG-FE-306 — Give resolved Signal cards an AA-safe de-emphasis
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** PR #2262 agent-mediated Head of UX & Design review (EPIC-03 / ST-08, `2026-11-11__release-v9.17`); Product Owner decision to file — 2026-11-17
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-08 removed the opacity fade from Signal cards that are not new, because it took text and badges below WCAG AA in the light theme (`signals.md` v0.10 §Resolved Card States). The status badge now shows each state, but cards are sorted by rank only, so Entered, Already Held and Cannot Size cards sit among new ones at the same visual weight. Users scanning for actionable signals have to read each badge.

**Scope**
- Decide, with the Product Owner, between a muted card surface for resolved states (AA-safe tokens, no opacity) and listing new and watchlisted cards first within rank (a product behaviour change)
- Record the choice in `signals.md` §Resolved Card States and build it

**Acceptance Criteria**
- Resolved cards are visibly secondary to new cards in both themes, with no opacity applied to readable content
- axe `color-contrast` passes in light and dark with new and resolved cards on the Signals page (`accessibility-axe-scan.spec.js` Signals entries)
- If ordering changes, a Playwright test asserts the order

---

### BLG-FE-307 — Make the dark-theme Monthly heatmap tiles stand out and show magnitude
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** PR #2262 agent-mediated Head of UX & Design review (EPIC-03 / ST-08, `2026-11-11__release-v9.17`); Product Owner decision to file — 2026-11-17
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-08 moved the Monthly heatmap tile fills to emerald-800/700, slate-600 and rose-700/800 so their white text meets 4.5:1 in both themes (`analytics.md` v2.5 §4). In the dark theme the extreme tiles (emerald-800, rose-800) are about as dark as the neutral slate-600 tile and only about 1.9:1 against the card, below the 3:1 non-text contrast bar, so the largest results recede most and the 700/800 step shows magnitude weakly. The text on each tile still carries the value.

**Scope**
- Give the dark theme a tile treatment that meets 3:1 against the card and reads larger results as stronger (for example a tile outline, or a dark-specific scale that keeps white text at 4.5:1)
- Record it in `analytics.md` §4 and `design_system.md` §Page Colour Token Sweep rule 6

**Acceptance Criteria**
- In the dark theme each tile fill is at least 3:1 against the card, and white tile text stays at least 4.5:1
- Larger positive and negative months are visibly stronger than smaller ones in both themes
- Light-theme tiles are unchanged, or any change is recorded with its measured contrast

---

### BLG-UX-17 — Open the existing AI chat from a trade, scoped to that trade, where review questions arise
**Priority:** P3 (Low)
**Type:** UX / AI placement
**Owner:** Head of UX & Design; AI Compliance & Governance Officer
**Source:** `BLG-UX-08` re-review §11.3 AI opportunities (`docs/ux/site_structure_rereview_2026-11-17.md`) — 2026-11-17
**Effort:** S (~0.5-1 day, plus §13 re-attestation)
**Provisional-Target:** TBD
**Gate criteria:** The 2027-01-03 AI feature usage review (`BLG-GOV-382`) decides to keep the AI chat. If it retires or re-scopes chat, close this item.

**Problem**
Questions about past trades come up during review (Trade History, Journal, Performance), but the AI chat appears only on Positions and Signals (`AiChatWidget.js`). Usage of the existing AI is very low — 31 calls in 102 days, chat last used 2026-08-17 (`docs/ops/ai_feature_usage_review_2026-09-24.md`) — so the review recommends better placement of the existing chat rather than any new AI capability.

**Scope**
- Add an "Ask about this trade" entry on Trade History rows and Journal entries (and Performance, if useful) that opens the existing chat with that trade preselected as context; no new model or endpoint
- Each answer names the records it used; keep the "AI Advisory" label and the §13.2 output checks
- §13 re-attestation for the changed context (`strategy_rules.md` §13.5 roster entry for BLG-FEAT-50/51)
- Measure with the shipped chat engagement metric (`BLG-FEAT-60`); remove the entry if use does not rise

**Acceptance Criteria**
- From a Trade History row, "Ask about this trade" opens chat with that trade in context, and the answer lists its source records (Playwright, mocked AI response)
- The §13 re-attestation is recorded in `docs/product/decisions/section13_reattestation_log.md`
- An engagement reading 30 days after release is recorded, with a keep/remove decision

---

### BLG-GOV-424 — Archive Resolved escalation records out of .claude_current_state.json
**Priority:** P2 (Medium) — raised 2026-12-22 by the PMO Lead (agent-mediated, user-directed), AUD-2026-12-22-003: `.claude_current_state.json` is 71,680 bytes, over the 68,500-byte single-read cap
**Type:** Governance Process
**Owner:** PMO Lead
**Source:** Lifecycle audit `AUD-2026-11-17` improvement AUD-2026-11-17-003 (follow-on named by AUD-2026-11-03-001 but never filed) — 2026-11-17
**Effort:** M (~1–2d)
**Provisional-Target:** v9.21

**Problem**
`.claude_current_state.json` is 59,278 bytes, and 46,980 of them are 52 `Resolved` escalation records in `open_escalations` that are never pruned. The session-start hook hides them, but every whole-file read still costs ~21,600 tokens. That includes `execution_prompt.md` STEP -1.2A, the `post_ship_closure.md` SLA mirror and a literal CLAUDE.md §0 read. The file grows ~900 bytes with each resolved escalation.

**Scope**
- Move `Resolved` escalation records to a registered archive (for example `claude/escalations/resolved_archive.json`), with an `OPERATIONAL_GUIDE.md` §13 row
- Update `execution_prompt.md` STEP -1.2A and the `post_ship_closure.md` SLA mirror rule to read open and deferred records only (CLAUDE.md §6 checklist)
- Update `scripts/validate_state_schema.py` / `state_schema.json` if the escalation map's shape changes

**Acceptance Criteria**
- Every `Resolved` record is in the archive, and none remains in `.claude_current_state.json`
- The archive has an `OPERATIONAL_GUIDE.md` §13 row
- `execution_prompt.md` STEP -1.2A and the `post_ship_closure.md` SLA mirror name open and deferred records only
- `python3 scripts/validate_state_schema.py` reports `VALID`
- `.claude_current_state.json` is under 15,000 bytes after migration
- `.claude/hooks/inject_current_state.py` output is unchanged (same header fields and unresolved escalations)

---

### BLG-SEC-47 — Send `Cache-Control: no-store` on every API response that carries portfolio data
**Priority:** P3 (Low)
**Type:** Security / API contract
**Owner:** Cybersecurity & Trust Lead; API Contracts & Documentation Owner
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — consolidates IDEA-cybersecurity-20261118-01, IDEA-api-contracts-20261118-01 (`IW-20261118-01`) — 2026-11-18
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
No backend response sets `Cache-Control` (0 matches in `backend/`). Positions, trade history, cash, journal and AI answers can be kept in the browser's disk cache and by any intermediate cache, and stay readable on a shared machine after the tab is closed. The front end has no sign-in (`BLG-SEC-46`), so the cache is the remaining copy of the owner's financial data outside the database.

**Scope**
- Add `Cache-Control: no-store` (and `Pragma: no-cache`) to every response from routes returning portfolio, position, trade, cash, journal, plan or AI data, by one middleware with an explicit allow-list for public, cacheable routes (for example `/health`)
- Declare the header in `docs/reference/openapi.yaml` as a shared response header, and in `docs/specs/api_contracts/` once

**Acceptance Criteria**
- A backend test asserts the header on a representative route from each group, and its absence on `/health`
- `openapi.yaml` declares the header; the OpenAPI drift gate passes

---

### BLG-SEC-48 — Put access control in front of the front end and the API
**✅ COMPLETE — 2026-12-29 (`2026-12-22__release-v9.21`, ST-26, EPIC-03, PR #2505, merge `fde06776`): every acceptance criterion is met (`qa_evidence_EPIC-03.md`).**
**Priority:** P2 (Medium)
**Type:** Security / Access control
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** ST-05/EPIC-01 (`2026-11-18__release-v9.18`) re-review decision, `credential_policy.md` §1.1 v1.2 — 2026-11-19
**Effort:** M (~1–2 days)
*Remainder estimate 2026-12-22: ~0.5d (owner switch-on per `access_control_runbook.md` §3 Part B and the dated §5 live checks, `DEL-20261218-01`; then `credential_policy.md` §1.1 records the remedy in place). The build shipped in v9.20 ST-09 (EPIC-02, PR #2405, merge `e41d20d5`), post-ship closure `2026-12-17__release-v9.20`. Kept open under STEP 3.1 case (i).*
**Provisional-Target:** v9.20

**Problem**
The front end has no sign-in and is served from a public URL named in the public repository, and the API key in its bundle authorises every route. Anyone who finds the URL can read the owner's real positions, cash, P&L and journal, and can call every write. The 2026-11-19 re-review (`credential_policy.md` §1.1) withdrew the acceptance for read access; a narrower key would not help, because reads stay open.

**Scope**
- Choose and set up an authenticating layer in front of the GitHub Pages site and the Render API (for example Cloudflare Access, or an authenticating proxy), so only the owner can load the app or call the API
- Keep CI, scheduled workflows and health checks working (service tokens or an allowlist), and document how they authenticate
- Update `credential_policy.md` §1.1, the threat model and the deploy/runbook docs; end the write-scope acceptance

**Acceptance Criteria**
- An unauthenticated request to the site URL and to an API route is refused (recorded check, dated)
- The owner's browser, CI workflows and scheduled jobs still work (each listed with evidence)
- `credential_policy.md` §1.1 records the remedy as in place and the 2026-10-15 acceptance as ended

---

### BLG-SEC-50 — Serve a disallow-all robots.txt at the GitHub Pages host root
**Priority:** P3 (Low)
**Type:** Security / Discoverability
**Owner:** Cybersecurity & Trust Lead
**Source:** ST-26/EPIC-04 (`2026-12-10__release-v9.19`) Pass A ruling by the user as Cybersecurity & Trust Lead — 2026-12-14
**Effort:** XS (<1h)
**Provisional-Target:** v9.20
**Depends on:** BLG-SEC-48 (access control; may make this item moot)

**Problem**
The app is a GitHub Pages project site at `sachiv1984.github.io/swing-trading-model`. Crawlers read `robots.txt` only at the host root (`https://sachiv1984.github.io/robots.txt`, 404 on 2026-12-14), so the `public/robots.txt` added by ST-26 (`BLG-SEC-49`) is served at `/swing-trading-model/robots.txt` but ignored. The `noindex` meta tag is the control that works. The host root is served from a separate `sachiv1984.github.io` user-site repository, outside this repo.

**Scope**
- Create or update the `sachiv1984.github.io` user-site repository with a `robots.txt` disallowing `/swing-trading-model/` (or all paths)
- Or close this item if `BLG-SEC-48` access control makes it moot

**Acceptance Criteria**
- `https://sachiv1984.github.io/robots.txt` returns 200 with a `Disallow` covering `/swing-trading-model/`, checked and dated in `credential_policy.md` §1.1
- Or the item is closed with `BLG-SEC-48` recorded as the reason

---

### BLG-GOV-425 — Measure per-story ceremony and reserve sprint capacity for it
**Priority:** P3 (Low)
**Type:** Governance / Capacity
**Owner:** Director of HR; FinOps & Resource Architect
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — consolidates IDEA-director-of-hr-20261118-01, IDEA-finops-20261118-01 (`IW-20261118-01`); `docs/governance/governance_overhead_audit_2026-11-02.md` finding 2 and question 1 — 2026-11-18
**Effort:** S (~0.5-1 day)
**Provisional-Target:** TBD

**Problem**
The governance overhead audit found that 58% of commits change only process files — about 1.7 per shipped story — and that this ceremony (state persistence, QA evidence, merge-gate records, escalation mirrors, lessons learnt) is not counted in any sprint's capacity. Velocity reads 1.00 every release while the real cost of a story is unmeasured, so capacity planning cannot see it, and cutting it cannot be shown to work.

**Scope**
- Add a "process-only commits" and "code-touching commits" pair to each release's row in `claude/cycles/velocity_metrics.md` (post-ship closure), using the audit's classification, scripted
- Release Planning: state an explicit ceremony reserve in `sprint_capacity.md` (initially from the measured ratio), instead of leaving it outside the 28-day ceiling

**Acceptance Criteria**
- `velocity_metrics.md` carries both counts for the next shipped release, produced by a script
- The next `sprint_capacity.md` names a ceremony reserve and its basis

---

### BLG-GOV-426 — Write each story's routine records in one commit
**Priority:** P3 (Low)
**Type:** Governance / Process efficiency
**Owner:** PMO Lead; Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-pmo-lead-20261118-01 (`IW-20261118-01`; the Head of Specs Team's "generate them by script" topic merged in); `docs/governance/governance_overhead_audit_2026-11-02.md` question 2 — 2026-11-18
**Effort:** M (~1-2 days)
**Provisional-Target:** TBD

**Problem**
Sprint Execution writes `execution_state.json` persistence, the merge-gate record and the escalation mirror as separate commits around each story. The audit counted 628 process-only commits over 360 shipped stories. Records that are always written together cost a commit, a hook run and a push each.

**Scope**
- `execution_prompt.md`: write the per-story state persistence, merge-gate record and any escalation mirror in one commit at the story's close (CLAUDE.md §6 checklist)
- A script that produces the three records from `execution_state.json`, so they cannot drift

**Acceptance Criteria**
- `execution_prompt.md` names the single combined commit
- In the first release after the change, process-only commits per shipped story fall below the v9.13–v9.17 mean (measured as in `BLG-GOV-425`)

---

### BLG-GOV-427 — Apply non-urgent governance prompt patches in one batch at post-ship closure
**Priority:** P3 (Low)
**Type:** Governance / Process efficiency
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-head-of-specs-20261118-01 (`IW-20261118-01`); `docs/governance/governance_overhead_audit_2026-11-02.md` finding 3 and question 3 — 2026-11-18
**Effort:** S (~0.5-1 day)
**Provisional-Target:** TBD

**Problem**
Governance prompts changed about 19 times per cycle over the audit's 10 cycles. Each change triggers the CLAUDE.md §6 four-file checklist, and three of the last four releases needed a prompt-size baseline raise because changes landed outside PRs (`BLG-GOV-421`). Most of these patches are not urgent, but nothing distinguishes the ones that are.

**Scope**
- `shared_standards.md`: classify a prompt patch as urgent (a hard gate is wrong or blocks work) or batchable; batchable patches are queued and applied together at post-ship closure, one version bump per file per release
- `lessons_learnt_prompt.md` / `post_ship_closure.md`: name the queue and the batch step

**Acceptance Criteria**
- The rule and the queue are in the named prompts (CLAUDE.md §6 checklist)
- In the first full release after the change, each prompt file gets at most one non-urgent version bump

---

### BLG-GOV-428 — Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28
**Priority:** P3 (Low)
**Type:** Governance / Backlog hygiene
**Owner:** Product Owner
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-challenger-20261118-02 (`IW-20261118-01`) — 2026-11-18
**Effort:** XS (<1h decision)
**Provisional-Target:** TBD

**Problem**
`BLG-FE-43/45/54/58/59/62/63/68/69/70/71` (and `BLG-FEAT-73`) were raised to P1 in a 2026-07-28 product review. Every one is gated on SI-02/SI-05 data that has not moved since (SI-02 linked trades: 0, `**Last formally confirmed:**`). They are 12 of the backlog's 13 P1 items. P1 should mean "next release when unblocked"; here it means "blocked", so the P1 tier no longer tells Release Planning or STEP 8.0 anything.

**Scope**
- Product Owner re-rates each item to the priority it would have when its gate clears, or keeps P1 with a dated reason

**Acceptance Criteria**
- Each of the 12 items carries a re-rated priority or a dated reason for P1

---

### BLG-FEAT-104 — Let the owner download all their records in one file
**Priority:** P3 (Low)
**Type:** Feature / Records (user-facing)
**Owner:** Financial Reporting & Records Owner; Head of Engineering
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-financial-reporting-20261118-02 (`IW-20261118-01`) — 2026-11-18
**Effort:** M (~1-2 days)
**Provisional-Target:** TBD

**Problem**
The owner can export closed trades as CSV (`backend/routers/trades_export.py`) and a tax-year PDF, but not open positions, trade plans, journal entries, reflections, red-flag events or settings. The production backup (`production-db-backup.yml`) is an operator artefact, not something the owner can download. If the hosting or the database account were lost, the owner would hold no usable copy of their own trading record.

**Scope**
- One Settings action, "Download all my data", producing a zip of one CSV per record type plus a JSON manifest (export date, row counts, schema version)
- A new endpoint with contract, `openapi.yaml` entry and endpoint-test registration (CLAUDE.md §2)

**Acceptance Criteria**
- The download contains every listed record type, with row counts matching the database on a seeded fixture
- The endpoint is in a contract file, `openapi.yaml` and `backend/routers/test.py`
- Playwright covers the Settings action

---

### BLG-FE-324 — Add page-level error boundaries so one failing component does not blank the whole app
**Priority:** P3 (Low)
**Type:** Frontend / Resilience (user-facing)
**Owner:** Head of Engineering
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-head-of-engineering-20261118-01 (`IW-20261118-01`) — 2026-11-18
**Effort:** S (~0.5-1 day)
**Provisional-Target:** TBD

**Problem**
There is no React error boundary anywhere in `src/` (`componentDidCatch`/`getDerivedStateFromError`: 0 matches). A render exception in any component — for example an unexpected `null` in an API response — unmounts the whole tree and leaves a blank page, including the sidebar, so the user cannot reach Positions or the exit flow until they reload, and the error is not reported anywhere.

**Scope**
- One boundary around each routed page (inside the layout, so the sidebar stays) showing "This page hit an error" with Reload and a link to Dashboard, and logging the error to the console with the route
- One boundary around the AI chat widget so a chat failure never takes down the page under it

**Acceptance Criteria**
- A test component that throws on render shows the fallback with the sidebar still present (Playwright or React Testing Library)
- No page renders blank on a thrown render error

---

### BLG-FE-326 — Show on Notification Preferences when Telegram is not configured
**Priority:** P3 (Low)
**Type:** Frontend / Backend correctness of user-facing status
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Product Owner review — 2026-11-19
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
With `TELEGRAM_BOT_TOKEN` or `TELEGRAM_CHAT_ID` unset, Notification Preferences still shows "Send to Telegram: On", so the page suggests alerts are going out when none are. Since v9.18 ST-03 the user learns this only afterwards, from "Not sent" lines on individual Feed rows.

**Scope**
- Add a derived, non-secret `telegram_configured` boolean to an existing endpoint (e.g. `GET /notifications/preferences`), with the contract and `openapi.yaml` in the same commit
- Show a muted notice under the Telegram Alerts heading when it is false (wording ruled by Head of UX & Design)
- Update `notifications.md` §Section 1

**Acceptance Criteria**
- With Telegram unconfigured, the notice shows and the toggles stay usable (Playwright, both themes, axe)
- With Telegram configured, no notice shows (Playwright); a pytest covers the field and confirms no token value is exposed

---

### BLG-FE-327 — Make the Notification History "Notified" column match actual delivery
**Priority:** P3 (Low)
**Type:** Frontend / Backend correctness of user-facing status
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Director of Quality review — 2026-11-19
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`alert_evaluations.notification_sent` is set when delivery is queued (preference on), not when it succeeds, so with Telegram unconfigured Notification History shows "Notified: Yes" for an alert the Feed marks "Not sent: Telegram not configured". The design record (`alert-delivery-truth/decision_record.md` §3) describes the column as "whether a notification was created", which the code does not match either.

**Scope**
- Decide (Head of UX & Design, with the API contract owner) whether to relabel the column (e.g. "Telegram requested") or derive it from the linked notification's `delivery_status`
- Update `notifications.md` §Notification History and the decision record; contract and `openapi.yaml` if the response changes

**Acceptance Criteria**
- With Telegram unconfigured, History and the Feed no longer contradict each other for the same alert (Playwright)
- The spec's column definition matches what the backend writes

---

### BLG-OPS-222 — Poll the GitHub Pages front end as well as the API's /health
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-25, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`). The bundle-marker check was dropped by Product Owner ruling, because the site is behind a login.**
**Priority:** P3 (Low)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-infra-ops-20261118-01 (`IW-20261118-01`) — 2026-11-18
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`health-check-alert.yml` polls only `${API_URL}/health` every 15 minutes. If the GitHub Pages site fails to deploy, serves a stale bundle that calls a removed route, or returns 404, the owner learns of it only when opening the app — possibly at the moment they need to act on a stop.

**Scope**
- Extend the same workflow to fetch the front-end URL and check for HTTP 200 and the expected bundle marker (for example the `<div id="root">` page and a JS asset that returns 200); reuse the existing 3-consecutive-failure rule and Telegram alert

**Acceptance Criteria**
- A `workflow_dispatch` run against a deliberately wrong front-end URL sends one alert; a correct URL sends none

---

### BLG-QA-273 — Track escaped defects per release as a quality trend
**Priority:** P3 (Low)
**Type:** QA / Quality metric
**Owner:** Director of Quality
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-director-of-quality-20261118-01 (`IW-20261118-01`) — 2026-11-18
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
Each release ends `Verified_with_deviations` with P2 found defects accepted at the merge gate (v9.16: 5; v9.17: 1) and P3 `DEV-*` records, and each is filed as a follow-up item. Nothing tracks the count across releases, so nobody can say whether first-time-right practice (`BLG-GOV-422`, `BLG-QA-262`) is reducing them.

**Scope**
- Add accepted-P2 and `DEV-*` counts per release to `claude/cycles/velocity_metrics.md` at post-ship closure, backfilled for v9.13–v9.17 from each `verification_report.md`

**Acceptance Criteria**
- `velocity_metrics.md` shows both counts for v9.13–v9.17 and the next shipped release

---

### BLG-GOV-429 — Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-82, EPIC-08) shipped AC 1. Still open: AC 2, the next rebalance.*
**Priority:** P3 (Low)
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` lessons learnt Friction Item 1 (deferred patch tracking item, BLG-GOV-393) — 2026-11-18
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.18, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
At `2026-11-18__scheduled` the engine appended three rows to `claude/roadmap/role_share_history.md` while gathering diagnostics at preflight, before `run_manifest.md` existed, breaking STEP 1.1's "before any other file is written" rule. `roadmap_prompt.md` §7.2 step 1 says to run the script and "append its History row ... in this run's commit", with no reference to the STEP 8.5 write plan, so the append reads as part of computing the diagnostic rather than as a planned write.

**Scope**
- `roadmap_prompt.md` §7.2 step 1 (and §2.4 "Structured history" for the PVR row): compute the row read-only during the step; append it at STEP 9 as an item of the STEP 8.5.B write plan (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- §7.2 step 1 and §2.4 name the STEP 9 append and the write-plan row
- The next rebalance's `run_manifest.md` is the first file written in its cycle

---

### BLG-UX-22 — Decide and ship the "Weekly review" rename of the Weekly Digest
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** XS (<1h, plus label and test updates)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The 2026-11-17 re-review (§14.2, adopted by DL-089) renames the Weekly Digest to "Weekly review". No v9.18 story carries the rename: ST-15 to ST-17 rewrite and extend the page under its old name. The rename exists only in the target-state text, so the page, the sidebar, the command palette and `pageLabels.js` will keep "Weekly Digest" unless an item tracks it.

**Scope**
- Confirm the rename with the Head of UX & Design (or record why it is dropped)
- If kept: update `weekly_digest.md`, `navigation.md`, the sidebar, `src/components/CommandPalette.js`, `src/lib/pageLabels.js` and the page heading; keep the route or redirect the old one

**Acceptance Criteria**
- A dated decision (rename or drop) is recorded in `weekly_digest.md`
- If renamed: no visible "Weekly Digest" label remains in the app, and Playwright covers the new heading and the sidebar and palette entries

---

### BLG-SPEC-241 — Align dashboard.md §1A Earnings Alert click target with the shipped card
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`dashboard.md` §1A says the Earnings Alert card's click target is "Earnings calendar or `/watchlist`". The shipped card links to `/Positions`. The spec and the build disagree, so a future story could "fix" the card to the wrong target.

**Scope**
- Decide which target is intended (the shipped `/Positions` is the likely one, as earnings alerts concern held positions)
- Update `dashboard.md` §1A, or the card, so they agree

**Acceptance Criteria**
- `dashboard.md` §1A names the same click target as `EarningsAlertCard.js` (or the card is changed to match the spec, with a Playwright check)

---

### BLG-SPEC-242 — Give a final delivery status to read rows that were never attempted
**Priority:** P4 (Very Low)
**Type:** Spec Debt / API contract
**Owner:** API Contracts & Documentation Owner; Head of Engineering
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Director of Quality review — 2026-11-19
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`derive_delivery_status` (v9.18 ST-03) returns `pending` for a row with `delivered = false`, `delivery_attempts = 0` and the preference on even when the row is read, but re-delivery never retries read rows, so the status never resolves. Nothing shows `pending` in the UI today, but any future reader of the field would be misled; the contract table (`alerts_endpoints.md` §Delivery status derivation) has the same gap.

**Scope**
- Rule (contract owner) whether such a row is `not_requested` or `not_sent`
- Amend the derivation table, mirror it in `derive_delivery_status`, and add a pytest case

**Acceptance Criteria**
- A read row with `delivered = false`, `attempts = 0` and the preference on derives a final (non-`pending`) status (pytest)
- The contract table and the code agree

---

### BLG-BE-224 — Check that notification re-delivery never sends rows created while a preference was off
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing; `alert-delivery-truth` design), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Re-delivery retries `delivered = false` notification rows up to 3 times. With a preference off, a generic notification is stored but never enqueued (`delivery_attempts = 0`). If the re-delivery query selects such rows, turning the preference on later would send a burst of stale alerts. The Reflection Reminder design deliberately avoids this, but the generic path has not been checked. ST-03 (v9.18) adds more stored "not sent" rows, which raises the stakes.

**Scope**
- Read the re-delivery query and state whether it selects rows with `delivery_attempts = 0` created while the preference was off
- If it does, exclude them (for example by the recorded not-sent reason), with a pytest

**Acceptance Criteria**
- A pytest stores a notification with its preference off, turns the preference on, runs re-delivery, and asserts nothing is sent
- The behaviour is recorded in `notifications.md` (or the alerts contract)

---

### BLG-BE-225 — Stop re-delivery from sending a backlog of alerts once Telegram is configured
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-03/EPIC-01 (`2026-11-18__release-v9.18`) pre-commit `/code-review` finding — 2026-11-19
**Effort:** XS (~1–2h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Since ST-03 (v9.18), a notification written while `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` are unset is stored `delivered = FALSE`, `delivery_error = 'Telegram not configured'`, and stays retryable for up to 3 evaluate runs. If Telegram is configured inside that window, the next evaluate sends every such unread row, including stop-loss or regime alerts that may be days old. The preference-off case is `BLG-BE-224`.

**Scope**
- Add an age cap to the re-delivery query (or skip rows whose error is 'Telegram not configured' once the config is present), with a pytest
- Record the rule in `alerts_endpoints.md` §Delivery status derivation

**Acceptance Criteria**
- A pytest stores an unconfigured row older than the cap, configures Telegram, runs re-delivery and asserts nothing is sent
- The contract states the rule and what `delivery_status` the row reports

---

### BLG-BE-227 — Debrief summary shows stops that do not fit the exit
**Priority:** P3 (Low)
**Type:** Backend / Correctness
**Owner:** Backend Engineering Patterns Owner
**Source:** ST-40 / EPIC-07, cycle `2026-11-18__release-v9.18` — production debrief sample review (10 `v1.1` debriefs generated 2026-11-20), agent-mediated AI Compliance & Governance Officer review; filed on the user's direction as AI Compliance & Governance Officer and Product Owner — 2026-11-20
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
In the 2026-11-20 sample, the deterministic summary shows stops that cannot be right for the exit it describes. STX (2026-05-06, manual exit at $767.20) has a trailing stop at exit of $811.88, above the exit price; the focus sentence then says the gain came "before the trailing stop at exit (811.88) could be triggered". SNDK (2026-06-23) says the trailing stop was raised to $2,048.82 with an exit at $2,003.01. INTC (2026-09-08) says it "exited at $105.50 when the stop at $60.83 was hit". These figures come from `positions.current_stop`/`initial_stop` as stored, which may have been recalculated after exit.

**Scope**
- Find where each shown stop comes from and when it was last written, for these three trades
- Show the stop in force at exit, or leave the figure out when it cannot be known, and say which in the summary
- Do not pass an unreliable stop to the focus-area prompt

**Acceptance Criteria**
- For STX 2026-05-06, SNDK 2026-06-23 and INTC 2026-09-08, the summary shows no stop that contradicts the exit, in tests built from their real figures
- The cause of each case is recorded in the item before the fix

---

### BLG-QA-274 — Record whether the Performance CWV baseline includes the Strategy Benchmark section
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.18, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
v9.18 ST-08 moves Strategy Benchmark into Performance, and its data then loads with the Performance page. ST-06 records the first Core Web Vitals baseline for Performance in the same release. If the baseline does not say whether it was measured before or after ST-08 merged, a later LCP or bundle change on Performance cannot be attributed correctly.

**Scope**
- In `performance_budget.md`, note against the Performance baseline whether ST-08 had merged, and the commit measured
- If it was measured before ST-08, re-measure Performance after ST-08 merges and record both

**Acceptance Criteria**
- The Performance baseline row in `performance_budget.md` names the commit measured and whether the Strategy Benchmark section was included

---

### BLG-QA-275 — Test the post-trade debrief against recorded real trades and model sentences
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Source:** EPIC-07 retrospective (cycle `2026-11-18__release-v9.18`, ST-39/ST-40): which check would have caught this EPIC's backlog items earlier; filed on the user's direction — 2026-11-20
**Effort:** M (~1–2d)
**Provisional-Target:** TBD
**Depends on:** BLG-BE-228 (so the fixture set has no duplicate trade)

**Problem**
The debrief summary and its number check are tested with made-up trades and sentences. Real trades differ in the ways that broke them: a plan stop different from the position's starting stop (BLG-BE-226), stops rewritten after exit (BLG-BE-227), and model sentences that real figures make fail the number check (BLG-AI-35). None of these needs a live model to catch once a real trade and a real model sentence are recorded.

**Scope**
- Record a fixture set from production: the 10 trades sampled on 2026-11-20 (inputs only, figures as stored) and the model sentences generated for them, including the ones rejected (once BLG-AI-35 logs them)
- Run the deterministic summary and the number check over the set in CI, asserting the agreed result for each
- Document how to add a trade to the set when a new debrief defect is found

**Acceptance Criteria**
- The fixture set runs in CI with no live API call
- MU 2026-09-30 reports R on one consistent basis (after BLG-BE-226), and STX 2026-05-06 shows no stop above the exit (after BLG-BE-227), in tests from the set
- Each recorded sentence gets its agreed number-check result

---


### BLG-FE-329 — Show a confirmed stock split on Positions, Trade History and the tax-year report
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-27, EPIC-05, cycle `2026-11-18__release-v9.18` (slice scope "P&L, R and the tax-year report use adjusted values with the adjustment shown"; the v9.18 design gate specified only the pending state) — 2026-11-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
After a split is confirmed, Positions, Trade History and the tax-year report show the split-adjusted shares, entry and stop with no sign that they were adjusted. `GET /positions` returns `split_adjustments` (ratio, effective date, source, share counts), but no page shows it, and a user comparing with the original broker contract note sees different figures with no explanation. `positions.md` §Split Detected State covers only the pending state.

**Scope**
- Design the confirmed-state display (e.g. one expanded-row line "2:1 split on 23 Nov 2026 applied: 10 → 20 shares, entry 200.00 → 100.00") and its tax-year and Trade History equivalent
- Return the adjustment with the trade row where the report needs it
- Implement and cover with Playwright

**Acceptance Criteria**
- A position with a confirmed split shows the applied split and the original figures on Positions (Playwright)
- A trade closed after a confirmed split shows the adjustment on Trade History and the tax-year report (Playwright)

---

### BLG-BE-230 — Split-adjust the trade plan stop in the grace-period alert read
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering
**Source:** Agent-mediated Director of Quality review of EPIC-05 (ST-27, cycle `2026-11-18__release-v9.18`) — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`GET /positions/grace-period-alerts` (`backend/main.py`) now applies confirmed stock splits to the position's entry and initial stop (ST-27, `data_model.md` DS-42), but it also selects the linked trade plan's `planned_stop_price` (`stop_level`) raw. After a confirmed split, the grace view could show the adjusted entry beside a plan stop still in pre-split units.

**Scope**
- Divide `stop_level` by the position's split price factor in that read (`split_factors` from `utils/split_adjustments.py`), or return it with the factor applied wherever a plan price is shown next to adjusted position figures

**Acceptance Criteria**
- With a confirmed 2:1 split, the grace-period alert's `stop_level` is half the stored `planned_stop_price` (test)
- With no split, it is unchanged (test)

---

### BLG-BE-232 — Tidy the split read path: internal keys in tag search, and the lifecycle reason while pending
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering; API Contracts & Documentation Owner
**Source:** Agent-mediated Director of Quality review of PR #2310 (ST-27, EPIC-05, cycle `2026-11-18__release-v9.18`), findings 2 and 3 — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`GET /positions/search/tags` returns raw position rows. Since ST-27, a position with a split carries the internal read-path keys `split_pending`, `split_adjustments`, `split_original` and `split_factors`, which are not in `position_endpoints.md` or `openapi.yaml`. Separately, `get_lifecycle_fields_for_position()` returns `lifecycle_reason: null` while a split is pending, even when the stored state is `UNKNOWN`, so that badge loses its reason tooltip.

**Scope**
- Remove the four internal keys from the tag-search response (or document them)
- While a split is pending, return the stored state's reason (`missing_data` for `UNKNOWN`)

**Acceptance Criteria**
- The tag-search response for a position with a confirmed split has no `split_original` or `split_factors` key (test)
- A pending-split position whose stored state is `UNKNOWN` returns `lifecycle_reason: "missing_data"` (test)

---

### BLG-QA-277 — Replace the source-text checks for split suppression with behavioural tests
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Agent-mediated Director of Quality review of PR #2310 (ST-27, EPIC-05, cycle `2026-11-18__release-v9.18`), finding 1 — 2026-11-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`tests/test_stock_split_adjustment.py` `TestMonthEndSkipsPending` and `TestStopAlertSkipsPending.test_stop_loss_approach_loop_skips_pending_ids` assert that a line of source text exists. A refactor that keeps the text but changes the behaviour would still pass, so the §8.4 and stop-alert suppression in slice AC 2 are not tested by behaviour.

**Scope**
- Test `evaluate_alerts()` with a fake cursor returning a position whose stop is within the threshold and whose split is pending
- Test `generate_rebalance_exit_signals()` on a month-end day with a pending-split position outside the top 5

**Acceptance Criteria**
- With a pending split, no `stop_loss_approach` notification is inserted; without it, one is (test)
- With a pending split, no rebalance exit signal is created; without it, one is (test)

---

### BLG-FE-330 — Split dialog: word a cost increase correctly when the entered share count is above the exact result
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** Agent-mediated Director of Quality review of PR #2310 (ST-27, EPIC-05, cycle `2026-11-18__release-v9.18`), finding 4 — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
For a non-whole result, `SplitConfirmDialog` shows "Cost: {before} → {after} (cash in lieu: {before − after})". The confirm endpoint accepts a count up to 1 share above quantity × ratio (e.g. 11 for 10.5). The line then reads "cash in lieu: -£1.00", which is wrong: no cash is paid in lieu when the count rounds up.

**Scope**
- Show "cash in lieu" only when the cost falls. Otherwise word it as a cost change, or limit the input to floor(exact) if the Strategy Rules & System Intent Owner rules that brokers only round down
- `positions.md` §Split Detected State copy updated

**Acceptance Criteria**
- Entering a count above the exact result shows no negative "cash in lieu" (Playwright)

---

### BLG-FE-331 — Trade History calendar: show the stale-price caveat with the live unrealised figure
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Product Owner review of PR #2310 (ST-30, EPIC-05, cycle `2026-11-18__release-v9.18`), gap C — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-30 made `estimated_unrealised_pnl` live on `GET /reports/daily-pnl` and added `unrealised_price_stale_count`. The Reports Tax Year and Monthly cards show "⚠ N position price(s) stale". The Trade History calendar banner ("Unrealised P&L (as of today)", `CalendarView.js`) shows the same figure with no caveat.

**Scope**
- Show the same stale line under the calendar banner when `unrealised_price_stale_count > 0`; `trade_history.md` updated

**Acceptance Criteria**
- With a stale count of 2, the calendar banner shows "⚠ 2 position prices stale"; with 0, no line (Playwright)

---

### BLG-SPEC-243 — Cross-reference §9.1's exit refusal from §8.3 manual exit
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Source:** Agent-mediated Product Owner review of PR #2310 (ST-27, EPIC-05, cycle `2026-11-18__release-v9.18`), gap D — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-27 refuses an exit (`409`) while a detected split is unconfirmed, so that the realised P&L is not recorded with pre-split shares and a post-split price. `strategy_rules.md` §8.3 says a manual exit is "available at any time" and does not mention this. The behaviour is in `position_endpoints.md` v2.23.0 and `positions.md` v2.31, but not in the rules.

**Scope**
- Strategy Rules & System Intent Owner rules whether the refusal stands. If it does, add a §8.3 line ("not while a detected split is unconfirmed; confirm it first, §9.1"); if not, file the code change

**Acceptance Criteria**
- §8.3 and the shipped behaviour agree, with a dated ruling recorded in the Change log

---

### BLG-SPEC-244 — State what a Positions warning strip entry shows when its source query fails
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-18 (EPIC-04, `2026-11-18__release-v9.18`), design gate dependent-state dry run on the v9.17 `positions-decision-first` record (`docs/ops/design_gate_preapproval_checks_dry_run_2026-11-23.md`), agent-mediated Head of UX & Design review finding 5 — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`positions.md` §Warning Strip makes three entries depend on another component's state (the "would render" rule is written in `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §6): Drawdown is active when `DrawdownReviewPrompt` would render, Concentration when `ConcentrationLimitsWarning` would render, and Metrics staleness when `MetricsStalenessIndicator` would render. The spec states each entry's result when the component renders and when it does not, but not when its source query fails (for example `GET /portfolio/drawdown-status` returning an error). A failed check then silently looks the same as "no warning", which a quiet strip cannot distinguish.

**Scope**
- Decide, for each of the three entries, what the strip shows when the source query fails (hidden, or an entry saying the check could not run)
- Record the rule in `positions.md` §Warning Strip, and file a frontend item if the code must change

**Acceptance Criteria**
- `positions.md` §Warning Strip states each entry's result when its source query fails
- If the result differs from the shipped behaviour, a frontend item is filed

---

### BLG-QA-280 — Give src unit tests a Jest override in eslint.config.mjs
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Product Owner (eslint.config.mjs is protected)
**Source:** ST-19 (EPIC-04, `2026-11-18__release-v9.18`), pre-commit `/code-review` at high — 2026-11-23
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`eslint.config.mjs` applies the browser globals and `no-comments/disallowComments: error` to every `src/**/*.{js,jsx}` file, with no override for Jest tests. ST-19's new unit tests and `src/test-utils/knownFailing.js` therefore report 161 errors (`no-undef` on `test`, `describe` and `expect`, and "Comments are forbidden") under `npx eslint`. No CI step runs this config on test files, since the production build lints only imported files, so nothing fails today. However, the editor lint hook and any future lint step flag every unit test. The config is protected (`.claude/hooks/protect-eslint-config.sh`), so the engine cannot add the override itself.

**Scope**
- Add an override for `src/**/*.test.js` and `src/test-utils/**` with Jest globals and comments allowed, as the Playwright block already does for `tests/e2e`
- Product Owner sign-off for the protected file

**Acceptance Criteria**
- `npx eslint src/lib/*.test.js src/test-utils/` reports no `no-undef` or comment errors
- Non-test `src/` files keep their current rules

---

### BLG-FE-332 — Give the app shell's gradient and overlapped text a contrast axe can decide
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Head of Engineering
**Source:** ST-20 (EPIC-04, `2026-11-18__release-v9.18`), first run of the axe incomplete color-contrast log — 2026-11-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-20 made `runAxeScan` log the color-contrast results axe cannot decide (`incomplete`). Every full-page scan reports the same 6–8 such nodes in the app shell (`src/Layout.js`, the sidebar and top header). They are the "Position Manager" logo text (`bg-gradient-to-r from-cyan-400 to-violet-400 bg-clip-text text-transparent`), the active nav item's gradient background, nav links and area headers that axe reads as partly covered, and the theme toggle. In the light theme the logo is cyan-400 to violet-400 text on white, which is likely below AA 4.5:1. Because these nodes are on every page, `STRICT_INCOMPLETE_CONTRAST` has to exclude the shell, so no scan checks the shell's contrast.

**Scope**
- Measure the light and dark contrast of each shell node by hand or with a computed-style check, and fix any below AA (the logo is the likely one)
- Remove the cause of the "partly covered" readings, or record why it is a false reading
- Once the shell logs no incomplete nodes, stop excluding it in `runAxeScan` (`nodesInAppShell`) and widen `STRICT_INCOMPLETE_CONTRAST`

**Acceptance Criteria**
- A full-page scan logs "0 app shell" incomplete color-contrast nodes in both themes, or each remaining node has a recorded measured contrast of at least 4.5:1
- `runAxeScan` judges shell nodes like page content on strict scans

---

### BLG-QA-278 — Make the ESLint feedback hook's findings reach the agent
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Head of Specs Team; Head of Engineering
**Source:** EPIC-04 retrospective (`2026-11-18__release-v9.18`, ST-19), PR #2311 review — 2026-11-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`.claude/hooks/lint-feedback.sh` runs ESLint after every Edit or Write of a `.js` file, but it returns `{"decision": "approve", "reason": …}`. For a PostToolUse hook, that reason is not shown to the agent. During ST-19 it found 161 errors in the new unit tests (no Jest globals, "Comments are forbidden") and nobody saw them. The missing Jest override surfaced only at the pre-commit review and was filed as BLG-QA-280, instead of being raised with the Product Owner in the same turn. The hook also counts attempts per file in `/tmp`, so its "3 attempts" limit carries over between sessions.

**Scope**
- Return the findings in a form the agent sees (for example `hookSpecificOutput.additionalContext`, or `decision: "block"` with the reason). Check with a hand-run Write that the text arrives
- Decide with the Product Owner whether the `no-comments` rule should report on files that already carry comments, since every existing `src/` file does; otherwise the feedback will be noise
- Key the attempt counter by session, or drop it

**Acceptance Criteria**
- Writing a `src/` file with an ESLint error shows the error to the agent in the same turn
- Writing a clean file shows nothing
- The `no-comments` decision is recorded in the hook or in `eslint.config.mjs`

---

### BLG-QA-282 — Fix the stale mutmut pilot sizing test so the pilot can run
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-37/EPIC-06 (`2026-11-18__release-v9.18`), found while verifying the mutmut pilot's test selection — 2026-11-24
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`backend/mutmut_pilot_tests/test_pilot.py::TestSizeBatchInvVol::test_weights_capped_then_renormalised` asserts `suggested_shares == [36, 73, 263]`, but `size_batch` returns `[36, 73, 260]` on `main` as of 2026-11-24, with or without ST-37's root `conftest.py`. The expectation is probably stale since `7b3b59e8` ("Fit batch sizing fees inside each signal's allocation") changed `size_batch`. Because the clean run fails, `cd backend && python3 -m mutmut run` stops with "failed to collect stats. runner returned 1", so the mutation pilot cannot run. The pilot is not run in CI, so nothing caught this.

**Scope**
- Check the expected value against the fees-inside-allocation rule and the canonical `size_batch` tests in `tests/`
- Fix the pilot test's expectation, or the code if the pilot is right

**Acceptance Criteria**
- `cd backend && python3 -m pytest mutmut_pilot_tests/test_pilot.py` passes
- A clean `cd backend && python3 -m mutmut run` gets past stats collection

---

### BLG-FE-333 — Show failed earnings lookups on the Dashboard Earnings card
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** ST-33/EPIC-06 (`2026-11-18__release-v9.18`), first-time-right check 2 (every surface showing the concept) — 2026-11-24
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-33 added `data_status: ok | unavailable` to `GET /earnings/{ticker}`, and the Screener, Watchlist and Positions badges now show "unknown" for a failed lookup. The Dashboard morning Earnings card (`src/components/dashboard/home/morning/EarningsAlertCard.js`) counts open positions with earnings within 7 days and skips any answer with a null `days_until_earnings`, so a failed lookup is silently left out of the count. On a day when Yahoo throttles, the card can say fewer positions report this week than really do, with nothing to say the count is incomplete.

**Scope**
- Decide (Head of UX & Design) what the card shows when one or more lookups return `unavailable`, for example "+1 unknown"
- Implement it and spec it in the Dashboard page spec

**Acceptance Criteria**
- With one position `ok` within 7 days and one `unavailable`, the card shows the one dated position and states that one lookup failed (Playwright)
- With every lookup `ok`, the card is unchanged

---

### BLG-BE-233 — Tell a failed earnings lookup apart in the pre-entry check and Research
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-33/EPIC-06 (`2026-11-18__release-v9.18`), high code review of the staged diff (pre-existing, outside ST-33's badge scope) — 2026-11-24
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-33 added `data_status: ok | unavailable` to `get_earnings()`. Two other callers still ignore it. `backend/routers/pre_entry_validation.py` `_check_earnings_proximity` returns `skipped` with "Earnings date not available" for both a failed lookup and "no upcoming date", so during Yahoo throttling the trader cannot tell that the `strategy_rules.md` §4.2.3 check never ran. `backend/routers/research.py` `_get_earnings` drops `data_status`, and the research response, failed lookup included, is kept in `_research_cache` for its full TTL, so a recovered Yahoo is not used until it expires.

**Scope**
- Pre-entry: a distinct detail for `unavailable` (for example "Earnings lookup failed; try again"), status still `skipped`; update `pre_entry_validation` contract wording
- Research: pass `data_status` through in the earnings block (contract and OpenAPI), and do not cache, or cache briefly, a response whose earnings block is `unavailable`

**Acceptance Criteria**
- A failed lookup gives the pre-entry earnings rule a detail that differs from "no upcoming date" (unit test)
- `GET /research/{ticker}` carries `earnings.data_status`, and an `unavailable` earnings block is not served from cache for the full TTL (unit test)

---

### BLG-OPS-228 — Confirm the volume check's warm-up on a run that meets a sleeping instance
**Priority:** P3 (Low)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** PR #2363 review (Director of Quality, agent-mediated), EPIC-04 `2026-12-10__release-v9.19`, ST-29 — 2026-12-14
**Effort:** XS (<1h)
**Provisional-Target:** v9.20

**Problem**
ST-29's completing run (49287182058) found the API already awake: `/health` answered in 0.8 s. The warm-up's retry path, which ST-29 added to absorb a Render free-plan cold start, has run only in unit tests, never against a sleeping instance. Separately, the module docstring of `scripts/check_market_data_volume.py` says the warm-up retries "on a timeout or connection error", but the code and the workflow header also retry a 502, 503 or 504 from Render's proxy.

**Scope**
- Read the logs of the first scheduled Monday runs after merge and find one where the first warm-up attempt took more than 10 s or was retried
- Record its warm-up and report durations in `docs/ops/data_pipeline_cost_baseline.md` §5
- Align the module docstring with `warm_up()` (add the 502/503/504 retry)

**Acceptance Criteria**
- A dated run ID with a slow or retried warm-up, followed by a report call that succeeded, is recorded in §5; or, after four scheduled runs with none, §5 records that no cold start was seen and this item is closed
- The module docstring names the 502/503/504 retry

---

### BLG-OPS-229 — Decide which feature area signal generation belongs to in the cost report
**Priority:** P3 (Low)
**Type:** Operations / Cost Monitoring
**Owner:** FinOps & Resource Architect; Product Owner
**Source:** PR #2363 review (Product Owner, agent-mediated), EPIC-04 `2026-12-10__release-v9.19`, ST-31 — 2026-12-14
**Effort:** XS (<1h)
**Provisional-Target:** v9.20

**Problem**
In November 2026, `POST /signals/generate` made 12,140 of core CRUD's 13,712 market-data calls (`docs/ops/cost_by_feature_area.md` §6). The §2 mapping puts it in core CRUD, but it is a nightly batch like the screener. Counted as screener work, the screener's work-unit share would go from 47.3% to about 94%. When Render's plan becomes paid, this mapping decides which area carries the dyno charge.

**Scope**
- Decide whether `POST /signals/generate` is screener work, core work, or its own area
- If the mapping changes, update `SCREENER_ROUTE_PATTERNS` in `scripts/cost_by_feature_area.py`, its tests and §2, and note the change under §6 so months stay comparable

**Acceptance Criteria**
- §2 records the decision, its owner and its date
- If changed, `tests/test_cost_by_feature_area.py` covers `POST /signals/generate` in its new area

---

### BLG-OPS-232 — Run the nightly position jobs against staging, or say on staging that they do not run
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-16, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`).**
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** ST-24 staging check review (EPIC-03, v9.19) — 2026-12-17
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20

**Problem**
`risk-off-alerts.yml`, `nightly-stop-update.yml` and `alert-evaluation.yml` call `secrets.API_URL`, which is production only. On staging the risk-off flag is never set and stops are never recalculated: on 2026-12-17 staging's briefing read the FTSE as Risk-Off while both UK positions showed `risk_off_exit = false` and "stop not recalculated since entry", and the chat repeated the stale flag. Staging checks of AI output, exits and stops therefore test stale state, and look like product defects.

**Scope**
- Add a staging target to the three workflows (a matrix over production and staging, with `STAGING_API_URL`/`STAGING_API_KEY` secrets), or a separate staging schedule
- If the staging runs are not wanted (cost, free-tier sleep), document in `docs/infrastructure/staging_setup.md` that these jobs do not run there, and how to trigger them by hand before a staging check

**Acceptance Criteria**
- After one scheduled or manual run against staging, staging's open positions have `risk_off_exit` matching the current regime and a non-NULL `stop_calculated_at`; or the runbook states the manual trigger, and it has been used once with the run ID recorded

---

### BLG-QA-283 — Give the chart test-data seeds UK prices in pounds
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-35/EPIC-06 (`2026-11-18__release-v9.18`), high code review of the seed sweep (pre-existing) — 2026-11-24
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`backend/test_data/seed_chart_test_data.py` and `seed_chart_test_data.sql` give UK entry and exit prices in pence (AZN.L entry 11500, BP.L 430), but the app has priced UK stocks in pounds since v9.17 (`utils/pricing.get_current_price` converts GBp). Now that ST-35 gives the seeds real Yahoo symbols (`BP.L`, `BT-A.L`), `add_position` can fetch a real ATR in pounds and set the stop just under a pence entry, so the R-multiples the seed is built to spread across all 7 buckets come out wrong (an exit at 400 against a 429.8 stop reads as about −150R). Separately, `seed-preview.yml` skips the chart seed whenever a `[SEED]` row exists, so a staging database seeded before v9.18 keeps its bare `AZN`/`BP.`/`BT.A` rows until a full reset.

**Scope**
- Convert the seeds' UK prices to pounds (or pass an explicit stop and ATR in the same units)
- Add a one-off cleanup of bare-ticker `[SEED]` rows to `seed-preview.yml`, or document that a reset is needed

**Acceptance Criteria**
- A fresh chart seed fills all 7 R-multiple buckets with the R values its docstring lists
- A preview database seeded before v9.18 ends with `.L` tickers after the workflow runs, or the runbook says to reset it

---

### BLG-FE-334 — Make UK earnings behave the same on the Screener, Watchlist and Positions
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** EPIC-06 (`2026-11-18__release-v9.18`) pre-PR agent-mediated Product Owner review, finding F4 — 2026-11-24
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-33 stopped the Screener looking up earnings for UK rows (`strategy_rules.md` §4.2.3 is US-only), so a UK Screener row shows "—". The Watchlist and the Positions expanded row still look up UK earnings, as the v9.18 decision record §4 left them, so during Yahoo throttling the same UK ticker reads "—" on the Screener and "Unknown" on the Watchlist. About 44 of the failing symbols before v9.17's fix were UK.

**Scope**
- Decide at the next design gate whether UK rows on the Watchlist and Positions keep their earnings lookup, and record it in `watchlist.md` and `positions.md`
- Implement the decision

**Acceptance Criteria**
- One recorded rule for UK earnings across the three surfaces
- Playwright covers a UK row on each surface under the rule

---

### BLG-FE-336 — Keep the page's params and jump again when the palette opens a Performance section
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** ST-08 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit medium code review, finding 5 — 2026-11-24
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The palette's page entries go to a fixed URL. The "Strategy vs backtest" entry opens `/Performance?section=strategy-vs-backtest` and drops the user's `?period=` and `?report=`. When the URL already has `section=strategy-vs-backtest`, choosing the entry does not scroll, because `SectionIndex` jumps only when `?section=` changes (`jumpedFor`). Example: on `/Performance?period=ytd&section=strategy-vs-backtest`, scroll to Summary and pick "Strategy vs backtest": the period resets to last month and the page does not move.

**Scope**
- Decide in `navigation.md` §Global Command Palette whether a page entry for the current page keeps its params
- Make `SectionIndex` jump again on a new navigation to the same `?section=` (for example, on a new location key) without re-jumping after its own link clicks; it is shared by Trade Plan, Performance and Journal, so review it at high

**Acceptance Criteria**
- The palette rule is recorded in `navigation.md`
- From the scenario above, picking "Strategy vs backtest" ends at the section heading with the params the rule says to keep (Playwright)
- Index-link clicks on Trade Plan, Performance and Journal still jump once (existing `section-index.spec.js` scenarios pass)

---

### BLG-FE-337 — Decide how Settings handles unsaved edits when the user follows a link
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-08 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit medium code review, finding 7 — 2026-11-24
**Effort:** S (~0.5 day, spec line then build)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
Settings saves only on "Save" and has no unsaved-changes guard. A user who changes Theme, Currency or a strategy field and then follows a link loses the edit without warning. This was already possible from the sidebar. ST-08 adds the "Screener universe" row, which links to Ticker Universe from inside the Preferences card, so the case is now easier to hit.

**Scope**
- Decide in `settings.md` whether leaving with unsaved edits warns, saves first, or is accepted as is
- Build the decision if it changes behaviour

**Acceptance Criteria**
- `settings.md` records the decision
- If a warning or save is chosen: changing Theme and then clicking the "Ticker Universe" link behaves as recorded (Playwright)

---

### BLG-BE-237 — Record or block checklist edits on a plan linked to a position
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-13 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit code review of the `ESC-EXEC-20261126-03` revision — 2026-11-26
**Effort:** S (~0.5 day, decision then build)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
From v9.18, "rules followed" judges a skipped checklist by the linked plan's last saved checklist (`metrics_definitions.md` §Rules Followed, `ESC-EXEC-20261126-03`). `PUT /trade-plans/{id}` still lets `checklist_items` change on a plan linked to a position, open or closed, and `update_trade_plan` leaves `checklist_items` out of the post-entry audit log. A trade marked "Broken: Checklist Skipped" can be turned into "Followed" after entry, or after exit, by re-saving the plan, with no record of the change.

**Scope**
- Decide (Metrics Definitions & Analytics Owner, Product Owner): block `checklist_items` edits once a plan is linked, audit-log them, or snapshot the checklist when the plan is linked and judge from the snapshot
- Build the decision; update `trade_plan.md` §6.5 and `metrics_definitions.md` §Rules Followed

**Acceptance Criteria**
- The decision is recorded in both specs
- Editing a linked plan's checklist after entry behaves as decided (pytest), and the rules-followed result for that trade follows the recorded rule

---

### BLG-FE-338 — Word "Not known" on Trade History by its reason
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** ST-13 (EPIC-02, `2026-11-18__release-v9.18`) pre-PR agent-mediated review on behalf of the Product Owner, finding 5 — 2026-11-26
**Effort:** XS (<1h, after the spec line)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
The expanded row's "Not known (no entry check recorded)" (`trade_history.md` §Rules Filter, `rulesFilter.js` `rulesLine`) is also shown for a legacy trade with no position link and for every trade when the evidence query fails. In those cases the reason it gives is wrong: a check may have run, or the classification simply could not be read.

**Scope**
- Decide in `trade_history.md` §Rules Filter either one neutral wording ("Not known") or a reason per case; if per case, `GET /trades` needs a reason field (`trade_endpoints.md`)
- Build it

**Acceptance Criteria**
- `trade_history.md` records the wording
- A trade with no position link and a trade in a failed-evidence response show the recorded wording (Playwright)

---

### BLG-QA-284 — Make Phase B tests refuse a database that is not the CI or a local throwaway one
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** EPIC-06 (`2026-11-18__release-v9.18`) pre-PR agent-mediated Director of Quality review, finding F8 — 2026-11-24
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`tests/test_settings_change_log_postgres.py`, `tests/test_watchlist_uk_signal_match_postgres.py` and the older `tests/test_chat_answer_rating_db.py` run `CREATE SCHEMA` / `DROP SCHEMA` against any reachable `DATABASE_URL` that does not contain "stub". `tests/conftest.py` forces a stub outside CI unless `PYTEST_ALLOW_REAL_DB=1`, but with that flag set by mistake while `DATABASE_URL` points at staging (as it does in the sandbox), these tests would run DDL on staging.

**Scope**
- One shared guard for Phase B tests: run only when the host is `localhost`/`127.0.0.1` or an explicit CI-only flag is set, and skip otherwise

**Acceptance Criteria**
- With a non-localhost `DATABASE_URL` and no CI flag, every Phase B test skips
- CI Phase B still runs them

---

### BLG-BE-238 — Make the Weekly Digest's realised P&L window 7 dates, or name it
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-14 (EPIC-03, `2026-11-18__release-v9.18`) first-time-right pass A, check 8 (time boundaries); Product Owner ruling in session: keep the "last 7 days" labels, file a P3 follow-up — 2026-11-27
**Effort:** S (~0.5 day, decision then build)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`GET /digest/weekly` `realised_pnl_7d` and the journal-completion "7 days ago" cutoff compare `trade_history.exit_date` with `date(now − 7 days)` (`exit_date >= cutoff` and `exit_date < cutoff`). On Thursday 27 Nov that covers 20–27 Nov, which is 8 calendar dates. `alerts_fired_7d`, `alerts_dismissed_7d` and `red_flags_7d` use a rolling 7 × 24h timestamp window. The Weekly Digest labels every row "last 7 days", so the realised P&L row can include a trade closed 8 dates ago.

**Scope**
- Decide (Metrics Definitions & Analytics Owner, Product Owner): change the date window to 7 dates (`exit_date > today − 7`), or keep it and name it on the page
- Build the decision; update `digest_endpoints.md`, `metrics_definitions.md` §Journal Completion Rate (digest cutoff) and `weekly_digest.md` §2

**Acceptance Criteria**
- The decision is recorded in `digest_endpoints.md` and `metrics_definitions.md`
- A pytest with a trade closed exactly 7 and exactly 8 dates ago shows which window each digest figure uses, matching the decision
- The Weekly Digest label for realised P&L matches its window

---

### BLG-BE-239 — Use the UTC date for the analytics period cutoffs
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-16 (EPIC-03, `2026-11-18__release-v9.18`) pre-commit code review (medium) — 2026-11-27
**Effort:** XS (<1h)
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`_period_to_since_date` in `backend/routers/analytics.py` and `backend/services/analytics_service.py` computes the period cutoff from `date.today()`, the server's local date. `GET /digest/weekly` uses the UTC date (`(datetime.now(timezone.utc) - 7 days).date()`). From v9.18 the Weekly Digest's realised P&L links to Performance on "Last 7 Days" so that both pages show the same figure. On a server not running in UTC, near midnight, the two cutoffs differ by a day and the linked page can show a different realised P&L.

**Scope**
- Compute both `_period_to_since_date` cutoffs from the UTC date
- Note the UTC basis in `metrics_definitions.md` for the period filter

**Acceptance Criteria**
- A pytest with a frozen clock just after UTC midnight, in a non-UTC local zone, shows the analytics cutoff equal to the digest's
- `weekly_digest.md`'s UTC caveat on the realised P&L link is removed

---

### BLG-GOV-433 — Give Release Planning a seating tier for items a rebalance commits outside a programme phase
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** Post-ship closure `2026-11-18__release-v9.18` STEP 8, deferred lessons-learnt action `LL-v9.18-Release-03` (v9.18 Release Planning Friction Item 3) — 2026-12-10
**Effort:** XS (<1h)
*Remainder estimate 2026-12-17: ~0.1d (ST-40 AC 2 only: the next Release Planning run after a rebalance commits a P3 item outside a programme phase seats it under the new tier), post-ship closure `2026-12-10__release-v9.19`. AC 1 shipped in v9.19 ST-40 (EPIC-06, PR #2362, merge `5766d0d1`).*
**Provisional-Target:** v9.20 (retargeted 2026-12-17 from v9.19, PMO Lead, user-directed: post-ship closure `2026-12-10__release-v9.19` §6 stale-tag disposition; Release Planning still selects within capacity)

**Problem**
`release_planning_prompt.md` §1.4c seats P1/P2 items, step 1a deferred-patch items, programme-phase items (step 1b) and the round-robin. A P3 item that a rebalance commits to this release's §3 section, but lists in no programme phase, is reachable only by override. The v9.18 section said `BLG-QA-260` was "committed here, so no separate override is needed", yet Release Planning had to record an override for it.

**Scope**
- Decide (Head of Specs Team with the PMO Lead) between: (a) §1.4c gains a step that seats items a rebalance commits to this release's §3 section; or (b) `roadmap_prompt.md` STEP 8.1 lists every such committed item in a programme phase row
- Apply the chosen patch (CLAUDE.md §6 checklist; size budget headroom rule)

**Acceptance Criteria**
- The chosen option is recorded with its date and deciding roles
- A P3 item committed in a rebalance's §3 section is seated at the next `plan release` without an override

---

### BLG-GOV-434 — Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** PR #2362 review (EPIC-06, `2026-12-10__release-v9.19`, ST-38 / BLG-GOV-430), agent-mediated Director of Quality review — 2026-12-14
**Effort:** XS (<1h)
**Provisional-Target:** v9.20

**Problem**
`execution_prompt.md` v3.99 STEP 0 (ST-38) now creates `execution_state.json` on `main` in the sprint-start commit, so every EPIC branch starts from main's copy and none creates the file. `sprint_planning_prompt.md` STEP 5.2's "Multi-EPIC `execution_state.json` ownership" rule still says the other EPIC branches "must check for `execution_state.json` existence before creating their own version", and the sealed sprint backlog's Merge Order section repeats that wording (v9.19: "Every other EPIC branch checks whether the file exists before creating its own"). A planner following Sprint Planning would tell branches to create the file, contradicting Sprint Execution.

**Scope**
- `sprint_planning_prompt.md` STEP 5.2: say STEP 0 of Sprint Execution creates the file on `main` and every EPIC branch, the owner included, starts from main's copy; keep the owner designation only if it still has a purpose, and say what it is
- The Merge Order section wording the prompt asks for (STEP 6.1) uses the same rule
- CLAUDE.md §6 checklist; size budget headroom rule

**Acceptance Criteria**
- No governance prompt tells an EPIC branch to create `execution_state.json` (`grep -rn "before creating" claude/system/*.md` finds no such rule)
- The next sealed `sprint_backlog.md` Merge Order section states that the file starts on `main`

---

### BLG-GOV-436 — QA evidence template: make the row-concision part of the 30% saving enforceable
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** QA Lead
**Source:** PR #2404 agent-mediated review (on behalf of the Product Owner), ST-35/EPIC-06, sprint execution `2026-12-17__release-v9.20` — 2026-12-18
**Effort:** S (~0.5d)
**Provisional-Target:** Unscheduled

**Problem**
ST-35 (BLG-GOV-201) met its AC: a sample log built from `qa_evidence_template.md` v1.20 is 40.1% shorter than v9.19's `qa_evidence_EPIC-06.md`. Only 20.7% of that comes from the template's structure (sprint goal by pointer, one Checks line, one-line autonomous-class checkbox). The other 19.4% comes from tighter table rows, which the Part 1 skeleton only hints at (`<one line; commit>`, `<each AC: its evidence>`) and nothing enforces. With the original rows the sample is 20.7% shorter, under the 30% target, so later logs may not get the saving.

**Scope**
- Add a row-style rule to `qa_evidence_template.md` Part 2: "What was built" is one line plus the commit; the AC column gives per-AC evidence pointers (test names, or "met (read back)"), not narrative
- Optionally, a non-blocking size advisory (in `scripts/check_doq_signoff_staleness.py` or a sibling check) that reports a log over a per-story byte budget

**Acceptance Criteria**
- `qa_evidence_template.md` Part 2 states the row-style rule with one good and one bad row example
- The executing cycle's EPIC logs, created from the template, average at least 30% fewer bytes per story than the v9.19 logs; the measurement is recorded in the executing cycle's QA evidence log
- The CLAUDE.md §6 checklist is applied to the template change

---

### BLG-GOV-437 — Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row
**Priority:** P2 (Medium)
**Type:** Governance Process / Tooling
**Owner:** Head of Specs Team; QA & Testing Owner
**Source:** Post-ship closure `2026-12-17__release-v9.20` STEP 8 deferred action `LL-v9.20-P3-01` (Phase 3 Recurrence Escalation: P1/P2 items filed after merge reached sprint close without a PO and DoQ acceptance, the second scope gap of `LL-v9.16-P3-05`/`LL-v9.19-P3-02` within 3 cycles). Head of Specs Team ruling (the user, in session): make it a commit check — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`execution_prompt.md` STEP 4 asks for a PO and DoQ acceptance when a P1/P2 item is found, including after merge. The rule is prose, and sessions run outside `run sprint` (post-merge checks, Human-Delegation steps) do not trigger it. At v9.20, `BLG-OPS-234`, `BLG-OPS-235` and `BLG-AI-44` reached sprint close without an acceptance and were caught only by STEP 5.3's `**Source:**` check.

**Scope**
- Add a commit-time check (in `scripts/check_staged_backlog_ids.py` or a sibling script run by `.githooks/pre-commit` and CI) that fails when a staged new `backlog.md` item at P1 or P2 has a `**Source:**` naming the active cycle (`.claude_current_state.json.active_cycle`) and no `qa_evidence_EPIC-*.md` `## Merge Gate Confirmations` row of that cycle names its ID
- Give a clear failure message naming the item and the row to add; allow an explicit, dated override line for an item filed before the QA log exists
- Keep `execution_prompt.md` STEP 5.3 as the backstop, and name the new check in STEP 4 (CLAUDE.md §6 checklist; no prompt size baseline raised)

**Acceptance Criteria**
- A test stages a new P2 item whose Source names the active cycle with no Merge Gate row, and the check fails; with the row added it passes; an item for another cycle, or a P3, passes
- The check runs on commit and in CI
- `execution_prompt.md` STEP 4 names the check

---

### BLG-GOV-438 — Run the scheduled roadmap rebalance before planning v9.21
**Priority:** P2 (Medium)
**Type:** Governance Process
**Owner:** Product Owner; PMO Lead
**Source:** Post-ship closure `2026-12-17__release-v9.20` Carry-Forward age limit: the "run `run roadmap --reason scheduled` before `plan release`" row, carried at the v9.18 and v9.19 closures and skipped at v9.19 and v9.20 Release Planning, converted to this item by Product Owner disposition (the user, in session) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
No rebalance has run since 2026-11-18. v9.19 and v9.20 were each planned without the rebalance their closures asked for, so the DL-089 Phase 4 plan has no unseated row and v9.21 has no theme or §3 section to seat from. `completed_cycle_count` is even (rebalance due by cadence).

**Scope**
- Run `run roadmap --reason "scheduled"` before `plan release v9.21`
- If the Product Owner again chooses to plan without it at Release Planning §-1.2, record the dated reason against this item

**Acceptance Criteria**
- A `run roadmap --reason "scheduled"` run manifest dated after the v9.20 post-ship closure commit exists before the v9.21 release plan is published, or a dated Product Owner reason for skipping it is recorded here and in the v9.21 `run_manifest.md`


**Notes**
- 2026-12-22 (roadmap rebalance `2026-12-22__scheduled`): ✅ COMPLETE — the scheduled rebalance ran after the v9.20 post-ship closure commit and before `plan release v9.21`; run manifest `claude/cycles/2026-12-22__scheduled/run_manifest.md`; it added the v9.21 Now-horizon section (DL-091). Ready for `groom backlog` to archive.
---

### BLG-BE-240 — Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer
**Priority:** P3 (Low)
**Type:** Backend Engineering / Frontend
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner; Frontend Specifications & UX Documentation Owner
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-19, `BLG-UX-20`; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** M (~1 day)
**Provisional-Target:** v9.20
**Depends on:** BLG-UX-20 (decision recorded in `positions.md` v2.32 §Stop Direction, v9.19 ST-19)

**Problem**
The Product Owner decided on 2026-12-10 to record the Positions stop-direction indicator without building it, because `GET /positions` stores no earlier price or distance to stop per position (`previous_stop` is written only when the stop moves). Without a stored run value the user cannot see whether a position is getting closer to its stop since the last nightly run.

**Scope**
- Add `positions.stop_distance_pct_at_run` and `stop_distance_run_date` (a new DS migration in `data_model.md`), written by `run_nightly_trailing_stop_update()` for each open position it processes
- Return both from `GET /positions` (contract and `openapi.yaml` in the same commit)
- Build the To stop cell cue exactly as `positions.md` §Stop Direction specifies (closer / further / no change within ±0.25 points; not shown in grace, while a split is pending, or before a run value exists)

**Acceptance Criteria**
- A pytest shows the nightly run writes both columns for each open position it processes
- With a fixture where one position moved closer to its stop and one moved away, each shows the right direction, and a position with no run value shows no cue (Playwright)

---

### BLG-FE-340 — Add the price and currency effect columns to the trade CSV exports
**Priority:** P3 (Low)
**Type:** Frontend / Backend
**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-18, `BLG-FEAT-102`; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20
**Depends on:** BLG-FEAT-102 (v9.19 ST-18 adds `price_effect_gbp` and `fx_effect_gbp` to `GET /trades`)

**Problem**
v9.19 ST-18 splits US trade P&L into a price effect and a currency effect on Trade History and Performance. The client CSV export (`src/utils/csvExport.js`) and `GET /trades/export/csv` (`backend/routers/trades_export.py`) do not carry the split, so an exported trade history disagrees with what the app shows.

**Scope**
- Add `price_effect_gbp` and `fx_effect_gbp` columns to both exports (blank for non-US trades and trades the split excludes)
- Update the export contract and `openapi.yaml` description in the same commit

**Acceptance Criteria**
- Both exports include the two columns, and for a closed US trade fixture their values match `GET /trades` (unit test and pytest)
- A non-US trade has both columns blank

---

### BLG-FE-341 — Raise the shared UI primitives' focus ring to the design system's focus appearance
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-08, `BLG-FE-314`; `design_system.md` design direction; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** S (~0.5 day, plus visual baselines)
**Provisional-Target:** v9.20
**Depends on:** BLG-FE-314 (v9.19 ST-08 adds the shared `FOCUS_RING` and records the focus-appearance rule)

**Problem**
Nine primitives in `src/components/ui/` (`button.js`, `input.js`, `textarea.js`, `select.js`, `checkbox.js`, `radio-group.js`, `slider.js`, `toggle.js`, `resizable.js`) use a 1 px `focus-visible:ring-1`. That meets WCAG 1.4.11 but not 2.4.13 Focus Appearance, which the design direction adopts. v9.19 ST-08 covers only the 16 custom controls, so keyboard focus still looks different across the app.

**Scope**
- Replace the primitives' 1 px ring with the shared `FOCUS_RING` from ST-08
- Regenerate the visual baselines the change touches

**Acceptance Criteria**
- None of the nine primitives uses `ring-1` for focus (grep), and each shows the shared focus ring when focused by keyboard (Playwright class or screenshot assertion)
- Visual baselines updated; the axe scans pass

---

### BLG-FE-342 — Bring the nine remaining forms listed in the error-message standard into line with it
**Priority:** P3 (Low) (the P2 part — Exit dialog, Trade Plan and Trade Entry, raised by the Product Owner at the v9.19 EPIC-01 PR review, 2026-12-11 — shipped in v9.20 ST-05)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** ST-06 (EPIC-01, v9.19, `BLG-SPEC-240`) — `design_system.md` v1.30 §Error Messages, approved by the Head of UX & Design 2026-12-10 (`ESC-EXEC-20261210-01`, option (a)) — 2026-12-10; narrowed to nine forms by ST-05 (EPIC-01, v9.20) — 2026-12-17
**Effort:** L (~2–3 days; can be split per form)
**Provisional-Target:** TBD

**Problem**
`design_system.md` §Error Messages sets one error standard (an inline message per field with `aria-invalid`/`aria-describedby`, an error summary for multi-field forms, plain wording with no "invalid" or "please", form errors not only in toasts, and a submit that is not disabled to signal invalid input). Its §5 lists nine forms that do not meet it: Settings, Alert thresholds, Custom price alerts, Cash Management, Ticker Universe add, Watchlist entry, Saved filters, Split confirmation and Trade reflection. Until they are fixed, the app keeps the mixed error handling the re-review found (§9.1, §13.2), and screen-reader users are not told which field failed or why. (v9.20 ST-05 brought the Exit dialog, Trade Plan and Trade Entry into line and built the shared `ErrorSummary` component, `src/components/ui/ErrorSummary.js`, for these forms to reuse.)

**Scope**
- For each of the nine forms: inline messages with `aria-invalid` and `aria-describedby` (`fieldErrorProps`, `FieldError`); an error summary with focus move for multi-field forms (`ErrorSummary`); an enabled submit; wording per §Error Messages 3; whole-form failures shown in the form, not only in a toast
- Cross-reference `BLG-UX-06` (one Settings save-time case) and fold it in if it is still open
- Remove each form's row from §Error Messages 5 as it is fixed

**Acceptance Criteria**
- Each of the nine forms meets §Error Messages 1–4 (Playwright per form: a blocked submit shows the summary, focus moves to it, each summary link focuses its field, and the field has `aria-invalid="true"`), recorded in the executing cycle's QA evidence log
- §Error Messages 5 lists no form

---

### BLG-FE-343 — Decide whether editing a trade plan may fill an empty "Regime at Entry" with today's regime
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Source:** v9.19 ST-05 (EPIC-01, BLG-FE-310) code review, pre-existing; filed by user choice 2026-12-10 — 2026-12-10
**Effort:** S (~0.5 day, ruling plus a small change)
**Provisional-Target:** TBD

**Problem**
When a saved plan has an empty `regime_context_at_entry` (an older plan, or one the AI fill left empty), the edit form shows today's market regime in "Regime at Entry", and Save writes today's regime into the plan (`TradePlan.js` save payload: `form.regime_context_at_entry || regimeFromHealth`). For a plan whose trade was already entered, that records a regime that was not the one at entry. For a draft not yet entered, today's regime is arguably right. No spec says which applies.

**Scope**
- Rule on whether an edit may fill an empty regime, and whether the answer depends on plan status (draft vs entered)
- Implement the ruling in the display and the save payload together, so the field always shows what Save writes; record it in `trade_plan.md` §Regime at Entry Display

**Acceptance Criteria**
- A dated ruling is recorded in `trade_plan.md`
- Playwright: editing a plan with an empty regime shows and saves exactly what the ruling says, for a draft and for an entered plan

---

### BLG-FE-344 — Stop the components/ui enter and exit animations under reduced motion
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** v9.19 ST-08 (EPIC-01, BLG-FE-314) high code review — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
ST-08 stops framer-motion movement, the heatmap hover scale and the chevron and loading-dot animations when the OS asks for reduced motion (`design_system.md` v1.31 §Hover & Focus States). The `components/ui` primitives still run their `tailwindcss-animate` enter and exit animations: dialog, alert dialog, popover, select, dropdown and tooltip zoom in and out, and sheet and toast slide. Decision record polish-and-motion §3 scoped ST-08 to framer-motion and CSS hover movement, so these were left. A user who asked for reduced motion still sees every dialog zoom.

**Scope**
- Add `motion-reduce:animate-none` (or the `data-[state]` equivalents) to each `components/ui` primitive that uses `animate-in`/`animate-out`, `zoom-*`, `slide-in-from-*` or `fade-*`, keeping open and close behaviour unchanged
- Update `design_system.md` §Hover & Focus States to drop the "Not yet covered" sentence

**Acceptance Criteria**
- With `reducedMotion: 'reduce'` emulated, opening a dialog, a select and a toast shows no intermediate scale or translate frame (Playwright, the frame-sampling method of SC-FRM-09)
- Without it, the same elements still animate

---

### BLG-FE-346 — Return focus to the opener when the journeys' dialogs, panels and command palette close
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 2.4.3 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
After the Exit Position dialog, the Daily Position Monitor or the command palette closes with Escape, or the Screener add-to-watchlist panel or the Ask the AI chat closes with its own Cancel/Close control, focus lands on the page body, not on the control that opened it. A keyboard or screen-reader user loses their place and has to Tab from the top of the page. This fails WCAG 2.4.3 Focus Order (Level A). The v8.3 ST-11 precedent applies: Radix restores focus only to a `Dialog.Trigger`, or when `onCloseAutoFocus` moves it.

**Scope**
- Return focus to the opening control on close for the five overlays (an explicit `onCloseAutoFocus`, or keep a ref to the opener)
- For the Exit dialog, return focus to the row's Exit button, or to the row if the position has gone
- Remove the 2.4.3 KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- Opening each overlay with Enter and closing it (Escape, or its own Close/Cancel control) leaves focus on its opener (Playwright, both themes)
- After a confirmed exit, focus lands on a sensible element in the Positions table, not on the body

---

### BLG-FE-347 — Stop the Signals cards and Performance page scrolling sideways at 320 px
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
At 320 CSS px wide (1280 px at 400% zoom) two pages scroll sideways. On Signals, the signal card's action row keeps the Dismiss button on one line and widens the page to 404 px (`src/components/signals/SignalCard.js`); with the CI runner's wider fonts the "Plan this" link and the "Entered" badge stick out too. On Performance (Summary and Analytics), the report Download PDF / Download CSV row and the monthly heatmap legend (`src/components/analytics/MonthlyHeatmap.js`, last swatch "<-£500") do not wrap, widening the page to 332 px. This fails WCAG 1.4.10 Reflow (Level AA).

**Scope**
- Let the signal card action row and the download row wrap (`flex-wrap`), and wrap the heatmap legend
- Remove the 1.4.10 KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- At a 320 px viewport, `document.documentElement.scrollWidth` equals the viewport width on Signals and on both Performance sections (Playwright)
- `wcag22-journeys.spec.js` reports no 1.4.10 finding for these pages with their KNOWN entries removed

---

### BLG-FE-348 — Keep the Signals market filter label readable with WCAG text spacing
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.12 failure — 2026-12-11
**Effort:** XS (<1 h)
**Provisional-Target:** v9.20

**Problem**
The Signals market filter (`src/pages/Signals.js`, `SelectTrigger` with fixed `w-32`) cuts "All Markets" off when the WCAG 1.4.12 text-spacing overrides are applied (letter spacing 0.12em, word spacing 0.16em), because the value is clipped to one line at a fixed width. This fails WCAG 1.4.12 Text Spacing (Level AA).

**Scope**
- Use a minimum width (`min-w-32`) or let the trigger size to its content
- Remove the 1.4.12 KNOWN entry in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- With the text-spacing overrides applied, "All Markets" is not clipped (Playwright, via `textSpacingClipping`)

---

### BLG-FE-352 — Wrap the section index and tab strips instead of scrolling them sideways at 320 px
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
At 320 CSS px (1280 px at 400% zoom) the page section index (`src/components/ui/SectionIndex.js`, `overflow-x-auto` below `lg`) on Trade Plan and Performance, the Performance analytics tab list (Day of Week, Monthly, Holding Period, Entry Analysis), the Performance report tabs (with the CI runner's fonts) and the Journal section tabs scroll sideways, so some items are off screen until the user scrolls. These are not two-dimensional content, so the WCAG 1.4.10 Reflow exception does not apply.

**Scope**
- Let each strip wrap onto more lines at narrow widths (or turn into a select), with Head of UX & Design approval of the pattern in `design_system.md`
- Remove the matching KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- At 320 px none of these strips scrolls sideways and every item is visible (Playwright `reflowOffenders().innerScrollers` is empty on Trade Plan, Performance and Journal)

---

### BLG-FE-353 — Stop cutting off notification text and card subtitles at 320 px
**Priority:** P3 (Low)
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
At 320 CSS px, text cut off with an ellipsis (`truncate`) cannot be read anywhere else. Notification rows truncate the title and message (`src/components/notifications/NotificationRow.js:49-50`; e.g. "LGEN is within 5% of your stop loss (220…"), and the shared StatsCard subtitle truncates (`src/components/ui/StatsCard.js:92`; Trade History "1W / 1L"). With the CI runner's wider fonts, the Trade History filter selects ("All Markets", "All Results"), the Positions Strategy Compliance card and the Performance R-Multiple Analysis card header are cut off too. This loses content at the reflow width, which fails WCAG 1.4.10 Reflow (Level AA).

**Scope**
- Let these lines wrap (`break-words` / `line-clamp` with a way to read the rest), or show the full text on expand
- Check the other `truncate` uses on the journey pages with the same 320 px check
- Remove the matching KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- At 320 px no notification title or message and no StatsCard subtitle on the journey pages is cut off (Playwright, the spec's "cut off at 320px" check)

---

### BLG-OPS-225 — Make the visual-baseline workflow survive a modified tracked file and report the real cause
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Head of Engineering; QA & Testing Owner
**Source:** v9.19 ST-10 (EPIC-01) baseline regeneration, run 48750243973 — 2026-12-11
**Effort:** XS (~1 hour incl. a workflow_dispatch test run)
**Provisional-Target:** TBD

**Problem**
`update-visual-snapshots.yml` commits only `tests/e2e/__snapshots__/` and then runs `git pull --rebase`. If the run leaves any other tracked file modified, the pull refuses ("You have unstaged changes"), and the step reports "the branch's baselines changed during this run", which is not what happened. In run 48750243973 the CI build had overwritten the tracked `build/404.html`, which was stale against `public/404.html` (fixed on the EPIC-01 branch at e70ba7c6). The misleading message cost a diagnosis round, and any other stale tracked build output will fail the run the same way.

**Scope**
- Use `git pull --rebase --autostash` (or `git stash -u` around the pull) so unrelated working-tree changes cannot block the push
- Print `git status --short` before the pull, and give the "rebase refused" and "rebase conflicted" cases separate error messages
- Consider untracking `build/404.html` (the only tracked file under `build/`) if nothing serves it from the repo

**Acceptance Criteria**
- A `workflow_dispatch` run on an `exec/**` branch with a modified tracked file outside `__snapshots__/` pushes the baselines; the run ID is recorded
- A real rebase conflict still fails with its own message

---

### BLG-BE-241 — Add a batch earnings lookup so the Dashboard makes one earnings request
**Priority:** P3 (Low)
**Type:** Backend engineering (API)
**Owner:** Head of Engineering
**Source:** v9.19 ST-14 (EPIC-02, BLG-FE-316) scope bullet "batch the per-position earnings lookups into one request, if the API supports it (or file the API change)": the API has no batch form — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
The API has only `GET /earnings/{ticker}?market=` (`backend/routers/earnings.py`), so the Dashboard Earnings card (`src/components/dashboard/home/morning/EarningsAlertCard.js`) makes one request per open position. With ST-14's 30 s cache this happens once per Dashboard load after the cache expires, but it still grows with the number of open positions, while `GET /positions` and `GET /signals` are now one request each.

**Scope**
- Add a batch read, e.g. `GET /earnings?tickers=AAA:US,BBB:UK`, returning the same per-ticker shape as today, including each ticker's `data_status`
- Contract in `docs/specs/api_contracts/` (`## GET /earnings`) and `docs/reference/openapi.yaml` in the same commit; register it in `backend/routers/test.py`, update the `src/pages/SystemStatus.js` fallback count and `SC-SS-01b`
- Switch EarningsAlertCard to one query

**Acceptance Criteria**
- A Dashboard load with 3 open positions makes 1 earnings request (Playwright request count)
- A ticker whose `data_status` is `unavailable` still shows the Earnings card's error state (SC-QD-04b holds)

---

### BLG-FE-355 — Stop the Dashboard briefing panel shifting the page when it appears
**Priority:** P3 (Low)
**Type:** Frontend / UX (performance)
**Owner:** Head of Engineering
**Source:** v9.19 ST-13 (EPIC-02) Lighthouse comparison, runs 48801632918 (before) and 48817531964 (after) — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20

**Problem**
The Dashboard's Cumulative Layout Shift is over the 0.1 target on both profiles (mobile 0.491 before ST-13, 0.318 after; desktop 0.127 / 0.156). Lighthouse attributes the shift in both runs to the briefing panel (`dashboard-briefing-panel`), which appears after the Today list once its cards have loaded and pushes the content below it down. CLS was 0.060 at the v9.18 baseline, before the quiet-day collapse (`dashboard.md` §3 Quiet-Day Collapse) made the panel's presence depend on loaded data.

**Scope**
- Reserve the panel's space while its cards load (a skeleton of the same height), or render it below the fold-sensitive content, so that showing or folding it does not move content already on screen
- Keep the quiet-day rule: on a quiet day the panel still folds into the "Nothing to show" line
- Re-record the Dashboard row in `performance_budget.md` §5.3

**Acceptance Criteria**
- Dashboard CLS ≤ 0.1 on mobile and desktop in the `lighthouse-ci.yml` run (median of 3)
- The quiet-day specs (`dashboard-quiet-day.spec.js`) still pass

---

### BLG-FE-354 — Remove the one-time legacy localStorage clean-up
**Priority:** P3 (Low)
**Type:** Frontend (technical clean-up)
**Owner:** Head of Engineering
**Source:** v9.19 ST-17 (EPIC-02, BLG-FE-319): the clean-up is meant to run for one release only — 2026-12-11
**Effort:** XS (<1 hour)
**Provisional-Target:** v9.20

**Problem**
ST-17 replaced the old `initializeData` seed with `clearLegacyStorage()` (`src/lib/legacyStorage.js`, called from `src/index.js`), which removes `portfolio_data`, `position_data`, `settings_data` and `marketregime_data` on every load, so browsers that ran the old seed lose those keys. After one release every active browser has run it, and the code becomes dead weight on every load.

**Scope**
- Delete `src/lib/legacyStorage.js`, `src/lib/legacyStorage.test.js`, the call in `src/index.js` and `tests/e2e/legacy-storage-cleanup.spec.js`
- Update any spec text that describes the clean-up as live

**Acceptance Criteria**
- None of the 4 key names appears in `src/`; the build passes
- No spec describes the clean-up as live

---

### BLG-BE-242 — Scope the analytics trade read to the portfolio and stop a null P&L breaking Trade History
**Priority:** P3 (Low)
**Type:** Backend engineering (API)
**Owner:** Head of Engineering
**Source:** v9.19 ST-18 (EPIC-02, BLG-FEAT-102) pre-commit high code review — two faults already in the code, found while adding the US price and currency split — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.20
**Progress:** 2026-12-14 — the null-P&L half is fixed on the v9.19 EPIC-02 branch (PR #2361 review follow-up): `GET /trades` returns `null` `pnl`/`pnl_pct`, keeps the §Win Rate denominator, and Trade History and the Journal show "—" (`trade_endpoints.md` v2.8.1, `test_trade_service.py` TestNullPnl, SC-TNP-01..04). Open: the portfolio scoping of the analytics read.

**Problem**
`get_trade_history_for_analytics_metrics` (`backend/database.py`, feeds `GET /analytics/metrics`) reads every `trade_history` row with no `portfolio_id` filter, while `GET /trades` (`get_trade_history_with_stops`) filters by portfolio. With more than one portfolio row, Performance's `total_pnl` and the new `summary.us_*` totals include trades that Trade History does not list. Separately, `trade_history.pnl` is nullable, but `get_trade_history_with_stats` (`backend/services/trade_service.py`) does `sum(t.get('pnl', 0) …)` and `round(t.get('pnl', 0), 2)`, which raise `TypeError` on `None`, so one row with a null P&L makes `GET /trades` fail and Trade History show nothing.

**Scope**
- Filter the analytics read by the portfolio, as `GET /trades` does (or record that only one portfolio can exist, with the reason)
- Treat a null `pnl` / `pnl_pct` explicitly in `GET /trades`: return `null` for that row (shown as "—", not £0.00) and leave it out of the stats
- Update `trade_endpoints.md` / `analytics_endpoints.md` if a field can now be `null`

**Acceptance Criteria**
- With two portfolios, `GET /analytics/metrics` totals match the trades `GET /trades` lists (real-Postgres test)
- A `trade_history` row with `pnl` NULL: `GET /trades` returns 200, the row's `pnl` is `null`, and the Trade History table shows "—" for it

---

### BLG-FE-356 — Say why a US trade's price and currency split is not available
**Priority:** P4 (Minimal)
**Type:** Frontend / UX (copy)
**Owner:** Head of UX & Design; Head of Engineering
**Source:** v9.19 ST-18 (EPIC-02, BLG-FEAT-102) pre-commit high code review — 2026-12-11
**Effort:** XS (<1 hour)
**Provisional-Target:** v9.20

**Problem**
The split is not available when the entry exchange rate is missing or ≤ 0, and also when any other input column (`shares`, `exit_price`, `total_cost`, `entry_fees`, `exit_fees`, `pnl`) is null (`backend/utils/fx_split.py`). The copy fixed by the design record always gives the first reason: "this trade has no entry exchange rate" (Trade History) and "… without an entry exchange rate are left out" (Performance). No current writer produces the other nulls (`exit_position()` writes every column; staging on 2026-12-11 had 0 such US rows), so the wording is right today but would be wrong for such a row.

**Scope**
- Either word both messages neutrally (e.g. "without the data needed for the split"), with Head of UX & Design approval, or have the server return the reason and show the matching text
- Update `trade_history.md` §Price and Currency Effect and `performance.md` §5.1a

**Acceptance Criteria**
- A US row with an entry rate but a null fee column does not say it has no entry exchange rate (Playwright, both surfaces)

---

### BLG-QA-286 — Turn on the JavaScript bundle budget check now that the route split has landed
**Priority:** P3 (Low)
**Type:** QA / Test Automation (CI gate)
**Owner:** Director of Quality; Head of Engineering
**Source:** v9.19 EPIC-02 PR review (Director of Quality) — `performance_budget.md` says enforcement may be turned on "once the remaining Phase 4 stage 4 stories land", and with EPIC-02 they have — 2026-12-14
**Effort:** XS (<1 hour)
**Provisional-Target:** v9.20

**Problem**
`.github/workflows/lighthouse-ci.yml` runs `scripts/perf/check_bundle_size.py` in report-only mode: it fails only if a measurement fails, never on a budget miss (`performance_budget.md` §Report only). After ST-13 every bundle measure is within §3.3, but the main bundle has only 2.8 KB of headroom, so any shell change can push it over 200 KB with nothing failing. The 10 KB regression note also depends on someone reading the table.

**Scope**
- Run `check_bundle_size.py --enforce` in `lighthouse-ci.yml` for the §3.3 bundle measures (main ≤ 200 KB, app chunk ≤ 80 KB, JS one route loads ≤ 450 KB); Lighthouse lab values stay report-only unless the Director of Quality decides otherwise
- Update `performance_budget.md` §Report only to say which measures now fail the PR

**Acceptance Criteria**
- A PR whose main bundle is over 200 KB gzip fails the Lighthouse CI bundle step (shown with a deliberate over-budget test build or a unit test of the enforce path in `tests/test_check_bundle_size.py`)
- `main` passes the enforced check
- `performance_budget.md` records the change and its date

---

### BLG-BE-244 — Make the generic idempotency-key pattern stop overlapping requests
**Priority:** P3 (Low)
**Type:** Backend engineering
**Owner:** Backend Engineering Patterns Owner
**Source:** Sprint Execution, ST-21 / EPIC-03 of `2026-12-10__release-v9.19` (the INTC duplicate exit fix; `backend_engineering_patterns.md` v1.8 §Idempotency-key pattern) — 2026-12-15
**Effort:** S (~0.5d)
**Provisional-Target:** v9.20

**Problem**
`backend/utils/idempotency.py::replay_or_create()` looks the key up, runs `_create()`, then stores the key, each in its own transaction. Two overlapping requests with the same `idempotency_key` both miss the lookup and both create; `ON CONFLICT DO NOTHING` only decides whose response is cached. So `POST /portfolio/position` and `POST /trade-plans` are protected against a retry after a completed request, but not against a double submit, the case that duplicated the INTC exit. No frontend sends the key today, and the `idempotency_keys` table does not exist in production (2026-12-15), so nothing relies on it yet.

**Scope**
- Make the key check and the create one unit: claim the key with a unique insert before running `_create()` (in the same transaction, or with a pending marker the replay waits on), or apply the exit variant (the key stored on the created row and checked under a lock)
- Update `backend_engineering_patterns.md` §Idempotency-key pattern to state the fixed behaviour

**Acceptance Criteria**
- A test against a real Postgres sends two overlapping same-key requests to each endpoint and finds one created resource
- A completed request repeated with the same key still returns the cached response
- §Idempotency-key pattern no longer lists the overlap limit

---

### BLG-BE-247 — Turn on row-level security for every table the backend creates, and check it in CI
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-28, EPIC-03, PR #2505, merge `fde06776`): every acceptance criterion is met (`qa_evidence_EPIC-03.md`).**
**Priority:** P2 (Medium)
**Type:** Backend / Security
**Owner:** Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner
**Source:** Supabase security advisor remediation, the user in session — 2026-12-17
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-22: ~0.1d (AC 3 only: the dated production and staging `NOT rowsecurity` re-reads after the merged backend deploys). ACs 1–2 shipped in v9.20 ST-11 (EPIC-02, PR #2405, merge `e41d20d5`), post-ship closure `2026-12-17__release-v9.20`. Kept open under STEP 3.1 case (i).*
**Provisional-Target:** v9.20

**Problem**
On 2026-12-17 production had row-level security (RLS) off on 41 of 44 public tables, so Supabase's public REST API (the `anon` and `authenticated` roles) could read and write them with the project's public key. The user turned RLS on for all 41 by hand (no policies; the backend connects as `postgres`, which owns every table and has `rolbypassrls`, so the app is unaffected). But the backend creates tables at runtime: 29 `CREATE TABLE IF NOT EXISTS` statements in `backend/database.py` and 12 elsewhere in `backend/`. Any table first created that way after 2026-12-17, on production, staging or a new environment, starts with RLS off, and the exposure returns without anyone noticing. Staging was not checked.

**Scope**
- Make every runtime `CREATE TABLE` also run `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` (one shared helper, idempotent), including the 12 creators outside `database.py`
- Add a CI check (script plus test) that fails when a backend `CREATE TABLE` has no matching RLS step
- Run the same check on staging's Supabase project and enable RLS there if needed (Human-Delegation; read-only query first)
- Record the decision in `data_model.md`: every public table has RLS on with no policies; access is only through the backend's `postgres` role; a policy is added only if a table is ever served through the Supabase client API

**Acceptance Criteria**
- A test creates each table through its `ensure_*` function on a scratch Postgres and finds `relrowsecurity = true` on all of them
- The CI check fails on a deliberately added `CREATE TABLE` with no RLS step, and passes on the current backend
- `SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity;` returns no rows on production and staging, with the date of each read recorded

---

### BLG-BE-248 — Find why two stop exits recorded a stop the trade never traded at
**Priority:** P3 (Low)
**Type:** Backend / Data Correctness
**Owner:** Backend Engineering Patterns Owner; Data Model Owner
**Source:** EPIC-03 (cycle `2026-12-17__release-v9.20`, ST-17) pre-PR Product Owner review — 2026-12-21
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD

**Problem**
2 of 18 production stop exits closed more than 2% above the position's recorded `current_stop` (read-only count 2026-12-21, BLG-BE-246 Notes). INTC 2026-09-08 exited at $105.50 as "Trailing Stop" while `current_stop` still equalled `initial_stop` ($60.83). ST-17 stops the debrief naming that stop, but the record itself is wrong: either the trailed stop was never saved, or the exit reason was mislabelled. The debrief still shows "(Trailing Stop)", and stop-based analytics read the same record.

**Scope**
- For the 2 trades, read the position's state history, stop-trail record and exit path (read-only, each query shown to and approved by the user first) to find which it is
- File the fix (stop persistence or exit-reason default), or correct the two records with the owner's go-ahead

**Acceptance Criteria**
- The cause for each of the 2 trades is recorded in this item
- A fix item is filed, or the records are corrected with the owner's go-ahead, with the evidence in the executing cycle's QA evidence log

---

### BLG-FE-358 — Let axe decide contrast on the remaining non-strict scans (gradients, charts, overlaps)
**Priority:** P3 (Low)
**Type:** Frontend / Accessibility
**Owner:** Head of UX & Design; QA & Testing Owner
**Source:** ST-34 (EPIC-05, `2026-12-10__release-v9.19`, BLG-QA-281) — 2026-12-14
**Effort:** M (~2d)
**Provisional-Target:** TBD

**Problem**
After ST-34, 56 of 99 axe scans are in `STRICT_INCOMPLETE_CONTRAST` (`tests/e2e/accessibility-axe-scan.spec.js`). The rest still log page-content `color-contrast` nodes that axe cannot decide, and their real contrast is unmeasured. On 2026-12-14 the causes were: text over other background gradients (~390 nodes: Performance, Heatmap detail, Signals, Notification Preferences and History, Alert History row, AI Journal Summary, Risk Dashboard dark, System Status, Trade History and Calendar, Setup Thesis Digest, Research landing dark); text over chart or image nodes (~230: Performance, Heatmap detail, Settings AI spend trend, Risk Dashboard); text overlapped by another element (~60: Screener, Help, Replay result, Reports tax year, Trade History, Heatmap, Performance); too-short or non-text content (~30). Per-scan counts are in `docs/testing/axe_incomplete_contrast_triage.md`.

**Scope**
- For each scan in the triage table, measure the real contrast of its nodes in both themes and fix any below 4.5:1
- Give text a solid background (the `app-card` token, `design_system.md` v1.37) or move the overlapping element, so axe can decide
- Add each scan to `STRICT_INCOMPLETE_CONTRAST` once its log shows "0 page content"; record an exemption for chart tick text if axe cannot decide SVG text over a plot
- Grep `src` for `opacity-` on text containers and measure each (ST-34 review found an `opacity-75` row at 3.8:1 that axe did not report)

**Acceptance Criteria**
- Every scan in the triage table is strict or has a recorded reason
- Every node measured below 4.5:1 is fixed
- `docs/testing/axe_incomplete_contrast_triage.md` is updated

---

### BLG-FE-359 — Stop an exit being dated before its entry, and enforce the exit note limit
**Priority:** P3 (Low)
**Type:** Frontend / Backend validation
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Product Owner review of v9.20 EPIC-01 (ST-05, BLG-FE-342) — 2026-12-18
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`exit_modal.md` lists two rules nothing enforces: the exit date must be on or after the position's entry date, and the exit note is at most 500 characters. The Exit dialog's date picker accepts any date, and no backend path rejects an exit dated before the entry, so a backdated reconciliation can store a negative holding period that feeds holding-period analytics and reports. ST-05 recorded both as "not checked in the dialog today" (`exit_modal.md` v1.3) rather than build them, since they were outside its three-form scope.

**Scope**
- Exit dialog: add both rules to the ST-05 error summary, with messages per `design_system.md` §Error Messages 3 (e.g. "Enter an exit date on or after the entry date, {date}." and "Shorten the note to 500 characters or fewer.")
- Backend: reject an exit dated before the entry date with a 400 the dialog shows as its in-form save failure
- Check stored closed positions for an exit date before the entry date (read-only query, with permission) and record the count
- Update `exit_modal.md` and the exit endpoint contract; remove the "not checked" line

**Acceptance Criteria**
- An exit dated the day before entry is blocked in the dialog with the summary and a linked field message; the entry date itself is accepted (Playwright, both boundaries)
- A note of 501 characters is blocked; 500 is accepted (Playwright)
- The exit endpoint returns 400 for an exit date before the entry date (pytest)
- The stored-row count is recorded in the QA evidence log of the cycle that executes this item

---

### BLG-FE-360 — Add an Exit position action to the Month-End Exit signal card, pre-selecting Rebalance Exit
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-28 (EPIC-05, v9.20) Pass A, Product Owner ruling (the user) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
ST-28 added the `Rebalance Exit` reason (§8.4). The v9.20 rebalance-exit-reason design record §4 says the Exit dialog pre-selects it when opened from a Signals "Month-End Exit" (`exit_rebalance`) card, but no such path exists: `SignalCard` has no action for `exit_rebalance`, and the Exit dialog's pre-selection only knows the stop and risk-off conditions. ST-28 shipped the reason without pre-selection (AC narrowed by ruling), so a user acting on a month-end exit signal must find the position and pick the reason by hand.

**Scope**
- Design-gate decision for an "Exit position" action on the Month-End Exit card (label, placement, phone layout)
- The action opens `/#/Positions?exit=<position id>` with `Rebalance Exit` pre-selected and a pre-selection note, extending the existing Exit dialog pre-select
- Update `signals.md`, `positions.md` §Exit Dialog Pre-Selection and `exit_modal.md`

**Acceptance Criteria**
- A Month-End Exit card for an open position shows the action; activating it opens that position's Exit dialog with `Rebalance Exit` selected and its note shown
- Changing the selection hides the note, as for the other pre-selections
- Playwright covers both, recorded in the executing cycle's QA evidence log

---

### BLG-QA-288 — Add dark-theme axe scans of the populated Positions card and table views
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Head of UX & Design
**Source:** PR #2364 review (EPIC-05, `2026-12-10__release-v9.19`, Director of Quality), on ST-34 — 2026-12-15
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-34 changed the dark card surface from a gradient to the solid `app-card` token and removed the card glow. But `tests/e2e/accessibility-axe-scan.spec.js` has no dark-theme scan of a populated Positions page. `PositionsPopulated`, `PositionsPopulatedTable` and `PositionsEmpty` run in light only, and the `Positions` smoke scan runs in dark against an empty list. Dark is the app's default theme (`src/Layout.js`), so the cards ST-34 changed are axe-checked only in the theme most users don't see.

**Scope**
- Add `PositionsPopulated:dark` and `PositionsPopulatedTable:dark`, using the same populated fixtures as the light scans plus a frozen stop and a pending split
- Add both to `STRICT_INCOMPLETE_CONTRAST`
- Fix any node they find, or file it

**Acceptance Criteria**
- Both scans exist, are in `STRICT_INCOMPLETE_CONTRAST` and pass in CI
- Every page-content node measured below 4.5:1 is fixed or has a filed item

---

### BLG-QA-289 — Regenerate the state-changing action inventory from a full-suite call log
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** Director of Quality; QA & Testing Owner
**Source:** ST-31 (EPIC-05, `2026-12-17__release-v9.20`). The user ruled in session on 2026-12-22 to refresh the inventory from a targeted call log, because the full local suite (1,889 tests) cannot finish on the 2-CPU execution machine — 2026-12-22; post-ship closure `2026-12-17__release-v9.20` STEP 8 deferred action `LL-v9.20-P3-03` — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`docs/testing/state_changing_action_coverage.md` defines coverage from a full Playwright run with `API_CALL_LOG` set. In v9.20 ST-31 the rows it changed were confirmed from a targeted run of only the specs that send those actions. Two attempts at a full local run did not finish: at 4 workers on 2 CPUs (load average about 13) a run takes about 3 hours, longer than its timeout, and its failures were load timeouts. So the rows ST-31 did not change still rest on the 2026-10-28 run, and any action added since then has not been checked against a full call log.

**Scope**
- Run the full suite with `API_CALL_LOG` set where it can finish: a CI job that uploads the call log from every shard as an artifact, or a local machine with enough CPU
- Regenerate every row of the inventory from that log, including call sites added since 2026-10-28 (re-run `scripts/check_frontend_api_calls.py`)
- Record the run (date, commit, test count) in §How This Was Produced

**Acceptance Criteria**
- The inventory's run line names a full-suite run (all specs, every shard) dated after 2026-12-22
- Every state-changing call site that `scripts/check_frontend_api_calls.py` lists has a row
- Any action the regenerated log shows as uncovered is listed with a tracking item, recorded in the QA evidence log of the cycle that executes this item

---

### BLG-BE-249 — Surface a failed startup schema-ensure step on GET /health
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Infrastructure & Operations Owner; Data Model & Domain Schema Owner
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Director of Quality finding 3, on ST-28 — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`ensure_exit_reason_checks()` (DS-47) runs at startup with a 5 s `lock_timeout`. If it fails (an overlapping deploy holding the lock, or any other error), it rolls back and logs one ERROR line, leaving the old CHECK in place. The API and the Exit dialog already offer "Rebalance Exit", so every exit with that reason fails the CHECK until the next restart, and nothing on `GET /health` shows why.

**Scope**
- Record the outcome of each startup schema-ensure step (exit_reason CHECKs and the existing DS-45 pattern) and expose it on `GET /health`
- Consider one retry after a lock timeout
- Update `health_endpoints.md` and `openapi.yaml`

**Acceptance Criteria**
- A forced failure of the ensure step shows on `GET /health` with the step name and error (unit test)
- A successful step reports as ok

---

### BLG-BE-250 — Enforce the linked-plan snapshot replace-only rule in the UPDATE statement
**Priority:** P4 (Very Low)
**Type:** Backend Engineering
**Owner:** Head of Engineering
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Director of Quality finding 2, on ST-29 — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`backend/routers/trade_plans.py` decides "never clear a linked plan's snapshot" from a read (`get_trade_plan_by_id`) made before a separate UPDATE. If Trade Entry links the plan in between, its snapshot can still be cleared, against the §5e replace-only rule.

**Scope**
- Write the clear as `CASE WHEN position_id IS NULL THEN NULL ELSE pre_entry_validation_snapshot END` in the UPDATE

**Acceptance Criteria**
- A plan linked between the read and the write keeps its snapshot (test against real PostgreSQL)

---

### BLG-QA-290 — Remove create=True from the daily-summary portfolio_service patches
**Priority:** P4 (Very Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Director of Quality finding 4, on ST-26 — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`tests/test_alerts_service.py` lines 731 and 881 patch `services.portfolio_service.get_portfolio_summary` with `create=True`. If the function were renamed or moved, the tests would still pass while production's import inside `_daily_summary_figures` failed and its broad `except` showed "—" for every money figure.

**Scope**
- Drop `create=True` from both patches

**Acceptance Criteria**
- Renaming `get_portfolio_summary` makes those tests fail

---

### BLG-FE-362 — Stop the deep-link re-scroll on a scrollbar drag
**Priority:** P4 (Very Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Director of Quality finding 5, on ST-32 — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
After a `?position=` deep link, `src/pages/Positions.js` keeps the card in view for 2000 ms and stops only on `wheel`, `touchstart` or `keydown`. Dragging the scrollbar or middle-click autoscroll does not stop it, so a late layout change can pull the user back to the card.

**Scope**
- Also stop on `pointerdown` (covers the scrollbar and middle click)
- Extend SC-GPL-07 or add a scenario for it

**Acceptance Criteria**
- After a pointerdown, a layout change during the highlight does not scroll the page (Playwright)

---

### BLG-FE-363 — Explain on the Monthly P&L breakdown that rebalance exits before v9.20 are counted under Manual
**Priority:** P4 (Very Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Product Owner
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Product Owner finding F1, on ST-28 — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
ST-28 removed the Exit Condition Breakdown caption ("Month-end rebalance exits are recorded as Manual Exit…") when it added the Rebalance column. Exits before v9.20, and any made since without changing the dialog's default reason (until BLG-FE-360), still sit under Manual, now with no explanation on screen.

**Scope**
- A short caption or tooltip on the breakdown card: rebalance exits recorded before v9.20 are counted under Manual
- Update `reports.md`

**Acceptance Criteria**
- The note shows on the breakdown card (Playwright)

---

### BLG-OPS-230 — Make the pinned-Python requirements check block merges
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Source:** PR #2364 review (EPIC-05, `2026-12-10__release-v9.19`, Director of Quality and Product Owner), on ST-37 — 2026-12-15
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
ST-37 added `.github/workflows/requirements-resolve-pinned-python.yml`, which fails when a requirements change does not resolve on the Python in `backend/.python-version`. It is not one of `main`'s required status checks. Those are `verify_governance`, Pytest Phase A, Endpoint Coverage Report, OpenAPI Drift Detection and Non-Registry Dependency Check. So a PR whose run fails can still be merged, and catching it relies on the reviewer noticing. The workflow is also path-filtered: if it were made required as it stands, a PR that touches no requirements file would wait for a check that never runs.

**Scope**
- Replace the `pull_request` paths filter with a job that always runs and exits early (passing) when no requirements file, pin, script or workflow changed, or use a paths-filter step inside the job
- Add the check to `main`'s required status checks
- Optional: read the version through `actions/setup-python`'s `python-version-file: backend/.python-version` instead of the hard-coded `'3.11'`

**Acceptance Criteria**
- A PR whose requirements do not resolve on the pinned Python cannot be merged
- A PR that touches no requirements file still gets a passing check

---

### BLG-SPEC-246 — Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Product Owner
**Source:** ST-03 (EPIC-01, v9.20, BLG-FE-350) — the page's §Chart Text Alternatives line named "the P&L bar chart (Panel 1)", which the page does not render; line corrected in-story — 2026-12-17
**Effort:** S (~0.5d to retire the section; M to build the chart)
**Provisional-Target:** v9.21

**Problem**
`docs/specs/frontend/pages/strategy_benchmark.md` §5.2 specifies a Panel 1 "PnL Bar Chart" (grouped bars per year, backtest vs actual, profit/loss colours, legend, tooltip, no-data placeholder), and §4.5 "Realized Metric Isolation" refers to it. The Strategy vs backtest section (`src/pages/StrategyBenchmark.js`) renders no such chart: Panel 1 is stat cards only, and the page's one chart is the backtest R-multiple comparison (§7.6). The spec describes UI that does not exist, which misled the v9.20 design gate's chart inventory.

**Scope**
- Product Owner decides: build the chart, or retire §5.2.
- If retired: remove §5.2 and the §4.5 reference, and add a change-log row.
- If built: implement §5.2 with its text alternative per `design_system.md` §Accessibility (chart text alternatives: `title`, `desc` summary, `ChartDataToggle`), plus Playwright coverage.

**Acceptance Criteria**
- `strategy_benchmark.md` and the rendered page agree: either both have the Panel 1 P&L chart or neither mentions it (grep for "PnL bar chart" / "P&L bar chart" in the spec).
- If built: the chart passes the wcag22 1.1.1 check and has a summary and Show data table asserted in Playwright, recorded in the executing cycle's QA evidence log.

---

### BLG-OPS-233 — Rewrite API redirect Location headers in the access-layer Worker
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure (Security)
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Source:** PR #2405 review (EPIC-02, ST-09, v9.20, agent-mediated Director of Quality review) — 2026-12-21
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
`edge/worker.js` `forwardToApi` fetches the API with `redirect: 'manual'` and returns the API's 3xx response unchanged. FastAPI builds the `Location` header from the upstream host, so it points at the Render `API_ORIGIN` (`*.onrender.com`) with no `/api` prefix. A browser following such a redirect (for example a trailing-slash 307) leaves the Worker origin and calls Render directly without `X-Edge-Secret`, so it gets a 403 and a CORS failure instead of the data. This is latent today: no backend route or frontend call has a trailing-slash mismatch, but the first one added after the access layer is switched on would fail only in production.

**Scope**
- In `forwardToApi`, when the response `Location` is on `API_ORIGIN`, rewrite it to the request's own origin with the `/api` prefix; leave any other host unchanged
- Add `edge/worker.test.mjs` cases for both

**Acceptance Criteria**
- A 307 from the API whose `Location` is on `API_ORIGIN` reaches the browser as `/api/<path>` on the Worker origin (unit test in `edge/worker.test.mjs`)
- A `Location` on any other host passes through unchanged (unit test)
- Edge Worker Tests pass in CI, with the run ID recorded in the executing cycle's QA evidence log

---

### BLG-OPS-234 — Check the Worker's edge secret before deploying it, and turn off Worker preview URLs
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-27, EPIC-03, PR #2505, merge `fde06776`): every acceptance criterion is met, including the production checks (`qa_evidence_EPIC-03.md` §Post-merge production check).**
**Priority:** P2 (Medium)
**Type:** Operations / Infrastructure (Security)
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Source:** ST-09 post-merge switch-on (EPIC-02, v9.20, runbook §3 Part B, BLG-SEC-48) — 2026-12-21; post-ship closure `2026-12-17__release-v9.20` STEP 8 deferred action `LL-v9.20-P3-02` — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
At the first Worker deploy (deploy run 50764929008, 2026-12-21), `EDGE_SHARED_SECRET` had been added to the Worker in the dashboard as a plain-text variable instead of type Secret. `wrangler deploy` replaces plain-text variables with the config's, so it removed the value, and the Worker then refused every request (403, fail-closed by design). Its config-diff warning also printed the old value into the run log of this public repository. The log was deleted and the secret rotated the same day (GitHub, Worker and Render). Nothing in `deploy.yml` checks the secret's presence or type before deploying, so a repeat would again ship a Worker that refuses everything. The same deploy also warned that preview URLs are on by default because `edge/wrangler.toml` does not set `preview_urls`. They fail closed (the Worker checks the Access token itself), but they are extra public hostnames that are not needed.

**Scope**
- In `deploy.yml`, before `wrangler deploy`, run `wrangler secret list` and fail with a runbook pointer unless `EDGE_SHARED_SECRET` is listed as a secret
- Keep wrangler's config-diff output out of the log, or confirm the deploy can no longer print a plain-text Worker variable (with no plain-text variable left in the dashboard, the diff has none to print)
- Set `preview_urls = false` in `edge/wrangler.toml`
- Runbook §3 Part A step 6: say in bold that the Worker value must be type **Secret**, and why

**Acceptance Criteria**
- A deploy against a Worker without the `EDGE_SHARED_SECRET` secret fails before `wrangler deploy`, with a message naming the runbook step (shown by a dispatched run or a scripted test, run ID recorded in the executing cycle's QA evidence log)
- The next Worker deploy log has no preview-URL warning and no Worker variable value
- `access_control_runbook.md` §3 Part A says the Worker value must be a Secret

---

### BLG-OPS-235 — Make the post-grace stop-health check read the stop field GET /positions actually returns
**Priority:** P2 (Medium)
**Type:** Operations / Infrastructure (Monitoring)
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** ST-09 post-merge workflow check (EPIC-02, v9.20, BLG-SEC-48) — run 50796980933 flagged WDC "post-grace position has no stop (current_stop=None)"; the production row (read-only, 2026-12-21) has `current_stop` 438.18 — 2026-12-21
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`scripts/check_post_grace_stop_health.py` (`post-deploy-stop-health.yml`) reads `current_stop` from each `GET /positions` row (line 83). That endpoint never returns a field by that name: it returns the stop as `stop_price_native` and `current_trailing_stop_native` (`backend/services/position_service.py` `get_positions_with_prices`). Only `/positions/analyze` returns `current_stop`. So the check reports "no stop" for every open position past grace, and fails and sends a Telegram alert every weekday (failed on every scheduled run seen, 2026-12-15 to 2026-12-18, and on dispatch run 50796980933). A monitor that always fails cannot catch a position that really has no stop. Its tests did not catch the mismatch because their fixtures use `current_stop` (`tests/test_post_grace_stop_health.py`), not the endpoint's real response shape.

**Scope**
- Read the post-grace stop from `stop_price_native` (the native stop `GET /positions` shows after grace)
- Rebuild the test fixtures from a real `GET /positions` row (field names from `get_positions_with_prices`), keeping the grace, awaiting-first-recompute and multiplier cases
- Add a test that fails if the check reads a field the endpoint does not return (for example, a fixture built from the function's own output keys)
- Confirm `docs/specs/api_contracts/` and `openapi.yaml` name the same stop fields for `GET /positions`

**Acceptance Criteria**
- With a real-shaped `GET /positions` row whose `stop_price_native` > 0 and multiplier is a §11 value, the check reports no violation; with `stop_price_native` 0 or missing on a post-grace row, it reports one (pytest)
- A dispatched `post-deploy-stop-health.yml` run against production passes while every open post-grace position has a stop, with the run ID recorded in the executing cycle's QA evidence log

**Notes**
- 2026-12-22 (ST-21, EPIC-04, v9.20): ✅ COMPLETE — resolved in-sprint on EPIC-04, commit `ce663565`: the check reads `stop_price_native`, fixtures and tests are built from real `get_positions_with_prices()` output, and `position_endpoints.md`/`openapi.yaml` were confirmed (the contract documents `stop_price_native`; OpenAPI's `Position` schema lacked it and `current_trailing_stop_native`, added in openapi.yaml v3.60.1). Dispatched run 51035584696 against production passed ("OK: 1 post-grace position(s) have a stop and a §11 multiplier"), recorded in `qa_evidence_EPIC-04.md`.

---

### BLG-OPS-236 — Remove the pillow CVE-2026-137940 ignore from the dependency scans once pillow ships a fix
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure (Security)
**Owner:** Cybersecurity & Trust Lead; Head of Engineering
**Source:** EPIC-03 PR #2406 Dependency CVE Scan failure, v9.20 — risk accepted by the Cybersecurity & Trust Lead and Head of Engineering (the user), recorded in `claude/cycles/2026-12-17__release-v9.20/qa_evidence_EPIC-03.md, Merge Gate Confirmations` — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9, published 2026-12-22, GitHub severity medium) affects every pillow version up to 13.0.0: an `ImageMath` expression dividing INT32_MIN by -1 crashes the process. No fixed version exists, and the scan gate blocks every finding regardless of severity (BLG-OPS-237), so it blocked every PR. pillow comes in through `reportlab==4.2.5` for the PDF report (`backend/services/reports_service.py`); neither our code nor reportlab calls `PIL.ImageMath`. The risk was accepted and the CVE is ignored in `vulnerability-scan.yml` and `dependency-vuln-rescan.yml`. Left in place, that ignore would also hide any later finding filed under the same ID.

**Scope**
- Check each sprint whether a fixed pillow version exists (the advisory's first patched version).
- When it does, pin pillow at or above it if reportlab's resolution does not already pick it up, and remove `--ignore-vuln CVE-2026-137940` and its rationale from both workflows.
- Until then, re-confirm at each check that no code added since 2026-12-22 imports `PIL.ImageMath` or passes user input to pillow.

**Acceptance Criteria**
- Neither workflow ignores CVE-2026-137940, and the Dependency CVE Scan passes on the PR that removes the ignore.
- The QA evidence log of the cycle that does the removal records the pillow version installed and the scan run ID.

---

### BLG-OPS-237 — Make the dependency scan block only high and critical findings, and list the CVEs it ignores
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure (Security)
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** high code review of the CVE-2026-137940 ignore (EPIC-03 PR #2406, v9.20) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`vulnerability-scan.yml`'s header says high and critical CVEs block merge and medium and below are only reported, but its parser adds every finding to `high_critical` without reading a severity. A medium advisory (CVE-2026-137940 in pillow) therefore blocked every PR on 2026-12-22 and needed an accepted-risk ignore (BLG-OPS-236). The CVEs passed to `--ignore-vuln` are also left out of pip-audit's JSON, so the PR comment never mentions them: a reviewer whose PR starts using the ignored code path sees "No vulnerabilities found".

**Scope**
- Read each finding's severity (GHSA or OSV data for its ID and aliases) and block only high and critical; report medium and low without blocking; keep blocking when the severity cannot be found, and say so in the report.
- Add an "Accepted risks (ignored)" section to the PR comment listing each ignored ID, its package and its backlog item.
- Apply the same severity rule to `dependency-vuln-rescan.yml`, or record why the scheduled rescan differs.

**Acceptance Criteria**
- A test run on a requirements set with one medium and one high advisory blocks only on the high, and the comment lists both.
- A finding with no severity data still blocks, and the comment says the severity was unknown.
- Every PR comment lists the IDs in `--ignore-vuln` with their backlog items.
- The header comment in both workflows matches what they do.

---

### BLG-OPS-238 — Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-12, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`). The sector is shown on the Research page, by Product Owner ruling; the position card is BLG-FE-368.**
**Priority:** P1 (High)
**Type:** Operations / Infrastructure
**Owner:** Infrastructure & Operations Owner
**Source:** ST-20/EPIC-04 (`2026-12-17__release-v9.20`, BLG-OPS-226): production `api_call_log` reads showed Yahoo has refused every session-token request from production since 2026-12-02 04:51 UTC; filed by Infrastructure & Operations Owner ruling (the user, in session) — 2026-12-22
**Effort:** M (~1–2d)
**Provisional-Target:** v9.21
**Priority ruling:** raised P2 → P1 for v9.21 by the Product Owner (the user, in session), 2026-12-22, at the PR #2407 review: the gap-risk earnings warning protects positions held over a report and has been missing on production since 2026-12-02.

**Problem**
Since 2026-12-02 04:51 UTC Yahoo has refused every session-token ("getcrumb") request from production's Render host, and most from staging's, while token-free price charts still work (`docs/ops/data_pipeline_cost_baseline.md` §4, ST-20). Every `Ticker.info` and `Ticker.calendar` lookup therefore fails, so production shows "earnings unknown", no sector and no gap-risk earnings warning for every position, and the `strategy_rules.md` §4.2.3 pre-entry earnings check has no date to check. ST-20's 24-hour token back-off only stops the repeated failing calls; it restores no data. `docs/operations/data_provider_risk_assessment.md` reassessment trigger 1 (Yahoo unavailable or blocked for more than 1 trading day) is arguably met for this token-based reference-data path (YFM-02), though prices are unaffected.

**Scope**
- Find a source for the next earnings date and for sector/industry that needs no Yahoo session token (another provider, or a token-free Yahoo endpoint), or a way for production to obtain the token
- Wire it into `earnings_service` and `sector_service` behind the existing cache, keeping `data_status: "unavailable"` for a genuine failure
- Reassess the risk assessment's YFM-02 row and record the outcome

**Acceptance Criteria**
- On a day Yahoo still refuses production's token, production `GET /earnings/{ticker}` returns `data_status: "ok"` with a date for a held US equity that has an upcoming report, recorded with the date in the executing cycle's `qa_evidence_EPIC-xx.md`
- Held positions show their sector on production's Positions page on such a day
- The YFM-02 reassessment is recorded, with date and owner, in `docs/operations/data_provider_risk_assessment.md`

---

### BLG-OPS-239 — Keep the nightly-stop staleness check meaningful when the free instance restarts
**✅ COMPLETE — 2026-12-29 (`2026-12-22__release-v9.21`, ST-13, EPIC-02, PR #2502, merge `4b56029a`): every acceptance criterion is met (`qa_evidence_EPIC-02.md`).**
**Priority:** P2 (Medium)
**Type:** Operations / Infrastructure (Monitoring)
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Source:** ST-21 (EPIC-04, v9.20) dispatch run 51035591694 — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`nightly-stop-update-staleness-check.yml` (every 6 hours) reads `GET /health/scheduler`, whose job status is held in memory (`health_service._nightly_job_status`) and resets on every process restart. Production is on Render's free plan, which sleeps after 15 idle minutes and restarts on wake, so most runs find "no trailing_stop run has been recorded since the last deploy/restart" and send an OVERDUE Telegram alert even when the 22:30 UTC run succeeded. Before ST-21 the same runs timed out and sent the alert with an empty reason. Either way the alert fires about every 6 hours and says nothing about the nightly job.

**Interim (PR #2407 review, 2026-12-22):** the script now reports "no run recorded" as UNKNOWN: a GitHub `::warning::`, exit 0, no Telegram alert. A stale timestamp or a failed last run still alerts. Until this item lands, a missed nightly run goes unreported whenever the instance has also restarted since, which on the free plan is most of the time. When this item ships, return UNKNOWN to an alert (`is_nightly_stop_update_overdue`).

**Scope**
- Make the trailing_stop job's last run and status survive a restart: store it when `POST /positions/nightly-stop-update` finishes (a small table or an existing run record), and have `GET /health/scheduler` read it
- Or have the staleness script judge from stored data the nightly job writes (e.g. the latest `stop_calculated_at`), if that is a faithful signal for weekdays and holidays
- Update `health_endpoints.md` and `openapi.yaml` if the response changes

**Acceptance Criteria**
- After a restart, `GET /health/scheduler` reports the trailing_stop job's real last run and status (pytest covering a restart)
- A dispatched `nightly-stop-update-staleness-check.yml` run against a freshly woken production instance reports OK after a successful nightly run, with the run ID recorded in the executing cycle's QA evidence log

---

### BLG-OPS-240 — Review api_call_log retention: 24 MB, 57% of the production database
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-14, EPIC-02) shipped AC 1 (the decision, 2026-12-23). Still open: AC 2, a storage snapshot on or after 2027-01-01.*
**Priority:** P2 (Medium)
**Type:** Operations / Data Lifecycle
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Source:** ST-23 production storage snapshot (run 51036717503) checked against the ST-22 triggers (EPIC-04, v9.20) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`api_call_log` is 24 MB of production's 42 MB database (57%), past the "over 10% of the database" trigger in `docs/operations/application_log_retention_policy.md`. The database grew 26 MB in 136 days, nearly all of it this table, under its 90-day purge. At that rate the Free plan's 500 MB is years away, but this one table dominates the storage trend and every backup.

**Scope**
- Confirm the daily purge deletes rows past 90 days on production (the purge route's counts)
- Measure rows per day by service and feature, and decide: a shorter window, a daily aggregate table that replaces raw rows after N days, or no change with the reason recorded
- Record the decision in `docs/ops/ai_audit_log_retention_policy.md` and the application log policy

**Acceptance Criteria**
- The decision is recorded with its owner and date, and any change ships with tests
- The next storage snapshot (2027-01-01 or later) shows `api_call_log` within the decided bound, with the run ID recorded in the executing cycle's QA evidence log

---

### BLG-SPEC-247 — Align the settings table's live defaults for the fixed strategy columns
**Priority:** P3 (Low)
**Type:** Spec Debt / Schema
**Owner:** Data Model & Domain Schema Owner
**Source:** ST-24 first live default comparison (EPIC-04, v9.20, BLG-SPEC-208) — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
On staging and production, `settings.min_hold_days`, `atr_multiplier_initial` and `atr_multiplier_trailing` default to 5, 2 and 3. `data_model.md` documents 10, 5.0 and 2.0, the §11 values. No stop path reads the columns, but a newly created `settings` row would store the stale values and log them in `settings_change_log`, which the Settings page's last-change line shows.

**Scope**
- Decide: `ALTER TABLE settings ALTER COLUMN ... SET DEFAULT` to the §11 values on both environments (a DS migration), or drop the columns (the "separate decision" in `data_model.md` §6)
- Apply through the owner's migration path; remove the §6 note and close the 2026-12-22 triage rows

**Acceptance Criteria**
- `check_data_model_drift.py` reports no `settings` default mismatch on staging and production, with the runs recorded in the executing cycle's QA evidence log

---

### BLG-SPEC-248 — Extend check_data_model_drift.py's column checks beyond the five "Table" sections
**Priority:** P3 (Low)
**Type:** Spec Debt / QA Tooling
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Source:** ST-24 coverage check (EPIC-04, v9.20, BLG-SPEC-208) — 2026-12-22
**Effort:** M (~1–2d)
**Provisional-Target:** Unscheduled

**Problem**
The detector parses Fields tables only under "## N. <Name> Table" headings: 5 of the 41 public tables on staging. Undocumented, missing and nullability-mismatched columns in the other 36 (including `trade_history`, `trade_plans`, `settings` and `signals`) are never reported. ST-24 fixed the same gap for defaults.

**Scope**
- Parse the Fields tables wherever they appear (or a declared table list), and report which live tables have no documented Fields table
- Triage the first run's new findings

**Acceptance Criteria**
- The detector reports column and nullability drift for every table with a Fields table in `data_model.md`, and lists live tables with none (pytest)
- A staging run's findings are triaged and recorded in the executing cycle's QA evidence log

---

### BLG-OPS-241 — Restore the Yahoo failure baseline and alert threshold once production has earnings and sector data again
**Priority:** P3 (Low)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** PR #2407 review (EPIC-04, v9.20), Director of Quality: ST-20 re-recorded `data_pipeline_cost_baseline.md` §4 from 21 to 85 Yahoo failures a week (threshold 170) because of the token refusal, and BLG-OPS-238 has no step to bring it back down — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** v9.21
**Depends on:** BLG-OPS-238 (token-free earnings and sector source)

**Problem**
The §4 baseline and the `market-data-volume-check.yml` advisory threshold were raised to fit the token refusal. Once BLG-OPS-238 stops those lookups failing, the true failure rate should fall back toward the old 21 a week. A threshold left at 170 would let a new failure source of up to about 8 times the old baseline go unreported.

**Scope**
- After BLG-OPS-238 ships, read two full weeks of production Yahoo failures by feature
- Re-record §4 with the new baseline and its reason, and set the threshold to 2 times it

**Acceptance Criteria**
- §4 records the post-fix baseline with its date and the weeks it was measured on, and the threshold equals 2 times that baseline
- The next scheduled volume check after the change reports within the new threshold, with its run ID recorded in the executing cycle's QA evidence log

---

### BLG-OPS-242 — Confirm Render's log retention on the free plan
**Priority:** P3 (Low)
**Type:** Operations / Data Lifecycle
**Owner:** Infrastructure & Operations Owner
**Source:** PR #2407 review (EPIC-04, v9.20), Product Owner: `application_log_retention_policy.md` and `render_log_retention_policy.md` state 7 days, recorded for the Starter tier and "not re-confirmed for the free plan" — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
ST-21 found that production runs on Render's free plan, not Starter. The 7-day application log retention in both retention policies was recorded for Starter and has not been checked on the free plan, so the policy may state a window Render does not keep. Incident triage relies on that window.

**Scope**
- Read the log retention shown for production and staging in the Render dashboard (Human-Delegation: dashboard only)
- Correct both policies' Render rows with the confirmed figure and date

**Acceptance Criteria**
- Both policies state the free plan's confirmed retention with the date and who confirmed it, and no longer say "not re-confirmed"
- The confirmation is recorded in the executing cycle's QA evidence log

---

### BLG-QA-291 — Audit the test suite's health: mocks against the real API, mutation scores on money paths, flakiness and dead tests
**Priority:** P2 (Medium)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Director of Quality
**Source:** v9.20 sprint-close review of the 28 items filed during sprint `2026-12-17__release-v9.20`, the user in session — 2026-12-22
**Effort:** L (~3–5 days, time-boxed; Release Planning may split it into stories, mock drift first)
**Provisional-Target:** v9.21
**Depends on:** BLG-QA-75 (Playwright flake-rate tracking; folded into the flakiness part of this audit)

**Problem**
The test suite has grown over many cycles to about 5,400 tests (3,719 pytest tests in 320 files, 1,640 Playwright tests in 202 specs, 25 frontend unit files), and it has never been reviewed as a whole. Most of it checks each side against its own idea of the other. 197 of the 202 Playwright specs stub the API with `page.route`, and the backend tests run against a stubbed database: only 11 test files use a real PostgreSQL. That is how BLG-OPS-235 shipped (a check reading a field `GET /positions` never returns), and how a wrong fixture hid BLG-BE-229 for three releases. Other gaps:
- The mutation-testing pilot (2026-10) covered only position sizing and the stop ratchet: 208 mutants killed, 275 survived and 412 had no tests.
- `docs/testing/strategy_rule_test_traceability_matrix.md` was last updated 2026-10-17.
- 108 fixed `waitForTimeout` calls in 54 specs feed flakiness.
- The full suite takes about 3 hours locally (BLG-QA-289).

**Scope**
- Mock drift: build a CI check that validates the API responses returned by the shared Playwright mocks (`tests/e2e/fixtures/api-mocks.js`, and inline `page.route` bodies where practical) against the response schemas in `docs/reference/openapi.yaml`, reporting each mismatch
- Mutation testing: apply the pilot's method (`docs/testing/mutation_testing_pilot_sizing_and_stop_ratchet.md`) to the P&L, FX and exit code paths, and triage the survivors
- Traceability: re-check the strategy-rule traceability matrix against every `strategy_rules.md` change since 2026-10-17 (including §8.4 Rebalance Exit and grace-day numbering)
- Flakiness and speed: list every `waitForTimeout` and replace each with a condition wait or justify it; record the CI duration of each Playwright shard; fold in BLG-QA-75's flake-rate tracking
- Clean-up: review the 33 pytest skip markers and the 3 Playwright `skip`/`fixme` tests; triage the open BLG-QA items (merge duplicates, close met or obsolete ones)
- Write the findings to a dated report under `docs/testing/`, and file a backlog item for each finding the story does not fix

**Acceptance Criteria**
- The mock-vs-OpenAPI check runs in CI on every PR that touches `tests/e2e/` or `docs/reference/openapi.yaml`. It fails on a seeded mismatch and passes on `main`, with every mismatch on `main` fixed or filed. The run ID is recorded in the executing cycle's QA evidence log
- A mutation score is recorded for the P&L, FX and exit modules, and each surviving mutant is triaged (test added, equivalent, or filed)
- The traceability matrix carries a dated row for each strategy rule changed since 2026-10-17
- The `waitForTimeout` count is lower, and each one kept has a comment saying why. The per-shard CI duration is recorded in the report
- Each pytest skip and Playwright `skip`/`fixme` that is kept has a reason and a tracking item. The open BLG-QA items are triaged, with each outcome listed in the report
- The findings report is filed and linked from the executing cycle's QA evidence log

---

### BLG-QA-292 — Move the ST-35 QA evidence sample fixture out of the cycle folder
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Lifecycle audit `AUD-2026-12-22` improvement AUD-2026-12-22-004 (Head of Specs Team ruling, user-directed) — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`claude/cycles/2026-12-17__release-v9.20/st35_sample_log_v9.19_EPIC-06.md` is a pytest fixture read by `tests/test_qa_evidence_template.py` (line 13, `SAMPLE`), but it is filed in a governance cycle folder. No OPERATIONAL_GUIDE §13 artefact type covers it, and its header reads as a QA evidence log for a different cycle (v9.19), so cycle-folder scans can misread it. The audit counted it as an unregistered artefact (Stage 3 G4, BP-12).

**Scope**
- Move the file to `tests/fixtures/qa_evidence_sample_log.md` (`git mv`).
- Repoint `SAMPLE` in `tests/test_qa_evidence_template.py`.
- Do not register a one-off fixture in §13.

**Acceptance Criteria**
- The fixture lives under `tests/fixtures/`, and no copy remains in `claude/cycles/`.
- `tests/test_qa_evidence_template.py` reads it from the new path and passes (`backend/.venv/bin/python3 -m pytest tests/test_qa_evidence_template.py`).
- `grep -rn "claude/cycles" tests/` shows no test reading a file under `claude/cycles/` as a fixture; the evidence goes in the QA evidence log of the cycle that executes this item.

---

### BLG-FEAT-105 — Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-01, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P2 (Medium)
**Type:** Feature (Backend + Frontend) — user-facing
**Owner:** Product Owner; Head of Engineering; Backend Engineering Patterns Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — consolidates IDEA-product-owner-20261222-01, IDEA-head-of-engineering-20261222-01, IDEA-backend-engineering-20261222-01 (`IW-20261222-01`); committed to v9.21 by Product Owner decision (STEP 8.1 option (a), DL-091) — 2026-12-22
**Effort:** M (~2–3 days)
**Provisional-Target:** v9.21

**Problem**
`strategy_rules.md` §8.4 recommends exiting every open position that is not in the top-5 momentum ranking on the last trading day of the month. The `signals` table stores `rank` for each completed run, but GET /positions returns nothing about it, `src/pages/Positions.js` and `src/pages/DashboardHome.js` have no reference to month end or the ranking, so a §8.4 exit reaches the user on the day with no warning.

**Scope**
- GET /positions: add `momentum_rank` (int or null), `in_top_ranking` (bool) and the ranking run's date to each row, read from the latest completed momentum run; contract and `openapi.yaml` updated in the same commit
- Positions: mark each holding outside the ranking ("Outside top 5 — rank N"); show the next month-end evaluation date in the page header
- Dashboard Today list: on the last three trading days of a month, an item "Month-end rebalance on <date>: N holdings outside the top 5" linking to Positions
- Use the same last-trading-day rule as §8.4's signal generation (`BLG-BE-187` covers exchange holidays separately)

**Acceptance Criteria**
- GET /positions returns the three fields for every open position, and a ticker absent from the latest run returns `in_top_ranking: false`
- Positions shows the outside-ranking marker for such a holding and the next month-end date; Playwright covers both
- On a mocked last-three-trading-days date with one holding outside the ranking, the Dashboard Today list shows the month-end item; on other dates it does not (Playwright, fixed clock)

---

### BLG-FEAT-106 — Show each open position's open R on Positions
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, ST-02, EPIC-01, PR #2506, merge `61fd80b1`): every acceptance criterion is met (`qa_evidence_EPIC-01.md`).**
**Priority:** P2 (Medium)
**Type:** Feature (Frontend + Metric definition) — user-facing
**Owner:** Head of UX & Design; Metrics Definitions & Analytics Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — consolidates IDEA-head-of-ux-20261222-01, IDEA-metrics-20261222-01 (`IW-20261222-01`); committed to v9.21 by Product Owner decision (STEP 8.1 option (a), DL-091) — 2026-12-22
**Effort:** M (~1.5–2 days)
**Provisional-Target:** v9.21

**Problem**
Trade History shows an R-multiple for closed trades, but `src/pages/Positions.js` shows open P&L only in money and percent. The user cannot see, in the unit the strategy's reviews use, how far each open trade is from its initial risk, or why its stop has switched to the §7.2 profitable-mode trail. `BLG-BE-209` shows US trades can mix USD risk with GBP P&L when `entry_fx_rate` is NULL, so the figure needs one definition first.

**Scope**
- `docs/specs/metrics_definitions.md`: define Open R (unrealised P&L ÷ initial risk), its sterling basis, the NULL `entry_fx_rate` case and rounding, consistent with Trade History's R
- Positions decision-first table: an "Open R" column formatted like Trade History's R, with "—" and a reason where it cannot be computed

**Acceptance Criteria**
- The definition is in `metrics_definitions.md` and Trade History's R matches it for closed trades
- Positions shows Open R for a UK and a US position, and "—" with its reason for a US position with NULL `entry_fx_rate`; unit tests cover the three cases and Playwright covers the column

---

### BLG-SPEC-249 — Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id
**Priority:** P2 (Medium)
**Type:** Spec / Metric definition (correctness)
**Owner:** Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 2.3 — live production read through the read-only Supabase MCP server (queries shown to the user before running), confirming `docs/specs/data_model.md` §1228's note; committed to v9.21 (DL-091) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
`docs/specs/metrics/si02_drift_score.md` §2.4 defines a linked trade plan as a closed `trade_history` row whose `id` equals `trade_plans.position_id`. `trade_plans.position_id` references `positions.id` (`data_model.md`, which already flags this), so the join compares a trade id with a position id. On production at 2026-12-22 the §2.4 query returns 0, while joining `trade_history.position_id = trade_plans.position_id` returns 5 (26 closed trades; 13 plans, 6 with `position_id`). Every SI-02 gate reading since 2026-07 has used the wrong join. The gate is not met under either (threshold 20).

**Scope**
- §2.4: replace the definition and query with the `trade_history.position_id = trade_plans.position_id` join (or the two-hop join through `positions`), with a changelog row
- Check whether `BLG-FEAT-30`'s attribution, `metrics_definitions.md` and any backend count use the same wrong join, and list them
- Tell the Roadmap Rebalance Engine to replace the query in `current_roadmap.md` §5 (this rebalance records both readings)

**Acceptance Criteria**
- §2.4 carries the corrected join and a changelog row; a read-only production run of the corrected query is recorded with its date in the executing cycle's QA evidence log
- Every other place using `th.id = tp.position_id` is listed with its outcome (fixed or filed)

---

### BLG-FE-364 — Show the ticker's rank and momentum against the top-5 cut-off on the Month-End Exit card
**Priority:** P3 (Low)
**Type:** Feature (Data model + Frontend) — user-facing
**Owner:** Base44 Frontend Prompt Owner; Data Model & Domain Schema Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — consolidates IDEA-base44-frontend-20261222-01, IDEA-data-model-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** M (~1.5–2 days)
**Provisional-Target:** TBD

**Problem**
§8.4 requires the user to confirm a month-end exit, but the Month-End Exit card (`src/components/signals/SignalCard.js`) says only that the ticker left the ranking. `signals` rows hold `rank` only for signalled tickers; the rest of each run's ranking is discarded, so "ranked 7th, 2 points below the 5th" cannot be shown or audited. `BLG-FE-360` adds an Exit action to the same card; this adds the evidence.

**Scope**
- Persist rank and 252-day momentum for every universe ticker per completed momentum run (one narrow table keyed by run), retention matching `momentum_signal_runs`
- Month-End Exit card: "Now ranked N of M — momentum X% vs Y% for 5th", from the run that generated the signal

**Acceptance Criteria**
- A completed run stores one row per universe ticker with rank and momentum (pytest, real-Postgres phase)
- The card shows the rank line for a month-end exit signal (Playwright)

---

### BLG-FE-365 — Explain the month-end rebalance and the profit-aware stop on Help
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, from the PR #2506 review): resolved in-sprint on EPIC-01. Also covers "Outside ranking" and Open R. SC-HW-02 and SC-HW-07 cover the page; `help.md` v0.5 matches it.**
**Priority:** P3 (Low)
**Type:** Frontend / Content — user-facing
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-frontend-specs-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD

**Problem**
`src/pages/Help.js` ("The daily routine", "Core terms") explains the daily stop check but not the once-a-month §8.4 rebalance, and does not say that a profitable position's stop tightens and never goes below entry (§7.2 breakeven floor). The two least frequent and most surprising behaviours are unexplained where the user learns the routine.

**Scope**
- Add a "Last trading day of the month" step to The daily routine
- Add core terms for the month-end rebalance and the profit-aware stop

**Acceptance Criteria**
- Help shows the new step and both terms; wording-only, so code review of the JSX may stand in for staging sign-off (CLAUDE.md FI-P3-02)

---

### BLG-FE-366 — Say on the tax-year report that HMRC's share-matching rules are not applied
**Priority:** P2 (Medium)
**Type:** Frontend / Financial records
**Owner:** Financial Reporting & Records Owner; Head of UX & Design
**Source:** ST-18 (BLG-QA-294), EPIC-02, cycle `2026-12-22__release-v9.21` — Product Owner ruling — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
The tax-year report adds up each trade's own profit. UK capital gains rules match a sale first with shares bought the same day, then within the next 30 days, then with the pooled cost, so the taxable gain can differ. The 2026/27 report has four tickers sold and bought back within 30 days (DELL, MU, STX and INTC). The report tells the user to verify the figures and take advice, but does not say these rules are left out.

**Scope**
- State on the Tax Year page, the PDF and the CSV that each trade's own profit is shown and that the same-day, 30-day and pooling rules are not applied, and that this does not matter for shares held in an ISA
- Update `reports_endpoints.md` and the page spec with the wording

**Acceptance Criteria**
- The page, the PDF and the CSV each carry the statement, with tests
- The specs hold the same wording

---

### BLG-FE-367 — Show readable signal statuses on the Research page
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** v9.22

**Problem**
The Momentum Signal badge on a ticker's Research page shows raw codes such as `exit_rebalance`. `SignalBadge` in `src/pages/Research.js` knows only `active`, `watch` and `no_signal`, but signals are stored as `new`, `entered`, `already_held`, `dismissed`, `watchlisted`, `allocation_insufficient` and `exit_rebalance`. The page also shows the latest signal without its date, so an old month-end exit recommendation looks current.

**Scope**
- Use one shared list of signal status labels for the Signals cards and the Research page
- Show the signal's date beside its status on Research
- Update `research_view.md`, which lists only Active, Watch and others

**Acceptance Criteria**
- Every stored signal status shows the same label on Research as on Signals (`exit_rebalance` reads "Month-End Exit"), with a unit test over all of them
- A browser test shows the label and the signal date on Research
- `research_view.md` lists the statuses, labels and date

---

### BLG-FE-368 — Show the sector on the position card
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report and Product Owner ruling, in session; ST-12 AC 2 assumed the Positions page showed it — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
`GET /positions` returns `sector` and `industry` for each holding, but the Positions page has never shown either. The user has to open Research to see a holding's sector, although the sector concentration limit applies to open positions.

**Scope**
- Design decision on where the sector sits on the position card and in the table view
- Show `sector`, and decide what an unknown sector shows
- Update `positions.md`

**Acceptance Criteria**
- A held position with a known sector shows it on the Positions page, with a browser test
- A null sector shows the agreed text or nothing, never "null"
- `positions.md` describes the field

---

### BLG-FE-369 — Fill in sector and industry when a ticker is added
**Priority:** P3 (Low)
**Type:** Frontend / Backend
**Owner:** Head of UX & Design; Backend Engineering Patterns Owner
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
The Add Ticker form on Ticker Universe asks the user to type the sector and industry. Left blank, they are stored as null. The Risk Dashboard's sector tiles read the sector stored with the ticker, so a blank one makes them less useful. The server can already look both up (`backend/services/sector_service.py`).

**Scope**
- Look up sector and industry for the entered ticker and market, and fill the form's fields
- Let the user change them, and never overwrite what they typed
- Say so plainly when no classification is found, and still allow the ticker to be added
- Update `ticker_universe.md` and the API contract

**Acceptance Criteria**
- Entering a known US ticker and a known UK ticker fills both fields, with browser tests
- A value the user typed is kept when the lookup answers later
- A failed lookup does not block adding the ticker

---

### BLG-FE-370 — Put Ticker Universe back in the sidebar
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** v9.22

**Problem**
Ticker Universe moved under Settings in v9.18 (`navigation.md` v2.5, BLG-FE-323) and has no sidebar entry. The user could not find the page to add a ticker: the only way in is a link in the Preferences card on Settings.

**Scope**
- Design decision, reversing that part of v2.5: which sidebar group it belongs to and what happens to the Settings link
- Add the entry and update `navigation.md` and `ticker_universe.md`

**Acceptance Criteria**
- Ticker Universe opens from the sidebar in one click, and its entry is highlighted on that page, with a browser test
- `navigation.md` records the change and why

---

### BLG-FE-371 — Stop Settings rebuilding its cards on every change
**✅ COMPLETE — 2026-12-29 (hotfix PR #2504, merge `10799941e`, 2026-12-23): both acceptance criteria are met. Typing: `tests/e2e/settings-typing-keeps-focus.spec.js`. Appearance: the light and dark Settings baselines of 2026-11-24 still match (Playwright run 52542996597 on `main`). QA sign-off and Product Owner acceptance, including the "Enter a number." wording, given by the user in session on 2026-12-29, after the merge.**
**Priority:** P2 (Medium)
**Type:** Frontend / Bug
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report and Product Owner ruling, in session: fix now, outside the sprint plan — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** v9.21

**Problem**
`SectionCard` is defined inside the `Settings` component (`src/pages/Settings.js`), so React treats it as a new component on every render and rebuilds every card. The cards replay their entrance animation on each change, and a text field loses focus after each character typed. No value is lost.

**Scope**
- Define `SectionCard` once, outside the component
- Add a browser test that types several characters in one field

**Acceptance Criteria**
- Typing several characters into a Settings field keeps the cursor in it, and the field is not rebuilt, with a browser test
- The cards look the same as before

---

### BLG-FE-372 — Show the next earnings date on the position card
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** v9.22

**Problem**
The position card mentions earnings only when the date could not be fetched ("Earnings: unknown") or a US report is due by the next trading session (GAP RISK). For any other known date it shows nothing, so the user cannot tell "no report soon" from missing data. The table view already shows the days to the next report in the expanded row.

**Scope**
- Design decision on wording and placement, for example "Earnings: 4 Feb (43d)", taken together with BLG-FE-368 (sector on the same card)
- Show the next earnings date and days remaining, for US and UK holdings
- Decide what the card shows when the lookup worked but no date is known
- Update `positions.md`

**Acceptance Criteria**
- A holding with a known earnings date shows the date and days remaining on its card, with a browser test
- "Earnings: unknown" and the GAP RISK badge keep their current meaning, with tests for each state
- `positions.md` describes every earnings state on the card

---

### BLG-FE-373 — Name Cloudflare, not GitHub Pages, in the Help page's list of outside services
**✅ COMPLETE — 2026-12-23 (`2026-12-22__release-v9.21`, found by ST-26's review): resolved in-sprint on EPIC-03, commit `941cce993`. SC-HW-08 covers the page; `help.md` v0.4 matches it.**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Cybersecurity & Trust Lead
**Source:** ST-26 Director of Quality review (agent-mediated), EPIC-03, `2026-12-22__release-v9.21` — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** v9.22

**Problem**
Since 2026-12-21 the app is served by a Cloudflare Worker behind Cloudflare Access, and every API request passes through it. The Help page (`src/pages/Help.js`, `help.md`) still says GitHub Pages serves the app and receives "Nothing of yours". The list leaves out Cloudflare, which handles the owner's sign-in and carries all of the app's data in transit.

**Scope**
- Replace the GitHub Pages row with a Cloudflare row that says what it receives (the sign-in and every request the app makes) and when
- Update `help.md` in the same change

**Acceptance Criteria**
- The Help page lists Cloudflare with what it receives, and no longer says GitHub Pages serves the app, with a browser test
- `help.md` matches the page

---

### BLG-AI-47 — Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, ST-31, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`).**
**Priority:** P3 (Low)
**Type:** AI / Governance
**Owner:** AI Compliance & Governance Officer
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-ai-compliance-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
13 open items (`BLG-AI-32`/`33`/`34`/`36`–`41`/`43`–`46`) each patch one phrasing gap in the regex-based §13.2 checks. `BLG-AI-43` rebuilds the check on a sentence and clause model, which would cover most of the others by construction, but each is still filed, estimated and counted in the ready pool separately.

**Scope**
- For each open BLG-AI check item, rule: subsumed by `BLG-AI-43` (becomes one of its acceptance tests), or independent
- Record the ruling on each item and on `BLG-AI-43`

**Acceptance Criteria**
- Each listed item carries a dated ruling; subsumed items name the `BLG-AI-43` test that covers them and are closed when it ships

---

### BLG-AI-48 — Journal summary check: pass sentences that say not to change a stop
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, unplanned, DEL-20261223-11, EPIC-04, PR #2507, merge `4d5adbd0`): shipped with a stated limit (`qa_evidence_EPIC-04.md`): only the simplest negated sentences pass; one with another change word beside it is still withheld. The rest is BLG-AI-43.**
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Sprint execution `2026-12-22__release-v9.21`, EPIC-04, ST-39 shared sentence set — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
The journal summary check withholds sentences that negate or decline a change ("Your stop should not be moved."), which the briefing, chat, debrief and monthly narrative checks pass. The exemption was ruled for the briefing and chat only (`ESC-EXEC-20261120-01`).

**Scope**
- Rule on sharing the exemption (ruled 2026-12-23, `DEL-20261223-11`)
- Use the shared check in `journal_summary_language_failures()`

**Acceptance Criteria**
- Negated and declined sentences pass; advice beside a negation still fails, in tests
- The pinned corpus and every existing journal test keep their results

**Fixed in EPIC-04 (2026-12-23), at the user's direction ("Fix all three"); closes when the EPIC-04 PR merges.**

---

### BLG-AI-49 — Debrief: tell the model where a manual exit stood against the recorded stop
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, unplanned, DEL-20261223-11, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`). First live run is under BLG-AI-44.**
**Priority:** P3 (Low)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Sprint execution `2026-12-22__release-v9.21`, EPIC-04, ST-43 production output review (output 7) — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
A stored v1.1 production debrief says a manual exit came "before the trailing stop at exit […] could be triggered", but the price was already below that stop. The prompt states the stop's position for stop exits only.

**Scope**
- Pass a computed line for exits that are not stop exits: above the recorded stop, or at or below it
- Tell the prompt never to say such an exit came before the stop could be triggered

**Acceptance Criteria**
- Prompt and figure tests cover above, at, below, a partial exit and no recorded stop
- The change ships in prompt v1.4

**Fixed in EPIC-04 (2026-12-23), at the user's direction ("Fix all three"); closes when the EPIC-04 PR merges.**

---

### BLG-SPEC-250 — Name the provider in the earnings and sector responses
**Priority:** P3 (Low)
**Type:** Spec / API contract
**Owner:** API Contracts & Documentation Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-api-contracts-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
`BLG-OPS-238` will add a second source for earnings dates and sectors. `earnings_endpoints.md` 0.4.2 has `data_status` but no field naming the provider, so after the fallback ships nobody can tell from a response, a log or a test which provider the §4.2.3 earnings check used.

**Scope**
- Add `source` to GET /earnings/{ticker} and the sector payload; contract and `openapi.yaml` in the same commit; best seated with `BLG-OPS-238`

**Acceptance Criteria**
- Both responses carry `source`, documented in the contract and `openapi.yaml`, with tests for each provider path

---

### BLG-SPEC-251 — Replace the SI-02 gate query in the roadmap with the corrected join
**Priority:** P2 (Medium)
**Type:** Spec Debt (correctness)
**Owner:** Product Owner
**Source:** ST-67 (EPIC-07, v9.21, `BLG-SPEC-249`); filed with the user's approval — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`current_roadmap.md` §5's SI-02 gate condition (1) still counts linked trade plans with `th.id = tp.position_id`. That compares a trade id with a position id, so it always returns 0. ST-67 corrected the canonical query in `docs/specs/metrics/si02_drift_score.md` §2.4, but Sprint Execution may not edit the roadmap. The gate is not met either way: the corrected count was 5 on production on 2026-12-29, against a threshold of 20.

**Scope**
- Replace the query in the SI-02 gate text with the one in `si02_drift_score.md` §2.4, or point to it
- Mark readings taken with the old query as wrong-join readings; do not rewrite them
- Remove the "Known deviation — roadmap gate query" note from `docs/specs/data_model.md`, or mark it resolved

**Acceptance Criteria**
- No live gate text in `current_roadmap.md` tells the reader to join on `th.id = tp.position_id`
- The next SI-02 reading uses the corrected query

---

### BLG-SPEC-252 — Bring openapi.yaml response schemas up to what the API returns
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Source:** ST-54/EPIC-06 (`2026-12-22__release-v9.21`), first full run of the mock-vs-OpenAPI check, CI run 52528111441 — 2026-12-29
**Effort:** M (~1–2 days)
**Provisional-Target:** v9.22

**Problem**
50 of the mismatches found by `scripts/check_e2e_mock_schemas.py` look like gaps in `docs/reference/openapi.yaml`, not in the mocks. The `Signal` schema lacks the sizing fields the API returns (`allocation_gbp`, `atr_value`, `initial_stop`, `rank`, `suggested_shares`) and the `watchlisted` status. `GET /positions` and `GET /signals` return a bare array while the schema documents an envelope. Several fields that can be null are not marked nullable, and the trade plan, research, notification and benchmark trade schemas miss fields or give the wrong type. The entries are listed in `tests/e2e/fixtures/mock-schema-known-mismatches.json`.

**Scope**
- For each entry tagged with this ID, compare with the backend code and the API contract, then correct `openapi.yaml` and, if needed, the contract
- Where the backend does not return the field, move the entry to `BLG-QA-297` and correct the mock

**Acceptance Criteria**
- No entry in `mock-schema-known-mismatches.json` carries this ID
- The mock check and the OpenAPI drift check pass in CI
- `openapi.yaml`'s version is bumped

---

### BLG-GOV-439 — Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-79, EPIC-08) shipped AC 1, first part. Still open: the first Release Planning run after it.*
**Priority:** P2 (Medium)
**Type:** Governance / Prompt change
**Owner:** Head of Specs Team; PMO Lead; FinOps & Resource Architect
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 7.3 mandatory review — Product Owner and Head of Specs Team decision option (b) (DL-092); consolidates IDEA-finops-20261222-01 and IDEA-challenger-20261222-01 (the six-release archive rule was considered and not adopted) — 2026-12-22
**Effort:** S (~0.5–1d)
**Provisional-Target:** v9.21

**Problem**
STEP 7.3's ready-pool gap grew four releases running (v9.17–v9.20: 62.75 → 101.05 days against a 28-day band), and 122 open items still carried Provisional-Target v9.20 after it shipped. Every ungated P3 counts as ready whether or not a release will pick it, so the pool reading no longer measures a queue.

**Scope**
- `release_planning_prompt.md` §1.4c and `backlog_management_prompt.md`: within P3, a `P3-next` tag capped at ~2 releases of capacity (counted in the ready pool) and `P3-parked` (reported separately); how items move between them at `groom backlog`
- `ready_pool_history.md`: a column or note for the P3-parked days from the first release that uses the split
- CLAUDE.md §6 checklist for each prompt changed

**Acceptance Criteria**
- Both prompts define the split and its cap; the first Release Planning run after it records ready-pool days with P3-parked excluded and reported

---

### BLG-GOV-440 — Review whether the 40% Skill-Silo ceiling still discriminates
**Priority:** P3 (Low)
**Type:** Governance / Metric review
**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-challenger-20261222-02 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
The pooled Skill-Silo reading has been above 40% at all 6 recorded rebalances (99.0% → 55.6%), so the ≥2 U-item clause fires every time, while the reading improves on its own. A clause that always fires no longer tells the Product Owner anything.

**Scope**
- Review the 40% ceiling for this solo-developer governed system, and whether the sustained-failure clause should key on direction (worsening) rather than level; record the ruling

**Acceptance Criteria**
- A dated ruling (keep, recalibrate, or key on direction) is recorded in `roadmap_prompt_appendix.md` Part B §STEP 7.1, with any prompt change made under CLAUDE.md §6

---

### BLG-OPS-243 — Probe daily that production refuses a request without the access token
**Priority:** P2 (Medium)
**Type:** Operations / Security monitoring
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-cybersecurity-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD
**Gate criteria:** `BLG-SEC-48` switched on and its live checks recorded.

**Problem**
Once `BLG-SEC-48` is on, portfolio data is private only while the Cloudflare Access layer and the Worker's edge secret hold. `BLG-OPS-234` records a deploy that refused everything; the opposite failure, an open API after a config change, would be silent, because `health-check-alert.yml` only checks that `/health` answers.

**Scope**
- A scheduled workflow calls the production site and one data endpoint with no token and alerts if either returns data instead of a refusal

**Acceptance Criteria**
- The probe runs daily, and a run against a deliberately open test route (or a recorded dry run) shows it alerts

---

### BLG-GOV-441 — Read §7.2's role-share ceiling from the split-credit tally
**Priority:** P3 (Low)
**Type:** Governance / Prompt change
**Owner:** Director of HR; PMO Lead
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-director-of-hr-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD

**Problem**
§7.2's raw tally treats each compound owner string as its own bucket, so one role's work spread over several compound strings never nears 40% (top raw share v9.18–v9.20: 12.5%), while split-credit shows Head of Engineering at 24.6% in v9.18. The advisory cannot fire on the concentration it exists to catch.

**Scope**
- `roadmap_prompt.md` §7.2: the 40% ceiling reads the split-credit share; raw tally stays as context (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- §7.2 names split-credit as the ceiling's reading, and the next rebalance records it

---

### BLG-QA-293 — Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-80, EPIC-08) shipped AC 1, first part. Still open: the next cycle's `sprint_backlog.md` table and `verification_report.md` query results.*
**Priority:** P2 (Medium)
**Type:** QA / Process
**Owner:** Director of Quality; QA Lead
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — consolidates IDEA-director-of-quality-20261222-01, IDEA-qa-lead-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5–1d)
**Provisional-Target:** TBD

**Problem**
Yahoo refused production's token from 2026-12-02, so production showed no earnings dates, sectors or gap-risk warnings for 20 days; v9.19's Delivery Verification (2026-12-17) did not notice, and v9.20 closed "met in code, partly met in production". Production-only ACs are found at closure rather than planned, and verification checks staging and code, not what production shows.

**Scope**
- Sprint Planning: a "production-only ACs" table in `sprint_backlog.md` (AC, read-only check, owner, when)
- Delivery Verification: a fixed set of read-only production queries through the Supabase MCP (e.g. latest earnings `data_status`, nightly job timestamps, last stop recalculation), each shown to the user before it runs, results in `verification_report.md`
- CLAUDE.md §6 checklist for each prompt changed

**Acceptance Criteria**
- Both prompts carry the step; the next cycle's `sprint_backlog.md` has the table and its `verification_report.md` the query results

---

### BLG-QA-294 — Check the tax-year report against current data before the 5 April 2027 year end
**Priority:** P2 (Medium)
**Type:** QA / Financial records
**Owner:** Financial Reporting & Records Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-financial-reporting-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5–1d)
**Provisional-Target:** v9.22 (must complete by 2027-03-01)

**Problem**
The 2026/27 UK tax year closes on 2027-04-05. Since the report was last checked end to end, the app gained stock-split handling (`BLG-FE-329` pending for the report), US FX effect columns (`BLG-FE-340`) and the Rebalance Exit reason. None has been run through the tax-year report.

**Scope**
- Run the tax-year report read-only on staging and production data, reconcile its totals to Trade History, file defects at P2

**Acceptance Criteria**
- The reconciliation and any defects are recorded, dated before 2027-03-01, in the executing cycle's QA evidence log

---

### BLG-GOV-442 — Say whether one U-item counts toward both mandatory pull-forwards
**Priority:** P3 (Low)
**Type:** Governance / Prompt change
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-head-of-specs-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD

**Problem**
This rebalance triggered both STEP 2.4's sustained-Advisory clause (≥1 U-item) and STEP 7.1's sustained-failure clause (≥2). Neither says whether one item satisfies both; this run read them as overlapping (the larger count governs), but Release Planning must interpret it each time.

**Scope**
- `roadmap_prompt.md` STEP 2.4 and 7.1, and Release Planning's scope check: the requirements overlap and the larger count governs (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- Both prompts state the overlap rule

---

### BLG-OPS-244 — Alert within one trading day when a data provider feature has no successful call
**Priority:** P2 (Medium)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-infra-ops-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5–1d)
**Provisional-Target:** TBD

**Problem**
Yahoo's token refusal started 2026-12-02 and was found 2026-12-22. The weekly failure-volume threshold (170) never fired because the back-off held failures to 85 a week. A feature that fails every call at low volume is invisible to a volume rule. `BLG-OPS-241` restores the volume baseline; it does not cover this.

**Scope**
- A zero-success rule over `api_call_log`: if a provider feature records failures and no success for one trading day, alert through the existing channel

**Acceptance Criteria**
- A replay of 2026-12-02–03 `api_call_log` rows (or a fixture of them) makes the rule alert; a normal day does not

---

### BLG-SEC-52 — Encrypt the database backups and keep portfolio data out of workflow logs
**✅ COMPLETE — 2026-12-29 (PR #2508, merge `aa2fcc3d1`): closed by the owner's decision in session. Checked that day: no unencrypted `db-backup-*` artifact remains; of 1,187 runs since 2026-09-24 in 13 workflows, the portfolio-printing logs are gone, and the 368 surviving backup and stop-health logs hold no tickers or database rows; the workflow privacy tests pass. The surviving backtest, CSV export and staging smoke-test logs were not opened. No record was found of a restore with the owner's private key (backup runbook §3.7) or of the decision on rotating secrets held in the database; the owner was told this before closing the item.**
**Priority:** P1 (High)
**Type:** Security / Data Protection
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** Code review during EPIC-03 (`2026-12-22__release-v9.21`), PR #2505 — 2026-12-23
**Effort:** S (half a day)
**Provisional-Target:** v9.22

**Problem**
`production-db-backup.yml` uploads an unencrypted dump of the whole production database as a GitHub Actions artifact, kept 90 days. `daily-snapshot.yml` prints the full responses of `/positions/analyze` and `/portfolio/snapshot` (tickers, shares, prices, cash, total value) into its run log. While the repository was public, anyone signed in to GitHub could read both. The owner made it private on 2026-12-23, which closed that access. The repository's visibility is now the only thing protecting this data.

**Scope**
- Encrypt the dump before upload (public key in the repository, private key held by the owner); the restore dry-run keeps working
- Discard or summarise response bodies in `daily-snapshot.yml`, and check every other workflow that calls the API or a database; `nightly-stop-update.yml` and `staging-nightly-jobs.yml` print tickers
- With the owner's approval, delete the unencrypted artifacts once an encrypted backup has restored, and the old run logs
- Decide whether secrets held in the database, including Supabase's own schemas, need rotating because of past exposure
- Correct the workflow's header comment, which says artifacts need repository access even on a public repository

**Acceptance Criteria**
- The newest backup artifact is unreadable without the owner's private key, and a restore from it has succeeded
- A test fails if a workflow prints the body of a portfolio, position or signal response
- No unencrypted production dump and no log holding portfolio values remains on GitHub
- `access_control_runbook.md` states that the repository must not be made public before this ships

---

### BLG-SEC-53 — Scan every commit of a pull request for secrets, not only the first 30
**Priority:** P2 (Medium)
**Type:** Security / CI
**Owner:** Cybersecurity & Trust Lead
**Source:** Code review during EPIC-03 (`2026-12-22__release-v9.21`), PR #2505 — 2026-12-23
**Effort:** S (half a day)
**Provisional-Target:** v9.22

**Problem**
`secret-scanning.yml` uses gitleaks-action v2, which asks GitHub for the pull request's commits once and gets at most 30, oldest first. It scans up to the last one returned, so commits 31 onwards are not scanned and the check still passes. The scan on `main` after the merge uses `--no-merges --first-parent`, so it skips them too. PR #2360 had 34 commits. The local pre-commit hook and `scripts/pre_pr_secret_scan.sh` still scan commits made on a machine that has them.

**Scope**
- Run the pinned gitleaks over `origin/<base>..HEAD` in CI, as `scripts/pre_pr_secret_scan.sh` does
- Scan the history once for commits that were missed

**Acceptance Criteria**
- A test secret in commit 31 or later of a pull request fails the check
- The one-off scan's result is recorded, and any finding is dealt with

---

### BLG-OPS-245 — Keep the scheduled trading jobs running within the private repository's CI allowance
**Priority:** P1 (High)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Source:** The repository became private on 2026-12-23 (owner's decision, EPIC-03, `2026-12-22__release-v9.21`)
**Effort:** M (1–2 days)
**Provisional-Target:** v9.22

**Problem**
**Update 2026-12-29:** GitHub shows the repository as public again. The owner confirmed this was deliberate, because time had run out (read as the CI minutes allowance). The limits below apply only while it is private, so re-scope this item before starting it.

GitHub Actions minutes were free while the repository was public. A private repository on the free plan has a monthly allowance (2,000 minutes, per `staging_deploy_notes.md`). August 2026 used about 9,756 run-minutes (`ci_usage_reports/2026-08.md`). When the allowance runs out, GitHub stops every workflow, including the nightly stop update, the daily snapshot, the alerts and the only database backup. The free plan also has no branch protection on a private repository, so nothing now blocks a merge with failing or missing checks.

Artifact storage is limited too. On 2026-12-23 the repository held 2,475 unexpired artifacts, about 1,382 MB, of which the 89 database backups are 143 MB. If that is over the plan's storage allowance (about 500 MB on the free plan, to be confirmed on the billing page), uploads fail, and the database backup is an upload.

Two effects showed in PR #2505's first CI runs after the switch. Workflows that did not state `contents: read` could not check out the repository; that is fixed in the same PR (`tests/test_workflow_permissions.py`). Four visual-baseline tests also failed or needed a retry in one Playwright run (shard 8, run 51337380443), with the page captured before it had settled, and passed on the same commit in run 51337663194. In the next run SC-RAH-01 and SC-SS-08b failed on timing. GitHub gives private repositories runners with 2 CPUs instead of 4, and most E2E shards took about 4 to 6 minutes instead of 3. PR #2505 cuts `playwright.config.js` from 4 workers to 2 and makes both tests wait for the event itself. It also gives the visual baselines more time and hides the one-time "Press ⌘K" tip from them; their remaining problems are BLG-QA-296.

**Scope**
- Owner decision: a paid plan, a spending limit, a self-hosted runner, or less CI
- Read the real minutes and storage allowances and use from the billing page; shorten the retention of CI artifacts and, with the owner's approval, delete old ones, never `db-backup-*`; reduce duplicate push and pull-request runs first
- Protect the scheduled trading jobs from being starved by CI
- Review the 8-shard split, since each shard repeats about 70 seconds of set-up
- Restore branch protection on `main` (5 required checks and one approving review), or record the accepted alternative. **Done 2026-12-24:** the 5 checks are required again; no approving review, and administrators can bypass (the user's decision: the owner cannot approve pull requests opened from their own account)
- Correct the documents that say the repository is public and minutes are not billed

**Acceptance Criteria**
- Forecast monthly minutes and artifact storage fit the chosen allowance, with the calculation recorded
- An alert fires before either allowance runs out
- `main` again refuses a merge with a failing required check, or the accepted risk is recorded
- `scheduled_workflows_inventory.md`, `arc2_compute_cost_review.md` and the CI usage report script describe a private repository

---

### BLG-OPS-246 — Check the month-end row and the "Added by the app:" line on live data
**Priority:** P3 (Low)
**Type:** Operations / Live verification
**Owner:** Product Owner
**Source:** Agent-mediated PR #2506 review (EPIC-01, cycle `2026-12-22__release-v9.21`, ST-01/ST-08), user-approved — 2026-12-23
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
ST-01's month-end row on the Dashboard and ST-08's "Added by the app:" line are covered by automated tests, but nobody has seen either with live data. The month-end row shows only in the last three trading days of a month, and only while a holding is outside the momentum ranking. In December 2026 that is 29 to 31 December. The check needs PR #2506 merged and deployed first.

**Scope**
- Between 29 and 31 December 2026, compare the Dashboard's month-end row with the "Outside ranking" markers on Positions
- If PR #2506 is not live by then, or no holding is outside the ranking, repeat in the last three trading days of the next month
- When an AI briefing or chat answer next carries an "Added by the app:" line, check that it is set apart from the AI's own text

**Acceptance Criteria**
- The month-end row's date and holding count match Positions on a day in the window, with the date checked recorded in the executing cycle's QA evidence log
- One live "Added by the app:" line is recorded there with its date. If none has appeared by 31 January 2027, that is recorded instead

---

### BLG-GOV-443 — Make Release Planning check how long ago the last scheduled rebalance ran
**Priority:** P3 (Low)
**Type:** Governance / Prompt change
**Owner:** PMO Lead
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-pmo-lead-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD

**Problem**
v9.19 and v9.20 were planned without the rebalance their closures asked for; it took a carry-forward age limit and `BLG-GOV-438` to get one. The rule lives in carry-forward rows that Release Planning can pass over.

**Scope**
- `release_planning_prompt.md` §-1.2: if no scheduled rebalance has run since the last two releases were planned, stop and ask the Product Owner for a dated reason to continue (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- §-1.2 carries the check, and it reads `last_scheduled_rebalance_utc`

---

### BLG-QA-295 — Share one set of position-state fixtures across the Positions and Dashboard tests
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-qa-testing-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~1d)
**Provisional-Target:** TBD

**Problem**
E2E specs build one-off fixtures, and staging's positions do not cover every state: in grace, profitable at the breakeven floor, below stop in grace, outside the momentum ranking. Each new Positions feature re-invents fixtures and misses states.

**Scope**
- One shared e2e fixture module with one position per state, and a staging seed script for the same set; move the Positions and Dashboard specs onto it

**Acceptance Criteria**
- The module exists and at least the Positions and Dashboard specs use it; CI passes

---

### BLG-QA-296 — Regenerate the out-of-date visual baselines and decide whether they block a merge
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Director of Quality
**Source:** CI failures on PR #2505, EPIC-03 (`2026-12-22__release-v9.21`) — 2026-12-23
**Effort:** S (half a day)
**Provisional-Target:** v9.22

**Problem**
`dashboard-home-dark` still shows the old product name "Position Manager" and the old "Docs" link, both replaced in v9.19. It passes because the difference is under the 2% tolerance, so a visible change of that size goes unnoticed, and the stale image leaves little room before an unrelated change fails. `playwright.config.js` also says these baselines are advisory only, but they run in the blocking shards: the project's own `testIgnore` replaces the top-level one.

**Scope**
- Regenerate every baseline on the CI runner, including those that currently pass within tolerance
- Decide whether the baselines block a merge or are advisory, and make the config and its comments match
- Decide whether 2% is the right tolerance

**Acceptance Criteria**
- Every baseline shows the current product name and navigation
- The baselines run either in the blocking shards or in the advisory job, as decided, and not in both

---

### BLG-QA-297 — Correct the Playwright mocks that do not match the API
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-54/EPIC-06 (`2026-12-22__release-v9.21`), first full run of the mock-vs-OpenAPI check, CI run 52528111441 — 2026-12-29
**Effort:** M (~1–2 days)
**Provisional-Target:** v9.22

**Problem**
The first full run of `scripts/check_e2e_mock_schemas.py` found 264 distinct mismatches between what the Playwright specs mock and `docs/reference/openapi.yaml`. 212 of them look like wrong mocks: responses without their `status`/`data` envelope (`GET /portfolio`, `GET /trades`, `GET /cash/summary`, `GET /market/status`, `GET /health/detailed`), one catch-all body answering several routes, invented fields (`avg_pnl_per_trade_gbp`, `gross_profit_gbp`), and error bodies in another shape than the documented `{status, message}`. They are listed in `tests/e2e/fixtures/mock-schema-known-mismatches.json`, which stops new ones but not these. A test on a wrong mock can pass while the page is broken, as BLG-FE-378 shows.

**Scope**
- Work through the entries tagged with this ID, correcting each mock and deleting its entry
- Error bodies: some routes really return FastAPI's `{detail}`. For those, correct `openapi.yaml` instead
- If a corrected mock makes a test fail, find out whether the page is wrong before changing the test

**Acceptance Criteria**
- No entry in `mock-schema-known-mismatches.json` carries this ID
- The mock check passes in CI
- Each page defect found on the way is fixed or filed

---

### BLG-QA-298 — Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), `docs/testing/test_health_report_2026-12-29.md` — 2026-12-29
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.22

**Problem**
17 tests skipped in Phase B of CI run 52528111757. Six (`test_gitleaks_uuid_allowlist.py`) run in the Secret Scan workflow instead. The other 11 run in no workflow, because the runner lacks what they need: gitleaks (3, `test_secrets_scanning_hook.py`), `age` and a scratch database (4, `test_workflow_private_data.py`) and full git history (4: two backtest parity tests in `test_strategy_engine_consolidation.py`, one each in `test_check_backlog_item_integrity.py` and `test_staging_smoke_test.py`). The parity, backlog integrity and hook tests pass locally (2026-12-29). A skip looks the same as a pass, so a break in any of them, or a Postgres test that starts skipping, would go unnoticed.

**Scope**
- Give Phase B full git history, gitleaks (`scripts/install_gitleaks.sh`), `age` and `BACKUP_TEST_DATABASE_URL`, or run these tests in a separate job
- The parity tests compare with the strategy engine as of v9.0: decide whether they stay once the engine's rules change
- Fail Phase B when a test skips that is not on a short list with reasons

**Acceptance Criteria**
- The 11 tests run and pass in CI, with the run ID recorded
- A seeded unexpected skip fails CI

---

### BLG-QA-299 — Stop the dark Positions table accessibility test failing on its first try
**Priority:** P3 (Low)
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), `docs/testing/test_health_report_2026-12-29.md` — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`wcag22-journeys.spec.js` "Daily review: Positions (table) (dark)" was the only flaky test in 14 finished CI runs. It failed and passed on retry in 2 of them (51571444064 and 51573105984). Both times, at 320 px, the "How this stop was set" pop-up covered the VOD.L "Show details" button during the Tab walk (WCAG 2.4.11). Either the pop-up closes late and the check runs too early, or it can stay open over the next focused control, which would be a page defect.

**Scope**
- Find out which of the two it is. If the pop-up can stay open once focus has moved on, fix the page; otherwise wait for it to close before the check

**Acceptance Criteria**
- 20 repeats of the test pass with no retry

---

### BLG-GOV-444 — Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06
**Priority:** P2 (Medium)
**Type:** Governance / Strategy boundary
**Owner:** Strategy Rules & System Intent Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-strategy-owner-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** M (~1.5–2 days)
**Provisional-Target:** v9.22 (must complete by 2027-02-06)

**Problem**
`strategy_rules.md` §13.5 (adopted 2026-08-06) requires each feature with a §13 clearance to be re-attested every six months. The first round is due 2027-02-06, the date the §13.3 weekend-gap deviation (`BLG-BE-136`) also expires. No backlog item schedules either.

**Scope**
- Re-attest each feature on the §13.5 roster against §13.1/§13.2 and record the outcome per feature
- Decide `BLG-BE-136`'s deviation (resolve, renew with a new date, or retire the trigger)

**Acceptance Criteria**
- A dated re-attestation record covers every roster feature, and `BLG-BE-136` carries a dated decision, both before 2027-02-06

---

### BLG-GOV-445 — Execution prompt: file a backlog item for an out-of-scope finding instead of a note addressed to another engine
**Priority:** P3 (Low)
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-12-22__scheduled` lessons learnt Friction Item 1 (deferred patch tracking item, BLG-GOV-393) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** v9.21

**Problem**
`docs/specs/data_model.md` (line ~1228) recorded that `current_roadmap.md`'s SI-02 gate query joins the wrong column, "flagged here for the Roadmap Rebalance Engine or Head of Specs Team to correct at the next roadmap touch". No routine reads spec notes for such flags and no backlog item tracked it, so several rebalances re-cited the wrong reading until `2026-12-22__scheduled` re-found it on production (`BLG-SPEC-249`).

**Scope**
- `execution_prompt.md` §7 (write scope): a finding that needs a change outside the engine's write scope is filed as a backlog item (`/backlog-add`), not left as a note addressed to another engine (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- §7 states the rule; a grep of `docs/specs/` for "flagged here for the" finds no other untracked hand-off, or each one found is filed

---

### BLG-GOV-446 — Roadmap STEP 2.3: name the read-only Supabase MCP server as the production read path for the SI-02 gate
**Priority:** P3 (Low)
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-12-22__scheduled` lessons learnt Friction Item 2 (deferred patch tracking item, BLG-GOV-393) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** v9.21

**Problem**
`roadmap_prompt.md` STEP 2.3's credential fallback (v9.6) knows two cases: production API credentials, usually absent, and the staging `DATABASE_URL`, context only. Since 2026-12-14 a read-only Supabase MCP server can read production, but the prompt does not mention it, so a rebalance following the prompt alone falls back to citing a months-old reading. `2026-12-22__scheduled` used it only because the session knew of it.

**Scope**
- STEP 2.3: name the read-only Supabase MCP server as a production read path; each query is shown to the user before it runs; a successful read may update `**Last formally confirmed:**`; if the server is unavailable, the existing fallback applies (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- STEP 2.3 states the path and the show-before-run rule; the next rebalance's `run_manifest.md` records which path it used

---

### BLG-GOV-447 — Review the speed and value of every CI check at post-ship closure
**Priority:** P2 (Medium)
**Type:** Governance / Process Improvement
**Owner:** Head of Specs Team
**Source:** User question after EPIC-07 (v9.21): who reviews whether slow checks are valid and improves them; filed at the user's request — 2026-12-29
**Effort:** M (~1 day)
**Provisional-Target:** v9.22

**Problem**
No routine reviews how long the CI checks take or whether they are still worth running. `post_ship_closure.md` has no such step. `docs/ops/ci_pipeline_baseline.md` §8.2 sets limits (backend pytest: 300s, sustained across 3 consecutive runs), but §8.3 relies on someone measuring by hand. The backend suite averaged about 87s when §8.2 was written. On 2026-12-29, 9 of 10 successful `ci-tests.yml` pull-request runs took over 300s, and no item had been filed. The October 2026 runtime audit was a one-off, and the monthly usage reports count minutes without judging them.

**Scope**
- A read-only script that compares each workflow's recent run times with its limit and with the previous release
- A mandatory post-ship step that runs it and files a backlog item for each sustained overrun
- For each check, record what it caught this release, whether another check repeats it, and a decision: keep, change or remove. Removing or weakening a check needs the Director of Quality's agreement
- Give every pull-request workflow a limit in `ci_pipeline_baseline.md` §8.2, which today covers only Playwright and pytest

**Acceptance Criteria**
- The closure record of the next release after this ships holds the timing table and a decision for each check
- A test shows a sustained overrun is reported, and a single slow run is not
- If timings cannot be read, the step says so and does not report a pass

---

### BLG-GOV-448 — Settle leftover GitHub issues at release close, and report a failed issue close
**Priority:** P3 (Low)
**Type:** Governance / Process Improvement
**Owner:** Head of Specs Team
**Source:** User question about open issues #1277 (v8.4) and #2446, #2447, #2449, #2451 (v9.21 EPIC-04); filed at the user's request — 2026-12-29
**Effort:** S (<0.5 day)
**Provisional-Target:** v9.22

**Problem**
Issue #1277 (v8.4 ST-14) stayed open for almost five months after its story merged. `governance_sync.yml` ran twice with the story marked done, reported success both times, and did not close it. The logs have expired, so the cause is not proven; the likeliest is that the title search the workflow then used returned nothing, which it treated as already closed.

The workflow now uses the issue number saved in `execution_state.json`, but two gaps remain. If `gh issue close` fails, the step prints a message and still succeeds. And nothing looks for issues still open when a release closes. Stories returned to the backlog are never closed by the workflow, so four EPIC-04 issues also stayed open until the user noticed.

**Scope**
- `governance_sync.yml`: fail the run when closing an issue fails and the issue is still open; an issue that is already closed is not a failure
- `post_ship_closure.md`: list the issues still open with the release's label and settle each one: completed for a finished story; not planned, with a comment naming the backlog item, for a returned one
- Look once for open issues from earlier releases

**Acceptance Criteria**
- A test shows that a failed close fails the run, and that an already-closed issue does not
- The next closure record lists the release's open issues and what was done with each, or says there were none
- If the issue list cannot be read, the step says so and does not report a pass

---

### BLG-BE-251 — Run the month-end exit check for the right day when the job starts late
**Priority:** P1 (High)
**Type:** Backend / Strategy Correctness
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Source:** ST-22 / EPIC-02, sprint execution `2026-12-22__release-v9.21`; priority and hotfix route set by the Product Owner (the user, in session) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
The §8.4 month-end check used the clock date when the job ran. `rebalance-exit.yml` is scheduled for 22:45 UTC, but GitHub usually starts it after midnight. The 2026-11-30 run (46634516731) started at 11:14 UTC on 2026-12-01, did nothing and reported success; the momentum run it reads was also stamped 2026-12-01. The 2026-10-30 run (41157312272) started on 2026-10-31 and failed with a 503. The next month-end is 2026-12-31.

**Scope**
- Evaluate the month-end the job was scheduled for, not the clock date, and accept a momentum run that also started late
- Catch up a missed month-end, and evaluate each month-end once
- Keep alerting while a month-end has no completed check

**Acceptance Criteria**
- pytest: a 30 November check started at 11:14 UTC on 1 December evaluates 30 November
- pytest: a second run creates no duplicate and does not restore a dismissed signal
- pytest: a month-end with no completed momentum run returns 503 on each run inside the catch-up window
- Production: the 2026-12-31 month-end is evaluated, by a run on or after that date (post-merge)

---

### BLG-BE-252 — Count the entry day as grace in the daily briefing context
**✅ COMPLETE — 2026-12-24 (`2026-12-22__release-v9.21`, unplanned, DEL-20261223-11, EPIC-04, PR #2507, merge `4d5adbd0`): every acceptance criterion is met (`qa_evidence_EPIC-04.md`).**
**Priority:** P2 (Medium)
**Type:** Backend / Correctness
**Owner:** Backend Engineering Patterns Owner
**Source:** Sprint execution `2026-12-22__release-v9.21`, EPIC-04, ST-40 — 2026-12-23
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
`generate_daily_briefing()` treated grace as days 1–9. On the entry day a price at or below the stop was sent to the model as "STOP BREACH" with no grace note, which can produce an EXIT recommendation that `strategy_rules.md` §6.2 forbids (days 0–9 are grace).

**Scope**
- Use `holding_days < GRACE_PERIOD_DAYS`

**Acceptance Criteria**
- Tests cover days 0, 9 and 10

**Fixed in EPIC-04 (2026-12-23), at the user's direction ("Fix all three"); closes when the EPIC-04 PR merges.**

---

### BLG-OPS-247 — Delete AI output samples after 90 days in the daily clean-up
**Priority:** P3 (Low)
**Type:** Operations / Data Retention
**Owner:** Infrastructure & Operations Owner; AI Compliance & Governance Officer
**Source:** Found on 2026-12-24 while enabling AI output sampling in production for BLG-GOV-399 (ST-43, EPIC-04, `2026-12-22__release-v9.21`); filed at the user's direction — 2026-12-24
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`claude_api_log_hygiene_policy.md` §2.4 allows `ai_output_boundary_samples` to store full AI output text only because the rows are kept for 90 days. `purge_ai_output_boundary_samples_older_than_90_days()` exists and is tested, but nothing calls it (`data_model.md` says it is not yet wired to a scheduled job). This had no effect while sampling was off. Sampling was enabled in production on 2026-12-24, so rows start to pass the limit from 2027-03-24, and the text can include positions and prices.

**Scope**
- Call the purge from the daily audit-log clean-up in `backend/routers/cost_monitoring.py`, which `daily-snapshot.yml` already runs
- Add the count of rows still past the limit, so that a failed purge is reported as it is for the other three tables
- Update the endpoint's contract, `openapi.yaml`, the retention policy and `data_model.md`

**Acceptance Criteria**
- A test shows the daily clean-up deletes samples older than 90 days and keeps newer ones
- A purge that deletes nothing while old rows remain appears in `possible_silent_failure`, in a test
- The contract, `openapi.yaml`, the retention policy and `data_model.md` describe the scheduled purge
- It is live in production before 2027-03-24

---

### BLG-OPS-248 — Make the backend coverage report faster: reuse the base figure and cancel superseded runs
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner
**Source:** User question during EPIC-07 PR review (v9.21), filed at the user's request — 2026-12-29
**Effort:** S (<0.5 day)
**Provisional-Target:** v9.22

**Problem**
`.github/workflows/backend-coverage-report.yml` runs the full backend suite twice in sequence on every push to a PR: once on the PR head, once on the base branch, only to show the change in coverage. On 2026-12-29 two runs took about 10 and 13 minutes, of which the base run was 4.5 and 6 minutes. The workflow has no concurrency group, so a new push does not cancel the previous report and several can run at once. The report is advisory and never blocks a merge.

**Scope**
- Measure coverage when `main` changes, store the result by commit, and have PR runs reuse it; if none is stored, post the head-only report, as today when the base run fails
- Add a concurrency group per PR that cancels a superseded run

**Acceptance Criteria**
- A PR run executes the suite once and its comment still shows the change against the base branch
- A second push to the same PR cancels the report still running for the first
- With no stored base figure, the report still posts, with the head total only

---

### BLG-OPS-249 — Skip the Lighthouse check on pull requests that cannot change the app
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; Director of Quality (agreement)
**Source:** User question after EPIC-07 (v9.21), filed at the user's request — 2026-12-29
**Effort:** S (<0.5 day)
**Provisional-Target:** v9.22

**Problem**
`.github/workflows/lighthouse-ci.yml` runs on every pull request to `main`, for about 4 to 5 minutes, even when nothing in the frontend changed (PR #2515, for example). About 3 minutes is the measurement: 4 pages on 2 profiles, 3 loads each. Running on every PR was a deliberate choice (v9.18 ST-06, AC 2), because a list of frontend files could miss one and skip a check that was needed.

**Scope**
- Director of Quality agrees to the skip rule, which changes ST-06's AC 2
- Skip only when every changed file is on a list known not to affect the app (such as `docs/`, `claude/` and `backend/`); run in every other case, and when the change cannot be determined
- Update `docs/specs/frontend/performance_budget.md` §4
- Keep 3 loads per page, and do not run the two profiles at once on one machine: both would make the results less reliable

**Acceptance Criteria**
- A PR that changes only listed paths skips the measurement; one that also changes any unlisted file runs it
- The Director of Quality's agreement is recorded with its date

---

### BLG-OPS-250 — Run the full backend test suite in parallel jobs, once per pull-request push
**Priority:** P2 (Medium)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** User question after EPIC-07 (v9.21), filed at the user's request — 2026-12-29
**Effort:** M (~1 day)
**Provisional-Target:** v9.22

**Problem**
Pytest Phase B (`ci-tests.yml`) runs about 6,000 tests one at a time against a real Postgres database. The test step took 379s in run 52512491410, over the 300s limit in `ci_pipeline_baseline.md` §8.2. The time is spread widely: the slowest file takes about 20s, so tuning single tests gives little. The coverage report runs the full suite twice more on each pull-request push (BLG-OPS-248).

Phase B is also not a required check on `main`, so a pull request can merge while the full suite fails.

**Scope**
- Trial a split into 3 parallel jobs, each with its own database, and fix any test that depends on order (`test_service_coverage.py` is documented as having to run last)
- Keep one final job under the current check name that passes only if every part passes, and still reports success when the suite is skipped for a docs-only change
- Collect coverage in the same run, together with BLG-OPS-248; figures may shift slightly because this run uses a real database
- Make the Phase B result a required check on `main`
- Take account of ST-63 and ST-64 (EPIC-06, v9.21), which shorten the retry tests and print the slowest tests

**Acceptance Criteria**
- The parts together run the same tests as the single job did, shown by comparing the collected test lists
- Phase B's wall-clock time is under 300s across 3 consecutive runs, with the before and after figures recorded
- A deliberate failure in any one part fails the final check and blocks the merge
- A docs-only pull request can still merge

---

### BLG-AI-50 — §13.2 check: catch advice given directly to the reader
**✅ COMPLETE — 2026-12-24 (hotfix PR #2510, merge `2bd78e51`): every acceptance criterion is met. QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `e3db74d1b`.**
**Priority:** P2 (Medium)
**Type:** AI Compliance / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Found while reviewing the first production samples (BLG-GOV-399, EPIC-04, `2026-12-22__release-v9.21`); wording approved by the AI Compliance & Governance Officer (the user, in session) — 2026-12-24
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
The check every AI feature uses to withhold advice on stops, sizing and setups matched "Consider lowering your stop." but not "You should lower your stop.", "You should reduce your position size." or "Lower your stop to $340.". The gap is older than EPIC-04. No reviewed production output contains such wording, and the prompts forbid it, but it would have been shown.

**Scope**
- Fail advice given directly to the reader, and first-person recommendations of a change
- Ignore bold marks when checking
- Keep refusals, denials and rule-based exits passing

**Acceptance Criteria**
- The sentences above, and their variants in `tests/fixtures/ai_output_sentences.json`, fail every §13.2 check
- The refusals and rule-based exits in the same set pass the briefing and chat check
- `tests/test_trading_change_corpus.py` passes unchanged

---

### BLG-FE-374 — Show the AI's bold marks as bold text
**✅ COMPLETE — 2026-12-24 (hotfix PR #2510, merge `2bd78e51`): every acceptance criterion is met. QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `e3db74d1b`.**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report — 2026-12-24
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
The AI marks key words in chat answers as `**word**`. The app showed the asterisks. Line breaks in an answer were also lost.

**Scope**
- Show `**word**` as bold in the Ask the AI widget and the AI Daily Briefing card; keep line breaks in chat answers

**Acceptance Criteria**
- `**word**` shows as bold, with no asterisks, in the widget, the briefing and the briefing's chat answer (Playwright SC-AC-08, SC-AB-07)
- The user's own question is shown as typed, and an unpaired mark stays visible

---

### BLG-BE-253 — GET /health always reports the AI journal as unavailable
**Priority:** P3 (Low)
**Type:** Backend / Correctness
**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Source:** Seen on production after the EPIC-04 merge (`2026-12-22__release-v9.21`); filed at the user's direction — 2026-12-24
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`GET /health` returns `ai_journal: {"status": "unavailable"}` on production although AI features work. `get_ai_journal_health()` reads query results by position (`row[0]`), but `get_db()` returns dictionary rows, so the first read raises `KeyError` and the function's catch-all returns "unavailable". The existing test passes because its mock returns tuples. The usage rate, error rate and latency are therefore never reported, and a real failure would look the same.

**Scope**
- Read the columns by name (give the aggregates aliases), including the latency query
- Log the exception that leads to "unavailable"
- Make the tests use dictionary rows, as the database returns

**Acceptance Criteria**
- With dictionary rows and recent activity, a test shows all three metrics
- With no activity, or a failed query, the result is still "unavailable", and the failed query is logged
- After deployment, production `GET /health` shows the metrics when there was AI activity in the last 7 days

---

### BLG-AI-51 — Chat: always say when a position's stop has been breached
**Priority:** P3 (Low)
**Type:** AI / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** User's chat test on production after PR #2510; filed at the user's direction — 2026-12-24
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
Asked the same question twice about a position whose price was below its stop, the chat said so once and left it out once. The daily briefing's data marks each breached stop ("STOP BREACH", with the grace period taken into account), but the chat's data gives only the price and the stop, so the model has to notice the breach itself. An answer that states the stop without the breach can mislead.

The chat also works out the gap between price and stop itself, and gets the percentage slightly wrong: in two answers on 2026-12-24 it gave 17.4% and 17.7% where the true figure, as a share of the stop, was 17.2%.

**Scope**
- Give the chat the same code-computed breach and grace line as the briefing, from one shared function
- Give the chat the gap between price and stop as computed figures (amount and % of the stop), and tell it not to work out its own
- Tell the chat to state a breach whenever it mentions that position; decide whether to add a code-written note when an answer leaves it out
- Bump `CHAT_PROMPT_VERSION`; update `ai_endpoints.md`

**Acceptance Criteria**
- Tests: the chat's data marks a breach after grace, a breach in grace (days 0 to 9) as not enforced, and no breach
- The briefing and the chat describe the same position the same way, in a test
- The computed gap is in the chat's data, in a test, and the instruction not to calculate one is in its prompt
- After deployment, the same question asked three times about a breached position mentions the breach each time, or the app's note does

---

### BLG-FE-375 — Show the AI's italic marks as italic text
**✅ COMPLETE — 2026-12-24 (hotfix PR #2511, merge `623df111`): every acceptance criterion is met. QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `4b099f58d`.**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report after PR #2510 — 2026-12-24
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
BLG-FE-374 shows `**word**` as bold, but the AI also writes `*word*` for italic, and those asterisks still showed. The §13.2 check ignored bold marks but not italic ones, so `*lower* your stop` could pass it.

**Scope**
- Show `*word*` as italic wherever `**word**` shows as bold
- Ignore italic marks in the §13.2 check

**Acceptance Criteria**
- `*word*` shows as italic with no asterisks (Playwright SC-AC-08); list stars, "2*3*4" and unpaired stars stay as written (unit tests)
- "You should *lower* your *stop*." fails every §13.2 check

---

### BLG-BE-254 — Wrap long tags in the tax-year PDF
**Priority:** P3 (Low)
**Type:** Backend / Reports
**Owner:** Backend Engineering Lead
**Source:** Post-merge check of BLG-TECH-27 (ST-50, EPIC-05, cycle `2026-12-22__release-v9.21`); draft approved by the user — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`build_tax_year_pdf` draws a trade's tags on one line in a 21 mm column. "breakout, momentum" needs 23.3 mm, so in the staging PDF of 2026-12-27 it overlaps the CCY column and crosses the table's edge. More or longer tags would overlap further. The reportlab upgrade did not cause it: 4.2.5 draws the same.

**Scope**
- Wrap the tags inside their cell in `build_tax_year_pdf` (`backend/services/reports_service.py`)
- Add a test with several tags to `tests/test_tax_year_pdf.py`

**Acceptance Criteria**
- A trade with three tags stays inside the Tags column, checked by a test
- Rows with one tag or none look the same as now

---

### BLG-BE-255 — Keep stored P&L in step with the price in the nightly job
**Priority:** P2 (Medium) (raised from P3 on 2026-12-29 by the user: the wrong figure shows in both the chat and the briefing)
**Type:** Backend / Data correctness
**Owner:** Backend Engineering Lead
**Source:** Post-merge check of BLG-TECH-25 (ST-48, EPIC-05, cycle `2026-12-22__release-v9.21`); draft approved by the user — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
`run_nightly_trailing_stop_update` (`backend/services/position_service.py`) writes `current_price` without `pnl` or `pnl_pct`. The daily briefing reads the stored `pnl_pct` and the chat the stored `pnl`, so either can give a P&L that doesn't match the price beside it. On staging on 2026-12-29 the briefing gave the seeded +2.8% and +3.8% where the entry and current prices give about +24.5% and +95%. In production the weekday 16:00 UTC job (`GET /positions/analyze`) refreshes the P&L, so from the code the gap should be a few hours; production data was not checked.

A second check on staging the same day: the chat called BARC.L the biggest position by P&L at +£96, and the briefing gave +3.8%. The Positions page showed 1,200 shares, entry £2.10 and price £4.11, which is about +£2,412 (+96%) before fees. The chat ranks positions on the stored figure too, so it can name the wrong one.

**Scope**
- Write `pnl` and `pnl_pct` whenever the nightly job writes a price, including during the grace period, using the same calculation as the Positions page

**Acceptance Criteria**
- Tests show the stored P&L matches the stored price after the nightly job, for UK and US positions, during and after grace
- On staging, after a nightly run, the briefing's P&L matches the Positions page at the same price
- On staging, after a nightly run, the chat's P&L and its choice of biggest position by P&L match the Positions page at the same price

---

### BLG-FE-376 — Show the AI's bold, italic and heading marks properly in the journal summary
**✅ COMPLETE — 2026-12-29 (hotfix PR #2513, merge `f10d5a0a`): every acceptance criterion is met. QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `f85e212a1`.**
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report during the BLG-TECH-25 post-merge check — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.21

**Problem**
BLG-FE-374 and BLG-FE-375 covered the chat and the daily briefing only. The AI Journal Summary still shows `**word**` with its asterisks, and a `# Title` line shows its `#` wherever AI text appears. Found while fixing it: a heading mark also hides advice from the advice check ("# Widen your stop" passed in the chat, briefing and journal summary), and so do bold marks in the journal summary's second scan ("You **should** exit").

**Scope**
- Use the chat's text display (`AiText`) in the journal summary, and show a heading line as bold without its marks
- Ignore heading marks in the §13.2 trading-change check, and all marks in the journal summary's prescriptive scan
- Update the page specs and `ai_endpoints.md`
- *(Added 2026-12-29 from the PR #2513 review, at the user's direction)* Use one shared mark-stripping function in every §13.2 language check, so the debrief, the monthly summary and the audit script read marked text the same way; cover quote marks, backticks and `_italic_` too
- *(Added 2026-12-29, same review)* Use `AiText` for the debrief's focus area and the monthly summary

**Acceptance Criteria**
- Bold, italic and heading marks show as formatting in the journal summary, with paragraphs kept (Playwright SC-TH-AI-05)
- A `#` that isn't a heading, such as "ranked #1", stays as written (unit test)
- "# Widen your stop" fails every §13.2 check, and "You **should** exit early next time." fails the journal summary's (shared sentence set)
- That sentence also fails the debrief's, monthly summary's and audit script's checks, and "> Widen your stop" and "`Widen` your stop" fail every §13.2 check (shared sentence set)
- Bold and italic marks show as formatting in the debrief's focus area and the monthly summary (Playwright SC-DBF-11a, SC-MPN-12)

---

### BLG-FE-377 — Show the Screener's skeleton rows while results load
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), found when VS-09, which had skipped itself in every CI run read, was made to run — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`screener_results.md` §10 says the Screener shows the column headers and 8 skeleton rows while `GET /screener/results` loads. It shows a centred spinner instead. `Screener.js` passes `loading={loading}` to `DataState`, which returns its spinner and does not render its children, so the `SkeletonRow` branch inside the table is never reached. The two tests meant to cover this did not catch it: VS-09 skipped itself when it saw no skeleton, and SC-SCR-09 only checks that results appear in the end.

**Scope**
- Show the header row and skeleton rows while loading, or, if the spinner is preferred, correct §10 and delete `SkeletonRow`
- Make SC-SCR-09 check the loading state while the response is held back

**Acceptance Criteria**
- With the results response held back, the Screener shows what §10 says
- VS-09 passes without its `test.fail` line
- SC-SCR-09 fails if the loading state is not shown

---

### BLG-FE-378 — Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** ST-54/EPIC-06 (`2026-12-22__release-v9.21`), first full run of the mock-vs-OpenAPI check, CI run 52528111441 — 2026-12-29
**Effort:** S (~0.5 day)
**Provisional-Target:** v9.22

**Problem**
The Risk Dashboard's Prospective Heat Calculator never shows a projected heat. `ProspectiveHeatPanel.js` reads `projected_heat_percent`, but `GET /portfolio/prospective-heat` returns `prospective_heat_percent` (`portfolio_endpoints.md`, `calculate_prospective_heat()`), so the panel shows "—" with no level and no change. It has been this way since the panel was added in March 2026. The panel's tests passed because their mock used the page's wrong field names.

Two more faults sit behind it. The panel never sends `market`, and the API then assumes UK, so a US ticker's dollar prices would be read as pounds and its risk overstated by the exchange rate. And when the API answers `valid: false`, its `error` text is not shown.

**Scope**
- `ProspectiveHeatPanel.js`: read `prospective_heat_percent` and `incremental_heat_percent`, send `market`, and show the `error` text when `valid` is false
- `tests/e2e/risk-dashboard.spec.js`: mock the documented response; add a US case
- Check the panel's other callers of the same API (`POST /portfolio/size` heat impact) for the same field names

**Acceptance Criteria**
- With the documented response, the panel shows the projected heat, its level and the change
- A US ticker's request carries `market=US`; a Playwright test asserts it
- A `valid: false` answer shows its reason
- The `GET /portfolio/prospective-heat` entries are gone from `mock-schema-known-mismatches.json`

---

### BLG-FE-379 — Tell the user when a watchlist entry could not be removed after its position is opened
**Priority:** P3 (Low)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Head of UX & Design
**Source:** PR #2516 review, EPIC-06 (`2026-12-22__release-v9.21`, ST-57) — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
After a position is opened from the watchlist, `TradeEntry.js` sends `DELETE /watchlist/{id}` and ignores the answer. If the server refuses or cannot be reached, the entry stays on the watchlist and nothing says so. This hid a real fault until v9.21: the request had no API key.

**Scope**
- Check the response and, on failure, say that the position was added but the watchlist entry was not removed. The Head of UX & Design settles the wording

**Acceptance Criteria**
- When the delete fails, the message shows and the app still goes to Positions (Playwright)

---

### BLG-AI-52 — Stop the monthly summary describing a finished tax year as "to date"
**Priority:** P3 (Low)
**Type:** AI / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Post-merge check of BLG-TECH-25 (ST-48, EPIC-05, cycle `2026-12-22__release-v9.21`); draft approved by the user — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
On staging on 2026-12-29 the monthly P&L summary for 2025/26, which ended on 5 April 2026, said "to date". The prompt in `backend/services/monthly_pnl_narrative_service.py` covers only a year in progress, and no check catches the mistake. Separately, a summary saved during a tax year can still say "so far" after the year ends, because the saved text is reused while the figures stay the same.

**Scope**
- Tell the AI how to describe a finished year
- Reject "to date" or "so far" for a finished year
- Stop reusing in-progress text once the year ends

**Acceptance Criteria**
- Tests: "to date" and "so far" fail for a finished year and pass for the current one
- Test: a summary saved during the year isn't shown after 5 April

---

### BLG-BE-256 — Make "Improve with AI" always return a readable plan
**✅ COMPLETE — 2026-12-29 (hotfix PR #2514, merge `ee1a8098`): QA sign-off and Product Owner acceptance given by the user in session before the merge; all 45 checks passed on the head, `5f81e82c`. Both staging criteria then passed; the user accepted the prices draft with a wording note (BLG-AI-53).**
**Priority:** P2 (Medium)
**Type:** Backend / AI
**Owner:** Backend Engineering Patterns Owner; AI Compliance & Governance Officer
**Source:** Post-merge check of BLG-TECH-25 (ST-48, EPIC-05, cycle `2026-12-22__release-v9.21`); draft approved by the user — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.21

**Problem**
On staging on 2026-12-29, "Improve with AI" with a ticker and setup type but no prices failed with "Claude returned non-JSON response"; with prices it worked. `generate_full_plan` (`backend/services/gemini_service.py`) relies on the prompt alone to get JSON, so any extra text makes it fail, and a failed reply is neither logged nor costed. With no signal data the AI also states a market regime and price levels it wasn't given. The page never sends a regime, yet the AI's invented one replaces the app's own regime when the plan is saved.

**Scope**
- Have the API enforce the JSON format
- Tell the AI to say when a price, the regime or the signal isn't known, never to invent one, and not to call the entry price support or resistance unless the data says so
- Keep the app's own regime when none was sent to the AI
- Log why a reply couldn't be read, without its text, and record its cost
- Send the AI the right currency for UK plans and the right name for the 50-day average
- *(Added 2026-12-29 from the PR #2514 review, at the user's direction)* Send the right ATR multiple for US plans, send no risk figure when the stop isn't below the entry, and treat a reply with every section blank as unreadable

**Acceptance Criteria**
- Tests: the request carries the format, and an unreadable, blank or cut-off reply is logged and its cost recorded
- Tests: a 5×ATR stop on a US signal is described as 5×ATR, and a stop at or above the entry sends no risk figure
- On staging, `AAPL` with and without prices fills the form, with no invented prices
- On staging, a plan without a signal claims no regime, resistance or momentum

---

### BLG-AI-53 — Stop "Improve with AI" describing the planned entry as a breakout level
**Priority:** P3 (Low)
**Type:** AI / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Staging check of BLG-BE-256 (PR #2514); draft approved by the user — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
On staging on 2026-12-29, a Breakout plan for `AAPL` with entry $250 and stop $235 and no signal data said the entry was planned "with the expectation that this level initiates the breakout move". The trader gave a planned price, not a breakout level. Prompt v3.1 already forbids this, and no check on the reply catches it. The same draft said the thesis fails "if price closes below" the stop, a closing-price rule the trader didn't give.

**Scope**
- Give the prompt clear examples of what not to say about the entry and stop
- Check the reply for wording that calls the entry a breakout, support or resistance level, or adds a closing-price rule to the stop, and decide what the form does when it finds any
- Update `ai_thesis_generation.md`

**Acceptance Criteria**
- Tests: both sentences above fail the check, and "Entry is planned at $250.0" and "Exit at the $235.0 stop" pass
- 10 real AI drafts for Breakout plans with prices and no signal, run on staging, contain neither problem; the results are in the QA evidence log of the cycle that does the work

---

### BLG-AI-54 — Give AI trade-plan generation its own §13 review and decide whether it needs an output check
**Priority:** P3 (Low)
**Type:** AI / Strategy boundary
**Owner:** Strategy Rules & System Intent Owner; AI Compliance & Governance Officer
**Source:** First §13.5 re-attestation (ST-81, EPIC-08, cycle `2026-12-22__release-v9.21`), ruling `DEL-20261229-04` — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
`POST /trade-plans/generate-plan` is on the `strategy_rules.md` §13.5 roster, but its only §13 record is a compliance note in `ai_thesis_generation.md`. The other AI text features each have a review record and a check that blocks wording suggesting changes to stops, sizing or setups. This one has neither.

**Scope**
- Review the feature against §13.1 to §13.3 and record the outcome and any conditions in `docs/product/decisions/`
- Decide whether its reply needs the same wording check as the other AI features; if so, file or build it (related: `BLG-AI-53`)
- Point the §13.5 roster row at the new record

**Acceptance Criteria**
- A dated review record exists with a determination and an explicit yes or no on the output check
- The §13.5 roster row cites it

---

### BLG-BE-257 — Find and fix the slow data loading on staging and the live app
**Priority:** P2 (Medium)
**Type:** Backend / Performance
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Source:** User report during the BLG-TECH-29 staging check; draft approved by the user — 2026-12-29
**Effort:** M (~1–2d)
**Provisional-Target:** v9.22

**Problem**
Pages with data load slowly. On staging on 2026-12-29, with the backend awake, the main pages took 4.5s to over 18s to finish loading. Single reads are slow on their own (`GET /positions` 6.0s, `GET /portfolio` 4.2s). `GET /health` took about 2.4s, against a p50 of 233ms on 2026-04-16 (`api_performance_baseline.md` §10); production took about 0.5s. The cause is not confirmed. `get_db()` opens a new connection per call, and `GET /positions` fetches live prices one position at a time.

A clue from the user's endpoint test the same day (`POST /test/endpoints`, staging, 10:44 to 10:48 UTC): reads that skip the database took 0.03s to 0.06s, and many simple database reads took almost exactly 1.1s or 2.2s. That fits each new connection costing about 1.1s on staging, which is still to be confirmed.

**Scope**
- Time each step of the slowest reads (connecting, queries, live prices) on staging and production, and find what changed since April
- Check that staging still uses the Supabase connection pooler
- Fix the largest cause; consider sharing one connection per request and fetching prices in parallel
- Leave out the free plan's sleep after 15 idle minutes, which was accepted on 2026-12-22

**Acceptance Criteria**
- The cause is recorded in `api_performance_baseline.md`, with timings for each step on staging and production
- On staging, awake, the p50 of 7 samples is under 1s for `GET /health` and under 2s for `GET /positions` and `GET /portfolio`
- On staging, awake, Dashboard, Positions and Performance finish loading within 5s in 3 loads out of 3

---

### BLG-SEC-54 — Stop two workflows running a pull request's title as part of a command
**Priority:** P3 (Low)
**Type:** Security / CI
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Source:** PR #2514's failed `verify_governance` check; draft approved by the user — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`quality_gate.yml` (lines 16, 17 and 27) and `sprint_close_reminder.yml` (lines 29 and 30) paste the pull request's title, and in the second its branch name, straight into a shell script. A crafted title could run commands in the check, and the repo is public. An ordinary title with double quotes also breaks the check, as on PR #2514.

**Scope**
- Pass the title and branch name in through `env:` and read them as quoted variables
- Add a check that fails when a workflow's `run:` block uses this kind of text directly

**Acceptance Criteria**
- No workflow `run:` block contains a pull request title, body or branch name expression, and the new check proves it
- Test: titles containing double quotes, `$(...)` and backticks are read as plain text, and valid ones pass the title check

---

### BLG-SEC-55 — Correct the Alpaca key names in the rotation steps and settle the rotation interval
**Priority:** P2 (Medium)
**Type:** Security / Documentation
**Owner:** Cybersecurity & Trust Lead
**Source:** ST-69 (EPIC-07, v9.21) code review; filed with the user's approval — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`docs/ops/alpaca_key_rotation_policy.md` and `docs/specs/api_contracts/alpaca_integration_contract.md` tell the operator to set `ALPACA_API_KEY` and `ALPACA_API_SECRET`. The backend reads `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY`. Someone following the steps would update variables nothing reads, then revoke the key in use, and market data and news would stop. The documents also disagree on the interval: 90 days (`alpaca_key_rotation_policy.md`, `external_api_credential_inventory.md`) or 12 months (`api_key_rotation_policy.md`, `api_key_security_register.md`, `api_key_rotation_and_audit_schedule.md`).

**Scope**
- Use the real variable names in both documents
- Cybersecurity & Trust Lead decides the interval; every document listed above states it

**Acceptance Criteria**
- A grep of `docs/ops`, `docs/security` and `docs/specs/api_contracts` for `ALPACA_API_KEY` or `ALPACA_API_SECRET` finds no instruction to set them
- All five documents give the same rotation interval, with the decision dated

---

### BLG-BE-258 — Make the System Status endpoint test safe to run and its result meaningful
**Priority:** P2 (Medium)
**Type:** Backend / QA tooling
**Owner:** Head of Engineering; Director of Quality
**Source:** User's staging run of `POST /test/endpoints` — 2026-12-29; draft approved by the user — 2026-12-29
**Effort:** M (~1–2d)
**Provisional-Target:** v9.22

**Problem**
The System Status endpoint test makes real changes wherever it runs, and nothing limits it on the live app. In two staging runs on 2026-12-29 it removed AAPL from the ticker list and couldn't add it back. It also sent a real digest and ran the nightly stop update. Each run adds an "AAPL above $1" price alert, and only the test trade plan is cleaned up afterwards.

The result is also misleading: 29 of 133 checks failed, but 26 were correct refusals of made-up IDs, empty lists or duplicates. That hid a real bug: `DELETE /watchlist/{id}` returns a 500 with database error text when the ID isn't valid.

**Scope**
- Mark each check as read-only or as making changes, and run only the read-only ones on the live app
- On staging, use a dedicated test ticker, undo every row the test adds or removes, and don't send the digest
- Give each check its expected status codes, so a correct refusal passes and an unexpected answer fails
- Return 404 for an invalid watchlist ID, and check other endpoints that take an ID for the same fault
- Update `health_endpoints.md`, `watchlist_endpoints.md` and the System Status page and spec

**Acceptance Criteria**
- Test: with the environment set to production, no check that makes changes is called
- Test: after a run, the watchlist, price alerts, saved filters, trade plans and ticker list are as they were before, and no digest is sent
- Test: `DELETE /watchlist/test-entry-id` returns 404 with no database text
- On staging, two runs in a row report no failures while the app is healthy, and the System Status page shows skipped checks separately

---

### BLG-BE-259 — Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it
**Priority:** P3 (Low)
**Type:** Backend / Frontend
**Owner:** Head of Engineering
**Source:** User's staging check and request; draft approved by the user — 2026-12-29
**Effort:** M (~1–2d)
**Provisional-Target:** v9.22

**Problem**
Sector and industry must be typed by hand when adding a ticker, though the app can already look them up. Leaving them blank on an existing ticker clears its saved values. Also, when Yahoo refuses the server, a valid ticker is reported as "not found or not tradeable", so a switched-off ticker can't be reactivated, and the Reactivate button shows no error.

**Scope**
- When sector or industry is blank, keep the saved value, or look it up with `get_sector_and_industry` if there is none; a typed value always wins
- Use one set of sector names, and correct existing rows that differ
- Skip the Yahoo check for tickers already in the list; for new ones, fall back to Yahoo's search
- Give "Yahoo is unavailable" its own message and status code, and show errors when Reactivate fails
- Update the API contract, `openapi.yaml` and page spec

**Acceptance Criteria**
- Test: adding a US and a UK ticker with both fields blank saves the sector and industry Yahoo returns
- Test: typed values are kept, and blank fields never clear saved ones
- Test: if no sector is found, the ticker is still added with the fields empty
- Test: two banks, one from the starter list and one looked up, get the same sector name
- Test: a switched-off ticker can be reactivated while Yahoo is refusing requests, and a refusal is never reported as "not found"
- Playwright: a failed Reactivate shows an error message

---

### BLG-BE-260 — Send the monthly P&L summary through the fail-safe sampling wrapper
**Priority:** P3 (Low)
**Type:** Backend / Reliability
**Owner:** Head of Engineering
**Source:** ST-71 (EPIC-07, v9.21) code review; filed with the user's approval — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.22

**Problem**
`monthly_pnl_narrative_service.py` imports and calls `maybe_sample_output()` directly, after the paid model call and before the summary is stored. If that import failed, the request would fail and the summary would be lost. The other five AI features use `backend/utils/ai_sampling.py::sample_ai_output()`, which logs such a failure and carries on (`BLG-BE-151`, v9.11).

**Scope**
- Call `sample_ai_output()` instead
- Add the feature to `tests/test_ai_sampling_failsafe.py`
- Remove the exception from `ai_endpoints.md` §AI Output Boundary-Language Sampling Hook

**Acceptance Criteria**
- A test shows a failing sampling import leaves the monthly summary returned and stored

---

### BLG-BE-261 — Stop a failed index download from counting as a valid momentum ranking
**Priority:** P2 (Medium)
**Type:** Backend / Strategy Correctness
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Source:** Found while checking BLG-BE-251 in production, cycle `2026-12-22__release-v9.21`; filing and P2 priority approved by the user — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.22

**Problem**
When SPY or FTSE data can't be downloaded, `generate_momentum_signals` (`backend/services/signal_service.py`) treats that market's regime as unknown and leaves its stocks out of the ranking, which is right for entry signals (`strategy_rules.md` §4.2.1). It then saves the shortened or empty ranking as a completed run. The month-end check (§8.4) reads "not in the ranking" as a reason to exit, so a download failure could recommend exiting holdings that still qualify. Exits need the user's confirmation. No case has been seen: SPY closed below its 200-day average on 11 to 22 December 2026, which explains the empty rankings then.

**Scope**
- Record with each momentum run which markets' regimes were measured, or record no completed run for a market whose regime is unknown
- Have the month-end check treat a market with an unknown regime as having no ranking: no §8.4 signals for it, the failure is alerted, and later runs in the catch-up window try again
- Keep a measured risk-off market as it is today: an empty ranking is valid
- Update `signal_endpoints.md` and `data_model.md` (DS-39)

**Acceptance Criteria**
- pytest: SPY data unavailable at month-end creates no exit signal for US holdings, and the job reports the failure
- pytest: FTSE data unavailable and SPY available evaluates US holdings and leaves UK holdings for a later run
- pytest: a measured risk-off market with an empty ranking behaves as before

---

