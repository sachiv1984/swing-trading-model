# Sprint Planning Notes — 2026-12-29__release-v9.22

**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-29
**Cycle:** 2026-12-29__release-v9.22

## Preflight Record

- **Invocation:** `plan sprint --cycle 2026-12-29__release-v9.22`, standard mode.
- **Lifecycle guard:** `Design_Gate_Passed` is a valid entry state. No amendment is active.
- **Release plan:** `Published`, `publish_eligible = true`, no open escalations, no deferred execution blockers.
- **Design gate:** Passed (2026-12-29). Bypass audit skipped.
- **Files, roles, write access:** all present; write test passed.
- **Branch:** `main`. The session opened on `governance/2026-12-29-release-v9.22`, whose PR #2518 had already merged (`55dd94e3c`). The branch held nothing `main` lacked, so the engine switched to `main` before STEP 0.

## Backlog Slice Source

Original: `claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice.md`, read with `stage4_backlog_slice_addendum.md`. No amendment.

## Carry-Forward Items

Carry-forward items reviewed: 4 items from cycle `2026-12-22__release-v9.21`.
1. `BLG-BE-251`: the month-end production read is due from 2027-01-01. It belongs to Post-Ship Closure and Delivery Verification; no story here.
2. The 12 accepted P1/P2 findings: all seated.
3. Seven open post-merge criteria: tracked under their own items. This sprint's `sprint_backlog.md` carries the first Production-only ACs table (`BLG-QA-293`).
4. Build-share floor: waits for the next rebalance.

## Pre-sprint Required Decisions

| Decision | Owner | Status |
|----------|-------|--------|
| [RISK-01] CI allowance re-scope (ST-57) | Product Owner; Infrastructure & Operations Owner; FinOps & Resource Architect | **Resolved 2026-12-29** (the user, in session): the repository stays public, with no paid plan. Recorded in `decisions--2026-12-29__release-v9.22.md` |

Checked 2026-12-29 through the GitHub API: the repository is public, and `main` has five required checks with administrator bypass.

## Pre-Sprint Vulnerability Scan

`backend/.venv/bin/pip-audit -r backend/requirements.txt`: 52 dependencies, **1 finding**, unchanged from v9.21: `pillow` 13.0.0, CVE-2026-137940, moderate, no fixed version. `BLG-OPS-236` tracks it. It is not High or Critical, so no acceptance is required before seal. Trend row appended to `docs/ops/pip_audit_trend_log.md`.

## Endpoint Test Coverage Audit

Pre-sprint endpoint coverage audit: clean. 95 route decorators in 27 files; 8 documented `KNOWN_GAPS`.

## Hygiene Advisories

- **Prompt change log gaps (date-scan):** none. Every v1.0 file the scan listed is still at its first version.

## Pre-Sprint Backlog Advisory

No backlog item has `Provisional-Target: Before v9.22 sprint planning`.

## Scope Classification

All 120 slice items are `include`.
- **Stale-feature-target check:** all 120 source items are live and none is archived. ST-12, ST-13, ST-23, ST-27, ST-29, ST-31, ST-32 and ST-35 target work that has partly or wholly shipped or been decided; they stay in as small remainders.
- **Criteria checked against the code (§4.3):** four corrected with the Product Owner's agreement (see `sprint_backlog.md`). Out-of-date counts that no criterion depends on are in the story notes: ST-84 (100 of 205 specs missing, not 55 of 159), ST-116 (49 headings, not 40) and ST-91 (M-04 already fixed).
- **Owner fields:** "Backend Engineering Lead" (ST-39) is written as Backend Engineering Patterns Owner, and "(agreement)" is dropped from ST-60. `check_sprint_backlog_owners.py` exits 0.

### Delegation Classes

