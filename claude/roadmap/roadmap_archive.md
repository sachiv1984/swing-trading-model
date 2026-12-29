**Owner:** Product Owner
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-29 (post-ship closure 2026-12-22__release-v9.21, manage roadmap STEP 11 — v9.21 Now-horizon section and the DL-089 Phase 4 programme plan retired); prior — 2026-12-10 (post-ship closure 2026-11-18__release-v9.18, manage roadmap STEP 11 — v9.18 Now-horizon section and the DL-088 programme plan retired; Phase 4 programme plan carried forward); prior — 2026-11-06 (post-ship closure 2026-11-03__release-v9.15, manage roadmap STEP 11 — "v9.15 — Committed items" Now-horizon section retired: all ten DL-088 items shipped; programme plan carried forward in current_roadmap.md §3); prior history retained — see prior entries in version control

# Roadmap Archive — Momentum Trading Assistant

This document is the permanent record of completed and killed roadmap items retired from `claude/roadmap/current_roadmap.md`. Items are listed in retirement order, most recent first.

Entries are append-only. Do not edit existing entries.

---

## v9.21 — Production data correctness and month-end visibility (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-12-29
**Shipped version:** v9.21
**Cycle reference:** 2026-12-22__release-v9.21
**Verification report:** claude/cycles/2026-12-22__release-v9.21/verification_report.md
**Decision log reference:** DL-091 (roadmap rebalance `2026-12-22__scheduled` — committed 11 items to v9.21; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, the user in session, 2026-12-29)

### Original Roadmap Entry

### v9.21 — Production data correctness and month-end visibility (DL-091) — ✅ Complete

*Added by roadmap rebalance `2026-12-22__scheduled` (STEP 8.1 option (a), Product Owner decision, the user in session). Committed items are table rows; `plan release v9.21` seats them (`release_planning_prompt.md` §1.4c step 1c) and fills the rest of the ~24–28-day band. Committed ≈ 8.5–12 days (`BLG-SEC-48` at its full estimate; its switch-on remainder is smaller).*

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-OPS-238` | STEP 8.0 Production Correctness Fast-Track: production has shown no earnings dates, sectors or gap-risk warnings since 2026-12-02 | P1 | M (~1–2d) |
| `BLG-OPS-239` | Open v9.20 P2, accepted at delivery verification (closure Carry-Forward #1) | P2 | S (~0.5d) |
| `BLG-OPS-240` | Open v9.20 P2 (closure Carry-Forward #1) | P2 | S (~0.5d) |
| `BLG-AI-44` | Open v9.20 P2 (closure Carry-Forward #1); `BLG-AI-41` is re-tested after it | P2 | S (~0.5d) |
| `BLG-OPS-234` | Open v9.20 P2, access-layer follow-up (closure Carry-Forward #1) | P2 | S (~0.5d) |
| `BLG-OPS-235` | Open v9.20 P2 (closure Carry-Forward #1) | P2 | S (~0.5d) |
| `BLG-SEC-48` | Switch-on and live checks still open; closes the Phase 4 access-remedy row | P2 | M (~1–2 days; switch-on remainder smaller) |
| `BLG-FEAT-105` | Build-and-ship U-item: §8.4 month-end ranking on Positions and the Dashboard — meets the STEP 7.1 sustained-failure and STEP 2.4 sustained-Advisory pull-forwards | P2 | M (~2–3 days) |
| `BLG-FEAT-106` | Build-and-ship U-item: open R on Positions — second item for the STEP 7.1 pull-forward | P2 | M (~1.5–2 days) |
| `BLG-SPEC-249` | SI-02 gate definition joins the wrong column (found live 2026-12-22) | P2 | S (~0.5d) |
| `BLG-GOV-429` | Seated so the 2026-11-18 deferred patch does not go OVERDUE at the next rebalance | P3 | XS (<1h) |

<!-- roadmap-annotation-marker: RA:v9.21:2026-12-22__release-v9.21 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-12-22__release-v9.21
- Plan published: 2026-12-22
- Cycle folder: claude/cycles/2026-12-22__release-v9.21/
- Backlog slice: claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice.md
- Status at annotation: Committed
- Capacity: doubled for this cycle by user instruction ("double the capacity to help clear backlog"): ~48–56 days, 88 items / 90 stories / 55.95 days across 8 EPICs. Ten committed rows are seated by §1.4c step 1/1c, `BLG-GOV-429` by step 1c; `BLG-OPS-235` is not seated because both its ACs were met at v9.20 ST-21 (commit `ce663565`)
- Status at closure: ✅ Complete — 86 of 90 stories merged across 8 EPICs (PRs #2502, #2505, #2506, #2507, #2512, #2515, #2516, #2517); all 11 committed items done (`BLG-OPS-235` was met before the cycle; `BLG-OPS-240` keeps one snapshot check, on or after 2027-01-01). Earnings dates and sectors restored on production; month-end ranking and open R on Positions; the access remedy closed (`BLG-SEC-48`). ST-36, ST-37, ST-38 and ST-42 returned to the backlog, carried by `BLG-AI-43`. Post-merge ACs open: `BLG-OPS-240`, `BLG-OPS-212`, `BLG-QA-241`, `BLG-GOV-439`, `BLG-QA-293`, `BLG-GOV-429`, `BLG-GOV-396`. Verified_with_deviations (2 P1s, `BLG-BE-251` and `BLG-OPS-245`, and 11 P2s accepted open). Shipped 2026-12-29 (post-ship closure `2026-12-22__release-v9.21`)

---

## Programme plan — Site Structure & Usability, Phase 4 (DL-089)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-12-29
**Shipped version:** v9.18 (stages 1–2), v9.19 (stages 3–4), v9.21 (access remedy)
**Cycle reference:** 2026-11-18__release-v9.18; 2026-12-10__release-v9.19; 2026-12-22__release-v9.21
**Verification report:** claude/cycles/2026-12-22__release-v9.21/verification_report.md
**Decision log reference:** DL-089 (roadmap rebalance `2026-11-18__scheduled` — Phase 4 brief adopted; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, the user in session, 2026-12-29)

*Retired because its last open row, the access remedy, closed in v9.21 (`BLG-SEC-48`, BLG-GOV-406 rule).*

### Original Roadmap Entry

### Programme plan — Site Structure & Usability, Phase 4 (DL-089)

*Carried forward from the retired v9.18 Now-horizon section by `manage roadmap` (post-ship closure `2026-11-18__release-v9.18`, `roadmap_management_prompt.md` STEP 5.2, BLG-GOV-406). Provisional: later stages are not committed by this subsection; each is seated by its own `plan release`, and a rebalance may revise it. Retire this subsection to `roadmap_archive.md` when its last stage ships.*

| Stage | Provisional release | Items |
|-------|--------------------|-------|
| 1 — Correct and safe | ✅ v9.18 — shipped 2026-12-10 (`2026-11-18__release-v9.18`) | `BLG-SEC-46`, `BLG-FE-311`, `BLG-FE-312`, `BLG-FE-318`, `BLG-QA-271` |
| 2 — Home page and review loop | ✅ v9.18 — shipped 2026-12-10 (`2026-11-18__release-v9.18`) | `BLG-UX-21`, `BLG-UX-11`, `BLG-FE-308`, `BLG-UX-15`, `BLG-UX-12`, `BLG-UX-13`, `BLG-UX-19`, `BLG-FE-320`, `BLG-FE-323`; measured by `BLG-FEAT-103` |
| 3 — Clarity | ✅ v9.19 — shipped 2026-12-17 (`2026-12-10__release-v9.19`) | `BLG-UX-14`, `BLG-UX-16`, `BLG-UX-18`, `BLG-FE-310`, `BLG-SPEC-240`, `BLG-FE-313`, `BLG-FE-314`, `BLG-QA-269`, `BLG-QA-270`, `BLG-FE-309`, `BLG-FE-321`, `BLG-FE-322` (≈ 7-11 days) |
| 4 — Speed and polish | ✅ v9.19 — shipped 2026-12-17 (`2026-12-10__release-v9.19`); `BLG-UX-20` shipped as a decision, its build is `BLG-BE-240` | `BLG-FE-315`, `BLG-FE-316`, `BLG-FE-317`, `BLG-OPS-221`, `BLG-FE-319`, `BLG-FEAT-102`, `BLG-UX-20`, `BLG-QA-272` (≈ 5-8 days) |
| Conditional — access remedy | ✅ v9.21 — built v9.20 (ST-09, PR #2405); switched on and every live check recorded 2026-12-29 (`2026-12-22__release-v9.21`, ST-26, PR #2505) | `BLG-SEC-46` decided (ST-05, `credential_policy.md` §1.1): `BLG-SEC-48` access control in front of the site and API (✅ v9.21); `BLG-SEC-49` `noindex` and robots.txt (✅ v9.19, shipped 2026-12-17); `BLG-OPS-234` (✅ v9.21, ST-27); `BLG-OPS-235` (✅ met at v9.20 ST-21) |

`BLG-UX-17` (chat opened from a trade) waits on the 2027-01-03 AI usage review (`BLG-GOV-382`), which decides whether chat is kept.

---

## v9.18 — Site Structure & Usability, Phase 4 (stages 1–2) and first-time-right (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-12-10
**Shipped version:** v9.18
**Cycle reference:** 2026-11-18__release-v9.18
**Verification report:** claude/cycles/2026-11-18__release-v9.18/verification_report.md
**Decision log reference:** DL-089 (roadmap rebalance `2026-11-18__scheduled` — Phase 4 brief adopted; committed 19 items to v9.18; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, the user in session, 2026-12-10)

*Carry-forward note:* the section's Programme plan table was not retired. It moved to `current_roadmap.md` §3 `### Programme plan — Site Structure & Usability, Phase 4 (DL-089)` (BLG-GOV-406), because stages 3–4 and the conditional access remedy have not shipped.

### Original Roadmap Entry

### v9.18 — Site Structure & Usability, Phase 4 (stages 1–2) and first-time-right (roadmap rebalance `2026-11-18__scheduled`, DL-089)

*Added by the rebalance, not by Release Planning: the release's full scope, capacity fit and story breakdown are set at `plan release v9.18`. The items below are committed to it.*

**Release focus:** the Product Owner adopted the 2026-11-17 re-review's target state (`docs/ux/site_structure_rereview_2026-11-17.md` §14) in whole as the brief for a **Site Structure & Usability, Phase 4** programme (`BLG-UX-21`, DL-089). The re-review's verdict: the app is "well organised but unexplained, unmeasured, over-featured where it matters least, and exposed". v9.18 takes its first two stages — **correct and safe** (access re-review, Level A accessibility failures, truthful alert copy, measurement before change) and **home page and review loop** (calm quiet day, one grace definition, a readable and linked weekly review, checks the system knows shown as status, rules-followed filtering, the two §14.2 navigation moves) — plus the core-loop measurement the Challenger asked for, and the first-time-right items the Product Owner directed on 2026-11-12.

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-GOV-422` — design gate data-source and worked-example checks | PO direction 2026-11-12; widen scope per the v9.17 `execution_state.json` process_note (`a207af77`) | P2 | S (~0.5d) |
| `BLG-QA-262` — unit-test pure frontend logic in CI | PO direction 2026-11-12 | P2 | M (~1–2d) |
| `BLG-QA-260` — axe "incomplete" contrast results fail the scan | PO direction 2026-11-12 (P3; committed here, so no separate override is needed for seating) | P3 | XS (<1h) |
| `BLG-FE-294` — "earnings unknown" instead of nothing | Accepted P2 found defect from v9.17 (closure Carry-Forward #2) | P2 | S (~0.5d) |
| `BLG-SEC-46` — re-review the accepted open-access risk | Phase 4 stage 1; its remedy decides whether Phase 4 needs a third release | P2 | S (~0.5d review) |
| `BLG-FE-311` — four mouse-only controls keyboard-operable | Phase 4 stage 1; Level A failure | P2 | S (~0.5-1 day) |
| `BLG-FE-312` — Exit dialog labels linked to inputs | Phase 4 stage 1; Level A failure on the most safety-critical form | P2 | XS (<1h) |
| `BLG-FE-318` — say Telegram, not email; show when an alert was not sent | Phase 4 stage 1; the one false statement on screen | P3 | S (~0.5 day) |
| `BLG-QA-271` — measure Core Web Vitals; update the performance budget | Phase 4 stage 1; measure before stage 4 changes | P3 | M (~1-2 days) |
| `BLG-UX-21` — `navigation.md` and `design_system.md` revisions | Phase 4 brief adopted (DL-089); the remaining scope, sequenced before `BLG-FE-323` | P3 | S (~0.5 day) |
| `BLG-UX-11` — quiet-day Dashboard as one line | Phase 4 stage 2 | P3 | M (~1-2 days) |
| `BLG-FE-308` — one grace definition across the Dashboard | Phase 4 stage 2 | P3 | S (~0.5 day) |
| `BLG-UX-15` — Weekly Digest as a readable weekly summary | Phase 4 stage 2 | P3 | S (~0.5-1 day) |
| `BLG-UX-12` — link the Weekly Digest figures to their pages | Phase 4 stage 2 | P3 | S (~0.5 day) |
| `BLG-UX-13` — "Plan this" on Today list New signals rows | Phase 4 stage 2 | P3 | XS (<1h) |
| `BLG-UX-19` — machine-checkable checklist items as automatic status | Phase 4 stage 2 | P3 | S (~0.5-1 day) |
| `BLG-FE-320` — filter Trade History and Journal by rules followed or broken | Phase 4 stage 2 | P3 | M (~1-2 days) |
| `BLG-FE-323` — Strategy Benchmark into Performance; Ticker Universe into Settings | Phase 4 stage 2 (filed this run); depends on `BLG-UX-21` | P3 | M (~1-1.5 days) |
| `BLG-FEAT-103` — measure the core loop; show this week's loop on the Weekly Digest | Filed this run (4 ideas, incl. the Challenger's "measure first"); measures Phase 4 as it ships | P3 | M (~2-3 days) |

Committed ≈ 12-20 days of the ~24–28-day band. Build-and-ship U-items for the §7.1 sustained-failure clause: `BLG-FE-311`, `BLG-FE-312`, `BLG-FE-318`, `BLG-FE-294`, `BLG-UX-11`, `BLG-FE-320`, `BLG-FE-323` (≥ 2 required). The rest of v9.18 is set by `plan release v9.18`; P2 work outside this section (for example `BLG-BE-223`, stock splits) is seated by the P1-then-P2 rule as usual.

<!-- roadmap-annotation-marker: RA:v9.18:2026-11-18__release-v9.18 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-11-18__release-v9.18
- Plan published: 2026-11-18
- Cycle folder: claude/cycles/2026-11-18__release-v9.18/
- Backlog slice: claude/cycles/2026-11-18__release-v9.18/stage4_backlog_slice.md
- Status at annotation: Committed
- All 19 committed items above are seated (40 stories, 27.95 days, 7 EPICs); `BLG-QA-260` by recorded Product Owner override
- Status at closure: ✅ Complete — all 40 stories merged across 7 EPICs (PRs #2307, #2309–#2314); all 19 committed items shipped, so Phase 4 stages 1 and 2 are done; first-time-right checks in place (`BLG-GOV-421` AC 3 open until after this closure); stock splits, live FX and one native-entry path (`BLG-BE-223`, `BLG-BE-213`, `BLG-BE-208`). Verified_with_deviations (12 accepted P2 follow-ups, incl. `BLG-SEC-48`/`BLG-SEC-49` from the `BLG-SEC-46` re-review; 2 P3 `DEV-*` accepted as-is). Shipped 2026-12-10 (post-ship closure `2026-11-18__release-v9.18`)

**Programme plan — Site Structure & Usability, Phase 4 (provisional — later stages are not committed by this section; each is seated by its own `plan release`, and a rebalance may revise it):**

| Stage | Provisional release | Items |
|-------|--------------------|-------|
| 1 — Correct and safe | ✅ v9.18 — shipped 2026-12-10 (`2026-11-18__release-v9.18`) | `BLG-SEC-46`, `BLG-FE-311`, `BLG-FE-312`, `BLG-FE-318`, `BLG-QA-271` |
| 2 — Home page and review loop | ✅ v9.18 — shipped 2026-12-10 (`2026-11-18__release-v9.18`) | `BLG-UX-21`, `BLG-UX-11`, `BLG-FE-308`, `BLG-UX-15`, `BLG-UX-12`, `BLG-UX-13`, `BLG-UX-19`, `BLG-FE-320`, `BLG-FE-323`; measured by `BLG-FEAT-103` |
| 3 — Clarity | v9.19 | `BLG-UX-14`, `BLG-UX-16`, `BLG-UX-18`, `BLG-FE-310`, `BLG-SPEC-240`, `BLG-FE-313`, `BLG-FE-314`, `BLG-QA-269`, `BLG-QA-270`, `BLG-FE-309`, `BLG-FE-321`, `BLG-FE-322` (≈ 7-11 days) |
| 4 — Speed and polish | v9.19 | `BLG-FE-315`, `BLG-FE-316`, `BLG-FE-317`, `BLG-OPS-221`, `BLG-FE-319`, `BLG-FEAT-102`, `BLG-UX-20`, `BLG-QA-272` (≈ 5-8 days) |
| Conditional — access remedy | v9.20 | `BLG-SEC-46` decided (ST-05, `credential_policy.md` §1.1): `BLG-SEC-48` access control in front of the site and API (v9.20); `BLG-SEC-49` `noindex` and robots.txt (v9.19) |

`BLG-UX-17` (chat opened from a trade) waits on the 2027-01-03 AI usage review (`BLG-GOV-382`), which decides whether chat is kept. When this section retires at v9.18 closure, `manage roadmap` STEP 5.2 carries the programme-plan table forward (BLG-GOV-406).

---

## Programme plan — Site Structure & Usability (DL-088)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (subsection carried forward from the v9.15 section)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-12-10
**Shipped version:** v9.15–v9.17 (Phases 1–3); close-out re-review done 2026-11-17, out of sprint
**Cycle reference:** 2026-11-03__release-v9.15, 2026-11-06__release-v9.16, 2026-11-11__release-v9.17
**Verification report:** the three cycles' `verification_report.md`; close-out `docs/ux/site_structure_rereview_2026-11-17.md`
**Decision log reference:** DL-088 (programme adopted); DL-089 (the close-out re-review's §14 adopted as the Phase 4 brief)
**Retirement confirmed by:** Product Owner (v9.17 acceptance, 2026-11-17; DL-089 adoption of the close-out, 2026-11-18)

### Original Roadmap Entry

### Programme plan — Site Structure & Usability (DL-088)

*Carried forward from the retired v9.15 Now-horizon section by `manage roadmap` (post-ship closure `2026-11-03__release-v9.15`, `roadmap_management_prompt.md` STEP 5.2, BLG-GOV-406). Retire this subsection to `roadmap_archive.md` when its last phase ships.*

**Programme plan (provisional — later phases are not committed by this section; each is seated by its own `plan release`, and a rebalance may revise it):**

| Phase | Provisional release | Items |
|-------|--------------------|-------|
| 1 — Integrity, vocabulary, specs | ✅ v9.15 — shipped 2026-11-06 (`2026-11-03__release-v9.15`) | `BLG-FE-244`–`249`, `BLG-FE-266`, `BLG-SPEC-214`–`216` (archived with the v9.15 section, `roadmap_archive.md` 2026-11-06) |
| 2 — Navigation, home page, entry flow, colour tokens | ✅ v9.16 — shipped 2026-11-11 (`2026-11-06__release-v9.16`) | `BLG-FE-250`, `251`, `252`, `253`, `254`, `255`, `256`, `264` (≈15.5 days); `BLG-FE-254`'s Stops moved group (TL-09/TL-10) waits on `BLG-BE-205` |
| 3 — Consolidation, Positions redesign, token sweep | ✅ v9.17 — shipped 2026-11-17 (`2026-11-11__release-v9.17`) | `BLG-FE-257`, `258`, `259`, `260`, `261`, `262`, `263`, `265` (≈20.5 days) |
| Close-out — first-principles UX re-review | ✅ done 2026-11-17, out of sprint (`docs/ux/site_structure_rereview_2026-11-17.md`; verdict confirmed; follow-ups `BLG-UX-11`, `BLG-FE-308`, `BLG-UX-12`, `BLG-UX-13`) | `BLG-UX-08` (gated on every other programme item; Head of UX & Design confirms or revises the 2026-11-03 verdict against its baseline metrics) |

`BLG-FE-54` (Arc 5 unified pre-entry gateway) keeps its Arc 5 gate; `BLG-FE-244` and `BLG-FE-255` deliver the ungated slices now (PO decision, DL-088). `BLG-FE-224`/`BLG-FE-242` are superseded by `BLG-FE-265` on completion unless shipped earlier.

---

## v9.15 — Committed items (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-11-06
**Shipped version:** v9.15
**Cycle reference:** 2026-11-03__release-v9.15
**Verification report:** claude/cycles/2026-11-03__release-v9.15/verification_report.md
**Decision log reference:** DL-088 (roadmap rebalance `2026-11-03__scheduled` — committed ten Site Structure & Usability Phase 1 items to v9.15; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, the user in session, 2026-11-06)

*Carry-forward note:* the section's Programme plan table was not retired. It moved to `current_roadmap.md` §3 `### Programme plan — Site Structure & Usability (DL-088)` (BLG-GOV-406), because Phases 2, 3 and the close-out have not shipped.

