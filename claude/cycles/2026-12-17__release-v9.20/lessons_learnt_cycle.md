Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-22
Cycle: 2026-12-17__release-v9.20

---

## Phase 3

**Phase:** Sprint Execution
**Cycle:** 2026-12-17__release-v9.20
**Section anchor:** `## Phase 3` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-22
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `execution_prompt.md` (STEP 5.4); cycle_id `2026-12-17__release-v9.20`; phase Phase 3; prior_cycle_id `2026-12-10__release-v9.19`.
**Prior cycle checked:** 2026-12-10__release-v9.19 (`lessons_learnt_cycle.md` `## Phase 3`). It filed 4 friction items, all deferred. Each was re-checked against `prompt_change_log.md` as it stands at this run, by patch ID, and the named target file was read directly (BLG-GOV-312, LL-v9.1-Closure-01):
1. **An escalation was in the state file but not in the escalations file** (`LL-v9.19-P3-01`, `scripts/check_execution_state_consistency.py` plus §9.2). **Applied** by this cycle's ST-33 (`BLG-GOV-435`; `execution_prompt.md` v3.101→v3.102, `prompt_change_log.md` 2026-12-18). It did not recur: all four of this cycle's `ESC-EXEC-*` records have a heading in `execution_escalations.md`, and the script passes. **Resolved.**
2. **P2 found defects reached sprint close without a PO and DoQ acceptance** (`LL-v9.19-P3-02`, `execution_prompt.md` STEP 4 Merge Gate Confirmations and STEP 5.3). **Applied** in v3.100→v3.101 (`prompt_change_log.md` 2026-12-17), before this cycle's first merge. **It recurred:** see friction item 1 and the Recurrence Escalation below.
3. **A merged EPIC's stories stayed `done`** (`LL-v9.19-P3-03`, the consistency script plus §9.2). **Applied** by ST-33 (same commit as item 1). One more instance happened before the fix reached `main`: EPIC-01 merged at 08:23:56Z on 2026-12-18 with ST-01–ST-08 left `done`. ST-33's check, still on its branch, caught it, and the stories were normalised at 08:28:27Z. EPIC-06 merged at 09:54:01Z, and no instance followed. **Resolved.**
4. **Secret Scan failed only after the PR opened** (`BLG-OPS-231`, `execution_prompt.md` §3.2.B). **Applied** by ST-13 (v3.102→v3.103, `prompt_change_log.md` 2026-12-18, `scripts/pre_pr_secret_scan.sh`). EPIC-05's pre-PR scan ran clean. This cycle's process notes and QA evidence record no gitleaks failure after a PR opened. **Resolved.**

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **Post-merge P2 filings again reached sprint close without a PO and DoQ acceptance.** `BLG-OPS-234` and `BLG-OPS-235` (P2) were filed on 2026-12-21 during ST-09's runbook §3 Part B, after EPIC-02 merged. `BLG-AI-44` (P2) was filed on 2026-12-22 from ST-14's post-merge production re-run, after EPIC-03 merged. STEP 4's post-merge rule (`LL-v9.19-P3-02`) says to ask for the acceptance in that session. It was not asked in either session, because both sessions ran outside `run sprint` and nothing triggers the rule there. Part B progress was also not recorded in `delegation_log.md` or `qa_evidence_EPIC-02.md`: it showed only in the new items' `**Source:**` lines. STEP 5.3's backlog `**Source:**` check caught all three. The user accepted them at 2026-12-22T18:09:38Z. Classification: Type A — Governance Drift: A documented rule or header requirement was ignored or missed. **Blast radius:** Delivery Verification §7 would have stopped on three missing acceptances. Caught at STEP 5.3. Recovery cost: low (one ruling, two record edits). Propagation path: any post-merge AC check run as a standalone session. **Recurrence:** Recurrence (scope gap of `LL-v9.19-P3-02`). This is the second scope-gap item against the same mechanism within 3 cycles (v9.19's item was a scope gap of `LL-v9.16-P3-05`), so it is escalated (§3.7). | Phase 3 | A | decision | **Escalated for design review (§3.7), not a narrow patch.** Mechanism: `execution_prompt.md` STEP 4 "Merge Gate Confirmations" P1/P2 line and its post-merge clause, the STEP 5.3 `**Source:**` check, and their reader `delivery_verification_prompt.md` §7. Proposal for the Head of Specs Team: make it mechanical at filing time. A commit-time check (for example in `scripts/check_staged_backlog_ids.py`, or the `/backlog-add` skill) fails a staged new `backlog.md` item at P1/P2 whose `**Source:**` names the active cycle unless a `qa_evidence_EPIC-xx.md` Merge Gate Confirmations row names it. STEP 5.3 stays as the backstop. Also consider asking post-merge sessions to append a progress line to the story's delegation record. | Head of Specs Team | Post-ship closure `2026-12-17__release-v9.20` |
| **A Human-Delegation step leaked a secret to a public run log.** At ST-09 runbook §3 Part B (2026-12-21), `EDGE_SHARED_SECRET` had been added to the Worker as a plain-text variable. The first `wrangler deploy` (run 50764929008) removed it, so the Worker refused every request (fail-closed), and wrangler's config diff printed the old value into the log of this public repository. The log was deleted and the secret rotated the same day. Runbook §3 step 2 did not say the Worker value must be of type Secret, and `deploy.yml` does not check this. Classification: Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced. **Blast radius:** one credential exposed for part of a day, then rotated; production access layer down until fixed. Caught by the owner at the first deploy. Recovery cost: medium (rotation across GitHub, Worker and Render). Propagation path: any later re-deploy after a dashboard edit. **Recurrence:** No (first Worker deploy). | Phase 3 | C | defer | **Deferred patch:** File `.github/workflows/deploy.yml` (Worker path) and `docs/ops/access_control_runbook.md` §3 step 2. Before `wrangler deploy`, fail unless `wrangler secret list` shows `EDGE_SHARED_SECRET` as a secret. In the runbook, state "type Secret", and set `preview_urls = false` in `edge/wrangler.toml`. Filed as `BLG-OPS-234` (P2), accepted by the PO and DoQ 2026-12-22T18:09:38Z. | Infrastructure & Operations Owner | `v9.21` (`BLG-OPS-234`) |
| **The full Playwright suite cannot finish in the execution environment.** ST-31's method calls for regenerating the state-changing action inventory from a full-suite call log. Two local full runs could not finish on the 2-CPU, 3 GB sandbox, so the user ruled (2026-12-22) to use a targeted run (82 tests, 8 specs). ST-31 is graded `Pass_with_deviation`. Classification: Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced. **Blast radius:** the inventory's "52 of 52 covered" figure rests on a targeted log, so an action covered only by an unlisted spec could be misclassified. Caught by the engine during ST-31. Recovery cost: low (one CI-sourced regeneration). Propagation path: later stories that cite the inventory. **Recurrence:** No (no environment-capacity item in the v9.17–v9.19 Phase 3 records). | Phase 3 | C | defer | **Deferred patch:** File `docs/testing/state_changing_action_coverage.md`, its coverage-method section. Source the `API_CALL_LOG` call log from a CI job that uploads it from every shard as an artifact, instead of a local full run, then regenerate every row. Filed as `BLG-QA-289` (P3). | QA & Testing Owner | `v9.21` (`BLG-QA-289`) |

