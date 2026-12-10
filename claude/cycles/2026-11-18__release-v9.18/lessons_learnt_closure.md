Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-10 (created)
Cycle: 2026-11-18__release-v9.18

---

# Lessons Learnt — Post-Ship Closure

Feature / Trigger: v9.18 — Site Structure & Usability, Phase 4 (stages 1–2) and first-time-right
Run: 2026-11-18__release-v9.18
Reviewed by: PMO Lead
Date filed: 2026-12-10
Prior cycle checked: 2026-11-11__release-v9.17

**Prior-cycle reconciliation (§3.7, AUD-2026-10-08-004).** The v9.17 closure's Outstanding deferred patches table had 3 rows. Each was checked by patch ID against `prompt_change_log.md` and the named target file:
1. `LL-v9.17-P3-01` (b), scripted locator-collision check (`BLG-QA-268`): **Applied** by v9.18 ST-21 (`scripts/check_e2e_locator_collisions.py`, `commit-check` Check 13, `execution_prompt.md` v3.96).
2. `LL-v9.17-P3-02`, design gate premise checks (`BLG-GOV-422`): **Applied** by v9.18 ST-18 (`design_gate_prompt.md` v1.12). Its first scope gap (`LL-v9.18-P3-06`) is applied in this run as v1.13.
3. `LL-v9.17-P3-03`, visual baseline push (`BLG-OPS-220`): **Applied** by v9.18 ST-34 (`b6f03ef4`).

The v9.17 closure's two friction items (`LL-v9.17-Closure-01`, spec registry check; `LL-v9.17-Closure-02`, roadmap header label) did not recur: `check_specs_index_freshness.py` passed at STEP 7.2, and the roadmap header kept its label.

---

## What worked well

- **STEP 3.1 was mechanical.** Every one of the 40 stories had a single `**Source:**` item in the slice. 37 banners were written by script from `execution_state.json` (EPIC, PR, story commit). Two trackers (`BLG-OPS-217`, `BLG-GOV-378`) were already bannered at sprint close and `BLG-QA-276` before verification. Only `BLG-GOV-421` stayed open under case (i), and the v9.17 remainder-estimate rule (`LL-v9.17-Release-02`) applied from the start this time.
- **The size budget held without a baseline raise (`BLG-GOV-421` AC 3, first live use).** Seven immediate patches went into four prompts. `execution_prompt.md` (−110 bytes) and `post_ship_closure.md` (−271 bytes) each moved one rationale passage to their changelog, verbatim. `check_prompt_size_budget.py` passes and `scripts/prompt_size_baseline.json` is unchanged.
- **No STEP 5 routing.** Both `DEV-*` records had complete Known Deviations entries in all three affected specs at verification.
- **A TSG entry closed by a shipped story.** ST-38 shipped `BLG-QA-226`, so the STEP 7.3 sweep resolved TSG-v9.12-02, the first TSG resolution since the sweep became mandatory reporting.

---

## Friction Log

### Friction Item 1

**Classification:**
- Type B — Semantic Mismatch: The same concept was named or interpreted differently across documents or roles

**Recurrence:** No

**What happened:**
STEP 8 files deferred actions "via `/backlog-add`" without stopping (CLAUDE.md §5: governed routines proceed without confirmation unless a hard gate fires). The `backlog-add` skill's Step 3 says to show every draft to the user for confirmation before writing. This run followed the routine and wrote `BLG-GOV-432` and `BLG-GOV-433` without a confirmation stop, and lists them in the closure output for the user to review.

**Where in the routine:**
STEP 8 — deferred actions filed via `/backlog-add`

**Root cause:**
naming inconsistency

**Blast radius analysis:**
- What would have propagated: either a governed routine that stops mid-run for a non-gate question, or a skill rule silently skipped
- When it would have surfaced: every closure, rebalance or sprint that files a backlog item
- Recovery cost if uncaught: low (single file fix)

