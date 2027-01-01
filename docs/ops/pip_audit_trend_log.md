**Owner:** QA & Testing Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2027-01-01 (sprint planning `2026-12-31__release-v9.23` — trend row appended); prior — 2026-12-29 (sprint planning `2026-12-29__release-v9.22` — trend row appended); prior — 2026-12-22 (sprint planning `2026-12-22__release-v9.21` — trend row appended); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# pip-audit Trend Log

## Purpose

`BLG-QA-103`: `sprint_planning_prompt.md`'s STEP -1 Pre-Sprint Vulnerability Scan (advisory 6) runs `pip-audit -r backend/requirements.txt --format=json` every sprint planning, but until this log existed the result was recorded only in that cycle's own `sprint_planning_notes.md` — nothing tracked whether the same finding recurs, whether a "pip-audit unavailable" gap recurs, or how the dependency count is trending, across cycles.

## Convention

From `sprint_planning_prompt.md` v3.18 onward (this story), STEP -1 advisory 6 appends one row to the table below in the same sprint-planning session that runs the scan, in addition to (not instead of) the existing `sprint_planning_notes.md` note. Columns:

| Column | Meaning |
|--------|---------|
| Cycle | The `cycle_id` this scan ran under |
| Date | Date the scan was run (usually the sprint planning session date) |
| Dependencies scanned | Total resolved dependency count `pip-audit` reported against, or "—" if the tool didn't run |
| Result | `Clean`, `N finding(s)`, or `Unavailable` (tool not installed/runnable) |
| Resolution status | For a non-clean result: `Accepted risk (backlog item)`, `Resolved same cycle`, or `Open`. `—` for `Clean`/`Unavailable` |
| Notes | Anything worth carrying forward — CVE IDs, the specific unavailability cause, notable dependency-count deltas |

A recurring `Unavailable` reading (the same environment gap appearing 2+ consecutive cycles) or a finding whose `Resolution status` stays `Open` across 2+ cycles should be raised as its own backlog item by whoever notices it during a later sprint planning or `groom backlog` pass — this log's job is to make that recurrence visible, not to auto-file anything itself.

## Log

