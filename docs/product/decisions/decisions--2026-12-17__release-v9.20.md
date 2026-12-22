Owner: Product Owner
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.20
Cycle: 2026-12-17__release-v9.20
Last Updated: 2026-12-22 (post-ship closure `2026-12-17__release-v9.20` STEP 4 — Active → Superseded); prior — 2026-12-17 (created; Release Planning `2026-12-17__release-v9.20` STEP 3)

Superseded by: v9.20 ship — 2026-12-22
Changelog: docs/product/changelog.md#v9.20
Verification report: claude/cycles/2026-12-17__release-v9.20/verification_report.md
Cycle: 2026-12-17__release-v9.20

## Planning Decisions — v9.20

### Scope decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| Plan v9.20 without the rebalance v9.19 Carry-Forward #4 asked for | §-1.2 (v2.77, `LL-v9.19-Release-01`): no rebalance `run_manifest.md` postdates the v9.19 closure commit (`a900051f`), so the Product Owner was asked first. The answer was "Proceed without rebalance". v9.20 therefore has no §3 release section, and §1.4c step 1c seats nothing. | Product Owner (the user, in session) | 2026-12-17 |
| Use full capacity: fill to 27.95 of the 28.00-day ceiling of the confirmed ~24–28 day band | Explicit user instruction: "plan release v9.20 use full capacity". 0.05d was left, and no remaining item fits (the smallest is 0.15d). | Product Owner (direct user instruction) | 2026-12-17 |
| Seat all 15 ready P2 items | `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-245`, `BLG-BE-246`, `BLG-BE-247`, `BLG-FE-342` (P2 part), `BLG-FE-345`, `BLG-FE-350`, `BLG-FE-351`, `BLG-FE-357`, `BLG-OPS-226`, `BLG-OPS-227`, `BLG-QA-287`, `BLG-SEC-48`, `BLG-SEC-51`. §1.4c step 1 in ascending ID order. Covers every item in v9.19 Carry-Forward #1 (the 13 accepted P2s, `BLG-BE-247` and `BLG-SEC-48`). | Release Planning Engine (Product Owner role) | 2026-12-17 |
| Seat only `BLG-FE-342`'s P2 part (three forms, 1.5d) | The item's Priority is P2 for the Exit dialog, Trade Plan and Trade Entry and P3 for nine other forms (Product Owner, 2026-12-11), and its Effort says it can be split per form. The nine P3 forms stay in the item. | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |
| No §1.4c step 0 hold | The DL-089 Phase 4 plan's only open row, the access remedy, is provisional v9.20, this release. `BLG-SEC-48` is seated by step 1; step 1b adds nothing. | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |
| Seat `BLG-GOV-435` and `BLG-OPS-231` under §1.4c step 1a | Each `Source` names a v9.19 Post-Ship Closure STEP 8 deferred action (`LL-v9.19-P3-01`/`-03`, `LL-v9.19-P3-04`) and each `Provisional-Target` is v9.20. `BLG-GOV-419` and `BLG-GOV-430` also name a STEP 8 action but have nothing left to build this release; `BLG-GOV-399`'s source is a Sprint Planning check, not STEP 8. | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |
| Seat `BLG-FE-277`, `BLG-BE-215` and `BLG-SPEC-245` (P3) by override | v9.19 closure §6 row 6 asks the next Release Planning run to seat `BLG-FE-277` and `BLG-BE-215` (their spec deviations' targets have passed) or restate the specs' targets, which is outside this routine's write scope; row 4 sets `BLG-SPEC-245` a v9.20 deadline. §1.4c has no tier for closure §6 rows, so these are overrides, as `BLG-OPS-224` was at v9.19. 1.15d. | Release Planning Engine on the v9.19 closure's §6 (Product Owner to confirm) | 2026-12-17 |
| Round-robin: 16 items, 11.65d | Pass 1 `BLG-BE-183`, `BLG-QA-230`, `BLG-OPS-53`, `BLG-SPEC-206`, `BLG-GOV-200`, `BLG-FE-229`, `BLG-AI-30`; pass 2 `BLG-BE-184`, `BLG-QA-231`, `BLG-OPS-208`, `BLG-SPEC-208`, `BLG-GOV-201`, `BLG-FE-230`, `BLG-AI-31`; pass 3 `BLG-BE-185`, `BLG-QA-232`. `BLG-GOV-200` and `BLG-GOV-201` are ready for the first time (ACs added at the v9.19 closure) and are the oldest Governance items. | Release Planning Engine (PMO Lead role) | 2026-12-17 |
| Exclude 8 ungated items as not ready | `BLG-TECH-21`, `BLG-GOV-178`, `BLG-GOV-408`, `BLG-GOV-419`, `BLG-GOV-430`, `BLG-GOV-433`, `BLG-QA-229`, `BLG-OPS-207` (reasons in the scope document). | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |
| Apply the STEP 4 calibration to the whole pool before selection | +6.50d. Seated raises: `BLG-SEC-48` 1.5d → 2.5d; `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-245`, `BLG-BE-246`, `BLG-BE-247`, `BLG-OPS-226` 0.5d → 1.0d. Carried: `BLG-SPEC-208` (seated) and `BLG-BE-210`, `BLG-TECH-25`, `BLG-BE-186`, `BLG-QA-250` (unselected). `BLG-FE-350` and `BLG-OPS-227` held with their counts named. | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |
| Restate ACs | `BLG-FE-342` (three forms), `BLG-OPS-53` (half pre-met; cleared gate), `BLG-AI-41`, `BLG-AI-42`, `BLG-AI-30`, `BLG-AI-31` (§13 clause citations), `BLG-BE-247` (skip `backend/mutants/`). Each is marked *(restated)* in the slice. | Release Planning Engine (Head of Specs Team role) | 2026-12-17 |

### Sequencing decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| ST-01 → ST-02; ST-01–ST-03 → ST-06 | ST-01 and ST-02 edit `TradeHistoryTable.js`; ST-01–ST-03 and ST-06 edit `wcag22-journeys.spec.js`. | Head of Specs Team | 2026-12-17 |
| ST-09 first in EPIC-02; ST-09 → ST-10 → ST-12 | The access layer decides how CI and scheduled jobs authenticate; all three edit `credential_policy.md`. | Head of Specs Team | 2026-12-17 |
| ST-14 → ST-17; ST-18 → ST-19 | ST-14 and ST-17 both change the debrief focus-area prompt inputs and `PROMPT_VERSION`; ST-18 and ST-19 change form (6) and `_in_reported_speech()`, and one ruling can cover both. | Head of Specs Team | 2026-12-17 |
| ST-21 → ST-23; ST-25 → ST-26; ST-28 → ST-31 | ST-23 records against the corrected hosting picture; ST-25 and ST-26 edit `alerts_service.py` and `NotificationPreferences.js`; ST-31 covers the Exit modal submit ST-28 changes. | Head of Specs Team | 2026-12-17 |
| ST-13 and ST-33 in sequence (cross-EPIC) | Both edit `execution_prompt.md`. Re-read the Change Log's top row before each bump (§9.1). | Head of Specs Team | 2026-12-17 |

### Accepted risks

None. No escalation was raised this run.

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-17__release-v9.20
