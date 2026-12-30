**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Class:** Supporting Document (Class 2) — Living Reference
**Status:** Active
**Version:** 1.9
**Last Updated:** 2026-12-30 (ST-66, EPIC-05, v9.22, BLG-OPS-243 — the daily refusal check: §4 row and §6.1); prior — 2026-12-29 (BLG-SEC-48 — §5.1 records the weekly digest run, the last outstanding workflow); prior — 2026-12-29 (BLG-SEC-52 — §5.1 records that the owner closed it); prior history retained — see prior entries in version control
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
GitHub Pages ──► off since 2026-12-23, when the repository became private
```

- **Cloudflare Access** (free plan, up to 50 users) is the sign-in. Its screen belongs to Cloudflare; no app screen changes (design gate: Design Not Applicable, Product Owner, 2026-12-17).
- **Worker** (`edge/worker.js`, `edge/wrangler.toml`): verifies Access's signed token itself (`Cf-Access-Jwt-Assertion`, RS256, audience and issuer checked against the team's certs) and refuses everything (403) if it is missing or invalid, or if the Worker's own settings are missing. So if Access were switched off by mistake the Worker fails closed. It runs before every static file (`run_worker_first`). It forwards `/api/<path>` to `API_ORIGIN/<path>` with `X-Edge-Secret`, and strips the Access cookie and token, which the API does not need.
- **Render** (`backend/main.py` `edge_secret_middleware`): with `EDGE_SHARED_SECRET` set, any request without the matching `X-Edge-Secret` gets 403 before the `X-API-Key` check, except `GET /health` (Render's own health check and `health-check-alert.yml`) and `OPTIONS`. Unset, nothing changes (local development; staging stays unchanged).
- **Front end:** built with `REACT_APP_API_URL=/api` and `PUBLIC_URL=/`, so the API is same-origin and the browser sends the Access cookie with every API call. It still sends `X-API-Key` (ST-12: and nothing else).

### 2.1 When the Access Session Expires

**Ruling (Head of UX & Design, the user, 2026-12-18): no app change.** API calls from a page left open past the session get redirected to Cloudflare's sign-in page; the browser blocks the cross-origin redirect, so the page shows its usual "couldn't load" error states. Reloading the page signs in again. Keep the Access policy's session duration long (1 month, set 2026-12-18) so this is rare.

## 3. Owner Set-Up (Human-Delegation)

Done in the owner's own Cloudflare, Render and GitHub accounts. No governed routine creates or stores these credentials. Two parts: **Part A** can be done before the EPIC-02 PR merges and changes nothing for users; **Part B** must wait until it has merged and Render has deployed the merged backend. Before then, `main`'s workflows do not send `X-Edge-Secret`, so locking Render would refuse every scheduled job, and `main`'s old `deploy.yml` would republish the app to GitHub Pages.

### Part A — before merge (done 2026-12-18)

1. **Cloudflare account** (free) with two-factor authentication on. No domain is needed: skip any "add a site" prompt. Choose the `workers.dev` subdomain on first opening Workers & Pages.
2. **Create the Worker in the dashboard:** Workers & Pages → Create → Worker, named exactly `swing-trading-model`, with the "Hello World" placeholder. `deploy.yml` replaces its code at Part B.
3. **Protect it with Access:** Worker → Settings → Domains & Routes → the **Worker URL** row ("This Worker is not protected by Access") → protect it → scope **All traffic** (not *Preview*, which leaves the main address open) → allow **Cloudflare account** members (not an *email domain*, which on a public mail provider admits anyone there). Zero Trust is set up on its Free plan if asked. If the option is not offered on the free plan, stop and escalate (do not buy a domain): `ESC-EXEC` to the Cybersecurity & Trust Lead and Infrastructure & Operations Owner.
4. **Policy session duration: 1 month** (Zero Trust → Access → the policy). The sign-in is the owner's Cloudflare login, so that login's two-factor authentication protects the app, and inviting anyone to the Cloudflare account admits them too. Optional: change the policy's Include rule to **Emails** = the owner's address.
5. **Copy the AUD tag and the team domain** from the pop-up. Cloudflare shows the JWKS address `https://<team>.cloudflareaccess.com/cdn-cgi/access/certs`; the team domain is `<team>.cloudflareaccess.com`.
6. **Shared secret** (48+ random characters, e.g. `openssl rand -base64 48`), kept in the owner's password manager. It goes in three places only: the Worker now (Worker → Settings → Variables and Secrets, name `EDGE_SHARED_SECRET`), the GitHub secret now, and Render at Part B. **The Worker value must be type *Secret*, never *Text*.** Each deploy replaces the Worker's plain-text variables with the ones in the repository's config, so a *Text* value is deleted and the Worker then refuses every request. Cloudflare also shows a *Text* value to anyone with dashboard access, and wrangler can print it in a deploy log, which may be public. That is what happened at the first deploy (2026-12-21, BLG-OPS-234). `edge/deploy.sh` now stops before deploying unless the value is stored as a Secret. If it stops you: delete the *Text* variable, generate a new value (treat the old one as exposed), add it as a Secret here, update the GitHub secret and Render, then re-run *Deploy front end*.
7. **Cloudflare API token for CI:** My Profile → API Tokens → Create Token, named `github-actions-deploy-swing-trading-model`, permission **Account → Workers Scripts → Edit**, account resources = the owner's account, no IP filter, **expiry 12 months** (renew before it lapses: §2 of `credential_policy.md`). If the first deploy fails on permissions, add **Account → Account Settings → Read**.
8. **GitHub → Settings → Secrets and variables → Actions:** secrets `EDGE_SHARED_SECRET`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`; variables `EDGE_ACCESS_AUD`, `EDGE_ACCESS_TEAM_DOMAIN`, `EDGE_API_ORIGIN` (the Render production URL, no trailing slash), `EDGE_APP_URL` (`https://swing-trading-model.<subdomain>.workers.dev`). **Not** `EDGE_DEPLOY` yet.

