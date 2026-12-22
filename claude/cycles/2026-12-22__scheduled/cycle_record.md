**Owner:** Head of Specs Team
**Class:** Operational Record (Class 3)
**Status:** Complete
**Last Updated:** 2026-12-22

---

# Cycle Record — Roadmap Rebalance `2026-12-22__scheduled`

Working record for STEPS 2–8.5 (STEP 0.C: one labelled section per step). Run tier: **Standard**.

## STEP 2 — Re-Validation

**Active initiatives:** 0 (21st consecutive cycle). No initiative to classify 🔥/⚠/❌.

**Strategy Proximity Scores / CPS:** N/A — no active initiatives. Prior cycle CPS: N/A (`2026-11-18__scheduled`). Delta: N/A. No Strategy Drift Alert.

### Horizon Review

Operating mode note applies (STEP 2.3, v9.20): Now holds the Phase 4 programme plan (stages 1–4 shipped; access-remedy row open until `BLG-SEC-48` switch-on), Next (Arcs 1–2) is complete, and every Later/Gated pre-condition was re-checked against current data:

- **SI-02 (Arc 5):** live production read 2026-12-22 through the read-only Supabase MCP server (queries shown to the user first). Closed trades 26; condition (1) by the canonical §2.4 query **0**; by the corrected `th.position_id` join **5**. NOT MET under either (threshold 20). The join defect is recorded in `current_roadmap.md` §5 and filed as `BLG-SPEC-249`. Conditions (2)/(3) not re-queried (condition (1) blocks).
- **SI-04, SI-05 Phase 2, PO-02–PO-04:** depend on SI-02 or on journal/plan volume — unmet.
- **Arc 6 (PS-01–PS-05):** gates 50–100 trades with plans or 12–18 months of history; 26 closed trades — unmet.
- **Other deferred:** Multi-Portfolio, Mobile App, the Prometheus metrics endpoint — re-confirmed deferred by ST-45 (v9.15); no change.

No Later→Next or Next→Now movement warranted. Extended-tier Now→Next check: not applicable (Standard tier).

## STEP 2.4 — Product Value Ratio

Window v9.16–v9.20: U=75, G=19, D=69, P=4, total 167 → **0.449, Advisory**, 3rd consecutive Advisory reading (0.307 → 0.355 → 0.449). Sustained-Advisory clause **applies**: ≥ 1 build-and-ship U-item at v9.21. Effort-weighted 0.604 (U 84.3 of 139.5 days; 167/167 weighted; diagnostic only). Source: changelog tags via `scripts/compute_rebalance_diagnostics.py`; effort weights via the script's own helpers from a scratch driver (window not in `WINDOWS`; script not edited).

## STEP 3 — Backlog Health

372 active items before this run. Structural heuristic, script-assisted (`scan_backlog_gate_conditions.py --as-of 2026-12-22 --json`): **A 279 (75.0%) · T 5 · D 23 · L 65**. Date-lapsed: none. Gating item already shipped (12, scanner flag — Release Planning §1.3a re-checks): `BLG-FEAT-26/31/33/34/62`, `BLG-FE-71/90`, `BLG-OPS-24/76/91`, `BLG-GOV-144`, `BLG-QA-75`. Known non-gate date review due: `BLG-OPS-53` (review-by 2026-11-22 passed — `groom backlog` to re-read). Tags: 122 open items still carry Provisional-Target v9.20 (reported by `GROOM-20261222-01`); obsolete/duplicate tagging: the 13 open BLG-AI §13.2 check items (ruling filed as `BLG-AI-47`). STEP 8.0.5 candidate pre-clean: all candidates named below open in `backlog.md`; none archived.

## STEP 4 — Ideas

### Gate-Condition Re-Check

No loaded idea is parked; no park rationale references a backlog item. Nothing to re-check.

### Classification (Product Owner, the user in session, accepting the proposed classification)

All 23 submissions from `IW-20261222-01`: 📋 Backlog (22 ungated, 1 gate-conditional). 0 Advance, 0 Park, 0 Reject. Consolidated per §4.2's Idea Consolidation convention (shared scope or shared target):

