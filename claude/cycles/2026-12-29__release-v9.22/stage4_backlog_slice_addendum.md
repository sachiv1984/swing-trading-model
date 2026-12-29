**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** 2026-12-29__release-v9.22

# Post-Gate-Correction Addendum — 2026-12-29__release-v9.22

The corrections below add to the sealed `stage4_backlog_slice.md`; they do not replace or edit it. Sprint Planning and Sprint Execution read both files together. No entry adds or removes an item or changes a priority. Short names such as `plan-path` are records under `docs/design/2026-12-29__release-v9.22/`.

## ST-01 — Heat calculator inputs and callers
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** Research View sends the same request without `market` (`Research.js:137–147`), so the story fixes that caller too. Add the Market select and the plain-word reasons in `heat-calculator` §1. Remove the endpoint's entries at `mock-schema-known-mismatches.json:100–102`.
**Date:** 2026-12-29

## ST-02 — The CSV headings move down one row
**Found at:** Design Gate STEP 2.2
**Correction:** The statement is a sixth metadata row, so the headings move from row 7 to row 8. Say so in `reports_endpoints.md` in the same commit. One backend constant serves the PDF and CSV, and a test checks that the page's text is the same.
**Date:** 2026-12-29

## ST-06, ST-07, ST-08, ST-09, ST-10, ST-11, ST-14 and ST-19 — Build the display changes in-story
**Found at:** Design Gate Product Owner decision
**Correction:** The user decided on 2026-12-29 to build these small changes in v9.22. This replaces each story's "file a frontend item" criterion: no follow-up item is filed for them. Extra work is about 1.4 days. Sprint Planning re-estimates these eight and confirms the total still fits 56 days.
**Date:** 2026-12-29

## ST-06 — The premise is out of date; new API field
**Found at:** Design Gate STEP 2.2 (writers)
**Correction:** FX movement since entry does not cause the difference: `GET /positions` divides the native price and stop by the same live rate. Only penny rounding differs. The story returns `stop_distance_pct` from `GET /positions` with one helper shared with `portfolio_service.py:167–174`, and adds it to `position_endpoints.md` and `openapi.yaml`. AC 2 (a US position whose rate has moved shows the same % on both pages) stands. The breach test does not change.
**Date:** 2026-12-29

## ST-07 — Tests and cell wording
**Found at:** Design Gate STEP 2.2
**Correction:** Update SC-POSDF-01 and SC-POSDC-01. The Action needed cell gains two texts for an in-grace position at or below its stop (`positions.md` §Urgency Order).
**Date:** 2026-12-29

## ST-08 and ST-09 — Grace sentence, row ID and list
**Found at:** Design Gate STEP 2.2 (worked examples)
**Correction:** The grace view's sentence is one day higher than the Risk Dashboard's for the same position. It moves to n − 1. These tests assert the old text or ticker row IDs: `epic01-v34-lifecycle.spec.js:180–232`, `lifecycle-badge-grace-calendar-days.spec.js:123`, `positions-warning-strip.spec.js:163` and `positions-grace-view.spec.js:100–104`.
**Date:** 2026-12-29

## ST-10 and ST-11 — Two queries share one key
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** `["drawdown-status"]` is fetched in two places (`Positions.js:443`, `:1140`). Both must treat a non-2xx answer as a failure, and `drawdownActive` stays false on failure. SC-STALE-04 and SC-POSWS-06 change.
**Date:** 2026-12-29

## ST-12 — Copy change only
**Found at:** Design Gate STEP 1
**Correction:** The spec rules, TL-09 and the deviation were settled at this gate (`dashboard.md` v4.23). What remains is the empty-state text in `RecentActivityCard.js:46` and its test.
**Date:** 2026-12-29

## ST-13 — Already shipped; add the test
**Found at:** Design Gate STEP 1
**Correction:** Card 3 has used `isInGrace` since v9.18 (`GracePeriodCard.js`). What remains is the Playwright case.
**Date:** 2026-12-29

## ST-15 — Which groups fail
**Found at:** Design Gate STEP 1
**Correction:** A non-array `GET /positions` answer counts as a failed source for all five groups that read it (`dashboard.md` §1B States). `GET /signals` and `GET /market/status` get the same check.
**Date:** 2026-12-29

## ST-16 — Fixed 2R
**Found at:** Design Gate Product Owner decision
**Correction:** Decided by the user on 2026-12-29. Name the constant at `position_lifecycle_service.py:216`, give the reason beside it, and update `position_lifecycle_states_registry.md`. No `strategy_rules.md` change, so named-file rule case (c) is not needed.
**Date:** 2026-12-29

## ST-18 — What "re-disables Submit" means
**Found at:** Design Gate STEP 2.2 (dependent states)
**Correction:** Create Position has stayed enabled since `position_form.md` v1.17 and shows a message when pressed. AC 1 is met when the save is blocked with that message again. On Trade Plan the acknowledgement is advisory and never blocks a save, so there AC 1 covers the cleared tick only.
**Date:** 2026-12-29

