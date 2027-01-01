**Owner:** Cybersecurity & Trust Lead
**Class:** Supporting Document (Class 2) — Living Reference
**Status:** Active
**Version:** 1.13
**Last Updated:** 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — main Alpaca key rotated, next due 2028-01-01); prior — 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — §1 and §2: paper trading key pair added; Alpaca scope, Telegram storage and last rotation dates corrected); prior — 2026-12-30 (ST-70, EPIC-05, v9.22, BLG-SEC-50 — §1.1: a host-root `robots.txt` is no longer needed); prior history retained — see prior entries in version control
**Source:** BLG-SEC-05 (v3.2 ST-15)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Credential Policy

**Purpose:** Inventory of all production API credentials, their storage locations, rotation policy, and incident response procedures.

**Maintenance Obligation:** This document is a mandatory living reference. Updating it is a required step whenever a credential is added, rotated, or retired. This update obligation applies to all contributors — do not rotate or retire a credential without updating this document in the same commit/PR. The rotation procedure in §3 references this obligation explicitly.

---

## 1. Credential Inventory

| Credential | Environment Variable | Service | Storage | Scope | Last Rotation |
|------------|---------------------|---------|---------|-------|--------------|
| Alpaca API Key | `APCA_API_KEY_ID` | Alpaca Markets | Render environment variables | US prices and news only, as the code uses it | 2027-01-01 (next due 2028-01-01) |
| Alpaca Secret Key | `APCA_API_SECRET_KEY` | Alpaca Markets | Render environment variables | Paired with API Key | 2027-01-01 (next due 2028-01-01) |
| Alpaca paper trading key pair | `ALPACA_PAPER_API_KEY`, `ALPACA_PAPER_SECRET_KEY` | Alpaca Markets, paper account | **Not set on Render** (told by the owner, 2027-01-01) | Paper orders and positions; no real money | Not applicable: not set |
| Anthropic API Key | `ANTHROPIC_API_KEY` | Anthropic Claude API | Render environment variables | Every AI feature | 2026-11-11 |
| Telegram Bot Token | `TELEGRAM_BOT_TOKEN` | Telegram Bot API | Render environment variables; GitHub Actions secret | Alert delivery | Unknown (pre-v3.0); next due 2027-07-26 |
| Telegram Chat ID | `TELEGRAM_CHAT_ID` | Telegram Bot API | Render environment variables; GitHub Actions secret | Alert delivery (destination chat) | Unknown (pre-v3.0); next due 2027-07-26 |
| Frontend API Key | `REACT_APP_API_KEY` | Internal backend | CI/build environment; embedded in the front-end bundle, which is served only behind Cloudflare Access since 2026-12-21 | Frontend → backend auth header. **Full read and write scope:** the same value as the backend `API_KEY`, accepted on every route except `OPTIONS` and `GET /health` (see §1.1); useless without the edge shared secret | 2026-12-21 |
| Supabase MCP sign-in (production, read-only) | None (OAuth token, not an env var) | Supabase MCP server (`mcp.supabase.com`), used by Claude Code sessions | Claude Code credential store on the machine running the session (`~/.claude/.credentials.json`, mode 600, key `mcpOAuth`); never in the repo | Configured: production project only, `read_only=true`, features `database,debugging,docs`. OAuth grant: wider (see §1.2) | Authorised 2026-12-14 |
| Cloudflare API token `github-actions-deploy-swing-trading-model` | `CLOUDFLARE_API_TOKEN` (+ `CLOUDFLARE_ACCOUNT_ID`, not secret) | Cloudflare API, used by `deploy.yml` to deploy the access-layer Worker (ST-09, BLG-SEC-48) | GitHub Actions repository secret only | Account → Workers Scripts → Edit, owner's account only; expires 12 months after creation | Created 2026-12-18 |
| Edge shared secret | `EDGE_SHARED_SECRET` | Worker → Render: proves a request came through the access layer (`X-Edge-Secret`) | Owner's password manager; Worker secret; GitHub Actions secret; Render production env | Any request to the production API (with `X-API-Key`); not a user credential | Created 2026-12-18; rotated 2026-12-21 (BLG-OPS-234) |
| Alpha Vantage API Key | `ALPHA_VANTAGE_API_KEY` | Alpha Vantage earnings calendar (free tier, 25 calls a day) | Render environment variables; GitHub Actions secret | Read-only public market data; no account or trading access | Active; created 2026-12-23, set on staging, production and GitHub Actions |