| Class | Stories |
|-------|---------|
| autonomous | 98: ST-01, ST-02, ST-03, ST-04, ST-05, ST-06, ST-07, ST-08, ST-09, ST-10, ST-11, ST-12, ST-13, ST-14, ST-15, ST-16, ST-17, ST-18, ST-19, ST-20, ST-21, ST-22, ST-23, ST-24, ST-25, ST-26, ST-27, ST-28, ST-29, ST-30, ST-31, ST-32, ST-33, ST-34, ST-35, ST-36, ST-37, ST-38, ST-39, ST-40, ST-41, ST-42, ST-43, ST-45, ST-46, ST-47, ST-48, ST-49, ST-50, ST-51, ST-52, ST-56, ST-59, ST-62, ST-63, ST-64, ST-65, ST-66, ST-67, ST-68, ST-70, ST-71, ST-72, ST-73, ST-75, ST-77, ST-78, ST-80, ST-81, ST-83, ST-84, ST-85, ST-86, ST-88, ST-89, ST-92, ST-93, ST-94, ST-95, ST-96, ST-97, ST-98, ST-99, ST-100, ST-101, ST-102, ST-103, ST-104, ST-105, ST-106, ST-107, ST-108, ST-109, ST-112, ST-113, ST-114, ST-117, ST-120 |
| delegated_backend | ST-55, ST-57, ST-58, ST-61, ST-74 |
| delegated_qa | ST-90, ST-91 |
| delegated_decision | ST-44, ST-53, ST-54, ST-60, ST-69, ST-76, ST-79, ST-82, ST-87, ST-110, ST-111, ST-115, ST-116, ST-118, ST-119 |

No story is `delegated_frontend`: every UI story has a locked spec or design record. For LL-v2.2-SP-01, only ST-79 has a design artefact; the other decisions are single rulings recorded before the change (advisory).

### Named-File Write Check

- Named-file write: `strategy_rules.md` §8.3: replace "Available at any time." with "Available at any time, except while a detected stock split is unconfirmed (§9.1): confirm the split first." (ST-56 AC 1) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-29
- Named-file write: `strategy_rules.md` Change Log, Date cells of rows 1.17 and 1.20: 17 October 2026 and 30 October 2026 (ST-50 AC 1) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-29
- Named-file write: `strategy_rules.md` §4.1.4: add "`FxRate <= 0`, when the user supplies the rate for a US position" to the invalid list (ST-46 Scope) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-29
- Named-file write: `strategy_rules.md` §13.5, generate-plan roster row: cite the new review record (ST-82 AC 2) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-29
- Named-file write: `claude/roadmap/current_roadmap.md` §5, Arc 5, SI-02 gate text only (the table row and the readings block beneath it): corrected query, and old readings marked as wrong-join readings (ST-117 AC 1) — authorised under execution_prompt.md §7 named-file rule case (a)
- No existing `backlog.md` item is edited. ST-118 records its decision in the QA evidence log. ST-112's check reads the next-due value from its decision record, not the roadmap.

**Strategy owner's recommendation.** The user asked for it before confirming, 2026-12-29. The role recommended all four, and the user then confirmed them:
- **§8.3:** the app has refused these exits since v9.18, because they would record profit from pre-split shares at a post-split price. The app only records exits, so this blocks no sale at the broker. Documentation only.
- **Dates:** ruling `ESC-EXEC-20261104-03` dates a behavioural version by its merge to `main`: PR #2071 on 17 October and PR #2131 on 30 October 2026. The front-end deploy failed from 15 to 30 October, but the version stamp comes from the backend, which deploys separately. ST-50 AC 2 checks the stamps.
- **v1.20:** v1.21 also merged on 30 October, so v1.20's window becomes empty, as v1.1's is.
- **§4.1.4:** the sizing code divides by this rate. No valid result changes.
- **§13.5:** adds a citation only.

## Deferred Items

| Item | Reason | Next Sprint Candidate? |
|------|--------|----------------------|
| — | None. | — |

## Dependency Map

