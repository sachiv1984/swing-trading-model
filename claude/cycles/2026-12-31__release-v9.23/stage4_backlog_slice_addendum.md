**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** 2026-12-31__release-v9.23

# Post-Gate-Correction Addendum — 2026-12-31__release-v9.23

The corrections below add to the sealed `stage4_backlog_slice.md`; they do not replace or edit it. Sprint Planning and Sprint Execution read both files together. No entry adds or removes an item or changes a priority. Short names such as `trade-costs` are records under `docs/design/2026-12-31__release-v9.23/`.

## ST-01 — Two panels show by default
**Found at:** Design Gate STEP 2.2
**Correction:** The Strategy Compliance and paper account panels sit under the table, so they now show on opening. Update every Playwright spec that expects the grid first. Storage key: `positions.viewMode`.
**Date:** 2026-12-31

## ST-02 — The card is renamed
**Found at:** Design Gate Product Owner decision
**Correction:** The card counts signals, so it becomes "New Signals" and opens `/Signals`. AC 2 ("both show N") holds when all of today's signals are new; otherwise the card reads "{n} new of {m} signals today". Update QD-01, QD-03 and QD-04 fixtures for the new name in the quiet-day line.
**Date:** 2026-12-31

## ST-04 — What "0.15" means in the acceptance criteria
**Found at:** Design Gate Product Owner decision
**Correction:** Settings takes percentages. "A rate of 0.15 is refused" applies to the stored fraction (15%). In the percentage field, 0.15 is the valid default and 15 is refused; the API refuses the fraction 0.15. Limits: 0, or 0.01% to 2% (0, or 0.0001 to 0.02 in the API). The story also stops `|| 0.0015` and `|| 0.005` replacing a stored 0, at `TradeEntry.js:412` and `ExitModal.js:151`, `:192`, `:201`, and shows percentages in `SettingsLastChange.js`.
**Date:** 2026-12-31

## ST-04 and ST-80 — Order on staging
**Found at:** Design Gate STEP 2.2
**Correction:** Staging holds 0.5 for both rates, which the new limits refuse, so any Settings save there fails until ST-80 corrects the seed. Ship ST-80 first, or in the same release window.
**Date:** 2026-12-31

## ST-05 — Total P&L is wrong with no open positions
**Found at:** Design Gate STEP 2.2 (writers)
**Correction:** `get_portfolio_summary()` returns `total_pnl: 0` when nothing is open, and snapshots store that 0. The story returns cash − net deposits there, and skips stored snapshots with `position_count` 0 and `total_pnl` 0 when it picks the comparison. It adds `change_since_snapshot_gbp` and `change_since_date` to `GET /portfolio`, with the contract and `openapi.yaml`, from one helper shared with the Telegram daily summary. Add a test for the day the last position closes.
**Date:** 2026-12-31

## ST-06 and ST-16 — UK tickers leave the batch
**Found at:** Design Gate Product Owner decision
**Correction:** The Dashboard sends only US tickers. `EarningsAlertCard` counts open positions only, as today. The endpoint still accepts UK tickers.
**Date:** 2026-12-31

## ST-08 — A risk-off market also gives old signals
**Found at:** Design Gate STEP 2.2
**Correction:** A run in a risk-off market saves no signals, so old signals do not prove a failure. The badge states the latest date. Limit: more than 4 calendar days.
**Date:** 2026-12-31

## ST-09 — One gap is already met
**Found at:** Design Gate STEP 2.2
**Correction:** `isGraceEndingToday` is already shared by Home and Positions. Its remaining work is the `"1"` string test. Two `eslint-disable` lines remain, at `Positions.js:268` and `:269`.
**Date:** 2026-12-31

## ST-11 — The panel also clips long lists
**Found at:** Design Gate STEP 2.2
**Correction:** The panel has an inline `maxHeight: 600px` with hidden overflow, so many positions are cut off vertically too. Remove both limits. The height change must not run under reduced motion.
**Date:** 2026-12-31

## ST-12 — Contract line
**Found at:** Design Gate STEP 2.2
**Correction:** Update the `stop_age_days` line in `position_endpoints.md`, which says no timestamp exists. Count in UTC dates, never below 0.
**Date:** 2026-12-31

## ST-13 — Old-run rule
**Found at:** Design Gate STEP 2.2
**Correction:** No cue when `stop_distance_run_date` is more than 4 calendar days old.
**Date:** 2026-12-31

## ST-14 — Two API additions
**Found at:** Design Gate STEP 2.2
**Correction:** `split_adjustments` gains `entry_price_before` and `entry_price_after`, worked out by the server. `GET /trades` and `GET /reports/tax-year` rows gain `split_adjustments`. Contracts and `openapi.yaml` in the same commit. The tax-year CSV layout does not change.
**Date:** 2026-12-31

## ST-16 — Two deviations close
**Found at:** Design Gate STEP 2.2
**Correction:** The specs now give the 60-second hold and the "Unknown" wording. Both had been accepted on 2026-11-24.
**Date:** 2026-12-31

## ST-17 — More readers, and the contract value
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** The no-history value is `null`. Readers to update: the print report (`AnalyticsSection.js:74–79`), `validation_service.py:158` and `:178`, and Time Underwater, which must not say "At Peak" with no snapshots. `recovery_factor` is `null` too. Remove the fallback at `RiskDashboard.js:53`. Update `metrics_definitions.md` §Max Drawdown and §Current Drawdown.
**Date:** 2026-12-31

## ST-18 — The history contract is wrong today
**Found at:** Design Gate STEP 2.2
**Correction:** `GET /portfolio/history` returns `date` and no `id`; the contract says `snapshot_date` and `id`. Correct the contract and `openapi.yaml`, not the response. The chart shows even with no closed trades. Existing chart title: "Closed-trade profit over time".
**Date:** 2026-12-31

