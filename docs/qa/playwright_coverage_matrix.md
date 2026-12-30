**Owner:** Director of Quality
**Class:** Planning Document (Class 4)
**Status:** Active
**Version:** 1.6
**Last Updated:** 2026-12-30 (ST-84, BLG-QA-259, v9.22 — §2 Spec File Index is now written by a script and checked in CI, 104→206 files); prior — 2026-09-16 (ST-18, BLG-QA-167, v9.5 — §2 re-derived, 39→104 files); prior — 2026-09-09 (ST-05, BLG-QA-82, v9.3 — SignalCard rows consolidated to signal-card.spec.js); prior history retained — see prior entries in version control
**Cycle:** 2026-06-01__release-v4.8 (ST-06 — BLG-QA-39); 2026-09-09__release-v9.3 (ST-05 — BLG-QA-82); 2026-09-15__release-v9.5 (ST-18 — BLG-QA-167); 2026-12-29__release-v9.22 (ST-84 — BLG-QA-259)

---

# Playwright Scenario Coverage Matrix

## 1. Purpose

This matrix maps delivered features and stories (v3.7–v4.2) to their Playwright E2E test coverage. It identifies features with zero automated coverage and flags staging-only ACs that are not amenable to Playwright automation.

---

## 2. Spec File Index

Written by `python3 scripts/playwright_spec_index.py --write`. Run it in the same commit that adds, renames or removes a spec file: `tests/test_playwright_spec_index.py` fails in CI when a file has no row. A description may be edited by hand and is kept.

