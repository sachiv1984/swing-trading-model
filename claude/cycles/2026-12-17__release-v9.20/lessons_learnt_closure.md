Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-22 (created)
Cycle: 2026-12-17__release-v9.20

---

# Lessons Learnt — Post-Ship Closure

Feature / Trigger: v9.20 — Access Control, Accessibility and Correctness Follow-ups
Run: 2026-12-17__release-v9.20
Reviewed by: PMO Lead
Date filed: 2026-12-22
Prior cycle checked: 2026-12-10__release-v9.19

**Prior-cycle reconciliation (§3.7, AUD-2026-10-08-004).** The v9.19 closure's Outstanding deferred patches table had 3 rows. Each was checked by patch ID against `prompt_change_log.md` and the named target file:
1. `LL-v9.19-P3-01` / `LL-v9.19-P3-03`, escalation and merged-EPIC checks (`BLG-GOV-435`): **Applied** by v9.20 ST-33 (`execution_prompt.md` v3.102, `scripts/check_execution_state_consistency.py`; bannered this run).
2. `LL-v9.19-P3-04`, gitleaks before the PR (`BLG-OPS-231`): **Applied** by v9.20 ST-13 (`execution_prompt.md` v3.103, `scripts/pre_pr_secret_scan.sh`; bannered this run).
3. `LL-v9.18-Closure-01`, `backlog-add` confirmation stop inside a governed routine: **Not applied.** It still needs the user's preference. Carried below, and in closure record §6 for the third time; the next closure is its age limit. This run filed `BLG-GOV-437` and `BLG-GOV-438` without a separate stop, after the user had ruled on their content in this run (AskUserQuestion, 2026-12-22).

The v9.18 closure's governance-drift §14 extraction lesson held: the Roadmap Engine row was read, and all 28 tracked files and the guide's three self-locations agree.

---

## What worked well

- **STEP 3.1 was mechanical again.** All 36 stories had one `**Source:**` item each. 31 banners were written by script from `execution_state.json` (EPIC, PR, merge, story commit), plus `BLG-GOV-430` from verification §5(a). Two used case (ii) and named their follow-ups (`BLG-SPEC-206` → `BLG-FE-360`; `BLG-QA-230` → `BLG-QA-289`). Four stayed open under case (i), each with a dated remainder estimate. `check_backlog_item_integrity.py` passed after every write.
- **Every ruling the run needed was asked in one question set.** The Recurrence Escalation, the §1.4c design choice and two age-limit dispositions were settled in one AskUserQuestion call, so no step stopped twice.
- **The size budget held across four prompt bumps with no baseline raise.** Precedent sentences were moved verbatim to each prompt's changelog (shared_standards.md §11).
- **The v9.19 closure's §6 rows mostly closed in-cycle.** Rows 1, 4 and 6 were met by v9.20 stories or its sprint start, and row 3 was converted at its age limit.

---

## Friction Log

### Friction Item 1

**Classification:**
- Type E — Authority Gap: A decision was needed and no role was clearly empowered to make it

**Recurrence:** No

**What happened:**
`BLG-AI-41`'s unmet ACs (AC 1 for DELL, AC 2) are carried word for word by `BLG-AI-44`, filed this cycle, whose AC says it "closes BLG-AI-41 AC 1–2". STEP 3.1 case (ii) says to banner the source item in that case, so that no AC is tracked twice. But the item's owner (AI Compliance & Governance Officer, the user, 2026-12-22) had recorded a ruling to keep `BLG-AI-41` open until `BLG-AI-44` ships. STEP 3.1 did not say whether the carve-out or the owner's ruling decides.

**Where in the routine:**
STEP 3.1 — split-achievability carve-out

**Root cause:**
missing precedence rule between a governed carve-out and an owner's dated ruling

**Blast radius analysis:**
- What would have propagated: a banner against the owner's ruling, or an unrecorded departure from case (ii)
- When it would have surfaced: at the owner's next re-test, or the next deviation review
- Recovery cost if uncaught: low (one banner edit)

**Process patch:**

