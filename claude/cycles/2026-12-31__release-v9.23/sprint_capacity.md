Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2027-01-01
Cycle: 2026-12-31__release-v9.23

# Sprint Capacity — 2026-12-31__release-v9.23

## Capacity Inputs

```
Sprint duration:    single sprint, sized to the doubled ~48–56 working-day-equivalent band
Available FTE:      governed execution engine plus the owner for Human-Delegation steps (workforce_capacity.md)
Total capacity:     ~48–56 capacity units for this cycle only; 56.00 ceiling used
Skill constraints:  owner steps (ST-13, ST-65, ST-75, ST-81, ST-85); production reads through the read-only Supabase MCP server, each query shown first; rulings in 10 stories
Ceremony reserve:   0.84 days (108 stories × 0.39 × 0.02 d; ratio from velocity_metrics.md, v9.22)
For stories:        55.16
```

Source: `release_plan.md ## Capacity Check` (outcome `pass`). The usual band is ~24–28 days; it is doubled by the user's instruction "use double capacity like the previous two releases" (2026-12-31).

## Item Effort Mapping

| EPIC | Story | Source | Estimate (d) |
|------|-------|--------|-------------:|
| EPIC-01 | ST-01 | BLG-FE-385 | 0.50 |
| EPIC-01 | ST-02 | BLG-FE-386 | 0.25 |
| EPIC-01 | ST-03 | BLG-FE-387 | 0.15 |
| EPIC-01 | ST-04 | BLG-FE-388 | 0.75 |
| EPIC-01 | ST-05 | BLG-FE-380 | 1.50 |
| EPIC-01 | ST-06 | BLG-BE-241 | 0.50 |
| EPIC-01 | ST-07 | BLG-FE-333 | 0.50 |
| EPIC-01 | ST-08 | BLG-FE-389 | 0.50 |
| EPIC-01 | ST-09 | BLG-FE-290 | 0.25 |
| EPIC-01 | ST-10 | BLG-FE-292 | 0.15 |
| EPIC-01 | ST-11 | BLG-FE-293 | 0.15 |
| EPIC-01 | ST-12 | BLG-BE-216 | 0.50 |
| EPIC-01 | ST-13 | BLG-BE-240 | 1.00 |
| EPIC-01 | ST-14 | BLG-FE-329 | 1.00 |
| EPIC-01 | ST-15 | BLG-FE-330 | 0.15 |
| EPIC-01 | ST-16 | BLG-FE-334 | 0.50 |
| **EPIC-01** | | | **8.35** |
| EPIC-02 | ST-17 | BLG-FE-390 | 0.75 |
| EPIC-02 | ST-18 | BLG-FE-381 | 1.50 |
| EPIC-02 | ST-19 | BLG-FE-302 | 0.25 |
| EPIC-02 | ST-20 | BLG-FE-336 | 0.50 |
| EPIC-02 | ST-21 | BLG-FE-299 | 0.25 |
| EPIC-02 | ST-22 | BLG-FE-301 | 0.15 |
| EPIC-02 | ST-23 | BLG-FE-307 | 0.50 |
| EPIC-02 | ST-24 | BLG-FE-305 | 0.15 |
| EPIC-02 | ST-25 | BLG-FE-331 | 0.15 |
| EPIC-02 | ST-26 | BLG-FE-338 | 0.15 |
| EPIC-02 | ST-27 | BLG-FE-340 | 0.25 |
| EPIC-02 | ST-28 | BLG-FE-297 | 0.25 |
| EPIC-02 | ST-29 | BLG-FE-343 | 0.25 |
| EPIC-02 | ST-30 | BLG-BE-237 | 0.50 |
| EPIC-02 | ST-31 | BLG-UX-22 | 0.15 |
| EPIC-02 | ST-32 | BLG-BE-238 | 0.25 |
| EPIC-02 | ST-33 | BLG-FEAT-104 | 2.00 |
| **EPIC-02** | | | **8.00** |
| EPIC-03 | ST-34 | BLG-FE-324 | 0.50 |
| EPIC-03 | ST-35 | BLG-FE-332 | 0.50 |
| EPIC-03 | ST-36 | BLG-FE-341 | 0.50 |
| EPIC-03 | ST-37 | BLG-FE-344 | 0.50 |
| EPIC-03 | ST-38 | BLG-FE-346 | 0.50 |
| EPIC-03 | ST-39 | BLG-FE-348 | 0.15 |
| EPIC-03 | ST-40 | BLG-FE-306 | 0.50 |
| EPIC-03 | ST-41 | BLG-FE-337 | 0.75 |
| EPIC-03 | ST-42 | BLG-FE-354 | 0.15 |
| EPIC-03 | ST-43 | BLG-BE-224 | 0.75 |
| EPIC-03 | ST-44 | BLG-BE-225 | 0.15 |
| EPIC-03 | ST-45 | BLG-SPEC-253 | 0.15 |
| EPIC-03 | ST-46 | BLG-FE-326 | 0.50 |
| EPIC-03 | ST-47 | BLG-FE-327 | 0.15 |
| EPIC-03 | ST-48 | BLG-BE-222 | 0.15 |
| **EPIC-03** | | | **5.90** |
| EPIC-04 | ST-49 | BLG-BE-217 | 0.50 |
| EPIC-04 | ST-50 | BLG-BE-218 | 0.50 |
| EPIC-04 | ST-51 | BLG-BE-220 | 0.25 |
| EPIC-04 | ST-52 | BLG-BE-219 | 0.50 |
| EPIC-04 | ST-53 | BLG-BE-227 | 0.25 |
| EPIC-04 | ST-54 | BLG-QA-275 | 1.50 |
| EPIC-04 | ST-55 | BLG-BE-262 | 0.50 |
| EPIC-04 | ST-56 | BLG-BE-248 | 1.00 |
| EPIC-04 | ST-57 | BLG-BE-230 | 0.15 |
| EPIC-04 | ST-58 | BLG-BE-232 | 0.15 |
| EPIC-04 | ST-59 | BLG-BE-214 | 0.50 |
| EPIC-04 | ST-60 | BLG-BE-242 | 0.25 |
| EPIC-04 | ST-61 | BLG-BE-239 | 0.15 |
| EPIC-04 | ST-62 | BLG-BE-244 | 0.50 |
| EPIC-04 | ST-63 | BLG-BE-233 | 0.50 |
| EPIC-04 | ST-64 | BLG-SPEC-250 | 0.25 |
| EPIC-04 | ST-65 | BLG-BE-259 | 1.50 |
| EPIC-04 | ST-66 | BLG-BE-221 | 0.50 |
| EPIC-04 | ST-67 | BLG-BE-249 | 0.50 |
| EPIC-04 | ST-68 | BLG-BE-253 | 0.15 |
| EPIC-04 | ST-69 | BLG-BE-254 | 0.15 |
| EPIC-04 | ST-70 | BLG-BE-260 | 0.15 |
| **EPIC-04** | | | **10.40** |
| EPIC-05 | ST-71 | BLG-AI-57 | 1.00 |
| EPIC-05 | ST-72 | BLG-AI-55 | 0.50 |
| EPIC-05 | ST-73 | BLG-AI-53 | 0.75 |
| EPIC-05 | ST-74 | BLG-AI-56 | 0.50 |
| EPIC-05 | ST-75 | BLG-SEC-56 | 0.50 |
| EPIC-05 | ST-76 | BLG-OPS-251 | 0.15 |
| EPIC-05 | ST-77 | BLG-OPS-255 | 1.00 |
| EPIC-05 | ST-78 | BLG-OPS-254 | 0.15 |
| **EPIC-05** | | | **4.55** |
| EPIC-06 | ST-79 | BLG-QA-283 | 0.50 |
| EPIC-06 | ST-80 | BLG-QA-303 | 0.15 |
| EPIC-06 | ST-81 | BLG-QA-302 | 1.00 |
| EPIC-06 | ST-82 | BLG-QA-284 | 0.50 |
| EPIC-06 | ST-83 | BLG-QA-304 | 0.15 |
| EPIC-06 | ST-84 | BLG-QA-298 | 0.50 |
| EPIC-06 | ST-85 | BLG-QA-305 | 0.15 |
| EPIC-06 | ST-86 | BLG-QA-280 | 0.15 |
| EPIC-06 | ST-87 | BLG-QA-278 | 0.50 |
| EPIC-06 | ST-88 | BLG-QA-282 | 0.15 |
| EPIC-06 | ST-89 | BLG-QA-277 | 0.50 |
| EPIC-06 | ST-90 | BLG-QA-292 | 0.15 |
| EPIC-06 | ST-91 | BLG-QA-286 | 0.15 |
| EPIC-06 | ST-92 | BLG-QA-299 | 0.15 |
| EPIC-06 | ST-93 | BLG-QA-288 | 0.50 |
| EPIC-06 | ST-94 | BLG-QA-295 | 1.00 |
| EPIC-06 | ST-95 | BLG-QA-297 | 2.50 |
| EPIC-06 | ST-96 | BLG-QA-296 | 0.25 |
| EPIC-06 | ST-97 | BLG-QA-301 | 1.50 |
| **EPIC-06** | | | **10.45** |
| EPIC-07 | ST-98 | BLG-GOV-454 | 0.50 |
| EPIC-07 | ST-99 | BLG-GOV-443 | 0.25 |
| EPIC-07 | ST-100 | BLG-GOV-442 | 0.25 |
| EPIC-07 | ST-101 | BLG-GOV-441 | 0.25 |
| EPIC-07 | ST-102 | BLG-OPS-252 | 1.50 |
| EPIC-07 | ST-103 | BLG-GOV-453 | 0.15 |
| EPIC-07 | ST-104 | BLG-GOV-448 | 0.50 |
| EPIC-07 | ST-105 | BLG-SPEC-252 | 1.50 |
| EPIC-07 | ST-106 | BLG-SPEC-248 | 2.50 |
| EPIC-07 | ST-107 | BLG-SPEC-254 | 0.15 |
| EPIC-07 | ST-108 | BLG-SPEC-255 | 0.15 |
| **EPIC-07** | | | **7.70** |
| **Total** | **108** | | **55.35** |

