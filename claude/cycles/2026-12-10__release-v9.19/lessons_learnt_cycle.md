Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-17
Cycle: 2026-12-10__release-v9.19

---

## Phase 3

**Phase:** Sprint Execution
**Cycle:** 2026-12-10__release-v9.19
**Section anchor:** `## Phase 3` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-17
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `execution_prompt.md` (STEP 5.4); cycle_id `2026-12-10__release-v9.19`; phase Phase 3; prior_cycle_id `2026-11-18__release-v9.18`.
**Prior cycle checked:** 2026-11-18__release-v9.18 (`lessons_learnt_cycle.md` `## Phase 3`). It filed 6 friction items, all deferred. Each was re-checked by patch ID against `prompt_change_log.md` as of this run, and the named target file was read directly (BLG-GOV-312, LL-v9.1-Closure-01):
1. **Estimated timestamp despite the clock-read rule** (target: `scripts/check_execution_state_consistency.py` plus a §9.2 line). **Applied** by this cycle's ST-39 (`BLG-GOV-432`, `0960e6c5`; `execution_prompt.md` v3.99→v3.100, `prompt_change_log.md` 2026-12-14). It did not recur: the script passed on every state commit this cycle.
2. **Sprint start left `main` without the state file** (`execution_prompt.md` STEP 0, `BLG-GOV-430`). **Applied** by this cycle's ST-38 (`f1eeaba6`; v3.98→v3.99). This cycle's own sprint start committed the file to `main` with `Executing`. ST-38 AC 2 is post-merge (the next sprint start).
3. **Backlog IDs collided across open EPIC branches** (`LL-v9.18-P3-03`, `execution_prompt.md` §7). **Applied** in v3.97→v3.98 (2026-12-10), and made mechanical by this cycle's ST-41 (`scripts/check_staged_backlog_ids.py`). No collision this cycle. **Resolved.**
4. **An issue auto-close was skipped** (`LL-v9.18-P3-04`, §3.1.A step 4e). **Applied** in v3.98. No skipped close was recorded this cycle. **Resolved.**
5. **A scheduled workflow shipped untried** (`LL-v9.18-P3-05`, §3.1.A step 4f). **Applied** in v3.98, and used by ST-29: `workflow_dispatch` run 49287182058 against production before `done`. **Resolved.**
6. **The design gate's checks did not list every caller of a changed shared function** (`LL-v9.18-P3-06`, `design_gate_prompt.md` STEP 2.2). **Applied** in v1.12→v1.13 (2026-12-10), before this cycle's design gate. No caller-scope follow-up was filed this cycle. **Resolved.**

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **An escalation was recorded in the state file but not in the escalations file.** `ESC-EXEC-20261211-01` (ST-18's Metrics Owner sign-off) was written to `execution_state.json` `open_escalations` and the `.claude_current_state.json` mirror in commit `1028f2fc`, but never appended to `execution_escalations.md`. `check_execution_state_consistency.py` checks only file → state (ST-44), so it passed. Found at this close and appended with a late-filing note before the seal. **Blast radius:** the sealed escalation register would have been missing one resolved ruling, which Delivery Verification and post-ship closure read. Caught at STEP 5.4 while listing escalations. Recovery cost was low: one append. **Recurrence:** No (ST-44's file → state check shipped at v9.14, more than 3 cycles ago; no patch since targeted this check). | Phase 3 | A | defer | **Deferred patch:** File `scripts/check_execution_state_consistency.py`, with a line in `claude/system/execution_prompt.md` §9.2. Also fail any `ESC-EXEC-*` key in `open_escalations` whose `cycle` is this cycle and which has no `## <ID>` heading in the sibling `execution_escalations.md`. | Head of Specs Team | Post-ship closure `2026-12-10__release-v9.19` |
| **P2 found defects reached sprint close without a PO and DoQ acceptance.** EPIC-04's Merge Gate Confirmations had no P1/P2 line, although `BLG-OPS-226`, `BLG-OPS-227` and `BLG-SEC-51` (all P2) were filed during it. `BLG-AI-42` and `BLG-BE-246` (P2) were filed after EPIC-03 merged, from the staging and production checks of its post-merge ACs, and no step asks for an acceptance then. The user accepted all five at this close (2026-12-17T11:26:41Z). **Blast radius:** Delivery Verification §7 would have stopped for each missing acceptance. Caught at STEP 5.3 by the LL-v9.15-P4-02 check. Recovery cost was low: one ruling and three record edits. **Recurrence:** Recurrence (scope gap of `LL-v9.16-P3-05`, applied at v9.16 post-ship closure). The rule held for EPIC-01, -02, -03 and -06, was missed for EPIC-04, and does not cover filings after the merge. It is the first scope gap against that mechanism, so no escalation. | Phase 3 | A | defer | **Deferred patch:** File `claude/system/execution_prompt.md`, STEP 4 "Merge Gate Confirmations section" and STEP 5.3. The section always carries the P1/P2 line, writing "none" when there are none. When a post-merge AC check files a P1 or P2, ask for its PO and DoQ acceptance in that session and add the row to the EPIC's section on `main`. STEP 5.3 lists the `backlog.md` items whose `**Source:**` names this cycle at P1/P2 and confirms each has a row. | Head of Specs Team | Post-ship closure `2026-12-10__release-v9.19` |
| **A merged EPIC's stories stayed `done` for three days.** PR #2360 merged 2026-12-11T14:38:50Z. `execution_state.json` recorded EPIC-01 `pr_status: merged` but left its `status` and its 12 stories `done` until 2026-12-14T09:46:59Z (`bd3b3a9e`). `check_execution_state_consistency.py` passed every state commit in between. **Blast radius:** STEP 5.1 and Delivery Verification read story status; three days of commits carried a contradictory record. Caught while reporting next steps. Recovery cost was low: one normalising write. **Recurrence:** Recurrence (scope gap of `LL-v9.17-P3-05`, applied at v9.17 post-ship closure: STEP 4 step 2 sets stories `merged` with the EPIC). It is the first scope gap against that mechanism, so no escalation. | Phase 3 | A | defer | **Deferred patch:** File `scripts/check_execution_state_consistency.py`, with a line in `claude/system/execution_prompt.md` §9.2. Fail any EPIC whose `pr_status` is `merged` while its own `status`, or any story's `status` other than `returned_to_backlog` or `deferred_at_planning`, is not `merged`. | Head of Specs Team | Post-ship closure `2026-12-10__release-v9.19` |
| **Secret Scan failed only after the PR opened.** Example UUIDs in a spec on EPIC-03 failed CI's gitleaks job on PR #2365. They were false positives, suppressed in-branch with a `.gitleaksignore` fingerprint (`ecbde842`). The sandbox has no gitleaks, so nothing ran the scan before the PR. **Blast radius:** a red PR and an extra review round. Caught by CI on PR #2365. Recovery cost was low: one commit. **Recurrence:** No (no gitleaks item in the v9.16–v9.18 Phase 3 records). | Phase 3 | C | defer | **Deferred patch:** File `.claude/skills/commit-check/SKILL.md` (and `claude/system/execution_prompt.md` §3.2.B pre-PR checks). Run the same gitleaks scan as CI before the PR opens, or state that it cannot run here. Already filed as `BLG-OPS-231` (P3), accepted by the PO and DoQ 2026-12-15. | Infrastructure & Operations Owner | `v9.20` (`BLG-OPS-231`) |