→ Immediate patch (applied this run):
  - File: `claude/system/post_ship_closure.md`
  - Section: STEP 3.1 split-achievability carve-out
  - Change made: an owner's dated ruling to keep a source item open until a follow-up ships wins over case (ii); case (i) applies, and the remainder note names the follow-up (LL-v9.20-Closure-01)
  - Version bumped: 2.53 → 2.54

## Recurrence Escalations

One escalation received and ruled. Phase 3's Recurrence Escalation (P1/P2 filed after merge reached sprint close without acceptance; second scope gap of `LL-v9.16-P3-05`/`LL-v9.19-P3-02`) was put to the Head of Specs Team (the user, in session, 2026-12-22). Ruling: make it a commit-time check; STEP 5.3 stays as the backstop. Filed as `BLG-GOV-437` (P2, v9.21).

---

## Consolidated action summary (STEP 8)

| Source | Item | Disposition | Detail |
|--------|------|-------------|--------|
| Release Planning FI-1 | `LL-v9.20-Release-01`: not-ready exclusion copied from a prior manifest | immediate | `release_planning_prompt.md` v2.78 §1.4c not-ready re-read |
| Release Planning FI-2 | `LL-v9.20-Release-02`: closure-named P3 items had no §1.4c tier | immediate | `release_planning_prompt.md` v2.78 §1.4c step 1d (Head of Specs Team ruling, option (a), 2026-12-22) |
| Release Planning FI-3 | Third release planned without the requested rebalance | deferred (converted) | `BLG-GOV-438`, Product Owner; PMO Lead, v9.21 (age-limit disposition) |
| Phase 3 FI-1 | `LL-v9.20-P3-01`: post-merge P1/P2 filings without acceptance (Recurrence Escalation) | decision_required → ruled in this run, deferred | Head of Specs Team ruling 2026-12-22: commit-time check, `BLG-GOV-437`, v9.21 |
| Phase 3 FI-2 | `LL-v9.20-P3-02`: Worker secret leaked to a public run log | deferred (existing item) | `BLG-OPS-234`, Infrastructure & Operations Owner, v9.21; `LL-*` ID appended to its Source |
| Phase 3 FI-3 | `LL-v9.20-P3-03`: full Playwright suite cannot finish locally | deferred (existing item) | `BLG-QA-289`, QA & Testing Owner, v9.21; `LL-*` ID appended to its Source |
| Phase 4 FI-1 | `LL-v9.20-P4-01`: `test_scenarios` file not cited as run | immediate | `qa_evidence_template.md` v1.21 "Scenarios run" |
| Phase 4 FI-2 | `LL-v9.20-P4-02`: carried check met but not bannered; tracker unlinked | immediate | `execution_prompt.md` v3.104 §5.3; `BLG-GOV-430` bannered this run |
| Closure FI-1 | `LL-v9.20-Closure-01`: carve-out vs owner ruling | immediate | `post_ship_closure.md` v2.54 STEP 3.1 |

Totals: **5 immediate**, **4 deferred** (3 to backlog items, 1 converted carry row), **0 escalated** open (the one escalation received was ruled in this run and its action is counted as deferred).

---

## Process improvements actioned this run

| File | Section | Change | Version | Prompt change log entry |
|------|---------|--------|---------|------------------------|
| `claude/system/release_planning_prompt.md` | §1.4c | Step 1d seats closure-named items; not-ready exclusions re-read each run (`LL-v9.20-Release-01`, `-02`) | 2.77 → 2.78 | Yes |
| `claude/system/execution_prompt.md` | §5.3 | Carried checks listed with outcomes and bannered when met; seal-named trackers linked to the cycle (`LL-v9.20-P4-02`) | 3.103 → 3.104 | Yes |
| `claude/system/templates/qa_evidence_template.md` | Part 1 QA test coverage | "Scenarios run" names every `test_scenarios` path or a full-suite CI run ID (`LL-v9.20-P4-01`) | 1.20 → 1.21 | Yes |
| `claude/system/post_ship_closure.md` | STEP 3.1 | Owner's keep-open ruling wins over case (ii) (`LL-v9.20-Closure-01`) | 2.53 → 2.54 | Yes |
| `claude/system/OPERATIONAL_GUIDE.md` | header, source-prompt lines (§6B, §8, post-ship), §14 (including self-row) | Synced to the four bumps above | 4.276 → 4.277 | Yes |