| Item | Depends On | Type | Status |
|------|-----------|------|--------|
| ST-05 | ST-04 | Internal | Open: sequenced |
| ST-06 | ST-04 | Internal | Open: sequenced |
| ST-07 | ST-04 | Internal | Open: sequenced |
| ST-08 | ST-04; built with ST-09 | Internal | Open: sequenced |
| ST-09 | ST-04; built with ST-08 | Internal | Open: sequenced |
| ST-10 | ST-04; built with ST-11 | Internal | Open: sequenced |
| ST-11 | ST-04; built with ST-10 | Internal | Open: sequenced |
| ST-13 | ST-09 | Internal | Open: sequenced |
| ST-14 | ST-04 | Internal | Open: sequenced |
| ST-17 | ST-03, ST-04, ST-13 | Internal | Open: sequenced |
| ST-19 | ST-18 | Internal | Open: sequenced |
| ST-22 | ST-21 | Internal | Open: sequenced |
| ST-26 | ST-25 | Internal | Open: sequenced |
| ST-28 | Cross-EPIC: ST-48 (EPIC-03) merges first, same service | Cross-EPIC | Open: sequenced |
| ST-34 | ST-33. Cross-EPIC: EPIC-01 merged first | Cross-EPIC | Open: sequenced |
| ST-43 | ST-42 | Internal | Open: sequenced |
| ST-58 | ST-57 | Internal | Open: sequenced |
| ST-59 | ST-58 | Internal | Open: sequenced |
| ST-65 | ST-57 to ST-64 (times the finished set-up) | Internal | Open: sequenced |
| ST-72 | ST-67 if both edit the same workflow | Internal | Open: sequenced |
| ST-79 | ST-78 | Internal | Open: sequenced |
| ST-80 | Cross-EPIC: ST-28 and ST-48 merge first, same service | Cross-EPIC | Open: sequenced |
| ST-82 | ST-81 | Internal | Open: sequenced |
| ST-84 | ST-83 | Internal | Open: sequenced |
| ST-91 | Cross-EPIC: ST-54 (EPIC-03) on staging | Cross-EPIC | Open: sequenced |
| ST-94 | Cross-EPIC: ST-34 (EPIC-02) merges first | Cross-EPIC | Open: sequenced |
| ST-102 | ST-99, ST-101 | Internal | Open: sequenced |
| ST-103 | Cross-EPIC: ST-65 (EPIC-04) merges first, same prompt | Cross-EPIC | Open: sequenced |
| ST-105 | ST-104 | Internal | Open: sequenced |
| ST-111 | ST-110 | Internal | Open: sequenced |
| ST-114 | Cross-EPIC: ST-65 (EPIC-04) merges first, same prompt | Cross-EPIC | Open: sequenced |
| ST-116 | ST-115 | Internal | Open: sequenced |

No circular dependency.

## Execution Sequence

1. **EPIC-04:** ST-57 → ST-58 → ST-59; ST-60, ST-61, ST-62, ST-63, ST-64; ST-65 last.
2. **EPIC-03:** ST-38 first; then P2s ST-39, ST-40, ST-41; ST-42 → ST-43; ST-54 early, for ST-91; ST-44 to ST-49, ST-51 to ST-53, ST-55; `strategy_rules.md` stories ST-56, ST-46, ST-50, one commit each.
3. **EPIC-05:** ST-66, ST-67, ST-69 (P2); ST-72 after ST-67; the rest in any order.
4. **EPIC-01:** ST-01, ST-02, ST-03; ST-04; ST-05, ST-06, ST-07; ST-08 with ST-09; ST-10 with ST-11; ST-13; ST-12, ST-14, ST-15, ST-16; ST-17 last.
5. **EPIC-02:** ST-18 → ST-19; ST-20; ST-21 → ST-22; ST-23, ST-24; ST-25 → ST-26; ST-27 to ST-32; ST-35 to ST-37; ST-33 → ST-34 last.
6. **EPIC-06:** ST-77; ST-78 → ST-79; ST-80; ST-81 → ST-82.
7. **EPIC-07:** ST-90 and ST-91 once staging is ready; ST-85 to ST-89, ST-92 to ST-97; ST-83 → ST-84 last.
8. **EPIC-08:** story order, one prompt file at a time: ST-98 to ST-103; ST-104 → ST-105; ST-106 to ST-109; ST-110 → ST-111; ST-112 to ST-114; ST-115 → ST-116; ST-117 to ST-120.

## Multi-EPIC Execution Notes

