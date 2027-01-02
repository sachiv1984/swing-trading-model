# Product Backlog — Momentum Trading Assistant

<!-- last-spec-debt-deep-review: 2026-12-29__release-v9.22 -->

**Owner:** Product Owner
**Status:** Active
**Class:** Planning Document (Class 4)
**Last Updated:** 2027-01-02 (session — ruling and staging result added to BLG-AI-53); prior — 2027-01-02 (session, user-approved — plan draft check gaps added to BLG-AI-62); prior — 2027-01-01 (session — ruling added to BLG-AI-53); prior history retained — see prior entries in version control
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
**Priority:** P2 (Medium) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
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
**Provisional-Target:** v9.24 (set 2027-01-01 from v10.0 by the user: ship as a dedicated release before the 2027-02-16 accept-risk review; `docs/security/npm_audit_rescan_triage_2027-01-01.md` §6)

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

## 3. Frontend & UX Backlog

---

### BLG-FE-43 — SI-05 Weekly Digest frontend component spec
**Priority:** P2 (Medium) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
> ⚠️ **Priority escalation (2026-07-27):** Raised P2→P1 during a session backlog review as the highest-priority Frontend/UX item. Note this item is a component spec (pre-work), not a shippable feature — its own gate criteria (SI-05 sprint planning imminent) still govern entry.
**Type:** Frontend / Spec
**Owner:** Frontend Specifications & UX Documentation Owner; Frontend Engineer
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Engineer; Head of UX & Design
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**Type:** Frontend / Spec
**Owner:** Frontend Specifications & UX Documentation Owner; Frontend Engineer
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**Type:** Frontend / Spec
**Owner:** Frontend Specifications & UX Documentation Owner; Frontend Engineer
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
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
**Owner:** Head of UX & Design; Frontend Engineer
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**Type:** Frontend / Analytics Display
**Owner:** Metrics Definitions & Analytics Owner; Frontend Engineer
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**Type:** Frontend / Notification Display
**Owner:** Frontend Engineer; Frontend Specifications & UX Documentation Owner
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
**Type:** Frontend / Dashboard
**Owner:** Frontend Engineer; Head of UX & Design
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
**Priority:** P3 (Low) — set 2026-12-31 from P1, Product Owner decision of 2026-12-30 (`BLG-GOV-428`)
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
**Owner:** Director of Quality; QA & Testing Owner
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
**Owner:** QA & Testing Owner; Director of Quality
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
**Owner:** Head of Specs Team; QA & Testing Owner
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
**Owner:** Director of Quality; QA & Testing Owner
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
**Owner:** Frontend Engineer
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
**Owner:** Frontend Engineer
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
**Owner:** QA & Testing Owner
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

### BLG-GOV-382 — Run the 2027-01-03 AI feature usage review
**Priority:** P3 (Low)
**Type:** Governance Process — AI Feature Review Cadence
**Owner:** Metrics Definitions & Analytics Owner; Product Owner
**Source:** ST-28 (BLG-GOV-366), EPIC-04, cycle `2026-10-08__release-v9.11` — new gated tracking item; `BLG-FEAT-60` is not edited — 2026-10-08
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23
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

### BLG-GOV-403 — Wire the spec debt aging report into Release Planning §1.1 or `groom backlog`
**✅ COMPLETE — 2026-12-31 (banner approved by the user): AC 1 shipped at v9.22 (ST-113, EPIC-08). AC 2 is met by Release Planning `2026-12-31__release-v9.23`, whose `run_manifest.md` §Advisory checks records "Spec debt aged 2+ cycles: 10".**
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-113, EPIC-08) shipped AC 1. Still open: AC 2, the next Release Planning run.*
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team
**Source:** Sprint Execution `2026-10-29__release-v9.14`, EPIC-07 / ST-54 (`BLG-GOV-191` scope split: "wiring it into a governance prompt is filed separately") — 2026-11-02
**Effort:** XS (~0.25 day)
*Remainder estimate 2026-12-31: ~0.05d (AC 2 only: first use at the next Release Planning), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-FE-268 — Fix or remove the sidebar footer's dead "Docs" link
**Priority:** P4 (Very Low)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-03__release-v9.15` (`design_gate.md` § Observations for filing), filed at Sprint Planning, user-authorised — 2026-11-03
**Effort:** XS (<1h plus test)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
The sidebar footer's "Docs" link in `src/Layout.js` (next to the version label v9.15 ST-14 changes) has `href="#"` and goes nowhere. A link that does nothing looks broken.

**Scope**
- Point the link at the real documentation, or remove it
- Record the decision in `navigation.md` §Sidebar Footer and Height

**Acceptance Criteria**
- No `href="#"` remains on the sidebar footer link (or the link is gone), and a Playwright check asserts its target or absence
- `navigation.md` matches the shipped footer

---

### BLG-QA-247 — Stop check_data_model_drift.py reporting a prose "CREATE INDEX IF NOT EXISTS" as an index named IF
**Priority:** P4 (Low)
**Type:** QA / Test Automation
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Source:** Sprint Execution 2026-11-03__release-v9.15, EPIC-06/ST-35–ST-36 (read-only staging drift runs) — 2026-11-05
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-OPS-212 — Record DS-39 momentum_signal_runs Live Confirmation on staging and production
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-22, EPIC-02) shipped the production half. Still open: staging, where no momentum run has created the table yet.*
**Priority:** P3 (Low)
**Type:** Operations / Data Model
**Owner:** Data Model & Domain Schema Owner; Infrastructure & Operations Owner
**Source:** Sprint execution `2026-11-03__release-v9.15`, ST-30/ST-32 (EPIC-05) — 2026-11-05
**Effort:** XS (<1h)
*Remainder estimate 2026-12-29: ~0.15d (staging half only: record the DS-39 queries after the first staging momentum run creates the table), post-ship closure `2026-12-22__release-v9.21`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
DS-39 (`data_model.md` v2.68) adds `momentum_signal_runs`, the completion marker each momentum signal run writes and the month-end rebalance job reads. The table is created on first use after deploy, so its Live Confirmation cannot be recorded before the EPIC-05 merge and deploy.

**Scope**
- After the EPIC-05 deploy and the next weekday `daily-snapshot.yml` run, run DS-39's Verification queries on staging and production
- Record both outputs under DS-39's Sign-off

**Acceptance Criteria**
- DS-39 records, for staging and production: 6 columns, none nullable; `idx_momentum_signal_runs_portfolio_date` present; one row for a weekday after deploy whose `tickers_ranked` matches that day's signals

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

### BLG-BE-214 — Keep closed and abandoned trade plans terminal
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend Engineering
**Owner:** Head of Engineering
**Source:** `tests/test_lifecycle_transitions.py`, added in the post-v9.16 quality review with the Product Owner — 2026-11-12
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-FE-290 — Tidy three small inconsistencies in the Positions decision-first table
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-FE-292 — Fix four small gaps in the Positions decision-first code
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-FE-293 — Stop the Strategy Compliance panel clipping its table on narrow screens
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-BE-216 — Use stop_last_moved_date for the Strategy Compliance panel's Stop Age
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-BE-217 — Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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

### BLG-BE-222 — Rename the SI-05 digest links to the current page names
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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

### BLG-FE-304 — Make the themed card surface one shared class or component
**✅ COMPLETE — 2026-12-31 (found by Release Planning `2026-12-31__release-v9.23`, banner approved by the user): shipped by v9.19 ST-34 (EPIC-05, `f2c15b174`), which put the `app-card` token on the 22 cards and recorded it in `design_system.md` v1.37. AC 1: the grep returns 0 matches in `src/`. AC 2: the axe scans pass (Playwright 49509124887); the dark card changed on purpose from a gradient to solid slate-900 (Head of UX & Design ruling 2026-12-14), so "baselines unchanged" is replaced by that ruling.**
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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

### BLG-GOV-425 — Measure per-story ceremony and reserve sprint capacity for it
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-101, EPIC-08) shipped the measuring script and the reserve rule. Still open: AC 1 (v9.22 figure) and AC 2 (next `sprint_capacity.md`).*
**Priority:** P3 (Low)
**Type:** Governance / Capacity
**Owner:** Director of HR; FinOps & Resource Architect
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — consolidates IDEA-director-of-hr-20261118-01, IDEA-finops-20261118-01 (`IW-20261118-01`); `docs/governance/governance_overhead_audit_2026-11-02.md` finding 2 and question 1 — 2026-11-18
**Effort:** S (~0.5-1 day)
*Remainder estimate 2026-12-31: ~0.1d (AC 2 only: the next `sprint_capacity.md` names the reserve; AC 1 met by the v9.22 row in `velocity_metrics.md`), post-ship closure `2026-12-29__release-v9.22`.*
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
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-102, EPIC-08) shipped AC 1. Still open: AC 2, the first release after the change.*
**Priority:** P3 (Low)
**Type:** Governance / Process efficiency
**Owner:** PMO Lead; Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-pmo-lead-20261118-01 (`IW-20261118-01`; the Head of Specs Team's "generate them by script" topic merged in); `docs/governance/governance_overhead_audit_2026-11-02.md` question 2 — 2026-11-18
**Effort:** M (~1-2 days)
*Remainder estimate 2026-12-31: ~0.1d (AC 2 only: compare process-only commits per story for the next release with v9.21 (0.88)), post-ship closure `2026-12-29__release-v9.22`.*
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
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-103, EPIC-08) shipped AC 1. Still open: AC 2, the first full release after the change.*
**Priority:** P3 (Low)
**Type:** Governance / Process efficiency
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` STEP 4 — IDEA-head-of-specs-20261118-01 (`IW-20261118-01`); `docs/governance/governance_overhead_audit_2026-11-02.md` finding 3 and question 3 — 2026-11-18
**Effort:** S (~0.5-1 day)
*Remainder estimate 2026-12-31: ~0.1d (AC 2 only: read prompt bumps for the first full release after the change), post-ship closure `2026-12-29__release-v9.22`.*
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

### BLG-FEAT-104 — Let the owner download all their records in one file
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
**Type:** Frontend / Backend correctness of user-facing status
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Product Owner review — 2026-11-19
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend / Backend correctness of user-facing status
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Director of Quality review — 2026-11-19
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
`alert_evaluations.notification_sent` is set when delivery is queued (preference on), not when it succeeds, so with Telegram unconfigured Notification History shows "Notified: Yes" for an alert the Feed marks "Not sent: Telegram not configured". The design record (`alert-delivery-truth/decision_record.md` §3) describes the column as "whether a notification was created", which the code does not match either.

**Scope**
- Decide (Head of UX & Design, with the API contract owner) whether to relabel the column (e.g. "Telegram requested") or derive it from the linked notification's `delivery_status`
- Update `notifications.md` §Notification History and the decision record; contract and `openapi.yaml` if the response changes

**Acceptance Criteria**
- With Telegram unconfigured, History and the Feed no longer contradict each other for the same alert (Playwright)
- The spec's column definition matches what the backend writes

---

