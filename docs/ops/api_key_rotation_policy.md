**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Policy (Class 2)
**Status:** Active
**Version:** 1.11
**Last Updated:** 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — main Alpaca key rotated, next due 2028-01-01); prior — 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — paper trading key pair and edge shared secret added to the scope); prior — 2026-12-30 (ST-69, EPIC-05, v9.22 — Alpaca keys rotate every 12 months, decided by the Cybersecurity & Trust Lead); prior history retained — see prior entries in version control
**Cycle:** 2026-09-09__release-v9.3 (ST-27 — DEL-20260910-01)

---

# API Key Rotation Policy

## Purpose

This document defines the mandatory rotation schedule and procedure for all external API credentials used by the Momentum Trading Assistant. Regular rotation limits the blast radius of a compromised key.

For the single-credential external API key security register (key names, storage locations, rotation cadence, last rotation dates), see: `docs/security/api_key_security_register.md`.

For the Alpaca API key specifically (rotation steps, trigger conditions), see: `docs/ops/alpaca_key_rotation_policy.md`.

---

## Scope

This policy covers all external API credentials listed in `docs/security/api_key_security_register.md`:

| Credential | Env Var | Rotation Cadence |
|-----------|---------|------------------|
| Alpaca API Key ID | `APCA_API_KEY_ID` | Annual minimum (12 months) |
| Alpaca API Secret | `APCA_API_SECRET_KEY` | Annual minimum (12 months) |
| Anthropic API Key | `ANTHROPIC_API_KEY` | Annual minimum (12 months) |
| Supabase DB Connection | `DATABASE_URL` | On suspected compromise only |
| Application X-API-Key | `API_KEY` (backend/Render), `REACT_APP_API_KEY` (frontend build-time) | Annual minimum (12 months) |
| Telegram Bot Token | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | Annual minimum (12 months) |
| Alpha Vantage API Key | `ALPHA_VANTAGE_API_KEY` | Annual minimum (12 months) |
| Alpaca paper trading key pair | `ALPACA_PAPER_API_KEY`, `ALPACA_PAPER_SECRET_KEY` | None while not set (register entry 9); annual once set |
| Edge shared secret | `EDGE_SHARED_SECRET` | Annual minimum (12 months), and with every `API_KEY` rotation |

---

## Rotation Schedule

### Routine Rotation

