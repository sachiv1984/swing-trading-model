**Owner:** Infrastructure & Operations Owner
**Class:** Reference Document (Class 4)
**Status:** Active
**Version:** 1.13
**Last Updated:** 2026-12-31 (`workforce-watch.yml` added); prior — 2026-12-30 (ST-66, EPIC-05, v9.22, BLG-OPS-243 — `access-refusal-check.yml` added); prior — 2026-12-29 (ST-57, EPIC-04, v9.22 — billing-page figures recorded); prior history retained — see prior entries in version control
**Co-owner:** FinOps & Resource Architect (minutes/month column)

---

# Scheduled GitHub Workflows Inventory

## Why this document exists

23 workflows under `.github/workflows/` run on a `schedule:` trigger, and until now nothing listed what each one writes or what it costs. Two of them, `daily-snapshot.yml` (through `GET /positions/analyze`) and `nightly-stop-update.yml`, both write position stops; that was found only by reading code (BLG-GOV-371). This table gives one place to check before adding, moving or retiring a scheduled job.

**Review cadence:** this inventory is reviewed at each `run audit` (CLAUDE.md §1, every 3 cycles). The reviewer re-derives the workflow list, updates any changed row and bumps the version. A scheduled workflow added between audits should add its own row in the same commit.

## Inventory

All times are UTC. **Writes** names the database tables a run changes (through the endpoint or script it calls), plus any non-database side effect. `api_call_log` rows written by outbound market-data calls are listed where the path makes them. "Telegram" means a message is sent only on a failure or alert condition. The in-memory `GET /health/scheduler` job registry (`record_nightly_job`) is not a table and is not listed.