**What worked well:**
- 41 of 42 stories merged in about six days (first story commit 2026-12-10, last merge 2026-12-16T08:06:11Z) across 6 EPICs. One CLAUDE.md §8 merge was needed (EPIC-05 after EPIC-03, `e79924c4`), and every orphaned-commit check was empty.
- All four delegations were resolved in-cycle, three of them production actions: a read-only Supabase MCP connection for ST-31, the guarded INTC delete for ST-21, and the regenerated debriefs for ST-23. ST-35 was returned in flight with its backlog note in the same commit.
- Post-merge ACs were met inside the cycle rather than carried: ST-16 (source map 404), ST-18 (25/25 production US trades), ST-23 AC 3, ST-24 AC 1 on staging, and the ST-12 listen-through (`BLG-QA-285`). Only the two ACs that need the next sprint start or Release Planning run remain.
- All six v9.18 Phase 3 patches were applied before or during this cycle, two of them as mechanical checks (ST-39, ST-41). ST-29 was the first live use of the "run a scheduled workflow once before done" rule, and that run found a real production condition (`BLG-OPS-226`).

**Recurrence Notes:**
- All six v9.18 Phase 3 items are dispositioned **Applied** above, so every prior-cycle row has a disposition (AUD-2026-10-08-004). None was carried.
- Scope-gap check (AUD-2026-11-03-004):
  - Friction item 2 is **Recurrence (scope gap of `LL-v9.16-P3-05`)**: same file and section (STEP 4 Merge Gate Confirmations). It is the first scope gap against it, so no escalation.
  - Friction item 3 is **Recurrence (scope gap of `LL-v9.17-P3-05`)**: same file and step (STEP 4 step 2). It is the first scope gap against it, so no escalation. The deferred patch moves the rule into the consistency script rather than adding prose.
  - Item 1 targets the consistency script's escalation check, last patched by ST-44 at v9.14, outside the 3-cycle window. ST-39 patched the same script this cycle, but for timestamps, a different check. Item 4 is new.
  - Items 1 and 3 both target `check_execution_state_consistency.py`, which ST-39 also changed this cycle. Three changes to one script in two cycles is not yet a scope-gap pattern, because each targets a different check. The Head of Specs Team may want to fold items 1 and 3 into one change.

