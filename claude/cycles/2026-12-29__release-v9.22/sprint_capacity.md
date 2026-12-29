Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29
Cycle: 2026-12-29__release-v9.22

# Sprint Capacity — 2026-12-29__release-v9.22

## Capacity Inputs

```
Sprint duration:    single sprint (Product Owner choice, 2026-12-29), sized to the doubled ~48–56 working-day-equivalent band
Available FTE:      governed execution engine plus the owner for Human-Delegation steps (workforce_capacity.md)
Total capacity:     ~48–56 capacity units for this cycle only; 56.00 ceiling used for utilisation
Skill constraints:  owner steps (ST-55 migration, ST-57 billing page, ST-58 and ST-61 required checks, ST-74 Render dashboard); production reads through the read-only Supabase MCP server, each query shown first; staging checks (ST-90, ST-91); rulings in 15 stories
```

Source: `release_plan.md ## Capacity Check` (outcome `pass`; the optional two-sprint phasing was declined by the Product Owner, 2026-12-29). The usual band is ~24–28 days. It is doubled by the user's instruction "use double capacity as v9.21".

## Item Effort Mapping

| EPIC | Story | Source | Estimate (d) |
|------|-------|--------|-------------:|
| EPIC-01 | ST-01 | BLG-FE-378 | 0.50 |
| EPIC-01 | ST-02 | BLG-FE-366 | 0.50 |
| EPIC-01 | ST-03 | BLG-TECH-33 | 0.50 |
| EPIC-01 | ST-04 | BLG-TECH-34 | 1.50 |
| EPIC-01 | ST-05 | BLG-FE-289 | 0.50 |
| EPIC-01 | ST-06 | BLG-SPEC-232 | 0.75 |
| EPIC-01 | ST-07 | BLG-SPEC-233 | 0.25 |
| EPIC-01 | ST-08 | BLG-SPEC-234 | 0.25 |
| EPIC-01 | ST-09 | BLG-SPEC-235 | 0.25 |
| EPIC-01 | ST-10 | BLG-SPEC-236 | 0.25 |
| EPIC-01 | ST-11 | BLG-SPEC-244 | 0.50 |
| EPIC-01 | ST-12 | BLG-SPEC-238 | 0.15 |
| EPIC-01 | ST-13 | BLG-FE-291 | 0.15 |
| EPIC-01 | ST-14 | BLG-FE-270 | 0.15 |
| EPIC-01 | ST-15 | BLG-FE-280 | 0.15 |
| EPIC-01 | ST-16 | BLG-SPEC-239 | 0.15 |
| EPIC-01 | ST-17 | BLG-TECH-35 | 0.50 |
| **EPIC-01** | | | **7.00** |
| EPIC-02 | ST-18 | BLG-FE-269 | 0.50 |
| EPIC-02 | ST-19 | BLG-SPEC-228 | 0.50 |
| EPIC-02 | ST-20 | BLG-FE-286 | 0.50 |
| EPIC-02 | ST-21 | BLG-FE-283 | 0.15 |
| EPIC-02 | ST-22 | BLG-FE-284 | 0.15 |
| EPIC-02 | ST-23 | BLG-UX-09 | 0.15 |
| EPIC-02 | ST-24 | BLG-SPEC-229 | 0.15 |
| EPIC-02 | ST-25 | BLG-SPEC-227 | 0.15 |
| EPIC-02 | ST-26 | BLG-FE-276 | 0.15 |
| EPIC-02 | ST-27 | BLG-FE-285 | 0.15 |
| EPIC-02 | ST-28 | BLG-FE-272 | 0.50 |
| EPIC-02 | ST-29 | BLG-FE-274 | 0.15 |
| EPIC-02 | ST-30 | BLG-FE-275 | 0.50 |
| EPIC-02 | ST-31 | BLG-FE-267 | 0.25 |
| EPIC-02 | ST-32 | BLG-SPEC-246 | 0.15 |
| EPIC-02 | ST-33 | BLG-UX-10 | 0.50 |
| EPIC-02 | ST-34 | BLG-FE-288 | 3.50 |
| EPIC-02 | ST-35 | BLG-TECH-31 | 0.15 |
| EPIC-02 | ST-36 | BLG-SPEC-226 | 0.15 |
| EPIC-02 | ST-37 | BLG-SPEC-241 | 0.15 |
| **EPIC-02** | | | **8.55** |
| EPIC-03 | ST-38 | BLG-BE-257 | 2.50 |
| EPIC-03 | ST-39 | BLG-BE-255 | 1.00 |
| EPIC-03 | ST-40 | BLG-BE-258 | 2.50 |
| EPIC-03 | ST-41 | BLG-BE-261 | 0.50 |
| EPIC-03 | ST-42 | BLG-BE-195 | 0.50 |
| EPIC-03 | ST-43 | BLG-TECH-32 | 0.50 |
| EPIC-03 | ST-44 | BLG-BE-196 | 0.50 |
| EPIC-03 | ST-45 | BLG-BE-197 | 0.50 |
| EPIC-03 | ST-46 | BLG-BE-199 | 0.25 |
| EPIC-03 | ST-47 | BLG-BE-200 | 0.15 |
| EPIC-03 | ST-48 | BLG-BE-201 | 0.15 |
| EPIC-03 | ST-49 | BLG-BE-202 | 0.50 |
| EPIC-03 | ST-50 | BLG-BE-203 | 0.15 |
| EPIC-03 | ST-51 | BLG-BE-206 | 0.15 |
| EPIC-03 | ST-52 | BLG-BE-209 | 0.15 |
| EPIC-03 | ST-53 | BLG-BE-210 | 1.00 |
| EPIC-03 | ST-54 | BLG-BE-212 | 0.50 |
| EPIC-03 | ST-55 | BLG-SPEC-247 | 0.50 |
| EPIC-03 | ST-56 | BLG-SPEC-243 | 0.15 |
| **EPIC-03** | | | **12.15** |
| EPIC-04 | ST-57 | BLG-OPS-245 | 1.00 |
| EPIC-04 | ST-58 | BLG-OPS-250 | 1.50 |
| EPIC-04 | ST-59 | BLG-OPS-248 | 0.50 |
| EPIC-04 | ST-60 | BLG-OPS-249 | 0.50 |
| EPIC-04 | ST-61 | BLG-OPS-230 | 0.50 |
| EPIC-04 | ST-62 | BLG-QA-252 | 0.50 |
| EPIC-04 | ST-63 | BLG-QA-253 | 0.50 |
| EPIC-04 | ST-64 | BLG-OPS-225 | 0.15 |
| EPIC-04 | ST-65 | BLG-GOV-447 | 1.00 |
| **EPIC-04** | | | **6.15** |
| EPIC-05 | ST-66 | BLG-OPS-243 | 0.50 |
| EPIC-05 | ST-67 | BLG-SEC-53 | 0.50 |
| EPIC-05 | ST-68 | BLG-SEC-54 | 0.15 |
| EPIC-05 | ST-69 | BLG-SEC-55 | 0.15 |
| EPIC-05 | ST-70 | BLG-SEC-50 | 0.15 |
| EPIC-05 | ST-71 | BLG-OPS-233 | 0.15 |
| EPIC-05 | ST-72 | BLG-OPS-237 | 0.50 |
| EPIC-05 | ST-73 | BLG-QA-261 | 0.50 |
| EPIC-05 | ST-74 | BLG-OPS-242 | 0.50 |
| EPIC-05 | ST-75 | BLG-OPS-247 | 0.15 |
| EPIC-05 | ST-76 | BLG-OPS-229 | 0.15 |
| **EPIC-05** | | | **3.40** |
| EPIC-06 | ST-77 | BLG-AI-43 | 1.50 |
| EPIC-06 | ST-78 | BLG-AI-46 | 0.50 |
| EPIC-06 | ST-79 | BLG-AI-51 | 1.00 |
| EPIC-06 | ST-80 | BLG-AI-52 | 0.15 |
| EPIC-06 | ST-81 | BLG-AI-53 | 1.00 |
| EPIC-06 | ST-82 | BLG-AI-54 | 0.50 |
| **EPIC-06** | | | **4.65** |
| EPIC-07 | ST-83 | BLG-QA-250 | 1.00 |
| EPIC-07 | ST-84 | BLG-QA-259 | 0.50 |
| EPIC-07 | ST-85 | BLG-QA-246 | 0.15 |
| EPIC-07 | ST-86 | BLG-QA-249 | 0.15 |
| EPIC-07 | ST-87 | BLG-QA-254 | 0.50 |
| EPIC-07 | ST-88 | BLG-QA-255 | 0.50 |
| EPIC-07 | ST-89 | BLG-QA-256 | 0.15 |
| EPIC-07 | ST-90 | BLG-QA-257 | 0.15 |
| EPIC-07 | ST-91 | BLG-QA-258 | 0.50 |
| EPIC-07 | ST-92 | BLG-QA-263 | 0.15 |
| EPIC-07 | ST-93 | BLG-QA-266 | 0.15 |
| EPIC-07 | ST-94 | BLG-QA-267 | 0.50 |
| EPIC-07 | ST-95 | BLG-QA-273 | 0.50 |
| EPIC-07 | ST-96 | BLG-QA-274 | 0.15 |
| EPIC-07 | ST-97 | BLG-QA-300 | 0.50 |
| **EPIC-07** | | | **5.55** |
| EPIC-08 | ST-98 | BLG-GOV-449 | 0.50 |
| EPIC-08 | ST-99 | BLG-GOV-450 | 0.75 |
| EPIC-08 | ST-100 | BLG-GOV-451 | 0.50 |
| EPIC-08 | ST-101 | BLG-GOV-425 | 0.75 |
| EPIC-08 | ST-102 | BLG-GOV-426 | 1.50 |
| EPIC-08 | ST-103 | BLG-GOV-427 | 0.75 |
| EPIC-08 | ST-104 | BLG-GOV-418 | 0.15 |
| EPIC-08 | ST-105 | BLG-GOV-436 | 0.50 |
| EPIC-08 | ST-106 | BLG-GOV-417 | 0.15 |
| EPIC-08 | ST-107 | BLG-GOV-423 | 0.15 |
| EPIC-08 | ST-108 | BLG-GOV-434 | 0.15 |
| EPIC-08 | ST-109 | BLG-GOV-416 | 0.15 |
| EPIC-08 | ST-110 | BLG-GOV-410 | 0.15 |
| EPIC-08 | ST-111 | BLG-GOV-411 | 0.15 |
| EPIC-08 | ST-112 | BLG-GOV-412 | 0.15 |
| EPIC-08 | ST-113 | BLG-GOV-403 | 0.25 |
| EPIC-08 | ST-114 | BLG-GOV-415 | 0.50 |
| EPIC-08 | ST-115 | BLG-GOV-409 | 0.15 |
| EPIC-08 | ST-116 | BLG-SPEC-237 | 0.15 |
| EPIC-08 | ST-117 | BLG-SPEC-251 | 0.15 |
| EPIC-08 | ST-118 | BLG-GOV-428 | 0.15 |
| EPIC-08 | ST-119 | BLG-GOV-440 | 0.50 |
| EPIC-08 | ST-120 | BLG-GOV-452 | 0.15 |
| **EPIC-08** | | | **8.45** |
| **Total** | **120** | | **55.90** |