| Backlog item | Contributing ideas |
|--------------|--------------------|
| `BLG-FEAT-105` | product-owner-01, head-of-engineering-01, backend-engineering-01 |
| `BLG-FEAT-106` | head-of-ux-01, metrics-01 |
| `BLG-FE-364` | base44-frontend-01, data-model-01 |
| `BLG-GOV-439` | finops-01, challenger-01 |
| `BLG-QA-293` | director-of-quality-01, qa-lead-01 |
| `BLG-FE-365`, `BLG-AI-47`, `BLG-SPEC-250`, `BLG-GOV-440`, `BLG-OPS-243` (gated on `BLG-SEC-48`), `BLG-GOV-441`, `BLG-QA-294`, `BLG-GOV-442`, `BLG-OPS-244`, `BLG-GOV-443`, `BLG-QA-295`, `BLG-GOV-444` | one idea each (frontend-specs, ai-compliance, api-contracts, challenger-02, cybersecurity, director-of-hr, financial-reporting, head-of-specs, infra-ops, pmo-lead, qa-testing, strategy-owner) |

### Idea Participation Check

22 of 22 roles submitted; 21 submitted 1 instead of 2 (innovation-debt note; §10 permits it in `standard` mode). Build-and-ship candidates: 5 (one per user-facing role).

### STEP 5 Debate Queue

| Idea ID | Status |
|---------|--------|
| — | Queue empty — no debates required |

Advancing to STEP 5: 0. Queue rows: 0. Counts match.

## STEP 5 — Debate

Queue empty — no debates required. No PoG issued.

## STEP 6 — Scoring

No surviving candidates; `claude/scoring/scored_initiatives.md` not rewritten (nothing to score).

## STEP 7 — Workforce Economics

See `claude/roadmap/workforce_capacity.md` § "Rebalance 2026-12-22__scheduled". Skill-Silo 55.6% pooled (6th reading above 40%; sustained-failure clause applies); cross-role max 5.9% raw (no advisory); ready-pool gap 101.05 days, 4 consecutive increases → STEP 7.3 mandatory review fired.

## STEP 8 — Final Decisions

- **Initiatives:** no change (0 active). Valid no-change outcome; DL-091 records it.
- **STEP 8.0 Production Correctness Fast-Track:** `BLG-OPS-238` (P1, production missing earnings/sector/gap-risk data) → v9.21 Now section. No other P0/P1 correctness or security item.
- **Skill-Silo Alert:** pull-forward candidates `BLG-FEAT-105`, `BLG-FEAT-106` (ungated, open, build-and-ship) — committed. Reading 55.6%, direction improved, 6 consecutive above ceiling.
- **Cross-Role Workload Balance:** no advisory (5.9%).
- **Ready-pool (STEP 7.3):** mandatory review → option (b) P3 sub-tiering, DL-092, `BLG-GOV-439`. Runway N/A — pool growing.
- **⚠ §13-adjacent expiry (STEP 8.1.5):** `BLG-FEAT-55` / `BLG-SPEC-65` / `BLG-SPEC-66` remain gated on an unopened §13 chat-persistence review (first flagged 2026-09; >2 cycles). Strategy Rules & System Intent Owner: "still not ready, re-check next cycle — the 2027-01-03 AI usage review (`BLG-GOV-382`) decides whether chat is kept at all."
- **STEP 8.1:** Option (a) — v9.21 section added (11 items).
- **Displacement candidate:** none (no initiatives). Displacement Debt Register unchanged.
- **STEP 8.2:** 11 items verified active, 0 excluded.

## STEP 8.5 — Write Plan (verified)

| # | File | Change | Trace |
|---|------|--------|-------|
| 1 | `claude/roadmap/current_roadmap.md` | Header; Last rebalance; v9.21 section; SI-02 block live reading | A (DL-091) |
| 2 | `claude/roadmap/decision_log.md` | Append DL-091, DL-092 | A |
| 3 | `claude/roadmap/workforce_capacity.md` | Append STEP 7 section; header | A (STEP 7) |
| 4 | `claude/backlog/backlog.md` | 20 new items; banners on `BLG-GOV-200`, `BLG-GOV-438`; header | A (STEP 4, 8, 11) |
| 5 | `claude/ideas/ideas_register.md` | 23 rows → Promoted-Backlog | A (STEP 4.2) |
| 6 | `claude/roadmap/product_value_ratio_history.md` | Row + sparkline | STEP 2.4 |
| 7 | `claude/roadmap/role_share_history.md` | v9.18–v9.20 rows, breakdowns, rolling line | STEP 7.2 |
| 8 | `claude/economics/skill_silo_history.md` | Row (by script) | STEP 7.1 |
| 9 | `claude/cycles/2026-12-22__scheduled/*` | Cycle artefacts, meta-review | STEP 1, 10, 11 |
| 10 | `.claude_current_state.json` | Rebalance keys | STEP 12 |