### Original Roadmap Entry

### v9.15 — Site Structure & Usability, Phase 1 (roadmap rebalance `2026-11-03__scheduled`, DL-088) — ✅ Complete — Shipped 2026-11-06 — cycle: 2026-11-03__release-v9.15

*Added by the rebalance, not by Release Planning: the release's full scope, capacity fit and story breakdown are set at `plan release v9.15`. The items below are committed to it.*

**Release focus:** this release opens the **Site Structure & Usability programme**, from the Head of UX & Design website review of 2026-11-03 (first-principles target vs the current site; IA verdict "modify substantially, don't redesign": keep the domain model, URLs and page content; regroup navigation by the trader's jobs, remove duplicate surfaces, fix vocabulary and onward links; redesign only the home page and the entry flow). Phase 1 closes the strategy-integrity and sizing gaps first, fixes the vocabulary, and writes the specs Phase 2 builds from.

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-FE-244` — pre-entry checks on every route into Trade Entry | STEP 8.0 Correctness Fast-Track: three entry routes skip the §4.2 checks (incl. §4.2.1 unknown regime). Strategy Rules & System Intent Owner confirmed §4.2 covers unplanned entries; display-only. | P1 | M (~2-3 days) |
| `BLG-FE-245` — Trade Entry FX pre-fill from the live rate, not 1.27 | STEP 8.0 Correctness Fast-Track: US sizing scales with FX² since `BLG-BE-190` (§4.1.3 v1.21); the fixed default distorts suggested size. | P1 | S (~0.5-1 day) |
| `BLG-FE-246` — one FX label on entry and exit | The same rate is labelled USD/GBP on entry and GBP/USD on exit. | P2 | S (~0.5 day) |
| `BLG-SPEC-214` — navigation spec v2 + glossary UI labels | Spec for Phase 2's sidebar, wayfinding and naming. | P2 | M (~2 days) |
| `BLG-FE-248` — one name per page and action | Seven pages carry different names across sidebar, heading and palette. Depends on `BLG-SPEC-214`. | P2 | S (~1 day) |
| `BLG-SPEC-215` — Dashboard "Today" action-list spec | Spec for Phase 2's home page redesign. | P2 | M (~2 days) |
| `BLG-SPEC-216` — single Journal area spec | Spec for Phase 3's journal merge (§13 confirmation inside). | P3 | M (~2 days) |
| `BLG-FE-247` — remove the legacy Dashboard route and duplicate palette entry | Quick win. | P3 | S (~0.5 day) |
| `BLG-FE-249` — browser-tab title per page | Quick win. | P3 | S (~0.5 day) |
| `BLG-FE-266` — version label, What's New heading, sidebar height | Quick win. | P3 | S (~0.5 day) |

Committed ≈ 11.5-13 days of the ~24–28-day band. The rest of v9.15 is set by `plan release v9.15` (closure carry-forward: weigh `BLG-FE-239`, `BLG-FE-240`, `BLG-FE-243`).

**Programme plan (provisional — later phases are not committed by this section; each is seated by its own `plan release`, and a rebalance may revise it):**

| Phase | Provisional release | Items |
|-------|--------------------|-------|
| 1 — Integrity, vocabulary, specs | v9.15 (this section) | as above |
| 2 — Navigation, home page, entry flow, colour tokens | v9.16 | `BLG-FE-250`, `251`, `252`, `253`, `254`, `255`, `256`, `264` (≈15.5 days) |
| 3 — Consolidation, Positions redesign, token sweep | v9.17 | `BLG-FE-257`, `258`, `259`, `260`, `261`, `262`, `263`, `265` (≈20.5 days) |
| Close-out — first-principles UX re-review | v9.18 | `BLG-UX-08` (gated on every other programme item; Head of UX & Design confirms or revises the 2026-11-03 verdict against its baseline metrics) |

`BLG-FE-54` (Arc 5 unified pre-entry gateway) keeps its Arc 5 gate; `BLG-FE-244` and `BLG-FE-255` deliver the ungated slices now (PO decision, DL-088). `BLG-FE-224`/`BLG-FE-242` are superseded by `BLG-FE-265` on completion unless shipped earlier.

---

## v9.13 — Committed items (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-10-29
**Shipped version:** v9.13
**Cycle reference:** 2026-10-16__release-v9.13
**Verification report:** claude/cycles/2026-10-16__release-v9.13/verification_report.md
**Decision log reference:** DL-086 (roadmap rebalance `2026-10-16__scheduled` — committed `BLG-FE-226`, `BLG-FE-227` and `BLG-BE-182` to v9.13; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, agent-mediated per §5.3)

### Original Roadmap Entry

### v9.13 — Committed items (roadmap rebalance `2026-10-16__scheduled`, DL-086) — ✅ Complete — Shipped 2026-10-29 — cycle: 2026-10-16__release-v9.13

*Added by the rebalance, not by Release Planning: the release's full scope, capacity fit and story breakdown are set at `plan release v9.13`. These three items are committed to it.*

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-FE-226` — Daily Position Monitor "confirm exits" opens the real exit flow (it calls a route that does not exist) | STEP 8.0 Production Correctness Fast-Track: since 2026-01-24 every Monitor exit confirmation has failed with a 405 and no message, so the home page's exit shortcut does nothing when §8.1/§8.2 say to exit. Also counts toward the §7.1 sustained-failure pull-forward (build-and-ship U-item). | P1 | S (~1-1.5 days) |
| `BLG-FE-227` — one shared exit-reason module; Trade Reflections badges and labels match stored values | §7.1 sustained-failure pull-forward (PO-committed build-and-ship U-item). Ungated. | P2 | S (~0.5-1 day) |
| `BLG-BE-182` — record `checklist_skipped` events; Red Flag Journal stops offering filters that can never match | §7.1 sustained-failure pull-forward and STEP 2.4 Product Value Alert pull-forward (PO-committed build-and-ship U-item). Ungated. | P2 | S (~1-1.5 days) |

---

## v9.12 — Committed items (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-10-15
**Shipped version:** v9.12
**Cycle reference:** 2026-10-12__release-v9.12
**Verification report:** claude/cycles/2026-10-12__release-v9.12/verification_report.md
**Decision log reference:** DL-085 (Product Owner direction 2026-10-12 — named v9.12 and committed `BLG-BE-162`; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, agent-mediated per §5.3)

### Original Roadmap Entry

### v9.12 — Committed items (Product Owner direction 2026-10-12, DL-085) — ✅ Complete — Shipped 2026-10-15 — cycle: 2026-10-12__release-v9.12

*Added by Product Owner direction at post-ship closure `2026-10-08__release-v9.11`, not by a rebalance or Release Planning. Its purpose is to name the next release so `plan release v9.12` can open without a scheduled rebalance. The release's full scope, capacity fit and story breakdown are set at `plan release v9.12`.*

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-BE-162` — journal summary returns HTTP 422 on UUID `trade_ids` | Condition of the v9.11 verification P1 acceptance (ST-02): stays P1 and is seated in v9.12. | P1 | see backlog item — ✅ Shipped as ST-01 (EPIC-01), 2026-10-15 |

---

## v9.11 — Committed items (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-10-12
**Shipped version:** v9.11
**Cycle reference:** 2026-10-08__release-v9.11
**Verification report:** claude/cycles/2026-10-08__release-v9.11/verification_report.md
**Decision log reference:** DL-084 (roadmap rebalance `2026-10-08__scheduled` — committed the four items; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, agent-mediated per §5.3)

### Original Roadmap Entry

### v9.11 — Committed items (roadmap rebalance `2026-10-08__scheduled`, DL-084) — ✅ Complete — Shipped 2026-10-12 — cycle: 2026-10-08__release-v9.11

*Added by the rebalance, not by Release Planning: the release's full scope, capacity fit and story breakdown are set at `plan release v9.11`. These four items are committed to it.*

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-BE-152` — post-trade debrief gets R achieved, the stop at exit and entry slippage | STEP 8.0 Production Correctness Fast-Track: the debrief cannot state R achieved and never reads the trailing stop at exit, and in production it told the user a correct profitable stop-out "contradicts the exit reason recorded in the system". | P1 | M (~1-2 days) |
| `BLG-BE-150` — verify all six AI features after the PR #1921 import fix; escaped-defect note | P1 escaped defect: every AI generation that reached the sampling hook failed from v9.4 until PR #1921. The debrief is verified; five features are not. | P1 | S (~0.5 day) |
| `BLG-FE-206` — Position Risk table: GBP entry-price label; grace stops shown as not enforced | §7.1 sustained-failure pull-forward (PO-committed build-and-ship U-item). Ungated. | P2 | S (~0.75-1 day) |
| `BLG-BE-154` — remove the ×1.38 US price fallback from `GET /portfolio`; flag stale prices | §7.1 sustained-failure pull-forward (PO-committed build-and-ship U-item). Ungated. | P2 | M (~1-1.5 days) |

---

## v9.10 — Committed items (Now horizon)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-10-07
**Shipped version:** v9.10
**Cycle reference:** 2026-10-06__release-v9.10
**Verification report:** claude/cycles/2026-10-06__release-v9.10/verification_report.md
**Decision log reference:** DL-083 (roadmap rebalance `2026-10-06__scheduled` — committed the three items; not a kill/defer decision)
**Retirement confirmed by:** Product Owner (acceptance recorded in `verification_report.md` §9, agent-mediated per §5.3)

### Original Roadmap Entry

### v9.10 — Committed items (roadmap rebalance `2026-10-06__scheduled`, DL-083) — ✅ Complete — Shipped 2026-10-07 — cycle: 2026-10-06__release-v9.10

*Added by the rebalance, not by Release Planning: the release's full scope, capacity fit and story breakdown are set at `plan release v9.10`. These three items are committed to it.*

**✅ Complete — 2026-10-07 — cycle `2026-10-06__release-v9.10`:** all three committed items shipped — `BLG-BE-138` (ST-01, PR #1915), `BLG-FE-193` (ST-06, PR #1916), `BLG-FE-198` (ST-08, PR #1916). Verified_with_deviations (2 P3-default QA-evidence deviations, neither on these three items). See `docs/product/changelog.md#v9.10`.

| Item | Why it is here | Priority | Effort |
|------|----------------|----------|--------|
| `BLG-BE-138` — one source for §11 stop parameters (on-load analyze path vs nightly job) | STEP 8.0 Production Correctness Fast-Track: the on-load stop path reads the user-editable settings row while the nightly job hard-codes 5×/2×, so a live stop can differ from `strategy_rules.md` §7.2. Live impact unverified (production settings row not readable from the governed environment) — checking it is the item's first AC. No PO safety override: stop levels feed exit decisions. | P1 | M (~3-5 days) |
| `BLG-FE-193` — stop-loss cell ATR/multiplier/recalculation-source display | §7.1 sustained-failure pull-forward (PO-committed build-and-ship U-item). Gate met: `BLG-BE-135` shipped v9.9. | P2 | M (~4-6 days) |
| `BLG-FE-198` — exit dialog pre-selects the known exit reason | §7.1 sustained-failure pull-forward (PO-committed build-and-ship U-item). Ungated. | P2 | S (~1 day) |

---

## PO-05 Lightweight Replay Mode (Arc 4 — Post-Trade Intelligence)

**Original roadmap location:** §5 Priority 3 — Horizon: Later (Arcs 3–6), Arc 4 — Post-Trade Intelligence table
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-09-28
**Shipped version:** v9.7
**Cycle reference:** 2026-09-23__release-v9.7
**Verification report:** claude/cycles/2026-09-23__release-v9.7/verification_report.md
**Decision log reference:** N/A — shipped via normal backlog-driven release planning (`BLG-FEAT-74`, §13 pre-clearance PASS `docs/product/decisions/po05_section13_preassessment.md`), not a roadmap rebalance kill/defer decision
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

|Feature                         |ID   |Effort|Gate / pre-condition                                                                           |
|---------------------------------|-----|------|-----------------------------------------------------------------------------------------------|
|Lightweight Replay Mode          |PO-05|VH    |Requires IT-06 (Alpaca paper trading) for US market; highest-value long-term validation feature|

---

## RA:Gated-carry-forward-2026-07-27 — SI-02 frontend & PO-05 Replay Mode (removed from Now horizon — not shipped, not killed; PO perennial-return disposition)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** Removed from active Now-horizon carry-forward (neither ✅ Complete nor ❌ Killed — both items remain open, un-scheduled items in `claude/backlog/backlog.md`)
**Retired from active roadmap:** 2026-07-27
**Shipped version:** N/A — not shipped
**Cycle reference:** 2026-07-24__release-v7.8 (disposition made at Release Planning STEP 1.4a Perennial-Return Check; actioned here per that cycle's own `current_roadmap.md` execution note directing `manage roadmap` to action the §3 removal)
**Verification report:** N/A
**Decision log reference:** `docs/product/decisions/decisions--2026-07-24__release-v7.8.md` (Product Owner, 2026-07-24) — "`BLG-FEAT-73` and `BLG-FEAT-74` excluded from v7.8 scope; PO disposition Option (b) — remove from horizon (per STEP 1.4a Perennial-Return Check, 2nd consecutive return for both)."
**Retirement confirmed by:** Product Owner (via `decisions--2026-07-24__release-v7.8.md`) — actioned by PMO Lead, manage roadmap STEP 11, post-ship closure 2026-07-27

**Note on this retirement class:** Neither item shipped nor was formally killed — both were named as an un-versioned Now-horizon carry-forward entry across two consecutive release-planning cycles (`2026-07-21__release-v7.7`, `2026-07-24__release-v7.8`) with no change in gate status (`BLG-FEAT-73`'s `BLG-GOV-107` SI-02 gate still NOT MET; `BLG-FEAT-74` still lacking §13 determinism pre-clearance). STEP 1.4a's Perennial-Return Check forced an explicit PO disposition at the 2nd consecutive return rather than allowing silent re-entry a 3rd time with no new facts — PO chose Option (b), remove from horizon. This is distinct from `RA:v7.7`'s partial retirement immediately above/below: that entry recorded 5 shipped items plus a decision to *re-add* these same 2 gated items as fresh carry-forward; this entry records the subsequent decision to stop re-adding them. Both items remain live, ordinary backlog items — nothing about their priority, effort, or content has changed. Either may return to a future Now-horizon section once its gate clears, via a normal `plan release` or `run roadmap` scoping decision.

### Original Roadmap Entry

### Gated carry-forward — SI-02 frontend & PO-05 Replay Mode

Re-added here 2026-07-24 (post-ship closure `2026-07-21__release-v7.7`, STEP 11 `manage roadmap`) after `RA:v7.7`'s partial retirement of the v7.7 label (5 of 7 named anchor items shipped and were retired to archive; these 2 items did not ship and remain active, un-versioned, pending their own gates).

| Feature | ID | Priority | Effort | Notes |
|---|---|---|---|---|
| SI-02 Behavioural Drift Detection — frontend build | BLG-FEAT-73 | P1 | M (~2 days) | Arc 5 flagship "tell me when I'm deviating from my own rules" feature — backend has shipped since v4.6, no UI exists. `[gate status unverified/unmet — release planning to confirm before accepting into scope]`: BLG-GOV-107's 3 gate conditions last confirmed NOT MET at `2026-07-21__release-v7.7` release planning (9th consecutive identical reading). Named as forward intent per `roadmap_prompt.md` LP-05; may not enter sprint planning until independently reconfirmed met. |
| PO-05 Lightweight Replay Mode | BLG-FEAT-74 | P2 | VH (>2 weeks) | Roadmap's "highest-value long-term validation feature" in Arc 4. `[gate status unverified/unmet — release planning to confirm before accepting into scope]`: requires a §13 determinism pre-clearance review (not yet run) before sprint planning begins. Effort (VH) exceeds this Now horizon's typical single-cycle sizing — Release Planning to confirm phasing or conditional/stretch scope. |

---

## RA:v7.7 — Strategy Intelligence Surfacing & Notification UX (partial — 5/7 named anchor items shipped; 2 remain gated and are carried forward, not retired)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (for the 5 items shipped this cycle — `BLG-FEAT-75`, `BLG-FE-114`, `BLG-FE-113`, `BLG-FE-120`, `BLG-FEAT-80`)
**Retired from active roadmap:** 2026-07-24
**Shipped version:** v7.7
**Cycle reference:** 2026-07-21__release-v7.7
**Verification report:** claude/cycles/2026-07-21__release-v7.7/verification_report.md
**Decision log reference:** DL-074 (roadmap formalization); `decisions--2026-07-21__release-v7.7.md` (scope exclusion rationale for BLG-FEAT-73/74)
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-24

**Note on partial retirement:** 2 of the 7 items named as v7.7 anchor scope (`BLG-FEAT-73` — SI-02 frontend build, `BLG-FEAT-74` — PO-05 Lightweight Replay Mode) were excluded from this cycle's firm scope at release planning time: `BLG-FEAT-73` remains blocked by the `BLG-GOV-107` SI-02 gate (NOT MET, 9th consecutive identical reading as of 2026-07-21); `BLG-FEAT-74` lacks a §13 determinism pre-clearance review on record. Neither is stale — both were freshly re-evaluated this cycle (see `decisions--2026-07-21__release-v7.7.md`). Rather than retiring them into this historical record as if excluded permanently, they have been re-added to `current_roadmap.md §3` as a fresh, un-versioned Now-horizon carry-forward entry, ready for a future `plan release` once their respective gates clear. This archive entry preserves the full 7-item section verbatim as the historical record of what this cycle's Now-horizon anchor contained and what it delivered. This is the same structural pattern as `RA:v7.2`, `RA:v7.3`, and `RA:v7.4` (BLG-GOV-240 precedent).

### Original Roadmap Entry

### v7.7 — Strategy Intelligence Surfacing & Notification UX

Anchored 2026-07-21 — formalizes a `plan release --version "v7.7"`-style scope-naming step out-of-band, per the established direct-write pattern (see `decision_log.md` DL-068, DL-071, DL-072, DL-073). Now horizon was empty pre-write (RA:v7.6 retired in full 2026-07-20, 8/8 items shipped, no carry-forward). A fully compliant `run roadmap --reason "scheduled"` path exists and was recommended first — bypassed by explicit PO/session direction.

| Feature | ID | Priority | Effort | Notes |
|---|---|---|---|---|
| SI-02 Behavioural Drift Detection — frontend build | BLG-FEAT-73 | P1 | M (~2 days) | Not shipped — `BLG-GOV-107` gate remains NOT MET (9th consecutive identical reading, 2026-07-21); carried forward, not retired |
| SI-04 Strategy Version Comparison | BLG-FEAT-75 | P2 | H (>5 days) | ✅ Complete — shipped v7.7, EPIC-01/ST-01, cycle 2026-07-21__release-v7.7 |
| PO-05 Lightweight Replay Mode | BLG-FEAT-74 | P2 | VH (>2 weeks) | Not shipped — §13 determinism pre-clearance review still not on record; carried forward, not retired |
| Consolidate notification/digest surfaces | BLG-FE-114 | P2 | M (~1–2 days) | ✅ Complete — shipped v7.7, EPIC-02/ST-02, cycle 2026-07-21__release-v7.7 |
| Confirm AiDailyBriefing light-theme rendering | BLG-FE-113 | P2 | XS–S | ✅ Complete — shipped v7.7, EPIC-03/ST-03, cycle 2026-07-21__release-v7.7 |
| Shared toast/notification primitive for alert-style UI | BLG-FE-120 | P2 | M | ✅ Complete — shipped v7.7, EPIC-04/ST-04, cycle 2026-07-21__release-v7.7 |
| Investigate a UX nudge to accelerate the SI-02 trade-count gate | BLG-FEAT-80 | P2 | M | ✅ Complete — shipped v7.7, EPIC-05/ST-05, cycle 2026-07-21__release-v7.7 |

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-21__release-v7.7
- Plan published: 2026-07-21
- Cycle folder: claude/cycles/2026-07-21__release-v7.7/
- Backlog slice: claude/cycles/2026-07-21__release-v7.7/stage4_backlog_slice.md
- Status at annotation: Committed
- Firm scope: 11 items (BLG-FEAT-75, BLG-FE-114, BLG-FE-113, BLG-FE-120, BLG-FEAT-80 + 6 capacity-fill items: BLG-OPS-108, BLG-GOV-28, BLG-QA-104, BLG-BE-63, BLG-OPS-110, BLG-QA-102). BLG-FEAT-73/BLG-FEAT-74 excluded this cycle (gate NOT MET / no §13 review — see decisions record).

---

## RA:v7.6 — PDF / Print-Friendly Export (full — 8/8 items shipped)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (all 8 items shipped this cycle — `BLG-FE-119`, `BLG-QA-112`, `BLG-FEAT-79`, `BLG-BE-65`, `BLG-QA-114`, `BLG-BE-62`, `BLG-FEAT-77`, `BLG-QA-69`)
**Retired from active roadmap:** 2026-07-20
**Shipped version:** v7.6
**Cycle reference:** 2026-07-20__release-v7.6
**Verification report:** claude/cycles/2026-07-20__release-v7.6/verification_report.md
**Decision log reference:** DL-072 (roadmap formalization), DL-073 (PO-directed capacity-fill expansion)
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-20

**Note (first full retirement of an out-of-band-formalized, single-anchor-then-expanded lineage):** Unlike RA:v7.5 (4 items scoped from the outset), this section began as a single-item anchor (`BLG-FE-119` alone) at formalization, then expanded to 8 items same-day via the DL-073 PO-directed capacity-fill bypass after the release plan had already published. All 8 shipped within the cycle — no items returned to backlog. §3 Now horizon is empty following this retirement; no carry-forward re-add.

### Original Roadmap Entry

### v7.6 — PDF / print-friendly export

<!-- roadmap-annotation-marker: RA:v7.6:2026-07-20__formalization -->

Anchored 2026-07-20 — formalizes the `plan release --version "v7.6"` scope-naming step out-of-band, per the established direct-write pattern (see `decision_log.md` DL-068, DL-071, DL-072). Unlike those precedents, the Now horizon was empty pre-write (RA:v7.5 retired in full 2026-07-20, 4/4 items shipped, no carry-forward) — this write selects a new anchor item from the backlog rather than relabelling an existing carried-forward set. A fully compliant `run roadmap --reason "scheduled"` path exists for this exact scenario and was recommended first; bypassed by explicit PO/session direction.

| Feature | ID | Effort | Notes |
|---|---|---|---|
| PDF / print-friendly export | BLG-FE-119 | M | ✅ Complete — shipped v7.6, EPIC-01/ST-01, cycle 2026-07-20__release-v7.6 |
| Regression suite baseline update | BLG-QA-112 | S | ✅ Complete — shipped v7.6, EPIC-02/ST-02, cycle 2026-07-20__release-v7.6 |
| P&L export reconciliation | BLG-FEAT-79 | M | ✅ Complete — shipped v7.6, EPIC-03/ST-03, cycle 2026-07-20__release-v7.6 |
| Error-response envelope standardisation | BLG-BE-65 | M | ✅ Complete — shipped v7.6, EPIC-04/ST-04, cycle 2026-07-20__release-v7.6 |
| OpenAPI-derived fixture library | BLG-QA-114 | M | ✅ Complete — shipped v7.6, EPIC-05/ST-05, cycle 2026-07-20__release-v7.6 |
| Idempotent batch-job pattern audit | BLG-BE-62 | M | ✅ Complete — shipped v7.6, EPIC-06/ST-06, cycle 2026-07-20__release-v7.6 |
| Consolidated monthly AI cost view | BLG-FEAT-77 | M | ✅ Complete — shipped v7.6, EPIC-07/ST-07, cycle 2026-07-20__release-v7.6 |
| Ticker/market input sanitisation regression suite | BLG-QA-69 | M | ✅ Complete — shipped v7.6, EPIC-08/ST-08, cycle 2026-07-20__release-v7.6 |

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-20__release-v7.6
- Plan published: 2026-07-20
- Cycle folder: claude/cycles/2026-07-20__release-v7.6/
- Backlog slice: claude/cycles/2026-07-20__release-v7.6/stage4_backlog_slice.md
- Status at annotation: Committed

---

## RA:v7.5 — UI Feature Expansion Continuation (full — 4/4 items shipped as implementations)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (all 4 items shipped this cycle — `BLG-FE-115`, `BLG-FE-116`, `BLG-FE-117`, `BLG-FE-118`)
**Retired from active roadmap:** 2026-07-20
**Shipped version:** v7.5
**Cycle reference:** 2026-07-17__release-v7.5
**Verification report:** claude/cycles/2026-07-17__release-v7.5/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-20

**Note (first full retirement in this lineage since RA:v7.1):** Unlike RA:v7.2/v7.3/v7.4 (each a partial retirement with unblocked-but-unshipped items re-added as a fresh carry-forward entry), all 4 items named in this Now-horizon section shipped as complete implementations this cycle — Design Gate PASSed for all four (closing RISK-01), and the v7.4 structural fix (design-artefact production sequenced as a precursor step, not in-sprint work) held. §3 Now horizon is empty following this retirement; no carry-forward re-add.

### Original Roadmap Entry

### v7.5 — UI Feature Expansion continuation — ✅ Complete (full — see note above) — Shipped 2026-07-20 — cycle: 2026-07-17__release-v7.5

Anchored `2026-07-17` — formalizes the `plan release --version "v7.5"` scope-naming step out-of-band, per the established direct-write pattern (see `decision_log.md` DL-068, DL-071). Unlike the DL-068 precedent, a compliant path now exists (`roadmap_prompt.md` v9.2 STEP 8.1 condition 1b fires on a non-empty-but-unversioned Now horizon via `run roadmap`, closing `BLG-GOV-240`) — this write bypasses that path by explicit PO/session direction, not because no path exists.

Re-added here 2026-07-17 (post-ship closure `2026-07-17__release-v7.4`, STEP 11 `manage roadmap`) after `RA:v7.4`'s partial retirement of the v7.4 label (the readiness-bundle item, `BLG-SPEC-95`, shipped and was retired to archive; these 4 implementation items did not ship and remain active). All 4 items' pre-implementation readiness passes (`BLG-SPEC-91/92/93/94`, v7.3) and the consolidated v7.4 readiness bundle (`BLG-SPEC-95`) are complete — `cmdk`/`react-day-picker` added to `package.json`, both §13 pre-checks PASS (RISK-03 `BLG-FE-116`, RISK-04 `BLG-FE-117`; RISK-05 `BLG-FE-115`/`BLG-FE-118` confirmed PASS at v7.4 Design Gate). No implementation shipped in v7.4 — `AMD-20260717-01` removed all 4 from that cycle's sprint scope pre-seal (Design Gate blocked, no approved design artefact existed or could exist in time). Named as v7.5 anchor scope; firmness and effort to be confirmed at `plan release --version "v7.5"`, subject to a fresh Design Gate pass once real design artefacts exist.

| Feature | ID | Effort | Notes |
|---|---|---|---|
| Command palette | BLG-FE-115 | — | ✅ Complete — shipped v7.5, EPIC-01/ST-01, cycle 2026-07-17__release-v7.5 |
| Custom price alerts | BLG-FE-116 | — | ✅ Complete — shipped v7.5, EPIC-02/ST-02, cycle 2026-07-17__release-v7.5 |
| Bulk actions | BLG-FE-117 | — | ✅ Complete — shipped v7.5, EPIC-03/ST-03, cycle 2026-07-17__release-v7.5 |
| Saved filters / calendar view | BLG-FE-118 | — | ✅ Complete — shipped v7.5, EPIC-04/ST-04, cycle 2026-07-17__release-v7.5 |

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-17__release-v7.5
- Plan published: 2026-07-17
- Cycle folder: claude/cycles/2026-07-17__release-v7.5/
- Backlog slice: claude/cycles/2026-07-17__release-v7.5/stage4_backlog_slice.md
- Status at annotation: Committed
- All 4 items conditional pending Design Gate (RISK-01) — `run design-gate --cycle 2026-07-17__release-v7.5` required before Sprint Planning seals. (Design Gate subsequently PASSed for all four; see `design_gate.md`.)

---

## RA:v7.4 — UI Feature Expansion Readiness Pass (partial — 1/1 amended-scope item; 4 implementation items remain unblocked and are carried forward, not retired)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (for the readiness-bundle item shipped this cycle — `BLG-SPEC-95`)
**Retired from active roadmap:** 2026-07-17
**Shipped version:** v7.4
**Cycle reference:** 2026-07-17__release-v7.4
**Verification report:** claude/cycles/2026-07-17__release-v7.4/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-17

### Original Roadmap Entry

v7.4 — UI Feature Expansion (Command Palette, Alerts, Bulk Actions, Saved Filters). Formally version-labelled 2026-07-17 (roadmap rebalance `2026-07-17__scheduled`, STEP 8.1 Option (a)). `AMD-20260717-01` removed ST-02/03/04/05 (`BLG-FE-115/116/117/118`) from sprint scope pre-seal — Design Gate blocked, no approved design artefact existed or could exist in time, since the release plan had sequenced their own design work as in-sprint output of ST-01. Only EPIC-01/ST-01 (`BLG-SPEC-95` — v7.4 UI-heavy release readiness bundle: dependency pre-flight for `cmdk`/`react-day-picker`, UX specs for saved-filters empty state and bulk-actions confirmation/undo-window modal, command-palette keyboard-navigation design review, Playwright visual-regression baseline scope, command-palette analytics event schema, regression-suite CI tagging scheme) was in scope for execution and shipped. 1/1 amended-scope story shipped, zero deviations (1 forward-looking backlog item filed, `BLG-FE-122`). `BLG-FE-115/116/117/118` remain unblocked (readiness passes complete, §13 pre-checks PASS where applicable — RISK-05 confirmed PASS for `BLG-FE-115`/`BLG-FE-118` at v7.4 Design Gate) and are carried forward as active roadmap scope for a future release, subject to a fresh Design Gate pass once real design artefacts exist.

---

## RA:v7.3 — Dashboard/Trade-Plan/Navigation UX Continuation (partial — 3/7 items shipped as features; 4 shipped as readiness passes only, carried forward as a fresh Now-horizon entry)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (for the 3 items shipped as features this cycle — `BLG-FE-109`, `BLG-FE-110`, `BLG-FE-111`)
**Retired from active roadmap:** 2026-07-16
**Shipped version:** v7.3
**Cycle reference:** 2026-07-16__release-v7.3
**Verification report:** claude/cycles/2026-07-16__release-v7.3/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-16

**Note on partial retirement (second occurrence of this pattern, after RA:v7.2):** 4 of the 7 items in this Now-horizon section (`BLG-FE-115`, `BLG-FE-116`, `BLG-FE-117`, `BLG-FE-118`) are still unbuilt — only their pre-implementation readiness passes (`BLG-SPEC-91/92/93/94`, tracked as separate backlog items) shipped this cycle, clearing each item's own blocking gate (including two §13 pre-checks, both PASS: RISK-03 for `BLG-FE-116`, RISK-04 for `BLG-FE-117`). Rather than retiring them into this historical record as if the features themselves shipped, they have been re-added to `current_roadmap.md §3` as a fresh, un-versioned Now-horizon carry-forward entry — ready for the next `plan release` to scope them into v7.4. This archive entry preserves the full 7-item section verbatim as the historical record of what this cycle's Now-horizon anchor contained and what it delivered. This is the same structural pattern as `RA:v7.2` (BLG-GOV-240, not yet resolved).

### Original Roadmap Entry

### v7.3 — Dashboard/Trade-Plan/Navigation UX continuation — ✅ Complete (partial — see note above) — Shipped 2026-07-16 — cycle: 2026-07-16__release-v7.3

Anchored `2026-07-16` — formalizes the PO scope-naming decision recorded at roadmap rebalance `2026-07-16__scheduled` (see `decision_log.md` DL-068). This section completes that decision's write step out-of-band: `roadmap_prompt.md` STEP 8.1 (Empty Now Horizon Gate) did not fire that cycle because condition 1 (empty Now horizon) was false — 3 items were already carried, unversioned, from v7.2's partial retirement — so the engine's own Option (a)/(b) mechanism had no path to formally version-label them. Flagged as a governance-gap backlog item (`BLG-GOV-240`) for a future process fix.

The first 3 items were originally anchored at roadmap rebalance `2026-07-15__scheduled` (STEP 8.1, Option (a)) as part of an 8-item v7.2 Now-horizon section; 5 of the 8 (pre-implementation readiness/audit passes) shipped in cycle `2026-07-15__release-v7.2` and were retired (see `roadmap_archive.md` RA:v7.2). These 3 UX implementation items were sequencing-gated on those readiness passes; both gate conditions closed 2026-07-15, so all three were unblocked and carried forward, un-versioned, until this section named them under v7.3. The remaining 4 items are newly-filed P1 build-and-ship-shaped U-items named by the PO at `2026-07-16__scheduled` as part of the same anchor scope (STEP 2.4 Product Value Alert / STEP 7.1 Skill-Silo Alert response).

| Feature | ID | Effort | Notes |
|---|---|---|---|
| Trade-plan-to-execution linkage UX ("Start Trade from Plan") | BLG-FE-109 | M (~1–2 days) | ✅ Complete — shipped 2026-07-16, cycle 2026-07-16__release-v7.3 (ST-01) |
| Dashboard empty/first-run state coverage | BLG-FE-110 | S–M (~0.5–1 day) | ✅ Complete — shipped 2026-07-16, cycle 2026-07-16__release-v7.3 (ST-02) |
| Dashboard briefing visual hierarchy | BLG-FE-111 | S (~0.5 day) | ✅ Complete — shipped 2026-07-16, cycle 2026-07-16__release-v7.3 (ST-03) |
| Command palette | BLG-FE-115 | — | P1; readiness pass BLG-SPEC-91 shipped 2026-07-16 (v7.3) — `cmdk` flagged missing from `package.json` as an implementation-time blocker; carried to next release planning |
| Custom price alerts | BLG-FE-116 | — | P1; readiness pass BLG-SPEC-92 shipped 2026-07-16 (v7.3) — §13 pre-check PASSED (RISK-03 cleared); carried to next release planning |
| Bulk actions | BLG-FE-117 | — | P1; readiness pass BLG-SPEC-93 shipped 2026-07-16 (v7.3) — §13 pre-check PASSED (RISK-04 cleared); carried to next release planning |
| Saved filters / calendar view | BLG-FE-118 | — | P1; readiness pass BLG-SPEC-94 shipped 2026-07-16 (v7.3) — `react-day-picker` flagged missing from `package.json`; carried to next release planning |

---

## RA:v7.2 — Dashboard & Trade-Plan UX Hardening (partial — 5/8 items shipped; 3 carried forward as a fresh Now-horizon entry)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete (for the 5 items shipped this cycle — `BLG-FE-55`, `BLG-SPEC-89`, `BLG-SPEC-90`, `BLG-FE-112`, `BLG-QA-111`)
**Retired from active roadmap:** 2026-07-15
**Shipped version:** v7.2
**Cycle reference:** 2026-07-15__release-v7.2
**Verification report:** claude/cycles/2026-07-15__release-v7.2/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-15

**Note on partial retirement (first occurrence of this pattern):** 3 of the 8 items originally anchored to this Now-horizon section (`BLG-FE-109`, `BLG-FE-110`, `BLG-FE-111`) were sequencing-gated on the 2 `BLG-SPEC-*` readiness passes below and did not enter this cycle's sprint execution scope (`deferred_at_planning`, per `sprint_backlog.md`). Both gate conditions closed this cycle, so all three are now unblocked. Rather than retiring them into this historical record as if they shipped, they have been re-added to `current_roadmap.md §3` as a fresh, un-versioned Now-horizon carry-forward entry — ready for the next `plan release` to scope them into a release. This archive entry preserves the original 8-item section verbatim as the historical record of what this cycle's Now-horizon anchor contained and what it delivered.

### Original Roadmap Entry

### v7.2 — Dashboard & Trade-Plan UX Hardening — ✅ Complete — Shipped 2026-07-15 — cycle: 2026-07-15__release-v7.2

Added at roadmap rebalance `2026-07-15__scheduled` (STEP 8.1, Option (a)), anchored by 5 P1 items added ad hoc in the session immediately preceding this cycle plus 4 supporting readiness-pass items filed this cycle. Recommended sequencing: `BLG-FE-55` first (mobile responsiveness assessment — findings may affect all four UX items below), per accepted STEP 8 advisory.

Sprint execution cleared the 5 pre-implementation/readiness items this cycle (`BLG-FE-55`, `BLG-SPEC-89`, `BLG-SPEC-90`, `BLG-FE-112`, `BLG-QA-111`). The 3 UX implementation items (`BLG-FE-109`, `BLG-FE-110`, `BLG-FE-111`) were sequencing-gated on those readiness passes; both gate conditions are now satisfied and all three are unblocked and carried forward, ready for the next release planning cycle.

| Feature | ID | Effort | Notes |
|---|---|---|---|
| Mobile responsiveness baseline assessment | BLG-FE-55 | M (~1–2 days) | ✅ Complete — shipped 2026-07-15 (ST-01) |
| Trade-plan-to-execution linkage UX ("Start Trade from Plan") | BLG-FE-109 | M (~1–2 days) | P1; unblocked (BLG-SPEC-89 readiness pass complete) — carried to next release planning |
| Dashboard empty/first-run state coverage | BLG-FE-110 | S–M (~0.5–1 day) | P1; unblocked (BLG-SPEC-90 readiness pass complete) — carried to next release planning |
| Dashboard briefing visual hierarchy | BLG-FE-111 | S (~0.5 day) | P1; unblocked (BLG-SPEC-90 readiness pass complete) — carried to next release planning |
| Notification/digest surface consolidation review | BLG-FE-112 | M (~1–2 days, audit only) | ✅ Complete — shipped 2026-07-15 (ST-07); consolidation recommended, implementation to be scoped as a follow-up |
| BLG-FE-109 pre-implementation readiness pass | BLG-SPEC-89 | M (~2-3 days) | ✅ Complete — shipped 2026-07-15 (ST-02) |
| BLG-FE-110/111 pre-implementation spec & instrumentation pass | BLG-SPEC-90 | S-M (~1-2 days) | ✅ Complete — shipped 2026-07-15 (ST-04) |
| Combined design review + shared Playwright suite plan | BLG-QA-111 | S (~0.5-1 day) | ✅ Complete — shipped 2026-07-15 (ST-08) |

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-15__release-v7.2
- Plan published: 2026-07-15
- Cycle folder: claude/cycles/2026-07-15__release-v7.2/
- Backlog slice: claude/cycles/2026-07-15__release-v7.2/stage4_backlog_slice.md
- Status at annotation: Committed

---

## RA:v7.1 — Nightly Backtest Data Integrity

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-14
**Shipped version:** v7.1
**Cycle reference:** 2026-07-14__release-v7.1
**Verification report:** claude/cycles/2026-07-14__release-v7.1/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-14

### Original Roadmap Entry

### v7.1 — Nightly Backtest Data Integrity (scoping opened 2026-07-13, roadmap rebalance 2026-07-13__scheduled) — ✅ Complete — Shipped 2026-07-14 — cycle: 2026-07-14__release-v7.1

Named via **STEP 8.0 Production Correctness Fast-Track** — the first fast-track promotion recorded in this engine's run history. Two fresh P1 correctness bugs were found feeding the user-visible Strategy Benchmark page's backtest-vs-actual comparison (`docs/specs/frontend/pages/strategy_benchmark.md`), and per the hard rule ("must appear in the Now horizon for the next release before any governance, pre-planning, or debt items") are named directly rather than left to `plan release` to discover:

| ID | Title | Priority | Status |
|----|-------|----------|--------|
| `BLG-BE-59` | Gate nightly backtest ticker eligibility on `ticker_universe.created_at` (point-in-time integrity) | P1 | ✅ Complete — Mandatory anchor, Production Correctness Fast-Track — shipped v7.1 (ST-01) |
| `BLG-BE-60` | Nightly backtest `total_pnl_gbp` not reproducible night-to-night with zero exits | P1 | ✅ Complete — Mandatory anchor, Production Correctness Fast-Track — shipped v7.1 (ST-02) |
| `BLG-FE-107` | Table View RISK OFF badge colour/label diverges from canonical spec | P2 | ✅ Complete — shipped v7.1 (ST-03), closes DEV-EPIC01-ST05-01 |

This resolves the STEP 8.1 Empty Now Horizon Gate via **Option (a)** — see `run_manifest.md` STEP 8.1 for full rationale. Full item detail: `claude/backlog/backlog.md`. Scope will be formalised at the next `plan release` invocation.

<!-- roadmap-annotation-marker: RA:v7.1:2026-07-14__release-v7.1 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-14__release-v7.1
- Plan published: 2026-07-14
- Cycle folder: claude/cycles/2026-07-14__release-v7.1/
- Backlog slice: claude/cycles/2026-07-14__release-v7.1/stage4_backlog_slice.md
- Status at annotation: Committed

**Verified:** 2026-07-14 (post-ship closure 2026-07-14__release-v7.1) — verification report: `claude/cycles/2026-07-14__release-v7.1/verification_report.md`. Full v7.1 scope (7 stories, 3 EPICs) delivered; 1 P2 deviation closed (DEV-EPIC01-ST05-01, resolved by ST-03); 1 new P3 deviation accepted (DEV-REPORTS-ST06-01, BLG-SPEC-87, target TBD); see `docs/product/changelog.md#v7.1`.

---

## RA:v7.0 — Positions Grid View Parity, Carryover Fixes & Feature Enhancements

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-13
**Shipped version:** v7.0
**Cycle reference:** 2026-07-12__release-v7.0
**Verification report:** claude/cycles/2026-07-12__release-v7.0/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-13

### Original Roadmap Entry

**v6.9** — On-Demand Compliance Recheck & Overnight Gap Risk Flag — ✅ Complete — Shipped 2026-07-10 — cycle: 2026-07-10__release-v6.9
**Next planned release:** v7.0 — Positions Grid View Parity, Carryover Fixes & Feature Enhancements — Planning — cycle: 2026-07-12__release-v7.0

<!-- roadmap-annotation-marker: RA:v7.0:2026-07-12__release-v7.0 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-12__release-v7.0
- Plan published: 2026-07-12
- Cycle folder: claude/cycles/2026-07-12__release-v7.0/
- Backlog slice: claude/cycles/2026-07-12__release-v7.0/stage4_backlog_slice.md
- Status at annotation: Committed
- Scope: EPIC-01 (Positions Grid View Parity), EPIC-02 (v6.9 Carryover Fixes & Reconciliation), EPIC-03 (User-Facing Feature Enhancements) — 15 stories, both named mandatory Product Value Alert pull-forwards (`BLG-FE-102`, `BLG-FE-97`) included

**Verified:** 2026-07-13 (post-ship closure 2026-07-12__release-v7.0) — verification report: `claude/cycles/2026-07-12__release-v7.0/verification_report.md`. Full v7.0 scope (15 stories, 3 EPICs) delivered; 1 P2 deviation accepted (DEV-EPIC01-ST05-01, BLG-FE-107, target v7.1); see `docs/product/changelog.md#v7.0`.

---

## RA:v6.9 — On-Demand Compliance Recheck & Overnight Gap Risk Flag

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-10
**Shipped version:** v6.9
**Cycle reference:** 2026-07-10__release-v6.9
**Verification report:** claude/cycles/2026-07-10__release-v6.9/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-10

### Original Roadmap Entry

**v6.8** — Production Correctness, Value Pull-Forward & Debt Clearance — ✅ Complete — Shipped 2026-07-09 — cycle: 2026-07-08__release-v6.8
**Next planned release:** v6.9 — scope TBD, deferred to `plan release v6.9` (STEP 8.1 Option (b), roadmap rebalance 2026-07-10__scheduled, DL-063)

<!-- roadmap-annotation-marker: RA:v6.9:2026-07-10__release-v6.9 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-10__release-v6.9
- Plan published: 2026-07-10
- Cycle folder: claude/cycles/2026-07-10__release-v6.9/
- Backlog slice: claude/cycles/2026-07-10__release-v6.9/stage4_backlog_slice.md
- Status at annotation: Committed
- Scope: EPIC-01 (`BLG-FEAT-64`), EPIC-02 (`BLG-FEAT-65`) — both named mandatory Product Value Alert pull-forwards

**Verified:** 2026-07-10 (post-ship closure 2026-07-10__release-v6.9) — verification report: `claude/cycles/2026-07-10__release-v6.9/verification_report.md`. Full v6.9 scope (2 stories, 2 EPICs — on-demand SI-01 compliance recheck + overnight/weekend gap risk flag, both mandatory Product Value Alert pull-forwards) delivered; see `docs/product/changelog.md#v6.9`.

---

## RA:v6.8 — Production Correctness, Value Pull-Forward & Debt Clearance

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-09
**Shipped version:** v6.8
**Cycle reference:** 2026-07-08__release-v6.8
**Verification report:** claude/cycles/2026-07-08__release-v6.8/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-09

### Original Roadmap Entry

**v6.7** — Contrast Remediation & Governance Hardening — ✅ Complete — Shipped 2026-07-08 — cycle: 2026-07-06__release-v6.7
**Next planned release:** v6.8 — Production Correctness, Value Pull-Forward & Debt Clearance — In Planning — cycle: 2026-07-08__release-v6.8

<!-- roadmap-annotation-marker: RA:v6.8:2026-07-08__release-v6.8 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-08__release-v6.8
- Plan published: 2026-07-08
- Cycle folder: claude/cycles/2026-07-08__release-v6.8/
- Backlog slice: claude/cycles/2026-07-08__release-v6.8/stage4_backlog_slice.md
- Status at annotation: Validated

**Verified:** 2026-07-09 (post-ship closure 2026-07-08__release-v6.8) — verification report: `claude/cycles/2026-07-08__release-v6.8/verification_report.md`. Full v6.8 scope (17 stories, 3 EPICs — production correctness & security fixes, both mandatory Product Value Alert pull-forwards, spec/QA/governance debt clearance) delivered; see `docs/product/changelog.md#v6.8`.

---

## RA:v6.7 — Contrast Remediation & Governance Hardening

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-08
**Shipped version:** v6.7
**Cycle reference:** 2026-07-06__release-v6.7
**Verification report:** claude/cycles/2026-07-06__release-v6.7/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-08

### Original Roadmap Entry

**v6.6** — UX & QA Debt Clearance — ✅ Complete — Shipped 2026-07-06 — cycle: 2026-07-04__release-v6.6
**Next planned release:** v6.7 — Contrast Remediation & Governance Hardening — Planning

<!-- roadmap-annotation-marker: RA:v6.7:2026-07-06__release-v6.7 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-06__release-v6.7
- Plan published: 2026-07-06
- Cycle folder: claude/cycles/2026-07-06__release-v6.7/
- Backlog slice: claude/cycles/2026-07-06__release-v6.7/stage4_backlog_slice.md
- Status at annotation: Validated

**Verified:** 2026-07-08 (post-ship closure 2026-07-06__release-v6.7) — verification report: `claude/cycles/2026-07-06__release-v6.7/verification_report.md`. Full v6.7 scope (7 stories, 2 EPICs — dark-theme secondary-text contrast fix, light-theme companion pairing, shared secondary-text design token; full AUD-2026-07-06 governance-hardening bundle) delivered; see `docs/product/changelog.md#v6.7`.

---

## RA:v6.6 — UX & QA Debt Clearance

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-06
**Shipped version:** v6.6
**Cycle reference:** 2026-07-04__release-v6.6
**Verification report:** claude/cycles/2026-07-04__release-v6.6/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-06

### Original Roadmap Entry

**v6.5** — Audit Debt Clearance, Backlog Debt Clearance & AI Thesis Feedback Loop — ✅ Complete — Shipped 2026-07-03 — cycle: 2026-07-02__release-v6.5
**Next planned release:** v6.6 — UX & QA Debt Clearance — 📋 Planning

<!-- roadmap-annotation-marker: RA:v6.6:2026-07-04__release-v6.6 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-04__release-v6.6
- Plan published: 2026-07-04
- Cycle folder: claude/cycles/2026-07-04__release-v6.6/
- Backlog slice: claude/cycles/2026-07-04__release-v6.6/stage4_backlog_slice.md
- Status at annotation: Committed

**Verified:** 2026-07-06 (post-ship closure 2026-07-04__release-v6.6) — verification report: `claude/cycles/2026-07-04__release-v6.6/verification_report.md`. Full v6.6 scope (4 stories, 2 EPICs — systematic WCAG-AA contrast audit sweep (findings-only), Red Flag Journal filter-state persistence, backlog-ID collision cleanup, `_DB_STUB_FUNCTIONS` AST-scan derivation) delivered; see `docs/product/changelog.md#v6.6`.

---

## RA:v6.5 — Audit Debt Clearance, Backlog Debt Clearance & AI Thesis Feedback Loop

**Original roadmap location:** §1 Current Version
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-03
**Shipped version:** v6.5
**Cycle reference:** 2026-07-02__release-v6.5
**Verification report:** claude/cycles/2026-07-02__release-v6.5/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-03

### Original Roadmap Entry

**v6.4** — Audit Remediation, Security Hardening & Strategy Benchmark Enhancement — ✅ Shipped 2026-07-02 — cycle: 2026-07-02__release-v6.4
**Next planned release:** v6.5 — Audit Debt Clearance, Backlog Debt Clearance & AI Thesis Feedback Loop — cycle: 2026-07-02__release-v6.5

<!-- roadmap-annotation-marker: RA:v6.5:2026-07-02__release-v6.5 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-02__release-v6.5
- Plan published: 2026-07-02
- Cycle folder: claude/cycles/2026-07-02__release-v6.5/
- Backlog slice: claude/cycles/2026-07-02__release-v6.5/stage4_backlog_slice.md
- Status at annotation: Committed

**Verified:** 2026-07-03 (post-ship closure 2026-07-02__release-v6.5) — verification report: `claude/cycles/2026-07-02__release-v6.5/verification_report.md`. Full v6.5 scope (8 stories, 3 EPICs — AUD-2026-07-01 governance/lifecycle debt clearance, backlog debt clearance (api_performance_baseline.md registration + Playwright coverage + signals_scenarios.md review), Claude thesis feedback mechanism + adoption rate metric) delivered; see `docs/product/changelog.md#v6.5`.

---

## RA:v6.4 — Production Correctness Fast-Track (Audit Remediation, Security Hardening & Strategy Benchmark Enhancement)

**Original roadmap location:** §1 Current Version / §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-07-02
**Shipped version:** v6.4
**Cycle reference:** 2026-07-02__release-v6.4
**Verification report:** claude/cycles/2026-07-02__release-v6.4/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-07-02

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v6.4:2026-07-02__release-v6.4 -->

### v6.4 — Production Correctness Fast-Track — ✅ Complete — Shipped 2026-07-02 — cycle: 2026-07-02__release-v6.4

**Added:** 2026-07-01 (roadmap rebalance 2026-07-01__scheduled — STEP 8.0 mandatory fast-track)

| BLG ID | Title | Priority | Effort | Type | Status |
|--------|-------|----------|--------|------|--------|
| BLG-BE-40 | Signal generation reads deprecated `tickers` table instead of `ticker_universe` | P1 | XS | D | ✅ Shipped |

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-07-02__release-v6.4
- Plan published: 2026-07-02
- Cycle folder: claude/cycles/2026-07-02__release-v6.4/
- Backlog slice: claude/cycles/2026-07-02__release-v6.4/stage4_backlog_slice.md
- Status at annotation: Committed

**Verified:** 2026-07-02 (post-ship closure 2026-07-02__release-v6.4) — verification report: `claude/cycles/2026-07-02__release-v6.4/verification_report.md`. Full v6.4 scope (13 stories, 3 EPICs — production correctness, AI security hardening, AUD-2026-07-01 lifecycle-audit remediation, Strategy Benchmark Open Positions panel, UX/QA polish) delivered; see `docs/product/changelog.md#v6.4`.

---

## RA:v6.3 — Strategy Benchmark, AI Security & Quality Infrastructure

**Original roadmap location:** §1 Current Version / §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-30
**Shipped version:** v6.3
**Cycle reference:** 2026-06-26__release-v6.3
**Verification report:** claude/cycles/2026-06-26__release-v6.3/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-30

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v6.3:2026-06-26__release-v6.3 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-06-26__release-v6.3
- Plan published: 2026-06-26
- Cycle folder: claude/cycles/2026-06-26__release-v6.3/
- Backlog slice: claude/cycles/2026-06-26__release-v6.3/stage4_backlog_slice.md
- Status at annotation: Shipped 2026-06-30 (cycle 2026-06-26__release-v6.3)

---

## RA:v6.2 — Production Strategy Parity & AI Intelligence

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (v[TBD] section)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-25
**Shipped version:** v6.2
**Cycle reference:** 2026-06-24__release-v6.2
**Verification report:** claude/cycles/2026-06-24__release-v6.2/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-25

### Original Roadmap Entry

**Added:** 2026-06-23 (user request — production_strategy.py gap analysis)

These six items close the gap between the live application and the `production_strategy.py` backtest logic, and layer in AI decision support. P1 items (BLG-FEAT-46–49) form a prerequisite cluster; P2 items (BLG-FEAT-50–51) depend on the P1 cluster completing first.

| BLG ID | Title | Priority | Effort | Type | Status |
|--------|-------|----------|--------|------|--------|
| BLG-FEAT-46 | Add nightly trailing stop computation for open positions | P1 | M | U | Queued |
| BLG-FEAT-47 | Add month-end rebalance exit signal generation | P1 | M | U | Queued |
| BLG-FEAT-48 | Implement inverse-volatility position sizing for signal-driven entries | P1 | M | U | Queued |
| BLG-FEAT-49 | Add risk-off exit alerts for existing positions | P1 | S | U | Queued |
| BLG-FEAT-50 | Build AI daily briefing endpoint and dashboard panel | P2 | M | U | Queued — depends on BLG-FEAT-46/47/49 |
| BLG-FEAT-51 | Build conversational AI trade advisor | P2 | M | U | Queued — depends on BLG-FEAT-50 |

---

## RA:v6.1 — Governance Correctness, CI Quality & User Value Foundation

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-23
**Shipped version:** v6.1
**Cycle reference:** 2026-06-22__release-v6.1
**Verification report:** claude/cycles/2026-06-22__release-v6.1/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-23

### Original Roadmap Entry

**Added:** 2026-06-22 (rebalance 2026-06-22__scheduled — DL-053; STEP 8.1 Option a)
**Skill-Silo ceiling:** 40% G+D+P stories per sprint (STEP 7.1)

| BLG ID | Title | Priority | Effort | Type | Status |
|--------|-------|----------|--------|------|--------|
| BLG-GOV-132 | Release planning: emit explicit Design Gate Required flag for UI-facing scope | P1 | S | G | Firm — Correctness Fast-Track (STEP 8.0; DL-052) |
| BLG-GOV-133 | Sprint planning: enforce hard gate on design_gate_status at STEP -1 preflight | P1 | S | G | Firm — Correctness Fast-Track (STEP 8.0; DL-052) |
| BLG-QA-60 | Playwright CI registration gap (morning-briefing.spec.js, screener-quality.spec.js) | P2 | M | D | Firm — no-further-deferral carry-forward |
| BLG-FE-76 | Portfolio sector heat-map visualization | P2 | M | U | Firm — Product Value Alert pull-forward |
| BLG-GOV-131 | Governance overhead ceiling metric and accountability mechanism | P2 | S | G | Firm — v6.1 target confirmed (promoted IW-20260619-01; DL-049) |
| BLG-FE-78 | Trade gate proximity indicator on dashboard | P3 | S | U | Firm — STEP 5 Challenger PVC outcome (DL-054) |
| BLG-OPS-73 | api_performance_baseline.md: add row for PATCH /trades/{trade_id}/costs | P3 | XS | D | Firm — spec compliance advisory |
| BLG-FEAT-25/PT-04 | Setup Quality Score (deterministic win-rate from own trade history) | P1 | M | U | **Conditional** — Gate: ≥20 closed trades (currently ~13; projected ~2026-07-02). PMO Lead to re-verify count at v6.1 sprint planning. |

> **STEP 8.2 note:** BLG-FE-52 and BLG-FE-53 were referenced as SI-02 frontend candidates in the prior session context but were found in `backlog_archive.md` (pre-design docs shipped v4.4). SI-02 frontend implementation BLG items do not yet exist. Assess at v6.1 release planning once PT-04 gate review is complete.

> **User value commitment (STEP 5 Challenger PVC):** v6.1 sprint planning must include BLG-FE-76 and BLG-FE-78 as firm scope — not conditional, not deferred. Challenger Clearance Statement accepted on this basis (DL-054).

> **Release Plan:** cycle_id=2026-06-22__release-v6.1 — Published 2026-06-22. 4 EPICs: EPIC-01 (Governance Correctness, 3 stories), EPIC-02 (CI Quality, 2 stories), EPIC-03 (User Value, 2 stories), EPIC-04 (Conditional PT-04, 2 stories). 7 firm stories + 2 conditional stories = 9 total. design_gate_required=true. Capacity check: warn (phasing required). Slice: claude/cycles/2026-06-22__release-v6.1/stage4_backlog_slice.md. (RA:v6.1:2026-06-22__release-v6.1)

✅ **Complete — Shipped 2026-06-23 — cycle: 2026-06-22__release-v6.1** — 9/9 stories delivered; Verified; zero deviations; autonomous class sign-off misapplication (EPIC-03/04) resolved via retrospective DoQ counter-sign at delivery verification; PT-04 gate cleared (15 trades confirmed at sprint planning).

---

## RA:v5.9 — Red Flag Journal UX Improvements, SI-05 Effectiveness Review & Governance Housekeeping

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-18
**Shipped version:** v5.9
**Cycle reference:** 2026-06-17__release-v5.9
**Verification report:** claude/cycles/2026-06-17__release-v5.9/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-18

### Original Roadmap Entry

**Target release:** v5.9
**Added:** 2026-06-17 (rebalance 2026-06-17__scheduled — STEP 8.1 Option (a) PO decision)
**Theme:** Close outstanding UX debt on Red Flag Journal, consume SI-05 effectiveness review outputs, clear governance complexity simplification items.

**Firm scope (gate confirmed cleared before sprint open):**

| Item | Description | Gate |
|------|-------------|------|
| BLG-FE-64 | Red Flag Journal visual design review pre-brief | 2026-06-21 — clears before any sprint open |
| BLG-FE-41 | Red Flag Journal visual design review | 2026-06-21 — clears before any sprint open |
| BLG-OPS-70 | SI-05 deep link AC-04 staging verification (FRONTEND_URL production confirm) | ~2026-06-23 (next digest delivery) |
| BLG-GOV-125 | Governance simplification candidate 1 (GCA-2026-06-17) | Ready now |
| BLG-GOV-126 | Governance simplification candidate 2 (GCA-2026-06-17) | Ready now |
| BLG-GOV-127 | Governance simplification candidate 3 (GCA-2026-06-17) | Ready now |
| BLG-GOV-128 | Governance simplification candidate 4 (GCA-2026-06-17) | Ready now |
| BLG-GOV-129 | Governance simplification candidate 5 (GCA-2026-06-17) | Ready now |

**Conditional scope (gate must be confirmed cleared at release planning):**

| Item | Description | Gate | Classification per STEP 1.4b |
|------|-------------|------|------------------------------|
| BLG-GOV-112 | SI-05 effectiveness review protocol execution | 2026-07-04 | Conditional — within v5.9 sprint window |
| BLG-GOV-113 | SI-05 digest actionability metric definition | 2026-07-04 | Conditional — within v5.9 sprint window |
| BLG-GOV-115 | SI-05 effectiveness review outputs — BLG-GOV-115 sub-scope | 2026-07-04 | Conditional — within v5.9 sprint window |
| BLG-OPS-59 | SI-05 latency review (post-effectiveness review) | 2026-07-04 | Conditional — within v5.9 sprint window |
| BLG-GOV-130 | SI-05 Phase 2 activation decision (new — filed this rebalance) | 2026-07-04 | Conditional — within v5.9 sprint window |

Execution notes: Cycle 2026-06-17__release-v5.9; Plan published 2026-06-17; 11/11 stories shipped (EPIC-01 governance simplification SC-03–SC-07; EPIC-02 QA/audit/UX); zero deviations; zero returns. RA:v5.9 complete. Shipped 2026-06-18.

---

## RA:v4.9 — Security/CI Hardening & SI-05 Phase 1

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-02
**Shipped version:** v4.9
**Cycle reference:** 2026-06-02__release-v4.9
**Verification report:** claude/cycles/2026-06-02__release-v4.9/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-02

### Original Roadmap Entry

v4.9 Security/CI Hardening & SI-05 Phase 1. EPIC-01: npm devDependency HIGH CVE remediation (BLG-OPS-49) — 21 HIGH CVEs cleared via npm audit fix + overrides; 6 moderate remain (CRA chain, non-production); security_register.md Audit 001 updated; Anthropic SDK upgrade 0.40.0 → 0.105.2 (BLG-OPS-50) — requirements.txt updated; 447 tests passing; Messages API changelog reviewed (no breaking changes); staging validation deferred BLG-OPS-52. EPIC-02: Real Postgres CI service wired Phase B (BLG-QA-40) — postgres:15 service container; DATABASE_URL injected; 13 pre-existing Phase B test isolation failures surfaced and fixed; Phase A unaffected; schema lifecycle column smoke tests (BLG-QA-41) — tests/test_schema.py; skips Phase A, passes Phase B. EPIC-03: roadmap_prompt.md STEP 8.1 Empty Now Horizon gate strengthening (BLG-GOV-78) — STEP 8.1 converted to soft gate; both decision options documented; v6.7→v6.8; OPERATIONAL_GUIDE.md v4.25→v4.26. EPIC-04 (ST-06/ST-07 SI-05 Phase 1, BLG-GOV-67) gate-deferred at planning — gate clears 2026-06-21. 5/5 in-scope stories delivered. Zero spec deviations. Verified 2026-06-02. completed_cycle_count = 35.

---

## RA:v4.8 — Governance Hardening, Ops/Security Debt & SI-05 Phase 1

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-02
**Shipped version:** v4.8
**Cycle reference:** 2026-06-01__release-v4.8
**Verification report:** claude/cycles/2026-06-01__release-v4.8/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-02

### Original Roadmap Entry

v4.8 Governance Hardening, Ops/Security Debt & SI-05 Phase 1. EPIC-01: §13 register completion (BLG-GOV-69) — OPERATIONAL_GUIDE §14 updated, all 7 Class 6 prompts verified in §13 and §14; agent charter header compliance remediation (BLG-GOV-70) — pre-met in v4.5, verified across all 23 agent files; AUD-2026-05-30-006 gap resolution verification (BLG-GOV-72) — all 3 v4.4 deferred patches confirmed resolved in v4.5. Sprint close governance patch: execution_prompt.md v3.34→v3.35 (LL-v4.8-EX-01 — commit SHA record immediately after push). EPIC-02: Build minutes monitoring policy (BLG-OPS-46) — build_minutes_monitoring_policy.md v1.0 created; dependency audit (BLG-OPS-47) — security_register.md v1.0; pip clean, 45 npm vulns (21 HIGH devDep); BLG-OPS-49/50 filed; coverage matrix + v4.7 contract verification (BLG-QA-39) — playwright_coverage_matrix.md v1.1; GET /reports/monthly-pnl v0.6 verified; SI-04 endpoint contract pre-authored (BLG-SPEC-43) — strategy_version_comparison_contract.md v0.1.0 + openapi.yaml placeholder. EPIC-03 (SI-05 Phase 1, BLG-GOV-67) deferred_at_planning — gate NOT MET (clears 2026-06-21). 7/7 in-scope stories delivered. Zero spec deviations. Verified 2026-06-02. completed_cycle_count = 34.

---

## RA:v4.7 — Arc 5 Completion Pre-work, Staged Verifications & Aged Backlog Clearance

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-01
**Shipped version:** v4.7
**Cycle reference:** 2026-05-31__release-v4.7
**Verification report:** claude/cycles/2026-05-31__release-v4.7/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-01

### Original Roadmap Entry

v4.7 Arc 5 Completion Pre-work, Staged Verifications & Aged Backlog Clearance. EPIC-01 SI-04 §13 Formal Pre-Assessment: §13 review applied; determination PASS; 6 binding conditions documented; Arc 5 completion path cleared; si04_section13_preassessment.md produced (BLG-GOV-62). EPIC-02 Arc 5 Compliance Score in Monthly P&L: compliance_summary field (validation_pass_rate, override_count, red_flag_events_count, most_frequent_rule_breach) added to GET /reports/monthly-pnl; field renamed strategy_compliance → compliance_summary; 2 unit tests + SC-REP-05a/05b Playwright scenarios (BLG-FEAT-38). EPIC-03 Staging Verifications & Ops Housekeeping: RENDER_STAGING_DEPLOY_HOOK confirmed; code-change deploy and docs-only filter verified (BLG-OPS-28); all 5 DS-07 SI-02 columns and 3 indexes confirmed on staging (BLG-OPS-44); severity column, default assignment, backfill confirmed (BLG-OPS-45); Render 7-day log retention documented; database audit tables confirmed durable; policy: no additional archiving required (BLG-OPS-31). EPIC-04 Cost & UX Assessments: Anthropic API no upgrade required; $5/month trigger threshold defined (BLG-OPS-37); PreEntryValidationPanel UX reviewed; 3 improvement candidates ranked; BLG-FE-56/57/58 filed (BLG-FE-49). 8/8 firm stories delivered. Zero spec deviations. Verified 2026-06-01. completed_cycle_count = 33.

---

## RA:v4.0 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-25
**Shipped version:** v4.0 (2026-05-25)
**Cycle reference:** 2026-05-22__release-v4.0
**Verification report:** claude/cycles/2026-05-22__release-v4.0/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-25

### Original Roadmap Entry

v4.0 Arc 5 Analytics Foundation + Spec Closure + Gemini Compliance: Arc 5 compliance analytics (GET /analytics/arc5-compliance — 5 metric fields; Arc5ComplianceSection.js); SI-01→SI-03 Playwright integration (8 scenarios); ticker symbol validation (POST /ticker-universe 422 gate); red flag endpoint security review (PASS); starlette CVE remediation (1.0.1); Gemini Flash base wiring (POST /trade-plans/{plan_id}/generate-thesis); gemini_audit_log (90-day retention); cost tracking ($0.075/$0.30 per M tokens); CI/CD staging auto-deploy (path-filtered workflow). 11/11 firm stories delivered. EPIC-04 PT-04 conditional deferred (gate not met — <20 closed trades, 4th deferral). Verified 2026-05-25. completed_cycle_count = 26.

---

## RA:v3.9 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-22
**Shipped version:** v3.9 (2026-05-22)
**Cycle reference:** 2026-05-21__release-v3.9
**Verification report:** claude/cycles/2026-05-21__release-v3.9/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-22

### Original Roadmap Entry

v3.9 Screener Quality & Reliability + Arc 5 Red Flag Journal + Governance Patches: Yahoo Finance crumb/401 retry + exponential backoff (ST-01); sector/industry restored (ST-02); DAY ticker removed (ST-03); degraded-run banner (ST-04); .L suffix stripped from Ticker Universe (ST-05); company_name column + CSV backfill (ST-06); Arc 5 SI-03 Red Flag Journal backend + frontend (ST-07/08); 5 governance carry-forward patches (ST-09/10/11/12). Zero deviations. Verified 2026-05-22. completed_cycle_count = 25.

---

## RA:v3.8 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-21
**Shipped version:** v3.8 (2026-05-20)
**Cycle reference:** 2026-05-19__release-v3.8
**Verification report:** `claude/cycles/2026-05-19__release-v3.8/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-21

### Annotation at retirement

<!-- roadmap-annotation-marker: RA:v3.8:2026-05-19__release-v3.8 — COMPLETE -->

**Execution notes (v3.8 — Complete):**
- Cycle: 2026-05-19__release-v3.8
- Plan published: 2026-05-19
- Cycle folder: claude/cycles/2026-05-19__release-v3.8/
- Backlog slice: claude/cycles/2026-05-19__release-v3.8/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-05-20
- Verification: Verified_with_deviations (8/8 stories; 1 P3 deviation resolved; DoQ + PO sign-off 2026-05-20)
- Scope delivered: EPIC-04 (BLG-FEAT-22 Ticker Universe Management page; BLG-GOV-24 governance debt), EPIC-03 (BLG-FEAT-23 setup type field; BLG-FE-36 news context panel; BLG-FEAT-24 AI thesis generation), EPIC-01 (SI-01 §13 gate PASS + backend pre-entry validation + frontend panel)
- Scope deferred: EPIC-02 (PT-04 Setup Quality Score — formally parked by PO decision 2026-05-19; gate not met ×3 consecutive cycles)

---

## RA:v3.7 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-19
**Shipped version:** v3.7 (2026-05-18)
**Cycle reference:** 2026-05-18__release-v3.7
**Verification report:** `claude/cycles/2026-05-18__release-v3.7/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-19

### Annotation at retirement

<!-- roadmap-annotation-marker: RA:v3.7:2026-05-18__release-v3.7 — COMPLETE -->

**Execution notes (v3.7 — Complete):**
- Cycle: 2026-05-18__release-v3.7
- Plan published: 2026-05-18
- Cycle folder: claude/cycles/2026-05-18__release-v3.7/
- Backlog slice: claude/cycles/2026-05-18__release-v3.7/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-05-18
- Verification: Verified (8/8 stories; 0 deviations; DoQ + PO sign-off 2026-05-18)
- Scope delivered: EPIC-01 (BLG-FE-33 signal watchlisted status + PATCH endpoint + Add to Watchlist CTA; BLG-FE-34 trade plan signal context panel), EPIC-03 (execution_prompt.md patches ×3; qa_evidence_template.md BLG-GOV-19 criterion 3 fail-path), EPIC-04 (BLG-QA-20 conftest consolidation; BLG-OPS-16 pycache git hygiene + BLG-FE-35 font staging; BLG-GOV-23 scored_initiatives.md refresh)
- Scope deferred: EPIC-02 (PT-04 Setup Quality Score — gate not met; <20 closed trades at v3.7 sprint planning; deferred to v3.8; two consecutive conditional defers)

---

## RA:v3.5 — Release Annotation + Arc 3 Full Completion

**Original roadmap location:** §8 Release Summary annotation block + §5 Arc 3 section
**Status at retirement:** ✅ Complete — annotation retired post-ship; Arc 3 fully complete
**Retired from active roadmap:** 2026-05-15
**Shipped version:** v3.5 (2026-05-15)
**Cycle reference:** 2026-05-15__release-v3.5
**Verification report:** `claude/cycles/2026-05-15__release-v3.5/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-15

### Annotation at retirement

<!-- roadmap-annotation-marker: RA:v3.5:2026-05-15__release-v3.5 — COMPLETE -->

**Execution notes (v3.5 — Complete):**
- Cycle: 2026-05-15__release-v3.5
- Plan published: 2026-05-15
- Cycle folder: claude/cycles/2026-05-15__release-v3.5/
- Backlog slice: claude/cycles/2026-05-15__release-v3.5/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-05-15
- Verification: Verified (13/13 stories; 0 deviations; DoQ + PO sign-off 2026-05-15)
- Scope delivered: EPIC-01 (IT-06 §13 PASS + backend + frontend, Arc 3 complete), EPIC-02 (Arc 4 foundation: arc4_data_requirements.md v1.0 + PO-01 backend + frontend), EPIC-03 (BLG-SPEC-29/30/31, BLG-QA-19), EPIC-04 (BLG-GOV-22 sprint_planning_prompt.md v3.1, execution_prompt.md v3.20)
- Scope deferred: entry_delta_pct null (planned_entry_price not yet snapshotted — not a deviation per arc4_data_requirements.md §3.1)

---

## RA:v3.3 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-13
**Shipped version:** v3.3 (2026-05-13)
**Cycle reference:** 2026-05-09__release-v3.3
**Verification report:** `claude/cycles/2026-05-09__release-v3.3/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-13

### Annotation at retirement

<!-- roadmap-annotation-marker: RA:v3.3:2026-05-09__release-v3.3 — COMPLETE -->

**Execution notes (v3.3 — Complete):**
- Cycle: 2026-05-09__release-v3.3
- Plan published: 2026-05-09
- Cycle folder: claude/cycles/2026-05-09__release-v3.3/
- Backlog slice: claude/cycles/2026-05-09__release-v3.3/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-05-13
- Verification: Verified_with_deviations (14/17 stories; 4 P3 deviations accepted; DoQ + PO sign-off 2026-05-13)
- Scope delivered: EPIC-01 (IT-01 backend — DS-05 lifecycle state machine), EPIC-02 (IT-02/IT-03 backend — grace period alerts + stop trail), EPIC-03 (research view spec closure — BLG-SPEC-24/25/26, BLG-FE-28, BLG-QA-14/15/16/17, BLG-OPS-15, BLG-SEC-06, BLG-GOV-20), EPIC-04 (governance patches OA-01–05, BLG-GOV-19, BLG-FEAT-13, BLG-FEAT-21 backend)
- Scope deferred: IT-01/02/03 frontend (ST-03/05/07) → v3.4; BLG-FEAT-21 frontend → v3.4

---

## v3.1 — Arc 2 Trade Plan Foundation (RA:v3.1)

**Original roadmap location:** §1 Current Version + §8 Release Summary + §4 Priority 2 Arc 2 section (annotation RA:v3.1)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-05
**Shipped version:** v3.1 (2026-05-05)
**Cycle reference:** 2026-04-29__release-v3.1
**Verification report:** `claude/cycles/2026-04-29__release-v3.1/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-05

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v3.1:2026-04-29__release-v3.1 — COMPLETE -->

**Execution notes (v3.1 — Complete):**
- Cycle: 2026-04-29__release-v3.1
- Plan published: 2026-04-29
- Cycle folder: claude/cycles/2026-04-29__release-v3.1/
- Backlog slice: claude/cycles/2026-04-29__release-v3.1/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-05-05
- Verification: Verified (14/14 stories; no spec deviations; DoQ + PO sign-off 2026-05-05)
- Scope delivered: EPIC-01 (PT-01 Trade Plan Object full — data model, backend CRUD, frontend), EPIC-02 (PT-02 Pre-Trade Research View backend), EPIC-03 (DS-04 Earnings Calendar, BLG-FE-20 UK screener fix, BLG-QA-10/11 screener QA docs), EPIC-04 (BLG-FEAT-19 Monthly P&L report, BLG-SEC-03/04+BLG-GOV-17 security docs, CF-01/CF-02 governance patches)
- Scope deferred: PT-02 frontend (Pre-Trade Research View UI) → v3.2; PT-03 (Prospective Heat at Entry) → v3.2; PT-05 (Pre-Trade Entry Checklist) → v3.2+

---

## v3.0 — Arc 1 Screener Engine & Results Page (RA:v3.0)

**Original roadmap location:** §1 Current Version + §8 Release Summary + §4 Priority 2 Arc 1 section (annotation block RA:v3.0)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-28
**Shipped version:** v3.0 (2026-04-27)
**Cycle reference:** 2026-04-25__release-v3.0
**Verification report:** `claude/cycles/2026-04-25__release-v3.0/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-28

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v3.0:2026-04-25__release-v3.0 — COMPLETE -->

**Execution notes (v3.0 — Complete):**
- Cycle: 2026-04-25__release-v3.0
- Plan published: 2026-04-25
- Cycle folder: claude/cycles/2026-04-25__release-v3.0/
- Backlog slice: claude/cycles/2026-04-25__release-v3.0/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-04-27
- Verification: Verified (16/16 stories; no open deviations)
- Scope delivered: EPIC-01 (DS-01 screener engine), EPIC-02 (DS-02/DS-07/BLG-FE-18 screener frontend), EPIC-03 (BLG-OPS-12/14, TEST-GAP-ST14, BLG-FE-19), EPIC-04 (execution_prompt patches, streak metric, model version contract)
- Scope deferred: DS-04 (Earnings Calendar) → v3.1

---

## v2.9 — Arc 1 Foundation: Stock Discovery & Screening Spec & Infrastructure (RA:v2.9)

**Original roadmap location:** §4 Priority 2 Arc 1 section (annotation block RA:v2.9)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-28
**Shipped version:** v2.9 (2026-04-24)
**Cycle reference:** 2026-04-22__release-v2.9
**Verification report:** `claude/cycles/2026-04-22__release-v2.9/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure v3.0 2026-04-28

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.9:2026-04-22__release-v2.9 — COMPLETE -->

**Execution notes (v2.9 — Complete):**
- Cycle: 2026-04-22__release-v2.9
- Plan published: 2026-04-22
- Cycle folder: claude/cycles/2026-04-22__release-v2.9/
- Backlog slice: claude/cycles/2026-04-22__release-v2.9/stage4_backlog_slice.md
- Status: ✅ Complete — shipped 2026-04-24
- Verification: Verified_with_deviations (DEV-01 P3 accepted; BLG-FE-18 filed; resolved in v3.0)
- Scope delivered: EPIC-01 (Arc 1 specs: BLG-SPEC-21/22/23, BLG-FE-17), EPIC-02 (DS-03/05/06 implementation), EPIC-03 (governance/QA infrastructure: BLG-GOV-16, BLG-QA-08/09), EPIC-04 (governance debt + quick wins: BLG-GOV-14/15, BLG-FE-15, BLG-AI-01, TEST-GAP-EPIC-04)
- Scope deferred: DS-01 (screener engine) and DS-02 (screener results page) → v3.0 (delivered)

---

## v2.8 — Frontend Completion, Test Quality & AI Journal Feature (RA:v2.8)

**Original roadmap location:** §1 Current Version + §3 Delivery Plan — Horizon: Now (annotation block RA:v2.8)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-20
**Shipped version:** v2.8 (2026-04-20)
**Cycle reference:** 2026-04-17__release-v2.8
**Verification report:** `claude/cycles/2026-04-17__release-v2.8/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-20

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.8:2026-04-17__release-v2.8 — COMPLETE -->

**Execution notes (v2.8 — Complete):**
- Cycle: 2026-04-17__release-v2.8
- Plan published: 2026-04-17
- Shipped: 2026-04-20
- Cycle folder: claude/cycles/2026-04-17__release-v2.8/
- Backlog slice: claude/cycles/2026-04-17__release-v2.8/stage4_backlog_slice.md
- Theme: Frontend Completion, Test Quality & AI Journal Feature
- Status: ✅ Complete — Verified 2026-04-20

### v2.8 — Frontend Completion, Test Quality & AI Journal Feature

**Arc position:** v2.8 is a carry-forward and foundation release. EPIC-01 through EPIC-03 close v2.7 obligations. EPIC-04 (AI Journal Summarisation) is the first delivery of Arc 4 — it ships the AI infrastructure and journal data foundation that the full post-trade intelligence arc builds on.

|EPIC   |Scope item                                                 |Arc             |Effort|Notes                                                                                        |
|-------|-----------------------------------------------------------|----------------|------|---------------------------------------------------------------------------------------------|
|EPIC-01|BLG-FE-14 — Market Correlation frontend view               |Arc 2 pre-work  |M     |Completes v2.7 deferred AC-6; carry-forward obligation; feeds Pre-Trade Research View (PT-02)|
|EPIC-02|BLG-QA-13 — Test scenario coverage (SC-CORR/SC-SIG-IND)    |Quality         |M     |Fills v2.7 test gap                                                                          |
|EPIC-03|CF-1/CF-2/BLG-GOV-13 — Governance hardening + backlog dedup|Governance      |S×3   |Carry-forward + quick win                                                                    |
|EPIC-04|BLG-FEAT-16 — AI Journal Summarisation                     |Arc 4 foundation|M     |Gate-cleared (SRB-v1.7); first AI feature; external LLM API                                  |

---

## AI Journal Summarisation (AI-SUM) — §6 Gated Feature

**Original roadmap location:** §6 Gated Features table + §4 Priority 2 — Next Phase (initiative_register.md Priority 2)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-20
**Shipped version:** v2.8 (2026-04-20) — EPIC-04 (ST-07, ST-08)
**Cycle reference:** 2026-04-17__release-v2.8
**Verification report:** `claude/cycles/2026-04-17__release-v2.8/verification_report.md`
**Decision log reference:** Gate cleared 2026-04-04 — SRB-v1.7 CONDITIONALLY COMPLIANT; Strategy Rules owner sign-off at EPIC-04 merge 2026-04-20
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-20

### Original Roadmap Entry (§6)

|~~AI Journal Summarisation~~    |~~§13 boundary decision — does non-deterministic AI output conflict with the deterministic system principle?~~                      |~~Product Owner + Strategy Rules owner~~|~~Gate open~~ **Gate cleared 2026-04-04 (SRB-v1.7, CONDITIONALLY COMPLIANT). In scope v2.8 (EPIC-04). Strategy Rules owner sign-off required before merge. ✅ Shipped v2.8 — EPIC-04 delivered 2026-04-20.**|

> **Note (at retirement):** The AI Journal Summarisation struck-through entry was retained for audit continuity per roadmap note. Formally retired to archive 2026-04-20 at v2.8 post-ship closure.

---

## v2.7 — Performance, Governance Hardening & Market Intelligence (RA:v2.7)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.7)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-16
**Shipped version:** v2.7 (2026-04-16)
**Cycle reference:** 2026-04-13__release-v2.7
**Verification report:** `claude/cycles/2026-04-13__release-v2.7/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-16

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.7:2026-04-13__release-v2.7 — COMPLETE -->

**Execution notes (v2.7 — Complete):**
- Cycle: 2026-04-13__release-v2.7
- Plan published: 2026-04-13
- Shipped: 2026-04-16
- Cycle folder: claude/cycles/2026-04-13__release-v2.7/
- Backlog slice: claude/cycles/2026-04-13__release-v2.7/stage4_backlog_slice.md
- Theme: Performance, Governance Hardening & Market Intelligence
- Status: ✅ Complete — Verified 2026-04-16

---

## Market Correlation Analysis (MKT-COR) — §5 Priority 3 + §6 Gate

**Original roadmap location:** §5 Priority 3 table + §6 Gated Features table
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-16
**Shipped version:** v2.7 (2026-04-16) — ST-08 (EPIC-04)
**Cycle reference:** 2026-04-13__release-v2.7
**Verification report:** `claude/cycles/2026-04-13__release-v2.7/verification_report.md`
**Decision log reference:** Gate cleared 2026-04-04 — Yahoo Finance pipeline confirmed sufficient
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-16

### Original Roadmap Entry (§5)

| ~~Market Correlation Analysis~~ | ~~High~~ | ~~Gate cleared 2026-04-04~~. ✅ Shipped v2.7 — `GET /analytics/market-correlation` backend endpoint delivered (ST-08, 2026-04-16). AC-6 frontend rendering deferred to future story. |

---

## New Technical Indicators (TECH-IND) — §5 Priority 3 + §6 Gate

**Original roadmap location:** §5 Priority 3 table + §6 Gated Features table
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-16
**Shipped version:** v2.7 (2026-04-16) — ST-09 (EPIC-04)
**Cycle reference:** 2026-04-13__release-v2.7
**Verification report:** `claude/cycles/2026-04-13__release-v2.7/verification_report.md`
**Decision log reference:** Gate cleared 2026-04-04 — Strategy Rules owner: display-only scope approved
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-16

### Original Roadmap Entry (§5)

| ~~New Technical Indicators~~ | ~~Low–Medium~~ | ~~Gate cleared 2026-04-04~~. ✅ Shipped v2.7 — four supplementary indicator fields delivered in ST-09 (display-only, §13 COMPLIANT). |

---

## Signal Parameter Exposure (4.3) — §6 Gate

**Original roadmap location:** §6 Gated Features table
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-16
**Shipped version:** v2.0 (2026-03-17)
**Cycle reference:** 2026-03-17__release-v2.0
**Verification report:** N/A (shipped under prior governance)
**Decision log reference:** Gate cleared 2026-03-04 — PoG POG-20260304-01
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-16 (item remained in §6 as struck-through entry; now formally archived)

### Original Roadmap Entry (§6)

| ~~Signal parameter exposure (4.3)~~ | ~~`strategy_rules.md` updated to formally define `top_n` and `lookback_days` as user-configurable~~ | ~~Strategy Rules owner + Product Owner~~ |

---

## v2.5 — Integration Baseline, Quick Wins & Governance Debt (RA:v2.5)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.5)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-10
**Shipped version:** v2.5 (2026-04-10)
**Cycle reference:** 2026-04-05__release-v2.5
**Verification report:** `claude/cycles/2026-04-05__release-v2.5/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-10

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.5:2026-04-05__release-v2.5 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-04-05__release-v2.5
- Plan published: 2026-04-05
- Cycle folder: claude/cycles/2026-04-05__release-v2.5/
- Backlog slice: claude/cycles/2026-04-05__release-v2.5/stage4_backlog_slice.md
- Status at annotation: ✅ Complete — Shipped 2026-04-10 (Verified_with_deviations)

---

## v2.4 — Correctness, Insight & Governance Hardening (RA:v2.4)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.4)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-04-03
**Shipped version:** v2.4 (2026-04-03)
**Cycle reference:** 2026-03-31__release-v2.4
**Verification report:** `claude/cycles/2026-03-31__release-v2.4/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-04-03

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.4:2026-03-31__release-v2.4 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-03-31__release-v2.4
- Plan published: 2026-03-31
- Cycle folder: claude/cycles/2026-03-31__release-v2.4/
- Backlog slice: claude/cycles/2026-03-31__release-v2.4/stage4_backlog_slice.md
- Status at annotation: Validated

**✅ Complete — Shipped 2026-04-03 | Cycle: 2026-03-31__release-v2.4 | Verified_with_deviations**
- Theme: Correctness, Insight & Governance Hardening — 17/17 stories delivered, 6 EPICs merged
- Changelog: docs/product/changelog.md#v2.4

---

## v2.3 — Quality Automation & User Insight (RA:v2.3)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.3)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-30
**Shipped version:** v2.3 (2026-03-30)
**Cycle reference:** 2026-03-24__release-v2.3
**Verification report:** `claude/cycles/2026-03-24__release-v2.3/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-30

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.3:2026-03-24__release-v2.3 -->

✅ **Complete — v2.3 — Quality Automation & User Insight — Shipped 2026-03-30**
- Cycle: 2026-03-24__release-v2.3
- Plan published: 2026-03-24 | Shipped: 2026-03-30
- Verification: Verified_with_deviations
- Cycle folder: claude/cycles/2026-03-24__release-v2.3/
- Theme: Quality Automation & User Insight — 16/17 stories delivered; 5 EPICs merged; 1 item returned to backlog (BLG-GOV-08)
- Changelog: docs/product/changelog.md#v2.3

---

## v2.2 — Security, Alert Maturity & Quality (RA:v2.2)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.2)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-24
**Shipped version:** v2.2 (2026-03-24)
**Cycle reference:** 2026-03-21__release-v2.2
**Verification report:** `claude/cycles/2026-03-21__release-v2.2/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-24

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.2:2026-03-21__release-v2.2 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-03-21__release-v2.2
- Plan published: 2026-03-21
- Cycle folder: claude/cycles/2026-03-21__release-v2.2/
- Backlog slice: claude/cycles/2026-03-21__release-v2.2/stage4_backlog_slice.md
- Status at annotation: Shipped — 2026-03-24 (cycle 2026-03-21__release-v2.2) ✅ Complete

---

## v2.0 — Reporting & Alerts Annotation Block (RA:v2.0)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.0)
**Status at retirement:** ✅ Complete (underlying items 4.1b and 4.3 retired 2026-03-17; annotation block tombstone retired 2026-03-24)
**Retired from active roadmap:** 2026-03-24
**Shipped version:** v2.0 (2026-03-17)
**Cycle reference:** 2026-03-17__release-v2.0
**Verification report:** `claude/cycles/2026-03-17__release-v2.0/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-24

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.0:2026-03-17__release-v2.0 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-03-17__release-v2.0
- Plan published: 2026-03-17
- Cycle folder: claude/cycles/2026-03-17__release-v2.0/
- Backlog slice: claude/cycles/2026-03-17__release-v2.0/stage4_backlog_slice.md
- Status at annotation: Shipped — 2026-03-17 (cycle 2026-03-17__release-v2.0) ✅ Complete

### v2.0 — Reporting & Alerts *(consolidated)* ✅ Complete — Shipped 2026-03-17

*3.5 Alerts & Notifications retired to `claude/roadmap/roadmap_archive.md` on 2026-03-21 — shipped in v2.1 (EPIC-01/EPIC-02, cycle 2026-03-18__release-v2.1).*
*4.1b Tax-Year P&L Statement and 4.3 Signal Exposure Enhancement retired to `claude/roadmap/roadmap_archive.md` on 2026-03-17 — both shipped in v2.0.*

---

## v2.1 — Alerts, Watchlists & Enhancements Annotation Block (RA:v2.1)

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (annotation block RA:v2.1)
**Status at retirement:** ✅ Complete (underlying items 3.5, 4.2, CHART-IX retired 2026-03-21; annotation block tombstone retired 2026-03-24)
**Retired from active roadmap:** 2026-03-24
**Shipped version:** v2.1 (2026-03-21)
**Cycle reference:** 2026-03-18__release-v2.1
**Verification report:** `claude/cycles/2026-03-18__release-v2.1/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-24

### Original Roadmap Entry

<!-- roadmap-annotation-marker: RA:v2.1:2026-03-18__release-v2.1 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-03-18__release-v2.1
- Plan published: 2026-03-18
- Cycle folder: claude/cycles/2026-03-18__release-v2.1/
- Backlog slice: claude/cycles/2026-03-18__release-v2.1/stage4_backlog_slice.md
- Status at annotation: Shipped — 2026-03-21 (cycle 2026-03-18__release-v2.1) ✅ Complete

*4.2 Watchlists & Screening and Chart Interactivity Enhancements retired to `claude/roadmap/roadmap_archive.md` on 2026-03-21 — both shipped in v2.1 (cycle 2026-03-18__release-v2.1).*

---

## 4.1b — Tax-Year P&L Statement

**Original roadmap location:** §3 Delivery Plan — v2.0 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-17
**Shipped version:** v2.0 (2026-03-17)
**Cycle reference:** 2026-03-17__release-v2.0
**Verification report:** `claude/cycles/2026-03-17__release-v2.0/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

#### 4.1b — Tax-Year P&L Statement *(new sub-item)*
**Status:** ✅ Complete — Shipped v2.0 (2026-03-17, cycle 2026-03-17__release-v2.0, EPIC-02/ST-04, ST-05)
**Effort:** Low–Medium (1–2 days)
**Value:** High (formal financial record for tax purposes)

A structured, server-side generated tax-year P&L statement. GBP-adjusted, fee-inclusive, covering all realised gains and losses in a given tax year. This is a financial record, not an analytics view — it requires its own canonical specification separate from the analytics endpoint. Dedicated report endpoint required.

> **Scope note (2026-03-04):** Realised vs Unrealised P&L display labelling (originally submitted as BLG-NEW-06) is pre-work for this item. The P&L statement must clearly distinguish realised and unrealised amounts per trade. BLG-NEW-06 is merged into 4.1b pre-work scope — not a standalone backlog item.

---

## 4.3 — Signal Exposure Enhancement

**Original roadmap location:** §3 Delivery Plan — v2.0 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-17
**Shipped version:** v2.0 (2026-03-17)
**Cycle reference:** 2026-03-17__release-v2.0
**Verification report:** `claude/cycles/2026-03-17__release-v2.0/verification_report.md`
**Decision log reference:** DL-004 (2026-03-04) — §13 gate cleared by PoG POG-20260304-01
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

#### 4.3 — Signal Exposure Enhancement *(new — narrow scope)*
**Status:** ✅ Complete — Shipped v2.0 (2026-03-17, cycle 2026-03-17__release-v2.0, EPIC-01/ST-01, ST-02)
**Effort:** Low (frontend only — backend already supports these parameters)
**Value:** Medium

Expose the existing `top_n` and `lookback_days` signal generation parameters as user-facing controls on the signals page. The backend already supports these parameters — this is a frontend and spec task, not an engineering one.

> **Gate clearance (DL-004, 2026-03-04):** The v1.7 SRB (EPIC-02) confirmed that `top_n` and `lookback_days` are display/query-scope controls, not strategy execution parameters, and their exposure does not violate §13.2. PoG: `claude/evidence/gates/signal-exposure-4.3_20260304.md` (POG-20260304-01). Referenced document: `strategy_rules.md` v1.3.

> **Scope constraint (immutable):** Only `top_n` and `lookback_days` are cleared by this PoG. Any parameter beyond these two — including signal weights, scoring logic, or ranking methodology — requires a new §13 review before it may enter pre-alignment. This PoG is automatically stale if `strategy_rules.md` is incremented.

---

## v1.10 — Operations & Quality Foundation

**Original roadmap location:** §3 Delivery Plan — v1.10 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-16
**Shipped version:** v1.10 (2026-03-16)
**Cycle reference:** 2026-03-15__release-v1.10
**Verification report:** `claude/cycles/2026-03-15__release-v1.10/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

### v1.10 — Operations & Quality Foundation ✅ Complete — 2026-03-16

<!-- roadmap-annotation-marker: RA:v1.10:2026-03-15__release-v1.10 -->

**Execution notes (added by Release Planning Engine):**
- Cycle: 2026-03-15__release-v1.10
- Plan published: 2026-03-15
- Cycle folder: claude/cycles/2026-03-15__release-v1.10/
- Backlog slice: claude/cycles/2026-03-15__release-v1.10/stage4_backlog_slice.md
- Status at annotation: Validated

**Closure notes (added by Post-Ship Closure Engine):**
- Shipped: 2026-03-16
- Verification status: Verified_with_deviations
- Changelog: docs/product/changelog.md#v1.10
- Closure record: claude/cycles/2026-03-15__release-v1.10/closure_record.md

#### BLG-OPS-01 — Development Environment *(elevated from backlog — P1)*
**Status:** ✅ Complete — Shipped 2026-03-16 (cycle 2026-03-15__release-v1.10)
**Effort:** Low–Medium (CI/CD pipeline + staging environment provisioning)
**Value:** Critical — structural QA gap. No non-production environment exists; all QA runs against production.

Provision a staging/dev environment tracking `main`. CI/CD auto-deploys to staging on merge. QA sign-off process updated to use staging URL, not production. Prerequisite for safe pre-merge quality validation.

> **Elevated from backlog (DL-008, 2026-03-15):** BLG-OPS-01 elevated to roadmap — displaces 4.1c (Server-Side PDF, killed). The absence of a development environment is a structural governance failure: Director of Quality sign-off requires testing a live application, but no non-production environment exists for pre-merge testing. See DL-008.

---

## v1.9 — User Value & Insight (5.1, BLG-FEAT-08, 5.2, 5.3)

**Original roadmap location:** §3 Delivery Plan — v1.9 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-15
**Shipped version:** v1.9 (Sprint 1: 2026-03-09; Sprint 2: 2026-03-13)
**Cycle reference:** 2026-03-06__release-v1.9
**Verification report:** `claude/cycles/2026-03-06__release-v1.9/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

### v1.9 — User Value & Insight *(✅ Fully Shipped 2026-03-13)*

Sprint 1 (2026-03-09): Risk Dashboard deviation fixes (EPIC-04), Playwright test infrastructure + Service Layer Test Coverage Standard (EPIC-05 partial), documentation hygiene (EPIC-06). Sprint 2 (2026-03-13): BLG-FEAT-08, 5.1, 5.2, 5.3, R-Multiple Distribution, Canonical Test Scenario Library Phase 2. All items verified.

#### 5.1 Structured Trade Reflection Template
**Status:** ✅ Complete — Shipped 2026-03-13 (v1.9 Sprint 2, EPIC-01/ST-02)

#### BLG-FEAT-08 — Basic Compliance Metrics
**Status:** ✅ Complete — Shipped 2026-03-13 (v1.9 Sprint 2, EPIC-03/ST-01)

#### 5.2 Cohort Analysis
**Status:** ✅ Complete — Shipped 2026-03-13 (v1.9 Sprint 2, EPIC-02/ST-03)
> Note: BLG-TECH-06 (CohortAnalysis.js client-side computation residue) filed in backlog at P2 for v1.10.

#### 5.3 Dashboard Homepage / Session Summary
**Status:** ✅ Complete — Shipped 2026-03-13 (v1.9 Sprint 2, EPIC-03/ST-05)

---

## 4.1c — Server-Side PDF Report

**Original roadmap location:** §3 Delivery Plan — v2.0 section
**Status at retirement:** ❌ Killed
**Retired from active roadmap:** 2026-03-15
**Shipped version:** N/A — killed
**Cycle reference:** 2026-03-15__item-5.3
**Verification report:** N/A
**Decision log reference:** DL-008 (2026-03-15)
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

#### ~~4.1c — Server-Side PDF Report~~ *(killed — DL-008, 2026-03-15)*
**Status:** ❌ Killed — displaced by BLG-OPS-01 (Development Environment)

Standing displacement candidate since DL-005 (2026-03-04). BLG-OPS-01 (P1 infrastructure gap — no dev environment for QA) is categorically higher priority. Browser-print PDF remains functional; UX inconvenience does not outweigh structural QA governance gap.

---

## 3.1 — Performance Analytics Page

**Original roadmap location:** §3 Delivery Plan — §3.1
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-15
**Shipped version:** v1.5
**Cycle reference:** N/A (predates governance)
**Verification report:** N/A (predates governance — no formal verification report exists)
**Decision log reference:** N/A (predates formal logging)
**Retirement confirmed by:** Product Owner — explicit confirmation 2026-03-15 (`manage roadmap` run): "item is complete, shipped v1.5, PO confirms retirement; no formal verification report exists as it predates governance"

### Original Roadmap Entry

**3.1 Performance Analytics Page**
**Status:** ✅ Complete (shipped v1.5)
Delivered via a unified GET /analytics/metrics?period= endpoint. Includes a POST /validate/calculations endpoint for smoke-testing metric correctness against a known dataset.

> ⚠️ **Product Owner Action Required:** No verification report path or decision log entry exists for this item (predates governance). Please provide a verification reference or decision log entry before the next `manage roadmap` run so this item can be retired to the archive.

---

## §3.4 / v1.8 — Risk Dashboard

**Original roadmap location:** §3 Delivery Plan — v1.8 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-06
**Shipped version:** v1.8
**Cycle reference:** 2026-03-04__release-v1.8
**Verification report:** `claude/cycles/2026-03-04__release-v1.8/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

### v1.8 — Risk Dashboard *(expanded from 3.4)* ✅ Complete — Shipped 2026-03-06

#### 3.4 Risk Dashboard
**Status:** ✅ Complete — Shipped 2026-03-06 | Cycle: 2026-03-04__release-v1.8 | Verified_with_deviations
**Effort:** Medium (3–4 days with expanded scope)
**Value:** High (risk management — daily visibility)
**Pre-requisite:** Metrics Definitions (Portfolio Heat formula and thresholds) must be canonical before pre-alignment opens *(v1.7 gate — cleared)*

Previously scoped as a single Portfolio Heat Gauge widget. Scope expanded to a dedicated Risk Dashboard page that consolidates all risk-awareness features.

**Planned page contents:**
- Portfolio Heat Gauge — total capital at risk across open positions as a percentage of portfolio value
- Current Drawdown summary — from peak equity, days underwater *(if not already shipped in v1.6.1)*
- Grace Period status panel — positions currently in grace period with days remaining
- Position-level risk table — stop distance, ATR, position state (GRACE / LOSING / PROFITABLE) per open position
- Prospective heat indicator — integration with Position Sizing Calculator to show heat impact of a new position before entry

> **Before implementation:** The heat formula and display thresholds must be canonical in `docs/specs/metrics_definitions.md`. All other data is available from existing endpoints — `GET /portfolio`, `GET /positions`, `GET /analytics/metrics`. No new backend data dependencies beyond the heat calculation endpoint.

---

## §3.3 — Foundation & Governance (v1.7)

**Original roadmap location:** §3 Delivery Plan — §3.3
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-04
**Shipped version:** v1.7
**Cycle reference:** 2026-03-02__release-v1.7
**Verification report:** `claude/cycles/2026-03-02__release-v1.7/verification_report.md`
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

### 3.3 Foundation & Governance (v1.7)

**Status:** ✅ Complete — Shipped 2026-03-03
**Cycle:** 2026-03-02__release-v1.7
**Verification:** Verified — `claude/cycles/2026-03-02__release-v1.7/verification_report.md`
**Changelog:** `docs/product/changelog.md` — v1.7 entry

This release delivered the technical and governance foundations that de-risk everything that follows. It was non-user-facing but a hard dependency for several v1.8+ features.

#### BLG-TECH-04 — CI/CD GitHub Actions Validation Workflow
**Status:** ✅ Complete — 2026-03-03 (EPIC-01)
`.github/workflows/validate-analytics.yml` merged. Triggers on PR/push to main/develop. Blocks merge on `critical_failed > 0`. Posts severity breakdown as PR comment. PR #11 merged.

#### Strategy Rules §13 Boundary Review
**Status:** ✅ Complete — 2026-03-03 (EPIC-02)
Three features reviewed: Signal Params COMPLIANT, AI Journal CONDITIONALLY COMPLIANT, New Indicators COMPLIANT if canonical. §13-gated features cleared to proceed. Decision record: `docs/product/decisions/SRB-v1.7-2026-03-02__release-v1.7.md`.

#### Metrics Definitions — Portfolio Heat Formula & Thresholds *(pre-work gate for v1.8)*
**Status:** ✅ Complete — 2026-03-03 (EPIC-03)
`metrics_definitions.md` v1.6.0: Position Risk (GBP-adjusted), Portfolio Heat formula, explicit display thresholds. v1.8 pre-alignment gate cleared.

#### Structured Logging / Observability Standards
**Status:** ✅ Complete — 2026-03-03 (EPIC-04)
`docs/specs/structured_logging_standards.md` v0.1.0 created (Class 1 Canonical Specification). Log levels, JSON format, correlation IDs, async observability. v2.0 pre-alignment gate (logging) cleared.

#### API Versioning Strategy Decision Record
**Status:** ✅ Complete — 2026-03-03 (EPIC-05)
`docs/product/decisions/api-versioning-v1.7.md` filed. URL path versioning deferred to first breaking change; 60-day deprecation; webhooks versioned from inception. v2.0 pre-alignment gate (API versioning) cleared.

#### Spec Debt Resolution (BLG-TECH-06, BLG-TECH-08, BLG-TECH-09)
**Status:** ✅ Complete — 2026-03-03 (EPIC-06)
`analytics_endpoints.md` v1.9.0 (14 metrics, OBS-01 resolved); `portfolio_endpoints.md` v1.9.0 (corrected to live API, OBS-QWB-R1-01 resolved); `trade_endpoints.md` v1.9.0 (`holding_days` added, OBS-QWB-R3-01 resolved).

---

## v1.6.1 — Correctness & Quick Wins

**Original roadmap location:** §3 Delivery Plan — v1.6.1 section
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-04
**Shipped version:** v1.6.1
**Cycle reference:** N/A (pre-cycle governance)
**Verification report:** `docs/product/verification/QWB-quick-wins-bundle-verification.md` v1.0
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

### v1.6.1 — Correctness & Quick Wins *(new)*

This release is inserted immediately after v1.6. It exists to resolve known correctness issues and ship a cluster of small, high-value backlog items before any new feature investment begins. No new feature work opens until this release is complete.

#### BLG-TECH-01 — Fix Sharpe Variance + Capital Efficiency *(promoted from backlog — P0)*
**Status:** ✅ Complete — 2026-02-21
**Closed:** Canonical Owner sign-off granted 2026-02-21. Validation confirmed 13/13 pass at 2026-02-21T00:24:41Z. `metrics_definitions.md` updated to v1.5.7 (Appendix E both items resolved). `analytics_endpoints.md` updated to v1.8.1. No regressions.

Fix `_calculate_sharpe()` to use sample variance (n−1) for portfolio and trade-level Sharpe. Fixed capital efficiency to use `total_cost (GBP)` from `trade_history` instead of `entry_price × shares`. `validation_data.py` expected values updated accordingly. v1.6 quality gate satisfied.

#### BLG-TECH-02 + BLG-TECH-03 — Validation Severity Model + Service Layer Consolidation (promoted from backlog — P1)
**Status:** ✅ Complete — 2026-02-21
**Closed:** Director of Quality sign-off 2026-02-21T21:30:00Z. 14/14 validation results pass with severity model. Phase Gate Documents filed.

Severity field added to every validation result (critical / high / medium / low) per analytics_endpoints.md v1.8.1
by_severity aggregation added to summary — all four tiers always present
All validation logic consolidated into services/validation_service.py per backend_engineering_patterns.md §3
Router thinned to HTTP in/out only — delegates entirely to ValidationService.validate_all()
Delivered co-delivered on single branch: fix/blg-tech-02-03-severity-service-consolidation
Phase Gate Documents: docs/product/phase_gates/BLG-TECH-02-validation-severity-model-phase-gate.md, docs/product/phase_gates/BLG-TECH-03-validationservice-consolidation-phase-gate.md
BLG-TECH-04 (CI/CD gate) dependency now unblocked ✅

#### Quick Wins Bundle *(promoted from backlog --- P2)*

**Status:** ✅ Complete --- 2026-03-01 **Estimated total effort:** ~8--10.5 hours (revised from ~6--8 hours to account for spec authoring --- A-S05, 2026-02-25) **Scope document:** `docs/product/scope/scope--QWB-quick-wins-bundle.md` **Decisions record:** `docs/product/decisions/QWB-quick-wins-bundle.md` **Phase Gate Document:** `docs/product/phase_gates/QWB_quick_wins_bundle_phase_gate.md` **Value:** Visible, tangible user-facing improvements. All decisions closed. All specs locked and QA-signed.

| Item | Effort | Status |
| --- | --- | --- |
| BLG-FEAT-01 --- Current Drawdown Widget | ~30 min | ✅ Complete — Shipped v1.6.1, 2026-03-01 |
| BLG-FEAT-02 --- R-Multiple Column in Trade History | ~1 hour | ✅ Complete — Shipped v1.6.1, 2026-03-01 |
| BLG-FEAT-04 --- Best / Worst Trades Widget | ~1 hour | ✅ Complete — Shipped v1.6.1, 2026-03-01 |
| BLG-FEAT-05 --- Win Rate by Month Chart | ~1 hour | ✅ Complete — Shipped v1.6.1, 2026-03-01 |
| BLG-FEAT-06 --- Grace Period Indicator | ~1 hour | ✅ Complete — Shipped v1.6.1, 2026-03-01 |
| BLG-FEAT-07 --- CSV Export of Trade History | ~1 hour | ✅ Complete — Shipped v1.6.1, 2026-03-01 |

**Locked canonical specs (implementation source of truth):**

| Spec | Version |
| --- | --- |
| `docs/specs/metrics_definitions.md` | v1.5.8 |
| `docs/specs/api_contracts/portfolio_endpoints.md` | v1.8.2 |
| `docs/specs/api_contracts/position_endpoints.md` | v1.8.3 |
| `docs/specs/api_contracts/trade_endpoints.md` | v1.8.4 |
| `docs/specs/api_contracts/analytics_endpoints.md` | v1.8.1 |
| `docs/specs/data_model.md` | v1.7 |
| `docs/specs/frontend/pages/dashboard.md` | v1.1 |
| `docs/specs/frontend/pages/trade_history.md` | v1.1 |
| `docs/specs/frontend/pages/analytics.md` | v1.2 |
| `docs/specs/frontend/pages/positions.md` | v1.2 |
| `docs/specs/api_dependencies.md` | v1.2 |
| `docs/reference/openapi.yaml` | current |

Verification: docs/product/verification/QWB-quick-wins-bundle-verification.md v1.0
Director of Quality sign-off: 2026-03-01 — Pass with logged deferrals (F-17, F-27)
Changelog: docs/product/changelog.md — v1.6.1 entry
Last Updated: 2026-03-01

---

## 3.2 — Position Sizing Calculator

**Original roadmap location:** §3 Delivery Plan — §3.2
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-04
**Shipped version:** v1.6
**Cycle reference:** N/A (pre-cycle governance)
**Verification report:** `docs/product/verification/3.2-position-sizing-calculator-verification.md` (v1.4)
**Decision log reference:** N/A
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

**3.2 Position Sizing Calculator (Primary Feature)**
**Status:** ✅ Complete (shipped v1.6)
**Effort:** Low–Medium (2–3 days) (revised from 1–2 days — see scope note below)
**Value:** High (daily workflow improvement)
Always-visible widget inside the position entry form, directly above the shares field. User provides risk percentage (pre-populated from settings default) and stop price; system calculates suggested share count. Auto-fills the shares field when empty; shows a "use this" affordance when the user has already entered a value. Validates against available cash in real time via debounced calculation (300ms).

**Scope note (revised 2026-02-19):** Scope expanded during pre-alignment to include default_risk_percent field in the settings table, settings endpoint, and settings page UI. This is required to support widget pre-population and is in scope for v1.6 — not deferred. The original 1–2 day estimate did not account for the settings field, database migration, and additional spec updates across four documents. Revised estimate: 2–3 days. Full decision rationale: docs/product/decisions/3.2-position-sizing-calculator.md.

**Canonical specifications:** Sizing formula, validity rules, FX handling, and cash constraint behaviour are canonicalised in docs/specs/strategy_rules.md §4.1. Endpoint contract at docs/specs/api_contracts/portfolio_endpoints.md (POST /portfolio/size). Data model at docs/specs/data_model.md §6. Settings field at docs/specs/api_contracts/settings_endpoints.md.

**Shipped:** Director of Quality sign-off 2026-02-20. Verification report: docs/product/verification/3.2-position-sizing-calculator-verification.md (v1.4). Changelog: v1.6 entry. Scope and decisions documents superseded.

---

## 4.1a — CSV Export of Trade History

**Original roadmap location:** §3 Delivery Plan — v2.0 section
**Status at retirement:** ❌ Killed
**Retired from active roadmap:** 2026-03-04
**Shipped version:** N/A — killed
**Cycle reference:** 2026-03-01__item-3.2
**Verification report:** N/A
**Decision log reference:** DL-001 (2026-03-01)
**Retirement confirmed by:** Product Owner

### Original Roadmap Entry

#### 4.1a — CSV Export of Trade History
**Status:** ❌ Killed — superseded by BLG-FEAT-07 (shipped v1.6.1, 2026-03-01)

BLG-FEAT-07 (CSV Export) was delivered as part of the QWB Quick Wins Bundle and shipped in v1.6.1. This planning item is closed. Decision log: 2026-03-01__item-3.2.

---

## 3.5 — Alerts & Notifications

**Original roadmap location:** §3 Delivery Plan — Horizon: Now (v2.0 section)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-21
**Shipped version:** v2.1
**Cycle reference:** 2026-03-18__release-v2.1 (EPIC-01 ST-01, EPIC-02 ST-02 through ST-07)
**Verification report:** claude/cycles/2026-03-18__release-v2.1/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-21

### Original Roadmap Entry

Alert rules engine for 4 alert types (stop_loss_approach, grace_period_warning, market_regime_change, daily_portfolio_summary). Notification delivery via Telegram Bot API (email deferred — Gmail SMTP blocked on Render free tier; revisit v2.2, BLG-OPS-04). In-app notification feed with read/unread state. Configurable per-user preferences. ADR-003 (async notification delivery architecture) authored as EPIC-01 prerequisite. Spec: docs/specs/api_contracts/alerts_endpoints.md. Deviation DEV-ST04-01 (P2) accepted.

---

## 4.2 — Watchlists & Screening

**Original roadmap location:** §4 Priority 2 — Horizon: Next (v2.1)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-21
**Shipped version:** v2.1
**Cycle reference:** 2026-03-18__release-v2.1 (EPIC-03 ST-08, ST-09, ST-10)
**Verification report:** claude/cycles/2026-03-18__release-v2.1/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-21

### Original Roadmap Entry

Monitor tickers for entry signals. Target entry and stop price fields. Quick-add to position entry modal. New watchlist data model tables, REST endpoints. Signal status integration via LEFT JOIN LATERAL. Spec: docs/specs/api_contracts/watchlist_endpoints.md; docs/specs/frontend/pages/watchlist.md. AC-6 sort order (Active→Watch→No Signal→alpha) deferred — TEST-GAP-EPIC-03.

---

## Chart Interactivity Enhancements

**Original roadmap location:** §4 Priority 2 — Horizon: Next (v2.1)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-03-21
**Shipped version:** v2.1
**Cycle reference:** 2026-03-18__release-v2.1 (EPIC-04 ST-11)
**Verification report:** claude/cycles/2026-03-18__release-v2.1/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-03-21

### Original Roadmap Entry

Hover tooltips, zoom, drill-down on analytics page charts (underwater equity curve, monthly heatmap, R-multiple distribution). No new indicators, no client-side re-derivation. All 16 SC-CHART-IX sub-scenarios verified on staging. Spec: docs/specs/frontend/pages/analytics.md.



---

## RA:v3.2 — Release Annotation

**Original roadmap location:** §1 Current Version header (roadmap annotation block)
**Status at retirement:** ✅ Complete — annotation retired post-ship
**Retired from active roadmap:** 2026-05-09
**Shipped version:** v3.2
**Cycle reference:** 2026-05-05__release-v3.2
**Verification report:** claude/cycles/2026-05-05__release-v3.2/verification_report.md
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-09

### Original Roadmap Entry

v3.2 Arc 2 Pre-Trade Research & Planning: PT-02 (Pre-Trade Research View frontend), PT-03 (Prospective Heat at Entry integration), PT-05 (Pre-Trade Entry Checklist). EPIC-03 governance hardening (OA-02–05). EPIC-04 documentation and security (BLG-FE-16, BLG-FE-21, BLG-SEC-05, BLG-GOV-18, BLG-GOV-11). 17/17 stories delivered. Verified 2026-05-07.


---

## RA:v4.3 — Governance Consolidation, QA Debt Clearance & Ops Hardening

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-29
**Shipped version:** v4.3
**Cycle reference:** 2026-05-29__release-v4.3
**Verification report:** claude/cycles/2026-05-29__release-v4.3/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-29

### Original Roadmap Entry

v4.3 Governance Consolidation, QA Debt Clearance & Ops Hardening. EPIC-01: v4.2 OA resolution (execution_prompt.md v3.32, qa_evidence_template.md v1.3, OPERATIONAL_GUIDE.md v4.13 §7.8 staging-only AC ref table; AI feature inventory v1.0). EPIC-02: QA debt clearance (Playwright for Arc5ComplianceSection; Arc 5 E2E test spec; CI pipeline baseline — BLG-QA-27 cleared; Playwright coverage matrix + Arc 5 coverage audit; 3 staging verifications: Claude thesis, ticker validation, cost alert). EPIC-03: Ops & security hardening (API key rotation policy + security register; staging parity audit v4.3; claude-audit-log performance baseline §16 — BLG-OPS-42 closed; ANTHROPIC_API_KEY added to staging permanently). EPIC-04: Frontend fixes + Arc 5 P&L (pre-entry price bug fix; Gemini→HAS_AI copy audit; Arc 5 compliance in monthly P&L). 18/18 stories delivered. Verified 2026-05-29.

---

## RA:v4.1 — Governance Hardening, Spec Debt, Arc 5 Compliance + SI-02 Pre-Planning

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-27 (backfilled — gap from prior manage_roadmap run)
**Shipped version:** v4.1
**Cycle reference:** 2026-05-26__release-v4.1
**Verification report:** claude/cycles/2026-05-26__release-v4.1/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-29 (backfill)

### Original Roadmap Entry

v4.1 Governance Hardening, Spec Debt, Arc 5 Compliance + SI-02 Pre-Planning. EPIC-01: execution_prompt.md v3.28 (merge-gate HARD GATE; OA-01), sprint_planning_prompt.md v3.7 (staging-only AC gate; OA-02), shared_standards.md v3.4, delivery_verification_prompt.md v2.6 (PR null guard; OA-04). EPIC-02: four API contracts documented (SI-03 red flag, SI-01 pre-entry, Arc 5 analytics, AI thesis). EPIC-03: Arc 5 composite score + Reports P&L section; POST /ai/check-daily-cost Telegram alert; Research view signal_type; arc5_compliance_section.md spec. EPIC-04: SI-02 pre-planning (gap analysis + 3 prereq docs); ANTHROPIC_API_KEY scope review; delivery_verification_prompt.md STEP 9.0; ops baselines. 14/15 stories delivered (ST-11 ACs 02-04 deferred to v4.3 as BLG-QA-28/29/30). Verified 2026-05-27.

---

## RA:v4.2 — Claude API Governance, SI-02 Pre-Work Readiness & Spec Debt

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-29
**Shipped version:** v4.2
**Cycle reference:** 2026-05-27__release-v4.2
**Verification report:** claude/cycles/2026-05-27__release-v4.2/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-29

### Original Roadmap Entry

v4.2 Claude API Governance, SI-02 Pre-Work Readiness & Spec Debt. EPIC-01: Claude API compliance & security (model version pinning, API key security review, accountability assignment, log hygiene). EPIC-02: Operational monitoring & baselines (api_performance_baseline update, first monthly cost review, thesis generation latency baseline). EPIC-03: Gemini→Claude spec debt clearance (audit trail backend, AI thesis contract, Playwright mock strategy, prompt caching assessment). EPIC-04: SI-02/SI-04 pre-planning (prerequisites checklist, scope definition, v4.1 review, namespace audit). 13/13 stories delivered. Verified 2026-05-29.

---

## RA:v4.4 — Governance Patches, SI-02 Pre-Planning Sprint & Ops Hardening

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-30
**Shipped version:** v4.4
**Cycle reference:** 2026-05-29__release-v4.4
**Verification report:** claude/cycles/2026-05-29__release-v4.4/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-30

### Original Roadmap Entry

v4.4 Governance Patches, SI-02 Pre-Planning Sprint & Ops Hardening. EPIC-01: v4.3 OA resolution — roadmap_prompt.md v6.6 (STEP 8.1 empty-Now-horizon advisory), sprint_planning_prompt.md v3.8 (frontend classification fast-path), execution_prompt.md v3.33 (auto-set deviations_filed on delegation clearance), qa_evidence_template.md v1.4 (delegated_qa DoQ sign-off both format variants), release_planning_prompt.md v2.32 (STEP 7 RESUME PRECHECK). EPIC-04: OPERATIONAL_GUIDE.md v4.19 §7.9 Staging URL Disambiguation. EPIC-02: SI-02 backend pre-planning — drift detection query pre-design, Arc 5 architecture review + ADR-001 (cached-synchronous), query index pre-assessment (3 indexes), background job ADR-SI02-001. EPIC-03: SI-02 FE+QA pre-planning — component pre-design (Option B), interaction spec (5 states, 13 DFT IDs), Playwright scenario pre-design (DFT-01–DFT-13). All 7 SI-02 pre-planning gate conditions met — SI-02 implementation sprint now unblocked. 13/13 stories delivered. Zero spec deviations. Verified 2026-05-30.

## RA:v4.5 — Governance Prompt Hardening, Audit Debt & SI-02 Spec Pre-Planning

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-30
**Shipped version:** v4.5
**Cycle reference:** 2026-05-30__release-v4.5
**Verification report:** claude/cycles/2026-05-30__release-v4.5/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-30

### Original Roadmap Entry

v4.5 Governance Prompt Hardening, Audit Debt & SI-02 Spec Pre-Planning. EPIC-01: execution_prompt.md v3.34 — four v4.4 OA patches: two-phase DEL terminal-status write (ST-01), pr_status sync after PR open (ST-02), LL-v4.5-EX-01 verification-class sub-criterion (ST-03), LL-v4.5-EX-02 spec_references policy for doc-creation stories (ST-04). EPIC-02: Agent role header standardization — 5 agent files updated to **Role:** format (AUD-2026-05-30-005). EPIC-03: SI-02 spec pre-sprint — §13 boundary review PASS (9 binding conditions; ST-06), drift score metric definition (4 metrics, 90-day window, green/amber/red bands; ST-07), data schema pre-definition (5 trade_plans columns + DS-07 migration; ST-08). All 4 v4.4 outstanding actions resolved. SI-02 sprint planning unblocked. 8/8 stories delivered. Zero spec deviations. Verified 2026-05-30.

---

## RA:v4.3 — Governance Consolidation, QA Debt Clearance & Ops Hardening

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-31 (backfill — execution notes block present in §1 after prior manage roadmap runs)
**Shipped version:** v4.3
**Cycle reference:** 2026-05-29__release-v4.3
**Verification report:** claude/cycles/2026-05-29__release-v4.3/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-31

### Original Roadmap Entry

v4.3 Governance Consolidation, QA Debt Clearance & Ops Hardening. v4.2 OA resolution: execution_prompt.md v3.32 (STEP 3.2.A + STEP 5.3/8 hard gate), qa_evidence_template.md v1.3, OPERATIONAL_GUIDE.md v4.13 (§7.8 staging-only AC ref table); AI feature inventory v1.0. QA debt: Playwright for Arc5ComplianceSection, Arc 5 E2E test spec, CI pipeline baseline (BLG-QA-27 cleared), coverage matrix + coverage audit. Ops/Security: API key rotation policy, security register, staging parity audit v4.3, claude-audit-log performance baseline §16. Frontend: pre-entry price bug fix, HAS_GEMINI→HAS_AI rename, Arc 5 compliance in monthly P&L. 18/18 stories delivered. Verified 2026-05-29.

---

## RA:v4.6 — SI-02 Behavioural Drift Detection & Arc 5 Completion

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-05-31
**Shipped version:** v4.6
**Cycle reference:** 2026-05-30__release-v4.6
**Verification report:** claude/cycles/2026-05-30__release-v4.6/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-05-31

### Original Roadmap Entry

v4.6 SI-02 Behavioural Drift Detection & Arc 5 Completion. EPIC-01 SI-02 Backend: DS-07 data migration (5 new trade_plans columns: signal_id, risk_percent_used, portfolio_value_at_entry, pre_entry_validation_snapshot, effective_settings_snapshot); POST /trade-plans updated to capture all 5 SI-02 fields; 4-metric behavioural drift service (entry_timing_drift, sizing_adherence, consecutive_loss_sizing, regime_context; 90-day window; §13 binding conditions); GET /analytics/behavioural-drift endpoint + API contract (behavioural_drift_contract.md) + openapi.yaml (60 total endpoints); 35-case SI-02 unit test suite. EPIC-03 Arc 5 Enablers: red_flag_events severity field (backfill + filter support; BLG-BE-16); Arc 5 hosting cost projection (current tier adequate; BLG-OPS-40); Arc 5 nav cohesion review (maintain current structure; BLG-FE-42); Red Flag Journal design review scope doc (gate 2026-06-21; BLG-FE-47). EPIC-04 Governance & Spec Debt: OA-01 System_status_report.md v4.4 correction; release_planning_prompt.md v2.33 STEP 1.4 gate scan (BLG-GOV-32/43); closed trade count audit (Q1=6, Q2=0, gate NOT MET — 6th deferral; BLG-GOV-33); Arc 4 data density trajectory Option A (BLG-GOV-34); Arc 6 Monte Carlo §13 PASS 10 binding conditions (BLG-GOV-45); trade plan schema audit 25 fields 0 orphaned (BLG-GOV-52); sprint close automation investigation — workflow functioning (BLG-GOV-41); external API spec template (BLG-SPEC-32); OA-02 roadmap_prompt.md v6.7 next_release advisory. EPIC-02 DEFERRED (data density gate NOT MET — 6th deferral; ST-06/07/08 returned to backlog; BLG-FEAT-25). 18/21 firm stories delivered (EPIC-02 gate-deferred); Verified_with_deviations (2 P3 staging deviations: BLG-OPS-44/45); 2026-05-31.

---

---

## RA:v5.0 — Governance Hardening, Product Correctness & SI-05 Pre-work

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-03
**Shipped version:** v5.0
**Cycle reference:** 2026-06-03__release-v5.0
**Verification report:** claude/cycles/2026-06-03__release-v5.0/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-03

### Original Roadmap Entry

v5.0 Governance Hardening, Product Correctness & SI-05 Phase 1 Pre-work. Theme: Close governance debt from AUD-2026-06-02, fix two product correctness issues that slipped v4.9, and complete SI-05 Phase 1 pre-work ahead of the 2026-06-21 gate clearance. 13 stories/4 EPICs. Governance patches: BLG-GOV-79/80/81/82/83. Product correctness: BLG-FEAT-43 (allocation_insufficient status + frontend badge), BLG-BE-25 (shared market cache), BLG-OPS-52 (Anthropic SDK staging verification). SI-05 Phase 1 pre-work: BLG-FE-60 (channel trade-off + PO decision — Telegram confirmed), BLG-GOV-86 (Telegram message format spec v1.0), BLG-GOV-87 (SI-02 re-entry criteria), BLG-GOV-88 (SI-04 §13 binding conditions decisions doc), BLG-BE-26 (SI-02 drift summary feasibility assessment). BLG-GOV-67 (SI-05 Phase 1 implementation) conditional — gate 2026-06-21. All 13 firm stories delivered. Verified 2026-06-03. Zero spec deviations. PRs #663–#666.

---

## RA:v5.1 — SI-05 Phase 1 & Governance Debt

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-04
**Shipped version:** v5.1
**Cycle reference:** 2026-06-21__release-v5.1
**Verification report:** claude/cycles/2026-06-21__release-v5.1/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-04

### Original Roadmap Entry

v5.1 SI-05 Phase 1 & Governance Debt. SI-05 Phase 1 weekly Telegram digest delivered (si05_digest_service.py; POST /digest/si05/send; 21 unit tests; BLG-GOV-67); BLG-SPEC-45 financial reporting scope confirmed OUT OF SCOPE; delivery_verification_prompt.md §-1.3 Tier 2 agent-mediated signer fix (v2.9→v3.0; LL-RP-v5.0-D-2); SignalCard allocation_insufficient badge Playwright E2E coverage (5 scenarios; BLG-FE-61 — 3-cycle recurrence closed); compliance_summary validation by code review (BLG-QA-43); staged verification sprint protocol document v1.0 (BLG-GOV-89). 6/6 stories. 1 P3 deviation (DEV-v51-EPIC01-01; BLG-SPEC-47 filed). PRs #675–#677. Verified_with_deviations 2026-06-21.

---

## RA:v5.2 — Governance Debt, SI-05 Ops & Spec Compliance

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-08
**Shipped version:** v5.2
**Cycle reference:** 2026-06-08__release-v5.2
**Verification report:** claude/cycles/2026-06-08__release-v5.2/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-08

### Original Roadmap Entry

v5.2 Governance Debt, SI-05 Ops & Spec Compliance. OA-01 + OA-02 governance patches (release_planning_prompt.md v2.34; execution_prompt.md v3.37); BLG-SPEC-47 resolved (DEV-v51-EPIC01-01 closed; Option(a) chosen); BLG-SPEC-48 contract authored (digest_endpoints.md v0.3); SI-05 operational hardening (BLG-BE-32 retry; BLG-BE-33 log table); deployment runbook v0.2 + health check procedure; 3 security reviews (model deprecation PASS; bot token PASS with recommendation; endpoint auth GAP_FOUND — BLG-BE-35 filed); endpoint coverage audit (50 routes; 6 gaps: BLG-SPEC-49–52); SI-05 QA acceptance protocol + edge case tests (26 total); effectiveness criteria (review 2026-07-04). 16/16 stories. Zero spec deviations. PRs #694–#697. Verified 2026-06-08.

---

## RA:v5.3 — Spec Debt, Security Hardening & Ops Governance

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-09
**Shipped version:** v5.3
**Cycle reference:** 2026-06-08__release-v5.3
**Verification report:** claude/cycles/2026-06-08__release-v5.3/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-09

### Original Roadmap Entry

v5.3 Spec Debt, Security Hardening & Ops Governance. All 6 known API contract gaps resolved (BLG-SPEC-49–52 contracts authored + openapi.yaml + test.py; BLG-SPEC-53 resolution plan; BLG-SPEC-54 completeness audit); POST /digest/si05/send API key authentication (BLG-BE-35); CI secret scanning gate via gitleaks (BLG-OPS-58); SI-05 Telegram failure alerting (BLG-OPS-57); 3 AI governance policy docs (AI model pin update policy BLG-GOV-108, AI audit log retention policy BLG-GOV-109, Arc 4 trade_plan data completeness audit BLG-GOV-110); SI-05 effectiveness review protocol + digest log schema validation (BLG-GOV-113/114); strategy_rules.md §11 parameter validation (BLG-GOV-104); SI-02 frontend activation gate criteria precision (BLG-GOV-107); QA acceptance criteria template (BLG-QA-51); tax year P&L boundary tests (BLG-QA-52); SI-05 Playwright E2E coverage (BLG-QA-53); Playwright coverage matrix updated (BLG-QA-54); Red Flag Journal UX review (BLG-FE-66); BLG-FE-64 design review scope definition (BLG-FE-67); LL-v5.2-P4-01/02 carry-forwards resolved. 24/24 stories. Zero spec deviations. PRs #722–#725. Verified 2026-06-09. completed_cycle_count = 39.


---

## RA:v5.4 — Ops Monitoring, UX Debt Clearance & Governance Patches

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-10
**Shipped version:** v5.4
**Cycle reference:** 2026-06-09__release-v5.4
**Verification report:** claude/cycles/2026-06-09__release-v5.4/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-10

### Original Roadmap Entry

v5.4 Ops Monitoring, UX Debt Clearance & Governance Patches. ST-01 (BLG-OPS-60): v5.3 endpoints added to api_performance_baseline.md (5 endpoints with live Render measurements); ST-02 (BLG-FE-56): pre-entry override UX spec (pre_entry_override_ux_spec.md); ST-04 (BLG-GOV-92): SI-05 Phase 2 activation criteria doc (si05_phase2_activation_criteria.md, PO-approved). ST-03 (BLG-FE-64) returned to backlog — date gate 2026-06-21 not met; eligible from next cycle. 3/4 firm stories. Zero spec deviations. PRs #734–#736. Verified 2026-06-10. completed_cycle_count = 40.


---

## RA:v5.5 — SI-05 Effectiveness Review, Governance Hardening & UX Debt Clearance

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-16
**Shipped version:** v5.5
**Cycle reference:** 2026-06-10__release-v5.5
**Verification report:** claude/cycles/2026-06-10__release-v5.5/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-16

### Original Roadmap Entry

v5.5 SI-05 Effectiveness Review, Governance Hardening & UX Debt Clearance.

---

## RA:v5.6 — Research Performance, SI-05 UX Improvements & Governance Patches

**Original roadmap location:** §3 Now (current_roadmap.md)
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-16
**Shipped version:** v5.6
**Cycle reference:** 2026-06-16__release-v5.6
**Verification report:** claude/cycles/2026-06-16__release-v5.6/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-16

### Original Roadmap Entry

v5.6 Research Performance, SI-05 UX Improvements & Governance Patches. SI-05 digest deep links + N/A reason clarification (BLG-FE-73/74, ST-01/02). Performance latency hardening — 4 endpoints: concentration-status 5-min TTL FX cache; red-flag-journal schema-once guard; behavioural-drift schema-once + 15-min cache; research 15-min per-ticker TTL + screener invalidation (BLG-OPS-22/62/63/64, ST-04/05/06/07). PT-04 gate re-verification: 13/20 closed trades — NOT MET (BLG-GOV-106, ST-08). Arc 5 QA completion criteria: BLG-QA-26 gate updated (BLG-QA-45, ST-09). Arc 5 test scenario assessment: 3 P3 Playwright gaps BLG-QA-56/57/58 (BLG-QA-49, ST-10). Anthropic API cost trend: stable, est. $0.05–$0.15/month (BLG-OPS-65, ST-11). ST-03 (BLG-FE-64) conditional — returned at planning (gate 2026-06-21 not cleared). 10/10 firm stories. Zero spec deviations. PRs #764–#766. Verified 2026-06-16. completed_cycle_count = 42. Governance patches: sprint_planning_prompt.md date gate advisory (BLG-GOV-116, ST-01); execution_prompt.md pr_status mandatory persist + branch ordering gate (BLG-GOV-117, ST-02; LL-v5.5-EX-02); qa_evidence commit advisory (BLG-GOV-118, ST-03; LL-v5.5-EX-01). Trade count gate-monitoring view GET /portfolio/gate-metrics + SI-05 data density line (BLG-BE-34/GOV-120, ST-04/05). API performance baseline complete — 18 endpoints measured v2.8–v5.4 (BLG-OPS-13/54/61, ST-06/07/08). Formal regression test suite baseline 387 scenarios / 66 endpoints (BLG-QA-50, ST-09). SI-05 user journey map + BLG-FE-73/74 friction (BLG-FE-65, ST-10). ST-11–14 returned — gate dates 2026-06-21/2026-07-04 not met. 10/14 firm stories. Zero spec deviations. PRs #751–#753. Verified 2026-06-16. completed_cycle_count = 41.


---

## RA:v5.7 — Staging Verification Completion, SI-05 Effectiveness Review & Engineering/Governance Patches

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-17
**Shipped version:** v5.7
**Cycle reference:** 2026-06-16__release-v5.7
**Verification report:** claude/cycles/2026-06-16__release-v5.7/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-17

### Original Roadmap Entry

v5.7 Staging Verification Completion, SI-05 Effectiveness Review & Engineering/Governance Patches. Production latency verifications: concentration-status p95=755ms (BLG-OPS-66, ST-01); red-flag-journal p95=872ms (BLG-OPS-67, ST-02); behavioural-drift p95=677ms cached (BLG-OPS-68, ST-03); research view p95=105ms (BLG-OPS-69, ST-04). SI-05 deep links mobile Telegram staging confirmed (BLG-FE-75, ST-05; 2 in-sprint bug fixes). Arc 5 Playwright coverage gaps closed: SC-SI-01d (BLG-QA-56, ST-06); SC-RFJ-04 (BLG-QA-57, ST-07); SC-ARC5-05 (BLG-QA-58, ST-08). Lazy-import pattern documented in backend_engineering_patterns.md v1.1 (BLG-BE-36, ST-10). Dual sign-off class confirmed in execution_prompt.md §5.3 (BLG-GOV-123, ST-11; LL-v5.6-DV-03 resolved). ST-09 (BLG-FE-64) conditional — 4th deferral, gate 2026-06-21. EPIC-03 (ST-12/13/14) gate-deferred 2026-07-04. 10/10 firm Sprint 1 stories. Zero spec deviations. PRs #781/782. Verified 2026-06-17. completed_cycle_count = 43.


---

## RA:v5.8 — RFJ UX Design Completion, SI-05 Effectiveness Review & Production Hardening

**Original roadmap location:** §1 Current Version / Release Summary §8
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-17
**Shipped version:** v5.8
**Cycle reference:** 2026-06-17__release-v5.8
**Verification report:** claude/cycles/2026-06-17__release-v5.8/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-17

### Original Roadmap Entry

v5.8 RFJ UX Design Completion, SI-05 Effectiveness Review & Production Hardening. FRONTEND_URL production env var configured on Render backend (trading-assistant-api-c0f9.onrender.com) — restores SI-05 deep-link functionality; deployment runbook v0.3 updated (ST-03; BLG-OPS-70 AC-04 deferral filed). Governance model complexity assessment produced — GCA-2026-06-17; complexity confirmed secondary factor (not root cause); 7 simplification candidates BLG-GOV-123–129 filed (ST-04; BLG-GOV-101 closed). ST-01/02 (BLG-FE-64/41) returned — gate 2026-06-21 (5th deferral). EPIC-02 (ST-05/06/07) gate-deferred 2026-07-04 (3rd consecutive deferral). 2/7 stories delivered (2/4 firm Sprint 1). Zero spec deviations. PR #790. Verified 2026-06-17. completed_cycle_count = 44.

---

## RA:v6.0 — Signal Correctness, User Intelligence & SI-05 Effectiveness

**Original roadmap location:** §3 Delivery Plan — Horizon: Now
**Status at retirement:** ✅ Complete
**Retired from active roadmap:** 2026-06-22
**Shipped version:** v6.0
**Cycle reference:** 2026-06-19__release-v6.0
**Verification report:** claude/cycles/2026-06-19__release-v6.0/verification_report.md
**Decision log reference:** N/A
**Retirement confirmed by:** PMO Lead — manage roadmap STEP 11, post-ship closure 2026-06-22

### Original Roadmap Entry

Release v6.0 — Signal Correctness, User Intelligence & SI-05 Effectiveness. Theme: Correct signal suggested_shares calculation (P0 correctness fast-track BLG-BE-36 — every signal card shows wrong share counts); Trader's Morning Briefing dashboard (BLG-FEAT-46, P1 user-value); net-of-costs performance tracking (BLG-FEAT-20, P1 user-value); screener data quality telemetry (BLG-FEAT-47, P1); SI-05 deep link AC-04 staging confirmation (BLG-OPS-70); RFJ design review pre-brief (BLG-FE-64, gate 2026-06-21, 6th attempt — cleared); Red Flag Journal visual design review (BLG-FE-41, gate 2026-06-21); SI-05 Phase 1 effectiveness reviews (BLG-GOV-112/115/130, gate 2026-07-04); SI-05 latency baseline (BLG-OPS-59, gate 2026-07-04). Product Value Alert resolved. Skill-Silo constraint: G+D+P ≤ 60% per sprint (roadmap_prompt.md v7.4 ceiling — note: v7.5 corrects to 40%). 11/11 stories delivered. 2 P3 process deviations (ST-11), accepted under PO gate-override authority. Verified_with_deviations. PRs #808–822. Verified 2026-06-22. completed_cycle_count = 46.
