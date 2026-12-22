Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.21
Cycle: 2026-12-22__release-v9.21
Last Updated: 2026-12-22

# Release Plan — v9.21

## Readiness

Preflight (STEP -1) passed in full. The gate-by-gate record is in `run_manifest.md`. Notable items:
- **§-1.2:** cleared by the release section. `current_roadmap.md` §3 has "v9.21 — Production data correctness and month-end visibility (DL-091)", added by rebalance `2026-12-22__scheduled` (STEP 8.1 option (a)). That rebalance's run manifest (commit `4cc9a50a`) postdates the v9.20 closure commit (`b59ea868`), so v9.20 Carry-Forward #4 (`BLG-GOV-438`) is met and no Product Owner question was needed.
- **§-1.6:** `post_ship_complete` and `next_cycle_unblocked` are both true. No root escalation is `Open`. `ESC-EXEC-20260910-01` is Deferred (trigger `BLG-GOV-399`, which is seated as ST-43).
- **v9.20 Carry-Forward:**
  - #1 applied: every accepted P1/P2 is seated except `BLG-OPS-235`, which was already met at v9.20 ST-21.
  - #2: the post-merge ACs are seated as remainders (`BLG-SEC-48`, `BLG-BE-247`, `BLG-AI-41`). `BLG-GOV-200` AC 4 was met at the rebalance. `BLG-GOV-433` AC 2 is met by this run.
  - #3 applied by override: `BLG-OPS-232` paired with `BLG-QA-229`.
  - #4 met: the rebalance ran.
- **§1.3a:** no date-lapsed gate. 12 gating-item-shipped items, each read, all kept gated (b). No backlog gate edits this run.
- **Capacity:** doubled to ~48–56 days for this cycle by explicit user instruction.

No story writes `strategy_rules.md`. The AI-output stories in EPIC-04 cite §13.2 and their §13.5 roster rows, and ST-81 re-attests the §13.5 roster. No story is conditional under §1.4b.

## Scope

90 S2-items (88 backlog items; `BLG-QA-291` is split in three) across 8 EPICs, 55.95 estimated days. The full table is in `docs/product/scope/scope--2026-12-22__release-v9.21-production-data-month-end-backlog-clearance.md`. The ready pool, the selection method and every disposition are in `run_manifest.md` Scope Construction.

## Execution Plan

| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 — Month-End Visibility and Frontend Fixes (build-and-ship) | S2-01–S2-11 | Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner | RISK-06 | ST-01 → ST-02; ST-05 → ST-04 |
| EPIC-02 — Production Data and Operations | S2-12–S2-25 | Infrastructure & Operations Owner; Backend Engineering Patterns Owner | RISK-01, RISK-02 | ST-12 first; ST-16 → ST-17 |
| EPIC-03 — Access Control and Security | S2-26–S2-30 | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | RISK-01, RISK-03 | ST-27 before ST-26's switch-on deploy; ST-28 after the first backend deploy |
| EPIC-04 — AI Output Correctness | S2-31–S2-43 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner | RISK-01, RISK-05 | ST-31 first; ST-32 → ST-33; ST-36/ST-38 → ST-39 → ST-41/ST-42 |
| EPIC-05 — Backend Correctness and Dependency Upgrades | S2-44–S2-53 | Backend Engineering Patterns Owner; Head of Engineering | RISK-07 | Independent |
| EPIC-06 — Test Suite Health | S2-54–S2-66 | QA & Testing Owner; Director of Quality | RISK-06 | ST-54 first (mock drift); ST-57 → ST-58 |
| EPIC-07 — Specifications and Data Definitions | S2-67–S2-76 | Head of Specs Team; Data Model & Domain Schema Owner | RISK-01 | ST-69 after ST-24 (credential inventory) |
| EPIC-08 — Governance Process and Record Fixes | S2-77–S2-90 | Head of Specs Team; PMO Lead | RISK-04 | Content patches (ST-77–ST-82, ST-88, ST-89) before the prompt splits (ST-83–ST-86); ST-83 → ST-84, ST-85 |

**EPIC-01 note:** this EPIC holds the two build-and-ship U-items the rebalance committed for the STEP 7.1 and STEP 2.4 pull-forwards: `BLG-FEAT-105` (month-end ranking) and `BLG-FEAT-106` (open R).

**EPIC-03 note:** with `BLG-SEC-48` switched on and its live checks recorded, the DL-089 Phase 4 access-remedy row can close and the plan can be retired at post-ship closure.

