**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Cycle:** 2026-12-10__release-v9.19

# Post-Gate-Correction Addendum — 2026-12-10__release-v9.19

Corrections below are additive to the sealed `stage4_backlog_slice.md` — they do not replace or edit its content. Sprint Planning and Sprint Execution must read both files together as the combined authoritative scope.

## ST-32 — The split notice is written wherever a pending split is recorded, not only by the nightly run
**Found at:** Design Gate STEP 2.2 (writers check)
**Correction:** The slice scope says "when the nightly run records a new pending split". Four paths record a new pending split: the nightly endpoint (`main.py:864`), and through `ensure_splits_detected()` the alert path (`alerts_service.py:659`), `analyze_positions()` (`position_service.py:464`) and the risk-off update (`position_service.py:934`). The notification is written inside `detect_position_splits()` when `create_pending_split_adjustment()` returns `True`, so it is sent once per split whichever path records it first. Also fixed at the gate (Product Owner approval 2026-12-10): alert type `split_to_confirm`, a preference type with Telegram default **On**; the Today list group "Split to confirm" is group 2, after Market regime; the Today item and the feed link open `/Positions?split={position_id}`, a new deep link. Design source: `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3. The AC is unchanged.
**Date:** 2026-12-10

## ST-19 — Decided, not built: AC 2 does not apply
**Found at:** Design Gate STEP 1 (data source)
**Correction:** `GET /positions` stores no earlier price or distance to stop per position (`previous_stop` is written only when the stop moves), so the data does not allow a build. The Product Owner decided on 2026-12-10 to record the decision and the data it needs (`positions.md` v2.32 §Stop Direction) without building. AC 1 is met by that record. AC 2 ("If built: …") does not apply in v9.19. Sprint Planning files a backlog item for the build: two `positions` columns written by the nightly run, plus the cue, about 1 day. The planning estimate (1d) may be reduced at Sprint Planning.
**Date:** 2026-12-10

## ST-18 — The split needs new API fields, and the definition is fixed
**Found at:** Design Gate STEP 2.2 (data source)
**Correction:** `GET /trades` returns none of `entry_fx_rate`, `exit_fx_rate`, `gross_proceeds` or `total_cost`, and `GET /analytics/metrics` has no split. ST-18 adds `price_effect_gbp` and `fx_effect_gbp` per trade to `GET /trades`, and `summary.us_price_effect_gbp`, `us_fx_effect_gbp`, `us_fees_gbp`, `us_split_trade_count` and `us_split_excluded_count` to `GET /analytics/metrics`. Each change goes in its contract and `openapi.yaml` in the same commit. No new route. The definition (price effect = exit value at the entry rate − cost before fees; currency effect = gross proceeds − exit value at the entry rate) reconciles exactly to `pnl` and is the one `metrics_definitions.md` states. ST-18 also confirms that no `trade_history` row was written by the legacy `portfolio_setup.py` path, which stores a GBP exit price. Design source: `docs/design/2026-12-10__release-v9.19/us-trade-fx-split/decision_record.md`.
**Date:** 2026-12-10

## ST-03 — The data note covers all five AI surfaces; chat name decided
**Found at:** Design Gate STEP 2.2 (callers check)
**Correction:** `AiDisclaimer` has three callers (chat, daily briefing, Monthly P&L AI summary). Two AI surfaces do not use it: the Trade History AI Journal Summary and the Post-Trade Debrief. Both also show the data line, through `AiDataNote`. The "Where your data goes" note is a section of the new `/Help` view (`help.md` §3.4), not Settings. Chat name: "Ask the AI", decided by the user on 2026-12-10, holding the Product Owner and AI Compliance & Governance Officer roles. Also, `ticker_universe.md` §7 was out of date (it described a hard delete, "This cannot be undone"); it is corrected in v1.4. Design source: `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §5.
**Date:** 2026-12-10

## ST-01 — Product name and help route decided
**Found at:** Design Gate STEP 1
**Correction:** Product name "Momentum Trading Assistant" (Product Owner decision, 2026-12-10). The help view is `/Help`, labelled "How this works" (`help.md` v0.1, `navigation.md` v2.8). In-story, outside the gate's write scope: add the label to `glossary.md` §UI Labels, and rename the product in `design_system.md` §Overview. Tests asserting "Position Manager" titles change in the same commit.
**Date:** 2026-12-10

## ST-04 — The § rule is decided; the story records it
**Found at:** Design Gate STEP 1
**Correction:** The decision is plain words in visible text, with the § reference only in a tooltip (Product Owner decision, 2026-12-10). AC 1 ("The decision is recorded with its date") is met when ST-04 writes it into `glossary.md` §UI Labels or `design_system.md` with that date. The gate's write scope does not include those files. Stored exit-reason values contain no `§`, so no data migration is needed: the `SECTION_8_*` constants are display only. Design source: `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §2.
**Date:** 2026-12-10

## ST-05 — New wording fixed for each string
**Found at:** Design Gate STEP 2
**Correction:** The new text for each Problem string is fixed in `plain-language-copy/decision_record.md` §3 (11 rows). Two rows differ from the re-review's example wording. The Gate Progress strip and the Reports section header say "…enough to judge results" / "Trades needed to judge results", not "quality insights". The gate is a sufficiency bar, and no page defines which insights it unlocks. The in-app Key Insights card heading stays; only the print export's headings change.
**Date:** 2026-12-10