**Process patch:**

→ Deferred patch (cannot apply this run):
  - File: `.claude/skills/backlog-add/SKILL.md`
  - Section: Step 3
  - Change required: when the skill is invoked from a governed routine (`run post-ship`, `run roadmap`, `run sprint`, `run delivery verification`), write the items without a confirmation stop and list them in the routine's output; keep the confirmation stop for direct requests.
  - Owner: Head of Specs Team (with the user, who owns the confirmation preference)
  - Target: next edit to the `backlog-add` skill (closure record §6 row 8)

### Friction Item 2

**Classification:**
- Type A — Governance Drift: A documented rule or header requirement was ignored or missed

**Recurrence:** No

**What happened:**
The governance-drift check's §14 extraction, run as a pattern match on `| <label> | \`<path>\` v<version> |`, missed the Roadmap Engine Source row, whose cell continues after the version (`v9.38 (+ \`roadmap_prompt_appendix.md\`)`). Step 3 then reported `roadmap_prompt.md` as UNTRACKED although §14 tracks it at the right version. Caught by reading the row before acting.

**Where in the routine:**
STEP 8 — CLAUDE.md §6 checklist, governance-drift check

**Root cause:**
template omission

**Blast radius analysis:**
- What would have propagated: a false UNTRACKED finding, and possibly a duplicate §14 row added to "fix" it
- When it would have surfaced: next governance-drift run
- Recovery cost if uncaught: low (single file fix)

**Process patch:**

→ Immediate patch applied this run:
  - File: `.claude/skills/lessons_learnt.md`
  - Section: `### governance-drift`
  - Change: lesson row added — match `` `<path>` v<version> `` anywhere in a §14 cell, and grep §14 for the file name before reporting UNTRACKED.
  - Version: not versioned (append-only lessons table)
  - Confirmed by: Head of Specs Team
  - Prompt change log entry: Not applicable (skill lessons file, not a Class 6 prompt)

---

## Recurrence Escalations

None. Phase 3's two scope-gap recurrences (`LL-v9.18-P3-01` against `LL-v9.17-P3-04`, `LL-v9.18-P3-06` against `LL-v9.17-P3-02`) are each the first scope gap against their mechanism. `LL-v9.18-P3-06` is applied in this run; `LL-v9.18-P3-01` makes the rule mechanical (`BLG-GOV-432`) rather than adding prose. No deferred patch has been carried for 2 or more cycles without a `prompt_change_log.md` entry.

---

## Process improvements actioned this run

| File | Section | Change | Version | Prompt change log entry |
|------|---------|--------|---------|------------------------|
| `claude/system/execution_prompt.md` | §7 backlog new-item exception | New `BLG-xx` IDs: `git fetch`, then the next number above the highest on `main` and every open `exec/<cycle_id>/*` branch (`LL-v9.18-P3-03`, prompt part) | 3.97 → 3.98 | Yes |
| `claude/system/execution_prompt.md` | §3.1.A step 4e | The `done` state commit carries the story's `[EPIC-xx][ST-xx]` tag (`LL-v9.18-P3-04`) | 3.97 → 3.98 | Yes |
| `claude/system/execution_prompt.md` | §3.1.A step 4f | A scheduled or `workflow_dispatch` workflow story is `done` only after one real-target run succeeds (`LL-v9.18-P3-05`) | 3.97 → 3.98 | Yes |
| `claude/system/execution_prompt.md` | STEP 5.0 | Planned Human-Delegation rows in the sealed `sprint_backlog.md` need a terminal delegation outcome or a backlog tracker (`LL-v9.18-P4-01`) | 3.97 → 3.98 | Yes |
| `claude/system/design_gate_prompt.md` | STEP 2.2 check 5; gate record template | Callers: every caller of a changed shared function, endpoint or field is covered or has a backlog item (`LL-v9.18-P3-06`) | 1.12 → 1.13 | Yes |
| `claude/system/delivery_verification_prompt.md` | STEP 3 item 3, P3 bullet | A `DEV-*` accepted as-is by Owner ruling, with no remainder, needs no backlog item (`LL-v9.18-P4-02`) | 3.18 → 3.19 | Yes |
| `claude/system/post_ship_closure.md` | STEP 8; §5 write scope | A deferred action assigned to an existing item sets its `Provisional-Target` and appends the `LL-*` ID to its Source (`LL-v9.18-Release-02`); applied in this run to `BLG-GOV-430` and `BLG-QA-279` | 2.50 → 2.51 | Yes |
| `claude/system/OPERATIONAL_GUIDE.md` | header, §6.5/§8/§9/§10 source lines, §14 | Synced to the four bumps above | 4.266 → 4.267 | Yes |
| `.claude/skills/lessons_learnt.md` | `### governance-drift` | §14 extraction lesson (Friction Item 2) | — | Not applicable |