**EPIC-08 note:** `BLG-GOV-424` (P2) brings `.claude_current_state.json` (71,680 bytes) back under the single-read cap. The four prompt splits (`BLG-GOV-379`, `380`, `381`, `383`; 7.0d) do the same for the largest prompts.

**Build-and-ship share:** 22 frontend and backend build items carry 13.40d, 24% of effort, against 54% at v9.20. The doubled band was filled by the mechanical round-robin, whose oldest items are mostly governance, spec and QA debt. EPIC-01 (build-and-ship) leads the table under the STEP 3 rotation advisory. The Skill-Silo reading (55.6% pooled, sustained) will probably rise after this release. This is recorded for the Product Owner.

### Risk Register Summary

| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-02, EPIC-03, EPIC-04, EPIC-07 | Production and staging steps in 14 stories (`stage4_backlog_slice.md` header lists them). The governed environment's `DATABASE_URL` is staging. | Medium | Production reads go through the read-only Supabase MCP server, each query shown to the user before it runs. Writes and dispatched runs are Human-Delegation. Sprint Planning STEP 6.2 marks each `post-merge` or files a tracking item. | null |
| RISK-02 | EPIC-02 | ST-12 (P1) needs a source for earnings dates and sectors that does not need Yahoo's session token. A new provider can add cost or a credential, and may need a Strategy or FinOps ruling. | High | Choose the candidate source before sprint planning seals. A paid provider needs FinOps & Resource Architect approval, and a new credential follows `credential_policy.md`. Keep `data_status: "unavailable"` for genuine failures. | null |
| RISK-03 | EPIC-03 | The ST-26 switch-on can lock out CI, scheduled workflows, health checks or staging Playwright runs if a service path is missed. The switch-on is the owner's action in their own accounts. | High | Run ST-27 before the switch-on deploy. Schedule the owner's switch-on window before sprint planning seals, using the service-path list in `access_control_runbook.md`. Record each path's evidence (AC 2). | null |
| RISK-04 | EPIC-08 | Governance-prompt edits are concentrated. ST-77, ST-78, ST-80 and ST-83 edit `execution_prompt.md`. ST-79, ST-86 and ST-89 edit `release_planning_prompt.md`. ST-77, ST-85 and ST-88 edit `post_ship_closure.md`. Each edit needs the CLAUDE.md §6 bump. Two branches can collide on version numbers (CLAUDE.md §8 step 2a). | Medium | All are in one EPIC, in a fixed order: content patches first, splits last. Re-read each Change Log's top row before bumping. | null |
| RISK-05 | EPIC-04 | ST-31's ruling may return several check stories (ST-34–ST-42, up to ~4.2d) to the backlog as `BLG-AI-43` acceptance tests. The changed prompts alter AI output under §13.2. | Low | ST-31 runs first, and its ruling is recorded on each item. A returned story is a scope reduction, not a deviation. Each prompt change bumps `PROMPT_VERSION`. | null |
| RISK-06 | Release-level | 90 stories is 2.5 times v9.20's 36. Per-story overhead (branch, review, DoQ, Playwright) and the frontend sign-off rule dominate. 69 stories are under one day. | Medium | Sprint Planning may phase the release into two sprints of ~28 days each (see the phasing suggestion under Capacity Check). | null |
| RISK-07 | EPIC-05 | Four major dependency upgrades (anthropic SDK 0.105 → 2.x, reportlab 5, framer-motion 14, lucide-react 1.x) can break the build or change visuals. | Medium | One story per upgrade, each with its own CI run. ST-52 and ST-53 carry a design check. ST-48 runs the AI prompt tests before and after. | null |

## Capacity Check

**Effort Band Lookup (ST-14):** `scored_initiatives.md` holds 0 active initiatives (CPS=N/A). All figures are inline STEP 4 estimates under `workforce_capacity.md`'s precedence rule.

**STEP 4 calibration, run on the whole ready pool before selection and reading Scope and AC text:** 14 new one-tier raises (+7.40d in all, +5.00d of them seated), plus 4 carried raises (+2.00d, +1.00d seated). Details are in `run_manifest.md`.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 | 11 | 7.35 |
| EPIC-02 | 14 | 9.40 |
| EPIC-03 | 5 | 2.30 |
| EPIC-04 | 13 | 6.30 |
| EPIC-05 | 10 | 5.90 |
| EPIC-06 | 13 | 7.75 |
| EPIC-07 | 10 | 3.40 |
| EPIC-08 | 14 | 13.55 |
| **Total** | **90** | **55.95** |

