**Owner:** Head of Specs Team
**Class:** Governance Document (Class 6)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-29 (sprint execution `2026-12-22__release-v9.21` EPIC-08 code review — autonomous sign-off limits restored; STEP 8 stages the escalation archive); prior — 2026-12-29 (sprint execution `2026-12-22__release-v9.21` ST-83, BLG-GOV-379 — created: STEP 3.2, STEP 4 onward and the full wording of cited rules, moved from `execution_prompt.md` v3.106); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Sprint Execution Engine — Appendix

This file has two parts:

- **Part A — STEP 3.2, then STEP 4 onward.** The direct continuation of the mandatory process in `claude/system/execution_prompt.md` (the core). Read a step here before carrying it out. Section numbers such as §3.2.A or §7 refer to the core.
- **Part B — Full wording of compacted rules.** The core states each of these rules briefly and points here. Where the two differ, this wording governs.

The past incidents that led to these rules are in `claude/system/changelogs/execution_prompt_changelog.md`.

---

# Part A — EPIC Completion Onward (Continuation of the Mandatory Process)

### 3.2 EPIC Completion

An EPIC is `done` (not yet `merged`) when all of its ST items are `done`.

When an EPIC is done:

**3.2.A — Consolidate QA Evidence Log (required before PR)**

`claude/cycles/<cycle_id>/qa_evidence_EPIC-xx.md` should already exist with per-ST-item entries from STEP 3.1.C. If it does not exist (e.g., all items were `autonomous` or `delegated_backend`/`delegated_frontend` with no explicit `delegated_qa` items): create it now using the structure below.

Add or complete the **EPIC-level consolidation block** at the end of the file:

```
Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: <date>
```

The consolidation block must include: EPIC, Cycle, Sprint goal, Test scenarios used, a row per ST item (Spec Reference / What was built / AC / Result / Deviations), QA test coverage (scenarios run, regression areas, deviations), and the sign-off block. **Template: `claude/system/templates/qa_evidence_template.md`** — read this file to get the exact header, consolidation block format, and sign-off block template. Key rule: the sign-off block `Date:` field must be non-blank before the PR can be opened (§3.2.B pre-condition) and before the merge gate runs.

**Agent-mediated signer format (LL-v9.9-P4-02, applied v9.9 post-ship closure):** When the engine signs in a named role under explicit user direction rather than a human signing, the `Signed off by:` field must follow `qa_evidence_template.md`'s **Agent-mediated provenance requirement** — `Sprint Execution Engine (agent-mediated, <Role> role — §5.3)` — and the bare role string (e.g. `Director of Quality`) is reserved for an actual human sign-off. That template rule is the single source; this line only points to it.

**`Pass_with_deviation` self-check (LL-v9.10-P3-02, LL-v9.13-P3-03):** before requesting DoQ sign-off, grade any row with a narrowed, partly-met or unmet AC `Pass_with_deviation` (or `Fail`), never `Pass`, and name its tracking backlog ID or Owner ruling in `Deviations`. Exception: an AC marked `post-merge` in the sealed sprint backlog, with its tracker named, is graded on its in-sprint ACs and carried to `sprint_close.md` as planned.

**Same-branch fix banner (LL-v9.15-P3-01, applied v9.15 post-ship closure):** When a backlog item filed during this EPIC's execution or PR review is fully fixed, against all of its Acceptance Criteria, by a commit on this EPIC's branch before merge, add a ✅ COMPLETE banner to that item in the same commit as the QA evidence update that records the fix. Cite the fixing commit. The §7 same-branch fix banner bullet is the write authority. If the fix meets only part of the ACs, do not banner the item; record the remainder in the QA evidence instead.

**Multi-sprint EPIC second-PR convention (AUD-2026-08-21-005):** If an EPIC's original PR has already merged and a later gated Sprint-2 (or subsequent) story requires a new PR against the same EPIC, do not overwrite the EPIC's existing `pr_number`/`pr_status` fields in `execution_state.json`. Instead, add a sub-object `epics.<EPIC-xx>.additional_prs: [{label, pr_number, pr_status, status}]` recording the new PR separately, preserving the original Sprint 1 PR record intact.

**Governance self-consistency check at OPERATIONAL_GUIDE.md version bump (LL-v8.5-P3-01, applied v8.6 after 2 cycles carried unapplied):** If any story in this EPIC bumped `OPERATIONAL_GUIDE.md`'s version (i.e. CLAUDE.md §6's Governance File Edit Checklist fired for this EPIC), run the `governance-drift` skill's Step 1b self-consistency check (3-way match: document header / §14 self-row / Change Log top row) before completing this EPIC's DoQ sign-off. If `SELF-DRIFT` is found: fix per the skill's own Step 5 before proceeding to §3.2.B.

**Hard requirement (OA-1/ST-01, elevated from advisory — DF-02, v6.3 Phase 3 LL, applied v6.4 post-ship closure):** After completing DoQ sign-off and committing `qa_evidence_EPIC-xx.md`, update `execution_state.json` `qa_signed_off: true` in the same commit. The STEP 4 merge gate table's `qa_signed_off = true (execution_state.json)` row enforces this — the merge gate blocks if the flag is unset, even if the qa_evidence log and PR comment are both present.

This file is the evidence backing `qa_signed_off = true` in `execution_state.json`. A PR comment alone is not sufficient — this file must exist and the sign-off block must be complete before the merge gate runs.

**Frontend testing gate (LL-v3.1-EX-01 — hard gate):**

Before signing off any EPIC that introduces frontend-visible changes, verify for each observable AC (visible rendering, element presence/absence, colour, interaction, timing):

1. **Check Playwright coverage:** Is there a Playwright test in `tests/e2e/` that exercises this AC? If yes: record the test file and scenario ID in the DoQ comments.
2. **If no Playwright test:** Has a human staging run been performed? If yes: record the staging run date in the DoQ sign-off block.
3. **If neither:** The AC must be noted in the sign-off comments as "code review only — backlog item required". File a backlog item (via `/backlog-add`) for the Playwright test before opening the PR. This is a **hard gate**: the PR may not be opened with observable AC marked "code review only" unless the backlog item reference is recorded in the sign-off comments.

**Same-EPIC testing-gap consistency (AUD-2026-09-28-002):** if one story in the EPIC filed a testing-gap item for an AC shape, every sibling story with the same AC shape needs equivalent coverage or its own item before DoQ sign-off.

The autonomous class sign-off (BLG-GOV-19) is unavailable for any EPIC with frontend-visible changes — criterion 3 (no frontend-visible change) will not be met.

**Focus and interaction-timing ACs (LL-v8.3-P3-02):** for focus moves, keyboard traps, debounce/throttle or animation-gated changes, a local or sandboxed pass is not enough. Cite a real GitHub Actions run (URL or SHA) in which the scenario passed; if none exists yet, record it as pending and re-check before merge.

**Autonomous DoQ sign-off class (BLG-GOV-19):** the engine may sign without Director of Quality review only when **all four** hold:
1. Every story has `delegation_class: autonomous`; or the EPIC's primary deliverable is a governance or spec document and every story's verification is by document inspection only. The second route is closed to an EPIC with `delegated_backend` execution whose deliverable is a running system component. Any live interaction actually used to verify (a staging or production query, a live API call) fails this criterion, whatever the AC allowed. If in doubt, treat it as unmet.
2. All AC is verifiable by code review alone.
3. No story creates or modifies a file under `src/components/**` or `src/pages/**`, and nothing visible to users changes.
4. The signer field reads "Sprint Execution Engine (autonomous class)", using the BLG-GOV-19 template in `qa_evidence_template.md`.

Otherwise the Director of Quality block applies. The STEP 4 merge gate applies either way.

