Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.19
Cycle: 2026-12-10__release-v9.19
Last Updated: 2026-12-10

# Release Plan — v9.19

## Readiness

Preflight (STEP -1) passed in full. The gate-by-gate record is in `run_manifest.md`. Notable items:
- **§-1.2:** cleared by the planned-release line, as at v9.16 and v9.17. `current_roadmap.md` §1 names v9.19 (Product Owner, 2026-12-10), and the §3 Phase 4 programme plan (DL-089) places stages 3–4 there. The Option (b) path is not engaged.
- **§-1.6 SLA-breach check:** clear. No root `open_escalations` entry has `disposition: Open`.
- **v9.18 Carry-Forward:** #1 applied (every v9.19/TBD P2 item seated; `BLG-SEC-48` stays at v9.20; `BLG-OPS-224` seated by override). #2 (run a rebalance first) **not done**: the user invoked `plan release` directly and §-1.2 clears on the named line; carried as an outstanding action. #3 is not a Release Planning action.
- **§1.3a:** 3 date-lapsed gates cleared in place (`BLG-BE-24`, `BLG-OPS-41`, `BLG-OPS-53`), closing v9.18 closure §6 row 7. 13 gating-item-shipped items, each read, all kept gated (b).
- **Not-ready exclusions:** 9 ungated items, 10.30d (`run_manifest.md`). `BLG-FEAT-73` (P1) still needs a production `trade_plans` count.

No story writes `strategy_rules.md`. Three ACs cite §13 clauses (ST-23, ST-25, ST-32). No story is conditional under §1.4b.

## Scope

42 S2-items across 6 EPICs, 27.95 estimated days. Full table: `docs/product/scope/scope--2026-12-10__release-v9.19-site-structure-phase-4-stages-3-4.md`. Ready pool, selection method and every disposition: `run_manifest.md` Scope Construction.

## Execution Plan

| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 — Site Structure & Usability Phase 4, Stage 3: Clarity (build-and-ship) | S2-01–S2-12 | Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering | RISK-01, RISK-02 | ST-01 → ST-02, ST-03; ST-04 → ST-05; ST-08, ST-09 → ST-11; ST-12 last |
| EPIC-02 — Site Structure & Usability Phase 4, Stage 4: Speed and Polish (build-and-ship) | S2-13–S2-20 | Head of Engineering; Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner | RISK-01, RISK-03, RISK-06 | ST-13 → ST-14; ST-15 after ST-08; ST-20 late |
| EPIC-03 — AI Output and Trade Data Correctness | S2-21–S2-25 | Backend Engineering Patterns Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Owner | RISK-04, RISK-05 | ST-21 → ST-22 → ST-23 → ST-25 |
| EPIC-04 — Data Retention, Discoverability and Production Operations | S2-26–S2-31 | Infrastructure & Operations Owner; Cybersecurity & Trust Lead; Head of Backend Engineering | RISK-04 | ST-27 with ST-28; ST-30 early |
| EPIC-05 — Position, Test Reliability and Metric Fixes | S2-32–S2-37 | Head of Engineering; QA & Testing Owner; Metrics Definitions & Analytics Owner | RISK-01, RISK-04 | ST-34 after ST-11 and ST-09 |
| EPIC-06 — Governance Process Fixes | S2-38–S2-42 | Head of Specs Team; PMO Lead | RISK-07 | ST-38 → ST-39 |

**EPIC-01–02 note:** together they deliver Phase 4 stages 3 and 4 in full (DL-089, all 20 programme items). `BLG-SEC-49` (ST-26), the access-remedy row's interim step, is in EPIC-04; `BLG-SEC-48` stays at v9.20. When both stages ship, the Phase 4 programme plan's remaining row is the v9.20 access remedy.

**EPIC-03 note:** the P2 defects the v9.18 production debrief sample found (ST-40 of v9.18) and the Dashboard chat defect found in its PR review, plus `BLG-GOV-431`'s governed real-output review, which would have caught them earlier.

**Build-and-ship share:** 21 frontend and backend build items, 16.60d (59% of effort), against v9.18's 63%. EPIC-01–02 lead the table (STEP 3 rotation advisory; DL-089 read Skill-Silo at 60.2%).

### Risk Register Summary

| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-01, EPIC-02, EPIC-05 | Files edited across stories: `accessibility-axe-scan.spec.js` and `runAxeScan` (ST-11, ST-34), `design_system.md` (ST-06, ST-08, ST-09, ST-10), `navigation.md` (ST-01, ST-02), copy strings and their tests (ST-03, ST-04, ST-05), visual baselines (ST-07, ST-09, ST-10, ST-15). | Medium | In-EPIC orders are fixed in the slice; ST-11 → ST-34 crosses EPICs one way. Merges follow CLAUDE.md §8, including step 2a's per-file version check and step 2c's backlog integrity check. | null |
| RISK-02 | EPIC-01 | Decisions gate the builds: the Product Owner's product name (ST-01), the Head of UX & Design's § reference rule before an 84-place, 15-file sweep (ST-04), the chat name with the AI Compliance & Governance Officer (ST-03). Stored exit-reason strings must not change without a migration. | Medium | Decisions first in each story and at the design gate; ST-04's AC checks stored values are unchanged or migrated. | null |
| RISK-03 | EPIC-02 | ST-13's route-level lazy loading may not reach the 200 KB main-bundle budget, and changes navigation timing across the Playwright suite. | Medium | ST-13 early in EPIC-02; its AC allows a dated, owner-approved revised budget with the measured value. The full Playwright suite is an AC. | null |
| RISK-04 | EPIC-03, EPIC-04, EPIC-05 | Production and staging steps: ST-21 deletes a production row; ST-23 regenerates six production debriefs; ST-29, ST-30 and ST-31 need production runs or reads; ST-16 AC 1 needs a deploy; ST-24 and ST-35 need staging. The governed environment has staging access only. | Medium | Human-Delegation at sprint start (v9.11–v9.18 precedent). ST-21 records the cause and both rows before any change, and deletes only with the user's dated go-ahead. Post-merge ACs get tracking items at Sprint Planning STEP 6.2. | null |
| RISK-05 | EPIC-03 | ST-22's R basis ruling changes debrief figures that ST-23's number check and focus prompt use; a late ruling stalls both. | Medium | Ruling recorded before ST-22's code; ST-23 starts after it. Trades without a plan keep their current figure (AC). | null |
| RISK-06 | EPIC-02 | ST-18 splits US trade P&L into price and FX effects; units, fill FX rates and fees must reconcile to the stored GBP P&L. | Medium | Definition and a worked example in `metrics_definitions.md` before the build, reconciled by unit test (first-time-right data-source check). | null |
| RISK-07 | EPIC-03, EPIC-06 | Four governance-prompt edits: ST-38 and ST-39 (`execution_prompt.md`), ST-40 (`release_planning_prompt.md` or `roadmap_prompt.md`), ST-25 (`post_ship_closure.md` or `delivery_verification_prompt.md`), each with a CLAUDE.md §6 bump of `OPERATIONAL_GUIDE.md`, under the prompt size budget. | Medium | Commit in sequence, re-reading each Change Log's top row before bumping (§9.1). The pre-commit size budget check runs on each commit. | null |

## Capacity Check

**Effort Band Lookup (ST-14):** `scored_initiatives.md` holds 0 active initiatives (CPS=N/A), so there are no pre-assigned bands. All figures are inline STEP 4 estimates under `workforce_capacity.md`'s precedence rule.

**STEP 4 calibration check, run on the whole ready pool before selection (v2.63), reading Scope and AC text (v2.71):** +5.00d in all. Five seated raises (+2.50d): ST-21, ST-23, ST-24, ST-29 and ST-34, each 0.5d → 1.0d. ST-04 and ST-09 are held with their sweep counts named.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 | 12 | 9.80 |
| EPIC-02 | 8 | 6.45 |
| EPIC-03 | 5 | 4.00 |
| EPIC-04 | 6 | 3.45 |
| EPIC-05 | 6 | 3.15 |
| EPIC-06 | 5 | 1.10 |
| **Total** | **42** | **27.95** |

Confirmed capacity band: **~24–28 working days** (`claude/roadmap/workforce_capacity.md`). 27.95 / 28.00 = **99.8% of the band's top edge**. That is within band, at the ceiling, per the explicit "use full capacity" instruction. No story is conditional; firm scope is 27.95d.

```yaml
artifacts.stage4_5_capacity_check: pass
attributes.capacity_feasible: pass
```

