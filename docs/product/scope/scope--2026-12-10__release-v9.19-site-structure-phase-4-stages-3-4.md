Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.19
Cycle: 2026-12-10__release-v9.19
Last Updated: 2026-12-17 (post-ship closure `2026-12-10__release-v9.19` STEP 4 — Active → Superseded); prior — 2026-12-10 (created; Release Planning `2026-12-10__release-v9.19` STEP 2)

Superseded by: v9.19 ship — 2026-12-17
Changelog: docs/product/changelog.md#v9.19
Verification report: claude/cycles/2026-12-10__release-v9.19/verification_report.md
Cycle: 2026-12-10__release-v9.19

## Release Scope — v9.19 Site Structure & Usability, Phase 4 (stages 3–4) and v9.18 follow-ups

42 items across 6 EPICs, 27.95 estimated days (the top of the confirmed ~24–28 day band, per "use full capacity"). Acceptance criteria: `claude/cycles/2026-12-10__release-v9.19/stage4_backlog_slice.md`. Roadmap: `current_roadmap.md` §1 (Next planned release v9.19) and the §3 Phase 4 programme plan (DL-089), whose stages 3 and 4 are seated in full.

### Items in scope
| S2-ID | Epic | Description |
|-------|------|-------------|
| S2-01 | EPIC-01 | Say in the app what it is for, explain its core terms, and use one product name (`BLG-UX-16`) |
| S2-02 | EPIC-01 | Fix or remove the sidebar "Docs" link that points nowhere (`BLG-FE-309`) |
| S2-03 | EPIC-01 | Tell the user where their data goes, and fix two misleading labels (`BLG-UX-18`) |
| S2-04 | EPIC-01 | Decide one rule for strategy-rule references (§) in user-visible copy (`BLG-UX-14`) |
| S2-05 | EPIC-01 | Plain-language copy fixes found by the content review (`BLG-FE-310`) |
| S2-06 | EPIC-01 | Adopt one written standard for error messages (`BLG-SPEC-240`) |
| S2-07 | EPIC-01 | Mark up the Dashboard's section titles as headings (`BLG-FE-313`) |
| S2-08 | EPIC-01 | Give custom controls a visible focus ring and respect reduced motion (`BLG-FE-314`) |
| S2-09 | EPIC-01 | Replace the decorative gradient buttons with one solid primary button (`BLG-FE-321`) |
| S2-10 | EPIC-01 | Use tabular (fixed-width) numerals for every price, P&L, R and % figure (`BLG-FE-322`) |
| S2-11 | EPIC-01 | Widen the CI accessibility scan to WCAG 2.2 rules, dialogs and transient states (`BLG-QA-269`) |
| S2-12 | EPIC-01 | Run one manual keyboard, screen-reader and reflow pass against WCAG 2.2 AA (`BLG-QA-270`) |
| S2-13 | EPIC-02 | Split the JavaScript bundle by route and drop duplicate libraries to meet the performance budget (`BLG-FE-315`) |
| S2-14 | EPIC-02 | Stop the Dashboard fetching the same data several times on load (`BLG-FE-316`) |
| S2-15 | EPIC-02 | Stop page headers starting invisible, so they do not delay the largest paint (`BLG-FE-317`) |
| S2-16 | EPIC-02 | Stop publishing the front-end source map on GitHub Pages (`BLG-OPS-221`) |
| S2-17 | EPIC-02 | Remove the legacy placeholder data written to localStorage on every load (`BLG-FE-319`) |
| S2-18 | EPIC-02 | Separate price movement from currency movement in US trade P&L (`BLG-FEAT-102`) |
| S2-19 | EPIC-02 | Show on Positions whether each position is getting closer to its stop (`BLG-UX-20`) |
| S2-20 | EPIC-02 | Test the phone path: 320 px reflow on every route, and the Telegram-link → Dashboard journey on a mobile profile (`BLG-QA-272`) |
| S2-21 | EPIC-03 | INTC 2026-09-08 trade appears twice in trade history (`BLG-BE-228`, P2) |
| S2-22 | EPIC-03 | Debrief "R achieved" uses the position's starting stop but is compared with the plan's R target (`BLG-BE-226`, P2) |
| S2-23 | EPIC-03 | Debrief number check leaves out the focus sentence on every trade that went to plan (`BLG-AI-35`, P2) |
| S2-24 | EPIC-03 | Dashboard briefing "Ask the AI" sends the summary as a string, so every question is rejected (`BLG-FE-328`, P2) |
| S2-25 | EPIC-03 | Review a sample of real output soon after any change to AI-generated text ships (`BLG-GOV-431`, P2) |
| S2-26 | EPIC-04 | Add noindex and a disallow-all robots.txt to the front end (`BLG-SEC-49`, P2) |
| S2-27 | EPIC-04 | Red flag events retention policy (`BLG-BE-24`, P2) |
| S2-28 | EPIC-04 | Red flag events table archiving strategy (`BLG-OPS-41`, P2) |
| S2-29 | EPIC-04 | Stop the weekly market-data volume check timing out on the production report (`BLG-OPS-223`, P2) |
| S2-30 | EPIC-04 | Confirm the v9.18 tables exist on production after deploy (`BLG-OPS-224`) |
| S2-31 | EPIC-04 | Populate the cost-by-feature-area report with a full month of production data (`BLG-OPS-201`) |
| S2-32 | EPIC-05 | Tell the user when a stock split is detected on a held position (`BLG-BE-231`, P2) |
| S2-33 | EPIC-05 | Make Trade History restore the stored rules option every time (`BLG-FE-339`, P2) |
| S2-34 | EPIC-05 | Triage page-content incomplete colour-contrast on the non-strict axe scans and widen the strict set (`BLG-QA-281`, P2) |
| S2-35 | EPIC-05 | Repeat the Stop Freshness manual check with stamped positions (`BLG-QA-229`) |
| S2-36 | EPIC-05 | "Alerts Dismissed (7d)" computation differs from its definition (`BLG-SPEC-205`) |
| S2-37 | EPIC-05 | numpy 2.5 needs Python 3.12; check pinned bumps resolve on the pinned Python before they land (`BLG-TECH-24`) |
| S2-38 | EPIC-06 | Commit execution_state.json to main with the Executing status at sprint start (`BLG-GOV-430`, P2) |
| S2-39 | EPIC-06 | Fail future-dated and round-number timestamps in the execution state consistency check (`BLG-GOV-432`) |
| S2-40 | EPIC-06 | Give Release Planning a seating tier for items a rebalance commits outside a programme phase (`BLG-GOV-433`) |
| S2-41 | EPIC-06 | Check at commit time that every backlog ID the diff mentions exists (`BLG-QA-279`) |
| S2-42 | EPIC-06 | Decide whether the strategy-copy lint should fail CI, and whether the 200-day MA belongs in the constants module (`BLG-GOV-389`) |

