**Owner:** Infrastructure & Operations Owner
**Class:** Reference Document (Class 3)
**Status:** Active
**Last Updated:** 2026-12-23 (ST-26, BLG-SEC-48, EPIC-03, v9.21 — production front end is the access-layer Worker); prior — 2026-12-23 (ST-16, BLG-OPS-232, EPIC-02, v9.21 — §6: nightly position jobs on staging); prior — 2026-12-18 (ST-11, BLG-BE-247, EPIC-02, v9.20 — `readonly_staging` needs `BYPASSRLS` once RLS is on, or it reads no rows); prior history retained — see prior entries in version control
**Cycle:** 2026-03-15__release-v1.10 (ST-01); 2026-09-15__release-v9.5 (ST-14)

---

# Staging Environment Setup Runbook

## Architecture Decision

**Approach:** Render (API Web Service + Static Site) + Supabase (separate project)

| Component | Production | Staging |
|-----------|-----------|---------|
| Frontend | Cloudflare Worker behind Cloudflare Access (`docs/ops/access_control_runbook.md`); GitHub Pages only redirects to it | Render Static Site (`trading-assistant-staging.onrender.com`) |
| API | Render Web Service (`trading-assistant-api-c0f9.onrender.com`) | Render Web Service (`trading-assistant-api-staging.onrender.com`) |
| Database | Supabase (production project) | Supabase (staging project — separate) |

**Rationale:** Same platform as production (no new vendors). React app uses `HashRouter` so no path-routing config needed on Render Static Site. Free tier sufficient for staging load.

**Note on service names:** Render service names are globally unique. If `trading-assistant-api-staging` or `trading-assistant-staging` are taken, choose alternative names and update:
- `backend/config.py` `CORS_DEFAULT_ORIGINS["staging"]` (the staging frontend URL), or set `CORS_ALLOWED_ORIGINS` on the staging API (see `docs/infrastructure/cors_allow_list.md`)
- `render.yaml` service names and `fromService` reference

---

## Section 1 — Supabase: Create Staging Project

**These steps must be completed FIRST. The staging DATABASE_URL is required before creating the Render services.**

### 1.1 Create the project

