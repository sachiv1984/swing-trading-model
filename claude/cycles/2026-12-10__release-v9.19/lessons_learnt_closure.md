Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-17 (created)
Cycle: 2026-12-10__release-v9.19

---

# Lessons Learnt — Post-Ship Closure

Feature / Trigger: v9.19 — Site Structure & Usability, Phase 4 (stages 3–4) and v9.18 follow-ups
Run: 2026-12-10__release-v9.19
Reviewed by: PMO Lead
Date filed: 2026-12-17
Prior cycle checked: 2026-11-18__release-v9.18

**Prior-cycle reconciliation (§3.7, AUD-2026-10-08-004).** The v9.18 closure's Outstanding deferred patches table had 5 rows. Each was checked by patch ID against `prompt_change_log.md` and the named target file:
1. `LL-v9.18-P3-01`, timestamp checks (`BLG-GOV-432`): **Applied** by v9.19 ST-39 (`execution_prompt.md` v3.100; bannered this run).
2. `LL-v9.18-P3-02`, sprint-start state commit (`BLG-GOV-430`): **Applied** by v9.19 ST-38 (`execution_prompt.md` v3.99). AC 2 is met only at the v9.20 sprint start, so the item stays open (case (i)).
3. `LL-v9.18-P3-03` check part, commit-time backlog ID check (`BLG-QA-279`): **Applied** by v9.19 ST-41 (`scripts/check_staged_backlog_ids.py`; bannered this run).
4. `LL-v9.18-Release-03`, seating tier (`BLG-GOV-433`): **Applied** by v9.19 ST-40 (`release_planning_prompt.md` v2.76). AC 2 is met only at the next Release Planning run, so the item stays open (case (i)).
5. `LL-v9.18-Closure-01`, `backlog-add` confirmation stop inside a governed routine: **Not applied.** It needs the user's preference. Carried below, and in closure record §6 for the second time. This run again filed `BLG-GOV-435` without a stop and lists it in the closure output for review.

The v9.18 closure's Closure Friction Item 2 (governance-drift §14 extraction) did not recur. The extraction handled the Roadmap Engine row. The only drift found this run was the §14 self-row, which this run's own bump left one version behind. It was fixed before commit.

---

## What worked well

- **STEP 3.1 was mechanical again.** Each of the 42 stories had a single `**Source:**` item. Seven were already bannered at sprint close or before verification. 31 banners were written by script from `execution_state.json` (EPIC, PR, merge, story commit). Two items stayed open under case (i), each with a remainder estimate (`BLG-GOV-430`, `BLG-GOV-433`). `BLG-FE-241`, which ST-21 met as a side effect, was bannered from Phase 3 Carry-Forward #4.
- **The size budget held across five prompt bumps with no baseline raise.** `execution_prompt.md`, `release_planning_prompt.md` and `post_ship_closure.md` each moved precedent sentences to their changelog, word for word. `check_prompt_size_budget.py` passes and `scripts/prompt_size_baseline.json` is unchanged.
- **The deviation consolidation review closed a four-closure carry in one question.** The tenth run asked the owner for a disposition on `metrics_definitions.md` Appendix E Item 4. The owner marked it Resolved (v1.41.1), and confirmed the ninth and tenth reviews as Director of Quality, closing two carried §6 rows.
- **Every Phase 3 and Phase 4 recommendation with a clear fix was applied in this run** (same-cycle application pattern, v2.32). Only the two script checks needed a backlog item (`BLG-GOV-435`).

---

## Friction Log

### Friction Item 1

**Classification:**
- Type C — Dependency Stall: A gate or pre-condition was invisible, ambiguous, or not enforced

**Recurrence:** No

**What happened:**
`metrics_definitions.md` Appendix E Item 4 was carried as a closure record §6 Outstanding Action through the v9.16, v9.17 and v9.18 closures, each time with the deadline "Next spec edit". No spec edit came. The Carry-Forward age limit (AUD-2026-11-17-001) forces an owner disposition on a row carried into a 3rd closure, but it applies only to `lessons_learnt_closure.md` Carry-Forward rows, not to §6 rows. The item was resolved here only because the deviation consolidation review happened to fall due.

**Where in the routine:**
STEP 9 — closure record §6 Outstanding Actions

**Root cause:**
unenforced deadline: the age limit covered Carry-Forward rows but not §6 rows

