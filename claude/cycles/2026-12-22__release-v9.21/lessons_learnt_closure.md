Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-29 (created)
Cycle: 2026-12-22__release-v9.21

---

# Lessons Learnt — Post-Ship Closure

Feature / Trigger: v9.21 — Production Data Correctness, Month-End Visibility and Backlog Clearance
Run: 2026-12-22__release-v9.21
Reviewed by: PMO Lead
Date filed: 2026-12-29
Prior cycle checked: 2026-12-17__release-v9.20

**Prior-cycle reconciliation.** The v9.20 closure's Outstanding deferred patches table had 4 rows. All are **Applied**:
1. `LL-v9.20-P3-01`, commit check for P1/P2 acceptance (`BLG-GOV-437`): v9.21 ST-78. It checks the item's ID but not a written acceptance, so its gap recurred (`LL-v9.21-P3-01` below).
2. `LL-v9.20-P3-02`, Worker secret type check (`BLG-OPS-234`): v9.21 ST-27.
3. `LL-v9.20-P3-03`, call log from CI (`BLG-QA-289`): v9.21 ST-57.
4. `LL-v9.18-Closure-01`, `backlog-add` confirmation stop: `ee711bd75`.

---

## What worked well

- **All rulings were asked in two question sets.** The first covered the lessons-learnt rulings. The second covered the grooming plan and two smaller decisions.
- **Banners, archiving and tiers were scripted from sealed records.** The integrity check passed after each write, and no archived ID is still active.
- **Every row carried from the v9.20 closure was closed, converted or is still inside its due date.**

---

## Friction Log

### Friction Item 1

**Classification:**
- Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced

**Recurrence:** No

**What happened:**
`docs/ops/quarterly_ai_copy_boundary_scan_cadence.md` has required a quarterly AI output scan since v9.4. The Q4 2026 scan was due on 2026-10-01 and ran on 2026-12-23, 12 weeks late, and only because `BLG-GOV-399` was seated in a sprint. Its log row still said "pending" at this closure.

**Where in the routine:**
STEP 12 — disposition of `BLG-GOV-178`

**Root cause:**
the cadence was written down, but nothing prompted anyone to run it

**Blast radius analysis:**
- What would have propagated: archiving `BLG-GOV-178` would have removed the only open reminder
- When it would have surfaced: at the next audit, or after an unsuitable AI output
- Recovery cost if uncaught: medium (a missed quarter of output cannot be sampled once it is purged)

**Process patch:**

→ Immediate patch (applied this run, AI Compliance & Governance Officer direction, the user, 2026-12-29):
  - File: `.github/workflows/ai-output-sampling-reminder.yml` (new); `docs/ops/quarterly_ai_copy_boundary_scan_cadence.md`; `docs/ops/scheduled_workflows_inventory.md`
  - Section: §2 Cadence and §5 Scan Log; Inventory
  - Change made: an issue opens on the 1st of each quarter and stays open until the scan report is filed; the Q4 2026 result is recorded (LL-v9.21-Closure-01)
  - Version bumped: 1.1 → 1.2; 1.8 → 1.9

## Recurrence Escalations

Two escalations received, both ruled by the Head of Specs Team (the user, in session, 2026-12-29):
1. `LL-v9.21-P3-01` (P1/P2s without a complete acceptance at sprint close): the commit check requires a written acceptance. `BLG-GOV-449`, P2, v9.22.
2. `LL-v9.21-P4-02` (a criterion met differently was missing from the deviation list): one design review of sprint close reconciliation, not another patch. `BLG-GOV-450`, P2, v9.22.

---

## Consolidated action summary (STEP 8)

| Source | Item | Disposition | Detail |
|--------|------|-------------|--------|
| Release Planning FI-1 | `LL-v9.21-Release-01`: a met item was seated first | immediate | `release_planning_prompt.md` v2.81 §1.4c already-met check |
| Release Planning FI-2 | Oldest-first filling pulls in mostly debt | observation | Carry-Forward #4, for the next rebalance's STEP 7.1 reading |
| Release Planning FI-3 | `LL-v9.21-Release-03`: shared files without change-log rows | decision_required → ruled in this run, immediate | Head of Specs Team ruling 2026-12-29: in scope. `shared_standards.md` v3.45 §11; three baseline rows |
| Phase 3 FI-1 | `LL-v9.21-P3-01`: acceptance missing at close (Recurrence Escalation) | decision_required → ruled in this run, deferred | `BLG-GOV-449`, v9.22 |
| Phase 3 FI-2 | `LL-v9.21-P3-02`: first-time-right line recorded after the build | deferred | `BLG-GOV-451`, P3, v9.22 |
| Phase 3 FI-3 | `LL-v9.21-P3-03`: criteria that did not match the system | immediate | `sprint_planning_prompt.md` v3.26 §4.3 |
| Phase 3 FI-4 | `LL-v9.21-P3-04`: private repository broke CI and exposed the minutes limit | deferred (existing item) | `BLG-OPS-245`, P1, v9.22; `LL-*` ID added to its Source |
| Phase 4 FI-1 | `LL-v9.21-P4-01`: QA logs cite scenarios with a shortcut | deferred | `BLG-QA-300`, P3, v9.22 |
| Phase 4 FI-2 | `LL-v9.21-P4-02`: criterion met differently, not listed (Recurrence Escalation) | decision_required → ruled in this run, deferred | `BLG-GOV-450`, v9.22 |
| Closure FI-1 | `LL-v9.21-Closure-01`: quarterly AI scan had no trigger | immediate | `ai-output-sampling-reminder.yml` |

