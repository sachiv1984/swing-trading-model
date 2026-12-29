Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-29
Cycle: 2026-12-22__release-v9.21

---

## Phase 3

**Phase:** Sprint Execution
**Cycle:** 2026-12-22__release-v9.21
**Section anchor:** `## Phase 3` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-29
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `execution_prompt.md` (STEP 5.4); cycle_id `2026-12-22__release-v9.21`; phase Phase 3; prior_cycle_id `2026-12-17__release-v9.20`.
**Prior cycle checked:** 2026-12-17__release-v9.20 (`lessons_learnt_cycle.md` `## Phase 3`). It filed 3 friction items; each target file was read:
1. **`LL-v9.20-P3-01`: P1/P2 filings without acceptance.** **Applied** by ST-78 (`BLG-GOV-437`, `scripts/check_p1p2_acceptance.py`). It recurred before and around the fix: see friction item 1.
2. **`LL-v9.20-P3-02`: Worker secret in a public log.** **Applied** by ST-27 (`BLG-OPS-234`, `edge/deploy.sh`). Deploy run 51348819003 shows no secret value. Resolved.
3. **`LL-v9.20-P3-03`: the full Playwright suite cannot finish locally.** **Applied** by ST-57 (`BLG-QA-289`): the action inventory now comes from a full CI run (52533333202). Resolved.

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **Three found P1/P2s again reached sprint close without a complete acceptance.** `BLG-OPS-245` (P1) and `BLG-SEC-53` (P2) were listed in EPIC-03's Merge Gate row on 2026-12-23 with no acceptance, and `BLG-FE-366` (P2) in EPIC-02's with only the Product Owner's ruling. They predate ST-78's check (merged 2026-12-29), but it would have passed them: it checks that the row names the ID, not that an acceptance is written there (its own docstring says so). Five other P2s got theirs only on 2026-12-29, when EPIC-08 merged. Classification: Type A — Governance Drift: A documented rule or header requirement was ignored or missed. **Blast radius:** Delivery Verification §7 would have stopped on three items. Caught at STEP 5.3; recovery cost low (one question). **Recurrence:** Recurrence (scope gap of `LL-v9.20-P3-01`), escalated (§3.7). | Phase 3 | A | decision | **Escalated.** Proposal: in `scripts/check_p1p2_acceptance.py`, `accepted_ids()` counts an ID only when its row also holds the words "accepted", "Product Owner", "Director of Quality" and a date, or says it is fixed. Update `execution_prompt_appendix.md` STEP 4 to match. Patch ID `LL-v9.21-P3-01`. | Head of Specs Team | Post-ship closure `2026-12-22__release-v9.21` |
| **The first-time-right check was often recorded after the build.** The notes of 14 stories say pass A was recorded after the build (ST-02, ST-03, ST-04, ST-08 to ST-11, ST-25, ST-27, ST-29, ST-30, ST-39 to ST-41). The commit hook checks only that the line exists by commit time, so a late line passes. ST-02's own note says the check should have caught its rounding error, which the code review found instead. Classification: Type A — Governance Drift: A documented rule or header requirement was ignored or missed. **Blast radius:** defects move from design to review or staging. Recovery cost low to medium. **Recurrence:** No (not in the v9.20 record; the blocking hook dates from 2026-12-22). | Phase 3 | A | defer | **Deferred patch:** File `.claude/hooks/check_commit_gates.py`, first-time-right section. Change: run the same check before the first edit to `backend/` or `src/` on an `exec/**` branch, so that the line has to exist before the code. Patch ID `LL-v9.21-P3-02`. | Head of Specs Team | v9.22 |
| **Two criteria did not match the system they described.** ST-12 AC 2 named the Positions page for the sector, but that page has never shown one; it was missed at planning and at sign-off, and needed a Product Owner ruling after the merge. ST-87 AC 2 quoted two readings that ST-48 (v9.14) had already corrected. Classification: Type B — Semantic Mismatch: The same concept was named or interpreted differently across documents or roles. **Blast radius:** one post-merge ruling, one `Pass_with_deviation`, one new item (`BLG-FE-368`). Recovery cost low. **Recurrence:** No. | Phase 3 | B | defer | **Deferred patch:** File `claude/system/sprint_planning_prompt.md`, §4.3 Director of Quality Readiness Check. Change: for each AC that names a page and a field, or quotes a computed figure, confirm that the page shows the field, or re-run the figure, before the seal. Patch ID `LL-v9.21-P3-03`. | Head of Specs Team; Director of Quality | v9.22 |
| **Changing the repository's visibility broke CI and exposed a dependency on free minutes.** The owner made it private on 2026-12-23 because backups and one log held portfolio data. Nine workflows then lacked a read permission, timing-based tests failed on smaller runners, branch protection lapsed, and the daily snapshot run of 2026-12-23 failed on a billing or spending limit. It is public again since 2026-12-29. Classification: Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced. **Blast radius:** the nightly trading jobs and the only database backup share one CI allowance. Recovery cost medium. **Recurrence:** No. | Phase 3 | C | defer | **Deferred patch:** `BLG-OPS-245` (P1), re-scoped to a short "before changing visibility" checklist in `docs/ops/scheduled_workflows_inventory.md` plus an allowance alert. Patch ID `LL-v9.21-P3-04`. | Infrastructure & Operations Owner | v9.22 (`BLG-OPS-245`) |

