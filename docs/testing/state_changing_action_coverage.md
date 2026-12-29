**Owner:** Director of Quality
**Class:** Class 2
**Status:** Active
**Version:** 1.3
**Last Updated:** 2026-12-29 (ST-57, ST-58, EPIC-06, v9.21, BLG-QA-289, BLG-QA-236 — regenerated from a full CI run; 2 actions added; a test now keeps the call sites in step); prior — 2026-12-22 (ST-31, EPIC-05, v9.20, BLG-QA-230 — the 14 uncovered actions now Covered by `state-changing-actions.spec.js`; partial update from a targeted call log, full regeneration tracked in BLG-QA-289); prior — 2026-11-02 (ST-29, EPIC-05, v9.14, BLG-QA-237 — row 2, the Positions-page Exit modal, now Covered by `positions-exit-modal.spec.js`); prior history retained — see prior entries in version control
**Sprint Item:** ST-24 (BLG-QA-227, EPIC-04, v9.13)

---

# State-Changing Action Coverage

Every frontend action that sends a POST, PUT, PATCH or DELETE to the app's API, and whether a Playwright test exercises it. The Daily Position Monitor sent `PATCH /positions/{id}` to a route that does not exist (BLG-FE-226), and no test noticed. This inventory, together with the suite-wide API status guard (`tests/e2e/fixtures/api-status-guard.js`), is what stops that happening silently again.

## How This Was Produced

1. **Call sites.** `scripts/check_frontend_api_calls.py` (ST-23) extracts every `doFetch`/`apiFetch` call in `src/` with its method and path. Its state-changing calls are the rows below: 54 call sites on 47 distinct routes, in 24 files. The Call site column names the files, without line numbers, ending with the file that sends the request; `(2)` marks that file's second call to the same route. `tests/test_state_changing_action_inventory.py` fails in CI when a call site has no row here, or a row has no call site (ST-58, v9.21).
2. **UI action.** Each call site was traced to the control that triggers it. A client method in `src/api/base44Client.js` was traced through its callers.
3. **Coverage.** The full Playwright suite runs in CI against a production build with `API_CALL_LOG=<file>`, across all 8 shards. The guard fixture then records every state-changing request the app sends to the API origin, mocked or not, with the spec and test that sent it. An action counts as **covered** when at least one test sent its request from that action's control. A route reached from several controls was attributed per control from the test titles. A `{param}` route does not count a request to a literal sibling route (e.g. `DELETE /watchlist/bulk` is not `DELETE /watchlist/{id}`).

Run: 2026-12-29, CI run 52528111441, branch `exec/2026-12-22__release-v9.21/EPIC-06`, commit `a411973b6`, 1,934 tests across 8 shards. One test failed (SC-REP-02a, a mistake in the test, since fixed); it sends no state-changing call. Row 55's test was added after that run.

To regenerate: take the `e2e-logs-shard-*` artifacts of a full `playwright.yml` run (`gh run download <run id> -p 'e2e-logs-shard-*'`; kept 14 days). Every run writes `state-changing-calls.jsonl` in each. Then repeat steps 2 and 3. No local full run is needed.

## Defects the Guard Exposed

None. The first full run with the guard failed 20 tests in 5 specs. Every 404 was a response the API contract documents ("no plan linked", "no debrief yet", "no reflection saved", `version_not_found`, "plan not found"). Each of those specs now declares its 404 with `allowApiErrors(...)`. No 405 occurred.

## Primary Actions