- **`execution_state.json` owner:** EPIC-04, first in execution order. Sprint Execution STEP 0 creates the file on `main`; each branch starts from main's copy.
- **Merge order:** EPIC-04 → EPIC-03 → EPIC-05 → EPIC-01 → EPIC-02 → EPIC-06 → EPIC-07 → EPIC-08.
- **Staging deploys only from `main`** (`staging-deploy.yml`), or by dispatch. Staging ACs therefore wait for the EPIC's merge and are marked `post-merge`.

## Shared-File Ownership Advisory

See the table in `sprint_backlog.md § Merge Order`.

## Risk Flags

| Risk ID | Associated Item | Mitigation Status |
|---------|----------------|------------------|
| RISK-01 | EPIC-04 ST-57 | **Closed:** the repository stays public. ST-57 lowered to 1d |
| RISK-02 | EPIC-03, 05, 06, 07 | Valid: every such AC is marked and tracked. Queries are shown to the user first, on production and staging |
| RISK-03 | EPIC-03 ST-38 | Valid: measure first; a hosting cause goes to the Product Owner |
| RISK-04 | EPIC-08, EPIC-04 | Valid: ST-65 merges first and EPIC-08 last |
| RISK-05 | EPIC-01, EPIC-02 | **Closed:** the design gate settled every screen decision |
| RISK-06 | Release-level | Valid, and higher than planned: one 120-story sprint with 0.10d spare. Each EPIC merges on its own, so value ships early if the sprint runs long |
| RISK-07 | EPIC-04 | Valid: keep check names; the owner changes the required list |
| RISK-08 | EPIC-01, 03, 06 | **Changed:** four `strategy_rules.md` writes, all confirmed. ST-16 no longer writes one |

- **Multi-vehicle fix-choice check:** RISK-03 names no fix yet. If ST-38 needs shared connections as well as parallel price reads, it could pass its 2.5d. The phasing suggestion was declined, so an overrun comes out of EPIC-08's P3 stories.

## Capacity

55.90 / 56.00 = 99.8%. Outcome `pass`, so no WARN acknowledgement is needed. The optional two-sprint phasing was offered and **declined** by the Product Owner on 2026-12-29: one plan, one sprint.

## Outstanding Actions

| Action | Owner | Required Before Seal? |
|--------|-------|----------------------|
| Confirm goal, scope, capacity, corrections and release-plan judgement calls | Product Owner | Done: confirmed, 2026-12-29 |
| Confirm the four `strategy_rules.md` named-file writes | Strategy Rules & System Intent Owner | Done: confirmed, 2026-12-29 |
| Read the billing page and record the figures (ST-57) | Infrastructure & Operations Owner | No |
| Add the new checks to `main`'s required list once each has run there (ST-58, ST-61) | Infrastructure & Operations Owner | No |
| Run the `settings` migration on staging and production (ST-55) | Data Model & Domain Schema Owner | No |
| Read Render's log retention for both services (ST-74) | Infrastructure & Operations Owner | No |
| Go-ahead for the 10 paid AI drafts on staging (ST-81) and for any production data correction (ST-53) | Product Owner | No |
| Staging checks (ST-90, ST-91) | QA & Testing Owner | No |
| In-story rulings before build: ST-44, ST-53, ST-54, ST-60, ST-69, ST-76, ST-79, ST-82, ST-87, ST-110, ST-111, ST-115, ST-116, ST-118, ST-119 | Named owners | No |
| Each `post-merge` AC is checked when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the pull request opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Design-session advisory (LL-v2.2-SP-01): of the `delegated_decision` stories, only ST-79 has a design record | Head of Specs Team | No |
| For `groom backlog`: close `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101`, `BLG-FE-279`, `BLG-GOV-396`, `BLG-GOV-419` and `BLG-GOV-439` if not yet bannered (release plan) | PMO Lead | No |

## Observations for Filing

- **Research View signal order** (design gate observation): `backend/routers/research.py:171–175` sorts in reverse, so a `new` signal comes last when a ticker has two on one day. Not filed here, because this routine may not write `backlog.md`; ST-21's note carries it.