All in §4 write scope. Register row check: no `Advancing` rows. BLG-ID collision check: highest IDs read across `backlog.md` and `backlog_archive.md` before assignment (FEAT-104, FE-363, SPEC-248, GOV-438, OPS-242, QA-292, AI-46). STEP 9.0: additions 0 ≤ kills 0.

## Submission Details (IW-20261222-01)

Full template fields per `claude/system/idea_template.md`, one block per submission.

#### IDEA-ai-compliance-20261222-01 — Fold the 13 open §13.2 output-check items into the BLG-AI-43 sentence-and-clause rebuild and close the ones it subsumes

- **Submitted by:** AI Compliance & Governance Officer · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** 13 open items (BLG-AI-32/33/34/36–41/43–46) each patch one phrasing gap in the regex-based §13.2 output checks. BLG-AI-43 rebuilds the check on a sentence and clause model, which would make most of the others moot, but each is still filed, estimated and counted in the ready pool separately.
- **2. Strategic Alignment:** Section reference: §13.2 — This system is not (no trading advice). Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Rule which open BLG-AI items the BLG-AI-43 rebuild covers by construction, record that ruling on each, and either close them as subsumed when BLG-AI-43 ships or turn them into BLG-AI-43 acceptance tests.
- **4. Expected Value:** Ready pool reduced by up to ~10 items / ~8-12 days without losing any covered case; one §13.2 check design instead of 13 patches.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-AI-43` names the rebuild but no item rules which siblings it subsumes (grep `subsum`: 1 unrelated hit). Refines BLG-AI-43.

#### IDEA-api-contracts-20261222-01 — Name the reference-data provider in the earnings and sector responses

- **Submitted by:** API Contracts & Documentation Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** BLG-OPS-238 will add a second source for earnings dates and sector because Yahoo refuses production's session token. `earnings_endpoints.md` 0.4.2 has `data_status` but no field saying which provider answered, so after the fallback ships nobody can tell from a response, a log or a test whether the §4.2.3 earnings check ran on Yahoo's date or the fallback's.
- **2. Strategic Alignment:** Section reference: §4.2.3 — Earnings proximity. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add a `source` field to GET /earnings/{ticker} and the sector payload, documented in the contract and `openapi.yaml`, set by the service that answered.
- **4. Expected Value:** Every earnings/sector answer traceable to its provider; lets BLG-OPS-241's alert and the YFM-02 reassessment count fallback use.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-OPS-238` scope does not name a provider field; grep `data_status.*source`: 3 hits, none on this endpoint. Code: `backend/routers/earnings.py` returns no `source` key. Refines BLG-OPS-238.

#### IDEA-backend-engineering-20261222-01 — Return each held position's place in the latest completed momentum ranking on GET /positions

- **Submitted by:** Backend Engineering Patterns Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** §8.4 exits every open position that is not in the last trading day's top-5 momentum ranking. The `signals` table already stores `rank` per completed run (`backend/database.py`), but GET /positions returns nothing about it, so no page can tell the user which holdings are currently outside the ranking and would be recommended for exit at month end.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add `momentum_rank` (int or null) and `in_top_ranking` (bool) plus the run date to each GET /positions row, read from the latest completed momentum run; contract and openapi updated.
- **4. Expected Value:** Enables IDEA-product-owner-20261222-01 and IDEA-head-of-engineering-20261222-01; no new provider calls.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no (backend sibling of two build-and-ship candidates)
- **Overlap checks (§2.0 steps 5–6):** Backlog: grep `momentum rank|in the ranking|out of ranking`: 0 active hits. Code: `generate_rebalance_exit_signals` (signal_service) computes it only on the month-end day; GET /positions has no rank field.

#### IDEA-base44-frontend-20261222-01 — Show the ticker's rank and momentum against the top-5 cut-off on the Month-End Exit signal card