| Cycle | Date | Dependencies scanned | Result | Resolution status | Notes |
|-------|------|----------------------|--------|--------------------|-------|
| `2026-12-31__release-v9.23` | 2027-01-01 | 52 | 1 finding(s) | Accepted risk (BLG-OPS-236) | Sprint planning STEP -1.6. Same finding as v9.22: `pillow` 13.0.0, CVE-2026-137940, no fixed version; `BLG-OPS-236` tracks the fix. Same 52-dependency count. |
| `2026-12-29__release-v9.22` | 2026-12-29 | 52 | 1 finding(s) | Accepted risk (BLG-OPS-236) | Sprint planning STEP -1.6. Same finding as v9.21: `pillow` 13.0.0, CVE-2026-137940, moderate, no fixed version; `BLG-OPS-236` tracks the fix. One dependency fewer than v9.21; the drop was not investigated. |
| `2026-12-22__release-v9.21` | 2026-12-22 | 53 | 1 finding(s) | Open | Sprint planning STEP -1.6. `pillow` 13.0.0, CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9), moderate, no fixed version. Transitive through `reportlab`; ImageMath is not used here. Re-checked by ST-50 (`BLG-TECH-27`). Same 53-dependency count as v9.20. |
| `2026-11-03__release-v9.15` | 2026-11-03 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). Same 53-dependency count as v9.14. |
| `2026-11-06__release-v9.16` | 2026-11-09 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/python3 -m pip_audit`; system `pip-audit` not installed). Same 53-dependency count as v9.15. |
| `2026-11-11__release-v9.17` | 2026-11-12 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit` 2.10.1; system `pip-audit` not installed). Same 53-dependency count as v9.16. |
| `2026-11-18__release-v9.18` | 2026-11-18 | 53 | Clean | — | Sprint planning STEP -1.6. `pip-audit -r backend/requirements.txt --format=json`; 0 vulnerabilities, no fixes. Same 53-dependency count as v9.17. |
| `2026-12-10__release-v9.19` | 2026-12-10 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/python3 -m pip_audit` 2.10.1; system `pip-audit` not on `PATH`); 0 vulnerabilities. Same 53-dependency count as v9.18. |
| `2026-12-17__release-v9.20` | 2026-12-17 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit` 2.10.1; system `pip-audit` not on PATH). Same 53-dependency count as v9.19; no findings. |
| `2026-10-29__release-v9.14` | 2026-10-29 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). Same 53-dependency count as v9.13. |
| `2026-10-16__release-v9.13` | 2026-10-16 | 53 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). 53 dependencies, up from 52 at v9.12. |
| `2026-10-12__release-v9.12` | 2026-10-13 | 52 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). The count dropped from 60 to 52 with no change to `backend/requirements.txt` in this cycle, so the drop is in transitive resolution. Not investigated here; ST-28's dependency bumps will move it again. |
| `2026-10-08__release-v9.11` | 2026-10-08 | 60 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). Same 60-dependency count as v9.10. |
| `2026-10-06__release-v9.10` | 2026-10-06 | 60 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/pip-audit`). The scan covers 60 resolved dependencies, up from 58, which reflects transitive resolution and is not a new direct requirement. The v9.9 reading recorded in that cycle's `sprint_planning_notes.md` (clean, 58) has no row here; it was not backfilled. |
| `2026-09-28__release-v9.8` | 2026-09-28 | 58 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/python3 -m pip_audit`); the bare `pip-audit` command is not on the system `PATH` in this environment (CLAUDE.md §9 pattern), so this is not an `Unavailable` reading. |
| `2026-09-23__release-v9.7` | 2026-09-23 | 58 | Clean | — | Sprint planning STEP -1.6. Run via the project virtualenv (`backend/.venv/bin/python3 -m pip_audit`); the bare `pip-audit` command is not on the system `PATH` in this environment (CLAUDE.md §9 pattern), so this is not an `Unavailable` reading. |
| `2026-09-21__release-v9.6` | 2026-09-21 | 58 | Clean | — | Run via the project virtualenv (`backend/.venv/bin/pip-audit`); the bare `pip-audit` command is not on the system `PATH` in this environment (CLAUDE.md §9 pattern), so this is not an `Unavailable` reading. |
| `2026-09-15__release-v9.5` | 2026-09-16 | 58 | Clean | — | — |
| `2026-09-14__release-v9.4` | 2026-09-14 | 58 | Clean | — | — |
| `2026-09-09__release-v9.3` | 2026-09-09 | 57 | Clean | — | — |
| `2026-09-07__release-v9.2` | 2026-09-07 | 58 | Clean | — | — |
| `2026-09-03__release-v9.1` | 2026-09-03 | 58 | Clean | — | — |
| `2026-08-21__release-v9.0` | 2026-08-21 | 57 | Clean | — | Dependency count dropped 58→57 vs the prior two readings; not investigated as part of this backfill (no finding was associated with the drop) — noted here so a future reviewer has the data point if the count matters later. |
| `2026-08-17__release-v8.9` | 2026-08-17 | 58 | Clean | — | — |
| `2026-08-14__release-v8.8` | 2026-08-14 | — | Unavailable | — | `pip-audit` not installed in the sprint-planning environment (`command not found`). Recorded as advisory only at the time; did not recur at the next reading (`v8.9`, 5 days later, back to a clean 58-dependency scan) — a one-off environment gap, not a recurring one. |
| `2026-08-12__release-v8.7` | 2026-08-12 | — | Clean | — | Dependency count not stated in the source `sprint_planning_notes.md` entry for this cycle (named specific packages instead of a total) — recorded as "—" rather than guessing a number. |

**Backfill scope note:** the 6 rows above (`v8.7` through `v9.2`) were backfilled from each cycle's own `sprint_planning_notes.md ## Pre-Sprint Vulnerability Scan` section as part of this story (ST-14) — the AC only requires the convention to apply "from the next sprint planning onward," but a log with a single row is not yet a trend, so the most recent 6 available readings were pulled in to give this table an immediately useful starting history. Earlier cycles were not searched — no claim is made about pip-audit's history before `v8.7`.

## Document History

| Version | Date | Author | Change |
|---------|------|--------|--------|
| 1.0 | 2026-09-08 | Sprint Execution Engine | Created (ST-14, EPIC-03, v9.2, BLG-QA-103). Convention documented; backfilled with the 6 most recent readings (`v8.7`–`v9.2`) found in each cycle's `sprint_planning_notes.md`. |
