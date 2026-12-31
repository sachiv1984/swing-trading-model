**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-43 (BLG-BE-224), ST-44 (BLG-BE-225), ST-46 (BLG-FE-326), ST-47 (BLG-FE-327) — EPIC-03; ST-74 (BLG-AI-56) — EPIC-05

# Decision Record — Notifications and Stop Wording

Spec impact: `pages/notifications.md` v0.20 (§Section 1, §Re-Delivery, §Alert History Table); `pages/dashboard.md` v4.26 and `pages/positions.md` v2.49 (§App-Written Notes).

## 1. Telegram not set up

*Covers ST-46.*

Under the Telegram Alerts heading, when `telegram_configured` is false: "Telegram isn't set up, so these alerts show only in the app. Your choices are saved for when it is." (`text-sm text-app-muted`, `data-testid="telegram-not-configured"`). The toggles stay usable. When the field is missing or preferences fail to load, no notice shows.

## 2. Alert History column

*Covers ST-47.*

"Notified" becomes **"Telegram requested"**. The stored value means a delivery was queued, not that it arrived. The Feed keeps the delivery result. No API change.

## 3. What is never re-sent

*Covers ST-43, ST-44.*

- A notification created while its type was off is never sent later.
- A notification older than 24 hours is never re-sent.
- The Feed keeps showing "Not sent" for a row that failed. The story records in the contract what status an aged row reports, and never "pending".

## 4. In-grace stop wording

*Covers ST-74.*

- Briefing and chat context: "initial stop, held during the grace period (Day {n} of 10)". This uses the day label shown on Positions, not a days-left count.
- App-written note: "{TICKER}'s stop is its initial stop, held during the grace period (Day {n} of 10)."
- With no day count, the bracket is left out. After grace, the present wording stays.
- The AI Compliance & Governance Officer confirms the wording in-story, before the code change.

## 5. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View | Endpoint | Contract | How closed |
|---|---|---|---|---|
| Telegram set up | Preferences | `GET /notifications/preferences` | not returned: **gap** | ST-46 adds `telegram_configured`, true or false only |
| Telegram requested | Alert History; every evaluation | alert history | `notification_sent` (`alerts_endpoints.md:981`) | — |
| Grace day | notes | position snapshot in the AI context | `grace_days_remaining` | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`notification_sent` means delivery was queued" | `alerts_service.py:847`, `:901`, `:924`, `:954` | Yes | Label follows it |
| "Re-delivery skips rows created while the type was off" | `alerts_service.py:975–988` checks only today's preference | **No** | ST-43 |

**Worked examples**

| Alert | History | Feed |
|---|---|---|
| type off | No | no delivery line |
| type on, Telegram not set up | Yes | Not sent |
| type on, delivered | Yes | no "Not sent" line |
| type on, 3 failed attempts | Yes | Not sent |
| nothing triggered | No | no row |

| Row age when Telegram is set up | Re-sent |
|---|---|
| 23 h 59 min | yes |
| 24 h | no |
| 3 days, over a weekend | no |

Age runs from `created_at`, so UTC midnight does not matter.

| `grace_days_remaining` | Stop wording |
|---|---|
| 10 / 6 / 1 | Day 1 / Day 5 / Day 10 of 10 |
| null, in grace | no bracket |
| after grace | present wording |

**Dependent states:** notice: configured true, false, missing or failed gives none, notice, none, none. Stop note: a withheld answer shows no stop note, as today.

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| "Notified" label | `NotificationsHistory.js:195`, `:272` | Yes |
| Preferences response | `NotificationPreferences.js:66`; health and endpoint tests | Additive |
| "not recalculated since entry" | `ai_service.py:154`, `:214` (the check must accept the new text) | Yes |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