---

## New files created this run

- `claude/cycles/2026-11-18__release-v9.18/closure_state.json`, `lessons_learnt_closure.md`, `closure_record.md` (routine outputs)

---

## Outstanding deferred patches

| File | Section | Change required | Owner | Target |
|------|---------|----------------|-------|--------|
| `scripts/check_execution_state_consistency.py` + `claude/system/execution_prompt.md` | §9.2 | Fail future-dated and unbacked `:00:00Z` timestamps (`LL-v9.18-P3-01`) | Head of Specs Team | v9.19 — `BLG-GOV-432` |
| `claude/system/execution_prompt.md` | STEP 0 | Commit `execution_state.json` to `main` with the `Executing` status (`LL-v9.18-P3-02`) | Head of Specs Team | v9.19 — `BLG-GOV-430` (P2) |
| Commit-time check (hook or `commit-check`) | — | Detect a new `BLG-xx` ID already used on another open EPIC branch (`LL-v9.18-P3-03`, check part) | Head of Specs Team | v9.19 — `BLG-QA-279` |
| `claude/system/release_planning_prompt.md` §1.4c or `claude/system/roadmap_prompt.md` STEP 8.1 | — | Seat P3 items a rebalance commits outside a programme phase without an override (`LL-v9.18-Release-03`) | Head of Specs Team; PMO Lead | v9.19 — `BLG-GOV-433` |
| `.claude/skills/backlog-add/SKILL.md` | Step 3 | No confirmation stop inside a governed routine (`LL-v9.18-Closure-01`) | Head of Specs Team | Next skill edit (closure record §6 row 8) |

---

## Escalations

None.

---

## Carry-Forward

Items: 3

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | Twelve P2 follow-ups are open, each accepted by the PO and DoQ: `BLG-SEC-48` (v9.20), `BLG-SEC-49`, `BLG-GOV-430`, `BLG-GOV-431`, `BLG-FE-328`, `BLG-BE-226`, `BLG-AI-35`, `BLG-BE-228`, `BLG-QA-281`, `BLG-FE-339` (v9.19), and `BLG-BE-231`, `BLG-OPS-223` (TBD); plus `BLG-OPS-224` (v9.19, production table check) | Seat the v9.19 ones ahead of P3 work, or record a dated PO reason for leaving each out. `BLG-SEC-49` is under 1 h | Release Planning |
| 2 | `completed_cycle_count` was 94 (even) at this closure and `next_release` is unscoped; the §3 v9.18 programme plan places Phase 4 stages 3–4 at v9.19 | Run `run roadmap --reason "scheduled"` before `plan release` | Roadmap |
| 3 | `BLG-GOV-421` AC 3 is met only when the next PR touching `claude/system/` passes and `git log <closure commit>..origin/main -- scripts/prompt_size_baseline.json` is empty | Check that at the first such PR, then banner `BLG-GOV-421` ✅ COMPLETE | All |
