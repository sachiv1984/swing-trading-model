**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Policy (Class 2)
**Status:** Active
**Version:** 1.6
**Last Updated:** 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — main Alpaca key rotated, next due 2028-01-01; the 2026-12-30 audit's Alpaca and Telegram rows completed); prior — 2027-01-01 (ST-75, EPIC-05, v9.23, BLG-SEC-56 — paper trading key pair added; two findings of the 2026-12-30 audit closed); prior — 2026-12-30 (the owner deferred the open audit checks to BLG-SEC-56, v9.23); prior history retained — see prior entries in version control
**Cycle:** 2026-07-24__release-v7.8 (ST-07 — BLG-SEC-20)

---

# API Key Rotation-and-Audit Schedule

## Purpose

This document consolidates a **rotation-and-audit schedule** — with a concrete first-rotation date per key — for the 5 external key types named in this cycle's scope (ST-07, EPIC-07): Yahoo Finance, Alpaca, Gemini, Claude, Telegram. It builds on the existing rotation pattern established in `docs/ops/alpaca_key_rotation_policy.md` (step-by-step procedure, trigger conditions) and `docs/ops/api_key_rotation_policy.md` (general procedure, all-credential scope table), and adds the **audit** half that neither prior document covers: a recurring, non-emergency review confirming each credential is still required, still minimally scoped, still stored correctly, and — for the two key types with no actual credential — still absent.

This document does not replace `docs/ops/alpaca_key_rotation_policy.md` or `docs/ops/api_key_rotation_policy.md` (the step-by-step rotation procedures remain there, unchanged) or `docs/security/api_key_security_register.md` (the authoritative per-credential metadata record). It adds the audit cadence and gives all 5 named key types — including the 2 with no credential — a single place to be enumerated together with a concrete schedule.

---

## Rotation-and-Audit Schedule (5 Key Types)

| # | Key Type | Credential Exists? | Rotation Cadence | First Rotation Due | Audit Cadence | First Audit Due |
|---|----------|--------------------|--------------------|--------------------|--------------|-------|
| 1 | Alpaca (`APCA_API_KEY_ID` + `APCA_API_SECRET_KEY`) | Yes | Annual (12 months), decided 2026-12-30 — per `alpaca_key_rotation_policy.md` | Rotated 2027-01-01 (ST-75, v9.23). Next due **2028-01-01** | Quarterly (90 days) | 2026-10-24 |
| 1a | Alpaca paper trading (`ALPACA_PAPER_API_KEY` + `ALPACA_PAPER_SECRET_KEY`) | **Not set on Render** (told by the owner, 2027-01-01) | None while not set; annual once set | Not applicable | Quarterly (90 days) — confirms it is still not set | 2027-03-30 |
| 2 | Claude / Anthropic (`ANTHROPIC_API_KEY`) | Yes | Annual (12 months) — per `api_key_rotation_policy.md §Anthropic API Key` | Rotated 2026-11-11 (ST-11, EPIC-04, v9.16; overdue since 2026-08-25). Next due **2027-10-28**: two weeks before the new key's 2027-11-11 expiry | Quarterly (90 days) | 2026-10-24 |
| 3 | Telegram (`TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID`) | Yes | Annual (12 months) — per `api_key_security_register.md` entry #7 | 2027-07-26 (anchored today; prior rotation date was unknown/pre-register — see Note A) | Quarterly (90 days) | 2026-10-24 |
| 4 | Yahoo Finance | **No** — see Note B | Not applicable (no credential to rotate) | Not applicable | Quarterly (90 days) — confirms Note B still holds | 2026-10-24 |
| 5 | Gemini | **No** — see Note C | Not applicable (no credential to rotate) | Not applicable | Quarterly (90 days) — confirms Note C still holds | 2026-10-24 |

**Note A (Alpaca, Telegram — anchor date):** *(Alpaca: ended by the rotation of 2027-01-01; still applies to Telegram.)* Both `docs/security/api_key_security_register.md` entries record `Last rotation date: Unknown (pre-register baseline)`, so "12 months from last rotation" has no concrete anchor. This schedule fixes that gap by anchoring both to today's date (2026-07-26) as the effective baseline, giving a first concrete due date of 2027-07-26. This is a scheduling anchor only — it does not itself constitute a rotation and does not change the "Last rotation date" field in the register (still accurately "Unknown"); the register's `Last rotation date` field updates only when an actual rotation is performed.

**Note B (Yahoo Finance — no credential):** Yahoo Finance data fetching (`utils/pricing.py`, `services/screener_data_service.py`, `services/screener_batch_service.py`) uses unauthenticated public chart-API endpoints (`query1.finance.yahoo.com`) with only a browser `User-Agent` header — no API key, token, or credential of any kind is sent. There is nothing to rotate. The quarterly audit for this entry confirms this remains true (no credential has since been introduced, e.g. via a paid Yahoo Finance tier) and that the unauthenticated endpoint continues to function within the existing crumb/cooldown handling (`screener_data_service.py` `_YAHOO_COOLDOWN_SECS`).

