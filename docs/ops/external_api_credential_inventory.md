**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Policy (Class 2)
**Status:** Active
**Version:** 1.11
**Last Updated:** 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — main Alpaca key rotated, next due 2028-01-01); prior — 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — paper trading key pair added; main Alpaca key's purpose and scope corrected); prior — 2026-12-30 (ST-69, EPIC-05, v9.22 — Alpaca keys rotate every 12 months, decided by the Cybersecurity & Trust Lead); prior history retained — see prior entries in version control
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
| Purpose | US prices (bars) and US news headlines |
| Credential type | API Key + Secret pair |
| Scope | Prices and news only: the code sends this key to `data.alpaca.markets` and nowhere else. An Alpaca key cannot be limited to that, so the key itself could also read and trade the account it belongs to |
| Cost tier | Free, while `ALPACA_DATA_FEED` is unset or `iex` (`alpaca_service.py`). `sip` needs a paid Alpaca data plan |
| Storage location | Render environment variables: `APCA_API_KEY_ID` (key ID) and `APCA_API_SECRET_KEY` (secret) |
| Rotation policy | `docs/ops/alpaca_key_rotation_policy.md` — every 12 months (decided 2026-12-30, Cybersecurity & Trust Lead) or on suspected compromise |
| Last rotated | 2027-01-01 (ST-75, v9.23, `BLG-SEC-56`: new key on staging and production, old key revoked) |
| Rotation due | 2028-01-01 (`docs/ops/api_key_rotation_and_audit_schedule.md`) |
| Notes | Secret is shown only once at generation in Alpaca dashboard. If secret is lost, generate a new key pair. |

---

### 2. News API Key (retired)

Retired 2026-12-29. `NEWS_API_KEY` (newsapi.org) is not read by any code: headlines come from Alpaca with the key in entry 1. If the variable is still set on Render staging or production, delete it there and revoke the key at the provider.

---

### 3. Anthropic API Key

| Field | Value |
|-------|-------|
| Service | Anthropic (Claude API) |
| Purpose | Every AI feature: trade plan drafts (`POST /trade-plans/generate-plan`), daily briefing, chat, journal summary, trade debrief and monthly P&L summary. Models: `backend/ai_models.py` |
| Credential type | API Key |
| Scope | Personal key, linked to the account owner and named "Trading model" (owner's console read, 2026-12-23). Workspace: the default workspace, worked out, because the console does not show one (`docs/security/anthropic_api_key_scope_review.md` §3.4). A key can be limited to one workspace, but not to particular models or endpoints, so application-level controls still apply |
| Storage location | Render environment variables: `ANTHROPIC_API_KEY` |
| Rotation policy | Rotate annually (12 months, per `docs/ops/api_key_rotation_policy.md`) or on suspected compromise. Step-by-step: (1) generate new key in Anthropic Console → Settings → API Keys; (2) update `ANTHROPIC_API_KEY` in Render staging env; (3) verify `POST /trade-plans/generate-plan` on staging; (4) update production env; (5) revoke old key in Anthropic Console; (6) update `last_rotated` in this file |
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

### 5. Alpaca Paper Trading Key Pair (not in use)

| Field | Value |
|-------|-------|
| Service | Alpaca Markets, paper (practice) account |
| Purpose | Paper orders and positions (`backend/services/alpaca_paper_sync_service.py`) |
| Credential type | API Key + Secret pair |
| Scope | The paper account only; no real money |
| Storage location | **Not set on Render** (told by the owner, 2027-01-01): `ALPACA_PAPER_API_KEY` and `ALPACA_PAPER_SECRET_KEY` |
| Rotation policy | None while not set. Once set: every 12 months, `docs/ops/alpaca_key_rotation_policy.md` |
| Last rotated | Not applicable: not set |
| Rotation due | Not applicable: not set |

---

## Rotation Tracking

Update the `last_rotated` field in this inventory after every key rotation and commit with message:
`[GOVERNANCE] <service> API key rotated YYYY-MM-DD`

---

## Acceptance

- Accepted by: Cybersecurity & Trust Lead
- Date: 2026-04-30