**What worked well:**
- All 36 stories merged in about five days (first story commit 2026-12-17, last merge 2026-12-22T18:03:37Z) across 6 EPICs and 6 PRs, with none returned or deferred. No CLAUDE.md §8 conflict-resolution merge was needed, and every orphaned-commit check was empty.
- Three of the four v9.19 patches became mechanical checks this cycle (ST-33's two consistency-script checks, ST-13's pre-PR secret scan). ST-33's check caught a real instance (EPIC-01's stories) before it had merged.
- The PR #2408 review found a P1 (`BLG-FE-361`), which was fixed on the branch before merge (`bdb8361f`) and accepted in the same session, as the LL-v9.16-P3-05 rule intends.
- All four escalations (ST-17 tolerance, ST-18/ST-19 journal-check ruling, ST-21 hosting plan, ST-22 audit-log retention) were resolved in session, each within its SLA.
- Production reads went through the read-only Supabase MCP with each query shown first. BLG-AI-42's post-release chat review was met and closed inside the cycle.

**Recurrence Notes:**
- All four v9.19 Phase 3 rows are dispositioned above (AUD-2026-10-08-004): items 1, 3 and 4 **Applied**, and item 2 **Applied** but recurred (escalated below). None was carried.
- Scope-gap check (AUD-2026-11-03-004):
  - Friction item 1 targets STEP 4 Merge Gate Confirmations and STEP 5.3, patched by `LL-v9.16-P3-05` (v9.16) and `LL-v9.19-P3-02` (v9.19). It is the second scope-gap item against that mechanism, so it is escalated and the whole mechanism (file plus reader) is named for design review.
  - Item 2 targets `deploy.yml` and the access-control runbook, which no patch in the last 3 cycles touched, so it is new.
  - Item 3 targets the ST-31 inventory method, with no prior patch, so it is new.