Every story has an estimate.

## Estimates Changed Since the Release Plan

The design gate built small changes into some stories and settled others. The changes cancel out, so the total is still 55.90d.

| Story | Release plan (d) | Now (d) | Reason |
|-------|-----------------:|--------:|--------|
| ST-06 | 0.50 | 0.75 | new API field and one shared helper |
| ST-07 | 0.15 | 0.25 | order and cell text built in-story |
| ST-08 | 0.15 | 0.25 | day count and row ID built in-story |
| ST-09 | 0.15 | 0.25 | list rule built in-story |
| ST-10 | 0.15 | 0.25 | strip rule built in-story |
| ST-11 | 0.15 | 0.50 | failed-check entries with Retry, on two queries |
| ST-16 | 0.50 | 0.15 | decided at the gate; constant and registry remain |
| ST-19 | 0.15 | 0.50 | 5% comparison built in-story |
| ST-28 | 0.15 | 0.50 | keeping the stored summary is now a build |
| ST-29 | 0.50 | 0.15 | decided at the gate; verify and close |
| ST-31 | 0.50 | 0.25 | no colour change; axe check only |
| ST-32 | 0.50 | 0.15 | retired at the gate; verify and close |
| ST-46 | 0.15 | 0.25 | message for the sizing widget and a Playwright case |
| ST-57 | 1.50 | 1.00 | public repository: no paid-plan or usage-limit work |

## Total Effort vs Capacity

- Total in-scope effort: **55.90d** (120 stories, 8 EPICs), all firm.
- Ratio: 55.90 / 56.00 = **99.8%**. Within the doubled capacity, so there is no over-allocation.
- **Buffer floor (STEP 1.5, advisory):** exceeded. The 95% level is 53.20d and scope is 2.70d above it. Product Owner acknowledgement: proceed with all 120 stories, 2026-12-29.

## Conditional (Deferred)

None.