| Spec File | Scenarios | Primary Features Covered |
|-----------|----------|--------------------------|
| `accessibility-axe-scan.spec.js` | 29 | Standalone axe-core WCAG accessibility CI scan (ST-21, BLG-QA-83, v9.0) — 4 representative pages, serious/critical violations block |
| `ai-app-notes.spec.js` | 6 | App-written notes beside AI answers — ST-08 (BLG-UX-07, EPIC-01, v9.21) |
| `ai-briefing-progressive-disclosure.spec.js` | 8 | AI daily briefing card expand/collapse progressive disclosure |
| `ai-usage-costs.spec.js` | 9 | AI cost view (single-provider Claude total) |
| `alert-history-empty-state.spec.js` | 2 | Alert History Empty State — v9.7 ST-06 (BLG-FE-179) |
| `alert-history-values.spec.js` | 6 | Alert History compact values (ST-04, BLG-FE-228, EPIC-01, v9.18) |
| `alert-nav-badge.spec.js` | 9 | Alert navigation badge |
| `alert-thresholds-empty-state.spec.js` | 14 | Alert thresholds empty state |
| `analytics-mobile-responsive.spec.js` | 7 | PerformanceAnalytics mobile responsive audit (ST-12, BLG-FE-94, v8.5) — against analytics.md §Responsive Behavior |
| `analytics-section-link.spec.js` | 10 | Analytics Section Link — ST-04 (EPIC-01, v9.16, BLG-FE-253) |
| `api-status-guard.spec.js` | 5 | E2E: API status guard self-test — ST-24 (EPIC-04, v9.13, BLG-QA-227) |
| `arc2-happy-path.spec.js` | 1 | Arc 2 (Pre-Trade Research & Planning) — arc-level happy path (ST-24, BLG-QA-21, EPIC-06, v9.16) |
| `arc5-compliance-section.spec.js` | 18 | Arc 5 compliance UI section |
| `backtest-rule-change.spec.js` | 5 | Backtest Rule Change tab (ST-07, BLG-FEAT-89, v8.9) — in-app backtesting engine for strategy rule changes |
| `browser-tab-title.spec.js` | 8 | v9.15 ST-13 (BLG-FE-249, EPIC-02) — a browser-tab title for each page |
| `bulk-actions-toolbar.spec.js` | 12 | Bulk actions on list/table views (`BLG-FE-117`) |
| `cash-management-global-trigger.spec.js` | 7 | Global Cash Management trigger (P1 hotfix) |
| `chart-interactivity.spec.js` | 21 | Chart interaction behaviours |
| `chart-text-alternatives.spec.js` | 7 | Chart text alternatives — ST-03 (EPIC-01, v9.20, BLG-FE-350) |
| `chat-answer-rating.spec.js` | 6 | AI Chat Answer Rating — ST-22 (EPIC-03, v9.13) — BLG-FE-208 |
| `coloured-button-fills.spec.js` | 12 | E2E: Coloured Button fills render as authored — ST-25 (EPIC-04, v9.13, BLG-FE-221) |
| `command-palette.spec.js` | 17 | Global command palette / cross-page search (`BLG-FE-115`) |
| `compliance-panel.spec.js` | 7 | Compliance panel |
| `compliance-recheck.spec.js` | 11 | On-demand SI-01 compliance recheck for open positions |
| `csp-script-policy.spec.js` | 2 | Content-Security-Policy script-src in the real built page (BLG-FE-325, 2026-11-19) |
| `custom-price-alerts.spec.js` | 11 | User-defined custom price alerts (`BLG-FE-116`) |
| `dashboard-grace-definition.spec.js` | 4 | One grace definition across the Dashboard — ST-10 (EPIC-02, v9.18, BLG-FE-308) |
| `dashboard-heading-outline.spec.js` | 4 | Dashboard heading outline — ST-07 (EPIC-01, v9.19, BLG-FE-313) |
| `dashboard-quiet-day.spec.js` | 8 | Quiet-day Dashboard — ST-09 (EPIC-02, v9.18, BLG-UX-11) |
| `dashboard-request-dedup.spec.js` | 4 | Dashboard: one request per resource — ST-14 (EPIC-02, v9.19, BLG-FE-316) |
| `dashboard-today-list.spec.js` | 39 | Dashboard "Today" list — ST-06 (BLG-FE-254, EPIC-02, v9.16) |
| `dialog-classname-override-fixes.spec.js` | 5 | Dialog className-override collision fixes |
| `earnings-calendar.spec.js` | 9 | Earnings calendar UI |
| `earnings-unknown.spec.js` | 12 | Earnings Unknown — ST-33 (BLG-FE-294, EPIC-06, v9.18) |
| `empty-state-next-action.spec.js` | 8 | Every empty state names one primary next action (ST-05, EPIC-01, v9.6, BLG-FE-181) |
| `entry-checklist.spec.js` | 16 | Pre-entry checklist |
| `epic01-v34-lifecycle.spec.js` | 16 | v3.4 EPIC-01 lifecycle scenarios |
| `epic01-v62-stops-alerts.spec.js` | 18 | SignalCard exit_rebalance status / stops & alerts |
| `epic01-v70-grid-badge-parity.spec.js` | 10 | Grid View badge parity |
| `epic02-v34-risk-prompts.spec.js` | 10 | v3.4 EPIC-02 risk prompts |
| `epic02-v62-ai-briefing-chat.spec.js` | 15 | AI Daily Briefing card & AI Chat widget |
| `epic03-v34-frontend.spec.js` | 21 | v3.4 EPIC-03 frontend |
| `exit-condition-surfacing.spec.js` | 9 | v9.10 ST-08 / ST-09 (BLG-FE-198 / BLG-FE-199, EPIC-02) — exit-condition surfacing |
| `exit-reason-badges.spec.js` | 5 | v9.13 ST-03 (BLG-FE-227, EPIC-01) — one shared exit-reason module |
| `fee-drag-trade-history.spec.js` | 7 | Fee drag in trade history |
| `focus-ring-and-reduced-motion.spec.js` | 12 | Shared focus ring and reduced motion — ST-08 (EPIC-01, v9.19, BLG-FE-314) |
| `form-error-summary.spec.js` | 6 | Form error summary — ST-05 (EPIC-01, v9.20, BLG-FE-342, P2 part) |
| `form-validation-error-color-fixes.spec.js` | 6 | Form-validation error text dark-token contrast fixes |
| `fx-rate-source.spec.js` | 4 | FX rate source indicator — ST-04 / ST-05 (EPIC-01, v9.14, BLG-BE-194 / BLG-BE-169) |
| `gap-risk-flag.spec.js` | 8 | Overnight/weekend gap risk flag |
| `gate-progress.spec.js` | 4 | Gate proximity indicator |
| `grace-panel-position-link.spec.js` | 7 | Risk Dashboard Grace Period panel → Positions deep link — ST-22 (BLG-FE-207, EPIC-03, v9.12) |
| `heading-light-theme-contrast.spec.js` | 4 | Dashboard/StrategyBenchmark heading contrast |
| `help-page.spec.js` | 8 | "How this works" help page — ST-01 and ST-02 (EPIC-01, v9.19, BLG-UX-16, BLG-FE-309) |
| `input-text-colours.spec.js` | 2 | Input Text Colours — ST-10 (EPIC-03, v9.16) — BLG-FE-223 |
| `journal.spec.js` | 23 | Journal page — ST-05 (EPIC-02, v9.17, BLG-FE-258) |
| `keyboard-operable-controls.spec.js` | 5 | Keyboard-operable controls (ST-01, BLG-FE-311, EPIC-01, v9.18) |
| `keyboard-shortcuts.spec.js` | 12 | Keyboard shortcuts |
| `keyboard-sortable-headers.spec.js` | 5 | Keyboard-operable sortable column headers — ST-01 (EPIC-01, v9.20, BLG-FE-345) |
| `legacy-dashboard-redirect.spec.js` | 5 | v9.15 ST-12 (BLG-FE-247, EPIC-02) — the legacy widget Dashboard route is removed |
| `legacy-storage-cleanup.spec.js` | 3 | Legacy placeholder data removed from browser storage — ST-17 (EPIC-02, v9.19, BLG-FE-319) |
| `lifecycle-badge-grace-calendar-days.spec.js` | 6 | Lifecycle badge agrees with the grace period in calendar days — ST-12 (EPIC-03, v9.10, BLG-FE-196) |
| `loading-states.spec.js` | 12 | Loading state indicators |
| `local-date-prefill.spec.js` | 3 | Trade, exit and cash dates default to the user's local date — ST-04 (BLG-FE-243, EPIC-01, v9.15) |
| `market-correlation.spec.js` | 8 | Market correlation panel |
| `market-regime-unknown.spec.js` | 2 | Unknown market regime — ST-03 (EPIC-01, v9.14, BLG-BE-193) |
| `modal-theming-token-conversion.spec.js` | 5 | Modal theming token conversion (ST-06, BLG-FE-156, v8.7) — WatchlistModal/ExportModal/WidgetLibrary shadcn tokens |
| `monitor-exit-queue.spec.js` | 4 | v9.13 ST-01 (BLG-FE-226, EPIC-01) — the Daily Position Monitor's exits open the real exit flow |
| `monitor-grace-aware-suggestions.spec.js` | 4 | v9.14 ST-11 (BLG-FE-231, EPIC-02) — the Daily Position Monitor's suggestions follow the grace period |
| `monthly-pnl-avg-per-trade.spec.js` | 5 | Avg P&L/Trade column, Monthly P&L report |
| `monthly-pnl-csv-export.spec.js` | 5 | Monthly CSV export (alongside tax-year export) |
| `monthly-pnl-exit-condition-breakdown.spec.js` | 8 | Monthly P&L — Realised P&L by exit condition card — ST-24 (BLG-FEAT-99, EPIC-04, v9.14) |
| `monthly-pnl-fees-not-recorded.spec.js` | 7 | NULL-fee visibility — Monthly P&L Report — ST-03 (BLG-FE-187, EPIC-02, v9.7) |
| `monthly-pnl-narrative.spec.js` | 14 | AI summary on the Monthly P&L report — ST-25 (BLG-FEAT-59, EPIC-04, v9.11) |
| `monthly-pnl-realized-unrealized.spec.js` | 5 | Unrealised P&L Card & Combined Total |
| `monthly-pnl-restatement.spec.js` | 10 | Month-end restatement surfacing — Monthly P&L + Tax Year summary — ST-04 (BLG-FE-188, EPIC-02, v9.7) |
| `morning-briefing.spec.js` | 11 | Trader's Morning Briefing dashboard |
| `nav-notification-digest-consolidation.spec.js` | 7 | Nav duplication removal / digest-notification unification |
| `net-r-trade-history.spec.js` | 5 | Net-of-costs performance tracking |
| `notification-badge-contrast.spec.js` | 2 | Nav alert-badge contrast fix |
| `notification-delivery-truth.spec.js` | 4 | Notification delivery truth (ST-03, BLG-FE-318, EPIC-01, v9.18) |
| `notification-inputs-light-theme.spec.js` | 3 | Notification Preferences inputs — typed text visible in the light theme — ST-23 (BLG-FE-200, EPIC-03, v9.12) — agent-mediated Director of Quality review must-fix 1 |
| `notifications.spec.js` | 12 | Notifications UI |
| `number-format-helper.spec.js` | 7 | Shared number/currency formatting helper — unit tests (ST-06, EPIC-01, v9.6, BLG-FE-182) |
| `number-format-tables.spec.js` | 6 | Identical number/currency conventions across Positions, Trade History and Trade Plans — ST-06, EPIC-01, v9.6, BLG-FE-182 |
| `onward-links.spec.js` | 13 | Onward Links on Dead-End Pages — ST-03 (EPIC-01, v9.16, BLG-FE-252) |
| `page-header-dark-gradient-contrast.spec.js` | 2 | PageHeader dark-mode gradient contrast fix |
| `page-header-no-motion.spec.js` | 3 | Page header starts visible — ST-15 (EPIC-02, v9.19, BLG-FE-317) |
| `page-labels-single-source.spec.js` | 4 | v9.15 ST-11 (BLG-FE-248, EPIC-02) — one name per page across sidebar, heading and palette |
| `paper-account.spec.js` | 5 | Paper trading account |
| `parent-links.spec.js` | 3 | Parent Links on Detail Pages — ST-02 (EPIC-01, v9.16, BLG-FE-251) |
| `performance.spec.js` | 14 | Performance page — ST-06 (EPIC-02, v9.17, BLG-FE-259) |
| `phone-dashboard-deep-link.spec.js` | 3 | A Telegram link opens the Dashboard on a phone (project "phone-320") — ST-20 (EPIC-02, v9.19, BLG-QA-272) |
| `phone-reflow.spec.js` | 1 | Every route reflows at 320 × 640 (project "phone-320") — ST-20 (EPIC-02, v9.19, BLG-QA-272) |
| `plain-language-copy.spec.js` | 6 | Plain-language copy fixes — ST-05 (EPIC-01, v9.19, BLG-FE-310) |
| `plan-this.spec.js` | 14 | "Plan this" from Signals and Screener — ST-07 (BLG-FE-255, EPIC-02, v9.16) |
| `plan-vs-reality.spec.js` | 16 | Plan vs reality comparison |
| `position-review-cadence-nudge.spec.js` | 10 | Position review cadence nudge |
| `position-sizing-concentration.spec.js` | 3 | Concentration-aware position sizing display (ST-04, BLG-BE-104, v8.9) — correlation/sector-concentration-aware sizing |
| `position-sizing-widget-behaviours.spec.js` | 8 | Position Sizing Calculator — §4.1.7 UI behaviours — ST-19 (BLG-QA-206, EPIC-03, v9.12) |
| `position-stop-currency-basis.spec.js` | 4 | Trailing stop currency basis, card & table view (ST-02, BLG-BE-103, v8.9) — US-market position currency fix |
| `positions-decision-cards.spec.js` | 7 | Decision cards for Positions on narrow screens — ST-02 (BLG-FE-261, EPIC-01, v9.17) |
| `positions-decision-first.spec.js` | 12 | Decision-first Positions table — ST-01 (BLG-FE-260, EPIC-01, v9.17) |
| `positions-exit-modal.spec.js` | 6 | Positions-page Exit Modal Submit — ST-29 (BLG-QA-237, EPIC-05, v9.14) |
| `positions-grace-view.spec.js` | 12 | Single grace view — ST-04 (BLG-FE-257, EPIC-01, v9.17) |
| `positions-outside-ranking.spec.js` | 7 | Positions month-end ranking: "Outside ranking" marker, header date and expanded-row line — ST-01 (EPIC-01, v9.21, BLG-FEAT-105) |
| `positions-pnl-columns.spec.js` | 4 | Positions P&L column display |
| `positions-split-detected.spec.js` | 9 | Split detected on an open position — ST-27 (BLG-BE-223, EPIC-05, v9.18) |
| `positions-warning-strip.spec.js` | 13 | Positions warning strip — ST-03 (BLG-FE-262, EPIC-01, v9.17) |
| `pre-entry-panel-badge.spec.js` | 3 | Pre-entry panel badge |
| `pre-trade-research.spec.js` | 16 | Pre-trade research view |
| `price-alert-trade-plan-linkage.spec.js` | 2 | Price-alert-to-trade-plan linkage round trip (ST-09, BLG-BE-84, v8.8) |
| `primary-button-solid.spec.js` | 4 | One solid primary button — ST-09 (EPIC-01, v9.19, BLG-FE-321) |
| `print-export-pdf.spec.js` | 6 | Print/PDF export — WeeklyDigest, TradePlan (`BLG-FE-119`) |
| `r-multiple-reflection.spec.js` | 5 | R-multiple display fix, Reflection page |
| `red-flag-journal-filter-persistence.spec.js` | 2 | Red Flag Journal filter-state persistence |
| `red-flag-journal-recorded-types.spec.js` | 4 | v9.13 ST-04 (BLG-BE-182, EPIC-01) — checklist_skipped events and recorded event types |
| `red-flag-journal.spec.js` | 6 | Red flag journal |
| `reflection-reminder.spec.js` | 6 | Reflection Reminder — Notification feed, re-entry to Trade History, and preference — ST-04, EPIC-01, v9.6, BLG-FEAT-98 |
| `replay-mode.spec.js` | 13 | PO-05 Lightweight Replay Mode — ST-01c (EPIC-01, v9.7, BLG-FEAT-74) |
| `reports-performance-tab.spec.js` | 13 | Reports performance tab |
| `reports-realised-pnl-zero-colour-convention.spec.js` | 5 | Realised P&L exact-zero colour convention (ST-08, BLG-FE-144, v8.5) — Tax Year Trades Table |
| `reports-reconciliation.spec.js` | 5 | P&L / tax record reconciliation report |
| `reports-si02-gate-status.spec.js` | 11 | SI-02 gate visibility indicator, Reports page |
| `reports-theme-fix-si02-unrealised-pnl.spec.js` | 4 | SI-02 gate status section + unrealised P&L card light/dark theme fix (ST-04/ST-05, BLG-FE-151/152, v8.7) |
| `reports-unrealised-live-basis.spec.js` | 4 | Reports Unrealised P&L — live basis and stale-price line — ST-30, BLG-SPEC-203, EPIC-05, v9.18 |
| `request-auth-headers.spec.js` | 2 | API requests carry no Authorization header — ST-12 (EPIC-02, v9.20, BLG-FE-230) |
| `research-create-plan-market.spec.js` | 4 | Research View → Trade Plan carries the market (ST-13, BLG-FE-281, EPIC-05, v9.17) |
| `research-trade-plan-status-badge.spec.js` | 2 | Research page Trade Plan Status Badge (ST-14, BLG-FE-162, v8.8) — Trade Plan Panel |
| `research-typography.spec.js` | 5 | Research view typography |
| `research-view-signal-type.spec.js` | 5 | Research view signal type |
| `risk-dashboard.spec.js` | 22 | Risk dashboard |
| `risk-price-integrity.spec.js` | 8 | Risk Dashboard and Dashboard price integrity |
| `route-loading.spec.js` | 9 | Routes load as separate chunks, with one loading state, chunk-failure line and toast system — ST-13 (EPIC-02, v9.19, BLG-FE-315) |
| `rules-filter.spec.js` | 10 | Trade History rules filter — ST-13 (EPIC-02, v9.18, BLG-FE-320) |
| `saved-filters-calendar-view.spec.js` | 10 | Saved filter views and calendar view (`BLG-FE-118`) |
| `screener-quality.spec.js` | 5 | Screener data quality telemetry |
| `screener-uk-suffix.spec.js` | 4 | Screener UK suffix handling |
| `screener-watchlist-csv-export.spec.js` | 9 | CSV export for Screener results and Watchlist (ST-03, EPIC-01, v9.6, BLG-FEAT-97) |
| `screener.spec.js` | 24 | Screener full suite |
| `secondary-text-contrast.spec.js` | 4 | Dark-theme secondary-text contrast fix |
| `section-index.spec.js` | 11 | In-page section index — ST-07 (EPIC-02, v9.17, BLG-FE-263) |
| `sector-heatmap.spec.js` | 4 | Sector heat-map |
| `sector-regime-exposure-trend.spec.js` | 4 | Historical sector/regime exposure trend, Risk Dashboard |
| `settings-heading-order-and-aria-labelledby-regression.spec.js` | 4 | Settings heading-order and TradePlan/Settings aria-labelledby pinned regression tests (ST-08, BLG-QA-164, v9.4) |
| `settings-last-change.spec.js` | 5 | v9.12 ST-26 (BLG-SEC-41, EPIC-04): the Settings save bar shows the last logged change |
| `settings-strategy-parameters-fixed.spec.js` | 6 | v9.10 ST-01 (BLG-BE-138, EPIC-01): Settings shows the fixed §11 strategy parameters |
| `settings-typing-keeps-focus.spec.js` | 4 | Settings keeps focus while typing (hotfix, BLG-FE-371) |
| `setup-quality-score.spec.js` | 9 | Setup Quality Score display (Research/TradePlan) |
| `setup-thesis-digest.spec.js` | 4 | SetupThesisDigestPanel (ST-02, BLG-FEAT-56, v8.6) |
| `shadcn-token-remaining-families.spec.js` | 4 | Remaining shadcn token call-site families (ST-08/ST-17, BLG-FE-157/160, v8.7/v8.8) — coverage left untested by v8.6/ST-04 |
| `si01-si03-integration.spec.js` | 10 | SI-01/SI-03 integration |
| `si04-version-comparison.spec.js` | 5 | SI-04 strategy-version performance comparison |
| `sidebar-chrome.spec.js` | 5 | v9.15 ST-14 (BLG-FE-266, EPIC-02) — three chrome defects: version label, What's New heading, sidebar height |
| `sidebar-nav-groups.spec.js` | 14 | Sidebar navigation groups |
| `signal-card.spec.js` | 14 | SignalCard: watchlist add, cash balance, allocation-insufficient badge (consolidated v9.3, BLG-QA-82; was 3 files: signals-add-to-watchlist v5.3, signals-allocation-insufficient v5.0, signals-cash-balance v5.0). Runtime evidence: §"SignalCard Consolidation Runtime Evidence" below (v9.5, BLG-QA-169). |
| `slippage-tracking.spec.js` | 8 | Slippage tracking |
| `smoke-critical-paths.spec.js` | 3 | Smoke — critical paths |
| `split-to-confirm-notice.spec.js` | 7 | Split to confirm — notification row, preference and the Positions ?split= deep link — ST-32, EPIC-05, v9.19, BLG-BE-231 |
| `st01-v98-formatting-migration.spec.js` | 2 | Formatting-helper migration — ST-01 (BLG-FE-184, EPIC-01, v9.8) |
| `stale-price-marker.spec.js` | 6 | Stale price marker on Positions, and its accessible explanation — ST-07 / ST-08 (EPIC-01, v9.14, BLG-BE-168 / BLG-FE-214) |
| `staleness-indicator.spec.js` | 5 | Data staleness indicator |
| `standing-alert.spec.js` | 6 | Shared "standing alert" component |
| `start-trade-after-save.spec.js` | 4 | "Start Trade from Plan" right after a new plan is saved (ST-22, BLG-FE-284, EPIC-02, v9.22) |
| `state-changing-actions.spec.js` | 14 | State-changing actions with no other Playwright coverage — ST-31 (BLG-QA-230, EPIC-05, v9.20) |
| `stop-cell-provenance.spec.js` | 12 | Stop Provenance Line and Per-Row Stop Details — ST-06 (BLG-FE-193, EPIC-02, v9.10) |
| `strategy-benchmark.spec.js` | 20 | Strategy Benchmark page |
| `system-status.spec.js` | 36 | System status page |
| `tabular-numerals.spec.js` | 5 | Tabular (fixed-width) numerals — ST-10 (EPIC-01, v9.19, BLG-FE-322) |
| `tax-year-csv-export.spec.js` | 6 | Tax-year CSV export (Download CSV button order) |
| `tax-year-restated-notice-year-scoped-link.spec.js` | 3 | Tax Year restated-months notice links to a Monthly view that shows those months — ST-03 (EPIC-01, v9.8, BLG-FE-190) |
| `theme-persistence.spec.js` | 4 | Theme-toggle persistence across sessions (ST-11, BLG-FE-93, v8.5) — audit-only story verifying already-correct behaviour |
| `ticker-universe.spec.js` | 34 | Ticker universe management |
| `trade-debrief.spec.js` | 17 | Automated AI post-trade debrief (ST-06, BLG-FEAT-90, v8.9) — §13 conditional review |
| `trade-entry-atr-preview.spec.js` | 10 | Trade Entry — ATR preview before save — ST-17 (BLG-BE-146, EPIC-03, v9.12) |
| `trade-entry-atr-unit-validation.spec.js` | 4 | Trade Entry — ATR unit label and implausible typed ATR — ST-18 (BLG-FE-203, EPIC-03, v9.12) |
| `trade-entry-fx-rate.spec.js` | 7 | Trade Entry — FX rate pre-filled from the live rate — ST-02 (BLG-FE-245, EPIC-01, v9.15) |
| `trade-entry-pre-entry-checks.spec.js` | 19 | Trade Entry — Pre-Entry Checks on every route — ST-01 (BLG-FE-244, EPIC-01, v9.15) |
| `trade-entry-system-stop.spec.js` | 6 | Trade Entry — System Initial Stop — ST-07 (BLG-FE-197, EPIC-02, v9.10) |
| `trade-history-ai-journal-summary.spec.js` | 5 | AI journal summary error states |
| `trade-history-row-toggle-keyboard.spec.js` | 3 | Trade History rows expand from the keyboard — ST-02 (EPIC-01, v9.20, BLG-FE-351) |
| `trade-history-win-rate.spec.js` | 4 | Trade History summary win rate — break-even trades — ST-15 (EPIC-03, v9.15) — BLG-FE-239 |
| `trade-null-pnl.spec.js` | 4 | Trade History: a trade with no stored P&L |
| `trade-plan-ack-reset.spec.js` | 14 | Trade Plan — the pre-entry acknowledgement resets when the check result changes — ST-12 (BLG-FE-278, EPIC-05, v9.17) |
| `trade-plan-clone.spec.js` | 9 | Clone as New Plan — Trade Plans list + form (ST-01, EPIC-01, v9.6, BLG-FEAT-96) |
| `trade-plan-completion-rate.spec.js` | 9 | TradePlanCompletionRateSection (ST-01, BLG-FEAT-32, v8.6) |
| `trade-plan-invalidation-link-toast-ai-badge.spec.js` | 6 | Invalidation condition field, link-confirmation toast, AI-draft badge (ST-01/ST-02/ST-03, BLG-FEAT-84/BLG-FE-158/BLG-BE-95, v8.7) |
| `trade-plan-lifecycle.spec.js` | 1 | Trade plan lifecycle, end to end (ST-26, BLG-QA-23, EPIC-06, v9.16) |
| `trade-plan-linkage-advisory.spec.js` | 3 | Trade Plan Linkage Advisory (ST-28, BLG-FEAT-95, v9.4) — per position_form.md §Trade Plan Linkage Advisory |
| `trade-plan-signal-context.spec.js` | 4 | Trade plan signal context |
| `trade-plan-stale-marker.spec.js` | 5 | Stale marker for unactioned trade plans — Trade Plans list (ST-02, EPIC-01, v9.6, BLG-FE-180) |
| `trade-plan-stop-prefill.spec.js` | 10 | Trade Plan — Stop pre-fill from the signal and the stored-stop line — ST-14 (BLG-FE-282, EPIC-05, v9.17) |
| `trade-plan-suggested-size.spec.js` | 7 | Trade Plan — suggested size before shares — ST-08 (BLG-FE-256, EPIC-02, v9.16) |
| `trade-plan-tag-filter.spec.js` | 5 | Trade plan tagging & tag-based performance filtering |
| `trade-plan.spec.js` | 56 | Trade plan full suite |
| `trailing-stop-explainer-tooltip.spec.js` | 5 | "Why is my stop moving" explainer tooltip |
| `us-fx-split.spec.js` | 7 | US trades: price and currency effect — ST-18 (EPIC-02, v9.19, BLG-FEAT-102) |
| `v7.2-dashboard-tradeplan-ux-hardening.spec.js` | 15 | Dashboard/trade-plan UX hardening |
| `visual-regression-baselines.spec.js` | 6 | First pixel-level toHaveScreenshot() baselines in this app (ST-18, BLG-QA-81, v9.0) |
| `visual-snapshots.spec.js` | 14 | Visual snapshot regression |
| `watchlist-staleness-review.spec.js` | 5 | Watchlist staleness tracking & Keep/Remove action |
| `watchlist.spec.js` | 6 | Watchlist.js baseline coverage |
| `wcag22-journeys.spec.js` | 8 | WCAG 2.2 AA journey checks (v9.19 ST-12, BLG-QA-270) |
| `weekly-digest.spec.js` | 15 | Weekly digest |
| `what-if-sizing-preview.spec.js` | 9 | What-If sizing preview (ST-05, BLG-FEAT-91, v8.9) — pre-commit what-if sizing/risk simulator on trade-plan form |
| `whats-new-panel.spec.js` | 6 | In-app "what's new" panel |

