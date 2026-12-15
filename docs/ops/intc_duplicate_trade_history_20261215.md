**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Class:** Supporting Document (Class 5)
**Status:** Active
**Last Updated:** 2026-12-15 (ST-21, EPIC-03, v9.19, BLG-BE-228 — Write-Path Fix updated to the built design); prior — 2026-12-15 (cause recorded before the data fix)

# Duplicate INTC 2026-09-08 Trade History Row — Cause and Fix

## Purpose

Records why the INTC trade exited on 2026-09-08 appears twice in trade history. This record was written before the production data was changed, as ST-21's first acceptance criterion requires.

## Production Rows Compared

Read-only production reads through the Supabase connection, 2026-12-15 (about 10:50–11:00 UTC).

| Field | Row 1 | Row 2 |
|-------|-------|-------|
| `id` | `6572f8da-c8d5-4065-b089-2e02560fe5ae` | `cad2bd50-60f9-4ca0-8783-bcc46c4a2e1f` |
| `position_id` | `3573e56b-90ae-4105-aba6-8021e4a54e9d` | same |
| `entry_date` / `exit_date` | 2026-08-19 / 2026-09-08 | same |
| `shares` | 15.0000 | same |
| `entry_price` / `exit_price` (USD) | 93.1400 / 105.5000 | same |
| `exit_fx_rate` | 1.3534 | same |
| `net_proceeds` / `pnl` (GBP) | 1167.49 / 138.72 | same |
| `exit_reason` | Trailing Stop | same |
| `created_at` | 2026-09-22 15:25:54.245 | 2026-09-22 15:25:55.500 |
| Attached rows | none | one `trade_debriefs` row, one `trade_reflections` row |

The position (`3573e56b…`, 15 shares) is `closed`, with `updated_at` 2026-09-22 15:25:55.701, 0.2 s after the second insert. It was a full exit of all 15 shares, entered two weeks after the exit date.

**Other duplicates:** a query grouping `trade_history` by `position_id, ticker, exit_date, exit_price, shares` with `count(*) > 1` returns this pair only. No other trade is affected.

## Cause

Two exit requests for the same position arrived 1.26 s apart, and both were recorded.

1. **The Positions page let the Exit button be clicked twice.** `ExitModal` disables its button and shows "Exiting…" only when its `onConfirm` returns a promise. The Positions page's `handleExit` called `exitMutation.mutate(...)` and returned nothing, so the button stayed live while the request ran. (The Daily Monitor's exit queue returns a promise and was not affected.)
2. **`exit_position()` had no protection against a concurrent exit.** It reads the position and checks `status != 'closed'`, then inserts the `trade_history` row, updates the position and updates cash, each in its own transaction. The second request read the position as `open` before the first had closed it, so it passed the check and inserted a second row.

## Effect on Cash

Cash was credited once, not twice. Each request computed new cash as the cash it read at the start plus the proceeds, so the second write overwrote the first with the same value (a lost update that happened to hide the double exit). Reconciliation on 2026-12-15:

- deposits £5,500.00 (`cash_transactions`: £5,000 on 2026-01-23, £500 on 2026-09-22)
- less entry costs £25,607.70 (open positions £1,310.70 + exited cost £24,297.00, duplicate excluded)
- plus exit proceeds £25,822.42 (duplicate excluded)
- expected £5,714.72; `portfolios.cash` £5,714.73. The £0.01 difference is rounding.

So removing the duplicate row needs no cash correction.

## Data Fix

Remove **row 1** (`6572f8da…`). Row 2 must be kept: `trade_debriefs` and `trade_reflections` reference it with `ON DELETE CASCADE`, so deleting it would also delete the debrief and the reflection. Go-ahead: the user (Product Owner), 2026-12-15, in session. Human-Delegation `DEL-20261215-01`; the engine's production connection is read-only.

**Done 2026-12-15:** the user ran the guarded delete (returned row `6572f8da…` only). Read-only check afterwards: the duplicate query returns no rows; the kept row `cad2bd50…` keeps its debrief and reflection. Cash needed no change (credited once).

## Write-Path Fix

Ruled 2026-12-15 by the user (Backend Engineering Patterns Owner; Data Model & Domain Schema Owner): **a row lock plus a request key**, the key named `idempotency_key` (second ruling, same day, to match the field name of `backend_engineering_patterns.md` §Idempotency-key pattern).

- `exit_position()` writes the trade row, the position and cash inside `database.exit_transaction()`: one transaction that locks the portfolio row, then the position row (`SELECT … FOR UPDATE`), and re-checks the position's `status` and `updated_at` under the lock. Cash is re-read under the portfolio lock before it is credited. A second request waits for the first, then gets `400 Position already closed` (full exit) or `409` (position changed, e.g. a partial exit). A failure anywhere rolls the whole exit back.
- The exit request carries an optional `idempotency_key`, generated once each time the Exit dialog opens and stored in a new unique `trade_history.idempotency_key` column (DS-44). A repeated request with the same key records nothing new and returns the first result. This also stops a double-clicked partial exit; two genuine partial exits from separate dialog opens have different keys.
- The Positions page returns the exit promise to `ExitModal`, so the button is disabled while the request runs.
