**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** 2026-12-17__release-v9.20

# Post-Gate-Correction Addendum — 2026-12-17__release-v9.20

Corrections below are additive to the sealed `stage4_backlog_slice.md` — they do not replace or edit its content. Sprint Planning and Sprint Execution must read both files together as the combined authoritative scope.

## ST-07 — The no-match state already shipped; the story verifies it
**Found at:** Design Gate STEP 1
**Correction:** `BLG-FE-229` names `TradeReflection.js:61-66`, which no longer exists. The Trade Reflections list moved into the Journal at v9.17 (ST-05, `BLG-FE-258`), and `src/components/journal/ReflectionsSection.js:57–64` already shows "No closed trades match {TICKER}." with a "Clear filter" button when there are closed trades but none matches (`journal.md` v1.1, `reflections.md` §3 note). Playwright covers it: `tests/e2e/journal.spec.js:327`. The story confirms the AC against the current code and test, records the evidence, and closes the item; no build. Sprint Planning may lower the 0.25d estimate.
**Date:** 2026-12-17

## ST-03 — Chart count and the "Show data" scope
**Found at:** Design Gate STEP 2
**Correction:** The rendered charts are 12, in 9 files (`chart-text-alternatives` §4), not the 18 files in the slice's count-check note; `src/components/ui/chart.js` renders no chart. Product Owner decision 2026-12-17: a collapsed "Show data" toggle. Head of UX & Design simplification: every chart gets the toggle, so "for charts whose data is not already on the page as text" (scope bullet 2) is met by giving it to all 12. The Monthly heatmap is an HTML grid with text in each cell and is out of scope.
**Date:** 2026-12-17

## ST-05 — Component specs updated in-story
**Found at:** Design Gate STEP 3
**Correction:** The Exit dialog and Trade Entry specs are `docs/specs/frontend/components/exit_modal.md` and `components/position_form.md`, outside the design gate's write scope (`pages/` only). The story updates both with the messages and the `ErrorSummary` behaviour in `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md` §2, §3.1, §3.3, before the build. `trade_plan.md` v1.35 is already updated. Any Trade Plan Save guard beyond the ticker gets its message row in `trade_plan.md` §Validation and Error Summary before it is built.
**Date:** 2026-12-17

## ST-09 — Condition on the Design Not Applicable classification
**Found at:** Design Gate STEP 1
**Correction:** Classified Design Not Applicable (Product Owner accepted, 2026-12-17): the sign-in screen belongs to the access provider and no app screen changes. If the chosen layer changes what the app shows when the owner's access session expires (for example an API call answered with a redirect or an HTML sign-in page instead of JSON), the story brings that state to the Head of UX & Design before building it.
**Date:** 2026-12-17

## ST-16 — Plan choice shared with the debrief; stored rows are not written
**Found at:** Design Gate STEP 2.2 (writers and callers checks)
**Correction:** (1) The panel picks a plan with status `active`, `completed` or `draft` (`plan_vs_reality_service.py:157–158`); the debrief picks `active` or `closed`, then any not `abandoned` (`debrief_service.py:641–644`). `trade_plans.status` has no `completed`. AC 4 (same R achieved on the panel and the debrief) needs the panel to use the debrief's plan choice as well as its R basis, through one shared helper (`trade-figures` §2.1–§2.2). (2) Scope bullet 3 and `BLG-BE-245` say the figures are stored in `trade_history.plan_vs_reality` when a trade closes. No code writes or reads that column (`database.py:2326` only adds it); the endpoint computes on every read (`plan_vs_reality_service.py:162`). AC 3 is met by recording that decision ("not recomputed: no writer; computed on read"). A read-only production check for non-null legacy values is optional, with the owner's go-ahead. (3) The endpoint gains `r_basis` and `r_stop`, in `trade_endpoints.md` and `openapi.yaml` in the same commit.
**Date:** 2026-12-17

## ST-17 — The tolerance applies to both stop sentences
**Found at:** Design Gate STEP 2.2 (worked examples)
**Correction:** `_build_summary_text()` names a stop in two branches: the trailing-stop sentence and the plain stop sentence (`debrief_service.py:503–511`). The tolerance the Metrics Definitions & Analytics Owner sets applies to both (`trade-figures` §3.1–§3.3).
**Date:** 2026-12-17

## ST-25 — Alert History and the warning-window constant
**Found at:** Design Gate STEP 2.2 (callers check)
**Correction:** Alert History shows the grace day from the stored evaluation values (`src/lib/alertHistoryValues.js:42`), a third surface the item does not name. It reads `holding_days + 1`, so rows written before the change also show the right day. The preference copy's "2" comes from a new `GRACE_WARNING_DAYS = 2` beside `GRACE_PERIOD_DAYS` (`notification-content` §2.3–§2.4; `notifications.md` v0.19).
**Date:** 2026-12-17

## ST-26 — The five fields and the day's change
**Found at:** Design Gate STEP 2.2 (data sources check)
**Correction:** No existing computation gives "the day's change". Product Owner decision 2026-12-17: the change in deposit-adjusted total P&L (`get_portfolio_summary().total_pnl`) since the latest `portfolio_snapshots` row dated before today, within 7 days, labelled with that date; "—" when none. The five fields of AC 1 are: open positions, unrealised P&L (GBP), change since {date}, near-stop count, grace-ending count. A stale-price count is added only when above 0. Sources, null cases and dependent states: `notification-content` §3.2–§3.6; message: `notifications.md` v0.19 §Daily Portfolio Summary Message. The context keys are documented in `alerts_endpoints.md` in-story.
**Date:** 2026-12-17
