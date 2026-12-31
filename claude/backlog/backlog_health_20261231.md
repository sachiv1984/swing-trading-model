**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-31

# Backlog Health Report — 2026-12-31

Run: `GROOM-20261231-01`, invoked as `post_ship_closure.md` STEP 12 for `2026-12-29__release-v9.22` (not a dry run). The change plan was confirmed by the Product Owner (the user, in session, 2026-12-31) before any write. Lock acquired and released.

## Summary

```
Backlog Health Summary — 2026-12-31

Total items reviewed: 385 (including BLG-OPS-255, filed at this closure); 262 after 123 were archived; 263 with BLG-AI-57, filed after the groom
Complete — Archive: 123
Killed — Archive: 0
Active — Keep: 262 (93 gated)
Orphans flagged: 0
Blocked — stale blocker flagged: 0
Spec debt items — resolved: 18 (archived)
Spec debt items — still open: 22
Priority misalignments flagged: 0
P3-next: 106 / 55.95d (cap 56d); P3-parked: 22 / 12.95d; moved: 79
Promotion candidates: 8
Ambiguous items resolved: 0
```

**Archived (123):** every item with a ✅ COMPLETE banner on its first body line: the v9.22 source items whose criteria are all met, four items carried by `BLG-AI-43` (`BLG-AI-32`, `BLG-AI-33`, `BLG-AI-34` and `BLG-AI-40`), the older trackers `BLG-QA-241` and `BLG-QA-293`, the items completed during the cycle, and `BLG-GOV-428`, completed when its 12 priorities were written.

**Kept open as post-merge trackers (closure STEP 3.1 case (i)):** `BLG-OPS-250`, `BLG-OPS-249`, `BLG-OPS-243`, `BLG-AI-53`, `BLG-GOV-425`, `BLG-GOV-426`, `BLG-GOV-427`, `BLG-GOV-436`, `BLG-GOV-434`, `BLG-GOV-403` and `BLG-SPEC-251`, each with a dated remainder estimate. `BLG-OPS-240`, `BLG-OPS-212`, `BLG-GOV-429`, `BLG-BE-251` and `BLG-OPS-246` stay open from v9.21.

## Pre-Scan Results

- **Gate Field Normalisation:** 0 `**Gate:**` labels in `backlog.md`.
- **Field-Completeness Scan:** PASS. 0 items are missing `**Effort:**` or `**Provisional-Target:**`.
- **Item integrity:** `scripts/check_backlog_item_integrity.py` passed before and after the run.

## Release Planning Archive List

Source: `claude/cycles/2026-12-29__release-v9.22/run_manifest.md`, Outstanding Action 3. All seven are archived: `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101`, `BLG-FE-279`, `BLG-GOV-396`, `BLG-GOV-419` and `BLG-GOV-439`.

## Ephemeral Section Cleanup

None found. No `## ` heading was removed.

## Spec-Debt Deep Review

Due (3 of 3 since `2026-12-10__release-v9.19`) and run.

- `scripts/check_specs_index_freshness.py`: PASSED.
- Every `docs/specs/` path in `execution_state.json` for v9.20, v9.21 and v9.22 was compared with `Specs_Index.md`. One path is not in the index: `docs/specs/qa/ai_s13_boundary_test_suite.md`. It is not a gap, because `docs/specs/qa/` is excluded from the index by design (`check_specs_index_freshness.py`, `EXCLUDE_DIR_PREFIXES`).
- Candidates: 1. Items filed: 0. Confirmed not a gap: 1.
- Marker moved to `2026-12-29__release-v9.22`. The next review is due in 3 grooms.
- `scripts/report_spec_debt_aging.py`: 8 ungated items have gone 2 or more releases without a story: `BLG-SPEC-222` (7), `BLG-SPEC-224` and `BLG-SPEC-225` (6), `BLG-SPEC-230` and `BLG-SPEC-231` (5), `BLG-SPEC-242` (4), `BLG-SPEC-248` and `BLG-SPEC-250` (2). Release Planning §1.1 reads the same report.

## Deferral Age Validation

25 unshipped items carried a target of v9.22. Each was reset with a dated note, on Product Owner confirmation, which counts as a named re-deferral:
- 9 to `v9.23`: `BLG-OPS-212`, `BLG-GOV-429`, `BLG-OPS-240`, `BLG-SPEC-251`, `BLG-OPS-246`, `BLG-BE-251`, `BLG-OPS-249`, `BLG-OPS-250`, `BLG-SPEC-253`.
- 16 to `TBD`: `BLG-FE-367`, `BLG-FE-368`, `BLG-FE-369`, `BLG-FE-370`, `BLG-FE-372`, `BLG-FE-377`, `BLG-SPEC-252`, `BLG-QA-296`, `BLG-QA-297`, `BLG-QA-298`, `BLG-QA-299`, `BLG-GOV-448`, `BLG-BE-253`, `BLG-BE-254`, `BLG-BE-259`, `BLG-BE-260`.

## ID Uniqueness Scan

PASS. No ID is active twice, no active ID is in the archive, and no `✅ COMPLETE` or `❌ Killed` marker is left on a first body line in the active sections.

