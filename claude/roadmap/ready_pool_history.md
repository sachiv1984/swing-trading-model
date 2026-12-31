**Owner:** PMO Lead
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2026-12-31 (Release Planning `2026-12-31__release-v9.23` §1.4c — v9.23 row appended); prior — 2026-12-29 (Release Planning `2026-12-29__release-v9.22` §1.4c — v9.22 row appended); prior — 2026-12-22 (Release Planning `2026-12-22__release-v9.21` §1.4c — v9.21 row appended); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Ready-Pool History

This file holds one row per release for the ready (ungated) backlog pool at Release Planning. Release Planning §1.4c appends the row when it records its selection (`release_planning_prompt.md`). `roadmap_prompt.md` STEP 7.3 reads this file for the gap trend and the runway reading. It does not re-read release run manifests unless a row is missing. `docs/specs/metrics_definitions.md` Appendix F ("Ready-Pool Runway Forecast") defines the runway metric, and this file is its data source from v9.8 onward.

## Column definitions

- **Pool / Selected / Leftover:** items and estimated days, as recorded on the release `run_manifest.md` Scope Construction `**Result:**` line. Leftover days are the recorded figure. Where the manifest states a calibrated figure, that figure is used here, so leftover can differ slightly from pool minus selected.
- **Ceiling:** the upper bound of the confirmed capacity band, in days.
- **Gap:** pool days minus ceiling (STEP 7.3 step 2).
- **Δ leftover:** leftover days minus the prior release's leftover days.
- **Rolling Δ:** the mean of up to the last 3 Δ leftover values (Appendix F).
- **Runway:** leftover days ÷ |Rolling Δ| when Rolling Δ < 0; otherwise "N/A — pool growing".
- **P3-parked (from the first release after v9.21; ST-79, BLG-GOV-439):** ready P3 items outside the capped P3-next tier, as `P3-parked: <items> / <days>` at the start of the Source cell. They are not in Pool, Leftover or Gap. Rows up to v9.21 count every ready P3 in the pool.
- **Series break at the split:** the first row that uses the split has a smaller pool by definition, so write `N/A — P3 split` for its Δ leftover, Rolling Δ and Runway. The next row restarts the rolling mean from its own Δ leftover. Do not compare pool, leftover or gap across the break.

## History

