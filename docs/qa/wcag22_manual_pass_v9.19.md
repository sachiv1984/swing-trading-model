**Owner:** QA & Testing Owner; Head of UX & Design
**Class:** Planning Document (Class 4)
**Status:** Active — automated pass and screen-reader listen-through recorded
**Version:** 1.3
**Last Updated:** 2026-12-17 (screen-reader listen-through recorded: Windows Narrator, all journeys pass except chart announcements, BLG-FE-350; BLG-QA-285); prior — 2026-12-11 (EPIC-01 PR review: inferred cells marked, listen-through tracked as BLG-QA-285, BLG-FE-349 fixed, chat renamed Ask the AI); prior — 2026-12-11 (automated pass recorded per the ST-12 ruling; manual part cut to a screen-reader listen-through, ST-12, EPIC-01, v9.19); prior history retained — see prior entries in version control
**Cycle:** 2026-12-10__release-v9.19 (ST-12, BLG-QA-270)

---

# WCAG 2.2 AA pass: keyboard, screen reader and reflow

## Purpose

This is the dated record BLG-QA-270 asks for: pass or fail for each criterion in its Problem statement, for each of four core journeys, with a backlog item for every failure.

**Method (ruling 2026-12-11, the user as QA & Testing Owner / Head of UX & Design):** the criteria are checked by an automated Playwright run, `tests/e2e/wcag22-journeys.spec.js`, which runs in CI on every PR. A short manual screen-reader listen-through covers what automation cannot hear (see [Screen-reader listen-through](#screen-reader-listen-through)).

## Automated run

| Field | Value |
|-------|-------|
| Date of run | 2026-12-11 |
| Run by | Sprint Execution Engine (local Playwright, Chromium); repeated in CI on every PR |
| Build | branch `exec/2026-12-10__release-v9.19/EPIC-01`, production build with mocked API (journey data from the CI-green fixtures in `tests/e2e/fixtures/wcag22-journeys.js`) |
| Result | 43 tests passed. Every finding is listed in the spec's KNOWN baseline with its backlog item; each baseline entry covers named elements only, and an entry that stops occurring fails the run |
| Themes | Light and dark (every journey page and overlay runs in both) |
| Viewports | 1280 × 800, and 320 × 640 (equivalent to 1280 px at 400% zoom) |

### How each criterion is checked

The detectors are in `tests/e2e/fixtures/wcag22-checks.js`. Each one has a negative control: it must find a planted fault on a bad sample page and nothing on its good twin. One bad sample per detector is built from what the real library renders (for example Recharts' empty `<title>`).

| Criterion | Automated check | What it cannot see |
|-----------|-----------------|--------------------|
| 2.1.1 Keyboard | Tab walk from the top of each page: every visible, enabled control in `main` is reached, and the walk must finish. Elements with a pointer cursor are flagged unless a focusable control inside them plainly does the same thing (a disclosure button, or a control covering most of the area). Each overlay is opened with Enter on its trigger | Whether every control does the right thing when pressed (the journeys open the main overlays and submit the forms) |
| 2.1.2 No keyboard trap | Focus never stays on one element for repeated Tab presses (a date input may use one press per field), and never loops back without reaching the rest of the page. Each overlay closes by keyboard: Escape, or its own Close/Cancel control | Traps that only appear after typing |
| 2.4.11 Focus not obscured | At every Tab stop, at 1280 px and 320 px, the focused element is not fully covered by a fixed or sticky element (mobile header, sticky bars, toasts including the first-visit "Press ⌘K" tip). Sampled at the centre and four corners | Partial cover (which 2.4.11 allows) |
| 1.4.10 Reflow | At 320 px: the page does not scroll sideways; no box scrolls sideways unless it holds a table, grid or chart (the 2D-content exception); no text that was whole at 1280 px is cut off | Overlap without clipping |
| 1.4.12 Text spacing | With line height 1.5, paragraph spacing 2×, letter spacing 0.12em and word spacing 0.16em applied, no element newly clips its text | Overlap of absolutely positioned text |
| 3.3.1 Error identification | The journey forms are submitted with a required field empty; a field must be `aria-invalid` with a linked message | Wording quality |
| 3.3.3 Error suggestion | Follows 3.3.1: no message means no suggestion. Message wording is judged against `design_system.md` §Error Messages when forms are fixed | — |
| 2.5.8 Target size | axe `target-size` (wcag22aa) on every journey page at both viewports; also in `accessibility-axe-scan.spec.js` since ST-11 | — |
| 1.4.1 Use of colour | Red figures need a sign or a label ("Loss", "Stop", a column header); colour dots need text beside them; a money gain in the loss colour is flagged | Colour meaning in charts (covered by 1.1.1) |
| 1.1.1 Non-text content | Every chart SVG or canvas has a non-empty name or description on the chart itself, or a figure caption | Whether the alternative is useful (listen-through) |

## Journeys and results

Each cell is the result of the automated run on 2026-12-11, except cells marked *inferred*, which come from the forms list in `design_system.md` §Error Messages 5 and were not exercised. **Fail** cells name their backlog item. The detectors were checked by a code review (2026-12-11) before this record; its fixes found the BLG-FE-351, -352 and -353 failures and two more 2.4.3 cases. The first CI run (fonts wider than the local run's) found more 1.4.10 instances of the same failures, added to those items: the Positions Strategy Compliance card, the Trade History filter selects, the Signals "Plan this" link and "Entered" badge, the Performance report tabs and the R-Multiple Analysis card header.

### Journey 1: Daily review

Dashboard (`/#/DashboardHome`) → Positions (`/#/positions`, table view) → Daily Position Monitor (overlay) → Ask the AI chat (overlay) → Risk Dashboard (`/#/RiskDashboard`) → Notifications (`/#/notifications`); command palette (Ctrl+K) and the first-visit "Press ⌘K" tip.

| Criterion | Result | Notes | Item |
|-----------|--------|-------|------|
| 2.1.1 | Pass | | |
| 2.1.2 | Pass | Advisory, not a failure: the Ask the AI chat does not close with Escape; its own Close button closes it by keyboard | |
| 2.4.11 | Pass | Includes the fixed mobile header at 320 px and the "Press ⌘K" toast | |
| 1.4.10 | **Fail** | At 320 px Notifications cuts off titles and messages (e.g. "LGEN is within 5% of your stop loss (220…") with no way to read the rest | BLG-FE-353 |
| 1.4.12 | Pass | | |
| 3.3.1 | N/A | No form is submitted in this journey | |
| 3.3.3 | N/A | No form is submitted in this journey | |
| 2.5.8 | Pass | | |
| 1.4.1 | Pass | Counts and heat use colour with a label ("Red flags", "Portfolio heat"); P&L carries a sign | |
| 1.1.1 | **Fail** | Risk Dashboard "Sector & Regime Exposure Trend" chart has no text alternative | BLG-FE-350 |

### Journey 2: Exit a position

Positions (table view) → a row's Exit button → Exit Position dialog (opened by keyboard; submitted with Exit Price empty) → Trade History (`/#/TradeHistory`).

| Criterion | Result | Notes | Item |
|-----------|--------|-------|------|
| 2.1.1 | **Fail** | Trade History sortable column headers are mouse-only; a row with journal notes expands only on click | BLG-FE-345, BLG-FE-351 |
| 2.1.2 | Pass | | |
| 2.4.11 | Pass | | |
| 1.4.10 | **Fail** | At 320 px the Trade History "1W / 1L" card subtitle is cut off | BLG-FE-353 |
| 1.4.12 | Pass | | |
| 3.3.1 | **Fail** | Confirm Exit is disabled while the form is invalid, so no error is shown | BLG-FE-342 |
| 3.3.3 | **Fail** | No error message, so no suggestion | BLG-FE-342 |
| 2.5.8 | Pass | | |
| 1.4.1 | Pass | | |
| 1.1.1 | N/A | No chart in this journey | |

### Journey 3: Signal to entry

Signals (`/#/Signals`) → Screener (`/#/Screener`) and its add-to-watchlist panel → Trade Plan (`/#/TradePlan`, submitted with Ticker empty) → Trade Entry (`/#/TradeEntry`, submitted empty).

| Criterion | Result | Notes | Item |
|-----------|--------|-------|------|
| 2.1.1 | **Fail** | Screener sortable column headers (Price, ATR, Signal) are mouse-only | BLG-FE-345 |
| 2.1.2 | Pass | Advisory, not a failure: the Screener add-to-watchlist panel does not close with Escape; its own Cancel button closes it by keyboard | |
| 2.4.11 | Pass | | |
| 1.4.10 | **Fail** | At 320 px the signal card's Dismiss button widens the page to 404 px; the Trade Plan section index scrolls sideways | BLG-FE-347, BLG-FE-352 |
| 1.4.12 | **Fail** | The Signals market filter clips "All Markets" with text spacing applied | BLG-FE-348 |
| 3.3.1 | **Fail** | Save Plan and Create Position are disabled while the form is invalid, so no error is shown | BLG-FE-342 |
| 3.3.3 | **Fail** | No error message, so no suggestion | BLG-FE-342 |
| 2.5.8 | Pass | | |
| 1.4.1 | Pass | Stop prices in red sit beside a "Stop" label | |
| 1.1.1 | N/A | No chart in this journey | |

### Journey 4: Weekly review

Weekly Digest (`/#/WeeklyDigest`) → Performance (`/#/Performance`, Summary) → Performance Analytics (`/#/Performance?section=analytics`), with a heatmap month detail opened by keyboard → Journal (`/#/Journal?section=reflections`).

| Criterion | Result | Notes | Item |
|-----------|--------|-------|------|
| 2.1.1 | **Fail** | Tag Performance sortable column headers (Count, Win Rate, Total P&L) are mouse-only | BLG-FE-345 |
| 2.1.2 | Pass | | |
| 2.4.11 | Pass | | |
| 1.4.10 | **Fail** | At 320 px the report download row and the heatmap legend widen the page to 332 px; the Performance section index, the analytics tab list and the Journal tabs scroll sideways | BLG-FE-347, BLG-FE-352 |
| 1.4.12 | Pass | | |
| 3.3.1 | **Fail** (inferred, not run) | Not submitted in this run. The Trade reflection form is listed as non-conforming in `design_system.md` §Error Messages 5 | BLG-FE-342 |
| 3.3.3 | **Fail** (inferred, not run) | As 3.3.1 | BLG-FE-342 |
| 2.5.8 | Pass | | |
| 1.4.1 | Pass | P&L carries a sign throughout. Separate colour defect, fixed at the EPIC-01 PR review: the Top 5 Losing Trades list showed a winning trade in the loss colour, and Market Comparison showed the worst performer's gain as a loss | BLG-FE-349 (fixed) |
| 1.1.1 | **Fail** | Portfolio Growth, Underwater Equity Curve, Time-Based Analysis, R-Multiple Analysis and Win Rate by Month charts have no text alternative | BLG-FE-350 |

### Findings outside the ten criteria

| Criterion | Finding | Item |
|-----------|---------|------|
| 2.4.3 Focus order | Focus goes to the page body, not back to the opener, when the Exit Position dialog, the Daily Position Monitor, the Screener add-to-watchlist panel, the Ask the AI chat or the command palette closes | BLG-FE-346 |

## Screen-reader listen-through

**Recorded 2026-12-17 (BLG-QA-285).** A person runs this once, for 20–30 minutes, with VoiceOver (macOS) or NVDA (Windows), on staging, in either theme. It covers only what automation cannot hear. Record any failure as a backlog item and add its ID below.

| Field | Value |
|-------|-------|
| Date | 2026-12-17 |
| Tester | The user (QA & Testing Owner), in session |
| Screen reader and version | Windows Narrator (version not recorded). The method names VoiceOver or NVDA; Narrator was used instead, at the tester's choice |
| Browser and OS | Windows; browser not recorded |

| Journey | Listen for | Result (Pass/Fail) | Notes | Item |
|---------|------------|--------------------|-------|------|
| Daily review | Dashboard headings read in order (h1 → h2 → h3); Positions table announces column headers with each cell; the Daily Position Monitor announces its title when it opens | Pass |  |  |
| Exit | The Exit dialog announces "Exit Position" and each field's label; after confirming, the success message is announced | Pass |  |  |
| Signal to entry | Signal cards read ticker, price and stop in a sensible order; the Trade Plan checklist announces each item and its checked state | Pass |  |  |
| Weekly review | Performance section index and tabs announce the selected tab; the heatmap month detail announces its title; charts are announced (expected to fail until BLG-FE-350 ships) | Fail | Charts are not announced, as expected; the other checks in this row pass | BLG-FE-350 |

## Sign-off

- Automated pass recorded with a backlog item for every failure: ☑ (2026-12-11)
- Screen-reader listen-through recorded: ☑ (2026-12-17; one expected failure, BLG-FE-350)
- Once the listen-through is recorded, add its date to the ST-12 row of `claude/cycles/2026-12-10__release-v9.19/qa_evidence_EPIC-01.md`.
