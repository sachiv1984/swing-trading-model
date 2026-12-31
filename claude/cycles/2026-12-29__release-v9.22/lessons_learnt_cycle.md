Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-31
Cycle: 2026-12-29__release-v9.22

---

## Phase 3

**Phase:** Sprint Execution
**Cycle:** 2026-12-29__release-v9.22
**Section anchor:** `## Phase 3` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-31
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `execution_prompt.md` (STEP 5.4); cycle_id `2026-12-29__release-v9.22`; phase Phase 3; prior_cycle_id `2026-12-22__release-v9.21`.
**Prior cycle checked:** 2026-12-22__release-v9.21 (`lessons_learnt_cycle.md` `## Phase 3`). It filed 4 friction items:
1. **`LL-v9.21-P3-01`: P1/P2 filings without acceptance.** **Applied** by ST-98 (`BLG-GOV-449`): the check now needs a written acceptance. All four P2s of this cycle had one before the close.
2. **`LL-v9.21-P3-02`: first-time-right line recorded after the build.** **Applied** by ST-100 (`BLG-GOV-451`): a hook blocks the first code edit without the line. It shipped in the last EPIC, so v9.23 is its first full test; ST-02's note in this cycle still says that the build had started.
3. **`LL-v9.21-P3-03`: criteria that did not match the system.** **Applied** in `sprint_planning_prompt.md` v3.26 §4.3.
4. **`LL-v9.21-P3-04`: a private repository broke CI.** **Applied** by ST-57 (`BLG-OPS-245`).

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **Six rulings had no delegation record.** ST-44, ST-53, ST-54, ST-60, ST-69 and ST-76 are `delegated_decision` stories. Their rulings were given in session and written to `execution_state.json`, but not to `delegation_log.md`; the rulings for nine other stories were logged. Classification: Type A — Governance Drift: A documented rule or header requirement was ignored or missed. **Blast radius:** the log under-reports what needed a person, and the STEP 5.0 check cannot see a record that was never written. Caught at STEP 5.1 row 2; recovery cost low (one entry, `DEL-20261231-01`). **Recurrence:** No (all 19 v9.21 delegations were logged). | Phase 3 | A | queued | **Queued patch `LL-v9.22-P3-01`:** File `claude/system/execution_prompt.md`, §3.1.D. Add after item 4: "**Answered in session:** if the authority rules in the same session, items 1 to 3 do not apply. Still append a `delegation_log.md` record in the story's records commit, closed as `Unblocked in-session` with the ruling and its date." Queue row: No, this routine may not write there. | Head of Specs Team | Post-ship closure `2026-12-29__release-v9.22` STEP 8 |
| **The sprint goal and the criterion behind it measure different things.** The goal says that backend tests "finish within 5 minutes on a pull request". ST-58 AC 2 measures Phase B's own time. By the criterion, 19 of 20 runs passed; by the goal as a reader would take it, with the wait for a runner, 13 of 20 did. Classification: Type B — Semantic Mismatch: The same concept was named or interpreted differently across documents or roles. **Blast radius:** the close record could claim a goal that the user does not see on a pull request. Would have surfaced at Delivery Verification or not at all; recovery cost low. **Recurrence:** No. | Phase 3 | B | queued | **Queued patch `LL-v9.22-P3-02`:** File `claude/system/sprint_planning_prompt.md`, §2.1. Add to the list of what the goal must do: "If it states a number, use the measure of the acceptance criterion that proves it, and name that measure (for example, test time without the wait for a runner)". Queue row: No, this routine may not write there. | Head of Specs Team | Post-ship closure `2026-12-29__release-v9.22` STEP 8 |
| **A later EPIC replaced a test file that an earlier EPIC's record named.** ST-94 (EPIC-07) replaced `tests/test_page_colour_tokens.py` with a Jest test after EPIC-02 had merged, so EPIC-02's `test_scenarios` pointed at a deleted file. The STEP 5.1 path check covers `spec_references` only. Classification: Type A — Governance Drift: A documented rule or header requirement was ignored or missed. **Blast radius:** Delivery Verification would look for a test that is gone; recovery cost low. **Recurrence:** Recurrence (scope gap of `BLG-GOV-450`, ST-99), the first since that redesign of STEP 5.1. | Phase 3 | A | queued | **Queued patch `LL-v9.22-P3-03`:** File `claude/system/execution_prompt_appendix.md`, §5.1, `spec_references` path-existence check. Change "every file path in `spec_references` (the part before any `#anchor`)" to "every file path in `spec_references` (the part before any `#anchor`) and in each EPIC's `test_scenarios`". Queue row: No, this routine may not write there. | Head of Specs Team | Post-ship closure `2026-12-29__release-v9.22` STEP 8 |

**What worked well:**
- All 120 stories merged between 2026-12-29 and 2026-12-31, with no story returned, no P0 and no orphaned commit.
- Every EPIC pull request had a Director of Quality and a Product Owner review by separate agents. Their findings were fixed, answered or filed.
- The ST-91 staging run confirmed the ST-54 fix on real data and found the wrong staging fee rates (`BLG-QA-303`).