---

## New files created this run

- `claude/cycles/2026-12-17__release-v9.20/closure_state.json`, `lessons_learnt_closure.md`, `closure_record.md` (routine outputs)
- STEP 11/12 outputs (manage roadmap log, backlog health report)

---

## Outstanding deferred patches

| File | Section | Change required | Owner | Target |
|------|---------|----------------|-------|--------|
| `scripts/check_staged_backlog_ids.py` (or sibling) + `execution_prompt.md` STEP 4 | — | Fail a new active-cycle P1/P2 item with no Merge Gate acceptance row (`LL-v9.20-P3-01`) | Head of Specs Team; QA & Testing Owner | v9.21 — `BLG-GOV-437` |
| `.github/workflows/deploy.yml` + `docs/ops/access_control_runbook.md` §3 + `edge/wrangler.toml` | — | Check the Worker secret's type before deploy; preview URLs off (`LL-v9.20-P3-02`) | Infrastructure & Operations Owner | v9.21 — `BLG-OPS-234` |
| `docs/testing/state_changing_action_coverage.md` + CI | Coverage method | Source the call log from CI shards (`LL-v9.20-P3-03`) | QA & Testing Owner | v9.21 — `BLG-QA-289` |
| `.claude/skills/backlog-add/SKILL.md` | Step 3 | No confirmation stop inside a governed routine (`LL-v9.18-Closure-01`, 3rd closure) | Head of Specs Team (with the user) | Next skill edit (closure record §6; age limit at the next closure) |

---

## Escalations

None open. The Phase 3 Recurrence Escalation was ruled in this run (above).

---

## Carry-Forward

Items: 4

Age check against the v9.19 and v9.18 closures: v9.19 #1 (P2s to seat) is done: all were seated in v9.20 and 14 of 15 shipped, and `BLG-SEC-48` moves into #1 below as a newly accepted item. v9.19 #2: `BLG-GOV-430` is done (bannered this run); `BLG-GOV-433` is carried in #2 below (2nd closure). v9.19 #3 (`BLG-QA-229`) is carried as #3 (2nd closure). v9.19 #4 / v9.18 #2 (rebalance first) would have entered a 3rd consecutive closure. The Product Owner disposition (the user, 2026-12-22) was **converted**: it is now `BLG-GOV-438` (v9.21), shown as #4.

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | Seven found or tracked P1/P2s from v9.20 are open, each accepted by the PO and DoQ: `BLG-OPS-238` (P1), `BLG-OPS-239`, `BLG-OPS-240`, `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-235` (all v9.21), and `BLG-SEC-48` (P2, switch-on open). `BLG-FE-361` (P1) was fixed before merge | Seat them in v9.21 ahead of P3 work, or record a dated PO reason for leaving each out. `BLG-OPS-238` is P1 by PO ruling | Release Planning |
| 2 | Post-merge ACs still open: `BLG-SEC-48` (ST-09 AC 1–3, runbook §3 Part B and §5 checks), `BLG-BE-247` (ST-11 production and staging re-read), `BLG-AI-41` (ST-14 AC 1–2, re-tested after `BLG-AI-44`), `BLG-GOV-200` (ST-34 AC 4, next rebalance); and `BLG-GOV-433` (v9.19 ST-40 AC 2, the next Release Planning run after a rebalance commits a P3 item outside a programme phase; 2nd closure) | Check each when its event happens and banner the item; do not re-grade the stories. The DL-089 access-remedy row stays open until `BLG-SEC-48` is met | Sprint Execution; Release Planning; Roadmap |
| 3 | `BLG-QA-229` (v9.19 ST-35, returned) is still unseated: no staging position has a stamped `stop_calculated_at` (2nd closure) | Seat it only once a staging position is stamped, or pair it with `BLG-OPS-232` | Release Planning |
| 4 | `BLG-GOV-438`: run `run roadmap --reason "scheduled"` before `plan release v9.21` (converted Carry-Forward row; `completed_cycle_count` 96 is even, so a rebalance is due by cadence) | Run the rebalance next. Release Planning §-1.2 asks the Product Owner if it is skipped | Roadmap |
