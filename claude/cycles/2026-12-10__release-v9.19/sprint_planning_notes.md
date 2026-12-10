# Sprint Planning Notes — 2026-12-10__release-v9.19

**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-10
**Cycle:** 2026-12-10__release-v9.19

## Backlog Slice Source

Original: `claude/cycles/2026-12-10__release-v9.19/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (design gate corrections to ST-32, ST-19, ST-18, ST-03, ST-01, ST-04, ST-05). `amended_backlog_slice_path` is empty, so no amendment is active.

## Preflight Record

- **Lifecycle guard:** `status = Design_Gate_Passed`, a valid Sprint Planning entry state (`shared_standards.md` §10.1). Not `Amendment_In_Progress`.
- **Release plan sealed:** `state.json` `status = Published`, `publish_eligible = true`, `open_escalations` empty, `deferred_execution_blockers` empty.
- **Design gate:** `design_gate_required = true` (`state.json` attributes and `.claude_current_state.json`), `design_gate_status = Passed` (`design_gate.md`, 2026-12-10T13:51:51Z). Entered from `Design_Gate_Passed`, so the bypass audit is skipped.
- **Files, roles, write access:** the slice has 6 EPICs and 42 ST items. Every §5 input is present (schema v2: `release_plan.md ## Execution Plan` and `## Capacity Check` replace the pre-v2.11 stage files). All five §4 role files and `lessons_learnt_prompt.md` are present. `.write_test` was created and removed.
- **Branch:** `main`.
- **Open escalations:** `ESC-EXEC-20260910-01` is Deferred (`blocks_execution: false`). Its trigger is `BLG-GOV-399`, which is not in v9.19 scope. No effect on planning.

## Pre-Sprint Required Decisions

`cycle_summary.md` has no `## Pre-sprint Planning Required Decisions` section, because no risk is High with a must-resolve-before-seal disposition. The design gate took the four Product Owner decisions (product name, § rule, chat name, ST-19 decide-only).

## Carry-Forward Items

