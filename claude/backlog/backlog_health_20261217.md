**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-17

# Backlog Health Report — 2026-12-17

Run: `GROOM-20261217-01`, invoked as `post_ship_closure.md` STEP 12 for `2026-12-10__release-v9.19` (not a dry run). Lock acquired and released.

## Summary

```
Backlog Health Summary — 2026-12-17

Total items reviewed: 417 at the start of this run (including BLG-GOV-435, filed at closure STEP 8); 374 after 44 were archived and BLG-SPEC-245 was filed by the deep review
Complete — Archive: 44
Killed — Archive: 0
Active — Keep: 374
Orphans flagged: 0
Blocked — stale blocker flagged: 0
Spec debt items — resolved: 2 (BLG-SPEC-205, BLG-SPEC-240; shipped v9.19 ST-36 and ST-06, archived)
Spec debt items — still open: unchanged apart from the two above, plus BLG-SPEC-245 (new)
Priority misalignments flagged: 0
Promotion candidates: 15 (the 13 open accepted v9.19 P2s, BLG-BE-247 and BLG-SEC-48)
Ambiguous items resolved: 0 (none surfaced)
```

Archived (44): the 39 v9.19 source items with ✅ COMPLETE banners (31 bannered at closure STEP 3; 8 bannered in-cycle), `BLG-FE-241` (met by ST-21, bannered at closure STEP 3), the in-cycle trackers `BLG-QA-285` (ST-12 listen-through) and `BLG-BE-243` (ST-18 production check), `BLG-FE-349` (P2, fixed on the EPIC-01 branch before merge) and `BLG-GOV-421` (v9.18 ST-23, AC 3 met 2026-12-15).

Kept open as post-merge trackers (closure STEP 3.1 case (i)): `BLG-GOV-430` (ST-38 AC 2) and `BLG-GOV-433` (ST-40 AC 2), each with a dated remainder estimate.

## Pre-Scan Results (STEP 1.1–1.3)

- **Gate Field Normalisation:** 0 `**Gate:**` labels in `backlog.md`.
- **Effort Day-Range Validation:** PASS. 0 items are missing a required day range.
- **Field-Completeness Scan:** PASS. 0 items are missing `**Effort:**` or `**Provisional-Target:**`.
- **Gate-Inheritance Field-Completeness Scan:** PASS. 0 candidates found.
- **Governance Prompt Duplicate Cross-Check:** PASS. 0 candidates. Prompt changes since the last groom: `execution_prompt.md` v3.99–v3.101, `release_planning_prompt.md` v2.76–v2.77, `roadmap_prompt.md` v9.39, `post_ship_closure.md` v2.52–v2.53, `delivery_verification_prompt.md` v3.20, `qa_evidence_template.md` v1.19. The open `BLG-GOV-*` items naming those files (`BLG-GOV-411`, `-415`, `-416`, `-417`, `-418`, `-419`, `-423`, `-424`, `-426`, `-427`, `-434`, `-435`) describe problems none of those changes address. `BLG-GOV-430` and `BLG-GOV-433` are their own stories' open post-merge ACs.

## Release Planning Archive List (STEP 0/1)

Source: `claude/cycles/2026-12-10__release-v9.19/run_manifest.md` (0 already-resolved banners). Nothing to classify.

## Ephemeral Section Cleanup (STEP 1.5)

None found. No `## ` heading was removed (`git diff | grep '^-## '` is empty).

## Spec-Debt Deep Review

Due: invocation 3 of 3 since the marker `2026-11-06__release-v9.16`. Marker updated to `2026-12-10__release-v9.19`.
- Ran `scripts/check_specs_index_freshness.py`: 1 candidate, `docs/specs/frontend/pages/help.md` (created by v9.19 ST-01), not registered in `Specs_Index.md`.
- Genuine gap, not covered by an existing item: filed **`BLG-SPEC-245`** (P3, XS, v9.20, Head of Specs Team).
- 0 candidates confirmed not-a-gap.

## ID Uniqueness Scan (STEP 4.5)

PASS for this run's additions: every new archive ID appears exactly twice as a compliant §6.1 stub + verbatim pair, and no active ID appears in the archive. The pre-existing archive exceptions are unchanged.

## Promotion Candidates