### BLG-GOV-429 — Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-82, EPIC-08) shipped AC 1. Still open: AC 2, the next rebalance.*
**Priority:** P3 (Low)
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-11-18__scheduled` lessons learnt Friction Item 1 (deferred patch tracking item, BLG-GOV-393) — 2026-11-18
**Effort:** XS (<1h)
*Remainder estimate 2026-12-29: ~0.1d (AC 2 only: `run_manifest.md` is the first file the next rebalance writes), post-ship closure `2026-12-22__release-v9.21`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** XS (<1h, plus label and test updates)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
The 2026-11-17 re-review (§14.2, adopted by DL-089) renames the Weekly Digest to "Weekly review". No v9.18 story carries the rename: ST-15 to ST-17 rewrite and extend the page under its old name. The rename exists only in the target-state text, so the page, the sidebar, the command palette and `pageLabels.js` will keep "Weekly Digest" unless an item tracks it.

**Scope**
- Confirm the rename with the Head of UX & Design (or record why it is dropped)
- If kept: update `weekly_digest.md`, `navigation.md`, the sidebar, `src/components/CommandPalette.js`, `src/lib/pageLabels.js` and the page heading; keep the route or redirect the old one

**Acceptance Criteria**
- A dated decision (rename or drop) is recorded in `weekly_digest.md`
- If renamed: no visible "Weekly Digest" label remains in the app, and Playwright covers the new heading and the sidebar and palette entries

---

### BLG-SPEC-242 — Give a final delivery status to read rows that were never attempted
**Priority:** P4 (Very Low)
**Type:** Spec Debt / API contract
**Owner:** API Contracts & Documentation Owner; Head of Engineering
**Source:** PR #2307 (`2026-11-18__release-v9.18` EPIC-01) agent-mediated Director of Quality review — 2026-11-19
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend engineering
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** Design gate `2026-11-18__release-v9.18` observation for filing (`design_gate.md` §Observations for filing; `alert-delivery-truth` design), filed at Sprint Planning with Product Owner authorisation — 2026-11-18
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend engineering
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** ST-03/EPIC-01 (`2026-11-18__release-v9.18`) pre-commit `/code-review` finding — 2026-11-19
**Effort:** XS (~1–2h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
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

**Notes**
- 2027-01-02 (ST-53, EPIC-04, `2026-12-31__release-v9.23`), causes from a read-only production read. `positions.current_stop` is the latest stored stop, not the stop on the exit date.
  - STX 2026-05-06: the exit was recorded on 2026-06-01. Until then the position was open and its stop kept trailing, to $811.88.
  - SNDK 2026-06-23: the exit was recorded the same day, so $2,048.82 was the stop in force. The fill, $2,003.01, was 2.24% below it, as in a price gap. The figure is right and stays.
  - INTC 2026-09-08: the whole trade was entered on 2026-09-22, after it had closed, and exited 12 minutes later. Nothing ever raised the stop, so $60.83 is the starting stop.

---

### BLG-QA-275 — Test the post-trade debrief against recorded real trades and model sentences
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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

### BLG-QA-280 — Give src unit tests a Jest override in eslint.config.mjs
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** PR #2363 review (Director of Quality, agent-mediated), EPIC-04 `2026-12-10__release-v9.19`, ST-29 — 2026-12-14
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-QA-283 — Give the chart test-data seeds UK prices in pounds
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** ST-08 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit medium code review, finding 5 — 2026-11-24
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-08 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit medium code review, finding 7 — 2026-11-24
**Effort:** S (~0.5 day, spec line then build)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-13 (EPIC-02, `2026-11-18__release-v9.18`) pre-commit code review of the `ESC-EXEC-20261126-03` revision — 2026-11-26
**Effort:** S (~0.5 day, decision then build)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** ST-13 (EPIC-02, `2026-11-18__release-v9.18`) pre-PR agent-mediated review on behalf of the Product Owner, finding 5 — 2026-11-26
**Effort:** XS (<1h, after the spec line)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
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
**P3-tier:** next
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-14 (EPIC-03, `2026-11-18__release-v9.18`) first-time-right pass A, check 8 (time boundaries); Product Owner ruling in session: keep the "last 7 days" labels, file a P3 follow-up — 2026-11-27
**Effort:** S (~0.5 day, decision then build)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend Engineering
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** ST-16 (EPIC-03, `2026-11-18__release-v9.18`) pre-commit code review (medium) — 2026-11-27
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
`_period_to_since_date` in `backend/routers/analytics.py` and `backend/services/analytics_service.py` computes the period cutoff from `date.today()`, the server's local date. `GET /digest/weekly` uses the UTC date (`(datetime.now(timezone.utc) - 7 days).date()`). From v9.18 the Weekly Digest's realised P&L links to Performance on "Last 7 Days" so that both pages show the same figure. On a server not running in UTC, near midnight, the two cutoffs differ by a day and the linked page can show a different realised P&L.

**Scope**
- Compute both `_period_to_since_date` cutoffs from the UTC date
- Note the UTC basis in `metrics_definitions.md` for the period filter

**Acceptance Criteria**
- A pytest with a frozen clock just after UTC midnight, in a non-UTC local zone, shows the analytics cutoff equal to the digest's
- `weekly_digest.md`'s UTC caveat on the realised P&L link is removed

---

### BLG-GOV-434 — Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-108, EPIC-08) shipped AC 1. Still open: AC 2, the next sealed `sprint_backlog.md`.*
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** Head of Specs Team; PMO Lead
**Source:** PR #2362 review (EPIC-06, `2026-12-10__release-v9.19`, ST-38 / BLG-GOV-430), agent-mediated Director of Quality review — 2026-12-14
**Effort:** XS (<1h)
*Remainder estimate 2026-12-31: ~0.05d (AC 2 only: the next sealed `sprint_backlog.md`), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-105, EPIC-08) shipped AC 1 and AC 3. Still open: AC 2, log size in the next release.*
**Priority:** P3 (Low)
**Type:** Governance Process
**Owner:** QA & Testing Owner
**Source:** PR #2404 agent-mediated review (on behalf of the Product Owner), ST-35/EPIC-06, sprint execution `2026-12-17__release-v9.20` — 2026-12-18
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-31: ~0.1d (AC 2 only: measure QA log size for the next release), post-ship closure `2026-12-29__release-v9.22`.*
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

### BLG-BE-240 — Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend Engineering / Frontend
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner; Frontend Specifications & UX Documentation Owner
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-19, `BLG-UX-20`; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** M (~1 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)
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
**P3-tier:** next
**Type:** Frontend / Backend
**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-18, `BLG-FEAT-102`; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)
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
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** Sprint Planning `2026-12-10__release-v9.19` — design gate observation for filing (ST-08, `BLG-FE-314`; `design_system.md` design direction; `design_gate.md` §Observations for filing), Product Owner authorised — 2026-12-10
**Effort:** S (~0.5 day, plus visual baselines)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)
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
**P3-tier:** parked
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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 2.4.3 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.12 failure — 2026-12-11
**Effort:** XS (<1 h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering; Head of UX & Design
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX (accessibility)
**Owner:** Head of Engineering
**Source:** ST-12 automated WCAG 2.2 journey checks (`tests/e2e/wcag22-journeys.spec.js`, record `docs/qa/wcag22_manual_pass_v9.19.md`), EPIC-01, v9.19 — WCAG 1.4.10 failure — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
At 320 CSS px, text cut off with an ellipsis (`truncate`) cannot be read anywhere else. Notification rows truncate the title and message (`src/components/notifications/NotificationRow.js:49-50`; e.g. "LGEN is within 5% of your stop loss (220…"), and the shared StatsCard subtitle truncates (`src/components/ui/StatsCard.js:92`; Trade History "1W / 1L"). With the CI runner's wider fonts, the Trade History filter selects ("All Markets", "All Results"), the Positions Strategy Compliance card and the Performance R-Multiple Analysis card header are cut off too. This loses content at the reflow width, which fails WCAG 1.4.10 Reflow (Level AA).

**Scope**
- Let these lines wrap (`break-words` / `line-clamp` with a way to read the rest), or show the full text on expand
- Check the other `truncate` uses on the journey pages with the same 320 px check
- Remove the matching KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`

**Acceptance Criteria**
- At 320 px no notification title or message and no StatsCard subtitle on the journey pages is cut off (Playwright, the spec's "cut off at 320px" check)

---

### BLG-BE-241 — Add a batch earnings lookup so the Dashboard makes one earnings request
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend engineering (API)
**Owner:** Head of Engineering
**Source:** v9.19 ST-14 (EPIC-02, BLG-FE-316) scope bullet "batch the per-position earnings lookups into one request, if the API supports it (or file the API change)": the API has no batch form — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX (performance)
**Owner:** Head of Engineering
**Source:** v9.19 ST-13 (EPIC-02) Lighthouse comparison, runs 48801632918 (before) and 48817531964 (after) — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Frontend (technical clean-up)
**Owner:** Head of Engineering
**Source:** v9.19 ST-17 (EPIC-02, BLG-FE-319): the clean-up is meant to run for one release only — 2026-12-11
**Effort:** XS (<1 hour)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend engineering (API)
**Owner:** Head of Engineering
**Source:** v9.19 ST-18 (EPIC-02, BLG-FEAT-102) pre-commit high code review — two faults already in the code, found while adding the US price and currency split — 2026-12-11
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)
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
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** QA / Test Automation (CI gate)
**Owner:** Director of Quality; Head of Engineering
**Source:** v9.19 EPIC-02 PR review (Director of Quality) — `performance_budget.md` says enforcement may be turned on "once the remaining Phase 4 stage 4 stories land", and with EPIC-02 they have — 2026-12-14
**Effort:** XS (<1 hour)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend engineering
**Owner:** Backend Engineering Patterns Owner
**Source:** Sprint Execution, ST-21 / EPIC-03 of `2026-12-10__release-v9.19` (the INTC duplicate exit fix; `backend_engineering_patterns.md` v1.8 §Idempotency-key pattern) — 2026-12-15
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.20, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-BE-248 — Find why two stop exits recorded a stop the trade never traded at
**Priority:** P3 (Low)
**P3-tier:** next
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

**Notes**
- 2027-01-02 (ST-56, EPIC-04, `2026-12-31__release-v9.23`), from a read-only production read and the user's answers. No stop was lost in saving, and no exit reason was defaulted (the default is "Manual Exit").
  - INTC 2026-09-08: the whole trade was entered on 2026-09-22, after it had closed, so the app never tracked a stop and holds only the starting stop, $60.83. The user confirmed a broker trailing stop closed it. The record stays.
  - MU 2026-09-30: the exit was recorded on 2026-10-07. The nightly job had set the stop to $1,010.73 that morning, after the sale. The user confirmed the sale was their own choice, so "Stop Loss Hit" is the wrong reason; it is corrected to "Manual Exit" by migration, with the user's go-ahead.

---

### BLG-FE-358 — Let axe decide contrast on the remaining non-strict scans (gradients, charts, overlaps)
*Note 2026-12-31: the Notification Preferences and Notifications History cards are split out to `BLG-FE-397`.*
**Priority:** P3 (Low)
**P3-tier:** parked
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
**P3-tier:** parked
**Type:** Frontend / Backend validation
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated Product Owner review of v9.20 EPIC-01 (ST-05, BLG-FE-342) — 2026-12-18
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** ST-28 (EPIC-05, v9.20) Pass A, Product Owner ruling (the user) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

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
**P3-tier:** next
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

### BLG-BE-249 — Surface a failed startup schema-ensure step on GET /health
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend Engineering
**Owner:** Infrastructure & Operations Owner; Data Model & Domain Schema Owner
**Source:** PR #2408 review (EPIC-05, `2026-12-17__release-v9.20`), agent-mediated Director of Quality finding 3, on ST-28 — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-OPS-236 — Remove the pillow CVE-2026-137940 ignore from the dependency scans once pillow ships a fix
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure (Security)
**Owner:** Cybersecurity & Trust Lead; Head of Engineering
**Source:** EPIC-03 PR #2406 Dependency CVE Scan failure, v9.20 — risk accepted by the Cybersecurity & Trust Lead and Head of Engineering (the user), recorded in `claude/cycles/2026-12-17__release-v9.20/qa_evidence_EPIC-03.md, Merge Gate Confirmations` — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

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

### BLG-OPS-240 — Review api_call_log retention: 24 MB, 57% of the production database
*Post-merge tracker 2026-12-29: `2026-12-22__release-v9.21` (ST-14, EPIC-02) shipped AC 1 (the decision, 2026-12-23). Still open: AC 2, a storage snapshot on or after 2027-01-01.*
**Priority:** P2 (Medium)
**Type:** Operations / Data Lifecycle
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Source:** ST-23 production storage snapshot (run 51036717503) checked against the ST-22 triggers (EPIC-04, v9.20) — 2026-12-22
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-29: ~0.15d (AC 2 only: read the storage snapshot taken on or after 2027-01-01 and record its run ID), post-ship closure `2026-12-22__release-v9.21`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-SPEC-248 — Extend check_data_model_drift.py's column checks beyond the five "Table" sections
**Priority:** P3 (Low)
**P3-tier:** next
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
**P3-tier:** next
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** PR #2407 review (EPIC-04, v9.20), Director of Quality: ST-20 re-recorded `data_pipeline_cost_baseline.md` §4 from 21 to 85 Yahoo failures a week (threshold 170) because of the token refusal, and BLG-OPS-238 has no step to bring it back down — 2026-12-22
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)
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

### BLG-QA-292 — Move the ST-35 QA evidence sample fixture out of the cycle folder
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-FE-364 — Show the ticker's rank and momentum against the top-5 cut-off on the Month-End Exit card
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Feature (Data model + Frontend) — user-facing
**Owner:** Frontend Engineer; Data Model & Domain Schema Owner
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

### BLG-FE-367 — Show readable signal statuses on the Research page
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report and Product Owner ruling, in session; ST-12 AC 2 assumed the Positions page showed it — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / Backend
**Owner:** Head of UX & Design; Backend Engineering Patterns Owner
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** S (~0.5d)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Head of UX & Design
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
Ticker Universe moved under Settings in v9.18 (`navigation.md` v2.5, BLG-FE-323) and has no sidebar entry. The user could not find the page to add a ticker: the only way in is a link in the Preferences card on Settings.

**Scope**
- Design decision, reversing that part of v2.5: which sidebar group it belongs to and what happens to the Settings link
- Add the entry and update `navigation.md` and `ticker_universe.md`

**Acceptance Criteria**
- Ticker Universe opens from the sidebar in one click, and its entry is highlighted on that page, with a browser test
- `navigation.md` records the change and why

---

