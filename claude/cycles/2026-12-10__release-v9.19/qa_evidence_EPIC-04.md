Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-14

# QA Evidence — EPIC-04: Data Retention, Discoverability and Production Operations

**EPIC:** EPIC-04 — Data Retention, Discoverability and Production Operations
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** pending EPIC consolidation

## Story Evidence

### Confirm the v9.18 tables exist on production after deploy (ST-30, BLG-OPS-224)

**Production read (Human-Delegation, done before execution opened):** on **2026-12-10**, after `plan release v9.19` (PR #2317) sealed, the user (Infrastructure & Operations Owner) ran read-only queries on **production** and shared the output in session:

- `position_split_adjustments` (DS-42, `data_model.md` §DS-42): all 9 DS-42 columns present with matching types; indexes `position_split_adjustments_pkey`, `position_split_adjustments_position_id_effective_date_key` (DS-42's `UNIQUE (position_id, effective_date)`) and `idx_position_split_adjustments_position_id`.
- `loop_events` (DS-43, `data_model.md` §DS-43): **absent** at the first query. The user then **ran the DS-43 Up Migration on production** and re-checked: `loop_events_pkey` (`id`) and `idx_loop_events_type_created` (`event_type, created_at`) present, covering all 3 DS-43 columns.

**Result:** both v9.18 tables exist on production with their DS-42/DS-43 columns. v9.18's DS-43 production migration step (ST-17's Human-Delegation at deploy) is done, run by the user on 2026-12-10. The closed v9.18 cycle's `delegation_log.md` is not edited (restated AC). `BLG-OPS-224` is bannered ✅ COMPLETE in the ST-30 commit, under the plan-authorised named-file rule (`execution_prompt.md` §7 case (b); sealed `stage4_backlog_slice.md#ST-30` AC 2).

**Evidence form:** the user's in-session output (2026-12-10); recorded the same day in the engine's session memory and transcribed here on 2026-12-14. No query was run by the engine: the execution environment reaches only staging.

### Stop the weekly market-data volume check timing out on the production report (ST-29, BLG-OPS-223)

**Cause, from the run logs (read before choosing the fix):** the two failed scheduled runs (43925655395, 2026-11-16; 45254364709, 2026-11-23) hit the script's 60 s read timeout on the report call. The two scheduled runs that passed took about 59 s (46511636303, 2026-11-30) and 49 s (47924184871, 2026-12-07) from step start to result, so the check was still at the timeout's edge. `api_call_log` holds about 6,255 rows a week, read through `idx_acl_service_called_at`.

**Fix (commit `3a844890`):** `scripts/check_market_data_volume.py` wakes the API with `GET /health` before the report (3 attempts of 60 s, retried on a timeout, a connection error or a 502/503/504 from Render's proxy; never raises), calls the report with a 120 s timeout, and prints the duration of each warm-up attempt and of the report call. The workflow's timeout is 10 minutes. The `/code-review` (high) finding, that a proxy 5xx counted as awake, was fixed before the commit.

**Completing run (AC 1, AC 2):** `workflow_dispatch` run **49287182058** on `exec/2026-12-10__release-v9.19/EPIC-04` at `3a844890`, against production, 2026-12-14T12:33Z, concluded **success**. Its log:
- `[INFO] warm-up GET /health attempt 1/3: HTTP 200 in 0.8 s`
- `[INFO] report call GET /ops/api-call-attribution?window=weekly: HTTP 200 in 0.7 s`
- then a real §5 exceedance: Yahoo failures 286 vs baseline 21 (and all sources, failures 286 vs 21). The Telegram advisory was sent (message 1970).

**What the timings show:** with the instance already awake, the report including its query took 0.7 s, so the query is not the cause; the 49–60 s on the scheduled runs was the instance waking. This run did not itself meet a cold start (`/health` answered in 0.8 s), so the warm-up's behaviour on a cold instance will first show in a scheduled Monday run's log; the logged durations make that visible.

**Out-of-scope finding filed:** `BLG-OPS-226` (P2): find why Yahoo failures rose to 286 a week, 13 times the §4 baseline.
