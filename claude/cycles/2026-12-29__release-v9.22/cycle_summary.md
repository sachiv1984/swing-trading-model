Owner: Facilitator
Class: Operational Record (Class 3)
Status: Active
Design Gate Required: true
Last Updated: 2026-12-29 (created this run)
Lifecycle Guide: claude/charter/document_lifecycle_guide.md

---

# Cycle Summary — Release Planning 2026-12-29__release-v9.22

**Release:** v9.22 — Data Loading Speed, CI Capacity and Backlog Clearance

**Run type:** a release named in roadmap §1 with no committed-items section. The Product Owner chose to plan without the rebalance that v9.21's closure asked for (2026-12-29).

**Anchor scope:**
- **Speed (EPIC-03, EPIC-04):** find and fix the slow data loading on staging and live (ST-38), run the backend tests in parallel (ST-58) and stop checks running where they cannot apply.
- **CI allowance (EPIC-04):** the P1, ST-57. It needs an owner decision first.
- **Correctness (EPIC-01, EPIC-03):** the Prospective Heat Calculator, stored P&L in the nightly job, the System Status endpoint test, and a failed index download counting as a ranking.
- **Security (EPIC-05):** a daily check that production refuses a request without the token, and secret scanning of every pull-request commit.
- **AI output (EPIC-06):** the rebuilt trading-change check, stop breaches in chat, breakout wording in plans, and a §13 review of plan generation.
- **Screens (EPIC-01, EPIC-02):** the open Positions and grace-view rules, the plan-to-trade path, labels, and the last colour tokens.
- **Tests and governance (EPIC-07, EPIC-08):** coverage gaps, staging checks, the four deferred v9.21 patches and less record-keeping per story.

**Capacity:** ~48–56 days, the same doubled band as v9.21, by user instruction. **55.90 estimated days, 99.8% of the ceiling.**

**Scope:** 120 stories, one per backlog item, across 8 EPICs.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship) | 17 | 6.35 |
| EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship) | 20 | 8.80 |
| EPIC-03 — Backend Speed and Data Correctness | 19 | 12.05 |
| EPIC-04 — CI Capacity and Speed | 9 | 6.65 |
| EPIC-05 — Security and Operations | 11 | 3.40 |
| EPIC-06 — AI Output Correctness | 6 | 4.65 |
| EPIC-07 — Test Coverage and Quality Records | 15 | 5.55 |
| EPIC-08 — Governance Process and Record Fixes | 23 | 8.45 |

**Product mix:** 40 frontend and backend items, 23.40d, 42% of effort (v9.21: 24%).

**Selection:** ready pool 144 items, 68.25 days. The 15 P1/P2 items came first (14.05d), then three closure-named or lessons-learnt items (1.15d), then 17 round-robin passes over P3-next (102 items, 40.70d).

**Backlog after this release:** 24 ready items (12.35d), 24 ungated items not ready, 91 P3-parked and P4 items (40.85d) and 93 gated items.

**Deferred:** `BLG-TECH-21` (P2, needs its own release), and the other items listed in the scope document with their reasons.

**Escalations:** none raised.

## Pre-sprint Planning Required Decisions

The following High-priority decisions must be resolved before sprint planning seals (i.e., before `sprint_sealed = true`). Sprint Planning Engine STEP -1 must consume this checklist.

- [ ] [RISK-01] CI allowance re-scope (ST-57, `BLG-OPS-245`, P1) — decide whether the repository stays public, or goes private with a paid plan, a spending limit, a self-hosted runner or less CI — Owner: Product Owner; Infrastructure & Operations Owner; FinOps & Resource Architect

## Design Gate Decisions Needed

- **Grace view and warning strip:** ST-07, ST-08, ST-09, ST-10 and ST-11, decided together.
- **"To stop" basis:** ST-06. **Exit Zone threshold:** ST-16.
- **Pre-entry checks:** ST-18 and ST-19.
- **Build or retire:** ST-32 (P&L bar chart) and ST-29 (value and allocation charts).
- **AI summary after a failed Regenerate:** ST-28. **What the plan form does with a flagged draft:** ST-81.
- **Card label token:** ST-33. **"Plan this" placement:** ST-23.

## Next Step

⚠ DESIGN GATE REQUIRED before plan sprint — 32 items classified as UI-facing. Run: `run design-gate --cycle 2026-12-29__release-v9.22`
