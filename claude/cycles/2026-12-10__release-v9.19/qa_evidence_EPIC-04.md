Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-14

# QA Evidence — EPIC-04: Data Retention, Discoverability and Production Operations

**EPIC:** EPIC-04 — Data Retention, Discoverability and Production Operations
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** `tests/test_public_noindex.py`, `tests/test_market_data_volume_check.py`; production reads and a production `workflow_dispatch` run for ST-29 to ST-31; document inspection for ST-27/ST-28

## Story Evidence

### Confirm the v9.18 tables exist on production after deploy

**Story:** ST-30 (BLG-OPS-224)

**Production read (Human-Delegation, done before execution opened):** on **2026-12-10**, after `plan release v9.19` (PR #2317) sealed, the user (Infrastructure & Operations Owner) ran read-only queries on **production** and shared the output in session:

- `position_split_adjustments` (DS-42, `data_model.md` §DS-42): all 9 DS-42 columns present with matching types; indexes `position_split_adjustments_pkey`, `position_split_adjustments_position_id_effective_date_key` (DS-42's `UNIQUE (position_id, effective_date)`) and `idx_position_split_adjustments_position_id`.
- `loop_events` (DS-43, `data_model.md` §DS-43): **absent** at the first query. The user then **ran the DS-43 Up Migration on production** and re-checked: `loop_events_pkey` (`id`) and `idx_loop_events_type_created` (`event_type, created_at`) present, covering all 3 DS-43 columns.

**Result:** both v9.18 tables exist on production with their DS-42/DS-43 columns. v9.18's DS-43 production migration step (ST-17's Human-Delegation at deploy) is done, run by the user on 2026-12-10. The closed v9.18 cycle's `delegation_log.md` is not edited (restated AC). `BLG-OPS-224` is bannered ✅ COMPLETE in the ST-30 commit, under the plan-authorised named-file rule (`execution_prompt.md` §7 case (b); sealed `stage4_backlog_slice.md#ST-30` AC 2).

**Evidence form:** the user's in-session output (2026-12-10); recorded the same day in the engine's session memory and transcribed here on 2026-12-14. No query was run by the engine: the execution environment reaches only staging.

### Stop the weekly market-data volume check timing out on the production report

**Story:** ST-29 (BLG-OPS-223)

**Cause, from the run logs (read before choosing the fix):** the two failed scheduled runs (43925655395, 2026-11-16; 45254364709, 2026-11-23) hit the script's 60 s read timeout on the report call. The two scheduled runs that passed took about 59 s (46511636303, 2026-11-30) and 49 s (47924184871, 2026-12-07) from step start to result, so the check was still at the timeout's edge. `api_call_log` holds about 6,255 rows a week, read through `idx_acl_service_called_at`.

**Fix (commit `3a844890`):** `scripts/check_market_data_volume.py` wakes the API with `GET /health` before the report (3 attempts of 60 s, retried on a timeout, a connection error or a 502/503/504 from Render's proxy; never raises), calls the report with a 120 s timeout, and prints the duration of each warm-up attempt and of the report call. The workflow's timeout is 10 minutes. The `/code-review` (high) finding, that a proxy 5xx counted as awake, was fixed before the commit.

**Completing run (AC 1, AC 2):** `workflow_dispatch` run **49287182058** on `exec/2026-12-10__release-v9.19/EPIC-04` at `3a844890`, against production, 2026-12-14T12:33Z, concluded **success**. Its log:
- `[INFO] warm-up GET /health attempt 1/3: HTTP 200 in 0.8 s`
- `[INFO] report call GET /ops/api-call-attribution?window=weekly: HTTP 200 in 0.7 s`
- then a real §5 exceedance: Yahoo failures 286 vs baseline 21 (and all sources, failures 286 vs 21). The Telegram advisory was sent (message 1970).

**What the timings show:** with the instance already awake, the report including its query took 0.7 s, so the query is not the cause; the 49–60 s on the scheduled runs was the instance waking. This run did not itself meet a cold start (`/health` answered in 0.8 s), so the warm-up's behaviour on a cold instance will first show in a scheduled Monday run's log; the logged durations make that visible.

**Hosting plan, confirmed after the commit (2026-12-14):** the user confirmed production runs on Render's **free** plan, not the Starter plan several `docs/ops/` documents state. A free instance sleeps after 15 minutes without traffic, which fits the slow runs: the health polls before them were 66, 434, 516 and 331 minutes apart (`health-check-alert.yml` is scheduled every 15 minutes but ran a median of about 118 minutes apart over its last 1,000 runs). The dispatch run above found the instance awake although the last health poll was 761 minutes earlier, so an idle gap alone does not prove a sleeping instance; the Monday runs' logged warm-up durations will settle it. The wrong plan in the docs and the wake-up rule for scheduled jobs are filed as `BLG-OPS-227` (P2).

**Out-of-scope finding filed:** `BLG-OPS-226` (P2): find why Yahoo failures rose to 286 a week, 13 times the §4 baseline.

### Populate the cost-by-feature-area report with a full month of production data

**Story:** ST-31 (BLG-OPS-201)

**Production read (AC 1):** the story was blocked on 2026-12-14 for a production read (`DEL-20261214-01`). In session the same day, the user (Infrastructure & Operations Owner) connected the Supabase MCP server to Claude Code in read-only mode: local scope (`~/.claude.json`, not the repo), production project only, `read_only=true`, and only the `database`, `debugging` and `docs` tools. The engine then ran the script's two read-only queries for November 2026 in UTC, each visible to the user in session as it ran:

- `claude_audit_log` grouped by endpoint: 2 rows (`POST /trade-plans/generate-plan` 2 calls, $0.003449; `POST /trades/{trade_id}/debrief` 10 calls, $0.009833).
- `api_call_log` grouped by feature and service, filtered to the 7 `PROVIDER_SERVICES`: 33 rows, 26,040 calls, 858 failed.

The rows were passed through `scripts/cost_by_feature_area.py`'s own `partition()` and `render_markdown()`, with `UNIT_COST_USD` from `backend/utils/api_attribution.py` and `--render-monthly-usd 0` (free plan). The printed table is recorded in `docs/ops/cost_by_feature_area.md` §6 (v1.1) under 2026-11, with the data date 2026-12-14.

**Result:** November 2026 cost $0.01 in total (12 Claude calls); screener 47.3% and core CRUD 52.6% of work units; nothing unattributed. Three Yahoo-backed routes make 762 of the 858 failures, noted in §6 as the first place to look for `BLG-OPS-226`. §3–§5 now state the free plan and that the script must run with the backend virtualenv (a run with system `python3` failed on a missing `pandas`). `BLG-OPS-201` is bannered ✅ COMPLETE.

**Other production read in the same session:** `red_flag_events` holds 14 rows (oldest 2026-05-26) in 80 kB, in a 39 MB database. Recorded in `docs/ops/red_flag_events_retention_policy.md` §6 (v1.1) as the policy's first measurement; no trigger fires.

**Credential follow-up filed:** `BLG-SEC-51` (P2): add the Supabase MCP sign-in to `credential_policy.md`. Its OAuth grant asks for read access across the account, which is wider than the configured tools.

## EPIC Consolidation

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-26 | `docs/operations/credential_policy.md` §1.1 (v1.4) | `noindex, nofollow` meta tag in `public/index.html` and `public/404.html`; `public/robots.txt` disallowing all paths (`cc8c49e8`) | AC 1: the built site serves a disallow-all `robots.txt` and both HTML pages carry `noindex`: production-shaped build (`PUBLIC_URL=/swing-trading-model`) checked, and `tests/test_public_noindex.py` (4 tests) passes in CI Pytest 49286267247. AC 2: `credential_policy.md` §1.1 notes the step as done 2026-12-14 | Pass with notes | None. Note: on a GitHub Pages project site crawlers read `robots.txt` only at the host root, so `noindex` is the working control; ruled by the Cybersecurity & Trust Lead and tracked as `BLG-SEC-50` |
| ST-27 | `docs/ops/red_flag_events_retention_policy.md` §3 | Retention policy: keep every row, minimum fields, yearly review, size and query-time triggers (`67320301`, `b7fa7311`) | AC 1 document produced; AC 2 cadence defined (§3.3 yearly review plus trigger checks); AC 3 gate verified (§1: `59a28c4b` 2026-05-22, v4.0 2026-05-25) | Pass | None |
| ST-28 | `docs/ops/red_flag_events_retention_policy.md` §4 | Archiving strategy: trigger-based review, any archive stays readable by every reader (`67320301`, `b7fa7311`) | AC 1 document produced; AC 2 retention window (§3.1) and trigger (§4.1) defined; AC 3 gate verified (§1) | Pass | None |
| ST-29 | `docs/ops/data_pipeline_cost_baseline.md` §5 (v1.5) | Warm-up `GET /health` with retry before the report, 120 s report timeout, both durations logged; workflow timeout 10 min (`3a844890`) | AC 1: `workflow_dispatch` run 49287182058 against production concluded success and reported a real exceedance (Yahoo failures 286 vs 21). AC 2: its log records the report call's duration (0.7 s) | Pass | None. Findings filed: `BLG-OPS-226` (Yahoo failure rise), `BLG-OPS-227` (docs say Starter; free instance sleeps) |
| ST-30 | `docs/specs/data_model.md` DS-42, DS-43 | Recorded the user's production read of 2026-12-10, including the DS-43 migration they ran; `BLG-OPS-224` bannered (`a4b884a7`) | AC 1: dated production read records both tables (and the migration run). AC 2 (restated): recorded in this log; `BLG-OPS-224` bannered ✅ COMPLETE | Pass | None |
| ST-31 | `docs/ops/cost_by_feature_area.md` §5, §6 (v1.1) | November 2026 figures read from production through the user's read-only Supabase MCP connection; free plan and virtualenv corrections (`adbdbdc8`) | AC 1: report populated for November 2026, data date 2026-12-14 | Pass | None. `BLG-OPS-201` bannered ✅ COMPLETE; `BLG-SEC-51` filed (register the MCP sign-in) |

**QA test coverage:**
- Scenarios run: `tests/test_public_noindex.py` (4), `tests/test_market_data_volume_check.py` (33), both in CI Pytest on their commits; production `workflow_dispatch` run 49287182058; production reads 2026-12-10 (ST-30, by the user) and 2026-12-14 (ST-31, read-only MCP)
- Regression areas checked: front-end build and Lighthouse (ST-26, Lighthouse CI 49286267196); the weekly volume check's comparison and alert path (ST-29); every CI workflow green on every story commit (`cc8c49e8`, `67320301`, `3a844890`, `a4b884a7`, `adbdbdc8`)
- Known deviations: None found — all stories' deviation checks completed with nothing to file
- Frontend testing gate: no story changes `src/pages/**` or `src/components/**`. ST-26's tags are not visible on screen; its AC is a build-output check, covered by `tests/test_public_noindex.py` and the build check
- Story-level authority rulings (BLG-GOV-14): ST-26, Cybersecurity & Trust Lead (the user, 2026-12-14): ship both and file `BLG-SEC-50`. ST-27/ST-28, Backend Engineering Patterns Owner and Infrastructure & Operations Owner (the user, 2026-12-14): keep all rows, trigger-based review. ST-31, Infrastructure & Operations Owner (the user, 2026-12-14): production read supplied in session. All cleared

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] For any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object: N/A, no frontend component changed
- [x] Strategy values checked: N/A — no stop/grace/ATR/exit/sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-14
- Comments: Mixed-class EPIC (ST-31 `delegated_backend`), so the autonomous class does not apply. Signed under the user's explicit direction in session, 2026-12-14. All six stories graded from their own evidence above; CI green on every story commit; the story-level authority rulings are listed under QA test coverage and are cleared.

## Merge Gate Confirmations

- **Director of Quality QA sign-off:** agent-mediated: Sprint Execution Engine in the Director of Quality role, under the user's explicit direction in session, 2026-12-14 (DoQ Sign-Off above). Not a separate human sign-off.
- **Product Owner acceptance:** the user, as Product Owner, in session, 2026-12-14T17:02:25Z. Recorded as a comment on PR #2363 by the engine at the user's instruction.
- **Merge:** the user (`sachiv1984`), PR #2363, 2026-12-14T17:17:02Z, merge commit `49c135320fc65b8d704a17fd09f5f23ff796576b`.

**P1/P2 found defects filed during this EPIC (LL-v9.16-P3-05):** no P1. The three P2s had no acceptance record at the merge; the user accepted them at sprint close (LL-v9.15-P4-02), 2026-12-17T11:26:41Z.

| Item | Priority | PO acceptance | DoQ acceptance | Rationale |
|---|---|---|---|---|
| BLG-OPS-226 Yahoo failures at 13 times the baseline | P2 | Accepted 2026-12-17 (the user, in session, sprint close) | Accepted 2026-12-17 (the user, in session, sprint close) | A real production condition that ST-29's check found, as designed; not caused by EPIC-04 |
| BLG-SEC-51 add the read-only Supabase MCP sign-in to the credential register | P2 | Accepted 2026-12-17 (the user, in session, sprint close) | Accepted 2026-12-17 (the user, in session, sprint close) | A register gap from setting up ST-31's production read; no code defect |
| BLG-OPS-227 hosting docs say Render Starter, production is on the free plan | P2 | Accepted 2026-12-17 (the user, in session, sprint close) | Accepted 2026-12-17 (the user, in session, sprint close) | A docs error that predates this cycle |

All three stay open at P2 for v9.20 grooming.
