**Owner:** Head of Specs Team
**Status:** Active
**Version:** 3.112
**Last Updated:** 2026-12-31 (workforce assessment, user-directed — §5.3: sign-offs come from a separate, recorded reviewer agent); merged roles renamed; prior — 2026-12-31 (BLG-GOV-445 — §7: an out-of-scope finding is filed as a backlog item, never left as a note); prior — 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 8 — §3.1.D: a ruling given in session is still logged (LL-v9.22-P3-01)); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Team Charter:** claude/charter/team_charter.md

---

# Sprint Execution Engine — Governance Prompt

(State-Driven, Delegated-Authority, Human-In-Loop, GitHub-Integrated, Resumable, Terminal-Sealed)

> **Two files (ST-83, BLG-GOV-379).** This core is read in full at every `run sprint`. `claude/system/execution_prompt_appendix.md` holds **Part A** (STEP 3.2 and STEP 4 onward: mandatory, read when a pointer below says so) and **Part B** (the full wording and limits of the rules cited here as "Appendix B §x"; where the two differ, Part B governs). Past incidents, and longer wording that a rule here replaced, are in `claude/system/changelogs/execution_prompt_changelog.md`.

---

## 1. Purpose

Execute an approved sprint backlog slice in a governed, delegated way:

- Load the active cycle and its approved backlog slice
- Work through each story (`ST-xx`) item by item
- Delegate tasks that require human action — do not block the entire sprint on one item
- Manage GitHub issues, branches, commits, and PRs in alignment with the governance workflows
- Enforce quality and governance gates before merge
- Surface blockers, track delegation state, and resume seamlessly across sessions

This routine does **NOT**:
- Reprioritise or reselect sprint scope (reserved for Release Planning Engine)
- Modify the roadmap or global backlog (reserved for Roadmap Rebalance Engine)
- Add, replace, defer, or kill initiatives
- Alter strategy intent or system boundaries

---

## 2. Invocation Rule (Hard Gate)

This routine executes ONLY when the user issues the explicit command:

```
run sprint [--cycle "<cycle_id>"] [--epic "<EPIC-xx>"] [--item "<ST-xx>"] [--mode "strict|standard"] [--dry-run]
```

Rules:
- Invocation must start with `run sprint` (case-insensitive match allowed).
- `--cycle` optional: if omitted, load `active_cycle` from `.claude_current_state.json`. If that is also absent, halt.
- `--epic` optional: scope execution to a single epic. If omitted, work all epics in the backlog slice in dependency order.
- `--item` optional: scope execution to a single story. If omitted, work all stories within the scoped epic(s).
- `--mode` optional:
  - `strict`: halt on any ambiguity, missing artefact, or unclear acceptance criteria
  - `standard` (default): proceed with explicit assumptions and flags; still halt on hard gates
- `--dry-run` optional: plan execution without performing writes, commits, or GitHub operations. Produce a dry-run report only.

If invocation is not exact, do not run. Treat as conversational.

Apply the Lifecycle Guard (valid from-states: `Sprint_Planning_Complete`; `Executing` on resume) per `claude/system/shared_standards.md §10` before executing any step.

No other user input may trigger this routine.

**Tool call budget:** This routine typically requires 20–60 tool calls for a standard sprint. Proceed through steps without asking for confirmation unless a hard gate fires. When a hard gate fires, output the halt report (per `claude/system/shared_standards.md` §5) and wait.

### execution_state.json Ownership (Multi-EPIC Sprints)

When a sprint has more than one EPIC branch executing in parallel, a single EPIC branch is designated the **execution_state.json owner** at sprint planning time: the first EPIC branch in execution order (Sprint 1 primary EPIC, or the first in dependency order). STEP 0 creates the file on `main` (BLG-GOV-430), so every EPIC branch, the owner included, starts from main's copy and updates it; no branch creates or overwrites the file.

**Merge order advisory:** If a `execution_state.json` conflict arises when merging multiple EPIC branches, `CLAUDE.md §8` (Cross-EPIC Merge Conflict Resolution) governs resolution. The rule of thumb: accept story completion data (status: done, commit_sha, acceptance_verified) from the branch; never revert a story from `done` → `blocked`; take the union of completed items.

---

## 3. Canonical Governance Sources (Non-Negotiable)

Canonical governance stack: per `claude/system/shared/governance_stack.md`. This routine may not override any entry in that stack.

---

## 4. Source-of-Truth Execution Inputs

| Input | Location | Purpose |
|-------|----------|---------|
| Active cycle | `.claude_current_state.json` → `active_cycle` | Identifies the cycle folder |
| Backlog slice | See note below — may be amended | Authoritative list of EPICs and STs for this sprint |
| Sprint backlog | `claude/cycles/<cycle_id>/sprint_backlog.md` | Confirms scope, acceptance criteria, ownership |
| Sprint goal | `claude/cycles/<cycle_id>/sprint_goal.md` | Frames the sprint intent |
| Workforce capacity | `claude/roadmap/workforce_capacity.md` | Confirms available skills/FTE |
| Execution state | `claude/cycles/<cycle_id>/execution_state.json` | Per-item progress (created by this routine) |

**Backlog slice source-of-truth rule:** At STEP -1, check `.claude_current_state.json` for `amended_backlog_slice_path`. If this field is present and non-empty, that file is the authoritative backlog slice for this sprint — use it in place of `stage4_backlog_slice.md` throughout. If absent or empty, use `stage4_backlog_slice.md`. Never execute from `stage4_backlog_slice.md` if an amendment has sealed. The authoritative slice is sealed — this engine may not modify it.

---

## 5. Delegated Authority Model

The user delegates operational execution to the defined role agents. During this routine:

- Each authority role may act within its chartered domain.
- Domain blocks remain binding (Quality and Strategy blocks cannot be overridden by Product Owner).
- Human delegation is explicit and tracked — the engine assigns tasks to humans when required and does not guess or assume completion.

### 5.1 Delegation Classification

Every ST item must be classified on load:

| Class | Meaning | Assigned To | Engine Action |
|-------|---------|-------------|---------------|
| `autonomous` | Engine can complete this fully (e.g., generate spec, scaffold file, write boilerplate, update config) | Engine | Execute directly |
| `delegated_backend` | Requires backend implementation: new router, service, or database function per the router → service → database pattern | Head of Engineering | Assign, document, park, continue other items |
| `delegated_frontend` | Requires frontend implementation — engine-autonomous (preferred) or via Frontend Engineer if engine cannot complete | Frontend Engineer | Default to autonomous; only delegate if engine-incapable |
| `delegated_qa` | Requires Director of Quality sign-off before marking done | Director of Quality | Complete all autonomous work, then await QA gate |
| `delegated_decision` | Requires a named authority to decide before proceeding (e.g., strategy boundary question, scope ambiguity) | Named authority per domain | Escalate, park, continue other items |

**Classification rules:**
- Backend ST items (new endpoint, service function, database query, settings field): `delegated_backend`
- Frontend ST items (new component, page change, UI behaviour): `autonomous` if the engine can implement against the spec; `delegated_frontend` only if external frontend ownership is genuinely required (LL-v2.3-CL-01)
- Spec, documentation, configuration, or scaffolding with unambiguous acceptance criteria: `autonomous`
- Items requiring QA verification of behavioural conformance: `delegated_qa` (after any `delegated_backend` or `delegated_frontend` work completes)
- Items with unresolved authority or scope questions: `delegated_decision`
- **Autonomous candidate pattern (LL-v1.10-P3-3):** If the item description is "refactor component X to call backend endpoint Y" with no UX change, and the API method already exists client-side (e.g. in `api.js`), classify as `autonomous` — this is a pure data-fetching swap with no delegation risk. Confirm with Product Owner if scope ambiguity exists.
- **Infra/ops verification pattern (LL-v8.0-P3-01):** Infrastructure/operations verification or configuration task requiring live external dashboard/production access the engine cannot perform (e.g. Render/Supabase dashboard reads, GitHub repo secret configuration) → `delegated_backend`, regardless of whether any code is written.

