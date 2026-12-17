**Owner:** Director of Quality
**Class:** Operational Record (Class 3)
**Status:** Active
**Report Date:** 2026-12-17
**Filed:** 2026-12-17
**Cycle:** 2026-12-10__release-v9.19 (post-ship closure STEP 5.1, cadence-triggered — 3rd Post-Ship Closure invocation since last run)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Cross-EPIC Deviation (DEV-*) Consolidation Review — Tenth Run

## Objective

Tenth periodic run of the cross-cycle `DEV-*` consolidation review set up by `ST-12` (EPIC-04, `2026-08-03__release-v8.1`, `BLG-QA-129`). It runs at every 3rd Post-Ship Closure. The prior run was `docs/governance/deviation_consolidation_review_2026-11-11.md` (ninth run, 34 records, commit `40dab67f`).

## Method

This run covers the three cycles since the last review: `2026-11-11__release-v9.17`, `2026-11-18__release-v9.18` and `2026-12-10__release-v9.19`.

- Diffed `docs/` and `claude/strategy/` from `40dab67f` to `HEAD` (103 files). Searched the added lines for `DEV-*` identifiers and for "Known deviation" text. The text search catches records with no ID, such as `strategy_rules.md` entries and `metrics_definitions.md` Appendix E items.
- Read every record found in the diff where it now sits in its spec.
- For every open record, checked that its backlog reference still points to an active `claude/backlog/backlog.md` item, not an archived one.
- Re-checked the ninth run's Recommendation 1, ran the target-release-elapsed check again, and checked the two v9.16 records that had a v9.17 target.

## Consolidated Register

**Four new records in the window: two from v9.17 and two from v9.18. v9.19 filed none.** Two older records were resolved by their own stories. No `strategy_rules.md` known-deviation entry was added or changed. The one "Known deviation" match in that file is a `Last Updated` line that refers to the §4.2.1 resolution already in the ninth run.

The register now holds **38 records**: the 34 from the ninth run plus the four new ones. The table lists the new and changed records, plus the older open records whose target has passed. The other records are unchanged and appear in the ninth run's register.

| DEV ID | Spec File | Priority | Status | Target/Resolved Release |
|--------|-----------|----------|--------|--------------------------|
| DEV-EPIC04-ST10-01 | `frontend/pages/dashboard.md` §1B | P3 | Open (`BLG-SPEC-238`, active). New, v9.17 | Next release that seats `BLG-SPEC-238` |
| DEV-EPIC01-ST04-01 | `frontend/pages/positions.md` §Grace Period View | P3 | Open (`BLG-BE-215`, active). New, v9.17 | **v9.18 (passed)**: Finding 2 |
| DEV-EPIC06-ST33-01 | `frontend/pages/positions.md`, `screener_results.md`, `watchlist.md` | P3 | Accepted as-is (PO ruling 2026-11-24), no backlog item by ruling. New, v9.18 | Next design gate that touches each section |
| DEV-EPIC06-ST33-02 | `frontend/pages/positions.md` | P3 | Accepted as-is (same ruling). New, v9.18 | Next design gate that touches the section |
| DEV-v9.16-ST27-01 | `frontend/pages/trade_plan.md` | P2 | **Resolved (v9.17, ST-14, `BLG-FE-282`)** | v9.17 |
| DEV-REPORTS-ST06-01 | `frontend/pages/reports.md` | P3 | **Resolved (v0.29; v9.18, ST-30, `BLG-SPEC-203`)** | v9.18 |
| DEV-v9.16-ST05-01 | `frontend/pages/trade_plan.md` | P3 | Open (`BLG-FE-277`, active; its Provisional-Target still reads v9.17) | **v9.17 (passed)**: Finding 2 |
| *(no ID)* Appendix E Item 4, Dashboard win-rate widgets | `metrics_definitions.md` Appendix E | P2 | Read Open at the scan; its tracking item `BLG-FE-240` was bannered and archived at v9.15 (Finding 1). **Resolved 2026-12-17** by owner ruling (v1.41.1) | v9.15 (passed) |
| DEV-ST04-01 | `api_contracts/alerts_endpoints.md` | P2 (Accepted) | Open. **Its backlog reference resolves to no item** in `backlog.md` or `backlog_archive.md` (Finding 3) | v2.2 "pending paid infrastructure" (passed): Finding 3 |

## Findings

