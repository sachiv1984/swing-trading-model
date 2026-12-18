**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Class:** Supporting Document (Class 2) — Living Reference
**Status:** Active
**Version:** 1.0
**Last Updated:** 2026-12-18 (ST-09, EPIC-02, v9.20, BLG-SEC-48 — created: access layer design, owner set-up steps, workflow authentication inventory, checks and rollback)
**Source:** BLG-SEC-48 (ST-09, EPIC-02, v9.20); decision RISK-02, 2026-12-17 (`sprint_backlog.md` §Product Owner Sign-Off)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Access Control Runbook

## 1. What This Protects

Before v9.20 the front end was a public GitHub Pages site and its bundle carried the backend's full-scope `X-API-Key` (`credential_policy.md` §1.1). Anyone who found the URL could read and change the owner's positions, cash and journal. This layer lets only the owner load the app or call the API.

## 2. Design (Decided 2026-12-17, Free Tier Only)

```
owner's browser ──► Cloudflare Access (workers.dev hostname, owner's identity only)
                     └► Worker `swing-trading-model` (edge/worker.js)
                          ├─ /api/*  ──► Render API (adds X-Edge-Secret)
                          └─ else    ──► built front end (Workers Static Assets)

GitHub Actions ──► Render API directly (X-API-Key + X-Edge-Secret from GitHub secrets)
Render health check, uptime alert ──► GET /health (left open)
direct call to the public onrender.com URL without X-Edge-Secret ──► 403
GitHub Pages ──► redirect page only (no app bundle, no key)
```