## Recurrence Escalations

None.

## Escalations

None.

## Carry-Forward

Items: 4

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | Fourteen found P2s are open, each accepted by the PO and DoQ with a rationale: `BLG-FE-342`, `BLG-FE-345`, `BLG-FE-350`, `BLG-FE-351`, `BLG-FE-357`, `BLG-FE-339`, `BLG-QA-287`, `BLG-BE-245`, `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-246`, `BLG-OPS-226`, `BLG-OPS-227`, `BLG-SEC-51` | Seat them in the v9.20 slice ahead of P3 work, or record a dated PO reason for leaving each out. `BLG-FE-339` and `BLG-QA-287` are quarantined flakes, so their tests give no PR signal until fixed | Release Planning |
| 2 | Post-merge ACs still open: `BLG-GOV-430` (ST-38 AC 2, the next sprint start) and `BLG-GOV-433` (ST-40 AC 2, the next Release Planning run) | Record and banner each when met. Do not re-grade ST-38 or ST-40 | Release Planning; Sprint Execution |
| 3 | ST-35 was returned (`BLG-QA-229`) because no staging position has a stamped `stop_calculated_at`, and `GET /positions/stop-freshness` timed out on staging | Seat `BLG-QA-229` only once a staging position is stamped, or pair it with a story that makes staging run the nightly position jobs (`BLG-OPS-232`) | Release Planning |
| 4 | Shipped source items are not all bannered yet: the source items of the 41 merged stories, plus `BLG-FE-241`, whose ACs ST-21 met | Banner them at post-ship closure STEP 3.1, and leave them out of v9.20 candidate selection | Post-Ship Closure |

---

## Phase 4

**Phase:** Delivery Verification
**Cycle:** 2026-12-10__release-v9.19
**Section anchor:** `## Phase 4` (stable — cycle_id in field above, not in header)
**Filed:** 2026-12-17
**Reviewed by:** PMO Lead
**Invocation context:** invoking_routine `delivery_verification_prompt.md` (STEP 8.5); cycle_id `2026-12-10__release-v9.19`; phase Phase 4; prior_cycle_id `2026-11-18__release-v9.18`.
**Prior cycle checked:** 2026-11-18__release-v9.18 (`lessons_learnt_cycle.md` `## Phase 4`). It filed 2 friction items. Each was re-checked by patch ID against `prompt_change_log.md` as of this run, and the named target file was read directly (BLG-GOV-312, LL-v9.1-Closure-01):
1. **`LL-v9.18-P4-01`: planned production migrations at deploy were never tracked.** **Applied:** `execution_prompt.md` v3.97→v3.98 (`prompt_change_log.md` 2026-12-10). STEP 5.0's "Planned delegations" paragraph (line 916) now reads the sealed plan's Human-Delegation rows. It held this cycle: `sprint_close.md` gives a terminal outcome for all three planned delegations (ST-21, ST-23, ST-31). **Resolved; not a recurrence.**
2. **`LL-v9.18-P4-02`: STEP 3's P3 rule had no path for a deviation accepted as-is.** **Applied:** `delivery_verification_prompt.md` v3.18→v3.19 (`prompt_change_log.md` 2026-12-10). STEP 3 item 3 now carries the rule. It was not exercised this cycle (no `DEV-*` filed). **Resolved; not a recurrence.**