### Part B — after the EPIC-02 PR has merged and Render has deployed it

1. **Switch the front end:** set the variable `EDGE_DEPLOY=worker`, then Actions → *Deploy front end* → Run workflow on `main`. It deploys the Worker over the placeholder and replaces GitHub Pages with the redirect page.
2. **Owner's browser:** open `EDGE_APP_URL`, sign in; Dashboard and Positions load and a small write (e.g. a note) saves.
3. **Render `FRONTEND_URL`** = `EDGE_APP_URL` (digest deep links).
4. **Lock, then prove the service path at once:** set `EDGE_SHARED_SECRET` on Render production and redeploy. Straight away, dispatch one workflow that calls the API (e.g. `alert-evaluation.yml`) and confirm it succeeds. Only a run after the lock shows the GitHub secret matches Render's (before it, Render ignores the header). If it fails with 403, roll back (§6), correct the secret and repeat, before any scheduled job runs. Then run the checks in §5. The System Status endpoint test (`POST /test/endpoints`, `GET /test/quick-health`) also sends the secret, read from Render's own `EDGE_SHARED_SECRET`.
5. **Any other public copy of the front end** (for example a Render static site built from `.env.production`) is suspended or deleted. GitHub Pages may instead be switched off in the repository settings; the redirect page is the default.
6. **Rotate `API_KEY`/`REACT_APP_API_KEY`** once the lock is on: the old value is in the public repository's `gh-pages` history. Render `API_KEY`, GitHub secrets `API_KEY` and `REACT_APP_API_KEY`, then re-run `deploy.yml` (`credential_policy.md` §2).

## 4. Workflow Authentication Inventory

Every workflow in `.github/workflows/` that calls the production site or API, and how it authenticates once the lock is on. "Edge header" means `X-Edge-Secret` from the `EDGE_SHARED_SECRET` GitHub secret (curl `-H`, or a script reading the env var), alongside `X-API-Key`.

