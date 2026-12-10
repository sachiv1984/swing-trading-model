**Owner:** Head of Specs Team
**Status:** Active
**Version:** 1.13
**Last Updated:** 2026-12-10 (post-ship closure `2026-11-18__release-v9.18` STEP 8 — STEP 2.2 fifth pre-approval check: every caller of a changed shared function, endpoint or field (LL-v9.18-P3-06); gate record Callers table); prior — 2026-11-23 (ST-18, EPIC-04, v9.18, BLG-GOV-422 — STEP 2.2 pre-approval checks: data source, writers, worked examples with time boundaries, dependent states; gate record template section); prior — 2026-10-08 (ST-35, EPIC-06, v9.11, BLG-GOV-359 — §13 pre-check cites every §13 clause naming the feature's subject, per release_planning_prompt.md STEP 4); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Team Charter:** claude/charter/team_charter.md

---

# Design Gate Engine — Governance Prompt

(UX/Design Review Between Release Planning and Sprint Planning)

---

## 1. Purpose

This engine runs between Release Planning (Phase 1B) and Sprint Planning (Phase 2). It classifies each sprint item by design requirement, routes items needing UX work through a structured review, and produces a gate record that Sprint Planning uses as a pre-condition. It does not change sprint scope, author canonical specifications, or replace Sprint Planning — it gates it.

---

## 2. Invocation Rule (Hard Gate)

This routine executes ONLY when the user issues:

```
run design-gate --cycle "<cycle_id>" [--dry-run]
```

Rules:
- Invocation must start with `run design-gate` (case-insensitive).
- `--cycle` is required and must match an active cycle in `claude/cycles/`.
- `--dry-run`: produces the classification table and gap list without writing any files, updating state, or gating Sprint Planning. Run exits after STEP 1 — no gate record, no state update, no commit.
- If invocation is not exact, do not run. Treat as conversational.

Apply the Lifecycle Guard (valid from-states: `Release_Planning_Complete`) per `claude/system/shared_standards.md §10` before executing any step.

**Pre-condition (Hard Gate):** Phase 1B must be complete and `sprint_sealed = false`. If Sprint Planning is already sealed, flag as process deviation — this engine may not run.

**Who issues this command:** PMO Lead, after Release Planning Publish Gate is passed and before issuing `plan sprint`.

---

## 3. Canonical Governance Sources (Non-Negotiable)

Canonical governance stack: per `claude/system/shared/governance_stack.md`. This routine may not override any entry in that stack.

---

## 4. Required Roles

| Role | Function |
|------|----------|
| Head of UX & Design | Reviews and approves design artefacts; classifies design requirement per item |
| Product Owner | Confirms design-not-applicable classifications for borderline items; approves all design artefacts |
| Frontend Specs & UX Documentation Owner | Updates `docs/specs/frontend/pages/` based on approved designs |
| Head of Specs Team | Confirms frontend spec versions are updated and compliant |
| PMO Lead | Runs the engine; records outcomes; updates global state |
| Facilitator | Enforces gate; blocks Sprint Planning if gate not cleared |

---

## 5. Write Scope Restriction (Hard Gate)

During this routine you may write only to:

- `claude/cycles/<cycle_id>/design_gate.md` (create)
- `claude/cycles/<cycle_id>/state.json` (additive write only — do not overwrite unrelated fields)
- `docs/specs/frontend/pages/` (Head of Specs Team and Frontend Specs owner only)
- `.claude_current_state.json` (additive write only, restricted to `design_gate_status`, `design_gate_record`, `design_gate_completed_utc`, and — only when `design_gate_status = Passed` — `status` set to exactly `"Design_Gate_Passed"` — STEP 5 mirror + schema-defined transition write; no other field in this file may be touched — BLG-GOV-190)

You must **not** modify `claude/cycles/<cycle_id>/stage4_backlog_slice.md`, any roadmap or backlog document, or any canonical spec beyond approved frontend spec updates. Violation → halt.

**`--dry-run`:** no files written, no state updated.

---

## 6. Design Requirement Classification

| Classification | Criteria |
|----------------|----------|
| **Design Required** | User-facing UI change (new component, modified layout, new page, changed interaction flow, new data displayed) |
| **Design Pre-Approved** | Purely backend/infrastructure/spec debt with no UI change; or frontend spec already updated in a prior cycle and confirmed unchanged |
| **Design Not Applicable** | Purely technical (CI/CD, database migration, logging, observability) with no user-visible effect |

**Motion/timing-sensitive interactions (BLG-FE-131, ST-25, EPIC-05, v8.2):** Chart transition animations, tooltip delay timing, loading-state debounce/throttle windows, and other motion- or timing-sensitive interaction behaviour are always **Design Required**, even when no new component or layout change is involved. These previously fell through the cracks between "visual rendering" (covered by Design Required's layout criteria) and "interaction flow" (also nominally covered, but easy to wave through as a pure-code timing tweak with no design artefact). Treat any change to an existing motion/timing parameter (easing curve, animation duration, debounce/throttle interval, delay-before-show threshold) the same as a new interaction flow for classification purposes — it is not eligible for Design Pre-Approved on the basis of "no layout change" alone.

**Default:** When in doubt, classify as Design Required. Head of UX & Design may downgrade with explicit confirmation.

---

## Mandatory End-to-End Process

---

## STEP -1 — Preflight Gate (Hard Gate)

Verify all of the following are present and valid:

- `claude/charter/team_charter.md`
- `claude/charter/document_lifecycle_guide.md`
- `claude/cycles/<cycle_id>/stage4_backlog_slice.md`
- `claude/cycles/<cycle_id>/state.json` with `sprint_sealed = false`
- Agent files: `claude/agents/head_of_ux_&_design.md` (or equivalent), `claude/agents/frontend_specs_ux_documentation_owner.md`

Check `design_gate_status` in `state.json`:
- `not_started` (default set by Release Planning Engine at STEP 0): proceed normally
- `Passed`: already cleared — confirm with PMO Lead before re-running
- `Blocked`: prior run left items unresolved — proceed to clear blocked items
- Field absent or other value: treat as `not_started`

If `sprint_sealed = true`: halt. Design gate was bypassed. Record as process deviation in escalations.

**`--dry-run`:** preflight runs normally. If preflight fails, report and stop.

---

## STEP 0 — Load Sprint Backlog Slice

Load `claude/cycles/<cycle_id>/stage4_backlog_slice.md`. Extract all sprint items.

---

## STEP 1 — Classify Each Item

For each item, apply §6 classification rules. Present to Head of UX & Design for confirmation.

Produce classification table:

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|

For disagreements between Product Owner and Head of UX & Design: default to **Design Required** unless Product Owner explicitly accepts a lower classification. Record the decision.

For items classified **Design Pre-Approved**: record the current spec version in the Frontend Spec column — Sprint Planning uses this as the locked spec reference. No further step required for these items.

**Mandatory §13 boundary pre-check for AI-calling proposals (ST-16, EPIC-03, v8.2, BLG-GOV-281):** For every item — regardless of Design Required/Pre-Approved classification — that introduces or extends a call to an AI provider (Gemini, Claude API, or any other LLM/inference service), check whether a §13 review decision record already exists and covers this proposal (`docs/product/decisions/decisions--*--*-section13-review.md`, or a named pre-assessment such as `docs/product/decisions/arc6_ps03_section13_preassessment.md`).
- **If a covering §13 review already exists and PASSed:** record its path in the classification table's Rationale column. No further action required at this gate.
- **If no covering §13 review exists:** the item cannot proceed past this gate as Design Pre-Approved or Design Required with design work starting immediately. Record `Gate Status: §13 PRE-CHECK REQUIRED` in the classification table and flag to Strategy Rules & System Intent Owner and Product Owner. Per `execution_prompt.md` §5.1's §13 gate story pattern (LL-v3.5-SP-01), the §13 review itself should be scoped as a `delegated_decision` gate story ahead of any implementation stories for this item — this design gate does not perform the §13 review itself, it only detects that one is required and blocks silent design/implementation start without one.
- **Clause citation (ST-35, BLG-GOV-359, v9.11):** any AC this pre-check creates or restates for the §13 determination (an addendum correction or a gate story) cites every `strategy_rules.md` §13 clause that names the feature's subject, per `release_planning_prompt.md` STEP 4's §13 clause-citation rule — not only §13.2's prediction test.
- Rationale: catches the AI-boundary question at design-gate time (before design or implementation effort is spent) rather than only being caught later at sprint execution kickoff, which was the gap this story closes.

**`--dry-run` exit:** output the classification table (including any §13 pre-check flags) and any identified gaps (items with no existing artefact, likely blockers). Stop here.

---

## STEP 2 — Design Required Items: Artefact Review

For each item classified as **Design Required**:

### 2.1 Check for existing design artefacts

- If yes: Head of UX & Design reviews and confirms artefact is current and approved
- If no: proceed to STEP 2.2

### 2.2 Design work (if needed)

Head of UX & Design produces:
- Wireframe or interaction specification (filed at `docs/design/<cycle_id>/<item-slug>/`)
- UX decision record covering layout, states, interactions, edge cases

Constraints:
- Must not contradict `strategy_rules.md §13`
- Analytics/metrics features must align with canonical metric definitions
- **Any item introducing a new AI-calling endpoint (backend or frontend) must complete the mandatory security review checklist at `docs/specs/security/ai_endpoint_security_checklist.md` (rate limiting, cost gating, prompt-injection awareness) before its design artefact is approved (ST-05, BLG-SEC-23, EPIC-02, v8.0).**
- These artefacts become authoritative for STEP 3 spec updates

**Pre-approval checks (BLG-GOV-422, ST-18, v9.18).** Before STEP 2.3, run these five checks on every Design Required item's artefact, whether it is new under this step or confirmed under STEP 2.1. Record each in the gate record's `## Pre-Approval Checks` section (STEP 4). A gap is closed before the gate passes, by a story in the slice or by a change to the artefact or spec. If no story in the slice covers it, raise an amendment cycle (`amend cycle`) or change the artefact or spec; use the §4.1 addendum only for a correction within an item's existing scope. Filing a backlog item does not close a gap. A gap still open blocks the item.
1. **Data source.** For every field a new or changed view displays, name the endpoint and quote the contract line (`docs/specs/api_contracts/`) showing that the endpoint returns the field for the whole population the view lists. A filter in the contract ("returns positions with `grace_days_remaining <= 2`") that is narrower than the view's list is a gap.
2. **Writers.** For any claim in the artefact or the spec it relies on that a field is "written by X", or that "only X does Y", grep every writer of that field or behaviour in `backend/` (including migrations), `scripts/`, scheduled workflows in `.github/workflows/` and `src/`, and cite each as `file:line`. A claim that a grep contradicts is a gap.
3. **Worked examples.** For any value displayed on two or more surfaces, or any rule with a threshold, write a table: one row per boundary input (for example 0, 1, 2 and null days; true, false and null flags; a value exactly at the threshold) and one column per surface, giving the exact text each surface shows. List every surface that shows the value, not only the ones the item changes. For any date, window or "latest" rule, add rows for **time boundaries**: stale data (no event for a week), a quiet day, a weekend, UTC midnight, and the latest row closing or disappearing. Name the source of any run date or "latest" date the rule uses; if no endpoint returns it, that is a gap. Two surfaces that disagree on one row are a gap.
4. **Dependent states.** For any rule that depends on another component's state ("active when X would render", "shown while Y is open"), list every state of X and the rule's result in each.
5. **Callers (LL-v9.18-P3-06).** For any shared function, endpoint or stored field the design changes, grep `src/` and `backend/` for every caller and cite each as `file:line`. Cover each caller in the design, or name a backlog item for it; an unlisted caller is a gap. (At v9.18, ST-33 changed `get_earnings()` and review found three callers the design never looked at.)

### 2.3 Product Owner approval

Product Owner reviews and approves all artefacts before STEP 3. One item may not block others.

---

## STEP 3 — Frontend Spec Updates

For each **Design Required** item (approved artefacts in hand):

Frontend Specs & UX Documentation Owner updates the relevant `docs/specs/frontend/pages/*.md` spec. Head of Specs Team confirms lifecycle compliance (correct class, version increment, Last Updated).

**Hard rule:** No Design Required item may proceed to Sprint Planning until its frontend spec is updated and confirmed compliant.

Record updated spec path and version in the Classification Summary table.

---

## STEP 4 — Produce Design Gate Record

Write: `claude/cycles/<cycle_id>/design_gate.md`

```markdown
**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** <date>
**Cycle:** <cycle_id>

# Design Gate Record — <cycle_id>

## Gate Status: PASSED | BLOCKED

Completed: <date>
PMO Lead: confirmed
Head of UX & Design: confirmed
Product Owner: confirmed

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| <id> | <title> | Design Required | <rationale> | `docs/design/...` | `docs/specs/frontend/pages/x.md` vX.Y | ✅ Cleared | Head of UX & Design |
| <id> | <title> | Design Not Applicable | <rationale> | N/A | N/A | ✅ Cleared | Head of UX & Design |
| <id> | <title> | Design Required | <rationale> | PENDING | Not updated | ❌ Blocked | — |

## Blocked Items (if any)

| Item ID | Blocker | Owner | Required by |
|---------|---------|-------|-------------|
| <id> | Frontend spec not updated | Frontend Specs owner | Before plan sprint |

## Pre-Approval Checks

One block per Design Required item (STEP 2.2). Write "None in scope" under a heading only with the reason.

### <id> — <title>

**Data sources**

| Field shown | View and the population it lists | Endpoint | Contract line (quoted) | Whole population? | How the gap is closed |
|-------------|----------------------------------|----------|------------------------|-------------------|-----------------------|

**Writers**

| Claim ("written by X", "only X does Y") | Writers found (`file:line`) | Claim holds? | How the gap is closed |
|-----------------------------------------|-----------------------------|--------------|-----------------------|

**Worked examples** — <value or rule>; run-date source: <endpoint and field, or "none — gap">

| Input | <surface 1> | <surface 2> | … |
|-------|-------------|-------------|---|
| <each boundary input: the threshold value, one either side, 0, null> (one row each) | | | |
| Stale data · quiet day · weekend · UTC midnight · latest row closes (one row each) | | | |

**Dependent states**

| Rule | Depends on | State of the dependency | Rule result |
|------|------------|-------------------------|-------------|

**Callers**

| Changed function, endpoint or field | Callers found (`file:line`) | Covered in design, or backlog item |
|-------------------------------------|-----------------------------|------------------------------------|

## Notes

<Any process notes, disagreements, or escalations>
```

**Gate status rules:**
- **PASSED**: all Design Required items have approved artefacts and updated specs, and every STEP 2.2 pre-approval check gap is closed by a story in the slice or an artefact or spec change; all items classified
- **BLOCKED**: one or more Design Required items have no approved artefact or unupdated spec, or a STEP 2.2 pre-approval check gap not closed by a story in the slice or an artefact or spec change

### 4.1 Post-Gate-Correction Addendum Mechanism (ST-20, EPIC-04, v9.2, BLG-GOV-287)

`claude/cycles/<cycle_id>/stage4_backlog_slice.md` is sealed once the design gate begins (`execution_prompt.md` §4 write-scope rules; `CLAUDE.md` §2 "Never modify sealed artefacts"). If this gate's own classification or §13 pre-check work surfaces a correction that would otherwise require editing the sealed slice — e.g. an acceptance-criteria clarification the design review revealed was ambiguous, a scope note the Head of UX & Design flagged as missing, or a `Gate Status: §13 PRE-CHECK REQUIRED` flag that changes an item's effective scope — do **not** edit `stage4_backlog_slice.md` directly.

**Mechanism:** create or append to `claude/cycles/<cycle_id>/stage4_backlog_slice_addendum.md` (Class 4, append-only, Owner: PMO Lead):

```markdown
**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** <cycle_id>

# Post-Gate-Correction Addendum — <cycle_id>

Corrections below are additive to the sealed `stage4_backlog_slice.md` — they do not replace or edit its content. Sprint Planning and Sprint Execution must read both files together as the combined authoritative scope.

## <Item ID> — <one-line correction summary>
**Found at:** Design Gate STEP <n>
**Correction:** <what changed and why>
**Date:** <date>
```

- Cross-reference the addendum's existence (path + item count) in `design_gate.md`'s own `## Notes` section, so a reader of the gate record knows to also check the addendum.
- Sprint Planning (`sprint_planning_prompt.md`) and Sprint Execution (`execution_prompt.md`) must check for this addendum's existence alongside the sealed slice at their own STEP -1.1-equivalent preflight, the same way `amended_backlog_slice_path` is already checked — treat a present addendum the same way: authoritative, additive, non-optional to read.
- This mechanism does not apply to actual scope changes (adding/removing items, changing priority) — those remain out of the design gate's authority and require an amendment cycle (`amend cycle`) or the next `run roadmap`/`plan release`. The addendum is for corrections *within* an item's existing scope that the sealed document did not capture precisely enough, not for scope changes.

**Sign-off:** Head of Specs Team — Approved. Append-only-addendum-alongside-the-seal is the right shape here — it preserves the seal's integrity (never edited) while giving the design gate a governed path for the kind of small, in-scope correction that design review legitimately surfaces and that would otherwise have no home. The explicit non-scope-change boundary (last bullet) correctly keeps this narrow. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-08.

---

## STEP 5 — Update Global State

Update `claude/cycles/<cycle_id>/state.json` — additive write only:

```json
{
  "design_gate_status": "Passed | Blocked",
  "design_gate_completed_utc": "<ISO-8601>",
  "design_gate_record": "claude/cycles/<cycle_id>/design_gate.md",
  "sprint_planning_pre_condition": "design_gate_status == Passed"
}
```

**State lifecycle for `design_gate_status`:**
- `not_started` → set by Release Planning Engine at STEP 0
- `Blocked` → set here if one or more items unresolved
- `Passed` → set here when all Design Required items cleared; unlocks Sprint Planning

If **Blocked**: do not set `sprint_planning_pre_condition` to true; record blocked items in `claude/cycles/<cycle_id>/escalations.md`.

**Root state pointer mirror (BLG-GOV-190 — additive only):** Immediately after the cycle-level `state.json` write above, mirror the same three values into `.claude_current_state.json`:

```json
{
  "design_gate_status": "Passed | Blocked",
  "design_gate_record": "claude/cycles/<cycle_id>/design_gate.md",
  "design_gate_completed_utc": "<ISO-8601>"
}
```

Do not touch `design_gate_bypass_authority` or `design_gate_bypass_reason` here — those remain outside this routine's write scope.

**Root state pointer transition (lifecycle_schema.json — completion signal):** `lifecycle_schema.json` defines the transition `Release_Planning_Complete → Design_Gate_Passed`, owned by this engine (`run design-gate`), with completion signal `design_gate_status = Passed AND design_gate.md present`. This is the only permitted `status` write in this routine's scope:

- **If `design_gate_status = Passed`:** also set `.claude_current_state.json` `status: "Design_Gate_Passed"`.
- **If `design_gate_status = Blocked`:** do **not** write `status` — the schema defines no transition out of `Release_Planning_Complete` for a blocked gate, so the root pointer correctly stays at `Release_Planning_Complete` until the gate is cleared and re-run.

Before writing `status`, confirm the value in `.claude_current_state.json` has not changed since STEP -1 (per `shared_standards.md` §10.3) — if it has, halt with an `ESC-YYYYMMDD-nn` (Lifecycle trigger) rather than overwriting.

This closes the root cause of the drift: previously the cycle-level gate record showed `Passed` but the root pointer never advanced past `Release_Planning_Complete`, which caused `sprint_planning_prompt.md` STEP -1.3's bypass audit to treat every design-gate-required cycle as if the gate had been skipped, even when it had genuinely passed. With this transition correctly written, entry from `Release_Planning_Complete` at Sprint Planning now unambiguously means the gate was not run or not passed — the bypass audit's existing logic requires no change.

---

## STEP 6 — Commit

**Skip if `--dry-run`.**

```
git add claude/cycles/<cycle_id>/design_gate.md
git add claude/cycles/<cycle_id>/state.json
git add .claude_current_state.json
git add docs/design/<cycle_id>/
git add docs/specs/frontend/pages/  (only files updated this run)
git commit -m "[GOVERNANCE] Design gate: <cycle_id> — <n> items cleared, <n> blocked"
git push origin <current-branch>
```

If git operations unavailable: output exact files and commit message. Mark as "Ready to commit."

**Governance file edit check:** Before committing, if any §6-governed file (per OPERATIONAL_GUIDE.md §14) was modified — including frontend spec files updated in STEP 3 — append one entry per file to `claude/system/prompt_change_log.md`: `| date | filename | vOLD→vNEW | summary | authority |`.

---

## 7. Completion Condition

The run is complete when:

- All items classified
- All Design Required items have approved artefacts and updated specs, or recorded as blocked
- Design gate record written
- Global state updated (`design_gate_status = Passed | Blocked`) in both the cycle-level `state.json` and, additively, in `.claude_current_state.json` (BLG-GOV-190); when `Passed`, `.claude_current_state.json` `status` also advanced to `Design_Gate_Passed` per `lifecycle_schema.json`'s defined transition
- Commit complete (or commit manifest produced)

**`--dry-run`:** classification table produced, gap summary output. No files written. Run complete.

Sprint Planning (`plan sprint`) may only be issued when `design_gate_status = Passed`.

---

## Change Log

See: [`claude/system/changelogs/design_gate_changelog.md`](changelogs/design_gate_changelog.md)
