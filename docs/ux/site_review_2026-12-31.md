**Owner:** Head of UX & Design
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (user decisions recorded and 12 items filed); prior — 2026-12-31 (created at the user's request)

# Site Review by the Head of UX & Design and the Product Owner

**Review date:** 2026-12-31
**Reviewers:** Head of UX & Design; Product Owner (both agent-mediated, user-directed). The user confirmed the Product Owner section on 2026-12-31 (§6).
**Compared with:** `docs/ux/site_structure_rereview_2026-11-17.md` (v9.17)
**Reviewed:** the staging site, whose last deploy (2026-12-30 17:32 UTC) is later than the last `src/` commit (`6152e956b`); source at `01c5b7f57`

---

## 1. Verdict

**Head of UX & Design:** the structure still holds, and no redesign is needed. Since November the app has become clearer, accessible in many more places, and honest about where data goes. What is left is mostly not missing features. It is good work that the user does not see, and a few figures or labels that say something untrue.

**Product Owner:** fix the untrue figures and show the hidden work before adding anything new. Four items deserve P2 (§5).

**Correction to the November review.** It scored "Positions default columns: 6" as met. That table exists, but Positions opens on the card view, so the user does not get it by default. The metric was met in the table only.

## 2. Method and Limits

- A read-only browser crawl of staging. Every non-GET request was blocked, so nothing was written.
- Desktop, dark theme: all 23 pages, plus the grace view and four Performance deep links. Light theme (1440 px) and phone width (390 px): 13 pages each.
- Screenshots were read for the main pages; the others were checked from their text and measurements.
- The Positions table, the exit dialog (not submitted), Settings values and Performance "All Time" were opened by hand-written steps.
- Each finding in §4 was then checked in the source.

**Not covered:** production, real usage data, a screen reader, 320 px reflow, and saving any form. Staging holds seeded data, so its values are not evidence about real trades. In particular its fee rates are wrong (`BLG-QA-303`, already filed), and old signals and missing portfolio history are staging conditions.

## 3. Since November

| Measure | 2026-11-17 | 2026-12-31 | Result |
|---------|-----------|-----------|--------|
| Sidebar | 19 entries, 5 areas | 17 entries, 5 areas | Better |
| Product names | 3 | 1 | Met |
| Purpose, core terms, data flows explained | Nowhere | "How this works" page, linked from every page | Met |
| "§" rule references on screen | 84 in source | 0 on the pages crawled | Met |
| Weekly review | Table of API fields, 3 sidebar hops | Plain figures that link to their pages, plus "This week's loop" | Met |
| Dashboard section headings | 2 | Full outline | Met |
| Signal to entry, from the Dashboard | 4 pages | 3 ("Plan this" on the row; from source, no new signal was due) | Met |
| Main JavaScript bundle (gzip) | 542 KB | 197 KB (last recorded, v9.19) | Met |
| Dashboard API requests | About 16, positions fetched 4 times | 18, positions fetched once. Five are per-position earnings lookups | Partly |
| Dashboard layout shift, mobile (target 0.1) | 0.060 at v9.18 | 0.318 at v9.19 | Worse, filed as `BLG-FE-355` |
| Positions opens decision-first | Recorded as met | No: opens on cards | **Not met (R1)** |

The crawl found no failed requests, no page errors and no sideways page scroll at 390 px.

**Speed on staging:** the API took 77 seconds to wake from sleep. The Dashboard then settled in 12.7 seconds on the first visit and about 7.5 seconds on two later ones. These are single readings of a free instance, not production figures.

## 4. Findings

### 4.1 What the User Is Told That Is Not Right

| Ref | Finding | Evidence |
|-----|---------|----------|
| **R1** | **Positions opens on cards, not the decision-first table.** The spec says "Table View (default)". The table has "Sorted by what needs attention first", "To stop" and "Action needed"; the Strategy Compliance panel also shows only there. The choice is not remembered between visits. On the cards, a position in grace shows its stop in red with nothing saying it is not enforced, while the table says "Not enforced (grace)" | `Positions.js:41`; `positions.md` §Table View; CSCO on staging |
| **R2** | **The Dashboard says "2 new signals today" when there are none.** The Screener Hits card counts every signal still marked new, whatever its date. "Due today" on the same page filters by today and shows none. The Signals page says 0. The card also opens the Screener, not Signals | `ScreenerHitsCard.js:10,25`; `TodayList.js:216` |
| **R3** | **Trade Entry has two fields called "Fill Price".** The first, "Fill Price (£)", is the entry price that sets the stop and the size. The second, "Fill Price (optional)", is the broker fill used only for slippage. Mixing them up changes the stop or loses the slippage figure | `TradeEntry.js:633,649,516-517` |
| **R4** | **The fee label is fixed text, and Settings accepts any rate.** The exit dialog and Trade Entry always say "FX Fee (0.15%)", but use the rate in Settings. Staging shows "FX Fee (0.15%) −$137.38" on a $274.76 exit. Settings asks for a fraction (0.0015) and has no upper limit, so typing 0.15 for 0.15% would charge 15% and store wrong P&L | `ExitModal.js:539`; `TradeEntry.js:927`; `Settings.js:336-357`; `requests.py:52-53` |
| **R5** | **Signals always names the current month.** On staging it reads "Signals for December 2026" above signals dated 10 April. The date is in small text below, with no stale warning; the Screener has one | `Signals.js:197,218` |
| **R6** | **Missing history is shown as good news.** With no portfolio history the Risk Dashboard says "🎉 At Peak" beside a peak of £0.00, and Performance shows a 0.0% maximum drawdown above a chart that shows a drawdown | `DrawdownSummary.js:42`; `analytics_service.py:199` |

### 4.2 What Is Harder Than It Needs to Be

| Ref | Finding | Evidence |
|-----|---------|----------|
| **R7** | **Performance opens nearly empty and grows very long.** It defaults to Last Month, but analytics needs 10 trades in the period, so it shows "Not enough trades" twice even with 16 closed trades. On All Time the page is 10,276 px, about 11 screens. The All Time growth chart starts in January 2020 whatever the first trade date, and its axis shows no year | `Performance.js:68,90`; `PortfolioGrowthChart.js:49` |
| **R8** | **The Dashboard repeats itself below "Due today".** The grace count appears in three cards. On a phone the page is 3.4 screens, and What's New is the longest block, always open. November's target was one status strip and What's New on one line | Phone capture, 2,874 px; November review §14.3 |
| **R9** | **Watchlist hides its actions.** At 1440 px the Actions column (Keep, Research, Add to Position) is off the right edge of the table | Watchlist capture |
| **R10** | **Internal wording remains on Performance.** "Arc 5 Signal Compliance", "regime gate" and "Run `python import_backtest.py`" | `Arc5ComplianceSection.js:108`; `StrategyBenchmark.js:253` |
| **R11** | **Key Insights overclaims.** It says a positive average "means your strategy has an edge" and "✅ Great discipline" on 16 trades. The same app says 20 are needed to judge results | `KeyInsightsCard.js:25,47` |
| **R12** | **On a phone, "Ask the AI" covers card content on Positions** | Phone capture |

### 4.3 The Four Journeys

- **Daily review: strong.** "Due today" is the best part of the app: regime first, then exits, each one click from its action. R2 undermines it on the same page.
- **Exit: strong.** One click opens the dialog with shares, price, FX and the reason pre-filled, and says why the reason was chosen. R4 is the flaw.
- **Signal to entry: good, with one trap (R3).**
- **Weekly review: much improved.** It now starts in one place and links onward. It ends on Performance, where R7 is the weak point.

## 5. Product Owner's View

**Order of work.** The app's value is that its owner can act on what it says, so untrue or ambiguous figures come first.

| Order | Items | Suggested priority | Effort | Why |
|-------|-------|--------------------|--------|-----|
| 1 | R1 | P2 | S | The largest improvement of v9.16–v9.17 is behind a toggle. Little new building is needed |
| 1 | R2 | P2 | XS | Two contradictory signal counts on the home page |
| 1 | R3 | P2 | XS | An ambiguous label on the form that sets the stop and size |
| 1 | R4 | P2 | S | One typing slip would store wrong P&L and cash. Production's rates were correct on 2026-12-30 (`BLG-QA-303`) |
| 2 | R5, R6 | P3, next | S each | Wrong only when data is old or missing, which is when trust matters |
| 2 | R7 | P3, next | M | The review journey ends here |
| 2 | R8 | P3, next | M | Do with `BLG-FE-380` (value, change and cash line) and `BLG-FE-355` (layout shift): same part of the page |
| 3 | R9, R10, R11, R12 | P3 | XS–S each | Small and independent |

**Not recommended now:** a redesign, new pages, more dashboard cards or new AI features.

**Decisions put to the user** (answers for 1 and 2 are in §6)

1. **R1:** open Positions on the table on desktop and remember the last choice (recommended), or keep cards as the default, correct the spec and bring "To stop", "Action needed" and the grace wording onto the cards.
2. **R7:** default Performance to Year to Date or All Time. All Time is recommended while trades are few.
3. **AI features:** the usage review is due on 2027-01-03 (`BLG-GOV-382`). It should decide what to keep before any AI placement work.

**Already filed, so not repeated:** failed earnings lookups on the Dashboard card (`BLG-FE-333`), remaining forms and the error standard (`BLG-FE-342`), the "Weekly review" rename (`BLG-UX-22`), Performance Summary order and its "Not enough trades" action (`BLG-FE-301`, overlaps R7).

## 6. User Decisions and Filed Items

Decided by the user on 2026-12-31:

- **R1:** Positions opens on the table on desktop and remembers the last choice.
- **R7:** Performance opens on All Time.
- **Priorities:** R1–R4 are P2 and the rest are P3, as in §5. All 12 findings are filed.

| Finding | Backlog item |
|---------|--------------|
| R1 | `BLG-FE-385` |
| R2 | `BLG-FE-386` |
| R3 | `BLG-FE-387` |
| R4 | `BLG-FE-388` |
| R5 | `BLG-FE-389` |
| R6 | `BLG-FE-390` |
| R7 | `BLG-FE-391` |
| R8 | `BLG-FE-392` |
| R9 | `BLG-FE-393` |
| R10 | `BLG-FE-394` |
| R11 | `BLG-FE-395` |
| R12 | `BLG-FE-396` |
