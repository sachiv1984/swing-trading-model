**Owner:** Head of Specs Team
**Status:** Active
**Version:** 2.84
**Last Updated:** 2026-12-31 (user-directed role changes: Frontend Engineer replaces the Base44 role, QA Lead merged into QA & Testing Owner, Facilitator into PMO Lead); prior — 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 8 — §1.4c already-met check covers step 2 items; STEP 4 checks ACs against the sprint write scope); prior — 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — ST-101, ST-111, ST-113, ST-114: spec debt aging report, overdue set from shared_standards §4, ceremony reserve, arc velocity input); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Team Charter:** claude/charter/team_charter.md
**Appendix:** `claude/system/release_planning_prompt_appendix.md` — Part A: STEP 5 to 10 (mandatory). Part B: the full wording and rulings behind the rules cited as "Appendix B §…". Where Part B and this file differ, this file governs.

---

# Release Planning Engine — Governance Prompt

(Cycle-Based, Reusable, Escalation-Aware, State-Driven, Mutation-Safe, Concurrency-Safe, Terminal-Sealed, Assumption-Frozen)

## 1. Purpose
Translate an already-approved roadmap release (e.g., v1.7, v1.8) into an execution-ready plan:
- Sequencing, dependencies, acceptance gates, verification approach
- A release backlog slice (without reprioritising the global backlog)
- Optional GitHub issue plan (or issue import text)

This routine is **NOT** a roadmap rebalance. It may **NOT** add/replace/defer/kill initiatives or alter strategy boundaries. Those remain reserved for the Roadmap Rebalance Engine.

---

## 2. Delegated Authority Model (User Delegation)
The user delegates operational decision-making to the defined role agents. During this routine:
- Each authority role may decide within its chartered domain.
- Domain blocks remain binding (Quality and Strategy blocks cannot be overridden by Product Owner).
- If an escalation requires information that is not present in-repo and cannot be inferred safely, the routine must record the escalation and halt.

The PMO Lead (running the routine) and the Challenger decide nothing outside the PMO Lead's process domain. They enforce process and demand clarity only.

---

## 3. Invocation Rule (Hard Gate)
This routine executes ONLY when the user issues the explicit command:

```
plan release --version "<vX.Y>" [--date "YYYY-MM-DD"] [--timebox "<text>"] [--capacity "<text>"] [--mode "<strict|standard>"] [--issues "<none|import|gh>"] [--auto-escalate "<true|false>"]
```

Rules:
- Invocation must start with `plan release` (case-insensitive allowed).
- `--version` is required and must match a planned release label in `claude/roadmap/current_roadmap.md` (e.g., `v1.7`).
- `--date` optional (defaults to today, YYYY-MM-DD).
- `--timebox` optional (e.g., "1 week", "2 weeks", "1 sprint").
- `--capacity` optional (e.g., "solo-dev evenings", "full-time", "part-time").
- `--mode` optional:
  - `strict`: halt on any missing prerequisite, unclear scope, or failed hard gate
  - `standard`: proceed with explicit assumptions and flags where allowed, but still halt on hard gates
- `--issues` optional:
  - `none`: do not generate issue artifacts
  - `import`: create `issue_import.md` in `claude/cycles/<cycle_id>/issue_import.md` — see §10.1
  - `gh`: attempt to create GitHub issues via `gh` CLI; if unavailable, fall back to `import`
- `--auto-escalate` optional:
  - `true` (default): system creates, routes, and attempts to resolve escalations using delegated authority
  - `false`: system records blockers only and halts without attempting resolution

If invocation is not exact, do not run. Treat as conversational.

Apply the Lifecycle Guard (valid from-states: `Closed`) per `claude/system/shared_standards.md §10` before executing any step.

---

## 4. Canonical Governance Sources (Non-Negotiable)

Canonical governance stack: per `claude/system/shared/governance_stack.md`. This routine may not override any entry in that stack.

---