| Credential | Cadence | Trigger |
|-----------|---------|---------|
| Alpaca API Key + Secret | Annual (12 months), decided 2026-12-30 | Calendar schedule; last rotated 2027-01-01 (ST-75, v9.23), next due 2028-01-01 (`docs/ops/api_key_rotation_and_audit_schedule.md`) |
| Anthropic API Key | Annual (12 months) | Calendar schedule; last rotated 2026-11-11 (ST-11, EPIC-04, v9.16), next due 2027-10-28 (two weeks before the key's 2027-11-11 expiry). The next key should be a service account key limited to one workspace, so it does not depend on one person's access (ST-24, v9.21) |
| Supabase DB Connection | Not scheduled — see emergency trigger table | Rotate only on suspected breach |
| Application X-API-Key | Annual (12 months) | Calendar schedule; last rotated 2026-08-04 (ST-06, BLG-SEC-27, v8.2), next due 2026-08-04 + 12 months |
| Telegram Bot Token | Annual (12 months) | Calendar schedule; last rotation unknown (pre-register baseline) — see register entry §7 |
| Alpha Vantage API Key | Annual (12 months) | Calendar schedule; created 2026-12-23, next due 2027-12-23 — see register entry §8 |

### Emergency Rotation Triggers (All Credentials)

| Trigger | Response |
|---------|---------|
| Credential appears in any public repository, log file, or error message | Immediate rotation — within 1 hour of detection |
| Unexpected API calls observed in provider account (unknown IP, unusual activity) | Immediate rotation — within 1 hour |
| Render environment variables are exposed or the Render account is compromised | Immediate rotation — within 1 hour |
| Team member offboarding who had access to key material | Rotate within 24 hours |

---

## Rotation Procedure

### General Procedure (All Credentials)

1. **Generate a new credential** in the provider's console (Alpaca / Anthropic / news provider / Supabase dashboard).
2. **Update Render staging env first** — update the relevant `env var` in Render → staging service → Environment tab. Save changes (triggers redeploy).
3. **Verify on staging** — confirm the relevant endpoint responds correctly after redeploy (e.g. `GET /health/detailed` for Alpaca, `POST /trade-plans/generate-plan` for Anthropic).
4. **Update Render production env** — repeat Step 2 for the production service.
5. **Verify on production** — spot-check the same endpoint in production.
6. **Revoke the old credential** in the provider's console.
7. **Update the security register** — update `last_rotated` in `docs/security/api_key_security_register.md`.
8. **Commit the register update:** `[GOVERNANCE] <service> API key rotated YYYY-MM-DD`

### Credential-Specific Notes

**Alpaca API Key + Secret:**
- Full step-by-step procedure: `docs/ops/alpaca_key_rotation_policy.md`
- Secret is shown only once at generation in the Alpaca dashboard. If the secret is lost, generate a new key pair.
- Revoke the old key only after verifying the new key is functional (Step 6 comes after Steps 3–5).

**Anthropic API Key:**
- Generate in Anthropic Console → Settings → API Keys.
- A key can be limited to one workspace, but not to particular models or endpoints. At the 2027-10-28 rotation, first create a service account in the console and add it to the workspace, then create the key with that service account as its linked account, limited to that workspace.
- Application-level controls apply; see `docs/security/anthropic_api_key_scope_review.md`.

**Supabase DB Connection (`DATABASE_URL`):**
- Rotate by generating a new Supabase project password or connection string from the Supabase dashboard.
- The connection string includes the password inline — treat as a secret.
- Staging and production use separate Supabase projects; rotate independently.
- Only rotate on suspected compromise — routine rotation is not scheduled.

**Application X-API-Key (`API_KEY` / `REACT_APP_API_KEY`):** (ST-05, BLG-SEC-16, v8.5)

This credential does not follow the General Procedure above unchanged — staging and production hold two **distinct** values (since the 2026-08-04 rotation, ST-06/BLG-SEC-27), and the frontend bundle bakes the key in at build time, so a rotation is incomplete until the frontend is rebuilt. Full step-by-step procedure and the last-rotation verification evidence are maintained in the register entry itself (single source of truth, not duplicated here): `docs/security/api_key_security_register.md` §6 Application X-API-Key.

- **Owner:** Cybersecurity & Trust Lead (policy); Infrastructure & Operations Owner (executes, per the Responsibility table below)
- **Steps (summary — see register entry #6 for the full procedure):**
  1. Generate two new distinct values (one for staging, one for production — do not reuse a single value across environments).
  2. Update `API_KEY` on each Render service independently (production backend, staging backend) and `REACT_APP_API_KEY` on the staging frontend service.
  3. Trigger a redeploy on each service — env var changes via the Render API do not auto-restart the running process.
  4. Update the `API_KEY` / `REACT_APP_API_KEY` GitHub Actions repo secrets to the new production value.
  5. Rebuild and redeploy the production frontend (`gh workflow run deploy.yml`) with the new key **before** revoking the old one — the already-deployed GH Pages bundle has the old key baked in and will start failing auth otherwise.
  6. Update `STAGING_API_KEY` GitHub Actions repo secret (consumed by `api-key-cross-environment-check.yml`) to the new staging value.
  7. Update the local `RENDER_API_KEY` copy in `~/.api_keys`.
  8. Revoke old values only after step 5 completes.
- **Verification checklist (all must pass before considering the rotation complete):**
  - [ ] Old shared/previous value returns `401` against production.
  - [ ] Old shared/previous value returns `401` against staging.
  - [ ] New production value returns `200` against production.
  - [ ] New production value returns `401` against staging (confirms genuine per-environment distinctness, not a synchronized rotation).
  - [ ] New staging value returns `200` against staging.
  - [ ] New staging value returns `401` against production.
  - [ ] `api-key-cross-environment-check.yml`'s next scheduled run (daily, 06:00 UTC) completes without a `[CROSS-WIRED]` finding.
  - [ ] Production GH Pages frontend rebuilt and redeployed with the new key (confirm via a manual authenticated request through the live frontend, not just the API directly).
- **Update the register:** `last_rotated` in `docs/security/api_key_security_register.md` §6, same as the General Procedure step 7.

**Telegram Bot Token / Chat ID (`TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID`):** (ST-25, BLG-SEC-28, v8.8)

Follows the General Procedure above with one substitution — regeneration happens via @BotFather, not a provider console:

1. Revoke and regenerate the bot token via Telegram's @BotFather (`/revoke` then `/token`, or `/newtoken` per BotFather's current flow).
2. Update `TELEGRAM_BOT_TOKEN` in Render staging env; verify via a manual `POST /digest/si05/send` test send on staging.
3. Update `TELEGRAM_BOT_TOKEN` in Render production env; verify via a manual `POST /digest/si05/send` test send on production.
4. `TELEGRAM_CHAT_ID` does not itself need rotation (it identifies the destination chat, not a secret) — only update it if the target chat changes.
5. Update the register: `last_rotated` in `docs/security/api_key_security_register.md` §7.

Full credential details (scope, storage location, gap-discovery history): `docs/security/api_key_security_register.md` §7 Telegram Bot Token and Chat ID.

---

## Rotation Drill History

Periodic drills exercise the General Procedure end-to-end against a real, non-critical credential to catch gaps before an emergency rotation ever needs to rely on it untested. Findings are recorded here regardless of outcome.

| Date | Credential | Drilled by | Result |
|------|-----------|------------|--------|
| 2026-09-14 | News API Key | Cybersecurity & Trust Lead (delegated, `DEL-20260910-01`, ST-27/EPIC-05/v9.3) | General Procedure (Steps 1–8) executed end-to-end — new key generated, staging and production Render environments updated and each independently verified via a live `GET /news/{ticker}` call, old key revoked, register updated. **Worked exactly as written — no correction or Credential-Specific Notes addition needed.** News API Key was chosen as the drill target because it was the only in-scope credential with no existing Credential-Specific Notes subsection at the time, making it the highest-value choice for surfacing runbook gaps. |

---

## Responsibility

| Role | Responsibility |
|------|---------------|
| Infrastructure & Operations Owner | Executes rotation procedure for all credentials; updates `last_rotated` in security register |
| Cybersecurity & Trust Lead | Policy owner; confirms rotation completion; handles breach escalation |

---

## Storage Rules (All Credentials)

- **Never** store any credential value (key, secret, token, password) in source code, `.env` files committed to git, or any file in the repository.
- **Only** store credentials in Render environment variables.
- Credential IDs (e.g. Alpaca key ID — not the secret) may appear in logs only if they are non-sensitive public identifiers.
- Do not pass credentials in URL query parameters.

---

## Escalation

If a credential is suspected compromised and the rotation procedure cannot be completed within 1 hour:
1. **Revoke the credential immediately** in the provider's console (Step 6 first) to cut off access.
2. **Notify the Cybersecurity & Trust Lead** and Infrastructure & Operations Owner immediately.
3. **Assess impact** — review provider audit logs for any unauthorised use during the exposure window.

---

## Acceptance

- Accepted by: Cybersecurity & Trust Lead
- Accepted by: Infrastructure & Operations Owner
- Date: 2026-05-29