## Promotion Candidates

| Item ID | Title (short) | Priority | Why Promote | Target Release | Pre-work Status |
|---------|---------------|----------|-------------|----------------|-----------------|
| BLG-OPS-251 | Stop a Playwright shard after 10 failures | P2 | Accepted v9.22 P2 | v9.23 | None needed |
| BLG-OPS-252 | Open an issue for every recurring duty when it falls due | P2 | Accepted v9.22 P2 | v9.23 | None needed |
| BLG-SEC-56 | Rotate the Alpaca key and document the paper trading key | P2 | Accepted v9.22 P2 | v9.23 | None needed |
| BLG-QA-302 | Run the overdue quarterly Playwright and staging re-run | P2 | Accepted v9.22 P2 | v9.23 | None needed |
| BLG-FE-385 | Open Positions on the decision-first table | P2 | Site review finding R1 | v9.23 | None needed |
| BLG-FE-386 | Screener Hits card counts only today's new signals | P2 | Site review finding R2 | v9.23 | None needed |
| BLG-FE-387 | Different names for Trade Entry's two "Fill Price" fields | P2 | Site review finding R3 | v9.23 | None needed |
| BLG-FE-388 | Real fee rate in cost breakdowns; limits in Settings | P2 | Site review finding R4 | v9.23 | None needed |

Note: This list is advisory only. No items are added to the roadmap by this engine. The other ungated P1 and P2 items are trackers, except `BLG-TECH-21` (v10.0, standing override).

## Priority Alignment Notes

The 12 gated Arc 5 items that were held at P1 now have the priorities the Product Owner decided on 2026-12-30: `BLG-FE-43` and `BLG-FEAT-73` at P2; `BLG-FE-45`, `54`, `58`, `59`, `62`, `63`, `68`, `69`, `70` and `71` at P3. Two P1s are left: `BLG-BE-251` and `BLG-SPEC-35` (gated).

## P3 Tiers

Days are calibrated: an item's own day range or remainder estimate first, then the canonical midpoint. `BLG-OPS-241` (0.5d) and `BLG-SPEC-248` (2.5d) keep Release Planning's raises. Order: Backend, QA, Ops/Security, Spec, Governance, Frontend/UX/Product, AI; oldest filed first. 40 items stayed in P3-next.

| Tier | Items | Days | Moved in |
|------|-------|------|----------|
| P3-next (cap 56d) | 106 | 55.95 | `BLG-BE-222`, `BLG-QA-284`, `BLG-OPS-254`, `BLG-FE-45`, `BLG-AI-55`, `BLG-BE-220`, `BLG-QA-286`, `BLG-OPS-255`, `BLG-FE-299`, `BLG-AI-56`, `BLG-BE-221`, `BLG-QA-288`, `BLG-FE-301`, `BLG-BE-224`, `BLG-QA-292`, `BLG-FE-302`, `BLG-BE-225`, `BLG-QA-295`, `BLG-FE-304`, `BLG-BE-227`, `BLG-QA-296`, `BLG-FE-305`, `BLG-BE-230`, `BLG-QA-297`, `BLG-FE-306`, `BLG-BE-232`, `BLG-QA-298`, `BLG-FE-307`, `BLG-BE-233`, `BLG-QA-299`, `BLG-FEAT-104`, `BLG-BE-237`, `BLG-QA-301`, `BLG-FE-324`, `BLG-BE-238`, `BLG-UX-22`, `BLG-BE-239`, `BLG-FE-326`, `BLG-BE-240`, `BLG-FE-327`, `BLG-BE-241`, `BLG-FE-329`, `BLG-BE-242`, `BLG-FE-330`, `BLG-BE-244`, `BLG-FE-331`, `BLG-BE-248`, `BLG-FE-332`, `BLG-BE-249`, `BLG-FE-333`, `BLG-BE-253`, `BLG-FE-334`, `BLG-BE-254`, `BLG-FE-336`, `BLG-BE-259`, `BLG-FE-337`, `BLG-BE-260`, `BLG-FE-338`, `BLG-BE-262`, `BLG-FE-340`, `BLG-FE-341`, `BLG-FE-343`, `BLG-FE-344`, `BLG-FE-346`, `BLG-FE-348`, `BLG-FE-354` |
| P3-parked | 22 | 12.95 | `BLG-FE-383`, `BLG-FE-384`, `BLG-FE-393`, `BLG-FE-394`, `BLG-FE-395`, `BLG-FE-396` |

**Ready P3 items without a tier, because nothing can be built yet:**
- Tier removed in this run, waiting on a run or a live look: `BLG-GOV-403`, `BLG-GOV-425`, `BLG-GOV-426`, `BLG-GOV-427`, `BLG-GOV-434`, `BLG-GOV-436`, `BLG-OPS-249`.
- Already without one: `BLG-OPS-212`, `BLG-GOV-429`, `BLG-OPS-246`, `BLG-OPS-207` and `BLG-OPS-236`. `BLG-AI-57` is a review task for its officer.

## Orphans Flagged

None.

## Blocked Items — Stale Blockers

None.

## Items Requiring Product Owner Decision

None. The decisions this run needed were given in session.
