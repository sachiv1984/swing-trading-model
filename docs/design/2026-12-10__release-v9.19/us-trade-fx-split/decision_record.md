**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-10__release-v9.19
**Stories:** ST-18 (BLG-FEAT-102) — EPIC-02

# Decision Record — Price Effect and Currency Effect on US Trades

## 1. Scope of this record

For a closed US trade, the GBP P&L mixes the share-price move with the GBP/USD move between entry and exit. ST-18 shows the two parts separately on the closed trade (Trade History, expanded row) and as a period total on Performance. Source: re-review §13.1 (Sharesight), finding B3.

The canonical definition goes in `metrics_definitions.md` in-story, before the build (slice sequencing; outside this gate's write scope). §2 is the definition that entry must state; the Metrics Definitions & Analytics Canonical Owner signs it there.

Spec impact: `pages/trade_history.md` v1.19 → v1.20 (§Price and Currency Effect); `pages/performance.md` v1.3 → v1.4 (§5.1 row, §US Price and Currency Effect).

## 2. Definition (for `metrics_definitions.md`)

For a closed trade row in `trade_history` with `market = 'US'`. All stored columns are per row, so a partial exit is its own row and its own split.

| Symbol | Column | Currency |
|--------|--------|----------|
| q | `shares` | — |
| Pₓ | `exit_price` | USD (native) |
| fₑ | `entry_fx_rate` | USD per £1 |
| G | `gross_proceeds` (= q × Pₓ ÷ exit rate) | GBP |
| C | `total_cost` (entry cost including entry fees) | GBP |
| Fₑ, Fₓ | `entry_fees`, `exit_fees` | GBP |

- **Exit value at the entry rate:** V = q × Pₓ ÷ fₑ
- **Price effect** = V − (C − Fₑ): what the trade made or lost in GBP had the exchange rate not moved.
- **Currency effect** = G − V: the gain or loss from GBP/USD moving between entry and exit.
- **Fees** = Fₑ + Fₓ

**Reconciliation:** price effect + currency effect − fees = G − C − Fₓ = `net_proceeds` − `total_cost` = `pnl`. It reconciles exactly by construction, so the ST-18 unit test checks the stored-column arithmetic and the 2 dp rounding (each effect rounded to 2 dp; the test allows a difference of up to £0.01 from rounding).

**Not available** (shown as "—", never 0) when `entry_fx_rate` is null or ≤ 0, or when `gross_proceeds` or `total_cost` is null. UK trades have no currency effect and show no split.

### 2.1 Worked example (the `metrics_definitions.md` example and the unit-test fixture)

10 shares bought at $100.00 with £1 = $1.25: £800.00 plus £4.00 entry fees, so `total_cost` is £804.00. Sold at $120.00 with £1 = $1.30: `gross_proceeds` $1,200 ÷ 1.30 = £923.08, exit fees £5.00, `net_proceeds` £918.08. `pnl` is £114.08.

- V = 10 × 120 ÷ 1.25 = £960.00
- Price effect = 960.00 − (804.00 − 4.00) = **+£160.00**
- Currency effect = 923.08 − 960.00 = **−£36.92** (the dollar weakened, so each dollar of proceeds bought fewer pounds)
- Fees = **£9.00**
- 160.00 − 36.92 − 9.00 = **£114.08** = `pnl` ✓

## 3. API

ST-18 adds the figures server-side. The browser does not compute them, because Performance KPIs come from the server (`performance.md` §5.2).

- `GET /trades`: per trade, `price_effect_gbp`, `fx_effect_gbp` (number or `null`; `null` for UK and for unavailable rows).
- `GET /analytics/metrics`: `summary.us_price_effect_gbp`, `summary.us_fx_effect_gbp`, `summary.us_fees_gbp`, `summary.us_split_trade_count` (US trades in the period with the split available), `summary.us_split_excluded_count` (US trades in the period without it). It uses the same period filter as `summary.total_pnl`.
- Each needs its `trade_endpoints.md` / `analytics_endpoints.md` entry and `openapi.yaml` change in the same commit (CLAUDE.md §2). No new route.

## 4. Display

### 4.1 Trade History — expanded row (per trade)

A new block, **"Price and currency"**, in the expanded trade card after "Exit Reflection" and before "Strategy Tags". US trades only (`market === 'US'`); not rendered for UK.

```
Price and currency
Price move        +£160.00
Currency move      −£36.92
Fees                −£9.00
──────────────────────────
P&L               +£114.08
```

- Labels: "Price move", "Currency move", "Fees", "P&L". Values use `formatCurrency` with a sign, `tabular-nums` (ST-10), and the semantic positive/negative tokens for the two effects and P&L; fees are `text-app-muted`.
- The P&L line is the trade's stored `pnl`, so it always matches the table row.
- **Unavailable:** the block shows "Price and currency: not available — this trade has no entry exchange rate." (`text-app-muted`).
- Help text under the heading (`text-xs text-app-muted`): "Currency move is the effect of the pound–dollar rate changing between entry and exit."
- `data-testid="trade-fx-split"`; rows `trade-fx-split-{price|currency|fees|pnl}`.

### 4.2 Performance — period total

In the Analytics section's Performance Summary block (`performance.md` §5.1 row "Gross Profit … Net P&L"), a new line group **"US trades: price and currency"**, shown when the period has at least one US trade:

"Price move {±£x} · Currency move {±£y} · Fees {£z} · {n} US trades"

- When `us_split_excluded_count > 0`, a second muted line: "{m} US trade(s) without an entry exchange rate are left out."
- When `us_split_trade_count = 0` but `us_split_excluded_count > 0`, only the muted line renders (no figures line).
- When the period has no US trades (`us_split_trade_count + us_split_excluded_count = 0`), the group is not rendered.
- It is a narrower-scope figure (one market), so under `performance.md` §5's one-home rule it stays with its breakdown and is not a Summary KPI.
- `data-testid="perf-us-fx-split"`.

## 5. §13 note

Deterministic arithmetic on the user's own closed trades: no score, no advice, no recommendation. "Currency move" describes what happened; it does not suggest hedging.

## 6. Pre-approval checks (design gate STEP 2.2)

### 6.1 Data sources

| Field shown | View and population | Endpoint | Contract line (quoted) | Whole population? | How the gap is closed |
|-------------|--------------------|----------|------------------------|-------------------|-----------------------|
| Price move, Currency move (per trade) | Trade History, every closed US trade | `GET /trades` | none: the contract's `trades[]` schema (`trade_endpoints.md` §GET /trades) has no `entry_fx_rate`, `exit_fx_rate`, `gross_proceeds` or `total_cost` | No: the fields are not returned | ST-18 adds `price_effect_gbp`/`fx_effect_gbp` to `GET /trades` (§3), with contract and `openapi.yaml` in the same commit |
| Period totals | Performance, the selected period | `GET /analytics/metrics` | none: `summary` has `total_pnl` but no split | No | ST-18 adds the `summary.us_*` fields (§3) |
| Fees | as above | `trade_history.entry_fees`, `exit_fees` (`data_model.md` lines for `entry_fees`, `exit_fees`: "Brokerage fees paid at entry (GBP)", "… at exit (GBP)") | stored on every row written by `exit_position()` | Yes | — |
| P&L | as above | `GET /trades` `pnl` ("`pnl` \| `trade_history.pnl` \| GBP. Signed") | | Yes | — |

### 6.2 Writers

| Claim | Writers found (`file:line`) | Holds? | How the gap is closed |
|-------|-----------------------------|--------|-----------------------|
| "`trade_history.exit_price` and `entry_price` are native currency" | `position_service.py:1460` (`entry_price = native_entry_price(...)`, fill price or GBP × stored rate), `:1568–1569` written to the row; `portfolio_setup.py:209–210` (legacy JSON path: `entry_price: pos["entry_price"]`, `exit_price: exit_price_gbp`) | Holds for the live exit path. **Not** for the legacy `portfolio_setup.py` path, which writes a GBP exit price | ST-18 confirms in-story that no row was written by `portfolio_setup.py` (it builds an in-memory JSON portfolio, not `trade_history` rows via `create_trade_history`); if any were, those rows are excluded (`null` split) and counted in `us_split_excluded_count` |
| "`entry_fx_rate` is stored for US trades" | `position_service.py:1579–1582` (stored position `fx_rate`, else `null` for US); `portfolio_setup.py:219` | Yes, nullable | Null → "not available" (§2) |
| "`pnl` = `net_proceeds` − `total_cost`" | `data_model.md` `trade_history.pnl` row; `position_service.py:1484` `calculate_realized_pnl(net_proceeds_gbp, total_cost, …)` with `total_cost` including fees (`positions.total_cost` "Total cost including fees in GBP") | Yes | Unit test (§2.1) |

### 6.3 Worked examples — the split on its two surfaces

Run-date source: none needed (no date or "latest" rule). Period membership uses `GET /analytics/metrics`' existing period filter on `exit_date`, the same as `summary.total_pnl`, so a trade exited on the boundary date is in or out of the split exactly as it is in Total P&L.

| Input (one closed trade, in the selected period) | Trade History expanded row | Performance US group |
|--------------------------------------------------|----------------------------|----------------------|
| §2.1 example | +£160.00 / −£36.92 / −£9.00 / +£114.08 | Price move +£160.00 · Currency move −£36.92 · Fees £9.00 · 1 US trade |
| Same, entry rate = exit rate = 1.25 | Currency move £0.00 | Currency move £0.00 |
| US, `entry_fx_rate` null (the only US trade in the period) | "not available — this trade has no entry exchange rate" | figures line not shown; only "1 US trade without an entry exchange rate is left out." |
| UK trade | no block | group not rendered (no US trades) |
| A US trade that lost on price but gained on currency (£1 = $1.30 → $1.20, $100 → $95, 10 shares, no fees): V = 730.77, C = 769.23, G = 791.67 | Price move −£38.46, Currency move +£60.90, P&L +£22.44 | same figures |
| Partial exit: two rows for one position | each row its own block | both counted (2 US trades) |
| No trades in the period | — | group not rendered |

Both surfaces read the same server-computed per-trade values (the total is their sum), so they cannot disagree on a row.

### 6.4 Dependent states

| Rule | Depends on | State | Result |
|------|-----------|-------|--------|
| Expanded-row block renders | Trade History row expanded | collapsed | not rendered |
| | | expanded, US | rendered |
| | | expanded, UK | not rendered |
| Performance group renders | `GET /analytics/metrics` | loading | the Analytics section's existing skeleton |
| | | error | the section's existing error state |
| | | ready, ≥ 1 US trade | rendered |

### 6.5 Callers

| Changed | Callers (`file:line`) | Covered |
|---------|-----------------------|---------|
| `GET /trades` (new fields, additive) | `src/pages/TradeHistory.js`, `src/components/performance/*` that read `GET /trades`, `src/utils/csvExport.js` (client CSV), `backend/services/reports_service.py:269` (reads `trade_history` directly, not the endpoint) | Additive fields; no reader breaks. The CSV export does not gain the columns (out of scope; noted) |
| `GET /analytics/metrics` `summary` (new fields, additive) | Performance Summary and Analytics sections; Reports Performance tab | Additive |

## 7. Approval

- **Head of UX & Design:** approved 2026-12-10 (agent-mediated, Design Gate Engine).
- **Metrics Definitions & Analytics Canonical Owner:** signs the §2 definition in `metrics_definitions.md` in-story, before the build (slice sequencing).
- **Product Owner:** artefact approval recorded in `claude/cycles/2026-12-10__release-v9.19/design_gate.md`.