No Phasing Recommendation subsection: the outcome is `pass`, not `warn`. The largest stories are 1.5d (ST-01, ST-04, ST-09, ST-12, ST-13, ST-18); 27 of 42 stories are under one day, so per-story overhead (branch, review, DoQ) is the main schedule risk.

## Integrity Validation

### 3.5 Local Model Integrity

Each of the 42 S2-items maps to exactly one EPIC:
- S2-01…12 → EPIC-01
- S2-13…20 → EPIC-02
- S2-21…25 → EPIC-03
- S2-26…31 → EPIC-04
- S2-32…37 → EPIC-05
- S2-38…42 → EPIC-06

No item is unmapped or double-mapped. All 7 RISK-IDs declare a `Relates to` EPIC. The cross-EPIC orders (ST-08 → ST-15; ST-09 and ST-11 → ST-34) run one way, and the in-EPIC orders (ST-01 → ST-02/ST-03; ST-04 → ST-05; ST-08/ST-09 → ST-11 → ST-12; ST-13 → ST-14; ST-21 → ST-22 → ST-23 → ST-25; ST-38 → ST-39) contain no cycles.

```yaml
artifacts.stage3_5_model_integrity: pass
attributes.plan_executable: true
```

### 5.5 Cross-Stage Integrity

- All 42 S2-IDs map to an EPIC in the Execution Plan table: confirmed.
- The EPIC-IDs in `stage4_backlog_slice.md` and `stage4_issue_manifest.json` (EPIC-01 to EPIC-06) match the Execution Plan: confirmed.
- All RISK-IDs in the EPIC table (RISK-01 to RISK-07) appear in the Risk Register: confirmed.
- ST-01 to ST-42 in the slice match the issue manifest one to one (42 entries, same S2-ID order, same source IDs), and the source set equals the selection output: confirmed by script.
- No orphaned references.

```yaml
artifacts.stage5_5_cross_stage_integrity: pass
attributes.cross_stage_integrity: pass
```

### 5.7 Decision Record Integrity

Not applicable. This session raised no escalations (`artifacts.escalations = not_present`). `decisions--2026-12-10__release-v9.19.md` is present and populated.

```yaml
artifacts.stage5_7_decision_record_integrity: not_applicable
attributes.decisions_validated: not_applicable
```

## Publish Gate Evaluation

All STEP 6 conditions hold:
- This cycle's `open_escalations` is empty.
- There are no deferred escalations or `deferred_execution_blockers` for this cycle.
- `stage4_5_capacity_check` = pass; `stage5_5_cross_stage_integrity` = pass; `stage5_7` = not_applicable.
- `stage1_readiness` and `stage3_5_model_integrity` = pass.
- `plan_structured`, `plan_executable` and `backlog_committed` = true.
- The backlog and roadmap locks are released.

→ `status = Validated`, `publish_eligible = true`.

## Product Owner Sign-off Summary

- **Gate edits (informational):** `BLG-BE-24`, `BLG-OPS-41`, `BLG-OPS-53` cleared in place (tables over 6 months old; commit and release cited in each note). Provisional-Target untouched (`Unscheduled`, not gate-worded).
- **Override:** `BLG-OPS-224` seated on v9.18 Carry-Forward #1 (0.15d). Please confirm. The standing `BLG-TECH-21` deferral continues.
- **Judgement calls to confirm:** five P2 items raised 0.5d → 1.0d for production/staging/sweep work; `BLG-GOV-421` left out (its remainder is a check, not sprint work); `BLG-OPS-201` now ready (November 2026 is a full month).
- **Not done first:** v9.18 Carry-Forward #2 asked for `run roadmap --reason "scheduled"` before this run. It did not run; recorded as an outstanding action for the next rebalance.
- **For `groom backlog`:** banner `BLG-GOV-419` (AC 2 shown this run) and archive `BLG-GOV-408`; stale `Provisional-Target` tags (v9.18 closure §6 row 6); `BLG-OPS-53`'s scan allow-list entry (review was due 2026-11-22) can be removed now its gate is cleared.
- **For the Product Owner:** `BLG-FEAT-73` (P1) is still due a re-check against production `trade_plans` (fourth run raising it); it stays at 2 of 4 consecutive Option (a) dispositions (§1.4a.1).