| friction_item | phase | type | classification | action | owner | target_date |
|---------------|-------|------|----------------|--------|-------|-------------|
| **A story with a seal-marked post-merge AC was graded with a made-up result value.** ST-16 is recorded `Pass (post-merge part tracked)` in `qa_evidence_EPIC-02.md`, which is not one of the values `qa_evidence_template.md` lists. The template says nothing about how to grade a story whose only open AC was marked `post-merge` at seal. That rule (graded on its in-sprint ACs, LL-v9.13-P3-03) lives only in `delivery_verification_prompt.md` STEP 2.1. **Blast radius:** one grade read by interpretation. No outcome changed (`BLG-OPS-221` was met in-cycle). Recovery cost: about 5 minutes at STEP 2.1. Propagation path: later EPICs may invent other labels, and a stricter run could flag them as unrecognised. | Phase 4 | E | defer | **Deferred patch.** File: `claude/system/templates/qa_evidence_template.md`. Section: the Result column note (line 34). Change: add "A story whose only open ACs were marked `post-merge` at seal is graded `Pass` (or `Pass with notes`); name the tracking item in Comments (LL-v9.13-P3-03). Do not add a qualifier to the Result value." Patch ID `LL-v9.19-P4-01`. | Head of Specs Team | Post-ship closure `2026-12-10__release-v9.19` |
| **Sprint close listed a found P2 as open after another story in the same cycle had fixed it.** `BLG-FE-339` (SC-RF-08 restore race) was accepted on EPIC-02 as a quarantined flake. It was also ST-33's source item, fixed and un-quarantined on EPIC-05 (`7d084f4a`, 2026-12-14). `sprint_close.md`'s found-defect table still marks it **Open**, the "Fourteen found P2s are open" count includes it, and Phase 3 Carry-Forward #1 tells Release Planning to seat it in v9.20 as a quarantined flake. **Blast radius:** one stale item in the v9.20 candidate list and an overstated open-P2 count. Caught here by checking the slice's `**Source:**` lines. Recovery cost: about 10 minutes. Propagation path: Release Planning could re-seat a fixed item or count it against v9.20 capacity. | Phase 4 | C | defer | **Deferred patch.** File: `claude/system/execution_prompt.md`. Section: STEP 5 sprint close, "Deviations filed this sprint" found-defect table. Change: before marking a found P1/P2 `Open`, check whether it is the `**Source:**` of any story merged this cycle; if it is, mark it `Fixed by ST-xx (<sha>)` and leave it out of the open count and the carry-forward. Patch ID `LL-v9.19-P4-02`. This run's §4 already records `BLG-FE-339` as resolved in-cycle. Post-ship closure should correct Phase 3 Carry-Forward #1 when it reads it. | Head of Specs Team; PMO Lead | Post-ship closure `2026-12-10__release-v9.19` |

**What worked well:**
- Every preflight gate passed on the first invocation, for the eighth cycle running. All six QA evidence logs were signed, dated and carried Merge Gate Confirmations, and GitHub confirmed all six PRs `MERGED` at their recorded times.
- The five P2 acceptances that were missing at merge were caught and recorded at sprint close (Phase 3 friction item 2), before this run. §4 needed no new acceptance and no question to the user beyond the §9 sign-off.
- Every seal-marked post-merge AC that could be met in-cycle was met and bannered before verification, including ST-12's `Pass_with_deviation` gap (`BLG-QA-285`, 2026-12-17). LL-v9.16-P4-01's `Resolved post-merge` path was used as written.
- All 53 `test_scenarios` references resolved on disk. The only test gap (ST-12 Journey 4's inferred 3.3.1/3.3.3 cells) was already covered by an existing item's AC (`BLG-FE-342`), so no duplicate backlog item was filed.
- The System Status Report needed only the routine status-line update.

**Recurrence Notes:**
- Both v9.18 Phase 4 rows are dispositioned **Applied** above (AUD-2026-10-08-004 row-completeness). None was carried.
- Scope-gap check (AUD-2026-11-03-004): item 1 targets `qa_evidence_template.md`, which had no patch in the last 3 cycles (v1.18, 2026-10-08), so it is new. Item 2 targets `execution_prompt.md` STEP 5's found-defect table. The patches there in the last 3 cycles (`LL-v9.18-P4-01` at STEP 5.0, and ST-38/ST-39 at STEP 0 and §9.2) target other sections, so it is new. It is related to Phase 3 friction item 2 (P2 acceptance missing at close) in being a sprint-close found-defect bookkeeping gap. The mechanism differs (acceptance missing versus a fix not reconciled), so it is not a recurrence. The Head of Specs Team may want to fold both into one STEP 5 found-defect reconciliation step.
- Observation, not a friction item: `BLG-BE-247` (P2, RLS on runtime-created tables) was filed in-cycle from a Supabase advisor review, not from a story. It appears in this report's §5 so that it is not missed, but sprint close has no section for in-cycle filings outside stories.

Severity calls were not contested. The DoQ sign-offs, `sprint_close.md` and this run agree on P3 for ST-12's gap and P2 for every found defect. The user, acting as Director of Quality and Product Owner, gave the §9 sign-off in one step (2026-12-17). The pre-seal gate (LL-v2.4-DV-01) held.

### Phase 4 Recurrence Escalations

None.
