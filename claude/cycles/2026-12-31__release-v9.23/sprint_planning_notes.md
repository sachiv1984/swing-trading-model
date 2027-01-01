# Sprint Planning Notes — 2026-12-31__release-v9.23

**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2027-01-01
**Cycle:** 2026-12-31__release-v9.23

## Preflight Record

- **Invocation:** `plan sprint` (active cycle, standard mode).
- **Lifecycle guard:** `Design_Gate_Passed` is a valid entry state. No amendment is active.
- **Release plan:** `Published`, `publish_eligible = true`, no open escalations, no deferred execution blockers.
- **Design gate:** Passed ✅ (2026-12-31). Bypass audit skipped.
- **Files, roles, write access:** present; the write test passed. Since the plan, the Facilitator has merged into the PMO Lead and the QA Lead into the QA & Testing Owner.
- **Branch:** `main`, level with GitHub.
- **Load summary:** 7 EPICs, 108 stories, 56.00d ceiling, no deferred execution blockers.

## Backlog Slice Source

Original — `claude/cycles/2026-12-31__release-v9.23/stage4_backlog_slice.md`, read with `stage4_backlog_slice_addendum.md`. No amendment.

## Carry-Forward Items

Carry-forward items reviewed: 3 items from cycle `2026-12-29__release-v9.22`.
1. `BLG-BE-251`: met and marked complete on 2027-01-01 (`f225c5995`).
2. Rebalance before v9.23: not run, by Product Owner decision. The build-share floor is ST-98.
3. Eleven post-merge criteria: they stay with their own items.

## Pre-sprint Required Decisions

`cycle_summary.md` lists design decisions only. The design gate settled all of them (2026-12-31).

## Pre-Sprint Vulnerability Scan

`backend/.venv/bin/pip-audit -r backend/requirements.txt`: 52 dependencies, **1 finding**, the same as v9.22: `pillow` 13.0.0, CVE-2026-137940, no fixed version, recorded as moderate at v9.21. `BLG-OPS-236` tracks it. Trend row added to `docs/ops/pip_audit_trend_log.md`.

## Endpoint Test Coverage Audit

Pre-sprint endpoint coverage audit: clean. 95 route decorators in 27 files; 8 documented `KNOWN_GAPS`.

## Hygiene Advisories

- **Prompt change log gaps (date-scan):** none. The scan printed mismatches only for files still at v1.0 or v1.1 and for `backlog_management_prompt.md`, where the newest row names another file; its own row (2026-12-31) gives v1.21, the current version.

## Pre-Sprint Backlog Advisory

No backlog item has `Provisional-Target: Before v9.23 sprint planning`.

## Scope Classification

All 108 slice items are `include`.
- **Stale-target check:** all 108 source items are live. ST-68 and ST-78 are mostly met on `main` and stay as small remainders (see their notes in `sprint_backlog.md`).
- **Criteria checked against the code (§4.3):** one corrected, ST-90 AC 3. The design gate checked the page and field criteria of its 55 screen-related items the day before; this run re-checked a sample of the others by search and by running the ST-83 and ST-88 tests, which fail as described.
- **Owner fields:** four old or qualified names were written as canonical roles (ST-56, ST-69, ST-85, ST-86).
- **New since the plan:** database changes go through the approved migration workflow (`docs/ops/database_migration_governance.md`), and `main` changes only through pull requests. This affects ST-13 and ST-65 for certain, and ST-43, ST-56 and ST-62 if they change the database.
- **QA sign-off:** each EPIC needs a recorded `quality-verifier` review, plus any reviewer that `check_independent_signoff.py` asks for.

### Delegation Classes

