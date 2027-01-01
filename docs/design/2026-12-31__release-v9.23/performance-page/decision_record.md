**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-19 (BLG-FE-302), ST-20 (BLG-FE-336), ST-21 (BLG-FE-299), ST-22 (BLG-FE-301) — EPIC-02

# Decision Record — Performance Page and Section Links

Spec impact: `pages/performance.md` v1.8 (§3, §6); `pages/analytics.md` v2.8 (§17); `pages/navigation.md` v2.12 (§Global Command Palette); `pages/trade_plan.md` v1.47 (§5g).

## 1. Product Owner decision (the user, in session, 2026-12-31)

Discipline & Compliance covers all closed trades. The section says so and is not refetched when the period changes.

## 2. Section index

*Covers ST-19.*

- A Ctrl, Cmd, Shift or middle click on a section link does what the browser does for any link. The current page does not move.
- The `?section=` jump waits until the page's own requests have settled.
- The five section headings are the only `<h2>`s in the page body. Headings inside sections become `<h3>`. Dialog titles are outside the outline.
- When a plan cannot be loaded, the Trade Plan index still works, so `?section=rules` jumps once the error shows.

## 3. Palette rule

*Covers ST-20.*

- Choosing an entry for the **page you are on** keeps the address parameters and sets only the entry's own (`section`).
- Choosing an entry for **another page** opens it clean.
- Each palette choice jumps, even when `?section=` already has that value. A click on an index link jumps once.

## 4. Section scope and the empty block

*Covers ST-21, ST-22.*

- Discipline & Compliance: a muted line under the heading, "All closed trades. The period above doesn't change these figures." Card sub-labels stay.
- The "Not enough trades" block shows once, in Summary. Analytics shows one muted line, "Not enough trades for analytics in this period.", with a link "See Summary".
- With 0 trades Summary keeps "Enter Your First Position"; with 1 or more it suggests a longer period.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources:** `GET /analytics/compliance-metrics` takes no period and reads all closed trades. `summary.total_trades` and `summary.min_required` from `GET /analytics/metrics` drive the empty block. No gap.

**Writers:** `?section=` is written by `SectionIndex` (replace) and by links and the palette. `?period=` is written by the period selector only.

**Worked examples**

| On `/Performance?period=ytd&section=summary`, choose | Result |
|---|---|
| "Strategy vs backtest" | `?period=ytd&section=strategy-vs-backtest`, jumps |
| the same entry again after scrolling away | same address, jumps again |
| "Performance" | address unchanged, no jump |
| "Trade History" | `/TradeHistory`, no parameters |
| the same entry from Dashboard | `/Performance?section=strategy-vs-backtest` |

| Trades in the period (minimum 10) | Summary | Analytics |
|---|---|---|
| 0 | empty block, "Enter Your First Position" | one line, link |
| 1 or 9 | block, suggests a longer period | one line, link |
| 10 | full | full |

No date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Jump on load | page requests | loading / settled / one failed | waits / jumps / jumps |
| Jump on load | user scrolls or uses a control first | before the jump | no jump (unchanged) |
| Trade Plan index ready | edit request | loading / loaded / failed | waits / ready / ready |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `SectionIndex` | `Performance.js:230`, `TradePlan.js:1018` | Yes. The slice also names Journal, which has tabs and no `SectionIndex` (addendum) |
| `formPopulated` | `TradePlan.js:457`, `:1018` | Yes |
| Palette `navigate` | `CommandPalette.js:116` | Yes; `:123`, `:128`, `:139` open other pages |
| Nested `<h2>` | `DisciplineComplianceSection.js:83`, `TradePlanCompletionRateSection.js:78`, `Arc5ComplianceSection.js:104`, `ReportViews.js:821` | Yes |
| `complianceMetrics` | `DisciplineComplianceSection.js` only | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