**Reclassification counter-sign (BLG-GOV-14):** an EPIC with frontend-visible changes that holds a story reclassified from `delegated_frontend` to `autonomous` also needs a Director of Quality counter-sign at STEP 5.

**EPIC-level consolidation note (BLG-GOV-14):** When story-level sign-offs within the EPIC involve domain-specific authorities (e.g. Strategy Rules & System Intent Owner, Security Officer, Compliance), the EPIC-level DoQ consolidation block in `qa_evidence_EPIC-xx.md` must explicitly list those story-level authority sign-offs and confirm they are cleared. A domain-authority sign-off at story level does not substitute for the EPIC-level DoQ consolidation block — both are required.

**3.2.B — Open PR**

**Pre-condition (BLG-GOV-18):** Do not open the PR until the DoQ sign-off block in `qa_evidence_EPIC-xx.md` has a non-blank `Date:` field. A blank Date means sign-off is incomplete. The merge gate (STEP 4) also enforces this, but checking here prevents opening a PR that will immediately be blocked — which creates unnecessary review noise. If the Date field is blank: complete the sign-off first, then proceed.

**qa_evidence commit advisory (BLG-GOV-118):** Before running `gh pr create`, verify that `qa_evidence_EPIC-xx.md` is committed to the EPIC branch. Run `git status --short` and confirm the file is not listed as untracked or modified. An uncommitted `qa_evidence_EPIC-xx.md` is invisible to reviewers and CI, and will not satisfy the merge gate evidence requirement. Commit it now if it exists only as an untracked or modified file. <!-- no-blg-check: BLG-GOV-118 is archived as a table row -->