| Class | Stories |
|-------|---------|
| autonomous | 92: ST-01, ST-02, ST-03, ST-04, ST-05, ST-06, ST-07, ST-08, ST-09, ST-10, ST-11, ST-12, ST-14, ST-15, ST-16, ST-17, ST-18, ST-19, ST-20, ST-21, ST-22, ST-23, ST-24, ST-25, ST-26, ST-27, ST-28, ST-29, ST-30, ST-31, ST-32, ST-33, ST-34, ST-35, ST-36, ST-37, ST-38, ST-39, ST-40, ST-41, ST-42, ST-43, ST-44, ST-45, ST-46, ST-47, ST-48, ST-49, ST-50, ST-51, ST-52, ST-53, ST-54, ST-55, ST-57, ST-58, ST-59, ST-60, ST-61, ST-62, ST-63, ST-64, ST-66, ST-67, ST-68, ST-69, ST-70, ST-73, ST-76, ST-77, ST-78, ST-79, ST-82, ST-83, ST-88, ST-89, ST-90, ST-91, ST-92, ST-93, ST-94, ST-95, ST-99, ST-100, ST-101, ST-102, ST-103, ST-104, ST-105, ST-106, ST-107, ST-108 |
| delegated_backend | 4: ST-13, ST-65, ST-75, ST-85 |
| delegated_qa | 2: ST-80, ST-81 |
| delegated_decision | 10: ST-56, ST-71, ST-72, ST-74, ST-84, ST-86, ST-87, ST-96, ST-97, ST-98 |

No story is `delegated_frontend`: every screen story has a locked spec or design record. Of the `delegated_decision` stories only ST-74 has a design record; the others are single rulings (LL-v2.2-SP-01, advisory).

### Named-File Write Check

- Named-file write: `claude/backlog/backlog.md` `BLG-BE-227`, **Notes**: the cause of each of the three debrief stop cases (ST-53 AC 2) — authorised under execution_prompt.md §7 named-file rule
- Named-file write: `claude/backlog/backlog.md` `BLG-BE-248`, **Notes**: the cause for each of the two trades (ST-56 AC 1) — authorised under execution_prompt.md §7 named-file rule
- No story writes `strategy_rules.md` or a roadmap file.

## Deferred Items

| Item | Reason | Next Sprint Candidate? |
|------|--------|----------------------|
| — | None. | — |

## Dependency Map

| Item | Depends On | Type | Status |
|------|-----------|------|--------|
| ST-06 | ST-64 (EPIC-04) | Cross-EPIC | Open: sequenced |
| ST-07 | ST-06 | Internal | Open: sequenced |
| ST-09 | ST-01 | Internal | Open: sequenced |
| ST-10 | ST-01 | Internal | Open: sequenced |
| ST-15 | ST-14 | Internal | Open: sequenced |
| ST-20 | ST-19 | Internal | Open: sequenced |
| ST-32 | ST-61 (EPIC-04) | Cross-EPIC | Open: sequenced |
| ST-44 | ST-43 | Internal | Open: sequenced |
| ST-45 | ST-44 | Internal | Open: sequenced |
| ST-47 | ST-44 | Internal | Open: sequenced |
| ST-48 | ST-31 (EPIC-02) | Cross-EPIC | Open: sequenced |
| ST-50 | ST-49 | Internal | Open: sequenced |
| ST-54 | ST-53 | Internal | Open: sequenced |
| ST-55 | ST-53 | Internal | Open: sequenced |
| ST-64 | ST-63 | Internal | Open: sequenced |
| ST-73 | ST-72 | Internal | Open: sequenced |
| ST-81 | ST-79, ST-80 | Internal | Open: sequenced |
| ST-95 | ST-94, ST-105 (EPIC-07) | Cross-EPIC | Open: sequenced |
| ST-97 | ST-93, ST-94, ST-95 | Internal | Open: sequenced |
| ST-99 | ST-98 | Internal | Open: sequenced |
| ST-100 | ST-98 | Internal | Open: sequenced |
| ST-101 | ST-100 | Internal | Open: sequenced |
| ST-102 | ST-99 | Internal | Open: sequenced |
| ST-13 | Its own migration, run on production | External | Open: user approves the run |

No circular dependency.

## Execution Sequence

