**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-22

# Backlog Health Report — 2026-12-22

Run: `GROOM-20261222-01`, invoked as `post_ship_closure.md` STEP 12 for `2026-12-17__release-v9.20` (not a dry run). Lock acquired and released.

## Summary

```
Backlog Health Summary — 2026-12-22

Total items reviewed: 405 at the start of this run (including BLG-GOV-437 and BLG-GOV-438, filed at closure STEP 8); 371 after 34 were archived
Complete — Archive: 34
Killed — Archive: 0
Active — Keep: 371
Orphans flagged: 0
Blocked — stale blocker flagged: 0
Spec debt items — resolved: 3 (BLG-SPEC-206, BLG-SPEC-208, BLG-SPEC-245; shipped v9.20 ST-28, ST-24, ST-36, archived)
Spec debt items — still open: unchanged apart from the three above
Priority misalignments flagged: 0
Promotion candidates: 9 (the open v9.21 P1/P2 items)
Ambiguous items resolved: 2 (BLG-FE-361, BLG-GOV-408: archived on Product Owner confirmation)
```

Archived (34): the 31 v9.20 source items bannered at closure STEP 3 (including the case (ii) sources `BLG-SPEC-206` and `BLG-QA-230`); `BLG-GOV-430` (v9.19 ST-38 AC 2, met at the v9.20 sprint start); and, as Ambiguous — Confirm items resolved by the Product Owner (the user, in session, 2026-12-22), `BLG-FE-361` (P1, fixed on the EPIC-05 branch before merge, `bdb8361f`) and `BLG-GOV-408` (met by roadmap rebalance `2026-11-18__scheduled`, DL-090). Both carried their ✅ banner in the `Provisional-Target` field, not on the first body line, so §6 did not classify them as Complete. `BLG-GOV-408` had stayed active for four grooms for that reason.

Kept open as post-merge trackers (closure STEP 3.1 case (i)): `BLG-SEC-48`, `BLG-BE-247`, `BLG-AI-41` and `BLG-GOV-200`, each with a dated remainder estimate. `BLG-FE-342` stays open for its nine-form P3 remainder.

## Pre-Scan Results (STEP 1.1–1.3)

- **Gate Field Normalisation:** 0 `**Gate:**` labels in `backlog.md`.
- **Effort Day-Range Validation:** PASS. 0 items are missing a required day range.
- **Field-Completeness Scan:** PASS. 0 items are missing `**Effort:**` or `**Provisional-Target:**`.
- **Gate-Inheritance Field-Completeness Scan:** PASS. 0 candidates found.
- **Governance Prompt Duplicate Cross-Check:** PASS. 0 candidates. Prompt changes since the last groom: `execution_prompt.md` v3.102–v3.104, `release_planning_prompt.md` v2.78, `roadmap_prompt.md` v9.40, `post_ship_closure.md` v2.54, `qa_evidence_template.md` v1.20–v1.21. The open `BLG-GOV-*` items naming those files were checked against those changes. `BLG-GOV-418` (§25 DoQ line in the template) is not covered: ST-35's v1.20 template has no §25 line. `BLG-GOV-417` (case (ii) escalation carry) is not covered by v2.54 (owner ruling). `BLG-GOV-434` (Sprint Planning ownership rule) is untouched. `BLG-GOV-200` stays open for its AC 4 only. `BLG-GOV-437` was filed this closure.

## Release Planning Archive List (STEP 0/1)

Source: `claude/cycles/2026-12-17__release-v9.20/run_manifest.md` (0 already-resolved banners). Nothing to classify.

## Ephemeral Section Cleanup (STEP 1.5)

None found. No `## ` heading was removed (`git diff | grep '^-## '` is empty).

## Spec-Debt Deep Review

Not due: invocation 1 of 3 since the marker `2026-12-10__release-v9.19`. STEP 3's per-item check ran: the three `BLG-SPEC-*` items above shipped and were archived.

## Deferral Age Validation (STEP 3.5)

122 open items still carry `Provisional-Target: v9.20`, which has now shipped without them. Nearly all are the 105 stale-tagged items retargeted to v9.20 on 2026-12-17 by the PMO Lead at the user's direction (v9.19 closure §6). Each has a dated note, which counts as a named re-deferral, so their consecutive-deferral count is 1. No item reaches the 3-cycle flag. Their targets are for the next rebalance (`BLG-GOV-438`) or Release Planning to re-set. This run does not retag them (status and flags only; the 2026-12-17 retag was user-directed).

## ID Uniqueness Scan (STEP 4.5)

PASS for this run's additions: every new archive ID appears exactly twice as a compliant §6.1 stub + verbatim pair, and no active ID appears in the archive. The post-write check finds no `✅ COMPLETE` or `❌ Killed` on a heading or first body line in the active sections.

## Promotion Candidates

| Item ID | Title (short) | Priority | Why Promote | Target Release | Pre-work Status |
|---------|---------------|----------|-------------|----------------|-----------------|
| BLG-OPS-238 | Yahoo refuses the production token | P1 | Accepted v9.20 found condition; P1 by PO ruling | v9.21 | Cause found (v9.20 ST-20) |
| BLG-OPS-234 | Worker secret type check; preview URLs off | P2 | Accepted v9.20 found defect; `LL-v9.20-P3-02` | v9.21 | None needed |
| BLG-OPS-235 | Post-grace stop-health check reads `current_stop` | P2 | Accepted v9.20 found defect | v9.21 | None needed |
| BLG-OPS-239 | Nightly-stop staleness check misfires after restarts | P2 | Accepted v9.20 found defect | v9.21 | None needed |
| BLG-OPS-240 | `api_call_log` is 57% of the production database | P2 | Accepted v9.20 found condition | v9.21 | Measured (v9.20 ST-23) |
| BLG-AI-44 | Debrief focus sentence repeats note dates | P2 | Accepted v9.20 post-merge finding; closes `BLG-AI-41` | v9.21 | None needed |
| BLG-GOV-437 | Commit check for P1/P2 acceptance | P2 | Head of Specs Team ruling on the v9.20 Recurrence Escalation | v9.21 | Ruling recorded |
| BLG-GOV-438 | Rebalance before planning v9.21 | P2 | Converted Carry-Forward row; rebalance due by cadence | v9.21 | None needed |
| BLG-QA-291 | Test-suite health audit | P2 | Filed from the v9.20 sprint-close review | v9.21 | None needed |

Note: this list is advisory only. No items are added to the roadmap by this engine. `BLG-SEC-48`, `BLG-BE-247` and `BLG-AI-41` are post-merge trackers, not sprint work.

## Priority Alignment Notes

No misalignments found.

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
| BLG-SPEC-206 | `data_model.md#DS-47`; `exit_modal.md#Exit Reason` | Resolved (v9.20 ST-28; pre-selection follows in `BLG-FE-360`) | Archived |
| BLG-SPEC-208 | `data_model.md#Drift Detector Triage` | Resolved (v9.20 ST-24) | Archived |
| BLG-SPEC-245 | `Specs_Index.md#8b` | Resolved (v9.20 ST-36) | Archived |

## Items Requiring Product Owner Decision

- The 122 open items still tagged `Provisional-Target: v9.20` (Deferral Age Validation above): re-set at the next rebalance (`BLG-GOV-438`) or v9.21 Release Planning.