**Total: 206 spec files, 1732 test scenarios** (`test(` calls; one inside a loop counts once).

---

## 3. Feature-to-Coverage Matrix (v3.7–v4.2)

### v3.7 — Signals Workflow

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| Add signal to watchlist (IT-02 partial) | ✅ Covered | `signal-card.spec.js` (consolidated v9.3) | 3 | None |
| Signals cash balance display | ✅ Covered | `signal-card.spec.js` (consolidated v9.3) | 4 | None |
| Screener (signals integration) | ✅ Covered | `screener.spec.js` | 20 | None |

### v3.8 — (No new Playwright coverage added — primarily backend/governance cycle)

| Feature/Story | Playwright Coverage | Notes |
|---------------|--------------------|----|
| No frontend-visible changes delivered in v3.8 | N/A | Governance-only cycle |

### v3.9 — Screener P1 Fixes + SI-03 Red Flag Journal

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| Screener P1 fixes (BLG-FE-20) | ✅ Covered | `screener.spec.js`, `screener-uk-suffix.spec.js` | 24 | None |
| Red Flag Journal page (SI-03 read) | ✅ Covered | `red-flag-journal.spec.js` | 3 | None |
| Staleness indicator | ✅ Covered | `staleness-indicator.spec.js` | 5 | None |