**Blast radius analysis:**
- What would have propagated: any §6 row with an event-based deadline ("next spec edit", "next session") can be carried forever
- When it would have surfaced: only at a periodic review that happened to read the row
- Recovery cost if uncaught: low per row, but the §6 table grows each closure (v9.18 carried 9 rows)

**Process patch:**

→ Immediate patch (applied this run):
  - File: `claude/system/post_ship_closure.md`
  - Section: STEP 9 §6
  - Change made: a §6 row carried unchanged into a 4th closure gets one owner disposition in that run: done, dropped (dated reason) or converted to a backlog item (LL-v9.19-Closure-01)
  - Version bumped: 2.52 → 2.53

## Recurrence Escalations

None. Phase 3's two scope-gap recurrences (`LL-v9.19-P3-02` against `LL-v9.16-P3-05`; `LL-v9.19-P3-03` against `LL-v9.17-P3-05`) are each the first scope gap against their mechanism. `LL-v9.19-P3-02` is applied in this run. `LL-v9.19-P3-03` turns the rule into a script check (`BLG-GOV-435`) rather than adding more prose.

---

## Consolidated action summary (STEP 8)

| Source | Item | Disposition | Detail |
|--------|------|-------------|--------|
| Release Planning FI-1 | `LL-v9.19-Release-01`: rebalance-first carry-forward skipped | immediate | `release_planning_prompt.md` v2.77 §-1.2 |
| Release Planning FI-2 | `LL-v9.19-Release-02`: clearance date counted from the wrong release | immediate (observation; no change) | §1.3a bound 4 already requires a correct date |
| Release Planning FI-3 | `LL-v9.19-Release-03`: AC pointed evidence at a closed cycle's file | immediate | `delivery_verification_prompt.md` v3.20 STEP 4.1; `backlog-add` skill Step 3 |
| Phase 3 FI-1 | `LL-v9.19-P3-01`: escalation in state but not in the escalations file | deferred | `BLG-GOV-435` (script check), Head of Specs Team, v9.20 |
| Phase 3 FI-2 | `LL-v9.19-P3-02`: P2s reached close without acceptance | immediate | `execution_prompt.md` v3.101 STEP 4 and STEP 5.3 |
| Phase 3 FI-3 | `LL-v9.19-P3-03`: merged EPIC's stories left `done` | deferred | `BLG-GOV-435` (folded with P3-01), v9.20 |
| Phase 3 FI-4 | `LL-v9.19-P3-04`: gitleaks not run before the PR | deferred (existing item) | `BLG-OPS-231`, Infrastructure & Operations Owner, v9.20; `LL-*` ID appended to its Source |
| Phase 4 FI-1 | `LL-v9.19-P4-01`: invented Result value | immediate | `qa_evidence_template.md` v1.19 |
| Phase 4 FI-2 | `LL-v9.19-P4-02`: fixed P2 listed as open | immediate | `execution_prompt.md` v3.101 STEP 5.3; this closure's Carry-Forward counts 13 open P2s, not 14 |
| Closure FI-1 | `LL-v9.19-Closure-01`: §6 rows have no age limit | immediate | `post_ship_closure.md` v2.53 STEP 9 |

Totals: **7 immediate** (6 applied, 1 observation), **3 deferred**, **0 escalated**.

---

## Process improvements actioned this run

| File | Section | Change | Version | Prompt change log entry |
|------|---------|--------|---------|------------------------|
| `claude/system/release_planning_prompt.md` | §-1.2 | Ask the Product Owner to confirm going ahead when the prior closure asked for a rebalance first and none has run (`LL-v9.19-Release-01`) | 2.76 → 2.77 | Yes |
| `claude/system/execution_prompt.md` | STEP 4 Merge Gate Confirmations; STEP 5.3 | P1/P2 line always present; post-merge P1/P2 acceptances; this cycle's P1/P2 filings checked; in-cycle fixes marked `Fixed by ST-xx` (`LL-v9.19-P3-02`, `LL-v9.19-P4-02`) | 3.100 → 3.101 | Yes |
| `claude/system/delivery_verification_prompt.md` | STEP 4.1 | Filed items name the executing cycle's QA evidence log (`LL-v9.19-Release-03`) | 3.19 → 3.20 | Yes |
| `claude/system/templates/qa_evidence_template.md` | Result column note | Seal-marked post-merge ACs: grade `Pass`, no qualifier (`LL-v9.19-P4-01`) | 1.18 → 1.19 | Yes |
| `claude/system/post_ship_closure.md` | STEP 9 §6 | Age limit for carried Outstanding Actions rows (`LL-v9.19-Closure-01`) | 2.52 → 2.53 | Yes |
| `claude/system/OPERATIONAL_GUIDE.md` | header, source-prompt lines, §14 (including self-row) | Synced to the five bumps above | 4.271 → 4.272 | Yes |
| `.claude/skills/backlog-add/SKILL.md` | Step 3, Acceptance Criteria field | Same evidence-location note (`LL-v9.19-Release-03`) | — | Noted in the `delivery_verification_prompt.md` row |