1. Go to [supabase.com](https://supabase.com) → Dashboard → **New project**
2. Name it: `trading-assistant-staging`
3. Set a strong database password (save it — needed for connection string)
4. Choose the same region as production (to minimise latency for comparison testing)
5. Click **Create new project** and wait for provisioning (~2 minutes)

### 1.2 Copy schema from production

The staging database must have the same schema as production. Use `pg_dump` to export the schema only (no data):

```bash
# Get your production DATABASE_URL from Render dashboard (Environment tab of the API service)
# It looks like: postgresql://postgres.[ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres

pg_dump "$PROD_DATABASE_URL" \
  --schema-only \
  --no-owner \
  --no-acl \
  --no-comments \
  -f staging_schema.sql
```

Then apply to staging:

```bash
# Get the staging DATABASE_URL from the Supabase staging project:
# Project Settings → Database → Connection string → URI (use the "Transaction" pooler URI for port 6543)

psql "$STAGING_DATABASE_URL" -f staging_schema.sql
```

**Alternative (Supabase UI):**
If `pg_dump` is not available locally, use the Supabase SQL Editor to recreate tables. The required tables are:

| Table | Key columns |
|-------|-------------|
| `portfolios` | id (uuid PK), cash (numeric), last_updated (timestamp) |
| `positions` | id, portfolio_id (FK), ticker, market, entry_date, entry_price, fill_price, fill_currency, fx_rate, shares, total_cost, fees_paid, fee_type, initial_stop, current_stop, current_price, atr, holding_days, pnl, pnl_pct, status, entry_note, tags (text[]), updated_at, exit_date |
| `trade_history` | id, portfolio_id, position_id, ticker, market, entry_date, exit_date, shares, entry_price, exit_price, total_cost, gross_proceeds, net_proceeds, entry_fees, exit_fees, pnl, pnl_pct, holding_days, exit_reason, entry_fx_rate, exit_fx_rate, entry_note, exit_note, tags (text[]) |
| `settings` | id (uuid PK), created_at, updated_at, + all settings columns (replicate from production) |
| `cash_transactions` | id, portfolio_id, type, amount (numeric), date, note, created_at |
| `portfolio_history` | id, portfolio_id, snapshot_date, total_value, cash_balance, positions_value, total_pnl, position_count, created_at; UNIQUE(portfolio_id, snapshot_date) |
| `signals` | id, portfolio_id, ticker, market, signal_date, rank, momentum_percent, current_price, price_gbp, atr_value, volatility, initial_stop, suggested_shares, allocation_gbp, total_cost, status, updated_at, created_at; UNIQUE(portfolio_id, ticker, signal_date) |
| `tickers` | id, ticker |
| `trade_reflections` | id, trade_id (FK → trade_history, UNIQUE), trade_rationale, what_worked, what_didnt_work, discipline_assessment, key_takeaway, created_at, updated_at |

**Strongly recommend `pg_dump` approach** — it guarantees schema parity.

### 1.3 Seed a portfolio record

The API requires at least one portfolio record to function:

```sql
INSERT INTO portfolios (id, cash, last_updated)
VALUES (gen_random_uuid(), 10000.00, NOW());
```

Run this in the Supabase SQL Editor for the staging project.

### 1.4 Get the staging DATABASE_URL

1. Supabase staging project → **Project Settings** → **Database**
2. Under **Connection string**, select **URI**
3. Use the **Transaction** pooler URI (port `6543`) — this is what Render needs
4. Copy the full string: `postgresql://postgres.[ref]:[password]@aws-0-[region].pooler.supabase.com:6543/postgres`
5. **Save this securely** — you will set it as a Render environment variable in Section 3.

---

## Section 2 — Render: Deploy Staging Services via Blueprint

The `render.yaml` file in the repo root defines both staging services. Use the Render Blueprint feature to deploy them.

### 2.1 Create services via Blueprint

1. Go to [render.com](https://render.com) → Dashboard → **New** → **Blueprint**
2. Connect to the `sachiv1984/swing-trading-model` GitHub repository
3. Render will detect `render.yaml` and show 2 services:
   - `trading-assistant-api-staging` (Web Service)
   - `trading-assistant-staging` (Static Site)
4. Review and click **Apply** (do NOT set `DATABASE_URL` yet — do it in the next section)

> **If service names are taken:** Rename to e.g. `trading-assistant-api-stg` and `trading-assistant-stg`. Update the staging frontend URL in `backend/config.py` `CORS_DEFAULT_ORIGINS["staging"]` (or set `CORS_ALLOWED_ORIGINS` on the staging API), and update `render.yaml` accordingly before deploying.

### 2.2 Confirm auto-deploy settings

After Blueprint deploys, verify each service:

**trading-assistant-api-staging (Web Service):**
- Settings → **Branch:** `main`
- Settings → **Auto-Deploy:** Yes (deploys on every push to `main`)

**trading-assistant-staging (Static Site):**
- Settings → **Branch:** `main`
- Settings → **Auto-Deploy:** Yes

---

## Section 3 — Render: Set DATABASE_URL Secret

The `DATABASE_URL` is marked `sync: false` in `render.yaml` — it must be set manually to avoid committing the secret to the repo.

1. Render Dashboard → `trading-assistant-api-staging` → **Environment**
2. Click **Add Environment Variable**
3. Key: `DATABASE_URL`
4. Value: the staging Supabase connection string from Section 1.4
5. Click **Save Changes**
6. Render will automatically redeploy the API service

---

## Section 4 — Verify Deployment

### 4.1 Verify staging API

```bash
curl https://trading-assistant-api-staging.onrender.com/health
# Expected: {"status": "ok", ...}

curl https://trading-assistant-api-staging.onrender.com/health/detailed
# Expected: database connectivity confirmed, no errors
```

### 4.2 Verify staging frontend

1. Visit `https://trading-assistant-staging.onrender.com` in a browser
2. Confirm the app loads and connects to the staging API (not production)
3. Check browser network tab: API calls should go to `trading-assistant-api-staging.onrender.com`

### 4.3 Verify isolation

Confirm staging and production are fully isolated:
- Action in staging (e.g. add a test position) must NOT appear in production
- Production database must be unaffected by staging activity

---

## Section 5 — CORS: Update if Service Names Changed

The CORS allow-list is chosen per environment (ST-43, v9.14, BLG-SEC-43); defaults and precedence are in `docs/infrastructure/cors_allow_list.md`. `render.yaml` sets `DEPLOY_ENV=staging` on the staging API, which allows the staging frontend and `http://localhost:3000`.

If you used different Render service names than those in `render.yaml`, either:

1. set `CORS_ALLOWED_ORIGINS` on the staging API in the Render dashboard to the actual staging frontend URL (comma-separated if more than one), or
2. replace `https://trading-assistant-staging.onrender.com` in `backend/config.py` `CORS_DEFAULT_ORIGINS["staging"]` and commit it through the normal EPIC branch flow.

A staging API whose name does not end in `-staging` and has no `DEPLOY_ENV` resolves to `production` and rejects the staging frontend, so keep `DEPLOY_ENV=staging` set.

---

## Section 6 — Render Free Tier Considerations

- **API (Web Service):** Free tier spins down after 15 minutes of inactivity. First request after spin-down takes ~30 seconds. Acceptable for QA use; not suitable for production load testing.
- **Static Site:** Always on, no spin-down.
- **Auto-deploy on push to main:** Both services will redeploy. API redeploy takes ~2–3 minutes.
- **Nightly position jobs (ST-16, BLG-OPS-232, v9.21):** `.github/workflows/staging-nightly-jobs.yml` refreshes staging's risk-off flags and trailing stops at 23:20 UTC on weekdays. Before a staging check that depends on them, run it by hand: GitHub → Actions → "Staging Nightly Position Jobs" → Run workflow. It does not evaluate alerts unless you tick **evaluate_alerts**, because staging sends its alerts to the owner's Telegram chat. A new stock split on a staging position can still send one "confirm the split" notice from it. The screener, daily snapshot and rebalance jobs run on production only.

---

## Section 7 — Access for Director of Quality

The staging URLs are public (no authentication on the Render services themselves). Share with Director of Quality:

- **Staging frontend:** `https://trading-assistant-staging.onrender.com`
- **Staging API health:** `https://trading-assistant-api-staging.onrender.com/health`
- **Note:** API may take 30–60 seconds to respond on first access (free tier spin-up). Refresh once if the frontend shows a loading error.

---

## Section 8 — Read-Only Access for Sprint-Execution Sessions (ST-14, BLG-OPS-162, EPIC-02, v9.5)

Interactive Claude Code sprint-execution sessions previously had no `DATABASE_URL` configured at all — every story whose AC called for verification against real/live-shaped staging data had to be delivered against synthetic fixtures, disclosed as pending real-data verification (a recurring pattern across v9.2–v9.4). Fixed by provisioning a dedicated, read-only Postgres role on the staging Supabase project, scoped so it cannot mutate any table.

**Provisioning (one-time, Supabase SQL Editor on the staging project):**
```sql
CREATE ROLE readonly_staging WITH LOGIN PASSWORD '<a-strong-password>';
GRANT USAGE ON SCHEMA public TO readonly_staging;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO readonly_staging;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO readonly_staging;
ALTER ROLE readonly_staging BYPASSRLS;
```
**Row-level security (added 2026-12-18, ST-11, BLG-BE-247, v9.20):** every `public` table has RLS on with no policies (`data_model.md` DS-46). Without `BYPASSRLS` this role reads no rows, with no error, so counts read through it would be silently 0. `BYPASSRLS` does not widen what it may do: it is still `SELECT` only.

The last line ensures the grant also applies to any tables added after this role is created, not just what existed at provisioning time.

**Delivery mechanism:** the connection string (`postgresql://readonly_staging:<password>@<staging-host>:5432/postgres`) is set as a `DATABASE_URL` environment variable in the shell that launches the Claude Code session — never as a GitHub Actions repo secret (those are never readable by an interactive session, only by workflow runs) and never pasted as chat text or committed to the repo. A Claude Code session must be freshly started (not merely resumed in an already-running process, and not just a new terminal tab) after the environment variable changes, since env vars are fixed at process start.

**Verified 2026-09-18 (live end-to-end smoke test, this story's own AC-03):**
- Connects successfully: `current_user = readonly_staging`, `current_database = postgres`.
- Real read confirmed: `SELECT count(*) FROM portfolios` returned real data (not a stub/fixture).
- Write correctly rejected: `UPDATE portfolios SET last_updated = now()` → `ERROR: permission denied for table portfolios` (confirmed against a real column — an earlier attempt against a nonexistent column was discarded as an invalid test, since a column-does-not-exist error doesn't prove permission enforcement).

**Operational notes for future rotation:** if this password is ever rotated, the connection string must not contain an unescaped `@`, `:`, `/`, `?`, or `#` in the password itself (these are URI-reserved characters and will break `postgresql://user:pass@host` parsing if not percent-encoded) — simplest is to avoid them entirely when choosing a new password. **Before rotating any GitHub Actions repo secret referenced elsewhere in this document (e.g. `STAGING_DATABASE_URL`), check `docs/ops/github_actions_secrets_ownership_map.md` first** — it inventories every workflow that consumes each secret and the access level each one needs, so a rotation doesn't silently narrow a secret below what a consuming workflow requires (ST-15, BLG-OPS-163, EPIC-04, v9.6).

**Pre-approved query patterns for governed-session gate re-checks (ST-18, BLG-OPS-170, EPIC-04, v9.8):** `roadmap_prompt.md` STEP 2.3 permits this read-only role's opportunistic use for "a single aggregate read... as context" when re-checking a roadmap gate condition (e.g. SI-02's closed-trade-count threshold), but until now no single document stated which specific query shapes count as pre-approved — each session had to re-derive the boundary from scratch, and in practice usually deferred or asked for confirmation instead. The boundary, decided by the Infrastructure & Operations Owner (ESC-EXEC-20260929-02, 2026-09-29):

- **Pre-approved, no confirmation needed:** a `SELECT COUNT(*)` (or `COUNT(*)` with a simple `JOIN`/`WHERE` — no row-level columns in the result) aggregate query, against a table already named in an existing roadmap gate condition in `claude/roadmap/current_roadmap.md`. The current example is the SI-02 gate's own query (`current_roadmap.md`, SI-02 Arc 5 Later horizon row): `SELECT COUNT(*) FROM trade_history th JOIN trade_plans tp ON th.id = tp.position_id WHERE th.pnl IS NOT NULL` — i.e. `trade_history` and `trade_plans` are pre-approved tables for this shape of query today. A future gate condition that names a different table extends this list the same way, without needing a fresh sign-off each time a new gate is added — the boundary is the *shape* (aggregate count, named-gate table), not a fixed table list requiring re-approval per addition.
- **Out of scope — still requires confirmation each time:** any query returning row-level data (actual column values beyond a count); any query against a table not already named in an existing gate condition; any query whose `JOIN`/`WHERE` shape goes beyond what the existing gate condition itself specifies. This mirrors the already-settled "no production credential provisioning" boundary (`BLG-GOV-279`) — this allow-list narrows what's pre-approved *within* the already-provisioned staging credential, it does not widen it.
- A pre-approved query result must still be cited per `roadmap_prompt.md` STEP 2.3's existing rules: explicitly labelled as a *staging* read (never conflated with a production `**Last formally confirmed:**` value), and the connection string itself is never printed.

---

## Acceptance Criteria Checklist

- [ ] Staging frontend accessible at a stable URL (≠ production URL)
- [ ] Staging API accessible and returns healthy status
- [ ] Frontend and backend both running — app loads and functions end-to-end
- [ ] Database uses seeded data set (staging Supabase project with portfolio record)
- [ ] Staging database is isolated from production (separate Supabase project)
- [ ] Director of Quality can access staging URL
- [ ] Hosting approach documented (this file — same-platform Render + Supabase approach)
