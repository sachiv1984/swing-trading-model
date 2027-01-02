# position_endpoints.md

**Owner:** API Contracts & Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 2.32.1
**Last Updated:** 2027-01-02 (ST-58, EPIC-04, v9.23, BLG-BE-232 — tag search no longer returns the server's split fields; `lifecycle_reason` is set while a split is pending); prior — 2026-12-30 (ST-06, EPIC-01, v9.22, BLG-SPEC-232 — `GET /positions` gains `stop_distance_pct`); prior — 2026-12-29 (ST-39, EPIC-03, v9.22, BLG-BE-255 — the nightly stop job stores P&L with each price); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Overview

This document defines **Position** domain endpoints:

- List open positions (trading screen)
- Run daily monitoring analysis
- Exit (full or partial) using user-confirmed broker execution details
- Update journal notes
- Update tags
- Retrieve the tag catalogue

Global response envelopes, error shape, defaults, and multi-currency/stop rules are defined in **conventions.md** and apply unless explicitly stated otherwise.

**Lifecycle diagram:** `docs/specs/data_model.md §Position & Trade Plan Lifecycle State Diagram` (ST-29, BLG-SPEC-142, v9.5) is canonical for `status`/`position_state` transitions — do not restate the state machine here.

---

## Change Log

| Version | Date | Change |
|---------|------|--------|
| 2.32.1 | 2027-01-02 | ST-58 (EPIC-04, v9.23, BLG-BE-232): `GET /positions/search` no longer returns the server's own split fields; `lifecycle_reason` is set while a split is pending. |
| 2.32.0 | 2026-12-30 | ST-06 (EPIC-01, v9.22, BLG-SPEC-232): `GET /positions` gains `stop_distance_pct`, the distance to the trailing stop as a percentage, from the calculation `GET /portfolio` uses. Additive. |
| 2.31.5 | 2026-12-29 | ST-39 (BLG-BE-255, EPIC-03, v9.22): `POST /positions/nightly-stop-update` stores `pnl` and `pnl_pct` with every price it stores, during grace too. Response unchanged. |
| 2.31.4 | 2026-12-29 | ST-41 (BLG-BE-261, EPIC-03, v9.22): `GET /positions` `in_top_ranking`, `momentum_rank` and `ranking_run_date` use the latest momentum run that measured the regime of the row's market. No field change. |
| 2.31.3 | 2026-12-29 | ST-38 (BLG-BE-257, EPIC-03, v9.22): `GET /positions` live prices and sectors are shared between requests for 30 seconds. No field changed. |
| 2.31.2 | 2026-12-29 | ST-70 (EPIC-07, v9.21, BLG-SPEC-210): the unknown-regime case is documented on `POST /positions/risk-off-alerts` (`us_regime_status`, `uk_regime_status`, null flags, unchanged positions) and `GET /positions/analyze` (all `market_regime` fields). No behaviour change. |
| 2.31.1 | 2026-12-29 | ST-75 (EPIC-07, v9.21, BLG-SPEC-219): `pnl_percent` described as the code computes it, the native price change since entry. Wording only. |
| 2.31.0 | 2026-12-24 | ST-45 (EPIC-05, v9.21, BLG-BE-187): `GET /positions` `next_rebalance_date` and `trading_days_to_rebalance` use the row's market's exchange calendar, so holidays are not counted as trading days. No schema change |
| 2.30.0 | 2026-12-23 | ST-02 (EPIC-01, v9.21): `GET /positions` gains `stop_distance_r`, the distance to the trailing stop in R from unrounded native prices, and `stop_is_stored`. Additive. A position with no stored trailing stop no longer fails the request; every stop field falls back to its initial stop. |
| 2.29.0 | 2026-12-23 | ST-02 (BLG-FEAT-106, EPIC-01, v9.21): `GET /positions` gains `open_r`, the open position's R multiple from unrounded native prices (`metrics_definitions.md` §Open R). Additive. |
| 2.28.0 | 2026-12-23 | ST-01 (BLG-FEAT-105, EPIC-01, v9.21): `GET /positions` gains `in_top_ranking`, `momentum_rank`, `ranking_run_date`, `next_rebalance_date` and `trading_days_to_rebalance`: the holding's place in the latest momentum ranking and the next month-end rebalance day (`strategy_rules.md` §8.4). Additive, display only. |
| 2.27.0 | 2026-12-22 | ST-28 (BLG-SPEC-206, EPIC-05, v9.20): `POST /positions/{position_id}/exit` accepts `exit_reason` `Rebalance Exit` (§8.4 Month-end rebalance exit; `data_model.md` DS-47). Additive. |
| 2.26.0 | 2026-12-15 | ST-21 (BLG-BE-228, EPIC-03, v9.19): `POST /positions/{position_id}/exit` gains optional `idempotency_key` (UUID, DS-44): a repeat of a recorded request writes nothing and returns the first result with `already_recorded: true`; a reused key with different details returns 409. The exit's trade row, position and cash are one transaction that locks the position; new 409 for a position changed mid-exit. Numbered 2.26.0 because EPIC-05 held 2.25.0. Changelog row added at the EPIC-05 merge (it was missing from EPIC-03). |
| 2.25.0 | 2026-12-14 | ST-32 (BLG-BE-231, EPIC-05, v9.19): `POST /positions/nightly-stop-update` `splits` gains `notices_caught_up`; split detection writes one `split_to_confirm` notification per newly recorded split, and the nightly run catches up a missing notice for an already-pending split. `data_model.md` DS-45. |
| 2.24.1 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): split 409 (exit) and split share-count 400 messages drop "(strategy_rules.md §9.1)"; wording only. Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 2.24.0 | 2026-11-24 | ST-33 (BLG-FE-294, EPIC-06, v9.18): `GET /positions/{position_id}/gap-risk` gains `data_status` (`ok` \| `unavailable`), the earnings input's own `data_status` from `GET /earnings/{ticker}`. `unavailable` means the earnings lookup failed: `flagged` is `false` (no data, no flag) and the Positions page shows a muted "Earnings: unknown" (`positions.md` v2.30 §Earnings Unknown). A UK position makes no lookup and is `ok`. Not a new trigger: §13 review Binding Conditions 1–7 unchanged. Additive. |
| 2.23.0 | 2026-11-23 | ST-27 (BLG-BE-223, EPIC-05, v9.18; `strategy_rules.md` §9.1 v1.28): new `POST /positions/{position_id}/split-adjustment/confirm`. `GET /positions` gains `split_pending` and `split_adjustments`; `risk_off_exit` is `false` while a split is pending. `POST /positions/{position_id}/exit` returns `409` while a split is pending. `POST /positions/nightly-stop-update` detects splits first (`splits` summary) and skips pending positions (`"split to confirm"`). `GET /positions/analyze` recommends no exit and writes nothing for a pending position (`split_pending: true` on its action). `data_model.md` DS-42. |
| 2.22.1 | 2026-11-23 | ST-26 (BLG-BE-213, EPIC-05, v9.18): `GET /positions/compliance` measures stop distance from the native entry (`native_entry_price()`) and converts a US risk at the position's `fx_rate`, or the live rate when it is NULL. Before, a US position's GBP `entry_price` was compared with its native stops, and a NULL `fx_rate` used a hard-coded 1.27. Response shape unchanged; US flags can change. |
| 2.22.0 | 2026-11-13 | ST-11 (BLG-BE-211, EPIC-05, v9.17): `POST /positions/{position_id}/exit` gains a Side effects subsection. A full exit moves every `active` trade plan linked to the position to `closed` (best-effort, audit-logged); a partial exit leaves it `active`; other statuses are not changed. Request and response unchanged. Existing `active` plans whose position was already closed are closed by a startup backfill (`data_model.md` DS-41). |
| 2.21.0 | 2026-11-12 | ST-09 (BLG-BE-205, EPIC-04, v9.17): `GET /positions` gains `stop_last_moved_date` (`YYYY-MM-DD` \| `null`) and `previous_stop` (native, 2 dp \| `null`), both read-only (DS-40). `POST /positions/nightly-stop-update` and `GET /positions/analyze` write them only when the stop they store is above a stored (non-null) stop by an amount visible at 2 dp; an unchanged stop leaves both as they were. A second raise on the same UTC day keeps that day's first `previous_stop`. The nightly job's response shape is unchanged. The on-load path records moves too (ruling 2026-11-13, the user acting as Head of Specs Team and Data Model & Domain Schema Owner): the 16:00 UTC snapshot's call usually raises a stop before the nightly run. |
| 2.20.1 | 2026-11-10 | ST-18 (BLG-BE-177, EPIC-05, v9.16): `GET /positions/analyze` writes `stop_frozen_reason = "atr_unavailable"` for a post-grace position whose stop is kept for lack of ATR even when no live price was fetched. It writes only that field in this case, as `POST /positions/nightly-stop-update` does; before, the marker was written only alongside a live-price update, so such a stop stayed unmarked until the nightly job. |
| 2.20.0 | 2026-11-10 | ST-17 (BLG-BE-176, EPIC-05, v9.16): one native-entry fallback on every path. For a US row with a NULL `fill_price`, `position_state` uses `entry_price × fx_rate`, else `entry_price ×` the live rate when `fx_rate` is NULL too, the same fallback `display_status` (`GET /positions`, `GET /portfolio`) and the stop arithmetic already used. Such a row was `UNKNOWN` (`missing_data`) while `display_status` showed `PROFITABLE`/`LOSING`. `GET /positions` now badges each row against the native entry its `display_status` used: it had re-derived the entry from its own already-native row as `entry_price × fx_rate`, which multiplied the entry by the FX rate twice, so a US position up by less than about 25% in dollars (at an entry rate of 1.25) showed `LOSING` beside a `PROFITABLE` `display_status`. `GET /positions/{position_id}` returned `500` for a US row with a NULL `fx_rate`, as did `GET /portfolio`; both now use the live rate. Values change for US rows only; no shape change. |
| 2.19.2 | 2026-11-04 | ST-22 (BLG-BE-174, EPIC-03, v9.15): `GET /positions/{position_id}/gap-risk` — `avg_gap_pct`'s weekend set is every consecutive-session pair with a non-session day between them, by the ST-14 NYSE calendar (ordinary Friday-to-Monday gaps were in the overnight set), and the weekend statistic is used when the next session follows a non-session day (so a Thursday view before Good Friday uses it). The earnings date from a yfinance `earningsTimestamp` is its America/New_York date (a 21:00 ET release was dated the next UTC day). The statistic stays a retrospective mean of historical absolute gaps (§13 Binding Condition 4 unchanged), so no §13 addendum. No shape change. |
| 2.19.1 | 2026-10-30 | ST-10 (BLG-BE-188, EPIC-02, v9.14): `POST /positions/{position_id}/exit` maps each `ValueError` from `exit_position` to its status: `404` for a missing position or portfolio, `400` for the rest, each with the service's message as `detail`. They were all `500` before. The Errors section is now a table of every status, `detail` and condition, adding the closed-position, non-positive price and negative shares cases. Behaviour fix; no shape change for success responses. |
| 2.19.0 | 2026-10-29 | ST-07 (BLG-BE-168, EPIC-01, v9.14): `GET /positions` gains `price_is_stale` on each position, the same flag `GET /portfolio` has returned since v9.11. The Positions page shows the stale marker for it. |
| 2.18.0 | 2026-10-29 | ST-04/ST-05 (BLG-BE-194/BLG-BE-169, EPIC-01, v9.14): `GET /positions` gains `fx_rate_source` (`live` / `last_known` / `constant`) and `fx_rate_as_of` on each position, describing `live_fx_rate`. On an FX fetch failure `live_fx_rate` is the last good rate (`data_model.md` DS-37) before the 1.27 constant. |
| 2.17.0 | 2026-10-17 | ST-10 (BLG-SPEC-188, EPIC-02, v9.13): new `GET /positions/stop-freshness` — median and maximum age of `stop_calculated_at` across open positions, oldest stop's ticker and timestamp, and the never-recalculated count (`metrics_definitions.md` §Stop Freshness). Read-only. |
| 2.16.1 | 2026-10-16 | ST-02 (BLG-SPEC-186, EPIC-01, v9.13): `POST /positions/{position_id}/exit` enforces the documented `exit_reason` list. An unlisted value (including an empty string or a legacy snake-case spelling) returns `400` before anything is written; omitted or `null` still means `Manual Exit`. The rule and the `400 Invalid exit_reason` error were already documented; the backend had accepted any string. Same list as `data_model.md` DS-34's CHECK constraints. |
| 2.16.0 | 2026-10-13 | ST-15 (BLG-FE-202, EPIC-02, v9.12): `GET /positions` gains `stop_frozen_reason` (`"atr_unavailable"` \| `null`, DS-32). `GET /positions/analyze` writes it on a post-grace recompute (set without ATR, cleared with ATR). `POST /positions/nightly-stop-update`'s "ATR unavailable" skip now writes `stop_frozen_reason` only (no stop, ATR or timestamp), and a nightly recompute with ATR clears it. |
| 2.15.0 | 2026-10-13 | ST-14 (BLG-BE-148, EPIC-02, v9.12): `GET /positions/{position_id}/gap-risk` — the window runs to the next **NYSE session** (weekends, NYSE full-closure holidays and dated one-off closures excluded; early closes count), measured from the **US market date**. `days_until` is computed from the earnings date. A Friday view before a Monday holiday now flags Tuesday earnings. No shape change. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261013-07` (v9.12 addendum to the §13 record). |
| 2.14.0 | 2026-10-13 | ST-13 (BLG-BE-149, EPIC-02, v9.12): `display_status` on `GET /positions` is decided on native P&L, the same basis as `position_state`, and its field note states this. `position_state` compares the native price with the **native** entry (`fill_price`, else `entry_price × fx_rate` for US). The implementation had compared the GBP `entry_price` with a USD price, which showed a US position down by up to about 20% in dollars as `PROFITABLE`. Values change for US rows only; no shape change. |
| 2.13.0 | 2026-10-09 | ST-16 (BLG-BE-143, EPIC-03, v9.11): `POST /positions/nightly-stop-update` skips the stop recalculation for positions inside the 10-day grace period (result `status: "skipped"`, `reason: "grace period"`; non-stop fields still refreshed), and `GET /positions/analyze` no longer writes `current_stop` during grace. Response shapes unchanged. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261008-01`, `strategy_rules.md` §6.3 v1.15. |
| 2.12.0 | 2026-10-07 | ST-13/ST-14 (BLG-GOV-365/BLG-BE-136, EPIC-03, v9.10): `GET /positions/{position_id}/gap-risk` — `reasons` enum shrinks to `["earnings"]`: the standalone `weekend_hold` trigger, which flagged every position on Fridays, is removed under §13 Binding Condition 6. The earnings trigger now applies to US positions only (`strategy_rules.md` §4.2.3), and fires when earnings fall after today and on or before the next trading day (weekday calendar), so a Friday view flags Monday earnings and day 0 is no longer flagged. Strategy Rules & System Intent Owner ruling, `ESC-EXEC-20261006-04`. |
| 2.11.0 | 2026-10-07 | ST-11 (BLG-SPEC-185, EPIC-03, v9.10): after grace, `position_state` follows `strategy_rules.md` §9: `LOSING` when the native price is at or below entry, `PROFITABLE` above it, with `EXIT ZONE` a sub-state of `PROFITABLE` at entry + 2R. The ±0.5 ATR bands and the post-grace `UNKNOWN` neutral zone are removed, and ATR is no longer an input. `lifecycle_reason` loses `flat_after_grace`; `missing_data` is now its only value. Strategy Rules & System Intent Owner ruling, `ESC-EXEC-20261006-03`. |
| 2.10.0 | 2026-10-06 | ST-01 (BLG-BE-138, EPIC-01, v9.10): `GET /positions` gains `stop_calculation_source` (`on_load` / `nightly` / `null`, DS-26). Parameter-authority ruling (a): `GET /positions/analyze` and `POST /positions/nightly-stop-update` both use the fixed `strategy_rules.md` §11 values (5×/2× ATR, 10-day grace) from one backend source. The on-load path no longer reads the editable `settings` row. (2.9.0 is EPIC-03's ST-12 on its own branch; skipped so versions stay distinct at merge.) |
| 2.9.0 | 2026-10-06 | ST-12 (BLG-FE-196, EPIC-03, v9.10): `position_state` is now GRACE whenever `grace_period` is true (calendar days, §6.2), whatever the price; it previously checked the ±0.5 ATR bands first and counted weekdays. `GET /positions` and `GET /positions/{position_id}` gain `lifecycle_reason` (`missing_data` / `flat_after_grace` / `null`), set only for UNKNOWN. (2.8.x is EPIC-01's ST-02/ST-03 on its own branch; this skips it so each change keeps a distinct version at merge.) |
| 2.8.1 | 2026-10-06 | ST-03 (BLG-SPEC-187, EPIC-01, v9.10): The losing-stop formula is corrected to `current price − 5×ATR` (§7.2) in the `current_trailing_stop` field note, and `POST /positions/nightly-stop-update` gains a stop-formula block, so a displayed stop can be reproduced from the contract. `GET /positions/analyze` no longer says "Safe to refresh": a new Side effects subsection lists its persistent writes and the irreversible §7.3 ratchet. Documentation only; no behaviour change. |
| 2.8.0 | 2026-10-06 | ST-02 (BLG-BE-139, EPIC-01, v9.10): `GET /positions` gains `atr_source` (`fetched` / `user` / `fallback` / `null`, DS-25). `GET /positions/analyze`: when no ATR is available, the stored stop is kept instead of being moved to entry, and the action carries `atr_unavailable: true`. The old move-to-entry produced a stop-breach EXIT for losing positions that §7.2's wide stop would not. |
| 2.6.2 | 2026-09-18 | ST-29 (BLG-SPEC-142, EPIC-04, v9.5): Added a "Lifecycle diagram" cross-reference to `docs/specs/data_model.md §Position & Trade Plan Lifecycle State Diagram`, canonical for `status`/`position_state` transitions. No functional change — documentation only. |
| 2.6.1 | 2026-09-18 | ST-25 (BLG-SPEC-133, EPIC-04, v9.5): `GET /positions` example JSON's `current_trailing_stop_native` (764.00) did not reconcile with `current_trailing_stop × live_fx_rate` (560.50 × 1.3650 = 765.08, within the rounding tolerance already used by the other native-currency example fields). Corrected to 765.08. No functional change — example-payload fix only. |
| 2.6.0 | 2026-08-17 | ST-02 (BLG-BE-103, EPIC-01, v8.9): Added `current_trailing_stop_native` field to `GET /positions` response — the native-currency counterpart of `current_trailing_stop` (which is GBP-converted for US-market positions). Fixes a currency-basis defect where the frontend rendered the GBP-converted value next to the native currency symbol. `initial_stop` and `stop_price_native` were already native; this closes the gap for the third stop field. |
| 2.5.2 | 2026-08-07 | ST-04 (BLG-SPEC-113, EPIC-02, v8.4): `GET /positions` example was missing 5 live fields returned by `position_service.py`'s `positions_list.append({...})` — `total_cost`, `sector`, `industry`, `exit_reason`, `stop_reason`. Added to example and field notes, cross-checked against the live dict. No functional change. |
| 2.5.1 | 2026-07-29 | v7.10 ST-13 (BLG-SPEC-102) + ST-14 (BLG-SPEC-103): Corrected `GET /positions` response documentation to match live behaviour — the endpoint returns the raw `data` array directly, not the standard `{ status, data }` envelope. Added undocumented lifecycle fields `position_state`, `state_entered_at`, `days_in_state` to the response schema and field notes. No functional change. |
| 2.5.0 | 2026-07-13 | v7.0 ST-15 (BLG-FEAT-68): Added `last_reviewed_at` field to `GET /positions` response (ISO timestamp \| null — position review cadence nudge). Added `PATCH /positions/{position_id}/mark-reviewed` — sets `last_reviewed_at = NOW()`. Display-only; no automated action beyond the explicit user-triggered timestamp update. |
| 2.4.0 | 2026-07-10 | v6.9 ST-02 (BLG-FEAT-65): Added `GET /positions/{position_id}/gap-risk` — overnight/weekend gap risk flag for a single position, combining the DS-04 earnings calendar with historical OHLCV gap statistics. Implemented as a dedicated per-position endpoint rather than a field on `GET /positions` (pre-authorised alternative per the story notes) because the historical-OHLCV lookup is too slow to run inline for every open position on every list load. Display-only; §13 sign-off required (AC-04). |
| 2.3.0 | 2026-07-10 | v6.9 ST-01 (BLG-FEAT-64): Added `GET /positions/{position_id}/compliance-recheck` — re-applies the 5 SI-01 pre-entry deterministic rule checks against an open position's current state (current regime, current signal conditions, current heat/sizing), not its entry-time snapshot. On-demand only, no automation. Display-only; §13 sign-off required (AC-04). |
| 2.2.0 | 2026-06-24 | v6.2 ST-01 (BLG-FEAT-46): Added `current_trailing_stop` field to `GET /positions` response. Added `POST /positions/nightly-stop-update` endpoint. v6.2 ST-05 (BLG-FEAT-49): Added `risk_off_exit` field to `GET /positions` response. Added `POST /positions/risk-off-alerts` endpoint. |
| 2.0.0 | 2026-03-29 | ST-01 (BLG-FEAT-11, v2.3): Added `GET /positions/compliance` — returns ATR-based per-position stop compliance, stop age, and size compliance flags. Display-only; §13.3 constraint enforced. Strategy Rules & System Intent Owner DoQ sign-off required at delivery verification (SPS=4). |
| 1.8.3 | 2026-02-25 | BLG-FEAT-06 (A-S03): Added `grace_days_remaining` (integer \| null) to `GET /positions` response. Derived server-side as `max(0, 10 - holding_days)` when `grace_period = true`; `null` when `grace_period = false`. Always present. No data model change required. QWB decision D4. |
| 1.8.3 | 2026-02-27 | A-QA-05 (F-02): Removed contradictory sentence "Returns 0 on day 10 (grace period ends)" from `grace_days_remaining` field note. Canonical behaviour is `null` when `grace_period = false` (consistent with decision D4 and `implementation_notes.md`). No behaviour change — correction only. |

---

## Endpoints

- [GET /positions](#get-positions)
- [GET /positions/compliance](#get-positionscompliance)
- [GET /positions/stop-freshness](#get-positionsstop-freshness)
- [GET /positions/search/tags](#get-positionssearchtags)
- [GET /positions/analyze](#get-positionsanalyze)
- [POST /positions/{position_id}/exit](#post-positionsposition_idexit)
- [PATCH /positions/{position_id}/note](#patch-positionsposition_idnote)
- [PATCH /positions/{position_id}/tags](#patch-positionsposition_idtags)
- [GET /positions/tags](#get-positionstags)
- [GET /positions/{position_id}/compliance-recheck](#get-positionsposition_idcompliance-recheck)
- [GET /positions/{position_id}/gap-risk](#get-positionsposition_idgap-risk)
- [POST /positions/{position_id}/split-adjustment/confirm](#post-positionsposition_idsplit-adjustmentconfirm)

---

## GET /positions

**Purpose**

Returns all **open positions** with live prices, stop context, FX context, and journal metadata.

**Method & Path**

- `GET /positions`

**Idempotency**

- Safe to refresh. Live prices and sectors are at most 30 seconds old: they are fetched together and shared with other page requests for 30 seconds *(v2.31.3, ST-38)*.

### Request

No parameters.

### Response (200)

This endpoint does **not** use the standard `{ status, data }` response envelope (see conventions.md §2.2). The response body is the raw array of open positions directly.

#### Response schema (array)

```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "ticker": "NVDA",
    "market": "US",
    "entry_date": "2026-02-01",
    "entry_price": 622.00,
    "shares": 10.5,
    "current_price": 623.00,
    "current_price_native": 850.00,
    "open_r": 2.961039,
    "stop_distance_r": 0.272727,
    "stop_distance_pct": 2.47,
    "stop_is_stored": true,
    "stop_price": 607.50,
    "stop_price_native": 829.00,
    "initial_stop": 545.00,
    "pnl": 2394.00,
    "pnl_percent": 3.7,
    "holding_days": 14,
    "status": "open",
    "grace_period": false,
    "display_status": "PROFITABLE",
    "grace_days_remaining": null,
    "atr_value": 15.32,
    "atr_calculated_at": "2026-10-01T06:00:00+00:00",
    "stop_calculated_at": "2026-10-01T06:00:00+00:00",
    "active_atr_multiplier": 2.0,
    "atr_source": "fetched",
    "stop_calculation_source": "nightly",
    "stop_frozen_reason": null,
    "stop_last_moved_date": "2026-09-30",
    "previous_stop": 820.40,
    "fx_rate": 1.3642,
    "live_fx_rate": 1.3650,
    "price_is_stale": false,
    "fx_rate_source": "live",
    "fx_rate_as_of": "2026-10-01T09:14:02+00:00",
    "current_trailing_stop": 560.50,
    "current_trailing_stop_native": 765.08,
    "risk_off_exit": false,
    "entry_note": "Breakout above $800 resistance",
    "exit_note": null,
    "exit_reason": null,
    "stop_reason": "Active",
    "total_cost": 6531.00,
    "sector": "Technology",
    "industry": "Semiconductors",
    "tags": ["momentum", "breakout"],
    "last_reviewed_at": "2026-07-01T09:00:00+00:00",
    "position_state": "PROFITABLE",
    "state_entered_at": "2026-07-01T09:00:00+00:00",
    "days_in_state": 14,
    "lifecycle_reason": null,
    "in_top_ranking": true,
    "momentum_rank": 2,
    "ranking_run_date": "2026-12-22",
    "next_rebalance_date": "2026-12-31",
    "trading_days_to_rebalance": 7
  }
]
```

#### Field notes

| Field | Notes |
|-------|-------|
| `current_price` | GBP — used for portfolio calculations |
| `current_price_native` | USD or GBP — used for display (what the trader sees in their broker) |
| `price_is_stale` | *(v2.19.0, ST-07, BLG-BE-168)* `true` when the live price fetch failed and `current_price_native` is the last stored price (`positions.current_price`, or the entry price when none is stored); `current_price`, `pnl` and `pnl_percent` are derived from it. `false` when a live price was used. Same meaning as `GET /portfolio`'s field. The Positions page table and grid show the stale marker for it (`positions.md` §Stale Price Marker) |
| `open_r` | `number` \| `null`. `(current price − entry price) ÷ (entry price − initial stop)` in native currency, from the prices before this row rounds them, to 6 dp (`metrics_definitions.md` §Open R). `null` while a split is pending, or when `initial_stop` is null, ≤ 0, or at or above the entry price. (v9.21 ST-02) |
| `stop_distance_r` | `number` \| `null`. `(current price − trailing stop) ÷ (entry price − initial stop)` in native currency, on the same unrounded basis and to 6 dp (`positions.md` §Stop Distance). Negative below the stop. `null` when `open_r` has no usable initial stop or a split is pending. A position with no stored trailing stop uses its initial stop in every stop field. (v9.21 ST-02) |
| `stop_distance_pct` | `number` \| `null`. `(current price − trailing stop) ÷ current price × 100` in native currency, from unrounded prices, to 2 dp (`positions.md` §Stop Distance). The same calculation as `GET /portfolio`'s field, so both pages show one figure. Negative below the stop. `null` when there is no price or no stop, or while a split is pending. (v9.22 ST-06) |
| `stop_is_stored` | `boolean`. `false` when no trailing stop is stored and the stop fields use the initial stop. Not displayed; the post-deploy stop health check alerts on it for a post-grace position. (v9.21 ST-02) |
| `split_pending` | *(v2.23.0, ST-27, BLG-BE-223)* `null`, or the detected, unconfirmed stock split (`strategy_rules.md` §9.1) with the confirmation dialog's figures: `id`, `ratio` (new shares per old share), `ratio_label` (e.g. `"2:1"`), `effective_date`, `source` (`yahoo`), `detected_at`, `shares_before`, `shares_after` (`null` when quantity × ratio is not whole: the user enters the count), `shares_after_exact`, `shares_after_is_whole`, `entry_before`/`entry_after` and `stop_before`/`stop_after` (native), `cost_before`/`cost_after` (native; `cost_after` `null` until the count is known). While it is set: no exit is recommended (`risk_off_exit` is `false`), stop alerts are not sent, and the stop and ATR are not recalculated. `current_price_native` is the live post-split price, while `entry_price`, `shares` and the stops are still pre-split; `pnl` and `pnl_percent` are on the pre-split basis (live price × ratio), so they are economically correct. The lifecycle state is not recomputed while pending. Detection also runs (cached per ticker per day) before `GET /positions/analyze`, the stop alert run and the risk-off run act, so an ex-date load before the nightly run is not read as a breach |
| `split_adjustments` | *(v2.23.0, ST-27)* Confirmed splits, oldest first: `ratio`, `effective_date`, `source`, `confirmed_at`, `shares_before`, `shares_after`. When present, `shares`, `entry_price`, `initial_stop` and the P&L are already split-adjusted (the stored entry fields are unchanged; `data_model.md` DS-42). `[]` when none |
| `stop_price` | Current trailing stop in GBP. `0.0` during grace period |
| `stop_price_native` | Current trailing stop in native currency. `0.0` during grace period |
| `initial_stop` | The stop calculated at entry (`entry_price − (5 × ATR)`), in GBP. Informational; used to show how far the stop has trailed |
| `display_status` | `"GRACE"` (days 0–9), `"PROFITABLE"` (day 10+, native P&L > 0), or `"LOSING"` (day 10+, native P&L ≤ 0). **Basis (v2.14.0, ST-13, BLG-BE-149):** native-currency P&L, `(current native price − native entry) × shares`, the same test `position_state` and the §7.2 stop multiplier use. FX movement therefore never changes it: a US position up in dollars but down in sterling is `"PROFITABLE"`. The native entry is `fill_price` for US positions (else `entry_price × fx_rate`, since `entry_price` is GBP, else `entry_price ×` the live rate when `fx_rate` is NULL; v9.16 ST-17) and `entry_price` for UK. |
| `fx_rate` | The GBP/USD rate at time of entry (stored) |
| `live_fx_rate` | The current GBP/USD rate (fetched live; on a fetch failure, the last good rate, else the 1.27 constant — see `fx_rate_source`) |
| `fx_rate_source` | *(v2.18.0, ST-05, BLG-BE-169)* `live`, `last_known` (fetch failed; last successfully fetched rate, `data_model.md` DS-37) or `constant` (fetch failed and no rate ever stored). The same value on every position in the response |
| `fx_rate_as_of` | *(v2.18.0)* ISO 8601 time `live_fx_rate` was fetched; `null` for `constant` |
| `exit_note` | Always `null` for open positions. Present for schema consistency with closed trade records |
| `exit_reason` | Always `null` for open positions. Present for schema consistency with closed trade records — populated on close |
| `stop_reason` | Human-readable stop status string, e.g. `"Grace period ({holding_days}/10 days)"` during the grace window, `"Active"` otherwise |
| `total_cost` | float (GBP). `entry_price × shares` at entry, rounded. Used for position sizing / concentration calculations |
| `sector` | string \| `null`. GICS-style sector classification for the ticker, used by `GET /portfolio/sector-weights` and `GET /portfolio/concentration-status` |
| `industry` | string \| `null`. Finer-grained classification than `sector` |
| `tags` | Array of tag strings. Empty array if no tags set |
| `current_trailing_stop` | The computed trailing stop in GBP (`strategy_rules.md` §7.2: profitable → `max(current price − 2×ATR, entry)`, losing or breakeven → `current price − 5×ATR`; then ratcheted per §7.3, so it never moves down). Always present and non-zero after the first nightly update. `0` if no stop has been computed yet. Unlike `stop_price`, this field is always non-zero — it is informational even during the grace period. (v6.2 ST-01 BLG-FEAT-46) |
| `current_trailing_stop_native` | Native-currency counterpart of `current_trailing_stop` above — same value, unconverted for US-market positions (identical to `current_trailing_stop` for UK positions, where native == GBP). Frontend consumers pairing a stop value with the native currency symbol (derived from `market`) must use this field, not `current_trailing_stop` — using the GBP-converted field with the native symbol was BLG-BE-103, a currency-basis defect fixed in v8.9 ST-02. (v8.9 ST-02 BLG-BE-103) |
| `risk_off_exit` | `boolean`. `true` when the position's market index (SPY for US, FTSE for UK) is below its 200-day MA. Cleared to `false` when the index recovers. Set nightly by `POST /positions/risk-off-alerts`. (v6.2 ST-05 BLG-FEAT-49) |
| `pnl_percent` | Native price change since entry, as a percentage: `(current − entry) / entry × 100`, before fees and exchange rates (`data_model_positions_dictionary.md` §5.3). The same value as `pnl_pct` in `GET /positions/analyze`. A closed trade's `pnl_pct` (`GET /trades`) is measured differently, over the cost with fees and exchange rates |
| `grace_days_remaining` | `integer` when `grace_period = true`; `null` when `grace_period = false`. Derived server-side as `max(0, 10 - holding_days)` during the grace period. Represents the number of days remaining in the grace window. On day 10, `grace_period` becomes `false` and this field returns `null` — not `0`. Intended display format: `"Day {holding_days + 1} of 10"`. Always present in the response object. |
| `last_reviewed_at` | ISO-8601 timestamp \| `null`. `null` means the position has never been marked reviewed. Set by `PATCH /positions/{id}/mark-reviewed`. (v7.0 ST-15 BLG-FEAT-68) |
| `position_state` | `string`. One of `"GRACE"`, `"PROFITABLE"`, `"LOSING"`, `"EXIT ZONE"`, `"UNKNOWN"`. Server-computed lifecycle state, distinct from `display_status` — recalculated and persisted (with transition history) on each `GET /positions` call. `"UNKNOWN"` when required inputs (entry price, current price, entry date) are unavailable. After grace, `"LOSING"` when the native current price is at or below entry and `"PROFITABLE"` above it (`strategy_rules.md` §9; `"EXIT ZONE"` is a `"PROFITABLE"` position at or beyond entry + 2R). The entry compared is the native entry: `fill_price` for US positions, else `entry_price × fx_rate`, else `entry_price ×` the live rate (`live_fx_rate`) when `fx_rate` is NULL too, the same native entry `display_status` uses, so the two agree (v9.16 ST-17, BLG-BE-176). `"UNKNOWN"` (`missing_data`) only when `entry_price` itself is missing. Before v2.14.0 the implementation compared the GBP `entry_price` with the native price for US positions (ST-13, BLG-BE-149). (v7.10 ST-14 BLG-SPEC-103; v9.10 ST-11 BLG-SPEC-185; v9.12 ST-13 BLG-BE-149; v9.16 ST-17 BLG-BE-176) |
| `state_entered_at` | ISO-8601 timestamp \| `null`. Timestamp of the most recent transition into the current `position_state`. `null` only in the `position_state = "UNKNOWN"` fallback case. (v7.10 ST-14 BLG-SPEC-103) |
| `days_in_state` | `integer`. Whole days elapsed since `state_entered_at`. `0` on the day of transition or when `state_entered_at` is `null`. (v7.10 ST-14 BLG-SPEC-103) |
| `lifecycle_reason` | `string` \| `null`. Why the position is `"UNKNOWN"`: `"missing_data"` (no entry price, current price or entry date), also while a stock split waits for confirmation. `null` for every other state. (`"flat_after_grace"` was removed by v9.10 ST-11: §9 has no post-grace neutral zone.) While `grace_period` is true, `position_state` is `"GRACE"` whatever the price, using the same calendar-day rule as `grace_period`. (v9.10 ST-12 BLG-FE-196) |
| `atr_calculated_at` | ISO-8601 timestamp \| `null`. When `atr_value` was last freshly recomputed (not merely read from cache) — written by the on-load recompute path (`GET /positions/analyze`) and `POST /positions/nightly-stop-update`. `null` if never recomputed since this field was added. See `strategy_rules.md` §7.1. (v9.9 ST-01 BLG-BE-135) |
| `stop_calculated_at` | ISO-8601 timestamp \| `null`. When `current_trailing_stop`/`stop_price` was last recalculated against ATR (not the grace-period carry-over, which leaves this unchanged). `null` if never recomputed since this field was added. (v9.9 ST-01 BLG-BE-135) |
| `active_atr_multiplier` | `number` \| `null`. The ATR multiplier used to produce the current stop — `2` while profitable (tight trail), `5` while at a loss (wide stop), per `strategy_rules.md` §7.2. `null` during the grace period (no real recompute has run) or if never recomputed since this field was added. (v9.9 ST-01 BLG-BE-135) |
| `atr_source` | `string` \| `null`. Where `atr_value` came from: `"fetched"` (computed from market data), `"user"` (typed at entry) or `"fallback"` (no ATR could be fetched at entry, so 2% of the entry price was substituted). Written at entry and whenever a recompute freshly fetches ATR; a recompute that reuses the stored ATR leaves it unchanged. `null` for positions entered before DS-25 and not freshly recomputed since. (v9.10 ST-02 BLG-BE-139) |
| `stop_calculation_source` | `string` \| `null`. Which path last recalculated the stop against ATR: `"on_load"` (`GET /positions/analyze`) or `"nightly"` (`POST /positions/nightly-stop-update`). Set together with `stop_calculated_at`. `null` until the first post-grace recompute after DS-26. Both paths use the same fixed §11 parameters (ST-01 ruling (a)), so this records provenance, not a different formula. (v9.10 ST-01 BLG-BE-138) |
| `stop_frozen_reason` | `string` \| `null`. `"atr_unavailable"` when the last post-grace recompute (`GET /positions/analyze` or `POST /positions/nightly-stop-update`) kept the stored stop because no ATR was available; `null` otherwise. Cleared by the next post-grace recompute that has an ATR. Never set during grace, where the stop is frozen by rule (§6.3). An enum so later reasons need no new field. The Positions page shows "Stop frozen · ATR unavailable" when it is set and `grace_period` is false (`positions.md` §Frozen Stop Indicator). Stored in `positions.stop_frozen_reason` (DS-32). (v9.12 ST-15 BLG-FE-202) |
| `stop_last_moved_date` | `string` (`YYYY-MM-DD`) \| `null`. The UTC date of the recompute that last raised this position's stored stop under the §7.3 ratchet: `GET /positions/analyze` (including the 16:00 UTC snapshot) or `POST /positions/nightly-stop-update` (its `run_date`). Unchanged by a recompute that keeps the stop and by an in-grace or skipped position. `null` until the first move after DS-40. Read-only. The Dashboard Today list's Stops moved group reads it (`dashboard.md` §1B). Stored in `positions.stop_last_moved_date`. (v9.17 ST-09 BLG-BE-205) |
| `previous_stop` | `number` \| `null`. The stored stop, in the position's native currency, before the day's move recorded in `stop_last_moved_date`: the stop before the first raise on that UTC day, so a second raise the same day leaves it unchanged (80 → 85 at 16:00 then 85 → 90 at 22:30 returns `previous_stop` 80). Rounded to 2 dp. Pair it with `current_trailing_stop_native`, not the GBP `current_trailing_stop`. `null` until the first move. Read-only. Stored in `positions.previous_stop`. (v9.17 ST-09 BLG-BE-205) |
| `in_top_ranking` | `boolean` \| `null`. `true` when the ticker is in the stored ranking of the latest completed momentum run that measured its market's regime (`momentum_signal_runs`, `data_model.md` DS-39; v9.22 ST-41), otherwise `false`. `null` when no such run with the §8.4 settings has completed (`POST /signals/generate` with its defaults), or when the ranking could not be read (logged; the request still succeeds). UK tickers are matched with their `.L` suffix, as the ranking stores them. (v9.21 ST-01 BLG-FEAT-105) |
| `momentum_rank` | `integer` \| `null`. The holding's 1-based place in that ranking. `null` when it is not in it, or when `in_top_ranking` is `null`. Not displayed. (v9.21 ST-01) |
| `ranking_run_date` | `string` (`YYYY-MM-DD`) \| `null`. That run's date. `null` when `in_top_ranking` is `null`. (v9.21 ST-01) |
| `next_rebalance_date` | `string` (`YYYY-MM-DD`). The first day on or after today (UTC) that the month-end job (`POST /signals/rebalance-exit`) evaluates as the last trading day of the month, for the row's market. It uses the job's own test, on the market's exchange calendar (NYSE or London Stock Exchange), full-day holidays included (v2.31.0). The job often starts after midnight UTC, so a past month-end it has not evaluated yet, and still can (up to 7 days), stays here until it has. (v9.21 ST-01) A month-end before the position was opened is not shown (v2.31.5). |
| `trading_days_to_rebalance` | `integer`. The market's trading days after today up to and including `next_rebalance_date`, on the same calendar. `0` on the day itself, and while a past month-end is still to be evaluated. (v9.21 ST-01) |

> **Note:** For a summary view of open positions alongside portfolio totals, use `GET /portfolio`. This endpoint returns the full enriched position object including native prices, stop context, and journal fields; `GET /portfolio` returns a lighter position shape.

### Errors

Errors use the standard error envelope from **conventions.md**.

**Error example (401 — missing/invalid API key):**

```json
{
  "status": "error",
  "message": "Invalid or missing API key"
}
```

---

## POST /positions/nightly-stop-update

**Purpose** (v6.2 ST-01 BLG-FEAT-46)

Recomputes the trailing stop for every open position past the grace period using the profit-lock strategy logic and stores the result in the database.

**Grace period (`strategy_rules.md` §6.3 v1.15; ST-16, v9.11):** a position whose holding days (calendar days from `entry_date`) are below `GRACE_PERIOD_DAYS` (10) keeps its stored stop: the job does not recalculate or ratchet it and writes none of `current_stop`, `stop_calculated_at`, `active_atr_multiplier` or `stop_calculation_source`. It still refreshes `current_price`, `pnl`, `pnl_pct`, `holding_days` and `atr` (plus `atr_source` / `atr_calculated_at` when the ATR was freshly fetched), and reports the position as `{"ticker", "market", "status": "skipped", "reason": "grace period"}`, counted in `skipped`. Trailing starts on day 10 from the stored stop. A stop already raised during grace before v9.11 is kept, never lowered (§7.3). `GET /positions/analyze` uses the same grace test.

**Stored P&L (ST-39, BLG-BE-255, v9.22):** whenever the job stores a live price, during grace or after, it stores `pnl` and `pnl_pct` calculated from that price as `GET /positions` calculates them (the live exchange rate for US; costs are not included). The AI briefing and chat read the stored figures.

**No ATR (ST-15, BLG-FE-202, v9.12):** when no ATR can be fetched and none is stored, the position is reported as `{"ticker", "status": "skipped", "reason": "ATR unavailable"}` and its stop is kept. Past grace, the job writes only `stop_frozen_reason = "atr_unavailable"` for it (DS-32), so `GET /positions` can show the frozen-stop indicator. A recompute with an ATR writes `stop_frozen_reason = null`.

**Stop moves (ST-09, BLG-BE-205, v9.17):** when the stop the job stores is above a stored (non-null) stop by an amount visible at 2 dp (`round(stored_new, 2) > round(stored_before, 2)`), the same update writes `stop_last_moved_date` = this run's `run_date` (UTC) and `previous_stop` = the stored stop before the move (DS-40); if the position already moved earlier that UTC day (for example at the 16:00 snapshot), `previous_stop` is left at that day's first value. The result's `stop_moved` key predates ST-09 and compares the unrounded new and previous stops, so a rise hidden at 2 dp can report `stop_moved: true` with no move recorded. Otherwise neither is written, so both keep the last move. The result's own `previous_stop` key is the stop before *this run*, sent whether or not it moved; the `GET /positions` field of the same name is the stop before the *last recorded move*. If the columns cannot be added, the job still ratchets stops and records no move.

**Method & Path**

- `POST /positions/nightly-stop-update`

**Strategy constants (the fixed `strategy_rules.md` §11 values, read from `backend/strategy_parameters.py`, the same source `GET /positions/analyze` uses; ST-01, v9.10):**
- `INITIAL_ATR_MULT = 5` — wide stop when position is not in profit
- `PROFIT_ATR_MULT = 2` — tight stop when position is in profit
- `ATR_PERIOD = 14` — 14-day ATR

**Stop formula (`strategy_rules.md` §7.2):**
- Profitable: `new_stop = max(current_price − PROFIT_ATR_MULT × ATR, entry_price)`
- Losing or breakeven: `new_stop = current_price − INITIAL_ATR_MULT × ATR`

Both use the **current** price. The losing stop is not `entry − 5×ATR`; that is the §5 initial stop at entry, stored separately as `initial_stop`. To reproduce a displayed stop: take the position's `atr_value` and `active_atr_multiplier`, compute `current_price − multiplier × atr_value` (floored at entry when profitable), then take the max with the previous stop.

**Ratchet invariant (past grace):** `stored_stop = max(previous_stop, newly_calculated_stop)` — stop only ever moves up.

**Idempotency**

- Effectively idempotent by construction: the ratchet invariant above means a repeated call with the same market data recomputes the same `new_stop` and re-applies the same `max()`, so the stored value converges rather than drifting on double-submit.

### Request

No body required.

### Response (200)

```json
{
  "status": "ok",
  "data": {
    "run_date": "2026-06-24",
    "positions_processed": 2,
    "updated": 1,
    "skipped": 1,
    "results": [
      {
        "ticker": "NVDA",
        "market": "US",
        "status": "updated",
        "previous_stop": 545.00,
        "new_stop": 562.80,
        "stop_moved": true,
        "atr_mult": 2.0,
        "reason": "Profitable (tight 2x ATR)"
      },
      {
        "ticker": "VOD.L",
        "market": "UK",
        "status": "skipped",
        "reason": "grace period"
      }
    ],
    "splits": {
      "checked": 2,
      "detected": 0,
      "failed": [],
      "pending": [],
      "notices_caught_up": 0
    }
  }
}
```

*(v2.23.0, ST-27, BLG-BE-223)* Before the stop recompute, the run reads each open position's split history from Yahoo Finance and records any split effective after the entry date as pending (a split on the entry date is ignored: the position was bought post-split) (`strategy_rules.md` §9.1; `data_model.md` DS-42). `splits.pending` lists the new ones (`ticker`, `ratio`, `effective_date`); `splits.failed` the tickers whose lookup failed (never read as "no split"). A position with a pending split is `skipped` with reason `"split to confirm"`: its stop and ATR are not recalculated.

*(v2.25.0, ST-32, BLG-BE-231)* Each newly recorded split writes one `split_to_confirm` notification (`alerts_endpoints.md` v0.16). This run (and only this one of the four detection paths) then writes the notice for any split that was already pending and has none: one recorded before v9.19, or one whose first notice write failed. `splits.notices_caught_up` counts those (integer). The notice's unique index makes the catch-up a no-op for a split that already has its notice.

### Errors

Errors use the standard error envelope from **conventions.md**.

---

## POST /positions/risk-off-alerts

**Purpose** (v6.2 ST-05 BLG-FEAT-49)

Runs the nightly market-regime check and sets or clears the `risk_off_exit` flag on each open position based on whether its market index is below MA200.

**Method & Path**

- `POST /positions/risk-off-alerts`

**Logic:**
- `SPY < MA200` → set `risk_off_exit = true` for all open US positions
- `FTSE < MA200` → set `risk_off_exit = true` for all open UK positions
- Index recovers → clear `risk_off_exit = false` for the relevant market
- **Unknown regime (`strategy_rules.md` §8.2):** when no source could measure a market's index, its positions keep the flag they have. They count as neither flagged nor cleared.
- **Unconfirmed split:** a position with a detected split still to confirm is cleared, not flagged, in a risk-off market (`strategy_rules.md` §9.1). In an unknown market its flag is left as it is.
- **Market isolation:** US risk-off does not affect UK positions and vice versa.

### Request

No body required.

### Response (200)

```json
{
  "status": "ok",
  "data": {
    "run_date": "2026-06-24",
    "market_regime": { "spy_risk_on": true, "ftse_risk_on": false },
    "us_risk_off": false,
    "uk_risk_off": true,
    "us_regime_status": "risk_on",
    "uk_regime_status": "risk_off",
    "us_positions_flagged": 0,
    "us_positions_cleared": 2,
    "uk_positions_flagged": 1,
    "uk_positions_cleared": 0
  }
}
```

| Field | Notes |
|-------|-------|
| `market_regime.spy_risk_on`, `market_regime.ftse_risk_on` | `boolean` \| `null`. `null` when that market's regime is unknown. |
| `us_regime_status`, `uk_regime_status` | `"risk_on"`, `"risk_off"` or `"unknown"`. |
| `us_risk_off`, `uk_risk_off` | `true` only when the index was measured below its MA200. `false` covers both risk-on and unknown, so read `*_regime_status` to tell them apart. |
| `*_positions_flagged`, `*_positions_cleared` | Both are 0 for an unknown market. |

### Errors

Errors use the standard error envelope from **conventions.md**.

---

## GET /positions/analyze

**Purpose**

Runs deterministic daily monitoring logic across open positions and returns an action summary.

**Method & Path**

- `GET /positions/analyze`

**Side effects (persistent)**

This is a `GET`, but it is **not** read-only and should not be described as "safe to refresh". Each call, for every open position with a live price, writes `current_price`, `holding_days`, `pnl` and `pnl_pct`. Past grace, it also writes `current_stop`, `stop_calculated_at`, `active_atr_multiplier` and `stop_calculation_source` (`"on_load"`); when it raises a stored stop, `stop_last_moved_date` (today, UTC) and `previous_stop` (v9.17 ST-09, DS-40); and `stop_frozen_reason` (`"atr_unavailable"` when no ATR was available and the stop was kept, else `null`; v9.12 ST-15). For a post-grace position **without** a live price it writes nothing else, but still writes `stop_frozen_reason = "atr_unavailable"` when no ATR was available and the stop was kept (v9.16 ST-18, BLG-BE-177). During grace it writes no stop field: the stored stop is left exactly as it is (`strategy_rules.md` §6.3 v1.15; ST-16, v9.11 — before then the in-grace stop was rewritten, rounded to 2 dp). When the stored ATR is missing and a fresh one is fetched, it writes `atr`, `atr_calculated_at` and `atr_source`. The §7.3 ratchet makes the stop write irreversible: a stop raised by one call is never lowered by a later one, even if the price falls back. Repeated calls with unchanged market data converge on the same stored values. Calls made at different prices can each ratchet the stop higher.

### Request

No parameters.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "analysis_date": "2026-02-17",
  "market_regime": {
    "spy_risk_on": true,
    "ftse_risk_on": null,
    "spy_regime_status": "risk_on",
    "ftse_regime_status": "unknown",
    "spy_price": 580.00,
    "spy_ma200": 550.00,
    "ftse_price": null,
    "ftse_ma200": null,
    "spy_source": "yahoo_finance",
    "ftse_source": null,
    "date": "2026-02-17T16:00:00"
  },
  "live_fx_rate": 1.3650,
  "summary": {
    "total_value": 15000.00,
    "total_pnl": 1000.00,
    "exit_count": 0
  },
  "actions": [
    {
      "ticker": "NVDA",
      "action": "HOLD",
      "entry_price": 622.00,
      "current_price": 623.00,
      "shares": 10.5,
      "pnl": 2394.00,
      "pnl_pct": 3.7,
      "current_stop": 607.50,
      "holding_days": 14,
      "grace_period": false,
      "stop_reason": "Trailing (profitable)",
      "atr_unavailable": false
    },
    {
      "ticker": "AAPL",
      "action": "EXIT",
      "exit_reason": "Risk-Off Signal",
      "entry_price": 180.00,
      "current_price": 175.00,
      "shares": 20,
      "pnl": -100.00,
      "pnl_pct": -2.8,
      "current_stop": 171.00,
      "holding_days": 8,
      "grace_period": true,
      "stop_reason": "Market regime",
      "atr_unavailable": false
    }
  ]
}
```

#### Market regime fields

| Field | Notes |
|-------|-------|
| `spy_risk_on`, `ftse_risk_on` | `boolean` \| `null`. `null` when no source could measure the index. |
| `spy_regime_status`, `ftse_regime_status` | `"risk_on"`, `"risk_off"` or `"unknown"`. |
| `spy_price`, `spy_ma200`, `ftse_price`, `ftse_ma200` | `number` \| `null`. `null` when the regime is unknown. |
| `spy_source`, `ftse_source` | `string` \| `null`. `"yahoo_finance"` or, for SPY only, `"alpaca"`. `null` when the regime is unknown. |
| `date` | When the regime was measured. A result up to 5 minutes old can be returned. |

An unknown regime never triggers the risk-off exit (`strategy_rules.md` §8.2). The stop rules still apply.

#### Action fields

| Field | Notes |
|-------|-------|
| `atr_unavailable` | `boolean`. `true` when the position is past grace, has no stored ATR, and none could be fetched. The stored stop is then left unchanged (`stop_reason` `"ATR unavailable - stop unchanged"`) rather than moved to entry, so the missing ATR cannot itself create a stop-breach EXIT. A risk-off EXIT still applies. (v9.10 ST-02 BLG-BE-139) |

#### Action types

- `HOLD`: position healthy; no user action required.
- `EXIT`: exit recommended (stop hit, risk-off signal, or trailing stop triggered); user must confirm exit with their actual broker execution price.

### Errors

Errors use the standard error envelope from **conventions.md**.

---

## POST /positions/{position_id}/exit

**Purpose**

User-confirmed exit using actual broker execution details.

- Supports full exit (default) or partial exit (by specifying `shares`).
- **Exit price is always user-provided** — the backend never fetches a live price to use as the exit price.
- For **US** positions, `exit_fx_rate` is required.

**Method & Path**

- `POST /positions/{position_id}/exit`

**Idempotency**

- Mutating. *(v2.26.0, ST-21, BLG-BE-228)* With an `idempotency_key`, a repeat of a recorded request (same `shares` when given, same `exit_price` and, for a US exit, `exit_fx_rate` within one unit in the 4th decimal place, same `exit_date` when given, same `exit_reason` and `exit_note`) records nothing and returns the first exit's result with `already_recorded: true`, before any other validation. A request under a recorded key with different details returns `409` and records nothing. Without one, repeating the request records another exit, unless the first was a full exit (then `400 Position already closed`).
- The trade row, the position and cash are written in one transaction that locks the portfolio and position rows and re-checks the position under the lock. Two requests for the same position are recorded one after the other; one that read the position before the other committed gets `400 Position already closed` (full exit) or `409` (position changed). A failure anywhere writes nothing. Before v2.26.0 these were separate writes, and two submits 1.26 s apart recorded the INTC 2026-09-08 exit twice (`docs/ops/intc_duplicate_trade_history_20261215.md`).

### Request

#### Path parameters

- `position_id` (string, required): UUID of the position.

#### Body

```json
{
  "shares": 10.5,
  "exit_price": 920.00,
  "exit_date": "2026-02-17",
  "exit_reason": "Target Reached",
  "exit_fx_rate": 1.3650,
  "exit_note": "Hit target, took profits"
}
```

#### Required fields

- `exit_price` (number, min `0.01`): actual broker execution price.

#### Optional fields

- `shares` (number): shares to exit; default is all remaining shares.
- `exit_date` (string, `YYYY-MM-DD`): default is today (UTC).
- `exit_reason` (string): one of:
  - `Manual Exit` (default)
  - `Stop Loss Hit`
  - `Target Reached`
  - `Risk-Off Signal`
  - `Rebalance Exit` *(v2.27.0 — ST-28, BLG-SPEC-206: §8.4 Month-end rebalance exit, `data_model.md` DS-47)*
  - `Trailing Stop`
  - `Partial Profit Taking`
- `exit_fx_rate` (number): **required for US stocks**; ignored for UK stocks.
- `exit_note` (string, max 500): journal note. Empty string treated as `null`.
- `idempotency_key` (string, UUID): *(v2.26.0, ST-21)* the request key. The Exit dialog generates one each time it opens and sends it with every submit from that open, so a double click or a retry after a lost response is recorded once. Stored in `trade_history.idempotency_key` (unique, `data_model.md` DS-44). A value that is not a UUID returns `422`. A repeat for a position that has since closed by another exit returns `400 Position already closed`.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "ticker": "NVDA",
  "market": "US",
  "exit_price": 920.00,
  "shares": 10.5,
  "gross_proceeds": 9660.00,
  "exit_fees": 10.00,
  "fee_breakdown": {
    "commission": 5.00,
    "stamp_duty": 0.00,
    "fx_fee": 5.00
  },
  "net_proceeds": 9650.00,
  "realized_pnl": 3200.00,
  "realized_pnl_pct": 35.8,
  "new_cash_balance": 14650.00,
  "exit_fx_rate": 1.3650,
  "exit_date": "2026-02-17",
  "is_partial_exit": false,
  "remaining_shares": 0
}
```

`already_recorded` *(v2.26.0, ST-21)*: present and `true` only on a replay (a repeat `idempotency_key`). The replay is built from the recorded trade row (`exit_price`, `shares`, proceeds, fees, `realized_pnl`, `exit_fx_rate`, `exit_date`), with `fee_breakdown` recomputed from that row at today's fee settings, `new_cash_balance` the current cash, and `is_partial_exit`/`remaining_shares` the position's current remaining shares, split-adjusted as the positions list shows them (the same as the first response unless a split was confirmed in between). A replayed full US exit does not sync the paper account a second time.

### Validation rules & constraints

- `position_id` must identify an existing open position.
- `exit_price` must be greater than 0.
- If provided, `shares` must be > 0 and must not exceed position size.
- `exit_reason` must be one of the allowed values listed above, or omitted / `null` (stored as `Manual Exit`). Any other value, including an empty string or a legacy snake-case spelling, returns `400` with `detail` "exit_reason must be one of: Stop Loss Hit, Trailing Stop, Risk-Off Signal, Manual Exit, Target Reached, Partial Profit Taking." before anything is written. Enforced from v2.16.1 (ST-02, BLG-SPEC-186); the same list is a database CHECK constraint (`data_model.md` DS-34), and each value's `strategy_rules.md` §8 exit condition is in `data_model.md` §3 Exit Reason Values.
- For US positions, `exit_fx_rate` is required; the backend rejects requests without it.

### Side effects

- **Linked trade plan (v2.22.0, ST-11, BLG-BE-211):** on a **full** exit, every `active` trade plan linked to the position (`trade_plans.position_id`) moves to `closed`, as `data_model.md` §Trade Plan Lifecycle requires. The write is best-effort, like `POST /portfolio/position`'s link step: if it fails, the exit still succeeds and the response is unchanged. A **partial** exit leaves the plan `active`. A linked plan in any other status (`closed`, `abandoned`, or a status set by hand through `PUT /trade-plans/{id}`) is not changed. Each change writes a `trade_plan_audit_log` row with source `position-exit` and field `status`, so it can be told apart from a user's `post-entry-edit`. One plan's failed write does not stop the others. The response shape is unchanged.

### Errors

Errors use the standard error envelope from **conventions.md**. Each carries a `detail` string (v2.19.1, ST-10, BLG-BE-188; before this every service validation error returned `500`):

| Status | `detail` | Condition |
|--------|----------|-----------|
| `404` | `Position not found` | No position with this `position_id` |
| `404` | `Portfolio not found` | No portfolio exists |
| `400` | `Position already closed` | The position's status is `closed` |
| `400` | `Exit price must be greater than 0` | `exit_price` ≤ 0 |
| `400` | `Shares to exit must be greater than 0` | `shares` < 0 (omitted or `0` exits all shares) |
| `400` | `Insufficient shares. Position has <n> shares, exit requested <m>` | `shares` exceeds the position size |
| `400` | `FX rate is required for US stock exits. Please provide the GBP/USD rate from your broker statement.` | US position without a positive `exit_fx_rate` |
| `409` | `A stock split on this position is waiting for confirmation. Confirm the split on Positions first, so the exit is recorded in post-split shares and prices.` | *(v2.23.0, ST-27)* The position has a detected, unconfirmed split (`split_pending`) |
| `400` | `exit_reason must be one of: …` | Invalid `exit_reason` (see Validation rules) |
| `409` | `This position changed while the exit was being recorded. Reload Positions and check it before exiting again.` | *(v2.26.0, ST-21)* Another write changed the position's stored `shares`, `total_cost` or `fees_paid`, or a split was confirmed or detected, between this request reading it and taking the lock (e.g. a concurrent partial exit). A price or stop refresh does not count. Nothing was written |
| `409` | `An exit was already recorded from this dialog with different details. Reload Positions and check it before recording another exit.` | *(v2.26.0, ST-21)* `idempotency_key` already recorded an exit with different `shares`, `exit_price`, `exit_fx_rate` (US), `exit_date`, `exit_reason` or `exit_note`. Nothing was written. The Exit dialog keeps its key, so further confirms from that open are refused too |
| `422` | validation detail | *(v2.26.0, ST-21)* `idempotency_key` is not a UUID |

---

## PATCH /positions/{position_id}/note

**Purpose**

Update entry and/or exit notes for a position. Works for both open and closed positions.

**Method & Path**

- `PATCH /positions/{position_id}/note`

**Idempotency**

- Mutating. Replaces provided fields with submitted values.

### Request

#### Path parameters

- `position_id` (string, required): UUID of the position.

#### Body

```json
{
  "entry_note": "Updated reasoning after analysis",
  "exit_note": "Hit target, took profits"
}
```

#### Fields

- `entry_note` (string or `null`, max 500): set `null` to clear.
- `exit_note` (string or `null`, max 500): set `null` to clear.

**At least one field is required.**

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "ticker": "NVDA",
  "entry_note": "Updated reasoning after analysis",
  "exit_note": "Hit target, took profits",
  "updated_at": "2026-02-17T10:30:00Z"
}
```

### Validation rules & constraints

- At least one of `entry_note` or `exit_note` must be provided.
- Notes must not exceed 500 characters.
- Empty string `""` is treated as `null`.

### Errors

Errors use the standard error envelope from **conventions.md**.

- `400` No fields provided
- `400` Note exceeds 500 characters
- `404` Position not found

---

## PATCH /positions/{position_id}/tags

**Purpose**

Replace all tags for a position. Works for both open and closed positions.

**Method & Path**

- `PATCH /positions/{position_id}/tags`

**Idempotency**

- Mutating. Replaces the full tag set with the provided array.

### Request

#### Path parameters

- `position_id` (string, required): UUID of the position.

#### Body

```json
{
  "tags": ["momentum", "breakout", "winner"]
}
```

#### Fields

- `tags` (array, required): pass an empty array `[]` to clear all tags.

#### Tag rules

- Lowercase letters, numbers, hyphens only
- Regex: `^[a-z0-9-]+$`
- Max 20 characters per tag
- Max 10 tags per position

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "ticker": "NVDA",
  "tags": ["momentum", "breakout", "winner"],
  "updated_at": "2026-02-17T10:30:00Z"
}
```

### Validation rules & constraints

- Tags must meet the formatting requirements above.
- Each tag max 20 characters.
- No more than 10 tags per position.
- The submitted array replaces all existing tags.

### Errors

Errors use the standard error envelope from **conventions.md**.

- `400` Invalid tag format
- `400` Tag exceeds 20 characters
- `400` More than 10 tags
- `404` Position not found

---

## GET /positions/tags

**Purpose**

Retrieve all unique tags used across positions (for UI autocomplete and tag filter suggestions).

**Method & Path**

- `GET /positions/tags`

**Idempotency**

- Safe to refresh.

### Request

No parameters.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "tags": ["breakout", "momentum", "winner", "loser", "earnings"],
  "total_positions": 42,
  "positions_with_tags": 38
}
```

#### Field notes

- `tags` is sorted alphabetically (case-insensitive).
- Returns tags from both open and closed positions.
- `total_positions` includes open and closed positions.
- Returns an empty array if no tags exist.

### Errors

Errors use the standard error envelope from **conventions.md**.

---

## GET /positions/search/tags

**Purpose**

Search open and closed positions by one or more tags. Returns all positions that match **any** of the provided tags (OR match, not AND).

**Method & Path**

- `GET /positions/search/tags`

**Idempotency**

- Safe to repeat (read-only).

### Request

#### Query Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `tags` | string | Yes | Comma-separated list of tags to search for. Example: `momentum,breakout`. Each tag is matched case-insensitively. At least one tag is required. |

#### Example

```
GET /positions/search/tags?tags=momentum,breakout
```

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

Array of matching position objects. Each position object follows the same shape as positions returned by `GET /positions`. The server's own stock-split fields (`split_original`, `split_factors`, `split_adjustments`, `split_pending`) are not returned *(ST-58, v9.23)*.

```json
{
  "status": "ok",
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "ticker": "AAPL",
      "tags": ["momentum", "breakout"]
    }
  ]
}
```

#### Matching rules

- Positions are matched if any tag in the request matches any tag on the position (OR semantics).
- Tag matching is case-insensitive.
- Both open and closed positions are searched.
- Returns an empty array if no positions match (not an error).

### Errors

Errors use the standard error envelope from **conventions.md**.

| HTTP Status | Condition |
|-------------|-----------|
| `400` | `tags` query parameter is missing or empty after parsing |
| `500` | Internal server error |

---

## GET /positions/compliance

**Purpose**

Returns ATR-based strategy compliance flags for all open positions. Supports the Strategy Compliance Panel on the Positions page (Table View only).

**Scope constraint (§13.3):** Display-only. No automated notification, alert, or action is generated by this endpoint or the panel that consumes it. Strategy Rules & System Intent Owner DoQ sign-off required at delivery verification (SPS=4).

**Method & Path**

- `GET /positions/compliance`

**Idempotency**

- Safe to repeat (read-only).

### Request

No parameters.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "overall_status": "Compliant",
  "compliant_count": 3,
  "total_count": 3,
  "positions": [
    {
      "position_id": "550e8400-e29b-41d4-a716-446655440000",
      "ticker": "AAPL",
      "market": "US",
      "stop_compliant": true,
      "stop_age_days": 5,
      "size_compliant": true
    }
  ]
}
```

#### Field notes

**Top-level:**

| Field | Type | Notes |
|-------|------|-------|
| `overall_status` | string | `"Compliant"` / `"Needs Attention"` / `"Review Required"`. Derived from per-position flags (see logic below). |
| `compliant_count` | integer | Number of positions where all assessable flags are `true`. |
| `total_count` | integer | Total open positions assessed. |
| `positions` | array | Per-position compliance records. |

**Per-position:**

| Field | Type | Notes |
|-------|------|-------|
| `position_id` | string (UUID) | Matches the `id` field in `GET /positions`. |
| `ticker` | string | Display ticker (no `.L` suffix for UK stocks). |
| `market` | string | `"UK"` or `"US"`. |
| `stop_compliant` | boolean \| null | `true` if `(native entry − current_stop) / atr ≤ 2.5`, where the native entry is `entry_price` for UK and `fill_price` for US (else `entry_price` × `fx_rate`, else × the live rate). `false` if stop is missing or too wide. `null` if position is in grace period (stop not yet active) or ATR is unavailable. |
| `stop_age_days` | integer \| null | Approximate days since the stop was last set. `null` for grace-period positions. Note: this is a conservative approximation using `holding_days` as the positions table does not record a dedicated `stop_updated_at` timestamp. |
| `size_compliant` | boolean \| null | `true` if initial risk amount (native stop distance × shares, converted to GBP at the position's `fx_rate`, or the live rate when it is NULL) is within `risk_percent` of portfolio value × 1.10 tolerance. `null` if no portfolio snapshot is available or risk data is insufficient. |

**`overall_status` derivation:**

| Condition | Value |
|-----------|-------|
| All positions fully compliant (all assessable flags `true`) | `"Compliant"` |
| Some non-compliant positions (< 50% of total) | `"Needs Attention"` |
| Many non-compliant positions (≥ 50% of total) | `"Review Required"` |
| No open positions | `"Compliant"` |

### Errors

Errors use the standard error envelope from **conventions.md**.

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Portfolio not found |
| `500` | Internal server error |

---

## GET /positions/stop-freshness

**Added:** v2.17.0 (ST-10, EPIC-02, v9.13, BLG-SPEC-188)

**Purpose**

Report how recently open-position stops were recalculated (`strategy_rules.md` §7.1): the median and maximum age of `positions.stop_calculated_at` (DS-22) across open positions. Read by System Status's Stop Freshness panel (`system_status.md` v1.3). Definition: `metrics_definitions.md` §Stop Freshness.

**Method & Path**

- `GET /positions/stop-freshness`

**Idempotency**

- Safe to refresh. Read-only; reading the age changes no stop (§13 display only).

### Request

No parameters.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "as_of": "2026-10-17T09:00:00+00:00",
  "open_positions": 5,
  "recalculated_positions": 4,
  "never_recalculated": 1,
  "median_age_hours": 18.4,
  "max_age_hours": 78.0,
  "oldest_ticker": "AAPL",
  "oldest_stop_calculated_at": "2026-10-14T03:00:00+00:00"
}
```

#### Field notes

- `as_of` is the server's UTC time when the ages were computed; every age is `as_of − stop_calculated_at`, in hours, rounded to 2 dp.
- `recalculated_positions` counts open positions with a non-NULL `stop_calculated_at`. `never_recalculated` = `open_positions − recalculated_positions`.
- Positions with a NULL `stop_calculated_at` are excluded from `median_age_hours` and `max_age_hours`.
- `median_age_hours` is the median of the ages (the mean of the two middle ages for an even count).
- `oldest_ticker` / `oldest_stop_calculated_at` identify the position behind `max_age_hours`.
- With no open positions, or none recalculated, the four age fields are `null` and the counts are still returned.

### Errors

Errors use the standard error envelope from **conventions.md**.

| Status | When |
|--------|------|
| `500` | The positions query failed. System Status shows "Stop freshness unavailable." |

---

## GET /positions/{position_id}

**Added:** v3.3 (Arc 3 — IT-01)
**Spec:** `backend/services/position_lifecycle_service.py`, `docs/reference/openapi.yaml`

Returns a single open position by ID with live prices and lifecycle state fields.

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

### Response (200 OK)

Returns the position object enriched with live price data and Arc 3 lifecycle fields:

| Field | Type | Notes |
|-------|------|-------|
| `id` | string | Position UUID |
| `ticker` | string | Display ticker (no `.L` suffix for UK) |
| `market` | string | `"UK"` or `"US"` |
| `position_state` | string \| null | Arc 3 state: `EXIT ZONE`, `PROFITABLE`, `LOSING`, `GRACE`, `UNKNOWN` |
| `state_entered_at` | string \| null | ISO 8601 timestamp when current state was entered |
| `days_in_state` | integer \| null | Calendar days in current state (whole days since `state_entered_at`) |
| `lifecycle_reason` | string \| null | `missing_data` when `position_state` is `UNKNOWN`, otherwise `null`. See `GET /positions` field notes. (v9.10 ST-12; ST-11) |
| `current_price` | number | Live price in GBP |
| `pnl` | number | Unrealised P&L in GBP |
| `pnl_percent` | number | P&L as percentage |

### Errors

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Position not found |
| `500` | Internal server error |

---

## POST /positions/{position_id}/split-adjustment/confirm

**Added:** v2.23.0 (ST-27, EPIC-05, v9.18, BLG-BE-223)
**Spec:** `claude/strategy/strategy_rules.md` §9.1, `docs/specs/data_model.md` DS-42, `docs/specs/frontend/pages/positions.md` §Split Detected State, `backend/services/split_service.py`

Applies the position's detected, unconfirmed stock split (`split_pending` on `GET /positions`). Quantity × ratio; entry price, initial stop and trailing stop ÷ ratio; ATR ÷ ratio until the next recalculation from split-adjusted history; per-share risk ÷ ratio, so cost, currency risk and R are unchanged. The stored entry fields are not edited: the adjustment row records the confirmation and the share counts, and readers apply it (`data_model.md` DS-42). The live fields `current_stop`, `previous_stop`, `atr` and `current_price` (none of which is written while the split is pending) are rescaled in the same transaction, so the §7.3 ratchet continues in post-split units. This is a unit change, not a stop movement.

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

### Request Body (optional)

```json
{ "shares": 10 }
```

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `shares` | number | Only when quantity × ratio is not whole | The post-split share count from the broker. Must be within 1 share of quantity × ratio. When the result is whole, omit it or send that exact value. Entry and stops are still ÷ ratio, so the cost becomes `shares` × the adjusted entry (cash in lieu) |

### Response (200 OK)

```json
{
  "status": "ok",
  "data": {
    "position_id": "<uuid>",
    "ticker": "MU",
    "ratio": 2.0,
    "ratio_label": "2:1",
    "effective_date": "2026-11-20",
    "shares_before": 10.0,
    "shares_after": 20.0,
    "entry_price": 100.0,
    "initial_stop": 90.0,
    "current_stop": 90.0
  }
}
```

`entry_price` is the native entry after the split; `initial_stop` and `current_stop` are native.

### Errors

| HTTP Status | `detail` | Condition |
|-------------|----------|-----------|
| `400` | `Quantity × ratio is <x>, not a whole number: enter the post-split share count your broker shows.` | Non-whole result and no `shares` |
| `400` | `The post-split share count must be within 1 share of <x> (quantity × ratio).` | `shares` too far from quantity × ratio |
| `400` | `Quantity × ratio is <n>; a different share count is only accepted when the result is not a whole number.` | Whole result and a different `shares` |
| `400` | `shares must be greater than 0` | `shares` ≤ 0 |
| `409` | `This position has no split to confirm` / `Position not found or not open` / `This split was already confirmed` | Nothing pending (also a repeat request) |
| `500` | Internal server error | |

---

## POST /positions/{position_id}/refresh-state

**Added:** v3.3 (Arc 3 — IT-01)
**Spec:** `backend/services/position_lifecycle_service.py`, `docs/reference/openapi.yaml`

Explicitly recalculates and persists the Arc 3 lifecycle state for a position.

### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

### Response (200 OK)

```json
{
  "status": "ok",
  "data": {
    "position_id": "<uuid>",
    "position_state": "GRACE",
    "state_entered_at": "2026-05-10T00:00:00",
    "days_in_state": 2
  }
}
```

### Errors

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Position not found |
| `500` | Internal server error |

---

## GET /positions/{position_id}/compliance-recheck

**Added:** v6.9 (ST-01, BLG-FEAT-64)

**Purpose**

Re-applies the 5 existing SI-01 pre-entry deterministic rule checks against an open
position's **current** state (current regime, current signal conditions, current
heat/sizing) rather than its entry-time snapshot. Manual, on-demand, single-position
check — does not replace or duplicate SI-02 (drift detection), which remains a
separate gated capability.

**Scope constraint (§13):** Display-only. Pure re-application of the existing
deterministic rule set — no new statistical model, scoring, or prediction. No
automated action (exit, alert, notification) is triggered. On-demand only — no
polling or background job. Strategy Rules & System Intent Owner DoQ sign-off
required at delivery verification.

**Method & Path**

- `GET /positions/{position_id}/compliance-recheck`

**Idempotency**

- Safe to repeat (read-only). Reflects current conditions at time of call.

### Request

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "overall_status": "fail",
  "checks": [
    { "rule_key": "regime_gate", "status": "pass", "detail": "US market is Risk-On (SPY above 200-day MA)" },
    { "rule_key": "cash_constraint", "status": "fail", "detail": "Estimated cost £2,150.00 exceeds available cash £500.00" },
    { "rule_key": "sector_concentration", "status": "warn", "detail": "Current Energy sector allocation 34.2% exceeds 30.0% advisory limit" },
    { "rule_key": "earnings_proximity", "status": "pass", "detail": "Next earnings 2026-08-01 (22 days) — outside 5-day proximity window" },
    { "rule_key": "sizing_validity", "status": "pass", "detail": "Stop distance 15.0 is valid (entry 215.0, stop 200.0)" }
  ]
}
```

#### Field notes

| Field | Notes |
|-------|-------|
| `overall_status` | `"pass"` / `"warn"` / `"fail"`. Aggregated fail > warn > pass across the 5 checks; `skipped` checks excluded from aggregation (same aggregation rule as `GET /portfolio/pre-entry-validation`). |
| `checks` | Array of exactly 5 entries — the same rule keys as `strategy_rules.md` §4.2: `regime_gate`, `cash_constraint`, `sector_concentration`, `earnings_proximity`, `sizing_validity`. |
| `checks[].rule_key` | One of the 5 canonical SI-01 rule keys above. |
| `checks[].status` | `"pass"` / `"warn"` / `"fail"` / `"skipped"` (skipped when required data is unavailable, e.g. no live price). |
| `checks[].detail` | Human-readable explanation, matching the phrasing convention of `GET /portfolio/pre-entry-validation`. |

**Current-state adaptation notes:**
- `sizing_validity` uses the position's current effective stop (trailing stop if set, else the entry-time initial stop) against its original entry price — reflecting current risk state, not the entry-time snapshot.
- `sector_concentration` excludes the position being rechecked from the baseline sector-value sum before adding back its own live-priced contribution, avoiding the double-count that a literal reuse of the prospective-entry formula would produce for an already-open position.
- `cash_constraint` and `regime_gate` re-run unmodified — they reflect current market/cash conditions regardless of whether the position is new or already open.

### Errors

Errors use the standard error envelope from **conventions.md**.

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Position not found, or position is not open |
| `500` | Internal server error |

---

## GET /positions/{position_id}/gap-risk

**Added:** v6.9 (ST-02, BLG-FEAT-65)

**Purpose**

Returns the overnight/weekend gap risk flag for a single open position, combining
the DS-04 earnings calendar with historical OHLCV gap statistics. Governed by
`docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md`
(CONDITIONAL) and its v9.10 addendum.

**Scope constraint (§13):** Display-only. Surfaces a known calendar event (earnings
date) and a historical statistic (average gap magnitude) — does not predict gap
direction or magnitude for the upcoming event. No automated action is triggered.
Strategy Rules & System Intent Owner DoQ sign-off required at delivery verification.

**Implementation note:** The story anticipated a `gap_risk` field on the existing
`GET /positions` response; a dedicated per-position endpoint was used instead
(pre-authorised alternative per the story notes) because the historical-OHLCV
lookup is too slow to run inline for every open position on every list load. This
mirrors the existing per-ticker `GET /earnings/{ticker}` pattern already used by
the Positions page Earnings column, and the Alerts column already defines an
independent per-cell loading state, so a lazily-fetched endpoint fits the
documented UX without slowing the bulk list.

**Method & Path**

- `GET /positions/{position_id}/gap-risk`

**Idempotency**

- Safe to repeat (read-only).

### Request

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "flagged": true,
  "reasons": ["earnings"],
  "avg_gap_pct": 2.3,
  "event_count": 14,
  "insufficient_history": false,
  "data_status": "ok"
}
```

#### Field notes

| Field | Notes |
|-------|-------|
| `flagged` | `boolean`. `true` when the position is a US position and its next earnings date falls after the US market date and on or before the next NYSE session. Always `false` for a UK position. (v9.10 ST-13/ST-14; v9.12 ST-14) |
| `reasons` | Array: `["earnings"]` when `flagged = true`, empty otherwise. (`weekend_hold` was removed in v9.10 ST-14, BLG-BE-136.) |
| `avg_gap_pct` | `float \| null`. Historical average gap magnitude for the ticker: the weekend gap (consecutive sessions with one or more non-session days between them: Friday close to Monday open, and any holiday or closure) when the next NYSE session follows a non-session day (a Friday to Sunday view, or a Thursday view before Good Friday), the overnight gap otherwise. Sessions are the ST-14 NYSE calendar (`backend/services/us_market_calendar.py`). `null` when `insufficient_history = true`. *(v2.19.2, ST-22, BLG-BE-174: previously a gap counted as a weekend gap only when more than 3 calendar days apart, which left every ordinary Friday-to-Monday gap in the overnight set, and the statistic was picked by weekday alone.)* |
| `event_count` | `integer`. Number of historical gap events used to compute `avg_gap_pct`. |
| `insufficient_history` | `boolean`. `true` when fewer than the backend-defined minimum event count (currently 10) is available. The flag is still shown when `true` — insufficient history does not suppress the flag, only the numeric average. |
| `data_status` | `"ok" \| "unavailable"`. *(v2.24.0, ST-33, BLG-FE-294)* The earnings input's `data_status` from `GET /earnings/{ticker}`. `"unavailable"`: the earnings lookup failed (Yahoo error, throttled answer or no free lookup slot), so `flagged` is `false` and the frontend shows a muted "Earnings: unknown", never the GAP RISK badge or its wording. It is missing data, not a trigger (§13 review Binding Conditions 1–7 unchanged). `"ok"` otherwise, including a UK position, for which no lookup is made. |

**Determinism note (v9.10, ST-13 ruling; revised v2.15.0, ST-14 — Revised Ruling 3, `ESC-EXEC-20261013-07`):** "Today" is the current US market date (America/New_York), so a request at 02:00 UTC uses the previous US day. "Before the position's next trading session" is `days_until` in `[1, d]`, where `days_until` is the earnings date minus that US date (computed by this endpoint, not taken from `GET /earnings/{ticker}`'s server-date `days_until_earnings`) and `d` is the calendar days to the next NYSE session. Weekends, NYSE full-closure holidays and a dated in-code list of one-off closures are not sessions; early-close days are. A Friday view therefore flags Monday earnings, or Tuesday's when Monday is a holiday. The calendar is computed in code from fixed rules (`backend/services/us_market_calendar.py`), with no network call; unannounced closures are not anticipated, and an unlisted closure can only shorten the window. Last checked against the NYSE's published 2026–2027 schedule on 2026-10-13. Day 0 (earnings today) is not flagged: a before-open release has already gapped, and the upstream earnings data does not reliably say whether a release is before the open or after the close. The previous session's view already flagged that date. The trigger applies to `market = "US"` only, matching `strategy_rules.md` §4.2.3; no earnings lookup is made for a UK position. All of this is computed server-side; the frontend renders the flag as returned.

### Errors

Errors use the standard error envelope from **conventions.md**.

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Position not found |
| `500` | Internal server error |

---

## PATCH /positions/{position_id}/mark-reviewed

**Added:** v7.0 (ST-15, BLG-FEAT-68)

**Purpose**

Sets `last_reviewed_at = NOW()` for the given position — the confirm action for the
position review cadence nudge (§Last Reviewed Column, `positions.md`).

**Scope constraint (§13):** Display-only. No automated action beyond the explicit
user-triggered timestamp update. No recommendation, no directional signal.

**Method & Path**

- `PATCH /positions/{position_id}/mark-reviewed`

**Idempotency**

- Mutating, but idempotent in effect — repeat calls simply reset `last_reviewed_at`
  to a later `NOW()`. No confirmation modal on the frontend; low-stakes, reversible
  in spirit (the flag re-fires again after the threshold naturally re-elapses).

### Request

#### Path Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `position_id` | string (UUID) | Yes | Position identifier |

No body.

### Response (200)

Response uses the standard success envelope from **conventions.md**.

#### `data` schema

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "last_reviewed_at": "2026-07-13T10:00:00+00:00"
}
```

### Errors

Errors use the standard error envelope from **conventions.md**.

| HTTP Status | Condition |
|-------------|-----------|
| `404` | Position not found |
| `500` | Internal server error |
