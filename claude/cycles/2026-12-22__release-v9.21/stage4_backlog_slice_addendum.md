**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** 2026-12-22__release-v9.21

# Post-Gate-Correction Addendum — 2026-12-22__release-v9.21

The corrections below add to the sealed `stage4_backlog_slice.md`; they do not replace or edit it. Sprint Planning and Sprint Execution must read both files together as the combined authoritative scope. No entry adds or removes an item or changes a priority.

## ST-01 — Ranking fields, the marker wording and the month-end date source
**Found at:** Design Gate STEP 2.2 (data sources, writers)
**Correction:** The design is `docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md`.
1. **No rank number** (Product Owner decision, 2026-12-22). The marker reads "Outside ranking". The run marker stores tickers only (`database.py:4390`), so "rank N" has no source.
2. `momentum_rank` is the holding's 1-based place in the latest run's `tickers_ranked`, which is written in rank order. It is `null` when the holding is not in that list.
3. `in_top_ranking` is `null` (not `false`) when no momentum run has ever completed. AC 1 ("absent from the latest run returns `false`") holds whenever a run exists.
4. Two more fields on each `GET /positions` row close a data-source gap for the header date and the "last three trading days" window: `next_rebalance_date` and `trading_days_to_rebalance`. Both come from the month-end job's own last-trading-day helper for the row's market, and the browser never computes either. Add them to the contract and `openapi.yaml` with the three slice fields.
5. Positions where risk-off, a post-grace stop breach or a pending split applies are not marked and not counted (§8.4 precedence). In-grace positions are.
6. AC 3's "fixed clock" may be met by mocking `trading_days_to_rebalance`; the window is computed server-side.
7. **ST-45 (EPIC-05) shares the helper.** `next_rebalance_date` must call the same function as `generate_rebalance_exit_signals`. Whichever of ST-01 and ST-45 lands second makes both use the per-market exchange calendar.
8. The fields are added in the `GET /positions` endpoint (`main.py:719`), not in `get_positions_with_prices()`.
**Date:** 2026-12-22

## ST-02 — Open R uses the native price basis; AC 2 restated
**Found at:** Design Gate STEP 2.2 (writers, worked examples)
**Correction:** Product Owner decision, 2026-12-22. Open R = `(current_price_native − entry_price) ÷ (entry_price − initial_stop)`, the same formula as Trade History's R (`TradeHistoryTable.js:28`). This replaces the Scope's "sterling basis". No FX enters the formula, so AC 2 is restated: "Positions shows Open R for a UK and a US position, including a US position with NULL `entry_fx_rate` (shown normally). '—' with its reason shows for no initial stop, a stop at or above entry, no price and a pending split. Unit tests cover these cases and the closed-trade equality with Trade History's R. Playwright covers the column." `metrics_definitions.md` records the native basis and the rounding (`formatR`, 2 dp). Design: `open-r/decision_record.md`.
**Date:** 2026-12-22

## ST-03 — The exit failure is already inline; remove the remaining guard alerts
**Found at:** Design Gate STEP 1 (classification)
**Correction:** The inline failure shipped at v9.19 ST-21 (BLG-BE-228). `positions.md` v2.34 §Exit Submit says "No `window.alert`", the exit returns `exitMutation.mutateAsync` (`Positions.js:1338`), and `tests/e2e/positions-exit-modal.spec.js` SC-PEM-02 covers the failure. Remainder:
- `handleExit` still calls `alert()` for three guards (`Positions.js:1320–1333`: invalid position data, shares, exit price). Throw an `Error` instead, so `ExitModal` shows its inline `exit-error`.
- Confirm that SC-PEM-02 asserts the entered values are kept; add the assertion if not (AC).
- The slice's "positions.md §Exit Dialog" is §Exit Submit, which already says the failure state applies on both pages.

Sprint Planning may lower the 0.5d estimate.
**Date:** 2026-12-22

## ST-06 — The stale-price flag and marker already shipped; verify and close
**Found at:** Design Gate STEP 1 (classification)
**Correction:** Both ACs were met at v9.14 (BLG-BE-168, BLG-FE-214):
- `GET /positions` returns `price_is_stale` (`position_service.py:211`, `:385`), tested in `tests/test_portfolio_price_integrity.py:55` and `tests/test_fx_market_matrix.py:116`.
- Positions shows the marker (`positions.md` §Stale Price Marker; `tests/e2e/stale-price-marker.spec.js` SC-SPM-01a/01b).

The story verifies, records the evidence and closes. Sprint Planning may lower its 0.5d estimate.
**Date:** 2026-12-22