### v4.0 — Arc 5 Analytics + SI Pipeline

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| Arc5ComplianceSection (SI-03 metrics) | ✅ Covered | `arc5-compliance-section.spec.js` | 4 | None |
| SI-01→SI-03 integration path | ✅ Covered | `si01-si03-integration.spec.js` | 8 | None |
| Ticker universe management | ⚠️ File exists, count uncertain | `ticker-universe.spec.js` | — | AC: live Yahoo Finance validation |
| Pre-trade research (IT-01/02) | ✅ Covered | `pre-trade-research.spec.js` | 16 | None (mocked) |
| Risk dashboard (PO-01 Arc 4) | ✅ Covered | `risk-dashboard.spec.js` | 17 | None |
| Paper trading account display | ✅ Covered | `paper-account.spec.js` | 5 | None |

### v4.1 — AI Thesis Generation + Governance

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| AI thesis generation ("Improve with AI" button) | ✅ Covered | `trade-plan.spec.js` | (within 23) | AC-01/02/03 staging-only (BLG-QA-29, deferred ST-06) |
| Ticker validation (Yahoo Finance rejection path) | ⚠️ File exists | `ticker-universe.spec.js` | — | AC-01/02 staging-only (BLG-QA-30, deferred ST-07) |
| Claude daily cost alert | ❌ No Playwright coverage | N/A | 0 | AC-01/02 staging-only (BLG-QA-35, deferred ST-08) |

