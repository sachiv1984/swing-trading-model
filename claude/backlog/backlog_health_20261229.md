**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-29

# Backlog Health Report — 2026-12-29

Run: `GROOM-20261229-01`, invoked as `post_ship_closure.md` STEP 12 for `2026-12-22__release-v9.21` (not a dry run). The change plan was confirmed by the Product Owner (the user, in session, 2026-12-29) before any write. Lock acquired and released.

## Summary

```
Backlog Health Summary — 2026-12-29

Total items reviewed: 447 (including 5 filed at closure STEP 8); 351 after 96 were archived
Complete — Archive: 96
Killed — Archive: 0
Active — Keep: 351 (94 gated)
Orphans flagged: 0
Blocked — stale blocker flagged: 0
Spec debt items — resolved: 10 (archived)
Spec debt items — still open: unchanged apart from those, plus BLG-SPEC-253 filed this closure
Priority misalignments flagged: 0
P3-next: 133 / 55.95d (cap 56d); P3-parked: 77 / 39.10d; moved: 210 (first run)
Promotion candidates: 15
Ambiguous items resolved: 4 (BLG-GOV-200, BLG-GOV-438, BLG-OPS-235, BLG-GOV-178: archived)
```

**Archived (96):** 92 items with a ✅ COMPLETE banner on the first body line, and four that needed a decision:
- `BLG-GOV-200`, `BLG-GOV-438` and `BLG-OPS-235`: completion notes lower in the entry. Archived on Product Owner confirmation.
- `BLG-GOV-178`: criterion met by the first production sample (`BLG-GOV-399`). Archived by the AI Compliance & Governance Officer (the user, in session), on condition that the sample is scheduled every quarter. `.github/workflows/ai-output-sampling-reminder.yml` now opens an issue on the 1st of each quarter.

**Kept open as post-merge trackers (closure STEP 3.1 case (i)):** `BLG-OPS-240`, `BLG-OPS-212`, `BLG-QA-241`, `BLG-GOV-439`, `BLG-QA-293`, `BLG-GOV-429` and `BLG-GOV-396`, each with a dated remainder estimate. `BLG-BE-251` stays open for its month-end criterion.

## Pre-Scan Results

- **Gate Field Normalisation:** 0 `**Gate:**` labels in `backlog.md`. Two in `backlog_archive.md` were left, because existing archive entries are not edited.
- **Effort Day-Range Validation:** PASS. 0 items are missing a required day range.
- **Field-Completeness Scan:** PASS. 0 items are missing `**Effort:**` or `**Provisional-Target:**`.
- **Gate-Inheritance Field-Completeness Scan:** PASS. 0 candidates found.
- **Governance Prompt Duplicate Cross-Check:** PASS. 0 candidates. The open `BLG-GOV-*` items that name a prompt were compared with the prompt changes of 2026-12-22 to 2026-12-29. `BLG-GOV-443` (rebalance age check) and `BLG-GOV-446` (production read path in the roadmap prompt) are still not covered.

## Release Planning Archive List

Source: `claude/cycles/2026-12-22__release-v9.21/run_manifest.md`, Outstanding Action 4.

| Item | Outcome |
|------|---------|
| `BLG-OPS-235`, `BLG-GOV-438`, `BLG-GOV-200` | Archived |
| `BLG-GOV-433` | Bannered at closure STEP 3 and archived |
| `BLG-OPS-53` scan allow-list entry | Not removed: it is in `scripts/scan_backlog_gate_conditions.py`, outside this engine's write scope. Closure record §6 |
| Stale `Provisional-Target: v9.20` tags | Reset (Deferral Age Validation below) |

## Ephemeral Section Cleanup

None found. No `## ` heading was removed.

## Spec-Debt Deep Review

Not due: invocation 2 of 3 since the marker `2026-12-10__release-v9.19`. It is due at the next groom.

## Deferral Age Validation

103 unshipped items carried a target of v9.20 or v9.21. Each was reset with a dated note, on Product Owner confirmation, which counts as a named re-deferral:
- 97 to `TBD` (83 from v9.20, 14 from v9.21).
- 6 to `v9.22`, because they wait on a live check or a routine run: `BLG-OPS-240`, `BLG-GOV-439`, `BLG-BE-251`, `BLG-OPS-246`, `BLG-OPS-212` and `BLG-GOV-429`.

## ID Uniqueness Scan

PASS for this run's additions: each new archive ID is a compliant stub and verbatim pair, and no active ID appears in the archive. The post-write check finds no `✅ COMPLETE` or `❌ Killed` on a heading or first body line in the active sections.

## Promotion Candidates