Capacity band for this cycle: **~48–56 working days**. This is double the confirmed ~24–28 day band, by the explicit user instruction "double the capacity to help clear backlog" (2026-12-22). 55.95 / 56.00 = **99.9% of the band's top edge**, within band. No story is conditional, so firm scope is 55.95d.

```yaml
artifacts.stage4_5_capacity_check: pass
attributes.capacity_feasible: pass
```

**Phasing suggestion (advisory; the outcome is `pass`, so a Phasing Recommendation is not required).** The per-sprint baseline is still ~24–28 days, so Sprint Planning may run two sprints:
- **Sprint 1 (~28d):** EPIC-02, EPIC-03, EPIC-01 and EPIC-04. These hold the P1, the access-control switch-on, the committed U-items and the AI ruling.
- **Sprint 2 (~28d):** EPIC-05, EPIC-06, EPIC-07 and EPIC-08. These hold dependency upgrades, test health, specs and governance, with the prompt splits last.

## Integrity Validation

### 3.5 Local Model Integrity

Each of the 90 S2-items maps to exactly one EPIC:
- S2-01…11 → EPIC-01
- S2-12…25 → EPIC-02
- S2-26…30 → EPIC-03
- S2-31…43 → EPIC-04
- S2-44…53 → EPIC-05
- S2-54…66 → EPIC-06
- S2-67…76 → EPIC-07
- S2-77…90 → EPIC-08

No item is unmapped or double-mapped, and all 7 RISK-IDs declare a `Relates to`. The in-EPIC orders have no cycles. The two cross-EPIC pairs (ST-24 → ST-69, and ST-27 before ST-26's deploy) are one-way.

```yaml
artifacts.stage3_5_model_integrity: pass
attributes.plan_executable: true
```

### 5.5 Cross-Stage Integrity

Each check below is confirmed by script:
- All 90 S2-IDs map to an EPIC in the Execution Plan table.
- The EPIC-IDs in `stage4_backlog_slice.md` and `stage4_issue_manifest.json` (EPIC-01 to EPIC-08) match the Execution Plan.
- RISK-01 to RISK-07 in the EPIC table all appear in the Risk Register.
- ST-01 to ST-90 in the slice match the issue manifest one to one, with the same S2 order and source IDs. The source set equals the selection output (88 IDs).
- There are no orphaned references.

```yaml
artifacts.stage5_5_cross_stage_integrity: pass
attributes.cross_stage_integrity: pass
```

### 5.7 Decision Record Integrity

Not applicable: no escalations were raised. `decisions--2026-12-22__release-v9.21.md` is present and populated.

## Publish Gate Evaluation

All STEP 6 conditions hold:
- `open_escalations` is empty, and there are no deferred escalations or `deferred_execution_blockers` for this cycle.
- Capacity check, cross-stage integrity, readiness and model integrity all pass; decision record integrity is not applicable.
- `plan_structured`, `plan_executable` and `backlog_committed` are all true.
- Both locks are released.

→ `status = Validated`, `publish_eligible = true`.

## Product Owner Sign-off Summary

- **Capacity:** doubled for this cycle (~48–56 days), by user instruction. 88 items and 90 stories are planned, and the leftover ready pool falls by 14.70 days.
- **Gate edits (informational):** none this run.
- **Overrides to confirm:**
  - `BLG-OPS-232` with `BLG-QA-229` (v9.20 Carry-Forward #3).
  - `BLG-AI-47` ahead of the AI check patches.
  - The standing `BLG-TECH-21` deferral continues. Its AC names the 2027-02-16 accept-risk review-by date, so seat it as a dedicated release before then, or perform the review on schedule.
- **Judgement calls to confirm:**
  - `BLG-OPS-235` is not seated (already met), though the §3 section commits it.
  - `BLG-QA-291` is split into three stories.
  - 14 calibration raises (9 seated).
  - Three items are seated for remainders only.
- **Observation:** the build-and-ship share falls to 24%, because the round-robin's oldest items are debt.
- **For `groom backlog`:**
  - Banner or archive `BLG-OPS-235`, `BLG-GOV-438`, `BLG-GOV-200` and `BLG-GOV-433` (AC 2 met by this run).
  - Remove `BLG-OPS-53`'s scan allow-list entry (review was due 2026-11-22).
- **For the Product Owner:** `current_roadmap.md` §1 still reads "Next planned release: [TBD]", though §3 now has the v9.21 section. This routine may only annotate, so it is left for post-ship closure or `manage roadmap`.
