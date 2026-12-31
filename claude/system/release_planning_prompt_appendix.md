**Owner:** Head of Specs Team
**Class:** Governance Document (Class 6)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — ST-119: §3 states the new sustained-failure clause); prior — 2026-12-29 (sprint execution `2026-12-22__release-v9.21` ST-86, BLG-GOV-383 — created: STEP 5 to 10 and the full wording of cited rules, moved from `release_planning_prompt.md`); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Release Planning Engine — Appendix

Companion to `claude/system/release_planning_prompt.md`. **Part A is mandatory:** it is the second half of the routine. Part B is the full wording and the rulings behind rules the core states briefly. Where Part B and the core differ, the core governs.

---

# Part A — STEP 5 to STEP 10

## STEP 5 — Roadmap Annotation

Purpose: Record that planning is underway for this release by adding execution notes to the roadmap entry. This does not change scope, priority, or strategy — it adds a link to the cycle folder and current status.

Write: Update `claude/roadmap/current_roadmap.md` — under the existing release section only. If no formal `## vX.Y` roadmap section exists for this release (e.g. an Option (b)-deferred release with no dedicated section yet), annotate the `**Next planned release:**` line in §1 (Current Version) instead.

Required annotation content (append under the release section heading; do not modify any other content):

```markdown
<!-- roadmap-annotation-marker: RA:<release>:<cycle_id> -->

**Execution notes (added by Release Planning Engine):**
- Cycle: <cycle_id>
- Plan published: <date>
- Cycle folder: claude/cycles/<cycle_id>/
- Backlog slice: claude/cycles/<cycle_id>/stage4_backlog_slice.md
- Status at annotation: <macro-state at time of annotation>
```

Lock and transaction procedure:

1. Acquire `claude/roadmap/.lock` with marker `RA:<release>:<cycle_id>` (same rules as backlog lock — halt if held by different cycle_id; re-entrant if same).
2. Create or update `claude/cycles/<cycle_id>/roadmap_txn.json` — set state = "prepared" before writing.
3. Write the annotation (idempotent — check for existing marker before writing; do not write twice).
4. Update roadmap_txn.json: state = "committed".
5. Release lock (see postcondition below).

```yaml
# state.json update (STEP 5):
artifacts.roadmap_txn: committed            # on success
locks.roadmap_lock.status: released         # on success
```

### STEP 5 Postcondition — Release Roadmap Lock (Strict)

After roadmap_txn state = committed:

- Remove `claude/roadmap/.lock`
- Update state.json:
  - locks.roadmap_lock.status = "released"
  - locks.roadmap_lock.owned = false
  - artifacts.roadmap_lock = "released"

If removal fails:
- Record blocker and HALT.

---

## STEP 5.5 — Integrity Validation (Hard Gate)

Run both integrity checks and write results as subsections of `release_plan.md`:

**5.5 Cross-Stage Integrity:** Verify all S2 IDs map to EPICs, all EPIC IDs in backlog slice match stage3, all RISK IDs in EPIC table appear in Risk Register, no orphaned references.

**5.7 Decision Record Integrity** (SC-05 — run only when `artifacts.escalations = present` in state.json; skip if no escalations were raised): Verify `decisions--{cycle_id}.md` is present, all AR/SRB records referenced in escalations exist at their declared paths, all mandatory template fields are populated.

```yaml
# state.json update (STEP 5.5):
artifacts.stage5_5_cross_stage_integrity: pass|fail|blocked
artifacts.stage5_7_decision_record_integrity: pass|fail|blocked|not_applicable
attributes.cross_stage_integrity: pass|fail|blocked
attributes.decisions_validated: pass|fail|not_applicable|blocked
```

*(NOTE: rerun only if Stage 2/3/4 artefacts changed)*

---

## STEP 6 — Publish Gate Evaluation (Hard Gate)

Purpose: Determine whether the release plan has earned publish-gate eligibility (`status = Validated`) — the necessary but not sufficient precondition for sealing to `Published` at STEP 8.5. Mechanics: `claude/system/shared/publish_gate.md` §"Publish Gate".

**Engine-specific Publish Gate conditions (all must be true):**
- `open_escalations` is empty
- Every Deferred escalation has `Blocks execution: No`; `deferred_execution_blockers` is empty
- `artifacts.stage4_5_capacity_check` is `pass` OR `warn` (`warn` allowed in `standard` mode only)
- `artifacts.stage5_5_cross_stage_integrity` is `pass`
- `artifacts.stage5_7_decision_record_integrity` is `pass` OR `not_applicable`
- `artifacts.stage1_readiness`, `stage3_5_model_integrity` are `pass`
- `attributes.plan_structured`, `plan_executable`, `backlog_committed` are `true`
- `locks.backlog_lock.status = "released"`; `locks.roadmap_lock.status = "released"` OR `"not_checked"`

If `deferred_execution_blockers` is non-empty:
```yaml
# state.json update (STEP 6 — blocked path):
status: Blocked
publish_eligible: false
```
HALT per `shared_standards.md §5` — do not proceed to STEP 7.

If all conditions above pass:
```yaml
# state.json update (STEP 6 — gate passed):
status: Validated
publish_eligible: true
last_transition_utc: <ISO-8601 UTC now>
```

If any other condition fails: `publish_eligible = false`; record the specific failing condition in `release_plan.md`; do not advance `status` past its current value; halt per `shared_standards.md §5`.