| Item ID | Title (short) | Priority | Why Promote | Target Release | Pre-work Status |
|---------|---------------|----------|-------------|----------------|-----------------|
| BLG-OPS-245 | Keep the scheduled trading jobs inside the CI allowance | P1 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-BE-257 | Slow data loading on staging and the live app | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-FE-378 | Prospective Heat Calculator shows no result and reads US prices as pounds | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-BE-255 | Stored P&L out of step with the price in the nightly job | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-BE-258 | System Status endpoint test: safe to run, meaningful result | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-BE-261 | A failed index download counts as a valid ranking | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-FE-366 | Tax-year report: HMRC share matching not applied | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-SEC-53 | Secret scan covers only a pull request's first 30 commits | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-SEC-55 | Alpaca key names in the rotation steps | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-SPEC-251 | SI-02 gate query: use the corrected join | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-OPS-250 | Run the backend test suite in parallel, once per push | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-GOV-447 | Review the speed and value of every CI check | P2 | Accepted v9.21 finding | v9.22 | None needed |
| BLG-GOV-449 | P1/P2 commit check needs a written acceptance | P2 | Head of Specs Team ruling, `LL-v9.21-P3-01` | v9.22 | Ruling recorded |
| BLG-GOV-450 | Review sprint close reconciliation as one mechanism | P2 | Head of Specs Team ruling, `LL-v9.21-P4-02` | v9.22 | Ruling recorded |
| BLG-BE-251 | Month-end exit check when the job starts late | P1 | Shipped; one production check left from 2027-01-01 | v9.22 | Tracker, not sprint work |

Note: This list is advisory only. No items are added to the roadmap by this engine. The other open P2s are trackers, except `BLG-TECH-21` (v10.0, standing override).

## Priority Alignment Notes

No misalignments found. The 12 gated Arc 5 items held at P1 are covered by `BLG-GOV-428`.

## P3 Tiers

First run of STEP 3.6. Days are calibrated: v9.21 Release Planning's raises are carried (`BLG-AI-46`, `BLG-SPEC-247`, `BLG-OPS-241` and `BLG-OPS-242` at 0.5d; `BLG-SPEC-248` at 2.5d; `BLG-BE-210` and `BLG-QA-250` at 1.0d). The order is Release Planning's: Backend, QA, Ops/Security, Spec, Governance, Frontend/UX/Product, AI; oldest filed first.