**Note C (Gemini — no credential):** "Gemini" has no separate credentialed integration in this codebase. Per the finding already recorded in `database.py` (`get_monthly_claude_cost()` docstring, ST-07/EPIC-07/v7.6, `ESC-EXEC-20260720-01`): Claude (Anthropic) is the only AI provider integrated; there is no `google-generativeai` package and no `GEMINI_API_KEY` anywhere in this codebase. `backend/services/gemini_service.py` is a legacy filename retained for backward compatibility that calls only the Anthropic API (`ANTHROPIC_API_KEY`, entry #2 above). There is nothing to rotate under a distinct "Gemini" credential. The quarterly audit for this entry confirms this remains true (no separate Gemini/Google credential has since been introduced).

---

## Audit Procedure (New — Applies to All 5 Entries)

Distinct from rotation (which replaces a credential value), the audit is a lightweight quarterly review that does **not** require generating a new credential:

1. **Confirm still in use:** for entries 1–3, confirm the credential is still actively called by the codebase (grep the relevant env var name across `backend/`). For entries 4–5, confirm no new credential has been introduced for that provider (grep for a newly-added env var, e.g. `YAHOO_API_KEY` or `GEMINI_API_KEY`).
2. **Confirm scope still minimal:** re-check the "Scope" field in `docs/security/api_key_security_register.md` for entries 1–3 against actual usage — flag if a credential now has broader access than the codebase requires.
3. **Confirm storage location still compliant:** verify the credential is only in Render environment variables (staging + production), never committed to the repository (per the Storage Rules section in `api_key_rotation_policy.md`).
4. **Record the audit:** append a row to the Audit Log table below — no register update is needed unless the audit surfaces a finding requiring rotation or a scope correction, in which case follow the relevant rotation procedure and file a backlog item for any scope correction.

### Audit Log

| Date | Key Type | Finding | Action Taken |
|------|----------|---------|--------------|
| 2026-11-06 | Claude / Anthropic | Six-month scope audit: used only by the six live AI endpoints; one key; rotation overdue; a second copy sat in a GitHub secret (`docs/security/anthropic_api_key_scope_audit_2026-11-06.md`). Added to this log on 2026-12-30 | Key rotated 2026-11-11 (`BLG-OPS-214`); the copy is no longer in GitHub Actions |
| 2026-12-30 | Alpaca (`APCA_*`) — **done** 2027-01-01 | In use: prices and news only. The code sends this key to `data.alpaca.markets` and nowhere else, so the register's "place/cancel orders" is wider than the code needs. **A second Alpaca key pair, `ALPACA_PAPER_API_KEY` and `ALPACA_PAPER_SECRET_KEY`, is read by `alpaca_paper_sync_service.py` to place paper orders and is in no credential document.** No Alpaca key is in GitHub Actions | 2027-01-01: the register's scope is corrected, the paper key pair is in every credential document, and the owner says it is not set on Render, production or staging. The key was rotated on 2027-01-01. The owner was asked about unknown keys and other access in the Alpaca account and reported nothing wrong. `BLG-SEC-56` |
| 2026-12-30 | Claude / Anthropic | In use by the same AI services. No workflow reads it and no GitHub secret holds it. Scope as read in the console on 2026-12-23 (register entry 3) | None |
| 2026-12-30 | Telegram — **done** 2027-01-01 | In use, to send messages only. The token is on Render and also in a GitHub Actions secret, which the scheduled alerts need; the register names Render only | 2027-01-01: the register's storage row names both places. The owner was asked about the bot's settings and unknown bots in @BotFather and reported nothing wrong. `BLG-SEC-56` |
| 2026-12-30 | Yahoo Finance | Still no key: no Yahoo credential is read by the code | None |
| 2026-12-30 | Gemini | Still no key: no Google package or credential in the code | None |

**About the 2026-12-30 audit:** due 2026-10-24, done late because nothing prompted it. Steps 1 to 3 were checked by Claude Code against the code, the workflows and the names (not values) of the repository's secrets. A gitleaks scan of the whole git history the same day found no keys. Render's stored settings and the provider accounts were not visible to it. The Alpaca and Telegram rows are complete once the owner has made the two account checks. The owner could not make them on 2026-12-30 and chose to do them, with the Render check for the paper key, as part of the audit; `BLG-SEC-56` (v9.23) carries all three, so **this audit stays open until then**. **Next audit due:** 2027-03-30.

---

## Cross-References

- Rotation procedures: `docs/ops/alpaca_key_rotation_policy.md` (Alpaca step-by-step), `docs/ops/api_key_rotation_policy.md` (general procedure, all credentials)
- Credential metadata: `docs/security/api_key_security_register.md`
- Rotation date cross-check: `docs/ops/external_api_credential_inventory.md`

---

## Acceptance

- Accepted by: Cybersecurity & Trust Lead
- Date: 2026-07-26