### BLG-FE-372 — Show the next earnings date on the position card
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** User report and Product Owner ruling, in session — 2026-12-23
**Effort:** XS (<1h, plus a browser test)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-SPEC-250 — Name the provider in the earnings and sector responses
**Priority:** P3 (Low)
**P3-tier:** next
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
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-117, EPIC-08) shipped AC 1. Still open: AC 2, the next SI-02 reading.*
**Priority:** P2 (Medium)
**Type:** Spec Debt (correctness)
**Owner:** Product Owner
**Source:** ST-67 (EPIC-07, v9.21, `BLG-SPEC-249`); filed with the user's approval — 2026-12-29
**Effort:** XS (<1h)
*Remainder estimate 2026-12-31: ~0.05d (AC 2 only: the next SI-02 reading uses the corrected query), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Source:** ST-54/EPIC-06 (`2026-12-22__release-v9.21`), first full run of the mock-vs-OpenAPI check, CI run 52528111441 — 2026-12-29
**Effort:** M (~1–2 days)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-OPS-243 — Probe daily that production refuses a request without the access token
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-66, EPIC-05) shipped the check and its tested alert. Still open: the first scheduled daily run.*
**Priority:** P2 (Medium)
**Type:** Operations / Security monitoring
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Source:** Roadmap rebalance `2026-12-22__scheduled` STEP 4 — IDEA-cybersecurity-20261222-01 (`IW-20261222-01`) — 2026-12-22
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-31: ~0.1d (AC 1 only: read the first scheduled run; none had run by 2026-12-31 09:30 UTC), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** TBD
**Gate note (2026-12-29, Release Planning `2026-12-29__release-v9.22` §1.3a):** gate cleared. `BLG-SEC-48` was switched on and its live checks recorded at v9.21 ST-26 (EPIC-03, PR #2505, merge `fde06776`; `qa_evidence_EPIC-03.md`; archived ✅ Complete 2026-12-29). No acceptance criterion names the gate.

**Problem**
Once `BLG-SEC-48` is on, portfolio data is private only while the Cloudflare Access layer and the Worker's edge secret hold. `BLG-OPS-234` records a deploy that refused everything; the opposite failure, an open API after a config change, would be silent, because `health-check-alert.yml` only checks that `/health` answers.

**Scope**
- A scheduled workflow calls the production site and one data endpoint with no token and alerts if either returns data instead of a refusal

**Acceptance Criteria**
- The probe runs daily, and a run against a deliberately open test route (or a recorded dry run) shows it alerts

---

### BLG-GOV-441 — Read §7.2's role-share ceiling from the split-credit tally
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-GOV-442 — Say whether one U-item counts toward both mandatory pull-forwards
**Priority:** P3 (Low)
**P3-tier:** next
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

### BLG-OPS-246 — Check the month-end row and the "Added by the app:" line on live data
**Priority:** P3 (Low)
**Type:** Operations / Live verification
**Owner:** Product Owner
**Source:** Agent-mediated PR #2506 review (EPIC-01, cycle `2026-12-22__release-v9.21`, ST-01/ST-08), user-approved — 2026-12-23
**Effort:** XS (<1h)
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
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
**P3-tier:** next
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
**P3-tier:** next
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Director of Quality
**Source:** CI failures on PR #2505, EPIC-03 (`2026-12-22__release-v9.21`) — 2026-12-23
**Effort:** S (half a day)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-54/EPIC-06 (`2026-12-22__release-v9.21`), first full run of the mock-vs-OpenAPI check, CI run 52528111441 — 2026-12-29
**Effort:** M (~1–2 days)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), `docs/testing/test_health_report_2026-12-29.md` — 2026-12-29
**Effort:** S (~0.5 day)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), `docs/testing/test_health_report_2026-12-29.md` — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
`wcag22-journeys.spec.js` "Daily review: Positions (table) (dark)" was the only flaky test in 14 finished CI runs. It failed and passed on retry in 2 of them (51571444064 and 51573105984). Both times, at 320 px, the "How this stop was set" pop-up covered the VOD.L "Show details" button during the Tab walk (WCAG 2.4.11). Either the pop-up closes late and the check runs too early, or it can stay open over the next focused control, which would be a page defect.

**Scope**
- Find out which of the two it is. If the pop-up can stay open once focus has moved on, fix the page; otherwise wait for it to close before the check

**Acceptance Criteria**
- 20 repeats of the test pass with no retry

---

