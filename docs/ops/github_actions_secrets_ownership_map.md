**Owner:** Infrastructure & Operations Owner
**Class:** Reference Document (Class 4)
**Status:** Active
**Last Updated:** 2027-01-01 (BLG-OPS-256 — `MIGRATION_DATABASE_URL` added; `PROD_DATABASE_URL` rights corrected to what its jobs use); prior — 2026-12-30 (ST-66/ST-67, EPIC-05, v9.22, BLG-OPS-243/BLG-SEC-53 — `access-refusal-check.yml` added to the `API_URL` and Telegram rows; `GITLEAKS_LICENSE` is no longer read, and `secret-scanning.yml` no longer reads `GITHUB_TOKEN`); prior — 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — `ALPHA_VANTAGE_API_KEY` row added; `us-earnings-calendar-refresh.yml` added to the `PROD_DATABASE_URL` row); prior history retained — see prior entries in version control

---

# GitHub Actions Secrets Ownership Map

## Why this document exists

During ST-14's staging DB credential provisioning (`2026-09-15__release-v9.5`, EPIC-02), the bare `DATABASE_URL` GitHub Actions repo secret was repointed at a new read-only staging role — but it was also `backtest.yml`'s sole consumer at the time, which needs write access (`production_strategy.py` upserts backtest results directly), breaking that nightly workflow until caught and fixed (`[EPIC-02][ST-14]` commit `26d5b2b1`; `backtest.yml` now reads `PROD_DATABASE_URL` instead — see the Aliasing note below). The same session came within one message of doing the same thing to `STAGING_DATABASE_URL`, which `reset-and-seed-staging.yml`, `seed-preview.yml`, and `scripts/reset_staging_db.sh` all depend on for write access. Both incidents happened because nothing in the repo documented which secret is used by which workflow(s), what access level each needs, or which secrets are safe to rotate independently.

This document is that inventory. **Before rotating any repo secret, check its row below for every consuming workflow and the access level each one needs** — rotating to a narrower-scoped credential than the most demanding consumer requires will silently break that workflow.

## Inventory

Every `secrets.*` reference across `.github/workflows/*.yml`, current as of this document's Last Updated date. Re-derive with `grep -rhoE "secrets\.[A-Z0-9_]+" .github/workflows/*.yml | sort -u` if this list may be stale.

