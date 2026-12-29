Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.22
Cycle: 2026-12-29__release-v9.22
Last Updated: 2026-12-29

# Release Plan — v9.22

## Readiness

Preflight (STEP -1) passed. The gate-by-gate record is in `run_manifest.md`. Notable points:
- **§-1.2:** cleared by the `current_roadmap.md` §1 line that names v9.22 as the next planned release, as at v9.20. v9.21's closure asks for a rebalance first, and none has run since. The Product Owner was asked and answered "Plan without rebalance" (2026-12-29).
- **§-1.6:** `post_ship_complete` and `next_cycle_unblocked` are true, and no root escalation is open.
- **v9.21 Carry-Forward:** #2 is applied: all 12 accepted P1/P2 findings are seated. #1 and #3 are post-merge checks under their own items. #4 (a build-share floor) waits for the next rebalance.
- **§1.3a:** 0 date-lapsed gates. 13 gates named only shipped items: one was cleared (`BLG-OPS-243`) and 12 stay gated.
- **Capacity:** ~48–56 days for this cycle, by explicit user instruction.

No story is conditional under §1.4b.

## Scope

120 S2-items, one per backlog item, across 8 EPICs, 55.90 estimated days. The full table is in `docs/product/scope/scope--2026-12-29__release-v9.22-data-loading-ci-capacity-backlog-clearance.md`. The ready pool, the selection and every disposition are in `run_manifest.md`.

## Execution Plan

| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship) | S2-01–S2-17 | Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design | RISK-05, RISK-08 | ST-04 first; ST-03 → ST-17; ST-09 → ST-13 |
| EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship) | S2-18–S2-37 | Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner | RISK-05 | ST-25 → ST-26; ST-33 → ST-34 |
| EPIC-03 — Backend Speed and Data Correctness | S2-38–S2-56 | Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | RISK-02, RISK-03, RISK-08 | ST-38 first; ST-42 → ST-43 |
| EPIC-04 — CI Capacity and Speed | S2-57–S2-65 | Infrastructure & Operations Owner; Head of Engineering; Director of Quality | RISK-01, RISK-04, RISK-07 | ST-57 → ST-58 → ST-59; ST-65 last |
| EPIC-05 — Security and Operations | S2-66–S2-76 | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | RISK-02 | Independent |
| EPIC-06 — AI Output Correctness | S2-77–S2-82 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner | RISK-02, RISK-08 | ST-78 → ST-79; ST-81 → ST-82 |
| EPIC-07 — Test Coverage and Quality Records | S2-83–S2-97 | QA & Testing Owner; Director of Quality | RISK-02 | ST-83 → ST-84; ST-91 after ST-54 |
| EPIC-08 — Governance Process and Record Fixes | S2-98–S2-120 | Head of Specs Team; PMO Lead | RISK-04 | Story order; ST-101 and ST-99 → ST-102 |

**EPIC-03 note:** ST-38 answers the slow page loads seen on staging and live. It and ST-40 are the two largest P2 items (2.5d each).

**EPIC-04 note:** ST-57 is the release's only P1. ST-58 and ST-59 shorten the pull-request wait that every other story pays.

**Build-and-ship share:** 40 frontend and backend items carry 23.40d, 42% of effort, against 24% at v9.21. EPIC-01 leads the table under the STEP 3 rotation advisory.

### Risk Register Summary

| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-04 | ST-57 (P1) was written for a private repository, and the repository is public again. The item says to re-scope it before starting. Until the owner decides, its work and its alert threshold are unknown. | High | The owner decides before sprint planning seals: stay public, or go private with a paid plan, a spending limit, a self-hosted runner or less CI. The restated ACs then apply to that choice. | null |
| RISK-02 | EPIC-03, EPIC-05, EPIC-06, EPIC-07 | Many ACs need staging, production or an owner's dashboard (listed in the slice header). The sandbox `DATABASE_URL` is staging. | Medium | Production reads go through the read-only Supabase MCP server, each query shown to the user first. Sprint Planning STEP 6.2 marks each AC `post-merge` or files a tracker. | null |
| RISK-03 | EPIC-03 | ST-38: the cause of the slow loading is unknown, and it may be the hosting plan rather than the code. | Medium | Measure before changing anything. If the 5s and 2s targets cannot be met in code, record the cause and take the choice to the Product Owner. | null |
| RISK-04 | EPIC-08, EPIC-04 | 23 governance stories edit a few prompts. ST-65 edits `post_ship_closure.md` from another EPIC. | Medium | Fixed order inside EPIC-08. ST-65 does not run in parallel with ST-114 or ST-103. Re-read each Change Log before bumping. | null |
| RISK-05 | EPIC-01, EPIC-02 | 29 UI stories, many of them undecided design questions. A late ruling blocks its build. | Medium | Run the design gate first and settle every "decide" story there. The full list is in `cycle_summary.md`. | null |
| RISK-06 | Release-level | 120 stories is a third more than v9.21's 90, and 106 of them are under one day. Branch, review and evidence work is paid per story. | Medium | Group small stories that touch the same file. Phase into two sprints of ~28 days (see Capacity Check). | null |
| RISK-07 | EPIC-04 | Changes to required checks can block every merge, or let a failing suite through. | Medium | Keep each required check's name. Prove a deliberate failure still blocks (ST-58, ST-61). Weakening a check needs the Director of Quality. | null |
| RISK-08 | EPIC-01, EPIC-03, EPIC-06 | ST-50, ST-56 and ST-82 write to `strategy_rules.md`; ST-16 and ST-46 may. | Medium | Get the Strategy Rules & System Intent Owner's dated confirmation for each line at Sprint Planning (named-file rule, case (c)). | null |

