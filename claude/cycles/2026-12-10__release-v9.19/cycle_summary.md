Owner: Facilitator
Class: Operational Record (Class 3)
Status: Active
Design Gate Required: true
Last Updated: 2026-12-10 (created this run)
Lifecycle Guide: claude/charter/document_lifecycle_guide.md

---

# Cycle Summary — Release Planning 2026-12-10__release-v9.19

**Release:** v9.19 — Site Structure & Usability, Phase 4 (stages 3–4) and v9.18 follow-ups

**Run type:** Named release, no committed-items section. The Product Owner named v9.19 on 2026-12-10 after post-ship closure `2026-11-18__release-v9.18`; the §3 Phase 4 programme plan (DL-089) places stages 3–4 here. No rebalance ran first (v9.18 Carry-Forward #2 asked for one; carried as an outstanding action).

**Anchor scope:**
- **Phase 4 stage 3, clarity (EPIC-01):** one product name and an in-app "How this works" view, a data-flow note, a rule for § references in copy, plain-language fixes, an error-message standard, heading, focus, motion, button and numeral fixes, the WCAG 2.2 scan and a manual accessibility pass.
- **Phase 4 stage 4, speed and polish (EPIC-02):** route-split bundle, one fetch per resource, visible headers on first paint, no public source maps or placeholder data, a price/FX split of US trade P&L, stop-distance direction on Positions, and phone-path tests.
- **v9.18 follow-ups (EPIC-03–06):** the P2 defects from the production debrief sample and the Dashboard chat, red-flag-event retention (gate cleared this run), noindex ahead of the v9.20 access remedy, the volume-check timeout, production checks v9.18 left open, a split notification, two test-reliability fixes, and the v9.18 deferred lessons-learnt actions.

**Capacity decision (explicit user instruction): "use full capacity".** Selection order:
0. §1.4c step 0 holds `BLG-SEC-48` (1.50d, v9.20).
1. No ready P1. The 13 ready P2 items (9.30d calibrated).
2. §1.4c step 1a: `BLG-GOV-432`, `BLG-GOV-433`, `BLG-QA-279` (0.80d).
3. §1.4c step 1b: Phase 4 stages 3–4's 20 P3 items (16.25d).
4. Override on v9.18 Carry-Forward #1: `BLG-OPS-224` (0.15d).

These came to 26.50d. One pass of the category-balanced, oldest-first round-robin filled the rest (5 items, 1.45d). Total: **27.95 estimated days, 99.8% of the top of the ~24–28 day band.**

**Scope:** 42 stories across 6 EPICs.

| EPIC | Items | Days | Sources |
|------|-------|------|---------|
| EPIC-01 — Phase 4 Stage 3: Clarity | 12 | 9.80 | `BLG-UX-16`, `BLG-FE-309`, `BLG-UX-18`, `BLG-UX-14`, `BLG-FE-310`, `BLG-SPEC-240`, `BLG-FE-313`, `BLG-FE-314`, `BLG-FE-321`, `BLG-FE-322`, `BLG-QA-269`, `BLG-QA-270` |
| EPIC-02 — Phase 4 Stage 4: Speed and Polish | 8 | 6.45 | `BLG-FE-315`, `BLG-FE-316`, `BLG-FE-317`, `BLG-OPS-221`, `BLG-FE-319`, `BLG-FEAT-102`, `BLG-UX-20`, `BLG-QA-272` |
| EPIC-03 — AI Output and Trade Data Correctness | 5 | 4.00 | `BLG-BE-228`, `BLG-BE-226`, `BLG-AI-35`, `BLG-FE-328`, `BLG-GOV-431` |
| EPIC-04 — Data Retention, Discoverability and Production Operations | 6 | 3.45 | `BLG-SEC-49`, `BLG-BE-24`, `BLG-OPS-41`, `BLG-OPS-223`, `BLG-OPS-224`, `BLG-OPS-201` |
| EPIC-05 — Position, Test Reliability and Metric Fixes | 6 | 3.15 | `BLG-BE-231`, `BLG-FE-339`, `BLG-QA-281`, `BLG-QA-229`, `BLG-SPEC-205`, `BLG-TECH-24` |
| EPIC-06 — Governance Process Fixes | 5 | 1.10 | `BLG-GOV-430`, `BLG-GOV-432`, `BLG-GOV-433`, `BLG-QA-279`, `BLG-GOV-389` |

**Product mix:** 21 frontend and backend build items carry 16.60d (59% of effort), against v9.18's 63%. EPIC-01–02 lead the Execution Plan.

**Scope-selection method:**
- Gate scan of 372 items: 94 gated before this run's edits, 3 date-lapsed (all cleared in place), 13 gating-item-shipped (all kept gated), 3 explicitly ungated, 2 data-quality warnings. After the clearances: 91 gated, 0 date-lapsed.
- The STEP 4 calibration ran on the whole pool, reading Scope and AC text: +5.00d, 5 seated raises.
- Ready pool: 271 items / 125.30 days. Selected: 42 items / 27.95 days.
- Ready-pool history row appended: gap 97.30d, Δ +14.95, rolling Δ +13.53, pool growing.

**Ungated backlog after this release:** 229 ready items, 97.35 days (≈3.5 releases at 28d), plus `BLG-SEC-48` (held, v9.20) and 9 ungated items not ready (10.30d). Of 372 backlog items, 91 are gated.

**Deferred:**
- `BLG-SEC-48` (v9.20), held by §1.4c step 0.
- `BLG-TECH-21` (P2): dedicated-release constraint, v10.0.
- `BLG-GOV-421` (P2): its remainder is a check on the next `claude/system/` PR.
- `BLG-FEAT-73` (P1, re-check needs a production read) and `BLG-FEAT-76`.
- `BLG-GOV-200`/`201` (no ACs), `BLG-GOV-178`, `BLG-GOV-408` (complete), `BLG-GOV-419` (both ACs now met).
- 229 further ready items (97.35d) on capacity grounds, including `BLG-OPS-53` (gate cleared this run).

**Escalations:** none raised.

## Product Owner sign-off summary

**Gate edits:** `BLG-BE-24`, `BLG-OPS-41`, `BLG-OPS-53` cleared in place (tables over 6 months old; commit and release cited in each dated note).

**Overrides:** `BLG-OPS-224`, on v9.18 Carry-Forward #1. Please confirm. The standing `BLG-TECH-21` deferral continues.

**Judgement calls recorded for confirmation:**
- Five P2 items raised 0.5d → 1.0d for production, staging or sweep work (ST-21, ST-23, ST-24, ST-29, ST-34).
- `BLG-GOV-421` left out: its remainder is a check, not sprint work.
- `BLG-OPS-224`'s AC restated to record evidence in this cycle, not the sealed v9.18 cycle.

**Not done:** v9.18 Carry-Forward #2 (`run roadmap --reason "scheduled"` before this run).

**Design Gate:** **Required.** 20 stories carry observable UI ACs (ST-01–ST-05, ST-07–ST-15, ST-18–ST-20, ST-24, ST-32, ST-34). Decisions the gate needs: the product name and help view (ST-01), the § reference rule (ST-04), the chat name (ST-03), the Positions stop-distance indicator (ST-19), the price/FX split display (ST-18) and the split notification copy (ST-32). **Do not invoke `plan sprint` until `run design-gate --cycle 2026-12-10__release-v9.19` has passed.**

**Publish Gate:** all conditions met:
- `open_escalations` is empty, with no blocking deferred escalations.
- `stage4_5_capacity_check` = pass; `stage5_5_cross_stage_integrity` = pass; `stage5_7` = not_applicable.
- `stage1_readiness` and `stage3_5_model_integrity` = pass.
- `plan_structured`, `plan_executable` and `backlog_committed` = true.

Result: `status = Validated`, `publish_eligible = true`.

**Locks:** `backlog_lock` was acquired at §1.3a (before the first gate edit), re-entered at STEP 3.9, committed and released. `roadmap_lock` was acquired, committed and released. Both released cleanly.

No `## Pre-sprint Planning Required Decisions` section: no risk is High with a must-resolve-before-seal disposition.
