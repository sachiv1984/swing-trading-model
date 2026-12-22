Owner: Head of Specs Team
Class: Governance Artefact (Class 3)
Status: Active
Last Updated: 2026-12-22 (post-publication note — rulings: 001, 002, 004 applied by the Head of Specs Team; 003 applied by the PMO Lead); prior — 2026-12-22 (initial filing); prior history retained — see prior entries in version control
Cycle: 2026-12-17__release-v9.20 (most recent closed cycle at time of run — governance-wide audit, not cycle-scoped)

# Claude Lifecycle Audit — AUD-2026-12-22

Scope: `claude/` · Audit engine version: 6 · Window: 3 cycle-records since `AUD-2026-11-17` (`2026-11-18__release-v9.18`, `2026-12-10__release-v9.19`, `2026-12-17__release-v9.20`). `2026-11-18__scheduled` (roadmap rebalance) is not counted as a cycle-record for the friction window. It was read for Stage 2, Stage 6 and Stage 10 evidence. `completed_cycle_count` 97 − `last_audit_cycle_count` 94 = 3, so this audit is on cadence. The v9.20 closure recorded the advisory in `closure_record.md` §1 line 24 ("⚠ AUDIT DUE — completed_cycle_count = 96 (last_audit_cycle_count = 94)"; STEP 0 reads the count before the closure increments it).

**Staleness check:** `claude/audit.py`'s CONFIG constants (`PRIOR_AUDIT_ID = "AUD-2026-11-17"`, `PRIOR_AUDIT_OPEN_ITEMS = []`, `PRIOR_SCORES` 84/92/89/18/100, `COMPLETED_CYCLES = 94`) match the post-publication state of `claude/cycles/2026-11-11__release-v9.17/audit_report_AUD-2026-11-17.md`. `.claude_current_state.json.last_audit_cycle_count` = 94, which matches what that audit wrote. No staleness.

**Methodology notes (disclosed):**
- Friction counting uses the same basis as AUD-2026-11-17: typed items in the cycle files plus typed closure Friction Items. The like-for-like basis (cycle-file items only) is shown beside it.
- "Recurring across 2+ cycles" is counted on the prior audit's basis: a recurrence chain with at least 2 occurrences inside the window. The records label 5 in-window items as recurrences; 3 of those chains start before the window. Both counts are shown in the appendix.
- The Stage 7 extraction scan **was re-run** this time, as the prior config asked: every engine prompt's fenced JSON blocks, halt blocks and invariant sections were read.

---

## 1. Resolved Since Last Audit

`PRIOR_AUDIT_OPEN_ITEMS = []`: all 4 AUD-2026-11-17 improvements were applied the same session (`a014af79`). Each was re-verified against the live files, and its effectiveness checked against in-window evidence. The prior config also asked for 4 follow-up checks; they are the last 4 rows.

| AUD-ID | Title (3 words) | Status | Evidence ref |
|---|---|---|---|
| AUD-2026-11-17-001 | Carry-Forward age limit | RESOLVED, effective | `post_ship_closure.md` line 607. The 4-closure "next `run roadmap`" carry ended: the v9.20 closure converted it to `BLG-GOV-438` (P2, v9.21) (`lessons_learnt_closure.md` v9.20 line 137). The rule does not reach the Outstanding deferred patches table, and its §6 twin uses a different threshold → AUD-2026-12-22-001 |
| AUD-2026-11-17-002 | Cumulative-raise rule | RESOLVED, effective at holding growth | `shared_standards.md` line 382. 1 baseline raise in window (`ad8a5c96`, `post_ship_closure.md` 74,592 → 75,750 = seed +4.72%, under 5%). `execution_prompt.md` took 9 version bumps (v3.95 → v3.104) at net −2 bytes, using the headroom rule. No split item was promoted, because no raise crossed 5%. `BLG-GOV-379` stays P3 although its baseline has been +5.35% over seed since before the rule (unscored, Stage 5) |
| AUD-2026-11-17-003 | Escalation archive filed | RESOLVED (filed), **not effective** | `BLG-GOV-424` filed (P3, `TBD`). Not seated in the v9.19 or v9.20 release plans. The state file grew 59,278 → 71,680 bytes and now exceeds the single-read cap → AUD-2026-12-22-003 |
| AUD-2026-11-17-004 | Persist cadence advisories | RESOLVED, effective | `post_ship_closure.md` line 230. v9.18 `closure_record.md` line 25 (REBALANCE DUE), v9.20 lines 24–25 (AUDIT DUE, REBALANCE DUE). v9.19 correctly raised neither (95: odd, 95 − 94 = 1) |
| Follow-up | `BLG-GOV-421` shipped in v9.18? | RESOLVED | v9.18 ST-23; `prompt-size-budget.yml` now triggers on `push` to `main` (lines 11, 24). Archived ✅ Complete |
| Follow-up | Any raise past 5% of seed without a P2 split? | None found | See 002 row |
| Follow-up | Stage 7 extraction scan re-run | DONE | Stage 7 below: 0 extractable blocks, CONFIRMED |
| Follow-up | Prior D1 ACTIVE rows (`BLG-QA-268`, `BLG-GOV-422`, `BLG-OPS-220`) | RESOLVED | All 3 archived ✅ Complete (v9.18 ST-21, ST-18, ST-34) |

---

## 2. Health Scorecard

SYSTEM HEALTH — 2026-12-22 | Prior: 2026-11-17

| Dimension | Score | Bar (▓=10pts) | Trend | Confidence |
|---|---|---|---|---|
| Token Efficiency | 84 | ▓▓▓▓▓▓▓▓░░ | ─ (84→84) | HIGH — extraction scan re-run, 0 CONFIRMED |
| Governance Integrity | 86 | ▓▓▓▓▓▓▓▓░░ | ▼ (92→86) | HIGH — §13 inventory diff and §14 check (29/29 + self-row) both run |
| Execution Reliability | 89 | ▓▓▓▓▓▓▓▓░░ | ─ (89→89) | MEDIUM — R5 by keyword scan, as prior |
| Friction Load | 17 | ▓░░░░░░░░░ | ▼ (18→17) | HIGH — every in-window item read. Like-for-like 24 (prior 28). Normalised rate up slightly; the per-cycle trend inside the window is **decreasing** (below) |
| Document Hygiene | 100 | ▓▓▓▓▓▓▓▓▓▓ | ─ (100→100) | MEDIUM — `docs/` swept for `Last Updated` chains only, not full headers |
| **Overall** | **75** | ▓▓▓▓▓▓▓▓░░ | ▼ (77→75) | MEDIUM |

No GOVERNANCE HOLD row is required (75.2 ≥ 65).

**Friction Load — normalised rate (mandatory note):** per-cycle-record rates rose slightly on every comparable basis:
- Classified cycle-file items (the prior basis): 19 / 3 = **6.33** items/cycle-record (prior 5.67).
- All typed items, including closure items: 23 / 3 = **7.67** (prior 7.0).
- All items, including Release Planning lightweight items: 32 / 3 = **10.67** (prior 10.33).

Inside the window, each cycle produced fewer items than the one before: typed items fell 10 → 7 → 6. Most deferred patches in window became scripted checks, not prose: 6 of v9.18's 6 Phase 3 patches and 3 of v9.19's 4 held without recurrence.

---

## 3. Gap Register