---

## New files created this run

- `claude/cycles/2026-12-10__release-v9.19/closure_state.json`, `lessons_learnt_closure.md`, `closure_record.md` (routine outputs)
- `docs/governance/deviation_consolidation_review_2026-12-17.md` (STEP 5.1, tenth run)

---

## Outstanding deferred patches

| File | Section | Change required | Owner | Target |
|------|---------|----------------|-------|--------|
| `scripts/check_execution_state_consistency.py` + `claude/system/execution_prompt.md` | §9.2 | Fail unfiled this-cycle escalations, and non-`merged` stories under a merged EPIC (`LL-v9.19-P3-01`, `LL-v9.19-P3-03`) | Head of Specs Team | v9.20 — `BLG-GOV-435` |
| `.claude/skills/commit-check/SKILL.md` + `execution_prompt.md` §3.2.B | — | Run gitleaks before the PR opens, or say it cannot run (`LL-v9.19-P3-04`) | Infrastructure & Operations Owner | v9.20 — `BLG-OPS-231` |
| `.claude/skills/backlog-add/SKILL.md` | Step 3 | No confirmation stop inside a governed routine (`LL-v9.18-Closure-01`, 2nd closure) | Head of Specs Team (with the user) | Next skill edit (closure record §6) |

---

## Escalations

None.

---

## Carry-Forward

Items: 4

Age check against the v9.18 and v9.17 closures: v9.18 #1 (P2s to seat) is done (seated and shipped in v9.19); #3 (`BLG-GOV-421`) is done (bannered 2026-12-15). v9.18 #2 (rebalance first) was skipped at v9.19 Release Planning and is carried as #4 below, its 2nd closure: v9.17's rebalance row was done (the 2026-11-18 rebalance), so it has not been carried unchanged into a 3rd closure. No row reaches the age limit.

| # | Observation | Implication | Engine |
|---|-------------|-------------|--------|
| 1 | Thirteen found P2s are open, each accepted by the PO and DoQ: `BLG-FE-342`, `BLG-FE-345`, `BLG-FE-350`, `BLG-FE-351`, `BLG-FE-357`, `BLG-QA-287`, `BLG-BE-245`, `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-246`, `BLG-OPS-226`, `BLG-OPS-227`, `BLG-SEC-51`; also `BLG-BE-247` (P2, RLS on runtime-created tables, filed in-cycle) and `BLG-SEC-48` (P2, v9.20, access remedy). Phase 3 Carry-Forward #1's count of fourteen included `BLG-FE-339`, which ST-33 fixed (`LL-v9.19-P4-02`) | Seat them in v9.20 ahead of P3 work, or record a dated PO reason for leaving each out. `BLG-QA-287` is a quarantined flake, so its test gives no PR signal until fixed | Release Planning |
| 2 | Post-merge ACs still open: `BLG-GOV-430` (ST-38 AC 2, the v9.20 sprint start) and `BLG-GOV-433` (ST-40 AC 2, the next Release Planning run after a rebalance commits a P3 item outside a programme phase) | Check each when its event happens and banner the item; do not re-grade ST-38 or ST-40 | Sprint Execution; Release Planning |
| 3 | ST-35 was returned (`BLG-QA-229`): no staging position has a stamped `stop_calculated_at`, and `GET /positions/stop-freshness` timed out on staging | Seat `BLG-QA-229` only once a staging position is stamped, or pair it with `BLG-OPS-232` (staging runs the nightly position jobs) | Release Planning |
| 4 | `completed_cycle_count` was 95 (odd) at this closure, but `next_release` names the release just shipped and §1 "Next planned release" is `[TBD]`. The Phase 4 programme plan has no stage left, only `BLG-SEC-48` at v9.20 | Run `run roadmap --reason "scheduled"` before `plan release`. Release Planning §-1.2 (v2.77) now asks the Product Owner to confirm if this is skipped | Roadmap |