| Release | Release cycle | Pool (items / days) | Selected (items / days) | Leftover (items / days) | Ceiling | Gap | Δ leftover | Rolling Δ | Runway | Source |
|---------|---------------|---------------------|-------------------------|-------------------------|---------|-----|------------|-----------|--------|--------|
| v9.3 | `2026-09-09__release-v9.3` | 61 / ~41.0 | 27 / 27.50 | 34 / 13.10 | 28 | 13.00 | — | N/A | N/A — insufficient trend data | Appendix F backfill; `roadmap_prompt_appendix.md` §STEP 7.3 (no `**Result:**` line in this manifest) |
| v9.4 | `2026-09-14__release-v9.4` | 74 / ~65.05 | 28 / 27.55 | 46 / 37.50 | 28 | 37.05 | +24.40 | +24.40 | N/A — pool growing | run_manifest.md "Ready pool" line; Appendix F |
| v9.5 | `2026-09-15__release-v9.5` | 62 / 44.79 | 43 / 27.99 | 19 / 16.80 | 28 | 16.79 | −20.70 | +1.85 | N/A — pool growing | run_manifest.md `**Result:**` (Appendix F shows ~43.79 pool days; 27.99 + 16.80 = 44.79) |
| v9.6 | `2026-09-21__release-v9.6` | 76 / 61.75 | 32 / 28.00 | 44 / 33.75 | 28 | 33.75 | +16.95 | +6.88 | N/A — pool growing | run_manifest.md `**Result:**` |
| v9.7 | `2026-09-23__release-v9.7` | 68 / 61.35 | 29 / 28.00 | 39 / 21.35 | 28 | 33.35 | −12.40 | −5.38 | ≈4.0 cycles | run_manifest.md `**Result:**` |
| v9.8 | `2026-09-28__release-v9.8` | 65 / 46.7 | 39 / 28.00 | 26 / 18.7 | 28 | 18.70 | −2.65 | +0.63 | N/A — pool growing | run_manifest.md `**Result:**` |
| v9.9 | `2026-09-30__release-v9.9` | 53 / 36.20 | 35 / 27.85 | 18 / 8.35 | 28 | 8.20 | −10.35 | −8.47 | ≈1.0 cycle | run_manifest.md `**Result:**` |
| v9.10 | `2026-10-06__release-v9.10` | 82 / 61.80 | 21 / 27.90 | 61 / ~34.25 | 28 | 33.80 | +25.90 | +4.30 | N/A — pool growing | run_manifest.md `**Result:**` (selected days include +0.35d calibration) |
| v9.11 | `2026-10-08__release-v9.11` | 97 / 61.67 | 43 / 27.975 | 54 / ~34.55 | 28 | 33.67 | +0.30 | +5.28 | N/A — pool growing | run_manifest.md `**Result:**` (raw days) |
| v9.12 | `2026-10-12__release-v9.12` | 101 / 54.70 | 48 / 27.95 | 53 / 26.75 | 28 | 26.70 | −7.80 | +6.13 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated) |
| v9.13 | `2026-10-16__release-v9.13` | 124 / 64.65 | 40 / 28.00 | 84 / 36.65 | 28 | 36.65 | +9.90 | +0.80 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; first run with the gating-item-shipped check, which added 5 items / 5.50d) |
| v9.14 | `2026-10-29__release-v9.14` | 156 / 81.55 | 54 / 28.00 | 102 / 53.55 | 28 | 53.55 | +16.90 | +6.33 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; first run counting the 17 explicitly-ungated items, 18.50d; selected includes a 3-item / 0.90d Product Owner override) |
| v9.15 | `2026-11-03__release-v9.15` | 148 / 75.55 | 45 / 28.00 | 103 / 47.55 | 28 | 47.55 | −6.00 | +6.93 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; excludes the 10 Site Structure & Usability Phase 2/3 items, 20.00d, held to v9.16/v9.17 by Product Owner override, and 7 items whose dependency is unshipped) |
| v9.16 | `2026-11-06__release-v9.16` | 159 / 84.70 | 30 / 27.95 | 129 / 56.75 | 28 | 56.70 | +9.20 | +6.70 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; first run of §1.4c step 0, which holds the 8 Phase 3 programme items, 20.50d, outside the pool; selected includes a 3-item / 3.50d Product Owner override seating the rest of Phase 2) |
| v9.17 | `2026-11-11__release-v9.17` | 180 / 90.75 | 20 / 27.95 | 160 / 62.80 | 28 | 62.75 | +6.05 | +3.08 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; first run of §1.4c step 1b, which seats the 7 Phase 3 P3 items and `BLG-BE-205`, 19.50d; no Product Owner override; excludes 8 ungated items not ready, 9.80d) |
| v9.18 | `2026-11-18__release-v9.18` | 233 / 110.35 | 40 / 27.95 | 193 / 82.40 | 28 | 82.35 | +19.60 | +11.62 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; §1.4c step 0 holds the 20 Phase 4 stage 3–4 items, 16.25d, outside the pool; selected includes a 1-item / 0.15d Product Owner override; excludes 9 ungated items not ready, 9.95d; 102 items, 65.35d, filed since 2026-11-11, 15 of them by the 2026-11-18 idea intake) |
| v9.19 | `2026-12-10__release-v9.19` | 271 / 125.30 | 42 / 27.95 | 229 / 97.35 | 28 | 97.30 | +14.95 | +13.53 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; §1.4c step 0 holds `BLG-SEC-48`, 1.50d; step 1b seats all 20 Phase 4 stage 3–4 items, 16.25d, released from v9.18's hold; selected includes a 1-item / 0.15d override from v9.18 Carry-Forward #1; excludes 9 ungated items not ready, 10.30d; 68 items, 32.70d, filed since 2026-11-18; 3 gates cleared this run, 3.00d) |
| v9.20 | `2026-12-17__release-v9.20` | 273 / 129.05 | 36 / 27.95 | 237 / 101.10 | 28 | 101.05 | +3.75 | +12.77 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; no §1.4c step 0 hold; P2 tier seats 15 items incl. `BLG-SEC-48` and `BLG-FE-342`'s 3-form P2 part, 1.5d of 3.5d, whose 2.0d P3 remainder stays in the leftover; selected includes a 3-item / 1.15d override from v9.19 closure §6 rows 4 and 6; excludes 8 ungated items not ready, 3.90d; `BLG-GOV-200`/`201` ready for the first time, 2.50d; 43 items, 23.65d, filed since 2026-12-10, net of v9.19's 41 shipped items) |
| v9.21 | `2026-12-22__release-v9.21` | 290 / 142.35 | 88 / 55.95 | 202 / 86.40 | 56 | 86.35 | −14.70 | +1.33 | N/A — pool growing | run_manifest.md `**Result:**` (calibrated; ceiling doubled to 56d for this cycle only, by user instruction "double the capacity to help clear backlog"; no §1.4c step 0 hold; P1/P2 tier seats 19 items, three for their remainders only (`BLG-SEC-48` 0.5d, `BLG-BE-247` and `BLG-AI-41` 0.15d each); selected includes a 3-item / 1.65d override (`BLG-OPS-232` with `BLG-QA-229`, `BLG-AI-47`); excludes 8 ungated items not ready, 5.70d raw, incl. `BLG-OPS-235`, already met; 53 items, 36.90d, filed since 2026-12-17, net of v9.20's 36 shipped items; leftover 83.00 raw) |
| v9.22 | `2026-12-29__release-v9.22` | 144 / 68.25 | 120 / 55.90 | 24 / 12.35 | 56 | 12.25 | N/A — P3 split | N/A — P3 split | N/A — P3 split | P3-parked: 75 / 38.10 (plus 16 P4 items, 2.75d, also outside the pool); run_manifest.md `**Result:**` (calibrated; first row under the P3 split, `BLG-GOV-439`: the pool counts P1, P2 and P3-next only, so it does not compare with earlier rows; ceiling 56d for this cycle only, by user instruction "use double capacity as v9.21"; steps 1a and 1d seat 3 items / 1.15d from outside P3-next; excludes 24 ungated items not ready, 11.40d raw, four of them already met; no rebalance before this plan, Product Owner decision; leftover 11.35 raw) |
| v9.23 | `2026-12-31__release-v9.23` | 111 / 59.60 | 108 / 55.10 | 3 / 4.50 | 56 | 3.60 | −7.85 | −7.85 | 0.57 releases | P3-parked: 22 / 12.95 (plus 16 P4 items, 2.75d, also outside the pool); run_manifest.md `**Result:**` (calibrated; the rolling mean restarts from this Δ after the P3 split; ceiling 56d for this cycle only, by user instruction "double capacity like the previous two releases", and 0.84d of it is a ceremony reserve; step 1d seats 2 items / 1.15d from outside P3-next; excludes 23 ungated items not ready, 11.60d raw, two of them already met; no rebalance before this plan, Product Owner decision) |

**Backfill note:** the v9.8–v9.12 Δ, Rolling Δ and Runway values were computed when this file was created, from the recorded figures only, using the Appendix F method with no look-ahead. The v9.3–v9.7 values match Appendix F's backfill table.