- **Submitted by:** Base44 Frontend Prompt Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Surface read: `src/components/signals/SignalCard.js` (Month-End Exit card, Signals page). The card says a position left the ranking but not where it now ranks or how far its 252-day momentum is below the 5th ticker's, so the user confirming a §8.4 exit (which §8.4 requires) has nothing to judge it by except opening other pages.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** On the Month-End Exit card, show 'Now ranked N of M — momentum X% vs Y% for 5th' from the run that generated the signal.
- **4. Expected Value:** The §8.4 manual confirmation is made on the evidence the rule used; removes a page hop per month-end exit.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** yes
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-FE-360` adds an Exit action to the same card; this adds the ranking evidence, a different gap. Code: SignalCard has no rank text for exit_rebalance.

#### IDEA-challenger-20261222-01 — Challenge: archive unseated P3 items that have missed six consecutive releases

- **Submitted by:** Challenger · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** The ready pool has grown in each of the last four releases (gap 56.70 → 101.05 days, v9.16–v9.20), and 122 open items still carry Provisional-Target v9.20 after v9.20 shipped. A P3 item that six release plans have passed over is not a plan; carrying it inflates every capacity reading and STEP 3 count.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** At `groom backlog`, archive (not delete) any P3 item that has been eligible and unselected for six consecutive Release Planning runs, with a revival note; Product Owner can veto per item.
- **4. Expected Value:** Ready pool shrinks to what releases actually select; STEP 7.3 gap becomes meaningful again.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Mostly reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: no ageing/archive rule (grep `aging|age out|sub-tier` in titles: only BLG-GOV-403, spec-debt ageing report).

#### IDEA-challenger-20261222-02 — Challenge: is the 40% Skill-Silo ceiling reachable while 55–99% of recent stories are G/D/P?

- **Submitted by:** Challenger · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** The pooled Skill-Silo reading has been above 40% at every recorded rebalance since the method began (99.0% → 55.6%). Each reading forces ≥2 U-items, which is now routine rather than corrective, while the trend is improving on its own.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Run a one-off review: is 40% the right ceiling for a solo-developer governed system, or should the sustained-failure clause key on direction (worsening) rather than level?
- **4. Expected Value:** Either a calibrated ceiling or a documented reason to keep 40%; avoids a permanent mandatory clause that no longer discriminates.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: none on recalibrating the ceiling (`BLG-GOV-200` automates the reading only).

#### IDEA-cybersecurity-20261222-01 — Probe daily that production refuses a request without the access token, once BLG-SEC-48 is on

- **Submitted by:** Cybersecurity & Trust Lead · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Once BLG-SEC-48 is switched on, the only thing keeping portfolio data private is the Cloudflare Access layer and the Worker's edge secret. BLG-OPS-234 records a deploy that left the Worker refusing everything; the opposite failure (an open API after a config change) would be silent, because `health-check-alert.yml` only checks that `/health` answers.
- **2. Strategic Alignment:** Section reference: §13.1 — This system is (single-owner personal tool). Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add a scheduled check that calls the production site and a data endpoint with no token and alerts if either answers with data instead of a refusal.
- **4. Expected Value:** Time to detect an accidentally public API cut from 'never' to ≤ 1 day.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-OPS-234/235` cover deploy-time secret checks and the stop-health check; no item probes for an open API. Code: `health-check-alert.yml` polls `/health` only.

#### IDEA-data-model-20261222-01 — Store each completed momentum run's full ranking, not only the signalled top 5

- **Submitted by:** Data Model & Domain Schema Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** §8.4 decisions and the Month-End Exit card need to know where an excluded ticker ranks. `signals` rows hold `rank` only for tickers that produced a signal; the rest of the run's universe ranking is discarded, so 'ranked 7th, 2 points below the cut-off' cannot be shown or audited later.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Persist rank and 252-day momentum for every universe ticker per completed run (one narrow table keyed by run), with retention matching momentum_signal_runs.
- **4. Expected Value:** Makes IDEA-base44-frontend-20261222-01 and §8.4 audits possible; a few hundred small rows per run.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Mostly reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-OPS-212`/`BLG-QA-264` cover momentum_signal_runs confirmation only. Code: `insert_signal` stores rank for signalled tickers only.

#### IDEA-director-of-hr-20261222-01 — Read the §7.2 role-share ceiling from the split-credit tally, not the raw tally

- **Submitted by:** Director of HR · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** §7.2's raw tally counts each compound owner string as its own bucket, so 'Head of Engineering' work spread across five compound strings never approaches 40% (top raw share v9.18–v9.20: 12.5%), while split-credit shows Head of Engineering at 24.6% in v9.18. The advisory can therefore never fire on the role it exists to watch.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Make split-credit the reading that §7.2's 40% ceiling uses, keeping raw tally as context.
- **4. Expected Value:** An advisory that can actually detect concentration; no extra work per rebalance (the script already emits both).
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: grep `split-credit`: 0 active hits (introduced by archived BLG-GOV-372 as secondary only).

#### IDEA-director-of-quality-20261222-01 — Run a read-only production health query set at Delivery Verification

- **Submitted by:** Director of Quality · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Yahoo refused production's session token from 2026-12-02, so production showed no earnings dates, sectors or gap-risk warnings for 20 days; v9.19's Delivery Verification (2026-12-17) passed without noticing, and v9.20 closed 'met in code, partly met in production'. Delivery Verification checks staging and code, not what production is showing.
- **2. Strategic Alignment:** Section reference: §3 — Human-in-the-loop execution model. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add to Delivery Verification a fixed set of read-only production queries through the Supabase MCP (e.g. latest earnings `data_status`, nightly job timestamps, last stop recalculation), each shown to the user before it runs, with results in the verification report.
- **4. Expected Value:** Production-only regressions caught at the next verification instead of by chance; would have cut the Yahoo gap from 20 days to ≤ 15.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-QA-273` tracks escaped-defect counts, not production checks; grep `Supabase MCP` in active backlog: 0.

