**Owner:** Director of Quality
**Class:** Operational Record (Class 3)
**Status:** Active
**Report Date:** 2026-12-31
**Filed:** 2026-12-31
**Cycle:** 2026-12-29__release-v9.22 (post-ship closure STEP 5.1, cadence-triggered — 3rd Post-Ship Closure invocation since last run)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Cross-EPIC Deviation (DEV-*) Consolidation Review — Eleventh Run

## Objective

Eleventh periodic run of the cross-cycle `DEV-*` consolidation review. The prior run was `docs/governance/deviation_consolidation_review_2026-12-17.md` (tenth run, 38 records, commit `a900051ff`).

## Method

This run covers `2026-12-17__release-v9.20`, `2026-12-22__release-v9.21` and `2026-12-29__release-v9.22`.

- Diffed `docs/` and `claude/strategy/` from `a900051ff` to `HEAD` (149 files). Searched the added lines for `DEV-*` identifiers and "Known deviation" text, and read each record found in its spec.
- For every open record, checked that its backlog reference is an active `backlog.md` item.
- Followed up the tenth run's three open recommendations and the design-gate condition of its Finding 5.
- New in this run: listed every `DEV-*` row and heading now in `docs/specs/`, not only those in the diff, and compared them with all earlier registers.

## Consolidated Register

**No new record in the window.** Six older records were resolved: two in v9.20, one in v9.21 and three in v9.22. The full listing adds one open record that no earlier register held, so the register goes from 38 to **39 records**. The table shows the changed and open records; the others are unchanged.

| DEV ID | Spec File | Priority | Status | Target/Resolved Release |
|--------|-----------|----------|--------|--------------------------|
| DEV-EPIC01-ST04-01 | `frontend/pages/positions.md` §Grace Period View | P3 | **Resolved** (ST-30) | v9.20 |
| DEV-v9.16-ST05-01 | `frontend/pages/trade_plan.md` | P3 | **Resolved** (ST-29) | v9.20 |
| *(no ID)* exchange-calendar month-end | `strategy_rules.md` §8.4 | P3 | **Resolved** (ST-45, `BLG-BE-187`, v1.30) | v9.21 |
| DEV-EPIC04-ST10-01 | `frontend/pages/dashboard.md` §1B | P3 | **Resolved** (ST-12) | v9.22 |
| DEV-v9.16-ST12-01 | `frontend/pages/trade_plan.md` | P3 | **Resolved** (ST-24) | v9.22 |
| DEV-NAV-ST01-01 | `frontend/pages/navigation.md` | P3 | **Resolved** (ST-36) | v9.22 |
| DEV-ST04-01 | `api_contracts/alerts_endpoints.md` | P2 (Accepted) | Open. Decided: Telegram is the canonical channel. Tracked by `BLG-SPEC-253` (active) | v9.23; the spec entry still says v2.2 (Finding 1) |
| DEV-EPIC06-ST33-01 | `frontend/pages/positions.md`, `screener_results.md`, `watchlist.md` | P3 | Accepted as-is, no item by ruling | Next design gate that touches each section (Finding 2) |
| DEV-EPIC06-ST33-02 | `frontend/pages/positions.md` | P3 | Accepted as-is, no item by ruling | As above |
| DEV-v9.3-ST03-02 | `structured_logging_standards.md` | P3 | Documentation freshness note, no item by design | — |
| DEV-01 | `frontend/pages/screener_results.md` | P3 | Open, probably out of date. **Added in this run** (Finding 3) | v3.0 (passed) |

## Findings

**Finding 1: `DEV-ST04-01` is decided but its entry is not updated.** The spec still cites an item that no longer exists and target v2.2. `BLG-SPEC-253` covers the change, is active and targets v9.23. Nothing more is needed here.

**Finding 2: the design-gate condition of the two accepted records is not met.** Design gates in the window edited `positions.md` and `screener_results.md`, but `git log -L` shows that the earnings sections were not touched. Both records stand.

**Finding 3: an open record was missing from every earlier register.** `DEV-01` in `screener_results.md` says the news panel is not shown on the Screener page and that this waits for v3.0. `src/pages/Screener.js` now has a News column and a "Recent news" panel, so the deviation looks fixed. The row also has no backlog reference. Earlier runs scanned only what changed in their window, so an old row that nobody edits is never seen.

**Finding 4: old resolved rows are also outside the register.** `DEV-ST03-01` to `-12` in `risk_dashboard.md` and `DEV-01` in `trade_plan.md` were not in any register. All 13 read Resolved, so they need no action and are not added.

**Finding 5: no recurring pattern.** Three releases filed no `DEV-*` record. Each resolved record was closed in its spec by the story that fixed it.

## Recommendations

1. **`DEV-01`:** check the Screener news panel against §9 and mark the row Resolved, or give it a backlog item. Owner: Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner.
2. **`DEV-ST04-01`:** no action beyond `BLG-SPEC-253`.
3. **For the next run:** keep the full listing of `docs/specs/` beside the diff, and re-check the design-gate condition.

## Sign-off

- Signed off by: Post-Ship Closure Engine (agent-mediated, Director of Quality role — §5.3); confirmed by the Director of Quality (the user, in session)
- Date: 2026-12-31
- Comments: Eleventh consolidation review. The Director of Quality confirmed no new deviations, six older ones resolved and `DEV-01` routed to its owners. The summary shown for that confirmation gave the six as three in v9.20 and three in v9.22. The correct split is two in v9.20, one in v9.21 and three in v9.22; the total and the conclusions are the same.
