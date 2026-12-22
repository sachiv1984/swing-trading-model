**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-22__release-v9.21
**Stories:** ST-02 (BLG-FEAT-106) — EPIC-01

# Decision Record — Open R on Positions

## 1. Scope of this record

This record adds an Open R column to the Positions decision-first table and the Grid view card, and fixes its definition.

Spec impact: `pages/positions.md` v2.37 (§Open R; §Default Columns). Sprint Execution writes the definition into `metrics_definitions.md` in-story (slice scope).

## 2. Product Owner decision (the user, in session, 2026-12-22)

**Native price basis, matching Trade History's R.** The slice's Scope said "unrealised P&L ÷ initial risk, its sterling basis, the NULL `entry_fx_rate` case". Its AC 1 also said "Trade History's R matches it for closed trades". Trade History's R is `(exit_price − entry_price) ÷ (entry_price − initial_stop)` on native prices (`TradeHistoryTable.js:28`, with `stop_price` = `positions.initial_stop` from `database.py:6547–6551`; `trade_history.md` §R-Multiple Column). For a US trade, a sterling ratio would differ from it whenever GBP/USD moved, so the two clauses conflict. The Product Owner chose the native basis.

```
open_r = (current_price_native − entry_price) ÷ (entry_price − initial_stop)
```

- All three inputs are native and on the same `GET /positions` row: `current_price_native`, `entry_price` (native) and `initial_stop` (native) (`position_service.py:371–385`).
- No FX enters the formula, so the NULL `entry_fx_rate` case does not arise. AC 2's "'—' with its reason for a US position with NULL `entry_fx_rate`" is restated: such a position shows its Open R normally (addendum).
- The figure is computed in the browser by a new `src/lib/openR.js` (`computeOpenR(position) → { value, reason }`), with table-driven unit tests. It uses the same formula as `calcR` in `TradeHistoryTable.js`. The unit test asserts that a closed trade's R equals `computeOpenR` when `current_price_native` is set to the exit price.
- **Rounding and format:** `formatR` (`src/lib/format.js:63`), signed to 2 dp ("+0.85R", "−1.10R", "0.00R"). Colour follows Trade History: positive `text-emerald-700 dark:text-emerald-400`, negative `text-rose-700 dark:text-rose-400`, zero neutral.

## 3. Display

- **Column:** "Open R", right-aligned, after P&L %. Cell `data-testid="open-r"`. In the Grid view card it is a tile labelled "Open R" after P&L %. It is not in the expanded row, because the table already shows it.
- **Cannot be computed:** "—" in `text-app-muted`, with a `text-xs text-app-muted` reason under it:

| Condition (first match) | Reason |
|-------------------------|--------|
| A split is pending (`isSplitPending`) | "Split to confirm" |
| `initial_stop` null or ≤ 0 | "No initial stop" |
| `initial_stop ≥ entry_price` | "Stop at or above entry" |
| `current_price_native` null | "No price" |

- A stale price (`price_is_stale`) still shows the figure; the Price cell's stale marker already explains it.
- In grace: the figure is shown, because the initial risk is defined from entry.
- Headers stay unsortable (§Urgency Order).

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract line | Whole population? | How closed |
|-------------|---------------------|----------|---------------|-------------------|------------|
| `current_price_native`, `entry_price`, `initial_stop` | Positions table and grid; every open position | `GET /positions` | `position_endpoints.md:94` "Returns all **open positions**…" | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|-------|---------------|--------|------------|
| "Trade History's R uses the initial stop" | `database.py:6547–6551` (`p.initial_stop` when it is below `entry_price`) feeds `trades_for_charts`, read by `TradeHistoryTable.js:127` | Yes | — |
| Slice: "sterling basis… consistent with Trade History's R" | `TradeHistoryTable.js:28–35` is native, with no FX | **No** | Closed by the Product Owner decision (§2) and the addendum's AC restatement |

**Worked examples** (no date rule)

| Input | Positions table | Grid card | Trade History (after exit at that price) |
|-------|-----------------|-----------|------------------------------------------|
| UK, entry 1,000p, stop 900p, price 1,085p | "+0.85R" green | "+0.85R" | "+0.85R" |
| US, entry 200.00, stop 180.00, price 178.00, entry_fx_rate NULL | "−1.10R" red | "−1.10R" | "−1.10R" |
| Price = entry | "0.00R" neutral | "0.00R" | "0.00R" |
| Stop null | "—" / "No initial stop" | same | "—" |
| Stop = entry | "—" / "Stop at or above entry" | same | "—" |
| Price null | "—" / "No price" | same | n/a |
| Split pending (pre-split entry 200, price 104) | "—" / "Split to confirm" | same | n/a |
| Non-exact rounding: entry 123.45, stop 111.11, price 130.00 → 0.5308… | "+0.53R" | "+0.53R" | "+0.53R" |

**Dependent states**

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| Figure or "—" | split | pending / not | "—" Split to confirm / formula |
| Figure | price | live / stale / null | figure / figure (marker on Price) / "—" No price |

**Callers**

| Changed | Callers | Covered |
|---------|---------|---------|
| New `computeOpenR` | Positions table row, `PositionCard.js` | Both in this design |
| `metrics_definitions.md` R entries | `trade_history.md` §R-Multiple Column cites "Visualisation-Only" R | The new Open R entry cites it and states that it is the same formula |

## 5. Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-22. Product Owner: decision in §2 (the user, in session, 2026-12-22).