**Recurrence Notes:**
- All four v9.21 rows are dispositioned **Applied** above. None was carried.
- Scope-gap check: item 3 is a gap in the STEP 5.1 table that ST-99 introduced this cycle. Items 1 and 2 are not gaps in an earlier patch for the same purpose.

## Recurrence Escalations

None.

## Escalations

None.

## Carry-Forward

Items: 4

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | `BLG-BE-251` (P1, from v9.21) still needs the production evaluation of the 2026-12-31 month-end | Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts, and the exit check retries until 2027-01-07 | Delivery Verification; Post-Ship Closure |
| 2 | Four accepted P2s are open for v9.23: `BLG-OPS-251`, `BLG-OPS-252`, `BLG-SEC-56`, `BLG-QA-302` | Seat them ahead of P3 work, or record a dated Product Owner reason for each one left out | Release Planning |
| 3 | 18 stories have post-merge criteria open (`sprint_close.md`, Items Delegated and Outstanding) | Record and banner each when met; do not re-grade the stories. `BLG-GOV-447`, `BLG-QA-273` and part of `BLG-GOV-425` fall due at this closure | Post-Ship Closure; Release Planning |
| 4 | The Product Owner's 12 new priorities (ST-118, `BLG-GOV-428`) are not yet in the items | Write them at the next rebalance, or by an edit that the Product Owner directs | Roadmap |

---

## Phase 4

**Phase:** Delivery Verification
**Cycle:** 2026-12-29__release-v9.22
**Section anchor:** `## Phase 4` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-31
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `delivery_verification_prompt.md` (STEP 8.5); cycle_id `2026-12-29__release-v9.22`; phase Phase 4; prior_cycle_id `2026-12-22__release-v9.21`.
**Prior cycle checked:** 2026-12-22__release-v9.21 (`lessons_learnt_cycle.md` `## Phase 4`). It filed 2 friction items:
1. **`LL-v9.21-P4-01`: QA logs cite scenarios with a shortcut.** **Carried** as `BLG-QA-300` (P3, parked, not built). The EPIC-01 and EPIC-02 logs again leave files unnamed, but each cites the full-suite CI run that includes them, which that item allows.
2. **`LL-v9.21-P4-02`: a criterion met differently was missing from the deviation list.** **Applied** by ST-99 (`BLG-GOV-450`). It held: the close record, status report and QA log agreed on ST-38. The corrections in this run are for events after the close.

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **No step looks at failed scheduled runs.** Two failed on `main` during the cycle. The stop health check failed on 2026-12-30 and no record mentioned it. Looking into it showed that its after-deploy trigger had been dead since 2026-12-18. The outage check, broken by ST-38, was found only after the close. Classification: Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced. **Blast radius:** a monitor can stop working while the cycle verifies clean. It surfaced here only because the engine listed the runs unprompted; recovery cost low (about 5 minutes to list, under 1 hour to fix). **Recurrence:** No. | Phase 4 | C | queued | **Queued patch `LL-v9.22-P4-01`:** File `claude/system/delivery_verification_prompt.md`, STEP 6.5. Add after the planned set: "**Failed runs:** list every failed run on `main` since the cycle's first merge (`gh run list --branch main --status failure`). For each, record the cause and its fix or backlog item in §7. A run with no recorded cause is an open item." Queue row: No, this routine may not write there. | Head of Specs Team | Post-ship closure `2026-12-29__release-v9.22` STEP 8 |
| **No rule for a planned post-merge criterion that is run and fails.** STEP 2.1 (LL-v9.13-P3-03) treats such a criterion as an outstanding item, not a deviation. That fits one still waiting, not ST-81 AC 2, which was run and not met. The engine entered it as a deviation and asked the user for the severity. Classification: Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced. **Blast radius:** read literally, the rule would list a failed check as merely "open", and the status could have been too favourable. Recovery cost low (one question). **Recurrence:** Recurrence (scope gap of `LL-v9.13-P3-03`). | Phase 4 | C | queued | **Queued patch `LL-v9.22-P4-02`:** File `claude/system/delivery_verification_prompt.md`, STEP 2.1, "Seal-marked post-merge ACs". Add: "If the check was run before this verification and not met, it is a deviation: enter it in the Deviation Register. Propose the tracking item's priority as its severity, and have the Director of Quality confirm it." Queue row: No, this routine may not write there. | Head of Specs Team | Post-ship closure `2026-12-29__release-v9.22` STEP 8 |

**What worked well:**
- Every preflight gate passed first time, and all four open P2s already had their acceptance.
- Five post-merge trackers were met and marked complete on the day of the close, before this run.
- The `Production-only ACs` table, used for the first time, told the engine which extra checks to run.

**Recurrence Notes:**
- Item 2 is the first scope gap found in `LL-v9.13-P3-03`. No mechanism has recurred often enough to escalate.
- Severity calls were not contested. The user gave both §9 sign-offs in one step.

**Recurrence Escalations (Phase 4):** None.
