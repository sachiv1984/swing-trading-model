Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-02: Production Data and Operations

**EPIC:** EPIC-02 — Production Data and Operations · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_nightly_job_runs.py`, `tests/test_nightly_stop_update_staleness.py`, `tests/test_provider_zero_success.py`, `tests/test_staging_nightly_jobs_workflow.py`, `tests/test_api_call_attribution.py`, `tests/test_screener_run_duration.py`, `tests/test_ci_usage_report_workflow.py`, `tests/test_us_earnings_calendar.py`, `tests/e2e/help-page.spec.js`, `tests/test_health_check_front_end.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-21 | `docs/ops/ci_pipeline_baseline.md` §11 | Evidence record; no code change | AC 1: PR #2144 shows all five required checks reported, and the five suites' code tests skipped (Phase A ran only its docs-coupled step, by design). AC 2: nothing missing and no suite ran, so no defect filed | Pass with notes | None |
| ST-23 | `.github/workflows/update-visual-snapshots.yml` | Pre-met on `main` by v9.18 ST-34 (BLG-OPS-220); no change this sprint | AC 1: dispatched run 48750832273 on `exec/2026-12-10__release-v9.19/EPIC-01` (2026-12-11) concluded success and pushed changed baselines as `8808f58a` (`e70ba7c..8808f58`), with no 403 in its log. Read on the branch: the job has `permissions: contents: write` and the header comment is current | Pass | None |
| ST-14 | `docs/ops/ai_audit_log_retention_policy.md` §`api_call_log` review; `docs/operations/application_log_retention_policy.md` §Cadence and triggers | Decision record; no code or schema change | AC 1: decision (keep 90 days) recorded with owners and date 2026-12-23, on production figures read 2026-12-22; purge confirmed by runs 50917724995 and 51169971593. AC 2: `post-merge` at seal (snapshot on or after 2027-01-01), tracked by BLG-OPS-240 | Pass | None |
| ST-20 | `docs/ops/scheduled_workflows_inventory.md` | Decision (manual pull request plus a monthly reminder, 2026-12-22) and the reminder: `scripts/check_ci_report_prs.py`, `ci-usage-report.yml` | Decision recorded with security review; `tests/test_ci_usage_report_workflow.py`; dispatch run 51295652798 succeeded and sent one Telegram reminder naming 2026-10 and 2026-11 | Pass | None |
| ST-13 | `health_endpoints.md` v1.12; `data_model.md` DS-48 | `nightly_job_runs` table; `GET /health/scheduler` reads it; the staleness check follows the weekday slots | AC 1: `tests/test_nightly_job_runs.py` restart tests on real Postgres. AC 2: `post-merge` at seal, tracked by BLG-OPS-239 | Pass | None |
| ST-19 | `data_model.md` DS-49 | `screener_runs.market_data_calls` and one log line per run | `tests/test_api_call_attribution.py` and `tests/test_screener_run_duration.py`; start, duration and ticker count were already stored (DS-36) | Pass | None |
| ST-15 | `docs/ops/data_pipeline_cost_baseline.md` §5 | `provider-outage-check.yml` and `scripts/check_provider_zero_success.py` | AC 1: `tests/test_provider_zero_success.py` replays production's failure counts, with successful calls added at usual volume (alert on 2026-12-03, quiet on 11-24, 11-26 and 12-02), and on real Postgres a refusal still alerts on a day the back-off sent no lookup. Run once against production with the owner's approval, 2026-12-23: run 51300940954 succeeded and sent one alert for 2026-12-22 (Yahoo lookups all failed for earnings 9, positions 20, gap risk 9). The rule needs failures on at least two endpoints (Alpha Vantage excepted), so one bad ticker does not alert. Extended after the PR review (2026-12-23): two failures are enough for Alpaca news, and a stale Alpha Vantage calendar alerts, because a refused key is logged as a success. The production run predates this extension, which is tested on real Postgres | Pass with notes | None |
| ST-16 | `docs/infrastructure/staging_setup.md` §6 | `staging-nightly-jobs.yml` | Run 51298420859 on staging, 2026-12-23: success. Read before and after: `stop_calculated_at` was NULL for BARC.L and LGEN.L, then 2026-12-23 09:32:52 and 09:32:54 UTC; `risk_off_exit` false for both, matching the run's UK regime (risk-on) | Pass | None |
| ST-17 | `metrics_definitions.md` §Stop Freshness | Staging check; no code change | Staging, 2026-12-23. Panel at 09:34:53 UTC: median 0.0 h, oldest 0.0 h (BARC.L), 2 of 2 positions. Query at 09:34:54 UTC: BARC.L 0.034 h, LGEN.L 0.033 h, no NULL rows, so median 0.034 h and oldest BARC.L. They match | Pass | None |
| ST-18 | `reports_endpoints.md` §GET /reports/tax-year | Reconciliation; no code change | See "Tax-year report reconciliation" below | Pass with notes | None |
| ST-22 | `data_model.md` DS-39 Sign-off | Live confirmation recorded; no code change | Production confirmed 2026-12-22 and 2026-12-23. Staging is open: no momentum run has created the table there, tracked by BLG-OPS-212 | Pass_with_deviation | AC part met: staging half open, BLG-OPS-212 |
| ST-12 | `earnings_endpoints.md` v0.5; `data_model.md` DS-50; `strategy_rules.md` v1.29 | US earnings dates from Alpha Vantage's calendar, then Yahoo; sectors from `Ticker.info`, then Yahoo's token-free search. `5965fd25` | AC 1 and AC 2: `post-merge` at seal, tracked by BLG-OPS-238; they need the merged code. `ALPHA_VANTAGE_API_KEY` was set on staging and production by the owner, 2026-12-23 (DEL-20261223-01, cleared). AC 3: YFM-02 reassessed in `data_provider_risk_assessment.md` v1.3. Tests: `tests/test_us_earnings_calendar.py`, also on real Postgres; SC-HW-08 for the Help row. The owner's free key downloaded the 6-month calendar CSV (owner's browser, 2026-12-23). Not yet checked: both endpoints from Render | Pass | None |
| ST-25 | `docs/ops/scheduled_workflows_inventory.md` v1.7 | `health-check-alert.yml` also polls the front end and expects the login redirect. `e9a920fc` | Dispatched from the branch 2026-12-23: run 51302436917 with a wrong address sent one alert; run 51302833707 with the real address sent none. `tests/test_health_check_front_end.py` | Pass with notes | Bundle marker dropped: the site is behind a login (Product Owner ruling 2026-12-23) |
| ST-24 | `external_api_credential_inventory.md` v1.5; `api_key_security_register.md` v1.13; `api_key_rotation_policy.md` v1.6; `anthropic_api_key_scope_review.md` v1.1 §3.4 | Both Scope rows and the 2027-10-28 rotation entries updated. `7df4d2d0` | AC 1: both rows state personal key, default workspace, checked 2026-12-23 (owner's console read; the workspace is worked out, because the console names none). AC 2: both rotation entries say the next key should be a service account key limited to one workspace | Pass with notes | None |

## Tax-year report reconciliation (ST-18, 2026-12-23)

**Data.** Production `trade_history` rows with an exit date from 2026-04-06 to 2027-04-05, read 2026-12-22 (read-only): 16 closed trades, exits 2026-05-06 to 2026-09-30, all US. Staging has no closed trade in that tax year.

**Method.** The report code on this branch (`get_tax_year_report(2026)`, its CSV and `get_reconciliation_report(2026)`) was run locally on those 16 rows. The production endpoint itself was not called.

Amounts are left out because this repository is public.

| Check | Result |
|-------|--------|
| Report total, CSV total, sum of the CSV rows, sum of `trade_history.pnl` | All four equal, to the penny |
| Net proceeds less total cost | Equals the report total |
| Gross profit, gross loss, wins, losses, win rate | Match the rows |
| Each row: `pnl` = `net_proceeds` − `total_cost` | Exact for all 16 |
| Each row: cost and proceeds recomputed from price, shares, stored FX rate and fees | Within £0.10 (rounding of the 4-decimal FX rate) |
| Trades with more than one plan (would duplicate a row) | None |

**Not exercised by this data:** a stock split on a closed trade, the Rebalance Exit reason, and a UK trade. None exists in the tax year yet.

**Limit found.** The report totals each trade's own profit. It does not apply the UK share-matching rules (same day, then the next 30 days, then the pooled cost), and the report does not say so; it only tells the user to verify the figures and take tax advice. They matter here: DELL, MU, STX and INTC were sold and bought back within 30 days. Product Owner ruling 2026-12-23: file a note on the report (BLG-FE-366, P2, v9.22).

## Checks and coverage

**Checks:** AC coverage: all 14 stories, every AC named in its row · Frontend testing gate: ST-12's Help row is covered by SC-HW-08 (`tests/e2e/help-page.spec.js`), CI run 51306485259 (read in its shard 3 report: passed); ST-12 AC 2 (sector shown on production's Positions page) is `post-merge` at seal, BLG-OPS-238; ST-17 is a staging check dated 2026-12-23 · Testing-gap consistency: none filed · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: N/A