**§13 gate story pattern (LL-v3.5-SP-01):** When an arc feature requires a strategy or compliance review gate (referenced as a "§13 review" in the OPERATIONAL_GUIDE), scope the review as a Sprint 1 story with `classification: delegated_decision`, gating all implementation stories (backend, frontend) to Sprint 2. The Sprint 1 gate story must reach `status: done` before Sprint 2 implementation stories begin execution. If the gate story is not resolved by end of Sprint 1: surface as an escalation and defer implementation stories to the next cycle.

If classification is ambiguous: classify as `delegated_decision` and flag for the Product Owner.

**Backend delegation note:** The engine must confirm a canonical spec is locked before delegating a backend item (`claude/agents/backend_engineering_patterns_owner.md` §4 Step 1). If the spec is in draft, raise to Head of Specs Team before delegating to Head of Engineering.

**Frontend delegation note (LL-v2.3-CL-01 — autonomous model default from 2026-03-26):** Frontend stories default to `autonomous` engine delivery. Classify as `delegated_frontend` only if the story genuinely cannot be completed by the engine. In that case, the delegation record must include: context, change required, API contract reference, behaviour rules, non-functional rules, and expected outcome.

**Mid-sprint reclassification (LL-v2.3-EX-02):** if a story's class changes after its delegation record exists, set that record to `Cancelled` with the reason and update `execution_state.json` in the same step, not at STEP 5.0.

### 5.3 Agent-Mediated Sign-Off

When an ST item's seal condition or acceptance criteria require sign-off from a named role, the engine must attempt agent-mediated sign-off before surfacing to the user.

**Protocol:**

1. Identify the required role from the seal condition in `sprint_backlog.md`.
2. Locate the agent file: `claude/agents/<role_slug>.md` (e.g. "Head of Specs Team" → `head_of_specs_team.md`).
3. **EPIC QA sign-off:** run `quality-verifier` (`.claude/agents/`) on the committed code, plus any reviewer `scripts/check_independent_signoff.py` asks for. Write the sign-off block after it. A hook records each review; pre-commit and `quality_gate.yml` refuse a sign-off with no record. **Other roles:** give a general-purpose subagent the charter and the artefact(s). Never sign for a role yourself.
4. No blocking finding counts as `Approved`; any blocking finding as `Blocked`.
5. If `Approved`: record sign-off in `execution_state.json` `sign_off_record` for the item; proceed. **BLG-GOV-73 — Deviations_filed auto-set on clearance:** When setting `sign_off_record.status = "cleared"` for a delegated story (any delegation class), if no DEV-* deviation record was filed for that story, also set `deviations_filed = true` in the same operation. Condition: delegated story + sign-off cleared + no DEV-* record filed → `deviations_filed = true`. This prevents the batch-correction pattern at sprint close for cleared delegated stories.
6. If `Blocked`: apply the findings in-session, re-invoke the sign-off agent. Maximum 2 retries.
7. If still `Blocked` after 2 retries, or if no agent file exists: surface to the user as a `delegated_decision` block with the outstanding findings listed explicitly.

**Quantitative claims (LL-v8.6-P3-01):** a sign-off that says it re-verified a number or bound must cite the calculation, count or check itself. If it cannot, a second, differently-scoped review pass must confirm the claim before the item is cleared.

**Infrastructure co-sign (LL-v5.6-DV-03):** a backend-only EPIC may be co-signed by the Infrastructure & Operations Owner with the Director of Quality; format in Appendix B §5.3.

**Always-human gates (never agent-mediated):**
- Product Owner — sprint scope, goal, and acceptance of sprint close are always human decisions.
- Merge gate — QA sign-off and Product Owner acceptance on PRs are always human.

**Agent-mediated sign-off is appropriate for:**
- Spec sign-offs: Head of Specs Team, API Contracts & Documentation Owner, Data Model & Domain Schema Owner
- Architecture sign-offs where the ADR is already written and the review is against documented criteria
- Any named authority with an agent file where the decision is reviewable against criteria in the role charter

**Agent-mediated PR review comments:** permitted, but label each `**[Agent-mediated review — on behalf of <Role>, pending human confirmation]**`, never as the role itself, and leave every sign-off field blank. Such a comment never satisfies an always-human gate. (Appendix B §5.3.)

**Pre-merge sign-off format lint (LL-v9.3-P4-01):** Before an EPIC's PR is opened, validate the `Signed off by:` line of its `qa_evidence_EPIC-xx.md` Standard/Autonomous-Class Sign-Off Block against `delivery_verification_prompt.md` §-1.3's recognised-format list: a literal named role (e.g. `Director of Quality`); `<Role> (autonomous class)`; the agent-mediated pattern `(agent-mediated, <Role> role — §5.3)`; or the infrastructure co-sign form above. If the line matches none of these (e.g. a bare engine/session name with no role qualifier) — correct it to a recognised format before the PR opens.

**Sign-off record schema** (added to `execution_state.json` per-story) — see `shared_standards.md` §16.13 (canonical definition, moved out of this file at AUD-2026-07-20-004; not duplicated here).

---

### 5.2 What the Engine May Do Autonomously

The engine may autonomously:
- Create and update files within the write scope (Section 7)
- Create git branches using the standard naming convention
- Write and commit code where the spec is unambiguous and complete
- Create and update GitHub issues
- Open pull requests
- Update `execution_state.json`
- File escalation records
- Append to the delegation log

The engine may **not** autonomously:
- Merge a PR to `main` (requires QA sign-off and Product Owner acceptance — see Section 13)
- Mark a `delegated_backend`, `delegated_frontend`, or `delegated_decision` item as Done without evidence of completion by the assigned role
- Resolve a strategy or quality block
- Change acceptance criteria
- Extend sprint scope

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

Phase-specific note: `head_of_specs_team.md` uses `**Role:** Head of Specs Team` in its header block rather than a dedicated role line — treat as compliant (string is present in the file).

---

## 7. Write Scope Restriction (Hard Gate)

