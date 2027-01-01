Owner: Facilitator
Class: Operational Record (Class 3)
Status: Active
Design Gate Required: true
Last Updated: 2026-12-31 (created this run)
Lifecycle Guide: claude/charter/document_lifecycle_guide.md

---

# Cycle Summary — Release Planning 2026-12-31__release-v9.23

**Release:** v9.23 — Page Clarity, App Resilience and Backlog Clearance

**Run type:** a release named in roadmap §1 with no committed-items section. The Product Owner chose to plan without the rebalance that v9.22's closure asked for (2026-12-31).

**Anchor scope:**
- **Screens (EPIC-01, EPIC-02):** the site review findings (default Positions view, Screener Hits count, "Fill Price" names, real fee rates), one line of portfolio value on the Dashboard, a value chart on Performance, and one download of all records.
- **Resilience (EPIC-03):** a failing component no longer blanks the app, and notification pages match what was sent.
- **Data (EPIC-04):** UK pence and US currency guesses, debrief stops, split-adjusted plans, and closed plans that stay closed.
- **AI, security and CI (EPIC-05):** the AI output reviews due from 2027-01-05, v9.22's wording gaps, the Alpaca key, and shorter failing runs.
- **Tests (EPIC-06):** the overdue quarterly re-run, mocks that match the API, and checks that fail when they should.
- **Governance (EPIC-07):** the seating method as one rule, an issue for every recurring duty, and API and data model documents.

**Capacity:** ~48–56 days, the same doubled band as v9.21 and v9.22, by user instruction. **55.10 days of stories plus a 0.84-day ceremony reserve, 99.9% of the ceiling.**

**Scope:** 108 stories, one per backlog item, across 7 EPICs.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 — Dashboard, Positions and Trade Entry (build-and-ship) | 16 | 7.25 |
| EPIC-02 — Performance, Trade Plan and Records (build-and-ship) | 17 | 8.75 |
| EPIC-03 — App Resilience, Accessibility and Notifications (build-and-ship) | 15 | 6.00 |
| EPIC-04 — Backend Data Correctness | 22 | 10.40 |
| EPIC-05 — AI Output, Security and Operations | 8 | 4.55 |
| EPIC-06 — Test Coverage and Reliability | 19 | 10.45 |
| EPIC-07 — Governance Process and Specifications | 11 | 7.70 |

**Product mix:** 67 frontend and backend items, 30.50d, 55% of effort (v9.22: 42%).

**Selection:** ready pool 111 items, 59.60 days. The 9 ready P2 items came first (4.95d), then two closure-named items (1.15d), then 35 round-robin passes over P3-next (97 items, 49.00d).

**Backlog after this release:** 3 ready items (4.50d), 23 ungated items not ready, 38 P3-parked and P4 items (15.70d) and 93 gated items. The next `groom backlog` needs to refill P3-next.

**Deferred:** `BLG-TECH-21` (P2, needs its own release), and the other items listed in the scope document with their reasons.

**Escalations:** none raised.

## Design Gate Decisions Needed

- **Dashboard and Positions:** what the Earnings card shows when a lookup fails (ST-07), the portfolio line (ST-05), wording for old signals (ST-08), and one rule for UK earnings (ST-16).
- **Performance:** the value chart (ST-18), "not enough history" (ST-17), which window Discipline & Compliance uses (ST-21), one "Not enough trades" block or two (ST-22), and heatmap tiles (ST-23).
- **Trade Plan:** whether an edit may fill an empty regime (ST-29), and checklist edits after entry (ST-30).
- **Weekly Digest:** the "Weekly review" name (ST-31) and the 7-day window (ST-32).
- **App shell:** the error fallback (ST-34), brand text contrast (ST-35), resolved Signal cards (ST-40), and unsaved Settings edits (ST-41).
- **Notifications:** Telegram not configured (ST-46) and the "Notified" column (ST-47).

## Next Step

⚠ DESIGN GATE REQUIRED before plan sprint — 46 items classified as UI-facing. Run: `run design-gate --cycle 2026-12-31__release-v9.23`