**API performance baseline pre-PR check (LL-v7.6-P3-01, enforced as script step OA-2 v3.60):** Before running `gh pr create`, run `python3 scripts/check_api_performance_baseline_drift.py` (the same check `quality_gate.yml`'s "API Performance Baseline Drift Detection (ST-12)" CI job runs). This is a hard pre-PR gate, not an advisory — if the script exits non-zero, add a registration entry for each endpoint it lists now, following the most recent `## N. vX.Y Endpoint Registration` section's pattern (read one for the exact format — endpoint profile table, characteristics, Infrastructure & Operations Owner sign-off block), then re-run the script until it exits 0, before opening the PR. Do not replace the script with a manual `grep`.

**Pre-PR secret scan (ST-13, BLG-OPS-231, v9.20 — hard gate):** before `gh pr create`, run `scripts/pre_pr_secret_scan.sh` (gitleaks over `origin/main..HEAD`, CI's config). Exit 1: fix each finding, or add a `.gitleaksignore` fingerprint under Cybersecurity & Trust Lead authority, before the PR opens. Exit 2 (gitleaks missing): halt, install it with `scripts/install_gitleaks.sh` and re-run; a missing tool is never a pass. Exit 3 or 4 (no base ref, gitleaks error): fix the cause and re-run. Put the result line in the PR body.

**Cross-EPIC commit pre-PR check (LL-v9.9-P3-01, BLG-GOV-368, applied v9.9 post-ship closure — hard gate):** Before running `gh pr create`, run `git fetch origin main && git log origin/main..HEAD --format='%H %s'` on the EPIC branch and inspect every commit it lists. If any commit subject carries an `[EPIC-yy]` tag other than this EPIC's own `[EPIC-xx]`, halt: do not open the PR. Record the foreign commits in `execution_escalations.md`, and rebuild the branch from `main` with only this EPIC's commits (or open a separate PR for the other EPIC's commits through its own STEP 4 merge gate). `[GOVERNANCE]`-prefixed commits (e.g. CLAUDE.md §8 merge-resolution commits) are exempt. STEP 2 step 3's "based on `main`" check does not catch this, because a branch cut from `main` *plus* another EPIC's unmerged commits still contains `main`.

1. Open a pull request: `exec/<cycle_id>/EPIC-xx` → `main`
2. PR title: `[EPIC-xx] <epic description>`
3. PR body: per Section 8.4 — include link to `qa_evidence_EPIC-xx.md`
4. Update `execution_state.json`: EPIC `pr_status` = `open`, `pr_number` = PR number.
5. Run `gh pr view <pr_number> --json state,mergeStateStatus` immediately and sync `pr_status` in `execution_state.json` to the actual current state. **EPIC.status sync rule:** If `state = "MERGED"` (PR was already merged before the engine recorded it), update `EPIC.status` from `"done"` to `"merged"` in `execution_state.json` in the same write.
6. Do not merge autonomously. The merge gate (STEP 4) governs this.
7. **Merged-PR check before every later commit to this branch (LL-v9.12-P3-02, applied v9.12 post-ship closure):** Once the PR is open, run `gh pr view <pr_number> --json state` immediately before *any* engine commit to this EPIC branch. This includes `[GOVERNANCE]` commits that record QA, Product Owner or other merge-gate confirmations in `qa_evidence_EPIC-xx.md`. If the state is `MERGED`, commit the record on `main` instead and note the redirect in `execution_state.json` `process_notes`. This extends the §3.1.A step 3 PR-already-merged precondition (LL-v9.1-P3-01), which covers story commits, to merge-gate records. A human is most likely to merge mid-session after the PR opens.

---

## STEP 4 — Merge Gate (Hard Gate, Per EPIC)

> **On session resume — merge gate state sync (required, LL-v3.9-P3-1):** When invoking `run sprint` in a fresh session, `execution_state.json.merge_gate.epics_merged` may be stale if one or more EPICs were merged via GitHub between sessions. **Branch check before syncing (LL-v6.4-P3-01):** Run `git branch --show-current` before performing the sync write. If the result is not `main`, run `git checkout main && git pull` first — a fresh session can resume on any `exec/**` branch, and the sync write below must land on `main`, not on whatever branch happened to be checked out (a write orphaned on a stale exec branch has to be redone against main's post-merge file). Before evaluating any EPIC's merge gate conditions, run `gh pr view <pr_number> --json mergedAt,mergeStateStatus` for every EPIC in `merge_gate.epics_pending`. If `mergedAt` is non-null, that EPIC is already merged — add it to `merge_gate.epics_merged`, remove it from `merge_gate.epics_pending`, and set the EPIC's `pr_status = "merged"` in `execution_state.json`. If `epics_pending` is now empty after the sync, proceed directly to STEP 5 (Sprint Close) — do not re-evaluate merge gate conditions for already-merged EPICs.
>
> **Mid-session re-sync on every "PR merged" report (AUD-2026-08-21-010):** The check above fires at session-start/resume, but a single continuous session that merges multiple sibling PRs in sequence (e.g. a cross-EPIC conflict-resolution pass, CLAUDE.md §8) can go stale *between* those merges too — nothing previously re-fired this check mid-session. Whenever the user reports a PR merged at any point during an active session, re-run this same sync (branch check + `gh pr view ... --json mergedAt,mergeStateStatus` for the merged EPIC) immediately, before proceeding to the next EPIC in queue — do not wait for the next full session start to catch the staleness.
>
> **Orphaned post-merge commit check (LL-v6.8-P3-01):** The sync above only covers `execution_state.json`'s own merge_gate fields. Separately, for every EPIC now confirmed merged, run `git fetch origin` then `git log origin/main..origin/exec/<cycle_id>/<epic_id> --oneline`. Any commit listed was made *after* that EPIC's PR merged and is orphaned — it never entered `main` via the PR merge diff. For each orphaned commit: inspect its content (`git show <sha> --stat`); if it modifies a shared governance file (e.g. `claude/backlog/backlog.md`, `execution_state.json`, `claude/system/*`) with content not already present on `main`, reconcile it onto `main` now (apply the equivalent change directly, or cherry-pick if clean) and commit with message `[EPIC-xx] Reconcile orphaned post-merge commit <sha> onto main`. If the content is already present on `main` in equivalent or superseding form, no action is needed beyond noting the redundancy. Record every check performed (reconciled or redundant) in `execution_state.json`'s `process_notes` array (create if absent) — this check runs per-EPIC at merge-gate resume, before `sprint_close.md` exists; STEP 5.3 rolls `process_notes` up into the sprint close record's Process Notes section. **Note (LL-v6.8-P3-02):** the "If all conditions pass" flow below now checks out `main` before its own state-sync and governance-file commits (step 3a0), so this scan should find nothing to reconcile from that flow going forward — it remains active only as a safety net for commits made outside it.
>
> **Merge-gate records go to `main` once the PR has merged (LL-v9.12-P3-02):** Before committing any merge-gate confirmation record (QA sign-off, Product Owner acceptance, or another role's confirmation) for an EPIC, run `gh pr view <pr_number> --json state`. If `MERGED`, write and commit the record on `main`, not the EPIC branch (see §3.2.B step 7). The orphaned post-merge commit check above stays as the safety net.

A PR may only be merged when **all** of the following are true:

| Condition | Required State |
|-----------|---------------|
| All ST items in EPIC | `done` (not `blocked_*`) |
| Acceptance criteria | verified for all ST items |
| `spec_references` | populated for all `done` ST items |
| `qa_evidence_EPIC-xx.md` | exists; all ST item disposition sections completed by Director of Quality |
| QA sign-off | comment from Director of Quality on PR referencing qa_evidence log |
| `qa_signed_off = true` (execution_state.json) | flag set in the same commit as the qa_evidence sign-off block (DF-02, v6.3 Phase 3 LL) — a PR comment alone does not satisfy this row |
| Product Owner acceptance | recorded (comment on PR or in `sprint_backlog.md`) |
| `quality_gate.yml` CI | passed (PR title has `[EPIC-xx]`, all checks green) |
| No open escalations | for items in this EPIC |
| No unresolved P0 deviations | all `deviations_filed = true`; no P0 deviations open in referenced specs |

If all conditions pass:
1. Merge the PR (squash or merge as configured).
2. Update `execution_state.json`: EPIC `pr_status` = `merged`, `status` = `merged`. In the same write, set every story in that EPIC whose `status` is `done` to `merged` (LL-v9.17-P3-05, applied v9.17 post-ship closure). Apply the same rule at the session-resume merge-gate sync above.
3. Update `merge_gate.epics_merged`.
3a0. **Branch checkout before state-sync commits (LL-v6.8-P3-02 — supersedes committing to the EPIC branch post-merge):** Immediately run `git checkout main && git pull origin main` (same branch-check pattern used at session resume, above). Steps 3a and 3b below commit onto `main`, not the just-merged `exec/<cycle_id>/<epic_id>` branch. The orphaned post-merge commit check above stays as the safety net.
3a. **Persist state before halt (LL-v5.5-EX-02 — third recurrence: v5.3/v5.4/v5.5):** Immediately commit `execution_state.json` on `main` NOW — before outputting the halt message. An uncommitted state write is lost if the session ends, requiring stale-state correction on the next resume. Run: `git add claude/cycles/<cycle_id>/execution_state.json && git commit -m "[EPIC-xx] Persist merged state before session close" && git push origin main`. This is a hard requirement; the halt message must not be the last action in the session if execution_state.json is unstaged.

> **Same-step self-verification read-back (LL-v9.2-P3-01, v3.74):** Immediately after the persist commit above, run `gh pr view <pr_number> --json state` and re-read `execution_state.json`'s own `pr_status`/`status` fields for this EPIC — confirm both now read `merged` before emitting the halt message.If either field does not read `merged`/`pr_status: merged` after the read-back, do not proceed to the halt message — correct the write first.
3b. **Pre-halt governance commit (AUD-2026-06-22-002):** Before outputting the halt message, run:
```
git status --short
```
If any tracked governance files are modified or unstaged — in particular `claude/backlog/backlog.md`, `claude/cycles/<cycle_id>/qa_evidence_EPIC-xx.md`, or any other `claude/` file written during this EPIC's execution — stage and commit them now on `main` (per 3a0 above):
```
git add claude/backlog/backlog.md claude/cycles/<cycle_id>/qa_evidence_EPIC-xx.md
git commit -m "[EPIC-xx] Commit governance file updates before merge halt"
git push origin main
```
Do not leave governance files unstaged. An unstaged backlog.md or qa_evidence file at session close requires `git stash` on next resume and risks stash-pop conflicts. This step fires after step 3a (execution_state.json persist) and before the halt output.

3c. **Proactive sibling-branch `execution_state.json` sync (structural fix, OA-4 post-ship closure 2026-07-24__release-v7.8):** For every EPIC branch still in `merge_gate.epics_pending` after this merge, propagate this merge's `execution_state.json` change to that branch now, instead of letting every pending branch accumulate an independently-diverging copy until its own eventual merge gate:
```
git checkout exec/<cycle_id>/<epic_id>
git merge main --no-commit --no-edit
```
If `execution_state.json` conflicts, resolve per CLAUDE.md §8's rules (accept story completion data from the branch; never revert `done` → `blocked`; take the union of completed items across both sides; take the branch's blocked/delegated lists). Commit as `[EPIC-xx] Sync execution_state.json from main post-merge` and push, then `git checkout main` before continuing. This runs once per remaining pending branch, per merge event.

4. **[HARD GATE — HALT after every EPIC merge (OA-01, v4.1 ST-01)]** Output the block below and **stop immediately**. Do not proceed to the next EPIC, do not continue the execution loop, do not execute STEP 5 in this invocation. The engine resumes only when the user explicitly re-invokes `run sprint`:

> ✅ EPIC-xx merged. **HARD GATE: Re-invoke `run sprint --cycle <cycle_id>` now.** The engine halts after every EPIC merge and may not auto-advance to the next EPIC or STEP 5. If this is the final EPIC, re-invocation detects `merge_gate.all_merged = true` and executes STEP 5 (Sprint Close) directly, producing `sprint_close.md` and sealing `execution_state.json`. Do not proceed to `run delivery verification` without this re-invocation.

> **⚠ ENFORCEMENT:** `.github/workflows/sprint_close_reminder.yml` posts a PR comment on every EPIC merge as a backup reminder. The halt is absolute — STEP 5 must execute in the re-invocation session, not this one. Any output after this block (other than the halt marker) is a process violation.

If any condition fails: do not merge. Record which condition is unmet. If QA or Product Owner has not responded within their SLA: file an escalation record.

**The engine may not self-approve a merge.** QA sign-off and Product Owner acceptance are always required and must come from the relevant authority.

**Merge Gate Confirmations section (LL-v9.14-P3-02, applied v9.14 post-ship closure):** Every `qa_evidence_EPIC-xx.md` carries a `## Merge Gate Confirmations` section, written by the time the merge is recorded in `execution_state.json` (step 2 above, or the resume-sync). It names the human Director of Quality QA sign-off and the human Product Owner acceptance (who, where, when), and the merge (who, when, merge commit). If a human merged the PR with no separately recorded QA sign-off or PO acceptance, the section says so in those words; it does not infer a confirmation from the merge. Write it on `main` once the PR has merged (see the merge-gate records note above). **Confirmation by merge (`ESC-CLOSE-20261103-01` ruling, option (a), Head of Specs Team with the Product Owner, agent-mediated per §5.3, user-directed, 2026-11-03):** a PR merge by the human who holds the Director of Quality and Product Owner roles counts as that person's QA sign-off and PO acceptance for the always-human rows. Record it in the section as "QA sign-off and PO acceptance: confirmed by merge — <who>, <when>, merge commit <sha>". An agent-mediated review or sign-off never counts, nor does a merge by anyone who does not hold both roles; in that case the section says no confirmation was recorded, and the gap is a process deviation noted in the QA evidence log. **P1/P2 found defects at the merge gate (LL-v9.16-P3-05, applied v9.16 post-ship closure):** when asking for the human DoQ sign-off and PO acceptance, list every P1 or P2 found defect filed during this EPIC. Record each one's PO and DoQ acceptance and its rationale in this section, so that the STEP 5.3 acceptance-record check only confirms it. The section always carries this P1/P2 line, reading "none" when there are none. **After the merge (LL-v9.19-P3-02):** when a post-merge AC check files a P1 or P2, ask for its PO and DoQ acceptance in that session and add the row to the EPIC's section on `main`. **Checked (BLG-GOV-437):** `scripts/check_p1p2_acceptance.py` (pre-commit and CI) fails a new P0–P2 item whose `**Source:**` names the active cycle until a row here names its ID, or the item carries a dated `**Merge Gate row pending:**` line because the EPIC's log does not exist yet. STEP 5.3 stays the backstop.

> **Session-close advisory (AUD-2026-06-10-002, superseded by step 3b for governance files):** Step 3b above now enforces a mandatory pre-halt commit of governance files (backlog.md, qa_evidence). This advisory remains active for any non-governance working-tree changes not covered by step 3b (e.g. source code edits left open). If `git status --short` shows any remaining changes after step 3b: commit or stash before closing.

> **Merge order note (LL-v2.0-P3-5):** If more than one EPIC branch modifies a shared governance file (e.g. `execution_state.json`, `.claude_current_state.json`, `backlog.md`, `delegation_log.md`), establish a merge order at the start of STEP 3. Later EPIC branches **must rebase onto `main`** after the first EPIC merges — before running their final QA review and opening a PR. This prevents merge conflicts at the merge gate and avoids the need to rebase mid-merge-sequence.
>
> **Async-merge sibling notification (v7.3 Phase 3 friction, applied AUD-2026-07-20-003, closes a 3-cycle-overdue deferred patch):** When all sibling EPIC PRs in a cycle are opened before any of them has merged, the engine cannot proactively rebase at PR-open time — the "first EPIC merges" precondition above hasn't happened yet. `.github/workflows/sprint_close_reminder.yml` now posts a "rebase recommended" comment on every other open sibling PR in the same cycle when one EPIC PR merges, giving a concrete signal to act on at the next `run sprint` invocation instead of waiting for a failed merge attempt.

---

## STEP 5 — Sprint Close (All EPICs Merged)

Trigger: all EPICs in `execution_state.json.merge_gate.epics_pending` are empty (all merged).

**Branch ordering gate (LL-v5.5-EX-01 — third recurrence: v5.3/v5.4/v5.5):** Before ANY write in STEP 5 (including STEP 5.2 backlog returns and STEP 5.1 state updates), run `git branch --show-current`. If the result is NOT `main`, switch to main NOW — before writing anything. Do not write backlog.md, execution_state.json, sprint_close.md, lessons_learnt_cycle.md, or System_status_report.md while on an exec/ branch. The STEP 5.3 branch advisory exists but fires too late (after STEP 5.2 backlog writes). This gate fires first.

### 5.0 Delegation Log Outcome Check (Required before Sprint_Complete)

Before writing `Sprint_Complete`, verify `claude/cycles/<cycle_id>/delegation_log.md`:
- Every delegation entry (`DEL-YYYYMMDD-nn`) must have `Status` set to `Unblocked`, `Cancelled`, or an equivalent terminal state.
- Entries still showing `Pending` or `In Progress` indicate delegated items with unrecorded outcomes.

For each entry still `Pending` or `In Progress`:
- Check `execution_state.json` for the item's current status.
- If the item is `done` or `merged`: update the delegation log entry status to `Unblocked` (noting the commit SHA).
- If the item is `returned_to_backlog`: update the delegation log entry status to `Cancelled` (noting the backlog return reason).
- If the item is still blocked: record the outcome as `In Progress — carried to post-sprint` with a note.

**Planned delegations (LL-v9.18-P4-01):** also read the planned Human-Delegation rows in the sealed `sprint_backlog.md` sign-off table. Each needs a terminal `delegation_log.md` outcome or a named backlog tracker before `Sprint_Complete`; file a backlog item at close for any with neither.

**Hard gate:** Do not proceed to STEP 5.0A if any delegation log entry has an unrecorded outcome for an item that reached a terminal sprint state. The sprint close record must faithfully account for every delegated item.

### 5.0A — pr_status Pre-Seal Sync (STRUCTURAL — AUD-2026-04-11-003 + AUD-2026-05-27-002)

Before writing `Sprint_Complete`, sync `pr_number` and `pr_status` in `execution_state.json` for every EPIC in `merge_gate.epics_merged`:

```
for each EPIC in merge_gate.epics_merged:

  # Step 1 — Recover null pr_number (AUD-2026-05-27-002)
  if EPIC.pr_number is null or 0:
    run: gh pr list --search "[EPIC-xx]" --state merged --json number,title,mergedAt
         (substitute actual EPIC identifier, e.g. "[EPIC-03]")
    if a matching PR is found:
      set execution_state.json EPIC.pr_number = <recovered number>
      log: "pr_number recovered via gh pr list search (was null)"
    else:
      set execution_state.json EPIC.pr_number = "not_found"
      log process gap in sprint_close.md: "EPIC-xx: no merged PR found at seal time"
      # do not halt — continue to Step 2

  # Step 2 — Sync pr_status (AUD-2026-04-11-003)
  if EPIC.pr_number is not null and not "not_found":
    run: gh pr view <pr_number> --json state
    if state == "MERGED": set execution_state.json EPIC.pr_status = "merged"
  else:
    set execution_state.json EPIC.pr_status = "not_created"
```

This step is idempotent — re-running does not alter already-correct values. Do not proceed to STEP 5.1 until all EPICs in `epics_merged` have `pr_status = "merged"` or `"not_created"`. This prevents misleading `"open"` or `"none"` values in sealed artefacts visible at delivery verification.

### 5.1 Acceptance Summary

For each ST item: confirm `acceptance_verified = true`. If any are false and the item is `merged`: this is a quality gap — file an escalation.

**Item-count reconciliation check (AUD-2026-08-21-004):** Before proceeding, count the total ST items declared across the full `sprint_backlog.md` (including any gated/Sprint-2 sections), using the Product Owner Sign-Off section's own "Scope confirmed" count as the authoritative total. Compare against the count of story entries actually present in `execution_state.json`. If they do not match: halt and flag Sprint Close — do not write `Sprint_Complete` until every declared item (including gated items not yet unblocked) has a corresponding `execution_state.json` entry or an explicit "not yet unblocked, gated on <ST-xx>" note.

**Slice-item record check (LL-v9.14-P4-01, applied v9.14 post-ship closure):** The item-count check above compares declared sprint stories with recorded ones, so an item missing from both sides passes. Also list every `### ST-xx` in the authoritative backlog slice (the amended slice when `amended_backlog_slice_path` is set) and confirm each has an `execution_state.json` story entry, including any item deferred at Sprint Planning, which is recorded with `status: deferred_at_planning` and its reason. Any slice item with no entry: add it before the seal.

**Merge Gate Confirmations check (LL-v9.14-P3-02):** For every EPIC in `merge_gate.epics_merged`, confirm `qa_evidence_EPIC-xx.md` has the `## Merge Gate Confirmations` section required at STEP 4. If one is missing, write it now from the PR record, stating any confirmation that cannot be found.

**`spec_references` path-existence check (LL-v9.10-P4-01, applied v9.10 post-ship closure):** For each ST item, check that every file-path entry in `spec_references` exists on disk at sprint close. Use the part before any `#anchor`. Paths with no file component, such as a bare `strategy_rules.md#11` resolved by the spec index, are checked against the file they name. Populated is not the same as resolving. If a path does not resolve, usually because a file was moved by a later commit such as a post-open CI fix, correct the entry to the live path in `execution_state.json` before the seal, and correct the same path in the `sprint_close.md` spec-reference table and the System Status Report row. Record each correction in `execution_state.json` `process_notes`. This applies the STEP 3.1.A step 2 Case A path-verify rule again at close, the same way the `LL-v8.4-P4-01a` post-seal re-trigger re-runs the `test_scenarios` roll-up.

**Deviations filed enforcement check (OA-03 / ST-08):** For each ST item with `status: done`, verify `deviations_filed = true`:
- If `deviations_filed = false` and no deviation record exists in the spec or `qa_evidence_EPIC-xx.md`: set `deviations_filed = true` and append a log note to `execution_state.json` notes field: `"No spec deviation found — deviations_filed corrected at sprint close"`.
- If `deviations_filed = false` and a deviation record **does** exist (deviation was filed but the flag was not set): surface as a process warning and do not auto-correct — requires human review to confirm the deviation record is complete before setting the flag.
- If `deviations_filed = true`: no action needed.

**QA Evidence File Existence Check (LL-v2.4-P4-01 — second recurrence):** Before checking sign-off dates, verify that `qa_evidence_EPIC-xx.md` **exists** for every EPIC in `merge_gate.epics_merged`. A missing QA evidence file is a hard gate — create it immediately using §3.2.A, complete the verification (including pre-met items and autonomous items), obtain DoQ sign-off, then continue. Do not proceed to STEP 5.2 until all qa_evidence files exist. A file created here at sprint close is acceptable; a file missing at Phase 4 (delivery verification) preflight is a recurrent process failure that this gate must prevent.

**QA Evidence Persistence Check (LL-v2.0-P4-1):** For each EPIC with `qa_signed_off: true` in `execution_state.json`, read the corresponding `qa_evidence_EPIC-xx.md` file and confirm the sign-off block `Date:` field is non-blank. If blank: the sign-off was not persisted during sprint execution — re-apply the sign-off block immediately (Director of Quality authority required). Do not proceed to STEP 5.3 until all sign-off blocks are confirmed non-blank.

**STEP 5.1.B — System Status Report Integrity Advisory (BLG-GOV-15):** Before writing Sprint_Complete, open `docs/System_status_report.md` and verify that all SC-* scenario count cells reflect the actual scenario count after this sprint's additions. If scenario count cells were set at sprint planning and not updated post-execution (e.g. new test data library fixtures were added), correct those cells now. Also verify that the execution_prompt.md version reference in the System Status Report matches the actual current version of `claude/system/execution_prompt.md`. Record any corrections made (or confirm no correction was needed) in `sprint_close.md` under a "System Status Report corrections" note. This advisory is non-blocking — corrections are made in-place; the sprint does not halt if cells were stale.

**Unpushed-Commit Check (ST-12 / CF-1):** Before closing the sprint, verify that all commits on the exec branch have been pushed to origin. Run:

```
git log --not origin/<branch> --oneline
```

If any unpushed commits are listed: output their SHAs and subjects. If any unpushed commit includes a `qa_evidence_EPIC-xx.md` file (check via `git show <sha> --name-only`), this is a **soft gate** — you must push those commits before sprint close proceeds. Push the branch (`git push origin <branch>`) and confirm the list is empty before continuing to STEP 5.2.

### 5.2 Items Returned to Backlog

Any ST item that is `blocked_backend`, `blocked_frontend`, or `blocked_decision` at sprint close and will not be completed in this sprint:
- Set status to `returned_to_backlog`.
- Note must be added to `claude/backlog/backlog.md` (one line, referencing this cycle_id and the reason).
- This is the only permitted write to `backlog.md` in this routine.

Note (AUD-2026-05-27-003): `returned_to_backlog` is also a valid **in-flight** status transition for PO-authorized deferrals — it does not require waiting until sprint close. When the Product Owner authorizes a mid-sprint deferral, apply `returned_to_backlog` immediately, update the delegation log entry to `Cancelled` if applicable, and record the deferral rationale in execution_state.json notes. The sprint close record should reference the earlier in-flight deferral. **Write the one-line `backlog.md` return note at the time of the in-flight transition (LL-v9.15-P3-02, applied v9.15 post-ship closure),** in the same commit as the `execution_state.json` status change, not at sprint close.

### 5.3 Sprint Close Record

> **Branch advisory (OA-2/ST-02):** Sprint close artefacts (`sprint_close.md`, `lessons_learnt_cycle.md`, `execution_state.json` seal write, `docs/System_status_report.md`) must be committed to `main`. Verify you are on `main` before writing these files. STEP 8 enforces this with a hard gate — flagging here prevents artefact rework if you discover the wrong branch after writing.

Create: `claude/cycles/<cycle_id>/sprint_close.md`

Must include:
- Sprint goal
- Items Done (with commit SHAs and spec references)
- Items Returned to Backlog (with reason)
- Items Delegated and outstanding (with delegation record IDs). **Carried checks (LL-v9.20-P4-02, v9.20 post-ship closure):** list each sealed `sprint_backlog.md` carry-forward row with its outcome, and banner (§7 ✅ COMPLETE, citing the evidence) a carried item whose check was met. Give each seal-named post-merge tracker a line naming this cycle and the ACs shipped.
- QA evidence logs produced (list: `qa_evidence_EPIC-xx.md` per EPIC)
- Process notes (roll up `execution_state.json.process_notes`, if any — orphaned post-merge commit checks per LL-v6.8-P3-01)
- Deviations filed this sprint (list: spec file, deviation ref, priority — or "None") — **spec deviations only** (implementation diverges from what the spec requires; filed via `/dev-file`). Process notations, execution observations, and deferred items belong in `execution_state.json` notes column or `execution_escalations.md`, not this register. **Two priorities for `Pass_with_deviation` rows (LL-v9.12-P4-01):** when this section also lists `Pass_with_deviation` results, show the deviation's severity (the STEP 2.1 P3 default, or the found-defect priority) and the tracking backlog item's own `**Priority:**` as separate columns. Read the second from `backlog.md` before writing it. If the two straddle P2/P3, one column would hide a §7 hard block. **Found defects under any grade (LL-v9.13-P4-01, applied v9.13 post-ship closure):** also list in this table any story whose QA `Comments` name a found pre-existing defect filed at P1 or P2, whatever its grade (including `Pass with notes`), with the defect's filed priority as its severity. `delivery_verification_prompt.md` STEP 2.1 then routes it to §7's PO + DoQ path. **Acceptance record for each P1/P2 found defect (LL-v9.15-P4-02, applied v9.15 post-ship closure):** each such row must cite a Product Owner **and** a Director of Quality acceptance record with a rationale, in the format `qa_evidence_EPIC-05.md` used at `2026-11-03__release-v9.15` (Decisions and Escalations: who accepted, when, and why). If either acceptance or the rationale is missing, flag the row in this section and ask for it before the seal, so that Delivery Verification does not discover the gap. Also list the `backlog.md` items at P1/P2 whose `**Source:**` names this cycle, and confirm each has a row (LL-v9.19-P3-02). **Fixed in-cycle (LL-v9.19-P4-02):** before marking a found P1/P2 `Open`, check whether it is the `**Source:**` of a story merged this cycle. If it is, mark it `Fixed by ST-xx (<sha>)` and leave it out of the open count and the Carry-Forward.
  - **Deviation severity consistency check (LL-v3.3-CF-01):** Before writing this section, verify deviation priorities here match the DoQ assessment in `qa_evidence_EPIC-xx.md` sign-off blocks. If they diverge, correct one or both documents before closing. Severity must be consistent between `sprint_close.md` and the QA evidence.
  - **Backlog ID completeness check (LL-v3.3-CF-02):** Every deviation listed as "backlog item filed" must include the BLG ID in the table row. A "backlog item filed" note without a BLG ID is incomplete — query `backlog.md` for the assigned ID and record it before writing `sprint_close.md`.
- Open escalations (if any). **Backlog cross-reference check (AUD-2026-08-21-006):** for every ST item closing with an open, carried-forward escalation, confirm the escalation's originating backlog item (via its `Source:` field in `sprint_backlog.md`) already references the current `cycle_id` and the escalation ID before this record is sealed — backfill if missing.
- Net outcome vs sprint goal
- **Verification readiness statement** (STRUCTURAL — AUD-2026-04-11-004): Write the following block verbatim in `sprint_close.md`. Each field must be `Yes` before writing — resolve any `No` items first. The Delivery Verification Engine reads this block at STEP -1.2; an absent or malformed block causes a preflight failure.

  ```
  ## Verification Readiness Statement
  | Field | Status |
  |-------|--------|
  | All spec references populated in execution_state.json | Yes |
  | All P1–P3 deviations filed and backlog references updated | Yes |
  | QA evidence logs complete and DoQ sign-off non-blank for all EPICs | Yes |
  ```

  Do not write `No` in any field. If a field cannot be `Yes`, resolve the gap first, then write the block.
- **Met post-merge trackers bannered before the seal (LL-v9.16-P3-06, applied v9.16 post-ship closure):** for every post-merge tracker filed for this cycle whose ACs are all recorded as met, with a date, in `qa_evidence_EPIC-xx.md` before the seal (for example a secret deleted or a console check done by the human), add the §7 ✅ COMPLETE banner to its backlog item, citing the QA evidence record. Do the same for a conditional story's tracking item that the story itself met.

### 5.3A System Status Report Update (required)

Update or create: `docs/System_status_report.md`

This is the living record of what is deployed and verified. The Delivery Verification Engine reads it to confirm what the system can do vs what the verification report will check.

**Sub-step — cycle_id section check (LL-v5.2-P4-02):** Before writing the section below, check whether `docs/System_status_report.md` already contains a `## Sprint: <cycle_id>` heading for the current cycle_id. If it does not exist: create it now using the template below. If it already exists (e.g. from a prior partial sprint close attempt): update it in-place — do not create a duplicate section. This check prevents duplicate sprint sections and ensures the SSR has a section for every cycle before the file is committed.

**Spec sections cell is derived, not hand-written (LL-v9.17-P4-01, applied v9.17 post-ship closure):** build each EPIC's "Spec sections implemented" cell from the union of its stories' `spec_references` in `execution_state.json`. Include canonical spec files and sections only, and leave out test files. Where a version is shown, take it from the QA evidence log's signed row.

For this sprint, add or update a section:

```
## Sprint: <cycle_id>
**Date:** <sprint close date>
**Status:** Sprint_Complete — pending verification

### Capabilities now live (merged this sprint)
| EPIC | Capability | Spec sections implemented | Deviations |
|------|-----------|--------------------------|------------|
| EPIC-xx | <description> | <spec file#section(s)> | None / <ref> |

### Capabilities deferred or returned
| ST Item | Reason | Backlog reference |
|---------|--------|-------------------|
| ST-xx | <reason> | backlog.md |

### Verification inputs ready
- QA evidence logs: <list qa_evidence_EPIC-xx.md files>
- Deviations filed: <list or None>
- Test scenarios referenced: <list or None>
```

If `docs/System_status_report.md` does not exist: create it with this sprint's section as the initial content. Use lifecycle header (Owner: Director of Quality, Class: Living Document, Status: Active).

**Immediate staging (LL-v5.9-P4-01):** After writing or updating `docs/System_status_report.md`, run:
```
git add docs/System_status_report.md
```
This ensures the SSR update is staged before any branch switch. Do not wait for the STEP 8 commit block — stage it now.

**Write verification (AUD-2026-06-22-001):** Immediately after the `git add` above, confirm the new section actually exists in the file:
```
grep -c "Sprint: <cycle_id>" docs/System_status_report.md
```
If the count is 0, the write step did not execute. Re-run the SSR section write now — do not proceed to STEP 5.4 until `grep` returns ≥ 1. The `git add` instruction above can only stage a write that happened; this verification detects a silent skip.

### 5.4 Lessons Learnt

Invoke: `claude/system/lessons_learnt_prompt.md` (§3.3 — Sprint Execution Phase 3 Append)

Output path: `claude/cycles/<cycle_id>/lessons_learnt_cycle.md` (Phase 3 section append — create file if absent)

> **Header when creating (AUD-2026-05-13-002):** If creating the file, use exactly: `Owner: PMO Lead` / `Class: Operational Record (Class 3)` / `Status: Active` / `Last Updated: <date>` / `Cycle: <cycle_id>`. Do NOT use `Planning Document (Class 4)` — that class applies to QA evidence and planning artefacts, not operational records.

> **Output target (CF-02):** Output target is `lessons_learnt_cycle.md` — do **NOT** append to `lessons_learnt.md` (that is the Release Planning artefact, written by the roadmap and post-ship engines). Create `lessons_learnt_cycle.md` if absent. Writing to the wrong file silently corrupts the Release Planning artefact and prevents Phase 5 from reading the correct lessons.

The shared prompt governs the structured table block format (§4.2), idempotency guard, action rules, and completion conditions. The execution-specific friction areas to focus on:
- Delegation patterns (which classification kept needing humans — could any become autonomous?)
- GitHub integration friction (CI behaviour, issue/PR lifecycle)
- Acceptance criteria gaps (items that lacked criteria and had to be parked as `delegated_decision`)
- Governance process friction (gates that fired unexpectedly, SLA misses)

The prompt's §6.2 rule applies: if any friction can be resolved by updating a template or prompt during this run, apply it immediately and record it.

**Idempotency guard (IMP-35 gap 2 — now active):** Before appending, check for existing section header `## Phase 3 — <cycle_id>` in `lessons_learnt_cycle.md`. If present: skip append (already complete for this cycle).

**Backlog ID pre-assignment check (LL-v3.4-P3-05):** Before filing new backlog IDs in the lessons_learnt Phase 3 section, verify each proposed BLG ID is unoccupied in `claude/backlog/backlog.md`. Query existing IDs before assigning. A duplicate BLG ID causes reference conflicts at subsequent sprint planning and grooming cycles.

---

## STEP 6 — Global State Update (Hard Requirement)

> **LL-v2.1-P4-3 guard:** Before setting `status → Sprint_Complete` in `.claude_current_state.json`, confirm that STEP 7 (Seal Execution Record) will execute in the same session. Do not emit `Sprint_Complete` if `execution_state.json.sealed` is still `false`. The delivery verification preflight hard-gates on `sealed: true` — an unsealed execution record will block Phase 4.

After sprint close:

```yaml
# global state update (.claude_current_state.json):
status: Sprint_Complete
last_sync_utc: <ISO-8601 UTC now>
blocked_sla_breached: true   # only if any execution_escalations.md entry open ≥72h; else omit
release_complete: true       # only if all roadmap items for this release complete; else omit
```

If `release_complete: true`: surface to Product Owner — release ready for Phase 1 or direct Phase 1B.

---

## STEP 7 — Seal Execution Record (Hard Gate)

Once sprint close and global state update are complete:

**Pre-seal check — `completed_items` cross-EPIC union (LL-v7.10-P4-01):**
Before writing `sealed: true`, verify the top-level `completed_items` array in `execution_state.json` is the union of every `done`/`merged` story ID across **all** EPICs in `epics_merged` — not just the first-merged EPIC's items (matching the union rule in `shared_standards.md §12` Rule 2 / `CLAUDE.md §8`). If the array is missing any `done`/`merged` story from a merged EPIC, correct it now before sealing. This does not gate the seal (the per-story `epics.<EPIC-xx>.stories.<ST-xx>.status` fields remain the traceability source of truth), but an incomplete summary array must not be sealed uncorrected.

**Pre-seal check — delegation_log.md integrity (LL-v2.3-CL-02):**
Before sealing, verify `delegation_log.md` line count is consistent with delegation activity:
1. Count `delegated_items` entries in `execution_state.json`.
2. If `delegated_items` is non-empty: confirm `delegation_log.md` has substantially more than 5 lines (a header-only or near-empty file after a sprint with delegation records indicates a staging error — as occurred in v2.3 sprint close commit `a12233f`).
3. If line count is suspiciously low (fewer than 10 lines with non-empty `delegated_items`): halt, surface the discrepancy, and re-read `delegation_log.md` before proceeding. Do not seal an incomplete delegation log.

```yaml
# seal write (execution_state.json):
sealed: true
sealed_utc: <ISO-8601 UTC now>
status: Sealed
```

After seal: `execution_state.json`, `delegation_log.md`, and `execution_escalations.md` are immutable. Any correction requires a new execution cycle referencing this `cycle_id`.

---

## STEP 8 — Commit & Push Cycle Artefacts

**Branch Safety Check (Hard Gate — OA-2/ST-02):**

Run: `git branch --show-current`

If the result is NOT `main`: halt immediately. Output:

> HALT — sprint close artefacts must be committed to `main`. Current branch is `<branch_name>`. Run `git checkout main && git pull` and re-invoke `run sprint --cycle <cycle_id>` to complete STEP 8.

If the result is `main`: proceed.

**Governance file edit check (ST-12 / CF-2 → BLG-GOV-80 STRUCTURAL):** Before committing, run the following scan:

```bash
git diff --name-only HEAD | grep -E '^(claude/system/|claude/charter/|claude/agents/)' || true
git diff --name-only --cached | grep -E '^(claude/system/|claude/charter/|claude/agents/)' || true
```

For each file path returned by the above commands:
1. Check whether `claude/system/prompt_change_log.md` already contains an entry for this file at the correct version transition (the version that was just modified in this run).
2. If the entry is **missing**: append it now using the format `| date | filename | vOLD→vNEW | summary | authority |` — do not proceed to the STEP 8 commit until all missing entries are appended.
3. If the entry is **already present**: no action needed for that file.

This check is STRUCTURAL — it runs against the actual git diff, not relying on operator memory. It applies to any governance file modified during this sprint execution run, including changes made as part of ST item execution (e.g. deferred prompt patches applied mid-sprint). If `git diff` returns no governance-path files, this check passes immediately with no entries to append.

Stage and commit all cycle artefacts created or modified by this routine:

```
git add claude/cycles/<cycle_id>/execution_state.json
git add claude/cycles/<cycle_id>/delegation_log.md
git add claude/cycles/<cycle_id>/execution_escalations.md  (if created)
git add claude/cycles/<cycle_id>/qa_evidence_EPIC-*.md
git add claude/cycles/<cycle_id>/sprint_close.md
git add claude/cycles/<cycle_id>/lessons_learnt_cycle.md
git add docs/System_status_report.md
git add .claude_current_state.json
git add claude/escalations/resolved_archive.json  (if modified)
git commit -m "[GOVERNANCE] Sprint execution closed: <cycle_id>"
git push origin <current-branch>
```

If git operations are unavailable: output the exact files to stage and the commit message. Mark as "Ready to commit."

---

# Part B — Full Wording of Compacted Rules

## §5.3 — Infrastructure co-sign

**Infrastructure co-sign class (LL-v5.6-DV-03):** For backend-only EPICs, a valid DoQ sign-off may take the co-sign form: `"Infrastructure & Operations Owner + Director of Quality: Confirmed — [N] stories, YYYY-MM-DD"`. This dual-domain co-sign is accepted by delivery_verification_prompt.md §-1.3 Tier 2 as equivalent to agent-mediated sign-off with named domain role. When using this format, record `"method": "infrastructure_co_sign"` in `sign_off_record` in `execution_state.json` for the EPIC.

## §5.3 — Agent-mediated PR review comments

**Agent-mediated PR review comment labeling convention (OA-6 ruling, post-ship closure 2026-07-24__release-v7.8 — carried unruled from v7.7):** An agent may draft and post PR review comments evaluating a PR against a named role's quality bar — including Product Owner or Director of Quality — since this is permitted, not disallowed: it surfaces the same findings a human reviewer would otherwise have to derive from scratch, and does not by itself satisfy either always-human gate above. The following are mandatory whenever this is done:
- The comment must **never** be labeled as if authored by the human role itself (e.g. never `Product Owner: Approved` or `Director of Quality: Confirmed` verbatim) — that phrasing is indistinguishable from an actual human sign-off to a future reader, CI script, or another agent.
- The comment must be explicitly labeled as agent-mediated and reviewing *on behalf of* the named role, e.g. `**[Agent-mediated review — on behalf of Product Owner, pending human confirmation]**`.
- Any sign-off field the comment references (in `qa_evidence_EPIC-xx.md`, `sign_off_record`, or the PR merge-gate checklist) must remain blank until the actual human authority completes it. An agent-mediated PR review comment never itself satisfies the "QA sign-off" or "Product Owner acceptance" merge-gate conditions (Section 13 / CLAUDE.md §2) — those remain always-human regardless of any agent-drafted commentary.

## §7 — `workforce_capacity.md` exception

- `claude/roadmap/workforce_capacity.md` — **narrow, plan-authorised exception (BLG-GOV-337, v3.79; Head of Specs Team + Product Owner ruling, agent-mediated per §5.3, 2026-09-19).** Permitted only when the cycle's sealed `sprint_backlog.md` explicitly names this file in an ST item's acceptance criteria or sequencing note — the write is then authorised by a plan the Product Owner already signed off at the Sprint Planning seal, not inferred by the engine. Not permitted: any other `claude/roadmap/*` file (`current_roadmap.md`, `scored_initiatives.md`, `initiative_register.md`, etc.); any edit not traceable to a named ST item; any prioritisation, scope, or capacity-band decision (the file may be documented *into*, never used to *decide*). Every such write must cite the authorising `sprint_backlog.md` line in its commit message.

## §7 — Same-branch fix banner

- `claude/backlog/backlog.md` — **same-branch fix banner (LL-v9.15-P3-01, applied v9.15 post-ship closure).** Permitted only under §3.2.A's same-branch fix banner rule: one bold ✅ COMPLETE line (date, cycle ID, the ST-xx whose work found the defect, "resolved in-sprint", EPIC-xx and the fixing commit) directly under the heading of an item filed during this cycle's execution or PR review whose whole Acceptance Criteria are met by a commit on this EPIC's branch. The same banner is also permitted on a post-merge tracker filed for this cycle (at Sprint Planning STEP 6.2 or during execution) whose ACs are all recorded as met, with a date, in `qa_evidence_EPIC-xx.md` before the seal; the banner cites that record instead of a fixing commit (LL-v9.16-P3-06, STEP 5.3). Nothing else in the item may change.

## §7 — Plan-authorised named-file rule

- **Plan-authorised named-file rule (BLG-GOV-362, v3.83; Head of Specs Team ruling, agent-mediated per §5.3, user-directed, 2026-10-07 — generalises the `workforce_capacity.md` exception above and codifies `ESC-CLOSE-20261006-01`).** A sealed `sprint_backlog.md` AC that names an exact target authorises Sprint Execution to make that write in-sprint, without a per-story ruling, in two cases only:
  - **(a) A `claude/roadmap/*` file** named by exact path in the ST item's AC. The write is limited to the section, row or field the AC names (or, if the AC names only the file, to the content the AC describes). Not permitted: any prioritisation, scoring, sequencing, scope or capacity-band decision (the file may be documented *into*, never used to *decide*); any `claude/roadmap/*` file the AC does not name; any other initiative's rows.
  - **(b) An existing `claude/backlog/backlog.md` item** named by its exact `BLG-xx` ID in the ST item's AC, together with the field to change. Only descriptive fields may be edited: `**Problem**`, `**Scope**`, `**Acceptance Criteria**`, `**Gate criteria:**`/shared gate-reference text, and cross-reference or `Notes` lines. Never: `**Priority:**`, `**Status**`, `**Owner:**`, `**Effort:**`, `**Provisional-Target:**`, `**Type:**`, `**Source:**`, moving the item between sections, deleting or archiving it, or the Release Slice / capacity tables. Those remain backlog grooming and roadmap decisions.
  - **(c) `claude/strategy/strategy_rules.md` (`ESC-CLOSE-20261029-02` ruling, option (b): Head of Specs Team with the Strategy Rules & System Intent Owner, agent-mediated per §5.3, user-directed, 2026-10-29),** named by exact section in the ST item's AC, where the sealed `sprint_backlog.md` sign-off summary also carries an explicit Strategy Rules & System Intent Owner confirmation and date for that line (`sprint_planning_prompt.md` STEP 3.1 and §6.2). The write is limited to the section and content the AC specifies. It must ship in one commit with: a Change Log row in the §16 template; the matching `backend/strategy_version_registry.py` entry (`STRATEGY_VERSION_REGISTRY` for a behavioural change, `DOCUMENTATION_ONLY_VERSIONS` otherwise), with `tests/test_strategy_version_registry.py` passing; and the §15 re-run. If the change needs a strategy determination that the AC does not settle, raise a `delegated_decision` escalation to the Strategy Rules & System Intent Owner as before.
  - **Applies to all three cases:** the commit message must quote or cite the authorising `sprint_backlog.md` AC line. If the AC does not name the exact file (case a), the exact item and permitted field (case b), or the exact section with the owner confirmation (case c), the rule does not apply: halt that write and raise a `delegated_decision` escalation as before. Release Planning's own in-place gate-text edits (`release_planning_prompt.md` §1.3a) are outside this rule; it governs Sprint Execution only. Governance files (`claude/system/`, `claude/charter/`, `claude/agents/`) are never in scope of this rule. `claude/strategy/strategy_rules.md` is in scope only under case (c). The `workforce_capacity.md` exception above remains valid and is now one instance of case (a).

## §7 — Opportunistic in-file fixes

**Opportunistic in-file fix disclosure threshold (ST-33, EPIC-05, v9.5, BLG-GOV-318):** The exception above covers a finding that is out of the current story's scope *and* discovered in a file the story is not already editing. A distinct, narrower case is an incidental defect discovered **in a file the engine is already editing for the current story's own work** (e.g. a duplicate heading, a stale unrelated field, a typo, a dead cross-reference). For that narrower case:
- **Commit-message disclosure is sufficient — no separate backlog entry required** — when **all** of the following hold: (a) the fix is confined to file(s) already being edited for the current story; (b) it is small and low-risk (a formatting, wording, dead-reference, or stale-value correction — not a behavioural change, not a schema/contract change, not touching acceptance-criteria-governed logic); (c) it is explicitly disclosed in the commit message under a distinctly labelled sub-section (e.g. `Also fixed (opportunistic, in-file):`), not silently folded into the story's own description.
- **Otherwise** — the fix touches a file not already open for the story, or is larger/riskier than the bar above — it must go through the existing out-of-scope-finding exception (a new `BLG-xx` backlog entry) rather than land silently in the story's commit.
- This threshold does not change what a story's *own* acceptance criteria require fixing — it governs only incidental, unrelated-to-AC findings surfaced along the way.

## §9.2 — What the consistency script checks

**Mechanical form (ST-41, BLG-GOV-363, v9.12):** run `python3 scripts/check_execution_state_consistency.py claude/cycles/<cycle_id>/execution_state.json` as the read-back. It checks items (2)–(5) from disk (`completed_items`; `blocked_items` ∪ `delegated_items` against `blocked_*` stories; `merge_gate.epics_merged`/`epics_pending`; `all_merged`; and an EPIC with `qa_signed_off: true` having status `done`/`merged`), plus `commit_sha`/`completed_utc` on every `done`/`merged` story. Since ST-44 (BLG-GOV-397, v9.14) it also checks that every `done`/`merged` story has `deviations_filed: true` (naming the story), and that every `## ESC-EXEC-*` heading in the sibling `execution_escalations.md` has a key in `execution_state.json` `open_escalations` (naming the ID). It exits non-zero and names each mismatched field. Only a write's other intended values in item (1) still need reading by eye. Since ST-39 (BLG-GOV-432, v9.19) it also fails a `process_notes` entry or `*_utc` field later than its own clock read (`*_due_utc` excepted), and warns on a `:00:00` time of day that matches no git commit time. Since ST-33 (BLG-GOV-435, v9.20) it also fails a this-cycle `ESC-EXEC-*` key in `open_escalations` with no `## <ID>` heading in `execution_escalations.md`, and a `pr_status: merged` EPIC whose own or any story's `status` (bar `returned_to_backlog`/`deferred_at_planning`) is not `merged`. STEP 4's resume-sync and STEP 5.1's reconciliations remain backstops, not the primary control; the step-specific read-backs at STEP 3.1.A step 10a and STEP 4 step 3a are instances of this rule.

## §3.1.B — In-session provisioning

**In-session credential/action provisioning (LL-v8.2-P3-04):** Steps 1–6 above describe the standard park-and-wait flow, where a human completes the blocking action in a *separate* session and the engine detects it on resume. A distinct sub-path applies when the human instead supplies the missing credential, dashboard action, or other blocking input **directly within the current session** (e.g. the user pastes a rotated API key, confirms a Render/Supabase dashboard change was made live, or grants a one-off access token mid-conversation):
- Create the `delegation_log.md` entry **at the moment the need is identified** (step 2 above), even though it may be unblocked seconds later — do not wait to see whether the human responds in-session before writing it, and do not write it retroactively at sprint close. An entry created after the fact cannot be trusted to capture the actual blocking window.
- The moment the human provides the input in-session: immediately re-run the **Unblock detection** logic below rather than treating step 6's "continue to the next ST item" as a multi-session parking instruction — there is no need to move on and re-check later if the unblock condition is already satisfied in this same turn.
- Record the delegation log entry's terminal `Unblocked` state with an explicit note: `"Unblocked in-session — <what was supplied>, <who supplied it>, same session as delegation"` — this distinguishes it from a genuine cross-session delegation for anyone reading the log later.
- All other requirements (spec_references, deviation check, sign-off gate) still apply once the item is unblocked — in-session provisioning shortens the *wait*, not the *verification*.
- **Commit-SHA write reminder (LL-v8.4-P3-01):** Once the item is unblocked and its commit is pushed, step 4a's commit-SHA record (`LL-v4.8-EX-01`) still applies — write `commit_sha` to `execution_state.json` immediately after push, same as the standard flow.

---

## Change Log

See: [`claude/system/changelogs/execution_prompt_changelog.md`](changelogs/execution_prompt_changelog.md)