**What worked well:**
- 86 stories merged in seven days, first merge 2026-12-23 and last 2026-12-29, with no P0 and no orphaned commit.
- Fourteen of the 19 delegations were asked and answered in one session.
- Post-merge checks on staging and production found real defects early: `BLG-AI-50` and `BLG-BE-256` were fixed the same day.
- The new mock-against-API check found a page that had shown no result since March (`BLG-FE-378`).

**Recurrence Notes:**
- All three v9.20 rows are dispositioned **Applied** above. None was carried.
- Scope-gap check: item 1 targets the P1/P2 acceptance mechanism, patched at v9.16, v9.19 and v9.21. Items 2, 3 and 4 target files that no lessons-learnt patch in the last 3 cycles changed for the same purpose.

## Recurrence Escalations

| Friction item | First appeared | Prior outstanding action | Escalated to |
|---------------|-----------------|---------------------------|---------------|
| P1/P2 found defects reach sprint close without a PO and DoQ acceptance | 2026-11-06__release-v9.16 (`LL-v9.16-P3-05`); again at v9.19 and v9.20 | `BLG-GOV-437` shipped (ST-78), but it checks for the ID only | Head of Specs Team, at post-ship closure `2026-12-22__release-v9.21` |

## Escalations

None beyond the Recurrence Escalation above.

## Carry-Forward

Items: 4

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | `BLG-BE-251` (P1) has one criterion left: the production evaluation of the 2026-12-31 month-end | Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts, and the exit check retries until 2027-01-07 | Delivery Verification; Post-Ship Closure |
| 2 | 13 found P1/P2s are open and accepted (`sprint_close.md`, Deviations) | Seat them in v9.22 ahead of P3 work, or record a dated Product Owner reason for each one left out | Release Planning |
| 3 | Eight post-merge criteria are still open (`sprint_close.md`, Items Delegated and Outstanding) | Record and banner each when met; do not re-grade the stories | Post-Ship Closure; Release Planning |
| 4 | `BLG-SEC-48` is met, and many merged stories' source items have no banner yet | Close the DL-089 access-control row and banner the source items at STEP 3.1 | Post-Ship Closure |

---

## Phase 4

