**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-10__release-v9.19
**Stories:** ST-19 (BLG-UX-20) — EPIC-02; ST-32 (BLG-BE-231) — EPIC-05

# Decision Record — Stop-Direction Cue (Decided, Not Built) and "Split to Confirm" Notice

## 1. Scope of this record

Two cues about open positions. ST-19 decides how Positions would show whether a position is moving towards its stop; the Product Owner chose to record the decision without building it this release. ST-32 tells the user when a stock split is detected and the position's stop is paused.

Spec impact: `pages/positions.md` v2.31 → v2.32 (§Stop Direction (decided, not built), §Split deep link); `pages/dashboard.md` v4.8 → v4.9 (§1B new group "Split to confirm"); `pages/notifications.md` v0.15 → v0.16 (new `split_to_confirm` type).

## 2. Stop direction on Positions — decided, not built

### 2.1 Product Owner decision, 2026-12-10

**Record the decision and its data need; do not build in v9.19.** The Product Owner chose this in session on 2026-12-10. The data does not allow a build: `GET /positions` returns today's price and stop, and `previous_stop` (set only when the stop moves; `position_service.py:136`, DS-40). No earlier price, and so no earlier distance to stop, is stored per position. The slice ("build only if the data allows") and AC 1 are met by recording this; AC 2 ("if built") does not apply.

### 2.2 The indicator, for when it is built

- **Measure:** distance to stop, in percentage points of price: `d = (price − stop) ÷ price × 100`, the measure behind the existing "To stop" % (`positions.md` §To stop). No composite score; the cue names its measure (slice scope).
- **Comparison:** today's live `d` against `d` stored at the last nightly run.
- **Cue:** in the "To stop" cell, under the existing value, `text-xs`: "▼ 1.2 pts closer since last run" (`text-app-negative`) or "▲ 0.8 pts further since last run" (`text-app-muted`). Within ±0.25 pts: "No change since last run" (`text-app-muted`). The arrow is `aria-hidden`; the words carry the meaning, so colour is never the only signal.
- **Not shown:** in grace (the stop is not enforced), while a split is pending (stop paused), and when no run value exists yet.
- **Stop moved up by the run:** the comparison uses the stop in force at each time, so a ratchet that raises the stop shows as "closer" even if the price did not move. That is true: the position is closer to its stop. The existing Stops moved line explains why.

### 2.3 Data the build needs (for the backlog item)

Two columns on `positions`, written by `run_nightly_trailing_stop_update()` for every open position it processes: `stop_distance_pct_at_run` (DECIMAL(8,4)) and `stop_distance_run_date` (DATE, the run date). Read-only on `GET /positions`. A data-model change (next DS number) plus the cue above, about 1 day. The gate cannot file backlog items; Sprint Planning files this one (design gate record, Observations for filing).

## 3. "Split to confirm" notice

When a split is detected on a held position, `strategy_rules.md` §9.1 pauses the position's stop until the user confirms it. Today the only signal is Positions tier 0. ST-32 adds a notification and a Today-list item.

### 3.1 Where the notification is written

**In `detect_position_splits()` (`split_service.py:105`), at the point where `create_pending_split_adjustment()` returns `True`** (`:145`), not in the nightly run's caller. New splits are recorded from four paths (§6.2), and the notice must not depend on which one records the split first. `create_pending_split_adjustment()` returns `True` only when it inserts a new row (`INSERT … ON CONFLICT (position_id, effective_date) DO NOTHING RETURNING id`, `database.py:4438`), so the notice is written exactly once per split, whichever path runs and however often.

This corrects the slice's wording ("when the nightly run records a new pending split"). The scope is unchanged. Recorded in the post-gate addendum.

A failed notification write is logged and does not undo the split record; split detection stays "never raises".

### 3.2 The notification