| Item ID | Title (short) | Priority | Why Promote | Target Release | Pre-work Status |
|---------|---------------|----------|-------------|----------------|-----------------|
| BLG-FE-342 | Core forms to the error-message standard | P2 | Accepted v9.19 found defect; covers TSG-v919-01 | v9.20 | Standard adopted (ST-06) |
| BLG-FE-345 | Sortable table headers by keyboard | P2 | Accepted v9.19 found defect (WCAG) | v9.20 | None needed |
| BLG-FE-350 | Text alternative for charts | P2 | Accepted v9.19 found defect (WCAG) | v9.20 | None needed |
| BLG-FE-351 | Trade History rows expandable by keyboard | P2 | Accepted v9.19 found defect (WCAG) | v9.20 | None needed |
| BLG-FE-357 | 320 px overflow on Signals card and Performance rows | P2 | Accepted v9.19 found defect | v9.20 | None needed |
| BLG-QA-287 | WCAG 2.2 Daily Position Monitor journey flake | P2 | Quarantined; no PR signal until fixed | v9.20 | None needed |
| BLG-BE-245 | Plan vs Reality R basis | P2 | Accepted v9.19 found defect; follows ST-22's ruling | v9.20 | Ruling exists (`DEL-20261215-02`) |
| BLG-AI-41 | Label the debrief prompt's numbers | P2 | Accepted v9.19 follow-up | v9.20 | None needed |
| BLG-BE-246 | Debrief names an untrailed stop as hit | P2 | Accepted v9.19 found defect | per item | None needed |
| BLG-AI-42 | Chat market regime and risk-off flag | P2 | Accepted v9.19 found defect | per item | None needed |
| BLG-OPS-226 | Yahoo failures at 13× baseline | P2 | Accepted v9.19 found condition | per item | Diagnosis needed |
| BLG-OPS-227 | Hosting docs say Render Starter | P2 | Accepted v9.19 found defect | per item | None needed |
| BLG-SEC-51 | Supabase MCP sign-in in the credential register | P2 | Accepted v9.19 follow-up | per item | None needed |
| BLG-BE-247 | RLS on runtime-created tables, checked in CI | P2 | Security advisor finding, filed in-cycle | v9.20 | 41 tables already done by hand |
| BLG-SEC-48 | Access control in front of the site and API | P2 | Phase 4 conditional access remedy | v9.20 | Decided (`BLG-SEC-46`) |

Note: this list is advisory only. No items are added to the roadmap by this engine.

## Priority Alignment Notes

No P0/P1 misalignments. **Stale target tags:** 105 open items name a Provisional-Target of v9.19 or earlier (39 v9.15, 25 v9.16, 22 v9.17, 3 v9.18, 16 v9.19), up from 91 at `GROOM-20261210-01`. The 16 still on v9.19 are `BLG-AI-34`, `BLG-FE-326`, `BLG-FE-327`, `BLG-UX-22`, `BLG-SPEC-241`, `BLG-SPEC-242`, `BLG-BE-224`, `BLG-BE-225`, `BLG-FE-336`, `BLG-FE-337`, `BLG-BE-237`, `BLG-FE-338`, `BLG-BE-238`, `BLG-BE-239`, and the two case (i) trackers `BLG-GOV-430`/`BLG-GOV-433` (met by v9.20 events). **Done after this run, same day:** at the user's direction, the PMO Lead retargeted all 105 to `Provisional-Target: v9.20`, each with a dated note (closure record §6). Release Planning still selects within capacity.

## Orphans Flagged

None.

## Blocked Items — Stale Blockers

None.

## Spec Debt Status

| Item ID | Spec | Status | Action taken |
|---------|------|--------|-------------|
| BLG-SPEC-205 | `metrics_definitions.md` §Weekly Digest Alert Counts | Resolved (v9.19 ST-36) | Archived |
| BLG-SPEC-240 | `design_system.md` §Error Messages | Resolved (v9.19 ST-06) | Archived |
| BLG-SPEC-245 | `Specs_Index.md` §8b | Open (new) | Filed by the deep review |

## Items Requiring Product Owner Decision

- None outstanding. The 105 stale-tagged items were retargeted the same day (above). v9.20 Release Planning must still choose among them within capacity (~28 days).
