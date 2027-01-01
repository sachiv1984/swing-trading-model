Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.23
Cycle: 2026-12-31__release-v9.23
Last Updated: 2026-12-31

# Release Plan — v9.23

## Readiness

Preflight (STEP -1) passed. The gate-by-gate record is in `run_manifest.md`. Notable points:
- **§-1.2:** cleared by the `current_roadmap.md` §1 line that names v9.23. v9.22's closure asks for a rebalance first. The Product Owner was asked and answered "Plan without rebalance" (2026-12-31).
- **§-1.6:** `post_ship_complete` and `next_cycle_unblocked` are true, and no root escalation is open.
- **§1.3a:** 0 date-lapsed gates, and no gate cleared. 12 gates name only shipped items; all 12 stay gated.
- **v9.22 Carry-Forward:** #1 and #3 are post-merge checks under their own items. #2 asked for a rebalance ruling on a build-share floor; it stays open and is also ST-98 (`BLG-GOV-454`).
- **Capacity:** ~48–56 days for this cycle, by explicit user instruction.

No story is conditional under §1.4b.

## Scope

108 S2-items, one per backlog item, across 7 EPICs, 55.10 estimated days. The full table is in `docs/product/scope/scope--2026-12-31__release-v9.23-page-clarity-app-resilience-backlog-clearance.md`. The ready pool, the selection and every disposition are in `run_manifest.md`.

## Execution Plan

| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 — Dashboard, Positions and Trade Entry (build-and-ship) | S2-01–S2-16 | Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering | RISK-03, RISK-06 | ST-01 first; ST-06 → ST-07; ST-14 → ST-15 |
| EPIC-02 — Performance, Trade Plan and Records (build-and-ship) | S2-17–S2-33 | Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner; Head of Engineering | RISK-03 | ST-19 → ST-20 |
| EPIC-03 — App Resilience, Accessibility and Notifications (build-and-ship) | S2-34–S2-48 | Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner | RISK-03 | ST-43 → ST-44 → ST-45, ST-47 |
| EPIC-04 — Backend Data Correctness | S2-49–S2-70 | Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | RISK-01, RISK-06 | ST-49 → ST-50; ST-53 → ST-54, ST-55; ST-63 → ST-64 |
| EPIC-05 — AI Output, Security and Operations | S2-71–S2-78 | AI Compliance & Governance Officer; Cybersecurity & Trust Lead; Infrastructure & Operations Owner | RISK-01, RISK-02 | ST-71 first; ST-72 → ST-73 |
| EPIC-06 — Test Coverage and Reliability | S2-79–S2-97 | QA & Testing Owner; Director of Quality | RISK-01, RISK-05, RISK-07 | ST-79, ST-80 → ST-81; ST-105, ST-94 → ST-95 → ST-97 last |
| EPIC-07 — Governance Process and Specifications | S2-98–S2-108 | Head of Specs Team; PMO Lead; API Contracts & Documentation Owner | RISK-04 | ST-98 → ST-99 → ST-100; ST-99 → ST-102 |

**Cross-EPIC order:** ST-105 (EPIC-07) before ST-95 (EPIC-06). ST-06 (EPIC-01) and ST-64 (EPIC-04) do not run in parallel.

**Build-and-ship share:** 67 frontend and backend items carry 30.50d, 55% of effort, against 42% at v9.22. EPIC-01 to EPIC-03 lead the table under the STEP 3 rotation advisory.

### Risk Register Summary

| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-04, EPIC-05, EPIC-06 | Many ACs need staging, production or an owner step (listed in the slice header). The sandbox `DATABASE_URL` is staging. | Medium | Production reads go through the read-only Supabase MCP server, each query shown to the user first. Sprint Planning STEP 6.2 marks each AC `post-merge` or files a tracker. | null |
| RISK-02 | EPIC-05 | ST-75: revoking the old Alpaca key before the new one works would stop live US prices. | Medium | The owner sets the new key, prices are seen to load, and only then is the old key revoked. | null |
| RISK-03 | EPIC-01, EPIC-02, EPIC-03 | 46 stories are UI-facing, and many start with an undecided design or metric question. | Medium | Settle them at the design gate. The list is in `cycle_summary.md`. | null |
| RISK-04 | EPIC-07 | Five stories edit governance prompts, and ST-98 rewrites the seating method that the next plan uses. | Medium | Fixed order inside one branch, one bump per file. The dry run on the v9.22 pool must seat the same items or explain each difference. | null |
| RISK-05 | EPIC-06 | ST-81 resets staging data, and ST-97 removes tests. | Medium | The user approves the reset at the time. The Product Owner approves the verdict list before any test goes, and every page and theme stays scanned. | null |
| RISK-06 | EPIC-01, EPIC-04 | ST-13 adds a database migration, and ST-65 corrects stored sector names. | Medium | Apply on staging first, with a down migration. Show the rows to be changed before a production write. | null |
| RISK-07 | EPIC-06 | ST-84, ST-85 and ST-96 can block merges once they are live. | Medium | Merge each only when `main` passes it. Prove that a deliberate failure blocks. | null |
| RISK-08 | Release-level | 92 of 108 stories are under one day, and review and evidence are paid per story. The reserve counts commits only. | Medium | Group small stories that touch the same file. Phase into two sprints. | null |