**Finding 1: `metrics_definitions.md` Appendix E Item 4 still reads Open, two runs after it was found.**
- **What happened.** This was the ninth run's Finding 1 and Recommendation 1. The entry still reads `Status: Open — Known Deviation (accepted P2, 2026-11-02)`. The legacy `src/pages/Dashboard.js`, the only page that had the two widgets, was removed in v9.15 (ST-12), so the defect no longer exists.
- **How it has been tracked.** The v9.16 closure (§6), v9.17 closure (§6 row 4) and v9.18 closure (§6 row 3) each carried it as an Outstanding Action for the Metrics Definitions & Analytics Canonical Owner. No spec edit has touched Appendix E since.
- **Why it keeps slipping.** The action is a one-line status edit, but no engine owns it. Post-Ship Closure may add missing fields only, not change a status, and the deadline "Next spec edit" never arrives for this section.
- **Disposition.** It has now been carried into a 4th closure, so this run asked its owner (the user) for a disposition. **Done, 2026-12-17:** the owner marked it Resolved (superseded by v9.15 ST-12) in `metrics_definitions.md` v1.41.1.

**Finding 2: two open P3 records have a target that has passed, and their tracking items' targets disagree with the spec.**
- `DEV-v9.16-ST05-01` targets v9.17. Its tracking item, `BLG-FE-277`, still has `Provisional-Target: v9.17` and was not seated in v9.17, v9.18 or v9.19.
- `DEV-EPIC01-ST04-01` targets v9.18. Its tracking item, `BLG-BE-215`, has `Provisional-Target: TBD`. The v9.18 closure already recorded this mismatch (§6 row 6).
- Neither record is harmful: both are display-only P3s. But a spec target that has passed tells a reader the fix shipped when it did not. **Recommendation:** at the next Release Planning run, either seat each item or restate the spec's target as `TBD (backlog)` so it matches the item.

**Finding 3: `DEV-ST04-01` may no longer be a deviation.**
- The record (P2, Accepted 2026-03-20) says the canonical requirement is email delivery over SMTP and that Telegram is a stop-gap "pending paid infrastructure", target v2.2.
- Since then, v9.18 ST-03 (`BLG-FE-318`) changed the app to say alerts go to Telegram. v9.19 `BLG-OPS-227` found that production is on Render's free plan, so the original constraint still applies.
- Its backlog reference (the v2.x alert-scheduling item the spec names) is in neither `backlog.md` nor `backlog_archive.md`, so the active-reference check fails: nothing tracks this record.
- Telegram now looks like the intended channel rather than a temporary substitute. **Recommendation:** the Head of Engineering and the Infrastructure & Operations Owner should decide either to restate the canonical requirement as Telegram and mark the record Resolved, or to keep it Accepted with a target of `TBD (paid infrastructure)`. Today its target is 17 minor releases out of date. This is the oldest stale target in the register; it has been noted in every run since the first.

**Finding 4: when a story closes a deviation, the spec is updated in the same commit.**
- `DEV-v9.16-ST27-01` (v9.17 ST-14) and `DEV-REPORTS-ST06-01` (v9.18 ST-30) were each marked resolved by the story that fixed them, in the same commit.
- The v9.16 rule for deviations closed without a story (`post_ship_closure.md` STEP 3.1, LL-v9.16-Closure-01) was not triggered in this window: no banner without a story touched a deviation's backlog reference. v9.19's closure bannered 31 items, all shipped by a story.

**Finding 5: two records are "accepted as-is" with no backlog item.**
- `DEV-EPIC06-ST33-01` and `-02` say the spec text will be updated at "the next design gate that touches this section". That is a valid disposition, but no item tracks it, so the active-reference check cannot confirm it.
- The next run should check whether a design gate has touched §Earnings Unknown in `positions.md`, `screener_results.md` or `watchlist.md`. If one has, and the wording was not updated, recommend a backlog item.

## Recommendations

1. **Appendix E Item 4:** done at this closure (Finding 1); the next run confirms it reads Resolved.
2. **Stale P3 targets:** at the next Release Planning run, seat `BLG-FE-277` and `BLG-BE-215` or restate their specs' targets as `TBD (backlog)` (Finding 2). Owner: PMO Lead with the spec owners.
3. **`DEV-ST04-01`:** the owners decide whether Telegram is now the canonical channel (Finding 3). Owner: Head of Engineering; Infrastructure & Operations Owner.
4. **For the next run:**
   - Keep the broadened scan, the "Known deviation" text search and the active-reference check.
   - Re-check Recommendations 1–3.
   - Check the `DEV-EPIC06-ST33-*` design-gate condition (Finding 5).

## Sign-off

- Signed off by: Post-Ship Closure Engine (agent-mediated, Director of Quality role — §5.3); confirmed by the Director of Quality (the user, in session)
- Date: 2026-12-17
- Comments: Tenth consolidation review, triggered by the cadence (3rd Post-Ship Closure since 2026-11-11). Confirmed by the user as Director of Quality, in session, 2026-12-17.
  - The register grows from 34 to 38: two v9.17 records, two v9.18 records, none from v9.19.
  - Two older records were resolved by their own stories.
  - Finding 1 (Appendix E Item 4) had been carried into a 4th closure; its owner marked it Resolved the same day.
  - Findings 2 and 3 are stale targets, routed to Release Planning and the record owners.