#### IDEA-financial-reporting-20261222-01 — Check the tax-year report against v9.20 data before the 5 April 2027 year end

- **Submitted by:** Financial Reporting & Records Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** The 2026/27 UK tax year closes on 2027-04-05. Since the last full tax-year report check the app gained stock-split handling (BLG-FE-329 pending on the report), US FX effect columns (BLG-FE-340) and the Rebalance Exit reason; none of these has been run through the tax-year report end to end.
- **2. Strategic Alignment:** Section reference: §10 — Risk management summary. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Before 2027-03-01, run the tax-year report on staging and production data (read-only), reconcile its totals to Trade History, and file any defects at P2.
- **4. Expected Value:** A correct report for the first tax year with US trades and splits; defects found with a month to spare.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-QA-122` (broker reconciliation) is gated on an import that does not exist; no item checks the report itself before year end.

#### IDEA-finops-20261222-01 — Split the P3 tier into 'next' and 'parked' so the ready pool counts only what a release could take

- **Submitted by:** FinOps & Resource Architect · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** STEP 7.3's gap has grown four releases running (v9.17–v9.20: 62.75 → 101.05 days against a 28-day band). Raising the band does not fit a solo developer; the pool keeps growing because every ungated P3 counts as ready whether or not it will ever be picked.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Adopt STEP 7.3 option (b): within P3, Release Planning seats only items tagged P3-next (capped at ~2 releases of capacity); the rest are P3-parked and reported separately.
- **4. Expected Value:** Ready pool reading falls to ~56 days and becomes a real queue; release planning selection time drops.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** Challenger's archive rule could replace this — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: no sub-tiering item; this is the STEP 7.3 option (b) wording.

#### IDEA-frontend-specs-20261222-01 — Add the month-end rebalance and the profit-aware stop to Help's daily routine and core terms

- **Submitted by:** Frontend Specifications & UX Documentation Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Surface read: `src/pages/Help.js` ('The daily routine', 'Core terms'). It explains the daily stop check but not the once-a-month §8.4 rebalance, and its terms do not say that a profitable position's stop tightens and never goes below entry (§7.2 breakeven floor). The app's own month-end signal and the stop jump on turning profitable are therefore unexplained where the user goes to learn the routine.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit; §7.2 — Profit-aware stop logic. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add a 'Last trading day of the month' step to The daily routine and two core terms (month-end rebalance; profit-aware stop) to Help.
- **4. Expected Value:** The two least-frequent, most surprising behaviours are explained in the app.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** yes
- **Overlap checks (§2.0 steps 5–6):** Backlog: no item on Help content (grep `Help page|Help.js`: 0 active). Code: Help.js has 0 `month-end` mentions.

#### IDEA-head-of-engineering-20261222-01 — Show, on the last three trading days of the month, which holdings are outside the momentum ranking on the Dashboard Today list

- **Submitted by:** Head of Engineering · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Surface read: `src/pages/DashboardHome.js` and its Today list. The list surfaces stops, grace and new signals, but nothing warns that month end is near and which holdings would get a §8.4 exit recommendation, so the user meets the exit on the day with no notice.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** On the last three trading days of a month, add a Today item: 'Month-end rebalance on <date>: N holdings currently outside the top 5' linking to Positions; uses the GET /positions fields from IDEA-backend-engineering-20261222-01.
- **4. Expected Value:** No §8.4 exit arrives unannounced; one glance at the Dashboard covers the monthly rule.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** yes (depends on IDEA-backend-engineering-20261222-01)
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-BE-187` fixes the month-end date detection only; no Dashboard item. Code: DashboardHome has 0 `month-end` refs.