## Capacity Check

**Effort Band Lookup (ST-14):** `scored_initiatives.md` holds no active initiative, so every figure is an inline STEP 4 estimate under `workforce_capacity.md`'s precedence rule.

**Ceremony reserve:** 108 stories × 0.39 process-only commits per story (v9.22, `velocity_metrics.md`) × 0.02d = **0.84d**. That leaves 55.16d for stories.

**Calibration, run on the whole pool before selection:** six raises (+4.00d) and seven items at their remainder (−1.35d net), +2.65d in all.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 — Dashboard, Positions and Trade Entry (build-and-ship) | 16 | 7.25 |
| EPIC-02 — Performance, Trade Plan and Records (build-and-ship) | 17 | 8.75 |
| EPIC-03 — App Resilience, Accessibility and Notifications (build-and-ship) | 15 | 6.00 |
| EPIC-04 — Backend Data Correctness | 22 | 10.40 |
| EPIC-05 — AI Output, Security and Operations | 8 | 4.55 |
| EPIC-06 — Test Coverage and Reliability | 19 | 10.45 |
| EPIC-07 — Governance Process and Specifications | 11 | 7.70 |
| **Total** | **108** | **55.10** |

Capacity band for this cycle: **~48–56 working days**, by explicit user instruction (2026-12-31). 55.10 + 0.84 = 55.94 / 56.00 = **99.9% of the band's top edge**, within band.

**First release of a new arc (BLG-GOV-415):** not applicable. No arc closed at v9.22.

```yaml
artifacts.stage4_5_capacity_check: pass
attributes.capacity_feasible: pass
```

**Phasing suggestion (advisory; the outcome is `pass`).** Sprint Planning may run two sprints of about 28 days:
- **Sprint 1 (28.20d):** EPIC-05, EPIC-01, EPIC-04 and EPIC-03. These hold the dated AI reviews, the key rotation, the site review findings and the data corrections.
- **Sprint 2 (26.90d):** EPIC-07, EPIC-02 and EPIC-06.

## Integrity Validation

### 3.5 Local Model Integrity

Each of the 108 S2-items maps to exactly one EPIC, and all 8 RISK-IDs declare a `Relates to`. The sequencing notes have no cycles.

```yaml
artifacts.stage3_5_model_integrity: pass
attributes.plan_executable: true
```

### 5.5 Cross-Stage Integrity

Checked by script:
- Every S2-ID maps to an EPIC in the Execution Plan table.
- The EPIC-IDs in the slice and the issue manifest match the Execution Plan.
- Every RISK-ID in the EPIC table is in the Risk Register.
- ST-01 to ST-108 match between the slice, the manifest and the scope document, with the same S2-IDs and sources. The source set equals the selection output.

```yaml
artifacts.stage5_5_cross_stage_integrity: pass
attributes.cross_stage_integrity: pass
```

### 5.7 Decision Record Integrity

Not applicable: no escalations were raised. `decisions--2026-12-31__release-v9.23.md` is present and populated.

## Publish Gate Evaluation

All STEP 6 conditions hold: no open or deferred escalations, every stage check passes, the plan is structured, executable and committed, and both locks are released.

→ `status = Validated`, `publish_eligible = true`.

## Product Owner Sign-off Summary

- **Capacity:** the doubled band, by user instruction. 108 stories. 3 ready items (4.50d) are left over: `BLG-FE-382` (1.5), `BLG-FE-391` (1.5), `BLG-FE-392` (1.5).
- **Decided by you:** planning without the rebalance.
- **Filed this run, fields to confirm:** `BLG-SPEC-255` (P3, XS, v9.23), ST-108.
- **Judgement calls to confirm:**
  - `BLG-FE-304` is left out as already met.
  - Seven items are counted at their remainder and six estimates are raised.
  - `BLG-TECH-21` stays deferred. Its AC names the 2027-02-16 accept-risk review.
  - Two site review items, `BLG-FE-391` and `BLG-FE-392`, did not fit.
- **For `groom backlog`:** banner `BLG-FE-304` and `BLG-GOV-403`, and archive `BLG-GOV-445`.