### v4.2 — Claude Audit Log + Trade Plan Fixes

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| Reports performance tab | ✅ Covered | `reports-performance-tab.spec.js` | 13 | None |
| Pre-entry validation fixes (entry_price) | ✅ Covered | `trade-plan.spec.js` (SC-TP-21) | (within 23) | None |
| Trade plan plan-vs-reality | ✅ Covered | `plan-vs-reality.spec.js` | 12 | None |
| Claude AI copy audit (provider-agnostic text) | ✅ Covered | `trade-plan.spec.js` (SC-TP-22) | (within 23) | None |

### v4.3 — Trade Plan Enhancements + Performance Reports

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| Monthly P&L compliance section (v4.3 ST-18 — strategy_compliance) | ✅ Covered | `reports-performance-tab.spec.js` | (within 13 — SC-REP-01–04) | None |
| Risk prompt framework (v3.4 carry) | ✅ Covered | `epic01-v34-lifecycle.spec.js`, `epic02-v34-risk-prompts.spec.js` | 20 | None |

### v4.4–v4.6 — (No new Playwright coverage added)

| Feature/Story | Playwright Coverage | Notes |
|---------------|--------------------|----|
| Governance-only cycles (v4.4) | N/A | No frontend-visible changes |
| IT-04/IT-05 risk prompt framework patches (v4.4) | N/A | Backend/governance only |
| Arc 5 SI-02 data layer (v4.5–v4.6) | N/A | Backend only; no new UI components |
| SI-02 drift panel §20 (v4.6 conditional — deferred) | N/A | EPIC-02 deferred — gate NOT MET |

