Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-31 (created)
Cycle: 2026-12-29__release-v9.22

---

# Lessons Learnt — Post-Ship Closure

Feature / Trigger: v9.22 — Data Loading Speed, CI Capacity and Backlog Clearance
Run: 2026-12-29__release-v9.22
Reviewed by: PMO Lead
Date filed: 2026-12-31
Prior cycle checked: 2026-12-22__release-v9.21

**Prior-cycle reconciliation.** The v9.21 closure's Outstanding deferred patches table had 4 rows. All are **Applied** in v9.22:
1. `LL-v9.21-P3-01`, written acceptance for P1/P2s (`BLG-GOV-449`). All four P2s of this cycle had one before the close.
2. `LL-v9.21-P4-02`, one close reconciliation (`BLG-GOV-450`).
3. `LL-v9.21-P3-02`, first-time-right line before the first code edit (`BLG-GOV-451`).
4. `LL-v9.21-P4-01`, QA evidence logs name their scenarios (`BLG-QA-300`).

---

## What worked well

- **All decisions were asked in one question set.** The grooming plan, the next release, the 12 priorities and both quality agreements were answered together.
- **Prompt patches landed in one batch.** Seven patches changed five files with one version bump each, and the patch queue is empty.
- **The TSG sweep found nothing left open.** STEP 7.3: 0 Open entries checked, 0 resolved, before this cycle's two were added.

---

## Friction Log

### Friction Item 1

**Classification:**
- Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced

**Recurrence:** No

**What happened:**
`DEV-01` in `screener_results.md` has been open since April 2026 with no backlog reference and a target of v3.0. None of the ten earlier deviation reviews listed it. This run found it by listing every deviation row in `docs/specs/`. The summary first shown to the Director of Quality also gave the six resolved records as three in v9.20 and three in v9.22; the correct split is two, one and three across v9.20, v9.21 and v9.22. The total was right, and the review records the correction.

**Where in the routine:**
STEP 5.1 — Cross-Cycle Deviation Consolidation Review

**Root cause:**
each run reads only the files changed in its window, so a row that nobody edits is never seen

**Blast radius analysis:**
- What would have propagated: a stale open deviation, and a register that reads as complete when it is not
- When it would have surfaced: when someone next worked on the Screener news panel, or not at all
- Recovery cost if uncaught: low (one spec row to check)

**Process patch:**

→ No prompt change. Appendix §5.1 step 1 already asks for a scan of the spec files, not only the diff. The review's Recommendation 3 tells the next run to keep the full listing. `DEV-01` goes to its owners (closure record §6 row 8).

## Recurrence Escalations

None.

---

## Consolidated action summary (STEP 8)

| Source | Item | Disposition | Detail |
|--------|------|-------------|--------|
| Release Planning FI-1 | `LL-v9.22-Release-01`: items already met were in the pool | immediate | `release_planning_prompt.md` v2.83 §1.4c; `execution_prompt_appendix.md` v1.3 §5.1 |
| Release Planning FI-2 | `LL-v9.22-Release-02`: criteria asked for writes the sprint may not make | immediate | `release_planning_prompt.md` v2.83 STEP 4 |
| Release Planning FI-3 | Cost of routine records | observation | v9.22 used 47 process-only commits, 0.39 per story (`velocity_metrics.md`); the next capacity decision reads it |
| Phase 3 FI-1 | `LL-v9.22-P3-01`: rulings without a delegation record | immediate | `execution_prompt.md` v3.110 §3.1.D |
| Phase 3 FI-2 | `LL-v9.22-P3-02`: goal and criterion measured different things | immediate | `sprint_planning_prompt.md` v3.28 §2.1 |
| Phase 3 FI-3 | `LL-v9.22-P3-03`: record named a deleted test file | immediate | `execution_prompt_appendix.md` v1.3 §5.1 |
| Phase 4 FI-1 | `LL-v9.22-P4-01`: nobody looks at failed scheduled runs | immediate | `delivery_verification_prompt.md` v3.25 STEP 6.5 |
| Phase 4 FI-2 | `LL-v9.22-P4-02`: no rule for a post-merge criterion that fails | immediate | `delivery_verification_prompt.md` v3.25 STEP 2.1 |
| Closure FI-1 | An old open deviation was in no register | observation | Deviation review Recommendations 1 and 3 |

Totals: **7 immediate**, **0 deferred**, **0 escalated**, 2 observations.

---

## Process improvements actioned this run

| File | Section | Change | Version | Prompt change log entry |
|------|---------|--------|---------|------------------------|
| `claude/system/execution_prompt.md` | §3.1.D | Log a decision answered in session | 3.109 → 3.110 | Yes |
| `claude/system/execution_prompt_appendix.md` | §5.1 | Path check covers `test_scenarios`; look for open items already met | 1.2 → 1.3 | Yes |
| `claude/system/sprint_planning_prompt.md` | §2.1 | Number in the goal uses its criterion's measure | 3.27 → 3.28 | Yes |
| `claude/system/delivery_verification_prompt.md` | STEP 2.1, STEP 6.5 | Failed post-merge criterion is a deviation; failed runs on `main` listed | 3.24 → 3.25 | Yes |
| `claude/system/release_planning_prompt.md` | §1.4c, STEP 4 | Already-met check for step 2 items; write-scope check for criteria | 2.82 → 2.83 | Yes |
| `claude/system/OPERATIONAL_GUIDE.md` | header, source-prompt lines, §14 | Synced to the five bumps above | 4.294 → 4.295 | Yes |

---

## New files created this run

- `claude/cycles/2026-12-29__release-v9.22/closure_state.json`, `lessons_learnt_closure.md`, `closure_record.md`
- `claude/roadmap/manage_roadmap_log_20261231.md`, `claude/backlog/backlog_health_20261231.md`
- `docs/governance/deviation_consolidation_review_2026-12-31.md`

---

## Outstanding deferred patches

None.

---

## Escalations

None open.

---

## Carry-Forward

Items: 3

Age check against the v9.21 and v9.20 closures: row 1 is in its 2nd closure and has its own item. The v9.21 rows 2 and 3 are done or have new trackers, and row 4 (build share) goes to the rebalance that is now due, with row 2 below. The v9.20 journal summary review reached its 3rd closure and was converted to `BLG-AI-57`.

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | `BLG-BE-251` (P1) still needs the production evaluation of the 2026-12-31 month-end | Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts, and the exit check retries until 2027-01-07 | Post-Ship Closure; Delivery Verification |
| 2 | v9.23 is named but not scoped. Eight ungated P2s are ready: four accepted in v9.22 and four from the site review. The v9.21 question on a build-share floor in §1.4c was not decided, because v9.22 was planned without a rebalance | Decide both at the rebalance's STEP 7.1, before `plan release` | Roadmap |
| 3 | 11 items wait on one post-merge criterion each (closure record §6 row 4) | Record and banner each when met; do not re-grade the stories | Roadmap; Release Planning; Delivery Verification |