| # | Action (UI) | Request | Call site | Status | Evidence / tracking |
|---|-------------|---------|-----------|--------|---------------------|
| 1 | Exit selected positions (Daily Position Monitor) | `POST /positions/{id}/exit` | `pages/Dashboard.js` → `api/base44Client.js` | Covered | `monitor-exit-queue.spec.js` SC-MEQ-01..04 |
| 2 | Confirm exit (Positions page Exit modal) | `POST /positions/{id}/exit` | `pages/Positions.js` → `api/base44Client.js` | Covered | `positions-exit-modal.spec.js` SC-PEM-01..02 (ST-29, BLG-QA-237, 2026-11-02) |
| 3 | Add position (Trade Entry) | `POST /portfolio/position` | `api/base44Client.js` | Covered | `smoke-critical-paths.spec.js`, `trade-entry-system-stop.spec.js` |
| 4 | Calculate position size | `POST /portfolio/size` | `api/base44Client.js` | Covered | `position-sizing-widget-behaviours.spec.js`, `smoke-critical-paths.spec.js` |
| 5 | Mark reviewed (Positions table view) | `PATCH /positions/{id}/mark-reviewed` | `pages/Positions.js` | Covered | `position-review-cadence-nudge.spec.js` SC-RCN-06 |
| 6 | Mark reviewed (position card, grid view) | `PATCH /positions/{id}/mark-reviewed` | `components/positions/PositionCard.js` | Covered | `state-changing-actions.spec.js` SC-SCA-01 (ST-31, BLG-QA-230, 2026-12-22) |
| 7 | Save position note | `PATCH /positions/{id}/note` | `pages/Positions.js` → `api/base44Client.js` | Covered | `state-changing-actions.spec.js` SC-SCA-02 / SC-SCA-03 (ST-31, BLG-QA-230, 2026-12-22) |
| 8 | Save position tags | `PATCH /positions/{id}/tags` | `pages/Positions.js` → `api/base44Client.js` | Covered | `state-changing-actions.spec.js` SC-SCA-02 / SC-SCA-03 (ST-31, BLG-QA-230, 2026-12-22) |
| 9 | Deposit / withdraw cash | `POST /cash/transaction` | `components/cash/CashManagementModal.js` → `api/base44Client.js` | Covered | `cash-management-global-trigger.spec.js` |
| 10 | Save settings (existing record) | `PATCH /settings/{id}` | `pages/Settings.js` → `api/base44Client.js` | Covered | `settings-last-change.spec.js`, `settings-strategy-parameters-fixed.spec.js` |
| 11 | Save settings (first save, no record yet) | `POST /settings` | `pages/Settings.js` → `api/base44Client.js` | Covered | `state-changing-actions.spec.js` SC-SCA-04 (ST-31, BLG-QA-230, 2026-12-22) |
| 12 | Update signal status (Signals page) | `PATCH /signals/{id}` | `pages/Signals.js` → `api/base44Client.js` | Covered | `signal-card.spec.js` |
| 13 | Add signal to watchlist (Signals page) | `POST /watchlist` | `pages/Signals.js` | Covered | `signal-card.spec.js` |
| 14 | Add result to watchlist (Screener) | `POST /watchlist` | `pages/Screener.js` | Covered | `screener.spec.js` SC-SCR-11..13, `screener-uk-suffix.spec.js` SC-UK-04 |
| 15 | Run screener | `POST /screener/run` | `pages/Screener.js` | Covered | `screener.spec.js`, `empty-state-next-action.spec.js` SC-ESN-03 |
| 16 | Add watchlist entry (Watchlist modal) | `POST /watchlist` | `hooks/useWatchlistEntryForm.js` | Covered | `state-changing-actions.spec.js` SC-SCA-05 (ST-31, BLG-QA-230, 2026-12-22) |
| 17 | Edit watchlist entry (Watchlist modal) | `PATCH /watchlist/{id}` | `hooks/useWatchlistEntryForm.js` | Covered | `state-changing-actions.spec.js` SC-SCA-06 (ST-31, BLG-QA-230, 2026-12-22) |
| 18 | Keep stale watchlist entry | `PATCH /watchlist/{id}` | `hooks/useWatchlistModal.js` | Covered | `watchlist-staleness-review.spec.js` SC-WLS-04 |
| 19 | Delete watchlist entry (Watchlist modal) | `DELETE /watchlist/{id}` | `hooks/useWatchlistEntryForm.js` | Covered | `state-changing-actions.spec.js` SC-SCA-07 (ST-31, BLG-QA-230, 2026-12-22) |
| 20 | Bulk tag watchlist entries | `POST /watchlist/bulk-tag` | `pages/Watchlist.js` | Covered | `bulk-actions-toolbar.spec.js` |
| 21 | Bulk remove watchlist entries | `DELETE /watchlist/bulk` | `pages/Watchlist.js` | Covered | `bulk-actions-toolbar.spec.js` SC-BAT-06 |
| 22 | Save new trade plan | `POST /trade-plans` | `pages/TradePlan.js` | Covered | `trade-plan-clone.spec.js`, `entry-checklist.spec.js` |
| 23 | Save existing trade plan | `PUT /trade-plans/{id}` | `pages/TradePlan.js` | Covered | `trade-plan.spec.js` SC-TP-30 |
| 24 | Abandon trade plan (submit) | `PUT /trade-plans/{id}` | `pages/TradePlan.js (2)` | Covered | `state-changing-actions.spec.js` SC-SCA-08 (ST-31, BLG-QA-230, 2026-12-22) |
| 25 | Improve plan with AI | `POST /trade-plans/generate-plan` | `pages/TradePlan.js` | Covered | `trade-plan.spec.js` |
| 26 | Delete one trade plan | `DELETE /trade-plans/{id}` | `pages/TradePlans.js` | Covered | `state-changing-actions.spec.js` SC-SCA-09 (ST-31, BLG-QA-230, 2026-12-22) |
| 27 | Bulk tag trade plans | `POST /trade-plans/bulk-tag` | `pages/TradePlans.js` | Covered | `bulk-actions-toolbar.spec.js` |
| 28 | Bulk archive trade plans | `PUT /trade-plans/bulk-archive` | `pages/TradePlans.js` | Covered | `bulk-actions-toolbar.spec.js` |
| 29 | Bulk delete trade plans | `DELETE /trade-plans/bulk` | `pages/TradePlans.js` | Covered | `bulk-actions-toolbar.spec.js` SC-BAT-10 |
| 30 | Save trade reflection | `POST /trades/{id}/reflection` | `components/trades/TradeReflectionModal.js` → `api/base44Client.js` | Covered | `state-changing-actions.spec.js` SC-SCA-10 (ST-31, BLG-QA-230, 2026-12-22) |
| 31 | Generate / regenerate post-trade debrief | `POST /trades/{id}/debrief` | `components/trades/TradeDebrief.js` | Covered | `trade-debrief.spec.js` SC-DBF-02a, 07a..09b |
| 32 | Generate AI journal summary | `POST /ai/journal-summary` | `pages/TradeHistory.js` | Covered | `trade-history-ai-journal-summary.spec.js` |
| 33 | Save filter preset | `POST /saved-filters` | `components/trades/SavedFiltersControl.js` | Covered | `saved-filters-calendar-view.spec.js` SC-SFC-03 |
| 34 | Delete filter preset | `DELETE /saved-filters/{id}` | `components/trades/SavedFiltersControl.js` | Covered | `state-changing-actions.spec.js` SC-SCA-11 (ST-31, BLG-QA-230, 2026-12-22) |
| 35 | Ask the AI chat | `POST /ai/chat` | `components/AiChatWidget.js` → `api/base44Client.js` | Covered | `epic02-v62-ai-briefing-chat.spec.js`, `chat-answer-rating.spec.js` |
| 36 | Rate a chat answer | `POST /ai/chat/{answer_id}/rating` | `components/AiChatWidget.js` → `api/base44Client.js` | Covered | `chat-answer-rating.spec.js` SC-CAR-01..05 |
| 37 | Load AI daily briefing | `POST /ai/daily-briefing` | `components/dashboard/home/AiDailyBriefing.js` → `api/base44Client.js` | Covered | `ai-briefing-progressive-disclosure.spec.js` |
| 38 | Create alert threshold rule | `POST /alerts/rules` | `components/notifications/AlertThresholdsSection.js` | Covered | `alert-thresholds-empty-state.spec.js` |
| 39 | Edit or toggle alert threshold rule | `PATCH /alerts/rules/{id}` | `components/notifications/AlertThresholdsSection.js` | Covered | `state-changing-actions.spec.js` SC-SCA-12 (ST-31, BLG-QA-230, 2026-12-22) |
| 40 | Create price alert | `POST /price-alerts` | `components/notifications/CustomPriceAlertsSection.js` | Covered | `custom-price-alerts.spec.js` |
| 41 | Delete price alert | `DELETE /price-alerts/{id}` | `components/notifications/CustomPriceAlertsSection.js` | Covered | `custom-price-alerts.spec.js` |
| 42 | Save notification preferences | `PATCH /notifications/preferences` | `pages/NotificationPreferences.js` | Covered | `notifications.spec.js` |
| 43 | Mark notification read | `PATCH /notifications/{id}` | `pages/Notifications.js` | Covered | `notifications.spec.js` |
| 44 | Mark all notifications read | `POST /notifications/mark-all-read` | `pages/Notifications.js` | Covered | `notifications.spec.js` |
| 45 | Add ticker to universe | `POST /ticker-universe` | `pages/TickerUniverse.js` | Covered | `ticker-universe.spec.js` SC-TU-02b/c |
| 46 | Reactivate ticker | `POST /ticker-universe` | `pages/TickerUniverse.js (2)` | Covered | `state-changing-actions.spec.js` SC-SCA-13 (ST-31, BLG-QA-230, 2026-12-22) |
| 47 | Deactivate ticker | `DELETE /ticker-universe/{ticker}` | `pages/TickerUniverse.js` | Covered | `ticker-universe.spec.js` |
| 48 | Run replay | `POST /replay/run` | `pages/Replay.js` | Covered | `replay-mode.spec.js`, `accessibility-axe-scan.spec.js` |
| 49 | Generate monthly P&L narrative | `POST /reports/monthly-pnl/narrative` | `components/reports/MonthlyNarrativeCard.js` | Covered | `monthly-pnl-narrative.spec.js` |
| 50 | Run rule-change backtest | `POST /strategy/backtest-rule-change/run` | `pages/StrategyBenchmark.js` → `api/base44Client.js` | Covered | `backtest-rule-change.spec.js` |
| 51 | Test all endpoints (System Status) | `POST /test/endpoints` | `pages/SystemStatus.js` | Covered | `system-status.spec.js` |
| 52 | Run calculation validation (System Status) | `POST /validate/calculations` | `pages/SystemStatus.js` | Covered | `state-changing-actions.spec.js` SC-SCA-14 (ST-31, BLG-QA-230, 2026-12-22) |
| 53 | Record a core-loop event (open a Today item; view the Weekly Digest) | `POST /digest/events` | `components/dashboard/home/TodayList.js`, `pages/WeeklyDigest.js` → `api/loopEvents.js` | Covered | `dashboard-today-list.spec.js`, `weekly-digest.spec.js` (ST-57, v9.21) |
| 54 | Confirm a stock split (Positions) | `POST /positions/{id}/split-adjustment/confirm` | `components/positions/SplitConfirmDialog.js` | Covered | `positions-split-detected.spec.js` (ST-57, v9.21) |
| 55 | Remove the watchlist entry after opening its position (Trade Entry) | `DELETE /watchlist/{id}` | `pages/TradeEntry.js` | Covered | `state-changing-actions.spec.js` SC-SCA-15 (ST-57, v9.21) |

**Totals:** 55 primary actions; 55 covered; 0 not covered.

## Client Methods With No Caller

None. The methods listed here until v9.20 have since been removed from `api/base44Client.js`.

## Notes

- **Unanswered request in an existing test (resolved 2026-12-22, ST-31).** `position-review-cadence-nudge.spec.js` SC-RCN-06 mocked `**/positions*`, a glob that does not match `/positions/{id}/mark-reviewed`, so its PATCH went unanswered. It now has its own `**/positions/*/mark-reviewed` route, and the test asserts the mocked 200 response. SC-RCN-06 sends the request from the Table view; row 6 (the Grid view card) is covered by SC-SCA-01.
- **Related:** `scripts/check_frontend_api_calls.py` (ST-23) is the static half of this control: it fails CI on a call to a route missing from `openapi.yaml`. The guard fixture is the runtime half.