### v4.7 — Compliance Summary Field Rename (ST-03)

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Staging-only ACs |
|---------------|--------------------|-----------|-----------|--------------------|
| `compliance_summary` field (renamed from `strategy_compliance`; GET /reports/monthly-pnl v0.6) | ✅ Covered | `reports-performance-tab.spec.js` | SC-REP-05 | None |

**Note on SC-REP-05:** The compliance_summary field is covered by SC-REP-05 in `reports-performance-tab.spec.js`. This scenario validates the response shape from `GET /reports/monthly-pnl` including the renamed `compliance_summary` field. Scenario added as part of v4.7 ST-03 contract verification.

**Regression checkpoint:** Any change to the `compliance_summary` field shape, key names, or nesting must be validated against SC-REP-05 before merge.

---

## 3A. Shared Mock Fixture Pattern (ST-05, EPIC-05, v7.6, BLG-QA-114)

**Preferred pattern for new Playwright tests:** `tests/e2e/fixtures/api-mocks.js` — a shared, OpenAPI-derived mock payload factory library. Before hand-rolling an inline mock JSON literal in a new spec file, check whether the endpoint is already covered here.

Rationale: prior to this item, every spec file inlined its own ad hoc mock objects per endpoint (e.g. `custom-price-alerts.spec.js`, `bulk-actions-toolbar.spec.js`, `saved-filters-calendar-view.spec.js` each independently defined `PriceAlert`/`SavedFilter`/bulk-result shapes). A contract change in `openapi.yaml` then required hunting down every spec's inline copy rather than updating one factory. Per `shared_standards.md §18`'s mock-payload advisory (mocks must match the canonical response shape; nested objects must not be flattened), fixture shapes here are derived directly from `docs/reference/openapi.yaml` component schemas (`SavedFilter`, `PriceAlert`, `BulkActionResult`).