### Storage Notes

All backend secrets are stored as Render environment variables (encrypted at rest by Render). They are never committed to source code or `.env` files in the repository.

Frontend secrets (`REACT_APP_API_KEY`) are embedded in the built JS bundle, so the key is readable by anyone who can load the app. Since 2026-12-21 that is only the owner, behind Cloudflare Access; before then the bundle was public on GitHub Pages. It is **not** a low-sensitivity token (the v1.0 wording): it carries the backend's full write scope. See §1.1.

### 1.1 Frontend API Key: Write Scope and Accepted Risk

**Classification (v1.1, ST-27, BLG-SEC-42, 2026-10-15):** full-write-scope credential, publicly exposed by design. *(Until 2026-12-21; the bundle is now behind Cloudflare Access.)*

**Write scope (verified 2026-10-15 against `backend/main.py` `api_key_middleware`):** the backend checks a single `API_KEY` on every request except `OPTIONS` (CORS preflight) and `GET /health`. The frontend sends that same value, so `REACT_APP_API_KEY` authorises all 150 routes, of which 61 are writes (`POST`/`PUT`/`PATCH`/`DELETE`). These include:
- settings writes (`POST /settings`, `PATCH /settings/{settings_id}`)
- position entry and exit, and cash transactions
- stop recomputation (`GET /positions/analyze`, which writes stops; `POST /positions/nightly-stop-update`)
- signal generation, alert evaluation and backtest import
- `POST /ops/purge-audit-logs`

**Decision: Product Owner accept-risk (option (b) of ESC-EXEC-20261015-01), 2026-10-15.** The Product Owner (human, in-session) accepted the risk rather than scoping a narrower frontend key (option (a)).
- **Reason:** single-user app with no other users' data at risk. Option (a) needs a second key, a route allowlist and new secrets on Render, GitHub Pages and GitHub Actions, beyond this story's scope.
- **What the acceptance covers:** anyone who reads the bundle can call any authenticated route, including the writes above. Settings writes are audit-logged in `settings_change_log` (DS-33, BLG-SEC-41) with `request_source` `api` for non-UI callers, so a settings change made outside the Settings page is visible.
- **Review triggers:** revisit this decision, and treat option (a) as required, if any of these occurs: a second user or shared access; a live (non-paper) broker or real-money integration; any sign of calls not made by the owner (unexpected settings-log `api` rows, unexplained positions or cash transactions, Render logs from unknown clients); or at each quarterly dependency/security review.
- **Rotation note:** the §2 trigger "public exposure" cannot apply literally to a key that is public by design. Read it as "evidence of use by anyone other than the owner", one of the review triggers above. *(Superseded 2026-12-23: the key is no longer public, so the trigger applies literally again.)*