- The EPIC-01 `done`-after-merge instance (prior item 3) happened before ST-33's check reached `main`, and that check caught it. It is not counted as a recurrence.

## Recurrence Escalations

| Friction item | First appeared | Prior outstanding action | Escalated to |
|---------------|-----------------|---------------------------|---------------|
| P1/P2 found defects reach sprint close without a PO and DoQ acceptance (this cycle: post-merge filings `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-235`) | 2026-11-06__release-v9.16 (`LL-v9.16-P3-05`); scope gap at 2026-12-10__release-v9.19 (`LL-v9.19-P3-02`) | None open. Both prose patches were applied (`execution_prompt.md` v3.100→v3.101 most recently), but the rule depends on memory in sessions outside `run sprint`. Second scope gap within 3 cycles, so design review of the mechanism is needed (proposal in friction item 1) | Head of Specs Team, at post-ship closure `2026-12-17__release-v9.20` |

## Escalations

None beyond the Recurrence Escalation above.

## Carry-Forward

Items: 4

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | Seven found P1/P2s from this cycle are open, each accepted by the PO and DoQ: `BLG-OPS-238` (P1), `BLG-OPS-239`, `BLG-OPS-240`, `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-235`, plus `BLG-SEC-48` (ST-09's P2 tracker). `BLG-FE-361` (P1) was fixed by ST-29 and is not open | Seat them in the v9.21 slice ahead of P3 work, or record a dated PO reason for leaving each out. `BLG-OPS-238` is P1 by PO ruling | Release Planning |
| 2 | Post-merge ACs still open: ST-09 AC 1–3 (`BLG-SEC-48`; runbook §3 Part B and the §5 checks), ST-11's production re-read (`BLG-BE-247`), ST-14 AC 2 (`BLG-AI-41`, which waits on `BLG-AI-44`'s v1.4 prompt), ST-34 AC 4 (`BLG-GOV-200`, next rebalance) | Record and banner each when met, with dates in the QA evidence log. Do not re-grade the stories. The DL-089 Phase 4 access-control row stays open until `BLG-SEC-48` is met | Sprint Execution; Post-Ship Closure |
| 3 | Source items of the 36 merged stories are not all bannered yet, including `BLG-BE-246`, `BLG-OPS-208` and `BLG-SPEC-208`, whose ACs were met in-sprint | Banner them at post-ship closure STEP 3.1, and leave them out of v9.21 candidate selection | Post-Ship Closure |
| 4 | Recurrence Escalation on P1/P2 acceptance (above) | Give the Head of Specs Team's design-review ruling at post-ship closure, before v9.21 sprint execution | Post-Ship Closure |

## Phase 4