| Secret | Consuming workflow(s) | Environment | Required access level |
|---|---|---|---|
| `API_KEY` | `ai-daily-cost-check.yml`, `ai-endpoint-anomaly-check.yml`, `alert-evaluation.yml`, `api-key-cross-environment-check.yml`, `backtest.yml`, `daily-snapshot.yml`, `market-data-volume-check.yml`, `nightly-stop-update-staleness-check.yml`, `nightly-stop-update.yml`, `post-deploy-stop-health.yml`, `rebalance-exit.yml`, `risk-off-alerts.yml`, `screener-refresh.yml`, `si05-weekly-digest.yml` | Production | Read-write — the production `X-API-Key`; several consumers call mutating `POST` endpoints (e.g. `nightly-stop-update.yml`, `rebalance-exit.yml`) |
| `API_URL` | `access-refusal-check.yml`, `ai-daily-cost-check.yml`, `ai-endpoint-anomaly-check.yml`, `alert-evaluation.yml`, `api-key-cross-environment-check.yml`, `backtest.yml`, `daily-snapshot.yml`, `health-check-alert.yml`, `market-data-volume-check.yml`, `nightly-stop-update-staleness-check.yml`, `nightly-stop-update.yml`, `post-deploy-stop-health.yml`, `rebalance-exit.yml`, `risk-off-alerts.yml`, `screener-refresh.yml`, `si05-weekly-digest.yml`, `st08-proxy-ip-verification.yml` | Production | N/A — a config value (the production API base URL), not a credential; stored as a secret only to avoid publishing the internal hostname |
| `DATABASE_URL` | *(none live — see Aliasing note)* | — | Retired alias; superseded by `PROD_DATABASE_URL` |
| `GITHUB_TOKEN` | `audit-cadence-reminder.yml`, `deploy.yml`, `execution-state-schema-check.yml`, `governance_sync.yml`, `update-visual-snapshots.yml` | N/A (GitHub-internal) | Auto-provisioned per run by GitHub Actions; scope is set per-workflow via that workflow's own `permissions:` block (e.g. `governance_sync.yml`: `issues: write`; `deploy.yml`: `contents: write`, `pages: write`, `id-token: write`) — not manually managed or rotated |
| `GITLEAKS_LICENSE` | None since v9.22 (ST-67, BLG-SEC-53) | N/A | License key for the gitleaks action, which `secret-scanning.yml` no longer uses: it runs the pinned open-source gitleaks. If the secret is set, it can be deleted |
| `MIGRATION_DATABASE_URL` | `database-migration.yml` (production job only) | Production | Schema owner. A secret of the `production-database` environment, never of the repository (`database_migration_governance.md` §6.3) |
| `PROD_DATABASE_URL` | `backtest.yml`, `database-migration.yml`, `db-storage-size-snapshot.yml`, `production-db-backup.yml`, `provider-outage-check.yml`, `si05-digest-staleness-check.yml`, `us-earnings-calendar-refresh.yml` | Production | Read every table, past row-level security, plus INSERT and UPDATE on `us_earnings_calendar` (`us-earnings-calendar-refresh.yml`). Everything else only reads: `backtest.yml` reads the universe and sends its results through the API, `database-migration.yml` reads table definitions. `scripts/sql/create_scheduled_jobs_login.sql` creates a login with exactly these rights. It must be able to run `pg_dump`. |
| `REACT_APP_ANTHROPIC_API_KEY` | None since v9.16 (removed from `deploy.yml`, ST-12, BLG-OPS-213) | Retired | Was build-time only but **publicly visible** once built: CRA bakes `REACT_APP_*` env vars into the static JS bundle. No workflow reads it now. Delete the secret once ST-12 is on `main` and Pages has redeployed (`BLG-OPS-215`), and treat any key it held as exposed (revoked with ST-11, BLG-OPS-214) |
| `REACT_APP_API_KEY` | `deploy.yml` | Production | Same exposure profile as `REACT_APP_ANTHROPIC_API_KEY` above — publicly visible in the deployed frontend bundle |
| `RENDER_PLATFORM_API_KEY` | `render-si05-log-query.yml`, `staging-deploy-drift-check.yml`, `staging-deploy.yml` | Render account (spans staging + production services) | Read-write — Render platform API access; `staging-deploy.yml` uses it to confirm each hook's deploy belongs to the expected service and to poll deploy status (read), but it is account-scoped, not deploy-scoped, so treat rotation as affecting all three consumers together |
| `RENDER_STAGING_BACKEND_DEPLOY_HOOK` | `staging-deploy.yml` | Staging | Write — the staging backend's (`trading-assistant-api-staging`, `srv-d6rtdg94tr6s73ce2j6g`) deploy webhook URL; triggers a deploy of that service when POSTed to. The workflow checks the returned deploy belongs to that service (ST-29, BLG-OPS-189, v9.13) |
| `RENDER_STAGING_FRONTEND_DEPLOY_HOOK` | `staging-deploy.yml` | Staging | Write — the staging frontend's (`trading-assistant-staging`, `srv-d6rtdg94tr6s73ce2j60`) deploy webhook URL; same check as the backend hook (ST-29, BLG-OPS-189, v9.13) |
| `RENDER_STAGING_DEPLOY_HOOK` | *(none — retired v9.13)* | Staging | Retired by ST-29 (BLG-OPS-189): it held the frontend's hook while the workflow waited on the backend. Deleted 2026-10-28 after the first two-service run on `main` passed (run 40680643380, BLG-OPS-196) |
| `STAGING_API_KEY` | `api-key-cross-environment-check.yml`, `api-performance-baseline-measurement.yml`, `staging-deploy.yml`, `staging-nightly-jobs.yml`, `staging-smoke-test.yml` | Staging | Read-write — the staging `X-API-Key` |
| `STAGING_API_URL` | `staging-deploy.yml`, `staging-nightly-jobs.yml`, `staging-smoke-test.yml` | Staging | N/A — config value (staging API base URL), not a credential |
| `ALPHA_VANTAGE_API_KEY` | `us-earnings-calendar-refresh.yml` | Production | Read-only public market data. The same key as Render's; replace both on rotation |
| `STAGING_DATABASE_URL` | `database-migration.yml`, `reset-and-seed-staging.yml`, `seed-preview.yml` (also consumed outside GitHub Actions by `scripts/reset_staging_db.sh`) | Staging | Read-write — both consuming workflows run destructive resets and seed inserts/updates against the staging schema |
| `TELEGRAM_BOT_TOKEN` | `access-refusal-check.yml`, `ai-daily-cost-check.yml`, `api-key-cross-environment-check.yml`, `backtest.yml`, `ci-usage-report.yml`, `csv-export-content-regression-check.yml`, `db-storage-size-snapshot.yml`, `health-check-alert.yml`, `market-data-volume-check.yml`, `nightly-stop-update-staleness-check.yml`, `post-deploy-stop-health.yml`, `provider-outage-check.yml`, `si05-digest-staleness-check.yml`, `staging-deploy-drift-check.yml`, `staging-smoke-test.yml` | N/A (Telegram) | Write-only to the Telegram Bot API — sends alert messages; no read access to any application data |
| `TELEGRAM_CHAT_ID` | *(same consumer list as `TELEGRAM_BOT_TOKEN`)* | N/A (Telegram) | N/A — a destination chat identifier, not a credential |

## Aliasing relationships

- **`DATABASE_URL` / `PROD_DATABASE_URL`:** no workflow currently reads `secrets.DATABASE_URL` (the one remaining textual reference is a historical comment in `backtest.yml` explaining the ST-14/v9.5 rename — see Why this document exists, above). `scripts/check_si05_digest_staleness.py`'s `get_database_url()` helper still falls back from `DATABASE_URL` to `PROD_DATABASE_URL` at the environment-variable level (not the repo-secret level) — `si05-digest-staleness-check.yml` sets only `PROD_DATABASE_URL`, so that fallback is currently dormant, not live-exercised.
- No other secret in this inventory has a same-purpose alias under a different name.

## Cross-references

- `docs/infrastructure/staging_setup.md` §8 (Read-Only Access for Sprint-Execution Sessions) references this document for the full staging-secret inventory.
- `docs/ops/production_deployment_runbook.md` §7 (Cross-References) references this document for the full production-secret inventory.

## Sign-off

**Infrastructure & Operations Owner:** Approved (agent-mediated, execution_prompt.md §5.3) — 2026-09-22. Inventory verified against a fresh `grep -rhoE "secrets\.[A-Z0-9_]+" .github/workflows/*.yml` scan (14 distinct secret names, all accounted for above) plus a per-secret read of each consuming workflow's actual usage (not inferred from name alone) to determine access level and the `DATABASE_URL` retired-alias finding.