## ST-19 — Five section headings, not four
**Found at:** Design Gate STEP 2.2
**Correction:** Performance has had five sections since v9.18, so the heading outline test expects five `<h2>`s. The 150 ms idle wait from v9.22 already covers part of the first scope line; the slow-response test decides what is left.
**Date:** 2026-12-31

## ST-20 — Journal has no section index
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** `SectionIndex` is used by Performance and Trade Plan only. Journal uses tabs, so its existing tests are the check there.
**Date:** 2026-12-31

## ST-23 — Legend and boundaries
**Found at:** Design Gate STEP 2.2
**Correction:** The legend uses different colours from the tiles; use the same classes. The story measures the dark contrasts again in a test.
**Date:** 2026-12-31

## ST-26 — One wording, no API change
**Found at:** Design Gate Product Owner decision
**Correction:** Every unclassified trade reads "Not known".
**Date:** 2026-12-31

## ST-27 — There is one trade export, not two
**Found at:** Design Gate STEP 2.2 (writers)
**Correction:** Only `GET /trades/export/csv` exports trades. `src/utils/csvExport.js` serves the Screener and Watchlist. "Both exports" in the scope and criteria means this one. The columns go last.
**Date:** 2026-12-31

## ST-28 — "§5" is already gone
**Found at:** Design Gate STEP 2.2
**Correction:** v9.19 removed it. What remains is naming where the stop came from: the signal, the user or the saved plan.
**Date:** 2026-12-31

## ST-29 and ST-30 — The AI draft follows the locks
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** "Improve with AI" can fill the regime and update the checklist (`TradePlan.js:1328–1340`). It must do neither once the rule or lock applies.
**Date:** 2026-12-31

## ST-31 — Other places that name the page
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** Also change `NotificationPreferences.js:50`, the glossary UI Labels row (`docs/reference/glossary.md:310`) and the tests that match "Weekly Digest". The Telegram message and the Help line about it keep their name.
**Date:** 2026-12-31

## ST-32 and ST-61 — Same functions, one rule
**Found at:** Design Gate STEP 2.2
**Correction:** The 7-date window changes at `database.py:6709`, `analytics_service.py:29`, `routers/analytics.py:72` and `Performance.js:64`. ST-61 changes the same functions to UTC, so build them together or in turn. A trade closed exactly 7 dates ago is out on both pages and counts in the "a week ago" journal rate.
**Date:** 2026-12-31

## ST-33 — The record types
**Found at:** Design Gate STEP 2.2
**Correction:** The slice says "every listed record type" but lists none. `data-download` §1 is the list. Text cells that start with `=`, `+`, `-` or `@` are escaped; negative numbers are not text and stay as they are.
**Date:** 2026-12-31

## ST-34 — A boundary already exists
**Found at:** Design Gate STEP 2.2
**Correction:** `RouteLoadErrorBoundary` (`RouteBoundary.js:78`) catches download failures and passes other errors on. Extend it instead of adding a second one, and add the chat boundary at `Signals.js:444` and `Positions.js:479`.
**Date:** 2026-12-31

## ST-38 — Exact focus targets
**Found at:** Design Gate STEP 2.2
**Correction:** `app-shell` §5 names the target for each overlay, including after a confirmed exit when the row has gone (the Positions page heading).
**Date:** 2026-12-31

## ST-41 — Back button is out of reach
**Found at:** Design Gate Product Owner decision
**Correction:** The app uses `HashRouter`, so the browser's Back and Forward buttons cannot be held. The prompt covers links, the sidebar, the palette, keyboard shortcuts, and closing or reloading the tab.
**Date:** 2026-12-31

## ST-43 and ST-44 — Current behaviour, and the age limit
**Found at:** Design Gate STEP 2.2 (writers)
**Correction:** Today re-delivery checks only the current preference (`alerts_service.py:975–988`), so rows created while a type was off are sent once it is on. Record the reason at creation and leave those rows out. The age limit is 24 hours from `created_at`. An aged row must not report `pending`; the story sets its status in `alerts_endpoints.md`.
**Date:** 2026-12-31

## ST-47 — Relabel only
**Found at:** Design Gate Product Owner decision
**Correction:** The column becomes "Telegram requested". No API change.
**Date:** 2026-12-31

## ST-48 — Page name after the rename
**Found at:** Design Gate STEP 2.2
**Correction:** Any digest link to the Weekly Digest page uses "Weekly review". The message title stays.
**Date:** 2026-12-31

## ST-51 — When there is no stop
**Found at:** Design Gate STEP 2.2
**Correction:** A US signal with no usable stop shows "—", never the pounds figure.
**Date:** 2026-12-31

## ST-63 — The Research page shows no earnings
**Found at:** Design Gate STEP 2.2 (writers)
**Correction:** `research_view.md` §4.5 specifies an Earnings panel, but `Research.js` has none. The story passes `data_status` through as written; the missing panel is recorded as a deviation and is not in this story.
**Date:** 2026-12-31

## ST-65 — Status code and routes
**Found at:** Design Gate STEP 2.2
**Correction:** "Yahoo isn't responding" uses 503, separate from 422. The spec named a `PUT` route that does not exist; reactivating uses `POST`. The Deactivate failure also shows a message.
**Date:** 2026-12-31

## ST-74 — Use the day label, not days left
**Found at:** Design Gate STEP 2.2
**Correction:** The slice's example says "6 days left". Use "(Day {n} of 10)", the label on Positions, so the two cannot disagree by a day. The AI Compliance & Governance Officer confirms the text before the code change.
**Date:** 2026-12-31