## Capacity Check

**Effort Band Lookup (ST-14):** `scored_initiatives.md` holds no active initiative, so every figure is an inline STEP 4 estimate under `workforce_capacity.md`'s precedence rule.

**Calibration, run on the whole pool before selection:** six new raises (+4.00d) and six carried (+3.05d), of which +6.05d is seated. Two items are counted at their remainder (−0.45d).

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship) | 17 | 6.35 |
| EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship) | 20 | 8.80 |
| EPIC-03 — Backend Speed and Data Correctness | 19 | 12.05 |
| EPIC-04 — CI Capacity and Speed | 9 | 6.65 |
| EPIC-05 — Security and Operations | 11 | 3.40 |
| EPIC-06 — AI Output Correctness | 6 | 4.65 |
| EPIC-07 — Test Coverage and Quality Records | 15 | 5.55 |
| EPIC-08 — Governance Process and Record Fixes | 23 | 8.45 |
| **Total** | **120** | **55.90** |

Capacity band for this cycle: **~48–56 working days**, the same doubled band as v9.21, by explicit user instruction (2026-12-29). 55.90 / 56.00 = **99.8% of the band's top edge**, within band.

```yaml
artifacts.stage4_5_capacity_check: pass
attributes.capacity_feasible: pass
```

**Phasing suggestion (advisory; the outcome is `pass`).** Sprint Planning may run two sprints of about 28 days:
- **Sprint 1 (28.45d):** EPIC-04, EPIC-03, EPIC-05 and EPIC-01. These hold the P1, 12 of the 15 P1/P2 items, and faster CI for everything after it.
- **Sprint 2 (27.45d):** EPIC-02, EPIC-06, EPIC-07 and EPIC-08.

## Integrity Validation

### 3.5 Local Model Integrity

Each of the 120 S2-items maps to exactly one EPIC, and all 8 RISK-IDs declare a `Relates to`. The in-EPIC orders have no cycles. The cross-EPIC constraints (ST-54 → ST-91, and ST-65 apart from ST-114 and ST-103) are one-way or exclusion only.

```yaml
artifacts.stage3_5_model_integrity: pass
attributes.plan_executable: true
```

### 5.5 Cross-Stage Integrity

Checked by script:
- Every S2-ID maps to an EPIC in the Execution Plan table.
- The EPIC-IDs in the slice and the issue manifest match the Execution Plan.
- Every RISK-ID in the EPIC table is in the Risk Register.
- ST-01 to ST-120 match between the slice, the manifest and the scope document, with the same S2-IDs and sources. The source set equals the selection output.

```yaml
artifacts.stage5_5_cross_stage_integrity: pass
attributes.cross_stage_integrity: pass
```

### 5.7 Decision Record Integrity

Not applicable: no escalations were raised. `decisions--2026-12-29__release-v9.22.md` is present and populated.

## Publish Gate Evaluation

All STEP 6 conditions hold: no open or deferred escalations, every stage check passes, the plan is structured, executable and committed, and both locks are released.

→ `status = Validated`, `publish_eligible = true`.

## Product Owner Sign-off Summary

- **Capacity:** the v9.21 doubled band, by user instruction. 120 stories. 24 ready items (12.35d) are left over.
- **Decided by you:** planning without the rebalance.
- **Gate edits (informational):** `BLG-OPS-243` cleared.
- **Filed this run, fields to confirm:** `BLG-GOV-452` (P3, XS, Head of Specs Team, v9.22), ST-120.
- **Judgement calls to confirm:**
  - The P1 `BLG-OPS-245` is seated before its re-scope, with restated ACs.
  - `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101` and `BLG-FE-279` are left out as already met.
  - `BLG-TECH-21` stays deferred. Its AC names the 2027-02-16 accept-risk review.
- **For `groom backlog`:** banner the four already-met items, and `BLG-GOV-396`, `BLG-GOV-419` and `BLG-GOV-439` (met by this run).