- **Type:** `split_to_confirm`, a preference type (like `reflection_reminder`: added to `PREFERENCE_TYPES`, not `ALERT_TYPES`, because it has no rule or threshold). The `notifications.alert_type` and `notification_preferences.alert_type` CHECK constraints are extended the same way `reflection_reminder` was (`alerts_service.py` ~244–280).
- **Telegram default: On.** This departs from `reflection_reminder`'s default Off ("a newly introduced type must not start messaging the operator unasked"). It is on because the item exists for the user who is not opening the app: a paused stop is a safety gap, and an in-app-only notice would not reach that user. The Product Owner approves it with this record.
- **Title:** "Split to confirm — {TICKER}"
- **Message:** "{TICKER}: a {ratio_label} split effective {effective_date} was detected. The stop is paused until the split is confirmed on Positions." (ticker, ratio and date, per the AC).
- **Feed row:** the existing row layout, plus an inline text link beneath the message, "Review on Positions" → `/Positions?split={position_id}`, the same pattern as the Reflection Reminder row (`notifications.md` §Reflection Reminder Row).
- **Preferences table row:** "Split to Confirm" — "Notify when a stock split is detected on a held position and its stop is paused" — On / Off (default On).

### 3.3 Dashboard Today list group

A new group, **"Split to confirm"**, placed **second**, after Market regime and before Exits due. This matches Positions, where a pending split is tier 0, above risk-off and stop reached.

| Order | Group | Data source | Item | Item order | Link |
|-------|-------|-------------|------|------------|------|
| 2 | **Split to confirm** | `GET /positions`: open positions with `split_pending` not null (the shared `isSplitPending`, `src/lib/exitCondition.js:14`) | Ticker · "{ratio_label} split on {effective_date} — stop paused" · "Review split" link | A–Z by ticker | "Review split" → `/Positions?split={position_id}`, `aria-label="Review split for {TICKER}"`, `data-testid="today-split-{ticker}"` |

- Cap 5, overflow "+N more" → `/Positions`. Group `data-testid="today-group-splits"`.
- The existing groups move down one place (Exits due becomes 3, and so on). Quiet day: "groups 2–5 all empty" becomes "groups 2–6 all empty".
- A failed `GET /positions` also shows this group's error line, as for the other position groups.
- **No overlap with Exits due:** `getExitCondition` already returns no condition while a split is pending (`exitCondition.js:21`, `:28`), so a position appears in Split to confirm, never in Exits due.

### 3.4 Positions deep link `?split={position_id}`

- If the position is open and has `split_pending`: open `SplitConfirmDialog` for it, after the positions load, then remove the parameter (replace navigation). Focus goes into the dialog, and on close it returns to the row's "Split detected — confirm adjustment" button.
- If the split is already confirmed (no `split_pending`): behave as `?position={position_id}` (scroll to and highlight the row).
- If the id is unknown or the position is closed: ignore the parameter and remove it.
- Handled next to the existing `?exit=` and `?position=` handlers (`Positions.js:1145`, `:1167`).

### 3.5 §13 (slice AC, restated)

No §13 clause names stock splits; §13.1 and §13.2 apply. The notification, the Today item and the feed link state the detected split and that the stop is paused. "until the split is confirmed on Positions" states the condition under which the pause ends; it does not recommend confirming, exiting or holding. No action is taken by any of these surfaces. The copy must pass `scripts/check_ui_copy_forbidden_phrases.py`.

## 4. Pre-approval checks (design gate STEP 2.2)

### 4.1 Data sources

| Field shown | View and population | Endpoint | Contract line (quoted) | Whole population? | Gap |
|-------------|--------------------|----------|------------------------|-------------------|-----|
| Split ratio, effective date (Today item) | Dashboard Today list, every open position with a pending split | `GET /positions` | `position_endpoints.md`: "`split_pending` … `null`, or the detected, unconfirmed stock split … `id`, `ratio` …, `ratio_label` (e.g. `"2:1"`), `effective_date`, `source` …" | Yes: `GET /positions` returns every open position | None |
| Position id (deep link) | as above | `GET /positions` `id` | | Yes | None |
| Notification title and message | Notifications feed, every notification | `GET /notifications` | existing feed fields; `alert_type` gains `split_to_confirm` | Yes | ST-32 adds the type to the contract's `alert_type` list (`alerts_endpoints.md`) and `openapi.yaml` enum in the same commit |
| ST-19 run distance | Positions | none | — | — | Not built (§2.3); a gap by design, recorded |

### 4.2 Writers