- **Cloudflare Access** (free plan, up to 50 users) is the sign-in. Its screen belongs to Cloudflare; no app screen changes (design gate: Design Not Applicable, Product Owner, 2026-12-17).
- **Worker** (`edge/worker.js`, `edge/wrangler.toml`): verifies Access's signed token itself (`Cf-Access-Jwt-Assertion`, RS256, audience and issuer checked against the team's certs) and refuses everything (403) if it is missing or invalid, or if the Worker's own settings are missing. So if Access were switched off by mistake the Worker fails closed. It runs before every static file (`run_worker_first`). It forwards `/api/<path>` to `API_ORIGIN/<path>` with `X-Edge-Secret`, and strips the Access cookie and token, which the API does not need.
- **Render** (`backend/main.py` `edge_secret_middleware`): with `EDGE_SHARED_SECRET` set, any request without the matching `X-Edge-Secret` gets 403 before the `X-API-Key` check, except `GET /health` (Render's own health check and `health-check-alert.yml`) and `OPTIONS`. Unset, nothing changes (local development; staging stays unchanged).
- **Front end:** built with `REACT_APP_API_URL=/api` and `PUBLIC_URL=/`, so the API is same-origin and the browser sends the Access cookie with every API call. It still sends `X-API-Key` (ST-12: and nothing else).

### 2.1 When the Access Session Expires

**Ruling (Head of UX & Design, the user, 2026-12-18): no app change.** API calls from a page left open past the session get redirected to Cloudflare's sign-in page; the browser blocks the cross-origin redirect, so the page shows its usual "couldn't load" error states. Reloading the page signs in again. Keep the Access application's session duration long (1 month) so this is rare.

## 3. Owner Set-Up (Human-Delegation)

Done in the owner's own Cloudflare, Render and GitHub accounts. No governed routine creates or stores these credentials. Do the steps in order; the lock (step 6) goes on last, after the service path is tested.

1. **Confirm Access covers `workers.dev`.** In Cloudflare, Workers & Pages → the Worker → Settings → Domains & Routes → `workers.dev`: the option to enable Cloudflare Access must be offered on the free plan. If it is not, stop and escalate (do not buy a domain): `ESC-EXEC` to the Cybersecurity & Trust Lead and Infrastructure & Operations Owner.
2. **Create a shared secret** (32+ random bytes, e.g. `openssl rand -base64 48`). Store it in three places only: Render production env `EDGE_SHARED_SECRET` (do not set it yet, see step 6); GitHub repository secret `EDGE_SHARED_SECRET`; the Worker secret (`cd edge && npx wrangler secret put EDGE_SHARED_SECRET`).
3. **Cloudflare API token for CI:** a token scoped to *Workers Scripts: Edit* on the owner's account only. Store as GitHub secrets `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. Register it in `credential_policy.md` §1.
4. **Deploy the Worker once by hand** (`npm ci && npx wrangler deploy` in `edge/` after a local build), then enable Access on its `workers.dev` hostname with a policy allowing only the owner's email (one-time PIN or the owner's identity provider). Set the session duration to 1 month. Copy the application's **audience (AUD) tag** and the **team domain**.
5. **GitHub repository variables:** `EDGE_API_ORIGIN` (the Render production URL), `EDGE_ACCESS_TEAM_DOMAIN` (`<team>.cloudflareaccess.com`), `EDGE_ACCESS_AUD`, `EDGE_APP_URL` (`https://swing-trading-model.<subdomain>.workers.dev`), then `EDGE_DEPLOY=worker`. Re-run `deploy.yml`: it deploys the Worker and replaces GitHub Pages with the redirect page. Set Render's `FRONTEND_URL` to `EDGE_APP_URL` (digest deep links).
6. **Lock, then prove the service path at once:** set `EDGE_SHARED_SECRET` on Render production and redeploy. Straight away, dispatch one workflow that calls the API (e.g. `alert-evaluation.yml`) and confirm it succeeds. Only a run after the lock shows the GitHub secret matches Render's (before it, Render ignores the header). If it fails with 403, roll back (§6), correct the secret and repeat, before any scheduled job runs. Then run the checks in §5. The System Status endpoint test (`POST /test/endpoints`, `GET /test/quick-health`) also sends the secret, read from Render's own `EDGE_SHARED_SECRET`.
7. **Any other public copy of the front end** (for example a Render static site built from `.env.production`) is suspended or deleted. GitHub Pages may instead be switched off in the repository settings; the redirect page is the default.
8. **Rotate `API_KEY`/`REACT_APP_API_KEY`** once the lock is on: the old value is in the public repository's `gh-pages` history. Render `API_KEY`, GitHub secrets `API_KEY` and `REACT_APP_API_KEY`, then re-run `deploy.yml` (`credential_policy.md` §2).

## 4. Workflow Authentication Inventory

Every workflow in `.github/workflows/` that calls the production site or API, and how it authenticates once the lock is on. "Edge header" means `X-Edge-Secret` from the `EDGE_SHARED_SECRET` GitHub secret (curl `-H`, or a script reading the env var), alongside `X-API-Key`.