Every story has an estimate.

## Estimates Changed Since the Release Plan

The design gate asked for this re-check. The release plan total was 55.10d.

| Story | Release plan (d) | Now (d) | Reason |
|-------|-----------------:|--------:|--------|
| ST-02 | 0.15 | 0.25 | card renamed, second count and quiet-day fixtures |
| ST-04 | 0.50 | 0.75 | percentage fields, and stored zeros no longer replaced on two forms |
| ST-05 | 1.00 | 1.50 | P&L with no open positions, two new API fields, helper shared with the Telegram summary |
| ST-09 | 0.50 | 0.25 | one of three gaps already met |
| ST-14 | 0.50 | 1.00 | split data added to two more endpoints, three surfaces |
| ST-17 | 0.50 | 0.75 | more readers: print report, validation check, Time Underwater |
| ST-19 | 0.50 | 0.25 | part covered by v9.22 |
| ST-21 | 0.50 | 0.25 | decided at the gate: fixed window, no API change |
| ST-27 | 0.50 | 0.25 | one export, not two |
| ST-28 | 0.50 | 0.25 | "§5" already removed |
| ST-29 | 0.50 | 0.25 | ruled at the gate; build remains |
| ST-32 | 0.50 | 0.25 | decided at the gate; build remains |
| ST-33 | 1.50 | 2.00 | full record list and safe text cells; top of the item's own 1–2 day range |
| ST-34 | 0.75 | 0.50 | extends an existing boundary |
| ST-41 | 0.50 | 0.75 | one guard for links, sidebar, palette, shortcuts and closing the tab |
| ST-43 | 0.50 | 0.75 | the reason must be stored when the row is created |
| ST-47 | 0.50 | 0.15 | decided at the gate: relabel only |

## Total Effort vs Capacity

- Story effort: **55.35d** (108 stories, 7 EPICs). Available for stories: 55.16d.
- **Over by 0.19d.** With the reserve, 56.19 / 56.00 = **100.3%**.
- Product Owner decision: over-allocation accepted, all 108 stories stay, 2027-01-01. Rationale: the excess is about an hour and a half, smaller than the error in the estimates, and deferring stories would cost more in records than it saves.
- **Buffer floor (STEP 1.5, advisory):** exceeded: 55.35 / 55.16 = 100.3%, against 95%. Acknowledgement: proceed, 2027-01-01

## Conditional (Deferred)

None.