**Current coverage:** the endpoints touched by `BLG-SPEC-95`'s v7.4 UI-heavy release readiness bundle — `GET/POST /saved-filters`, `DELETE /saved-filters/{id}`, `GET/POST /price-alerts`, `DELETE /price-alerts/{id}`, `POST /watchlist/bulk-tag`, `DELETE /watchlist/bulk`, `POST /trade-plans/bulk-tag`, `PUT /trade-plans/bulk-archive`, `DELETE /trade-plans/bulk`. Command palette (`BLG-FE-115`) has no fixtures here — v1 introduces no backend endpoint (client-side only, confirmed by that feature's own readiness pass).

**Working example:** `custom-price-alerts.spec.js` was refactored to consume `priceAlertsListOk()`/`priceAlert()` from the shared library in place of its previous inline `EMPTY_PRICE_ALERTS`/`POPULATED_PRICE_ALERTS` literals (byte-identical output verified; all 11 scenarios still pass). Other pre-existing specs (`bulk-actions-toolbar.spec.js`, `saved-filters-calendar-view.spec.js`) were not migrated in this item — migrating a passing spec is optional cleanup, not required; the library is additive and new specs should use it going forward.

**Extending the library:** when a new endpoint needs mocking in a future spec, add a factory function here following the same pattern (defaults matching the OpenAPI example/schema, `...overrides` for scenario-specific fields) rather than inlining another ad hoc object.

---

## 4. Features with Zero Automated Coverage

| Feature | Release | Reason | Recommendation |
|---------|---------|--------|---------------|
| Claude API daily cost alert (POST /ai/check-daily-cost threshold notification) | v4.1 | Telegram integration — cannot mock in Playwright | Manual staging run only (deferred ST-08) |
| Claude audit log page/display | v4.2 | No UI component delivering this to user — API endpoint only | N/A — no frontend rendering |
| Claude AI audit log endpoint (`GET /ai/claude-audit-log`) | v4.2 | Backend API only — data consumed internally | Backend unit test sufficient |

---

## 5. Staging-Only ACs Summary

| AC | Feature | Story | Deferred to |
|----|---------|-------|------------|
| Thesis generation on live staging | v4.1 AI thesis | ST-06 (v4.3 EPIC-02) | Staging run when ST-13 clears |
| Yahoo Finance ticker rejection on staging | v4.0 ticker validation | ST-07 (v4.3 EPIC-02) | Staging run when ST-13 clears |
| Telegram alert fires on daily cost threshold | v4.1 cost alert | ST-08 (v4.3 EPIC-02) | Staging run when ST-13 clears |
| claude-audit-log p50 latency on staging | v4.2 audit log | ST-14 (v4.3 EPIC-03) | Staging run — DEL-20260529-05 |

---

## 6. Review Sign-Off

```
Director of Quality (agent-mediated, QA & Testing Owner role — §5.3)
Date: 2026-09-16

ST-18 (BLG-QA-167, EPIC-03, v9.5): §2 Spec File Index fully re-derived against
tests/e2e/ directly (ls tests/e2e/*.spec.js, 104 files — the stale table
claimed 39). Scenario counts re-counted per file (test(/test.only(/test.skip(
occurrences, same convention as regression_test_suite_baseline.md) — total
874 scenarios. Descriptions sourced from regression_test_suite_baseline.md's
own Part 2 where already present (most files), this document's own
pre-existing descriptions where regression_test_suite_baseline.md lacked an
entry, and freshly derived from each file's own header comment for the 20
files present in neither source (accessibility-axe-scan, analytics-mobile-
responsive, backtest-rule-change, and 17 others — see §2 for the full list).
Running total corrected from 39 to 104. Version bumped 1.4->1.5.

Signed: Sprint Execution Engine (agent-mediated, QA & Testing Owner role — §5.3) — 2026-09-16
```

