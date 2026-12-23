**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Policy (Class 2)
**Status:** Active
**Version:** 1.6
**Last Updated:** 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — Alpha Vantage key: also a GitHub Actions secret; rotation check corrected); prior — 2026-12-23 (ST-24, EPIC-02, v9.21, BLG-OPS-219 — Anthropic key: Scope row and next key type); prior — 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — Alpha Vantage key entry added; created 2026-12-23); prior history retained — see prior entries in version control
**Cycle:** 2026-04-29__release-v3.1 (ST-12)

---

# External API Credential Inventory

## Purpose

This document is the authoritative inventory of all external API credentials used by the Momentum Trading Assistant. No sensitive values (keys, secrets, tokens) are stored here. This document records credential metadata only — the credential's purpose, storage location, and rotation status.

> **Security note:** If you find a key or secret value in this file, that is a security incident. Remove it immediately and rotate the credential.

---

## Inventory

### 1. Alpaca API Key

| Field | Value |
|-------|-------|
| Service | Alpaca Markets |
| Purpose | Live and paper trading operations; real-time market data (prices, bars) |
| Credential type | API Key + Secret pair |
| Scope | Paper Trading or Live Trading (whichever is active) — read positions, place/cancel orders, stream prices |
| Storage location | Render environment variables: `ALPACA_API_KEY` (key ID) and `ALPACA_API_SECRET` (secret) |
| Rotation policy | `docs/ops/alpaca_key_rotation_policy.md` — every 90 days or on suspected compromise |
| Last rotated | Unknown (pre-inventory baseline) |
| Rotation due | 90 days from last rotation |
| Notes | Secret is shown only once at generation in Alpaca dashboard. If secret is lost, generate a new key pair. |

---

### 2. News API Key

| Field | Value |
|-------|-------|
| Service | News API (newsapi.org or equivalent) |
| Purpose | Fetching financial news articles for ticker-specific news feed (`GET /news/{ticker}`) |
| Credential type | API Key |
| Scope | Read-only — fetch news articles by query/ticker |
| Storage location | Render environment variable: `NEWS_API_KEY` |
| Rotation policy | Rotate every 90 days or on suspected compromise. Follow the same step-by-step structure as `alpaca_key_rotation_policy.md` (Steps 1–5, adapted for the news API provider's dashboard) |
| Last rotated | Unknown (pre-inventory baseline) |
| Rotation due | 90 days from last rotation |
| Notes | Free tier rate limits apply. Key is provider-specific — check provider dashboard for rotation procedure. |

---

### 3. Anthropic API Key

| Field | Value |
|-------|-------|
| Service | Anthropic (Claude API) |
| Purpose | AI thesis generation for trade plans (`POST /trade-plans/{plan_id}/generate-thesis`); calls `claude-haiku-4-5` via Anthropic SDK |
| Credential type | API Key |
| Scope | Personal key, linked to the account owner and named "Trading model" (owner's console read, 2026-12-23). Workspace: the default workspace, worked out, because the console does not show one (`docs/security/anthropic_api_key_scope_review.md` §3.4). A key can be limited to one workspace, but not to particular models or endpoints, so application-level controls still apply |
| Storage location | Render environment variables: `ANTHROPIC_API_KEY` |
| Rotation policy | Rotate annually (12 months, per `docs/ops/api_key_rotation_policy.md`) or on suspected compromise. Step-by-step: (1) generate new key in Anthropic Console → Settings → API Keys; (2) update `ANTHROPIC_API_KEY` in Render staging env; (3) verify thesis generation on staging; (4) update production env; (5) revoke old key in Anthropic Console; (6) update `last_rotated` in this file |
| Last rotated | 2026-11-11 (ST-11, EPIC-04, v9.16, BLG-OPS-214, DEL-20261111-01): new key created and set on Render staging then production, "Improve with AI" checked on both, 2026-05-25 key revoked. The new key expires 2027-11-11 (console expiry set at creation) |
| Rotation due | 2027-10-28: annual cadence, brought forward two weeks so the rotation lands before the key's 2027-11-11 expiry takes AI features down. The next key should be a service account key limited to one workspace, so it does not depend on one person's access (ST-24, v9.21) |
| Notes | Legacy service file `backend/services/gemini_service.py` uses this key (filename retained for backward compatibility). Cost audit logging active via `gemini_audit_log` table. Monthly threshold: $5.00 (`docs/ops/gemini_cost_tracking.md`). |

### 4. Alpha Vantage API Key

| Field | Value |
|-------|-------|
| Service | Alpha Vantage |
| Purpose | US earnings dates: two `EARNINGS_CALENDAR` calls a day from `us-earnings-calendar-refresh.yml`; the app calls only when the stored calendar is a day old |
| Credential type | API Key, sent as the `apikey` query parameter, so the code never logs a request URL or an exception's text |
| Scope | Read-only public market data; no account or trading access |
| Storage location | Render environment variables and a GitHub Actions secret: `ALPHA_VANTAGE_API_KEY` |
| Rotation policy | Rotate annually or on suspected compromise: request a new free key, replace the Render variable and the GitHub Actions secret, run `us-earnings-calendar-refresh.yml` by hand (fetch only) and check it receives a calendar. That shows the job works, not that the key is valid: this call also answered a made-up key on 2026-12-23. Compare the saved value with the one shown when the key was created |
| Last rotated | 2026-12-23 (created; set on staging, production and GitHub Actions) |
| Rotation due | 2027-12-23 |
| Notes | Free tier: 25 calls a day. Without the key, earnings dates come from Yahoo Finance alone |

---

## Rotation Tracking

Update the `last_rotated` field in this inventory after every key rotation and commit with message:
`[GOVERNANCE] <service> API key rotated YYYY-MM-DD`

---

## Acceptance

- Accepted by: Cybersecurity & Trust Lead
- Date: 2026-04-30