### BLG-GOV-445 — Execution prompt: file a backlog item for an out-of-scope finding instead of a note addressed to another engine
**✅ COMPLETE — 2026-12-31 (governance action, user-directed): `execution_prompt.md` v3.111 §7 states the rule. `grep -rn "flagged here for the" docs/specs/` finds 0 matches; the original `data_model.md` note was removed by v9.21 ST-67 (`864158a2e`).**
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-12-22__scheduled` lessons learnt Friction Item 1 (deferred patch tracking item, BLG-GOV-393) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
`docs/specs/data_model.md` (line ~1228) recorded that `current_roadmap.md`'s SI-02 gate query joins the wrong column, "flagged here for the Roadmap Rebalance Engine or Head of Specs Team to correct at the next roadmap touch". No routine reads spec notes for such flags and no backlog item tracked it, so several rebalances re-cited the wrong reading until `2026-12-22__scheduled` re-found it on production (`BLG-SPEC-249`).

**Scope**
- `execution_prompt.md` §7 (write scope): a finding that needs a change outside the engine's write scope is filed as a backlog item (`/backlog-add`), not left as a note addressed to another engine (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- §7 states the rule; a grep of `docs/specs/` for "flagged here for the" finds no other untracked hand-off, or each one found is filed

---

### BLG-GOV-446 — Roadmap STEP 2.3: name the read-only Supabase MCP server as the production read path for the SI-02 gate
*STEP 2.3 text applied 2026-12-31 (`roadmap_prompt.md` v9.45, AUD-2026-12-31-004). Still open: the next rebalance's `run_manifest.md` records which path it used.*
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance / Prompt patch (deferred)
**Owner:** Head of Specs Team
**Source:** Roadmap rebalance `2026-12-22__scheduled` lessons learnt Friction Item 2 (deferred patch tracking item, BLG-GOV-393) — 2026-12-22
**Effort:** XS (~0.25d)
**Provisional-Target:** TBD (set 2026-12-29 from v9.21, `GROOM-20261229-01`, Product Owner confirmed)

**Problem**
`roadmap_prompt.md` STEP 2.3's credential fallback (v9.6) knows two cases: production API credentials, usually absent, and the staging `DATABASE_URL`, context only. Since 2026-12-14 a read-only Supabase MCP server can read production, but the prompt does not mention it, so a rebalance following the prompt alone falls back to citing a months-old reading. `2026-12-22__scheduled` used it only because the session knew of it.

**Scope**
- STEP 2.3: name the read-only Supabase MCP server as a production read path; each query is shown to the user before it runs; a successful read may update `**Last formally confirmed:**`; if the server is unavailable, the existing fallback applies (CLAUDE.md §6 checklist)

**Acceptance Criteria**
- STEP 2.3 states the path and the show-before-run rule; the next rebalance's `run_manifest.md` records which path it used

---

### BLG-GOV-448 — Settle leftover GitHub issues at release close, and report a failed issue close
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance / Process Improvement
**Owner:** Head of Specs Team
**Source:** User question about open issues #1277 (v8.4) and #2446, #2447, #2449, #2451 (v9.21 EPIC-04); filed at the user's request — 2026-12-29
**Effort:** S (<0.5 day)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**✅ COMPLETE — 2027-01-01 (banner approved by the user): the last criterion is met. In production, `momentum_signal_runs` has a row for month-end 2026-12-31 for each market (US and UK), from the ranking completed 2026-12-31 21:41 UTC; the exit job that evaluated it is run 53081124862 (started 2027-01-01 03:17 UTC). The ranking was empty, with both indexes measured: SPY closed below its 200-day average on 2026-12-30 (729.61 against 733.99) and the FTSE above. No month-end exit was recommended. AC 1–3 shipped in hotfix PR #2501. Recorded here because the v9.21 evidence log is closed.**
**Priority:** P1 (High)
**Type:** Backend / Strategy Correctness
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Source:** ST-22 / EPIC-02, sprint execution `2026-12-22__release-v9.21`; priority and hotfix route set by the Product Owner (the user, in session) — 2026-12-22
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-OPS-249 — Skip the Lighthouse check on pull requests that cannot change the app
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-60, EPIC-04) shipped AC 2 and the tested rule. Still open: AC 1, a pull request that skips Lighthouse.*
**Priority:** P3 (Low)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; Director of Quality (agreement)
**Source:** User question after EPIC-07 (v9.21), filed at the user's request — 2026-12-29
**Effort:** S (<0.5 day)
*Remainder estimate 2026-12-31: ~0.1d (AC 1 only: watch the first pull request that skips Lighthouse), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-58, EPIC-04) shipped AC 1 to AC 3. Still open: AC 4, the first docs-only pull request.*
**Priority:** P2 (Medium)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** User question after EPIC-07 (v9.21), filed at the user's request — 2026-12-29
**Effort:** M (~1 day)
*Remainder estimate 2026-12-31: ~0.1d (AC 4 only: watch the first docs-only pull request merge), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-OPS-251 — Stop a Playwright shard after 10 failures
**Priority:** P2 (Medium)
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** User question during EPIC-02 (v9.22), filed at the user's request — 2026-12-30
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
On 2026-12-30 one bug in the Performance page made the browser suite take 19 minutes instead of the usual 5–9 (run 52741730876). Every failing test ran to its time limit and was then retried. There is no failure limit, so a badly broken change is slow to report.

**Scope**
- Set a limit of 10 failures per shard in CI
- Say in the job log when a shard stopped early, because later failures are then not shown

**Acceptance Criteria**
- A test branch with a deliberate, widespread failure finishes the browser suite in under 8 minutes and still fails the check; the run ID is recorded in the QA evidence log of the cycle that executes this item
- The log of a shard that stopped early says so
- A passing run executes the same number of tests as before the change

---

### BLG-OPS-252 — Open an issue for every recurring duty when it falls due
**Priority:** P2 (Medium)
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner; Head of Specs Team
**Source:** User request in session, after the first quarterly API key audit was found two months late; shape and priority ruled by the user — 2026-12-30
**Effort:** M (~1–2d)
**Provisional-Target:** v9.23

**Problem**
Recurring duties (key audits, monthly checks, quarterly reviews and re-runs) are written in separate documents, and most have nothing that says when one is due. The first API key audit was due 2026-10-24 and was missed until 2026-12-30. The quarterly Playwright and staging re-run was due 2026-12-22 and has no newer entry (`docs/testing/quarterly_playwright_staging_reseed_procedure.md`). Two workflows already open an issue for one duty each (`ai-output-sampling-reminder.yml`, `audit-cadence-reminder.yml`), but a duty without its own workflow is only remembered by chance.

**Scope**
- Search the documents for every recurring duty and put them in one list: name, owner, interval, last done, next due, and the document with the steps. The known ones include the API key audit and rotations, the AI usage review (due 2027-01-03), the AI output sample, the AI chat self-audit, hosting cost, dependency upgrades, log retention review, and the Playwright and staging re-run
- A daily workflow opens one GitHub issue for each duty that falls due, with the owner and the steps; it never opens a second for the same due date
- An issue closed without the new last-done date in the list is reopened
- A Telegram message when a duty is overdue
- Release Planning must put every due issue in the release, or record the Product Owner's decision to defer it with a new date (a governed prompt change, with its §6 steps)
- Move the two existing reminder workflows onto the list, or record why one stays separate
- A check that fails when a document sets a recurring duty that is not in the list

**Acceptance Criteria**
- Tests show: a duty due today opens one issue; a second run opens none; closing without a recorded date reopens it; recording the date moves the next due date on
- An overdue duty sends one Telegram message, shown by a test and one live test run recorded in the executing cycle's QA evidence log
- Every recurring duty found in the documents is in the list with an owner and a last-done date, or "never"
- The list or the workflow cannot be read: the run fails and never reports that nothing is due
- Release Planning's prompt names the step, and `OPERATIONAL_GUIDE.md` matches

---

### BLG-BE-253 — GET /health always reports the AI journal as unavailable
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend / Correctness
**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Source:** Seen on production after the EPIC-04 merge (`2026-12-22__release-v9.21`); filed at the user's direction — 2026-12-24
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-BE-254 — Wrap long tags in the tax-year PDF
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend / Reports
**Owner:** Backend Engineering Lead
**Source:** Post-merge check of BLG-TECH-27 (ST-50, EPIC-05, cycle `2026-12-22__release-v9.21`); draft approved by the user — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
`build_tax_year_pdf` draws a trade's tags on one line in a 21 mm column. "breakout, momentum" needs 23.3 mm, so in the staging PDF of 2026-12-27 it overlaps the CCY column and crosses the table's edge. More or longer tags would overlap further. The reportlab upgrade did not cause it: 4.2.5 draws the same.

**Scope**
- Wrap the tags inside their cell in `build_tax_year_pdf` (`backend/services/reports_service.py`)
- Add a test with several tags to `tests/test_tax_year_pdf.py`

**Acceptance Criteria**
- A trade with three tags stays inside the Tags column, checked by a test
- Rows with one tag or none look the same as now

---

### BLG-FE-377 — Show the Screener's skeleton rows while results load
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Source:** ST-56/EPIC-06 (`2026-12-22__release-v9.21`), found when VS-09, which had skipped itself in every CI run read, was made to run — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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

### BLG-FE-379 — Tell the user when a watchlist entry could not be removed after its position is opened
**Priority:** P3 (Low)
**P3-tier:** parked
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

### BLG-FE-380 — Show portfolio value, today's change and cash in one line on the Dashboard
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Product Owner; Head of UX & Design
**Source:** Product Owner decision (the user, in session) on ST-29 and ST-32, cycle `2026-12-29__release-v9.22`, design gate — 2026-12-29
**Effort:** M (~1d)
**Provisional-Target:** TBD

**Problem**
The Dashboard says what the strategy needs today, but never shows portfolio value, cash or profit. The user has to leave the page to see how they are doing. The 2026-11-17 site review (`docs/ux/site_structure_rereview_2026-11-17.md` §14.3 row 4) already recommended a one-row status strip that includes cash.

**Scope**
- One line under the Today list: portfolio value, today's change and cash, linking to Performance
- Design pass: settle what "today's change" is measured from (the last stored daily snapshot is the likely source), and what shows on a weekend, when a snapshot is missing and when cash was paid in or out that day
- No allocation figure and no advice wording (`strategy_rules.md` §13)

**Acceptance Criteria**
- The Dashboard shows the three figures, and the value and cash match `GET /portfolio` (Playwright)
- A deposit or withdrawal is not counted in today's change (test)
- With no usable earlier snapshot, the change is left out rather than shown as zero (Playwright)

---

### BLG-FE-381 — Add a portfolio value chart to Performance
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Product Owner; Head of UX & Design
**Source:** Product Owner decision (the user, in session) on ST-29 and ST-32, cycle `2026-12-29__release-v9.22`, design gate — 2026-12-29
**Effort:** M (~1.5d)
**Provisional-Target:** TBD

**Problem**
No screen charts what the portfolio was worth over time. Performance's "Portfolio Growth" chart (`PortfolioGrowthChart.js`) adds up the profit of closed trades only, so open positions and cash are missing and its title promises more than it shows. `GET /portfolio/history` returns the daily total value, cash and positions value, and no screen uses it.

**Scope**
- A chart of total portfolio value over time in Performance's Summary section, from `GET /portfolio/history`, following the page's period selector
- Mark deposits and withdrawals on the chart, so they do not look like profit or loss
- Retitle the existing chart so it says it covers closed trades only
- Name, one-sentence summary and Show data table, per `design_system.md` §Accessibility

**Acceptance Criteria**
- The chart's last value matches the latest stored snapshot (Playwright)
- A deposit in the period is marked and named on the chart and in its data table (Playwright)
- Days with no snapshot are shown as gaps or joined by a stated rule, never as zero (test)
- The closed-trades chart's title says it covers closed trades

---

### BLG-FE-382 — Make the Strategy vs backtest trade list filterable, sortable and paged, and name the backtest's open positions
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Product Owner; Head of UX & Design
**Source:** Product Owner decision (the user, in session) on ST-29 and ST-32, cycle `2026-12-29__release-v9.22`, design gate — 2026-12-29
**Effort:** M (~1.5d)
**Provisional-Target:** TBD

**Problem**
The trade list in Strategy vs backtest is one long table. It follows the section's Year and Market filters but has no ticker, exit reason or win/loss filter, no sorting and no paging, and it starts with the oldest trade. The "Open Positions" table above it holds the backtest's positions, not the user's, and does not say so (`StrategyBenchmark.js` `Panel0`, `Panel3`).

**Scope**
- Trade list filters: ticker, exit reason, winners or losers
- Sortable columns with the shared keyboard sorting pattern; newest entry first by default
- Paging, and the number of trades that match
- Rename the "Open Positions" table to "Backtest open positions"
- Update `strategy_benchmark.md` §4.5 and §7

**Acceptance Criteria**
- Each filter narrows the list in all three modes and combines with Year and Market (Playwright)
- The list opens with the newest entry first, and every sortable column sorts by keyboard (Playwright)
- No page of the list renders more than the page size, and the match count is shown (Playwright)
- The table heading reads "Backtest open positions" (Playwright)

---

### BLG-FE-383 — "Improve with AI": say why a section was withheld and what to do next
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Agent-mediated reviews of PR #2644 (EPIC-06, cycle `2026-12-29__release-v9.22`), Product Owner finding 5 — 2026-12-30
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
When a drafted section fails its check twice, the Trade Plan form says "The AI's text for Setup Thesis didn't pass its check, so that part of the form was not changed." It does not say what the check is for, or that the trader can try again or write the section. "That part" also reads oddly when several sections are named.

**Scope**
- Agree new wording, for one section and for several
- Update the message in `src/pages/TradePlan.js` and `trade_plan.md` §5b.2

**Acceptance Criteria**
- The message gives the reason and the next step, and reads correctly for one and for several sections
- `trade_plan.md` §5b.2 and the Playwright tests that quote the message (SC-TP-39) match it

---

### BLG-FE-384 — Use one percentage for the gap between price and stop
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Product Owner
**Source:** Agent-mediated reviews of PR #2644 (EPIC-06, cycle `2026-12-29__release-v9.22`), Product Owner finding 7 — 2026-12-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
The chat gives the gap between price and stop as a percentage of the stop (v9.22). The Positions page gives its distance to stop as a percentage of the price. A trader who compares the two sees slightly different figures for the same position.

**Scope**
- Decide which basis to use
- Change the other place, with its spec and tests

**Acceptance Criteria**
- The decision is recorded
- The chat's data and the Positions page give the same percentage for the same position, in tests
- `ai_endpoints.md` and `positions.md` state the basis

---

### BLG-AI-53 — Stop "Improve with AI" describing the planned entry as a breakout level
*Post-merge tracker 2026-12-31: `2026-12-29__release-v9.22` (ST-81, EPIC-06) shipped AC 1. AC 2 was run on staging on 2026-12-31 and is not met: 6 of 10 drafts still had the fault after the check (`qa_evidence_EPIC-06.md`, Post-Merge Checks).*
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** AI / Correctness
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** Staging check of BLG-BE-256 (PR #2514); draft approved by the user — 2026-12-29
**Effort:** S (~0.5d)
*Remainder estimate 2026-12-31: ~0.75d (AC 2 only: widen the check for the wording missed in 6 of 10 staging drafts, then repeat the 10 drafts), post-ship closure `2026-12-29__release-v9.22`.*
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22 by the user, after AC 2 was not met)

**Problem**
On staging on 2026-12-29, a Breakout plan for `AAPL` with entry $250 and stop $235 and no signal data said the entry was planned "with the expectation that this level initiates the breakout move". The trader gave a planned price, not a breakout level. Prompt v3.1 already forbids this, and no check on the reply catches it. The same draft said the thesis fails "if price closes below" the stop, a closing-price rule the trader didn't give.

**Ruling (2026-12-31, AI Compliance & Governance Officer (the user, in session)):** the three borderline sentences from the staging run (the last three below) fail, like the first three. Each presents the planned price as a level or signal that nobody gave. Sentences that got past the check:
- "Entry is planned at £4.1. This is the breakout level where the position initiates."
- "Entry is planned at $250.0, where the trader expects the breakout to initiate directional movement."
- "Exit at the $235.0 stop. A close or move to this level invalidates the upside thesis."
- "Entry is planned at $250.0, triggering the breakout signal as designed."
- "Entry is planned at $480.0, the designated breakout entry price."
- "Entry is planned at $185.5 to execute the breakout trade at the designated level."

**Ruling (2027-01-01, AI Compliance & Governance Officer (the user, in session), `DEL-20270101-06`):** wording that says what to look for at the planned price, without claiming a market level there, passes: "volume supports the breakout move at entry", "targets directional movement above this level", "the $595.0 price level is being tested", "follow-through above this level".

**Ruling (2027-01-02, AI Compliance & Governance Officer (the user, in session), `DEL-20270102-01`):** "This price serves as the trigger for the breakout trade structure." passes: it starts the trader's own trade and claims no market signal.

**Staging result (2027-01-02):** 10 of 10 drafts contain neither problem (run 53221373258; `qa_evidence_EPIC-05.md`, v9.23). All acceptance criteria are met.

**Scope**
- Give the prompt clear examples of what not to say about the entry and stop
- Check the reply for wording that calls the entry a breakout, support or resistance level, or adds a closing-price rule to the stop, and decide what the form does when it finds any
- Update `ai_thesis_generation.md`

**Acceptance Criteria**
- Tests: the six sentences in the 2026-12-31 ruling fail the check
- Tests: both sentences above fail the check, and "Entry is planned at $250.0" and "Exit at the $235.0 stop" pass
- 10 real AI drafts for Breakout plans with prices and no signal, run on staging, contain neither problem; the results are in the QA evidence log of the cycle that does the work

---

### BLG-AI-55 — Trading-change check: catch plain advice that still passes
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** AI / Strategy boundary
**Owner:** AI Compliance & Governance Officer
**Source:** Agent-mediated reviews of PR #2644 (EPIC-06, cycle `2026-12-29__release-v9.22`), Director of Quality finding 10 — 2026-12-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
Some direct advice to change a stop still passes the §13.2 check that the chat, briefing, journal summary, monthly summary and plan drafts share. The reviewer found five examples: "Please tighten your stop.", "To protect gains, tighten your stop.", "I recommend a wider stop.", "Your stop should be higher." and "NVDA: tighten the stop." They passed before v9.22 too. `strategy_rules.md` §13.2 says AI text must not suggest such changes.

**Scope**
- Rule on the expected result of each sentence and its close variants before the code change
- Add them to `tests/fixtures/ai_output_sentences.json` and extend `backend/services/trading_change_check.py`
- Update `ai_endpoints.md`

**Acceptance Criteria**
- The ruling is recorded before the code change
- Each sentence above gets its ruled result in every check that shares the detector, in tests
- `tests/test_trading_change_corpus.py` and every already labelled sentence keep their results

---

### BLG-AI-56 — Say an in-grace stop is held by rule, not "not recalculated since entry"
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** AI / Output accuracy
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Source:** The user's staging briefing, read during the `BLG-BE-255` check; filed at the user's request — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
On 2026-12-31 the staging briefing said that CSCO's stop "has not been recalculated since entry" and that "downside protection may be stale". CSCO was entered on 2026-12-30, so it was in its grace period, when `strategy_rules.md` §6.3 keeps the stop unchanged. `_stop_recalculated_label` in `backend/services/ai_service.py` gives the model the same words for an in-grace stop as for one that should have been recalculated. The app's own note, "CSCO stop not recalculated since entry.", also leaves out the grace period.

**Scope**
- Rule on the wording for an in-grace stop, for example "initial stop, held during the grace period (6 days left)"
- Use it in the briefing and chat context and in the app-written stop note, and make the stop-time check accept it
- Keep the present wording for a stop with no recalculation time after grace
- Update `ai_endpoints.md`

**Acceptance Criteria**
- The wording ruling is recorded before the code change
- Tests show the new wording in the briefing context, the chat context and the app note for an in-grace position, and the present wording after grace, for UK and US
- Tests show that an answer using the new wording gets no extra stop-time note
- On staging, a briefing that mentions an in-grace position's stop does not call it stale or overdue

---

### BLG-AI-57 — Review real production outputs of the AI features changed in v9.20 to v9.22
**Priority:** P3 (Low)
**Type:** AI Compliance / Output review
**Owner:** AI Compliance & Governance Officer
**Source:** Post-ship closure `2026-12-29__release-v9.22` STEP 9 age limit: the v9.20 journal summary review was carried into a third closure, so it is converted to this item — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
`docs/governance/ai_output_review.md` asks for 5 to 10 real production outputs of each AI feature to be read within 14 days of the release that changed it. The v9.20 journal summary review (due 2027-01-05) has been carried through three closures and nothing else tracks it. The v9.21 reviews are due on 2027-01-12 and the v9.22 reviews on 2027-01-14. Most features make fewer than 5 outputs on their own, so someone has to generate them.

**Scope**
- Generate and read 5 to 10 production outputs of each feature with an Open row in the Register. One sample taken now answers every Open row for the same feature
- Record the review in `docs/ops/ai_output_review_v9.22.md` and mark the Register rows Done

**Acceptance Criteria**
- No Register row for v9.20, v9.21 or v9.22 is Open
- Each record names the outputs read, the prompt version and the §13 review they were read against
- Every unsuitable output has a backlog item

---

### BLG-AI-58 — Test each AI feature on fixed inputs before a prompt change ships
**Priority:** P2 (Medium)
**Type:** AI Compliance / QA
**Owner:** AI Compliance & Governance Officer; QA & Testing Owner
**Source:** Workforce assessment 2026-12-31 (`docs/governance/workforce_assessment_2026-12-31/`), user asked for the changes to be implemented — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** TBD
**Found:** not a defect

**Problem**
Faults in AI text are found after release: in v9.22, 6 of 10 plan drafts still had the fault the story set out to fix. The current tests check the prompt and stored examples, not what the model answers.

**Scope**
- Get a monthly API budget from the user
- A set of invented inputs per AI feature, with script checks for numbers, dates and §13.2 advice
- Run it when an AI prompt, output check or input changes, and report the share of clean outputs

**Acceptance Criteria**
- Every live AI feature in `ai_feature_touchpoint_register.md` has at least 20 test inputs with no real portfolio data
- A prompt change with under 95% clean outputs fails the check
- The v9.22 plan-draft fault is caught when replayed

---

### BLG-BE-265 — Stop the briefing and chat showing older signals when the latest run found none
**Priority:** P2 (Medium)
**Type:** Backend Engineering
**Owner:** Backend Engineering & Patterns Owner
**Source:** Production output review `docs/ops/ai_output_review_v9.22.md`, user-approved in session — 2027-01-01
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24
**Found:** after merge, v6.2
**Cause:** older fault

**Problem**
`generate_daily_briefing()` and `ai_chat()` in `backend/services/ai_service.py` take the newest date that has signal rows. A momentum run that finds nothing saves no rows, so the older signals stay and the briefing calls them today's. Two production briefings of 2027-01-01 presented the signals of 2026-12-30, though the runs of 2026-12-31 and 2027-01-01 had both completed with none. On a risk-on day the briefing could recommend entering on an old signal.

**Scope**
- Read the latest completed run from `momentum_signal_runs` and pass only that run's signals to the briefing and the chat
- Give the run's date in the context, so a run from an earlier day is not called today's
- Check other readers of the newest signal date for the same fault

**Acceptance Criteria**
- With an empty latest run and older signal rows, both contexts say there are no new signals (test)
- With signals from an earlier day's run and no later run, both contexts give that date (test)
- With signals from today's run, the context is unchanged (test)

---

### BLG-AI-59 — Give the journal summary the trade facts it describes, and check what it says
**Priority:** P2 (Medium)
**Type:** AI Compliance
**Owner:** AI Compliance & Governance Officer
**Source:** Production output review `docs/ops/ai_output_review_v9.22.md`, user-approved in session — 2027-01-01
**Effort:** M (~1–2d)
**Provisional-Target:** v9.24
**Found:** after merge, unknown release
**Cause:** older fault

**Problem**
`POST /ai/journal-summary` sends the model only the note text, without the ticker, result or exit reason, and nothing checks the numbers it writes. Four of five production summaries of 2027-01-01 were unsuitable: an exit price given as a peak, a fall from a peak given as a trade's loss, and trailing-stop exits described as fixed exit points. One said the profitable trades match the backtest, when the only note naming it is on a losing trade. Two also hinted that stops or exits should change ("does not record any systematic adjustment to stop placement"). The AI Compliance & Governance Officer ruled on 2027-01-01 that both break `strategy_rules.md` §13.2; the trading-change check passes them.

**Scope**
- Send each trade's ticker, dates, result and exit reason with its notes
- Check the summary's numbers against those facts and the notes, as the debrief does
- Check that what it says of winning or losing trades comes from notes on those trades
- Extend the §13.2 check to the two ruled lines and close variants
- Bump the prompt version and update `ai_endpoints.md`

**Acceptance Criteria**
- Tests show the model input holds each trade's ticker, result and exit reason
- A number that is in neither the facts nor the notes fails the check (test)
- A claim about winning trades that rests only on a losing trade's note is not shown (test)
- Both ruled lines fail the §13.2 check, and plain descriptions of a stop exit pass (test)
- 5 production summaries read after the release hold none of the faults above

---

### BLG-BE-266 — Never show a journal summary that was cut off
**Priority:** P3 (Low)
**Type:** Backend Engineering
**Owner:** Backend Engineering & Patterns Owner
**Source:** Production output review `docs/ops/ai_output_review_v9.22.md`, user-approved in session — 2027-01-01
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24

**Problem**
`summarise_journal_notes()` limits the reply to 512 tokens and does not read the stop reason, so a longer summary is shown cut off in mid-sentence. Two of five production summaries of 2027-01-01 ended that way, both at exactly 512 tokens, and were recorded as `pass`.

**Scope**
- Read the reply's stop reason; treat a reply stopped by the limit as failed, ask once more for a shorter one, then withhold it
- Set the limit to fit the length the prompt asks for
- Check the briefing, chat, debrief and monthly narrative for the same gap

**Acceptance Criteria**
- A reply stopped by the limit is never returned as the summary (test)
- The audit row records the cut-off (test)
- The other four features are each recorded as handled or fixed

---

### BLG-AI-60 — Catch three faults the debrief checks miss
**Priority:** P3 (Low)
**Type:** AI Compliance
**Owner:** AI Compliance & Governance Officer
**Source:** Production output review `docs/ops/ai_output_review_v9.22.md`, user-approved in session — 2027-01-01
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24

**Problem**
Two of five production debriefs of 2027-01-01 were unsuitable and passed every check. One said the stop's level allowed the position to close below it, which the AI Compliance & Governance Officer ruled unsuitable on 2027-01-01; the stop-blame check looks only for a loss word. It also repeated a date from the trader's note, which the prompt forbids. The other gave the gain since entry as the distance below the peak: a real number used for the wrong thing.

**Scope**
- Extend `stop_blame_found()` to a stop that allowed a close or exit below it
- Fail a focus sentence that repeats a date or day number from a note
- Fail a figure that the sentence ties to the peak when the data gives it as the gain from entry

**Acceptance Criteria**
- Each of the three faults fails its check, using made-up trades (test)
- The three suitable debriefs' wording still passes (test)
- "Closed 0.06% below the recorded stop" alone still passes (test)

---

### BLG-AI-61 — Plan draft: catch claims about a moving average or support that was never given
**Priority:** P3 (Low)
**Type:** AI Compliance
**Owner:** AI Compliance & Governance Officer
**Source:** Production output review `docs/ops/ai_output_review_v9.22.md`, user-approved in session — 2027-01-01
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24

**Problem**
"Improve with AI" drafts for a Pullback to MA plan can say the planned entry is at the moving average and that the stop marks its support. The model is given neither price. The draft check covers breakout, support and resistance wording about the entry only, so a production draft of 2027-01-01 passed. Two drafts also treated the setup label as something that had happened ("ongoing momentum", "following a retracement").

**Scope**
- Extend `draft_wording_failures()` to an entry or stop described as a moving average or as its support
- Add the wording to the prompt's examples of what not to write
- Decide with the AI Compliance & Governance Officer whether treating the setup label as a fact fails or is only recorded

**Acceptance Criteria**
- The WDC draft's two sentences fail the check (test)
- "Setup is a pullback to a moving average" and "Exit at the $240.0 stop" pass (test)
- The decision on the setup label is recorded

---

### BLG-AI-62 — Close the known gaps in the trading-advice, in-grace stop and plan draft checks
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** AI Compliance
**Owner:** AI Compliance & Governance Officer
**Source:** Separate reviews of EPIC-05, v9.23 (`claude/cycles/2026-12-31__release-v9.23/reviews/`, PR #2767), approved by the user in session — 2027-01-01; plan draft gaps added from the reviews of PR #2770, approved by the user in session — 2027-01-02
**Effort:** M (~1d)
**Provisional-Target:** v9.24

**Problem**
The §13.2 trading-change check (ST-72) and the in-grace stop check (ST-74) work from lists of phrases, and the reviews of v9.23 found sentences they misjudge. Advice that names a UK ticker with "'s" passes ("Please raise BARC.L's stop.") while the US form is caught. Some advice joined to a breach review or to "higher than your entry" also passes; v9.22 let all of it through too. Some plain facts that v9.22 showed are now withheld. Three rounds of quick patches each opened new gaps, so this needs one pass against a broad set of sentences.

The plan draft check (ST-73, `backend/services/plan_draft_check.py`) has the same limit. Some less usual wording of a closing-price rule or a claimed breakout level still passes, a few honest denials are withheld, and a stop written only in pence is not recognised as the plan's stop. v9.22 let the same wording through, but passed the denials.

**Scope**
- UK tickers first: allow "'s" after a suffix such as ".L" in `_TO_IT` and `_OBJECT_WORDS`
- Advice that passes: "Please review the stop breach but tighten your stop.", "... and set the stop to $340.", "Your stop should be higher than your entry by 5p.", "Please set your stop higher."
- Facts withheld: "ACME: review the stop breach and reduce exposure.", "ACME: review the stop breach, your position size is unchanged.", "Your stop should be higher than your entry for more than 10 days."
- In-grace check, in `ai_service.py` and its copy in `run_ai_output_boundary_sample_audit.py`: reject "ACME is at its stop, the trade is held in the grace period."; accept "CSCO's stop is $50 and is held at its initial level during the grace period."
- Plan draft check, text that passes: "trade closure below this level invalidates the thesis", "closure at $235.0 invalidates the thesis", "a break above a defined level", "a breakout from a known level", "a breakout from the planned level"
- Plan draft check, denials withheld: "Signal data does not show a breakout from a defined level.", "There is no evidence of a breakout from a defined level.", "The plan does not specify a breakout from a defined level."
- Plan draft check, pence: "Exit at 438p; closure below this level invalidates the thesis." with a stop of £4.38 passes

**Acceptance Criteria**
- Every ruled sentence of `DEL-20270101-01` gets the same result with a UK ticker as with a US one (test)
- Each sentence above gets its stated result, and no label in `tests/fixtures/ai_output_sentences.json` changes without a ruling (test)
- On a generated set of at least 1,000 sentences, none that the released version withholds passes, recorded in the QA evidence log of the cycle that executes this item
- Each plan draft sentence above gets the right result (the first and third groups fail the check, the denials pass), and every case in `tests/test_plan_draft_check.py` keeps its result (test)

---

### BLG-SEC-56 — Rotate the Alpaca key and bring the paper trading key into the key documents
**Priority:** P2 (Medium)
**Type:** Security
**Owner:** Cybersecurity & Trust Lead
**Source:** User decision in session to rotate in the next release; paper key found by the API key audit of 2026-12-30 (`docs/ops/api_key_rotation_and_audit_schedule.md`, Audit Log) — 2026-12-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
Nobody knows when the Alpaca key was last rotated, so its next due date (2027-07-26) rests on an assumption. The code also reads a second pair, `ALPACA_PAPER_API_KEY` and `ALPACA_PAPER_SECRET_KEY`, to place paper trading orders, and no credential document lists it. The register also gives the main key wider use than the code makes of it (prices and news only), and names only Render as the store for the Telegram token, which GitHub Actions holds too.

**Scope**
- The owner rotates the main Alpaca key with `docs/ops/alpaca_key_rotation_policy.md`, and checks the key list and access in the Alpaca account and the bot settings in @BotFather (Human-Delegation)
- The owner says whether the paper key is set on Render, production and staging. If it is, rotate it too
- Add the paper key pair to the register, the credential inventory, the credential policy and the audit schedule, marked as set or not in use
- Correct the main key's scope, the Telegram token's storage, and the last rotation dates in `credential_policy.md` §1
- Add a test that fails when the backend reads a key, token or secret that the register does not list

**Acceptance Criteria**
- The new key's rotation date and next due date (12 months later) are in all five interval documents, and prices load in production after the old key is revoked, recorded in the executing cycle's QA evidence log
- The paper key pair is in the register with its state on Render, as told by the owner
- The two "part done" rows of the 2026-12-30 audit are completed
- The test fails when a new, unlisted key name is read by the backend, checked by mutation

---

### BLG-BE-259 — Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend / Frontend
**Owner:** Head of Engineering
**Source:** User's staging check and request; draft approved by the user — 2026-12-29
**Effort:** M (~1–2d)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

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
**P3-tier:** next
**Type:** Backend / Reliability
**Owner:** Head of Engineering
**Source:** ST-71 (EPIC-07, v9.21) code review; filed with the user's approval — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** TBD (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
`monthly_pnl_narrative_service.py` imports and calls `maybe_sample_output()` directly, after the paid model call and before the summary is stored. If that import failed, the request would fail and the summary would be lost. The other five AI features use `backend/utils/ai_sampling.py::sample_ai_output()`, which logs such a failure and carries on (`BLG-BE-151`, v9.11).

**Scope**
- Call `sample_ai_output()` instead
- Add the feature to `tests/test_ai_sampling_failsafe.py`
- Remove the exception from `ai_endpoints.md` §AI Output Boundary-Language Sampling Hook

**Acceptance Criteria**
- A test shows a failing sampling import leaves the monthly summary returned and stored

---

### BLG-BE-262 — Put a plan's prices in post-split units when a closed trade had a stock split
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Backend / Data Correctness
**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Source:** Found in the ST-54 (EPIC-03) code review, sprint execution `2026-12-29__release-v9.22` — 2026-12-29
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
After a confirmed stock split, a trade's entry price is divided by the split ratio, but the linked plan keeps the prices written before it. ST-54 corrected the planned entry stored at exit. The trade debrief still reads the plan directly (`backend/services/debrief_service.py`), so a trade entered on plan shows a large entry slippage. R achieved in the debrief and in Plan vs Reality compares the entry with the plan's pre-split stop (`backend/services/trade_r_basis.py`): a stop above the adjusted entry is ignored for the original stop, and one still below it gives a wrong R. Only a planned trade with a confirmed split is affected.

**Scope**
- Divide the plan's planned entry and planned stop by the position's confirmed split ratio before the debrief and R basis use them
- Do it in one shared place, so the debrief and Plan vs Reality cannot differ, and only for splits that took effect after the plan was created, as `exit_position` does
- Handle a plan whose price was edited after the split: nothing records when the price was last changed, so `exit_position` divides it as if it were pre-split
- Update `trade_endpoints.md` and `metrics_definitions.md` §Debrief R Achieved Against the Plan Target

**Acceptance Criteria**
- pytest: a planned trade entered on plan, then split 2:1 and closed, has an entry slippage of 0% in the debrief
- pytest: the same trade gives the same R as an identical trade with no split, in the debrief and in Plan vs Reality
- pytest: a trade with no split is unchanged

---

### BLG-BE-263 — Correct what was left behind by the shared price lookups and connection pool
**Priority:** P3 (Low)
**Type:** Backend / Documentation
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Source:** Reviewer replay test 2026-12-31 (`design-reviewer`), confirmed by reading the current code — 2026-12-31
**Effort:** XS (<0.5d)
**Provisional-Target:** TBD

**Problem**
Three leftovers of the v9.22 page-speed work. `parallel_lookups` (`backend/utils/pricing.py`) drops only `None`, but a failed sector lookup returns `(None, None)`, so the failure is shared for 30 seconds. `docs/reference/openapi.yaml` still says `GET /positions` fetches fresh prices on every call. `SFM-01` in `docs/ops/external_api_dependency_register.md`, which someone would read in an incident, still says there is no connection pool.

**Scope**
- Do not keep a failed sector lookup
- Correct the `GET /positions` description and the `SFM-01` and `MIT-12` rows

**Acceptance Criteria**
- A test shows that the request after a failed sector lookup tries again
- Both documents describe the shared prices and the pool as they are in `backend/db_pool.py`

---

### BLG-BE-264 — Make the nightly backtest give the same result for the same dates
**Priority:** P2 (Medium)
**Type:** Backend / Data Integrity
**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Source:** Comparison of nightly backtest runs 53110068860 and 53138118117 after a `BACKTEST_DRIFT_ALERT`; filing, priority and target approved by the user — 2027-01-01
**Effort:** L (~3–5d)
**Provisional-Target:** v9.24
**Found:** after merge, unknown release
**Cause:** older fault

**Problem**
Two runs on 2027-01-01, about four and a half hours apart, covered the same dates and the same 603 tickers but ended at £525,276 and £541,241. Even the 2018–2022 part changed (£32,483 and £33,254), and so did the number of "Risk-Off" exits (102 and 103). Imported total profit ranged from about £442,000 to £521,000 between 2026-12-20 and 2027-01-01. The probable cause, not yet proved, is that each run downloads eight years of prices again. `BLG-BE-60` (v7.1) only added an alert, and that alert is silent whenever the number of trades changes: the 2026-12-31 import moved by £57,419 without one. `strategy_rules.md` §8.4 cites this backtest as evidence.

**Scope**
- Prove the cause: save the prices of two runs and compare them, for tickers, the two indexes and FX
- Store past prices and add only new days, with a deliberate, recorded way to take in a split or a correction
- Alert on any change to trades that were already closed in the previous import, whatever the trade count
- State on the Strategy Benchmark page's specification how far the figures can be relied on until then

**Acceptance Criteria**
- The cause is recorded with the prices that differed
- Two runs for the same dates give the same trades and the same total profit
- A test shows that a changed past trade raises the alert even when the trade count changes, and that a normal new exit does not
- A corrected past price is taken in only through the recorded route

---

### BLG-QA-301 — Review the Playwright suite and merge the overlapping scans
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** QA / Test Automation
**Owner:** QA & Testing Owner
**Source:** User question during EPIC-02 (v9.22), filed at the user's request — 2026-12-30
**Effort:** M (~1–2 days)
**Provisional-Target:** v9.23

**Problem**
The browser suite has 1,980 tests in 206 files (run 52731347963), and nobody has checked which overlap. Four accessibility and colour specs (`accessibility-axe-scan`, `wcag22-journeys`, `coloured-button-fills`, `primary-button-solid`) take 491s, 19% of the recorded test time. Many tests check colour class names, so they break when nothing on screen has changed, as they did in ST-34 (v9.22). Removing tests saves little time on a passing run, so the main gain is easier upkeep.

**Scope**
- Give every spec file a keep, merge or remove verdict, with the canonical spec section it protects
- Merge the overlapping accessibility and contrast scans
- Replace class-name colour checks with checks of the displayed colour where the colour matters

**Acceptance Criteria**
- The verdict list covers every file in `tests/e2e/`, and the Product Owner has approved it before any test is removed
- Every page and theme scanned for accessibility before the change is still scanned after it
- The total test time before and after is recorded in the QA evidence log of the cycle that executes this item

---

### BLG-QA-302 — Run the overdue quarterly Playwright and staging re-run
**Priority:** P2 (Medium)
**Type:** QA / Test Automation
**Owner:** Director of Quality
**Source:** User request in session, after the re-run was found overdue while checking recurring duties; priority and target ruled by the user — 2026-12-30
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
`docs/testing/quarterly_playwright_staging_reseed_procedure.md` sets a quarterly re-run of the full Playwright suite and a reset, reseed and check of the staging database. Both parts were due 2026-12-22, and its Run Log has no entry after the first run on 2026-09-22. Until the re-run is done, a fault in the seed script or the staging schema could go unnoticed. `BLG-OPS-252` will prompt later runs, but does not do this one.

**Scope**
- Part 1: run `playwright.yml` on `main` by hand and record the result
- Part 2: the user approves the reset at the time, because it wipes the staging data; then run `reset-and-seed-staging.yml`
- Check the seeded tables with read-only queries, each approved by the user first
- Record both parts in the procedure's Run Log and set the next due date in every place the procedure states it
- Fix or file any real failure found

**Acceptance Criteria**
- The Run Log has a dated entry for each part, with the run links, the result, and the checked row counts against the counts the workflow reports
- The user's approval of the staging reset is recorded before the run, in the executing cycle's QA evidence log
- Every "Next scheduled run" line in the procedure gives the same new date, three months after the run
- Each real failure is fixed or has a backlog item

---

### BLG-SPEC-253 — Make Telegram the canonical alert channel and resolve DEV-ST04-01
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Head of Engineering; Infrastructure & Operations Owner
**Source:** Post-ship closure `2026-12-22__release-v9.21`, converted from the closure §6 row on `DEV-ST04-01`; owner ruling (the user, in session): Telegram is the intended channel — 2026-12-29
**Effort:** XS (<1h)
**Provisional-Target:** v9.23 (set 2026-12-31 from v9.22, `GROOM-20261231-01`, Product Owner confirmed)

**Problem**
`alerts_endpoints.md` still says that `POST /alerts/evaluate` delivers by email, and records Telegram as a deviation (`DEV-ST04-01`, P2, accepted 2026-03-20) with a target of v2.2 and a backlog reference that resolves to nothing. ADR-003 also names email. Telegram has been the only working channel since v2.1, and the app tells users so (`BLG-FE-318`, v9.18).

**Scope**
- `alerts_endpoints.md`: describe delivery as Telegram, and mark `DEV-ST04-01` Resolved, citing the ruling of 2026-12-29
- ADR-003: add a dated amendment that Telegram is the delivery channel; the background-task decision is unchanged
- Say that the stored field `email_enabled` is a historical name for the per-alert Telegram setting. Renaming it is out of scope

**Acceptance Criteria**
- `alerts_endpoints.md` states no email delivery as current or required behaviour, and `DEV-ST04-01` is Resolved
- ADR-003 carries the dated amendment

---

### BLG-SPEC-254 — Correct the currency of `initial_stop` in the positions contract
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner
**Source:** Found while reading a `GET /positions` response with the user after the EPIC-03 merge (`2026-12-29__release-v9.22`); filed with the user's approval — 2026-12-30
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
`position_endpoints.md` says the `initial_stop` field of `GET /positions` is in GBP. The API returns it in the share's native currency (USD for US, GBP for UK), as `data_model.md`, `metrics_definitions.md` and the contract's own example say. No current figure is wrong, but someone relying on that line could convert the stop twice. BLG-BE-103 (v8.9) fixed a similar stop-currency defect.

**Scope**
- Correct the `initial_stop` row in `position_endpoints.md` and add a version row
- Check that the currency given for the other stop and price fields in that table matches `get_positions_with_prices()`

**Acceptance Criteria**
- The row says native currency: USD for US, GBP for UK
- Each stop and price field in the table states the currency the code returns, with the check recorded in the QA evidence log of the cycle that executes the item

---

### BLG-SPEC-255 — Close the out-of-date DEV-01 news panel record in `screener_results.md`
**Priority:** P3 (Low)
**Type:** Spec Debt
**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Source:** Release Planning `2026-12-31__release-v9.23` §1.4c step 1d — closure `2026-12-29__release-v9.22` §6 row 8 (`docs/governance/deviation_consolidation_review_2026-12-31.md` Recommendation 1) — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
`screener_results.md` still lists `DEV-01` (P3, "news panel not displayed on the screener results page", due v3.0) as an open deviation. `Specs_Index.md` says it was resolved in v3.0 ST-07 (`BLG-FE-18`), and `src/pages/Screener.js` has a `NewsPanel`. The deviation reviews keep counting it as open.

**Scope**
- Compare the built panel with §9 News Panel
- If it matches, mark the `DEV-01` row Resolved, with the release, story and date; if not, reword the row to the gap that is left and file it

**Acceptance Criteria**
- The `DEV-01` row says Resolved with its evidence, or names the remaining gap and its `BLG-xx` item
- `Specs_Index.md` and `screener_results.md` agree

---

### BLG-SPEC-256 — State the currency or unit of every money field in the API contracts, and check it
**Priority:** P2 (Medium)
**Type:** Spec Debt
**Owner:** API Contracts & Documentation Owner; Data Model & Domain Schema Owner
**Source:** Workforce assessment 2026-12-31 (`docs/governance/workforce_assessment_2026-12-31/`), user asked for the changes to be implemented — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** TBD
**Found:** not a defect

**Problem**
Pounds, dollars and pence were mixed up in v8.9, v9.17 and v9.22. CI checks that an endpoint is documented, not that its units are, and `initial_stop` has the wrong currency in the positions contract (BLG-SPEC-254).

**Scope**
- Trace each price, stop, ATR, fee, cash, P&L and ratio field to the code that writes it, and state its unit in `docs/reference/openapi.yaml`
- A check that fails for a new money field with no unit

**Acceptance Criteria**
- Every money field in `openapi.yaml` states its currency or unit
- A planted field without one fails CI

---

### BLG-SPEC-257 — Write the financial reporting and tax-year reporting specifications
**Priority:** P2 (Medium)
**Type:** Spec Debt
**Owner:** Financial Reporting & Records Owner
**Source:** Workforce assessment 2026-12-31 (`docs/governance/workforce_assessment_2026-12-31/`), user asked for the changes to be implemented — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** TBD
**Found:** not a defect

**Problem**
The Financial Reporting & Records Owner's charter names two canonical specifications that were never written, though the tax-year report has shipped. Reviewers have nothing to check P&L, fee, FX or tax figures against.

**Scope**
- Write `docs/specs/financial_reporting.md` and `docs/specs/tax_reporting.md` from the code, with worked US and UK examples
- State what the tax-year report leaves out, HMRC share matching included

**Acceptance Criteria**
- Both files exist, and "not yet written" is gone from the role charter and the team charter
- Each figure in the tax-year report is defined, with a worked example that a test repeats

---

### BLG-QA-303 — Seed staging with fee rates as fractions, not percentages
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** QA / Test Data
**Owner:** QA & Testing Owner
**Source:** Unexpected result of the ST-91 staging run, EPIC-07 (cycle `2026-12-29__release-v9.22`) — 2026-12-30
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
Staging's settings row stores `fx_fee_rate` and `stamp_duty_rate` as 0.5. The code and `data_model.md` read both as fractions, so staging charges a 50% FX fee on US trades and would charge 50% stamp duty on UK buys. On 2026-12-30 a US buy worth £371.70 was given a £185.85 fee, and its two exits, both above the entry price, were stored as losses. The values come from `backend/test_data/seed_chart_test_data.sql` and `seed_chart_test_data.py`. Any staging check of fees, realised P&L or cash is misleading. The documented defaults are 0.0015 and 0.005.

**Scope**
- Correct both rates in the two seed files
- Correct the staging settings row, through the Settings page
- Production needs no change: a read-only query on 2026-12-30 showed 0.0015 and 0.005

**Acceptance Criteria**
- Both seed files give `fx_fee_rate` 0.0015 and `stamp_duty_rate` 0.005
- A US test buy on staging shows an FX fee of 0.15% of its value

---

### BLG-QA-304 — Stop `test_replay_router.py` breaking later tests when it imports the app first
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** QA / Test Reliability
**Owner:** QA & Testing Owner
**Source:** Found while running part of the backend suite for EPIC-07 (cycle `2026-12-29__release-v9.22`) — 2026-12-30
**Effort:** S (1-3h)
**Provisional-Target:** TBD

**Problem**
`tests/test_replay_router.py` imports `main` inside `real_database_imports()`. When no earlier test file has imported `main`, the app stays bound to the real `database` module, and later tests that expect the stubs try to reach a database. Running it before `tests/test_reports_integration.py` gives 41 failures; that file passes alone. Running the last third of the suite gave 53. The full suite passes in CI only because earlier files import `main` first, so a different CI split or a chosen subset can fail for no real reason.

**Scope**
- Make the import leave the stubbed app in place whatever the order
- Check every other test file that uses `real_database_imports()` for the same effect

**Acceptance Criteria**
- `pytest tests/test_replay_router.py tests/test_reports_integration.py` passes
- Each other test file that uses `real_database_imports()` passes when run directly before `tests/test_reports_integration.py`

---

### BLG-QA-305 — Make a failing Jest check block a merge
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** QA / CI
**Owner:** QA & Testing Owner; Infrastructure & Operations Documentation Owner
**Source:** Product Owner review of PR #2645, EPIC-07 (cycle `2026-12-29__release-v9.22`) — 2026-12-30
**Effort:** S (1-3h)
**Provisional-Target:** TBD

**Problem**
"Jest unit tests (src/)" is not a required check on `main`, so a pull request can merge while it fails. ST-94 moved the page colour token check from pytest, which is required, to Jest, so a page that breaks light-theme readability no longer blocks a merge. The Jest workflow runs only when certain paths change, so making it required as it stands would leave other pull requests waiting for a check that never reports.

**Scope**
- Make the workflow report a result on every pull request, skipping the tests when no relevant path changed
- Ask the repository owner to add the check to the required list for `main`

**Acceptance Criteria**
- A pull request that changes no frontend path shows the check as passed or skipped and can merge
- A pull request with a failing Jest test cannot merge

---

### BLG-GOV-453 — Name the defect table and the evidence-log check in the governance prompts
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance
**Owner:** Head of Specs Team
**Source:** Both reviews of PR #2645, EPIC-07 (cycle `2026-12-29__release-v9.22`) — 2026-12-30
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`post_ship_closure.md` STEP 6 tells the engine to read only the last row of `velocity_metrics.md` and does not mention the Accepted Defects per Release table that ST-95 added, so a closure can miss its row. `execution_prompt.md` §9.2 lists what `check_execution_state_consistency.py` checks and leaves out the evidence-log rule that ST-97 added.

**Scope**
- Add the table to STEP 6 of `post_ship_closure.md`
- Add the evidence-log rule to §9.2 of `execution_prompt.md` and to its appendix where the script is described
- Follow the governance file edit checklist (`CLAUDE.md` §6)

**Acceptance Criteria**
- STEP 6 tells the engine to add the release's row to Accepted Defects per Release
- §9.2 names the evidence-log rule and what makes a log pass

---

### BLG-GOV-454 — Review the release seating method (Release Planning §1.4c) as one rule
**Priority:** P2 (Medium)
**Type:** Governance / Prompt change
**Owner:** Head of Specs Team; PMO Lead; Product Owner
**Source:** Lifecycle audit `AUD-2026-12-31` improvement AUD-2026-12-31-002 (approved by the user in session) — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
`release_planning_prompt.md` §1.4c decides which backlog items a release takes. It took a lessons-learnt patch in 6 of the last 8 releases (v2.72, v2.74, v2.76, v2.78, v2.81, v2.83), each adding a step or a check, and no design review. The already-met check is now stated twice, and the question of a build-share floor (v9.22 closure Carry-Forward #2) is still open.

**Scope**
- Review §1.4c and its appendix wording as one method, and rewrite it if the review calls for it (CLAUDE.md §6 checklist)
- Put the build-share floor question to the Product Owner

**Acceptance Criteria**
- Steps 0 to 2 are one ordered table, each with its reason and the patch it came from
- The already-met check is stated once and applies to every step
- The Product Owner's decision on a build-share floor is recorded, with its date
- A dry run on the v9.22 pool seats the same items, or each difference is explained in the QA evidence log of the cycle that executes this item

---

### BLG-GOV-455 — Replace the Base44 role, merge the two QA roles and fold the Facilitator into the PMO Lead

> ✅ COMPLETE — 2026-12-31. The user approved all three changes. Frontend Engineer replaces the Base44 role; QA Lead is merged into QA & Testing Owner, which now reports to the Director of Quality; Facilitator is merged into PMO Lead. Recorded in team charter §11.5.

**Priority:** P2 (Medium)
**Type:** Governance / HR
**Owner:** Director of HR; Head of Specs Team
**Source:** Workforce assessment 2026-12-31 (`docs/governance/workforce_assessment_2026-12-31/`), user asked for the changes to be implemented — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** TBD
**Found:** not a defect

**Problem**
The Base44 Frontend Prompt Owner's job ended when the engine began building the frontend (default since 2026-03-26), and no role is chartered to write React. QA Lead and QA & Testing Owner overlap with the Director of Quality. The Facilitator owned no story in the six months to 2026-12-31 and submits no ideas, so it meets both conditions of team charter §11.3.

**Scope**
- Get the user's decision on each of the three changes (team charter §11.4)
- Charter a Frontend Engineer and a Test Engineer; remove the old charters with a redirect note
- Update the engine prompts that name the old roles (CLAUDE.md §6 checklist), and move their open backlog items

**Acceptance Criteria**
- The user's decision on each role is recorded in team charter §11.5
- No engine prompt or open backlog item names a removed role
- `scripts/check_charter_references.py` passes

---

### BLG-GOV-456 — Run the money-rules check when a stop or money story is built
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance Process
**Owner:** Head of Specs Team
**Source:** Session review of the 2026-12-31 workforce changes during `run sprint` EPIC-05, v9.23, approved by the user in session — 2027-01-01
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24

**Problem**
The separate reviewers run only at EPIC sign-off (`execution_prompt.md` §5.3). In EPIC-05 of v9.23 the money-rules reviewer found that ST-72 let stop-lowering advice through only after all eight stories were marked done. The finished story had to be reopened and the EPIC needed three rounds of review. A check on the story itself would have found the fault while it was being built.

**Scope**
- Require the `money-rules-checker` on a story whose diff matches the rule in `scripts/check_independent_signoff.py` (`needed_reviewers`), before the story is marked done
- Record the story-level review beside the EPIC ones, without letting it stand in for the EPIC review
- Apply the CLAUDE.md §6 checklist to each prompt changed

**Acceptance Criteria**
- A story whose diff touches stops, prices or money cannot be marked done without a recorded money-rules review of its commit (test)
- A story that touches none of these needs no such review (test)
- The EPIC sign-off still refuses a review that does not cover the final code (existing test passes)

---

### BLG-GOV-457 — Record the real length of each review
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Governance Process
**Owner:** Director of HR
**Source:** Session review of the 2026-12-31 workforce changes during `run sprint` EPIC-05, v9.23, approved by the user in session — 2027-01-01
**Effort:** XS (<1h)
**Provisional-Target:** v9.24

**Problem**
`.claude/hooks/record_review.py` takes a review's start from the first timestamp in the agent's transcript. The transcript can open with attachment lines carried over from the main session with their older time. In EPIC-05 of v9.23 the first four records all start at 22:21:54, and a review of about 4 minutes is recorded as 1,278 seconds. The scorecard's median review time is therefore too long.

**Scope**
- Take the start from the agent's first prompt, not from a carried-over attachment line
- Correct `started` and `seconds` in the v9.23 records where the transcript still exists, or mark them as unreliable

**Acceptance Criteria**
- A test transcript that opens with older attachment lines gives the time from the first prompt to the last entry
- `scripts/workforce_scorecard.py` shows no v9.23 review time based on a carried-over start

---

### BLG-FE-385 — Open Positions on the decision-first table and remember the chosen view
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R1 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
Positions opens on cards (`Positions.js:41`), although `positions.md` §Table View says the table is the default. The urgency caption, "To stop", "Action needed" and the Strategy Compliance panel show only in the table, so the decision-first work of v9.16 and v9.17 is behind a toggle. The chosen view is not remembered. A card for a position in grace shows its stop in red without saying it is not enforced. The user decided on 2026-12-31 that desktop opens on the table and the last choice is remembered.

**Scope**
- Open on the table on desktop when no choice is stored; store the last choice and reopen on it
- State in `positions.md` which view opens on a phone, where the table already becomes cards
- On the Grid View card, say "Not enforced (grace)" for an in-grace stop, as the table does
- Update the Playwright specs that rely on the card view opening first

**Acceptance Criteria**
- With no stored choice, Positions opens on the table at desktop width (Playwright)
- After choosing cards and reloading, cards show (Playwright)
- An in-grace card does not show its stop as enforced (Playwright)
- `positions.md` states the default and the stored choice

---

### BLG-FE-386 — Make the Dashboard Screener Hits card count only today's new signals
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Head of Engineering
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R2 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
The card counts every signal with status "new", whatever its date, and labels the count "new signals today" (`ScreenerHitsCard.js:10,25`). "Due today" on the same page filters by date. On staging on 2026-12-31 the card said 2 while "Due today" listed none and the Signals page said 0. The card also opens the Screener, although it counts signals.

**Scope**
- Use the same date filter as the Today list (`TodayList.js:216`), from one shared function
- Link the card to Signals, or record in `dashboard.md` why it opens the Screener

**Acceptance Criteria**
- With only older "new" signals, the card shows its empty state and matches "Due today" (Playwright)
- With N new signals dated today, both show N (Playwright)
- `dashboard.md` states the filter and the link

---

### BLG-FE-387 — Give Trade Entry's two "Fill Price" fields different names
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R3 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
Trade Entry labels two fields "Fill Price": the entry price, which sets the stop and the size, and the optional broker fill, which is used only for slippage (`TradeEntry.js:633,649`). A user who mixes them up gets the wrong stop and size, or loses the slippage figure.

**Scope**
- Choose two distinct labels, and add a short hint to the optional field saying it is used only for slippage
- Update the field's error message, `position_form.md`, the glossary if needed, and the tests

**Acceptance Criteria**
- No two fields on Trade Entry share a name (Playwright)
- The optional field says what it is used for (Playwright)
- `position_form.md` uses the new labels

---

### BLG-FE-388 — Show the real fee rate in cost breakdowns and limit fee rates in Settings
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R4 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
The exit dialog and Trade Entry always print "FX Fee (0.15%)" but calculate with the rate in Settings (`ExitModal.js:539`, `TradeEntry.js:927`). Settings asks for a fraction and neither it nor the API request model sets a limit (`Settings.js:336-357`, `requests.py:52-53`). Typing 0.15 for 0.15% would charge 15% and store wrong P&L and cash. Staging, seeded with 0.5 (`BLG-QA-303`), shows "FX Fee (0.15%) −$137.38" on a $274.76 exit. Production held the correct rates on 2026-12-30.

**Scope**
- Build the fee label from the rate used in the calculation, on both forms
- Refuse an implausible stamp duty or FX fee rate in Settings and in the API, with a message that says how to fix it
- Decide whether Settings should take a percentage instead of a fraction; stored values stay fractions

**Acceptance Criteria**
- With a rate of 0.002, both forms show 0.2% (Playwright)
- A rate of 0.15 is refused by Settings (Playwright) and by the API (pytest)
- The limits are stated in the Settings page spec and the API contract

---

### BLG-FE-389 — Name the month of the signals shown, and warn when they are old
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R5 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
The Signals header takes the month from today's date, not from the signals (`Signals.js:197,218`). On staging it read "Signals for December 2026" above signals dated 10 April. The real date is in small text below, and nothing warns that the signals are old. The Screener has a stale-results badge.

**Scope**
- Take the month from the latest signal date
- Show a stale badge, as the Screener does, once the signals are older than a stated limit

**Acceptance Criteria**
- With April signals viewed in December, the header names April and the stale badge shows (Playwright)
- With current signals there is no badge (Playwright)
- `signals.md` states the limit

---

### BLG-FE-390 — Say "not enough history" instead of "At Peak" or a 0% drawdown
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R6 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
With no portfolio history, the Risk Dashboard says "🎉 At Peak" beside a peak of £0.00 (`DrawdownSummary.js:42`), and Performance shows a 0.0% maximum drawdown above a chart that shows a drawdown (`analytics_service.py:199`). Missing data reads as good news. Seen on staging, which has no portfolio snapshots.

**Scope**
- Return and show "no history" separately from a real zero, for the current drawdown, the peak value and the maximum drawdown
- Use the same wording on both pages

**Acceptance Criteria**
- With no portfolio history, neither page shows a drawdown figure or "At Peak" (Playwright, pytest)
- With history and no fall, the current zero-drawdown display is kept
- The API contract states the no-history value

---

### BLG-FE-391 — Open Performance on All Time, start its chart at the first trade, and shorten the page
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R7 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** v9.23

**Problem**
Performance opens on Last Month (`Performance.js:90`), but analytics needs 10 trades in the period, so it usually shows "Not enough trades" twice. On All Time the page is 10,276 px, about 11 screens. The growth chart then starts in January 2020 whatever the first trade date (`Performance.js:68`), and its axis has no year. The user decided on 2026-12-31 that the page opens on All Time.

**Scope**
- Default the period to All Time; a `?period=` link still wins
- Start the All Time growth chart at the first trade, and show the year when the range crosses years
- Design pass: which analytics blocks start collapsed or move, so that the page is shorter
- Coordinate with `BLG-FE-301`, which covers the duplicate "Not enough trades" block

**Acceptance Criteria**
- With no `period` in the link, Performance opens on All Time (Playwright)
- The All Time chart starts at the first trade and shows years when needed (Playwright)
- The design record states a page-length target for All Time at 1440 px, and the page meets it
- `performance.md` states the default

---

### BLG-FE-392 — Remove the repeated figures below "Due today" and collapse What's New
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Head of UX & Design; Product Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R8 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** M (~1–2d)
**Provisional-Target:** v9.23

**Problem**
Below "Due today", the Dashboard shows the grace count in three cards. On a phone the page is 2,874 px, about 3.4 screens, and What's New is its longest block and always open. The 2026-11-17 review (§14.3) recommended one status strip and What's New on one line; neither was built.

**Scope**
- Show each figure once below "Due today"
- Collapse What's New to one line that opens on request
- Design together with `BLG-FE-380` (value, change and cash line) and `BLG-FE-355` (layout shift), which change the same part of the page

**Acceptance Criteria**
- The grace count appears once below "Due today" (Playwright)
- What's New is one line until opened (Playwright)
- `dashboard.md` describes the new layout

---

### BLG-FE-393 — Keep the Watchlist actions in view at desktop width
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R9 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
At 1440 px the Watchlist table is wider than its container, so the Actions column (Keep, Research, Add to Position) is off the right edge until the user scrolls the table sideways. Nothing shows that it is there.

**Scope**
- Fit the table by merging or dropping columns, or keep the Actions column fixed in view

**Acceptance Criteria**
- At 1440 px every row's actions are visible without scrolling sideways (Playwright)
- The Watchlist page spec states the column set

---

### BLG-FE-394 — Replace internal wording on Performance
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R10 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
Performance still shows internal terms: the heading "Arc 5 Signal Compliance" (`Arc5ComplianceSection.js:108`), the value "regime gate", and "Run `python import_backtest.py`" (`StrategyBenchmark.js:253`). The user cannot act on them from the app.

**Scope**
- Give the section a plain heading and the rule breaches readable names
- Replace the command with a plain statement that no backtest has been imported
- Update `analytics.md` §19 and any test that uses the old text

**Acceptance Criteria**
- None of the three texts appears on Performance (Playwright)
- `analytics.md` uses the new heading

---

### BLG-FE-395 — Hold back Key Insights' claims until there are enough trades
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Metrics Definitions & Analytics Owner; Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R11 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** TBD

**Problem**
Key Insights says a positive average "means your strategy has an edge" and "✅ Great discipline" on 16 closed trades (`KeyInsightsCard.js:25,47`). The Dashboard says 20 are needed to judge results. The exported report repeats the wording (`AnalyticsSection.js:104`).

**Scope**
- Below the 20-trade threshold, state the figures without a conclusion and say how many more trades are needed
- Reword the conclusions so that they describe results, not praise
- Apply the same text to the export

**Acceptance Criteria**
- With 16 trades, neither the page nor the export claims an edge or good discipline (tests)
- At 20 or more trades, the ruled wording shows (tests)

---

### BLG-FE-396 — Stop the "Ask the AI" button covering Positions cards on a phone
**Priority:** P3 (Low)
**P3-tier:** parked
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner
**Source:** Site review by the Head of UX & Design and the Product Owner, finding R12 (`docs/ux/site_review_2026-12-31.md`), priority confirmed by the user — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
At 390 px the floating "Ask the AI" button sits over the position cards and hides part of their content. If the 2027-01-03 AI usage review (`BLG-GOV-382`) retires the chat, this item can be closed.

**Scope**
- Use a smaller button, or place it where it covers no card text or control at phone width
- Check Signals, which has the same button

**Acceptance Criteria**
- At 390 px, every card's text and buttons on Positions and Signals can be brought clear of the button by scrolling, including the last card (Playwright)

---

### BLG-FE-397 — Move the four notification-page gradient cards to the `app-card` token
**Priority:** P3 (Low)
**Type:** Frontend / Design system
**Owner:** Head of Engineering; Head of UX & Design
**Source:** Follow-up to `BLG-FE-304`, found while confirming it was complete; filed at the user's request — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** TBD

**Problem**
`design_system.md` §Semantic Colour Tokens rule 7 says a themed page card uses `bg-app-card`, not a dark gradient. Four cards still use one: `NotificationPreferences.js:131`, `NotificationsHistory.js:161`, `AlertThresholdsSection.js:287` and `CustomPriceAlertsSection.js:298`. `BLG-FE-304`'s check missed them because their classes are in a different order. The automated accessibility scan can't judge text contrast over a gradient, and the 2026-12-14 triage lists 14 to 17 such nodes on each page in each theme.

**Scope**
- Replace the gradient with `bg-app-card` on the four cards, and use `border-app-line` where a border pair remains
- Add the Notification Preferences and Notifications History scans to the strict contrast list once they show no undecided page content
- Update their rows in `docs/testing/axe_incomplete_contrast_triage.md`. This completes part of `BLG-FE-358`

**Acceptance Criteria**
- `grep -rn "from-white dark:from-slate-900" src/` returns 0 matches
- Both pages' axe scans pass in light and dark themes and are strict, or the reason one is not is recorded in the triage file
- Any text pair measured below 4.5:1 is fixed

---

### BLG-FE-398 — Make a new trade plan find its watchlisted signal
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Source:** Reviewer replay test 2026-12-31 (`money-rules-checker`), confirmed by reading the current code — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24
**Found:** after merge, unknown release
**Cause:** older fault

**Problem**
When a plan is started without "Plan this", `src/pages/TradePlan.js` looks for a watchlisted signal but reads `res.data`, while `GET /signals` returns a bare list. The lookup is always empty, so the thesis and stop are never pre-filled this way. The tests hide it because their mock returns `{data: [...]}`. The match also ignores the market, so once the lookup works a UK stop in pounds could fill a US plan for the same letters.

**Scope**
- Accept the bare list, as the `signal_id` lookup beside it does
- Match the market as well as the ticker
- Give the tests the response the API really returns

**Acceptance Criteria**
- A plan started for a ticker with a watchlisted signal shows its Signal Context and stop
- A UK signal never fills a US plan with the same ticker letters
- Both are covered by a Playwright test that uses a bare-list response

---

### BLG-FE-399 — Stop new plans saying "Regime off" for every signal
**Priority:** P2 (Medium)
**Type:** Frontend / UX
**Owner:** Frontend Specifications & UX Documentation Owner; Data Model & Domain Schema Owner
**Source:** Reviewer replay test 2026-12-31 (`money-rules-checker`), confirmed by reading the current code — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.24
**Found:** after merge, unknown release
**Cause:** older fault

**Problem**
`buildSignalPrePopulation` (`src/components/trades/SignalContextPanel.js`) writes "Regime on" or "Regime off" from `signal.regime`, but the `signals` table does not store a regime, so the thesis always says "Regime off" while the entry rationale says "regime on". The same file labels the 50-day average deviation (`price_vs_50d_ma`, also not stored) as "200-day MA".

**Scope**
- Take the regime from where it is recorded for the signal's run, or leave the sentence out when it is not known
- Correct the moving-average label, or remove the field if it is never filled

**Acceptance Criteria**
- A pre-filled plan never states a regime the app does not know, and its thesis and rationale agree
- No label names a 200-day average for a 50-day figure

---

### BLG-FE-400 — Say in the Positions stop tooltip that an in-grace stop is held
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Frontend / UX
**Owner:** Head of UX & Design
**Source:** Product review of EPIC-05, v9.23 (PR #2767), approved by the user in session — 2027-01-01
**Effort:** XS (<1h)
**Provisional-Target:** v9.24

**Problem**
For a position in its grace period, the "How this stop was set" tooltip on Positions says "Not recalculated since recalculation tracking began." (`StopProvenance.js:77`), even when the position was opened this week. From v9.23 the briefing and chat say that the stop is its initial stop, held during the grace period (ST-74). The same stop is described in two ways, and the tooltip can read as if an update was missed.

**Scope**
- For an in-grace position with no `stop_calculated_at`, show that this is the initial stop, held during the grace period, with the day count used elsewhere on Positions
- Keep today's wording after grace, and the line that the stop is tracked but not enforced
- Update `positions.md` (per-row tooltip) and `tests/e2e/stop-cell-provenance.spec.js`

**Acceptance Criteria**
- An in-grace position with no recalculation time shows the held wording and not "Not recalculated since recalculation tracking began." (Playwright)
- A position past grace with no recalculation time still shows today's wording (Playwright)
- The day count matches the GRACE badge on the same row (Playwright)

---

### BLG-OPS-254 — Run the stop health check after each deploy again
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Operations / Monitoring
**Owner:** Infrastructure & Operations Owner
**Source:** Delivery verification `2026-12-29__release-v9.22`; filing, priority and target approved by the user — 2026-12-31
**Effort:** XS (<1h)
**Provisional-Target:** v9.23

**Problem**
`post-deploy-stop-health.yml` checks that every open position past its grace period has a stop. It should run after each production deploy, but it waits for a workflow called "Deploy to GitHub Pages", which was renamed "Deploy front end" on 2026-12-18 (`1d9d1fc55`). It has not run after a deploy since. Its weekday scheduled run still works, but on 2026-12-30 it failed because the API answered HTTP 429 to the wake-up call, which the script does not retry (run 52780311011).

**Scope**
- Trigger the check on "Deploy front end"
- Test that every workflow name in a `workflow_run` trigger matches a real workflow
- Retry a 429 during the wake-up, as a timeout or a 502 is retried now

**Acceptance Criteria**
- The new test fails on the old workflow name and passes on the new one
- A test shows that a 429 during the wake-up is retried
- After the merge, one run started by a deploy finishes on `main`; its run ID is in the QA evidence log of the cycle that does the work

---
### BLG-OPS-255 — Bring pull-request runs of the backend tests back under 5 minutes
**Priority:** P3 (Low)
**P3-tier:** next
**Type:** Operations / CI
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Source:** Post-ship closure `2026-12-29__release-v9.22` STEP 12.9 (CI Check Review), sustained overrun; agreed by the Director of Quality (the user, in session) — 2026-12-31
**Effort:** S (~0.5d)
**Provisional-Target:** v9.23

**Problem**
4 of the last 10 successful `ci-tests.yml` pull-request runs took over the 300s limit (304s, 336s, 338s and 365s; median 287s). In three of them the first job waited 72 to 107 seconds for a runner. The fourth started after 11 seconds, but part 1 of the suite took 211 seconds against 143 for part 3. Without the first wait, all four would have been under the limit. `BLG-OPS-250` split the suite and does not cover either cause.

**Scope**
- Refresh `tests/part-durations.json` so the three parts take similar times
- Find out why jobs wait for a runner, for example how many jobs one pull-request push starts at once, and reduce it
- Do not raise the limit in `docs/ops/ci_pipeline_baseline.md` §8.2

**Acceptance Criteria**
- Fewer than 3 of 10 consecutive successful pull-request runs of `ci-tests.yml` take over 300s, recorded with run IDs in the executing cycle's QA evidence log
- The slowest part's test step is within 20% of the mean on 3 runs
- No test is dropped: the collected count is the same before and after

---

### BLG-OPS-256 — Prepare database migrations in one tested workflow that the user approves
**✅ COMPLETE — 2027-01-01 (approved by the user in session): all three acceptance criteria are met. (1) The production login is a secret of the protected `production-database` environment, and the run checks the protection and its own approval before any change. (2) `20270101_001_describe_us_earnings_calendar.sql` went through the trial (applied, undone, applied again), staging (run 53189392309) and production (run 53189549921, approved by the user), and a read of production confirmed it. (3) The user signed the security review on 2027-01-01. Scheduled jobs use the `scheduled_jobs` login, and the Render key is limited by permission. `scripts/check_migration_route.py` and `CLAUDE.md` §2 keep later work on this route. `BLG-OPS-258` covers schema changes at startup.**
**Priority:** P2 (Medium)
**Type:** Operations / Infrastructure
**Owner:** Infrastructure & Operations Owner; Data Model & Domain Schema Owner; Cybersecurity & Trust Lead
**Source:** Workforce assessment 2026-12-31 (`docs/governance/workforce_assessment_2026-12-31/`), user asked for the changes to be implemented — 2026-12-31
**Effort:** L (~3–5d)
**Provisional-Target:** TBD
**Found:** not a defect

**User decision (2026-12-31):** approved. Migrations go through one tested workflow, and the user approves each production run. Nothing is built before the security review is signed.

**Security review (2027-01-01):** signed by the user, with conditions. The controls are in `docs/ops/database_migration_governance.md` §6.3. The workflow, the scheduled jobs' login script and their tests are built. The item stays open until the account settings are in place and one migration has gone through all three stages.

**Problem**
About 25 delegations between October and December 2026 asked the user to paste SQL into the database editor or run a database action, and about 27 asked for a dashboard or account action. Pasting is slow and has no tested rollback.

**Scope**
- Security review of the credentials and of the approval step, before anything is built
- A workflow that tries a migration on a throwaway database, then staging, then production, each production run approved by the user
- A read-only Render token for deploy and job status, created by the user

**Security conditions for the review to confirm**
- The credential that can change the production schema is stored only in a protected GitHub environment that needs the user's approval, never as a repository-wide secret. Otherwise a workflow on another branch could use it without approval
- Scheduled jobs use a separate login that can read and write rows but not change the schema
- The production step stops if the environment is missing or has no required reviewer: GitHub creates a missing environment without protection, and required reviewers on the free plan work only while the repository is public
- The run applies only a migration file already merged to `main`, shows its text and checksum before approval, and runs it in one transaction with a lock timeout
- A backup newer than the last schema change is confirmed first
- The Render token cannot be limited to reading on Render's side as far as this item knows: check that, and if so do not store it where a pull request can use it

**Acceptance Criteria**
- No production run is possible without the user's approval of that run
- One migration has gone through all three stages with its rollback tested
- The security review is recorded with the Cybersecurity & Trust Lead's sign-off

---

### BLG-OPS-257 — Retry the nightly backtest import when the API refuses it for a moment
**Priority:** P3 (Low)
**Type:** Operations / Reliability
**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Source:** Nightly backtest failure of 2027-01-01 (run 53110068860); filing approved by the user — 2027-01-01
**Effort:** XS (<1h)
**Provisional-Target:** v9.24

**Problem**
The nightly backtest computed its results, but the access layer in front of the API answered the upload with HTTP 429 and a "Just a moment…" check page. `import_backtest.py` stops at the first refusal, so the whole night's work was lost and the benchmark data stayed a day old. The stop health check met the same 429 on 2026-12-30 (`BLG-OPS-254`).

**Scope**
- Retry the import after a 429, 502, 503 or timeout, with a growing wait and a fixed limit; share the retry with `BLG-OPS-254` if that is built first
- Do not retry other errors, a failed data check included
- Look at why the access layer challenges our own scheduled jobs, which already send its secret header, and record the answer

**Acceptance Criteria**
- A test shows that an import refused with a 429 and then accepted succeeds, and imports once
- A test shows that it gives up after the limit and the job still fails and alerts
- The reason for the challenge is recorded in this item, or in a follow-up item if it needs an access-layer change

---

### BLG-OPS-258 — Stop the API changing the database schema when it starts
**Priority:** P3 (Low)
**Type:** Operations / Infrastructure
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Source:** Security review for `BLG-OPS-256`, signed by the user — 2027-01-01
**Effort:** L (~3–5d)
**Provisional-Target:** TBD
**Found:** not a defect

**Problem**
Many `ensure_*` functions in `backend/database.py` create or alter tables, a good part of them when the API starts. Those changes follow a deploy, not the approved migration workflow, and they are the reason the API needs a login that can change the schema.

**Scope**
- Move new schema changes to migration files; decide what to do with the existing functions, including for a new or test database
- Then give the API a login that reads and writes rows only

**Acceptance Criteria**
- A test fails if a new function in `backend/` changes the schema
- The API starts and its tests pass with a login that cannot change the schema

---