| Stage | File | Status | Impact (5 words) | → Improvement? |
|---|---|---|---|---|
| Stage 4 (Reliability) | R5 zero-state bootstrap, per-step walk | PARTIAL | Keyword scan only, as prior | No — carry, MEDIUM confidence |
| Stage 5 (Token) | Whole-file state reads per cycle | ESTIMATED | Read count not logged anywhere | No (AUD-2026-12-22-003 removes the need) |
| Document Hygiene | `docs/` headers | PARTIAL | Chains swept; headers not swept | No |
| — | `claude/agents/` | LOADED | 23 role files + README + template, unchanged | No |
| — | `claude/system/lifecycle_schema.json` | LOADED (diff) | Unchanged in window | No |
| — | `claude/ideas/rejected_but_strong.md` | LOADED (header) | Compliant | No |
| — | `claude/scoring/` | LOADED (listing) | Unchanged | No |
| — | `claude/system/OPERATIONAL_GUIDE.md` §13/§14 | LOADED (full tables) | §14 aligned; 1 unregistered file | Yes — AUD-2026-12-22-004 |
| — | `CLAUDE.md` | LOADED | Command paths resolve | No |
| — | `.claude_current_state.json` | LOADED (field-level) | `Closed`; 1 Deferred escalation; 67 Resolved records retained | Yes — AUD-2026-12-22-003 |

No NOT FOUND files this run.

---

## 4. Stage Findings

### Stage 1 — Lifecycle Mapping

**TABLE 1 — Command path check:** every concrete path in `CLAUDE.md` resolves (19/19). The 3 non-resolving matches are path templates (`<cycle_id>`, `*.md`), not broken references. All 12 governed routines, `sync gh` (inline) and `run audit` are present. 0 broken paths.

**TABLE 2 — Engine documentation coverage:**

| Engine | In OPERATIONAL_GUIDE §4/§14? | In README §4.2? | Gap |
|---|---|---|---|
| All 12 governed routines + `sync gh` + `run audit` | YES | YES (README unchanged since 2026-07-02) | None |

**TABLE 3 — §14 version check (all 29 versioned rows, actual file header read):**

| Engine/file | §14 version | Actual | Match? |
|---|---|---|---|
| roadmap_prompt.md / appendix | v9.40 / v1.3 | v9.40 / v1.3 | YES |
| release_planning_prompt.md | v2.78 | v2.78 | YES |
| execution_prompt.md | v3.104 | v3.104 | YES |
| delivery_verification_prompt.md | v3.20 | v3.20 | YES |
| post_ship_closure.md | v2.54 | v2.54 | YES |
| design_gate_prompt.md | v1.13 | v1.13 | YES |
| backlog_management_prompt.md | v1.19 | v1.19 | YES |
| templates/qa_evidence_template.md | v1.21 | v1.21 | YES |
| 21 other rows | — | — | YES |
| OPERATIONAL_GUIDE.md self-row | v4.277 | v4.277 (header) | YES |

**FINDINGS:**
- 0 broken paths; 0 §14 drift (29/29 + self-row).
- CLAUDE.md last changed 2026-10-13 (`3481be3b`), 70 days before the most recent engine bump (2026-12-22). No command-table change was due in that span, so this is not a staleness defect.
- `run audit` is present in the CLAUDE.md command table.

### Stage 2 — Behavioural Audit

**COMPLIANCE TABLE:**