### Items explicitly deferred
| Item | Reason | Target |
|------|--------|--------|
| `BLG-SEC-48` (P2) | Held by §1.4c step 0: the Phase 4 programme plan's access-remedy row places it at v9.20 | v9.20 |
| `BLG-TECH-21` (P2) | Standing §1.4c override: needs a dedicated single-EPIC release | v10.0 |
| `BLG-GOV-421` (P2, remainder) | Remainder is a check on the next `claude/system/` PR (v9.18 closure §6 row 1), not sprint work | Next `claude/system/` PR |
| `BLG-FEAT-73` (P1) | Data-quality gate; its re-check needs a production `trade_plans` count the governed environment cannot read | Unscheduled |
| `BLG-FEAT-76` | Hard-blocked on `BLG-FEAT-73` | Unscheduled |
| `BLG-GOV-200`, `BLG-GOV-201` | No acceptance criteria (closure §6 row 5: add ACs or kill before seating) | Unscheduled |
| `BLG-GOV-178` | Remaining scope is `BLG-GOV-399` | Unscheduled |
| `BLG-GOV-408` | ✅ COMPLETE (rebalance `2026-11-18__scheduled`); archived at the next `groom backlog` | — |
| `BLG-GOV-419` | Both ACs now met (AC 2 shown by this run's post-clearance scan); banner at the next `groom backlog` | — |
| `BLG-OPS-53` | Gate cleared this run; the Ops round-robin turn could not fit its 1.0d | Later release |
| 229 other ready items (97.35 days) | Capacity | Later releases |

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-10__release-v9.19