## ST-07 — Copy and in-form rejection already shipped; one confirmation remains
**Found at:** Design Gate STEP 1 (classification)
**Correction:** The plain-language caption and 400, built from `ATR_PERIOD_DAYS`, shipped at v9.19 ST-04 (backlog `BLG-UX-06` Progress line; `position_service.py:1168–1174`, `NO_STOP_NEXT_STEP`). Since v9.20 ST-05, the save-time rejection is shown in the form above the submit, not in a toast (`TradeEntry.js` `onError` → `setSaveError`; `design_system.md` §Error Messages 4). That answers the "stay visible on the form" decision. Remainder: AC 3, the Strategy Rules & System Intent Owner's confirmation that the reject behaviour is unchanged, plus the evidence. Sprint Planning may lower the 0.5d estimate.
**Date:** 2026-12-22

## ST-08 — Response shape; miss rate before Sprint Planning seals
**Found at:** Design Gate STEP 2.2
**Correction:** The design is `ai-system-text/decision_record.md` §3–§4:
- `summary_notes`, `actions[i].description_notes` and `response_notes` hold `{kind, text}` notes (`stop_time`, `ticker_outside_context`, `withheld`).
- A withheld model field is `""`, with one `withheld` note.
- An "Added by the app:" line renders on the Dashboard briefing card, its Ask the AI answer and `AiChatWidget` (Positions, Signals).

Scope's first bullet ("before planning: pull the `[STOP-TIME-MISSING]` miss rate") is for Sprint Planning before it seals. It needs a read-only production query through the Supabase MCP server, shown to the user first.
**Date:** 2026-12-22

## ST-10 — Footer wording and the test it changes
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** The footer rule is in `monitor-footer/decision_record.md` §2. `tests/e2e/monitor-grace-aware-suggestions.spec.js:77` (SC-MGS-01) asserts "All positions healthy" for an in-grace breach. ST-10 changes it to "No exits suggested · 1 in grace below its stop".
**Date:** 2026-12-22

## ST-04 and ST-05 — Threshold rejected; format and refresh rules
**Found at:** Design Gate STEP 1 and STEP 2.2
**Correction:** On ST-05, the Product Owner decided on 2026-12-22 that there is no threshold. The rationale for `metrics_definitions.md`'s "Threshold: none" line is in `stop-freshness/decision_record.md` §2. ST-05 needs no Playwright case, and ST-04 applies no threshold. ST-04 follows §3–§5 of that record. SC-SS-09b's "48.0 h" for 47.96 becomes "2 d 0 h".
**Date:** 2026-12-22

## ST-40 — Draft strings for the Officer's re-ruling; sequencing with ST-08
**Found at:** Design Gate STEP 2.2
**Correction:** `ai-system-text/decision_record.md` §5 gives draft strings and the EXIT reasons, which are code-written from the briefing's `get_positions` snapshot. The AI Compliance & Governance Officer rules the final wording before the change (AC 1). If ST-40 lands before ST-08, its strings go in the current fields, and ST-08 later moves them into `withheld` notes.
**Date:** 2026-12-22

## ST-52 and ST-53 — The staging design check list
**Found at:** Design Gate STEP 1 (classification: Design Pre-Approved with a condition)
**Correction:** The recorded staging check covers these.
- **ST-52 (framer-motion):** page transitions (`App.js`, `Layout.js`); the Export modal (`ExportModal.js`); cards and rows (`SignalCard.js`, `PositionCard.js`, `StatsCard.js`, `DataTable.js`); Settings preference rows (`PreferenceRow.js`); Reports charts (`PortfolioGrowthChart.js`, `PerformanceSummary.js`); Trade History and Trade Entry. That is 17 files in all.
- **ST-53 (lucide-react, 124 files):** navigation icons, table action icons on Positions, the alert and badge icons (`AlertTriangle`, `Clock`, `Info`), plus the e2e specs that select icons by class.

Any visible change in motion timing, easing or an icon's shape returns the story to the Head of UX & Design as Design Required before merge (`design_gate_prompt.md` §6, motion and timing).
**Date:** 2026-12-22

## ST-74 and ST-75 — A code change that alters a displayed figure needs a design pass first
**Found at:** Design Gate STEP 1 (classification: Design Not Applicable with a condition)
**Correction:** Both stories decide first. If the decision changes code, so that the P&L or P&L % shown on Positions, the Dashboard or Portfolio changes, the story brings a design note with worked examples for every surface to the Head of UX & Design before the code change, as its own scope requires. A documentation-only outcome needs nothing more.
**Date:** 2026-12-22

## ST-26 — Access control stays outside the app's screens
**Found at:** Design Gate STEP 1 (classification: Design Not Applicable with a condition)
**Correction:** The sign-in screen belongs to the provider. If switching the layer on changes what the app shows (for example an expired session inside the app), that state comes back to the Head of UX & Design.
**Date:** 2026-12-22
