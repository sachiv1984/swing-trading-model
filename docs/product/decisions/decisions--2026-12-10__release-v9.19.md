Owner: Product Owner
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.19
Cycle: 2026-12-10__release-v9.19
Last Updated: 2026-12-17 (post-ship closure `2026-12-10__release-v9.19` STEP 4 — Active → Superseded); prior — 2026-12-10 (created; Release Planning `2026-12-10__release-v9.19` STEP 3)

Superseded by: v9.19 ship — 2026-12-17
Changelog: docs/product/changelog.md#v9.19
Verification report: claude/cycles/2026-12-10__release-v9.19/verification_report.md
Cycle: 2026-12-10__release-v9.19

## Planning Decisions — v9.19

### Scope decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| Use full capacity: fill to 27.95 of the 28.00-day ceiling of the confirmed ~24–28 day band | Explicit user instruction: "plan release v9.19 use full capacity". 0.05d was left, and no remaining item fits (the smallest is 0.15d). | Product Owner (direct user instruction) | 2026-12-10 |
| Clear three date-lapsed gates in place (§1.3a, disposition (a)) | `BLG-BE-24` and `BLG-OPS-41` (`red_flag_events` 6+ months old: created by commit `59a28c4b` on 2026-05-22, in production by v4.0, shipped 2026-05-25) and `BLG-OPS-53` (`claude_audit_log` 6+ months old: commit `1381d82d`, v4.2, shipped 2026-05-29). Only the gate field changed, each with one dated note. Provisional-Target was `Unscheduled` (not gate-worded), so it was left. Closes v9.18 closure §6 row 7. | Release Planning Engine (Head of Specs Team role), within the `ESC-CLOSE-20261007-01` bounds | 2026-12-10 |
| Seat all 13 ready P2 items | `BLG-AI-35`, `BLG-BE-24`, `BLG-BE-226`, `BLG-BE-228`, `BLG-BE-231`, `BLG-FE-328`, `BLG-FE-339`, `BLG-GOV-430`, `BLG-GOV-431`, `BLG-OPS-41`, `BLG-OPS-223`, `BLG-QA-281`, `BLG-SEC-49`. §1.4c step 1 in ascending ID order. Covers every v9.19 and TBD item in v9.18 Carry-Forward #1. | Release Planning Engine (Product Owner role) | 2026-12-10 |
| Hold `BLG-SEC-48` (P2) | §1.4c step 0: the Phase 4 programme plan's access-remedy row places it at v9.20 (Carry-Forward #1 also names v9.20). | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |
| Seat `BLG-GOV-432`, `BLG-GOV-433`, `BLG-QA-279` under §1.4c step 1a | Each `Source` names a v9.18 Post-Ship Closure STEP 8 deferred action (`LL-v9.18-P3-01`, `LL-v9.18-Release-03`, `LL-v9.18-P3-03`) and each `Provisional-Target` is v9.19. `BLG-GOV-430` (`LL-v9.18-P3-02`) also qualifies and is seated by step 1. | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |
| Seat all 20 Phase 4 stage 3–4 P3 items under §1.4c step 1b | Stages 3 (Clarity) and 4 (Speed and polish) have provisional release v9.19 (DL-089). 16.25d. | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |
| Seat `BLG-OPS-224` (P3) by override | v9.18 closure Carry-Forward #1 names it for v9.19 ("production table check") alongside the P2 items. §1.4c has no tier for it, so it is recorded as an override, listed for the Product Owner to confirm. 0.15d. | Release Planning Engine on the v9.18 closure's Carry-Forward (Product Owner to confirm) | 2026-12-10 |
| Round-robin: 5 items, 1.45d | One pass: `BLG-TECH-24`, `BLG-QA-229`, `BLG-OPS-201`, `BLG-SPEC-205`, `BLG-GOV-389`. `BLG-OPS-53` (1.0d, the oldest Ops item) did not fit; Frontend and AI turns found nothing ≤ 0.05d. | Release Planning Engine (PMO Lead role) | 2026-12-10 |
| Exclude 9 ungated items as not ready | `BLG-FEAT-73`, `BLG-FEAT-76`, `BLG-TECH-21`, `BLG-GOV-178`, `BLG-GOV-200`, `BLG-GOV-201`, `BLG-GOV-408`, `BLG-GOV-419`, `BLG-GOV-421` (see the scope document). | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |
| Apply the STEP 4 calibration to the whole pool before selection | +5.00d. Seated raises, 0.5d → 1.0d: `BLG-BE-228`, `BLG-AI-35`, `BLG-FE-328`, `BLG-OPS-223`, `BLG-QA-281`. Carried on unselected items: `BLG-BE-210` and four older raises. `BLG-UX-14` and `BLG-FE-321` held with their sweep counts named. | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |
| Restate ACs | `BLG-BE-24` and `BLG-OPS-41` (cleared gate), `BLG-OPS-224` (record in this cycle's QA evidence, not the sealed v9.18 cycle), `BLG-AI-35`, `BLG-GOV-431` and `BLG-BE-231` (§13 clause citations). Each is marked *(restated)* in the slice. | Release Planning Engine (Head of Specs Team role) | 2026-12-10 |

### Sequencing decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| ST-01 first in EPIC-01; ST-02 and ST-03 after it | The product name and the help view are what the sidebar link and the data note point at. | Head of Specs Team | 2026-12-10 |
| ST-04 → ST-05 | Both rewrite user-visible copy and the tests asserting it. | Head of Specs Team | 2026-12-10 |
| ST-08 and ST-09 → ST-11 → ST-34; ST-12 last in EPIC-01 | The WCAG 2.2 scan (ST-11) should run after focus/motion and button fixes; ST-34 edits the same scan helper; the manual pass tests the finished pages. | Head of Specs Team | 2026-12-10 |
| ST-08 → ST-15 (cross-EPIC) | `BLG-FE-317` reuses `BLG-FE-314`'s reduced-motion handling. | Head of Specs Team | 2026-12-10 |
| ST-13 early in EPIC-02 | Route-level lazy loading changes navigation timing for the whole Playwright suite. | Head of Specs Team | 2026-12-10 |
| ST-21 → ST-22 → ST-23 → ST-25 | The duplicate row affects debrief inputs; the R basis ruling sets the figures the focus prompt receives; the governance worked example uses the MU case. | Head of Specs Team | 2026-12-10 |
| ST-38 → ST-39 | Both edit `execution_prompt.md`; commit in sequence, re-reading the Change Log's top row before bumping. | Head of Specs Team | 2026-12-10 |

### Accepted risks

None. No escalation was raised this run.

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-10__release-v9.19