| Claim | Writers found (`file:line`) | Holds? | How the gap is closed |
|-------|-----------------------------|--------|-----------------------|
| "The nightly run records a new pending split" (slice scope) | `create_pending_split_adjustment()` is called only from `detect_position_splits()` (`split_service.py:145`), which runs from the nightly endpoint (`main.py:864`) and from `ensure_splits_detected()` (`split_service.py:99`), itself called by the alert path (`alerts_service.py:659`), `analyze_positions()` (`position_service.py:464`) and the risk-off update (`position_service.py:934`) | **No** — four paths record splits, not only the nightly run | §3.1: the notice is written inside `detect_position_splits()` on a new row, covering all four. Addendum entry |
| "`previous_stop` gives the earlier stop" (ST-19) | `position_service.py:136` writes it only when the stop moves (`stop_last_moved_date`, DS-40) | Yes for stops; no stored price | ST-19 not built (§2) |

### 4.3 Worked examples — a pending split on its three surfaces

Run-date source: none. The rule is "pending until confirmed", with no date window; `detected_at` and `effective_date` come from `split_pending`.

Fixture: 10 AAPL at $200.00, stop $180.00, 2:1 split effective 2026-12-14 (`positions.md` §Split Detected State worked example).

| Situation | Positions | Dashboard Today list | Notifications |
|-----------|-----------|----------------------|---------------|
| Split detected by the nightly run (Mon 22:00 UTC) | tier 0, "Split detected — confirm adjustment" | Split to confirm · AAPL · "2:1 split on 2026-12-14 — stop paused" | one row, "Split to confirm — AAPL"; Telegram if on |
| Same split first seen by `GET /positions/analyze` at 16:00 UTC, then the nightly run | tier 0 from 16:00 | item from the next Dashboard load | one row, written at 16:00; the nightly run inserts nothing, so none added |
| Detected on a Saturday (an analyze or alert path runs) | tier 0 | item | one row, Saturday |
| Pending for a week (stale) | tier 0 all week | item every day | still one row (no repeat) |
| Across UTC midnight | unchanged | unchanged | unchanged |
| User confirms | tier from the confirmed figures (e.g. 4) | item gone on next load | row stays in history (feed rows are records) |
| User follows the feed link after confirming | `?split=` acts as `?position=` (row highlighted) | — | — |
| Two positions with pending splits (AAPL, NVDA) | both tier 0 | two items, A–Z | two rows |
| Provider failure for the ticker | no change (a failure is never "no split") | no item | none |
| Position closed (no pending split can exist: exit returns 409 while pending) | — | no item | the earlier row stays |

Notification and Today item text both come from `ratio_label` and `effective_date`, so they cannot disagree.

### 4.4 Dependent states

| Rule | Depends on | State | Result |
|------|-----------|-------|--------|
| Split to confirm group renders | `GET /positions` | loading | one skeleton row (§1B States) |
| | | error | "Couldn't load Split to confirm." + Retry (refetches positions) |
| | | ready, ≥ 1 pending | group with items |
| | | ready, none | group not shown |
| `?split=` opens the dialog | positions loaded; that position's `split_pending` | not loaded | wait |
| | | pending | dialog opens |
| | | confirmed | row highlighted |
| | | absent / closed | ignored |

### 4.5 Callers

| Changed | Callers (`file:line`) | Covered |
|---------|-----------------------|---------|
| `detect_position_splits()` (now writes a notification) | `main.py:864`; `split_service.py:99` (`ensure_splits_detected`) ← `alerts_service.py:659`, `position_service.py:464`, `position_service.py:934` | All, §3.1 |
| `PREFERENCE_TYPES` (gains `split_to_confirm`) | `alerts_service.py:61–62` (`PREFERENCE_DEFAULTS`), the preferences endpoints, `NotificationPreferences.js` table | §3.2; the default needs `PREFERENCE_DEFAULTS[split_to_confirm] = True` |
| `notifications` / `notification_preferences` CHECK | `alerts_service.py` ~174, ~207, ~244–280 | §3.2 |
| Today list group order | `TodayList.js` group config; `dashboard.md` TL-* tests that assert group order or the quiet-day rule | Updated in-story |
| Positions deep-link handling | `Positions.js:1145`, `:1167` | §3.4 |

## 5. Approval

- **Head of UX & Design:** approved 2026-12-10 (agent-mediated, Design Gate Engine). The design and copy go through the Head of UX & Design at the gate, per the slice.
- **Product Owner:** ST-19 scope decided in session 2026-12-10; artefact approval, including the Telegram-on default (§3.2), recorded in `claude/cycles/2026-12-10__release-v9.19/design_gate.md`.