## 5. Source-of-Truth Planning Inputs
Authoritative planning inputs:
- claude/roadmap/current_roadmap.md
- claude/backlog/backlog.md
- docs/specs/* (canonical specs as needed for readiness checks)
- docs/reference/openapi.yaml (supporting reference; align when needed)

---

## 6. Agent Integrity (Required Roles)
→ Apply `claude/system/shared/governance_preamble.md §Agent-Integrity`. Required roles:
- Product Owner
- Head of Specs Team
- PMO Lead
- Director of Quality
- Infrastructure & Operations Owner
- Strategy Rules & System Intent Owner
- FinOps & Resource Architect
- Challenger

---

## 7. Write Scope Restriction (Hard Gate)
→ Apply `claude/system/shared/governance_preamble.md §Write-Scope`. Phase-specific permitted paths:
- `claude/cycles/<cycle_id>/*`
- `claude/backlog/backlog.md` (release slice only; no global reprioritisation)
- `claude/backlog/backlog.md` — **§1.3a gate-field carve-out (ESC-CLOSE-20261007-01, Head of Specs Team ruling, 2026-10-07):** the `**Gate criteria:**` field of an existing item that appears on that run's scripted date-lapsed list and was read this run, or that appears on that run's scripted "gating item shipped — verify" list, was read this run, and has a whole gate condition met by cited shipped items (ST-45, BLG-GOV-398, `ESC-EXEC-20261102-01`, Head of Specs Team, 2026-11-02). The bounds are set in §1.3a. A clearance also sets a gate-worded `Provisional-Target` to `TBD` (§1.3a bound 2). No other field of an existing item may be edited.
- `claude/roadmap/current_roadmap.md` (ONLY to add execution notes/links under the existing release section; no scope change)
- `claude/roadmap/ready_pool_history.md` (§1.4c — append this release's row only; BLG-GOV-374, v2.65)
- `docs/product/scope/*` (scope document created at STEP 2)
- `docs/product/decisions/*` (decisions record created at STEP 3; also when required to resolve an escalation; must be lifecycle-compliant)
- `claude/scoring/*` (only if explicitly requested by Product Owner for sequencing support)

Must not modify: source code, `claude/strategy/strategy_rules.md`, `claude/roadmap/initiative_register.md`, `claude/roadmap/decision_log.md` (reserved for irreversible roadmap decisions in rebalance), any doc outside allowed scope.

---

## 8. Authoritative Source Model
The cycle folder:

`claude/cycles/<cycle_id>/`

is the authoritative historical planning record.

Shared files (backlog.md, roadmap.md) are operational mirrors only.

Post-publish modifications to shared files do NOT alter the sealed record.

Amendments require a new cycle.

---

## 9. Identifier Standards (Hard Requirement)
To enable deterministic cross-stage integrity checks, all stage artefacts MUST use stable IDs.

### 9.1 ID Formats
- Stage 2 scope items: `S2-01`, `S2-02`, ...
- Stage 3 epics: `EPIC-01`, `EPIC-02`, ...
- Stage 3 stories/tasks (optional but recommended): `ST-01`, `TASK-01`, ...
- Risks: `RISK-01`, `RISK-02`, ...
- Escalations: `ESC-YYYYMMDD-nn`

### 9.2 Mapping Rules
- Every Stage 2 scope item MUST have an `S2-xx` ID.
- Every Stage 3 epic MUST have an `EPIC-xx` ID and MUST declare:
  - `Maps to: S2-xx, S2-yy`
- Every risk MUST have an ID and MUST declare:
  - `Relates to: EPIC-xx` OR `Release-level`
- Stage 4 backlog slice MUST reference EPIC IDs exactly (no free-text epics).

If IDs are missing, treat as a **Process Integrity** failure:
- Record a ⛔ Blocker
- If `--auto-escalate=true`, invoke the Escalation Handling Subroutine
- Halt if not remediable in-place without changing scope

---

## 10. Cycle Folder + State (Required)
Define:
- date = `--date` or today (YYYY-MM-DD)
- release = `--version` (e.g., v1.7)
- cycle_id = `{date}__release-{release}` (example: `2026-03-02__release-v1.7`)

Create:
- `claude/cycles/<cycle_id>/`

State file (required):
- `claude/cycles/<cycle_id>/state.json`

The routine is **state-driven**:
- If `state.json` exists, resume from the recorded state.
- If the cycle folder exists but `state.json` is missing, rebuild state from artefacts present, write `state.json`, then continue.
- Steps MUST update `state.json` at completion.

---

## 10.1 Issue Import Format (`--issues import`)
When `--issues import` (or `gh` fallback) is specified, write:

`claude/cycles/<cycle_id>/issue_import.md`

Minimum required content per issue:

```markdown
## [EPIC-xx] <Epic Title>

**Labels:** epic, release-vX.Y
**Milestone:** vX.Y
**Assignee:** (unassigned)

<Epic description from stage3_execution_plan.md>

---

## [ST-xx] <Story Title>

**Labels:** story, release-vX.Y
**Milestone:** vX.Y
**Parent epic:** EPIC-xx
**Assignee:** (unassigned)

<Story description and acceptance criteria summary>
```

One entry per EPIC-xx and ST-xx in `stage4_backlog_slice.md`, in backlog order. This file is the authoritative import source if `gh` CLI is unavailable or falls back.

For EPIC descriptions, source from `stage4_backlog_slice.md` (the EPIC header and description there are the authoritative issue import source, as the backlog slice is the canonical scope record for Sprint Planning).

---

## 11. Sealing Mechanism

Per-artefact SHA-256 hash computation has been removed (ST-17, v2.4). Sealing uses `sealed: true` flag as the sole sealing mechanism. `state_snapshot_hash` is retained as a single lightweight tamper indicator — record the git commit SHA at publish time. Filesystem timestamps are forbidden.

`git diff main` is the authoritative drift detection method for Published cycles.

---

## 12. State Machine Model (Reduced Macro-States)
### 12.1 Canonical macro-states
- `Initialized` — run manifest + state created
- `Planning` — plan being constructed and internally executable
- `Committed` — backlog slice committed (release slice written)
- `Validated` — feasibility + integrity + decisions validated + publish gate eligible
- `Published` — sealed; cycle summary + lessons filed; publish gate passed
- `Blocked` — one or more Open escalations exist; publish gate cannot pass; strict locks block progress; or terminal publish guard halts further action

### 12.2 State semantics (no overlap)
- **Planning** means "Stage 3 exists and Stage 3.5 passed."
- **Committed** means "Stage 4 passed."
- **Validated** means "Stage 4.5 + Stage 5.5 + Stage 5.7 (if triggered) passed AND Publish Gate eligible."
- **Published** means "Sealed snapshot recorded AND cycle summary + lessons exist AND publish gate passed."

---

# Mandatory End-to-End Process (Single Run)

## 13. Gate Semantics (Definitions)
**Hard Gate:** Any FAIL halts immediately (no continuation).

**Conditional Gate:** FAIL may be remediated or escalated; the run halts only if the resulting escalation remains Open or blocks publishing/execution.

**Advisory Check:** WARN-only; never creates blockers; never escalates; never halts.

### 13.1 Global Rule — Blockers Must Route
If any step produces one or more ⛔ Blockers:
- If `--auto-escalate=true`: invoke the **ESCALATION HANDLING SUBROUTINE** immediately after that step.
- If `--auto-escalate=false`: record blockers in the step output and **HALT**.

### 13.2 Global Rule — State Must Be Updated
At the end of every step:
- Update `state.json` with:
  - macro status
  - artifact statuses
  - open escalations (IDs)
  - last transition timestamp (UTC)

If state cannot be updated: halt.

---

## STEP -1 — Preflight Gate (Hard Gate)
Purpose: fail fast on missing prerequisites.

**Dry-run detection (BLG-GOV-25 / ST-11):** If `--dry-run` is specified in the invocation, execute this step and scope extraction only (sub-checks -1.1 through -1.5), then output the dry-run report below and exit without making any file writes, git commits, or state updates.

**Dry-run report format:**
```
DRY-RUN: plan release --version <vX.Y>
Preflight: PASS / FAIL (list any missing files or role gaps)
Roadmap item: <item-id> — <item-name>
Artefacts that would be created:
  - claude/cycles/<cycle_id>/release_plan.md
  - claude/cycles/<cycle_id>/stage4_backlog_slice.md
  - claude/cycles/<cycle_id>/stage4_issue_manifest.json
  - claude/cycles/<cycle_id>/design_gate.md (if design required)
  - .claude_current_state.json (status → Release_Plan_Published)
Estimated scope: <N> EPICs, <M> stories (based on roadmap item backlog slice)
No files written — re-invoke without --dry-run to execute.
```

### -1.1 Common Preflight — Required Files Present
Apply `claude/system/shared/preflight_common.md` (sub-check 1 only) with:
- required_files:
  - claude/charter/team_charter.md
  - claude/charter/document_lifecycle_guide.md
  - claude/strategy/strategy_rules.md
  - claude/roadmap/current_roadmap.md
  - claude/backlog/backlog.md

**Issue creation prerequisite (IMP-48):** If `--issues gh` or `--issues import` is specified: verify `claude/system/gh_issue_template.md` exists. If missing: halt — "gh_issue_template.md not found — issue creation will fail."

### -1.2 Verify Release Exists on the Roadmap
Open `claude/roadmap/current_roadmap.md` and confirm the requested `--version` exists as a planned release section.
- If found: proceed. But if the prior closure's Carry-Forward asks for `run roadmap` first and no rebalance `run_manifest.md` postdates that closure's commit, first ask the Product Owner to confirm going ahead without it; record the answer in the run manifest (LL-v9.19-Release-01).
- If not found: check whether a documented STEP 8.1 Option(b) decision exists for the most recent rebalance. Read the most recent rebalance cycle's `run_manifest.md` (or `cycle_summary.md`) for a `PO decision (STEP 8.1): Option (b) — defer` record.
  - If Option(b) record found **and it is unconsumed**: proceed. A documented Option(b) decision from the prior rebalance is equivalent to a formal planned release section for this gate — for **one** release. Record in the run manifest: "§-1.2 cleared via STEP 8.1 Option(b) decision from [rebalance cycle]."
  - **One Option(b) record clears one release (ESC-CLOSE-20260928-02, Head of Specs Team ruling 2026-10-05):** the record is *unconsumed* only if the rebalance's `run_manifest.md` was created after the `release_plan.md` of the most recent release cycle whose `state.json.status` is `Published` (excluding this run's own cycle). Compare the two files' creation commits — `git log --diff-filter=A --format=%cI -- <file> | tail -1` — not their dates alone, so same-day sequences resolve unambiguously. If the record predates that release plan it was already consumed by that release: halt (per `shared_standards.md` halt format) and run `run roadmap --reason "scheduled"` first, which re-fires STEP 8.1 and records a fresh Option (a) or (b). A same-day rebalance immediately before `plan release` satisfies this at no extra cost.
  - If neither a planned release section nor an Option(b) record exists: halt — this routine cannot invent new releases. Either add the release to the roadmap via `run roadmap` (Option(a)) or record an Option(b) decision before invoking release planning.

### -1.3/-1.4 Common Preflight — Roles and Write Test
Apply `claude/system/shared/preflight_common.md` (sub-checks 2 and 3) with:
- required_roles: per Section 6 (Agent Integrity)
- write_test_path: claude/cycles/\<cycle_id\>/.write_test

### -1.5 Prior Cycle Lessons Learnt Closure Check (Advisory — not a hard gate)

Read `.claude_current_state.json` → `prior_cycle`. If `prior_cycle` is set, check:

1. Does `claude/cycles/<prior_cycle>/lessons_learnt_closure.md` exist?
2. If yes: extract all items marked `action: now` (or equivalent `action-now` marker).
3. For each action-now item: verify an entry exists in `claude/system/prompt_change_log.md` referencing that item (by description or IMP reference).

**If any action-now items have no corresponding `prompt_change_log.md` entry:**
- Warn: "⚠ Advisory: [N] action-now item(s) from prior cycle lessons learnt have no matching change log entry." List each missing item.
- Record as an outstanding action in the run manifest.
- **Do not halt.** This is advisory — the release may proceed.

If `prior_cycle` is absent or `lessons_learnt_closure.md` does not exist: skip silently (first cycle or prior cycle pre-dates this check).

### -1.6 Post-Ship Precondition Check (Hard Gate)

Read `.claude_current_state.json`:

- `post_ship_complete` must be `true`. If absent or `false`: halt — prior cycle Post-Ship Closure has not completed. The next release cycle may not open until the prior cycle is fully closed. Run `run post-ship` first.
- `next_cycle_unblocked` must be `true`. If absent or `false`: halt — the prior cycle's Delivery Verification did not set the cycle-unlock flag. This indicates an incomplete or bypassed verification. Resolve the prior cycle's verification state before opening a new release cycle.

This check adds a second layer of safety beyond the lifecycle status guard (`status = Closed`): it ensures that `status = Closed` was set via the legitimate post-ship path, not via a partial write or session crash.

**Exception:** If this is the very first cycle in this repository (no `prior_cycle` field in `.claude_current_state.json`), skip this check.

**SLA-breach carry-forward check (AUD-2026-09-14-001):** Read `.claude_current_state.json.open_escalations`. For each overdue entry (`disposition: Open`, `sla_due_utc` passed; `shared_standards.md` §4 Overdue escalations), halt — output per `shared_standards.md §5` (gate: `SLA_BREACH_CARRIED`), naming the escalation ID, `owning_authority`, and how many hours past due. A new release cycle may not open while a prior cycle's SLA-breached escalation remains unresolved, regardless of that escalation's `blocks_execution` value — `blocks_execution` governs whether the *originating* engine halts mid-sprint, not whether the breach may be carried silently across a cycle boundary. (Closes the gap found live at `2026-09-14`: `ESC-EXEC-20260910-01` breached SLA on 2026-09-13T10:45Z and remained open, unhalted, through both Delivery Verification and Post-Ship Closure of `2026-09-09__release-v9.3` — no engine's preflight checked this field until now.)

### -1.7 Prompt Change Log Integrity Check (Advisory — not a hard gate)

Per `shared_standards.md §11`, verify that each governed prompt's current version appears in `claude/system/prompt_change_log.md`:

- For each Class 6 prompt listed in `shared_standards.md §11`: read its `**Version:**` header field.
- Check that the change log contains at least one row with that prompt filename and version.

**If any prompt version is not recorded:**
- Warn: "⚠ Advisory: [prompt name] v[X.Y] has no change log entry." List each missing entry.
- Record as an outstanding action in the run manifest.
- **Do not halt.**

### -1.8 Amendment In Progress Guard (Hard Gate — IMP-11)

Read `.claude_current_state.json` → `status`.

If `status = Amendment_In_Progress`: halt immediately. Output halt report per `claude/system/shared_standards.md §5` (gate: `Amendment_In_Progress`). Resolution: (1) Seal the amendment — re-invoke `amend cycle` until `amendment_state.json.status = Sealed`; (2) or withdraw the amendment and restore the prior state; (3) then re-invoke `plan release --version "<vX.Y>"`. This guard is mode-independent. `--mode standard` does not relax it.

### -1.9 Stale Backlog Lock Preflight Check (Advisory — IMP-16)

Check whether `claude/backlog/.lock` exists before the routine begins. An existing lock from a prior cycle is a signal that a previous Release Planning or Amendment Cycle run did not release the lock cleanly.

**If `claude/backlog/.lock` exists and `owner_cycle_id` ≠ `<this cycle_id>`:**

1. Read the lock file — record `owner_cycle_id`, `acquired_utc`, `acquired_by`.
2. Determine staleness:
   - **Stale condition:** owning cycle is in `Closed` or `post_ship_complete = true` state in `.claude_current_state.json`, **or** `acquired_utc` is more than 72 hours prior to now with no recorded active session.
3. **If stale:**
   - Set `locks.backlog_lock.status = "stale_detected"` in this cycle's `state.json` (if it exists).
   - Surface to PMO Lead: "⚠ Stale backlog lock detected from cycle `<owner_cycle_id>` — acquired `<acquired_utc>`. Owning cycle appears closed. PMO Lead must confirm staleness evidence and manually remove `claude/backlog/.lock` before backlog write steps can proceed."
   - Record the stale detection in this cycle's escalation log (`escalations.md`) as a Lifecycle trigger (advisory — not a hard block at this stage, becomes a hard gate at STEP 4 Precondition).
   - Do not delete the lock automatically.
4. **If not stale (active owning cycle):**
   - Surface to PMO Lead: "⚠ Backlog lock held by active cycle `<owner_cycle_id>`. This cycle will block at STEP 4 unless the lock is released before then."
   - Do not halt here — STEP 4 Precondition will enforce the hard gate.

Reference: `claude/charter/team_charter.md` §6 Shared Write Concurrency Constraint.

---

## STEP 0 — Create Run Manifest + Initialize State (Hard Requirement; must be first write)

**Root `sprint_sealed` reset (ST-23, BLG-GOV-288, v8.5):** This step initialises the *cycle-level* `claude/cycles/<cycle_id>/state.json` only — it never touches the root `.claude_current_state.json` (confirmed: no root-file write exists anywhere in this section). The root pointer's `sprint_sealed` field is reset to `false` for the new cycle at STEP 7's intermediate sync instead, atomically with `active_cycle` switching over — the same single-write-site pattern already used for `design_gate_status` (see STEP 7 for the actual write and full rationale). Noted here because the originating backlog item (`BLG-GOV-288`) named this step; the technically correct write site, matching existing precedent, is STEP 7.

**Cleanup:** If `claude/cycles/<cycle_id>/.write_test` exists (left from STEP -1.4 on a previous interrupted run), delete it now before proceeding.

**Carry-Forward Advisory (ST-15 — per `shared_standards.md §16.8`):**
Before creating the run manifest, check the most recently completed cycle's `lessons_learnt_closure.md` for a `## Carry-Forward` section. "Most recently completed" = highest YYYY-MM-DD cycle ID with `post_ship_complete = true` in `.claude_current_state.json`. If the section is present and non-empty: surface each item as an advisory in session output; record in `run_manifest.md` as "Carry-forward items reviewed: N items from cycle `<cycle_id>`." If absent or zero rows: record "No carry-forward items from prior cycle `<cycle_id>`." Do not halt — advisory only.

**scored_initiatives.md Load (ST-14 — per `shared_standards.md §16.7`):**
Load `claude/scoring/scored_initiatives.md` if it exists. Extract `Effort Band` values for initiatives matching the current release scope items. Record in `run_manifest.md` as "scored_initiatives.md: N matching items with effort band / not present or no matching items." This is a read-only load — no write to `claude/scoring/*` at this step.

Create:
- `claude/cycles/<cycle_id>/run_manifest.md`

Class: Operational Record (Class 3)

Owner: Infrastructure & Operations Owner

Status: Filed

Header (required fields):
- Owner: Infrastructure & Operations Documentation Owner
- Status: Operational Record
- Deployment Version: N/A
- Report Date: <date>
- Environment: Governance
- Generated By: Claude Code (Release Planning Engine)
- Filed: <date filed>

Then create or update:
- `claude/cycles/<cycle_id>/state.json`

### state.json initialization

Initialize per `claude/system/schemas/release_state_schema.json`. Set the following fields from invocation parameters:
- `cycle_id`, `release`, `date`, `mode`, `issues_mode`, `auto_escalate`
- `status = "Initialized"`, `publish_eligible = false`, `last_transition_utc = <now UTC>`
- `assumptions.timebox`, `assumptions.capacity` from invocation (or empty)
- `locks.backlog_lock.marker = "RP:<release>:<cycle_id>"`
- `locks.roadmap_lock.marker = "RA:<release>:<cycle_id>"`
- `artifacts.run_manifest = "present"`
- All other fields at their schema defaults.

Reserved fields `design_gate_status` and `amended_backlog_slice_path` are initialized to schema defaults only — see `_notes` in the schema file.

If the run manifest cannot be written in a lifecycle-compliant way: halt immediately.

If `state.json` cannot be created/updated: halt immediately.

Update state:
- status = `Initialized`
- artifacts.run_manifest = `present`
- assumptions.timebox = value from invocation (or empty)
- assumptions.capacity = value from invocation (or empty)
- locks.backlog_lock.marker = `RP:<release>:<cycle_id>`
- locks.roadmap_lock.marker = `RA:<release>:<cycle_id>`

---

## RESUME RULE (State-Driven Execution)
If `state.json` exists:
- Continue from the first step whose artifact status is `not_started` or `fail` or `blocked`.
- Do not rerun steps marked `pass`.

If status is `Blocked`:
- Invoke Escalation Handling Subroutine first.
- If all required escalations are resolved/deferred/accepted-risk per rules, resume from the appropriate next step.

If `state.json` is missing but artifacts exist:
- Rebuild state from artifacts:
  - mark as `pass` any stage file present that satisfies the step's requirements
  - otherwise mark as `not_started`
- Write `state.json` and continue.

---

## Terminal State Guard — Published Is Immutable (Hard Gate)

**(Extracted from the former RESUME PRECHECK block, ST-22, BLG-GOV-124, EPIC-05, v8.3 — the mutation-detection/invalidation-map machinery that block also contained was removed; see `sprint_planning_notes.md`-equivalent rationale in `prompt_change_log.md`. This gate and the State File Immutability Rule below it are unaffected by that removal and continue to apply on every resume, per the RESUME RULE above.)**

If `state.json.status == "Published"`:
- Treat the cycle folder as **sealed**.
- Do NOT re-run any steps.
- Do NOT modify any stage artefacts in this cycle.
- Do NOT append to or modify `escalations.md`.
- Do NOT change assumptions (timebox/capacity).
- Do NOT acquire locks (backlog/roadmap) or perform lock/txn steps.

### State File Immutability Rule (Hard Gate)
If `status == Published`:
- `state.json` may not be modified.
- open_escalations must not change
- deferred_escalations must not change
- accepted_risk_escalations must not change
- deferred_execution_blockers must not change

Drift detection: use `git diff main` to verify no files in the cycle folder have been modified after the publish commit.

If drift found: HALT with instruction:
- "Published cycle has drift. Do not modify this cycle. Create a new amendment cycle and reference this published cycle_id."

If no drift found: HALT with message:
- "Cycle is Published and sealed. No further action permitted in this cycle."

---

### Shared Write Recovery (Hard Gate)

Apply `claude/system/shared/lock_recovery_procedure.md` for each resource that has a lock or acquired state:

**Backlog recovery:** `{resource: backlog, lock_file: claude/backlog/.lock, marker_value: RP:<release>:<cycle_id>, marker_key: release-plan-marker, txn_file: claude/cycles/<cycle_id>/backlog_txn.json, artifact_key: backlog_lock, resume_step: STEP 4}`

**Roadmap recovery:** `{resource: roadmap, lock_file: claude/roadmap/.lock, marker_value: RA:<release>:<cycle_id>, marker_key: roadmap-annotation-marker, txn_file: claude/cycles/<cycle_id>/roadmap_txn.json, artifact_key: roadmap_lock, resume_step: STEP 4.95/5}`

---

## Drift Detection
Trigger: only when `status == Published`.

Per-artefact hash comparison removed (ST-17, v2.4). Drift detection for Published cycles uses `git diff main` — any modified files in the cycle folder after the publish commit constitute drift.

If drift found:
- HALT with instruction: "Published cycle has drift. Create amendment cycle."

No repair allowed in published cycle.

---

## ESCALATION HANDLING SUBROUTINE — Callable (Delegated Authority)

Full procedure: `claude/system/shared/escalation_subroutine.md`.

**Trigger:** Any step produces ⛔ Blockers AND `--auto-escalate=true`, OR `status=Blocked`.

**Engine-specific additions (beyond shared subroutine):**
- ESC entries in `escalations.md` store decision/status only. Full risk context lives in `release_plan.md §Execution Plan` via the `escalation_ref` field on each RISK-ID row.
- When escalations.md is created: `artifacts.escalations = present`.
- Escalation Freeze Rule: If `status == Published`, `escalations.md` becomes read-only — any append → HALT.
- **Structural append-verification (BLG-GOV-168):** Apply the Structural Append-Verification Procedure per `shared_standards.md §7.1` at every append to `escalations.md` (count before/after, confirm exactly +1, confirm no prior entry text changed — halt on either failure).

---

# Steps

## STEP 1 — Release Readiness Validation

Write: `## Readiness` section in `release_plan.md` (create the file if this is the first step; append the section if resuming)

### 1.1 Backlog Age Advisory (Advisory — not a hard gate)

After writing the Readiness section, run `python3 scripts/report_spec_debt_aging.py` (BLG-GOV-403). It lists every open `BLG-SPEC-*` item by the number of release cycles it has waited without a story, and marks with ⚠ each ungated one at 2 or more. For spec or documentation debt under another prefix, count by hand.

- **⚠ rows:** warn "⚠ Advisory: [N] spec/documentation debt item(s) aged 2+ cycles without story assignment: [list items]." Offer each one to STEP 1.4c's selection as a story. For each one not selected, record a one-line reason.
- **Rows marked gated:** no action. Their age overstates the wait, because a gated item was not in the ready pool.
- **Record the ⚠ count in the run manifest**, as "Spec debt aged 2+ cycles: N", also when it is 0.
- **Do not halt.** This is advisory only.

The age is an estimate, kept as one: ready-pool membership is not recorded per item, so every release cycle dated on or after the filing date counts. A cycle that started on the filing date counts too, so an age can be one too high. An item with no filing date is listed without an age.

### 1.2 Provisional-Target Advisory (Advisory — not a hard gate)

After writing the Readiness section, scan backlog candidates for this release for the `**Provisional-Target:**` field (per `shared_standards.md §16.6`).

- Count items with `Provisional-Target: v<current_release>` (horizon-planned for this release).
- Count items with `Provisional-Target: TBD`, `Provisional-Target: Unscheduled`, or field absent.
- Emit advisory: "ℹ N item(s) carry `Provisional-Target: <current_release>` — horizon-planned for this release. M item(s) have no matching Provisional-Target signal."
- Record as an advisory note in the run manifest.
- **Do not halt.** Scope selection authority remains at STEP 2.

### 1.3 Design-Gate Language Scan (Advisory)

Scan scope candidates for design-gate language ("design decision required", "pending design", "requires UX decision"). Flag items as "Design dependency detected — surface at Pre-sprint Required Decisions checklist." Non-blocking.

### 1.3a Gate-Detection Procedure (Mandatory, Scripted)

Before the Perennial-Return Check (§1.4a), or any other step that reasons about conditional or gate-blocked items, run:

```
python3 scripts/scan_backlog_gate_conditions.py
```

Use its output instead of reading each item's fields by eye. It always exits 0: it is a report, not a gate. Record the gated-item count, any data-quality warnings and every disposition below in `run_manifest.md`.

**Read these lists in full before the ready pool is fixed:**

| Script list | What to do with each item |
|-------------|---------------------------|
| already-resolved — verify before seating | Confirm it is genuinely resolved, and do not seat it. If the note is stale or incomplete, treat it as a normal candidate. |
| date-lapsed — verify | A lapsed date is **not** a clearance. Either (a) verify the condition is now met and clear the gate, or (b) re-gate it with a new, concrete dated condition. Never leave the stale text once read. |
| gating item shipped — verify | Being listed is **not** a clearance: many gates also name a soak period, a trade count or another condition. Either (a) confirm the **whole** condition is met, cite the shipped item and clear the gate, or (b) record the unmet part and leave the gate text unedited. |
| data-quality warnings | Not exclusionary. Read each item's body and `Type`, then decide ready or not ready for that item. Pre-work meant to happen *ahead of* a gate is ready. |

**Backlog lock:** before the first edit to `backlog.md` under this section, acquire `claude/backlog/.lock` by STEP 3.9's procedure. STEP 3.9 then re-enters it and STEP 4's postcondition releases it.

**Bounds on a gate edit** (authorised by §7's carve-out; an item on both lists takes the date-lapsed disposition):
1. **Scope:** only items on this run's date-lapsed or gating-item-shipped list that were read this run.
2. **Fields:** only the gate field, plus one dated note directly beneath it. Do not move the item or edit any other field. One exception: a clearing edit also sets a gate-worded `Provisional-Target` (one the script would flag once the gate field is gone) to `TBD`, and the note records the old value. A plain target such as `v9.18` stays.
3. **Clearing:** remove the gate field. The note cites the evidence: a shipped story or item, a live query result or a review artefact. A lapsed date alone is not evidence.
4. **Re-gating (date-lapsed list only):** restate the *same* condition with a correct date or threshold. Never loosen, tighten or replace it. If the condition itself looks wrong, leave it, record it and file a backlog item.
5. **ACs that name a cleared gate:** do not edit them. List them in the note, and restate them in the release slice, marked *(restated)*, when the item is seated. Do the same for a gate removed since the last run by a Product Owner decision, citing that decision.
6. **Disclosure:** list every edit in `run_manifest.md` (item, disposition, evidence or new condition, any old target) and in the release plan's Product Owner sign-off summary. It is informational, not a separate sign-off item.

**Read Appendix B §1.3a before the first gate edit of a run,** and whenever a list item does not fit the table: it has the full bounds, the rulings and worked examples.

**Explicitly ungated and known non-gate dates (ST-89, BLG-GOV-396).** Read both of these scan sections in the same pass:
- **"explicitly ungated":** items whose gate field reads `None` or `N/A`. They are not gated, so count them in the ready pool like any other item. Record the count in `run_manifest.md`.
- **"known non-gate date(s)"** (`BLG-GOV-373`'s allow-list, in `scripts/scan_backlog_gate_conditions.py`): review each entry flagged `REVIEW DUE`, or `not in the item's current gate`. Either keep it with a new review date or raise its removal. This engine cannot write `scripts/`, so file either outcome as a backlog item (STEP 4) and record it in `run_manifest.md`; write "none due" if no entry is flagged.

### 1.4a Perennial-Return Check (Advisory — triggers PO active disposition)

Before finalising the scope candidate list, check each conditional or gate-blocked candidate item (per §1.3a's scripted scan output):

1. Does this item appear in the prior cycle's `stage4_backlog_slice.md` with status `returned_to_backlog`, `deferred`, or equivalent? If yes, increment a consecutive-return counter.
2. If returned in **2 or more consecutive prior cycles** (including the current cycle): surface to Product Owner as "⚠ Perennial-Return Item — returned N consecutive cycles."
3. PO must make an **explicit active disposition**:
   - (a) Keep as conditional — provide updated gate evidence or a revised gate date that differs from prior cycles
   - (b) Remove from horizon — park in backlog until gate permanently cleared
   - (c) Resolve directly this cycle — promote to firm scope and complete it now, for low-effort items where the cheapest fix is closure rather than further deferral or parking
4. Silent re-entry (no active PO disposition when N ≥ 2) is **not permitted**. Record PO decision in `run_manifest.md`.

This check is advisory-only — it does not halt execution. It prevents backlog churn on items that recurrently fail to execute due to unchanged gate conditions.

### 1.4a.1 Sunset Criteria (Mandatory — supersedes indefinite Option (a) re-parking)

1. **Trigger:** an item has received Option (a) "keep as conditional" **4 consecutive times**, counted from the cycle the check first fired.
2. **Mandatory choice:** the PO must then choose Option (b) "Remove from horizon", **unless** they document a *materially new* gate-clearance path: a concrete, named event or change, with a date or trigger, that did not exist at any prior disposition. "More data will accrue" is not one.
3. **Record** the disposition in `run_manifest.md`.

Rationale and the first assessment: Appendix B §1.4a.1.

---

### 1.4b Within-Sprint Date Gate Classification (Mandatory)

A **within-sprint date gate** is a gate whose clearing date falls on or after sprint start and on or before the planned sprint close.

1. **Classify** any item with one as **conditional** in the release plan and sprint backlog, never as firm capacity, however likely the gate is to clear.
2. **Promote** it to firm only when the gate owner **explicitly confirms** the condition is met, with a dated confirmation in `run_manifest.md` or the sprint planning artefact.
3. **Record** in the run manifest: item ID, gate condition, clearing date, "classified: conditional".
4. **Deploy-derived dates:** when the date is counted from a deploy, cite the merged PR that shipped the dependency and its merge date (`gh pr view <n> --json mergedAt`), never an adjacent release's date.

**Violation:** a firm-classified item returned at sprint close because of such a gate is a P2 process deviation: file it as a BLG-GOV record for the next delivery verification. A repeat across two sprints escalates to the Head of Specs Team. Rationale: Appendix B §1.4b.

---

### 1.4c Canonical Over-Capacity Ready-Pool Selection Method (Mandatory when the ready pool exceeds the confirmed capacity band)

**When this applies:** the ready pool (ungated items per §1.3a) totals more estimated days than the upper bound of this cycle's confirmed capacity band.

**P3 split (ST-79, BLG-GOV-439).** Ready P3 items carry a `**P3-tier:**` field, set only by `groom backlog` (`backlog_management_prompt.md` STEP 3.6): `next` (P3-next, capped at 2 × the standing capacity band's upper bound, in days) or `parked` (P3-parked). A P3 with no field, and any P4, counts as parked.
- **Ready pool = ready P1 + ready P2 + P3-next**, plus any other item seated by steps 1a–1d. Report P3-parked separately, in items and days; never add it to the pool, the leftover or the gap.
- Steps 0–1d ignore the tier: a parked item that they name is seated as usual. Step 2 draws from P3-next only. If P3-next runs out before capacity is filled, continue step 2 from P3-parked and record it.
- If no P3 carries the field (no `groom backlog` has run since the split), count every ready P3 as before and record that the split was not yet in use.

**Selection method (canonical).** Within every step, select in ascending backlog-ID order while capacity remains, unless it says otherwise. Steps 1a–1d never seat a gated or not-ready item, and each seat is recorded in `run_manifest.md` with its step. The Product Owner may leave one of their items out with a dated reason there, as a §1.4c override.
0. **Programme-phase hold:** first read every `### Programme plan — <name> (DL-xxx)` subsection under `current_roadmap.md` §3. Hold out every P2 or P3 item listed in a phase whose provisional release is later than this one. A held item is seated early only with a dated Product Owner reason. P1 items are never held. The hold applies to every later step. Record the held items and phases.
1. **P1, then P2:** all ready P1 items, then all ready P2 items, before any P3.
1a. **Deferred lessons-learnt patches:** each ready item whose `**Source:**` names a Post-Ship Closure STEP 8 deferred action (an `LL-*` ID) **and** whose `**Provisional-Target:**` is this release.
1b. **Current programme phase:** each ready P3 or P4 item listed in the phase whose provisional release is this one, or in an earlier unfinished phase.
1c. **Release-section commitments:** each ready item, of any priority, that this release's version-labelled Now-horizon section (`current_roadmap.md` §3, `### v<release> — …`) lists as committed. An item named only in the section's prose is flagged, not seated.
1d. **Closure-named items:** each ready item, of any priority, that the prior closure names for this release in a `closure_record.md` §6 row or a `lessons_learnt_closure.md` Carry-Forward row (a deadline of this version, or "next Release Planning run"). Cite the row.
2. **Category-balanced round-robin:** among the remaining ready items, one item per type category (Backend, QA, Ops/Security, Spec/Documentation, Governance/Process, Frontend/UX/Product and so on) per pass.
3. **Oldest first within a category:** by `Source`/filing date, not by ID.
4. **Stop at capacity:** stop when the cumulative days reach the top of the confirmed band less the ceremony reserve (STEP 4.5), or the pool runs out. The reserve grows with the story count, so recompute it as stories are added.

**Already-met check (LL-v9.21-Release-01):** before seating an item under step 1c or 1d, read its whole entry for a ✅ COMPLETE banner or a note that its ACs are met. A met item is not seated, whatever the committed table or closure row says: record it with its evidence, and list it for `groom backlog` to archive. For an item seated by the step 2 round-robin, also check the file or behaviour its ACs name against `main` (LL-v9.22-Release-01).

**Not-ready list re-read (LL-v9.20-Release-01):** re-read every item this run excludes as not ready against its current text. A reason copied from a prior `run_manifest.md` is reused only once confirmed.

**Record in `run_manifest.md`:** the ready-pool size (items/days), the P3-parked items and days excluded from it, the capacity band used, and a one-line statement that this method was applied (e.g. "category-balanced, oldest-first, P2-first selection from a 74-item/~65.05-day ready pool").

**Append the ready-pool history row (BLG-GOV-374, v2.65).** In the same run, append one row for this release to `claude/roadmap/ready_pool_history.md`, in that file's format, whether or not the pool exceeds the band: pool, selected and leftover (items and days, as on the `**Result:**` line), the capacity ceiling, the gap, Δ leftover, rolling Δ and runway, with `P3-parked: <items> / <days>` opening the Source cell. Do not edit earlier rows. If a row for this release exists (a resumed run), do not append: confirm it matches this run's `**Result:**` line and record any mismatch in `run_manifest.md`.

**Not a hard gate:** the Product Owner may override the method for a cycle. Record the override and its reason in `run_manifest.md`.

**Same-release `Provisional-Target` tags carry no selection weight** (`ESC-CLOSE-20260923-01`, Product Owner ruling): only steps 1a, 1c and 1d give a target any weight. This engine does not clear unselected tags: the next `groom backlog` does.

The rulings behind each step are in Appendix B §1.4c. Read them before an override, or when a step seems to conflict with another rule.

---

### 1.4 Gate-Condition Proximity Scan (Advisory — not a hard gate)

After the design-gate scan, scan all gate-conditional backlog items in `claude/backlog/backlog.md` for items where the gate condition is likely to clear within 30–60 days given current trajectory. Output a gate proximity table in the run manifest.

**Gate proximity table format:**

`| Item | Gate condition | Current trajectory | Projected clear date |`

For items without a calculable trajectory: record "trajectory unknown" in the Current trajectory column.

**Arc 4 data density sub-check (mandatory within STEP 1.4):**

Check the following current data density metrics (query from production or estimate from trade frequency signals in the run manifest):
- Current closed trade count and monthly rate (relevant to PO-04 gate: 50+ trades with plans)
- AI journal entry count and monthly generation rate (relevant to PO-02 gate: 6+ months AI journals)
- Trade plan creation rate (plans/month; relevant to SI-02 gate: 20+ trades with plans)

Surface projection: estimated gate-clearing dates for:
- PO-02 (6+ months AI journal entries): `[current_count] entries at [rate]/month → projected [date]`
- PO-04 (50+ trades with plans): `[current_count] at [rate]/month → projected [date]`
- SI-02 (20+ trades with plans): `[current_count] at [rate]/month → projected [date]` — Product Owner to confirm or update

Record projected dates in the gate proximity table. If data is unavailable: record "data not available — Product Owner to surface at readiness review."

**Do not halt.** This is advisory only — the release may proceed regardless of proximity table results.

```yaml
# state.json update (STEP 1):
artifacts.stage1_readiness: pass|fail|blocked
```

---

## STEP 2 — Scope Extraction (No Scope Changes Allowed)

Write: `## Scope` section in `release_plan.md` (S2 IDs required)

**Scope document (required output):**

Create: `docs/product/scope/scope--{cycle_id}-{slug}.md` per `claude/system/templates/scope_document_template.md`.

Populate: `Release`, `Cycle`, `Last Updated`, `Items in scope` table (S2-IDs required), `Items explicitly deferred`. Leave `Supersession note` section unpopulated (completed at Post-Ship Closure).

This document is the authoritative scope record for Post-Ship Closure Step 4 supersession. If not created here, the post-ship closure engine will flag it as missing.

```yaml
# state.json update (STEP 2):
artifacts.stage2_scope_extraction: pass|fail|blocked
artifacts.stage2_scope_document: present|missing
```

---

## STEP 3 — Execution Plan + Decisions Record

Write: `## Execution Plan` section in `release_plan.md` (EPIC IDs + Maps to + RISK IDs required)

**Format constraint (IMP-08 — token efficiency):** The `## Execution Plan` section must use a compact table format rather than narrative prose. Full acceptance criteria belong exclusively in `stage4_backlog_slice.md`. Target: the complete `release_plan.md` should remain under 200 lines.

Required table format for each EPIC:

```
| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 | S2-01, S2-02 | <role> | RISK-01 | After EPIC-02 |
```

If an EPIC has significant sequencing rationale or dependency notes that cannot fit in the table, append a brief note (2–3 lines maximum) below the table row, prefixed with the EPIC-ID. Full dependency maps belong in `sprint_planning_notes.md`.

**Skill-Silo rotation (advisory):** when the most recent rebalance reported the `roadmap_prompt.md` §7.1 Skill-Silo Alert as fired (>40%) or worsening, lead this release's EPIC table with execution-heavy (build-and-ship) scope, aiming for at least 1 release in every 3. It never blocks STEP 3. Owner: Director of HR. Detail: Appendix B §3.

**Risk register format (required alongside EPIC table):**

After the EPIC table, write a `### Risk Register Summary` subsection. Each RISK-ID referenced in the EPIC table must appear as a row:

```
| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-01 | <description> | High/Medium/Low | <mitigation action> | null |
| RISK-02 | EPIC-01 | <description> | Low | <mitigation action> | ESC-YYYYMMDD-nn |
```

`escalation_ref`: set to `null` if no escalation has been raised for this risk. Set to the ESC-id if an escalation was raised. This keeps ESC entries lean — they store decision/status only; the full risk context lives here via the back-link.

**Decisions record (required output):**

Create: `docs/product/decisions/decisions--{cycle_id}.md` per `claude/system/templates/decisions_record_template.md`.

Populate: `Release`, `Cycle`, `Last Updated`, scope decisions, sequencing decisions, accepted risks (from any Accepted Risk escalations in this cycle; "None" if none). Leave `Supersession note` unpopulated (completed at Post-Ship Closure).

This document is the authoritative planning decisions record for this release. If not created here, the post-ship closure engine will flag it as missing.

```yaml
# state.json update (STEP 3):
artifacts.stage3_execution_plan: pass|fail|blocked
artifacts.stage3_decisions_record: present|missing
attributes.plan_structured: true          # on pass
status: Planning                           # when Stage 3 passes
```

---

## STEP 3.5 — Local Model Integrity Check (Conditional Gate)

Classification: Conditional Gate (halts only if escalation remains Open / blocking)

Write: `## Integrity Validation — 3.5 Local Model Integrity` subsection in `release_plan.md`

```yaml
# state.json update (STEP 3.5):
artifacts.stage3_5_model_integrity: pass|fail|blocked
attributes.plan_executable: true   # on pass
```

---

## STEP 3.9 — Shared Write Lock Preflight (Hard Gate)

Purpose:

- Enforce strict concurrency control for shared backlog writes.

Shared resource:

- Backlog file: `claude/backlog/backlog.md`
- Lock file: `claude/backlog/.lock`

Hard rules:

- If `claude/backlog/.lock` exists and is not owned by the current `cycle_id`, HALT.
- No auto-deletion of existing locks is permitted.
- Stale locks follow the manual stale protocol only.

Lock acquisition procedure:

1. If `claude/backlog/.lock` does NOT exist: create with contents `{cycle_id, release, acquired_utc, acquired_by: "Release Planning Engine"}`.

```yaml
# state.json update — lock acquired:
locks.backlog_lock: { owned: true, owner_cycle_id: <cycle_id>, owner_release: <release>,
  acquired_utc: <ISO-8601 UTC>, status: acquired, marker: "RP:<release>:<cycle_id>" }
artifacts.backlog_lock: acquired
```

2. If `claude/backlog/.lock` exists:
   - Read `owner_cycle_id`. If `== <cycle_id>`: re-entrant — proceed (`artifacts.backlog_lock = acquired`). This is the expected case when §1.3a acquired the lock for a gate edit.
   - If `!= <cycle_id>`: record ⛔ Blocker (PMO Lead; unblock: "manually release or declare stale"), include lock contents as evidence. If `--auto-escalate=true`: invoke Escalation Handling Subroutine.

```yaml
# state.json update — lock blocked:
locks.backlog_lock: { owned: false, owner_cycle_id: <from lock file>,
  owner_release: <from lock file>, status: blocked }
artifacts.backlog_lock: blocked
# → HALT
```

Stale protocol (detect only; do not clear):

- If lock appears stale based on timestamp threshold defined by PMO Lead, you may:
  - set locks.backlog_lock.status = "stale_detected"
  - set artifacts.backlog_lock = "stale_detected"
  - create a blocker requiring manual stale resolution
- You may not delete or overwrite the lock automatically.

---

## STEP 4 — Backlog Slice (commitment)

Write: `stage4_backlog_slice.md` + update backlog slice section

**Story-class effort calibration check (ST-35, EPIC-06, v9.8, BLG-GOV-346):** Before committing each candidate item's `Effort` into the backlog slice, check whether its Scope or Acceptance Criteria text contains a "grep-and-fix-everywhere" pattern (e.g. "fix every file/call site sharing this pattern", "apply across the codebase") or a "verify against a live/staging environment" pattern (e.g. "confirm behaviour against production/staging", "run against a freshly-seeded environment"). For an item matching either pattern: default the effort to one tier higher than the estimator's first instinct, or — if the estimator prefers to keep the original tier — require the item's scope text to name the expected file/case count (confirmed against a quick `grep`/count) before the estimate is locked into the slice. Origin: 3 stories in one sprint (`2026-09-21__release-v9.6` ST-17/ST-18/ST-21) each needed a mid-execution scope correction because this story class was systematically under-estimated — all 3 were disclosed transparently (not a process failure in themselves), but the recurrence across two EPICs in one sprint indicated a calibration gap at estimate time, not three unrelated one-off surprises. This is a forward-looking calibration note only — no retrospective correction to those 3 already-disclosed instances is required. **Apply it before selection (LL-v9.12-Release-03):** when §1.4c applies, run this calibration on the whole ready pool *before* the §1.4c selection, not only on the items it selects. A raised estimate can change which items fit (at `2026-10-12__release-v9.12`, +1.35d of calibration seated `BLG-FE-210` in place of `BLG-FE-208`). A run that calibrates only after selecting must reselect and recheck. **Read the ACs as well as the Scope (LL-v9.15-Release-03, applied v9.15 post-ship closure):** a sweep can be stated only in an AC. At `2026-11-03__release-v9.15`, `BLG-FE-243`'s AC ("no user-facing 'today' date in `src/` from `toISOString()`") and `BLG-FE-246`'s AC ("every FX input label in `src/`") were sweeps that a Scope-only scan missed.

**Write-scope check for ACs (LL-v9.22-Release-02):** check each AC that has the sprint write to `claude/backlog/`, `claude/roadmap/` or `claude/strategy/` against `execution_prompt.md` §7. If §7 does not permit the write, reword the AC to a decision or record the sprint may make, and name the routine that applies it.

**§13 clause-citation rule for ACs (ST-35, BLG-GOV-359, v9.11):** When a slice AC requires a §13 review, determination or sign-off (including one restated from the source item), the AC names every `strategy_rules.md` §13 clause whose text names the feature's subject, not only §13.2's generic prediction test. Method: list the feature's subject terms, search all of §13 for each, and cite every clause with a hit. If no clause names the subject, the AC says so ("no §13 clause names <subject>; §13.1/§13.2 apply"). The sign-off then answers each cited clause. Worked example: the Gap Risk Flag's v6.9 AC-04 asked only for "no prediction of gap direction or magnitude" (§13.2), while §13.3 names gap risk monitoring as excluded by design; the gap surfaced about 12 weeks later (`docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md`). Under this rule the AC cites §13.2 and §13.3, including §13.3's display-only carve-out. The design gate's §13 pre-check applies the same rule (`design_gate_prompt.md`).

### STEP 4 Precondition — Backlog Lock Required (Hard Gate)

Before writing to `claude/backlog/backlog.md`:

- Verify `claude/backlog/.lock` exists AND contains owner_cycle_id == `<cycle_id>`.
If not true:
- Record a ⛔ Blocker (Lifecycle / Process Integrity; owner: PMO Lead)
- Invoke escalation subroutine if auto-escalate=true
- HALT

### Backlog Section Marker (Required for Idempotency)

When writing the release slice section into `claude/backlog/backlog.md`, include this HTML comment marker inside the section:

- `<!-- release-plan-marker: RP:<release>:<cycle_id> -->`

### STEP 4 Transaction — Prepare (Hard Requirement)

Create or update:

- `claude/cycles/<cycle_id>/backlog_txn.json`

Set to "prepared" BEFORE any modification to `claude/backlog/backlog.md`.

Minimum required fields:

- cycle_id: `<cycle_id>`
- release: `<release>`
- txn_id: `BLTX-<YYYYMMDD>-<nn>`
- state: `prepared`
- prepared_utc: `<ISO-8601 UTC>`
- marker: `RP:<release>:<cycle_id>`
- target_file: `claude/backlog/backlog.md`

Update `state.json`:

- locks.backlog_lock.txn_state = "prepared"
- artifacts.backlog_txn = "prepared"

### STEP 4 Idempotency Rule (Hard Requirement)

Before inserting/appending the release slice section:

- Search backlog for marker:
- `<!-- release-plan-marker: RP:<release>:<cycle_id> -->`

If marker is found:

- Do NOT write the section again.
- Treat backlog update as already completed for this cycle.
- Proceed to Transaction Commit + Lock Release.

If marker is not found:

- Write the release slice section once, including the marker.

### STEP 4 Transaction — Commit (Hard Requirement)

After backlog write completes successfully (or marker already present):

- Update `claude/cycles/<cycle_id>/backlog_txn.json`:
  - state: `committed`
  - committed_utc: `<ISO-8601 UTC>`

Update `state.json`:

- locks.backlog_lock.txn_state = "committed"
- artifacts.backlog_txn = "committed"

**Issue Manifest (IMP-24):** After `stage4_backlog_slice.md` is written, also produce:

`claude/cycles/<cycle_id>/stage4_issue_manifest.json`

Schema: see `claude/system/shared_standards.md §16.2`.

One entry per ST item in `stage4_backlog_slice.md`. The `cycle:<cycle_id>` label is the idempotency key for GitHub issue creation (§10.2).

```yaml
# state.json update (STEP 4 outcome):
artifacts.stage4_backlog_slice: pass|fail|blocked
artifacts.stage4_issue_manifest: pass|fail|blocked
attributes.backlog_committed: true          # on pass
attributes.design_gate_required: true|false # set in STEP 4.1 below
status: Committed                           # on pass
```

### STEP 4.1 — Design Gate Classification (Required — same session as STEP 4)

After writing `stage4_backlog_slice.md`, scan all ST items for UI-facing scope:

**Classification rule:**
- `design_gate_required = true` if ANY item has delegation class `delegated_frontend` OR is `autonomous` with at least one observable UI acceptance criterion (visible rendering, element presence/absence, colour, interaction, timing)
- `design_gate_required = false` if all items are backend, spec/documentation, CI/infrastructure, or autonomous with no observable UI ACs

**Scan both `Acceptance Criteria` and `Scope` text (v2.51, LL-v9.4-Release-02):** Do not classify from `Acceptance Criteria` text alone. An item can ship a visible UI element while phrasing its own AC in spec-only terms (e.g. "documented in a canonical frontend spec") — the AC's *type* label can read as spec/governance work even when the item's `Scope` text describes shipping a new component. Also scan each candidate's `Scope` text for UI-shipping verbs/nouns ("apply to," "add to the," "component," "badge," "banner") and classify `design_gate_required = true` if found there, even when the AC text alone would not have triggered it. (Found live at `2026-09-14__release-v9.4`: `BLG-AI-05`'s first-pass scan missed this on AC text alone; caught before publication on close re-read of its `Scope` text.)

**Required output:**
- If `design_gate_required = true`: output `⚠ DESIGN GATE REQUIRED before plan sprint — N items classified as UI-facing. Run: run design-gate --cycle <cycle_id>`
- If `design_gate_required = false`: output `Design Gate: Not Required — proceed directly to plan sprint`

**Required state updates (same session — Hard Requirement):**
```yaml
# state.json:
attributes.design_gate_required: true|false
```

If `design_gate_required = false`: set `design_gate_status = "not_required"` in `state.json` (via `attributes.design_gate_status`, mirrored to `.claude_current_state.json` at STEP 7 as below).

**Note (LP-01 fix, v2.41 — resolves 2-cycle recurrence):** Do **not** write `design_gate_required`/`design_gate_status` to `.claude_current_state.json` here. Writing it at STEP 4.1 — before `active_cycle` has been advanced to this cycle at STEP 7 — creates a transient window where `.claude_current_state.json` carries this cycle's design-gate fields while `active_cycle` still points at the just-closed prior cycle, overwriting that cycle's own completed design-gate record. `.claude_current_state.json` is updated for this field once only, atomically with `active_cycle`, at STEP 7's intermediate sync (see STEP 7).

### STEP 4 Postcondition — Release Backlog Lock (Strict)

After successfully completing STEP 4 (txn committed):

- Remove `claude/backlog/.lock`
- Update `state.json`:
  - locks.backlog_lock.status = "released"
  - locks.backlog_lock.owned = false
  - artifacts.backlog_lock = "released"

If the environment does not permit removing the lock file:

- Record a blocker and HALT (lock cannot be left ambiguous).

---

## STEP 4.5 — Capacity Feasibility Sense Check (Conditional Gate)

Classification: Conditional Gate (halts only if escalation remains Open / blocking)

Write: `## Capacity Check` section in `release_plan.md`

**Effort Band Lookup (ST-14 — per `shared_standards.md §16.7`):**
For each EPIC in scope, apply the three-tier resolution rule before deriving effort estimates:
1. If a pre-assigned `Effort Band` was loaded from `scored_initiatives.md` at STEP 0 for this EPIC: use it as the primary sizing input; note "from scored_initiatives.md".
2. If the initiative has a row in `scored_initiatives.md` but no `Effort Band` value: emit advisory "⚠ [N] EPIC(s) have no effort band in scored_initiatives.md — falling back to inline estimate." Use STEP 4 estimate.
3. If no matching row in `scored_initiatives.md`: use STEP 4 estimate; no advisory required.

**Ceremony reserve (BLG-GOV-425):** take the reserve defined in `sprint_planning_prompt.md` STEP 1.1 out of the available capacity before comparing effort with it, and state the figure and its basis. It is part of the capacity band, not outside it.

**First release of a new arc (BLG-GOV-415):** when the previous release closed an arc in `current_roadmap.md`, or this release is the first of its arc, read the latest `docs/governance/arc_velocity_report_arc<N>.md`. Use its arc velocity and stories per cycle to test this release's story count and effort, and name the report in this section. If no report exists, say so.

### When outcome is WARN — Phasing Recommendation (Required)

When `artifacts.stage4_5_capacity_check = warn` (total estimated effort exceeds available capacity but the release is not infeasible), the `## Capacity Check` section of `release_plan.md` **must** include a `### Phasing Recommendation` subsection. This subsection must:

1. State the estimated total effort (mid-point hours) and available capacity (hours).
2. Propose a concrete phasing approach for sprint planning — for example:
   - `Phase 1 (Sprint 1): EPIC-xx, EPIC-yy — estimated N hrs (within capacity)`
   - `Phase 2 (Sprint 2): EPIC-aa, EPIC-bb — estimated M hrs (within capacity)`
3. Note the ordering rationale (dependencies, risk, user value).

This makes the WARN actionable: sprint planning can adopt the phasing recommendation directly rather than discovering over-allocation at sprint planning time.

```yaml
# state.json update (STEP 4.5):
artifacts.stage4_5_capacity_check: pass|warn|fail|blocked
attributes.capacity_feasible: pass|warn|fail|blocked
```

---

## STEPS 5 to 10 — Continue in the Appendix (Mandatory)

**Read `claude/system/release_planning_prompt_appendix.md` Part A now and run its steps in order.** They are part of this routine, not background. A run that stops here has not published a release plan.

| Step | What it does | Gate |
|------|--------------|------|
| STEP 5 | Roadmap annotation, under the roadmap lock | — |
| STEP 5.5 | Integrity validation, §5.5 and §5.7 | Hard |
| STEP 6 | Publish gate evaluation: the only step that sets `Validated` | Hard |
| STEP 7 | `cycle_summary.md`, after the intermediate `.claude_current_state.json` sync | — |
| STEP 8 | Lessons learnt | — |
| STEP 8.5 | Pre-seal revalidation (§8.5.1) and sealing (§8.5.2): the only step that sets `Published` | Hard |
| STEP 9 | Terminal state sync: sets `Release_Planning_Complete` and `next_release` | Hard |
| STEP 10 | Issue import (§10.1), GitHub issues (§10.2), commit and push (§10.3), then the completion condition | — |

---

## Change Log

See: [`claude/system/changelogs/release_planning_changelog.md`](changelogs/release_planning_changelog.md)