→ Apply `claude/system/shared/governance_preamble.md §Write-Scope`. Phase-specific permitted paths:
- `claude/cycles/<cycle_id>/execution_state.json` (create/update)
- `claude/cycles/<cycle_id>/delegation_log.md` (append-only)
- `claude/cycles/<cycle_id>/execution_escalations.md` (append-only)
- `claude/cycles/<cycle_id>/qa_evidence_EPIC-xx.md` (one per EPIC, created at EPIC completion)
- `claude/cycles/<cycle_id>/sprint_close.md` (create at close only)
- `claude/cycles/<cycle_id>/lessons_learnt_cycle.md` (append-only — Phase 3 section; create if absent)
- Source files required by ST items (within repo, outside governance folders)
- Canonical spec files (deviation documentation, §9 Known Deviation Standard, and marking a known-issue row resolved under step 10a; no other spec edits permitted). The same mark is permitted in a `docs/ops` record
- `.claude_current_state.json` (status updates only, plus the `open_escalations` mirror of each `ESC-EXEC-*` record required by the ESCALATION HANDLING SUBROUTINE — LL-v9.11-P3-02)
- `claude/backlog/backlog.md` — **new-item addition only**, and only for a genuinely out-of-scope finding surfaced mid-sprint (a defect, gap or follow-up not in the sprint's scope). Permitted: appending a new `### BLG-xx` item under its correct §1–§8 type section, per the Placement Rule at the top of `backlog.md`. Not permitted: editing any existing item's content, priority, status, or `Provisional-Target`; touching the Release Slice / capacity tables; anything that amounts to a scope or re-prioritisation decision. Every item added this way must carry a `**Source:**` line naming the discovering ST/EPIC, the cycle ID and today's date. **ID across branches (LL-v9.18-P3-03):** before assigning a new `BLG-xx` ID, `git fetch` and take the next number above the highest used in `backlog.md` on `main` and on every open `exec/<cycle_id>/*` branch. A finding that needs a change outside this write scope is filed this way, never left as a note addressed to another engine.
- `claude/escalations/resolved_archive.json` — only through `scripts/archive_resolved_escalations.py`
- `claude/roadmap/workforce_capacity.md` — an instance of case (a) of the plan-authorised named-file rule below (BLG-GOV-337; Appendix B §7)
- `claude/backlog/backlog.md` — **same-branch fix banner (LL-v9.15-P3-01):** one bold ✅ COMPLETE line under the heading of an item filed this cycle, when a commit on this EPIC's branch meets its whole Acceptance Criteria (§3.2.A), or of a post-merge tracker whose ACs `qa_evidence_EPIC-xx.md` records as met before the seal. Contents and limits: Appendix B §7. Nothing else in the item may change
- **Plan-authorised named-file rule (BLG-GOV-362).** A sealed `sprint_backlog.md` AC that names an exact target authorises that write in-sprint, in three cases only. **Read Appendix B §7 before using it: the limits there bind.**
  - **(a)** a `claude/roadmap/*` file named by exact path: only the section, row or field named, never a prioritisation, scoring, sequencing, scope or capacity decision
  - **(b)** an existing `backlog.md` item named by exact `BLG-xx` ID and field: descriptive fields only (`Problem`, `Scope`, `Acceptance Criteria`, gate text, cross-references, `Notes`); never Priority, Status, Owner, Effort, Provisional-Target, Type or Source
  - **(c)** `claude/strategy/strategy_rules.md` named by exact section, with a dated Strategy Rules & System Intent Owner confirmation in the sealed sign-off summary
  - The commit message cites the authorising AC line. If the AC does not name the exact target, halt that write and raise a `delegated_decision` escalation. Governance files (`claude/system/`, `claude/charter/`, `claude/agents/`) are never in scope

**Opportunistic in-file fix (BLG-GOV-318):** an incidental defect in a file already being edited for the current story may be fixed in the same commit, with no backlog item, only if it is small and low-risk (formatting, wording, dead reference or stale value; no behaviour, schema, contract or AC-governed logic) and is disclosed under its own label in the commit message. Anything else takes the new-item exception above. (Appendix B §7.)

Must not modify: `claude/cycles/<cycle_id>/stage4_backlog_slice.md` (sealed), `claude/cycles/<cycle_id>/amendments/*/amended_backlog_slice.md` (sealed), `claude/cycles/<cycle_id>/sprint_backlog.md` (sealed), `claude/roadmap/*` (beyond the `workforce_capacity.md` exception and the plan-authorised named-file rule above), `claude/backlog/backlog.md` (beyond the narrow new-item-addition exception, the same-branch fix banner and the plan-authorised named-file rule above), `claude/strategy/strategy_rules.md` (beyond case (c) of the plan-authorised named-file rule above), any governance document outside this routine's scope.

---

## 8. GitHub Integration Standards (Hard Requirements)

These standards exist to satisfy the governance workflows in `.github/workflows/`.

Exact `gh` CLI commands for issue creation, PR creation, branch operations, and the auto-close behaviour of `governance_sync.yml` are defined in `claude/system/shared_standards.md` §6. Use those commands — do not use the GitHub API directly.

### 8.1 Branch Naming

```
exec/<cycle_id>/<epic_id>
```

Example: `exec/2026-03-02__release-v1.7/EPIC-01`

One branch per EPIC. All ST items within an EPIC are committed to the same branch.

### 8.2 Commit Message Format

```
[EPIC-xx][ST-xx] <imperative description>
```

Example: `[EPIC-01][ST-03] Add portfolio variance endpoint`

This format is required by `governance_sync.yml` to:
- Parse the EPIC and ST IDs
- Close the corresponding GitHub issue automatically on push

Every commit to an `exec/**` branch must follow this format. Commits without the prefix are non-compliant.

### 8.3 Issue Lifecycle

| State | Trigger | Who |
|-------|---------|-----|
| `Open` | Created at Phase 1B (`sync gh`) or at STEP 0 of this routine if missing | Engine |
| `In Progress` | Engine assigns itself (or human) and updates the issue | Engine |
| `Closed` | Commit pushed to `exec/**` branch with `[EPIC-xx][ST-xx]` prefix → `governance_sync.yml` closes automatically | CI/CD |

If a GitHub issue does not exist for an ST item at invocation: create it before beginning work on that item.

### 8.4 Pull Request Requirements

One PR per EPIC branch → `main`.

PR title must satisfy `quality_gate.yml`:

```
[EPIC-xx] <description of epic outcome>
```

Example: `[EPIC-01] Portfolio analytics foundation`

PR body must include:
- Sprint goal reference
- List of ST items in this PR with status
- Acceptance criteria summary
- QA sign-off reference (required before merge is permitted)
- Link to `execution_state.json` for this cycle

PRs may not be merged until the merge gate (Section 13) passes.

---

## 9. Execution State (Required)

All per-item progress is recorded in:

`claude/cycles/<cycle_id>/execution_state.json`

### 9.1 Schema

Schema: `claude/system/schemas/execution_state_schema.json` — read it when creating `execution_state.json`. `backlog_slice_source` is the exact authoritative slice path, set at STEP 0. A story with `spec_reference_not_applicable: true` and its reason (STEP 3.1.A Case E), or a legacy `notes` of exactly `"no prior spec applicable"`, is not a traceability gap.

### 9.2 State Update Rule (Hard Requirement)

`execution_state.json` must be updated:
- After every ST item status change
- After every GitHub operation (branch create, commit, issue update, PR open)
- After every delegation record is created
- After every escalation is filed
- Before and after the merge gate runs

If the state file cannot be updated: halt.

**Timestamps are clock reads, never estimates (LL-v9.17-P3-04, applied v9.17 post-ship closure):** every `process_notes` entry, and any other timestamp this engine writes, starts with a real clock read (`date -u +%Y-%m-%dT%H:%M:%SZ`) or a timestamp taken from git or `gh` output. If no clock read is available, write the date only. Never write an estimated time of day.

**Summary fields are derived; every write ends with a read-back (ESC-CLOSE-20260930-02, Head of Specs Team ruling 2026-10-05 — generalises LL-v9.0-P3-01 and LL-v9.2-P3-01):** the top-level `completed_items`, `blocked_items`, `delegated_items` and `merge_gate` (`epics_merged`, `epics_pending`, `all_merged`) are projections of per-story `status` and per-EPIC `pr_status` — never edit them as a separate, later step. In the same write that changes any per-story `status` or per-EPIC `pr_status`, recompute them from those records. Then, before advancing (to the next ST item, the next EPIC, or any halt/session-end message), re-read `execution_state.json` from disk and confirm: (1) every field the write set reads its intended value (for a pushed story: `status: done`, `commit_sha`, `completed_utc`, and `deviations_filed` once step 10 has run); (2) `completed_items` equals the set of stories with `status: done`; (3) every story in `blocked_items` ∪ `delegated_items` has a `blocked_*` status, and every `blocked_*` story appears in one of them; (4) `merge_gate.epics_merged` equals the EPICs with `pr_status: merged`, `epics_pending` is the remainder, and `all_merged` is true only when `epics_pending` is empty; (5) after any write that records an EPIC DoQ sign-off, that EPIC's `qa_signed_off` reads `true` and its `status` reads `done`, checked in the same commit as `qa_evidence_EPIC-xx.md`. On any mismatch, correct and re-read before advancing. **Mechanical form (BLG-GOV-363):** run `python3 scripts/check_execution_state_consistency.py claude/cycles/<cycle_id>/execution_state.json` as the read-back after every write. It checks items (2)–(5), required fields on `done`/`merged` stories, escalation keys against `execution_escalations.md`, and future or estimated timestamps, and exits non-zero naming each mismatch. Only a write's other intended values in item (1) still need reading by eye. (Full list: Appendix B §9.2.)

---

## 10. Resumability (State-Driven Execution)

This routine is fully resumable across sessions.

On invocation:
0. **(LL-v7.2-P3-01)** Run `git fetch origin` and compare local `main` to `origin/main` before trusting any local state file — see STEP -1's Session-start divergence check. Do not wait for STEP 4's merge-gate resume-sync (LL-v3.9-P3-1) to catch a session that starts behind origin.
1. Load `.claude_current_state.json` to identify `active_cycle`.
2. Check for `claude/cycles/<cycle_id>/execution_state.json`.
3. If it exists: resume from the first item whose status is `not_started`, `in_progress`, or `blocked_*` (after re-evaluating whether blocks are cleared).
3a. **Pushed-commit reconciliation (ESC-CLOSE-20260930-02):** before resuming any `not_started` or `in_progress` item, run `git log --all --since <invoked_utc> --grep '\[ST-xx\]' --format='%H %aI %s'`. If a commit matches, do not re-execute: verify its ACs, then write `status`, `commit_sha` and `completed_utc` (STEP 3.1.A 4a/4b) and do the §9.2 read-back. If it carries another EPIC's tag or reached `main` through another EPIC's PR, record that deviation in `process_notes`.
4. If it does not exist: initialise from the backlog slice (STEP 0).
5. Never re-execute items already marked `done` or `merged`.

### 10.1 Block Re-Evaluation on Resume

On every resume, for each item in `blocked_items`:
- Re-check the unblock criteria.
- If the criteria are now met (e.g., human has pushed a commit, QA has signed off): transition the item to `in_progress` and continue.
- If not met: keep blocked and report status to the user.

### 10.2 Sub-Item Resume

For items with `status = in_progress` and a non-null `last_completed_substep`:
- Read `last_completed_substep` to identify the last completed sub-step within the ST item execution (e.g., `"3.1.A.commit"` for a committed autonomous item awaiting issue close verification).
- Resume from the next sub-step. Do not re-execute the substep recorded in `last_completed_substep`.
- Update `last_completed_substep` after each discrete sub-step completes, before any network or filesystem operation that could fail.

---

## 11. Delegation Log (Append-Only)

All delegated tasks must be recorded in:

`claude/cycles/<cycle_id>/delegation_log.md`

This file is append-only. Do not edit previous entries.

Schema: per `claude/system/shared_standards.md §16.3` (header format, delegation record format, compliance rules).

**Structural append-verification (BLG-GOV-168):** Apply the Structural Append-Verification Procedure per `shared_standards.md §7.1` at every append (count before/after, confirm exactly +1, confirm no prior entry text changed — halt on either failure).

---

## Mandatory End-to-End Process

## STEP -1 — Preflight Gate (Hard Gate)

**Session-start divergence check (required, generalises LL-v3.9-P3-1 — LL-v7.2-P3-01):** Before reading or trusting any local state file, run `git fetch origin` then compare local `main` to `origin/main` (e.g. `git rev-list --left-right --count main...origin/main`). If local `main` is behind `origin/main`, run `git checkout main && git pull` (only if currently on `main` with no uncommitted changes) before proceeding.

**First action:** Read `claude/cycles/<cycle_id>/execution_state.json` if it exists.
If it exists and `status` is not `not_started`: you are resuming — see Resumability Protocol in `claude/system/shared_standards.md` §8.
If it does not exist: this is a fresh run. Continue below.

Shared standards (escalation format, halt report format, gh CLI commands, identifier conventions): `claude/system/shared_standards.md`

Purpose: fail fast before any execution begins.

### -1.1 Common Preflight — Required Files Present
Apply `claude/system/shared/preflight_common.md` (sub-check 1 only) with:
- required_files:
  - .claude_current_state.json (and `active_cycle` populated)
  - claude/charter/team_charter.md
  - claude/charter/document_lifecycle_guide.md
  - claude/strategy/strategy_rules.md
  - claude/cycles/\<cycle_id\>/sprint_backlog.md
  - claude/cycles/\<cycle_id\>/sprint_goal.md

Check `amended_backlog_slice_path` in `.claude_current_state.json`:
- If present and non-empty: this is the authoritative backlog slice. Verify the file exists — if not, halt and report. Record this path for use throughout this run.
- If absent or empty: verify `claude/cycles/<cycle_id>/stage4_backlog_slice.md` exists — if not, halt and report. Record this path for use throughout this run.

**Sprint backlog index (IMP-25):** Load `claude/cycles/<cycle_id>/sprint_backlog_index.json` if it exists. When `--epic` is specified, use the index to identify which ST items belong to the scoped EPIC and their `backlog_slice_refs` — read only those items from `sprint_backlog.md` rather than the full document. If the index does not exist: fall back to reading the full `sprint_backlog.md`.

### -1.2 Active Cycle Status Check (Hard Gate)

Read `.claude_current_state.json`:
- `status` must be `Sprint_Planning_Complete` (fresh run) or `Executing` (resuming an in-progress sprint).
- `sprint_sealed` must be `true`.
- If `status` is `Blocked`: halt — the cycle has unresolved escalations. Resolve them before executing.
- If `status` is anything other than `Sprint_Planning_Complete` or `Executing`: halt — Sprint Planning has not completed or the cycle is in an unexpected state. Check that `plan sprint` has been completed and sealed before invoking `run sprint`.

### -1.2A Non-Blocking SLA-Breach Advisory Surfacing (Advisory — not a hard gate)

At every `run sprint` invocation (fresh or resuming), regardless of reason: read `.claude_current_state.json.open_escalations`. `Deferred` records are in `deferred_escalations` and `Resolved` ones in `claude/escalations/resolved_archive.json`, which this step does not read. For each overdue entry (`disposition: Open`, `sla_due_utc` passed; `shared_standards.md` §4 Overdue escalations):
- Output an advisory notice (not a halt): `⚠ SLA-BREACHED ESCALATION (non-blocking) — <ESC-ID>: <summary> — breached <sla_due_utc>, owner <owning_authority>. Does not block this run; surfaced per shared_standards.md §16.4.1.`
- List every such entry found — do not stop at the first.
- Continue to STEP -1.3 regardless — this is advisory only.

If no such entries found: no output, continue silently.

A blocking escalation (`blocks_execution: true`) open for 72 hours also halts the run, per `shared_standards.md` §4 and §16.4.

### -1.3 Sprint Backlog Sealed (Hard Gate)

Verify `sprint_backlog.md`:
- Status field must be `Sealed`.
- Product Owner sign-off must be recorded — no `[AWAITING SIGN-OFF]` fields remaining.

If either condition fails: halt — Sprint Planning sign-off gate was not completed. Re-invoke `plan sprint` to resolve outstanding sign-off items before proceeding.

### -1.4 Backlog Slice Integrity

Verify the authoritative backlog slice file (identified in STEP -1.1):
- Contains at least one EPIC with `EPIC-xx` IDs.
- Each EPIC contains at least one story with `ST-xx` IDs.
- All IDs are unique within the slice.

If IDs are missing or duplicated: halt. Do not invent IDs.

### -1.5 Acceptance Criteria Check

Verify `sprint_backlog.md`:
- Each ST item in the sprint scope has acceptance criteria defined.

If any in-scope ST item lacks acceptance criteria:
- In `strict` mode: halt and report which items are missing criteria.
- In `standard` mode: flag as a blocker, classify the item as `delegated_decision`, and continue with remaining items.

### -1.6/-1.7 Common Preflight — Roles and Write Test
Apply `claude/system/shared/preflight_common.md` (sub-checks 2 and 3) with:
- required_roles: per Section 6 (Agent Integrity)
- write_test_path: claude/cycles/\<cycle_id\>/.write_test

---

## STEP 0 — Initialise Execution State (Hard Requirement; first write)

**Cleanup:** If `claude/cycles/<cycle_id>/.write_test` exists (left from STEP -1.7 on a previous interrupted run), delete it now before proceeding.

**Sealed-file integrity check (OA-01/CF-01 — Hard Gate):** At each EPIC session start, run:

```
git diff --name-only HEAD
git diff --name-only --cached
```

Check the output against sealed files for this cycle:
- `claude/cycles/<cycle_id>/stage4_backlog_slice.md`
- `claude/cycles/<cycle_id>/release_plan.md`
- `claude/cycles/<cycle_id>/state.json`
- Any amended backlog slice at `amended_backlog_slice_path` if present

If any sealed file appears in the diff output (staged or unstaged):

```
[HALT] Sealed file modified: {filename}. Do not modify sealed artefacts. Revert changes before proceeding.
```

This is a hard gate — no bypass. Revert the change and re-run STEP 0.

Create `claude/cycles/<cycle_id>/execution_state.json` on `main` if it does not exist. **One sprint-start commit (BLG-GOV-430):** commit it on `main` in the same `[GOVERNANCE]` commit that sets `.claude_current_state.json` `status: Executing` (`git commit -- <both files>`) and push; STEP 2 cuts every EPIC branch from that commit. `Executing` on `main` without the file fails `test_execution_state_path_file_exists` on every PR cut from `main`; `scripts/check_staged_state_path.py` (pre-commit) blocks that commit.

**Index-guided load (IMP-25):** If `sprint_backlog_index.json` was loaded in STEP -1.1 and `--epic` is scoped: use the index `backlog_slice_refs` for the scoped EPIC to read only the relevant AC entries from `stage4_backlog_slice.md`. Do not load the full backlog slice when the index provides the exact section anchors needed.

1. Parse the authoritative backlog slice (identified in STEP -1.1) to extract all EPIC and ST items in dependency order.
2. Record `backlog_slice_source` in `execution_state.json` — the exact file path used.
3. Cross-reference with `sprint_backlog.md` to confirm which items are in sprint scope.
4. For each ST item: classify (`autonomous` / `delegated_backend` / `delegated_frontend` / `delegated_qa` / `delegated_decision`) based on acceptance criteria and item type.
5. For each ST item: populate `spec_references` — the canonical spec file path(s) and section heading(s) this item implements:
   - `delegated_backend`: **mandatory** — must name the locked spec file and section before delegation proceeds (e.g., `["docs/specs/api_contracts/portfolio_endpoints.md#POST /portfolio/size"]`)
   - `delegated_frontend`: record the frontend spec file and page/component section (e.g., `["docs/specs/frontend/pages/positions.md#Position Entry Form"]`)
   - `autonomous`: record spec if one governs the work; leave `[]` only if purely infrastructural
   - `delegated_decision`: leave `[]` until resolved — populate when re-classified
   If a `delegated_backend` item has no lockable spec reference: classify as `delegated_decision` instead and surface to Head of Specs Team.
6. For each EPIC: check `tests/` and `tests/e2e/` for existing runnable test script files that exercise acceptance criteria for this EPIC's stories. Record found paths in `execution_state.json` EPIC `test_scenarios` field. If none: set `test_scenarios: []` — **always a bare empty array, never a descriptive string** (AUD-2026-08-21-009). Any manual-review rationale (e.g. "no application test suite affected — governance-only change") belongs in the `qa_evidence_EPIC-xx.md` "Test scenarios used" prose field instead, never smuggled into this JSON array. **Advisory (BLG-GOV-136):** `docs/testing/` paths are QA evidence artefacts (scenario description documents), not runnable test files — do not record `docs/testing/` paths in `test_scenarios`.

```yaml
# execution_state.json initial schema (∀ ST item at STEP 0):
epics.<EPIC-xx>.stories.<ST-xx>:
  status: not_started
  classification: autonomous|delegated_backend|delegated_frontend|delegated_qa|delegated_decision
  spec_references: []          # populate per rule above; [] only if purely infrastructural
  spec_reference_not_applicable: false          # set true only per STEP 3.1.A Case E (no governing spec, no new artefact)
  spec_reference_not_applicable_reason: null    # required one-line reason when spec_reference_not_applicable is true
  github_issue: null           # filled at STEP 1
  branch: null                 # filled at STEP 2
  deviations_filed: false
  acceptance_verified: false
  commit_sha: null
epics.<EPIC-xx>.test_scenarios: []   # populate with runnable test file paths from tests/ or tests/e2e/ only
execution_state.status: Running
backlog_slice_source: <authoritative slice path>

# global state update:
.claude_current_state.json.status: Executing
```

`Executing` is a valid intermediate status between `Sprint_Planning_Complete` and `Sprint_Complete`. It is documented in the guide's lifecycle table and cycle trigger table. Phase 4 (`run delivery verification`) may not be invoked while status is `Executing` — Phase 3 must complete and status must reach `Sprint_Complete` first.

If execution_state.json already exists: resume (do not reinitialise). Perform STEP 0 only for items with status `not_started`.

---

## STEP 1 — GitHub Issue Preflight

Issues are created by `sync gh` at the end of sprint planning (CLAUDE.md §4). This step verifies they exist and records their numbers.

For each ST item in the sprint scope:

1. Check `execution_state.json` for `github_issue` value.
2. If `null` or absent: search GitHub for an existing issue matching the ST ID and title.
3. If found: record the issue number in `execution_state.json`.
4. If not found: note as a process gap (`sync gh` was not run at planning seal), then create a minimal issue — Title: `[ST-xx] <title>`, Labels: `EPIC-xx` — and record the number. Do not halt.
5. Update `execution_state.json` with all issue numbers.

Before creating an issue for any story, run:
```
gh issue list --search "[ST-xx]" --state open --json number,title
```
replacing `ST-xx` with the actual story ID. If a matching open issue is returned: record the issue number in `execution_state.json` and skip `gh issue create`. Do not create duplicate issues.

---

## STEP 2 — Branch Preflight

For each EPIC in scope:

1. Check whether branch `exec/<cycle_id>/EPIC-xx` exists (local or remote).
2. If it does not exist: create it from the current `main` (after the STEP 0 sprint-start commit).
3. If it exists: verify it is based on `main` (or the declared base branch). If it has diverged: flag as a blocker, record in escalations, halt this EPIC (continue other EPICs).
4. Record branch name in `execution_state.json`.

---

## STEP 3 — Execution Loop (Per EPIC, Per ST Item)

```yaml
# commit format (mandatory ∀ commits on exec/** branches):
"[EPIC-xx][ST-xx] <imperative description>"
# two stories in one commit: "[EPIC-xx][ST-xx][ST-yy] <description>"
# governance_sync.yml parses this to close GitHub issues automatically
```

Work through EPICs in dependency order. Within each EPIC, work through ST items in dependency order.

### 3.1 For each ST item

#### 3.1.A If `autonomous`:

1. Execute the work defined in the acceptance criteria. **Test scenarios advisory (ST-13):** When tests are created as part of this work, populate `test_scenarios` in `execution_state.json` for the parent EPIC with the test file paths (e.g. `tests/test_screener_service.py`). This is non-blocking — story execution does not halt if the field is not updated immediately — but it must be populated before the EPIC-level QA evidence log is created at STEP 3.2.A. **Scoping rule (AUD-2026-05-21-003):** Only list spec files that contain at least one scenario directly exercising an acceptance criterion for this EPIC. Do not list shared utilities or spec files from other EPICs whose tests happen to run in the same suite.
2. **`spec_references` policy (SC-03):** populate it from this lookup.
   - **A — every story:** record only paths that exist on disk.
   - **B — the deliverable is a spec or doc:** the created or updated artefact's path (also in `delivery_note`).
   - **C — the only deliverable is a test file:** that file's path.
   - **D — the only deliverable is a CI, pipeline or tooling config:** the primary file changed.
   - **E — no governing spec and no new artefact that serves as one** (e.g. a correctness fix): `spec_references: []`, `spec_reference_not_applicable: true` and a one-line `spec_reference_not_applicable_reason`.
   - **Otherwise** the governing spec's path. `[]` is non-compliant outside Case E.

2a. **Local production build before a frontend commit (LL-v9.14-P3-03, applied v9.14 post-ship closure):** If the commit touches `src/**`, `package.json` or `package-lock.json`, run `CI=false npm run build` as its own command and commit only after it exits 0. Never chain the build with `git commit` or `git push` in one command: a chained command commits and pushes whether or not the build passed. Step 4d stays the backstop.
2b. **Local scenario-ID check before a test commit (LL-v9.16-P3-03, applied v9.16 post-ship closure):** If the commit adds or changes a file under `tests/e2e/`, run `python3 scripts/check_e2e_scenario_id_uniqueness.py` and commit only after it passes. CI Pytest runs the same check, so a collision found there costs a red run and an extra commit.
2c. **`commit-check` before every implementation commit (BLG-GOV-420, ST-22, v9.18):** before each commit that stages implementation code (Check 11's list: `backend/**/*.py` outside `tests/`, `src/**`, `.github/workflows/**`, `.env*`), run the `commit-check` skill and commit only when it passes. This includes **Check 11**: run `/code-review` on the staged diff (high for money, FX, data history, secrets or workflows; otherwise medium), fix or file every finding, and put the `Review:` and `Impact:` lines in the commit body. A test-only or docs-only commit still runs `commit-check`; Check 11 is then N/A.
3. Commit to the EPIC branch (format: see STEP 3 header schema).

> **PR-already-merged precondition (LL-v9.1-P3-01):** If this EPIC has already reached STEP 3.2.B (its PR is open), run `gh pr view <pr_number> --json state` immediately before this commit — not only at STEP 4's own merge flow. If `state = "MERGED"`, the branch is now inert: do not commit to it. Instead, apply the change directly to `main` (or queue it for the next EPIC branch/governance commit) and note the redirect in `execution_state.json`'s `process_notes` array.
>
> **Never amend a pushed commit (LL-v9.1-P3-02, LL-v9.2-P3-02):** a follow-up fix is always a **new** commit. After a failed `git commit` (e.g. rejected by the commit-msg hook), fix the cause and run a fresh `git commit`; `--amend` would rewrite the last pushed one. If `--amend` was used by mistake: `git reset --soft <original-sha>` and a fresh commit, never a force-push.

> **API performance baseline advisory (AUD-2026-06-22-006):** If this commit adds a new entry to `docs/reference/openapi.yaml`, also add a corresponding row to `docs/ops/api_performance_baseline.md` in the same commit. A hard CI gate in `quality_gate.yml` blocks the PR if it is missing. Applies to any story that adds a `## METHOD /path` heading to a file in `docs/specs/api_contracts/`.

> **Derived constants:** if this commit hardcodes a count or total that a script or scan can derive (e.g. the `SystemStatus.js` endpoint fallback, CLAUDE.md §2), re-derive it now, and again before opening the PR if `main` has moved. `git merge` cannot see a stale literal that matches on both branches.

4. Push to `exec/<cycle_id>/EPIC-xx`.
4a. **Commit SHA record (LL-v4.8-EX-01):** Immediately after push, run `git rev-parse HEAD` to obtain the pushed commit SHA. Write it to `execution_state.json` for this ST item: `epics.<EPIC-xx>.stories.<ST-xx>.commit_sha`. For batch commits covering multiple stories, write the same SHA to all covered story entries. Do not defer this write to sprint close. **One records commit per story (BLG-GOV-426):** finish steps 4b–12 first, then run `python3 scripts/write_story_records.py claude/cycles/<cycle_id> --done ST-xx --commit <sha>`. It writes the story state, the summary fields and the escalation mirror from `execution_state.json`. Commit them once, with that story's QA evidence row and delegation log entry: no separate commits for state, evidence or mirror. Stories delivered in one commit share one records commit. **State-only commits use explicit paths (LL-v9.16-P3-02, applied v9.16 post-ship closure):** commit a state-only update with explicit pathspecs (`git commit -- <state files>`), or first confirm that `git diff --cached --name-only` lists only the state files. A plain `git commit` also commits anything staged earlier.
4b. **`completed_utc` derivation (BLG-GOV-309, ST-20, v8.9):** In the same step as 4a, derive `completed_utc` from the pushed commit's own authored timestamp — run `git log -1 --format=%aI <sha>` (the SHA from 4a) and write that value, not an approximated or narrated wall-clock estimate. For batch commits covering multiple stories, the same authored timestamp applies to all covered story entries, same as the SHA.
4c. **Playwright conclusion before `done` (LL-v9.10-P3-03):** if the story adds or changes a spec under `tests/e2e/`, run `gh run list --branch exec/<cycle_id>/EPIC-xx --workflow playwright.yml --limit 1 --json headSha,conclusion,databaseId` and confirm `headSha` matches 4a's SHA. `success`: record the run ID in `notes`. `failure`: the story is not `done`. Pending: set `done` with a `ci_pending: <run id>` note, which STEP 3.2.A must clear before DoQ sign-off is requested.
4d. **Every other workflow for that SHA (LL-v9.12-P3-01):** also run `gh run list --branch exec/<cycle_id>/EPIC-xx --commit <sha> --json workflowName,conclusion,databaseId` and handle each result as in 4c. If the commit touches `backend/**` or `requirements*.txt`, `ci-tests.yml` must have concluded `success` before `done`. A local venv is not evidence; it may run a different Python.
4e. **Tag the `done` state commit (LL-v9.18-P3-04):** the commit that sets a story `done` carries that story's `[EPIC-xx][ST-xx]` tag, so `governance_sync.yml` sees `done` on a tagged commit and closes its issue.
4f. **Run a scheduled workflow once before `done` (LL-v9.18-P3-05):** a story that adds or changes a scheduled or `workflow_dispatch` workflow is `done` only after one `workflow_dispatch` run against its real target succeeds; record the run ID in the story notes. If the engine cannot reach the target, record that AC as staging-only with a backlog tracker.
5. `governance_sync.yml` closes the GitHub issue automatically on push.
6. Verify issue is closed (re-check after push).

```yaml
# state update after push:
epics.<EPIC-xx>.stories.<ST-xx>:
  status: done
  commit_sha: <pushed sha>
  completed_utc: <commit's own %aI authored timestamp — see 4b, not an estimate>
  acceptance_verified: true   # set once AC confirmed met
```
10. Deviation check: compare implementation against canonical spec.
    - If no deviation: set `deviations_filed = true` (meaning "deviation check completed; none found").
    - If a deviation exists: document it in the canonical spec per `claude/charter/document_lifecycle_guide.md` §9 (description, canonical requirement, priority P0–P3, target resolution release, owner, backlog reference). Set `deviations_filed = true` once filed. A P0 deviation blocks the merge gate — escalate immediately.
    - **Deviation type distinction (LL-v1.10-P4-2):** If the deviation is "endpoint/feature absent from spec" (the spec does not define this thing at all), file in `qa_evidence_EPIC-xx.md` and backlog only — the canonical spec is not the right home for an absence note. If the deviation is "implementation differs from what the spec requires" (the spec defines it, but the implementation diverges), file in the canonical spec as above.
    - **Intent check advisory (LL-v3.4-P3-03):** Before filing a deviation, verify implementation matches spec *intent*, not just literal draft wording. If spec and implementation agree on intent, record as an implementation note in `execution_state.json` notes only — do not file a deviation.
    - **Known Deviations section advisory (LL-v3.4-P3-04):** When filing a deviation in the canonical spec, also add a `## Known Deviations` section to that spec in the same commit if one does not already exist. This makes the deviation traceable directly from the spec and reduces Phase 4 verification overhead.

10a. **Deviations_filed atomic write (LL-v3.7-EX-01):** Immediately after step 10 deviation check: write `deviations_filed: true` to `execution_state.json` for this ST item. Do not defer this write to a later step or to sprint close.
    - **Same-step self-verification read-back (LL-v9.0-P3-01):** Immediately after making the write above, re-read `execution_state.json`'s `deviations_filed` field for this ST item back and confirm it now reads `true` before advancing to step 11.

    - **Resolving-commit deviation-closure discipline (LL-v9.0-P4-01, BLG-GOV-315):** If this story's work closes the root cause of a *pre-existing*, already-filed deviation (`DEV-*`, filed by a different story or a prior cycle — not one being newly filed by this step's own deviation check), the same commit must also update that deviation's own labelled Known Deviation fields (at minimum: Target resolution release / Status) in its canonical spec or supporting-document entry — not just add narrative evidence elsewhere in the document.
    - **Same rule for a recorded known false positive or known issue (BLG-GOV-423):** when the story's fix clears a row that a canonical spec or `docs/ops` record lists as a known false positive or known issue, the same commit marks that row resolved, naming the story and commit (`Resolved by ST-xx, this commit` where the SHA is not known yet), and changes nothing else in it. Precedent: ST-20 (v9.17) fixed the drift detector, but `docs/specs/data_model.md` §Drift Detector Triage still listed the case as a live false positive.

10b. **Backlog verify guidance (LL-v3.7-EX-02):** When filing a mandatory backlog item for a deferred staging AC (per `LL-v3.1-EX-01` or CLAUDE.md §2 frontend testing gate), verify the item appears in `claude/backlog/backlog.md` before closing the story (file read or grep check). A backlog item that was not persisted does not satisfy the gate.

11. **Sign-off gate:** If the item's seal condition in `sprint_backlog.md` names a required sign-off role: invoke agent-mediated sign-off per §5.3. Do not mark `acceptance_verified = true` until `sign_off_record.status = "cleared"`. Record outcome in `sign_off_record` in `execution_state.json`.

12. **Post-story test files check (OA-04 / ST-09):** If this story created any new test files (in `tests/` or `tests/e2e/`), populate `test_scenarios` in `execution_state.json` for the parent EPIC with those file paths **now**, before advancing to the next story. Do not defer this step to STEP 3.2.A. Only include spec files containing scenarios that exercise this EPIC's acceptance criteria — do not add cross-EPIC spec files.
    - **Roll-up backstop (LL-v8.4-P4-01, P4-01a; LL-v9.0-P4-02):** before sealing the EPIC, and again after any later edit to a story's `spec_references`, add to the EPIC's `test_scenarios` every real test file that a story's `spec_references` or the `qa_evidence_EPIC-xx.md` "Test scenarios used" line names and it lacks.

13. **Cross-spec selector check (LL-v3.2-P3-02, SC-06):** skip for governance-only and backend-only stories. If the story changes, removes or renames a DOM element, scan `tests/e2e/` for selectors that target it (ID, `data-testid`, role, class). If it adds text or controls shown on every page, or hides, collapses or moves visible text, also find unscoped `getByText`/`getByRole` locators that match that text. Run `python3 scripts/check_e2e_locator_collisions.py` on the staged diff (`commit-check` Check 13), and scope, update or explain each match in the same commit, before pushing.

**Pre-met path (LL-v2.4-P4-02):** if a prior sprint already met every AC, verify that on `main`, record the prior commit SHA, and still write the `qa_evidence_EPIC-xx.md` entry (what, how verified, DoQ sign-off) and run the deviation check.

**Reclassification backfill (CF-01):** when a story moves from `delegated_frontend` to `autonomous`, populate the EPIC's `test_scenarios` before its QA evidence entry and before STEP 3.2.A.

#### 3.1.B If `delegated_backend` or `delegated_frontend`:

1. Create or update the GitHub issue to `In Progress` with delegation note.
2. Create a delegation record in `delegation_log.md` (Section 11).
   - For `delegated_backend`: include spec reference and required layer(s) (router / service / database).
   - For `delegated_frontend`: include the complete implementation brief (all six sections). **New page route (AUD-2026-05-21-005):** If the story creates a new frontend page (new route), the delegation spec must additionally require: (a) `createPageUrl` map update in `pages.config.js` with the new route entry; (b) nav/sidebar registration if applicable. Explicitly state the target map key and value in the spec.
2a. **Workflow-viability pre-check (LL-v9.10-P3-01):** if the delegated action depends on a GitHub Actions workflow running, first run `gh run list --workflow <file> --limit 10 --json conclusion,createdAt` and record its last success (date, run ID) or "no success in last 10 runs" in the delegation record. With no recent success, find the cause first and make any prerequisite fix part of the same delegation.
3. Set item status to `blocked_backend` or `blocked_frontend` in `execution_state.json`. **`blocked_since_utc` derivation (BLG-GOV-309, ST-20, v8.9):** In the same write, record `blocked_since_utc` as the real current wall-clock time at the moment of this write — obtain it via a shell timestamp command (e.g. `date -u +%Y-%m-%dT%H:%M:%SZ`), not an approximated or narrated value.
4. Record `delegation_record_id` and `unblock_criteria` in the item.
5. Surface the delegation to the assigned role with:
   - Exactly what is needed (with spec reference or implementation brief)
   - The branch to commit to
   - The required commit format: `[EPIC-xx][ST-xx] <description>`
   - The issue number
6. **Continue to the next ST item.** Do not stall.

**In-session provisioning (LL-v8.2-P3-04, LL-v8.4-P3-01):** if the human supplies the blocking input in this same session, still write the delegation entry when the need is identified, then run Unblock detection at once. Close the entry as `"Unblocked in-session — <what>, <who>, same session as delegation"`. Every other check still applies, including the step 4a `commit_sha` record. (Appendix B §3.1.B.)

**Unblock detection (on resume):**
- Check whether a commit matching `[EPIC-xx][ST-xx]` has been pushed to the branch since delegation.
- If yes: transition item to `done`, verify acceptance criteria, update state.
  - Confirm `spec_references` is populated (fill now if missing — ask the assignee which spec section was implemented).
  - Check for deviations: if implementation diverges from the spec, file the deviation in the canonical spec before setting `deviations_filed = true`.
  - **Resolving-commit deviation-closure discipline applies here too (BLG-GOV-332):** if the assignee's commit closes the root cause of a *pre-existing*, already-filed deviation, the same commit must also update that deviation's own labelled Known Deviation fields in its canonical spec entry, per the rule at STEP 3.1.A step 10a (`LL-v9.0-P4-01`) — this delegated path is not exempt from that discipline merely because the commit was authored by the assignee rather than the engine.
  - **HARD GATE: Update the delegation log entry** (per `shared_standards.md §16.3`) — two-phase write: **(a) sign-off step:** set DEL record `status = "sign_off_cleared"` when sign-off is confirmed; **(b) push step:** set DEL record `commit_sha` when the commit SHA is recorded. Both sub-steps must complete before setting the DEL entry to terminal state `Unblocked`. Set item `status = done` in `execution_state.json` atomically with the `Unblocked` write. Do not advance to the next ST item until the delegation log entry is at terminal state `Unblocked` and execution_state item is `done`.
- If no: keep blocked and report status to user.

#### 3.1.C If `delegated_qa`:

1. Complete all autonomous work for the item.
2. Confirm `spec_references` is populated. Populate now if missing.
3. Commit and push per 3.1.A steps 3–9 (deviation check applies here too, including the Resolving-commit deviation-closure discipline at step 10a — BLG-GOV-332).
4. Set item status to `blocked_qa`.
5. Create `claude/cycles/<cycle_id>/qa_evidence_EPIC-xx.md` if it does not already exist (use the header and structure defined in Section 3.2.A). Then append an entry for this ST item:
   - ST item ID and title
   - Spec references (from `spec_references` field)
   - Acceptance criteria (from `sprint_backlog.md`)
   - Commit SHA
   - What was built (one paragraph)
   - Test scenarios to execute: list any from `execution_state.json.epics.EPIC-xx.test_scenarios`; if none, derive from spec + acceptance criteria
   - Open section for QA findings (Director of Quality fills this)
   - Open section for disposition (Pass / Pass with notes / Fail)
   - **Pending implementation note (LL-v2.2-EX-05):** If a test gap is identified in this delegated_qa item and the corresponding implementation story (e.g. the backend endpoint being tested) is not yet `done`, note "pending ST-xx completion" in the test scenarios field rather than flagging as a P1 gap. A test gap against an undelivered feature is expected — it is not a deviation; it becomes actionable once the implementation story ships.
6. Surface to Director of Quality:
   - Link to `qa_evidence_EPIC-xx.md`
   - The specific section for this ST item
   - How to signal sign-off (complete the disposition section + comment on PR)
7. Continue to next item.

**Unblock detection:** Check `qa_evidence_EPIC-xx.md` for completed disposition section AND PR comment from Director of Quality. If both present: transition to `done`, set `qa_signed_off = true` on the EPIC.

#### 3.1.D If `delegated_decision`:

1. Create an escalation record in `execution_escalations.md`.
2. Set item status to `blocked_decision`. Record `blocked_since_utc` per the clock rule in §3.1.B step 3.
3. Surface to the owning authority:
   - The decision required
   - The unblock criteria
   - The SLA (default: 24 hours for lifecycle; 72 hours for strategy)
4. Continue to next item.

**Answered in session:** if the authority rules in the same session, items 1 to 3 do not apply. Still append a `delegation_log.md` record in the story's records commit, closed as `Unblocked in-session` with the ruling and its date.

**SLA breach tracking:** Per `claude/system/shared_standards.md §16.4`.

**Unblock detection:** Check escalation record for Resolved or Accepted Risk disposition. If resolved: re-classify the item and resume under whichever of §3.1.A/§3.1.C applies, including step 10a if its resolving commit closes a pre-existing deviation. **HARD GATE: Update the delegation log entry** (per `shared_standards.md §16.3`) — two-phase write: **(a) sign-off step:** set DEL record `status = "sign_off_cleared"` when the escalation disposition is resolved; **(b) push step:** set DEL record `commit_sha` when the commit SHA is recorded. Set item `status = done` in `execution_state.json` atomically with the terminal `Unblocked` write. Do not advance to the next ST item until both are recorded.

### 3.2 EPIC Completion

An EPIC is `done` (not yet `merged`) when all of its ST items are `done`. **Then read `claude/system/execution_prompt_appendix.md` Part A, §3.2, before writing its QA evidence or opening its PR.** It is mandatory process:

- **3.2.A — Consolidate QA Evidence Log:** the consolidation block, the grading self-check, the frontend testing gate, the sign-off classes, and `qa_signed_off: true` in the same commit as the signed log.
- **3.2.B — Open PR:** the hard pre-PR checks (sign-off date, committed evidence, API baseline, secret scan, cross-EPIC commits), then the PR and its state record.

Once the PR is open, run `gh pr view <pr_number> --json state` before every later commit to the branch; if it is `MERGED`, commit on `main` instead.

---

## STEP 4 — Merge Gate (Hard Gate, Per EPIC)

**Full text: `claude/system/execution_prompt_appendix.md` Part A, STEP 4. Read it before evaluating, recording or acting on any merge, and at every resume while any EPIC is in `merge_gate.epics_pending`.** It is mandatory process, not background. It covers the resume and mid-session sync, the orphaned-commit check, the condition table, the steps after a merge (1, 3a0, 3a, 3c, 4), the `## Merge Gate Confirmations` section and the P1/P2 acceptance rows that `scripts/check_p1p2_acceptance.py` checks.

These hold even before it is read:
- **The engine may not self-approve a merge.** QA sign-off and Product Owner acceptance come from the human who holds the role.
- After recording a merge, commit the state on `main`, output the halt block and **stop**. Only a new `run sprint` resumes.

---

## ESCALATION HANDLING SUBROUTINE (Callable)

Trigger: whenever a step produces a blocker that cannot be resolved autonomously.

Create or append to: `claude/cycles/<cycle_id>/execution_escalations.md`

Escalation entry format, SLAs, append-only rule, and Accepted Risk constraints: `claude/system/shared_standards.md` §4.
Use `ESC-EXEC-YYYYMMDD-nn` as the ID prefix (to distinguish from Release Planning escalations which use `ESC-YYYYMMDD-nn`).

**Structural append-verification (BLG-GOV-168):** Apply the Structural Append-Verification Procedure per `shared_standards.md §7.1` at every append (count before/after, confirm exactly +1, confirm no prior entry text changed — halt on either failure).

After processing escalations: update `execution_state.json.open_escalations`.

**Global state mirror (LL-v9.11-P3-02, applied v9.11 post-ship closure):** when an `ESC-EXEC-*` record is filed, also write it to `.claude_current_state.json.open_escalations.<ESC-ID>` with `cycle`, `summary`, `trigger_type`, `owning_authority`, `raised_utc`, `sla_due_utc`, `blocks_execution` and `disposition`. It goes into the story's records commit (step 4a). If the escalation blocks the story, or is still `Open` when that commit is made, commit the entry to `main` in the same session (run the step 4a script without `--done`), so that STEP -1.2A and `.github/workflows/escalation-sla-reminder.yml` can see it. When the escalation resolves, update the same entry's `disposition`, add `resolved_utc`, `resolved_by` and `resolution_summary`, and run `python3 scripts/archive_resolved_escalations.py` in the same commit. It moves the record to the resolved archive (BLG-GOV-424).

If any escalations remain `Open` with `Blocks execution: Yes`: set cycle status to `Blocked` and output the halt report per `claude/system/shared_standards.md` §5.

---

## STEPS 5–8 — Sprint Close, Global State, Seal, Commit

**Full text: `claude/system/execution_prompt_appendix.md` Part A. Read it before the first write of any of these steps.** They are mandatory and run in this order, on `main`, only when every EPIC has merged:

- **STEP 5 — Sprint Close (All EPICs Merged):** 5.0 Delegation Log Outcome Check; 5.0A `pr_status` Pre-Seal Sync; 5.1 Close Reconciliation (with STEP 5.1.B, the System Status Report integrity advisory); 5.2 Items Returned to Backlog; 5.3 Sprint Close Record; 5.3A System Status Report Update; 5.4 Lessons Learnt
- **STEP 6 — Global State Update (Hard Requirement)**
- **STEP 7 — Seal Execution Record (Hard Gate)**
- **STEP 8 — Commit & Push Cycle Artefacts**

---

## 12. Completion Condition

The run is complete only if:

- `execution_state.json.status = Sealed`
- All in-scope ST items have a recorded outcome (`done`, `merged`, or `returned_to_backlog`)
- All `done` ST items have `spec_references` populated — exemption: items with `spec_reference_not_applicable: true` (LL-v2.2-EX-04; structured field per STEP 3.1.A Case E, added v3.55) are exempt and must **not** be flagged as traceability gaps. Legacy records predating this field are exempt if `notes` contains "no prior spec applicable".
- All `done` ST items have `deviations_filed = true`
- One `qa_evidence_EPIC-xx.md` exists per merged EPIC, with consolidation block complete
- `docs/System_status_report.md` updated with this sprint's section
- `sprint_close.md` exists, is lifecycle-compliant, and includes verification readiness statement
- `lessons_learnt_cycle.md` Phase 3 section appended (idempotency guard applied)
- `.claude_current_state.json` updated to `Sprint_Complete`
- No open escalations with `Blocks execution: Yes`
- STEP 8 commit complete (or commit manifest produced)

---

## 13. Governance Invariants

→ Apply `claude/system/shared/governance_preamble.md §Invariants` (system-wide) and `claude/system/invariants.md`. Phase-specific additions:

**Ambiguity definition:** An item is *ambiguous* when its acceptance criteria, EPIC assignment, spec reference, or delegation classification cannot be determined without an authority decision. Ambiguous items must be classified `delegated_decision` and escalated — never silently assumed or guessed. This applies in both `strict` and `standard` modes.

- **Gate evidence requirement.** Any hard gate status change in `current_roadmap.md` (marking a gate as "complete") must reference the evidence artefact that cleared it (PoG Gate ID, decision record path, or verifiable session output reference). No artefact → gate stays "pending"; record in escalations.md.
- **No scope change.** The backlog slice is sealed. The engine executes what is there.
- **No strategy boundary decisions.** The Strategy Rules owner decides; the engine surfaces and parks.
- **Delegation is explicit and tracked.** No silent assumptions about human completion.
- **Director of Quality sign-off is required on every EPIC before merge**, regardless of timeline.
- **Backend commits for delegated_frontend items must land on the EPIC branch.** Backend commits tightly coupled to a `delegated_frontend` story must be committed to that story's EPIC branch, not directly to `main`, unless the PMO Lead explicitly authorises a direct-to-main path in writing. Violation must be documented in the QA evidence log. Reference: DEV-EPIC02-ST05-02 (LL-v2.2-EX-03).

---

## 14. Playwright Test Authoring Standard

Moved to `claude/system/shared_standards.md §18` (BLG-GOV-123, v6.8 ST-16). Apply that standard whenever this routine writes or updates Playwright tests.

---

## Change Log

See: [`claude/system/changelogs/execution_prompt_changelog.md`](changelogs/execution_prompt_changelog.md)