**Re-review: Cybersecurity & Trust Lead and Product Owner, 2026-11-19 (ST-05, BLG-SEC-46, `ESC-EXEC-20261119-01`).** Both roles held by the user, decided in session.
- **What the 2026-10-15 acceptance did not weigh:** read access. The front end has no sign-in (`AuthContext.js` hard-codes one user), its URL is public and named in the public repository's `package.json`, there is no `robots.txt` or `noindex`, and the bundle's key authorises every read. Anyone who finds the URL can read the owner's real positions, cash, P&L and journal entries. The public source map (`BLG-OPS-221`) made the bundle easier to read. *Update 2026-12-14:* it has not been published since v9.19 ST-16 (the live `main.*.js.map` returns 404, checked 2026-12-14), but the minified bundle, and the key in it, are still public, so the read-access risk above is unchanged.
- **Decision: the acceptance no longer covers read access.** "Single-user app with no other users' data at risk" is true but misses the point: the data at risk is the owner's own financial record. A read-only or allowlisted key (option (a)) does not help, because it still exposes every read.
- **Remedy:** put access control in front of the static site and the API, so only the owner can load the app or call it (for example Cloudflare Access or an authenticating proxy) — filed as `BLG-SEC-48`, provisional target v9.20 (the roadmap's conditional v9.20 access row).
- **Interim, until the remedy ships:** add `noindex` and a disallow-all `robots.txt` so search engines do not list the site — filed as `BLG-SEC-49`. This reduces discoverability only; it is not access control.
  - **Done 2026-12-14 (v9.19 ST-26, EPIC-04):** `public/index.html` and `public/404.html` carry `<meta name="robots" content="noindex, nofollow">`, and `public/robots.txt` disallows all paths (checked in the production build output; `tests/test_public_noindex.py`). **Limit:** the app is a GitHub Pages project site, so `robots.txt` is served at `/swing-trading-model/robots.txt`, where crawlers do not read it; they read only the host root, `https://sachiv1984.github.io/robots.txt` (404 on 2026-12-14, served from a separate user-site repository). The `noindex` tag is the control that works. A host-root `robots.txt` is filed as `BLG-SEC-50` (Cybersecurity & Trust Lead ruling, 2026-12-14).
  - **Host-root `robots.txt` not needed (2026-12-30, v9.22 ST-70, `BLG-SEC-50`):** the site moved behind Cloudflare Access (`BLG-SEC-48`) and GitHub Pages is off, so there is no public page left to hide from a crawler. `https://sachiv1984.github.io/robots.txt` and `/swing-trading-model/` both answered 404 on 2026-12-30.
- **Write access:** the 2026-10-15 acceptance of write scope stands until `BLG-SEC-48` ships, and ends with it. *Ended 2026-12-23: see Remedy in place below.*
- **Remedy status, 2026-12-18 (v9.20 ST-09, `BLG-SEC-48`): built, not yet in place.** The access layer is in the repository: a Cloudflare Worker on a free `workers.dev` address behind Cloudflare Access serves the app and forwards `/api` to Render with a shared secret (`X-Edge-Secret`), and Render refuses requests without it (`EDGE_SHARED_SECRET`, `backend/main.py` `edge_secret_middleware`); GitHub Pages becomes a redirect page. It takes effect when the owner completes `docs/ops/access_control_runbook.md` §3 (`DEL-20261218-01`). Until the §5 checks are recorded, the read-access risk above is open and the 2026-10-15 write-scope acceptance still stands. *(Superseded by the next bullet.)*
- **Remedy in place, 2026-12-23 (v9.21 ST-26, `BLG-SEC-48`).** The owner switched the access layer on and rotated the key on 2026-12-21. An unauthenticated request to the site or to `/api` is sent to the Cloudflare sign-in, and a direct call to the API is refused with 403 (checked 2026-12-23; `docs/ops/access_control_runbook.md` §5.1). **The 2026-10-15 acceptance has ended, for reads and writes:** nobody without the owner's Cloudflare sign-in can load the app, and the key alone no longer opens the API. The key that was public in the `gh-pages` history no longer works. If the access layer is ever rolled back (runbook §6), the exposure returns with no acceptance covering it: treat it as an incident. This covers the app and the API only: database backups and run logs on GitHub are a separate exposure, closed by making the repository private on 2026-12-23 and tracked by `BLG-SEC-52`.
- **What the frontend sends (v9.20 ST-12, `BLG-FE-230`):** only `X-API-Key`. The unused bearer-token path (`Authorization: Bearer` from a `localStorage` token, which no backend code read) and the dead client methods are removed; a Playwright check (`tests/e2e/request-auth-headers.spec.js`) asserts no request carries `Authorization`.
- **Review triggers (updated):** in addition to the triggers above, revisit at once if `BLG-SEC-48` slips past v9.20, if the URL is found indexed or linked anywhere public, or if any read of the API from a client other than the owner's is seen in Render logs.

### 1.2 Supabase MCP Sign-In

**Added:** v1.5, ST-10 (BLG-SEC-51, EPIC-02, v9.20), 2026-12-18.

- **What it is:** the OAuth sign-in that lets Claude Code sessions read the production database through Supabase's MCP server (`supabase` MCP server, added 2026-12-14 in local scope in `~/.claude.json`, not in the repository).
- **Owner:** the user, as Cybersecurity & Trust Lead and Supabase account holder. Only the owner signs in or re-authorises it.
- **Where it is stored:** Claude Code's credential store on the machine running the session: `~/.claude/.credentials.json` (file mode 600, key `mcpOAuth`) on Linux, the system keychain on macOS. It is never written to the repository, a cycle file or a GitHub secret.
- **Configured scope (what the session's tools can do):** the server URL pins the production project (`project_ref`), sets `read_only=true` (queries run as Supabase's read-only database role) and enables only the `database`, `debugging` and `docs` features. Tools: `execute_sql`, `list_tables`, `list_extensions`, `list_migrations`, `query_logs`, `get_advisors`, `get_issues`, `search_docs`.
- **OAuth grant's scope (what the token itself allows):** the grant is made to the Supabase account for the chosen organisation, with that account's permissions on the Management API. It is not limited to one project or to reads. The read-only limit comes from the server configuration above, not from the token. Anyone holding the token could call the Management API directly, including writes and other projects in the organisation.
- **Usage rule:** every query is shown to the user before it runs, and only read-only queries are run (`supabase_mcp_prod_read` practice since 2026-12-14). Production writes never go through it; they are Human-Delegation, run by the owner.
- **How to revoke:** (1) `claude mcp remove supabase` on each machine where it was added (removes the server and stops its use); (2) in the Supabase dashboard's account settings, revoke the MCP app in the list of authorised (OAuth) apps, which invalidates the token. Do both: step 1 alone leaves a valid token in the credential store.
- **Review rule:** reviewed at each quarterly dependency and security review, and at once on any trigger: a new machine or person needs it; a change to the configured features, project or `read_only`; the token is found anywhere outside the credential store; or any Supabase account or audit-log activity the owner did not make. Revoke it (both steps) if it has not been used for 90 days. On suspected compromise, revoke at once, then re-authorise only if still needed. Widening the configured scope means removing and re-adding the server, recorded here with the date.

---

## 2. Rotation Policy

| Credential | Rotation Frequency | Trigger-Based Rotation |
|------------|-------------------|-----------------------|
| Alpaca API Key + Secret | Every 12 months minimum | Immediately on: suspected compromise, staff departure with access, any security incident |
| Alpaca paper trading key pair | None while not set; every 12 months once set | Immediately on: suspected compromise |
| Anthropic API Key | Every 12 months minimum | Immediately on: suspected compromise, billing anomaly |
| Telegram Bot Token | On demand (no fixed schedule) | Immediately on: suspected compromise |
| Frontend API Key | Per major release or on compromise | Immediately on: public exposure |
| Supabase MCP sign-in | Reviewed quarterly; revoked after 90 days unused (§1.2) | Immediately on: suspected compromise, token found outside the credential store, unexplained Supabase account activity |
| Cloudflare API token (deploy) | Every 12 months (the token expires; renew in early December, create the new one, replace `CLOUDFLARE_API_TOKEN`, delete the old) | Immediately on: suspected compromise, the token appearing in a log or anywhere outside GitHub secrets |
| Alpha Vantage API Key | Every 12 months minimum | Immediately on: suspected compromise, or the daily allowance used up by calls this app did not make |
| Edge shared secret | Every 12 months minimum, and with every `API_KEY` rotation | Immediately on: suspected compromise. Rotate in this order: Worker secret and GitHub secret, then Render, then dispatch one API workflow (runbook §3 Part B step 4) |

---

## 3. Alpaca Key Rotation Procedure

This is the step-by-step procedure for rotating Alpaca API credentials. Follow in order.

**Pre-rotation checklist:**
- [ ] Confirm new key has been generated in Alpaca dashboard (do not revoke old key yet)
- [ ] Confirm no active live trading jobs are running

**Steps:**

1. Log in to the [Alpaca dashboard](https://alpaca.markets) and generate a new API key pair.
2. Copy the new `API Key ID` and `Secret Key` — the secret is shown only once.
3. In Render dashboard: go to **Environment** for the backend service.
4. Update `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` with the new values.
5. Trigger a manual redeploy of the backend service on Render.
6. Validate (see §4 Validation).
7. Once validation passes, revoke the old key in the Alpaca dashboard.
8. Update this document:
   - Set **Last Rotation** for Alpaca credentials to today's date.
   - Note who performed the rotation and why.
9. Commit the updated `credential_policy.md` (no secrets in the commit — only the date/metadata update).

---

## 4. Validation After Rotation

After rotating any credential, validate before revoking the old key:

| Credential | Validation Step |
|------------|----------------|
| Alpaca | Hit `GET /screener/results` and confirm data loads; check `GET /market/status` returns regime data |
| Anthropic | Trigger `POST /digest/generate` (weekly digest) and confirm AI content is generated |
| Telegram | Send a test alert; confirm it appears in the configured chat |
| Frontend API Key | Load app in browser; confirm pages load without 401/403 errors |

---

## 5. Incident Response

If a credential is suspected compromised:

1. **Immediately rotate** — do not wait for a scheduled window. Follow the rotation procedure for the affected credential.
2. **Revoke the old key** immediately after confirming the new one works.
3. **Check audit logs** — review Render access logs and Alpaca/Anthropic usage dashboards for anomalous calls in the 48h window before discovery.
4. **Document** — record the incident, timeline, and response in `docs/operations/` or the appropriate governance record.
5. **Notify** — inform the Product Owner and relevant team leads.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.13 | 2027-01-01 | ST-75 (BLG-SEC-56, EPIC-05, v9.23): main Alpaca key rotated on 2027-01-01, next due 2028-01-01. |
| 1.12 | 2027-01-01 | ST-75 (BLG-SEC-56, EPIC-05, v9.23): §1 and §2 rows for the Alpaca paper trading key pair (not set); the main Alpaca key's scope, the Telegram token's storage and the Anthropic key's last rotation corrected. |
| 1.11 | 2026-12-30 | ST-70 (BLG-SEC-50, EPIC-05, v9.22): §1.1 records that a host-root `robots.txt` is no longer needed. |
| 1.10 | 2026-12-23 | ST-26 (BLG-SEC-48, EPIC-03, v9.21): §1.1 records the access layer as in place and the 2026-10-15 acceptance as ended; the frontend key's storage, reach and last rotation (2026-12-21) updated in §1. |
| 1.9 | 2026-12-23 | ST-12, EPIC-02, v9.21, BLG-OPS-238: the Alpha Vantage key is also a GitHub Actions secret. |
| 1.8 | 2026-12-23 | ST-12, EPIC-02, v9.21, BLG-OPS-238: §1 and §2 rows for the Alpha Vantage key. The code ships first; the owner creates the key. |
| 1.7 | 2026-12-18 | ST-09 (BLG-SEC-48, EPIC-02, v9.20): §1 inventory and §2 rotation rows for the Cloudflare deploy token (`github-actions-deploy-swing-trading-model`, Workers Scripts: Edit, 12-month expiry) and the edge shared secret, created by the owner 2026-12-18 (runbook §3 Part A). |
| 1.6 | 2026-12-18 | ST-09 (BLG-SEC-48) and ST-12 (BLG-FE-230), EPIC-02, v9.20: §1.1 records the access layer as built with switch-on pending (`docs/ops/access_control_runbook.md`, DEL-20261218-01), so the read-access risk stays open and the 2026-10-15 acceptance still stands until the live checks; and that the frontend sends only `X-API-Key` (bearer-token path removed). |
| 1.5 | 2026-12-18 | ST-10 (BLG-SEC-51, EPIC-02, v9.20): §1 inventory row and new §1.2 for the read-only Supabase MCP sign-in (owner, storage, configured scope vs the OAuth grant's wider scope, the show-each-query rule, two-step revocation, review rule); §2 rotation row. |
| 1.4 | 2026-12-14 | ST-26 (BLG-SEC-49, EPIC-04, v9.19): §1.1 records the interim `noindex` tags and `robots.txt` as done, and the limit that `robots.txt` is not read at a project-site path; host-root `robots.txt` filed as BLG-SEC-50 (Cybersecurity & Trust Lead ruling, the user, 2026-12-14). |
| 1.3 | 2026-12-14 | v9.19 EPIC-02 post-merge (ST-16, BLG-OPS-221), approved by the Cybersecurity & Trust Lead (the user, in session): §1.1 notes the source map has not been published since 2026-12-14 (live `.map` returns 404). The minified bundle and its key are still public, so the read-access finding and its remedies (BLG-SEC-48, BLG-SEC-49) are unchanged. |
| 1.2 | 2026-11-19 | ST-05 (BLG-SEC-46, EPIC-01, v9.18): §1.1 re-review by the Cybersecurity & Trust Lead and the Product Owner. Read access to the owner's data is no longer accepted; remedy is access control in front of the site and API (BLG-SEC-48, v9.20); interim `noindex`/`robots.txt` (BLG-SEC-49); write-scope acceptance ends when BLG-SEC-48 ships; review triggers extended. `ESC-EXEC-20261119-01` resolved. |
| 1.1 | 2026-10-15 | ST-27 (BLG-SEC-42, EPIC-04, v9.12): `REACT_APP_API_KEY` reclassified from low-sensitivity to full write scope (all 150 routes, 61 writes, one shared `API_KEY`), exposed in the public bundle. New §1.1 records the scope, the Product Owner accept-risk decision (ESC-EXEC-20261015-01 option (b)), and review triggers. |
| 1.0 | 2026-05-06 | Initial credential policy document. v3.2 ST-15 (BLG-SEC-05). All known production credentials inventoried. |
