**Owner:** QA & Testing Owner; Head of UX & Design
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-15 (ST-34 CI fix — stop provenance wraps; ResearchTicker left out: viewport edge in CI); prior — 2026-12-15 (ST-34, EPIC-05, v9.19, BLG-QA-281 — created)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Created by:** ST-34 (BLG-QA-281, EPIC-05, v9.19)

---

# Axe Incomplete Colour-Contrast Triage

## Purpose

axe reports text whose contrast it cannot decide (text on a gradient, a translucent or blurred layer, a chart, or partly covered) as `incomplete`, not as a violation. `runAxeScan` in `tests/e2e/accessibility-axe-scan.spec.js` logs those nodes for every scan, split into page content and the app shell, and a scan in `STRICT_INCOMPLETE_CONTRAST` fails on any page-content node. This record lists what was fixed in ST-34 and why each scan outside the strict set is still outside it.

## Result on 2026-12-15

- **56 of 99 scans are strict** (was 21). Every Positions scan is strict: `Positions`, `PositionsEmpty:light`, `PositionsPopulated:light`, `PositionsPopulatedTable:light`, and the Cash Management, Daily Monitor, Advisor chat (open and error) and Exit dialogs in both themes.
- The full scan file passed locally (100 tests) with the widened set. CI on `f2c15b17` (Playwright run 49500875689) then failed 5 scans that passed locally, because CI's font is wider; see the last two rows of the fixes table.

## Fixes made in ST-34

| Cause | Measured | Fix |
|-------|----------|-----|
| 22 themed cards used `bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800`; axe cannot judge text over a gradient | Every dark text pair ≥ 4.5:1 at both ends except the position card's loss pill (rose-400 on rose-500/20): 4.49:1 at the slate-800 end | New `app-card` token (white / solid slate-900), used on all 22 (`design_system.md` v1.37; Head of UX & Design ruling 2026-12-14). Loss pill now 5.40:1 |
| `PositionCard` corner glow (blurred 20% rose/emerald circle) painted over the Exit button | Light rose text under the glow: 4.34:1 (below AA) | Glow removed (Head of UX & Design ruling 2026-12-15); moving it behind the content fixed the contrast but axe still could not decide over a blurred layer |
| Exit dialog cost breakdown on a translucent `dark:bg-slate-800/50` panel, scrolled out of view at 720 px | slate-400 on the composite 6.34:1; rose-400 6.04:1 | Panel solid `dark:bg-slate-800` (slate-400 5.71:1, rose-400 5.44:1) |
| The Exit dialog's FX conversion row (`@ 1.xxxx`, `÷ x.xxxx = GBP`, US positions) had `opacity-75`, which axe did not flag | 3.85:1 dark, 3.81:1 light (below AA); found by the pre-commit code review | `opacity-75` removed: 5.71:1 dark, 6.92:1 light |
| CI only: the stop provenance line ("ATR unavailable") ran past the right edge of the narrow stop box on a position card (Positions card view, Daily Monitor) | Not a colour fault: text outside its box, partly over the card border | `hyphens-auto [overflow-wrap:anywhere]` on the provenance line, and the frozen-stop text in its own shrinkable span with the same classes (a flex item does not shrink below its widest word; review finding) (`StopProvenance.js`). Guarded by SC-SCP-09 and the new SC-SCP-12 in `stop-cell-provenance.spec.js`, which widen the letters and assert the text stays in the tile: the old markup overflows by 21 px (and 31 px frozen) and fails |
| CI only: "No trade plan for AAPL." on Research ticker sits at the viewport's bottom edge | axe reports text cut by the viewport as "partially overlaps" | None needed. `ResearchTicker:light` and `:dark` stay out of the strict set (rows below) |

No other page-content node was measured below 4.5:1. Text dimmed with `opacity-*` is not something axe reports as incomplete, so a scan's "0 page content" does not clear it; BLG-FE-358 includes a grep for `opacity-` on text. The nodes in the table below are not yet measured; BLG-FE-358 measures them, fixes any below 4.5:1 and moves each scan into the strict set.

## Scans outside the strict set

Counts are page-content nodes in the 2026-12-15 local run (app-shell nodes are logged separately and never fail a scan). `ResearchLandingProbe:dark` is a deliberate probe: its test asserts the strict rule fails on a known node, so it stays outside the set by design. Tracking for every other row: **BLG-FE-358**.

