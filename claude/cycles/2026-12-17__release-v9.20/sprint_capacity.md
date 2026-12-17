Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-17
Cycle: 2026-12-17__release-v9.20

# Sprint Capacity — 2026-12-17__release-v9.20

## Capacity Inputs

```
Sprint duration:    single sprint, sized to the ~24–28 working-day-equivalent band
Available FTE:      governed execution engine plus the owner for Human-Delegation steps (workforce_capacity.md)
Total capacity:     ~24–28 capacity units; 28.00 ceiling used for utilisation
Skill constraints:  owner-account work (ST-09 access provider set-up); production reads go through the read-only Supabase MCP, with each query shown first; real-model debrief re-run (ST-14) needs the owner; rulings by the Metrics Definitions & Analytics Owner (ST-17), the AI Compliance & Governance Officer (ST-18, ST-19), the Cybersecurity & Trust Lead (ST-13) and the FinOps & Resource Architect (ST-21)
```

Source: `release_plan.md ## Capacity Check` (outcome `pass`, no Phasing Recommendation) and `claude/roadmap/workforce_capacity.md`.

## Item Effort Mapping

| EPIC | Story | Source | Estimate (d) |
|------|-------|--------|-------------:|
| EPIC-01 | ST-01 | BLG-FE-345 | 0.50 |
| EPIC-01 | ST-02 | BLG-FE-351 | 0.50 |
| EPIC-01 | ST-03 | BLG-FE-350 | 1.50 |
| EPIC-01 | ST-04 | BLG-FE-357 | 0.50 |
| EPIC-01 | ST-05 | BLG-FE-342 (P2 part) | 1.50 |
| EPIC-01 | ST-06 | BLG-QA-287 | 0.50 |
| EPIC-01 | ST-07 | BLG-FE-229 | 0.15 |
| EPIC-01 | ST-08 | BLG-QA-232 | 0.50 |
| **EPIC-01** | | | **5.65** |
| EPIC-02 | ST-09 | BLG-SEC-48 | 2.50 |
| EPIC-02 | ST-10 | BLG-SEC-51 | 0.15 |
| EPIC-02 | ST-11 | BLG-BE-247 | 1.00 |
| EPIC-02 | ST-12 | BLG-FE-230 | 0.50 |
| EPIC-02 | ST-13 | BLG-OPS-231 | 0.50 |
| **EPIC-02** | | | **4.65** |
| EPIC-03 | ST-14 | BLG-AI-41 | 1.00 |
| EPIC-03 | ST-15 | BLG-AI-42 | 1.00 |
| EPIC-03 | ST-16 | BLG-BE-245 | 1.00 |
| EPIC-03 | ST-17 | BLG-BE-246 | 1.00 |
| EPIC-03 | ST-18 | BLG-AI-30 | 0.50 |
| EPIC-03 | ST-19 | BLG-AI-31 | 0.50 |
| **EPIC-03** | | | **5.00** |
| EPIC-04 | ST-20 | BLG-OPS-226 | 1.00 |
| EPIC-04 | ST-21 | BLG-OPS-227 | 0.50 |
| EPIC-04 | ST-22 | BLG-OPS-53 | 1.00 |
| EPIC-04 | ST-23 | BLG-OPS-208 | 0.15 |
| EPIC-04 | ST-24 | BLG-SPEC-208 | 1.00 |
| **EPIC-04** | | | **3.65** |
| EPIC-05 | ST-25 | BLG-BE-183 | 0.50 |
| EPIC-05 | ST-26 | BLG-BE-184 | 1.00 |
| EPIC-05 | ST-27 | BLG-BE-185 | 0.25 |
| EPIC-05 | ST-28 | BLG-SPEC-206 | 1.00 |
| EPIC-05 | ST-29 | BLG-FE-277 | 0.50 |
| EPIC-05 | ST-30 | BLG-BE-215 | 0.50 |
| EPIC-05 | ST-31 | BLG-QA-230 | 1.50 |
| EPIC-05 | ST-32 | BLG-QA-231 | 0.50 |
| **EPIC-05** | | | **5.75** |
| EPIC-06 | ST-33 | BLG-GOV-435 | 0.50 |
| EPIC-06 | ST-34 | BLG-GOV-200 | 1.25 |
| EPIC-06 | ST-35 | BLG-GOV-201 | 1.25 |
| EPIC-06 | ST-36 | BLG-SPEC-245 | 0.15 |
| **EPIC-06** | | | **3.15** |
| **Total** | **36** | | **27.85** |

Every story has an estimate. No `[ESTIMATE REQUIRED]` placeholders.

## Total Effort vs Capacity

- Total in-scope effort: **27.85d** (36 stories, 6 EPICs). All of it is firm; no story is conditional.
- Confirmed capacity: ~24–28d (28.00 ceiling).
- Ratio: 27.85 / 28.00 = **99.5%**. This is within capacity, so there is no over-allocation.
- **Buffer floor (STEP 1.5, advisory):** above the 95% floor. The release was sized to full capacity at the Product Owner's explicit instruction ("use full capacity", 2026-12-17). **Product Owner acknowledgement, 2026-12-17:** lower ST-07 to 0.15d (verify-only per the design-gate addendum; it was 0.25d, so the total moves from 27.95d / 99.8%), and proceed above the buffer floor with all 36 stories.

## Conditional (Deferred)

None. No story is `deferred_at_planning` and none has a gate condition.