---

```
Director of Quality
Date: 2026-06-09

v5.3 update (ST-20, BLG-QA-54): Coverage matrix updated with v5.2+v5.3 feature coverage.
41 spec files total. New SI-05 digest delivery spec (4 scenarios, ST-19).
Tax year P&L boundary validation via Python unittest (6 scenarios, ST-18).
System-status fallback count updated '62'→'65' (ST-07 watchlist endpoints).
EPIC-01 new contract docs (ST-04–07) have no frontend UI — coverage N/A.
EPIC-03 governance docs have no frontend rendering — coverage N/A.
2 coverage gaps identified (API contract docs, governance docs) — both intentional.

Prior sign-off (2026-05-29): 39 spec files, v3.7–v4.2 features, 3 zero-coverage features.

Signed: Sprint Execution Engine (autonomous class) — 2026-06-09
```

---

### v5.2 Coverage

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Notes |
|---------------|--------------------|-----------|-----------|----|
| SI-05 Weekly Digest delivery (v5.2) | ✅ N/A | — | — | Backend-only endpoint; no frontend page; coverage added in v5.3 (ST-19) |
| system-status.spec.js SC-SS-01b fallback count update (v5.2 ST-01) | ✅ Covered | `system-status.spec.js` | SC-SS-01b | Updated '59'→'62' for new endpoints |

### v5.3 Coverage (new this sprint)

| Feature/Story | Playwright Coverage | Spec File | Scenarios | Notes |
|---------------|--------------------|-----------|-----------|----|
| ST-08 API key auth (POST /digest/si05/send) | ✅ Covered via unit test | `tests/test_api_contracts.py::TestDigestEndpoints` | 2 scenarios (401, 200) | FastAPI TestClient; not Playwright |
| SI-05 digest delivery E2E (ST-19) | ✅ Covered | `si05-digest-delivery.spec.js` | SC-SI05-01, SC-SI05-02, SC-SI05-03 + contract shape | ≥3 scenarios; Telegram mocked |
| Tax year P&L boundary (ST-18) | ✅ Covered via unit test | `tests/test_tax_year_pnl_boundary.py` | 6 scenarios | Python pytest; not Playwright |
| system-status.spec.js SC-SS-01b (ST-07 watchlist +3) | ✅ Covered | `system-status.spec.js` | SC-SS-01b | Updated '62'→'65' |

**New spec files this sprint:** `si05-digest-delivery.spec.js` (3 describe blocks, 4 scenarios)

**Total spec files post-v5.3:** 41

### Coverage Gaps — v5.3

| Feature | Reason | Recommendation |
|---------|--------|---------------|
| API contract doc pages (ST-04–07) | No frontend UI for contract docs | N/A — documentation only |
| Governance document pages (EPIC-03 stories) | No frontend rendering | N/A — backend governance only |

---

## 7. Document History

| Version | Date | Author | Change |
|---------|------|--------|--------|
| 1.6 | 2026-12-30 | Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3) | ST-84 (EPIC-07, v9.22, BLG-QA-259): §2 lists all 206 spec files (102 were missing). The table is now written by `scripts/playwright_spec_index.py --write`, and `tests/test_playwright_spec_index.py` fails in CI when a file has no row or a row has no file. Existing descriptions kept; §3 onward unchanged. |
| 1.5 | 2026-09-16 | Sprint Execution Engine (agent-mediated, QA & Testing Owner role — §5.3) | ST-18 (EPIC-03, v9.5, BLG-QA-167): §2 Spec File Index fully re-derived against `tests/e2e/` directly — corrected from the stale 39-file claim to the actual 104 files, 874 total scenarios. See §6 sign-off for sourcing methodology. |
| 1.3 | 2026-07-20 | Sprint Execution Engine | ST-05 (EPIC-05, v7.6, BLG-QA-114): Added §3A documenting `tests/e2e/fixtures/api-mocks.js`, the new shared OpenAPI-derived mock fixture library, as the preferred pattern for new Playwright tests. Covers the 9 endpoints touched by `BLG-SPEC-95`'s v7.4 UI-heavy release readiness bundle. `custom-price-alerts.spec.js` refactored as the working example (byte-identical mock output verified, all 11 scenarios still passing). |
| 1.2 | 2026-06-09 | Sprint Execution Engine | v5.3 ST-20 (BLG-QA-54): v5.2+v5.3 coverage sections added. SI-05 digest delivery spec (ST-19, 4 scenarios) + tax year P&L unit tests (ST-18, 6 scenarios) + system-status SC-SS-01b updated ('62'→'65'). Total: 41 spec files. Coverage gaps identified. Director of Quality sign-off. |
| 1.1 | 2026-06-01 | Sprint Execution Engine | v4.8 ST-06 (BLG-QA-39): Added v4.3–v4.7 feature coverage sections. Added compliance_summary field (v4.7 ST-03, SC-REP-05 reference). Confirmed GET /reports/monthly-pnl v0.6 contract present in reports_endpoints.md. No contract gaps found. |
| 1.0 | 2026-05-29 | Sprint Execution Engine | Initial coverage matrix (ST-12, v4.3 EPIC-02, BLG-QA-32). 39 spec files, v3.7–v4.2 features. |
