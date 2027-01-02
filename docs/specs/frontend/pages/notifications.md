**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 0.21
**Last Updated:** 2027-01-02 (ST-49, EPIC-04, v9.23, BLG-BE-217 — the price alert form states the threshold's units); prior — 2026-12-31 (v9.23 design gate — Telegram-not-set-up notice; "Telegram requested" column; re-delivery limits; "Weekly review" link text); prior — 2026-12-17 (v9.20 design gate — ST-25/BLG-BE-183 grace warning numbers the entry day as Day 1; ST-26/BLG-BE-184 Daily Portfolio Summary gains five figures); prior history retained — see prior entries in version control
**Design Source (v0.9 reflection reminder):** docs/design/2026-09-21__release-v9.6/reflection-reminder/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Design Source:** docs/design/2026-03-18__release-v2.1/notification-feed/ux_spec.md | docs/design/2026-03-18__release-v2.1/notification-preferences/ux_spec.md | docs/design/2026-03-21__release-v2.2/alert-threshold-customisation/ux_spec.md | docs/design/2026-03-21__release-v2.2/alert-history-table/ux_spec.md | docs/design/2026-03-24__release-v2.3/alert-nav-badge/ux_spec.md | docs/design/2026-07-17__release-v7.5/custom-price-alerts/ux_spec.md | docs/design/2026-07-21__release-v7.7/nav-notification-digest-consolidation/ux_spec.md | docs/design/2026-07-24__release-v7.8/notification-accessibility-audit/decision_record.md

---

# notifications.md — Notifications (Feed, Preferences, Alert Rules & History)

## Purpose & User Goals

The Notifications section covers four surfaces:
1. **Notification Feed** — a chronological list of alert events triggered by the system
2. **Notification Preferences** — per-alert-type configuration of Telegram delivery (v0.12; was "email", which the backend never sent)
3. **Alert Rules** — per-rule threshold customisation (v2.2)
4. **Alert History** — evaluation audit log showing every rule evaluation (v2.2)

Users should be able to:
- Review recent alert notifications at a glance
- Mark individual notifications or all notifications as read
- Configure which alert types are also sent to Telegram
- Set custom thresholds for applicable alert rules
- Review a log of all alert rule evaluations and see which triggered
- Navigate between surfaces via sub-navigation

---

## Navigation & Routes

| Route | Page |
|-------|------|
| `/notifications` | Notification Feed (default Notifications view) |
| `/notifications/preferences` | Notification Preferences & Alert Rules |
| `/notifications/history` | Alert History (new — v2.2) |

All routes are accessible from a top-level **"Notifications"** nav item. The default landing is the Feed.

---

## Sub-Navigation

All pages share a sub-nav tab bar immediately below the page header:

| Tab | Route | Default active? |
|-----|-------|-----------------|
| Feed | `/notifications` | Yes |
| Preferences | `/notifications/preferences` | No |
| History | `/notifications/history` | No (new — v2.2) |

---

## Page 1: Notification Feed

### API Reference
- **Endpoint:** `GET /notifications` (returns list of notifications, newest first)
- **Mark read (one):** `PATCH /notifications/{id}` — sets `read: true`
- **Mark read (all):** `POST /notifications/mark-all-read`
- **Canonical contract:** `docs/specs/api_contracts/alerts_endpoints.md`

**Optional filter query params (v0.5, ST-02/EPIC-02/v7.7):** `since_days` (integer — restrict to notifications created within the last N days) and `read` (boolean — restrict to read-only or unread-only). Both are read from the URL query string on mount, applied before existing pagination; absent when navigating from the sidebar/palette (unfiltered default behaviour unchanged). Added so `weekly_digest.md`'s `Alerts Fired (7d)` / `Alerts Dismissed (7d)` values can deep-link here: `/notifications?since_days=7` and `/notifications?since_days=7&read=true` respectively. Backend param support to be added alongside the frontend change (ST-02 implementation scope, not yet present in `alerts_endpoints.md` as of this design gate — flag for Sprint Execution to update that contract in the same commit per CLAUDE.md §2).

### Page Header
- H1: **"Notifications"**
- Right-aligned: **"Mark all as read"** — visible only when ≥1 unread item exists; calls `POST /notifications/mark-all-read`

### Notification List

Ordered newest first. Each item:

| Element | Description |
|---------|-------------|
| Alert type icon | Small icon distinguishing alert category |
| Alert title | e.g. `"Stop Loss Approach — AAPL"`, `"Market Regime Change: Risk-Off"`, `"Daily Portfolio Summary"` |
| Message body | One-line description of the event (sourced from API `message` field) |
| Timestamp | Relative time (e.g. `"2 hours ago"`); absolute datetime (ISO 8601) on hover |
| Unread indicator | Left-border accent (design system accent colour) on unread items; absent on read items |
| Mark as read button | Per-item; calls `PATCH /notifications/{id}`; removes unread indicator on success |
| Delivery line *(v0.12, ST-03; v0.13)* | Shown only when `delivery_status` is `not_sent`: "Not sent: Telegram not configured" when `delivery_reason` is `telegram_not_configured`, otherwise "Not sent: Telegram delivery failed" (v0.13), `text-xs text-app-warning` with an `AlertTriangle` icon (`aria-hidden`), `data-testid="notification-not-sent"`. Nothing for `sent`, `not_requested` or `pending` |


**Delivery status (v0.12, ST-03, BLG-FE-318).** Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md` §3. `GET /notifications` items gain `delivery_status` (`sent | not_requested | pending | not_sent`), derived server-side from `delivered`, `delivery_attempts` and `delivery_error` (`alerts_endpoints.md` and `openapi.yaml` in ST-03):

| Stored state | `delivery_status` |
|--------------|-------------------|
| delivered | `sent` |
| preference off (`delivery_attempts = 0` and not enqueued, or the "Telegram off for this alert type" error) | `not_requested` |
| not delivered, error "Telegram not configured" | `not_sent` |
| not delivered, `delivery_attempts ≥ 1`, other error, and no retry will run (`delivery_attempts ≥ 3`, or read, or the preference now off; v0.13) | `not_sent` |
| not delivered, retry still due (`delivery_attempts < 3`), or enqueued and not yet run | `pending` |

With Telegram unconfigured, the backend now records `delivered = FALSE`, `delivery_error = 'Telegram not configured'` (was TRUE / 'email not configured'). Rows written before v9.18 are not rewritten and show no line: they report `sent` (v0.13).

**Delivery reason (v0.13, ST-03).** A second derived field, `delivery_reason` (`telegram_not_configured` | `delivery_failed` | `null`, set only for `not_sent`), picks the line's text; the stored error text is not sent to the browser. Ruled by the API Contracts & Documentation Owner and Head of UX & Design (the user, in session), 2026-11-19, because one status could not choose between the two texts above. Full derivation: `alerts_endpoints.md` v0.15 §Delivery status derivation.

**Unread indicator:** 2px left-border in the design system accent colour. Read items render with neutral background and no border accent.

**Pagination:** 50 items per page. If more exist: **"Load more"** button at bottom of list (not infinite scroll).

### Reflection Reminder Row (v0.9 — ST-04 BLG-FEAT-98)

**Design source:** docs/design/2026-09-21__release-v9.6/reflection-reminder/decision_record.md

A new alert type, **`reflection_reminder`**, produces an ordinary feed row using the layout above — no new row variant — with one addition, an inline text link beneath the message:

| Element | Content |
|---------|---------|
| Title | `"Reflection Reminder — {TICKER}"` |
| Message | `"{TICKER} closed on {exit date}. Take a few minutes to record what you learned."` |
| Action link | **"Write reflection"** → `/TradeHistory?reflect={trade_id}` |

**Re-entry:** Trade History reads the `reflect` param on load, opens the existing `TradeReflectionModal` (`trade_reflection.md`) for that trade — it pre-populates from any saved reflection and treats "none saved" as empty — then removes the param from the URL (replace, so Back does not reopen it). An unknown `trade_id` is ignored silently.

**Rules:** created for a closed trade with no saved reflection once ≥ 48 h have passed, on the first evaluation run at or after that mark (no minute-level promise); **at most one per trade, ever** (never re-created after read, dismissal or completion). A reflection saved before the mark → no reminder; saved after the reminder exists → the reminder is auto-marked read. **"Mark as read"** is the dismiss action. A prompt only — nothing is created or submitted automatically (`strategy_rules.md` §3).

### Split to Confirm Row

*Added v0.16 (ST-32, BLG-BE-231).*

**Design source:** `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.1–§3.2.

A new alert type, **`split_to_confirm`** (a preference type like `reflection_reminder`: no rule or threshold), produces an ordinary feed row with an inline text link beneath the message:

| Element | Content |
|---------|---------|
| Title | `"Split to confirm — {TICKER}"` |
| Message | `"{TICKER}: a {ratio_label} split effective {effective_date} was detected. The stop is paused until the split is confirmed on Positions."` — `effective_date` reads `d MMM yyyy`, e.g. "14 Dec 2026", as Positions shows it (v0.18, Head of UX & Design ruling 2026-12-14). The same text is sent to Telegram |
| Action link | **"Review on Positions"** → `/Positions?split={position_id}` (`positions.md` §Split Deep Link) |

**Rules:** written by `detect_position_splits()` when it inserts a new pending split, so exactly one row per split whichever path detects it (nightly run, analyze, alerts, risk-off update). A failed write is logged and does not undo the split record; the next nightly run writes the notice for any pending split that has none (also splits pending before v9.19).

**Telegram default On:** unlike Reflection Reminder, this type defaults On, because it exists for a user who is not opening the app while a stop is paused (`strategy_rules.md` §9.1).

**§13:** states the detected split and that the stop is paused; recommends no action.

### Mark as Read Behaviour
- Per-item: optimistic update (remove indicator immediately); revert on API error + inline message `"Failed to mark as read."` below the item.
- Mark all: optimistic update (remove all indicators); revert all on API error + error toast (`sonner`, 8 s) `"Notifications were not marked as read. Try again in a moment."` (v0.17, ST-13 v9.19: one toast system; wording per `design_system.md` §Error Messages)

### States

#### Loading State
Skeleton rows (3–4 rows at standard notification height) while the feed loads.

#### Empty State
Displayed when no notifications exist:
- Bell outline icon (centred)
- Heading: **"No notifications yet"**
- Body: `"Alert notifications will appear here when triggered."`

#### All-Read State
All items render without unread indicators. "Mark all as read" is hidden. Feed remains fully browsable.

#### Error State
Full-width error panel: `"Unable to load notifications. Please refresh."`

---

## Page 2: Notification Preferences & Alert Rules

### API Reference
- **Endpoint:** `GET /notifications/preferences` (returns current per-type settings)
- **Update preferences:** `PATCH /notifications/preferences` (update one or more preference toggles)
- **Get alert rules:** `GET /alerts/rules` (returns configured alert rules including thresholds)
- **Create alert rule:** `POST /alerts/rules`
- **Update alert rule:** `PUT /alerts/rules/{id}`
- **Canonical contract:** `docs/specs/api_contracts/alerts_endpoints.md`

### Page Header
- H1: **"Notification Preferences"**
- Subtitle: `"Choose which alerts are also sent to Telegram, and set custom thresholds."` (v0.12, ST-03, BLG-FE-318)

### Section 1: Telegram Alerts

*(v0.12, ST-03, BLG-FE-318: was "Email Preferences". Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md` §2. The API field and column stay `email_enabled`; it governs Telegram delivery.)*

A list of alert types with a per-type "Send to Telegram" toggle. No Save button — each toggle persists immediately via `PATCH /notifications/preferences`.

| Alert Type | Description | Send to Telegram |
|------------|-------------|--------------|
| Stop Loss Approach | Notify when current stop is within threshold % of price | On / Off |
| Grace Period Warning | Notify on the last 2 days of the grace period *(v0.19: built from `GRACE_WARNING_DAYS`; was "days 8–9")* | On / Off |
| Market Regime Change | Notify when market regime transitions to risk-off | On / Off |
| Daily Portfolio Summary | Receive a daily digest of portfolio status | On / Off |
| Reflection Reminder | Send to Telegram when a closed trade has no reflection after 48 hours | On / Off (**default Off**, v0.9) |
| Split to Confirm | Notify when a stock split is detected on a held position and its stop is paused | On / Off (**default On**, v0.16, ST-32) |

**Reflection Reminder scope (v0.9):** like every type here, the toggle governs **Telegram delivery only**; the in-app feed row (§Reflection Reminder Row) is always created. It defaults to Off so a newly introduced type does not start messaging the operator unasked.

**Telegram not set up (v0.20, ST-46, BLG-FE-326).** When `telegram_configured` on `GET /notifications/preferences` is false, a line under the section heading reads "Telegram isn't set up, so these alerts show only in the app. Your choices are saved for when it is." (`text-sm text-app-muted`, `data-testid="telegram-not-configured"`). The toggles stay usable. No line when it is true, missing, or preferences failed to load. The field is true or false only; no token value is returned. Design source: `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §1.

**Daily Portfolio Summary vs. Weekly Digest (v0.5, ST-02/EPIC-02/v7.7):** this row's helper text is extended to: `"Receive a daily digest of portfolio status. This is a daily notification — for a 7-day summary view, see the "` + inline link `"Weekly review"` *(v0.20, ST-31; was "Weekly Digest")* (navigates to that page) + `" page."` Differentiates the two easily-confused "portfolio summary" concepts (a daily push notification vs. a 7-day on-demand page) via copy and a cross-link, without merging or renaming either. See `docs/design/2026-07-21__release-v7.7/nav-notification-digest-consolidation/ux_spec.md` §2 AC4.

**Toggle behaviour:**
- Optimistic update: toggle flips immediately on click.
- API call fires on toggle (150ms debounce).
- On success: brief inline **"Saved"** label adjacent to the toggled switch (fades after 2s).
- On error: revert toggle to prior state + inline error `"Failed to save preference. Please try again."` below the row.

**Loading state:** Skeleton rows (4 rows at preference-row height) while preferences load.

**Error state (load failure):** Inline error panel: `"Unable to load preferences. Please refresh."`

### Channel Scope
Telegram is the only delivery channel (v0.12). There is no email or SMS. No text on these pages says "email" (Playwright, ST-03).

---

### Section 2: Alert Rule Thresholds (v2.2)

Displayed below the Telegram Alerts section under a sub-heading: **"Alert Thresholds"**.

#### Supported Threshold Types

| Alert Type | Threshold Label | Unit | Default | Validation |
|------------|----------------|------|---------|------------|
| Stop Loss Approach | "Notify when within ___ % of stop" | % (positive number) | 5 | Min: 0.1, Max: 50, 1 decimal place |
| Grace Period Warning | Fixed (last 2 days) | — | — | Not configurable |
| Market Regime Change | Event-triggered | — | — | Not configurable |
| Daily Portfolio Summary | None | — | — | Not configurable |

Only **Stop Loss Approach** renders a threshold input for v2.2. Threshold fields are rendered only for applicable types.

#### Alert Rule List

For each configured alert rule, display a row with:
- Alert type name (bold)
- Threshold display (muted text below the name):
  - If default: `"Within 5% of stop (default)"`
  - If custom: `"Within N% of stop"`
- Edit button (inline, right-aligned) — opens edit form inline or as an inline expand

For types without a configurable threshold: no threshold display is shown.

**Empty state (no rules configured):**
- Icon: bell with plus
- Heading: **"No alert rules configured"**
- Body: `"Add an alert rule to receive notifications."`
- CTA: **"Add alert rule"** button

#### Alert Rule Create / Edit Form

Appears inline (expanded row or section) when the user clicks "Add alert rule" or "Edit".

**Fields:**

| Field | Type | Notes |
|-------|------|-------|
| Alert type | Select / pre-set | Fixed to the rule being edited; or selectable on create |
| Threshold (if applicable) | Numeric input + "%" suffix | Label: "Notify when within ___ % of stop". Placeholder: current default value. Help: "Leave blank to use the default (5%)." |

**Threshold input validation (inline, on change):**

| Condition | Error message |
|-----------|--------------|
| Non-numeric value | "Please enter a valid number." |
| Value ≤ 0 | "Threshold must be greater than 0." |
| Value > 50 | "Threshold cannot exceed 50%." |
| Blank | Accepted — treated as "use default" |

Errors displayed inline below the threshold input. Form does not submit while errors are present.

**Save behaviour:**
- On success: rule list refreshes; updated threshold displayed in the list.
- On error: inline error above the save button: `"Failed to save alert rule. Please try again."`

**Default value behaviour:**
- Blank / cleared field → system default (5%) is applied.
- Placeholder shows the current default so users know what they are overriding.
- Edit form pre-fills with the existing threshold value from the API.

---

## Section 3: Custom Price Alerts (v7.5 — ST-02 BLG-FE-116)

**Design source:** docs/design/2026-07-17__release-v7.5/custom-price-alerts/ux_spec.md
**Depends on:** docs/specs/blg_fe_116_pre_implementation_readiness_pass.md (`price_alerts` schema, evaluation-pipeline integration, §13 pre-check PASS)

A new section on `/notifications/preferences`, below the existing "Alert Thresholds" section (Section 2, unchanged — governs only the four fixed types). Unlike those four singleton types, a user may define an arbitrary number of ticker/condition/threshold alerts, backed by the new `price_alerts` table.

### API Reference

- **List:** `GET /price-alerts`
- **Create:** `POST /price-alerts` — body `{ ticker, condition, threshold_price }`
- **Delete:** `DELETE /price-alerts/{id}`

### Section Header

"Custom Price Alerts" — with **"Add price alert"** button always visible (header row, not only in the empty state).

### Alert List

| Element | Source | Format |
|---------|--------|--------|
| Ticker | `ticker` | Uppercase |
| Condition | `condition` + `threshold_price` | `"Above $150.00"` / `"Below £42.10"` |
| Status | `active` / `triggered_at` | "Active" (green) / "Triggered" (grey) |
| Actions | — | "Delete" icon, right-aligned |

**Sort:** newest first (`created_at` descending). A triggered alert remains listed (not auto-removed) until the user deletes it.

**Empty state:** icon (bell with plus, shared with the Alert Rules empty state), heading **"No custom price alerts."**, body `"Create an alert to be notified when a ticker crosses a price you choose."`, CTA **"Add price alert"**.

### Create Alert Form

Inline expand triggered by "Add price alert":

| Field | Type | Required | Validation |
|-------|------|----------|------------|
| Ticker symbol | Text | Yes | Alphanumeric, 1–10 chars, uppercase-enforced |
| Condition | Radio: Above / Below | Yes | — |
| Threshold price | Numeric | Yes | Positive decimal, > 0 |

Under the threshold field, muted text (`data-testid="price-alert-unit-hint"`, v0.21): "US shares in dollars, London shares in pounds (4.30, not 430p). A ticker we only know from London is saved with .L."

Submits `POST /price-alerts`. On success: form collapses, new row appears at top. On error: inline `"Failed to create price alert. Please try again."` On per-portfolio cap exceeded (`400`): inline `"You've reached the maximum number of active price alerts."`

### Delete

Inline confirmation (not a modal): `"Delete price alert for {TICKER}?"` — "Delete" calls `DELETE /price-alerts/{id}`; "Cancel" dismisses.

### Notification Feed Integration

A triggered custom alert produces a Notification Feed row (`alert_type: 'custom_price_alert'`) using the existing feed row layout — no new feed-row variant. Title format: `"Price Alert — {TICKER} {above/below} {threshold}"`.

### §13 Compliance

Notification-only — identical in kind to the existing Stop Loss Approach / Grace Period Warning types. No order placement, position mutation, or automated execution.

---

## Page 3: Alert History (v2.2)

### API Reference
- **Endpoint:** `GET /alerts/history` (evaluation log; supports `last_n_days` or `last_n_records` query params)
- **Canonical contract:** `docs/specs/api_contracts/alerts_endpoints.md`

### Page Header
- H1: **"Alert History"**
- Subtitle: `"A log of every alert rule evaluation by the system."`

### Alert History Table

#### Columns

| Column | Source field | Format |
|--------|-------------|--------|
| Date / Time | `evaluation_timestamp` | `YYYY-MM-DD HH:mm` (local time); full ISO on hover |
| Alert Type | `rule_type` | Human-readable label (see mapping below) |
| Symbol | `symbol` | Uppercase ticker, or `—` if not symbol-specific |
| Triggered | `triggered` | `true` → "Yes" (amber badge); `false` → "No" (grey badge) |
| Telegram requested *(v0.20, ST-47, BLG-FE-327; was "Notified")* | `notification_sent` | `true` → "Yes" (green badge); `false` → "No" (grey badge). It means a Telegram delivery was queued, not that it arrived; the Feed shows the result ("Not sent") |
| Values | `values_compared` | Compact summary per §Alert History Values (v0.12); truncated to fit; full detail on row expand |

**Rule type display labels:**

| API value | Display label |
|-----------|--------------|
| `stop_loss_approach` | Stop Loss Approach |
| `grace_period_warning` | Grace Period Warning |
| `market_regime_change` | Market Regime Change |
| `daily_portfolio_summary` | Daily Portfolio Summary |
| Unknown | Raw value (fallback) |

#### Alert History Values (v0.12 — ST-04, BLG-FE-228)

Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md` §4. The UI reads the keys the backend writes (`alerts_service.py`); no backend rename.

| Rule type | Keys written | Compact text |
|-----------|--------------|--------------|
| `stop_loss_approach` | `stop_price`, `current_price`, `gap_pct`, `threshold_pct` | "Price {current_price} · Stop {stop_price} · Gap {gap_pct}%" |
| `grace_period_warning` | `holding_days`, `min_hold_days`, `days_remaining`; `grace_day` *(v0.19)* | "Day {holding_days + 1} of {min_hold_days} · {days_remaining} day(s) left" *(v0.19: entry day is Day 1, as Positions; `holding_days + 1` so older rows read correctly)* |
| `market_regime_change` | `spy_risk_on`, `ftse_risk_on` (`{}` when not triggered) | "US {RISK-ON \| RISK-OFF \| UNKNOWN} · UK {…}" (true / false / null); `{}` → "—" |
| `daily_portfolio_summary` | `open_positions`; *(v0.19)* `unrealised_pnl_gbp`, `pnl_change_gbp`, `pnl_change_since`, `near_stop_count`, `near_stop_threshold_pct`, `grace_ending_count`, `stale_price_count` | "{open_positions} open · {unrealised} unrealised · {change} since {date} · {near_stop} near stop · {grace} grace ending" (rows written before v0.19 carry only `open_positions` and show "{open_positions} open position(s)") |

- **Expanded labels:** Stop price, Current price, Gap to stop, Threshold, Days held, Grace period (days), Days left, Grace day, US regime, UK regime, Open positions, Unrealised P&L (GBP), Change (GBP), Change since, Near stop, Near-stop threshold, Grace ending ≤2 days, Prices not updated. Unknown keys keep the title-cased fallback.
- **Currency:** prices use the row's market currency, not always USD. *(v0.14, ST-04 trace)* `symbol` is the position's `ticker`, which keeps the `.L` suffix for UK (`position_service.add_position` appends it; `data_model.md` positions.ticker), and the prices are the position's native `current_price`/`current_stop`, so UK values are pounds. Rule: `symbol` ending `.L` (any case) → GBP, otherwise USD (`src/lib/alertHistoryValues.js` `currencyForSymbol`). Staging check (read-only, user-authorised, 2026-11-19): the two UK seed positions lacked the suffix (`BLG-OPS-205`, ST-35), so the user corrected them to `BARC.L`/`LGEN.L` and ran an evaluation at 14:12Z; the new rows (BARC.L price 2.18, stop 1.9; LGEN.L 2.52, 2.2) render "Price £2.18 · Stop £1.90 · Gap 12.8%" and "Price £2.52 · Stop £2.20 · Gap 12.7%". The 8 older rows written under the bare tickers still show `$` (not rewritten).
- Test: each of the four types shows its compact fields (unit or Playwright, ST-04).

#### Sort

- **Default:** newest first (descending `evaluation_timestamp`)
- **User-controllable:** Date / Time column header toggle (ascending / descending)
- Active sort direction indicated by up/down arrow on column header

#### Filter

Rule type filter above the table (right-aligned):

```
Label: "Filter by type:"
Control: Dropdown / select
Options: All types (default) | Stop Loss Approach | Grace Period Warning | Market Regime Change | Daily Portfolio Summary
```

Selecting a type filters rows. "All types" clears the filter. Active filter reflected in the dropdown selection.

#### Pagination

- Default window: last 30 days or last 200 records (whichever is smaller)
- **"Load more"** button at bottom of table fetches next window
- No infinite scroll

#### Row Expand — Values Detail

Clicking any row expands it inline to show full `values_compared` map as key: value list (no modal). Example:

```
▼ Stop Loss Approach — AAPL — 2026-03-21 16:30
  stop_price:        $42.10
  current_price:     $43.50
  gap_pct:           3.3%
  threshold_pct:     5.0%
  triggered:         Yes
  notification_sent: Yes
```

Click again to collapse.

#### States

**Loading state:** Skeleton rows (5 rows at standard table-row height).

**Empty state — no records:**
- Heading: **"No alert history yet"**
- Body: `"Alert evaluations will appear here once the system has run."`

**Empty state — filter applied, no matches:**
- Body: `"No evaluations found for the selected alert type."`
- Link: "Clear filter" (resets to All types)

**Error state:** Full-width error panel: `"Unable to load alert history. Please refresh."`

---

## Light Theme (v0.11 — ST-23, BLG-FE-200)

**Design source:** `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md`

Light mode is a supported theme (`design_system.md` §Theme Modes; ST-23 ruling, resolving RISK-03). Every colour on this page uses a light+dark pair from the light-theme token set in the design source (§3), which ST-23 also adds to `design_system.md`. No bare dark-only class may remain. Dark values are unchanged.

| Role | Class pair |
|------|------------|
| Card surface | `bg-white border-slate-200 dark:bg-slate-800/50 dark:border-slate-700/50` |
| Nested row surface | `bg-slate-50 dark:bg-slate-800/40` |
| Primary text (headings, figures) | `text-slate-900 dark:text-white` |
| Strong body text | `text-slate-800 dark:text-slate-200` |
| Secondary / label text | `text-slate-600 dark:text-slate-400` |
| Positive / negative P&L | `text-emerald-700 dark:text-emerald-400` / `text-rose-700 dark:text-rose-400` |
| Warning / information text | `text-amber-700 dark:text-amber-400` |
| Accent (active tab, link) | `text-cyan-700 dark:text-cyan-400` |

The 700-shade colour tokens are used only on white, `slate-50` or `slate-100` surfaces. Elsewhere they fail AA (`slate-200`: 4.07–4.45:1). Acceptance: the light-theme axe scans of Notification Preferences and Alert History pass with no `color-contrast` entry in `KNOWN_VIOLATIONS`. The known nodes are the active sub-navigation tab (`text-cyan-400` → the accent pair), the type-filter value and the two section headings (`text-white` → the primary-text pair).

---

## Constraints

- The notification feed is read-only — users cannot delete individual notifications.
- The notification feed reflects state at page load. No real-time push updates.
- Notifications older than 90 days may be excluded by the backend; the frontend accepts whatever the API returns.
- Alert history is an audit log — users cannot delete evaluation records.
- Alert history reflects state at page load. No real-time push updates.
- There is a single user; no multi-user or role-based preference scoping.
- **Accessibility audit (v0.6, ST-03, EPIC-03, v7.8, BLG-FE-127):** the nav badge/digest consolidation surface (this page) and the `StandingAlert` primitive it builds on (`design_system.md` §Shared UI Components → Standing Alert) are in scope for a contrast/focus-state accessibility pass this cycle, against the standard fixed in `docs/design/2026-07-24__release-v7.8/notification-accessibility-audit/decision_record.md` (WCAG AA text contrast, ≥3:1 focus-indicator contrast per `design_system.md` §Hover & Focus States v1.4). Trivial findings fixed directly and recorded here at execution; non-trivial findings filed as follow-up backlog items — see QA evidence for outcome.

---

## Known Deviations

### DEV-EPIC02-ST04-01 — Alert Thresholds empty state: missing "Add alert rule" CTA button

- **Description:** The v2.2 implementation of `AlertThresholdsSection` renders the empty state icon, heading ("No alert rules configured."), and body text but omits the "Add alert rule" CTA button specified in §Section 2. In practice this state is effectively unreachable — `GET /alerts/rules` auto-seeds rules on first use, so the empty state is only reachable if all rules have been manually deleted.
- **Canonical requirement:** §Section 2 Empty state must include a CTA button labelled "Add alert rule".
- **Priority:** P3
- **Target resolution release:** v2.3
- **Owner:** Base44 Frontend Prompt Owner
- **Backlog reference:** BLG-FE-04 (filed delivery verification 2026-03-24, cycle 2026-03-21__release-v2.2)
- **Resolution:** ✅ Resolved — ST-11 in cycle 2026-03-24__release-v2.3 delivered the CTA button (commit fe91153). BLG-FE-04 shipped. Closed 2026-03-30.

### DEV-v9.7-ST05-01 — Empty-state headings specified with a trailing period; shipped code follows the design system's no-trailing-period pattern

- **Description:** §Section 2's empty-state heading is specified as **"No alert rules configured."** and §Alert History's as **"No alert history yet."**, each with a trailing period. `AlertThresholdsSection.js` and `NotificationsHistory.js` originally shipped with those periods, in violation of the canonical empty-state microcopy pattern (`design_system.md` §Data States, v1.8: no trailing period). ST-05/ST-06 (v9.7, BLG-FE-178/BLG-FE-179) corrected the shipped headings to **"No alert rules configured"** and **"No alert history yet"**, so this spec's wording is now stale relative to both the shipped code and the design system. The v9.5 ST-30 sweep did not correct these two headings because the code then still carried the period.
- **Canonical requirement:** the two headings as worded in §Section 2 and §Alert History above. Intent check: the design system's pattern is the canonical rule and the spec wording predates it — the deviation is spec-text staleness, not a disagreement about intent.
- **Priority:** P4 (wording-only, no behaviour or figure affected)
- **Target resolution release:** Backlog — reviewed at each `groom backlog` pass and the quarterly audit (no release scheduled; P4)
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-SPEC-169 (filed sprint execution 2026-09-24, cycle 2026-09-23__release-v9.7, ST-05/ST-06) — also covers `docs/testing/alert_thresholds_empty_state_scenarios.md` line 36.
- **Resolution:** ✅ Resolved — ST-34 in cycle 2026-09-30__release-v9.9 corrected both headings above to drop the trailing period, matching the shipped code and `design_system.md` §Data States. `docs/testing/alert_thresholds_empty_state_scenarios.md` corrected in the same commit. BLG-SPEC-169 closed. Closed 2026-10-01.

---

## Nav Alert Badge (v2.3 — ST-10 BLG-FE-05; moved to Notifications item v0.5/ST-02/v7.7)

**Design source:** docs/design/2026-03-24__release-v2.3/alert-nav-badge/ux_spec.md | docs/design/2026-07-21__release-v7.7/nav-notification-digest-consolidation/ux_spec.md (v0.5 move)

A badge overlaid on the sidebar nav item showing unacknowledged alert count. **v0.5:** the separate "Alerts" nav item this badge originally lived on was removed as a duplicate of "Notifications" (both routed to this same page); the badge now overlays the retained "Notifications" item instead.

### Display

- Red filled circle with white count number, top-right of nav item
- Count: alerts since last visit to the Notifications page
- Max display: "99+" if count > 99
- Hidden when count = 0

### Clear behaviour

- Count resets when user navigates to the Notifications page
- State managed in frontend (sessionStorage); no backend acknowledged/unacknowledged API required

### Badge visibility with collapsible nav groups (ST-13; System group v0.5/ST-02/v7.7)

When the System nav group is collapsed, the badge count propagates to the group header row ("System ▶ [2]") so the user can see unacknowledged alerts even without expanding the group.

### Data source

`GET /alerts/history` — count of records since last visit timestamp (stored in sessionStorage).

---

## Grace Period Warning Message (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` §2 (approved 2026-12-17).

The warning fires on `holding_days` 8 and 9 (unchanged). It numbers the entry day as Day 1, as Positions and the grace view do: `grace_day = holding_days + 1`.

| Days left | Message |
|-----------|---------|
| 2 | "{TICKER}: grace period ends tomorrow (day 9 of 10)." |
| 1 | "{TICKER}: grace period ends today (day 10 of 10)." |

Day numbers come from `grace_day` and `GRACE_PERIOD_DAYS`. Worked examples across all five surfaces, with time boundaries: decision record §2.5.

## Daily Portfolio Summary Message (v9.20 design gate)

**Design source:** `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md` §3 (approved 2026-12-17). Product Owner decision 2026-12-17: the day's change is the change in deposit-adjusted total P&L since the latest snapshot dated before today (within 7 days).

"Daily summary for {Wed 17 Dec}: {4} open positions · unrealised P&L {+£1,234.56} · change since {Tue 16 Dec} {−£210.00} · {1} near its stop (within {5}%) · {1} grace period ending within 2 days."

- Numeric only; no narrative text.
- Null money figures show "—" ("change since last reading —" when no snapshot in 7 days).
- 0 open positions: "Daily summary for {date}: 0 open positions."
- Stale prices: append " · {n} price(s) not updated today".
- Sources, null cases and dependent states: decision record §3.2, §3.6.

---

## Re-Delivery

*Added v0.20 (ST-43, BLG-BE-224; ST-44, BLG-BE-225). Design source: `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §3.*

- A notification created while its type was off is never sent later, even after the type is turned on.
- A notification is never re-sent once it is 24 hours old (from `created_at`), so setting up Telegram does not send a backlog.
- Such a row stays in the Feed and never reads as pending. The status it reports is in `alerts_endpoints.md` §Delivery status derivation.

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.21 | 2027-01-02 | ST-49 (EPIC-04, v9.23, BLG-BE-217): a help line under the price alert threshold states its units and that a London-only ticker is saved with `.L`. |
| 0.20 | 2026-12-31 | v9.23 design gate: Telegram-not-set-up notice; "Telegram requested" column; re-delivery limits; "Weekly review" link text. Design sources: `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md`, `docs/design/2026-12-31__release-v9.23/review-figures/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.19 | 2026-12-17 | v9.20 design gate — ST-25 (BLG-BE-183): §Grace Period Warning Message, preference and rule rows say "last 2 days", Alert History reads Day {holding_days + 1}. ST-26 (BLG-BE-184): §Daily Portfolio Summary Message and its Alert History keys. Design source: `docs/design/2026-12-17__release-v9.20/notification-content/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 0.18 | 2026-12-14 | ST-32 (EPIC-05, v9.19, BLG-BE-231): §Split to Confirm Row built (`alerts_endpoints.md` v0.16, DS-45). The message date reads `d MMM yyyy`, as Positions (Head of UX & Design ruling 2026-12-14, the user in session). Feed icon: the `Split` glyph in the existing icon slot. |
| 0.17 | 2026-12-11 | ST-13 (EPIC-02, v9.19, BLG-FE-315): the "Mark all as read" failure toast is a `sonner` error toast (8 s) reading "Notifications were not marked as read. Try again in a moment." The Radix toaster is removed (one toast system); wording per `design_system.md` §Error Messages (Head of UX & Design ruling, 2026-12-11). |
| 0.16 | 2026-12-10 | v9.19 design gate. (ST-32, BLG-BE-231) new alert type `split_to_confirm`: §Split to Confirm Row (title, message with ticker, ratio and date, "Review on Positions" link to `/Positions?split={position_id}`), written once per split where the pending split is recorded; preference row "Split to Confirm", Telegram default On (Product Owner approval at the design gate). Design source: `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.1–§3.2 |
| 0.15 | 2026-11-19 | (ST-04, BLG-FE-228) §Alert History Values staging-check result updated after the ST-35 data correction: real BARC.L/LGEN.L rows render in pounds. |
| 0.14 | 2026-11-19 | (ST-04, EPIC-01, v9.18, BLG-FE-228) §Alert History Values: the currency bullet records the writer trace (`symbol` is the position ticker, `.L` kept for UK; prices native, UK pounds; rule `.L` → GBP else USD, `src/lib/alertHistoryValues.js`) and the 2026-11-19 staging check (no `.L` row yet; two UK seed positions lack the suffix, ST-35). |
| 0.13 | 2026-11-19 | (ST-03, EPIC-01, v9.18, BLG-FE-318) Feed delivery line: the text comes from a new derived `delivery_reason`; pre-v9.18 unconfigured rows report `sent` (no line); a failed row that will not be retried (read, or preference now off) is `not_sent`. Rulings: API Contracts & Documentation Owner and Head of UX & Design (the user, in session), 2026-11-19. |
| 0.12 | 2026-11-18 | v9.18 design gate. (ST-03, BLG-FE-318) "email" → "Telegram" on Notification Preferences (Section 1 renamed "Telegram Alerts"; `email_enabled` kept); §Channel Scope; Feed rows gain a "Not sent" delivery line from a new derived `delivery_status`; unconfigured Telegram recorded as not delivered. (ST-04, BLG-FE-228) new §Alert History Values: compact text and labels mapped to the keys the backend writes (grace, regime and summary keys were all wrong), market-currency prices. Design source: `docs/design/2026-11-18__release-v9.18/alert-delivery-truth/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 0.11 | 2026-10-12 | v9.12 design gate. (ST-23, BLG-FE-200) Light mode ruled a supported theme (resolves RISK-03). New §Light Theme: every colour on Notification Preferences and Alert History uses a light+dark pair from the light-theme token set, including the active tab and the section headings. Design source: `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md`. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 0.10 | 2026-10-01 | ST-34 (EPIC-05, v9.9, BLG-SPEC-169): §Section 2's "No alert rules configured." and §Alert History's "No alert history yet." headings corrected to drop the trailing period, matching `AlertThresholdsSection.js`/`NotificationsHistory.js` (shipped v9.7, ST-05/ST-06) and `design_system.md` §Data States. Closes Known Deviation DEV-v9.7-ST05-01. `docs/testing/alert_thresholds_empty_state_scenarios.md` corrected in the same commit. Documentation only. |
| 0.9 | 2026-09-21 | v9.6 design gate — ST-04 (EPIC-01, BLG-FEAT-98): added §Reflection Reminder Row — new `reflection_reminder` alert type reusing the standard feed row plus a "Write reflection" link to `/TradeHistory?reflect={trade_id}` (re-opens the existing reflection modal; needed because the modal has no route and is skippable), 48 h / one-per-trade / auto-read-on-completion rules; new "Reflection Reminder" row in §Email Preferences (email-only scope, default Off). **Note:** no row for 0.8 (the v9.5 ST-30 heading fix) was appended to this table — recoverable via version control. Authority: Head of Specs Team. |
| 0.7 | 2026-07-26 | ST-03 (EPIC-03, v7.8, BLG-FE-127) accessibility audit execution finding: Nav Alert Badge's `bg-red-500` fill gave white-on-red contrast of 3.76:1, below the WCAG AA 4.5:1 normal-text threshold (badge text is 8-9px, below the "large text" exemption size). Fixed directly (trivial single-token swap) to `bg-red-600` (4.83:1). Applies to both the collapsed-group-header and item-level badge instances (`src/Layout.js`). Test coverage: `tests/e2e/alert-nav-badge.spec.js` selectors updated in the same commit; `docs/testing/alert_nav_badge_scenarios.md` SC-ANB-VIS-01 updated. |
| 0.6 | 2026-07-24 | v7.8 design gate — ST-03 (EPIC-03, BLG-FE-127): fixed the accessibility-audit standard and scope for the v7.7 notification/digest consolidation surface (this page's nav badge + digest grouping) and the `StandingAlert` primitive it builds on — WCAG AA text contrast (existing token) plus a new ≥3:1 focus-indicator contrast threshold (`design_system.md` §Hover & Focus States v1.4). Audit itself runs during sprint execution; trivial findings fixed directly, non-trivial findings filed as follow-up backlog items. Design source: `docs/design/2026-07-24__release-v7.8/notification-accessibility-audit/decision_record.md`. Head of UX & Design sign-off: 2026-07-24. Product Owner approved: 2026-07-24. Head of Specs Team confirmed. |
| 0.5 | 2026-07-21 | v7.7 design gate — ST-02 (EPIC-02, BLG-FE-114): added optional `since_days`/`read` filter query params to the Notification Feed (§Page 1) so Weekly Digest's alert-count values can deep-link here; extended the "Daily Portfolio Summary" preference row helper text to differentiate it from the Weekly Digest page, with a cross-link. §Nav Alert Badge integration point now the retained "Notifications" item (see `navigation.md` v1.4) — "Alerts" nav item removed as a duplicate. Design source: nav-notification-digest-consolidation/ux_spec.md. Approved: Product Owner 2026-07-21. Design gate: 2026-07-21__release-v7.7. Head of Specs Team confirmed. |
| 0.4 | 2026-07-17 | v7.5 design gate — added Section 3: Custom Price Alerts (ST-02, BLG-FE-116): user-created ticker/condition/threshold alerts, backed by new `price_alerts` table; create/list/delete UI on `/notifications/preferences` below Alert Thresholds; triggered alerts surface via existing Notification Feed. Design source: custom-price-alerts/ux_spec.md. Approved: Product Owner 2026-07-17. Design gate: 2026-07-17__release-v7.5. Head of Specs Team confirmed. |
| 0.3 | 2026-03-24 | ST-10 (BLG-FE-05, v2.3): §Nav Alert Badge — unacknowledged alert count badge on Alerts nav item; clears on Alerts page navigation; badge visible on collapsed Tools group header. Design source: docs/design/2026-03-24__release-v2.3/alert-nav-badge/ux_spec.md. Approved: Product Owner 2026-03-24. Design gate: 2026-03-24__release-v2.3. |
| 0.2 | 2026-03-22 | v2.2 additions: Section 2 (Alert Rule Thresholds — ST-04) and Page 3 (Alert History — ST-05). Sub-nav extended with "History" tab. Purpose & Goals, routes, and constraints updated. Design sources: `docs/design/2026-03-21__release-v2.2/alert-threshold-customisation/ux_spec.md` and `docs/design/2026-03-21__release-v2.2/alert-history-table/ux_spec.md`. Approved by Product Owner 2026-03-22. Confirmed compliant by Head of Specs Team. |
| 0.1 | 2026-03-18 | Initial spec. ST-05 (notification preferences page) + ST-06 (in-app notification feed). Design gate: 2026-03-18__release-v2.1. Design source: UX specs approved by Product Owner 2026-03-18. |
