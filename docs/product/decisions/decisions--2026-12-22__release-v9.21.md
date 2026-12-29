Owner: Product Owner
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.21
Cycle: 2026-12-22__release-v9.21
Last Updated: 2026-12-29 (post-ship closure `2026-12-22__release-v9.21` STEP 4 — Active → Superseded); prior — 2026-12-22 (created; Release Planning `2026-12-22__release-v9.21` STEP 3)

Superseded by: v9.21 ship — 2026-12-29
Changelog: docs/product/changelog.md#v9.21
Verification report: claude/cycles/2026-12-22__release-v9.21/verification_report.md
Cycle: 2026-12-22__release-v9.21

## Planning Decisions — v9.21

### Scope decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| Double the capacity band for this cycle: fill to 55.95 of a 56.00-day ceiling (~48–56 days) | Explicit user instruction: "plan release v9.21, double the capacity to help clear backlog". The usual band (`workforce_capacity.md`, ~24–28 days) is not changed. The doubling is this cycle's capacity assumption only. 0.05d is left, and the smallest remaining item is 0.15d. | Product Owner (direct user instruction) | 2026-12-22 |
| Seat the P1 and every ready P2 item (19 items, 23.80d calibrated) | §1.4c step 1, ascending ID order. Covers v9.20 Carry-Forward #1 (all seven accepted P1/P2s except `BLG-OPS-235`, which is already met) and the 10 seatable committed rows of the v9.21 §3 section. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Seat `BLG-SEC-48`, `BLG-BE-247` and `BLG-AI-41` for their remainders only (0.5d, 0.15d, 0.15d) | v9.20 closure §6 rows 1–3 give each remainder and its estimate. The built parts merged at v9.20. The ACs are restated in the slice. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Do not seat `BLG-OPS-235`, though the §3 section commits it | Both ACs were met at v9.20 ST-21 (commit `ce663565`, on `main`; the dispatched production run 51035584696 passed). Its ✅ COMPLETE note predates the closure's Carry-Forward #1, which still lists it as open. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Seat `BLG-QA-289` (step 1a) and `BLG-GOV-429` (step 1c) | `BLG-QA-289`'s `Source` names a v9.20 STEP 8 deferred action, and its target is v9.21. `BLG-GOV-429` is the P3 row of the v9.21 §3 section. This seat also meets `BLG-GOV-433` AC 2. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Seat `BLG-OPS-232` with `BLG-QA-229` by override (1.15d) | v9.20 closure Carry-Forward #3: seat `BLG-QA-229` only once a staging position is stamped, or pair it with `BLG-OPS-232`. Pairing is the only way this routine can apply that row. Listed for the Product Owner to confirm. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Seat `BLG-AI-47` by override (0.5d), first in EPIC-04 | The round-robin seats nine §13.2 check patches (`BLG-AI-32`–`40`, `45`). `BLG-AI-47` rules which of them the `BLG-AI-43` rebuild subsumes. Ruling first avoids building patches that the rebuild replaces. A story ruled subsumed returns to the backlog as a `BLG-AI-43` acceptance test. Listed for the Product Owner to confirm. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Split `BLG-QA-291` into three stories (1.5d, 1.5d, 1.0d) | The item's Effort note allows a split, mock drift first. Each story carries the item's own Scope and AC lines. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Round-robin: 64 items, 29.35d over 10 passes | Category-balanced, oldest-first selection over P3/P4 (`run_manifest.md` lists each pass). | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Exclude 8 ungated items as not ready (5.70d raw) | `BLG-TECH-21` (standing override), `BLG-GOV-178`, `BLG-GOV-200`, `BLG-GOV-438` (both complete), `BLG-GOV-419`, `BLG-GOV-433`, `BLG-OPS-207`, `BLG-OPS-235` (already met). Each was re-read this run (LL-v9.20-Release-01). Reasons are in the scope document. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Apply the STEP 4 calibration to the whole pool before selection | 14 one-tier raises (+7.40d), 9 of them seated (+5.00d). 0.5d → 1.0d: `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-239`, `BLG-OPS-240`, `BLG-SPEC-249`, `BLG-QA-289`, `BLG-OPS-232`. Also `BLG-OPS-238` 1.5d → 2.5d and `BLG-QA-294` 0.75d → 1.25d. Carried raises: `BLG-BE-186`, `BLG-TECH-25`. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |
| Restate ACs | `BLG-SEC-48`, `BLG-BE-247` and `BLG-AI-41` (remainders), each marked *(restated)* in the slice. | Release Planning Engine (Head of Specs Team role) | 2026-12-22 |

### Sequencing decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| ST-01 → ST-02; ST-05 → ST-04 | ST-01 and ST-02 both edit the Positions table and `GET /positions`. ST-05 decides the Stop Freshness threshold that ST-04's panel shows. | Head of Specs Team | 2026-12-22 |
| ST-12 first in EPIC-02; ST-16 → ST-17 | `BLG-OPS-238` is the P1. ST-17's staging check needs ST-16's stamped staging positions. | Head of Specs Team | 2026-12-22 |
| ST-27 before ST-26's switch-on deploy; ST-28 after the first backend deploy | ST-27 checks the Worker secret on deploy. ST-28's RLS re-reads follow a merged backend deploy. | Head of Specs Team | 2026-12-22 |
| ST-31 first in EPIC-04; ST-32 → ST-33; ST-36/ST-38 → ST-39 → ST-41/ST-42 | ST-31's ruling decides which check stories proceed. ST-33 re-tests after ST-32 deploys. The form rulings set the shared sentence set. | Head of Specs Team | 2026-12-22 |
| ST-57 → ST-58 | ST-58 keeps the inventory that ST-57 regenerates in step. | Head of Specs Team | 2026-12-22 |
| EPIC-08: content patches (ST-77–ST-82, ST-88, ST-89) before the prompt splits (ST-83–ST-86); ST-83 → ST-84, ST-85 | The splits restructure `execution_prompt.md`, `shared_standards.md`, `post_ship_closure.md` and `release_planning_prompt.md`, which the content patches also edit. Patching first keeps each patch reviewable, and the split then moves settled text. Re-read each Change Log's top row before each version bump (§9.1). | Head of Specs Team | 2026-12-22 |
| ST-24 and ST-69 in sequence (cross-EPIC) | Both edit the credential inventory. | Head of Specs Team | 2026-12-22 |

### Accepted risks

None. No escalation was raised this run.

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-22__release-v9.21