**QA test coverage:** Scenarios run: every path under "Test scenarios used", plus the full backend suite locally on 2026-12-23 (4,861 passed, 0 failed, run just before ST-12's last two small fixes) and CI on `7f8fc077` (CI Pytest 51306485254, Smoke 51306485444, Playwright E2E 51306485259) · Regression areas: earnings, research and gap risk, sectors, scheduler health, screener runs, scheduled workflows, provider failure counts · Known deviations: ST-22's staging half (BLG-OPS-212)

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no new direct URL construction in `src/`
- [x] Strategy values checked: N/A — ST-12 changes only the named earnings source in `strategy_rules.md` §4.2.3; no stop, grace, ATR, exit or sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-23
- Comments: Approved by an agent-mediated Director of Quality review on 2026-12-23, with no blocking findings; the grades above are its grades. Seven of its findings were text or record fixes: six are fixed on this branch. The seventh is for `groom backlog`, because Sprint Execution may not edit an existing item: BLG-OPS-212 should say that production is confirmed, that staging needs a momentum run to create the table, and that DS-39 now has a nullable seventh column (`evaluated_month_end`), so its "6 columns, none nullable" will stop matching. CI: all 11 workflows passed on `7f8fc077` (CI Pytest 51306485254, Playwright E2E 51306485259, Smoke 51306485444, Frontend Unit 51306485383). Later commits change documents and records only. ST-25's alert text was changed after its two evidence runs and re-tested in run 51306158683 (one alert). Owner rulings, all given in session: ST-14, ST-15's production run, ST-18's follow-up, ST-20 and ST-25's scope. Delegations DEL-20261223-01 and -04 are cleared. Open after the merge: BLG-OPS-238 (ST-12 AC 1 and AC 2), BLG-OPS-239 (ST-13 AC 2), BLG-OPS-240 (ST-14 AC 2), BLG-OPS-212 (ST-22, staging half). This does not replace the human QA sign-off and Product Owner acceptance on the pull request

## Branch rebuild (2026-12-23)

The branch was rebuilt as `exec/2026-12-22__release-v9.21/EPIC-02-r2` at the owner's request. The files are unchanged by the rebuild. Workflow runs cited above that predate it show different commit IDs for the same code.

## Post-merge production check (2026-12-23)

- **Deployed:** production runs `4b56029a` (owner's Render read).
- **ST-12 AC 1 (earnings date): met, 2026-12-23, after a follow-up.** Run 51324933393 stored the calendar on production at 11:50 UTC (2,142 companies, first try). The Positions table, which reads `GET /earnings/{ticker}`, then showed the days to a held US stock's next report, matching the calendar (owner's screen). Yahoo had failed for the same stock that morning. First attempt: the app asked Alpha Vantage for the calendar at 10:48 UTC and was refused, so nothing was stored and a held US stock shows "unknown" (owner's screen, Render log, production row read 10:48 and 10:49 UTC). Alpha Vantage does not show the reason.
- **ST-12 AC 2 (sector): met on the Research page.** The criterion names the Positions page, which has never shown a sector (missed at sign-off). Product Owner ruling, 2026-12-23: accept the Research page, which uses the same lookup. It showed a held US stock's sector and industry on production that day (owner's screen). BLG-FE-368 covers the position card.
- **Follow-up:** `us-earnings-calendar-refresh.yml` fetches the calendar from GitHub and stores it, approved by the owner. Fetch test: run 51316729631, attempt 2, received 2,142 companies on all four runners; one was refused first and answered a minute later. BLG-OPS-238: all three acceptance criteria are met; `groom backlog` can archive it. PR #2503, merged by sachiv1984 (the user, holding both roles) 2026-12-23T11:41:02Z, merge commit `4141ec51`; 46 checks passed. QA sign-off and Product Owner acceptance: confirmed by merge.

- **ST-13 AC 2 (staleness check): met, 2026-12-29.** Dispatched run 52559788654 against production reported `[OK]`: the last successful trailing-stop run was 2026-12-29T04:16:33Z. The instance was already awake for that run. Scheduled run 52540584750 the same day found it asleep (no answer for 60.1 s), woke it, and also reported `[OK]` with the same stored run. BLG-OPS-239: both criteria met.
- **Still open:** ST-14 AC 2 (BLG-OPS-240, storage snapshot on or after 2027-01-01) and ST-22's staging half (BLG-OPS-212).

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** confirmed by merge — sachiv1984 (the user, holding both roles), 2026-12-23T10:41:49Z, merge commit `4b56029a`. No separate written confirmation was given. An agent-mediated review for both roles is on the PR (Approved with Comments; its two findings were fixed in `363d9741` before the merge).
- **Merge:** PR #2502, sachiv1984, 2026-12-23T10:41:49Z, merge commit `4b56029a`; all 60 checks passed on the head, `363d9741`.
- **P1/P2 found defects filed during this EPIC:** BLG-FE-366 (P2, v9.22), filed by Product Owner ruling 2026-12-23: accepted by the user as Product Owner and Director of Quality, in session, recorded 2026-12-29T16:15:16Z at sprint close, as a known issue to fix in v9.22 (the report already tells the user to verify the figures and take tax advice). BLG-BE-251 (P1), found in ST-22 and fixed by hotfix PR #2501 (merge commit `2106f7e53`, 2026-12-23): accepted by the user as Product Owner and Director of Quality, in session 2026-12-29, with its last criterion still open. That criterion is the production evaluation of the 2026-12-31 month-end, confirmed by a read of `momentum_signal_runs.evaluated_month_end` on or after 2027-01-01. The item stays open until then. BLG-BE-261 (P2, v9.22), found while checking BLG-BE-251 in production: accepted by the user as Product Owner and Director of Quality, in session 2026-12-29, as a known issue; no wrong exit has been seen, and exits need confirmation. BLG-FE-371 (P2), a user report fixed outside the sprint plan by hotfix PR #2504 on 2026-12-23 and recorded here because no EPIC owns it: accepted by the user as Product Owner and Director of Quality, in session 2026-12-29, including the "Enter a number." wording; complete.
