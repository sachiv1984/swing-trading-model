**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-10

# Backlog Health Report — 2026-12-10

Run: `GROOM-20261210-01`, invoked as `post_ship_closure.md` STEP 12 for `2026-11-18__release-v9.18` (not a dry run). Lock acquired and released.

## Summary

```
Backlog Health Summary — 2026-12-10

Total items reviewed: 418 at the start of this run (including BLG-GOV-432 and BLG-GOV-433, filed at closure STEP 8); 372 remain after 46 were archived
Complete — Archive: 46
Killed — Archive: 0
Active — Keep: 372
Orphans flagged: 0
Blocked — stale blocker flagged: 0
Spec debt items — resolved: 2 (BLG-SPEC-203, BLG-SPEC-204; shipped v9.18 ST-30 and ST-14, archived)
Spec debt items — still open: unchanged apart from the two above
Priority misalignments flagged: 0
Promotion candidates: 12 (11 P2 plus the P3 `BLG-OPS-224`)
Ambiguous items resolved: 0 (none surfaced)
```

Archived (46): the 40 v9.18 source items with ✅ COMPLETE banners (37 bannered at closure STEP 3; `BLG-OPS-217` and `BLG-GOV-378` at sprint close; `BLG-QA-268` already bannered in-sprint), `BLG-QA-276` (ST-30 AC 1 post-merge tracker, met 2026-12-10), and the 6 items fixed on their EPIC branch before merge (`BLG-FE-325`, `BLG-BE-229`, `BLG-BE-234`, `BLG-FE-335`, `BLG-BE-235`, `BLG-BE-236`). Each has a §6.1 stub and a verbatim copy.

Kept open as a post-merge tracker (closure STEP 3.1 case (i)): `BLG-GOV-421` (ST-23 AC 3).

## Pre-Scan Results (STEP 1.1–1.3)

- **Gate Field Normalisation:** 0 `**Gate:**` labels in `backlog.md`.
- **Effort Day-Range Validation:** PASS. 0 items are missing a required day range.
- **Field-Completeness Scan:** PASS. 0 items are missing `**Effort:**` or `**Provisional-Target:**`.
- **Gate-Inheritance Field-Completeness Scan:** PASS. 0 candidates found.
- **Governance Prompt Duplicate Cross-Check:** PASS. 0 candidates. Prompt changes since the last groom: `design_gate_prompt.md` v1.12 (ST-18) and v1.13, `execution_prompt.md` v3.96–v3.98, `post_ship_closure.md` v2.50–v2.51, `roadmap_prompt.md` v9.38, `delivery_verification_prompt.md` v3.19. The open items naming those files (`BLG-GOV-430` STEP 0, `BLG-GOV-432` §9.2 script check, `BLG-GOV-433` §1.4c) are not covered by any of them.

## Release Planning Archive List (STEP 0/1)

Source: `claude/cycles/2026-11-18__release-v9.18/run_manifest.md` (0 already-resolved banners). Nothing to classify.

## Ephemeral Section Cleanup (STEP 1.5)

None found. No `## ` heading was removed (`git diff | grep '^-## '` is empty).

## Spec-Debt Deep Review

Not due: invocation 2 of 3 since the marker `2026-11-06__release-v9.16`. (Closure STEP 7.2 ran `check_specs_index_freshness.py` anyway: PASSED.)

## ID Uniqueness Scan (STEP 4.5)

PASS for this run's additions: every new archive ID appears exactly twice as a compliant §6.1 stub + verbatim pair, and no active ID appears in the archive. The pre-existing archive exceptions are unchanged: `BLG-OPS-37`, `BLG-OPS-31`, `BLG-OPS-28`, `BLG-FE-49`, `BLG-FEAT-38` (triplicates), `BLG-GOV-202` and `TEST-GAP-EPIC-01` (two headers without the stub marker).

## Promotion Candidates

The open P2 follow-ups accepted by the Product Owner and Director of Quality during v9.18 (`BLG-SEC-48` targets v9.20, below), plus the P3 production check filed at verification:

| Item ID | Title (short) | Priority | Why Promote | Target Release | Pre-work Status |
|---------|---------------|----------|-------------|----------------|-----------------|
| `BLG-SEC-49` | `noindex` and robots.txt | P2 | ST-05 remedy; under 1 h; cuts discoverability until `BLG-SEC-48` | v9.19 | Ready |
| `BLG-GOV-430` | Commit `execution_state.json` to `main` at sprint start | P2 | Accepted P2; `LL-v9.18-P3-02` | v9.19 | Ready |
| `BLG-GOV-431` | Review real output soon after an AI-text change | P2 | Accepted P2 (process) | v9.19 | Ready |
| `BLG-FE-328` | Dashboard briefing "Ask the AI" context | P2 | Accepted P2 found defect | v9.19 | Ready |
| `BLG-BE-226` | Debrief R basis mismatch | P2 | Accepted P2 found defect | v9.19 | Needs a ruling first |
| `BLG-AI-35` | Focus sentence dropped on went-to-plan trades | P2 | Accepted P2 found defect | v9.19 | Needs logging first |
| `BLG-BE-228` | Duplicate INTC `trade_history` row | P2 | Accepted P2 found defect | v9.19 | Needs the user's go-ahead |
| `BLG-QA-281` | Triage non-strict axe incomplete contrast | P2 | Accepted P2 follow-up | v9.19 | Ready |
| `BLG-FE-339` | Trade History rules-option restore race | P2 | Accepted P2 found defect | v9.19 | Ready |
| `BLG-OPS-224` | Confirm the ST-17/ST-27 production tables | P3 | Verification addition (Phase 4 carry); one read-only query | v9.19 | Needs production read |
| `BLG-BE-231` | Notify when a split is detected | P2 | Accepted P2 follow-up | `TBD` | Ready |
| `BLG-OPS-223` | Weekly market-data volume check timeout | P2 | Accepted P2 found defect | `TBD` | Ready |

`BLG-SEC-48` (access control, P2) targets v9.20. The Phase 4 stage 3–4 items are listed in `current_roadmap.md` §3's Phase 4 programme plan (v9.19).

Note: This list is advisory only. No items are added to the roadmap by this engine.

## Priority Alignment Notes

No misalignments found. The open P1 items are gated on later arcs and carry no near release target. No release is scoped: `current_roadmap.md` §1 "Next planned release" is `[TBD]`.

## Orphans Flagged

None.

## Blocked Items — Stale Blockers

None.

## Spec Debt Status

| Item ID | Spec | Status | Action taken |
|---------|------|--------|-------------|
| `BLG-SPEC-203` | `reports.md#Unrealised P&L Card` | Resolved (v9.18 ST-30) | Archived |
| `BLG-SPEC-204` | `weekly_digest.md`, `metrics_definitions.md#Journal Completion Rate` | Resolved (v9.18 ST-14) | Archived |

## Deferral Age Validation (STEP 3.5)

- **Stale release tags:** 4 open items read `Provisional-Target: v9.18`, the release just shipped: `BLG-BE-214`, `BLG-GOV-421` (kept open for AC 3 by design), `BLG-GOV-429` and `BLG-QA-274`. 22 still read `v9.17`, 25 read `v9.16` and 40 read `v9.15` (91 items across four shipped releases, down from 90 across three).
- Under `ESC-CLOSE-20260923-01` the tags carry no selection weight, and `Provisional-Target` edits are outside this engine's status-and-flags scope. Retargeting stays an Outstanding Action (closure record §6). No item has a target that passed with an explicit deferral, so no 3-cycle deferral flag is raised beyond the stale-tag list.

## Items Requiring Product Owner Decision

None this run.