| Workflow | Owner | Cron | Writes | Runs (30d) | Avg min/run | Minutes/month |
|---|---|---|---|---:|---:|---:|
| `access-refusal-check.yml` | Cybersecurity & Trust Lead | `25 6 * * *` | None (calls production with no token and expects a refusal); Telegram | 0 ⁂ | 0.5 ⁂ | 15.2 ⁂ |
| `ai-daily-cost-check.yml` | FinOps & Resource Architect | `15 */6 * * *` (4×/day) | `scheduled_alert_dedup`; Telegram | 5 † | 0.98 | 119.3 † |
| `ai-endpoint-anomaly-check.yml` | FinOps & Resource Architect | `0 7 * * *` | `scheduled_alert_dedup`; Telegram | 30 | 1.01 | 30.3 |
| `ai-output-sampling-reminder.yml` | AI Compliance & Governance Officer | `17 8 1 1,4,7,10 *` (quarterly) | GitHub issue (`ai-output-sampling`); no database | 0 \*\* | 0.2 \*\* | 0.1 \*\* |
| `alert-evaluation.yml` | Infrastructure & Operations Owner | `30 21 * * 1-5` | `alert_evaluations`, `alert_rules`, `price_alerts`, `notifications`, `api_call_log` | 21 | 1.02 | 21.4 |
| `api-key-cross-environment-check.yml` | Cybersecurity & Trust Lead | `0 6 * * *` | None (read-only); Telegram | 30 | 0.76 | 22.8 |
| `audit-cadence-reminder.yml` | PMO Lead | `17 6 * * *` | GitHub issue (open/update/close); no database | 30 | 0.23 | 6.9 |
| `backtest.yml` | Infrastructure & Operations Owner | `0 1 * * *` | `backtest_trades`, `backtest_yearly_performance`, `backtest_open_positions`, `backtest_import_history` (via `POST /strategy/benchmark/import`; `production_strategy.py` only reads `ticker_universe`); Telegram | 30 | 2.85 | 85.5 |
| `ci-usage-report.yml` | FinOps & Resource Architect | `0 6 1 * *` (monthly) | Commits `docs/ops/ci_usage_reports/<YYYY-MM>.md` to branch `ci-usage-report/<YYYY-MM>`, uploads it as an artifact and sends a Telegram reminder for each report branch with no PR (ST-20, v9.21); no database | 1 | 1.88 | 1.9 |
| `csv-export-content-regression-check.yml` | Director of Quality | `0 6 1 1,4,7,10 *` (quarterly) | None (read-only); Telegram | 1 | 0.33 | 0.3 |
| `daily-snapshot.yml` | Infrastructure & Operations Owner | `0 16 * * 1-5` | `positions` (stops, via `GET /positions/analyze`); `portfolio_history`, `sector_regime_history` (`POST /portfolio/snapshot`); `signals` (`POST /signals/generate`); deletes from `api_call_log`, `claude_audit_log`, `gemini_audit_log`, `ai_output_boundary_samples` (`POST /ops/purge-audit-logs`); `api_call_log` | 22 | 5.37 | 118.1 |
| `db-storage-size-snapshot.yml` | FinOps & Resource Architect | `0 6 1 1,4,7,10 *` (quarterly) | None (read-only queries on production via `PROD_DATABASE_URL`) | 0 ∥ | 1.5 ∥ | 0.5 ∥ |
| `dependency-vuln-rescan.yml` | Cybersecurity & Trust Lead | `0 7 1 * *` (monthly) | GitHub issue; no database | 1 | 0.86 | 0.9 |
| `escalation-sla-reminder.yml` | PMO Lead | `23 7 * * *` | GitHub issue (`escalation-sla`); no database | 6 † | 0.22 | 6.7 † |
| `health-check-alert.yml` | Infrastructure & Operations Owner | `*/15 * * * *` | None (read-only: the API's `/health`, and since v9.21 (ST-25) the front end's login redirect); Telegram | 159 ‡ | 1.20 | 190.8 |
| `market-data-volume-check.yml` | Infrastructure & Operations Owner | `0 8 * * 1` (weekly) | None (reads `api_call_log` through `GET /ops/api-call-attribution?window=weekly`); Telegram | 0 ¶ | 0.5 ¶ | 2.2 ¶ |
| `nightly-stop-update-staleness-check.yml` | Infrastructure & Operations Owner | `0 */6 * * *` | None (reads `GET /health/scheduler`); Telegram | 79 ‡ | 0.73 | 57.7 |
| `nightly-stop-update.yml` | Infrastructure & Operations Owner | `30 22 * * 1-5` | `positions` (trailing stops), `api_call_log` | 18 § | 0.23 | 4.1 |
| `post-deploy-stop-health.yml` | Infrastructure & Operations Owner | `30 7 * * 1-5` (also after each production deploy) | None (read-only); Telegram | 2 † | 0.73 | 15.8 † |
| `production-db-backup.yml` | Infrastructure & Operations Owner | `0 3 * * *` | GitHub Actions artifact (encrypted `pg_dump` of production); no database writes | 30 | 1.58 | 47.4 |
| `provider-outage-check.yml` | Infrastructure & Operations Owner | `5 0 * * 2-6` | None (reads `api_call_log` and `us_earnings_calendar` on production via `PROD_DATABASE_URL`, read-only session); Telegram | 0 # | 0.5 # | 10.9 # |
| `rebalance-exit.yml` | Infrastructure & Operations Owner | `45 22 * * 1-5` | `signals` (`exit_rebalance`) | 18 § | 0.39 | 7.0 |
| `repo-visibility-check.yml` | Infrastructure & Operations Owner | `40 5 * * *` | None (reads the repository's visibility from GitHub); Telegram while it is not public | 0 ⁂ | 0.3 ⁂ | 9.1 ⁂ |
| `risk-off-alerts.yml` | Infrastructure & Operations Owner | `15 22 * * 1-5` | `positions` (`risk_off_exit` alert) | 22 | 0.91 | 20.0 |
| `screener-refresh.yml` | Infrastructure & Operations Owner | `0 22 * * 1-5` | `screener_runs`, `screener_results`, `api_call_log` | 22 | 0.47 | 10.3 |
| `si05-digest-staleness-check.yml` | Infrastructure & Operations Owner | `0 8 * * *` | None (reads `si05_digest_log`); Telegram | 30 | 0.25 | 7.5 |
| `si05-weekly-digest.yml` | Infrastructure & Operations Owner | `0 19 * * 0` (weekly) | `si05_digest_log`; Telegram (the digest itself) | 4 | 0.94 | 3.8 |
| `staging-deploy-drift-check.yml` | Infrastructure & Operations Owner | `0 * * * *` (hourly) | None (read-only); Telegram | 143 ‡ | 0.32 | 45.8 |
| `staging-nightly-jobs.yml` | Infrastructure & Operations Owner | `20 23 * * 1-5` | **Staging** `positions` (`risk_off_exit`, trailing stops), `api_call_log`, `nightly_job_runs` | 0 # | 1.5 # | 32.6 # |
| `staging-smoke-test.yml` | Infrastructure & Operations Owner | `0 */6 * * *` | None (GET-only against staging); Telegram | 106 ‡ | 1.96 | 207.8 |
| `us-earnings-calendar-refresh.yml` | Infrastructure & Operations Owner | `20 4,16 * * *` | `us_earnings_calendar` on production (one row, via `PROD_DATABASE_URL`) | 0 # | 1 # | 60.8 # |
| `workforce-watch.yml` | Infrastructure & Operations Owner; Director of HR | `40 9 * * *` | GitHub issues (`scheduled-job-problem`, `workforce-target-missed`); Telegram; no database | 0 ⁂ | 1 ⁂ | 30.4 ⁂ |
| **Total** | | | | | | **≈1,034** |

† Added within the 30-day window (`ai-daily-cost-check.yml` 2026-10-13, `escalation-sla-reminder.yml` and `post-deploy-stop-health.yml` 2026-10-08). Minutes/month is projected at the full cron cadence (121.7, 30.4 and 21.7 runs/month), not taken from the partial count.

‡ GitHub Actions delays and drops scheduled runs under load, so high-frequency crons run far less often than the cron implies (`health-check-alert.yml`: 159 runs against about 2,900 cron slots). The actual count is used.

§ 18 runs against 22 weekdays in the window. See Observations.

∥ Schedule added 2026-12-22 (ST-23, BLG-OPS-208, v9.20); before that it was dispatch-only. Avg min/run is an estimate (it installs the PostgreSQL 17 client first); minutes/month is 1.5 min × 4 runs a year ÷ 12. It queries the database directly, not the API, so the wake-up rule below does not apply.

¶ Added 2026-11-13 (ST-16, BLG-OPS-195, v9.17), after this inventory's 30-day window, so it has no runs yet. Avg min/run is an estimate (checkout, Python setup and one GET, like `nightly-stop-update-staleness-check.yml`); minutes/month is 0.5 × 4.35 weekly runs.

\# Added 2026-12-23 (ST-12, ST-15 and ST-16, v9.21), after this inventory's 30-day window, so they have no scheduled runs yet and are not in the total. Avg min/run is an estimate; minutes/month is that × 21.7 runs, or × 60.8 for `us-earnings-calendar-refresh.yml`, which runs twice every day. It and `provider-outage-check.yml` use the database directly, not the API, so the wake-up rule below does not apply to them. `staging-nightly-jobs.yml` wakes staging first.

\*\* Added 2026-12-29 (v9.21 post-ship closure, `BLG-GOV-178`), after this inventory's 30-day window, so it has no runs yet and is not in the total. Avg min/run is an estimate. It calls no API.

⁂ Added 2026-12-29 (`repo-visibility-check.yml`, ST-57, BLG-OPS-245, v9.22), 2026-12-30 (`access-refusal-check.yml`, ST-66, BLG-OPS-243, v9.22) and 2026-12-31 (`workforce-watch.yml`), after this inventory's 30-day window, so they have no runs yet and are not in the total. Avg min/run is an estimate. `repo-visibility-check.yml` calls no API; `access-refusal-check.yml` wakes the API first.

## If the repository becomes private

**The repository is public** (checked 2026-12-29; the Product Owner decided on 2026-12-29 that it stays public, with no paid plan). GitHub does not bill Actions minutes or artifact storage on a public repository, so CI fits its allowance today. It was private from 2026-12-23 to 2026-12-29, and the daily snapshot run of 2026-12-23 failed on a billing or spending limit.

**Forecast against the free private-plan limits** (December 2026, 1st to 28th, scaled to 30.4 days):

| Measure | Forecast | Free private plan | Fits? |
|---|---:|---:|---|
| Billed minutes, all workflows | about 18,700 a month | 2,000 a month | No, about 9 times over |
| Billed minutes, scheduled jobs alone | about 1,150 a month | 2,000 a month | Yes, only if CI uses under 850 |
| Artifacts held on 2026-12-29 | about 890 MB (83 MB is database backups) | 500 MB | No |

*Calculation:* run count per workflow (6,545 runs in 28 days) × the mean billed minutes of up to 5 sampled runs, each job rounded up to a whole minute as GitHub bills it: 17,190 minutes ÷ 28 × 30.4. The largest are Playwright E2E (5,840), CI Pytest (1,527) and the coverage report (980). It is a sample, not a census, and predates the savings below.

*Billing page, read by the owner on 2026-12-29:* the account is on the free plan. Actions usage was worth $162.69 in November and $131.49 in December to the 29th, before discounts; $0 was billed. Made private, the repository would cost about $120 to $150 a month at that level, after the included minutes (estimated from those two figures, before the savings below).

**Savings made in v9.22:** CI test reports are kept 7 days instead of 14 or 30; the coverage report reuses the main test run instead of running the suite twice more; four test workflows no longer run twice for one push to a branch with an open pull request; Lighthouse skips pull requests that cannot change the app. These free the 20 jobs GitHub runs at once on the free plan, so scheduled jobs queue less. They do not bring CI under 2,000 minutes.

**The 8 Playwright shards (reviewed 2026-12-29): kept.** Each shard repeats about 70 seconds of set-up, so 4 shards would use about 5 fewer minutes a run, but each would test for about 6 minutes instead of 3. While minutes are not billed, the shorter run is worth more. If the repository becomes private, 4 shards is the first cut to make.

**What changes when it is private:** minutes and storage are limited, and when either runs out GitHub stops every workflow, including the stop update, the alerts and the only database backup; runners have 2 CPUs instead of 4; branch protection on `main` stops applying on the free plan; GitHub Pages switches off.

**The alert:** `repo-visibility-check.yml` checks every day at 05:40 UTC and sends a Telegram message on each run while the repository is not public.

**Before changing visibility, in either direction:**
1. Agree the allowance first: a paid plan, a spending limit, a self-hosted runner, or CI cut to fit. Without one, do not make the repository private.
2. To private: take a database backup by hand, and disable the pull-request workflows until the allowance is settled, so the scheduled trading jobs keep running.
3. To private: check that every workflow job states the read access it needs (`tests/test_workflow_permissions.py`), and expect timing-based browser tests to be slower.
4. To public: check that no artifact, log or commit holds portfolio data or a credential (`access_control_runbook.md` §5.1).
5. After either change: read `main`'s branch protection back and confirm the required checks (`gh api repos/<repo>/branches/main/protection`), run `nightly-stop-update-staleness-check.yml` and `production-db-backup.yml` by hand and confirm both pass, and update this section.

**Branch protection, confirmed 2026-12-29:** `main` requires seven checks (`verify_governance`, Pytest Phase A, Pytest Phase B, Endpoint Coverage Report, OpenAPI Drift Detection, Non-Registry Dependency Check, Requirements resolve on pinned Python); the owner added Phase B and the requirements check that day, after EPIC-04 merged. No approving review is required and administrators can bypass, by the owner's decision of 2026-12-24.

## Wake-up rule for jobs that call the API

Production and staging run on Render's free plan, which sleeps after 15 idle minutes (ST-21, BLG-OPS-227, v9.20). Every scheduled or dispatched job that calls the API must wake it first (`GET /health`, retrying a timeout, a connection error or a 502/503/504, up to 3 attempts of 60 s: `scripts/api_warm_up.py`) or allow at least 120 s for its first call. Check a new workflow against this rule when its row is added above. `health-check-alert.yml` is the one exception. The rule and its evidence are in `docs/ops/render_free_plan_decision_2026-12-22.md`.

## Monthly CI usage report: manual pull request with a reminder

**Decision (2026-12-22, Infrastructure & Operations Owner and Cybersecurity & Trust Lead, the user, in session; ST-20, BLG-OPS-210):** the owner opens the pull request by hand, and `ci-usage-report.yml` sends a Telegram reminder with a link.

| Option | Outcome | Security review |
|---|---|---|
| Let Actions create pull requests (repository setting) | Not chosen | The setting covers every workflow in the repository and also lets Actions approve pull requests. Checks still do not start on a PR opened with `GITHUB_TOKEN` |
| GitHub App or fine-grained token (`contents`, `pull-requests`) | Not chosen | Checks would start, but it adds a long-lived credential with write access, to store and rotate, for one PR a month |
| **Manual pull request with a reminder** | **Chosen** | No new credential or setting. The workflow's `pull-requests` permission drops from write to read, and the reminder job only reads |

**How to use it:**
1. Each run, monthly on the 1st or dispatched, checks every `ci-usage-report/<YYYY-MM>` branch. One Telegram message lists each branch with no open or merged PR. A report regenerated after its PR merged is listed again.
2. Open the link, create the PR (the title is filled in), then review and merge it. Checks start on their own, because a person opened it.
3. To drop a report, delete its branch. A PR closed without merging does not stop the reminder.

If GitHub cannot be read or the message cannot be sent, the run fails, so GitHub's failure email replaces the reminder. The logic is in `scripts/check_ci_report_prs.py`.

## Method

- **Workflow list:** every file in `.github/workflows/` with a `schedule:` trigger (`grep -l '^\s*schedule:' .github/workflows/*.yml`), 23 files on 2026-10-15.
- **Owner:** the role that owns the domain of the backlog item that created the workflow (named in each workflow's header comment): FinOps for AI cost and CI usage, Cybersecurity & Trust Lead for key and vulnerability checks, PMO Lead for governance reminders, Director of Quality for the CSV regression check, Infrastructure & Operations Owner otherwise.
- **Writes:** traced from the endpoint or script each workflow calls through to the SQL `INSERT`, `UPDATE` and `DELETE` statements it reaches in `backend/` (an AST call-graph walk from the route handler), plus GitHub side effects read from each workflow's `permissions:` block and steps.
- **Runs (30d):** scheduled-event runs created 2026-09-15 to 2026-10-14 (`gh api repos/<repo>/actions/workflows/<file>/runs?event=schedule&created=...`). Deploy-triggered and manual runs are excluded.
- **Avg min/run:** mean wall-clock time (`updatedAt − startedAt`) of up to the 20 most recent scheduled runs.
- **Minutes/month:** runs × average. These are run minutes, not billed minutes: GitHub does not bill a public repository (see "If the repository becomes private").

## Observations

- **Two jobs write stops.** `daily-snapshot.yml` calls `GET /positions/analyze`, which recomputes and stores stops at 16:00 UTC; `nightly-stop-update.yml` recomputes them at 22:30 UTC. Both reach the same `positions` stop columns. This is the overlap BLG-GOV-371 named; this inventory records it and does not change it.
- **Missed weekday runs.** `nightly-stop-update.yml` and `rebalance-exit.yml` each ran 18 times against 22 weekdays, while `risk-off-alerts.yml` and `screener-refresh.yml` in the same 22:00–22:45 slot ran 22 times. `nightly-stop-update-staleness-check.yml` exists to catch a missed stop run. The cause is not investigated here.
- **CI usage report not produced.** `ci-usage-report.yml`'s only scheduled run (2026-10-01, run 36861580190) failed at its "Commit report" step, so `docs/ops/ci_usage_reports/` holds only the hand-committed `2026-08.md`. Filed as BLG-OPS-188. Cause: the step pushed straight to `main`, whose branch protection requires a pull request with an approving review. Fixed in ST-42 (v9.14): the report goes to its own branch and a PR. The confirming run on `main` is tracked by BLG-OPS-202.
