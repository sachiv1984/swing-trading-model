**Owner:** FinOps & Resource Architect; Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2027-01-01 (ST-78, EPIC-05, v9.23 — a 429 during the wake-up is retried); prior — 2026-12-22 (PR #2407 review — the staleness check warns, not alerts, when no run is recorded after a restart); prior — 2026-12-22 (created, ST-21, BLG-OPS-227)
**Story:** ST-21 (BLG-OPS-227, EPIC-04, `2026-12-17__release-v9.20`)
**Decision record:** `ESC-EXEC-20261222-01` (`claude/cycles/2026-12-17__release-v9.20/execution_escalations.md`)

---

# Production Hosting Plan and the Wake-Up Rule for Scheduled Jobs

## The plan production actually runs on

Production's API (`trading-assistant-api-c0f9`) runs on **Render's free plan**, not on the Starter plan that earlier documents describe. The user confirmed this on 2026-12-14, during ST-29 and ST-31 of `2026-12-10__release-v9.19`.

A free-plan web service **sleeps after 15 minutes without traffic**. The next request wakes it, and that first request waits while the instance starts. The ST-20 run of `market-data-volume-check.yml` on 2026-12-21 (run 50860731792) took **48.6 s** for its first `GET /health` to answer. Production is managed in the Render dashboard, not in `render.yaml`, which defines staging only.

Earlier reviews reasoned on a Starter instance that never sleeps. They are kept as dated records, each with a superseded note: `render_starter_tier_headroom_reassessment_2026-08-13.md`, `render_hosting_tier_review_2026-08-21.md`, `render_hosting_cost_trend_dashboard_2026-08-21.md`, `database_connection_pool_tuning_review_2026-08-21.md`, `arc2_compute_cost_review.md` and the staging latency entries in `api_performance_baseline.md`. Living documents now state the free plan: `arc5_hosting_cost_projection.md`, `cloud_infra_spend_by_epic.md`, `render_log_retention_policy.md`, `quarterly_hosting_cost_trend_review_cadence.md`, `docs/operations/build_minutes_monitoring_policy.md` and `docs/operations/data_provider_risk_assessment.md`.

## Decision: stay on the free plan

**Decided 2026-12-22 by the FinOps & Resource Architect** (the user, in session, with the Infrastructure & Operations Owner; `ESC-EXEC-20261222-01`).

Options put to the owner:

| Option | Result |
|---|---|
| **Stay on free, wake the API before scheduled calls** | **Chosen.** No new cost. Scheduled jobs already tolerate a cold start when their first call allows enough time (evidence below). |
| Stay on free, add a keep-alive ping | Not chosen. GitHub runs 15-minute schedules a median of about 118 minutes apart (BLG-OPS-227), so a ping would not reliably keep the instance awake. Keeping it awake around the clock would also use most of the workspace's free instance hours, which staging shares. |
| Move production to the paid Starter plan | Not chosen. It removes the sleep, but adds a paid cost line that the evidence does not justify. |

**Evidence (2026-12-22, each scheduled workflow that calls the production API, last 30 runs):** most call it with curl and allow 120 s for the first call, which covers a cold start, and succeed in at least 29 of 30 runs. A green run did not always mean a working check, so the logs of the checks with shorter first calls were read too. The exceptions:

- `post-deploy-stop-health.yml` failed on its scheduled and manual runs of 2026-12-18 and 2026-12-21 with "could not read positions: The read operation timed out". Its script read `GET /positions` with a 60 s timeout and no wake-up, so a sleeping instance plus the positions read took longer than 60 s. Fixed by ST-21 (below).
- `nightly-stop-update-staleness-check.yml` (every 6 hours) and `api-key-cross-environment-check.yml` (daily) showed 30 of 30 successful runs, but their logs show the checks themselves timing out: the staleness check's 30 s read in **28 of 30** runs, and the cross-environment check's 15 s probes in **29 of 30**. Both workflows report a script error through an alert step, not a failed run, so the checks have effectively not run while the instance sleeps. Fixed by ST-21 (below).
- `backtest.yml` (8 of 30 failed) fails on a market-data download in its data-integrity smoke test, not on waking the API.

Revisit this decision when a scheduled job fails because of a cold start despite the rule, when the user-facing cold start becomes a problem in daily use, or when Render changes the free plan's limits.

## Rule: scheduled jobs wake the API first

**Every scheduled or dispatched job that calls the production API must do one of the following before its first real call:**

1. **Wake it:** call `GET /health` and retry on a timeout, a connection error, a 429, or a 502, 503 or 504 from Render's proxy, up to 3 attempts of 60 s. A 429 comes back at once, so the next attempt waits until the 60 s are used (ST-78, v9.23). `scripts/api_warm_up.py` (standard library only) does this, and `check_post_grace_stop_health.py`, `check_nightly_stop_update_staleness.py` and `check_api_key_cross_environment.py` (both environments) call it before their first request. `scripts/check_market_data_volume.py` keeps its own `warm_up()` (ST-29, v9.19), the first implementation of the rule.
2. **Or allow at least 120 s for its first call**, as the curl-based workflows do (`--max-time 120`).

Do not add keep-alive pings to stop the instance sleeping.

A job's later calls may use shorter timeouts once the first call has answered. `health-check-alert.yml` is the exception to the rule: it exists to see whether the API answers, so it keeps its own short timeouts and its "3 consecutive failed polls" rule. Its header records that GitHub does not run it every 15 minutes: its 100 scheduled runs from 2026-11-16 to 2026-12-22 were a median of 471 minutes apart (shortest 173).

New scheduled workflows are checked against this rule when they are added to `scheduled_workflows_inventory.md`.

## Sign-off

- [x] Production plan recorded: Render free plan, sleeps after 15 idle minutes, confirmed by the user on 2026-12-14
- [x] Plan decision: stay on the free plan. FinOps & Resource Architect (the user, in session), 2026-12-22
- [x] Staleness check after a wake (PR #2407 review, 2026-12-22): waking the instance restarts it, which clears the in-memory job status `nightly-stop-update-staleness-check.yml` reads. "No run recorded" is therefore reported as UNKNOWN (a GitHub warning, no Telegram alert) until BLG-OPS-239 stores the status.
- [x] Follow-up (ST-13, BLG-OPS-239, v9.21, 2026-12-23): the last run is now stored in the database, so it survives a wake, and "no run recorded" alerts again
- [x] Wake-up rule for scheduled jobs recorded (above) and applied to `post-deploy-stop-health.yml`, `nightly-stop-update-staleness-check.yml` and `api-key-cross-environment-check.yml`. Every other scheduled workflow that calls the API already complies: `daily-snapshot.yml` and `backtest.yml` wake it with a curl `GET /health` (90 s, 3 retries), and the rest allow at least 120 s for their first call. `st08-proxy-ip-verification.yml` has no schedule (dispatch only)
- Prepared by: Sprint Execution Engine (ST-21)
- Date: 2026-12-22