**Phase:** Delivery Verification
**Cycle:** 2026-12-17__release-v9.20
**Section anchor:** `## Phase 4` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-22
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `delivery_verification_prompt.md` (STEP 8.5); cycle_id `2026-12-17__release-v9.20`; phase Phase 4; prior_cycle_id `2026-12-10__release-v9.19`.
**Prior cycle checked:** 2026-12-10__release-v9.19 (`lessons_learnt_cycle.md` `## Phase 4`). It filed 2 friction items. Each was re-checked by patch ID against `prompt_change_log.md`, and the target file was read directly:
1. **`LL-v9.19-P4-01`: a post-merge-only story was graded with an invented Result value.** **Applied:** `templates/qa_evidence_template.md` v1.18→v1.19 (`prompt_change_log.md` 2026-12-17). It held this cycle: ST-11, ST-14 and ST-15 are graded `Pass`, each naming its tracker in Comments with no qualifier on the Result value. **Resolved; not a recurrence.**
2. **`LL-v9.19-P4-02`: sprint close listed a found P2 as open after an in-cycle story had fixed it.** **Applied:** `execution_prompt.md` v3.100→v3.101 (`prompt_change_log.md` 2026-12-17). It held this cycle: `sprint_close.md` marks `BLG-FE-361` "Fixed by ST-29 (`bdb8361f`)" and leaves it out of the open count and Carry-Forward #1. **Resolved; not a recurrence.**

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **A `test_scenarios` file was not cited as run in its QA log.** EPIC-05 lists 17 scenario files. `qa_evidence_EPIC-05.md` names 12 by path and 4 only by scenario ID (SC-POSGV, SC-GPL, SC-PEM, SC-TPAR). It does not cite `tests/e2e/notifications.spec.js` at all, although ST-25 edited that file. The skeleton's "Scenarios run: <files…>" field lets an EPIC write "the files above", and nothing checks it against `test_scenarios`. **Blast radius:** one STEP 5.1 "available but not executed" flag (TSG-v920-01). CI run 51123514735 settled it as `not_applicable`, so no outcome changed. Recovery cost: about 10 minutes mapping SC- prefixes to files. Propagation path: as EPICs grow (17 files here), a file that truly did not run would look the same as this one. | Phase 4 | Type A — Governance Drift: A documented rule or header requirement was ignored or missed | defer | **Deferred patch.** File: `claude/system/templates/qa_evidence_template.md`. Section: Part 1 "QA test coverage" line (line 34). Change: "Scenarios run" names every `test_scenarios` path for the EPIC, or states that a named CI run (ID) covered the full suite. Scenario IDs alone or "the files above" are not enough. Optionally, `check_execution_state_consistency.py` warns on any `test_scenarios` basename missing from the log. Patch ID `LL-v9.20-P4-01`. | Head of Specs Team; QA & Testing Owner | Post-ship closure `2026-12-17__release-v9.20` |
| **A carried check from the previous cycle was met at sprint start but never bannered.** `sprint_backlog.md` (line 764) told the Sprint Execution Engine to check `BLG-GOV-430` (v9.19 ST-38 AC 2) at sprint start and then banner the item. The check was met (`8a2efc57`; STEP 0 process note), but the item is not bannered. `sprint_close.md` does not mention it, and Phase 3 Carry-Forward #3 covers only story source items. Similarly, `BLG-GOV-200` (ST-34's own post-merge tracker) had no reference to this cycle until this run added one. **Blast radius:** one met P2 still looks open in the v9.21 candidate pool, and one tracker lacked its cycle link. Recovery cost: about 10 minutes. Propagation path: Release Planning could seat a met item and count it against capacity. | Phase 4 | Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced | defer | **Deferred patch.** File: `claude/system/execution_prompt.md`. Section: STEP 5 sprint close, "Items Delegated and Outstanding". Change: list each "carried" row from the sealed `sprint_backlog.md` carry-forward table with its outcome. Banner a carried item whose check was met. Give each seal-named post-merge tracker a line naming this cycle and the ACs shipped. Patch ID `LL-v9.20-P4-02`. This run's §5 records `BLG-GOV-430` as met, to banner at post-ship closure STEP 3.1. | Head of Specs Team; PMO Lead | Post-ship closure `2026-12-17__release-v9.20` |

**What worked well:**
- Every preflight gate passed on the first invocation. All six QA evidence logs were signed and dated and carried Merge Gate Confirmations, and GitHub confirmed all six PRs `MERGED` at their recorded times.
- Every P1/P2, including the three filed after merge, had its PO + DoQ acceptance before this run (recorded at sprint close). STEP 3 and §4 needed no new acceptance. The open Recurrence Escalation on this topic is still for post-ship closure to decide.
- ST-34's no-remainder ruling and ST-28's narrowing were both checkable directly. The ruling is in `skill_silo_history.md` and the ST-34 notes, and `exit_modal.md` v1.4 already states that pre-selection is absent. No interpretation was needed.
- The System Status Report needed only the routine status-line update.

**Recurrence Notes:**
- Both v9.19 Phase 4 rows are dispositioned **Applied** above (AUD-2026-10-08-004 row-completeness). None was carried.
- Scope-gap check (AUD-2026-11-03-004):
  - Item 1 targets `qa_evidence_template.md`. Its patches in the last 3 cycles were `LL-v9.19-P4-01` (Result column) and ST-35 (Part 1/Part 2 split). Neither touches the "Scenarios run" field, so item 1 is new.
  - Item 2 targets `execution_prompt.md` STEP 5. The `LL-v9.19-P4-02` patch there reconciles found defects fixed in-cycle, not carried checks or tracker cross-references. Item 2 is related to it as sprint-close reconciliation bookkeeping, but the mechanism differs, so it is not a recurrence. As in v9.19, the Head of Specs Team may want to fold these into one STEP 5 reconciliation step.

Severity calls were not contested. The DoQ sign-offs, `sprint_close.md` and this run agree on P3 for the four `Pass_with_deviation` gaps and on P1/P2 for each found defect. The user, acting as Director of Quality and Product Owner, gave the §9 sign-off in one step (2026-12-22). The pre-seal gate (LL-v2.4-DV-01) held.
