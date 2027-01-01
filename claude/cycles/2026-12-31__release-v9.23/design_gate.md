**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-31
**Cycle:** 2026-12-31__release-v9.23

# Design Gate Record — 2026-12-31__release-v9.23

## Gate Status: PASSED

Completed: 2026-12-31
PMO Lead: confirmed
Head of UX & Design: confirmed (agent-mediated, Design Gate Engine)
Product Owner: confirmed (the user, in session, 2026-12-31). The Product Owner approved the design records, the spec changes and the classifications, and made these decisions:

- **ST-04:** Settings takes fee rates as percentages: 0, or 0.01% to 2%.
- **ST-16:** no UK earnings lookups on the Screener, Watchlist, Positions or Dashboard; UK rows show a dash with "US shares only".
- **ST-21:** Discipline & Compliance covers all closed trades and says so.
- **ST-29:** an empty regime is filled only before entry.
- **ST-30:** the checklist locks at entry.
- **ST-31:** Weekly Digest becomes "Weekly review". The Telegram digest keeps its name.
- **ST-32:** both 7-day figures cover exactly 7 dates.
- **ST-40:** resolved Signal cards are muted; the order stays by rank.

All 108 items are classified and cleared. None is blocked.

| Classification | Count | Items |
|----------------|-------|-------|
| Design Required | 47 | ST-01, ST-02, ST-03, ST-04, ST-05, ST-07, ST-08, ST-09, ST-10, ST-11, ST-12, ST-13, ST-14, ST-15, ST-16, ST-17, ST-18, ST-19, ST-20, ST-21, ST-22, ST-23, ST-24, ST-25, ST-26, ST-27, ST-28, ST-29, ST-30, ST-31, ST-32, ST-33, ST-34, ST-35, ST-37, ST-38, ST-39, ST-40, ST-41, ST-43, ST-44, ST-46, ST-47, ST-51, ST-63, ST-65, ST-74 |
| Design Pre-Approved | 8 | ST-06, ST-36, ST-53, ST-55, ST-57, ST-59, ST-60, ST-69 |
| Design Not Applicable | 53 | All other items |

**Classification notes:**