Carry-forward items reviewed: 3 items from cycle `2026-11-18__release-v9.18` (`lessons_learnt_closure.md ## Carry-Forward`).
1. Seat the v9.19 P2 follow-ups and `BLG-OPS-224`: applied by Release Planning. All twelve v9.19/TBD P2 items are in scope (ST-21–ST-24, ST-26, ST-29, ST-32–ST-34, ST-38 and ST-25), `BLG-SEC-48` stays at v9.20, and `BLG-OPS-224` is ST-30.
2. Run `run roadmap --reason "scheduled"` before `plan release`: not done; carried by Release Planning as an outstanding action for the next rebalance. No action at sprint planning.
3. `BLG-GOV-421` AC 3 check at the next PR touching `claude/system/`: this planning commit does not touch `claude/system/`. The first in-sprint PR that does (EPIC-06, or EPIC-03's ST-25) should run `git log f58acd2d..origin/main -- scripts/prompt_size_baseline.json` and banner `BLG-GOV-421` if it is empty.

## Pre-Sprint Vulnerability Scan

pre-sprint pip-audit: clean. `pip-audit -r backend/requirements.txt --format=json`, run through the project virtualenv (`backend/.venv/bin/python3 -m pip_audit` 2.10.1; system `pip-audit` not on `PATH`): 53 dependencies, 0 vulnerabilities. Trend row appended to `docs/ops/pip_audit_trend_log.md`.

## Pre-Sprint Endpoint Coverage Audit

pre-sprint endpoint coverage audit: clean. `python3 scripts/audit_endpoint_test_coverage.py` exited 0: 95 route decorators across 27 router files, 8 documented `KNOWN_GAPS`, no undocumented gap.

## Hygiene Advisories

- **Prompt change log gaps:** none. The date-scan method found a `prompt_change_log.md` row for every Class 6 prompt's current version (`roadmap_prompt.md` v9.38 on 2026-11-23, `sprint_planning_prompt.md` v3.24 on 2026-10-29, and so on).
- **"Before v9.19 sprint planning" backlog items:** none.

## Scope Review (STEP 3.1)

All 42 slice items are `include`. No item is `defer` or `flag`, and none is conditional.

- **Stale-feature-target check:** none of the 42 source items is archived or bannered ✅ COMPLETE. ST-19's AC 1 is met by the design gate's `positions.md` v2.32 §Stop Direction record, and its AC 2 does not apply (addendum). The story stays in scope to confirm the record and close the item. The build is filed as `BLG-BE-240`. ST-30's production read was done by the user on 2026-12-10, and the story records it. ST-27's and ST-28's gate ACs were restated as met by the release plan.
- **Owner normalisation (`shared_standards.md` §16.11):** ST-18 "Metrics Definitions & Analytics Canonical Owner" → `Metrics Definitions & Analytics Owner`; ST-24 "Frontend Specifications & UX Owner" → `Frontend Specifications & UX Documentation Owner`; ST-27 and EPIC-04 "Head of Backend Engineering" → `Backend Engineering Patterns Owner`.

### Delegation class assignment

| Item | Class | Justification |
|------|-------|---------------|
| ST-01, ST-02, ST-03, ST-04, ST-05 | autonomous | Fast-path (c): locked `help.md` v0.1, `navigation.md` v2.8, `ticker_universe.md` v1.4 and the `app-identity-and-help` and `plain-language-copy` decision records. The Product Owner took the name, chat-name and § rule decisions at the gate. ST-04's AC 1 records the dated decision. |
| ST-06 | delegated_decision | Its AC is a dated Head of UX & Design approval of the `design_system.md` "Error messages" section |
| ST-07, ST-08, ST-09, ST-10, ST-11 | autonomous | ST-07 Design Pre-Approved. ST-08–ST-10 follow the locked `polish-and-motion` decision record. ST-11 changes test scope only. |
| ST-12 | delegated_qa | Manual keyboard, screen-reader (VoiceOver or NVDA) and reflow pass: a human staging run, recorded with its date |
| ST-13, ST-14, ST-15, ST-17, ST-20 | autonomous | Frontend build and tests against locked decisions (`polish-and-motion` §7). ST-13's revised-budget path needs the Head of Engineering's dated approval only if 200 KB is missed (RISK-03). |
| ST-16 | autonomous | One `deploy.yml` setting. AC 1 is post-merge (next deploy). |
| ST-18 | delegated_decision | The Metrics Definitions & Analytics Owner writes and signs `metrics_definitions.md` §Price and Currency Effect before the build (design gate; RISK-06) |
| ST-19 | autonomous | Decision recorded at the gate. The story confirms AC 1, notes AC 2 as not applicable and closes the item. |
| ST-21 | delegated_backend | Production data change, made only with the user's dated go-ahead after the cause is recorded (RISK-04) |
| ST-22 | delegated_decision | AC 1: the Metrics Definitions & Analytics Owner's R-basis ruling is recorded before the code (RISK-05) |
| ST-23 | delegated_backend | The failing numbers come from production debrief inputs, and the six debriefs are regenerated on production (Human-Delegation) |
| ST-24 | autonomous | Design Pre-Approved fix with an API contract test. AC 1 is a staging check, with the user's permission. |
| ST-25, ST-38, ST-39, ST-40, ST-41, ST-42 | autonomous | Governance prompt, hook, script and lint edits under the CLAUDE.md §6 checklist. The Head of Specs Team role is agent-mediated (ST-25 placement, ST-40 option, ST-42 ruling), recorded with date and roles. |
| ST-26, ST-27, ST-28 | autonomous | Static front-end files and ops policy documents. The gate is met (restated AC). |
| ST-29 | autonomous | Workflow and endpoint fix. The completing production run is post-merge if the fix needs a deploy (see sprint backlog). |
| ST-30 | autonomous | The Human-Delegation production read was done by the user on 2026-12-10. The story records the evidence and banners the item. |
| ST-31 | delegated_backend | Production read of November 2026 cost data (Human-Delegation) |
| ST-32, ST-33, ST-34, ST-36, ST-37 | autonomous | ST-32 design and copy were decided at the gate (addendum). The others are backend and frontend fixes with tests and CI checks. ST-34 uses existing tokens (Design Pre-Approved). |
| ST-35 | autonomous | Staging read with the user's permission (memory: `DATABASE_URL` is staging, so ask before any query) |

No `delegated_frontend` items, so LL-v2.0-P4-2 does not apply.

**LL-v2.2-SP-01 design artefacts for `delegated_decision` items:** ST-18 `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md`; ST-22 the R-basis question in `BLG-BE-226` and the v9.18 ST-40 production sample (`decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` for the debrief's §13 conditions). **No design artefact found for ST-06.** A HoST design session should be scheduled before sprint start. This is advisory only: ST-06 writes the standard itself, adapting the pattern named in `BLG-SPEC-240`.

### Named-file writes (STEP 3.1)

- Named-file write: `BLG-UX-06` `Notes` line and `BLG-UX-09` `Notes` line, each recording that its copy part was delivered by v9.19 ST-04's sweep (slice ST-04 scope bullet 3) — authorised under execution_prompt.md §7 named-file rule.
- Named-file write: `BLG-OPS-224` ✅ COMPLETE banner (ST-30 AC 2) — authorised under execution_prompt.md §7 named-file rule.

No `claude/roadmap/*` write is planned. No `strategy_rules.md` write is planned (ST-23, ST-25 and ST-32 cite §13 clauses without changing them). No write to an existing `backlog.md` item's `Scope`, `Acceptance Criteria` or `Gate criteria` field is planned.

For information, outside the named-file rule: ST-25, ST-38, ST-39 and ST-40 edit `execution_prompt.md`, `post_ship_closure.md` or `delivery_verification_prompt.md`, `release_planning_prompt.md` or `roadmap_prompt.md`, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist. ST-12, ST-20 and ST-34 file new follow-up items through `/backlog-add`.

## Deferred Items

| Item | Reason | Next Sprint Candidate? |
|------|--------|----------------------|
| — | None. All 42 slice items are in scope. | — |

## Dependency Map

| Item | Depends On | Type | Status |
|------|-----------|------|--------|
| ST-02, ST-03 | ST-01 (product name, `/Help` view) | Internal | Decisions resolved at gate; build order |
| ST-05 | ST-04 (same copy files and tests) | Internal | Open |
| ST-11 | ST-08, ST-09 | Internal | Open |
| ST-12 | ST-01–ST-11 | Internal | Open; last in EPIC-01 |
| ST-14 | ST-13 | Internal | Open |
| ST-15 | ST-08 (EPIC-01, reduced motion) | Cross-EPIC | Open |
| ST-20 | EPIC-01, ST-13–ST-15 | Cross-EPIC | Open; late in sprint |
| ST-18 | `metrics_definitions.md` §Price and Currency Effect signed | Spec | Open (in-story sign-off) |
| ST-22 | R-basis ruling (Metrics Definitions & Analytics Owner) | Spec | Open (in-story ruling) |
| ST-22 | ST-21 | Internal | Open |
| ST-23 | ST-21, ST-22 | Internal | Open |
| ST-25 | ST-22 (MU worked example) | Internal | Open |
| ST-27, ST-28 | Each other (one policy, cross-referenced) | Internal | Open |
| ST-34 | ST-11, ST-09 (EPIC-01) | Cross-EPIC | Open |
| ST-39 | ST-38 (same prompt, sequential §9.1 bumps) | Internal | Open |
| ST-21 AC 2 | User's dated go-ahead (production) | External | Human-Delegation at sprint start |
| ST-23 AC 1, AC 3 | Production debrief inputs and regeneration | External | Human-Delegation; AC 3 post-merge |
| ST-31 | November 2026 production cost data | External | Human-Delegation at sprint start |
| ST-12 | Human manual accessibility pass | External | Delegated QA |

No circular dependencies.

## Execution Sequence

**Raise at sprint start (Human-Delegations and decisions):** ST-21 production comparison and later go-ahead; ST-23 production debrief inputs; ST-31 November 2026 production cost read; ST-12 manual pass scheduling; ST-18 metric definition; ST-22 R-basis ruling; ST-06 approval; staging-read permission for ST-24 and ST-35.

1. **EPIC-01:** ST-06 (early, so the standard can be cited), ST-01 → ST-02, ST-03; ST-04 → ST-05; ST-07; ST-08, ST-09, ST-10 → ST-11 → ST-12 (last).
2. **EPIC-06:** ST-38 → ST-39; ST-40, ST-41, ST-42.
3. **EPIC-04:** ST-30 (evidence) and ST-26 first; ST-27 with ST-28; ST-29; ST-31.
4. **EPIC-03:** ST-21 → ST-22 (after the ruling) → ST-23; ST-25 after ST-22; ST-24 independent.
5. **EPIC-05:** ST-32, ST-33, ST-36, ST-37, ST-35; ST-34 after ST-11 and ST-09 are on `main` (or rebased on them).
6. **EPIC-02:** ST-13 → ST-14; ST-15 after ST-08; ST-16, ST-17, ST-18 (after the definition), ST-19; ST-20 last.

Autonomous stories go first within each EPIC, while the delegated items raised at sprint start come back.

## Multi-EPIC Execution Notes

**`execution_state.json` owner:** EPIC-01 (first in merge order). Every other EPIC branch checks whether the file exists before creating its own. If it exists, the branch reads it and appends its own EPIC section, never overwriting. No story is `deferred_at_planning` or conditional.

**EPIC merge sequence:** EPIC-01 → EPIC-06 → EPIC-04 → EPIC-03 → EPIC-05 → EPIC-02. EPIC-06 and EPIC-04 may merge earlier than EPIC-01 if ready. EPIC-04 then leaves `public/index.html` to be rebased by EPIC-01. ST-16 may merge on its own.

## Shared-File Ownership Advisory

- **`tests/e2e/accessibility-axe-scan.spec.js`, `runAxeScan`** (EPIC-01 ST-11; EPIC-05 ST-34): EPIC-01 owns. ST-34 rebases (RISK-01).
- **`design_system.md`** (EPIC-01 ST-01 §Overview, ST-04 (if chosen), ST-06, ST-08, ST-09, ST-10): EPIC-01 internal, committed in sequence.
- **`glossary.md` §UI Labels** (EPIC-01 ST-01, ST-04): EPIC-01 internal.
- **`navigation.md`, `help.md`** (EPIC-01 ST-01, ST-02, ST-03): EPIC-01 owns.
- **`public/index.html`** (EPIC-01 ST-01 product name; EPIC-04 ST-26 robots meta; EPIC-02 ST-14 preconnect): EPIC-01 owns; EPIC-04 and EPIC-02 rebase. `public/404.html` is touched by ST-26 only.
- **Copy strings and their tests** (EPIC-01 ST-01, ST-03, ST-04, ST-05; EPIC-05 ST-32 Today item copy): EPIC-01 owns. Grep `tests/e2e` for old body copy (first-time-right #6).
- **Dashboard components and `dashboard.md`** (EPIC-01 ST-07 headings; EPIC-03 ST-24 briefing card; EPIC-05 ST-32 Today list; EPIC-02 ST-14 query keys): EPIC-01 owns. Later EPICs rebase in merge order.
- **`src/pages/TradeHistory.js`, `trade_history.md`** (EPIC-05 ST-33; EPIC-02 ST-18 row detail): EPIC-05 owns; EPIC-02 rebases.
- **Positions page** (EPIC-01 ST-10 numerals; EPIC-05 ST-32 `?split=` deep link, ST-34 contrast fixes): EPIC-01 owns.
- **`openapi.yaml`, `api_changelog.md`, contracts** (EPIC-03 ST-24 chat if the contract changes; EPIC-05 ST-32 `alert_type` `split_to_confirm`, ST-36 if `read_at` is added; EPIC-02 ST-18 `GET /trades` and `GET /analytics/metrics` fields): take the union of paths and the highest version (CLAUDE.md §8 step 3). The first merging EPIC sets the next `openapi.yaml` version.
- **`data_model.md`** (EPIC-03 ST-21 if a unique constraint is added; EPIC-05 ST-32 CHECK constraints, ST-36 if `read_at` is added): EPIC-03 owns; EPIC-05 takes the next DS migration numbers. Run `check_data_model_drift.py` after each merge.
- **`metrics_definitions.md`** (EPIC-03 ST-22; EPIC-05 ST-36; EPIC-02 ST-18): EPIC-03 owns; EPIC-05, then EPIC-02, rebase.
- **Governance files** (`execution_prompt.md` ST-38, ST-39; `release_planning_prompt.md` or `roadmap_prompt.md` ST-40 (EPIC-06); `post_ship_closure.md` or `delivery_verification_prompt.md` ST-25 (EPIC-03); `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` both): EPIC-06 merges first. EPIC-03 rebases and takes the next `OPERATIONAL_GUIDE.md` version. Apply CLAUDE.md §8 step 2a per co-bumped file (RISK-07).
- **`.githooks/pre-commit`** (EPIC-06 ST-41): EPIC-06 only.
- **`.github/workflows/`** (EPIC-02 ST-16 `deploy.yml`, ST-20 Playwright project; EPIC-04 ST-29 volume-check workflow; EPIC-05 ST-37 resolve check; EPIC-06 ST-42 strategy-copy lint): separate files or jobs where possible. A later EPIC that edits the Playwright workflow rebases on the earlier one.
- **`playwright.config`** (EPIC-02 ST-20 320 px and mobile projects): EPIC-02 only.
- **Toast system** (EPIC-02 ST-13 keeps one provider and migrates callers): EPIC-02 merges last, so it migrates any toast calls added by earlier EPICs.
- **Visual baselines** (EPIC-01 ST-07, ST-09, ST-10, ST-01; EPIC-05 ST-34; EPIC-02 ST-15): each EPIC regenerates the baselines it changes after rebasing. EPIC-02 regenerates last.
- **`backend/routers/test.py`, `SystemStatus.js` fallback, `SC-SS-01b`:** no new route is planned (design gate). These apply only if a story adds one (CLAUDE.md §2).
- **`claude/backlog/backlog.md`:** add follow-ups through `/backlog-add` only. Run `scripts/check_backlog_item_integrity.py` after each §8 merge (step 2c).

## Risk Flags

| Risk ID | Associated Item | Mitigation Status |
|---------|----------------|------------------|
| RISK-01 | EPIC-01, EPIC-02, EPIC-05 | Valid. Merge order and shared-file ownership above. ST-11 → ST-34 crosses EPICs one way. |
| RISK-02 | EPIC-01 | Changed: largely retired. All three decisions were taken at the gate (name, § rule, chat name). Stored exit-reason values contain no `§` (addendum ST-04), so no migration is needed. ST-04 still confirms this in a test. |
| RISK-03 | ST-13 | Valid. ST-13 is early in EPIC-02, with the full Playwright suite as an AC. A revised budget needs the owner's dated approval. |
| RISK-04 | EPIC-03, EPIC-04, EPIC-05, ST-16 | Valid; partly met. ST-30's production read is done (2026-12-10). Other production steps are raised at sprint start, and post-merge ACs have named trackers (sprint backlog). |
| RISK-05 | ST-22, ST-23 | Valid. The ruling is recorded before ST-22's code, and ST-23 starts after it. |
| RISK-06 | ST-18 | Valid. The definition is fixed in the design gate decision record. `metrics_definitions.md` is written and signed before the build, and the definition reconciles exactly to `pnl` by unit test. |
| RISK-07 | EPIC-03 ST-25, EPIC-06 | Valid. Sequential commits, a §9.1 Change Log read before each bump, and the size budget check on each commit. EPIC-06 merges before EPIC-03. |

**Multi-vehicle fix-choice check (LP-14):** ST-25 (post-ship closure or delivery verification), ST-40 (option (a) or (b)), ST-24 (no context or a dict) and ST-42 (warning or `--strict`) each name alternatives of the same size, so there is no material effort difference. ST-29 (warm-up and retry, a longer timeout, or an index or cheaper query) is the only one where the vehicle changes the verification path. A query or index fix needs a production deploy before AC 1 can be shown, so AC 1 is marked post-merge in that case, but the effort is similar. The capacity check was `pass`, with no Phasing Recommendation. Nothing to cross-reference.

**Director of Quality readiness (STEP 4.3, agent-mediated):** QA criteria are sufficient for `qa_evidence_EPIC-01` to `qa_evidence_EPIC-06`. Observable UI ACs name Playwright in the slice. ST-04 and ST-05 copy ACs are wording-only and may use FI-P3-02 code review only where no rendering is claimed. The known in-sprint limits are the manual, staging-only and post-merge ACs listed in `sprint_backlog.md`, each with a tracker or a CLAUDE.md §2 filing obligation. No blocking gap.

## Capacity Buffer Floor

27.95 / 28.00 = 0.998, above the 0.95 advisory floor. Sprint Planning proposed lowering ST-19 to 0.15d (27.10, 96.8%). The Product Owner kept ST-19 at 1.00d and chose to proceed in a single sprint, 2026-12-10.

## Pre-Seal Backlog Filings

Filed 2026-12-10 through `/backlog-add`, with Product Owner authorisation (design gate observations for filing):
- `BLG-BE-240`: store each position's distance to stop at the nightly run, and show the stop-direction cue on Positions (the ST-19 build)
- `BLG-FE-340`: add the price and currency effect columns to the trade CSV exports
- `BLG-FE-341`: raise the shared UI primitives' focus ring to the design system's focus appearance

The fourth observation, the `alerts_service.py` "new types default Off" comment, is an in-story obligation for ST-32 and is not filed.

## Outstanding Actions

| Action | Owner | Required Before Seal? |
|--------|-------|----------------------|
| Human-Delegations at sprint start: ST-21 production comparison and the dated go-ahead for the data fix; ST-23 production debrief inputs; ST-31 November 2026 production cost read | Infrastructure & Operations Owner; AI Compliance & Governance Officer; FinOps & Resource Architect | No |
| ST-12 manual accessibility pass (keyboard, screen reader, reflow), human staging run | QA & Testing Owner; Head of UX & Design | No |
| In-story sign-offs before build: ST-18 metric definition, ST-22 R-basis ruling, ST-06 dated approval | Metrics Definitions & Analytics Owner; Head of UX & Design | No |
| Staging-read permission: ST-24 (Dashboard chat answer), ST-35 (Stop Freshness query) | Product Owner (user) | No |
| Record ST-30's 2026-12-10 production evidence in `qa_evidence_EPIC-04.md` and banner `BLG-OPS-224` | Infrastructure & Operations Owner | No |
| `BLG-GOV-421` AC 3 check at the first in-sprint PR touching `claude/system/` (v9.18 Carry-Forward #3) | Sprint Execution Engine | No |
| Schedule a HoST design session for ST-06 (LL-v2.2-SP-01, advisory) | Head of Specs Team | No |
| For any staging-only AC whose sign-off is deferred past merge, file a backlog item before the PR opens (CLAUDE.md §2) | QA & Testing Owner | No |