#### IDEA-head-of-specs-20261222-01 — Say whether one U-item counts toward both mandatory pull-forwards

- **Submitted by:** Head of Specs Team · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** This rebalance triggers both STEP 2.4's sustained-Advisory pull-forward (≥1 U-item) and STEP 7.1's sustained-failure pull-forward (≥2 U-items). Neither rule says whether the same item satisfies both, so Release Planning must interpret it each time.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** State in roadmap_prompt.md STEP 2.4 and 7.1 that the requirements overlap (the larger count governs), and mirror it in Release Planning's scope check.
- **4. Expected Value:** One reading of the rule at every release; no risk of a 3-item requirement being invented.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: none on the overlap of the two clauses.

#### IDEA-head-of-ux-20261222-01 — Show each open position's open R on Positions

- **Submitted by:** Head of UX & Design · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Surface read: `src/pages/Positions.js`. Closed trades show an R-multiple on Trade History, but Positions shows P&L in money and percent only (0 R references in Positions.js). The user cannot see, in the unit the strategy and reviews use, how far each open trade is from its initial risk, or why a position's stop has switched to the profitable-mode trail.
- **2. Strategic Alignment:** Section reference: §7.2 — Profit-aware stop logic; §10 — Risk management summary. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add an 'Open R' column (unrealised P&L ÷ initial risk, sterling basis per IDEA-metrics-20261222-01) to the Positions decision-first table, with the same formatting as Trade History's R.
- **4. Expected Value:** Open and closed trades read in one unit; the profit-mode stop switch is explained by a number on the same row.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** yes (depends on IDEA-metrics-20261222-01)
- **Overlap checks (§2.0 steps 5–6):** Backlog: grep `open R`: 0 active hits. Code: Positions.js has no R-multiple.

#### IDEA-infra-ops-20261222-01 — Alert within one trading day when a data provider returns no successful call