| Scan | Page-content nodes | Cause (axe's reason) |
|------|--------------------|----------------------|
| `ResearchTicker:dark` | 0 locally, 1 in CI | Viewport edge: the Trade Plan panel's first line sits at the bottom of the 720 px viewport in CI's font |
| `ResearchTicker:light` | 0 locally, 1 in CI | Same as dark |
| `AiJournalSummaryOpen:dark` | 13 | gradient 12, too short / non-text 1 |
| `AiJournalSummaryOpen:light` | 14 | gradient 12, too short / non-text 1, overlap 1 |
| `AlertHistoryRowExpanded:dark` | 24 | gradient 24 |
| `AlertHistoryRowExpanded:light` | 9 | gradient 9 |
| `HeatmapDetailOpen:dark` | 118 | chart or image 59, gradient 30, overlap 14, too short / non-text 10, other 5 |
| `HeatmapDetailOpen:light` | 118 | chart or image 59, gradient 30, overlap 14, too short / non-text 10, other 5 |
| `Help:dark` | 1 | overlap 1 |
| `Help:light` | 1 | overlap 1 |
| `NotificationPreferences:dark` | 15 | gradient 14, overlap 1 |
| `NotificationPreferences:light` | 15 | gradient 14, overlap 1 |
| `NotificationsHistory:dark` | 17 | gradient 17 |
| `NotificationsHistory:light` | 15 | gradient 15 |
| `Performance:dark` | 101 | chart or image 44, gradient 36, overlap 13, other 8 |
| `Performance:light` | 101 | chart or image 44, gradient 36, overlap 13, other 8 |
| `ReplayResult:dark` | 1 | overlap 1 |
| `ReplayResult:light` | 1 | overlap 1 |
| `ReportsTaxYear:dark` | 1 | overlap 1 |
| `ReportsTaxYear:light` | 1 | overlap 1 |
| `ResearchLandingProbe:dark` | 1 | gradient 1 |
| `RiskDashboard:dark` | 29 | gradient 27, overlap 1, chart or image 1 |
| `RiskDashboard:light` | 2 | overlap 1, chart or image 1 |
| `Screener:dark` | 1 | overlap 1 |
| `Screener:light` | 1 | overlap 1 |
| `ScreenerNewsPanelOpen:dark` | 1 | overlap 1 |
| `ScreenerNewsPanelOpen:light` | 1 | overlap 1 |
| `ScreenerWatchlistPopoverOpen:dark` | 1 | overlap 1 |
| `ScreenerWatchlistPopoverOpen:light` | 1 | overlap 1 |
| `SettingsAiSpendTrend:dark` | 11 | chart or image 11 |
| `SettingsAiSpendTrend:light` | 11 | chart or image 11 |
| `Signals:dark` | 45 | gradient 43, too short / non-text 2 |
| `Signals:light` | 17 | gradient 16, too short / non-text 1 |
| `SystemStatus:dark` | 7 | gradient 7 |
| `SystemStatus:light` | 3 | gradient 3 |
| `TradeEntryPreEntry:light` | 2 | too short / non-text 2 |
| `TradeEntrySetupThesisDigest:dark` | 1 | gradient 1 |
| `TradeEntrySetupThesisDigest:light` | 1 | gradient 1 |
| `TradeHistory:dark` | 13 | gradient 11, too short / non-text 1, overlap 1 |
| `TradeHistory:light` | 13 | gradient 11, too short / non-text 1, overlap 1 |
| `TradeHistoryCalendar:dark` | 13 | gradient 11, too short / non-text 1, overlap 1 |
| `TradeHistoryCalendar:light` | 13 | gradient 11, too short / non-text 1, overlap 1 |
| `TradeHistoryExpanded:light` | 1 | gradient 1 |

## Method

1. Run `npx playwright test tests/e2e/accessibility-axe-scan.spec.js --reporter=list` and read each scan's `[axe-core] <scan>: N incomplete color-contrast node(s) ... (X page content, Y app shell)` line.
2. For each page-content node, measure the text colour against the real background at its worst point (both ends of a gradient; the composite of a translucent layer over its parent), in both themes.
3. Fix any pair below 4.5:1. Give the text a solid background (`bg-app-card`, or a solid shade) or move the covering element so axe can decide.
4. Add the scan to `STRICT_INCOMPLETE_CONTRAST` once its line shows `0 page content`, and update this table.
