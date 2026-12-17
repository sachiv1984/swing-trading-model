Owner: Facilitator
Class: Operational Record (Class 3)
Status: Active
Design Gate Required: true
Last Updated: 2026-12-17 (created this run)
Lifecycle Guide: claude/charter/document_lifecycle_guide.md

---

# Cycle Summary — Release Planning 2026-12-17__release-v9.20

**Release:** v9.20 — Access Control, Accessibility and Correctness Follow-ups

**Run type:** a named release with no committed-items section. The Product Owner named v9.20 on 2026-12-17, after post-ship closure `2026-12-10__release-v9.19`. The §3 Phase 4 programme plan (DL-089) places the conditional access remedy here. v9.19 Carry-Forward #4 asked for `run roadmap` first. Under §-1.2 (v2.77) the Product Owner was asked and confirmed going ahead without it.

**Anchor scope:**
- **Accessibility (EPIC-01):**
  - the WCAG 2.2 Level A and reflow failures v9.19 recorded: keyboard sorting, row expansion, chart text alternatives, 320 px wrap;
  - the three core-journey forms against the error-message standard;
  - the quarantined overlay journey, a no-match state, and untested button colours.
- **Access control (EPIC-02):** the DL-089 access remedy (`BLG-SEC-48`), the last open row of the Phase 4 plan. Also:
  - the Supabase MCP credential row;
  - RLS on runtime-created tables;
  - removing the unused bearer path;
  - a pre-PR secret scan.
- **Correctness and operations (EPIC-03–05):**
  - the debrief, chat and Plan vs Reality defects from v9.19's production debrief regeneration;
  - the journal-summary check;
  - the Yahoo failure rise and the hosting-plan docs;
  - log retention and the data-model drift run;
  - grace-day numbering, the daily summary, a Rebalance Exit reason, and two overdue spec deviations;
  - Playwright coverage and a flaky test.
- **Governance (EPIC-06):** execution-state checks, Skill-Silo automation, a slimmer QA evidence template, and the Help page spec registration.

**Capacity decision (explicit user instruction): "use full capacity".** Selection order:
0. §1.4c step 0 holds nothing; the access-remedy row is v9.20.
1. No ready P1. The 15 ready P2 items (14.15d calibrated), with `BLG-FE-342` seated by its three P2 forms.
2. §1.4c step 1a: `BLG-GOV-435`, `BLG-OPS-231` (1.00d).
3. Steps 1b and 1c add nothing (no §3 v9.20 section).
4. Overrides on v9.19 closure §6 rows 4 and 6: `BLG-FE-277`, `BLG-BE-215`, `BLG-SPEC-245` (1.15d).

These came to 16.30d. Three passes of the category-balanced, oldest-first round-robin filled the rest (16 items, 11.65d). Total: **27.95 estimated days, 99.8% of the top of the ~24–28 day band.**

**Scope:** 36 stories across 6 EPICs.

| EPIC | Items | Days | Sources |
|------|-------|------|---------|
| EPIC-01 — Accessibility and Phone Layout Fixes | 8 | 5.75 | `BLG-FE-345`, `BLG-FE-351`, `BLG-FE-350`, `BLG-FE-357`, `BLG-FE-342` (P2 part), `BLG-QA-287`, `BLG-FE-229`, `BLG-QA-232` |
| EPIC-02 — Access Control and Credential Hygiene | 5 | 4.65 | `BLG-SEC-48`, `BLG-SEC-51`, `BLG-BE-247`, `BLG-FE-230`, `BLG-OPS-231` |
| EPIC-03 — AI Output and Trade Data Correctness | 6 | 5.00 | `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-245`, `BLG-BE-246`, `BLG-AI-30`, `BLG-AI-31` |
| EPIC-04 — Production Operations and Data Records | 5 | 3.65 | `BLG-OPS-226`, `BLG-OPS-227`, `BLG-OPS-53`, `BLG-OPS-208`, `BLG-SPEC-208` |
| EPIC-05 — Positions, Trade Plans, Alerts and Exits | 8 | 5.75 | `BLG-BE-183`, `BLG-BE-184`, `BLG-BE-185`, `BLG-SPEC-206`, `BLG-FE-277`, `BLG-BE-215`, `BLG-QA-230`, `BLG-QA-231` |
| EPIC-06 — Governance Process and Record Fixes | 4 | 3.15 | `BLG-GOV-435`, `BLG-GOV-200`, `BLG-GOV-201`, `BLG-SPEC-245` |

**Product mix:** 20 frontend and backend build items carry 15.00d (54% of effort), against v9.19's 59%. EPIC-01 leads the Execution Plan.

**Scope-selection method:**
- Gate scan of 374 items: 93 gated, 0 date-lapsed, 12 gating-item-shipped (all kept gated), 3 explicitly ungated, 0 data-quality warnings. No gate edits.
- The STEP 4 calibration ran on the whole pool, reading Scope and AC text: +6.50d, 7 new seated raises.
- Ready pool: 273 items / 129.05 days. Selected: 36 items / 27.95 days.
- Ready-pool history row appended: gap 101.05d, Δ +3.75, rolling Δ +12.77, pool growing.

**Ungated backlog after this release:** 237 ready items, 101.10 days (≈3.6 releases at 28d), plus 8 ungated items not ready (3.90d). Of 374 backlog items, 93 are gated.

**Deferred:**
- `BLG-TECH-21` (P2): dedicated-release constraint, v10.0.
- `BLG-GOV-430` (P2): its remainder is a check at this sprint's start.
- `BLG-FEAT-73` (P1, gated; re-check needs a production read) and `BLG-FEAT-76`.
- `BLG-QA-229` (no stamped staging position) and `BLG-OPS-207` (no invoice on Render's free plan).
- `BLG-GOV-178`, `BLG-GOV-408` (complete), `BLG-GOV-419` (both ACs met), `BLG-GOV-433` (waits for a rebalance).
- `BLG-FE-342`'s nine P3 forms and 237 further ready items, on capacity grounds.

**Escalations:** none raised.

## Pre-sprint Planning Required Decisions

The following High-priority decisions must be resolved before sprint planning seals (i.e., before `sprint_sealed = true`). Sprint Planning Engine STEP -1 must consume this checklist.

- [ ] [RISK-02] Access layer lock-out — choose `BLG-SEC-48`'s access provider (for example Cloudflare Access or an authenticating proxy) and list every service path that must keep working (CI workflows, scheduled jobs, health checks, staging Playwright runs) with how each will authenticate — Owner: Cybersecurity & Trust Lead; Infrastructure & Operations Owner
