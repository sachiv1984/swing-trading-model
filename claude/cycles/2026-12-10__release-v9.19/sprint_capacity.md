**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-10
**Cycle:** 2026-12-10__release-v9.19

# Sprint Capacity — 2026-12-10__release-v9.19

## Capacity Inputs

```
Sprint duration:    One sprint covering the full release scope (Product Owner, 2026-12-10). Cadence ~1-2 calendar days between sprint starts (workforce_capacity.md, Effective 2026-07-17 baseline).
Available FTE:      1 (solo developer, agent-delegated execution)
Total capacity:     ~24-28 working-day-equivalent units (workforce_capacity.md); 28.00 ceiling
Skill constraints:  In-story sign-offs before build: Metrics Definitions & Analytics Owner (ST-18 §Price and Currency Effect definition; ST-22 R-achieved basis ruling), Head of UX & Design (ST-06 dated approval of the error-message standard). Live-environment Human-Delegation: user go-ahead for the ST-21 production data fix; production reads for ST-21 (cause), ST-23 (failing numbers, regeneration) and ST-31 (November 2026 cost data); human manual accessibility pass for ST-12 (keyboard, screen reader, reflow); user permission for staging reads (ST-24, ST-35). ST-30's production read was already done by the user on 2026-12-10 (evidence to record). All design decisions were taken at the design gate (product name, § rule, chat name, ST-19 decide-only).
```

## Item Effort Mapping

Source: `release_plan.md ## Capacity Check` and the slice's per-story **Planning estimate** (`workforce_capacity.md` precedence rule: an explicit day figure wins). Every figure reconciles to the release plan's 27.95d. No `[ESTIMATE REQUIRED]` placeholders.

| EPIC | Stories | Slice days | Planning adjustment | Sprint days |
|------|---------|-----------|---------------------|-------------|
| EPIC-01 — Phase 4 Stage 3: Clarity | 12 | 9.80 | — | 9.80 |
| EPIC-02 — Phase 4 Stage 4: Speed and Polish | 8 | 6.45 | — (ST-19 held at 1.0d, Product Owner) | 6.45 |
| EPIC-03 — AI Output and Trade Data Correctness | 5 | 4.00 | — | 4.00 |
| EPIC-04 — Data Retention, Discoverability and Production Operations | 6 | 3.45 | — | 3.45 |
| EPIC-05 — Position, Test Reliability and Metric Fixes | 6 | 3.15 | — | 3.15 |
| EPIC-06 — Governance Process Fixes | 5 | 1.10 | — | 1.10 |
| **Total** | **42** | **27.95** | **—** | **27.95** |

Per-story figures: ST-01 1.50, ST-02 0.15, ST-03 0.50, ST-04 1.50, ST-05 0.50, ST-06 0.50, ST-07 0.15, ST-08 0.50, ST-09 1.50, ST-10 0.75, ST-11 0.75, ST-12 1.50; ST-13 1.50, ST-14 0.75, ST-15 0.15, ST-16 0.15, ST-17 0.15, ST-18 1.50, ST-19 1.00, ST-20 1.25; ST-21 1.00, ST-22 0.50, ST-23 1.00, ST-24 1.00, ST-25 0.50; ST-26 0.15, ST-27 1.00, ST-28 1.00, ST-29 1.00, ST-30 0.15, ST-31 0.15; ST-32 0.50, ST-33 0.50, ST-34 1.00, ST-35 0.15, ST-36 0.50, ST-37 0.50; ST-38 0.15, ST-39 0.50, ST-40 0.15, ST-41 0.15, ST-42 0.15.

Firm scope: 27.95d (42 stories). Conditional: none.

### Estimate checks at planning

- **ST-19, held at 1.00d (Product Owner, 2026-12-10).** The design gate addendum records that AC 2 does not apply (decided, not built) and that AC 1 is met by `positions.md` v2.32 §Stop Direction; it allowed the estimate to be lowered. Sprint Planning proposed 0.15d; the Product Owner chose to keep 1.00d. The build is filed as `BLG-BE-240` (v9.20). The unused part is in-sprint slack, not new scope.
- **ST-30, held at 0.15d.** The production read was done by the user on 2026-12-10, after the release plan sealed (`loop_events` was absent and the user ran the DS-43 Up Migration; `position_split_adjustments` matched DS-42). The story records this in `qa_evidence_EPIC-04.md` and banners `BLG-OPS-224`.
- **ST-18, held at 1.50d.** The design gate addendum adds `price_effect_gbp`/`fx_effect_gbp` to `GET /trades` and five `summary.us_*` fields to `GET /analytics/metrics`, and the legacy `portfolio_setup.py` check. This is within the story's scope for a definition, a build and its contracts; flagged as a slippage watch item (RISK-06).
- **ST-32, held at 0.50d.** The addendum names four writer paths; the notification is written once inside `detect_position_splits()`, so the paths need no separate change. The new `/Positions?split=` deep link and the CHECK constraint migration are at the top of the estimate; slippage watch item.
- **ST-03, held at 0.50d.** The addendum extends the data line to two more AI surfaces through `AiDataNote`; small.

## Capacity Buffer Floor (§1.5)

27.95 ÷ 28.00 = **0.998**, above the 0.95 advisory floor. The Product Owner chose to proceed at 99.8% in a single sprint, keeping ST-19 at 1.00d, 2026-12-10. Not an over-allocation: scope is within the confirmed band. Capacity check outcome `pass`, so no WARN acknowledgement or Phasing Recommendation applies.

## Conditional (Deferred)

None. No story is conditional (§1.4b) or `deferred_at_planning`, and no story has a date gate inside the sprint window.