| Workflow | Trigger | Calls | Authentication |
|----------|---------|-------|----------------|
| `access-refusal-check.yml` | schedule | The site, `GET /positions` through the site and on Render; `GET /health` warm-up | None, on purpose: it checks that all three are refused |
| `ai-daily-cost-check.yml` | schedule | `POST /ai/check-daily-cost` | API key + edge header (curl) |
| `ai-endpoint-anomaly-check.yml` | schedule | `POST /ai/check-endpoint-anomalies` | API key + edge header (curl) |
| `alert-evaluation.yml` | schedule | `POST /alerts/evaluate` | API key + edge header (curl) |
| `api-key-cross-environment-check.yml` | schedule | `GET /health/detailed` on production and staging | Edge header on the two production probes only (`check_api_key_cross_environment.py`); staging probes unchanged |
| `backtest.yml` | schedule | `GET /health` warm-up; `POST /backtest/import` | Health: open. Import: API key + edge header (`import_backtest.py`) |
| `daily-snapshot.yml` | schedule | `GET /positions/analyze`, `POST /portfolio/snapshot`, `POST /signals/generate`, `POST /ops/purge-audit-logs` | API key + edge header (curl, 4 steps) |
| `health-check-alert.yml` | schedule | `GET /health`; the site address | None needed: `/health` stays open, and the site check expects the redirect to the Access sign-in |
| `market-data-volume-check.yml` | schedule | `GET /ops/api-call-attribution` | API key + edge header (`check_market_data_volume.py`) |
| `nightly-stop-update-staleness-check.yml` | schedule | `GET /health/scheduler` | API key + edge header (`check_nightly_stop_update_staleness.py`) |
| `nightly-stop-update.yml` | schedule | `POST /positions/nightly-stop-update` | API key + edge header (curl) |
| `post-deploy-stop-health.yml` | workflow_run, schedule | `GET /positions` | API key + edge header (`check_post_grace_stop_health.py`) |
| `rebalance-exit.yml` | schedule | `POST /signals/rebalance-exit` | API key + edge header (curl) |
| `risk-off-alerts.yml` | schedule | `POST /positions/risk-off-alerts` | API key + edge header (curl) |
| `screener-refresh.yml` | schedule | `POST /screener/run` | API key + edge header (curl) |
| `si05-weekly-digest.yml` | schedule | `POST /digest/si05/send` | API key + edge header (curl) |
| `st08-proxy-ip-verification.yml` | dispatch | `GET /health` | None needed: `/health` stays open |
| `deploy.yml` | push to main | Publishes the front end | Cloudflare API token (`CLOUDFLARE_API_TOKEN`) for `edge/deploy.sh` (lists the Worker's secret names, then `wrangler deploy`); `GITHUB_TOKEN` for the Pages redirect |
| `api-performance-baseline-measurement.yml` | dispatch | Staging API | Staging, unchanged (`STAGING_API_KEY`) |
| `staging-deploy.yml`, `staging-smoke-test.yml`, `staging-deploy-drift-check.yml`, `staging-nightly-jobs.yml` | push, schedule | Staging API, Render platform API | Staging, unchanged |
| `render-si05-log-query.yml` | dispatch | Render platform API (logs) | `RENDER_PLATFORM_API_KEY`; not the app API |
| `seed-preview.yml`, `si05-digest-staleness-check.yml`, `csv-export-content-regression-check.yml`, `provider-outage-check.yml`, `us-earnings-calendar-refresh.yml`, `repo-visibility-check.yml` | dispatch, schedule | Databases directly, local code or GitHub | No app API call |
| `smoke-tests.yml`, `lighthouse-ci.yml`, `validate-analytics.yml`, `frontend-production-build.yml`, Playwright | PR, push | A local build and a local or mocked API | No production call |

Evidence that each production row works after the lock is in §5.1. The one row still to be seen, `si05-weekly-digest.yml`, is tracked by `BLG-SEC-48`.

## 5. Checks (ST-09 AC 1 and AC 2)

Record each with the date in the running cycle's QA evidence log. The first full record is §5.1.

1. **Site, unauthenticated:** `curl -sI https://<EDGE_APP_URL>/` → a redirect to `<team>.cloudflareaccess.com` (or 403), never the app.
2. **API through the Worker, unauthenticated:** `curl -s -o /dev/null -w '%{http_code}' https://<EDGE_APP_URL>/api/positions` → 302 or 403.
3. **API direct, no edge header:** `curl -s -o /dev/null -w '%{http_code}' -H "X-API-Key: <key>" <Render URL>/positions` → 403.
4. **Old site:** the GitHub Pages URL serves only the redirect page (no `static/js`).
5. **Owner's browser:** sign in through Access; Dashboard, Positions and a write (e.g. a note) work.
6. **Health:** `<Render URL>/health` → 200; Render shows the service healthy.
7. **Workflows:** dispatch each production row of §4 once (or wait for its schedule) and record its run ID and conclusion.

### 5.1 Live Record, 2026-12-23 (ST-26, v9.21)

The lock went on 2026-12-21. All HTTP checks below were made without signing in, 2026-12-23 12:17–12:21 UTC.

| Check | Result |
|-------|--------|
| 1. Site, unauthenticated | 302 to the Cloudflare Access sign-in |
| 2. API through the Worker (`/api/positions`) | 302 to the Cloudflare Access sign-in |
| 3. API direct, no edge header (`/positions`, `/ai/journal-summary/history`) | 403. Sent without an API key; that a valid key does not help is covered by `tests/test_edge_secret_middleware.py` |
| 4. Old site | Redirect page only; no `static/js` |
| 5. Owner's browser | Signs in, Dashboard and Positions load, a small write saves (owner's confirmation, 2026-12-23) |
| 6. `/health` | 200 |
| Part B steps 3, 5, 6 | `FRONTEND_URL` updated; no other public copy of the production front end; API key rotated (owner's confirmation; both GitHub secrets were last changed 2026-12-21 11:54–11:55 UTC) |

**7. Workflows after the lock** (latest successful run):

| Workflow | Run | Date |
|----------|-----|------|
| `ai-daily-cost-check.yml` | 51262659919 | 2026-12-23 |
| `ai-endpoint-anomaly-check.yml` | 51085771694 | 2026-12-22 |
| `alert-evaluation.yml` | 51220312625 | 2026-12-23 |
| `api-key-cross-environment-check.yml` | 51069666728 | 2026-12-22 |
| `backtest.yml` (import) | 51271134449 | 2026-12-23 |
| `daily-snapshot.yml` | 51169971593 | 2026-12-22 |
| `deploy.yml` | 51329168306 | 2026-12-23 |
| `health-check-alert.yml` | 51304444890 | 2026-12-23 |
| `market-data-volume-check.yml` | 50860731792 | 2026-12-21 |
| `nightly-stop-update-staleness-check.yml` | 51246815098 | 2026-12-23 |
| `nightly-stop-update.yml` | 51230054595 | 2026-12-23 |
| `post-deploy-stop-health.yml` | 51092410945 | 2026-12-22 |
| `rebalance-exit.yml` | 51232933136 | 2026-12-23 |
| `risk-off-alerts.yml` | 51228048384 | 2026-12-23 |
| `screener-refresh.yml` | 51223104708 | 2026-12-23 |
| `si05-weekly-digest.yml` | 52182846244 | 2026-12-27 |
| `st08-proxy-ip-verification.yml` | Not run: manual only, and it calls only the open `/health` | — |

Pull request CI is unaffected: all 61 checks on PR #2502 passed on 2026-12-23. Four runs failed after the switch-on for reasons other than access: `alert-evaluation.yml` 50795075976 started at 11:55 UTC while the API key was being rotated, and passed at 11:58; `post-deploy-stop-health.yml` failed twice on a wrong field name (BLG-OPS-235); `backtest.yml` 51000140837 imported its data and then stopped on its own P&L-change alarm.

**Later the same day:** the owner made the GitHub repository private, because database backups and one workflow's log held portfolio data that signed-in GitHub users could read. GitHub Pages switched off with it, so the old address now answers 404 instead of redirecting. **Do not make the repository public again before `BLG-SEC-52` is complete:** the change merged, the owner's key tested on an encrypted backup, and the older plain dumps and run logs deleted. Merging the change alone is not enough. `BLG-OPS-245` covers the CI minutes limit and the lost branch protection.

**2026-12-29:** the repository is public again, by the owner's decision, and the owner closed `BLG-SEC-52` the same day. That item records what was checked and what has no record. GitHub Pages is still off (the old address answers 404).

## 6. Rollback

- **API refuses legitimate calls:** remove `EDGE_SHARED_SECRET` from Render and redeploy. The API is then open to `X-API-Key` alone, as before v9.20.
- **Worker or Access problem:** unset the `EDGE_DEPLOY` variable and re-run `deploy.yml` to republish GitHub Pages (this re-exposes the app; treat as an incident and record it in `credential_policy.md` §1.1). **Not available while the repository is private on the free plan:** Pages is off. Roll the Worker back to its previous version in the Cloudflare dashboard instead (Worker → Deployments).

### 6.1 When the Daily Refusal Check Alerts

`access-refusal-check.yml` calls the site, a data endpoint through the site and the same endpoint on Render every day at 06:25 UTC with no token, and sends a Telegram message if any of them answers with anything but a refusal. Treat a message that does not start with TEST as an incident.

| The message names | Likely cause | Do this |
|---|---|---|
| The site, or the data endpoint through it, any other answer | Access is off or changed on the Worker's address, and the Worker's own token check is not refusing | Put Access back (§3 Part A step 3). If you cannot do it at once, disable the Worker's `workers.dev` address in the Cloudflare dashboard |
| The site, or the data endpoint through it, HTTP 403 | Access is off, but the Worker's own token check still refuses, so no data is open | Put Access back (§3 Part A step 3) |
| Render, HTTP 401 | `EDGE_SHARED_SECRET` is missing on Render. The API key still protects the data | Set it again and redeploy (§3 Part B step 4) |
| Render, any other answer | Both checks on Render are off: `EDGE_SHARED_SECRET` and `API_KEY` | Set both and redeploy, or suspend the service until they are set |

Then run the checks in §5, and record the exposure in `credential_policy.md` §1.1. If a run fails with no message, open it and read its log first: it may name an open address that Telegram could not report. If it only says "No usable answer" (an outage, or Cloudflare blocked the call), run it again by hand.

**To test the alert:** Actions → *Access Refusal Check* → Run workflow, with the test box ticked. It also checks the open `/health` route as if it had to refuse, so one message starting with TEST arrives and the run passes.

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.9 | 2026-12-30 | ST-66 (BLG-OPS-243, EPIC-05, v9.22): §4 gains `access-refusal-check.yml`; §6.1 says what to do when it alerts. |
| 1.8 | 2026-12-29 | §5.1: the weekly digest ran after the lock (BLG-SEC-48, ST-26, v9.21). |
| 1.7 | 2026-12-29 | §5.1: BLG-SEC-52 closed by the owner. |
| 1.6 | 2026-12-29 | §5.1: the repository is public again, by the owner's decision, with BLG-SEC-52 still open. |
| 1.5 | 2026-12-23 | BLG-SEC-52: §5.1 lists what must be done before the repository is public again. |
| 1.4 | 2026-12-23 | The repository became private (owner's decision): §2, §5.1 and §6 say GitHub Pages is off, and §5.1 says what must ship before it is public again (BLG-SEC-52). |
| 1.3 | 2026-12-23 | ST-26 (BLG-SEC-48, EPIC-03, v9.21): §5.1 records the live checks; §4 gains the v9.21 workflows and the site check. |
| 1.2 | 2026-12-23 | ST-27 (BLG-OPS-234, EPIC-03, v9.21): §3 Part A step 6 says the Worker value must be type Secret, why, and what to do when the deploy check stops. The deploy log shows only wrangler lines that cannot hold a variable value, and preview URLs are off (`edge/wrangler.toml`). `API_ORIGIN`, `ACCESS_TEAM_DOMAIN` and `ACCESS_AUD` still appear in the step's settings: they are not confidential (the sign-in redirect and this repository show them to anyone). |
| 1.1 | 2026-12-18 | §3 rewritten as Part A (before merge; done by the owner 2026-12-18: dashboard-created Worker, Access on the Worker URL for all traffic, Cloudflare account login, 1-month session, token name/permission/12-month expiry) and Part B (after merge: switch, lock, rotate). |
| 1.0 | 2026-12-18 | Created. ST-09 (BLG-SEC-48, EPIC-02, v9.20). |