- **Submitted by:** Infrastructure & Operations Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Yahoo's token refusal started 2026-12-02 and was found on 2026-12-22. The weekly failure-volume threshold (170) never fired because the back-off kept failures to 85 a week; a feature that fails every call at low volume is invisible to a volume rule.
- **2. Strategic Alignment:** Section reference: §3 — Human-in-the-loop execution model. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add a zero-success rule over `api_call_log`: if a provider feature records failures and no success for 1 trading day, alert through the existing channel.
- **4. Expected Value:** Detection time for a dead provider path from ~20 days to ≤ 1 trading day.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-OPS-241` restores the volume baseline and threshold; this adds a zero-success rule it does not cover.

#### IDEA-metrics-20261222-01 — Define open R for an open position, including its currency basis

- **Submitted by:** Metrics Definitions & Analytics Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Trade History's R uses sterling risk at entry; BLG-BE-209 shows US trades can mix USD risk and GBP P&L when entry_fx_rate is NULL. An open-R figure on Positions (IDEA-head-of-ux-20261222-01) needs one definition before anyone builds it.
- **2. Strategic Alignment:** Section reference: §4.1.2 — Risk basis (canonical); §4.1.5 — Currency and FX handling. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add 'Open R' to `docs/specs/metrics_definitions.md`: numerator, denominator, FX basis, the NULL entry_fx_rate case, and rounding.
- **4. Expected Value:** One definition shared by Positions and Trade History; prevents a second BLG-BE-209.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no (spec sibling of a build-and-ship candidate)
- **Overlap checks (§2.0 steps 5–6):** Backlog: none (grep `open R`: 0).

#### IDEA-pmo-lead-20261222-01 — Make Release Planning check the age of the last scheduled rebalance

- **Submitted by:** PMO Lead · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** v9.19 and v9.20 were both planned without the rebalance their closures asked for; it took a carry-forward age limit and BLG-GOV-438 to get this run. The rule lives in carry-forward rows that Release Planning can skip.
- **2. Strategic Alignment:** Section reference: §1 — Purpose. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** At Release Planning §-1.2, if no scheduled rebalance has run since the last two releases were planned, stop and ask the Product Owner for a dated reason to continue.
- **4. Expected Value:** No release planned on a plan more than two releases old without a recorded decision.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: `BLG-GOV-438` is the one-off for v9.21; no structural check.

#### IDEA-product-owner-20261222-01 — Flag on Positions which holdings are outside the momentum ranking, with the next month-end date

- **Submitted by:** Product Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** Surface read: `src/pages/Positions.js` (0 references to month-end or ranking). §8.4 recommends exiting every holding outside the top-5 ranking on the last trading day of the month, but Positions gives no sign of which holdings are currently outside it, so the monthly exit is a surprise rather than something the user can watch building through the month.
- **2. Strategic Alignment:** Section reference: §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** On Positions, mark each holding outside the latest ranking ('Outside top 5 — rank N') and show the next month-end evaluation date in the page header; uses IDEA-backend-engineering-20261222-01's fields.
- **4. Expected Value:** Every §8.4 exit visible days in advance; the strategy's least visible exit rule becomes as visible as the stop.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** A P3 governance item from the ready pool
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** yes (depends on IDEA-backend-engineering-20261222-01)
- **Overlap checks (§2.0 steps 5–6):** Backlog: no ranking-on-Positions item (grep: 0 active). Code: no rank field on GET /positions.

#### IDEA-qa-lead-20261222-01 — List at Sprint Planning the acceptance criteria that only production can show, and who checks each

- **Submitted by:** QA Lead · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** v9.20 ended 'met in code, partly met in production' (earnings data, debrief focus sentence). Production-only ACs are found at closure instead of being planned, so nobody owns the read-only production check that would show them.
- **2. Strategic Alignment:** Section reference: §3 — Human-in-the-loop execution model. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add a 'production-only ACs' table to sprint_backlog.md at Sprint Planning: AC, read-only check (Supabase MCP query or page), owner, when.
- **4. Expected Value:** Production-only ACs planned and owned; fewer 'partly met' closures.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: none (grep `production.*Delivery Verification`: 0 active). Adjacent to IDEA-director-of-quality-20261222-01 (verification-time queries).

#### IDEA-qa-testing-20261222-01 — Seed staging and the e2e fixtures with a position in each stop and exit state

- **Submitted by:** QA & Testing Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** E2E specs build their own one-off fixtures (`tests/e2e/*.spec.js`), and staging's positions do not cover every state: in grace, profitable at the breakeven floor, below stop in grace, outside the ranking. Each new Positions feature re-invents fixtures and misses states.
- **2. Strategic Alignment:** Section reference: §6 — Grace period; §7.2 — Profit-aware stop logic; §8.4 — Month-end rebalance exit. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** Add one shared fixture set (and a staging seed script) with one position per state, used by Positions/Dashboard specs.
- **4. Expected Value:** New Positions features tested against every state from day one; fewer found defects at merge.
- **5. Effort Estimate:** Small
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Soon
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: grep `seed data|fixture position`: 0. Code: no shared position fixture module in tests/e2e.

#### IDEA-strategy-owner-20261222-01 — Plan the first §13.5 semi-annual re-attestation, due 2027-02-06

- **Submitted by:** Strategy Rules & System Intent Owner · 2026-12-22 · IW-20261222-01
- **1. Problem Statement:** §13.5 (adopted 2026-08-06) requires every feature with a §13 clearance to be re-attested every six months; the first round is due 2027-02-06, the same date the §13.3 weekend-gap deviation (BLG-BE-136) expires. No backlog item schedules either, and v9.21/v9.22 are the last releases before that date.
- **2. Strategic Alignment:** Section reference: §13.5 — Semi-Annual Boundary Re-Attestation Cadence. Rationale: the change serves that section directly, as the Problem Statement describes.
- **3. Proposed Solution:** File one item to run the re-attestation over the §13.5 roster (10 features) and decide BLG-BE-136's deviation, seated in the release before 2027-02-06.
- **4. Expected Value:** The cadence met on time at its first occurrence; the deviation decided before it lapses.
- **5. Effort Estimate:** Medium
- **6. Reversibility:** Fully reversible
- **7. What Would You Stop?** No view — leave to debate
- **8. Submitter Recommendation:** Now
- **Build-and-ship candidate (§2.1 step 2a):** no
- **Overlap checks (§2.0 steps 5–6):** Backlog: no re-attestation item (grep titles `re-attest`: 0).
