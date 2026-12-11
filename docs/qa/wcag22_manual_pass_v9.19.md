**Owner:** QA & Testing Owner; Head of UX & Design
**Class:** Planning Document (Class 4)
**Status:** Active — awaiting the manual run
**Version:** 1.0
**Last Updated:** 2026-12-11 (run sheet prepared, ST-12, EPIC-01, v9.19, BLG-QA-270)
**Cycle:** 2026-12-10__release-v9.19 (ST-12, BLG-QA-270)

---

# Manual WCAG 2.2 AA pass: keyboard, screen reader and reflow

## Purpose

Axe (`tests/e2e/accessibility-axe-scan.spec.js`, WCAG 2.2 AA tag set since ST-11) cannot settle the criteria below. This sheet is the dated record BLG-QA-270 asks for: one person walks four core journeys and records pass or fail per criterion. **Every failure gets a backlog item** (via `/backlog-add`), and its ID goes in the Item column.

## Run details (fill in)

| Field | Value |
|-------|-------|
| Date of run | |
| Tester | |
| Environment | Staging (`https://` staging URL), build commit: |
| Browser and OS | |
| Screen reader | VoiceOver (macOS/iOS) or NVDA (Windows), version: |
| Themes covered | Light ☐ Dark ☐ |

## Conditions

Run each journey under every condition. Record a criterion as **Fail** if it fails under any condition, and say which in Notes.

1. **Keyboard only:** no mouse or trackpad. Tab, Shift+Tab, Enter, Space, arrow keys, Escape.
2. **Screen reader:** the same journey with VoiceOver or NVDA on, by headings, landmarks and Tab.
3. **Reflow:** browser window 1280 px wide at 400% zoom, and separately a 320 CSS px wide viewport (DevTools device mode).
4. **Text spacing:** apply the WCAG 1.4.12 overrides (line height 1.5, paragraph spacing 2×, letter spacing 0.12em, word spacing 0.16em), for example with the "Text spacing" bookmarklet.
5. **Both themes:** Theme toggle at the bottom of the sidebar.

## Criteria

| ID | Criterion | What to check |
|----|-----------|---------------|
| 2.1.1 | Keyboard | Every control in the journey works by keyboard alone, in a logical tab order |
| 2.1.2 | No keyboard trap | Focus can always leave a component (dialogs close with Escape and return focus; the chat widget, popovers and the command palette release focus) |
| 2.4.11 | Focus not obscured (minimum) | The focused element is never fully hidden by the fixed mobile header, sticky bars (Positions warning strip, filters) or the first-visit "Press ⌘K" tip |
| 1.4.10 | Reflow | At 320 px and at 400% zoom, content reads without horizontal scrolling (data tables may scroll inside their own container) and nothing is cut off |
| 1.4.12 | Text spacing | With the overrides applied, no text is clipped or overlapped and no control loses its label |
| 3.3.1 | Error identification | A submit with a missing or wrong value names the field and the problem in text (`design_system.md` §Error Messages) |
| 3.3.3 | Error suggestion | The error says how to fix the value where that is known (range, format) |
| 2.5.8 | Target size (minimum) | Checklist checkboxes, pills, chips and icon buttons are at least 24 × 24 CSS px, or have that much space around them |
| 1.4.1 | Use of colour | P&L, the monthly heatmap and status badges do not rely on colour alone (a sign, word or icon also carries the meaning) |
| 1.1.1 | Non-text content | Each chart has a text alternative (a summary, a table or an accessible name) that a screen reader announces |

Forms already known not to meet 3.3.1/3.3.3 are listed in `design_system.md` §Error Messages 5 and tracked by `BLG-FE-342`. A failure on one of those forms is recorded here with `BLG-FE-342` as its item, not filed again.

## Journeys

### Journey 1: Daily review

Dashboard (`/#/`) → open Today's list items → Positions (`/#/Positions`): switch Grid/Table view, expand a row, open the warning strip details → Risk Dashboard (`/#/RiskDashboard`) → Notifications (`/#/notifications`).

| Criterion | Result (Pass/Fail) | Conditions that failed | Notes | Item |
|-----------|--------------------|------------------------|-------|------|
| 2.1.1 | | | | |
| 2.1.2 | | | | |
| 2.4.11 | | | | |
| 1.4.10 | | | | |
| 1.4.12 | | | | |
| 3.3.1 | | | | |
| 3.3.3 | | | | |
| 2.5.8 | | | | |
| 1.4.1 | | | | |
| 1.1.1 | | | | |

### Journey 2: Exit a position

Positions → Table view → a row's Exit button → Exit Position dialog: fill shares, price, date, FX rate (US position), reason, note → submit once with a field left empty, then correct and submit → confirm the trade appears in Trade History (`/#/TradeHistory`).

| Criterion | Result (Pass/Fail) | Conditions that failed | Notes | Item |
|-----------|--------------------|------------------------|-------|------|
| 2.1.1 | | | | |
| 2.1.2 | | | | |
| 2.4.11 | | | | |
| 1.4.10 | | | | |
| 1.4.12 | | | | |
| 3.3.1 | | | | |
| 3.3.3 | | | | |
| 2.5.8 | | | | |
| 1.4.1 | | | | |
| 1.1.1 | | | | |

### Journey 3: Signal to entry

Signals (`/#/Signals`) → a signal card's plan action → Trade Plan (`/#/TradePlan`): tick the checklist, fill entry and stop, read the what-if sizing → save → Trade Entry (`/#/TradeEntry`): submit once with a field left empty, then correct and submit. Include the Screener (`/#/Screener`) watchlist popover on the way.

| Criterion | Result (Pass/Fail) | Conditions that failed | Notes | Item |
|-----------|--------------------|------------------------|-------|------|
| 2.1.1 | | | | |
| 2.1.2 | | | | |
| 2.4.11 | | | | |
| 1.4.10 | | | | |
| 1.4.12 | | | | |
| 3.3.1 | | | | |
| 3.3.3 | | | | |
| 2.5.8 | | | | |
| 1.4.1 | | | | |
| 1.1.1 | | | | |

### Journey 4: Weekly review

Weekly Digest (`/#/WeeklyDigest`) → Performance (`/#/Performance`): section index, Summary cards, Analytics (open a heatmap month detail, read the charts), Reports tabs → Journal (`/#/Journal`): reflections, red flags filters, notes.

| Criterion | Result (Pass/Fail) | Conditions that failed | Notes | Item |
|-----------|--------------------|------------------------|-------|------|
| 2.1.1 | | | | |
| 2.1.2 | | | | |
| 2.4.11 | | | | |
| 1.4.10 | | | | |
| 1.4.12 | | | | |
| 3.3.1 | | | | |
| 3.3.3 | | | | |
| 2.5.8 | | | | |
| 1.4.1 | | | | |
| 1.1.1 | | | | |

## Sign-off

- Every row above has a Pass or Fail: ☐
- Every Fail has a backlog item ID: ☐
- Tester and date recorded in Run details: ☐

Once complete, record the date in the ST-12 DoQ block of `claude/cycles/2026-12-10__release-v9.19/qa_evidence_EPIC-01.md`.