## ST-21 — Correct the contract's status values
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** `pre_trade_research_endpoints.md` line 92 and its example give `active`, `pending` and `closed`. The API returns the stored signal status (`new`, `watchlisted` and so on). Correct both in the story.
**Date:** 2026-12-29

## ST-22 — Document the planned fields
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** `trade_plan_endpoints.md` does not list `planned_entry_price`, `planned_stop_price` or `planned_quantity`, although the API returns them and the edit page uses them. Add them, and to `openapi.yaml` if absent. The button carries saved values, not unsaved edits.
**Date:** 2026-12-29

## ST-23 — The wording half has shipped
**Found at:** Design Gate STEP 1
**Correction:** The suggested-size line dropped "§4.1" at v9.19. Only the button placement remains.
**Date:** 2026-12-29

## ST-27 — Already shipped; add the test
**Found at:** Design Gate STEP 1
**Correction:** The colours shipped at v9.17. What remains is the test, as the slice's estimate says.
**Date:** 2026-12-29

## ST-28 — New response field
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** Decided by the user on 2026-12-29: keep the stored AI summary when the figures match and it passes today's checks. Add `kept_previous` to the contract and `openapi.yaml`. The story now includes this build; Sprint Planning re-estimates it. Coordinate with ST-48 and ST-80, which edit the same service.
**Date:** 2026-12-29

## ST-29 and ST-32 — Decided at this gate
**Found at:** Design Gate Product Owner decision
**Correction:** Recorded on the backlog items and in `review-pages` §3. The later builds are `BLG-FE-380`, `BLG-FE-381` and `BLG-FE-382`. For ST-32 the spec is already corrected (v0.15). Both stories verify and close, so Sprint Planning may lower their estimates.
**Date:** 2026-12-29

## ST-30 — The page has moved, and one rule was lost
**Found at:** Design Gate STEP 2.2 (callers)
**Correction:** The link now opens Performance's Compliance section, so AC 1 reads: "With a section above Compliance resolving after it, the link leaves the Compliance section at the top of the viewport with its heading focused." Two gaps remain. The page counts a single idle moment as finished; require 150 ms. The rule that a user's own scroll cancels the jump was dropped in the v9.18 merge, and SC-SEC-07 exists only in the test file's header comment. Restore the rule and write the test.
**Date:** 2026-12-29

## ST-31 — The badge is amber "Month-End Exit"
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** The cyan "Rebalance Exit" badge was never built. The shipped badge measures 6.08:1 in light and 7.44:1 in dark, so no colour changes. What remains is the axe check in both themes.
**Date:** 2026-12-29

## ST-33 — Decision and order
**Found at:** Design Gate STEP 2
**Correction:** The label returns to `text-app-muted`. The story edits `DashboardCard.js:43` and `design_system.md` rule 5, before ST-34. Regenerate the Dashboard's visual baselines.
**Date:** 2026-12-29

## ST-34 — Condition
**Found at:** Design Gate STEP 1
**Correction:** No visible change is intended in either theme. Check with the visual baselines. If a colour changes on purpose, the story returns as Design Required.
**Date:** 2026-12-29

## ST-36 — Condition
**Found at:** Design Gate STEP 1
**Correction:** The story documents shipped behaviour. If it changes `Layout.js`, it returns as Design Required.
**Date:** 2026-12-29

## ST-40 — New response fields
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** Add `summary.skipped`, the `skipped` status and its reason to `health_endpoints.md` and `openapi.yaml`. An unknown environment is treated as production. The success rate leaves out skipped checks.
**Date:** 2026-12-29

## ST-46 — The widget needs the message
**Found at:** Design Gate STEP 1
**Correction:** The slice marks this story as not UI-facing. Without a text for `INVALID_FX_RATE`, the sizing widget shows nothing. Add "Enter an exchange rate above zero" to `AMBER_MESSAGES` (`PositionSizingWidget.js:18`), which also serves `WhatIfSizingPreview.js` and `PlanSuggestedSize.js`, with one Playwright case.
**Date:** 2026-12-29

## ST-79 — New note kind
**Found at:** Design Gate STEP 2.2 (data sources)
**Correction:** Add `stop_breach` to `ai_endpoints.md` and `openapi.yaml`. No breach note while a split is waiting to be confirmed. The AI Compliance & Governance Officer confirms the wording in-story.
**Date:** 2026-12-29

## ST-81 — What the form does with a failed section
**Found at:** Design Gate STEP 2.2
**Correction:** Withhold only the failing section after one retry, and name it in `withheld_fields` (contract and `openapi.yaml`). Each retry is a second model call, recorded in the audit log.
**Date:** 2026-12-29

## ST-35, ST-39, ST-44, ST-45, ST-48, ST-52, ST-54, ST-77, ST-78, ST-80 and ST-82 — Conditions for Not Applicable
**Found at:** Design Gate STEP 1
**Correction:** No screen design changes. ST-35 must show the same date text as today. If ST-44 or ST-82 decides on a new label, message or displayed figure, that story returns as Design Required. ST-39, ST-52 and ST-54 correct figures already shown, in the same place and format.
**Date:** 2026-12-29