Totals: **4 immediate**, **5 deferred**, **0 escalated** open, 1 observation.

---

## Process improvements actioned this run

| File | Section | Change | Version | Prompt change log entry |
|------|---------|--------|---------|------------------------|
| `claude/system/release_planning_prompt.md` | §1.4c | Already-met check before a step 1c or 1d seat | 2.80 → 2.81 | Yes |
| `claude/system/sprint_planning_prompt.md` | §4.3 | Check each page an AC names and re-run each figure it quotes | 3.25 → 3.26 | Yes |
| `claude/system/shared_standards.md` | §11 | Scope names `claude/system/shared/*.md` | 3.44 → 3.45 | Yes, with three baseline rows |
| `claude/system/OPERATIONAL_GUIDE.md` | header, source-prompt lines, §14 | Synced to the three bumps above | 4.291 → 4.292 | Yes |

---

## New files created this run

- `claude/cycles/2026-12-22__release-v9.21/closure_state.json`, `lessons_learnt_closure.md`, `closure_record.md`
- `claude/roadmap/manage_roadmap_log_20261229.md`, `claude/backlog/backlog_health_20261229.md`
- `.github/workflows/ai-output-sampling-reminder.yml`

---

## Outstanding deferred patches

| File | Section | Change required | Owner | Target |
|------|---------|----------------|-------|--------|
| `scripts/check_p1p2_acceptance.py` | — | Require a written acceptance, not only the ID (`LL-v9.21-P3-01`) | Head of Specs Team | v9.22 — `BLG-GOV-449` |
| `claude/system/execution_prompt.md`, `delivery_verification_prompt.md` | Sprint close | One design review of reconciliation (`LL-v9.21-P4-02`) | Head of Specs Team; PMO Lead | v9.22 — `BLG-GOV-450` |
| First-time-right check | — | Ask before the first code edit (`LL-v9.21-P3-02`) | Head of Specs Team | v9.22 — `BLG-GOV-451` |
| QA evidence check | — | Fail a log that neither names its scenarios nor cites a full CI run (`LL-v9.21-P4-01`) | QA & Testing Owner; Head of Specs Team | v9.22 — `BLG-QA-300` |

---

## Escalations

None open.

---

## Carry-Forward

Items: 4

Age check against the v9.20 and v9.19 closures: all four v9.20 rows are done (#1 seated in v9.21; #2 criteria met or given new trackers; #3 `BLG-QA-229` shipped; #4 the rebalance ran). No row below is carried from an earlier closure.

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | `BLG-BE-251` (P1) has one criterion left: the production evaluation of the 2026-12-31 month-end | Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts, and the exit check retries until 2027-01-07 | Post-Ship Closure; Delivery Verification |
| 2 | 12 accepted P1/P2 findings from v9.21 are open for v9.22: `BLG-OPS-245` (P1), `BLG-OPS-250`, `BLG-GOV-447`, `BLG-SEC-53`, `BLG-SEC-55`, `BLG-FE-366`, `BLG-FE-378`, `BLG-SPEC-251`, `BLG-BE-255`, `BLG-BE-257`, `BLG-BE-258`, `BLG-BE-261` | Seat them ahead of P3 work, or record a dated Product Owner reason for each one left out | Release Planning |
| 3 | Seven post-merge criteria are open under their own items: `BLG-OPS-240`, `BLG-OPS-212`, `BLG-QA-241`, `BLG-GOV-439`, `BLG-QA-293`, `BLG-GOV-429`, `BLG-GOV-396`. `BLG-OPS-246` is a live look on 29 to 31 December | Record and banner each when met; do not re-grade the stories | Roadmap; Release Planning; Sprint Planning |
| 4 | The doubled v9.21 band filled oldest first, and the build share fell to 24%. P3-next now uses the same order | Read this with the Skill-Silo figure at STEP 7.1, and decide whether §1.4c needs a build-share floor | Roadmap |