| Workflow | Trigger | Calls | Authentication |
|----------|---------|-------|----------------|
| `ai-daily-cost-check.yml` | schedule | `POST /ai/check-daily-cost` | API key + edge header (curl) |
| `ai-endpoint-anomaly-check.yml` | schedule | `POST /ai/check-endpoint-anomalies` | API key + edge header (curl) |
| `alert-evaluation.yml` | schedule | `POST /alerts/evaluate` | API key + edge header (curl) |
| `api-key-cross-environment-check.yml` | schedule | `GET /health/detailed` on production and staging | Edge header on the two production probes only (`check_api_key_cross_environment.py`); staging probes unchanged |
| `backtest.yml` | schedule | `GET /health` warm-up; `POST /backtest/import` | Health: open. Import: API key + edge header (`import_backtest.py`) |
| `daily-snapshot.yml` | schedule | `GET /positions/analyze`, `POST /portfolio/snapshot`, `POST /signals/generate`, `POST /ops/purge-audit-logs` | API key + edge header (curl, 4 steps) |
| `health-check-alert.yml` | schedule | `GET /health` | None needed: `/health` stays open |
| `market-data-volume-check.yml` | schedule | `GET /ops/api-call-attribution` | API key + edge header (`check_market_data_volume.py`) |
| `nightly-stop-update-staleness-check.yml` | schedule | `GET /health/scheduler` | API key + edge header (`check_nightly_stop_update_staleness.py`) |
| `nightly-stop-update.yml` | schedule | `POST /positions/nightly-stop-update` | API key + edge header (curl) |
| `post-deploy-stop-health.yml` | workflow_run, schedule | `GET /positions` | API key + edge header (`check_post_grace_stop_health.py`) |
| `rebalance-exit.yml` | schedule | `POST /signals/rebalance-exit` | API key + edge header (curl) |
| `risk-off-alerts.yml` | schedule | `POST /positions/risk-off-alerts` | API key + edge header (curl) |
| `screener-refresh.yml` | schedule | `POST /screener/run` | API key + edge header (curl) |
| `si05-weekly-digest.yml` | schedule | `POST /digest/si05/send` | API key + edge header (curl) |
| `st08-proxy-ip-verification.yml` | dispatch | `GET /health` | None needed: `/health` stays open |
| `deploy.yml` | push to main | Publishes the front end | Cloudflare API token (`CLOUDFLARE_API_TOKEN`) for `wrangler deploy`; `GITHUB_TOKEN` for the Pages redirect |
| `api-performance-baseline-measurement.yml` | dispatch | Staging API | Staging, unchanged (`STAGING_API_KEY`) |
| `staging-deploy.yml`, `staging-smoke-test.yml`, `staging-deploy-drift-check.yml` | push, schedule | Staging API, Render platform API | Staging, unchanged |
| `render-si05-log-query.yml` | dispatch | Render platform API (logs) | `RENDER_PLATFORM_API_KEY`; not the app API |
| `seed-preview.yml`, `si05-digest-staleness-check.yml`, `csv-export-content-regression-check.yml` | dispatch, schedule | Databases directly or local code | No app API call |
| `smoke-tests.yml`, `lighthouse-ci.yml`, `validate-analytics.yml`, `frontend-production-build.yml`, Playwright | PR, push | A local build and a local or mocked API | No production call |

Evidence that each production row works after the lock (one successful run per workflow, with run ID) is recorded in `qa_evidence_EPIC-02.md` (ST-09 AC 2). Until then the post-merge tracker is `BLG-SEC-48`.

## 5. Checks (ST-09 AC 1 and AC 2)

Record each with the date in `qa_evidence_EPIC-02.md`.

1. **Site, unauthenticated:** `curl -sI https://<EDGE_APP_URL>/` → a redirect to `<team>.cloudflareaccess.com` (or 403), never the app.
2. **API through the Worker, unauthenticated:** `curl -s -o /dev/null -w '%{http_code}' https://<EDGE_APP_URL>/api/positions` → 302 or 403.
3. **API direct, no edge header:** `curl -s -o /dev/null -w '%{http_code}' -H "X-API-Key: <key>" <Render URL>/positions` → 403.
4. **Old site:** the GitHub Pages URL serves only the redirect page (no `static/js`).
5. **Owner's browser:** sign in through Access; Dashboard, Positions and a write (e.g. a note) work.
6. **Health:** `<Render URL>/health` → 200; Render shows the service healthy.
7. **Workflows:** dispatch each production row of §4 once (or wait for its schedule) and record its run ID and conclusion.

## 6. Rollback

- **API refuses legitimate calls:** remove `EDGE_SHARED_SECRET` from Render and redeploy. The API is then open to `X-API-Key` alone, as before v9.20.
- **Worker or Access problem:** unset the `EDGE_DEPLOY` variable and re-run `deploy.yml` to republish GitHub Pages (this re-exposes the app; treat as an incident and record it in `credential_policy.md` §1.1).

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-12-18 | Created. ST-09 (BLG-SEC-48, EPIC-02, v9.20). |