| Cycle | B1 Auth | B2 LL filed | B3 Prior patches | B4 Hard gate | B5 Action-now | B6 Log grew | B7 No 2nd carry |
|---|---|---|---|---|---|---|---|
| v9.18 | PASS | PASS (3 files) | PASS (5/5 Phase 3, 1/1 Phase 4 dispositioned) | — | PASS (`design_gate_prompt.md` v1.13 and others) | PASS | **PARTIAL**: `metrics_definitions.md` Appendix E Item 4 carried as a §6 row into a 3rd closure (v9.16 → v9.18; v9.19 closure FI-1) |
| v9.19 | PASS | PASS (3 files) | PASS (6/6, 2/2) | — | PASS (`post_ship_closure.md` v2.53, `execution_prompt.md` v3.101) | PASS | **PARTIAL**: `LL-v9.18-Closure-01` (backlog-add Step 3) carried a 2nd time; rebalance row carried a 2nd time (v9.18 #2 → v9.19 #4) |
| v9.20 | PASS | PASS (3 files) | PASS (4/4, 2/2) | — | PASS (`post_ship_closure.md` v2.54, `release_planning_prompt.md` v2.78, `execution_prompt.md` v3.104) | PASS | **PARTIAL**: `LL-v9.18-Closure-01` carried a 3rd time, with no §3.7 escalation. The rebalance row was converted (`BLG-GOV-438`), as AUD-2026-11-17-001 intends |
| **compliance %** | 3/3 (100%) | 3/3 (100%) | 3/3 (100%) | **COMPLETED_CYCLES (97) ≥ 3 → NO GATES FIRED, compliant**: 0 `"status": "Blocked"` writes since `a014af79` (`git log -p`) | 3/3 (100%) | 3/3 (100%); 84 rows dated ≥ 2026-11-17 | **1.5/3 (50%) with PARTIAL = ½** → below 75%, **auto-generates an OBSERVED improvement** (AUD-2026-12-22-001) |

B7 is at 50% for the second audit running, but the cause has moved. The "next `run roadmap`" carry that drove the last result was closed by AUD-2026-11-17-001. Every carry in this window has a target that is an event, not a release or date ("Next spec edit", "Next skill edit"), on a table the 3rd-closure rule does not cover.

**PATTERN TABLE** (window = 3 cycle-records; all typed items, i.e. `lessons_learnt_cycle.md` Phase 3/4 rows plus `lessons_learnt_closure.md` Friction Items):

| Friction Type | Count (this window) | Top source file | Recurring? |
|---|---|---|---|
| Type A — Governance Drift | 9 (cycle 8, closure 1) | `2026-11-18__release-v9.18` and `2026-12-10__release-v9.19` `lessons_learnt_cycle.md` (3 each) | Yes: P1/P2 acceptance at sprint close (`LL-v9.19-P3-02` → `LL-v9.20-P3-01`) |
| Type B — Semantic Mismatch | 1 (v9.18 closure FI-1) | `2026-11-18__release-v9.18/lessons_learnt_closure.md` | No |
| Type C — Dependency Stall | 10 (cycle 9, closure 1) | `2026-11-18__release-v9.18/lessons_learnt_cycle.md` (4) | Audit-observed: sprint-close reconciliation in `execution_prompt.md` STEP 5 (Stage 7 finding) |
| Type D — Cognitive Fatigue | 0 (1 more in the uncounted `2026-11-18__scheduled` record) | — | No |
| Type E — Authority Gap | 3 (v9.18 P4, v9.19 P4, v9.20 closure) | spread | No |

**Unclassified items (not counted above):** Release Planning `lessons_learnt.md` lightweight items, the intended variant per AUD-2026-09-28-001. There are 9 (3 per release).

**Recurring across 2+ cycles (2 or more occurrences in window):**
1. **P1/P2 found defects reach sprint close without PO and DoQ acceptance:** v9.19 Phase 3 FI-2 ("scope gap of `LL-v9.16-P3-05`") → v9.20 Phase 3 FI-1 ("second scope-gap item … escalated"). The §3.7 design review ran as intended and was ruled at the v9.20 closure: a commit-time check, `BLG-GOV-437` (P2, v9.21). **Escalation path worked.**
2. **Rebalance before `plan release`:** v9.18 closure Carry-Forward #2 → v9.19 Release Planning FI-1 ("skipped for the second time in three releases") → v9.20 Release Planning FI-3 ("a third release was planned without the rebalance"). v2.77 §-1.2 now asks the Product Owner, who chose to proceed twice. Converted to `BLG-GOV-438` (P2, v9.21). This is now a recorded Product Owner decision, not an unguarded gap.

**Other in-window recurrences, chain starting before the window (not scored as recurring):** estimated timestamps (`LL-v9.18-P3-01` ← v9.17), design-gate caller scope (`LL-v9.18-P3-06` ← v9.17), merged-EPIC story status (`LL-v9.19-P3-03` ← v9.17). All 3 were made into scripted checks and did not recur.

**Scope-gap rule effectiveness (AUD-2026-11-03-004):** the rule produced its first live escalation (item 1), and the design review closed it with a mechanical check. **One under-application:** `LL-v9.20-P4-02` (STEP 5 sprint-close reconciliation) was recorded as new, "mechanism differs", although `LL-v9.19-P4-02` and `LL-v9.19-P3-02` had patched STEP 5.3 in v3.101 within the last 3 cycles. The rule's literal test is "same file and section". → AUD-2026-12-22-002.

**Classification-integrity check (AUD-2026-09-14-003):** every typed item uses a canonical letter or the canonical description. 0 invented labels (prior 1).

**Other behavioural observations (unscored):**
- **Human gate confirmations.** Every §9 verification sign-off in window was given by the user in session, acting as Director of Quality and Product Owner, and each is disclosed. The pre-seal gate held in all 3 cycles.
- **Escalations.** 16 `ESC-*` headings in the in-window `execution_escalations.md` files (v9.18 10, v9.19 2, v9.20 4). The phase records report each one resolved in session. 1 Recurrence Escalation, ruled at closure.
- **Security incident recorded honestly.** v9.20 Phase 3 FI-2 records a credential leaked into a public run log during a Human-Delegation step. It was rotated the same day and filed as `BLG-OPS-234` (P2, v9.21).

**TREND LINE:** typed items per cycle-record are `[2026-11-18__release-v9.18: 10, 2026-12-10__release-v9.19: 7, 2026-12-17__release-v9.20: 6]` → **DECREASING**. All items including Release Planning are `[v9.18: 13, v9.19: 10, v9.20: 9]` → **DECREASING** (prior window: INCREASING).

### Stage 3 — Governance Integrity

**TABLE 1 — Agent roster:** 23 role files, excluding `README.md` and `_role_charter_template.md`.
- **23/23 COMPLIANT** (`**Role:**` bold field present); **23/23** carry `**Version:**`.
- 0 changes in window (`git diff a014af79..HEAD -- claude/agents` empty). All CONFIRMED.

**TABLE 2 — Governance checks:**

| Check | Result | Evidence (file + section) |
|---|---|---|
| G1 — All charter roles have agent file | PASS | 23/23; roster and charter unchanged |
| G2 — Agent lifecycle refs point to canonical path | PASS | Unchanged |
| G3 — Artefact class declarations match lifecycle guide §3 | PASS | New in-window files checked: `skill_silo_history.md` (Class 3, matches §13 row 98), `cycle_record.md` (Class 3, row 102), 3 `manage_roadmap_log_*` and 3 `backlog_health_*` (Class 4). The rebalance `lessons_learnt.md` uses the Class 3 operational-record field set (OPERATIONAL_GUIDE line 273) |
| G4 — §13 register covers scoring + ideas + lessons artefacts | **FAIL (1)** | Inventory diff `a014af79..HEAD`: 32 added file patterns in `claude/`. 31 match a registered type. **1 does not:** `claude/cycles/2026-12-17__release-v9.20/st35_sample_log_v9.19_EPIC-06.md`, a test fixture read by `tests/test_qa_evidence_template.py` line 13, filed in a cycle folder → AUD-2026-12-22-004 |
| G5 — Design gate bypass authority in charter | PASS | `team_charter.md` §3.3, unchanged |
| G6 (supplementary) — State-field writers match `state_field_owners.json` | PASS | `last_audit_*` written only by `run audit` in window |
| G7 (supplementary) — Size-budget guard reaches every write path | **PASS** (was FAIL) | `prompt-size-budget.yml` lines 11, 24: `push` to `main` added by v9.18 ST-23 (`BLG-GOV-421`) |
| G8 (supplementary) — §3.7 two-cycle deferred-patch escalation applied | **FAIL** | `LL-v9.18-Closure-01` sits in the Outstanding deferred patches table at v9.18, v9.19 and v9.20 with no `prompt_change_log.md` entry. `lessons_learnt_prompt.md` lines 172 and 481 require a recurrence escalation after 2 cycles, but neither the v9.19 nor the v9.20 `## Recurrence Escalations` section raises one. Its target, "Next skill edit", occurred twice (`c3482153` 2026-12-14, `a900051f` 2026-12-17) without the patch being applied → AUD-2026-12-22-001 |

### Stage 4 — Lifecycle Reliability

| Check | Result | Evidence |
|---|---|---|
| R1 — All lifecycle states have valid entry AND exit transitions | PASS | `lifecycle_schema.json` unchanged in window |
| R2 — All hard gate halt paths have defined recovery instruction | PASS (structural) | Unchanged; 0 Blocked states fired |
| R3 — Idempotency classification | Unchanged, see sub-table | 1 ASSERTION-only write remains |
| R4 — Re-evaluate max age rule exists in STEP -1.5 | PASS | Unchanged |
| R5 — All engines have zero-state bootstrap path | PASS (structural, keyword scan) | Unchanged from prior |
| R6 — Concurrent write prevention at state-write step | PASS | `scripts/validate_state_schema.py` → `VALID`; `check_backlog_item_integrity.py` → OK; `check_staged_backlog_ids.py` added in window (v9.19 ST-41) |

**R3 SUB-TABLE** (changes only; the other 10 rows are unchanged STRUCTURAL):

| Write operation | File | Guard type | Engine |
|---|---|---|---|
| prompt_change_log.md append (all engines) | `claude/system/prompt_change_log.md` | **ASSERTION**, unchanged (header rule only). **0 violations in window**: all 84 rows dated ≥ 2026-11-17 sit contiguously at the top of the table, with 0 date inversions | All |
| New backlog ID assignment across open branches | `claude/backlog/backlog.md` | **STRUCTURAL** (new): `scripts/check_staged_backlog_ids.py` in `.githooks/pre-commit` (v9.19 ST-41) | Sprint Execution |

### Stage 5 — Token Budget Analysis

Formula: tokens = bytes ÷ 2.74. Δ = bytes since `a014af79` (AUD-2026-11-17 applied).

| Engine | Lines | Bytes | Δ bytes | ~Tokens | Over 68,500-byte cap? | Split item | Confidence |
|---|---|---|---|---|---|---|---|
| execution_prompt.md | 1,222 | 151,756 | −2 (9 bumps) | **~55,400** | **YES (2.2×)** | `BLG-GOV-379` P3, TBD | HIGH |
| shared_standards.md | 1,231 | 95,492 | 0 | ~34,900 | **YES** | `BLG-GOV-380` P3, TBD | HIGH |
| release_planning_prompt.md | 1,262 | 94,337 | −7 | ~34,400 | **YES** | `BLG-GOV-383` P3, TBD | HIGH |
| post_ship_closure.md | 851 | 75,649 | **+1,057 (+1.4%)** | ~27,600 | **YES** | `BLG-GOV-381` P3, TBD | HIGH |
| roadmap_prompt.md (core) | 790 | 61,407 | +1,147 | ~22,400 | NO | — | HIGH |
| roadmap_prompt_appendix.md | 483 | 58,942 | +260 | ~21,500 | NO | — | HIGH |
| delivery_verification_prompt.md | 662 | 52,858 | +593 | ~19,300 | NO | — | HIGH |
| sprint_planning_prompt.md | 664 | 49,350 | 0 | ~18,000 | NO | — | HIGH |
| lessons_learnt_prompt.md | 520 | 33,952 | 0 | ~12,400 | NO | — | HIGH |
| backlog_management_prompt.md | 509 | 33,224 | 0 | ~12,100 | NO | — | HIGH |
| amendment_cycle_prompt.md | 630 | 28,765 | 0 | ~10,500 | NO | — | HIGH |
| idea_intake_prompt.md | 484 | 26,826 | 0 | ~9,800 | NO | — | HIGH |
| design_gate_prompt.md | 380 | 24,297 | **+4,593 (+23%)** | ~8,900 | NO | — | HIGH |
| **Session-start hook output** | — | ~3,600 | ~0 | **~1,300 per session start** | n/a | — | HIGH |
| `.claude_current_state.json` (whole file) | — | **71,680** | **+12,402** | **~26,200** | **YES: now over the single-read cap itself.** `open_escalations` is 58,077 bytes (81%), 67/67 `Resolved` | `BLG-GOV-424` P3, TBD | HIGH |
| OPERATIONAL_GUIDE.md | — | not re-measured | — | — | Reference doc, not loaded per invocation | — | — |

**METHODOLOGY FOOTNOTE (mandatory):**
⚠ This table does not capture in-run context accumulation. For execution_prompt.md,
  actual per-invocation cost grows with sprint size (loaded EPIC items add to context).
  Reported cost may understate actual by 30–50% on large sprints. Use as lower bound.

**Findings:**
- **Prompt growth stopped.** The 4 over-cap prompts moved by −9 bytes in total, apart from `post_ship_closure.md`'s one reasoned raise (+1,057, under the 5% line). Edits moved rationale to changelogs under the headroom rule instead of raising baselines. AUD-2026-11-17-002 and `BLG-GOV-421` together did their job.
- **Nothing was split.** The 4 split items have now been P3/`TBD` through 10 release plans (v9.11–v9.20). `execution_prompt.md` has been 5.35% over seed since before the rule, and the rule fires only on a new raise. Unscored: growth is flat and the split is a Product Owner prioritisation call.
- **`design_gate_prompt.md` grew 23%** (v1.11 → v1.13, `BLG-GOV-422` premise checks and the `LL-v9.18-P3-06` caller list). It is still at 35% of the cap.
- **The state file is now over the single-read cap.** 15 more `Resolved` records accumulated in window (52 → 67), at ~830 bytes each. A literal reading of CLAUDE.md §0 step 1 ("Read `.claude_current_state.json`"), or execution STEP -1.2A, now cannot load the file in one read. `BLG-GOV-424` was not seated in v9.19 or v9.20. → AUD-2026-12-22-003.

**RANKED SAVINGS TABLE:**

| Rank | Opportunity | Current tokens/cycle | Post-fix tokens/cycle | Saving |
|---|---|---|---|---|
| 1 | Archive `Resolved` escalation records out of the state file (`BLG-GOV-424`, AUD-2026-12-22-003) | ~26,200 × whole-file reads [ESTIMATED: 0–10] | ~5,000 × same | up to ~212,000 (0 if no whole-file reads occur); also restores single-read loading |
| 2 | `execution_prompt.md` core/appendix split (`BLG-GOV-379`) | ~55,400 × invocations | 0 total change | 0 tokens; restores single-read loading |

**DEAD LOAD CHECK:**

| Engine | File loaded at preflight | Used beyond preflight check? | Dead? |
|---|---|---|---|
| All (session-start hook) | Header fields + unresolved escalations | YES (§0) | No |
| Execution STEP -1.2A / Post-Ship SLA mirror | `open_escalations` map (67 `Resolved`) | Only `Open` entries past SLA are acted on | Partially: ~21,200 tokens of resolved records per read |

**DRY-RUN GAP:**

| Engine | In §13 dry-run table? | Implemented in prompt? | Risk per failed run |
|---|---|---|---|
| `run ideas` | YES, marked "Not implemented" (`shared_standards.md` line 443) | NO (`grep -ci dry-run` = 0) | Disclosed |
| `amend cycle` | YES, marked "Not implemented" (line 447) | NO (`grep -ci dry-run` = 0) | Disclosed; 0 amendments in window |
| All other 10 engines | YES | YES | — |

**CYCLE TOTAL:** ~55,400 × ~6.3 EPIC invocations (execution; 7/6/6 EPICs in window) + ~34,400 (release) + ~18,000 (sprint planning) + ~8,900 (design gate) + ~19,300 (verification) + ~27,600 (closure) + ~22,400 (roadmap, when run) + ~1,300 × ≥ 10 (session starts) ≈ **≥ 498,000 tokens/typical cycle** [LOW CONFIDENCE: invocation and session counts are estimated; per-file figures are exact]. Prior figure ≥ 494,000; the difference is the design gate, now counted.

### Stage 6 — Engine Handoff Integrity

| Pair | Field/Section | Producer writes? | Consumer reads? | Match? |
|---|---|---|---|---|
| Release Planning → Sprint Planning | `design_gate_status`, `sprint_sealed` precondition | YES | YES | YES (exercised 3×) |
| Sprint Planning → Sprint Execution | Planned Human-Delegation rows in the sealed plan | YES | **Was NO** at v9.18 (`LL-v9.18-P4-01`: ST-17/ST-27 production migrations never logged) | Resolved: `execution_prompt.md` v3.98 STEP 5.0 reads planned rows; held at v9.19 and v9.20 |
| Sprint Execution → Delivery Verification | `sprint_close.md` found-defect table and carried checks | YES, **twice stale** (`LL-v9.19-P4-02` fixed P2 listed open; `LL-v9.20-P4-02` met carried check not bannered) | YES | Resolved each time by a narrow STEP 5.3 patch (v3.101, v3.104). Pattern → AUD-2026-12-22-002 |
| Delivery Verification → Post-Ship Closure | `verification_report.md` + Known Deviations | YES | YES | YES |
| Roadmap Rebalance → Release Planning | Rebalance readings; closure-named P3 items | Last rebalance `2026-11-18__scheduled`; v9.19 and v9.20 planned without one, by Product Owner choice at §-1.2 | YES | **Governed, not a defect**: v2.77 §-1.2 asks, the PO answers, the answer is recorded. Closure-named P3 items now have §1.4c step 1d (v2.78). Next rebalance tracked as `BLG-GOV-438` |
| Amendment Cycle → Sprint Planning | `amended_backlog_slice_path` | YES | YES | YES (not exercised) |
| Post-Ship Closure STEP 0 → run audit / run roadmap (supplementary) | AUDIT DUE / REBALANCE DUE advisories | **YES, now on disk** (`closure_record.md` §1) | Next operator and this audit | **YES** (was DEAD OUTPUT; fixed by AUD-2026-11-17-004) |

### Stage 7 — Prompt Architecture & Compression

**COMPLEXITY TABLE:**

| Engine | Lines | ~Tokens | Flagged? |
|---|---|---|---|
| release_planning_prompt.md | 1,262 | ~34,400 | YES: STEPs > 15, lines > 500, over cap |
| shared_standards.md | 1,231 | ~34,900 | YES: lines > 500, over cap |
| execution_prompt.md | 1,222 | ~55,400 | YES: lines > 500, over cap |
| post_ship_closure.md | 851 | ~27,600 | YES: STEPs > 15, lines > 500, over cap |
| roadmap_prompt.md | 790 | ~22,400 | YES: STEPs > 15, lines > 500 |
| sprint_planning_prompt.md | 664 | ~18,000 | YES: lines > 500 |
| delivery_verification_prompt.md | 662 | ~19,300 | YES: lines > 500 |
| amendment_cycle_prompt.md | 630 | ~10,500 | YES: lines > 500 |
| lessons_learnt_prompt.md | 520 | ~12,400 | YES: lines > 500 (marginal) |
| backlog_management_prompt.md | 509 | ~12,100 | YES: lines > 500 (marginal) |

No STEP was added to any engine in window. Sub-steps were added (§1.4c step 1d, post-ship STEP 12.7).

**EXTRACTION TABLE (re-run, CONFIRMED):**

| Category | Confirmed instances | Canonical home | Saving if extracted |
|---|---|---|---|
| Halt format blocks | **0 CONFIRMED**. The only match (`release_planning_prompt.md` line 1075) is a "HALT per `shared_standards.md §5`" reference | shared_standards §5 | 0 |
| Invariant lists | **0 CONFIRMED duplicates**. 13 engines carry an invariants section; 5 point to `invariants.md`, and the other 8 hold engine-specific rules only. 3 bullets ("No content changes", "Archive is append-only", "Dry-run is safe") repeat across the 3 maintenance engines, ~9 lines in all | `invariants.md` + `governance_preamble.md` | ~300 tokens; not worth a new indirection |
| JSON schemas | **0 CONFIRMED**. The 16 fenced JSON blocks in 9 engine prompts are engine-specific state-write payloads (e.g. `sprint_planning_prompt.md` line 546 `"status": "Sprint_Planning_Complete"`), not shared schemas. The shared schemas are in §16.1–§16.11 | shared_standards §16 | 0 |
| Role verify blocks | 0 CONFIRMED (no in-window change adds one) | shared module | 0 |

**INVOCATION GUARD TABLE:**

| Check | Result |
|---|---|
| `lessons_learnt_prompt.md` §1 guard type | STRUCTURAL (unchanged) |
| `invocation_context` parameter required? | YES. 6/6 in-window phase records carry an "Invocation context" line |
| Calling engines that pass structured context | All phase callers |

**Scope-gap granularity (supplementary, OBSERVED):** `execution_prompt.md` STEP 5 (sprint close) took **4 narrow reconciliation patches in 3 cycles**: v3.98 STEP 5.0 planned delegations (`LL-v9.18-P4-01`), v3.101 STEP 5.3 P1/P2 filings and in-cycle fixes (`LL-v9.19-P3-02`, `LL-v9.19-P4-02`), and v3.104 §5.3 carried checks (`LL-v9.20-P4-02`). A 5th, the commit-time acceptance check (`BLG-GOV-437`), is queued. The v9.19 and v9.20 Phase 4 Recurrence Notes each suggested folding these into one STEP 5 reconciliation step. Neither closure gave that suggestion a disposition. → AUD-2026-12-22-002.

**§14 VERSION DRIFT CHECK (v6 — conditional):** §14 ALIGNED — no drift detected. Conditional check passes (29/29 + self-row).

### Stage 8 — Amendment Cycle Completeness

| Check | Result | Evidence |
|---|---|---|
| A1–A7 | PASS (all, unchanged) | `amendment_cycle_prompt.md` v1.9, `sprint_planning_prompt.md` v3.24 and `lifecycle_schema.json` all unchanged (`git diff a014af79..HEAD` empty) |

0 amendments in window (no `amendments/` folder in any of the 3 cycles). LATENT.

### Stage 9 — Single Source of Truth

| Check | Result | Duplicate count | Token cost of duplicates | Evidence |
|---|---|---|---|---|
| SST1 — Invariant lists: unique canonical source? | PASS | 0 generic duplicates (3 shared maintenance-engine bullets) | ~300 | Stage 7, CONFIRMED |
| SST2 — Halt format: all engines reference §5 only? | PASS | 0 inline | 0 | Stage 7, CONFIRMED |
| SST3 — JSON schemas in shared_standards §16? | PASS | 0 | 0 | Stage 7, CONFIRMED |
| SST4 — workforce_capacity.md single write owner | PASS | — | — | Unchanged |
| SST5 — scored_initiatives cycle-scoped naming | FAIL (by design, compensating control in place) | — | — | Standing AUD-2026-07-27 note |
| SST6 (supplementary) — single writer per state field | PASS | — | — | G6 |
| SST7 (supplementary) — one age threshold for carried rows | **FAIL** | 3 rules, 2 thresholds | — | Carry-Forward: 3rd closure (`post_ship_closure.md` line 607). §6 Outstanding Actions: 4th closure (line 669). Outstanding deferred patches: 2 cycles, with escalation (`lessons_learnt_prompt.md` line 172), not applied at v9.20 → AUD-2026-12-22-001 |

### Stage 10 — Known Design Gaps & Deferred Patches

**D1 — PATCH AGE TABLE** (union of the 3 in-window `lessons_learnt_closure.md` Outstanding deferred patches tables):

| File | Section | Change | Owner | Target | First recorded | Cycles carried | Status |
|---|---|---|---|---|---|---|---|
| `check_execution_state_consistency.py` + `execution_prompt.md` | §9.2 | Timestamp checks (`LL-v9.18-P3-01`) | Head of Specs Team | `BLG-GOV-432` | v9.18 | 1 | RESOLVED: v9.19 ST-39 (v3.100) |
| `execution_prompt.md` | STEP 0 | State file on `main` (`LL-v9.18-P3-02`) | Head of Specs Team | `BLG-GOV-430` | v9.18 | 1 | RESOLVED: v9.19 ST-38 (v3.99); AC 2 met at v9.20 sprint start |
| Commit-time hook | — | Cross-branch ID collisions (`LL-v9.18-P3-03`) | Head of Specs Team | `BLG-QA-279` | v9.18 | 1 | RESOLVED: v9.19 ST-41 |
| `release_planning_prompt.md` §1.4c | — | Seat committed P3 items (`LL-v9.18-Release-03`) | Head of Specs Team; PMO Lead | `BLG-GOV-433` | v9.18 | 1 | RESOLVED: v9.19 ST-40 (v2.76); AC 2 post-merge |
| `check_execution_state_consistency.py` + `execution_prompt.md` | §9.2 | Unfiled escalations; merged-EPIC status (`LL-v9.19-P3-01/-03`) | Head of Specs Team | `BLG-GOV-435` | v9.19 | 1 | RESOLVED: v9.20 ST-33 (v3.102) |
| `commit-check` + `execution_prompt.md` §3.2.B | — | Pre-PR gitleaks (`LL-v9.19-P3-04`) | Infrastructure & Operations Owner | `BLG-OPS-231` | v9.19 | 1 | RESOLVED: v9.20 ST-13 (v3.103) |
| Commit-time check + `execution_prompt.md` STEP 4 | — | P1/P2 filing needs acceptance row (`LL-v9.20-P3-01`) | Head of Specs Team; QA & Testing Owner | v9.21, `BLG-GOV-437` | v9.20 | 0 | ACTIVE |
| `deploy.yml` + access-control runbook + `wrangler.toml` | — | Worker secret type check (`LL-v9.20-P3-02`) | Infrastructure & Operations Owner | v9.21, `BLG-OPS-234` | v9.20 | 0 | ACTIVE |
| `state_changing_action_coverage.md` + CI | Coverage method | CI-sourced call log (`LL-v9.20-P3-03`) | QA & Testing Owner | v9.21, `BLG-QA-289` | v9.20 | 0 | ACTIVE |
| `.claude/skills/backlog-add/SKILL.md` | Step 3 | No confirmation stop inside a governed routine (`LL-v9.18-Closure-01`) | Head of Specs Team (with the user) | "Next skill edit" (no backlog item) | v9.18 | **3** | **OVERDUE**: the target event happened twice without the patch being applied; no §3.7 escalation was raised → AUD-2026-12-22-001 |
| — (observation) | Rebalance before `plan release` | Run the scheduled rebalance | PMO Lead / Product Owner | v9.21, `BLG-GOV-438` | v9.13 | converted at v9.20 | RESOLVED as a disposition (converted under AUD-2026-11-17-001); the action itself is still open |
| `claude/roadmap/workforce_capacity.md` | Effort Band table | `VH` row once a 2nd `VH` is scored | Head of Specs Team | Condition-gated | v9.7 | — | LATENT, tracked (`workforce_capacity.md` line 60) |

**D2–D5 — DESIGN GAP TABLE:**

| Check | Result | Evidence |
|---|---|---|
| D2 — `ideas_window.json` has `per_agent_submission_count` | PASS | Unchanged |
| D3 — `rejected_but_strong.md` compliant header | PASS | Header read |
| D4 — Challenger failure halt/park for Score-4/5 | PASS (structural) | Unchanged |
| D5 — Re-evaluate max age enforced in STEP -1.5 | PASS | `roadmap_prompt.md` v9.40 |

### Stage 11 — Best Practices Compliance

| Check | Result | Evidence | Dimension |
|---|---|---|---|
| BP-01 All engine prompts: Class 6 compliant headers | PASS | 15/15 + appendix | Governance |
| BP-02 Agent roster uses field-level reads | PASS | Stage 3 | Token |
| BP-03 sprint_backlog_index.json schema in §16 | PASS | §16.1 | Token |
| BP-04 stage4_issue_manifest.json schema in §16 | PASS | §16.2 | Token |
| BP-05 Decision log append-only: STRUCTURAL guard | PASS | R3 | Reliability |
| BP-06 run roadmap supports --dry-run | PASS | Unchanged | Token+Reliability |
| BP-07 run roadmap in §13 dry-run table | PASS | Row present | Governance |
| BP-08 All engines have zero-state bootstrap | PASS (structural) | R5 | Reliability |
| BP-09 Displacement rule mode-independent | NOT RE-VERIFIED (4th audit) | — | Governance |
| BP-10 GitHub sync idempotency active | PASS | Unchanged | Reliability |
| BP-11 scored_initiatives class = Class 4 | PASS | Header | Governance |
| BP-12 §13 register covers all known artefacts | **FAIL (1)** | Stage 3 G4 | Governance |
| BP-13 prompt_change_log has entry for every engine version | PASS | Every in-window §14 bump and the one baseline raise have a row | Governance |
| BP-14 lifecycle_schema.json loaded for transitions | PASS | Unchanged | Reliability |
| BP-15 All prior action-now patches applied | PASS | 4/4 AUD-2026-11-17 live (§1) | Reliability |

### Stage 12 — Routine Consolidation Analysis

**TABLE 1 — Consolidation scoring:** unchanged from AUD-2026-11-17. Of the 5 candidate engines, only `design_gate_prompt.md` (v1.11 → v1.13) and `backlog_management_prompt.md` (version row only) changed, and neither change affects the criteria.

| Engine | C1 | C2 | C3 | C4 | C5 | dry-run? | own state? | multi-caller? | recv overload? | VERDICT |
|---|---|---|---|---|---|---|---|---|---|---|
| manage roadmap | ~ | ✓ | ~ | ✓ | ✓ | YES | no | no | — | BOUNDARY (dry-run override) |
| groom backlog | ~ | ✓ | x | ✓ | ✓ | YES | no (owns `.lock`) | no | — | BOUNDARY (dry-run override) |
| run ideas | ✓ | ✓ | x | ✓ | ~ | NO | YES | YES | — | BOUNDARY |
| run design-gate | ✓ | x | ✓ | x | ✓ | YES | YES | no | — | BOUNDARY |
| run delivery verification | ✓ | x | ✓ | x | ✓ | YES | YES | no | — | BOUNDARY |

**TABLE 2 — CONSOLIDATE/REVIEW verdicts only:** None.

**TABLE 3 — Known gaps closed by consolidation:** None.

- **Recommended consolidation actions in priority order:** None. All receiving candidates still trip the "receiving engine overload" override.

---

## 5. Improvements List

### 5a. AUDIT_INDEX (JSON — Claude Code entry point)

```json
// AUDIT_INDEX
[
  {
    "id": "AUD-2026-12-22-001",
    "title": "One age limit for every carried row",
    "weight": 12,
    "tier": 1,
    "effort": "Low",
    "patches": 1,
    "files": ["claude/system/post_ship_closure.md"],
    "depends_on": []
  },
  {
    "id": "AUD-2026-12-22-002",
    "title": "Scope-gap rule counts patches per top-level STEP",
    "weight": 12,
    "tier": 1,
    "effort": "Low",
    "patches": 1,
    "files": ["claude/system/lessons_learnt_prompt.md"],
    "depends_on": []
  },
  {
    "id": "AUD-2026-12-22-003",
    "title": "State file over single-read cap",
    "weight": 9,
    "tier": 1,
    "effort": "Low",
    "patches": 1,
    "files": ["claude/backlog/backlog.md"],
    "depends_on": []
  },
  {
    "id": "AUD-2026-12-22-004",
    "title": "Move test fixture out of cycle folder",
    "weight": 3,
    "tier": 1,
    "effort": "Low",
    "patches": 1,
    "files": ["claude/backlog/backlog.md"],
    "depends_on": []
  }
]
```

### 5b. Individual improvements (AUD-ID order, weight desc)

> **Post-publication note (2026-12-22, same session) — Head of Specs Team rulings (agent-mediated, user-directed: "review the 4 items and make ruling if approved apply them"):**
> - **001 — Approved, applied.** `post_ship_closure.md` v2.55: one 3rd-closure age limit for §6, Carry-Forward and Outstanding deferred patches rows; event targets name a backlog item. Three STEP 7.3 precedent citations moved to the changelog (75,729 bytes, within the 75,750 baseline; no raise). **`LL-v9.18-Closure-01` disposition: done.** `.claude/skills/backlog-add/SKILL.md` Step 3 now skips the separate confirmation stop inside a governed routine, but only for items whose content the user already ruled on in that session. Unruled fields still need confirmation, and standalone use always confirms. The next closure should treat v9.20 `closure_record.md` §6 row 9 as done, citing this note.
> - **002 — Approved, applied.** `lessons_learnt_prompt.md` v1.18: in the §3.7 scope-gap rule, "section" is the top-level STEP, and Recurrence Note fold suggestions get a closure disposition. `OPERATIONAL_GUIDE.md` v4.278.
> - **003 — Approved, applied by the item's owner.** `BLG-GOV-424`'s Owner is the PMO Lead, so the Head of Specs Team did not re-prioritise it (CLAUDE.md §2 role-ownership rule). The user then directed the PMO Lead role to rule. It is raised to P2 with `Provisional-Target: v9.21`.
> - **004 — Approved, applied.** Filed as `BLG-QA-292` (P3, QA & Testing Owner).

### AUD-2026-12-22-001
**Title:** One 3rd-closure age limit for Carry-Forward, §6 and deferred-patch rows
**Area:** Lifecycle
**Evidence Classification:** OBSERVED
**Blast Radius:** 4
**Priority Weight:** 12
**Problem:** Rows carried between closures are aged by three rules with different thresholds: Carry-Forward at the 3rd closure, §6 Outstanding Actions at the 4th, and the Outstanding deferred patches table by a 2-cycle escalation in `lessons_learnt_prompt.md` that the closure does not prompt for. `LL-v9.18-Closure-01` has passed through all three gaps. It has been carried into a 3rd closure with no escalation, and its "Next skill edit" target happened twice without the patch being applied. B7 is at 50% for the second audit running.
**Evidence:** `post_ship_closure.md` line 607 (3rd closure) vs line 669 (4th closure); `lessons_learnt_prompt.md` lines 172, 481 (2-cycle escalation); v9.18/v9.19/v9.20 `lessons_learnt_closure.md` Outstanding deferred patches tables (same row, three times); v9.20 `closure_record.md` §6 row 9 ("At the next closure this row reaches the 4th-closure age limit"); `git log -- .claude/skills/backlog-add/SKILL.md` (`c3482153` 2026-12-14, `a900051f` 2026-12-17). Also v9.19 closure FI-1: `metrics_definitions.md` Appendix E Item 4, "Next spec edit", carried v9.16 → v9.18.
**Recommended change:** `post_ship_closure.md` §6 age-limit paragraph: REPLACE it so that one rule covers all three tables. A row carried unchanged into a 3rd consecutive closure gets an owner disposition in that run. A row whose target is an event, not a release or date, must name a backlog item when first carried. **Immediate action, separate from the patch:** `LL-v9.18-Closure-01` is already at its 3rd closure. The Head of Specs Team (the user) should disposition it now: apply it to `SKILL.md` Step 3, drop it with a dated reason, or convert it to a backlog item.
**Expected benefit:** B7 back to 100%. Every carried row reaches a decision within 3 closures, whichever table holds it. Execution Reliability +5 and Governance Integrity +8 (the advisory escalation becomes a step the closure runs).
**Token impact:** Neutral. The replacement is about the length of the current paragraph; `post_ship_closure.md` has 101 bytes of headroom, so move any excess to `post_ship_closure_changelog.md` (`BLG-GOV-405`).
**Implementation effort:** Low
**Dependencies:** None (CLAUDE.md §6 checklist: `post_ship_closure.md` bump, §14 row, source-prompt header line, `prompt_change_log.md` row)

PATCH:
  operation: REPLACE
  file: claude/system/post_ship_closure.md
  anchor: "**Age limit for carried rows (LL-v9.19-Closure-01):** apply STEP 8.5's Carry-Forward age limit to §6 rows too. A row carried unchanged into a 4th closure gets one owner disposition in this run: done, dropped (dated reason) or converted to a backlog item."
  content: |
    **Age limit for carried rows (LL-v9.19-Closure-01, AUD-2026-12-22-001):** STEP 8.5's Carry-Forward age limit applies to §6 rows and to `lessons_learnt_closure.md` Outstanding deferred patches rows too, at the same threshold. A row carried unchanged into a 3rd consecutive closure gets one owner disposition in this run: done, dropped (dated reason) or converted to a backlog item. A row whose target is an event ("next skill edit", "next spec edit") rather than a release or date names a backlog item when first carried.

### AUD-2026-12-22-002
**Title:** Scope-gap rule counts patches per top-level STEP, not per sub-mechanism
**Area:** Prompt
**Evidence Classification:** OBSERVED
**Blast Radius:** 4
**Priority Weight:** 12
**Problem:** The scope-gap rule tests "same file and section". The records have narrowed this to "same mechanism", so 4 narrow patches to `execution_prompt.md` STEP 5 sprint-close reconciliation in 3 cycles were each recorded as new, and no design review was triggered. Both Phase 4 records proposed folding them into one step, and neither closure gave that proposal a disposition.
**Evidence:** `prompt_change_log.md` rows v3.97→v3.98 (STEP 5.0, `LL-v9.18-P4-01`), v3.100→v3.101 (STEP 5.3, `LL-v9.19-P3-02`, `LL-v9.19-P4-02`), v3.103→v3.104 (§5.3, `LL-v9.20-P4-02`). v9.20 `lessons_learnt_cycle.md` Phase 4 Recurrence Notes ("the mechanism differs, so it is not a recurrence … may want to fold these into one STEP 5 reconciliation step"), and the same suggestion in the v9.19 Phase 4 notes. `lessons_learnt_prompt.md` line 176.
**Recommended change:** `lessons_learnt_prompt.md` §3.7 scope-gap paragraph: INSERT a granularity sentence. "Section" means the top-level STEP or §, so STEP 5.0 and 5.3 are both STEP 5. A fold or merge suggestion in a Recurrence Note is an outstanding action that the next closure gives a disposition.
**Expected benefit:** STEP 5's reconciliation gets one design review instead of a 5th narrow patch. Clusters of this kind surface after 2 patches, not 4–5.
**Token impact:** Costs ~1 sentence ≈ 80 tokens per lessons-learnt invocation (6 per cycle ≈ 480 tokens/cycle).
**Implementation effort:** Low
**Dependencies:** None (CLAUDE.md §6 checklist: `lessons_learnt_prompt.md` bump; under the size cap)

PATCH:
  operation: INSERT_AFTER
  file: claude/system/lessons_learnt_prompt.md
  anchor: "took 6 patches between 2026-09-23 and 2026-11-02, each recorded as a new item."
  content: |
     **Granularity (AUD-2026-12-22-002):** "section" means the top-level STEP or § (STEP 5.0 and STEP 5.3 are both STEP 5), whatever the sub-mechanism. A Recurrence Note that suggests folding patches together is an outstanding action, and the next closure gives it a disposition. Confirmed live: `execution_prompt.md` STEP 5 took 4 reconciliation patches in v9.18–v9.20, each recorded as new.

### AUD-2026-12-22-003
**Title:** Seat the state-file escalation archive: the file now exceeds the single-read cap
**Area:** State
**Evidence Classification:** OBSERVED
**Blast Radius:** 3
**Priority Weight:** 9
**Problem:** `BLG-GOV-424` (filed by AUD-2026-11-17-003) has stayed P3/`TBD` and was not seated in v9.19 or v9.20. Meanwhile `.claude_current_state.json` grew 59,278 → 71,680 bytes (~26,200 tokens), past the 68,500-byte single-read cap. 81% of the file is 67 `Resolved` escalation records. The session-start hook hides this, but CLAUDE.md §0 step 1 and execution STEP -1.2A both read the whole file.
**Evidence:** `wc -c .claude_current_state.json` = 71,680; `open_escalations` 58,077 bytes, 67/67 `Resolved`; `backlog.md` line 6051 (`BLG-GOV-424`: P3, `TBD`); v9.19 and v9.20 `run_manifest.md` selections (not seated).
**Recommended change:** Raise `BLG-GOV-424` to P2 with `Provisional-Target: v9.21`, so that Release Planning's P2-first tier seats it, or the Product Owner records a dated reason for leaving it out. Make the change through `/backlog-add`'s edit path, with the reason "AUD-2026-12-22-003: state file over single-read cap".
**Expected benefit:** The state file goes back under the cap (to about 14,000 bytes) and stops growing by about 900 bytes per resolved escalation. That is up to ~21,200 tokens saved per whole-file read.
**Token impact:** Saves ~21,200 tokens per whole-file read [ESTIMATED reads/cycle].
**Implementation effort:** Low (re-prioritise); Medium (the item itself)
**Dependencies:** None

PATCH:
  operation: REPLACE
  file: claude/backlog/backlog.md
  anchor: "### BLG-GOV-424 — Archive Resolved escalation records out of .claude_current_state.json" (then, inside that item only: `**Priority:** P3 (Low)` and `**Provisional-Target:** TBD`)
  content: |
    **Priority:** P2 (Medium) — raised 2026-12-22 by AUD-2026-12-22-003: the state file is 71,680 bytes, over the 68,500-byte single-read cap
    **Provisional-Target:** v9.21

### AUD-2026-12-22-004
**Title:** Move the ST-35 test fixture out of the cycle folder
**Area:** Governance
**Evidence Classification:** OBSERVED
**Blast Radius:** 1
**Priority Weight:** 3
**Problem:** `st35_sample_log_v9.19_EPIC-06.md` is a pytest fixture (`tests/test_qa_evidence_template.py` line 13) filed in `claude/cycles/2026-12-17__release-v9.20/`. No §13 artefact type covers it. Its header reads as a QA evidence log for a different cycle (v9.19), so cycle-folder scans could misread it.
**Evidence:** Stage 3 G4; `head` of the file ("**Cycle:** 2026-12-10__release-v9.19"); `git log` (`3ef33c76`, v9.20 ST-35).
**Recommended change:** File a P3 backlog item via `/backlog-add` (owner QA & Testing Owner) to move the file to `tests/fixtures/` and update the test's `SAMPLE` path. Registering a one-off fixture in §13 is the wrong fix. Leave the closed cycle's other files untouched.
**Expected benefit:** §13 coverage back to 100%. G4 and BP-12 pass. Governance Integrity +6.
**Token impact:** Neutral.
**Implementation effort:** Low
**Dependencies:** None

PATCH:
  operation: APPEND (via the `/backlog-add` skill, which assigns the ID and section placement)
  file: claude/backlog/backlog.md
  anchor: N/A
  content: |
    Move `claude/cycles/2026-12-17__release-v9.20/st35_sample_log_v9.19_EPIC-06.md` to `tests/fixtures/qa_evidence_sample_log.md`. Priority P3; Owner QA & Testing Owner; Effort XS; Provisional-Target TBD. Source AUD-2026-12-22-004. AC: (1) the fixture lives under `tests/fixtures/`; (2) `tests/test_qa_evidence_template.py` `SAMPLE` points to it and passes; (3) no file in `claude/cycles/` is read by a test.

---

## 6. Cross-Improvement Map

- No hard dependencies between improvements.
- **Shared files:**
  - 003 and 004 both edit `backlog.md`. Make both edits in one commit and run `check_backlog_item_integrity.py`.
  - 001 edits `post_ship_closure.md`, which is over cap with 101 bytes of headroom (baseline 75,750). Under `BLG-GOV-405`, move an equal amount of rationale to its changelog in the same commit. A raise of more than ~200 bytes would also take it past 5% of seed (72,335 × 1.05 = 75,952), which promotes `BLG-GOV-381` to P2 under AUD-2026-11-17-002.
- **CLAUDE.md §6 checklist triggers:** 001 and 002 (bump, §14 row, source-prompt header line, `prompt_change_log.md` row). Bump `OPERATIONAL_GUIDE.md` once for both. 003 and 004 are backlog changes only.
- **Complementary pairs:**
  - 001 and 002: 001 ends indefinite carries of individual rows, and 002 catches clusters of narrow patches that each look new.
  - 003 and the session-start hook: the hook keeps session start cheap, and 003 brings the whole-file read back under the cap.

---

## 7. Implementation Tiers

**Tier 1** (Low effort, no dependencies): AUD-2026-12-22-001, -002, -003, -004
**Tier 2:** None
**Tier 3:** None. The four prompt splits (`BLG-GOV-379/380/381/383`) and the escalation archive itself (`BLG-GOV-424`) are backlog work, not audit patches.

---

## 8. Audit Summary

Overall health is 75, down from 77. All 4 AUD-2026-11-17 fixes are live, prompt growth has stopped, §14 is aligned, and in-window friction fell each cycle (10 → 7 → 6 typed items). The fall comes from a missed escalation on a 3-closure carried patch, one unregistered file, and a state file that has passed the single-read cap because its archive item was never seated. The top issues are carry-age rules that disagree across three tables, and a scope-gap rule applied too narrowly to catch 4 patches to one sprint-close step. Four Tier-1 improvements are filed.

---

## 9. SLA

- Cadence: every 3 cycles
- OBSERVED + Blast Radius ≥ 3, open after 2 audit cycles → P0 escalation to Head of Specs Team
- Overall score < 65 → GOVERNANCE HOLD: no new cycles until resolved
- Output filed as: claude/cycles/<cycle_id>/audit_report_AUD-<date>.md  (Class 3)
- The audit report must be committed in the same session it is produced — do not defer the commit to a later session (BLG-GOV-169). An audit report that exists only as an uncommitted working-tree file is not filed.
- The §11 CONFIG UPDATE block this run produces must be applied to `claude/audit.py`'s own CONFIG constants (`PRIOR_AUDIT_ID`, `PRIOR_AUDIT_OPEN_ITEMS`, `PRIOR_SCORES`, `COMPLETED_CYCLES`) in the same commit as the filed report — not deferred to a future session.
- In the same commit, also write `.claude_current_state.json.last_audit_id`, `last_audit_utc`, `last_audit_overall_score`, `last_audit_open_items` (count), and `last_audit_cycle_count` to this run's own values.

No P0 escalation is due: no AUD-2026-11-17 item is open. AUD-2026-12-22-001, -002 and -003 are OBSERVED with Blast Radius ≥ 3. If any is still open at the audit after next, it becomes a P0 escalation.

---

## 10. Scorecard Appendix

**TOKEN_EFFICIENCY** (start 100):
- Engine absent (or functionally absent) from the §13 dry-run table: 2 CONFIRMED (`run ideas`, `amend cycle`; `grep -ci dry-run` = 0). × −8 = −16
- Engine not using field-level preflight read: 0 CONFIRMED (session-start hook injects header fields only). × −4 = 0
- Inline schema / invariant / halt blocks: 0 / 0 / 0 CONFIRMED (Stage 7 scan re-run) × −5/−5/−3 = 0
**Score: 84.** Confidence: HIGH (0 estimated inputs; prior MEDIUM).

**GOVERNANCE_INTEGRITY** (start 100):
- Advisory-only guard that should be structural: 1 CONFIRMED. The `lessons_learnt_prompt.md` §3.7 two-cycle deferred-patch escalation is left to memory and was missed for `LL-v9.18-Closure-01` (Stage 3 G8). The prior one (size-budget CI on `main`, G7) is fixed. × −8 = −8
- Authority role with no charter file: 0 (23/23) × −5 = 0
- Artefact absent from §13 register: 1 CONFIRMED (`st35_sample_log_v9.19_EPIC-06.md`, Stage 3 G4) × −6 = −6
- §14 version entry diverging from file: 0 (29/29 + self-row) × −4 = 0
**Score: 86.** Confidence: HIGH.

**EXECUTION_RELIABILITY** (start 100):
- Halt path with no defined recovery: 0 × −7 = 0
- Write operation with ASSERTION-only idempotency: 1 CONFIRMED (`prompt_change_log.md` append; 0 violations in window) × −6 = −6
- Deferred patch carried 2+ cycles unresolved: 1 CONFIRMED (`LL-v9.18-Closure-01`, 3 closures). The rebalance row is no longer counted: it was converted to `BLG-GOV-438` under the age rule. × −5 = −5
- Engine missing zero-state bootstrap: 0 (R5 structural) × −5 = 0
**Score: 89.** Confidence: MEDIUM (R5 by keyword scan).

**FRICTION_LOAD** (start 100, window = 3 cycle-records since AUD-2026-11-17):
- Confirmed Type A this window: 9 (cycle files 8: v9.18 ×3, v9.19 ×3, v9.20 ×2; closures 1: v9.18) × −4 = −36
- Confirmed Type C this window: 10 (cycle files 9: v9.18 ×4, v9.19 ×2, v9.20 ×3; closures 1: v9.19) × −3 = −30
- Friction items confirmed recurring across 2+ cycles (2+ occurrences in window, the prior basis): 2 (Stage 2 items 1–2) × −6 = −12
- Deferred item open at PRIOR_AUDIT_ID and still unresolved: 1 (the rebalance-before-`plan release` observation; converted to `BLG-GOV-438`, but the rebalance has still not run) × −5 = −5
**Score: 100 − 36 − 30 − 12 − 5 = 17.**
- **Like-for-like basis** (cycle-file typed items only): A 8 × −4 = −32, C 9 × −3 = −27, recurring −12, deferred −5 → 24 (prior 28).
- **Record-label basis** (all 5 in-window items labelled "Recurrence", including chains that start before the window): recurring 5 × −6 = −30 → 100 − 36 − 30 − 30 − 5 = −1 → floored at 0. Shown for disclosure; not used for the trend, because the prior audit did not count chains this way.
- Normalised: 19 / 3 = 6.33 items/cycle-record on the prior basis (prior 5.67); all typed 23 / 3 = 7.67 (prior 7.0); all items 32 / 3 = 10.67 (prior 10.33).
- Confidence: HIGH.

**DOCUMENT_HYGIENE** (start 100):
- 0 confirmed non-compliant headers (23 agents, 15 engine prompts, all new in-window `.md` files in `claude/`); 0 wrong class declarations; 0 broken path references (19/19 concrete `CLAUDE.md` paths); 0 non-standard agent headers; 0 `Last Updated` chains over 3 entries in `claude/`, `docs/` or `CLAUDE.md`.
**Score: 100.** Confidence: MEDIUM (`docs/` headers not swept beyond the `Last Updated` check).

**OVERALL:** (84 + 86 + 89 + 17 + 100) / 5 = 376 / 5 = **75.2 → 75**. On the like-for-like friction basis: (84 + 86 + 89 + 24 + 100) / 5 = 383 / 5 = 76.6 → 77.

---

## 11. Config Update

```
# === PASTE INTO audit.py CONFIG AFTER THIS RUN ===
PRIOR_AUDIT_ID = "AUD-2026-12-22"
PRIOR_AUDIT_OPEN_ITEMS = [
    "AUD-2026-12-22-001", "AUD-2026-12-22-002", "AUD-2026-12-22-003",
    "AUD-2026-12-22-004",
]  # none applied this session — each touches a governance file or the backlog and needs owner sign-off
PRIOR_SCORES = {
    "token_efficiency":      84,
    "governance_integrity":  86,
    "execution_reliability": 89,
    "friction_load":         17,
    "document_hygiene":      100,
}
COMPLETED_CYCLES = 97
# === END PASTE ===
```