**This is the only step that may set the cycle-level `state.json.status = Validated`.** No later step re-derives this gate from scratch — STEP 8.5's Pre-Seal Revalidation only re-confirms nothing has regressed since this evaluation.

---

## STEP 7 — Cycle Summary

Write: `cycle_summary.md`

### Pre-sprint Planning Required Decisions (Conditional — include when applicable)

Before writing `cycle_summary.md`, review all risks in `release_plan.md §Execution Plan` (STEP 3 output). For any risk classified as **High priority** with a disposition of "must resolve before sprint planning seal" (or equivalent — the risk explicitly blocks sprint planning):

Include a `## Pre-sprint Planning Required Decisions` section in `cycle_summary.md` with a checklist entry for each such risk. Format:

```markdown
## Pre-sprint Planning Required Decisions

The following High-priority decisions must be resolved before sprint planning seals (i.e., before `sprint_sealed = true`). Sprint Planning Engine STEP -1 must consume this checklist.

- [ ] [RISK-xx] <Risk title> — <Required decision / resolution path> — Owner: <role>
```

If no High-priority risks have a "must resolve before sprint planning seal" disposition: omit this section (do not write an empty section).

This checklist is designed to be consumed by the Sprint Planning Engine at its preflight step — making explicit what must be decided before the sprint plan can be sealed.

**Intermediate global state sync (required before writing cycle_summary.md):**

> **Resume check (unrelated to the former RESUME PRECHECK mutation-detection block, removed ST-22/v8.3):** If the session was resumed via context compaction and STEP 7 has completed without the intermediate sync being performed, execute the intermediate sync immediately before proceeding to STEP 8. Do not proceed to STEP 8 with stale `.claude_current_state.json` state from the prior cycle.

Before writing `cycle_summary.md`, update `.claude_current_state.json` to reflect the current in-progress state. This is a pre-publish sync — it does not mark the cycle Published. Its purpose is to ensure the global state pointer reflects the active cycle if the session is interrupted before STEP 9.

```yaml
# .claude_current_state.json intermediate sync (STEP 7 — pre-publish only):
active_cycle: <cycle_id>
status: <current macro-state>       # e.g. Validated — NOT Published
backlog_slice_path: claude/cycles/<cycle_id>/stage4_backlog_slice.md
execution_state_path: claude/cycles/<cycle_id>/execution_state.json   # BLG-GOV-395, v2.70 — written with active_cycle; the file itself is created at Sprint Execution. Left stale, tests/test_state_execution_path_consistency.py fails the release-plan PR
design_gate_required: true|false          # LP-01 fix, v2.41 — carried from state.json attributes.design_gate_required (set at STEP 4.1); written here, atomically with active_cycle, not at STEP 4.1
design_gate_status: "not_started"|"not_required"   # LP-01 fix, v2.41 — "not_started" if design_gate_required=true and not yet run, else "not_required"
sprint_sealed: false          # ST-23 fix, v2.49, BLG-GOV-288 — reset here, atomically with active_cycle switching to the new cycle_id, same pattern as design_gate_status above. sprint_sealed is owned and set true only by sprint_planning_prompt.md's own seal for THIS cycle — nothing else may ever write true here. Without this reset, the field carries a stale true from the prior cycle's seal into the new cycle's pre-planning window. History: changelog v2.49.
last_sync_utc: <ISO-8601 UTC now>
```