- **ST-43, ST-44 and ST-74 are Design Required although the slice marks them as not UI-facing.** Each changes what the user is sent or reads.
- **ST-36 is Pre-Approved.** `design_system.md` already sets the focus ring; the story applies it to nine controls.
- **ST-48 is Not Applicable with a condition** on the page name it uses (addendum).

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| ST-01 (BLG-FE-385) | Open Positions on the decision-first table and remember the chosen view | Design Required | Default view changes; stored choice; Grid stop text | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §1 | `pages/positions.md` v2.48 → v2.49 (§View Switcher, §Grid View) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-02 (BLG-FE-386) | Make the Dashboard Screener Hits card count only today's new signals | Design Required | Card count, title and link change | `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §2 | `pages/dashboard.md` v4.25 → v4.26 (§1A, §3A) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-03 (BLG-FE-387) | Give Trade Entry's two "Fill Price" fields different names | Design Required | Field labels and hint | `docs/design/2026-12-31__release-v9.23/trade-costs/decision_record.md` §4 | `components/position_form.md` v1.20 → v1.21 (§Entry Price, §Validation Errors) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-04 (BLG-FE-388) | Show the real fee rate in cost breakdowns and limit fee rates in Settings | Design Required | Percentage inputs, limits, live fee labels | `docs/design/2026-12-31__release-v9.23/trade-costs/decision_record.md` §2–§3 | `pages/settings.md` v1.15 → v1.16 (§2, §Last Change Line); `components/position_form.md` v1.20 → v1.21 (§Real-Time Calculations) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-05 (BLG-FE-380) | Show portfolio value, today's change and cash in one line on the Dashboard | Design Required | New line with new data | `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §3 | `pages/dashboard.md` v4.25 → v4.26 (§1C, §3) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-06 (BLG-BE-241) | Add a batch earnings lookup so the Dashboard makes one earnings request | Design Pre-Approved | One request instead of several; the card looks the same | N/A | `pages/dashboard.md` v4.26 (locked) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-07 (BLG-FE-333) | Show failed earnings lookups on the Dashboard Earnings card | Design Required | New partial-failure text | `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §2 | `pages/dashboard.md` v4.25 → v4.26 (§1A) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-08 (BLG-FE-389) | Name the month of the signals shown, and warn when they are old | Design Required | Header source changes; new badge | `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §4 | `pages/signals.md` v0.14 → v0.15 (§Signals Header) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-09 (BLG-FE-290) | Tidy three small inconsistencies in the Positions decision-first table | Design Required | Row expansion after a deep link changes | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §2 | `pages/positions.md` v2.48 → v2.49 (§Position Deep Link) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-10 (BLG-FE-292) | Fix four small gaps in the Positions decision-first code | Design Required | Grace link opens the entry each time | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §2 | `pages/positions.md` v2.48 → v2.49 (§Grace Period View) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-11 (BLG-FE-293) | Stop the Strategy Compliance panel clipping its table on narrow screens | Design Required | Narrow layout; reduced motion | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §3 | `pages/positions.md` v2.48 → v2.49 (§Narrow Screens) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-12 (BLG-BE-216) | Use stop_last_moved_date for the Strategy Compliance panel's Stop Age | Design Required | Displayed value changes meaning | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §3 | `pages/positions.md` v2.48 → v2.49 (§Strategy Compliance Panel) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-13 (BLG-BE-240) | Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer | Design Required | New cue, approved 2026-12-10; old-run rule added | `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §4 | `pages/positions.md` v2.48 → v2.49 (§Stop Direction) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-14 (BLG-FE-329) | Show a confirmed stock split on Positions, Trade History and the tax-year report | Design Required | New line on three surfaces | `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §3 | `pages/positions.md` v2.48 → v2.49 (§Split Applied Line); `pages/trade_history.md` v1.30 → v1.31 (§Stock Split Line); `pages/reports.md` v0.37 → v0.38 (§Trades Table) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-15 (BLG-FE-330) | Split dialog: word a cost increase correctly when the entered share count is above the exact result | Design Required | Dialog copy | `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §4 | `pages/positions.md` v2.48 → v2.49 (§Split Detected State) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-16 (BLG-FE-334) | Make UK earnings behave the same on the Screener, Watchlist and Positions | Design Required | UK rows change on three lists | `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §1–§2 | `pages/positions.md` v2.48 → v2.49 (§Earnings Unknown); `pages/watchlist.md` v0.11 → v0.12 (§Earnings Cell); `pages/screener_results.md` v1.13 → v1.14 (§4); `pages/dashboard.md` v4.25 → v4.26 (§1A) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-17 (BLG-FE-390) | Say "not enough history" instead of "At Peak" or a 0% drawdown | Design Required | New no-history state | `docs/design/2026-12-31__release-v9.23/portfolio-history/decision_record.md` §1 | `pages/risk_dashboard.md` v0.1.20 → v0.1.21 (§4.3); `pages/performance.md` v1.7 → v1.8 (§5.1); `pages/analytics.md` v2.7 → v2.8 (§1) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-18 (BLG-FE-381) | Add a portfolio value chart to Performance | Design Required | New chart | `docs/design/2026-12-31__release-v9.23/portfolio-history/decision_record.md` §2 | `pages/performance.md` v1.7 → v1.8 (§4.2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-19 (BLG-FE-302) | Harden the section index and Performance deep links | Design Required | Link, heading and jump behaviour | `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md` §2 | `pages/performance.md` v1.7 → v1.8 (§3); `pages/trade_plan.md` v1.46 → v1.47 (§5g) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-20 (BLG-FE-336) | Keep the page's params and jump again when the palette opens a Performance section | Design Required | Palette navigation changes | `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md` §3 | `pages/navigation.md` v2.11 → v2.12 (§Global Command Palette) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-21 (BLG-FE-299) | Show the Discipline & Compliance window, or pass the page period to its endpoint | Design Required | New scope line; no refetch | `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md` §4 | `pages/performance.md` v1.7 → v1.8 (§3); `pages/analytics.md` v2.7 → v2.8 (§17) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-22 (BLG-FE-301) | Tidy the Performance Summary card order and the "Not enough trades" call to action | Design Required | Empty-state layout | `docs/design/2026-12-31__release-v9.23/performance-page/decision_record.md` §4 | `pages/performance.md` v1.7 → v1.8 (§6) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-23 (BLG-FE-307) | Make the dark-theme Monthly heatmap tiles stand out and show magnitude | Design Required | Tile and legend colours | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §2 | `pages/analytics.md` v2.7 → v2.8 (§4) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-24 (BLG-FE-305) | Give the calendar's outside-month days a dark-theme colour | Design Required | Colour change | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §3 | `pages/trade_history.md` v1.30 → v1.31 (§Calendar View) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-25 (BLG-FE-331) | Trade History calendar: show the stale-price caveat with the live unrealised figure | Design Required | New notice | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §3 | `pages/trade_history.md` v1.30 → v1.31 (§Calendar View) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-26 (BLG-FE-338) | Word "Not known" on Trade History by its reason | Design Required | Copy change | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §4 | `pages/trade_history.md` v1.30 → v1.31 (§Rules Filter) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-27 (BLG-FE-340) | Add the price and currency effect columns to the trade CSV exports | Design Required | New columns in a user file | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §4 | `pages/trade_history.md` v1.30 → v1.31 (§CSV Export Columns) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-28 (BLG-FE-297) | Word the Trade Plan stored-stop line for an untouched pre-filled stop, without "§5" | Design Required | Copy depends on where the stop came from | `docs/design/2026-12-31__release-v9.23/trade-plan-records/decision_record.md` §2 | `pages/trade_plan.md` v1.46 → v1.47 (§5f) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-29 (BLG-FE-343) | Decide whether editing a trade plan may fill an empty "Regime at Entry" with today's regime | Design Required | Displayed and saved value ruled | `docs/design/2026-12-31__release-v9.23/trade-plan-records/decision_record.md` §1 | `pages/trade_plan.md` v1.46 → v1.47 (§Regime at Entry Display) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-30 (BLG-BE-237) | Record or block checklist edits on a plan linked to a position | Design Required | Checklist becomes read-only at entry | `docs/design/2026-12-31__release-v9.23/trade-plan-records/decision_record.md` §3 | `pages/trade_plan.md` v1.46 → v1.47 (§6.5) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-31 (BLG-UX-22) | Decide and ship the "Weekly review" rename of the Weekly Digest | Design Required | Page renamed | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §1 | `pages/weekly_digest.md` v0.6 → v0.7 (§2); `pages/navigation.md` v2.11 → v2.12 (§Page Placement, §Global Command Palette); `pages/notifications.md` v0.19 → v0.20 (§Section 1) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-32 (BLG-BE-238) | Make the Weekly Digest's realised P&L window 7 dates, or name it | Design Required | Figure covers 7 dates, not 8 | `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md` §1 | `pages/weekly_digest.md` v0.6 → v0.7 (§2); `pages/performance.md` v1.7 → v1.8 (§3) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-33 (BLG-FEAT-104) | Let the owner download all their records in one file | Design Required | New Settings action | `docs/design/2026-12-31__release-v9.23/data-download/decision_record.md` §1 | `pages/settings.md` v1.15 → v1.16 (§Your Data) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-34 (BLG-FE-324) | Add page-level error boundaries so one failing component does not blank the whole app | Design Required | New error state | `docs/design/2026-12-31__release-v9.23/app-shell/decision_record.md` §1 | `pages/navigation.md` v2.11 → v2.12 (§Route Loading) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-35 (BLG-FE-332) | Give the app shell's gradient and overlapped text a contrast axe can decide | Design Required | App name colour | `docs/design/2026-12-31__release-v9.23/app-shell/decision_record.md` §2 | `pages/navigation.md` v2.11 → v2.12 (§Header Name) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-36 (BLG-FE-341) | Raise the shared UI primitives' focus ring to the design system's focus appearance | Design Pre-Approved | Focus design already set in `design_system.md` §Hover & Focus States (v9.19) | N/A | `design_system.md` v1.44 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-37 (BLG-FE-344) | Stop the components/ui enter and exit animations under reduced motion | Design Required | Motion change: always Design Required (§6) | `docs/design/2026-12-31__release-v9.23/app-shell/decision_record.md` §4 | `pages/navigation.md` v2.11 → v2.12 (§Reduced Motion) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-38 (BLG-FE-346) | Return focus to the opener when the journeys' dialogs, panels and command palette close | Design Required | Focus target on close | `docs/design/2026-12-31__release-v9.23/app-shell/decision_record.md` §5 | `pages/navigation.md` v2.11 → v2.12 (§Global Command Palette) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-39 (BLG-FE-348) | Keep the Signals market filter label readable with WCAG text spacing | Design Required | Control width | `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §5 | `pages/signals.md` v0.14 → v0.15 (§Signals Header) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-40 (BLG-FE-306) | Give resolved Signal cards an AA-safe de-emphasis | Design Required | Card surface | `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §5 | `pages/signals.md` v0.14 → v0.15 (§Resolved Card States) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-41 (BLG-FE-337) | Decide how Settings handles unsaved edits when the user follows a link | Design Required | New prompt | `docs/design/2026-12-31__release-v9.23/data-download/decision_record.md` §2 | `pages/settings.md` v1.15 → v1.16 (§Unsaved Edits) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-42 (BLG-FE-354) | Remove the one-time legacy localStorage clean-up | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-43 (BLG-BE-224) | Check that notification re-delivery never sends rows created while a preference was off | Design Required | Rule for what is sent; marked not UI-facing in the slice | `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §3 | `pages/notifications.md` v0.19 → v0.20 (§Re-Delivery) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-44 (BLG-BE-225) | Stop re-delivery from sending a backlog of alerts once Telegram is configured | Design Required | Rule for what is sent; marked not UI-facing in the slice | `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §3 | `pages/notifications.md` v0.19 → v0.20 (§Re-Delivery) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-45 (BLG-SPEC-253) | Make Telegram the canonical alert channel and resolve DEV-ST04-01 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-46 (BLG-FE-326) | Show on Notification Preferences when Telegram is not configured | Design Required | New notice | `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §1 | `pages/notifications.md` v0.19 → v0.20 (§Section 1) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-47 (BLG-FE-327) | Make the Notification History "Notified" column match actual delivery | Design Required | Column renamed | `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §2 | `pages/notifications.md` v0.19 → v0.20 (§Alert History Table) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-48 (BLG-BE-222) | Rename the SI-05 digest links to the current page names | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared (addendum) | Head of UX & Design |
| ST-49 (BLG-BE-217) | Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-50 (BLG-BE-218) | Convert screener and ATR prices for UK listings from the quote currency, not always by 100 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-51 (BLG-BE-220) | Stop the Research View and the AI thesis reading a US signal's GBP ATR as dollars | Design Required | Displayed value corrected | `docs/design/2026-12-31__release-v9.23/research-and-tickers/decision_record.md` §1 | `pages/research_view.md` v1.6 → v1.7 (§4.2) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-52 (BLG-BE-219) | Stop P&L reconciliation flagging partial exits and closed trades from before the position link was stored | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-53 (BLG-BE-227) | Debrief summary shows stops that do not fit the exit | Design Pre-Approved | Existing §Debrief Summary Stop Wording rule applied to more cases | N/A | `pages/trade_history.md` v1.31 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-54 (BLG-QA-275) | Test the post-trade debrief against recorded real trades and model sentences | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-55 (BLG-BE-262) | Put a plan's prices in post-split units when a closed trade had a stock split | Design Pre-Approved | Figures corrected; layout unchanged | N/A | `pages/trade_history.md` v1.31 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-56 (BLG-BE-248) | Find why two stop exits recorded a stop the trade never traded at | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-57 (BLG-BE-230) | Split-adjust the trade plan stop in the grace-period alert read | Design Pre-Approved | Figure corrected; layout unchanged | N/A | `pages/positions.md` v2.49 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-58 (BLG-BE-232) | Tidy the split read path: internal keys in tag search, and the lifecycle reason while pending | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-59 (BLG-BE-214) | Keep closed and abandoned trade plans terminal | Design Pre-Approved | Server refusal; the existing not-linked message is used | N/A | `pages/trade_plan.md` v1.47 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-60 (BLG-BE-242) | Scope the analytics trade read to the portfolio and stop a null P&L breaking Trade History | Design Pre-Approved | Null P&L already shows "—"; the rest is a server filter | N/A | `pages/trade_history.md` v1.31 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-61 (BLG-BE-239) | Use the UTC date for the analytics period cutoffs | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared (addendum) | Head of UX & Design |
| ST-62 (BLG-BE-244) | Make the generic idempotency-key pattern stop overlapping requests | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-63 (BLG-BE-233) | Tell a failed earnings lookup apart in the pre-entry check and Research | Design Required | New check text; Research state | `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §2 | `pages/research_view.md` v1.6 → v1.7 (§4.5) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-64 (BLG-SPEC-250) | Name the provider in the earnings and sector responses | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-65 (BLG-BE-259) | Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it | Design Required | New messages, hints and row errors | `docs/design/2026-12-31__release-v9.23/research-and-tickers/decision_record.md` §2 | `pages/ticker_universe.md` v1.4 → v1.5 (§3, §6, §8) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-66 (BLG-BE-221) | Stop two outdated signals status ensure-functions logging false errors at every production startup | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-67 (BLG-BE-249) | Surface a failed startup schema-ensure step on GET /health | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-68 (BLG-BE-253) | GET /health always reports the AI journal as unavailable | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-69 (BLG-BE-254) | Wrap long tags in the tax-year PDF | Design Pre-Approved | PDF text wraps in its cell; rows with one tag look the same | N/A | `pages/reports.md` v0.38 (locked) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-70 (BLG-BE-260) | Send the monthly P&L summary through the fail-safe sampling wrapper | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-71 (BLG-AI-57) | Review real production outputs of the AI features changed in v9.20 to v9.22 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-72 (BLG-AI-55) | Trading-change check: catch plain advice that still passes | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-73 (BLG-AI-53) | Stop "Improve with AI" describing the planned entry as a breakout level | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-74 (BLG-AI-56) | Say an in-grace stop is held by rule, not "not recalculated since entry" | Design Required | App-written text; marked not UI-facing in the slice | `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §4 | `pages/positions.md` v2.48 → v2.49 (§In-Grace Stop Wording); `pages/dashboard.md` v4.25 → v4.26 (§5 App-Written Notes) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-75 (BLG-SEC-56) | Rotate the Alpaca key and bring the paper trading key into the key documents | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-76 (BLG-OPS-251) | Stop a Playwright shard after 10 failures | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-77 (BLG-OPS-255) | Bring pull-request runs of the backend tests back under 5 minutes | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-78 (BLG-OPS-254) | Run the stop health check after each deploy again | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-79 (BLG-QA-283) | Give the chart test-data seeds UK prices in pounds | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-80 (BLG-QA-303) | Seed staging with fee rates as fractions, not percentages | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared (addendum) | Head of UX & Design |
| ST-81 (BLG-QA-302) | Run the overdue quarterly Playwright and staging re-run | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-82 (BLG-QA-284) | Make Phase B tests refuse a database that is not the CI or a local throwaway one | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-83 (BLG-QA-304) | Stop `test_replay_router.py` breaking later tests when it imports the app first | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-84 (BLG-QA-298) | Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-85 (BLG-QA-305) | Make a failing Jest check block a merge | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-86 (BLG-QA-280) | Give src unit tests a Jest override in eslint.config.mjs | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-87 (BLG-QA-278) | Make the ESLint feedback hook's findings reach the agent | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-88 (BLG-QA-282) | Fix the stale mutmut pilot sizing test so the pilot can run | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-89 (BLG-QA-277) | Replace the source-text checks for split suppression with behavioural tests | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-90 (BLG-QA-292) | Move the ST-35 QA evidence sample fixture out of the cycle folder | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-91 (BLG-QA-286) | Turn on the JavaScript bundle budget check now that the route split has landed | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-92 (BLG-QA-299) | Stop the dark Positions table accessibility test failing on its first try | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-93 (BLG-QA-288) | Add dark-theme axe scans of the populated Positions card and table views | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-94 (BLG-QA-295) | Share one set of position-state fixtures across the Positions and Dashboard tests | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-95 (BLG-QA-297) | Correct the Playwright mocks that do not match the API | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-96 (BLG-QA-296) | Regenerate the out-of-date visual baselines and decide whether they block a merge | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-97 (BLG-QA-301) | Review the Playwright suite and merge the overlapping scans | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-98 (BLG-GOV-454) | Review the release seating method (Release Planning §1.4c) as one rule | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-99 (BLG-GOV-443) | Make Release Planning check how long ago the last scheduled rebalance ran | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-100 (BLG-GOV-442) | Say whether one U-item counts toward both mandatory pull-forwards | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-101 (BLG-GOV-441) | Read §7.2's role-share ceiling from the split-credit tally | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-102 (BLG-OPS-252) | Open an issue for every recurring duty when it falls due | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-103 (BLG-GOV-453) | Name the defect table and the evidence-log check in the governance prompts | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-104 (BLG-GOV-448) | Settle leftover GitHub issues at release close, and report a failed issue close | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-105 (BLG-SPEC-252) | Bring openapi.yaml response schemas up to what the API returns | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-106 (BLG-SPEC-248) | Extend check_data_model_drift.py's column checks beyond the five "Table" sections | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-107 (BLG-SPEC-254) | Correct the currency of `initial_stop` in the positions contract | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-108 (BLG-SPEC-255) | Close the out-of-date DEV-01 news panel record in `screener_results.md` | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |

## Blocked Items (if any)

None.

## Pre-Approval Checks

The full tables are in the "Pre-approval checks" section of each design record. This section gives the result per item. Every gap is closed by a story in the slice or by a spec change made at this gate.

### ST-01, ST-09, ST-10, ST-11, ST-12, ST-13 — Positions table

`positions-table` §5.

- **Data sources:** **gap closed by ST-13:** the run distance and its date.
- **Writers:** both stop recompute paths write `stop_last_moved_date`; claim holds.
- **Worked examples:** stored view (3 rows), Stop Age (5), direction (6), including UTC midnight, a weekend and a 5-day-old run.
- **Dependent states:** view, grace, split, run value.
- **Callers:** view state, compliance panel, nightly job; the tests that expect the grid first change in ST-01.

### ST-07, ST-14, ST-15, ST-16, ST-63 — Splits and earnings

`splits-and-earnings` §5.

- **Data sources:** **gaps closed in-story:** split entry prices and splits on closed trades (ST-14); `earnings.data_status` on Research (ST-63).
- **Writers:** the spec said Research shows earnings; it does not. **Gap closed by a spec change:** recorded as a deviation.
- **Worked examples:** Dashboard card (6 rows), all four row types on three lists, cost line below, at and above the exact count.
- **Dependent states:** split pending, confirmed or none; dated results or none; market.
- **Callers:** all `useEarnings` and `get_earnings` callers.

### ST-02, ST-05, ST-08, ST-39, ST-40 — Dashboard value line and Signals

`dashboard-and-signals` §6.

- **Data sources:** **gap closed by ST-05:** the change and its date.
- **Writers:** `total_pnl` is 0 with no open positions. **Gap closed by ST-05.**
- **Worked examples:** the card against the Today list (4 rows); the change (7), including a Sunday, UTC midnight, a deposit, 7 and 8 days, and the last position closing; signal age (4). ST-39 and ST-40 have no threshold or date rule.
- **Dependent states:** loading, failed, ready; the seven signal statuses.
- **Callers:** four callers of the portfolio summary, all covered.

### ST-03, ST-04 — Trade costs

`trade-costs` §5.

- **Data sources:** **gap closed by ST-04:** the contract's limit was never enforced.
- **Writers:** Settings writes only; the staging seed is corrected by ST-80.
- **Worked examples:** 8 typed values and 3 rows of API values, at and either side of each limit. No date rule.
- **Dependent states:** settings loading or loaded.
- **Callers:** Trade Entry, Exit dialog, Settings, last-change line; server readers unchanged.

### ST-17, ST-18 — Portfolio history

`portfolio-history` §3.

- **Data sources:** **three gaps closed in-story:** no history reads as zero, twice (ST-17); the history contract names the wrong fields (ST-18).
- **Writers:** the weekday job, plus snapshots made by hand.
- **Worked examples:** 0, 1 and 2 snapshots on both pages; gaps of 4 and 5 days, a weekend deposit, a week with no snapshot.
- **Dependent states:** trades in the period: none, too few, enough.
- **Callers:** both pages, the print report and the validation check.

### ST-19, ST-20, ST-21, ST-22 — Performance page

`performance-page` §5.

- **Data sources:** no gap.
- **Writers:** `?section=` and `?period=` writers listed.
- **Worked examples:** 5 palette choices; 0, 1, 9 and 10 trades. No date rule.
- **Dependent states:** page requests; user scroll; plan load failure.
- **Callers:** `SectionIndex` serves Performance and Trade Plan. The slice also named Journal (addendum).

### ST-23, ST-24, ST-25, ST-26, ST-27, ST-31, ST-32 — Review figures

`review-figures` §5.

- **Data sources:** **gaps closed in-story:** CSV effect columns (ST-27); both 7-day windows covered 8 dates (ST-32).
- **Writers:** the slice said two trade exports exist; there is one (addendum).
- **Worked examples:** trades closed 0, 6, 7 and 8 dates ago on both pages; every heatmap boundary; rules states.
- **Dependent states:** stale count 0, 1, 2; theme.
- **Callers:** heatmap, rules line, page label, four 7-day cutoffs.

### ST-28, ST-29, ST-30 — Trade plan records

`trade-plan-records` §4.

- **Data sources:** **gap closed by ST-30:** the new 400 joins the contract.
- **Writers:** checklist edits after entry are not logged today. **Gap closed by the lock.**
- **Worked examples:** 5 plan states; 3 kinds of request. No date window.
- **Dependent states:** plan link; plan status.
- **Callers:** form, Research read-only view, red-flag and rules-followed readers, the AI draft.

### ST-33, ST-41 — Settings

`data-download` §3.

- **Data sources:** **gap closed by ST-33:** the new endpoint.
- **Writers:** the download only reads.
- **Worked examples:** 6 data cases, including UTC midnight; 6 unsaved-edit cases.
- **Dependent states:** form against saved values; request state.
- **Callers:** links, sidebar, palette and shortcuts share one guard.

### ST-34, ST-35, ST-37, ST-38 — App shell

`app-shell` §6.

- **Data sources:** none shown.
- **Writers:** the existing boundary catches only download failures; confirmed.
- **Worked examples:** measured contrast. No threshold or date rule.
- **Dependent states:** error type; route; position after an exit; opener gone.
- **Callers:** one route boundary, two chat mounts, both app-name places, 11 animated components.

### ST-43, ST-44, ST-46, ST-47, ST-74 — Notifications and stop wording

`notifications` §5.

- **Data sources:** **gap closed by ST-46:** `telegram_configured`.
- **Writers:** re-delivery sends rows created while a type was off. **Gap closed by ST-43.**
- **Worked examples:** History against Feed (5 rows); age just under and at 24 hours, and over a weekend; grace days 10, 6, 1 and null.
- **Dependent states:** notice in four states; withheld answer.
- **Callers:** both History label places; the stop-time check must accept the new text.

### ST-51, ST-65 — Research and tickers

`research-and-tickers` §3.

- **Data sources:** **gaps closed in-story:** ATR in pounds for US (ST-51); one error code for every Yahoo failure (ST-65).
- **Writers:** the spec named a `PUT` route that does not exist. **Closed by a spec change.**
- **Worked examples:** 4 signals; 4 sector cases. No date rule.
- **Dependent states:** ticker known or new; last attempt.
- **Callers:** Research page; ticker creation; readers of sector names.

## §13 Boundary Pre-Check

**AI-calling items: no flags.** No item adds an AI-calling endpoint, so the AI endpoint security checklist is not triggered. Each item that touches an existing AI call has a covering §13 review:

- **Monthly summary (ST-70):** `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`
- **Briefing, chat and the shared check (ST-72, ST-74):** `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` (`strategy_rules.md` §13.2 AI-text sentence; §13.5 BLG-FEAT-50/51 row)
- **Plan drafts and thesis (ST-51, ST-73):** `docs/product/decisions/decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md`
- **Journal summary:** `docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`

ST-71 reviews outputs of all of these and changes none.

**Non-AI notes** (recorded, not blocking):

- **ST-05:** value, change and cash only; no allocation figure and no advice.
- **ST-13:** the direction cue compares two stored distances. It gives no score or suggestion.
- **ST-16:** gap-risk rules do not change (`docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md`).

## Notes

### Invocation

The user typed "Run design gate v9.23". Read as `run design-gate --cycle 2026-12-31__release-v9.23`, the only active cycle (state `Release_Planning_Complete`).

### Approval count

The approval question said 11 design records. There are 12; the choices listed in the question covered all of them.

### Post-gate-correction addendum

`claude/cycles/2026-12-31__release-v9.23/stage4_backlog_slice_addendum.md` was created with 53DD entries. Sprint Planning and Sprint Execution read it with the sealed slice. No entry adds or removes an item.

### Capacity to re-check at Sprint Planning

The plan holds 55.94 of 56 days, reserve included. The gate added work to ST-02, ST-05, ST-14, ST-17, ST-33, ST-41 and ST-43. ST-09, ST-19, ST-22, ST-27, ST-28 and ST-34 are partly built or smaller than planned. Sprint Planning re-estimates these stories before it seals.

### Artefacts produced and specs updated

- **Design artefacts:** 12 decision records under `docs/design/2026-12-31__release-v9.23/`.
- **Frontend specs:** 18 updated, each logged in `prompt_change_log.md`: `position_form.md` 1.21, `analytics.md` 2.8, `dashboard.md` 4.26, `navigation.md` 2.12, `notifications.md` 0.20, `performance.md` 1.8, `positions.md` 2.49, `reports.md` 0.38, `research_view.md` 1.7, `risk_dashboard.md` 0.1.21, `screener_results.md` 1.14, `settings.md` 1.16, `signals.md` 0.15, `ticker_universe.md` 1.5, `trade_history.md` 1.31, `trade_plan.md` 1.47, `watchlist.md` 0.12, `weekly_digest.md` 0.7.

The specs describe the design as it will be after the stories ship. Until then the app behaves as before.

### Obligations passed to Sprint Execution (outside this gate's write scope)

- **New API fields and statuses,** each with its contract and `openapi.yaml` in the same commit: `change_since_snapshot_gbp`, `change_since_date` (ST-05); the two run-distance fields (ST-13); split fields (ST-14); `null` drawdown values (ST-17); corrected history fields (ST-18); the checklist 400 (ST-30); `telegram_configured` (ST-46); `earnings.data_status` on Research (ST-63); the 503 (ST-65); fee-rate limits (ST-04).
- **New endpoints:** the batch earnings read (ST-06) and the data download (ST-33). Both change the endpoint count.
- **`design_system.md`:** heatmap rule 6 (ST-23); focus ring and reduced motion (ST-36, ST-37); app name colour (ST-35).
- **`metrics_definitions.md`:** drawdown no-history (ST-17); checklist lock in Rules Followed (ST-30); 7-date window (ST-32).
- **`docs/reference/glossary.md`:** "Weekly review" (ST-31).
- **Copy:** run `scripts/check_ui_copy_forbidden_phrases.py` and `scripts/check_strategy_copy.py` on every new text.
- **AI Compliance & Governance Officer:** confirms the ST-74 wording before the code change.

### Observations for filing (outside this gate's write scope; `/backlog-add` at Sprint Planning)

- **Stop Compliance marks a protective stop as non-compliant.** `_compute_stop_compliance` (`backend/services/compliance_service.py:69–73`) returns false when the stop is above the entry price, which is normal for a winning position with a trailing stop.
- **The Research page has no Earnings panel** although `research_view.md` §4.5 specifies one.
- **Maximum drawdown and recovery factor read total portfolio value, deposits included** (`backend/services/analytics_service.py:159–194`), so a withdrawal looks like a loss and a deposit like a gain.
- **Some fields outside the shared controls still use the 1 px focus ring:** `TradePlan.js`, `NotificationsHistory.js:168`, `ProspectiveHeatPanel.js:148`, `ReportViews.js:906`.