| Tier | Items | Days | Moved in | Moved out |
|------|-------|------|----------|-----------|
| P3-next (cap 56d) | 133 | 55.95 | `BLG-AI-43`, `BLG-AI-46`, `BLG-AI-51`, `BLG-AI-52`, `BLG-AI-53`, `BLG-AI-54`, `BLG-BE-195`, `BLG-BE-196`, `BLG-BE-197`, `BLG-BE-198`, `BLG-BE-199`, `BLG-BE-200`, `BLG-BE-201`, `BLG-BE-202`, `BLG-BE-203`, `BLG-BE-206`, `BLG-BE-209`, `BLG-BE-210`, `BLG-BE-212`, `BLG-BE-214`, `BLG-BE-216`, `BLG-BE-217`, `BLG-BE-218`, `BLG-BE-219`, `BLG-FE-267`, `BLG-FE-269`, `BLG-FE-270`, `BLG-FE-272`, `BLG-FE-274`, `BLG-FE-275`, `BLG-FE-276`, `BLG-FE-279`, `BLG-FE-280`, `BLG-FE-283`, `BLG-FE-284`, `BLG-FE-285`, `BLG-FE-286`, `BLG-FE-288`, `BLG-FE-289`, `BLG-FE-290`, `BLG-FE-291`, `BLG-FE-292`, `BLG-FE-293`, `BLG-FE-297`, `BLG-FEAT-101`, `BLG-GOV-403`, `BLG-GOV-409`, `BLG-GOV-410`, `BLG-GOV-411`, `BLG-GOV-412`, `BLG-GOV-415`, `BLG-GOV-416`, `BLG-GOV-417`, `BLG-GOV-418`, `BLG-GOV-423`, `BLG-GOV-425`, `BLG-GOV-426`, `BLG-GOV-427`, `BLG-GOV-428`, `BLG-GOV-434`, `BLG-GOV-436`, `BLG-GOV-440`, `BLG-GOV-441`, `BLG-GOV-442`, `BLG-GOV-443`, `BLG-GOV-445`, `BLG-GOV-446`, `BLG-GOV-448`, `BLG-OPS-225`, `BLG-OPS-228`, `BLG-OPS-229`, `BLG-OPS-230`, `BLG-OPS-233`, `BLG-OPS-237`, `BLG-OPS-241`, `BLG-OPS-242`, `BLG-OPS-247`, `BLG-OPS-248`, `BLG-OPS-249`, `BLG-QA-246`, `BLG-QA-249`, `BLG-QA-250`, `BLG-QA-252`, `BLG-QA-253`, `BLG-QA-254`, `BLG-QA-255`, `BLG-QA-256`, `BLG-QA-257`, `BLG-QA-258`, `BLG-QA-259`, `BLG-QA-261`, `BLG-QA-263`, `BLG-QA-266`, `BLG-QA-267`, `BLG-QA-273`, `BLG-QA-274`, `BLG-QA-275`, `BLG-QA-277`, `BLG-QA-278`, `BLG-QA-280`, `BLG-QA-282`, `BLG-QA-283`, `BLG-SEC-50`, `BLG-SEC-54`, `BLG-SPEC-223`, `BLG-SPEC-226`, `BLG-SPEC-227`, `BLG-SPEC-228`, `BLG-SPEC-229`, `BLG-SPEC-232`, `BLG-SPEC-233`, `BLG-SPEC-234`, `BLG-SPEC-235`, `BLG-SPEC-236`, `BLG-SPEC-237`, `BLG-SPEC-238`, `BLG-SPEC-239`, `BLG-SPEC-241`, `BLG-SPEC-243`, `BLG-SPEC-244`, `BLG-SPEC-246`, `BLG-SPEC-247`, `BLG-SPEC-248`, `BLG-SPEC-250`, `BLG-SPEC-252`, `BLG-SPEC-253`, `BLG-TECH-31`, `BLG-TECH-32`, `BLG-TECH-33`, `BLG-TECH-34`, `BLG-TECH-35`, `BLG-UX-09`, `BLG-UX-10` | — |
| P3-parked | 77 | 39.10 | `BLG-BE-220`, `BLG-BE-221`, `BLG-BE-222`, `BLG-BE-224`, `BLG-BE-225`, `BLG-BE-227`, `BLG-BE-230`, `BLG-BE-232`, `BLG-BE-233`, `BLG-BE-237`, `BLG-BE-238`, `BLG-BE-239`, `BLG-BE-240`, `BLG-BE-241`, `BLG-BE-242`, `BLG-BE-244`, `BLG-BE-248`, `BLG-BE-249`, `BLG-BE-253`, `BLG-BE-254`, `BLG-BE-259`, `BLG-BE-260`, `BLG-FE-299`, `BLG-FE-301`, `BLG-FE-302`, `BLG-FE-304`, `BLG-FE-305`, `BLG-FE-306`, `BLG-FE-307`, `BLG-FE-324`, `BLG-FE-326`, `BLG-FE-327`, `BLG-FE-329`, `BLG-FE-330`, `BLG-FE-331`, `BLG-FE-332`, `BLG-FE-333`, `BLG-FE-334`, `BLG-FE-336`, `BLG-FE-337`, `BLG-FE-338`, `BLG-FE-340`, `BLG-FE-341`, `BLG-FE-342`, `BLG-FE-343`, `BLG-FE-344`, `BLG-FE-346`, `BLG-FE-347`, `BLG-FE-348`, `BLG-FE-352`, `BLG-FE-353`, `BLG-FE-354`, `BLG-FE-355`, `BLG-FE-358`, `BLG-FE-359`, `BLG-FE-360`, `BLG-FE-364`, `BLG-FE-367`, `BLG-FE-368`, `BLG-FE-369`, `BLG-FE-370`, `BLG-FE-372`, `BLG-FE-377`, `BLG-FE-379`, `BLG-FEAT-104`, `BLG-GOV-451`, `BLG-QA-284`, `BLG-QA-286`, `BLG-QA-288`, `BLG-QA-292`, `BLG-QA-295`, `BLG-QA-296`, `BLG-QA-297`, `BLG-QA-298`, `BLG-QA-299`, `BLG-QA-300`, `BLG-UX-22` | — |

**Ready P3 items left without a tier, because nothing can be built yet:**
- `BLG-AI-32`, `BLG-AI-33`, `BLG-AI-34` and `BLG-AI-40`: subsumed by `BLG-AI-43` (P3-next), by ruling of 2026-12-23. They close when it ships.
- `BLG-QA-241`, `BLG-OPS-212`, `BLG-GOV-429`, `BLG-GOV-396`, `BLG-OPS-246`: wait on a run or a live look.
- `BLG-GOV-419` (next gate clearance), `BLG-OPS-207` (no invoice on the free plan) and `BLG-OPS-236` (no fixed pillow version was known when it was filed).

`BLG-GOV-451` and `BLG-QA-300` are parked by age, but Release Planning §1.4c step 1a still seats them, because they are post-ship deferred actions targeted at v9.22.

## Orphans Flagged

None.

| Item ID | Title | Last activity | Flag added |
|---------|-------|--------------|------------|
| — | — | — | — |

## Blocked Items — Stale Blockers

None.

| Item ID | Title | Blocker | Last updated | Flag added |
|---------|-------|---------|-------------|------------|
| — | — | — | — | — |

## Spec Debt Status

| Item ID | Spec | Status | Action taken |
|---------|------|--------|-------------|
| `BLG-SPEC-207`, `BLG-SPEC-209`, `BLG-SPEC-210`, `BLG-SPEC-211`, `BLG-SPEC-212`, `BLG-SPEC-213`, `BLG-SPEC-218`, `BLG-SPEC-219`, `BLG-SPEC-220`, `BLG-SPEC-249` | Named in each archive entry | Resolved (v9.21) | Archived |

## Items Requiring Product Owner Decision

None. The decisions this run needed were given in session.
