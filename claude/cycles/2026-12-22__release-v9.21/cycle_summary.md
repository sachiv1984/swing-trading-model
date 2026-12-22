Owner: Facilitator
Class: Operational Record (Class 3)
Status: Active
Design Gate Required: true
Last Updated: 2026-12-22 (created this run)
Lifecycle Guide: claude/charter/document_lifecycle_guide.md

---

# Cycle Summary — Release Planning 2026-12-22__release-v9.21

**Release:** v9.21 — Production Data Correctness, Month-End Visibility and Backlog Clearance

**Run type:** a release with a committed-items section. Rebalance `2026-12-22__scheduled` added the v9.21 section to `current_roadmap.md` §3 (DL-091) with 11 committed items. The usual capacity band is doubled for this cycle by user instruction, to clear backlog.

**Anchor scope:**
- **Production data (EPIC-02):** restore earnings dates, sectors and gap-risk warnings on production (P1 `BLG-OPS-238`). Also:
  - the nightly-stop staleness check after a restart;
  - `api_call_log` retention;
  - a zero-success provider alert;
  - staging nightly jobs with the Stop Freshness re-check;
  - the tax-year report check before year end;
  - nine older operations items.
- **Month-end visibility (EPIC-01):** two build-and-ship U-items, month-end ranking on Positions and the Dashboard (`BLG-FEAT-105`) and open R on Positions (`BLG-FEAT-106`). Also nine frontend and UX debt items.
- **Access control (EPIC-03):** switch on `BLG-SEC-48` and record its live checks, which closes the DL-089 access-remedy row. Also the Worker deploy check, the RLS re-reads and two API security items.
- **AI output (EPIC-04):**
  - the `BLG-AI-43` subsumption ruling first;
  - the debrief focus-sentence fixes and the `BLG-AI-41` re-test;
  - the journal-summary and briefing/chat check gaps;
  - the first live quarterly AI output sample (`BLG-GOV-399`).
- **Debt (EPIC-05 to EPIC-08):**
  - backend correctness and four major dependency upgrades;
  - a test-suite health audit (mock drift, mutation scores, flakiness);
  - spec and data-definition corrections, including the SI-02 join;
  - governance: the state file back under the read cap, four prompt splits, the Merge Gate check, the P3 split, production-only ACs and the first §13.5 re-attestation.

**Capacity decision (explicit user instruction): "double the capacity to help clear backlog".** The band for this cycle is ~48–56 days, against the usual ~24–28. Selection order:
0. §1.4c step 0 holds nothing.
1. The P1 and 18 ready P2 items: 23.80d, calibrated. Three of them are seated for their remainders only.
2. Step 1a: `BLG-QA-289` (1.00d).
3. Step 1c: `BLG-GOV-429` (0.15d). The other committed rows are already seated, or are already met (`BLG-OPS-235`).
4. Overrides: `BLG-OPS-232` with `BLG-QA-229` (Carry-Forward #3), and `BLG-AI-47` (1.65d).

These came to 26.60d. Ten passes of the category-balanced, oldest-first round-robin filled the rest (64 items, 29.35d). Total: **55.95 estimated days, 99.9% of the doubled 56-day ceiling.**

**Scope:** 90 stories (88 backlog items) across 8 EPICs.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 — Month-End Visibility and Frontend Fixes | 11 | 7.35 |
| EPIC-02 — Production Data and Operations | 14 | 9.40 |
| EPIC-03 — Access Control and Security | 5 | 2.30 |
| EPIC-04 — AI Output Correctness | 13 | 6.30 |
| EPIC-05 — Backend Correctness and Dependency Upgrades | 10 | 5.90 |
| EPIC-06 — Test Suite Health | 13 | 7.75 |
| EPIC-07 — Specifications and Data Definitions | 10 | 3.40 |
| EPIC-08 — Governance Process and Record Fixes | 14 | 13.55 |

**Product mix:** 22 frontend and backend build items carry 13.40d (24% of effort), against v9.20's 54%. EPIC-01 leads the Execution Plan. The low share comes from filling the doubled band oldest-first.

**Scope-selection method:**
- Gate scan of 392 items: 94 gated, 0 date-lapsed, 12 gating-item-shipped (all kept gated), 0 data-quality warnings. No gate edits.
- The STEP 4 calibration ran on the whole pool: 14 new raises (+7.40d) and 4 carried raises (+2.00d).
- Ready pool: 290 items, 142.35 days. Selected: 88 items, 55.95 days.
- Ready-pool history row appended: gap 86.35d, Δ leftover −14.70 (the first fall since v9.5), rolling Δ +1.33.

**Ungated backlog after this release:** 202 ready items, 86.40 days (≈3.1 releases at 28d), plus 8 ungated items not ready (5.70d). Of 392 backlog items, 94 are gated.

**Deferred:**
- `BLG-TECH-21` (P2): dedicated-release constraint. Its AC names the 2027-02-16 accept-risk review.
- `BLG-OPS-235` (P2): already met at v9.20 ST-21.
- `BLG-GOV-438`, `BLG-GOV-200`: complete.
- `BLG-GOV-433`: met by this run.
- `BLG-GOV-419`: waits on a gate clearance.
- `BLG-GOV-178`: its remaining scope is `BLG-GOV-399`, which is seated.
- `BLG-OPS-207`: no invoice on Render's free plan.
- `BLG-FEAT-73` (P1, gated): SI-02 NOT MET on the live read at 2026-12-22.
- 202 further ready items, on capacity grounds.

**Escalations:** none raised.

## Pre-sprint Planning Required Decisions

The following High-priority decisions must be resolved before sprint planning seals (i.e., before `sprint_sealed = true`). Sprint Planning Engine STEP -1 must consume this checklist.

- [ ] [RISK-02] Earnings and sector source without Yahoo's session token — choose the candidate for ST-12 (`BLG-OPS-238`, P1); a paid provider needs FinOps & Resource Architect approval and a new credential follows `credential_policy.md` — Owner: Infrastructure & Operations Owner; FinOps & Resource Architect
- [ ] [RISK-03] Access-layer switch-on — schedule the owner's `BLG-SEC-48` switch-on window (runbook §3 Part B) after ST-27's Worker secret check, with the service-path list from `access_control_runbook.md` — Owner: Cybersecurity & Trust Lead; Infrastructure & Operations Owner

## Next Step

⚠ DESIGN GATE REQUIRED before plan sprint — 15 items classified as UI-facing. Run: `run design-gate --cycle 2026-12-22__release-v9.21`