**Phase:** Delivery Verification
**Cycle:** 2026-12-22__release-v9.21
**Section anchor:** `## Phase 4` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-29
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `delivery_verification_prompt.md` (STEP 8.5); cycle_id `2026-12-22__release-v9.21`; phase Phase 4; prior_cycle_id `2026-12-17__release-v9.20`.
**Prior cycle checked:** 2026-12-17__release-v9.20 (`lessons_learnt_cycle.md` `## Phase 4`). It filed 2 friction items; each was searched by patch ID in `prompt_change_log.md` and its target text was read:
1. **`LL-v9.20-P4-01`: a scenario file not cited as run.** **Applied** (`templates/qa_evidence_template.md` v1.21, line 34). It did not hold for two of eight logs: see friction item 1.
2. **`LL-v9.20-P4-02`: a met carried check never bannered.** **Applied** (`execution_prompt.md` v3.104, now `execution_prompt_appendix.md` §5.3). It held: `sprint_close.md` lists each carried row with its outcome, and the open trackers name this cycle. Resolved.

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **Two QA logs still cite scenarios with a shortcut.** `qa_evidence_EPIC-01.md` names 9 of its 25 scenario files and `qa_evidence_EPIC-04.md` 2 of 10. Both say "every path in `test_scenarios`" for the rest, which the template has ruled out since 2026-12-22. Nothing checks it. **Blast radius:** no coverage was missing, because full CI suites ran; a file that did not run would look the same. Recovery cost low (about 5 minutes). **Recurrence:** Recurrence (scope gap of `LL-v9.20-P4-01`): the rule was applied without its optional check. | Phase 4 | A | defer | **Deferred patch.** File: `scripts/check_execution_state_consistency.py`. Section: a new QA evidence check. Change: fail a merged EPIC's log when a `test_scenarios` basename is missing and "Scenarios run" names no full-suite CI run ID. Patch ID `LL-v9.21-P4-01`. | QA & Testing Owner; Head of Specs Team | v9.22 |
| **A criterion met differently after the merge was missing from the deviation list.** ST-12 AC 2 names the Positions page but was accepted on the Research page by Product Owner ruling. The ruling is in the QA log and the net-outcome text of `sprint_close.md`, but not in its Deviations section or the System Status Report, and the ST-12 row still says "None". ST-34 AC 3 was in the close record but not the status report. **Blast radius:** two status report rows corrected and two register rows added by this run. Recovery cost low (about 10 minutes). Propagation path: a reader of the summary tables would think both criteria were met as written. **Recurrence:** Recurrence (scope gap of `LL-v9.20-P4-02`): sprint close STEP 5 has been patched for reconciliation in v9.18 to v9.20. | Phase 4 | A | decision | **Escalated.** Proposal: review sprint close reconciliation as one mechanism (`execution_prompt_appendix.md` STEP 5 and the QA log's post-merge section) instead of another narrow patch. It should also carry every criterion not met as written, with its ruling, into the Deviations section and the status report. Patch ID `LL-v9.21-P4-02`. | Head of Specs Team | Post-ship closure `2026-12-22__release-v9.21` |

**What worked well:**
- Every preflight gate passed first time, and every open P1/P2 already had its Product Owner and Director of Quality acceptance.
- The first run of the production read checks (STEP 6.5) took three queries, all passed, and needed no interpretation.
- All trackers and returned items were already linked to this cycle, so this run filed nothing.

**Recurrence Notes:**
- Both v9.20 Phase 4 rows are dispositioned **Applied** above. None was carried.
- Items 1 and 2 are both scope gaps of v9.20 patches. Item 2 is escalated below because its mechanism has been patched repeatedly.
- Severity calls were not contested. The user gave both §9 sign-offs in one step, before the report was sealed.

**Recurrence Escalations (Phase 4):**

| Friction item | First appeared | Prior outstanding action | Escalated to |
|---------------|----------------|--------------------------|--------------|
| Sprint close reconciliation leaves facts out of its summary records | v9.18 to v9.20 STEP 5 patches (AUD-2026-12-22-002); latest `LL-v9.20-P4-02` | Applied, with a gap for criteria met differently after the merge | Head of Specs Team, at post-ship closure `2026-12-22__release-v9.21` |