STEP 8.5 (Pre-Seal Revalidation & Publish Sealing) is the step that seals the cycle and sets the cycle-level `state.json.status = Published`. STEP 9 (Global State Synchronization) is the terminal sync for the distinct root-level `.claude_current_state.json` file and sets `status = Release_Planning_Complete` there (see STEP 9's own note). Do not set `Validated`, `Published`, or `Release_Planning_Complete` at this intermediate sync.

**`cycle_summary.md` header must include `design_gate_required` status line (AC-05):** When writing `cycle_summary.md`, include the following line in its header metadata block:

```
Design Gate Required: true | false | not_required
```

Source: `attributes.design_gate_required` from `state.json` (set in STEP 4.1). Use `not_required` if the field is absent (prior-cycle artefact without STEP 4.1 classification).

---

## STEP 8 — Lessons Learnt

Write: `lessons_learnt.md`

The lessons learnt file must end with an `// ARTEFACT_STATUS` JSON terminal block. Schema: per `claude/system/roadmap_prompt.md` §11 — use `"phase": "Release"`.

---

## STEP 8.5 — Pre-Seal Revalidation & Publish Sealing (Hard Gate — Terminal Precondition)

Purpose: Perform the actual sealing that STEP 9's terminal sync presumes has already happened. **This is the only step that may set the cycle-level `state.json.status = Published`.** Mechanics: `claude/system/shared/publish_gate.md` §"Pre-Seal Revalidation" and §"Publish Sealing Checklist".

### 8.5.1 Pre-Seal Revalidation

Re-run the STEP 6 Publish Gate condition list against the current state. If any condition that passed at STEP 6 no longer holds (e.g. a new escalation was raised while STEP 7/8 ran): invalidate the gate, set `publish_eligible = false`, and resume from STEP 6. HALT — sealing may not proceed on a stale gate evaluation.

**Final Publish Preconditions (Hard Gate):**
- `locks.backlog_lock.status` must be `"released"`
- `locks.roadmap_lock.status` must be `"released"` OR `"not_checked"`
- `locks.*.owned` must be `false`
- `locks.*.txn_state` must be `"committed"` OR `"none"`

If any lock remains acquired, prepared, or blocked: HALT.

### 8.5.2 Publish Sealing Checklist (execute in order)

1. **Verify artefacts** — `release_plan.md`, `stage4_backlog_slice.md`, `cycle_summary.md`, `lessons_learnt.md` must all exist (the latter two are this engine's own additions beyond `publish_gate.md`'s generic artefact pair, since sealing may not happen before STEP 7/8 produce them). If any missing: HALT; status remains `Validated`.
2. **Seal assumptions** — write `assumptions.timebox` and `assumptions.capacity` into `state.sealed.sealed_assumptions`. These become immutable.
3. **Record snapshot hash** — run `git rev-parse HEAD` and write the result into `state.sealed.state_snapshot_hash` (a lightweight tamper indicator, not the primary drift-detection method — see §11 Sealing Mechanism; `git diff main` remains authoritative for Published-cycle drift detection).
4. **Finalize seal** — set `state.sealed.sealed_utc = <ISO-8601 UTC now>`, `drift_detected = false`, `drift_notes = []`.
5. **Final transition** — forbidden before step 4 completes:
```yaml
# state.json update (STEP 8.5 — final transition):
status: Published
publish_eligible: true
last_transition_utc: <ISO-8601 UTC now>
```

If sealing fails at any point: HALT; `status` remains `Validated`.

---

## STEP 9 — Global State Synchronization (Hard Requirement — Terminal)

Purpose: Final update of the root-level state pointer to reflect that this cycle's release plan is published and sealed. This is the only step that sets `status = Release_Planning_Complete` in `.claude_current_state.json`. STEP 7's intermediate sync and STEP 8.5's sealing (cycle-level `state.json.status = Published`) must both have run first.

Note: "Published" is the release plan's own cycle-level `state.json.status` value (see §6B.6 Publish Gate) — it is distinct from the root-level `.claude_current_state.json.status` field written here, which must use the canonical `lifecycle_schema.json` state-enum value `Release_Planning_Complete`, not `Published` or `Validated`. Per `shared_standards.md` §10.6, `lifecycle_schema.json` prevails on any conflict between the two vocabularies.

**`next_release` ownership (OA-1, post-ship closure `2026-07-24__release-v7.8`):** This step is the sole authoritative writer of `.claude_current_state.json.next_release`. It was found 4 releases stale (stamped from a prior cycle) at the start of the v7.8 Release Planning session because no engine explicitly owned the field's upkeep — `roadmap_prompt.md` STEP 8 only ever writes it advisorily (best-effort pre-fill, skipped entirely on a no-change rebalance with no determinable next release label), and nothing else in the observed chain (`plan release`, post-ship closure) wrote it at all. STEP 9 below now writes it unconditionally, from this invocation's own `--version` argument, every time Release Planning seals — this is the authoritative source, not `roadmap_prompt.md`'s advisory pre-fill, which remains useful only as an early best-guess signal before this step next runs.

Execution Rules:
1. Verify STEP 7 intermediate sync has completed (backlog_slice_path and active_cycle are already set) and STEP 8.5 sealing has completed (cycle-level `state.json.status = Published`).
2. If `.claude_current_state.json` does not exist, create it using the standard schema.
3. Terminal state update:

```yaml
# .claude_current_state.json terminal update (STEP 9 — sets Release_Planning_Complete):
active_cycle: <cycle_id>            # confirm — already set at STEP 7
status: Release_Planning_Complete
backlog_slice_path: claude/cycles/<cycle_id>/stage4_backlog_slice.md   # confirm
next_release: <--version argument, e.g. v7.8>   # authoritative write — this step owns this field (OA-1)
last_sync_utc: <ISO-8601 UTC now>
```

---

## STEP 10 — Stage, Commit & Push (Delegated Publication)
Purpose: Publish the sealed cycle and updated state to the remote repository.

### 10.1 Issue Import Generation (`--issues import` or `gh` fallback)
If `--issues import` was specified, or `gh` is unavailable and fallback applies:
- Write `claude/cycles/<cycle_id>/issue_import.md` per the format specified in §10.1 of this document.
- Update state.json: artifacts.issue_import = present.

### 10.2 GitHub Issue Automation (`--issues gh`)
If `--issues gh` was specified and `gh` CLI is available:

**Source:** Consume `claude/cycles/<cycle_id>/stage4_issue_manifest.json` (produced at STEP 4). Do not parse `stage4_backlog_slice.md` directly — the manifest is the authoritative structured source for issue creation (IMP-24).

**Idempotency check (IMP-35 gap 4):** Before creating any issue, check whether a GitHub issue already exists for this ST item in this cycle by searching for the label `cycle:<cycle_id>` combined with the ST-id in the title. Use:
```bash
gh issue list --search "[ST-xx] label:cycle:<cycle_id>" --json number,title,state
```
- If a matching issue exists: update labels/body if changed; do not create a duplicate.
- If no matching issue exists: create.

**Creation procedure:** For each entry in `stage4_issue_manifest.json`:
1. Write the issue body to a temporary file: `.gh_issue_body.tmp` (use `gh_issue_template.md` populated with manifest fields).
2. Execute: `gh issue create --title "[ST-xx] <title>" --body-file .gh_issue_body.tmp --label "sprint" --label "EPIC-xx" --label "cycle:<cycle_id>"`
3. Delete the temporary file.

Note: Temporary file avoids shell errors from backticks or special characters in markdown bodies.

### 10.3 Commit
Execution Commands:
1. `git add .claude_current_state.json`
2. `git add claude/cycles/<cycle_id>/*`
3. `git add claude/backlog/backlog.md`
4. `git add docs/product/scope/scope--{cycle_id}-{slug}.md`
5. `git add docs/product/decisions/decisions--{cycle_id}.md`
6. `git commit -m "[GOVERNANCE] Published Release Plan <cycle_id>"` (only valid if STEP 8.5 has set cycle-level `state.json.status = Published` — if sealing did not complete, use `"[GOVERNANCE] Release plan validated (not yet sealed): <cycle_id>"` instead and do not claim Published in the message)
7. `git push origin <current-branch>`

---

# Publish Gate, Sealing, and Completion (Reference)

Full mechanics: `claude/system/shared/publish_gate.md`. The engine-specific Publish Gate conditions are evaluated at **STEP 6** (→ `status = Validated`); sealing to `Published` is performed at **STEP 8.5**. This section states only the engine-specific Completion Condition, additional to `publish_gate.md`'s own shared Completion Condition.

**Engine-specific additional Completion Condition** (all must be true, in addition to `publish_gate.md`'s shared conditions):
- `docs/product/scope/scope--{cycle_id}-{slug}.md` exists
- `docs/product/decisions/decisions--{cycle_id}.md` exists
- `locks.backlog_lock.status = "released"`
- `locks.roadmap_lock.status = "released"` OR `"not_checked"`

---

# Part B — Full Wording of Cited Rules

## 1.3a Gate-Detection Procedure

Before running the Perennial-Return Check (§1.4a) or any other step that reasons about "conditional or gate-blocked" candidate items, run the canonical scripted gate-detection procedure:

```
python3 scripts/scan_backlog_gate_conditions.py
```

This replaces ad hoc reading of each candidate's fields, which produced 3 self-caught scan misses across 3 consecutive Release Planning cycles (`v8.0`, `v8.1`, `v8.2` — see `BLG-GOV-286`) plus a 4th failure mode self-caught while building this fix (`v8.4`): a missing `---` separator between two adjacent backlog entries let one item's body text bleed into the next item's field scan.

**What the script does (see the script's own docstring for full detail):**
1. Splits `claude/backlog/backlog.md` into item blocks using the next `### BLG-` (or `### TEST-GAP-`) heading as the boundary — **never** the `---` separator, which is not 100% consistently present (structurally eliminates the missing-separator failure mode rather than merely detecting it).
2. For each item, checks for a gate condition across every observed field-name variant, in order: `**Gate criteria:**`, `**Gate:**`, `**Gate date:**`.
3. If none of those fields are present, checks whether `**Provisional-Target:**` contains gate-like free text (e.g. "gated", "no earlier than", "conditional", "pending") with no formal Gate field backing it — this is flagged as a **data-quality warning**, not treated as gated, since the canonical fix is adding a proper Gate field to that item (the `BLG-OPS-48` pattern that caused 2 of the 3 original misses).

**Use the script's output** — the gated-item list and any data-quality warnings — as the input to §1.4a's "check each conditional or gate-blocked candidate item" step, rather than re-deriving the list by eye. Record the gated-item count and any data-quality warnings found in `run_manifest.md`.

**Already-resolved banner must also be read before the ready pool is fixed (Release Planning lessons_learnt.md Friction Item 1, v9.7 — widens BLG-GOV-345/ST-27's date-lapsed fix, which covered only the gate-language half of this problem).** The script also reports an "already-resolved — verify before seating" list: items whose body contains a `**Resolution (...):**` or `**Resolved (...):**` block anywhere, independent of gated/ungated status. This convention is distinct from — and not caught by — a `✅ COMPLETE` banner check alone: `BLG-FE-189` slipped through v9.7's own selection this way (fixed and Playwright-covered same-session, no `✅ COMPLETE` banner). Before finalising the scope candidate list: read this list in full and confirm each item is genuinely already resolved (do not seat it as fresh scope) — if the resolution note is stale or incomplete, treat the item as a normal candidate instead.

**Date-lapsed gates must be read before the ready pool is fixed (ST-27, EPIC-07, v9.6, BLG-GOV-345).** The script also reports a separate "date-lapsed — verify" list: gated items whose `gate_condition` text contains an embedded date that has already passed as of the scan's as-of date. A lapsed date is **not** a clearance — the script cannot itself verify whether the underlying condition is actually met, only that the date text is stale. Before finalising the scope candidate list: read this list in full, and for each item either (a) verify the condition is now genuinely met and clear the gate (remove the `Gate` field, add a dated note explaining the clearance), or (b) re-gate it with a new, concrete dated condition — never leave a lapsed-date item's stale gate text as-is once it has been read. Record which disposition was applied to each date-lapsed item in `run_manifest.md`, alongside the existing gated-item count. This closes the gap found at `2026-09-19__scheduled` (Friction Item 1) where `BLG-FEAT-59`/`60`/`63`/`BLG-FE-84`/`BLG-GOV-90`/`BLG-GOV-188` sat excluded from the ready pool across `v9.3`–`v9.5` purely because their gate text's date had passed, with nothing prompting a re-check.

**Backlog lock before the first gate edit (v9.11 Release Planning Friction Item 2; Head of Specs Team ruling, agent-mediated per `execution_prompt.md` §5.3, user-directed, 2026-10-15).** Before the first in-place edit to `backlog.md` under this section, acquire `claude/backlog/.lock` using STEP 3.9's acquisition procedure: the same lock contents and `state.json` update, and the same halt if another cycle holds the lock. STEP 3.9 then finds the lock owned by this cycle and re-enters it, and STEP 4's postcondition releases it as usual. A run that makes no gate edit acquires the lock at STEP 3.9 as before. Moving the edits to STEP 4 was rejected: the edits must land before the ready pool is fixed, for the same reason `ESC-CLOSE-20261007-01` rejected deferring them to `groom backlog`.

**Bounds on the date-lapsed gate edit (ESC-CLOSE-20261007-01, Head of Specs Team ruling, agent-mediated per `execution_prompt.md` §5.3, user-directed, 2026-10-07).** The clear or re-gate edit above is authorised by §7's gate-field carve-out, within these limits:
1. **Scope.** Only items on this run's scripted "date-lapsed — verify" list that were actually read this run.
2. **Fields.** Only the `**Gate criteria:**` field, plus one dated note directly beneath it. Do not edit Priority, Status, Owner, Effort, Provisional-Target, Type, Source, Problem, Scope or Acceptance Criteria. Do not move the item between sections. **Exception (ST-18, BLG-GOV-419, v9.17):** a clearing edit (option a, or a gating-item-shipped clearance) also sets a gate-worded `Provisional-Target` to `TBD`, so later scans do not list the item as a data-quality warning. Gate-worded means the script would flag it once the gate field is gone (e.g. `~v4.9 (date-gated)`). The dated note records the old value. A plain target such as `v9.18` stays; a re-gate never touches the field.
3. **Clearing (option a).** The dated note must cite the evidence that the condition is met: a shipped story, a live query result or a review artefact. A lapsed date alone is not evidence.
4. **Re-gating (option b).** Restate the *same* underlying condition with a correct, concrete clearance date or threshold. The usual case is a false-positive lapse, where the embedded date is a counting start date rather than a clearance date (`BLG-FEAT-62`, `BLG-OPS-53` at v9.10). Re-gating must not loosen, tighten or replace the condition. That would be a prioritisation decision, which belongs to Roadmap Rebalance and the Product Owner. If the condition itself looks wrong, leave the gate text unchanged, record the item in `run_manifest.md`, and file a backlog item instead.
5. **Acceptance criteria that name a cleared gate.** If any AC names the gate's date or gating item, do not edit the AC. List the affected ACs in the dated clearance note, and restate them in the release slice, marked *(restated)*, when the item is seated. This is the existing slice-restatement practice. **Gates removed outside Release Planning (v9.11 closure action #8(b), applied v9.12 post-ship closure):** the same rule applies when a gate was cleared or removed since the last Release Planning run by a Product Owner decision taken elsewhere (for example a roadmap decision log entry, a closure follow-up or an escalation ruling). The AC is not edited. When the item is seated, cite that decision and restate the affected ACs in the release slice, marked *(restated)*.
6. **Disclosure.** List every edit in `run_manifest.md`: item ID, disposition, and the evidence or new condition, and any `Provisional-Target` set to `TBD` (old value). Also list it in the release plan's Product Owner sign-off summary. A gate edit is informational, not a separate sign-off item.

**Gating-item-shipped gates must also be read before the ready pool is fixed (ST-40, EPIC-06, v9.12, BLG-GOV-386).** The script also reports a "gating item shipped — verify" list: gated items whose `gate_condition` names one or more `BLG-*` IDs or feature IDs (`PT/SI/PO-xx`), each `BLG-*` ID archived (absent from the active `backlog.md`) or bannered `✅ COMPLETE`, each feature ID `✅ Shipped` in a roadmap table row (ST-37). A gate whose condition is "`BLG-X` shipped" otherwise stays gated forever after `BLG-X` ships. At v9.11 a manual check found 26 such items, including `BLG-OPS-179` (genuinely ready) and `BLG-FE-195` (already delivered). As with the date-lapsed list, being listed is **not** a clearance: many such gates also name a soak period, a trade count or a non-BLG condition. Read this list in the same pass as the date-lapsed list, before finalising the scope candidate list. For each item, either (a) confirm the whole condition is met and treat the item as ungated for this run's ready pool, citing the shipped item; or (b) record which remaining part of the condition is unmet, and keep the item gated. Record each item's disposition in `run_manifest.md` alongside the date-lapsed dispositions.

**Clearing a gating-item-shipped gate in place (ST-45, BLG-GOV-398, v9.14; `ESC-EXEC-20261102-01`, Head of Specs Team choice (a), 2026-11-02).** When disposition (a) applies, clear the gate in the same pass: remove the `**Gate criteria:**` field (or the `**Gate:**`/`**Gate date:**` variant the script read) and add one dated note beneath where it stood, naming each shipped item and its evidence (the archive entry, the `✅ COMPLETE` banner, the release that shipped it, or the feature's roadmap row). Without this edit the stale gate text stays and every later scan lists the item again. The date-lapsed bounds above apply, with these readings: bound 1 scope is items on this run's "gating item shipped — verify" list that were read this run; bound 3 evidence is the cited shipped item, and clearing needs the *whole* condition met, so a gate that also names a soak period, a trade count or a condition other than shipped items or features is not cleared; bounds 2, 5 and 6 apply unchanged, and the backlog lock above is acquired before the first edit. Option (b) items (part of the condition unmet) are not edited: re-gating is not available on this list, so the gate text stays and the item is re-listed until its remaining condition is met. Record each clearance in `run_manifest.md` with the cited shipped items, and list it in the release plan's Product Owner sign-off summary, as for date-lapsed edits. An item on both lists takes the date-lapsed disposition and is cleared once.

`BLG-GOV-373`'s known-false-positive allow-list for the script stays a complementary, optional fix. It is not a precondition for these edits.

**Not a hard gate:** the script always exits 0 — it is a scan/report tool, not a CI gate. A data-quality warning does not block release planning; it is a flag for a future `groom backlog` pass to correct the source item's fields.

**A data-quality warning is not itself exclusionary (LL-v9.5-Release-01, `2026-09-15__release-v9.5` closure).** Do not treat the full list of data-quality-warned items as a single disposition ("all not-ready"). Each flagged item's own body text and `Type` field must still be read individually before deciding ready/not-ready — a warning only means the item's `Provisional-Target` free text resembles gate language with no formal `Gate` field backing it; it does not mean the item is actually gated. In particular, items describing pre-work meant to happen *ahead of* a future gate (e.g. "pre-authoring before the PO-02 gate") are the functional opposite of items that state they may not enter sprint planning *until* a gate clears, even though both surface under the same scripted warning. Confirmed real: `BLG-SPEC-56`/`BLG-SPEC-57`/`BLG-QA-59` were excluded from the ready pool for two consecutive cycles (`v9.3`, `v9.4`) on this basis before being correctly re-included at `v9.5`.

---

## 1.4a.1 Sunset Criteria

The Perennial-Return Check above is advisory at every threshold: the PO may choose Option (a) "keep conditional" indefinitely, cycle after cycle, with no upper bound. This subsection adds a hard ceiling so a perennially-returning item cannot occupy conditional/gated status forever without ever forcing a real disposition.

1. **Sunset trigger:** When an item has received Option (a) "keep as conditional" **4 consecutive times** (i.e., the Perennial-Return Check has fired and the PO chose (a) on 4 consecutive cycles, counting from the cycle the check first fired — not from the item's original filing), the disposition escalates from advisory to **mandatory**.
2. **Mandatory choice at the sunset trigger:** The PO must choose Option (b) "Remove from horizon — park until gate permanently cleared" (a formal Kill-from-active-consideration, not silent continuation), **unless** the PO documents a *materially new* gate-clearance path that did not exist at any prior disposition. "Materially new" means: a concrete, named forthcoming event or change (not "more data will accrue naturally" restated) together with a specific date or trigger by which it is expected to resolve the gate.
3. **Recording:** Record the sunset-trigger disposition (forced (b), or the materially-new path accepted in lieu) in `run_manifest.md`, same as any Perennial-Return Check disposition.
4. **Rationale:** 4 was chosen as double the 2-cycle advisory trigger — giving the PO two additional full cycles of visibility past the first advisory flag before a forced disposition, while still guaranteeing the item cannot coast on option (a) indefinitely. This closes the gap where a P1-priority item can sit "conditional" at zero delivery cost release after release without ever crossing a threshold that forces a genuine kill-or-fix decision.

**Retroactive assessment (2026-08-03, ST-03, BLG-GOV-280):** Applied against `BLG-FEAT-73` and `BLG-FEAT-74`, the two items the Perennial-Return Check has actively flagged. Counting from the cycle the check first fired for each item:
- `BLG-FEAT-73` (SI-02 frontend build): flagged at `2026-07-30__release-v8.0` (1st) and `2026-08-03__release-v8.1` (2nd, current) — Option (a) both times. **2 of 4** consecutive (a) dispositions elapsed. Below the sunset trigger; no forced (b) required yet.
- `BLG-FEAT-74` (PO-05 Lightweight Replay Mode): same two flagged cycles, same count — **2 of 4** elapsed. Below the sunset trigger.
- Neither item is currently subject to a forced Option (b). Both remain correctly on Option (a) under existing PO dispositions. This assessment is a status check, not a new disposition — the PO's existing conditional-keep dispositions for both items stand unchanged. If either item receives a 3rd and 4th consecutive Option (a) at the next two rebalances with no materially new gate-clearance path, the sunset trigger becomes mandatory at that point.

---

## 1.4b Within-Sprint Date Gate Classification

Before finalising sprint capacity and scope classification, identify any candidate item where the gate condition's earliest clearing date falls **within the planned sprint execution window** (i.e., between sprint start and planned sprint close):

1. **Definition — within-sprint date gate:** A gate condition whose clearing date is a specific calendar date that falls on or after sprint start AND on or before the planned sprint close.
2. **Mandatory classification rule:** Any item with a within-sprint date gate **must** be classified as **conditional** in the release plan and sprint backlog. It may **not** be classified as firm capacity, regardless of how likely the gate is to clear.
3. **Promotion path:** The item may be promoted from conditional → firm only when the gate owner **explicitly confirms** the gate condition has been met (dated confirmation recorded in `run_manifest.md` or sprint planning artefact).
4. **Record:** For each within-sprint date gate item, record in the run manifest: item ID, gate condition, gate clearing date, and "classified: conditional."
5. **Deploy-derived gate dates (LL-v9.16-P3-04, applied v9.16 post-ship closure):** when the clearing date is counted from a deploy (for example "N nightly runs after X ships"), cite the merged PR that shipped the dependency and its merge date, checked with `gh pr view <n> --json mergedAt`. Do not take the date from an adjacent release's merge or ship date. At `2026-11-06__release-v9.16`, ST-13 and ST-14's gates were dated from a 2026-11-02 deploy, but DS-36 reached production on 2026-10-28 (PR #2075). ST-14 cleared a day early, and ST-13 measured a later week than planned.

**Rationale (why mandatory):** This rule was filed as advisory (LL-P3-03-v55, v5.5 post-ship) and elevated to mandatory after the pattern recurred across five consecutive releases: v5.4 ST-03, v5.5 ST-11–14, v5.6 ST-03, v5.7 ST-09/ST-12–14, v5.8 ST-01/ST-02 — all returned to backlog at sprint close because a within-sprint date gate was not met. Items classified as firm with a within-sprint date gate predictably return to backlog. This rule eliminates the source of that return pattern. Applied action-now: rebalance 2026-06-17__scheduled (LL-P3-03-v55/LL-P4-01-v55 overdue).

**Violation:** A firm-classified item returned to backlog at sprint close due to a within-sprint date gate is a P2 process deviation and must be filed as a BLG-GOV deviation record for the next delivery verification cycle. Recurrence across two sprints escalates to Head of Specs Team.

---

## 1.4c Canonical Over-Capacity Ready-Pool Selection Method

**When this applies:** The ungated/ready pool (per §1.3a's Gate-Detection Procedure output) totals more estimated days than the confirmed capacity band's upper bound for this cycle.

**Selection method (canonical):**
0. **Programme-phase hold (`ESC-CLOSE-20261106-02` ruling, option (b), Head of Specs Team with the Product Owner, agent-mediated per §5.3, user-directed, 2026-11-06):** before steps 1–4, read every `### Programme plan — <name> (DL-xxx)` subsection under `current_roadmap.md` §3 (carried forward by `roadmap_management_prompt.md` STEP 5.2). Hold out of the selectable pool every P2 or P3 item listed in a phase whose provisional release is later than this release. A held item is seated before its phase only with a dated Product Owner reason in `run_manifest.md`, as a §1.4c override. P1 items are not held, so the STEP 8.0 correctness fast-track still applies. Record the held items and their phases in `run_manifest.md`.
1. **P1-then-P2-first (LL-v9.5-Release-02, `2026-09-15__release-v9.5` closure):** Select all ready P1 items first (ascending backlog-ID order within P1), then all ready P2 items (ascending backlog-ID order within P2), before any P3 item.
1a. **Deferred lessons-learnt patch items (`ESC-CLOSE-20261103-02` ruling, option (a), Head of Specs Team with the Product Owner, agent-mediated per §5.3, user-directed, 2026-11-03):** after the P1 and P2 items, select every ready item that tracks a deferred lessons-learnt action and is targeted at this release, in ascending backlog-ID order, while capacity remains. An item qualifies only if its `**Source:**` names a Post-Ship Closure STEP 8 deferred action (an `LL-*` ID, filed under `post_ship_closure.md` STEP 8's `LL-v9.12-Release-01` rule) **and** its `**Provisional-Target:**` is this release. Record each in `run_manifest.md`. This tier is a narrow, explicit exception to the same-release `Provisional-Target` ruling below: those tags are set by Post-Ship Closure under a governed rule, not filed optimistically.
1b. **Current programme phase tier (`ESC-CLOSE-20261111-01` ruling, option (a), Head of Specs Team with the Product Owner, agent-mediated per §5.3, user-directed, 2026-11-11):** the counterpart of step 0's hold. After the step 1 and step 1a items, read the same `### Programme plan — <name> (DL-xxx)` subsections and select every ready P3 or P4 item listed in the phase whose provisional release is this release, in ascending backlog-ID order, while capacity remains. Items in an earlier, unfinished phase qualify too. Record each in `run_manifest.md` as a step 1b seat. The Product Owner may leave an item out with a dated reason in `run_manifest.md`, as a §1.4c override. Gated or not-ready items are not seated by this step.
1c. **Release-section commitments (ST-40, BLG-GOV-433; Head of Specs Team with the PMO Lead, agent-mediated per §5.3, user-directed, 2026-12-14, option (a)):** after steps 1–1b, select each ready item, of any priority, that the version-labelled Now-horizon release section for this release under `current_roadmap.md` §3 (written by a `run roadmap` STEP 8 decision; in practice `### v<release> — …`) lists as committed to the release, in ascending backlog-ID order, while capacity remains. Step 0's hold still applies, and gated or not-ready items are not seated. Record each in `run_manifest.md` as a step 1c seat; flag an item named only in the section's prose, which this step does not seat. The Product Owner may leave an item out with a dated reason in `run_manifest.md`, as a §1.4c override.
1d. **Closure-named items (LL-v9.20-Release-02; Head of Specs Team, user-directed, 2026-12-22, option (a)):** after steps 1–1c, select each ready item, of any priority, that the prior post-ship closure names for this release in a `closure_record.md` §6 row or a `lessons_learnt_closure.md` Carry-Forward row (a deadline of this version, or "next Release Planning run"), in ascending backlog-ID order, while capacity remains. Step 0's hold still applies, and gated or not-ready items are not seated. Record each in `run_manifest.md` as a step 1d seat, citing the row; the Product Owner may leave one out with a dated reason, as a §1.4c override.
2. **Category-balanced round-robin:** Among remaining ready items (after the P1, P2, step 1a, step 1b, step 1c and step 1d items are placed), round-robin across the backlog's type categories (Backend, QA, Ops/Security, Spec/Documentation, Governance/Process, Frontend/UX/Product, etc.) so no single category dominates the cycle's scope — one item per category per pass, cycling until capacity is filled or the pool is exhausted.
3. **Oldest-first within a category:** Within each category's round-robin turn, select the oldest-filed ready item first (by `Source`/filing date), not by backlog-ID numeric order — this surfaces the longest-waiting debt first.
4. **Stop at capacity:** Stop selecting once the cumulative estimated days reaches the top of the confirmed capacity band (per the standing "use full capacity" instruction) or the pool is exhausted, whichever comes first.

**Not-ready list re-read (LL-v9.20-Release-01):** re-read every item this run excludes as not ready against its current text. A reason copied from a prior `run_manifest.md` is reused only once confirmed.

**Record in `run_manifest.md`:** the ready-pool size (items/days), the capacity band used, and a one-line statement that this method was applied (e.g. "category-balanced, oldest-first, P2-first selection from a 74-item/~65.05-day ready pool"). This is the same statement pattern already used in `v8.5`–`v9.4`'s own release plans — this section makes that pattern a named, citable rule rather than an unstated convention.

**Append the ready-pool history row (BLG-GOV-374, v2.65).** In the same run, append one row for this release to `claude/roadmap/ready_pool_history.md`, in the format and with the column definitions set out in that file: pool, selected and leftover (items and days, as recorded on the `**Result:**` line), the capacity ceiling, the gap, Δ leftover, rolling Δ and runway. Append whether or not the ready pool exceeds the capacity band. Do not edit earlier rows. First check for an existing row for this release: if one is present (a resumed run), do not append. Confirm it matches this run's `**Result:**` line, and record any mismatch in `run_manifest.md` (AUD-2026-11-03-006). `roadmap_prompt.md` STEP 7.3 reads this file instead of searching release run manifests.

**Not a hard gate.** This method may be overridden by explicit Product Owner instruction for a specific cycle (e.g. a named anchor item pulled forward ahead of its round-robin turn per a Skill-Silo mandatory-pull-forward clause) — record any override and its rationale in `run_manifest.md`.

**Same-release `Provisional-Target` tags carry no selection weight (resolved 2026-09-23, `ESC-CLOSE-20260923-01`, Product Owner ruling).** *(Exceptions: step 1a's deferred lessons-learnt patch items, `ESC-CLOSE-20261103-02`, 2026-11-03; step 1c's release-section commitments, a governed `run roadmap` STEP 8 decision rather than a self-set tag, 2026-12-14; step 1d's closure-named items, a governed post-ship closure output, 2026-12-22.)* An item self-declaring `**Provisional-Target:** v<current release>` is not given a priority tier ahead of the category-balanced round-robin above, and its tag is not itself evidence the item should be seated. **Expectation, not a rule change:** an unselected `v<current>` tag is expected to be cleared or retargeted at the next post-ship `groom backlog` run (its Deferral Age Validation sub-step already flags any item whose target has passed) — Release Planning itself takes no action on these tags beyond leaving them for that check.

---

## 3 Skill-Silo rotation

**Skill-Silo mitigation — execution-heavy assignment rotation (advisory, added v2.46 — ST-07, BLG-GOV-246):** `roadmap_prompt.md` §7.1's Skill-Silo Alert fires when the rolling 3-cycle governance/debt story share exceeds 40%, and its "Mandatory pull-forward on sustained failure" clause forces at least 2 build-and-ship U-items after 3 consecutive readings that stay above 40% without improving, or above 60%. This guideline adds a lighter-weight, earlier-acting companion at the *scoping* stage rather than waiting for the 3-reading mandatory trigger: as a soft target, aim for **at least 1 in every 3 release cycles** to lead its `## Execution Plan` EPIC table with execution-heavy (build-and-ship U-shaped) scope by default, rather than governance/debt-heavy scope. This is a rotation heuristic, not a hard gate — it does not block STEP 3 from passing. **Trigger condition:** this guideline is explicitly tied to the same STEP 7.1 Skill-Silo Alert reading — when the most recent rebalance reported the alert as fired (>40%) or worsening, weight the next release's EPIC table selection toward execution-heavy scope as this cycle's "1 in 3" rotation slot, rather than treating rotation as an independent unscheduled preference. Owner: Director of HR (rotation-pattern fairness across the release cadence is an HR-domain concern, distinct from PMO Lead's capacity-sequencing ownership of the table itself).

---

## Change Log

See: [`claude/system/changelogs/release_planning_changelog.md`](changelogs/release_planning_changelog.md)