1. **EPIC-05:** ST-71 first (due from 2027-01-05); ST-75 and ST-76 (P2); ST-72 → ST-73; ST-74, ST-77, ST-78.
2. **EPIC-04:** ST-49 → ST-50; ST-53 → ST-54, ST-55; ST-63 → ST-64; then the rest.
3. **EPIC-01:** ST-13 migration file first, on its own pull request; ST-01 → ST-09, ST-10; ST-02, ST-03, ST-04 (P2); ST-06 → ST-07; ST-14 → ST-15; ST-05, ST-08, ST-11, ST-12, ST-16; ST-13 code.
4. **EPIC-02:** ST-17, ST-18; ST-19 → ST-20; ST-21 to ST-33 in any order.
5. **EPIC-03:** ST-34; ST-43 → ST-44 → ST-45, ST-47; ST-46; ST-35 to ST-42; ST-48.
6. **EPIC-07:** ST-98 → ST-99 → ST-100 with ST-101; ST-102 after ST-99; ST-103, ST-104; ST-105 to ST-108.
7. **EPIC-06:** ST-79, ST-80; ST-82 to ST-92; ST-93; ST-94 → ST-95 → ST-97; ST-96. ST-81 runs on `main` after ST-79 and ST-80 merge.

## Multi-EPIC Execution Notes

- **`execution_state.json` owner:** EPIC-05, first in execution order. Sprint Execution STEP 0 creates the file on `main`; each branch starts from main's copy.
- **Merge order:** EPIC-05 → EPIC-04 → EPIC-01 → EPIC-02 → EPIC-03 → EPIC-07 → EPIC-06. Reasons are in `sprint_backlog.md`.
- **Staging deploys only from `main`, or by dispatch.** Staging ACs that need the new code wait for the merge and are marked `post-merge`.

## Shared-File Ownership Advisory

See the table in `sprint_backlog.md § Merge Order`.

## Risk Flags

| Risk ID | Associated Item | Mitigation Status |
|---------|----------------|------------------|
| RISK-01 | EPIC-04, 05, 06 | Valid: each such AC is marked and tracked |
| RISK-02 | EPIC-05 ST-75 | Valid: new key, prices seen, then revoke |
| RISK-03 | EPIC-01, 02, 03 | **Closed:** the design gate settled every screen decision |
| RISK-04 | EPIC-07 | Valid: fixed order, one bump per file |
| RISK-05 | EPIC-06 ST-81, ST-97 | Valid: user approves the reset and the verdict list |
| RISK-06 | EPIC-01 ST-13; EPIC-04 ST-65 | **Changed:** both go through the migration workflow. ST-13's columns must exist before its code ships |
| RISK-07 | EPIC-06 ST-84, ST-85, ST-96 | Valid: each merges only when `main` passes it |
| RISK-08 | Release-level | Valid: no spare capacity. Each EPIC merges on its own, so value ships early if the sprint runs long |

- **Multi-vehicle fix-choice check:** no risk names alternative fixes. ST-62's scope does: a unique insert, or the exit variant. Both fit 0.5d.

## Capacity

55.35d of stories against 55.16d available, 0.19d over. The release plan's outcome was `pass`, so no WARN acknowledgement applies; this over-allocation comes from the re-estimates. Decision: accepted by the Product Owner, one sprint, 2027-01-01. The two-sprint phasing suggestion was declined.

## Outstanding Actions

| Action | Owner | Required Before Seal? |
|--------|-------|----------------------|
| Confirm goal, scope, capacity, the ST-90 correction and the release-plan judgement calls | Product Owner | Done: confirmed, 2027-01-01 |
| Create the new Alpaca key, revoke the old one once prices load, and say whether the paper key is set (ST-75) | Cybersecurity & Trust Lead | No |
| Approve the production runs of the database migrations (ST-13, ST-65, and ST-43 or ST-62 if they need one) | Product Owner | No |
| Approve the staging reset at the time (ST-81) | Product Owner | No |
| Add the Jest check to `main`'s required list (ST-85) | Infrastructure & Operations Owner | No |
| Go-ahead for the paid AI outputs: production samples (ST-71) and 10 staging drafts (ST-73) | Product Owner | No |
| Rulings before build: ST-56 (any record correction), ST-71, ST-72, ST-74, ST-84, ST-86, ST-87, ST-96, ST-97, ST-98 | Named owners | No |
| Agree what the recorded real trades may show in a public repository (ST-54) | Product Owner | No |
| Check each `post-merge` AC when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the pull request opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Outside this sprint: the AI feature usage review falls due 2027-01-03 (`BLG-GOV-382`) | Product Owner | No |
