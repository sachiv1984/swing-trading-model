# Data Model - Momentum Trading Assistant

**Owner:** Data Model & Domain Schema Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 2.92
**Last Updated:** 2026-12-29 (EPIC-03, v9.22 — ST-41, BLG-BE-261: DS-39 gains `markets_measured` and `evaluated_market`; ST-53, BLG-BE-210: US lifecycle states from v9.12 to v9.16 are a known issue; ST-54, BLG-BE-212: `entry_delta_pct` described as built; ST-55, BLG-SPEC-247: DS-52 aligns three `settings` defaults); prior — 2026-12-29 (ST-67, EPIC-07, v9.21, BLG-SPEC-249 — roadmap gate query deviation tracked by BLG-SPEC-251); prior — 2026-12-29 (ST-71, EPIC-07, v9.21, BLG-SPEC-211 — DS-09 and the provenance columns no longer cite the retired metric and endpoint; no schema change); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

This document describes the complete database schema and data structures used in the **Position Manager Web App**.

---

## Database Overview

**Database:** PostgreSQL 13+
**Schema:** Public (single schema)
**User Model:** Single user (multi-user planned for v2.0)
**Row-level security:** on for every `public` table, with no policies; the backend's `postgres` role bypasses it (DS-46)

---

## 1. Portfolios Table

Primary portfolio container. Currently supports single portfolio per user.

```sql
CREATE TABLE public.portfolios (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    cash NUMERIC(12, 2) NOT NULL DEFAULT 20000.00,
    created_date DATE NOT NULL DEFAULT CURRENT_DATE,
    last_updated TIMESTAMP WITHOUT TIME ZONE NOT NULL DEFAULT now(),
    CONSTRAINT portfolios_pkey PRIMARY KEY (id)
);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| cash | NUMERIC(12,2) | NO | Current cash balance (GBP). Default 20000.00. |
| created_date | DATE | NO | Portfolio creation date |
| last_updated | TIMESTAMP | NO | Last update timestamp |

### Notes
- `cash` is always in GBP. Updated on every position entry/exit.
- `initial_cash` does **not** exist in the deployed schema. Historical migration scripts (v1.2→v1.3) and earlier versions of `reset_staging_db.sql` referenced it — these are outdated. Do not add this column.
- `created_date` is a `DATE` (not `TIMESTAMP`). Earlier spec versions documented `created_at TIMESTAMP` which does not exist in the deployed DB.

**Schema verification (v2.2, 2026-04-02):** Confirmed against actual Supabase DB output (`CREATE TABLE public.portfolios` — provided by Product Owner 2026-04-02). Previous v2.1 note based on code inference was incorrect — direct DB confirmation supersedes it.

---

## 2. Positions Table

> **Lifecycle note:** This table serves both open and closed positions. All `exit_*` fields are `null` while `status = 'open'`. Queries must always filter by `status` unless intentionally spanning both lifecycle states — failure to do so is a common source of incorrect P&L aggregations.

> **Live schema verification (ST-22, BLG-SPEC-D18, EPIC-04, v9.5, 2026-09-18):** `DATABASE_URL` (readonly staging) was available this session — the first cycle since v9.2 with live DB access. Ran `\d positions` plus targeted column/row queries against it. Findings: (1) the DS-17 unique index below was **not yet applied live at that time** — no matching index existed, though the migration's own duplicate pre-check re-run live found 0 blocking rows, so it was safe to apply (`BLG-SPEC-148`) — **since applied, see DS-17's own §Live Confirmation below**; (2) `exit_note` is documented below but **does not exist** as a live `positions` column — exit journal notes live on `trade_history.exit_note` instead (`BLG-SPEC-149`); (3) 4 live columns not documented anywhere here (`atr_value`, `stop_price`, `fees`, `pnl_percent`) are present and always NULL — apparent orphaned leftovers from an old naming convention (`BLG-SPEC-150`) — dropped live 2026-10-05 (ST-29, v9.9, `BLG-SPEC-164`), see DS-24; (4) `fees_paid` is documented as `NOT NULL as of v1.6` but the live column is nullable (`BLG-SPEC-151`) — disposition (ST-30, v9.9, `BLG-SPEC-165`): re-apply `NOT NULL`, see DS-23. Every other documented column, type, and constraint below was confirmed to match live. Per the `ESC-EXEC-20260910-01` honest-disclosure precedent: findings filed as their own follow-on items rather than silently fixed inline, since 3 of the 4 require an owner disposition (drop vs. document; apply-migration scheduling) this read-only session cannot make unilaterally.

```sql
CREATE TABLE positions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    ticker VARCHAR(20) NOT NULL,
    market VARCHAR(5) NOT NULL CHECK (market IN ('US', 'UK')),
    entry_date DATE NOT NULL,
    entry_price DECIMAL(10, 4) NOT NULL,
    fill_price DECIMAL(10, 4),
    fill_currency VARCHAR(3),
    fx_rate DECIMAL(10, 6),
    shares DECIMAL(10, 4) NOT NULL,
    total_cost DECIMAL(12, 2) NOT NULL,
    fees_paid DECIMAL(10, 2) NOT NULL,
    fee_type VARCHAR(20),
    initial_stop DECIMAL(10, 4),
    current_stop DECIMAL(10, 4),
    current_price DECIMAL(10, 4),
    atr DECIMAL(10, 4),
    holding_days INTEGER DEFAULT 0,
    pnl DECIMAL(12, 2) DEFAULT 0,
    pnl_pct DECIMAL(10, 2) DEFAULT 0,
    status VARCHAR(20) DEFAULT 'open' CHECK (status IN ('open', 'closed')),
    exit_date DATE,
    exit_price DECIMAL(10, 4),
    exit_reason VARCHAR(50),  -- §3 Exit Reason Values or NULL; chk_positions_exit_reason (DS-34)
    entry_note TEXT,
    tags TEXT[],
    user_fill_price DECIMAL(10, 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    position_state VARCHAR(20),
    state_entered_at TIMESTAMP WITHOUT TIME ZONE,
    state_history JSONB NOT NULL DEFAULT '[]'::JSONB,
    stop_calculated_at TIMESTAMPTZ,
    atr_calculated_at TIMESTAMPTZ,
    active_atr_multiplier DECIMAL(4, 2),
    atr_source VARCHAR(10) CHECK (atr_source IN ('fetched', 'user', 'fallback')),
    stop_calculation_source VARCHAR(10) CHECK (stop_calculation_source IN ('on_load', 'nightly')),
    stop_frozen_reason VARCHAR(20) CHECK (stop_frozen_reason IN ('atr_unavailable')),
    stop_last_moved_date DATE,
    previous_stop DECIMAL(10, 4)
);

CREATE INDEX idx_positions_portfolio ON positions(portfolio_id);
CREATE INDEX idx_positions_status ON positions(status);
CREATE INDEX idx_positions_ticker ON positions(ticker);
CREATE INDEX idx_positions_tags ON positions USING GIN(tags);
```

### Fields

| Field | Type | Nullable | Provenance | Description |
|-------|------|----------|------------|-------------|
| id | UUID | NO | system-stamped | Primary key |
| portfolio_id | UUID | NO | system-stamped | FK to portfolios. *(`NOT NULL` re-applied on staging and production 2026-11-05, DS-38.)* |
| ticker | VARCHAR(20) | NO | user-entered | Stock symbol (e.g., "PLTR", "FRES.L") |
| market | VARCHAR(5) | NO | user-entered | "US" or "UK" |
| entry_date | DATE | NO | user-entered | Position entry date |
| entry_price | DECIMAL(10,4) | NO | derived | Entry price **in GBP** for every market: the user's entry price divided by `fx_rate` for US positions, the price itself for UK (`add_position()` stores `entry_price_gbp`). *(v2.55 — ST-30: previously documented as native currency, which the code has not stored for US positions; the native entry price is `fill_price`.)* |
| fill_price | DECIMAL(10,4) | YES | user-entered | The user's entry price in **native** currency (USD for US, GBP for UK), copied from the request's `entry_price`. Stop and P&L calculations read it as the native entry. Not the broker fill: that is `user_fill_price`. *(Description corrected v2.55 — ST-30.)* |
| fill_currency | VARCHAR(3) | YES | derived | `"GBP"` or `"USD"`, set from `market` |
| fx_rate | DECIMAL(10,6) | YES | user-entered | GBP/USD rate at entry. User-entered when supplied; otherwise the system stores the live rate at entry (1.0 for UK) — **user-entered or system-stamped**, see note |
| shares | DECIMAL(10,4) | NO | user-entered | Number of shares (fractional allowed); user-entered at entry, reduced by the system on a partial exit |
| total_cost | DECIMAL(12,2) | NO | derived | Total cost including fees in GBP. *(`NOT NULL` re-applied on staging and production 2026-11-05, DS-38.)* |
| fees_paid | DECIMAL(10,2) | NO | derived | Total entry fees in GBP (commission + stamp duty for UK, FX fee + commission for US), reduced proportionally on partial exit. Every write path supplies a value. **`NOT NULL`, no default** — re-applied live on staging and production 2026-10-05 (DS-23). An insert that omits it fails rather than recording an unknown fee as £0 (see note below). |
| fee_type | VARCHAR(20) | YES | derived | Fee calculation method (`stamp_duty` for UK, `fx_fee` for US), set from `market` |
| initial_stop | DECIMAL(10,4) | YES | derived | Stop price at entry, native currency: entry − 5 × ATR (`strategy_rules.md` §5/§11). Always computed; the `stop_price` the add-position request accepts is not used *(see note, v2.55)* |
| current_stop | DECIMAL(10,4) | YES | derived | Current trailing stop, native currency. Written only by the stop recompute paths (on-load and nightly); no API lets a user set it *(see note, v2.55)* |
| current_price | DECIMAL(10,4) | YES | system-stamped | Last known price in native currency: the entry price at entry, then the last live price fetched by the on-load recompute or the nightly stop job, which both store `pnl` and `pnl_pct` with it (v9.22, ST-39) |
| atr | DECIMAL(10,4) | YES | user-entered | ATR value. **User-entered or derived**: typed at entry (`atr_source = 'user'`), fetched from market data (`fetched`) or the 2%-of-entry fallback (`fallback`); `atr_source` says which |
| holding_days | INTEGER | YES | system-stamped | Calendar days held, written by the stop recompute paths. Can lag a day or more: `GET /portfolio` and the alert, compliance and AI readers compute it live from `entry_date` instead (v9.11, ST-12) |
| pnl | DECIMAL(12,2) | YES | derived | Unrealised (open) or realised (closed) P&L in GBP |
| pnl_pct | DECIMAL(10,2) | YES | derived | Native price change since entry, as a percentage (`data_model_positions_dictionary.md` §5.3). Also returned as `pnl_percent` by the API |
| status | VARCHAR(20) | YES | system-stamped | `'open'` or `'closed'`; set to `'closed'` by the exit flow |
| exit_date | DATE | YES | user-entered | Exit date (null while open); user-entered at exit, defaulting to today |
| exit_price | DECIMAL(10,4) | YES | user-entered | Exit price in native currency (null while open) |
| exit_reason | VARCHAR(50) | YES | user-entered | Reason for exit (null while open); user-chosen at exit, defaulting to `Manual Exit`. One of §3 Exit Reason Values or `NULL`, enforced by `chk_positions_exit_reason` (DS-34) |
| entry_note | TEXT | YES | user-entered | Journal note at entry |
| tags | TEXT[] | YES | user-entered | Strategy/classification tags |
| user_fill_price | DECIMAL(10,4) | YES | user-entered | User-provided actual broker fill price in native currency (optional). Used to compute slippage. Null when not provided (pre-v2.1 trades). |
| created_at | TIMESTAMP | YES | system-stamped | Record creation timestamp |
| updated_at | TIMESTAMP | YES | system-stamped | Last update timestamp. *(Nullable YES from v2.60: the column has a `DEFAULT` but no `NOT NULL`, in the `CREATE TABLE` above and live; the same applies to `holding_days`, `pnl`, `pnl_pct`, `status` and `created_at`. See §Drift Detector Triage.)* |
| position_state | VARCHAR(20) | YES | derived | Lifecycle state: `GRACE`, `LOSING`, `PROFITABLE`, `EXIT ZONE`, `UNKNOWN`. Null for closed positions. Computed by `PositionLifecycleService`. Added v2.6. |
| state_entered_at | TIMESTAMP | YES | system-stamped | Timestamp when current `position_state` was assigned. Updated on each state transition. Null for closed positions. Added v2.6. |
| state_history | JSONB | NO | system-stamped | Ordered array of `{state, entered_at}` objects recording all state transitions. Default `[]`. Never truncated — full audit trail. Added v2.6. |
| stop_calculated_at | TIMESTAMPTZ | YES | system-stamped | Timestamp of the most recent `current_stop` recalculation, written by both `analyze_positions()` (on-load) and `run_nightly_trailing_stop_update()` (nightly). `NULL` if never recomputed since this column was added. Added v2.44 (DS-22). |
| atr_calculated_at | TIMESTAMPTZ | YES | system-stamped | Timestamp of the most recent `atr` recalculation, written whenever `atr` itself is freshly computed (not merely read from cache). `NULL` if never recomputed since this column was added. Added v2.44 (DS-22). |
| active_atr_multiplier | DECIMAL(4,2) | YES | derived | The ATR multiplier (`calculate_trailing_stop()`'s own `atr_multiplier` return value — currently 2 or 5, depending on profitability) used to produce the current `current_stop`. `NULL` if never recomputed since this column was added. Added v2.44 (DS-22). |
| atr_source | VARCHAR(10) | YES | system-stamped | Where the stored `atr` came from: `fetched` (computed from market data), `user` (typed at entry), or `fallback` (no ATR could be fetched at entry, so 2% of the entry price was substituted). `NULL` for positions entered before this column was added and not freshly recomputed since. Written at entry and whenever ATR is freshly fetched on recompute. Added v2.50 (DS-25). |
| stop_calculation_source | VARCHAR(10) | YES | system-stamped | Which path last recalculated `current_stop` against ATR: `on_load` (`GET /positions/analyze`) or `nightly` (`POST /positions/nightly-stop-update`). Written together with `stop_calculated_at`; the grace-period carry-over writes neither. `NULL` until the first recompute after this column was added. Added v2.51 (DS-26). |
| stop_frozen_reason | VARCHAR(20) | YES | system-stamped | Why the last post-grace recompute kept `current_stop` instead of recalculating it: `atr_unavailable` (no ATR could be fetched and none was stored). Written by both `GET /positions/analyze` and `POST /positions/nightly-stop-update`; cleared to `NULL` by the next post-grace recompute that has an ATR. Never written during grace (the stop is frozen there by rule, §6.3). Drives the Positions frozen-stop indicator (`positions.md` §Frozen Stop Indicator). Added v2.61 (DS-32). |
| stop_last_moved_date | DATE | YES | system-stamped | The UTC date of the recompute that last raised `current_stop` under the §7.3 ratchet: `analyze_positions()` (`GET /positions/analyze`, including the 16:00 UTC snapshot) or `run_nightly_trailing_stop_update()` (its `run_date`). Written only when the stored stop goes up from a non-null value by an amount visible at 2 dp; a recompute that keeps the stop, an in-grace position and a skipped position leave it unchanged. `NULL` until the first move after this column was added. Read-only on `GET /positions`; drives the Dashboard Today list's Stops moved group (`dashboard.md` §1B). Added v2.69 (DS-40). |
| previous_stop | DECIMAL(10,4) | YES | system-stamped | `current_stop` (native currency) before the day's move recorded in `stop_last_moved_date`: the stop before the first raise on that UTC day, so a second raise the same day leaves it unchanged; written in the same update as the first raise. `NULL` until the first move. Added v2.69 (DS-40). |
| strategy_version_at_entry | VARCHAR(10) | YES | system-stamped | Active `strategy_rules.md` version at entry (`get_current_strategy_version()`), forward-only. Added v8.0 (ST-01). *(Row added v2.55 — ST-30; the column was live but missing from this table.)* |
| risk_off_exit | BOOLEAN | NO | derived | `NOT NULL DEFAULT FALSE` (`ensure_risk_off_exit_column()`; Nullable corrected YES → NO in v2.60). Risk-off exit alert flag, set and cleared by the nightly risk-off job from the market regime (ST-05). *(Row added v2.55 — ST-30.)* |
| last_reviewed_at | TIMESTAMPTZ | YES | system-stamped | When the user last marked the position reviewed (`PATCH /positions/{id}/mark-reviewed`); null if never. The timestamp is system-stamped; the action is the user's. *(Row added v2.55 — ST-30.)* |

**Provenance (v2.55 — ST-30, BLG-SPEC-173):** every field above is tagged **user-entered** (the value comes from what the user typed or chose), **derived** (computed by the system from other fields or market data) or **system-stamped** (identifiers, timestamps, lifecycle markers and provenance flags written by the system). Fields that are genuinely mixed carry the qualifier in their description: `fx_rate` (user-entered when supplied, otherwise the live rate), `atr` (user, fetched or fallback, recorded in `atr_source`) and `shares` (user-entered, reduced on partial exit). Two findings surfaced while annotating, both filed: the add-position request's `stop_price` is accepted but never stored (the initial stop is always 5 × ATR), and the Trail Stop modal's apply action calls `PATCH /positions/{id}`, which does not exist, so no path lets a user set `current_stop` (`BLG-BE-159`). The `entry_price`/`fill_price` currency descriptions were corrected to match `add_position()`; `data_model_positions_dictionary.md` still carries the old native-currency wording (`BLG-SPEC-190`).

**`entry_price` currency — decision: doc fix (v2.60, ST-38, EPIC-05, v9.12, BLG-SPEC-183):** `positions.entry_price` is GBP for every market, as `add_position()` writes it (`entry_price_native / fx_rate` for US, unchanged for UK). The native entry is `fill_price` and the broker fill is `user_fill_price`. The specs follow the code. A code fix was rejected: five `position_service.py` readers and `portfolio_service.py` already read `fill_price` as the native entry for US, converting existing rows would be a destructive migration, and displayed values would change without a design pass. `data_model_positions_dictionary.md` v0.4 and DS-23 now say the same. The AC phrase "matches `create_position()`'s input" is read as the value `add_position()` passes to `database.create_position()` (`position_data['entry_price']`), not `add_position()`'s native `entry_price` parameter. **Test data exception:** `backend/test_data/seed_chart_test_data.sql` writes UK prices in pence (e.g. `11500` for AZN). This applies only to that seed's chart-test rows; application-created UK rows store pounds. Sign-off: Data Model & Domain Schema Owner, Approved with conditions, 2026-10-13 (agent-mediated, `execution_prompt.md` §5.3; `ESC-EXEC-20261013-05`). A staging sample was not possible: staging had 0 US positions on 2026-10-13 (read-only aggregate, user-authorised). The pnl formula divergence found in the review (live FX rate, no fee deduction) is BLG-SPEC-198.

**No `exit_note` column (ST-24, EPIC-06, v9.7, BLG-SPEC-149):** this table has no live `exit_note` column, despite an earlier version of this document claiming one. A closed position's exit journal note is stored on `trade_history.exit_note` (§3 below), not here — confirmed via a live (readonly staging) schema query, per the §Live schema verification note above this table.

**4 orphaned, always-NULL live columns — dropped (ST-29, EPIC-05, v9.9, BLG-SPEC-164; originally found by ST-25, EPIC-06, v9.7, BLG-SPEC-150):** `atr_value`, `stop_price`, `fees` and `pnl_percent` were undocumented leftovers on the live `positions` table, NULL on every row and referenced by no read or write path (their used counterparts are `atr`, `current_stop`, `fees_paid` and `pnl_pct`). They were dropped from staging and production on 2026-10-05 after a pre-check confirmed every value was NULL — see DS-24 for the migration and verification output. The `stop_price` key returned by the analytics trade query is a computed alias of `positions.initial_stop`, not this column, and is unaffected.

**`fees_paid` nullability — disposition: re-apply `NOT NULL` (ST-30, EPIC-05, v9.9, BLG-SPEC-165; supersedes the ST-26/v9.7 interim reconciliation, BLG-SPEC-151):** v9.7 reconciled this document to nullable to match a readonly staging query, deferring the question of whether nullable is intended. The Data Model & Domain Schema Owner has decided it is **not**: `NOT NULL` is the intended permanent state and is re-applied by DS-23. Reasoning: (1) **no write path produces NULL** — the only application `INSERT` (`database.py` `create_position()`) is fed solely by `position_service.py`'s entry flow, whose `fees_paid` is always the numeric `total` of `calculate_uk_entry_fees()`/`calculate_us_entry_fees()`; the only `UPDATE` touching it (partial exit) writes a numeric remainder; no import, sync (Alpaca paper sync is read-only against `positions`), or "fees unknown" path exists; (2) **the reader cannot tolerate NULL** — `exit_position()` computes `float(position.get('fees_paid', 0))`, and because the row dict always carries the key, a NULL arrives as `None` and raises `TypeError`, making the position un-exitable; (3) a nullable fees column lets "fee unknown" coexist indistinguishably with "fee is £0", the kind of fee ambiguity this document exists to prevent. Root cause of the live drift is not determinable from the repo: the v1.6 `SET NOT NULL` was a hand-run block with no idempotent `ensure_*` startup equivalent, and this document's own `CREATE TABLE` block above omitted `NOT NULL`, so any environment built from it (or via `staging_setup.md`'s Supabase-UI alternative, which does not carry constraints) would be nullable. Production nullability was never independently queried (v9.5/v9.7 checks were staging-only). **Applied live 2026-10-05 on staging and production (DS-23 Live Confirmation).** **No default (corrected 2026-10-05):** this document previously showed `DEFAULT 0`, but neither staging nor production has ever had one (`column_default` NULL in both). The intended state is `NOT NULL` with no default, so an insert that omits the fee fails loudly instead of silently recording £0 — consistent with the unknown-fee-is-not-zero reasoning above. The chart-QA seed (`backend/test_data/seed_chart_test_data.sql`, run against staging by `.github/workflows/seed-preview.yml`, or by hand), the only insert that omitted the column, now passes it explicitly.

---

## 3. Trade History Table

Immutable record of closed trades. Written at exit time; never updated.

```sql
CREATE TABLE public.trade_history (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    portfolio_id UUID NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    ticker VARCHAR(20) NOT NULL,
    market VARCHAR(5) NULL,
    entry_date DATE NOT NULL,
    exit_date DATE NOT NULL,
    shares NUMERIC(10, 4) NOT NULL,
    entry_price NUMERIC(10, 4) NOT NULL,
    exit_price NUMERIC(10, 4) NOT NULL,
    total_cost NUMERIC(12, 2) NULL,
    gross_proceeds NUMERIC(12, 2) NULL,
    net_proceeds NUMERIC(12, 2) NULL,
    entry_fees NUMERIC(10, 2) NULL,
    exit_fees NUMERIC(10, 2) NULL,
    pnl NUMERIC(12, 2) NULL,
    pnl_pct NUMERIC(10, 2) NULL,
    holding_days INTEGER NULL,
    exit_reason VARCHAR(100) NULL,  -- §3 Exit Reason Values or NULL; chk_trade_history_exit_reason (DS-34)
    entry_fx_rate NUMERIC(10, 4) NULL,
    exit_fx_rate NUMERIC(10, 4) NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT now(),
    entry_note TEXT NULL,
    exit_note TEXT NULL,
    tags TEXT[] NULL,
    position_id UUID NULL REFERENCES positions(id),
    fill_price NUMERIC(10, 4) NULL,
    active_atr_multiplier NUMERIC(4, 2) NULL,
    atr NUMERIC(10, 4) NULL,
    grace_period_days INTEGER NULL,
    parameter_source VARCHAR(40) NULL,
    idempotency_key UUID NULL,  -- DS-44: the exit's request key; uq_trade_history_idempotency_key
    CONSTRAINT trade_history_pkey PRIMARY KEY (id)
);

CREATE INDEX idx_trade_history_portfolio ON public.trade_history USING btree (portfolio_id);
CREATE INDEX idx_trade_history_ticker ON public.trade_history USING btree (ticker);
CREATE INDEX idx_trade_history_tags ON public.trade_history USING gin (tags);
CREATE INDEX idx_trade_history_position_id ON public.trade_history USING btree (position_id);
CREATE UNIQUE INDEX uq_trade_history_idempotency_key ON public.trade_history USING btree (idempotency_key);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | YES | FK to portfolios (ON DELETE CASCADE) |
| ticker | VARCHAR(20) | NO | Stock symbol |
| market | VARCHAR(5) | YES | "US" or "UK" |
| entry_date | DATE | NO | Original position entry date |
| exit_date | DATE | NO | Exit date |
| shares | NUMERIC(10,4) | NO | Shares exited |
| entry_price | NUMERIC(10,4) | NO | Entry price in native currency |
| exit_price | NUMERIC(10,4) | NO | Exit price in native currency |
| total_cost | NUMERIC(12,2) | YES | Entry cost in GBP (including fees) |
| gross_proceeds | NUMERIC(12,2) | YES | Exit value before fees in GBP |
| net_proceeds | NUMERIC(12,2) | YES | Exit value after exit fees in GBP |
| entry_fees | NUMERIC(10,2) | YES | Brokerage fees paid at entry (GBP) |
| exit_fees | NUMERIC(10,2) | YES | Brokerage fees paid at exit (GBP) |
| pnl | NUMERIC(12,2) | YES | Realised P&L in GBP (`net_proceeds − total_cost`) |
| pnl_pct | NUMERIC(10,2) | YES | P&L as percentage of entry cost. API also returns as `pnl_percent` for compatibility |
| holding_days | INTEGER | YES | Calendar days from entry_date to exit_date inclusive |
| exit_reason | VARCHAR(100) | YES | Reason for exit: one of §3 Exit Reason Values or `NULL`, enforced by `chk_trade_history_exit_reason` (DS-34). `null` normalised to `"Manual Exit"` by analytics service at read time |
| entry_fx_rate | NUMERIC(10,4) | YES | GBP/USD rate at entry (US stocks only) |
| exit_fx_rate | NUMERIC(10,4) | YES | GBP/USD rate at exit (US stocks only) |
| created_at | TIMESTAMP | YES | Record creation time (defaults to now()) |
| entry_note | TEXT | YES | Journal note copied from position at exit time |
| exit_note | TEXT | YES | Journal note entered at exit |
| tags | TEXT[] | YES | Tags copied from position at exit time |
| position_id | UUID | YES | FK to originating position |
| fill_price | NUMERIC(10,4) | YES | Actual broker fill price copied from `positions.user_fill_price` at exit. Null when user did not provide a fill price at entry. Used to compute `slippage_pct` in the API response. Added by v1.9→v2.0 migration — confirmed present in Supabase DB (2026-04-02). |
| active_atr_multiplier | NUMERIC(4,2) | YES | ATR multiplier behind the stop in force at exit: copied from `positions.active_atr_multiplier`. An exit during grace with none stamped records the §5 initial multiplier (5), since the stop is frozen at the initial stop during grace (`strategy_rules.md` §6.3 v1.15). `NULL` when unknown (a post-grace position never recomputed since DS-22). Added v2.56 (DS-29). |
| atr | NUMERIC(10,4) | YES | The position's stored ATR at exit (`positions.atr`). Added v2.56 (DS-29). |
| grace_period_days | INTEGER | YES | Grace length in force at exit (§6.2 / §11: 10). Added v2.56 (DS-29). |
| parameter_source | VARCHAR(40) | YES | Where the multiplier and grace length came from: `strategy_parameters.py@<version>` — `backend/strategy_parameters.py`, the single source of the fixed §11 values (named by the ST-16 ruling, `ESC-EXEC-20261008-01`), with the strategy version in force at exit (`strategy_version_registry.py`), e.g. `strategy_parameters.py@1.15`. Added v2.56 (DS-29). |
| idempotency_key | UUID | YES | The exit request's key, sent by the Exit dialog (one per dialog open) in `POST /positions/{position_id}/exit`. Unique (`uq_trade_history_idempotency_key`; NULLs do not conflict), so a repeated submit is recorded once and replayed (only when its shares, price, US FX rate, date, reason and note match; otherwise `409`). `NULL` for an exit sent without a key and for every row before v9.19. Added v2.74 (DS-44). |

### Exit Reason Values

These are the only values `trade_history.exit_reason` and `positions.exit_reason` may hold, apart from `NULL` (v2.63, DS-34; ST-02, BLG-SPEC-186). Each maps to exactly one exit condition in `strategy_rules.md` §8: §8.1, §8.2, §8.3 or §8.4. `Rebalance Exit` (§8.4 Month-end rebalance exit) was added in v2.78 (DS-47; ST-28, BLG-SPEC-206); rebalance exits recorded before it stay `Manual Exit`. The backend copy is `backend/exit_reasons.py`; the frontend copy is `src/constants/exitReasons.js`.

| Value | §8 exit condition | Description |
|-------|-------------------|-------------|
| `"Stop Loss Hit"` | §8.1 Stop-loss trigger | Initial or trailing stop level breached |
| `"Trailing Stop"` | §8.1 Stop-loss trigger | Trailing stop triggered after profitable period |
| `"Risk-Off Signal"` | §8.2 Market risk-off override | Market regime turned risk-off |
| `"Rebalance Exit"` | §8.4 Month-end rebalance exit | Month-end rebalance: the position is no longer in the top 5 (v2.78, DS-47) |
| `"Manual Exit"` | §8.3 Manual exit | User-initiated exit outside of automated logic |
| `"Target Reached"` | §8.3 Manual exit | User defined profit target met. §8 has no target-based exit, so a target exit is a user decision |
| `"Partial Profit Taking"` | §8.3 Manual exit | Partial exit to lock in gains, a user decision |

> **Note:** `null` values in `exit_reason` are normalised to `"Manual Exit"` (§8.3) by the analytics service at read time. They are stored as `null` in this table.

**Enforcement (DS-34, DS-47):** a CHECK constraint on each table rejects any other value. `ensure_exit_reason_checks()` keeps both CHECKs in step with `backend/exit_reasons.py` at startup (DS-47). `POST /positions/{position_id}/exit` rejects an unlisted `exit_reason` with a 400 before anything is written (`position_endpoints.md`). Legacy snake-case spellings were backfilled to these values before the constraints were added; the alias list is in DS-34.

---

## 4. Cash Transactions Table

Immutable ledger of all cash movements. Source of truth for cash balance history.

```sql
CREATE TABLE cash_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    type VARCHAR(20) NOT NULL CHECK (type IN ('deposit', 'withdrawal')),
    amount DECIMAL(12, 2) NOT NULL,
    date DATE NOT NULL,
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_cash_transactions_portfolio ON cash_transactions(portfolio_id);
CREATE INDEX idx_cash_transactions_date ON cash_transactions(date DESC);
```

---

## 5. Portfolio History Table

Daily portfolio value snapshots. Used for analytics (Sharpe ratio, drawdown). Written once per day via `POST /portfolio/snapshot`.

```sql
CREATE TABLE portfolio_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    snapshot_date DATE NOT NULL,
    total_value DECIMAL(12, 2) NOT NULL,
    cash_balance DECIMAL(12, 2) NOT NULL,
    positions_value DECIMAL(12, 2) NOT NULL,
    total_pnl DECIMAL(12, 2) NOT NULL,
    position_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (portfolio_id, snapshot_date)
);

CREATE INDEX idx_portfolio_history_portfolio ON portfolio_history(portfolio_id);
CREATE INDEX idx_portfolio_history_date ON portfolio_history(snapshot_date DESC);
```

> **Live indexes (staging, 2026-10-13, v2.60):** `idx_portfolio_history_portfolio` does not exist live. `portfolio_id` lookups are served by the `UNIQUE (portfolio_id, snapshot_date)` index (`portfolio_history_portfolio_id_snapshot_date_key`), whose leading column is `portfolio_id`, so no index is missing in effect. Live `idx_portfolio_history_date` is on `(portfolio_id, snapshot_date DESC)`, not `(snapshot_date DESC)` as written above. See §Drift Detector Triage.

### Notes
- The `UNIQUE (portfolio_id, snapshot_date)` constraint makes `POST /portfolio/snapshot` an idempotent upsert.
- A minimum of 30 snapshots is required for the portfolio-method Sharpe ratio calculation.
- The most recent snapshot's `total_value` is the `PortfolioValue` used by the Position Sizing Calculator (`strategy_rules.md §4.1.1`).

---

## 6. Settings Table

Global configuration for trading strategy, fee parameters, and UI preferences. Single row per deployment.

```sql
CREATE TABLE settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    min_hold_days INTEGER DEFAULT 10,
    atr_multiplier_initial DECIMAL(4, 2) DEFAULT 5.0,
    atr_multiplier_trailing DECIMAL(4, 2) DEFAULT 2.0,
    atr_period INTEGER DEFAULT 14,
    default_currency VARCHAR(3) DEFAULT 'GBP',
    theme VARCHAR(20) DEFAULT 'dark',
    uk_commission DECIMAL(10, 2) DEFAULT 9.95,
    us_commission DECIMAL(10, 2) DEFAULT 0.00,
    stamp_duty_rate DECIMAL(6, 5) DEFAULT 0.005,
    fx_fee_rate DECIMAL(6, 5) DEFAULT 0.0015,
    min_trades_for_analytics INTEGER DEFAULT 10,
    default_risk_percent DECIMAL(4, 2) NOT NULL DEFAULT 1.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT settings_risk_percent_check
        CHECK (default_risk_percent > 0 AND default_risk_percent <= 100)
);
```

> **Change log (v2.62, DS-33):** every settings write is recorded in `settings_change_log` (field, old value, new value, timestamp, request source). See DS-33.

> **Live constraint name (staging, 2026-10-13, v2.60):** the `default_risk_percent` CHECK exists live with the same definition under Postgres's generated name `settings_default_risk_percent_check`, not `settings_risk_percent_check`. Use the live name in any future `DROP CONSTRAINT`. See §Drift Detector Triage.

### Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| id | UUID | — | Primary key |
| min_hold_days | INTEGER | 10 | Grace period in days. Stop losses not enforced during days 0–(n-1). With default `10`, grace covers days 0–9 inclusive; day 10 is the first day stop logic is active |
| atr_multiplier_initial | DECIMAL(4,2) | 5.0 | ATR multiplier for **losing** positions (wide stop, room to recover) |
| atr_multiplier_trailing | DECIMAL(4,2) | 2.0 | ATR multiplier for **profitable** positions (tight trailing stop to protect gains) |
| atr_period | INTEGER | 14 | ATR calculation lookback window in days |
| default_currency | VARCHAR(3) | GBP | Portfolio base currency. Display only — position-level currency is determined by market |
| theme | VARCHAR(20) | dark | UI theme preference (`'dark'` or `'light'`) |
| uk_commission | DECIMAL(10,2) | 9.95 | Fixed commission per UK trade in GBP |
| us_commission | DECIMAL(10,2) | 0.00 | Fixed commission per US trade in GBP (zero-commission brokers) |
| stamp_duty_rate | DECIMAL(6,5) | 0.005 | UK stamp duty rate on purchases (0.5%) |
| fx_fee_rate | DECIMAL(6,5) | 0.0015 | FX conversion fee rate for USD trades (0.15%) |
| min_trades_for_analytics | INTEGER | 10 | Minimum closed trades required before analytics metrics are computed |
| default_risk_percent | DECIMAL(4,2) | 1.00 | Default risk percentage pre-populated in the Position Sizing Calculator widget on the Trade Entry page. Represents percentage of portfolio value to risk per position (e.g. `1.00` = 1%). NOT NULL. Constraint: > 0 and ≤ 100. This is a user preference default, not an enforced position limit — users may override per trade. Added in v1.7. |
| created_at | TIMESTAMP | now | Record creation timestamp |
| updated_at | TIMESTAMP | now | Last update timestamp |

### Strategy parameter context

The default values (`min_hold_days: 10`, `atr_multiplier_initial: 5.0`, `atr_multiplier_trailing: 2.0`) reflect backtest-optimised parameters. **Since v9.10 (ST-01, `BLG-BE-138`, parameter-authority ruling (a)) no stop path reads these four columns** (`min_hold_days`, `atr_period`, `atr_multiplier_initial`, `atr_multiplier_trailing`). The fixed §11 values come from `backend/strategy_parameters.py`. The columns are retained for compatibility; editing them changes nothing. Removing them is a separate decision.

> **Live defaults differ (ST-24, v9.20, 2026-12-22):** on staging and production the live column defaults are the pre-v9.10 values, not those in the `CREATE TABLE` above: `min_hold_days` 5 (documented 10), `atr_multiplier_initial` 2 (documented 5.0), `atr_multiplier_trailing` 3 (documented 2.0). No stop path reads them, and the Settings page shows the §11 constants, so nothing a user sees uses them. Only a newly created `settings` row would store and log them (`create_settings()` keeps column defaults, and `settings_change_log` records them). DS-52 aligns the live defaults; the owner runs it (BLG-SPEC-247). This note goes once both environments are confirmed. See §Drift Detector Triage, 2026-12-22 addendum.

### `default_risk_percent` design note

`DECIMAL(4,2)` supports values from `0.01` to `99.99`, covering the full practical range for risk percentage inputs. `NOT NULL DEFAULT 1.00` ensures the widget always has a value to pre-populate. The check constraint enforces the validity rule that `RiskPercent <= 0` is invalid (`strategy_rules.md §4.1.4`) and adds a safety ceiling at 100.

---

## 7. Signals Table

Generated trade signals from momentum screening. Each signal represents a candidate position for manual evaluation.

```sql
CREATE TABLE signals (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL,
    ticker VARCHAR(20) NOT NULL,
    market VARCHAR(5) NOT NULL,
    signal_date DATE NOT NULL,
    rank INTEGER NOT NULL,
    momentum_percent NUMERIC(10, 2) NOT NULL,
    current_price NUMERIC(10, 4) NOT NULL,
    price_gbp NUMERIC(10, 4) NOT NULL,
    atr_value NUMERIC(10, 4) NOT NULL,
    volatility NUMERIC(10, 6) NOT NULL,
    initial_stop NUMERIC(10, 4) NOT NULL,
    suggested_shares INTEGER NOT NULL,
    allocation_gbp NUMERIC(12, 2) NOT NULL,
    total_cost NUMERIC(12, 2) NOT NULL,
    status VARCHAR(20) NULL DEFAULT 'new',
    position_id UUID NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT signals_pkey PRIMARY KEY (id),
    CONSTRAINT signals_portfolio_id_ticker_signal_date_key
        UNIQUE (portfolio_id, ticker, signal_date),
    CONSTRAINT signals_portfolio_id_fkey
        FOREIGN KEY (portfolio_id) REFERENCES portfolios(id),
    CONSTRAINT signals_position_id_fkey
        FOREIGN KEY (position_id) REFERENCES positions(id),
    CONSTRAINT signals_market_check
        CHECK (market IN ('US', 'UK')),
    CONSTRAINT signals_status_check
        CHECK (status IN ('new', 'entered', 'dismissed', 'expired', 'already_held', 'watchlisted'))
) TABLESPACE pg_default;

CREATE INDEX IF NOT EXISTS idx_signals_portfolio
    ON signals USING btree (portfolio_id) TABLESPACE pg_default;
CREATE INDEX IF NOT EXISTS idx_signals_status
    ON signals USING btree (status) TABLESPACE pg_default;
CREATE INDEX IF NOT EXISTS idx_signals_date
    ON signals USING btree (signal_date DESC) TABLESPACE pg_default;
CREATE INDEX IF NOT EXISTS idx_signals_ticker
    ON signals USING btree (ticker) TABLESPACE pg_default;
```

> **Note:** `suggested_shares` in the signals table is always an integer (whole shares). This differs from the Position Sizing Calculator which returns shares to 4 decimal places (`strategy_rules.md §4.1.3`). Signal generation does not support fractional shares.

---

## 8. Alert Rules Table

Configurable alert rule settings per portfolio. One row per alert type. Seeded automatically on first `GET /alerts/rules` call.

```sql
CREATE TABLE alert_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    type VARCHAR(50) NOT NULL CHECK (type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary'
    )),
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    threshold_percent DECIMAL(5, 2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_alert_rules_portfolio_type UNIQUE (portfolio_id, type)
);

CREATE INDEX idx_alert_rules_portfolio ON alert_rules(portfolio_id);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | FK to portfolios |
| type | VARCHAR(50) | NO | Alert type key. One of the four valid values. |
| enabled | BOOLEAN | NO | Whether this rule is evaluated during alert evaluation. Default `true`. |
| threshold_percent | DECIMAL(5,2) | YES | Trigger threshold for `stop_loss_approach` only — fire when stop is within this % of current price. `null` for all other types. |
| created_at | TIMESTAMPTZ | NO | Rule creation timestamp |
| updated_at | TIMESTAMPTZ | NO | Last update timestamp |

### Constraints

- `UNIQUE (portfolio_id, type)` — one rule per type per portfolio.
- `threshold_percent` is not constrained at the DB level; the API layer validates `> 0 AND ≤ 100`.

### Default seeded values

| Type | enabled | threshold_percent |
|------|---------|-------------------|
| `stop_loss_approach` | `true` | `5.0` |
| `grace_period_warning` | `true` | `null` |
| `market_regime_change` | `true` | `null` |
| `daily_portfolio_summary` | `true` | `null` |

---

## 9. Notifications Table

Log of triggered alert instances. Written by `POST /alerts/evaluate`. Includes delivery tracking fields per ADR-003 retry model.

```sql
CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL CHECK (alert_type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary',
        'custom_price_alert',
        'reflection_reminder',
        'split_to_confirm'          -- DS-45 (v2.75)
    )),
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    context JSONB,
    read BOOLEAN NOT NULL DEFAULT FALSE,
    delivered BOOLEAN NOT NULL DEFAULT FALSE,
    delivery_attempted_at TIMESTAMPTZ,
    delivery_attempts INTEGER NOT NULL DEFAULT 0,
    delivery_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_notifications_portfolio ON notifications(portfolio_id);
CREATE INDEX idx_notifications_created ON notifications(created_at DESC);
CREATE INDEX idx_notifications_read ON notifications(portfolio_id, read);
-- DS-19 (v2.37): at most one reflection_reminder per trade, ever.
CREATE UNIQUE INDEX uq_notifications_reflection_reminder_trade
    ON notifications ((context->>'trade_id')) WHERE alert_type = 'reflection_reminder';
-- DS-45 (v2.75): at most one split_to_confirm per position and split date, ever.
CREATE UNIQUE INDEX uq_notifications_split_to_confirm
    ON notifications ((context->>'position_id'), (context->>'effective_date'))
    WHERE alert_type = 'split_to_confirm';
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | FK to portfolios |
| alert_type | VARCHAR(50) | NO | Alert type key |
| title | string | NO | Human-readable alert title (e.g. `"Stop Loss Approach — AAPL"`) |
| message | TEXT | NO | One-line description of the event |
| context | JSONB | YES | Supplemental structured data (e.g. `{"ticker": "AAPL", "stop_price": 210.00, "current_price": 219.05, "proximity_percent": 4.2}`). Shape varies by alert type. |
| read | BOOLEAN | NO | `false` until marked read via API. |
| delivered | BOOLEAN | NO | `true` after successful email delivery. |
| delivery_attempted_at | TIMESTAMPTZ | YES | Timestamp of most recent delivery attempt. |
| delivery_attempts | INTEGER | NO | Count of delivery attempts (success or failure). Incremented on each attempt. |
| delivery_error | TEXT | YES | Error message from last failed delivery attempt. Cleared on success. |
| created_at | TIMESTAMPTZ | NO | Notification creation timestamp |

*(v2.60: an `updated_at` column was documented here, but the table has never had one. `alerts_service.py`'s `CREATE TABLE notifications` does not create it, no code writes it, and it is absent live. The row was removed; read and delivery changes are tracked by `read`, `delivered` and `delivery_attempted_at`.)*

### Delivery retry model (ADR-003)

- On each `POST /alerts/evaluate`: notifications with `delivered = false` and `delivery_attempts < 3` have delivery re-enqueued.
- After 3 failed attempts: no further retries. `delivery_error` reflects the last failure reason.
- `daily_portfolio_summary`: at most one notification per `portfolio_id` per calendar day (UTC). Evaluation must not create a duplicate same-day summary.

### `context` field shapes by type

| Type | Context keys |
|------|-------------|
| `stop_loss_approach` | `ticker`, `stop_price`, `current_price`, `proximity_percent` |
| `grace_period_warning` | `ticker`, `holding_days`, `grace_days_remaining` |
| `market_regime_change` | `regime` (value: `"risk_off"`) |
| `daily_portfolio_summary` | `portfolio_value_gbp`, `open_position_count`, `unrealised_pnl_gbp` |
| `reflection_reminder` | `trade_id` (UUID string), `ticker`, `exit_date` (ISO date) — v2.37, DS-19 |
| `split_to_confirm` | `position_id` (UUID string), `ticker`, `ratio_label` (e.g. `"2:1"`), `effective_date` (ISO date) — v2.75, DS-45 |

---

## 10. Notification Preferences Table

Per-alert-type email delivery preferences. One row per alert type per portfolio. Seeded automatically on first `GET /notifications/preferences` call; a preference type introduced later (v2.37: `reflection_reminder`, seeded `email_enabled = FALSE`; v2.75: `split_to_confirm`, seeded `TRUE` — every type except `reflection_reminder` defaults TRUE) is backfilled for already-seeded portfolios on the next `GET`.

```sql
CREATE TABLE notification_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL CHECK (alert_type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary',
        'reflection_reminder',
        'split_to_confirm'          -- DS-45 (v2.75)
    )),
    email_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_notification_preferences_portfolio_type UNIQUE (portfolio_id, alert_type)
);

CREATE INDEX idx_notification_preferences_portfolio ON notification_preferences(portfolio_id);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | FK to portfolios |
| alert_type | VARCHAR(50) | NO | Alert type key |
| email_enabled | BOOLEAN | NO | `true` = send email when this type triggers. Default `true`. |
| created_at | TIMESTAMPTZ | NO | Record creation timestamp |
| updated_at | TIMESTAMPTZ | NO | Last update timestamp |

### Constraints

- `UNIQUE (portfolio_id, alert_type)` — one preference row per type per portfolio.

### Channel scope (v2.1)

Email is the only delivery channel in v2.1. SMS is not implemented. The schema supports future channel columns (e.g. `sms_enabled`) without migration impact.

---

## 11. Price Alerts Table

User-created ticker/condition/threshold alerts. Many rows per portfolio, unconstrained by open positions. Evaluated as a step inside `POST /alerts/evaluate`. Introduced ST-02 (BLG-FE-116, EPIC-02, v7.5); schema pre-designed in `docs/specs/blg_fe_116_pre_implementation_readiness_pass.md` AC-01.

```sql
CREATE TABLE price_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    ticker VARCHAR(10) NOT NULL,
    condition VARCHAR(10) NOT NULL CHECK (condition IN ('above', 'below')),
    threshold_price NUMERIC(10, 4) NOT NULL CHECK (threshold_price > 0),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_price_alerts_portfolio_active ON price_alerts(portfolio_id, active);

-- DS-28 (v2.54, ST-20): at most one ACTIVE alert per (portfolio, ticker, condition, threshold).
CREATE UNIQUE INDEX idx_price_alerts_active_unique
    ON price_alerts (portfolio_id, ticker, condition, threshold_price)
    WHERE active = TRUE;
```

**Uniqueness of active alerts (v2.54 — ST-20, BLG-OPS-175):** the partial unique index `idx_price_alerts_active_unique` allows only one **active** alert per `(portfolio_id, ticker, condition, threshold_price)`. Inactive (triggered or deactivated) rows are not constrained, so the same alert can be created again after it fires. `create_price_alert()` already returns the existing active alert for a sequential double-submit (ST-09, v9.9); the index closes the concurrent case, and the service absorbs the resulting unique violation by returning the alert the other request created. Migration: DS-28.

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | FK to portfolios |
| ticker | VARCHAR(10) | NO | Not constrained to open positions or watchlist — any ticker accepted by `utils.pricing.get_current_price(ticker)`. |
| condition | VARCHAR(10) | NO | `above` or `below` — direction of the threshold crossing. |
| threshold_price | NUMERIC(10,4) | NO | Same precision as `positions.current_price`. Must be `> 0`. |
| active | BOOLEAN | NO | `true` until triggered (single-fire, not repeating) or explicitly deactivated by the user. |
| triggered_at | TIMESTAMPTZ | YES | `null` until fired. |
| created_at | TIMESTAMPTZ | NO | Alert creation timestamp |
| updated_at | TIMESTAMPTZ | NO | Last update timestamp |

### Constraints

- Per-portfolio active-alert cap of 50 enforced at the API layer (not the DB) — see `docs/specs/api_contracts/alerts_endpoints.md §POST /price-alerts`.

---

## Position & Trade Plan Lifecycle State Diagram

**Added ST-29 (BLG-SPEC-142, EPIC-04, v9.5).** Canonical state diagram for the two lifecycle state machines in this system: a `trade_plans` row's `status`, and a `positions` row's `status` + `position_state`. Cross-referenced by `docs/specs/api_contracts/trade_plan_endpoints.md`, `docs/specs/api_contracts/position_endpoints.md`, and `docs/specs/frontend/pages/trade_plan.md` (all 3 must link back here rather than restate the diagram — see each file's own cross-reference note).

**Discovery note (relevant to why this diagram wasn't accurate before now — resolved, ST-24, EPIC-05, v9.8, BLG-SPEC-154):** researching this diagram surfaced that `backend/database.py::ensure_trade_plans_extended_status()` extends `trade_plans_status_check` to 7 statuses (`draft`, `research_pending`, `research_complete`, `entry_conditions_set`, `active`, `closed`, `abandoned`) — confirmed live via a direct query against this session's available `DATABASE_URL` (readonly staging): `pg_get_constraintdef` on `trade_plans_status_check` returns exactly this 7-value list. This migration was applied live and was already fully documented and used correctly in `docs/specs/frontend/pages/trade_plan.md` §9's Status Badge Scheme (all 7 statuses, v3.3), but had no DS-xx entry here until now — corrected: the `trade_plans` `CREATE TABLE` block (§Trade Plan Object, DS-04) now documents the live 7-value CHECK constraint directly, and its own migration entry, DS-21, records the `ensure_trade_plans_extended_status()` DDL.

### Trade Plan Lifecycle (`trade_plans.status`)

```mermaid
stateDiagram-v2
    [*] --> draft: POST /trade-plans
    draft --> research_pending: user-driven research workflow
    research_pending --> research_complete
    research_complete --> entry_conditions_set
    entry_conditions_set --> active: position_service.add_position() auto-link (sets position_id in the same write)
    draft --> active: auto-link (no research steps required)
    research_pending --> active: auto-link
    research_complete --> active: auto-link
    active --> closed: linked position fully exits (position_service.exit_position, ST-11)
    draft --> abandoned: PUT /trade-plans/{id} {status: abandoned}
    research_pending --> abandoned
    research_complete --> abandoned
    entry_conditions_set --> abandoned
    abandoned --> [*]
    closed --> [*]
```

Plain-text equivalent (for non-rendering contexts): `draft` → (optionally) `research_pending` → `research_complete` → `entry_conditions_set` → `active` → `closed`. Each of the 4 pre-`active` states may instead transition directly to `abandoned` (terminal). `active` requires a non-null `position_id`, enforced by `trade_plans_active_requires_position_check` (DS-12) — the only code path that sets `status = 'active'` is `position_service.py::add_position()`'s auto-link step, which always sets `position_id` in the same write. `active` → `closed` happens when the linked position closes: `position_service.exit_position()`'s full-exit path sets every `active` plan linked to the position to `closed` (best-effort per plan, audit source `position-exit`; a partial exit leaves it `active`), and the DS-41 startup backfill closed the plans left `active` before v9.17 (ST-11, BLG-BE-211; see Position Lifecycle below); `abandoned` requires `abandonment_reason` (enforced at the API layer, DS-06). Both `abandoned` and `closed` are terminal — no code path transitions out of either.

### Position Lifecycle (`positions.status` + `positions.position_state`)

```mermaid
stateDiagram-v2
    [*] --> open: POST /positions (via add_position(), optionally auto-linking a trade_plans row)
    state open {
        [*] --> GRACE: fewer than 10 calendar days since entry (any price)
        GRACE --> PROFITABLE: grace elapsed, price > entry
        GRACE --> LOSING: grace elapsed, price <= entry
        GRACE --> EXIT_ZONE: grace elapsed, price >= entry + 2R
        PROFITABLE --> EXIT_ZONE: price >= entry + 2R (R = entry - initial_stop)
        EXIT_ZONE --> PROFITABLE: price < entry + 2R
        PROFITABLE --> LOSING: price <= entry
        LOSING --> PROFITABLE: price > entry
        LOSING --> EXIT_ZONE
        UNKNOWN --> GRACE: data restored
        UNKNOWN --> PROFITABLE: data restored
        UNKNOWN --> LOSING: data restored
    }
    open --> closed: POST /positions/{id}/exit (creates a trade_history row)
    closed --> [*]
```

Plain-text equivalent: `positions.status` is `open` or `closed` — a position row is never deleted, just transitioned (the "Lifecycle note" at the top of the Positions Table section above). While `open`, `position_state` (DS-05) is recomputed on every `GET /positions` call by `PositionLifecycleService.compute_position_state()` (`backend/services/position_lifecycle_service.py`) in priority order `GRACE` (fewer than 10 calendar days, any price — v9.10 ST-12) → `LOSING` (native price ≤ entry) → `EXIT ZONE` (price ≥ entry + 2R) → `PROFITABLE` (price > entry), with `UNKNOWN` only when entry price, current price or entry date is missing. Post-grace states follow `strategy_rules.md` §9's P&L sign; `EXIT ZONE` is a display sub-state of §9 PROFITABLE (v9.10 ST-11, BLG-SPEC-196, `docs/specs/position_lifecycle_states_registry.md`). The diagram above shows the transitions this order permits between consecutive recomputations; a position never returns to `GRACE` once the grace window elapses (calendar days only increase), except from `UNKNOWN` if the missing data is restored while still in grace. `state_history` (DS-05) is an append-only audit trail of every transition, never truncated. `EXIT ZONE` and `UNKNOWN` are both display-only — §13: no automated action is taken on any `position_state` value. On `open` → `closed`, `POST /positions/{id}/exit` creates the corresponding `trade_history` row (§3 above) — the position row itself is retained, not deleted, matching the Positions Table's own "serves both open and closed positions" convention.

### Lifecycle Transition Reasons (`state_history`, `position_state_history`)

*(v2.71 — ST-28, EPIC-05, v9.18, BLG-BE-179. Convention only; no schema change, no stored value is rewritten.)*

A transition written to `state_history` or `position_state_history` normally records a price move. One set did not: the v9.12 currency correction (ST-13, BLG-BE-149, PR #2025) made the badge compare a US position's native entry with its native price, so on the first recompute after it, an affected US position could change state with no market move. Those transitions have the reason **`basis_correction`**, derived on read by `services/position_lifecycle_service.py`:

- `tag_basis_correction_transitions(position)` returns `state_history` with `"reason": "basis_correction"` on that entry (a copy; the column is not changed).
- `basis_correction_history_row_id(position, rows)` returns the `position_state_history` row id.

**Rule:** for a US position whose `entry_date` is before 2026-10-13, the first transition at or after **2026-10-13T19:04:30Z** (`BASIS_CORRECTION_CUTOFF_UTC`, PR #2025's merge to `main`; the production deploy time is not recorded, so this is the Product Owner's cut-off, 2026-11-23). If either side of that transition is `GRACE` (grace ignores price) or `UNKNOWN` (missing data), no transition is tagged. A first-seen row (`state_history` entry 0, or a `position_state_history` row with `from_state` NULL) is not a transition. Later transitions are real.

**Readers:** lifecycle analytics that count transitions or measure days in a state exclude `basis_correction` transitions. `days_in_state` on `GET /positions` is not changed: it reads `state_entered_at`, and any position still in the state it entered at the correction has since re-entered or held it through real prices.

**Known limit:** the cut-off is the merge time, and a recompute only runs when `GET /positions` is called. If an affected position's first post-cut-off recompute changed nothing and its next transition was a real move, that move is tagged. The tag is a reading aid, not a correction of stored data.

**Known issue: US states recorded from v9.12 to v9.16** *(decision 2026-12-29, Data Model & Domain Schema Owner; ST-53, EPIC-03, v9.22, BLG-BE-210)*. Between **2026-10-13T19:04:30Z** (PR #2025) and **2026-11-10T09:26:41Z** (PR #2229) `GET /positions` compared a US position's native price with its native entry multiplied by the FX rate a second time, so a position up by less than about 25% in dollars was stored as `LOSING`, and a US transition dated in that window in `positions.state_history` or `position_state_history` cannot be trusted. Production held **none** when read on 2026-12-29: no row of either in the window, for any market (`position_state_history` has 26 rows, the last on 2026-10-07). The decision is to document the window and correct nothing. The count was read with:

```sql
SELECT COUNT(*) FROM position_state_history
WHERE entered_at BETWEEN '2026-10-13T19:04:30Z' AND '2026-11-10T09:26:41Z';
SELECT COUNT(*) FROM positions p, jsonb_array_elements(COALESCE(p.state_history, '[]'::jsonb)) h
WHERE (h->>'entered_at')::timestamptz BETWEEN '2026-10-13T19:04:30Z' AND '2026-11-10T09:26:41Z';
```

### How the two lifecycles connect

A `trade_plans` row may link to a `positions` row via `position_id` (nullable — DS-12's note: "a plan may legitimately exist pre-entry, or be abandoned, with no position ever attached"). The link is set exactly once, at `active` transition time, by `position_service.py::add_position()`'s auto-link step — no code path re-links or un-links an existing `position_id`. See `docs/specs/data_model.md`'s own "Trade Plan to Position Linkage" section above for the full linkage field reference.

---

## Migration History

### Migration from v1.1 to v1.2

```sql
BEGIN;
ALTER TABLE positions ADD COLUMN fill_price DECIMAL(10, 4);
ALTER TABLE positions ADD COLUMN fill_currency VARCHAR(3);
ALTER TABLE positions ADD COLUMN fee_type VARCHAR(20);
COMMIT;
```

### Migration from v1.2 to v1.3

```sql
BEGIN;
CREATE TABLE cash_transactions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    type VARCHAR(20) NOT NULL CHECK (type IN ('deposit', 'withdrawal')),
    amount DECIMAL(12, 2) NOT NULL,
    date DATE NOT NULL,
    note TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE portfolio_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    snapshot_date DATE NOT NULL,
    total_value DECIMAL(12, 2) NOT NULL,
    cash_balance DECIMAL(12, 2) NOT NULL,
    positions_value DECIMAL(12, 2) NOT NULL,
    total_pnl DECIMAL(12, 2) NOT NULL,
    position_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (portfolio_id, snapshot_date)
);
ALTER TABLE positions ALTER COLUMN shares TYPE DECIMAL(10, 4);
INSERT INTO cash_transactions (portfolio_id, type, amount, date, note)
SELECT id, 'deposit', initial_cash, created_at::date, 'Initial deposit (migration)'
FROM portfolios;
COMMIT;
```

### Migration from v1.3 to v1.4

```sql
BEGIN;
ALTER TABLE positions ADD COLUMN entry_note TEXT;
ALTER TABLE positions ADD COLUMN exit_note TEXT;
ALTER TABLE positions ADD COLUMN tags TEXT[];
ALTER TABLE trade_history ADD COLUMN entry_note TEXT;
ALTER TABLE trade_history ADD COLUMN exit_note TEXT;
ALTER TABLE trade_history ADD COLUMN tags TEXT[];
CREATE INDEX idx_positions_tags ON positions USING GIN(tags);
CREATE INDEX idx_trade_history_tags ON trade_history USING GIN(tags);
COMMIT;
```

### Migration from v1.4 to v1.5

```sql
BEGIN;
ALTER TABLE settings ADD COLUMN min_trades_for_analytics INTEGER DEFAULT 10;
COMMIT;
```

### Migration from v1.5 to v1.6

```sql
BEGIN;
ALTER TABLE positions ALTER COLUMN fees_paid SET NOT NULL;
CREATE TABLE signals (
    id UUID NOT NULL DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL,
    ticker VARCHAR(20) NOT NULL,
    market VARCHAR(5) NOT NULL,
    signal_date DATE NOT NULL,
    rank INTEGER NOT NULL,
    momentum_percent NUMERIC(10, 2) NOT NULL,
    current_price NUMERIC(10, 4) NOT NULL,
    price_gbp NUMERIC(10, 4) NOT NULL,
    atr_value NUMERIC(10, 4) NOT NULL,
    volatility NUMERIC(10, 6) NOT NULL,
    initial_stop NUMERIC(10, 4) NOT NULL,
    suggested_shares INTEGER NOT NULL,
    allocation_gbp NUMERIC(12, 2) NOT NULL,
    total_cost NUMERIC(12, 2) NOT NULL,
    status VARCHAR(20) NULL DEFAULT 'new',
    position_id UUID NULL,
    created_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITHOUT TIME ZONE NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT signals_pkey PRIMARY KEY (id),
    CONSTRAINT signals_portfolio_id_ticker_signal_date_key UNIQUE (portfolio_id, ticker, signal_date),
    CONSTRAINT signals_portfolio_id_fkey FOREIGN KEY (portfolio_id) REFERENCES portfolios(id),
    CONSTRAINT signals_position_id_fkey FOREIGN KEY (position_id) REFERENCES positions(id),
    CONSTRAINT signals_market_check CHECK (market IN ('US', 'UK')),
    CONSTRAINT signals_status_check CHECK (status IN ('new', 'entered', 'dismissed', 'expired', 'already_held'))
);
CREATE INDEX IF NOT EXISTS idx_signals_portfolio ON signals USING btree (portfolio_id);
CREATE INDEX IF NOT EXISTS idx_signals_status ON signals USING btree (status);
CREATE INDEX IF NOT EXISTS idx_signals_date ON signals USING btree (signal_date DESC);
CREATE INDEX IF NOT EXISTS idx_signals_ticker ON signals USING btree (ticker);
COMMIT;
```

**Later status of the `fees_paid` statement above (ST-30, EPIC-05, v9.9, BLG-SPEC-165):** the `ALTER TABLE positions ALTER COLUMN fees_paid SET NOT NULL` line in this block was found **not in effect** on live staging at v9.5 (`BLG-SPEC-151`); no record shows it being dropped, and nothing re-applies it idempotently. It is re-applied as **DS-23** below, which is now the authoritative record for this constraint. The rest of this block (the `signals` table) is unaffected.

### Migration from v1.6 to v1.7

**Purpose:** Add `default_risk_percent` to the settings table to support Position Sizing Calculator widget pre-population (roadmap item 3.2, Decision 5).

**Safety:** Safe to apply without downtime. `NOT NULL DEFAULT 1.00` means all existing rows receive `1.00` automatically at migration time. The check constraint is evaluated post-default so no existing row will violate it.

```sql
BEGIN;

ALTER TABLE settings
    ADD COLUMN default_risk_percent DECIMAL(4, 2) NOT NULL DEFAULT 1.00,
    ADD CONSTRAINT settings_risk_percent_check
        CHECK (default_risk_percent > 0 AND default_risk_percent <= 100);

COMMIT;
```

**Verification query (run after migration):**

```sql
SELECT id, default_risk_percent
FROM settings;
-- Expected: all rows show 1.00
```

---

## Deprecated Tables

**Documentation backfill — no new migration applied.** Added retroactively (v2.19, ST-04, EPIC-01, v7.10, BLG-BE-41 deprecated-table read-path audit) — this table's deprecation predates this section's existence and was previously undocumented here, discoverable only via `claude/backlog/backlog_archive.md`'s `BLG-BE-40` record. Recorded now so future deprecated-table audits (per `BLG-BE-41`'s own acceptance criteria — "cross-check against `data_model.md` migration history for tables marked deprecated") have a canonical entry to check against instead of re-deriving it from backlog history each time.

### `tickers` — superseded by `ticker_universe`

**Deprecated:** 2026-07-02 (v6.4, `BLG-BE-40`). **Superseded by:** `ticker_universe` (created via `services/ticker_universe_service.py::ensure_ticker_universe_table()`, not tracked as a numbered migration in this document since it is created idempotently at call time rather than via a one-off `ALTER`/`CREATE` migration script, consistent with this codebase's `ensure_*` convention).

`signal_service.py` read `tickers` directly until v6.4, when it was switched to `services.ticker_universe_service.get_all_tickers(active_only=True)` (`BLG-BE-40`, P1 production-correctness fix). A second, unused read of `tickers` was found in `database.py::get_all_tickers()` during this audit (`BLG-BE-41`) — confirmed to have zero callers anywhere in the codebase (dead code, not a live correctness bug) and removed in the same commit as this note.

Do not add new reads of `tickers`. All ticker-universe lookups must go through `services.ticker_universe_service`.

---

## Planned Future Schema Changes

### v1.8 — Trade Reflections (implemented — v1.9 Sprint 1)

One reflection record per closed trade. Upsert model — a reflection may be saved once and updated; skip leaves no record. Linked to `trade_history` by UUID.

```sql
CREATE TABLE trade_reflections (
    id                    UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trade_id              UUID NOT NULL REFERENCES trade_history(id) ON DELETE CASCADE,
    trade_rationale       TEXT,
    what_worked           TEXT,
    what_didnt_work       TEXT,
    discipline_assessment TEXT,
    key_takeaway          TEXT,
    created_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at            TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_trade_reflections_trade UNIQUE (trade_id)
);

CREATE INDEX idx_trade_reflections_trade ON trade_reflections(trade_id);
```

> **Live indexes (staging, 2026-10-13, v2.60):** `idx_trade_reflections_trade` does not exist live. It would duplicate the unique index behind `UNIQUE (trade_id)`, which is named `trade_reflections_trade_id_key` live, not `uq_trade_reflections_trade`. See §Drift Detector Triage.

#### Field definitions

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| trade_id | UUID | NO | FK to `trade_history.id`. Unique — one reflection per trade. |
| trade_rationale | TEXT | YES | "Why did you enter this trade? What was the setup?" |
| what_worked | TEXT | YES | "What did the trade do well?" |
| what_didnt_work | TEXT | YES | "What went wrong or was unexpected?" |
| discipline_assessment | TEXT | YES | "Did you follow your rules?" |
| key_takeaway | TEXT | YES | "One lesson from this trade." |
| created_at | TIMESTAMP | NO | First save timestamp |
| updated_at | TIMESTAMP | NO | Last save timestamp (equals created_at on first save) |

#### Design decisions

- **1:1 via UNIQUE constraint** — `UNIQUE (trade_id)` enforces one reflection per trade at the DB level. Backend should use `INSERT … ON CONFLICT (trade_id) DO UPDATE SET …, updated_at = NOW()`.
- **All five reflection fields nullable** — spec §6 permits submission with any subset, including all empty.
- **No portfolio FK** — derivable via `trade_history.portfolio_id`; omitted to keep the table lean.
- **`ON DELETE CASCADE`** — if the trade history record is deleted, its reflection is deleted with it.
- **Max lengths not enforced at DB level** — spec §5 states 500 chars per field; enforce at API validation layer to avoid migration overhead if limits change.

#### Required endpoints (to be documented in `docs/specs/api_contracts/trade_endpoints.md`)

| Method | Path | Description |
|--------|------|-------------|
| POST | `/trades/{trade_id}/reflection` | Create or update reflection (upsert). |
| GET | `/trades/{trade_id}/reflection` | Retrieve existing reflection. Returns 404 if none saved yet. |

---

### v2.0 — Multi-User (Planned)

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE,
    password_hash VARCHAR(255),
    created_at TIMESTAMP
);

ALTER TABLE portfolios ADD COLUMN user_id UUID REFERENCES users(id);
```

---

### Migration from v1.8 to v1.9

**Purpose:** Introduce alert rules, notifications, and notification preferences tables for EPIC-02 Alerts & Notifications (v2.1). Replaces the placeholder v1.9 planned schema.

**Safety:** Safe to apply without downtime. All new tables — no changes to existing tables.

```sql
BEGIN;

CREATE TABLE alert_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    type VARCHAR(50) NOT NULL CHECK (type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary'
    )),
    enabled BOOLEAN NOT NULL DEFAULT TRUE,
    threshold_percent DECIMAL(5, 2),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_alert_rules_portfolio_type UNIQUE (portfolio_id, type)
);

CREATE INDEX idx_alert_rules_portfolio ON alert_rules(portfolio_id);

CREATE TABLE notifications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL CHECK (alert_type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary'
    )),
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    context JSONB,
    read BOOLEAN NOT NULL DEFAULT FALSE,
    delivered BOOLEAN NOT NULL DEFAULT FALSE,
    delivery_attempted_at TIMESTAMPTZ,
    delivery_attempts INTEGER NOT NULL DEFAULT 0,
    delivery_error TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_notifications_portfolio ON notifications(portfolio_id);
CREATE INDEX idx_notifications_created ON notifications(created_at DESC);
CREATE INDEX idx_notifications_read ON notifications(portfolio_id, read);

CREATE TABLE notification_preferences (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    alert_type VARCHAR(50) NOT NULL CHECK (alert_type IN (
        'stop_loss_approach',
        'grace_period_warning',
        'market_regime_change',
        'daily_portfolio_summary'
    )),
    email_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_notification_preferences_portfolio_type UNIQUE (portfolio_id, alert_type)
);

CREATE INDEX idx_notification_preferences_portfolio ON notification_preferences(portfolio_id);

COMMIT;
```

**Verification query (run after migration):**

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_name IN ('alert_rules', 'notifications', 'notification_preferences');
-- Expected: 3 rows
```

---

### Migration from v1.9 to v2.0

**Purpose:** Add slippage tracking. `positions.user_fill_price` captures the user's actual broker fill at entry time (optional). `trade_history.fill_price` is copied from `user_fill_price` at exit and used to compute `slippage_pct` in the API response.

**Safety:** Both columns are nullable — no existing row will violate any constraint. Safe to apply without downtime.

```sql
BEGIN;
ALTER TABLE positions ADD COLUMN user_fill_price DECIMAL(10, 4);
ALTER TABLE trade_history ADD COLUMN fill_price DECIMAL(10, 4);
COMMIT;
```

*(Relocated here from its previous out-of-order position — ST-19, BLG-SPEC-75, EPIC-04, v9.3. Was previously listed before "Migration from v1.8 to v1.9" despite being the later version; content unchanged, only its position in the document moved to restore ascending order.)*

---

## DS-03 — Sector & Industry Enrichment (v2.4, 2026-04-24)

**Story:** ST-05 (EPIC-02, v2.9)

`sector` and `industry` are **virtual fields** returned by `GET /positions` (and future screener result endpoints). They are derived on-request from Yahoo Finance (`yfinance.Ticker.info`) and are not stored in the `positions` table.

**No database migration is required.** These fields are enriched at API response time via `services/sector_service.py`. Fields will be `null` when Yahoo Finance does not carry classification for a ticker (common for some UK-listed stocks).

| Field | Source | Type | Nullable | Description |
|-------|--------|------|----------|-------------|
| `sector` | `yfinance.Ticker.info['sector']` | String | YES | Yahoo Finance sector classification (e.g. "Technology") |
| `industry` | `yfinance.Ticker.info['industry']` | String | YES | Yahoo Finance industry classification (e.g. "Semiconductors") |

These fields appear in the `GET /positions` API response on each open position and in the screener result schema (`docs/specs/screener_results_schema.md §1.1`).

---

---

## DS-04 — Trade Plan Object (v2.5, 2026-04-30)

**Story:** ST-01 (EPIC-01, v3.1)

The `trade_plans` table stores structured pre-trade reasoning documents linked optionally to a position.

### Table: trade_plans

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS trade_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id) ON DELETE CASCADE,
    position_id UUID REFERENCES positions(id) ON DELETE SET NULL,
    ticker VARCHAR(20) NOT NULL,
    market VARCHAR(10) NOT NULL CHECK (market IN ('US', 'UK')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    setup_thesis TEXT,
    entry_rationale TEXT,
    regime_context_at_entry VARCHAR(50),
    r_target NUMERIC(8,2),
    early_exit_conditions TEXT,
    confirmation_criteria TEXT,
    checklist_completed BOOLEAN NOT NULL DEFAULT FALSE,
    checklist_items JSONB NOT NULL DEFAULT '[]'::JSONB,
    status VARCHAR(20) NOT NULL DEFAULT 'draft' CHECK (status IN (
        'draft', 'research_pending', 'research_complete',
        'entry_conditions_set', 'active', 'closed', 'abandoned'))
    -- Original CHECK at table creation (v3.1) only allowed ('draft', 'active', 'closed').
    -- Extended to the 7-value list shown here by DS-21 (v9.8, BLG-SPEC-154) via
    -- ensure_trade_plans_extended_status() -- see DS-21 below for the live migration.
);

CREATE INDEX idx_trade_plans_portfolio ON trade_plans(portfolio_id);
CREATE INDEX idx_trade_plans_position ON trade_plans(position_id) WHERE position_id IS NOT NULL;
CREATE INDEX idx_trade_plans_ticker_upper ON trade_plans (UPPER(ticker));
CREATE INDEX idx_trade_plans_status ON trade_plans(status);

COMMIT;
```

**Verification query (run after migration):**

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public' AND table_name = 'trade_plans';
-- Expected: 1 row
```

### Field Reference

| Field | Type | Nullable | Provenance | Description |
|-------|------|----------|------------|-------------|
| `id` | UUID | NO | system-stamped | Primary key |
| `portfolio_id` | UUID | NO | system-stamped | Foreign key to `portfolios` |
| `position_id` | UUID | YES | user-entered | Foreign key to `positions`; null until a position is opened. **User-entered or derived:** set by the user's "Start Trade from Plan" flow, or linked by the system at entry to the most recent unlinked draft for the ticker (BLG-BE-46) |
| `ticker` | VARCHAR(20) | NO | user-entered | Ticker symbol |
| `market` | VARCHAR(10) | NO | user-entered | `US` or `UK` |
| `created_at` | TIMESTAMPTZ | NO | system-stamped | Creation timestamp |
| `updated_at` | TIMESTAMPTZ | NO | system-stamped | Last update timestamp |
| `setup_type` | VARCHAR(50) | YES | user-entered | Setup category (enum in `openapi.yaml`) |
| `setup_thesis` | TEXT | YES | user-entered | High-level setup thesis. User-entered, or AI-drafted and then accepted or edited by the user; `thesis_model_version` is set only while the text is unedited AI output |
| `entry_rationale` | TEXT | YES | user-entered | Specific entry rationale (user-entered or accepted AI draft, as `setup_thesis`) |
| `confirmation_criteria` | TEXT | YES | user-entered | Criteria needed before executing entry (user-entered or accepted AI draft) |
| `early_exit_conditions` | TEXT | YES | user-entered | Conditions that would prompt early exit (user-entered or accepted AI draft) |
| `invalidation_condition` | TEXT | YES | user-entered | Condition that would invalidate the setup |
| `regime_context_at_entry` | VARCHAR(50) | YES | user-entered | Regime status at plan creation (e.g. `risk_on`). Stored as submitted; the form pre-fills it from `GET /market/status` and the user can change it |
| `r_target` | NUMERIC(8,2) | YES | user-entered | Target R-multiple |
| `planned_entry_price` | NUMERIC(20,6) | YES | user-entered | Planned entry price, native currency |
| `planned_stop_price` | NUMERIC(20,6) | YES | user-entered | Planned stop price, native currency |
| `planned_quantity` | INTEGER | YES | user-entered | Planned share count |
| `risk_percent_used` | NUMERIC(4,2) | YES | user-entered | Risk % the plan was sized with, as submitted by the client |
| `checklist_completed` | BOOLEAN | NO | user-entered | Whether the pre-entry checklist is complete (the form sets it when every item is ticked) |
| `checklist_items` | JSONB | NO | user-entered | Checklist items `[{item, checked}]` |
| `trade_tags` | TEXT[] | YES | user-entered | Plan tags |
| `status` | VARCHAR(20) | NO | user-entered | Workflow status, one of the 7 values in DS-21 (`draft`, `research_pending`, `research_complete`, `entry_conditions_set`, `active`, `closed`, `abandoned`). Set by the user; the API rejects `active` without a linked position |
| `abandonment_reason` | VARCHAR(500) | YES | user-entered | Required when status=`abandoned`; enforced at API layer |
| `pre_entry_override_acknowledged` | BOOLEAN | YES | user-entered | The user acknowledged a pre-entry validation warning |
| `pre_entry_validation_snapshot` | JSONB | YES | derived | Pre-entry validation result at plan time, computed by the system and submitted by the client |
| `signal_id` | UUID | YES | system-stamped | The signal the plan was created from, passed through by the client; null for manual plans |
| `triggered_by_price_alert_id` | UUID | YES | system-stamped | The price alert whose notification created the plan; null otherwise |
| `is_ai_draft` | BOOLEAN | YES | system-stamped | Whether the plan was drafted by AI generation (set by the client from the generate-plan flow) |
| `thesis_model_version` | VARCHAR(50) | YES | system-stamped | AI model ID that produced the narrative fields; cleared when the user edits any of them |
| `thesis_prompt_version` | VARCHAR(20) | YES | system-stamped | Prompt version of that AI generation; cleared with `thesis_model_version` |
| `thesis_feedback` | VARCHAR(20) | YES | user-entered | `useful` / `not_useful` rating of the AI thesis (DS-09) |
| `portfolio_value_at_entry` | NUMERIC(12,2) | YES | system-stamped | Portfolio value from the latest snapshot, captured by the backend at plan creation (SI-02 DS-07) |
| `effective_settings_snapshot` | JSONB | YES | system-stamped | Settings in force at plan creation, captured by the backend (SI-02 DS-07) |
| `strategy_version_at_entry` | VARCHAR(10) | YES | system-stamped | Active `strategy_rules.md` version at plan creation (`get_current_strategy_version()`) |

**Provenance (v2.55 — ST-30, BLG-SPEC-173):** tags as for `positions` (§2). This table previously listed 16 of the 35 live columns and 4 of the 7 statuses; it now lists every column in `ensure_trade_plans_table()`, its `ALTER TABLE … ADD COLUMN` migrations in `database.py`, and `abandonment_reason`'s migration here, with the types those define. Two fields are explicitly mixed: `position_id` (user-linked or system auto-linked) and the four narrative fields (user-entered or an accepted AI draft, distinguished by `thesis_model_version`). `pre_entry_validation_snapshot`, `signal_id`, `is_ai_draft` and `risk_percent_used` arrive in the request body: the provenance tag names who produces the value, not who sends it.

### Down Migration

```sql
BEGIN;
DROP TABLE IF EXISTS trade_plans;
COMMIT;
```

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-04-30
- Head of Specs Team: Accepted — 2026-04-30

---

## Trade Plan to Position Linkage

No schema change — this section formalises the `trade_plans.position_id` → `positions.id` relationship already in production, referenced by SI-02's linked-trade-plan gate condition (`current_roadmap.md`). Behaviour below reflects `BLG-BE-46` (v6.8) and `BLG-FE-109` (v7.3); see `docs/specs/data_model.md` change history for those migrations' schema entries.

### Relationship

- `trade_plans.position_id` is a nullable foreign key to `positions.id` (`ON DELETE SET NULL` — see Trade Plan Object above).
- Cardinality is one trade plan to zero-or-one positions. The FK has no database-level uniqueness constraint, but application logic (`position_service.add_position()`) only ever assigns a currently-unlinked plan (`position_id IS NULL`) to a new position, and never re-parents a plan that is already linked.
- `positions` carries no reverse `trade_plan_id` column. The reverse lookup (position → its plan) is a query against `trade_plans` filtered by `position_id` (`get_trade_plans_by_position()`).
- `trade_history` (closed-trade rows) links to `positions` via its own `position_id` FK — not directly to `trade_plans`. A closed trade's linked plan, if any, is therefore reached via a two-hop join: `trade_history.position_id = positions.id` AND `trade_plans.position_id = positions.id`.

### When the link is set

`position_service.add_position()` sets `trade_plans.position_id` at position-creation time, via one of two paths:
1. **Explicit** — the caller passes `trade_plan_id` (the "Start Trade from Plan" flow, `BLG-FE-109`/v7.3): the named plan is looked up directly via `get_trade_plan_by_id()`.
2. **Best-effort match** — no `trade_plan_id` supplied: `get_unlinked_trade_plan_for_entry()` looks for the most recent plan with `position_id IS NULL` matching the new position's ticker and market (`BLG-BE-46`/v6.8 forward-fix).

In both cases the link is written only if a matching plan is found and its `position_id` is still `NULL` — this makes the write idempotent and prevents re-parenting an already-linked plan.

### Nullability and backfill posture

- `position_id` is nullable by design: a plan can be drafted before any position exists (`status = 'draft'`), and plans never tied to an actual trade (abandoned, exploratory) are expected to remain unlinked indefinitely.
- The 11 `trade_plans` rows created before the `BLG-BE-46` fix (v6.8) have `position_id = NULL` and were **not backfilled** — a ticker/date-proximity match against `trade_history` was assessed at the time and judged unreliable (decision recorded in `claude/cycles/2026-07-08__release-v6.8/qa_evidence_EPIC-01.md` and `lessons_learnt_closure.md` LP-12). These rows remain permanently unlinked; only trade plans created after the v6.8 fix accrue toward SI-02's linked-trade-plan count.

### Migration approach: forward-only, no backfill (ST-02, EPIC-01, v9.4)

**Story:** ST-02 (EPIC-01, v9.4) — `BLG-BE-116`

This subsection formalises, as an explicit migration-approach statement, the disposition already reached by `BLG-BE-52` and already assumed in practice by `DS-12`'s enforcement below. It does not reopen or re-litigate either.

Two approaches exist for handling `trade_plans.position_id` nullability against the 11 pre-`BLG-BE-46` legacy unlinked rows described above:

1. **Backfill** — retroactively resolve the 11 legacy `position_id IS NULL` rows to a linked position via some matching heuristic (e.g. ticker/date proximity against `trade_history`).
2. **Forward-only** — leave the 11 legacy rows permanently unlinked; apply any new integrity rules and enforcement only to rows inserted or updated going forward, with no retroactive validation pass against pre-existing data.

**Approach in effect: forward-only. Backfill is explicitly out of scope.** This is not a new decision — it formalises `BLG-BE-52`'s existing disposition (2026-07-09, Product Owner: declined to backfill, "no reliable ticker/time match exists" per the underlying `BLG-BE-46` RISK-01 assessment). A full scoping of what a backfill design would look like, kept for reference only should circumstances ever change, is documented separately at `docs/specs/trade_plans_position_id_backfill_scoping.md` (`ST-18`, prior cycle) — that document does not reopen `BLG-BE-52` either, and neither does this one.

**Which approach `DS-12` already assumes:** `DS-12`'s `trade_plans_active_requires_position_check` CHECK constraint (below) is added `NOT VALID` specifically so it enforces the active-requires-position rule on rows inserted or updated from `v2.25` forward, without retroactively validating the 11 pre-existing legacy rows against it. That is the forward-only approach described above, applied concretely — `DS-12` is this subsection's approach already in effect at the schema level, not a separate or later decision.

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-09-14 (agent-mediated; documentation-only, no schema change, formalises the already-effective `BLG-BE-52`/`DS-12` disposition; cross-checked against `docs/specs/trade_plans_position_id_backfill_scoping.md` and `DS-12`'s own `NOT VALID` migration for consistency)

### Known deviation — roadmap gate query

`current_roadmap.md`'s SI-02 gate condition (1) still counts linked trade plans with `JOIN trade_plans tp ON th.id = tp.position_id`. Per the relationship above, `trade_plans.position_id` holds a `positions.id`, so that query compares unrelated ids and always returns 0. The correct join is `tp.position_id = th.position_id`; joining through `positions` gives the same count.

`docs/specs/metrics/si02_drift_score.md` §2.4 is the canonical definition and carries the corrected query since its v1.4 (2026-12-29). `current_roadmap.md` is outside Sprint Execution's write scope, so `BLG-SPEC-251` tracks replacing the query there.

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-07-27 (agent-mediated; documentation-only, no schema change, behaviour verified against `backend/services/position_service.py` and `tests/test_position_trade_plan_link.py`)

---

## DS-05 — Position Lifecycle State Fields (v2.6, 2026-05-10)

**Story:** ST-01 (EPIC-01, v3.3)

Three columns added to `positions` to support the Arc 3 position lifecycle state machine (IT-01). State is computed by `PositionLifecycleService` — never set by direct DB writes from other services.

### Up Migration (v2.5 → v2.6)

```sql
BEGIN;

ALTER TABLE positions
    ADD COLUMN position_state VARCHAR(20),
    ADD COLUMN state_entered_at TIMESTAMP WITHOUT TIME ZONE,
    ADD COLUMN state_history JSONB NOT NULL DEFAULT '[]'::JSONB;

-- Back-fill open positions: GRACE if opened within last 10 trading days (Mon–Fri),
-- UNKNOWN otherwise. Closed positions remain NULL (no active lifecycle state).
WITH computed AS (
    SELECT
        id,
        CASE
            WHEN (
                SELECT COUNT(*)
                FROM generate_series(
                    entry_date::date + INTERVAL '1 day',
                    CURRENT_DATE,
                    INTERVAL '1 day'
                ) AS d
                WHERE EXTRACT(DOW FROM d) NOT IN (0, 6)
            ) <= 10 THEN 'GRACE'
            ELSE 'UNKNOWN'
        END AS new_state
    FROM positions
    WHERE status = 'open'
)
UPDATE positions p
SET
    position_state = c.new_state,
    state_entered_at = NOW(),
    state_history = jsonb_build_array(
        jsonb_build_object('state', c.new_state, 'entered_at', NOW()::text)
    )
FROM computed c
WHERE p.id = c.id;

COMMIT;
```

**Verification query (run after migration):**

```sql
SELECT position_state, COUNT(*) FROM positions WHERE status = 'open' GROUP BY position_state;
-- Expected: rows for GRACE and/or UNKNOWN; no NULLs for open positions
SELECT COUNT(*) FROM positions WHERE status = 'open' AND state_history = '[]'::jsonb;
-- Expected: 0
```

### Down Migration (v2.6 → v2.5)

```sql
BEGIN;
ALTER TABLE positions
    DROP COLUMN IF EXISTS position_state,
    DROP COLUMN IF EXISTS state_entered_at,
    DROP COLUMN IF EXISTS state_history;
COMMIT;
```

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-05-10
- Head of Specs Team: Accepted — 2026-05-10

### Known Deviations

| Field | Detail |
|-------|--------|
| Description | ST-01 AC specified "Alembic migration script"; implementation used project-standard direct SQL migration (documented in this section). Alembic is not used in this project — direct SQL migrations are the canonical project pattern. |
| Canonical requirement | ST-01 acceptance criteria (sprint_backlog.md v3.3): "Alembic migration script created and applied" |
| Priority | P3 — cosmetic spec wording mismatch; implementation is correct for project |
| Target resolution release | v3.4 — update sprint backlog template to specify "direct SQL migration" instead of "Alembic migration" for future stories |
| Owner | Data Model Domain & Schema Owner |
| Backlog reference | No separate backlog item filed — accepted as correct project pattern per Data Model owner sign-off 2026-05-10; documented as DEV-v33-01 in verification_report.md §4 (cycle 2026-05-09__release-v3.3) |

---

## DS-06 — Add abandonment_reason to trade_plans (v2.7, 2026-05-10)

**Story:** ST-17 (EPIC-04, v3.3)

Adds `abandonment_reason` as a nullable VARCHAR column to support the trade plan abandonment feature (BLG-FEAT-21). The column is enforced non-null at the API layer when `status = 'abandoned'`; no DB constraint is applied so that existing rows and programmatic transitions are unaffected.

### Up Migration (v2.6 → v2.7)

```sql
BEGIN;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS abandonment_reason VARCHAR(500) NULL;
COMMIT;
```

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'trade_plans' AND column_name = 'abandonment_reason';
-- Expected: 1 row, data_type character varying, is_nullable YES
```

### Down Migration (v2.7 → v2.6)

```sql
BEGIN;
ALTER TABLE trade_plans DROP COLUMN IF EXISTS abandonment_reason;
COMMIT;
```

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-05-10 (agent-mediated, v3.3 sprint execution)

---

---

## DS-07 — Add watchlisted to signals_status_check (v2.8, 2026-05-18)

**Story:** ST-01 (EPIC-01, v3.7)

Extends the `signals_status_check` CHECK constraint to include `'watchlisted'` status. This supports the signal-to-watchlist workflow (BLG-FE-33): when a user adds a ticker to the watchlist from a signal card, the signal is transitioned to `status = 'watchlisted'`. The existing statuses (`new`, `entered`, `dismissed`, `expired`, `already_held`) are unchanged.

### Up Migration (v2.7 → v2.8)

```sql
BEGIN;
ALTER TABLE signals DROP CONSTRAINT IF EXISTS signals_status_check;
ALTER TABLE signals ADD CONSTRAINT signals_status_check
    CHECK (status IN ('new', 'entered', 'dismissed', 'expired', 'already_held', 'watchlisted'));
COMMIT;
```

### Verification

```sql
SELECT constraint_name, check_clause
FROM information_schema.check_constraints
WHERE constraint_name = 'signals_status_check';
-- Expected: 1 row with check_clause containing 'watchlisted'
```

### Down Migration (v2.8 → v2.7)

```sql
BEGIN;
ALTER TABLE signals DROP CONSTRAINT IF EXISTS signals_status_check;
ALTER TABLE signals ADD CONSTRAINT signals_status_check
    CHECK (status IN ('new', 'entered', 'dismissed', 'expired', 'already_held'));
COMMIT;
```

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-05-18 (agent-mediated, v3.7 sprint execution)

---

---

## DS-08 — Add commission and spread cost columns to trade_history (v2.9, 2026-06-19)

**Story:** ST-03 (EPIC-02, v6.0) — BLG-FEAT-20

Adds two optional cost columns to `trade_history` to support net-of-costs performance tracking. Both columns are nullable; existing rows are unaffected. The migration is idempotent (`ADD COLUMN IF NOT EXISTS`).

### Up Migration (v2.8 → v2.9)

```sql
BEGIN;
ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS commission_gbp NUMERIC(10, 2);
ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS spread_cost_gbp NUMERIC(10, 2);
COMMIT;
```

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'trade_history'
  AND column_name IN ('commission_gbp', 'spread_cost_gbp');
-- Expected: 2 rows, data_type=numeric, is_nullable=YES
```

### Down Migration (v2.9 → v2.8)

```sql
BEGIN;
ALTER TABLE trade_history DROP COLUMN IF EXISTS commission_gbp;
ALTER TABLE trade_history DROP COLUMN IF EXISTS spread_cost_gbp;
COMMIT;
```

### New computed field: net_r_multiple

`net_r_multiple` is not stored in the database. It is computed at query time in `trade_service.get_trade_history_with_stats()` using the formula:

```
net_r = (pnl - commission_gbp - spread_cost_gbp) / initial_risk_gbp
```

where `initial_risk_gbp = (entry_price - stop_price_at_entry) × shares / fx_rate` (USD-denominated positions are converted to GBP at `entry_fx_rate`, or `exit_fx_rate` when no entry rate is stored). Returns `null` when cost data, stop data or, for a US trade, both rates are absent *(v9.22, ST-52)*.

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-06-19 (agent-mediated, v6.0 sprint execution)

---

## DS-09 — Add thesis_feedback to trade_plans (v2.10, 2026-07-03)

**Story:** ST-07 (EPIC-03, v6.5) — BLG-FE-46

Adds one nullable column to `trade_plans` to persist the Claude thesis generation feedback control (`docs/design/2026-07-02__release-v6.5/thesis-feedback-mechanism/ux_spec.md`). It fed the Thesis Adoption Rate metric, retired 2026-12-29; no metric reads it now.

### Up Migration (v2.9 → v2.10)

```sql
BEGIN;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_feedback VARCHAR(20)
    CHECK (thesis_feedback IN ('useful', 'not_useful'));
COMMIT;
```

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'trade_plans' AND column_name = 'thesis_feedback';
-- Expected: 1 row, data_type=character varying, is_nullable=YES
```

### Down Migration (v2.10 → v2.9)

```sql
BEGIN;
ALTER TABLE trade_plans DROP COLUMN IF EXISTS thesis_feedback;
COMMIT;
```

**Persistence approach note:** the UX spec recommended a `thesis_feedback` field on `claude_audit_log` (attributed to the specific generation call). That table has no `plan_id` column (see `docs/specs/metrics_definitions.md#Thesis Adoption Rate` Query Approach note for the same finding at ST-08), so attributing feedback to a specific `claude_audit_log` row was not viable without a schema change to that table too. Storing on `trade_plans` directly avoids a second migration, requires no new endpoint (feedback rides the existing `POST /trade-plans` / `PUT /trade-plans/{id}` payload), and is sufficient for AC-02 ("feedback data persisted") — the spec's own wording frames the `claude_audit_log` approach as "a recommendation, not a hard constraint."

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-03 (agent-mediated, v6.5 sprint execution)

---

## DS-10 — Backfill: plan_vs_reality (trade_history) and planned_stop_price (trade_plans) (v2.11, 2026-07-03)

**Story:** ST-05 (EPIC-02, v3.5) — PO-01 Plan vs Reality

**Documentation backfill — no new migration applied.** These two columns were migrated into production on 2026-05-15 (v3.5) via `ensure_plan_vs_reality_columns()` at startup, but were only ever documented in `docs/data_model.md` — a non-canonical Class 2 (Supporting) file that had drifted into an independent fork rather than pointing at this document as its canonical source. That file is now marked Deprecated; this entry backfills the gap so the schema is documented in one place.

### Schema (already live since v3.5)

```sql
ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS plan_vs_reality JSONB;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS planned_stop_price NUMERIC(20, 6);
```

### Field Reference

| Table | Field | Type | Description |
|-------|-------|------|-------------|
| `trade_history` | `plan_vs_reality` | JSONB | Plan vs Reality comparison record (PO-01). Populated by `plan_vs_reality_service` on trade close. NULL if no trade plan was linked. |
| `trade_plans` | `planned_stop_price` | NUMERIC(20,6) | Planned stop price at plan creation. Optional; NULL for plans created before v3.5. Per `docs/product/arc4_data_requirements.md` §3.1 Decision 1. |

#### `plan_vs_reality` JSONB structure

| Key | Type | Description |
|-----|------|-------------|
| plan_linked | boolean | Whether a trade plan was linked |
| trade_plan_id | uuid | ID of the linked trade plan |
| r_achieved | float \| null | Actual R-multiple achieved: (exit - entry) / (entry - initial_stop) |
| r_target | float \| null | Planned R target from trade plan |
| r_delta | float \| null | r_achieved - r_target |
| entry_delta_pct | float \| null | Entry timing accuracy: (actual - planned) / planned * 100. `planned` is `trade_history.planned_entry_price`, copied at exit from the linked plan's `trade_plans.planned_entry_price`, divided by the ratio of any confirmed split that took effect after the plan was created, to match `entry_price` (native currency; v9.22, ST-54, BLG-BE-212). Null when no plan is linked or the plan has none. Trades closed before v9.22 keep the ticker's signal price at exit, which is not the plan's. |
| stop_discipline | string | "on_plan" / "minor_deviation" / "deviation" / "not_captured" |
| exit_reason_actual | string \| null | Actual exit reason |
| exit_reason_planned | string \| null | Planned early exit conditions (free text) |
| lifecycle_state_at_exit | string \| null | Position lifecycle state at time of exit |
| plan_adherence_flag | string | "on_plan" / "entry_deviation" / "stop_deviation" / "early_exit" |
| deviation_note | string \| null | User-authored deviation note (populated via ST-06 frontend view) |

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-03 (backfill, agent-mediated)

---

### Migration from v2.11 to v2.12

ST-15 (BLG-FEAT-68, EPIC-03, v7.0) — position review cadence nudge.

```sql
BEGIN;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_reviewed_at TIMESTAMP WITH TIME ZONE;
COMMIT;
```

| Field | Type | Description |
|-------|------|--------------|
| `last_reviewed_at` | timestamptz \| null | Nullable; null means the position has never been marked reviewed. Set to `NOW()` by `PATCH /positions/{id}/mark-reviewed`. Drives the "Last Reviewed" column/card-footer nudge (`positions.md` §Last Reviewed Column) — flagged amber when `days_since_review >= 14`, suppressed while the position is already surfaced by the Grace Period Alert Zone or the portfolio-level Drawdown Review Prompt. |

Reversible: `ALTER TABLE positions DROP COLUMN IF EXISTS last_reviewed_at;`

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-13 (agent-mediated, single nullable column addition, no backfill required)

---

## Saved Filters Table

Named, server-side Trade History filter presets (ST-04, BLG-FE-118, EPIC-04, v7.5). A user may create an arbitrary number of presets — a many-rows-per-portfolio table, structurally distinct from the singleton `settings` row (per readiness pass AC-01, same rationale already applied to `alert_rules`/`price_alerts` and `saved_filters`'s own readiness pass). Distinct from the page's ephemeral, device-local active-filter state (BLG-FE-40 localStorage-envelope pattern) — these rows persist across devices/sessions until explicitly deleted.

```sql
CREATE TABLE saved_filters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    name VARCHAR(100) NOT NULL,
    filter_state JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_saved_filters_portfolio_name UNIQUE (portfolio_id, name)
);

CREATE INDEX idx_saved_filters_portfolio ON saved_filters(portfolio_id);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | FK to portfolios |
| name | VARCHAR(100) | NO | Preset name, unique per portfolio |
| filter_state | JSONB | NO | Serialised filter selection (market, result, date range, tags) — shape owned by the frontend, opaque to the backend |
| created_at | TIMESTAMPTZ | NO | Preset creation timestamp |
| updated_at | TIMESTAMPTZ | NO | Last update timestamp |

### Constraints

- `UNIQUE (portfolio_id, name)` — one preset per name per portfolio; `POST /saved-filters` returns `400` on collision.

---

### Migration from v2.12 to v2.13

ST-02 (BLG-FE-116, EPIC-02, v7.5) — custom price alerts (`price_alerts` table + `notifications.alert_type` CHECK extension per readiness pass AC-01).

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS price_alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    ticker VARCHAR(10) NOT NULL,
    condition VARCHAR(10) NOT NULL CHECK (condition IN ('above', 'below')),
    threshold_price NUMERIC(10, 4) NOT NULL CHECK (threshold_price > 0),
    active BOOLEAN NOT NULL DEFAULT TRUE,
    triggered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_price_alerts_portfolio_active ON price_alerts(portfolio_id, active);

ALTER TABLE notifications DROP CONSTRAINT IF EXISTS notifications_alert_type_check;
ALTER TABLE notifications ADD CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach',
    'grace_period_warning',
    'market_regime_change',
    'daily_portfolio_summary',
    'custom_price_alert'
));

COMMIT;
```

Reversible:
```sql
BEGIN;
ALTER TABLE notifications DROP CONSTRAINT IF EXISTS notifications_alert_type_check;
ALTER TABLE notifications ADD CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach',
    'grace_period_warning',
    'market_regime_change',
    'daily_portfolio_summary'
));
DROP TABLE IF EXISTS price_alerts;
COMMIT;
```

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-17 (agent-mediated, schema pre-designed and PASS-reviewed in readiness pass `blg_fe_116_pre_implementation_readiness_pass.md` AC-01/§13, no deviation from pre-scoped shape)

---

### Migration from v2.13 to v2.14

ST-03 (BLG-FE-117, EPIC-03, v7.5) — bulk actions toolbar: adds a `tags` column to `watchlist` for the new Bulk Tag action (`bulk-actions-toolbar/ux_spec.md` §2.4). No single-item tag UI is introduced — bulk-tag only. **Note:** the `watchlist` table itself predates a canonical schema section in this document (created via `watchlist_service.py`'s idempotent bootstrap, migration v2.0→v2.1 per that service's module docstring); this entry documents only the incremental `tags` column addition, not a full backfill of the missing canonical section (tracked as spec debt, out of scope for ST-03). **Renumbered during cross-EPIC merge conflict resolution (CLAUDE.md §8):** originally authored as "v2.12→v2.13" on the EPIC-03 branch in parallel with EPIC-02's own v2.12→v2.13 migration; since EPIC-02 merged first, this entry is renumbered v2.13→v2.14 to keep migration numbering sequential — no schema content change.

```sql
BEGIN;
ALTER TABLE watchlist ADD COLUMN IF NOT EXISTS tags TEXT[] NOT NULL DEFAULT '{}';
COMMIT;
```

| Field | Type | Description |
|-------|------|--------------|
| `tags` | text[] | Not null, defaults to `{}`. Populated only via `POST /watchlist/bulk-tag` (union with existing tags, not replace) — no single-item create/edit UI sets this field. |

Reversible: `ALTER TABLE watchlist DROP COLUMN IF EXISTS tags;`

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-17 (agent-mediated, single nullable-equivalent array column with a safe default, no backfill required, no existing data affected)

---

### Migration from v2.14 to v2.15

ST-04 (BLG-FE-118, EPIC-04, v7.5) — saved filter presets (`saved_filters` table, per readiness pass AC-01). **Renumbered during cross-EPIC merge conflict resolution (CLAUDE.md §8):** originally authored as "v2.12→v2.13" on the EPIC-04 branch in parallel with EPIC-02's and EPIC-03's own migrations; since EPIC-02 and EPIC-03 merged first (claiming v2.13 and v2.14 respectively), this entry is renumbered v2.14→v2.15 to keep migration numbering sequential — no schema content change.

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS saved_filters (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    name VARCHAR(100) NOT NULL,
    filter_state JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_saved_filters_portfolio_name UNIQUE (portfolio_id, name)
);

CREATE INDEX IF NOT EXISTS idx_saved_filters_portfolio ON saved_filters(portfolio_id);

COMMIT;
```

Reversible: `DROP TABLE IF EXISTS saved_filters;`

**Sign-off:**
- Data Model Domain & Schema Owner: Accepted — 2026-07-20 (agent-mediated, schema pre-designed and reasoned in readiness pass `blg_fe_118_pre_implementation_readiness_pass.md` AC-01, no deviation from pre-scoped shape)

---

### Migration from v2.16 to v2.17

ST-06 (BLG-BE-73, EPIC-06, v7.9) — audit trail for manual position overrides. Financial Reporting & Records Owner scope decision (recorded in `execution_state.json` for this story): "manual position overrides" covers the three genuinely user-initiated, manual PATCH endpoints that sit outside the automated trade lifecycle — note edit, tag edit, mark-reviewed — not a new core-trade-field override feature (no such endpoint exists in this product). Distinct from `BLG-SEC-14`'s AI-journal-generation audit trail (a different write path). No "who" column — single-user product, same precedent as `claude_audit_log` (§ above), which also carries no per-user identity field.

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS position_audit_log (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id  UUID NOT NULL,
    source       TEXT NOT NULL,
    field        TEXT NOT NULL,
    before_value TEXT,
    after_value  TEXT,
    changed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_position_audit_log_position_id ON position_audit_log(position_id);

COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key |
| `position_id` | UUID | NO | The position edited. No FK constraint (audit rows must survive a position's own lifecycle; matches `trade_history.position_id`'s pattern of not cascading) |
| `source` | TEXT | NO | Which manual action triggered the entry: `note`, `tags`, or `mark-reviewed` |
| `field` | TEXT | NO | The specific field changed (`entry_note`, `tags`, `last_reviewed_at`) |
| `before_value` | TEXT | YES | Value before the edit, stringified |
| `after_value` | TEXT | YES | Value after the edit, stringified |
| `changed_at` | TIMESTAMPTZ | NO | When the edit was recorded |

Reversible: `DROP TABLE IF EXISTS position_audit_log;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-07-27 (agent-mediated; single new append-only table, no existing schema touched, no backfill applicable — table did not previously exist)
- Financial Reporting & Records Owner: Accepted — 2026-07-27 (agent-mediated; scope decision recorded above)

**Transaction isolation decision (ST-10, BLG-BE-100, EPIC-03, v8.9):** `position_audit_log` and `position_state_history` (DS-13 below) writes are never in the same DB transaction as the primary state update they record — each uses its own independent `get_db()` connection. Reviewed both call sites for the resulting risk ("does the audit row get written when the primary write fails, or omitted when it shouldn't be"):
- **`position_audit_log` — accept, no change.** All 3 call sites (`services/position_service.py::update_note`/`mark_position_reviewed`/`update_tags`) already call the primary write first and the audit write only after it returns successfully; if the primary write raises, execution never reaches the audit call. Safe by construction (call ordering), without needing literal transactional atomicity across the two connections. No fix required.
- **`position_state_history` — fixed, not accepted.** Unlike `position_audit_log`, `refresh_position_lifecycle()` (`services/position_lifecycle_service.py`) called the audit write (`create_position_state_history_entry`) *before* the primary write (`update_position_lifecycle_state`) — a primary-write failure immediately after a successful audit insert would leave a `position_state_history` row recording a transition that never actually landed on `positions.position_state`. Reordered to primary-then-audit, matching `position_audit_log`'s already-safe pattern. Regression coverage: `tests/test_position_state_history.py::test_primary_write_runs_before_audit_write`, `test_audit_write_not_reached_when_primary_write_raises`.
- Data Model & Domain Schema Owner: Accepted (position_audit_log ordering) / Confirmed fix (position_state_history reorder) — 2026-08-18 (agent-mediated; no schema change, ordering-only code fix, both audit tables' own fail-open non-blocking convention is unchanged)

---

### Migration from v2.17 to v2.18

ST-02 (BLG-FEAT-67, EPIC-02, v7.9) — historical sector/regime exposure trend. **Data-dependency correction (Metrics Definitions & Analytics Owner amendment, agent-mediated, 2026-07-27):** the backlog item and its UX spec both stated this feature was "purely a historical view of data already captured" requiring "no new data collection." Investigation found this false — neither `GET /portfolio/sector-weights` nor `GET /market/status` ever persisted their live-computed figures anywhere; `portfolio_history` (§5 above) has no per-sector or per-regime granularity. This table introduces new data collection, **going forward only** — no retroactive backfill was attempted (there is no reliable way to reconstruct past sector allocations or regime status from current live-computed data without fabricating history).

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS sector_regime_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL REFERENCES portfolios(id),
    snapshot_date DATE NOT NULL,
    sectors JSONB NOT NULL DEFAULT '[]',
    regime_us BOOLEAN,
    regime_uk BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (portfolio_id, snapshot_date)
);

CREATE INDEX IF NOT EXISTS idx_sector_regime_history_portfolio_date
    ON sector_regime_history (portfolio_id, snapshot_date DESC);

COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key |
| `portfolio_id` | UUID | NO | FK to `portfolios` |
| `snapshot_date` | DATE | NO | Date this row was captured. One row per portfolio per day (upsert, same idempotency pattern as `portfolio_history`) |
| `sectors` | JSONB | NO | Array of `{sector_name, position_count, exposure_pct}` — same shape as `GET /portfolio/sector-weights`'s live response, captured at snapshot time |
| `regime_us` | BOOLEAN | YES | SPY-based US regime status that day (`true` = risk-on), from `utils.pricing.check_market_regime()` |
| `regime_uk` | BOOLEAN | YES | FTSE-based UK regime status that day (`true` = risk-on), from the same function |
| `created_at` | TIMESTAMP | YES | Row creation/update timestamp |

Populated by `portfolio_service.create_daily_snapshot()` (the existing daily job, triggered by `POST /portfolio/snapshot` — same nightly cadence as `portfolio_history`), best-effort/fail-open — a capture failure here never blocks the main portfolio snapshot.

Reversible: `DROP TABLE IF EXISTS sector_regime_history;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-07-27 (agent-mediated; single new table, no existing schema touched, no backfill possible or attempted — see data-dependency correction above)
- Metrics Definitions & Analytics Owner: Accepted — 2026-07-27 (agent-mediated; confirmed going-forward-only capture is the correct approach over fabricating retroactive history — see full decision recorded in `execution_state.json` for this story)

---

## DS-11 — Add strategy_version_at_entry to trade_plans and positions (v2.20, 2026-07-30)

**Story:** ST-01 (EPIC-01, v8.0) — BLG-SPEC-78

Adds one nullable column to each of `trade_plans` and `positions`, stamped at row-creation time with the currently active strategy version label (`backend/strategy_version_registry.py::get_current_strategy_version()`, which returns the last entry of `STRATEGY_VERSION_REGISTRY`). **Coverage rule (Strategy Rules & System Intent Owner ruling, 2026-10-06, ST-05/`BLG-BE-137`, v9.10):** only versions that change behaviour or parameters are registered. Documentation-only versions are listed in `DOCUMENTATION_ONLY_VERSIONS` instead, in the same commit as their Change Log row. The stamped label is therefore the latest *behavioural* version: rows stamped `"1.4"` after v1.5–v1.14 are correct, because those versions changed no rule. `tests/test_strategy_version_registry.py` fails on any Change Log version that is neither registered nor classified. This is a direct, unambiguous version tag on newly created rows, distinct from the derived-window attribution approach `strategy_version_registry.resolve_version_window()` provides for historical `trade_history` rows that predate this field (SI-04, v7.7 ST-01) — that derivation remains the only attribution mechanism for pre-v8.0 rows.

### Up Migration (v2.19 → v2.20)

```sql
BEGIN;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS strategy_version_at_entry VARCHAR(10);
ALTER TABLE positions ADD COLUMN IF NOT EXISTS strategy_version_at_entry VARCHAR(10);
COMMIT;
```

### Verification

```sql
SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name IN ('trade_plans', 'positions') AND column_name = 'strategy_version_at_entry';
-- Expected: 2 rows, data_type=character varying, is_nullable=YES
```

### Down Migration (v2.20 → v2.19)

```sql
BEGIN;
ALTER TABLE trade_plans DROP COLUMN IF EXISTS strategy_version_at_entry;
ALTER TABLE positions DROP COLUMN IF EXISTS strategy_version_at_entry;
COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `strategy_version_at_entry` | VARCHAR(10) | YES | Strategy version label (e.g. `"1.4"`) active at the moment this `trade_plans` / `positions` row was created. Populated forward-only — existing rows created before this migration remain `NULL`, and no backfill was attempted (their attribution, where needed, still goes through `resolve_version_window()`'s derived-window approach against `entry_date`). |

**Population points:** `backend/routers/trade_plans.py::create_plan()` (trade_plans) and `backend/services/position_service.py::add_position()` (positions), both via `get_current_strategy_version()` immediately before the row is written — mirrors the existing `portfolio_value_at_entry` / `effective_settings_snapshot` "capture-at-creation" pattern already used on `trade_plans` (DS-07/SI-02).

Reversible: see Down Migration above.

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-07-30 (agent-mediated; two nullable columns, no existing schema touched, no backfill attempted — forward-only by design per AC)
- Financial Reporting & Records Owner: Accepted — 2026-07-30 (agent-mediated; no impact to existing P&L/reporting computations, additive field only)

---

## Backtest Trades Table

Imported backtest results from `production_strategy.py` CSV outputs, used to compare historical backtest performance against live trade history on the Strategy Benchmark page (ST-11, EPIC-03, v6.3, BLG-FEAT-53). Two sibling tables, `backtest_yearly_performance` and `backtest_open_positions`, are created by the same idempotent function and documented alongside it below.

```sql
CREATE TABLE IF NOT EXISTS backtest_trades (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL,
    entry_date DATE NOT NULL,
    exit_date DATE NOT NULL,
    holding_days INTEGER,
    entry_price NUMERIC(12, 4),
    exit_price NUMERIC(12, 4),
    pnl_gbp NUMERIC(12, 2),
    pnl_pct NUMERIC(8, 4),
    market VARCHAR(10) NOT NULL DEFAULT 'US',
    exit_reason VARCHAR(50),
    was_profitable BOOLEAN,
    entry_year INTEGER NOT NULL,
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (ticker, entry_date, exit_date)
);

CREATE TABLE IF NOT EXISTS backtest_yearly_performance (
    id SERIAL PRIMARY KEY,
    entry_year INTEGER NOT NULL,
    num_trades INTEGER,
    avg_pnl_gbp NUMERIC(12, 2),
    total_pnl_gbp NUMERIC(12, 2),
    avg_hold_days NUMERIC(8, 2),
    win_rate_pct NUMERIC(5, 2),
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (entry_year)
);

CREATE TABLE IF NOT EXISTS backtest_open_positions (
    id SERIAL PRIMARY KEY,
    ticker VARCHAR(20) NOT NULL,
    entry_date DATE NOT NULL,
    entry_price NUMERIC(12, 4),
    current_price NUMERIC(12, 4),
    unrealized_pnl_gbp NUMERIC(12, 2),
    unrealized_pnl_pct NUMERIC(8, 4),
    market VARCHAR(10) NOT NULL DEFAULT 'US',
    imported_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (ticker, entry_date)
);
```

### Fields — `backtest_trades`

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | SERIAL | NO | Primary key |
| ticker | VARCHAR(20) | NO | Ticker symbol |
| entry_date | DATE | NO | Backtest entry date |
| exit_date | DATE | NO | Backtest exit date |
| holding_days | INTEGER | YES | Days held |
| entry_price | NUMERIC(12,4) | YES | Entry price (backtest currency) |
| exit_price | NUMERIC(12,4) | YES | Exit price |
| pnl_gbp | NUMERIC(12,2) | YES | Realised P&L in GBP |
| pnl_pct | NUMERIC(8,4) | YES | Realised P&L percentage |
| market | VARCHAR(10) | NO | `US` or `UK`, default `US` |
| exit_reason | VARCHAR(50) | YES | Backtest exit trigger label |
| was_profitable | BOOLEAN | YES | Convenience flag, `pnl_gbp > 0` |
| entry_year | INTEGER | NO | Entry year, used for yearly rollups |
| imported_at | TIMESTAMPTZ | NO | Import timestamp, default `NOW()` |

**Constraints:** `UNIQUE (ticker, entry_date, exit_date)` on `backtest_trades`; `UNIQUE (entry_year)` on `backtest_yearly_performance`; `UNIQUE (ticker, entry_date)` on `backtest_open_positions`.

**Purpose:** provides the historical baseline that the Strategy Benchmark page (`strategy_benchmark_endpoints.md`) compares against live trade history — answers "is the live system tracking the backtested strategy's expected performance."

**Populating function:** `backend/database.py::ensure_backtest_tables()` (idempotent DDL) + `upsert_backtest_data()` (writes), invoked from `POST /strategy/benchmark/import` (`backend/routers/strategy_benchmark.py::import_backtest()`). Reads via `get_backtest_trades()`, `get_backtest_open_positions()`, `get_backtest_summary()`.

---

## Idempotency Keys Table

Generic, additive, opt-in cache for state-mutating `POST` endpoints that supply a client-generated idempotency key, preventing duplicate side effects on retry (RISK-02 mitigation).

```sql
CREATE TABLE IF NOT EXISTS idempotency_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id UUID NOT NULL,
    endpoint VARCHAR(100) NOT NULL,
    idempotency_key VARCHAR(200) NOT NULL,
    response_body JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (portfolio_id, endpoint, idempotency_key)
);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| portfolio_id | UUID | NO | Portfolio the cached request belongs to |
| endpoint | VARCHAR(100) | NO | The endpoint path the idempotency key was issued for |
| idempotency_key | VARCHAR(200) | NO | Caller-supplied key (opaque string) |
| response_body | JSONB | NO | The cached response returned on replay |
| created_at | TIMESTAMPTZ | NO | Cache write timestamp, default `NOW()` |

**Constraints:** `UNIQUE (portfolio_id, endpoint, idempotency_key)` — a repeat request with the same key against the same endpoint/portfolio replays the cached `response_body` instead of re-executing.

**Purpose:** only touched when a caller supplies an `idempotency_key` — endpoints that never receive one never call this table's functions, so behaviour is unchanged when the key is absent.

**Populating function:** `backend/database.py::ensure_idempotency_keys_table()` (idempotent DDL) + `get_idempotency_record()` / the write path in `backend/utils/idempotency.py::replay_or_create()`, which callers invoke directly.

---

## Gemini Audit Log Table

AI compliance audit trail (ST-07) recording model/prompt provenance for every AI-generated trade plan thesis — retained under `claude_api_log_hygiene_policy.md`. **Naming note:** the table and function names predate the switch from Gemini to the Anthropic Claude API (see `docs/specs/api_contracts/gemini_thesis_generation.md`'s own disclosed naming note) — the table stores audit records for the current AI provider regardless of the legacy `gemini_` prefix.

```sql
CREATE TABLE IF NOT EXISTS gemini_audit_log (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plan_id UUID,
    model_version TEXT NOT NULL,
    prompt_version TEXT NOT NULL,
    input_hash TEXT NOT NULL,
    output_hash TEXT NOT NULL,
    generated_at TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT NOW(),
    prompt_tokens INTEGER,
    completion_tokens INTEGER,
    total_tokens INTEGER,
    estimated_cost_usd NUMERIC(12, 8)
);

CREATE INDEX IF NOT EXISTS idx_gal_generated_at ON gemini_audit_log (generated_at DESC);
CREATE INDEX IF NOT EXISTS idx_gal_plan_id ON gemini_audit_log (plan_id);
```

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | UUID | NO | Primary key |
| plan_id | UUID | YES | FK-like reference to the `trade_plans` row this generation was for (not a DB-enforced FK) |
| model_version | TEXT | NO | AI model + version string (ST-12, EPIC-03, v8.4 extends this pattern to thesis/summary text generally) |
| prompt_version | TEXT | NO | Prompt template version used |
| input_hash | TEXT | NO | Hash of the prompt input, for reproducibility/audit |
| output_hash | TEXT | NO | Hash of the generated output |
| generated_at | TIMESTAMPTZ | NO | Generation timestamp, default `NOW()` |
| prompt_tokens | INTEGER | YES | Input token count |
| completion_tokens | INTEGER | YES | Output token count |
| total_tokens | INTEGER | YES | `prompt_tokens + completion_tokens` |
| estimated_cost_usd | NUMERIC(12,8) | YES | Estimated cost of this generation call |

**Indexes:** `idx_gal_generated_at` (DESC, for recency queries), `idx_gal_plan_id` (for per-plan lookups).

**Purpose:** AI Compliance & Governance Officer audit trail — every AI-generated thesis/summary logs its model version, prompt version, and content hashes here, independent of where the generated text itself is stored.

**Populating function:** `backend/database.py::ensure_gemini_audit_log_table()` (idempotent DDL) + `create_gemini_audit_entry()`, called from the thesis-generation pipeline (`docs/specs/api_contracts/ai_thesis_generation.md`; `gemini_thesis_generation.md` was merged into it and deleted in v9.14, ST-22, BLG-BE-163, which also retired `generate-thesis`, so only `POST /trade-plans/generate-plan` writes new rows).

---

## AI Journal Entries Table

**Externally-provisioned — not created, migrated, or schema-owned by this codebase.** No `CREATE TABLE ai_journal_entries` statement exists anywhere in `backend/`. Every read is preceded by an `information_schema.tables` existence check before querying (`backend/database.py::get_ai_journal_review_status()`), so behaviour degrades gracefully (`ai_journal_entry_count: null`) when the table is absent — consistent with `docs/ops/db_index_audit_arc4_2026-08-06.md` Finding 4, which scoped this table out of its index audit for the same reason.

**Known columns (inferred from the one query this codebase issues against it):**

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| portfolio_id | UUID (assumed) | — | Filter column used in the only query this codebase runs: `SELECT COUNT(*) FROM ai_journal_entries WHERE portfolio_id = %s` |

No other columns are known to this codebase — the full schema is owned by whatever external system provisions this table. If/when this codebase begins writing to `ai_journal_entries` directly (e.g. as part of Arc 4 journal intelligence features, see `ST-24`/`docs/operations/arc4_ai_cost_model.md`), this section must be replaced with a full `CREATE TABLE` schema and populating-function reference at that time.

**Purpose (as consumed here):** `get_ai_journal_review_status()` reports `ai_journal_entry_count` as an optional enrichment field alongside trade/position counts — read-only, best-effort, never blocks on the table's absence.

**Populating function:** none — this codebase never writes to `ai_journal_entries`.

---

**Sign-off (ST-08, EPIC-02, v8.4, BLG-SPEC-109):**
- Data Model & Domain Schema Owner: Accepted — 2026-08-07 (agent-mediated; documentation backfill only, no schema change; all 4 sections cross-checked against `backend/database.py`'s actual `CREATE TABLE`/`ensure_*` statements; `ai_journal_entries` correctly scoped as externally-provisioned per the standing `db_index_audit_arc4_2026-08-06.md` finding)

---

### Migration from v2.21 to v2.22

ST-10 (BLG-BE-82, EPIC-03, v8.4) — index correction, not a column change. `ensure_trade_plans_table()`'s idempotent create-path never actually created the plain `idx_trade_plans_ticker ON trade_plans(ticker)` this document's DS-04 schema block previously (incorrectly) documented — and even if it had, a plain index is not used by `get_trade_plans()`'s actual `WHERE UPPER(ticker)=%s` predicate. Found by `docs/ops/db_index_audit_arc4_2026-08-06.md` Finding 1. Replaced with a functional index matching the real predicate, following the same pattern already used by the sibling table `red_flag_events` (`idx_rfe_ticker ON red_flag_events (UPPER(ticker))`).

```sql
BEGIN;
DROP INDEX IF EXISTS idx_trade_plans_ticker;
CREATE INDEX IF NOT EXISTS idx_trade_plans_ticker_upper ON trade_plans (UPPER(ticker));
COMMIT;
```

**Verification query (run after migration):**

```sql
EXPLAIN SELECT * FROM trade_plans WHERE portfolio_id = '<uuid>' AND UPPER(ticker) = 'NVDA';
-- Expected: Bitmap Index Scan (or Index Scan) on idx_trade_plans_ticker_upper appears in the plan
```

Reversible:
```sql
BEGIN;
DROP INDEX IF EXISTS idx_trade_plans_ticker_upper;
CREATE INDEX IF NOT EXISTS idx_trade_plans_ticker ON trade_plans(ticker);
COMMIT;
```

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-07 (agent-mediated; index-only change, no column added/removed, corrects a doc/live-code mismatch found by the Arc 4 index audit)
- Backend Engineering Patterns Owner: Accepted — 2026-08-07 (agent-mediated; matches the existing `red_flag_events` functional-index precedent)

---

### Migration from v2.22 to v2.23

ST-12 (BLG-BE-70, EPIC-03, v8.4) — AI compliance/audit provenance. `gemini_service.py`'s `generate_full_plan()`/`generate_setup_thesis()` already return `model_version`/`prompt_version` to the caller and log them to `gemini_audit_log` keyed by `plan_id`, but the *stored* `trade_plans` row itself carried no provenance field — retroactive audit required a fragile join via `plan_id` (often null at generate-plan time, before a plan exists). Adds two nullable columns, populated only when the frontend saves narrative fields (`setup_thesis`, `entry_rationale`, etc.) as-received from a generate-plan/generate-thesis response, without user edits.

```sql
BEGIN;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_model_version VARCHAR(50);
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS thesis_prompt_version VARCHAR(20);
COMMIT;
```

### Down Migration (v2.23 → v2.22)

```sql
BEGIN;
ALTER TABLE trade_plans DROP COLUMN IF EXISTS thesis_model_version;
ALTER TABLE trade_plans DROP COLUMN IF EXISTS thesis_prompt_version;
COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|--------------|
| `thesis_model_version` | VARCHAR(50) | YES | AI model identifier (e.g. `"claude-haiku-4-5"`) that produced this plan's narrative fields, if saved as-received from a `generate-plan` response. Null when written/edited manually. Forward-only — no backfill. |
| `thesis_prompt_version` | VARCHAR(20) | YES | Companion prompt-template version (e.g. `"v3.0"`), saved the same way. |

**Population points:** `backend/routers/trade_plans.py`'s `TradePlanCreate`/`TradePlanUpdate` request models (frontend-passed, persisted without validation — same pattern as `signal_id`/`risk_percent_used`, SI-02 DS-07). Backend does not itself infer AI-origin; the frontend is expected to populate these two fields from the `generate-plan` response's own `model_version`/`prompt_version` fields when saving unedited AI output. **Known residual gap:** this cycle (v8.4) delivers the backend storage capability only — actual end-to-end population depends on a frontend change (out of this backend-only story's scope) to pass these values through on save; filed as a follow-up backlog item (see `qa_evidence_EPIC-03.md`).

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-07 (agent-mediated; two nullable columns, no existing schema touched, no backfill attempted — forward-only by design)
- AI Compliance & Governance Officer: Accepted — 2026-08-07 (agent-mediated; closes the BLG-BE-70 retroactive-audit gap for newly-created records once frontend wiring lands; backend capability alone does not yet populate the field end-to-end — tracked as a residual gap, not silently treated as complete)

---

### Migration from v2.23 to v2.24

ST-13 (BLG-BE-77, EPIC-03, v8.4) — audit trail for trade plan edits post-entry, extending the `position_audit_log` pattern (`BLG-BE-73`, §Migration v2.16→v2.17 above) to `trade_plans`. "Post-entry" means the plan is linked to a position (`position_id` set, either before or after the edit) at the time of the edit — pre-entry edits to a still-draft plan are ordinary iterative authoring, not logged. Same schema shape, same no-"who"-column rationale (single-user product), same fail-open non-blocking write convention as `position_audit_log`.

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS trade_plan_audit_log (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trade_plan_id UUID NOT NULL,
    source        TEXT NOT NULL,
    field         TEXT NOT NULL,
    before_value  TEXT,
    after_value   TEXT,
    changed_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_trade_plan_audit_log_trade_plan_id ON trade_plan_audit_log(trade_plan_id);

COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key |
| `trade_plan_id` | UUID | NO | The trade plan edited. No FK constraint (audit rows must survive the plan's own lifecycle; matches `position_audit_log.position_id`'s pattern of not cascading) |
| `source` | TEXT | NO | Always `post-entry-edit` in this version — a single source, unlike `position_audit_log`'s 3 (`note`/`tags`/`mark-reviewed`), because `update_trade_plan()` is one generic PUT endpoint covering all editable fields, not 3 separate single-purpose endpoints |
| `field` | TEXT | NO | The specific field changed (any of `update_trade_plan()`'s allowed fields — `setup_thesis`, `status`, `r_target`, etc.) |
| `before_value` | TEXT | YES | Value before the edit, stringified |
| `after_value` | TEXT | YES | Value after the edit, stringified |
| `changed_at` | TIMESTAMPTZ | NO | When the edit was recorded |

Reversible: `DROP TABLE IF EXISTS trade_plan_audit_log;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-07 (agent-mediated; single new append-only table, no existing schema touched, no backfill applicable — table did not previously exist; mirrors the already-accepted `position_audit_log` shape)

---

## DS-12 — trade_plans active-status-requires-position CHECK constraint (v2.25, 2026-08-11)

**Story:** ST-03 (EPIC-02, v8.6) — BLG-BE-91

DB-level safeguard against new orphaned `trade_plans` rows going forward. `position_id` remains nullable by design (a plan may legitimately exist pre-entry, or be abandoned, with no position ever attached) — a hard `NOT NULL` constraint is not viable. The precise integrity risk closed here: `status = 'active'` is meant to mean "this plan backs a live position" — `position_service.py::add_position()`'s auto-link step is the only code path that ever sets `status = 'active'` as part of the intended flow, and it always sets `position_id` in the same write — but both `POST /trade-plans` (`create_plan()`) and `PUT /trade-plans/{id}` (`update_plan()`) previously accepted an arbitrary `status` string with no such guard, so a client could set `status = 'active'` directly with no `position_id` at either creation or edit time, producing exactly the orphaned-active-plan state this story exists to prevent. Closed at two layers in the same commit: router-level 400 guards in both `create_plan()` and `update_plan()` (primary defense — see `trade_plan_endpoints.md`'s `POST /trade-plans` and `PUT /trade-plans/{id}` Errors sections), and this CHECK constraint (defense-in-depth, in case a future code path bypasses the router — e.g. a direct DB write, or a new endpoint that omits the check).

Added `NOT VALID` deliberately — enforces the rule on rows inserted/updated going forward only (matching this story's own "going forward" framing), without retroactively validating the 11 legacy pre-`BLG-BE-46` (v6.8) `trade_plans` rows already known to carry `position_id IS NULL` (§"Trade Plan to Position Linkage" → §"Nullability and backfill posture" below). Avoids a migration failure risk from historical data not directly inspected as part of this change — **open risk, flagged not resolved:** if any of those 11 rows happen to also carry `status = 'active'` (plausible, since the `POST`/`PUT` gap this story closes existed for their entire pre-fix history), any future `UPDATE` touching that specific row will fail against this constraint until corrected; no live-DB query confirming or ruling this out was run as part of this change (sandboxed execution, no database access). A future `VALIDATE CONSTRAINT` pass can retroactively confirm the full table if ever needed; not required for this story's AC.

### Up Migration (v2.24 → v2.25)

```sql
BEGIN;
ALTER TABLE trade_plans DROP CONSTRAINT IF EXISTS trade_plans_active_requires_position_check;
ALTER TABLE trade_plans ADD CONSTRAINT trade_plans_active_requires_position_check
  CHECK (status != 'active' OR position_id IS NOT NULL) NOT VALID;
COMMIT;
```

### Verification

```sql
SELECT conname, convalidated
FROM pg_constraint
WHERE conrelid = 'trade_plans'::regclass AND conname = 'trade_plans_active_requires_position_check';
-- Expected: 1 row, convalidated=false (NOT VALID — enforced going forward, not backfilled)
```

### Down Migration (v2.25 → v2.24)

```sql
BEGIN;
ALTER TABLE trade_plans DROP CONSTRAINT IF EXISTS trade_plans_active_requires_position_check;
COMMIT;
```

Reversible: drops the constraint only; no column/table changes to reverse.

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-12 (agent-mediated; single new CHECK constraint, `NOT VALID` so no risk to existing rows, no existing column/table structure touched)
- Product Owner (design + risk acceptance): Accepted — 2026-08-12. Explicitly accepts the `NOT VALID`/going-forward-only design and the disclosed staging-verification gap (`BLG-BE-96`, elevated P1) as a reasonable trade-off, not a silently-ignored risk — full reasoning in `qa_evidence_EPIC-02.md`'s Product Owner Decision block. **This is not the same thing as the PR's merge-gate Product Owner acceptance** (`CLAUDE.md` §2, always-human, satisfied only by an actual human clicking accept on the PR) — that remains outstanding. (This entry briefly and incorrectly stated a bare "Accepted" for the merge-gate sense on 2026-08-11; corrected 2026-08-12 after an independent agent-mediated review of PR #1362 flagged the discrepancy, before being re-recorded here in its narrower, correct sense.)

### Verification note (ST-07, EPIC-02, v8.7, BLG-BE-96 — best-available-proxy execution)

No new migration. `BLG-BE-96` (ST-07) required staging/production verification of the linkage default and this constraint's live state; staging/live-Postgres access remains unavailable in this sandbox (unchanged since v8.6 — no `DATABASE_URL`, no `psql`, no outbound reachability to a live Postgres host). Product Owner (agent-mediated, 2026-08-12, `sprint_planning_notes.md`) authorised proceeding via best-available proxy rather than deferring again. Findings:

- **AC-01 (linkage-by-default) — confirmed via code path + test suite, not live staging.** `position_service.py::add_position()`'s auto-link step is the sole code path that ever sets `trade_plans.status = 'active'`, and it always sets `position_id` in the same `UPDATE` (see this section's own description above). Regression coverage: `tests/test_position_trade_plan_link.py` (447 lines, `TestAddPositionExplicitTradePlanLink` and ticker/market best-effort match cases). Proxy confidence: High — this is the same code path DS-12 itself was written to backstop, already reviewed at v8.6 ST-03.
- **AC-03 (constraint present on live table) — confirmed via startup-invocation code path, not a live `pg_constraint` query.** `ensure_trade_plans_active_requires_position_constraint()` (this section's Up Migration) is invoked unconditionally on every backend boot (`backend/main.py` startup sequence), with a startup log line on success and an error log on failure — i.e. the constraint is (re)applied idempotently on every deploy, and a failure to apply it would be visible in boot logs. Proxy confidence: High for "the migration runs on every deploy"; **not equivalent** to running the `### Verification` query above against the live table, which was not executed.
- **AC-02 (legacy orphaned-row audit) — not proxyable; residual gap, disclosed not silently met.** No mechanism in this sandbox can substitute for the live query (`SELECT ... WHERE status='active' AND position_id IS NULL`) against the 11 known pre-`BLG-BE-46` legacy rows. This AC is **not** verified this cycle. The v8.6-established escalation condition carries forward unchanged and remains the operative safeguard: **if a future live check of those 11 rows finds any with `status='active'`, that finding escalates to its own P0 immediately**, independent of this story's own timeline.

**Residual gap:** AC-02 remains open pending genuine staging/production database access. `BLG-BE-96` is not closed by this proxy execution — see `qa_evidence_EPIC-02.md` for the disposition and backlog carry-forward.

**Sign-off:**
- Signed off by: Sprint Execution Engine (agent-mediated, Head of Engineering role — §5.3) — 2026-08-13. Code-path and startup-invocation evidence for AC-01/AC-03 reviewed and found sufficient as best-available proxy; AC-02 correctly left unproxied rather than asserted met.
- Signed off by: Sprint Execution Engine (agent-mediated, Data Model & Domain Schema Owner role — §5.3) — 2026-08-13. Confirms no schema/migration change accompanies this note; DS-12's `NOT VALID` posture and its documented open risk (above) are unchanged by this verification pass.

---

## DS-13 — position_state_history table (v2.27, 2026-08-14)

**Story:** ST-08 (EPIC-02, v8.8) — BLG-BE-58

Append-only normalized log of position lifecycle state transitions, extending the `position_audit_log` pattern (§Migration v2.16→v2.17 above) to lifecycle state changes specifically. Complements — does not replace — the existing `state_history` JSONB column on `positions` (DS-05, v2.6): that column is untouched, `compute_position_state()` and the rest of the lifecycle state machine are unchanged (no behavioural change), and this table is written alongside the JSONB column on every genuine transition (`refresh_position_lifecycle()`, `services/position_lifecycle_service.py`). Rationale for a separate table rather than only the JSONB column: independently queryable/indexable history (e.g. `SELECT * FROM position_state_history WHERE position_id = ...`) without deserializing the JSONB blob, and a durable audit trail that survives even if the parent `positions` row's `state_history` column were ever reset. Same no-"who"-column rationale as `position_audit_log` (single-user product), same fail-open non-blocking write convention (a write failure never blocks the underlying lifecycle state update).

**Write-ordering fix (ST-10, BLG-BE-100, EPIC-03, v8.9):** `refresh_position_lifecycle()` now calls the primary write (`update_position_lifecycle_state()`) *before* this table's audit write (`create_position_state_history_entry()`), not after — see the "Transaction isolation decision" note under §Migration v2.16→v2.17 above for the full rationale (a primary-write failure right after a successful audit insert previously left a phantom transition record here).

```sql
BEGIN;

CREATE TABLE IF NOT EXISTS position_state_history (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id  UUID NOT NULL,
    from_state   VARCHAR(20),
    to_state     VARCHAR(20) NOT NULL,
    entered_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_position_state_history_position_id ON position_state_history(position_id);

COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key |
| `position_id` | UUID | NO | The position that transitioned. No FK constraint (audit rows must survive the position's own lifecycle; matches `position_audit_log.position_id`'s pattern of not cascading) |
| `from_state` | VARCHAR(20) | YES | The prior `position_state` value. NULL for a position's first-ever computed state (no prior state to record) |
| `to_state` | VARCHAR(20) | NO | The new `position_state` value (`EXIT ZONE` / `PROFITABLE` / `LOSING` / `GRACE` / `UNKNOWN`) |
| `entered_at` | TIMESTAMPTZ | NO | When the transition was recorded — same value written to `positions.state_entered_at` for this transition |

Reversible: `DROP TABLE IF EXISTS position_state_history;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-14 (agent-mediated; single new append-only table, no existing schema touched, `state_history` JSONB column and state machine logic unchanged, no backfill applicable — table did not previously exist; mirrors the already-accepted `position_audit_log`/`trade_plan_audit_log` shape)

---

## DS-14 — signals functional index for UPPER(ticker) (v2.28, 2026-08-14)

**Story:** ST-12 (EPIC-02, v8.8) — BLG-BE-94 (Head-of-Engineering-review correction, agent-mediated §5.3)

`database.get_signals_for_ticker()` (this story's own query-latency fix, `docs/ops/pre_trade_research_query_latency_review_2026-08-14.md`) queries `WHERE portfolio_id = %s AND UPPER(ticker) = UPPER(%s)`. The existing `idx_signals_ticker` (plain btree on the bare `ticker` column) cannot serve a predicate that wraps the column in `UPPER()` — a plain index is not usable by a functional predicate. Same class of gap already identified and fixed for `trade_plans`/`red_flag_events` (ST-10, BLG-BE-82, EPIC-03, v8.4 — `idx_trade_plans_ticker_upper` above). Missed on this story's first pass; caught by agent-mediated Head of Engineering review before merge, not after.

```sql
BEGIN;
CREATE INDEX IF NOT EXISTS idx_signals_ticker_upper ON signals (UPPER(ticker));
COMMIT;
```

### Verification

```sql
EXPLAIN SELECT * FROM signals WHERE portfolio_id = '...' AND UPPER(ticker) = UPPER('AAPL') ORDER BY signal_date DESC, rank ASC;
-- Expected: index scan referencing idx_signals_ticker_upper (or a bitmap plan combining it with idx_signals_portfolio), not a sequential/filter scan on UPPER(ticker)
```

### Down Migration (v2.28 → v2.27)

```sql
BEGIN;
DROP INDEX IF EXISTS idx_signals_ticker_upper;
COMMIT;
```

Reversible: drops the index only; no column/table changes to reverse. `get_signals_for_ticker()`'s query remains correct without it, just slower (row-filtered scan instead of index scan).

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-14 (agent-mediated; single new index, no existing schema touched, matches the accepted `idx_trade_plans_ticker_upper`/`idx_rfe_ticker` precedent exactly)

---

## DS-15 — trade_plans.triggered_by_price_alert_id (v2.29, 2026-08-14)

**Story:** ST-09 (EPIC-02, v8.8) — BLG-BE-84

Real alert-to-trade provenance, tracked since `BLG-FEAT-78`/ST-31 (v8.4) found no such linkage existed and shipped a different distinction instead (`trade_origin: "Signal"/"Manual"`, derived from `signal_id` — see `reports_endpoints.md`'s Known Deviations, `ESC-EXEC-20260807-01`, which explicitly notes `trade_origin` is "**Not** a price-alert indicator"). This story closes the original gap: `POST /trade-plans` now accepts an optional `triggered_by_price_alert_id`, set by the frontend when a plan is created via the alert-notification-to-trade-plan UI path (`NotificationRow.js` → `TradePlan.js`, see `docs/specs/api_contracts/trade_plan_endpoints.md` and `alerts_endpoints.md`'s `GET /notifications` `context.price_alert_id`). Null for plans created any other way (default UI flow, generate-plan, etc.) — no other code path sets it.

**Reporting treatment (decided per this story's own AC, before implementation):** a separate field, not a third `trade_origin` value. Reasoning:
1. `trade_origin` was deliberately scoped to `signal_id` only at v8.4, with an explicit note that it is *not* a price-alert indicator — overloading it now would silently change what an already-shipped, tax-relevant export field (`GET /reports/tax-year`) means, for existing consumers who read `trade_origin` today expecting exactly "Signal" or "Manual".
2. The two provenance signals are not mutually exclusive in principle (a plan could theoretically carry both a `signal_id` and a `triggered_by_price_alert_id` if the product ever allowed converting a fired alert into a signal-sourced plan) — a single enum can't represent that; two independent nullable columns can.
3. `signal_id` (system-generated momentum signal) and a price alert (a user-configured threshold the user chose to act on) are genuinely different provenance dimensions — one records what generated the *idea*, the other what triggered the *user's action* — not different values of the same taxonomy.

Extending `GET /reports/tax-year`'s CSV export to surface `triggered_by_price_alert_id` (or a derived label) is out of this story's scope — not requested by its AC, and would be its own follow-on story if wanted (`reports_endpoints.md`'s `trade_origin` field note would need its own update at that point).

```sql
BEGIN;
ALTER TABLE trade_plans ADD COLUMN IF NOT EXISTS triggered_by_price_alert_id UUID;
COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|--------------|
| `triggered_by_price_alert_id` | UUID | YES | The `price_alerts` row that triggered creation of this plan, via the alert-notification-to-trade-plan UI path. NULL for plans created any other way. No FK constraint — matches `signal_id`'s existing pattern of not cascading, so a plan's provenance record survives independently of the `price_alerts` row's own lifecycle (a `price_alerts` row is never deleted, only deactivated on trigger, but the same non-cascading convention is kept for consistency). |

Reversible: `ALTER TABLE trade_plans DROP COLUMN IF EXISTS triggered_by_price_alert_id;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-14 (agent-mediated; single new nullable column, no existing schema touched, matches the accepted `signal_id` shape and non-cascading convention exactly, no backfill applicable — column did not previously exist)

---

## DS-16 — trade_debriefs (v2.31, 2026-08-20)

**Story:** ST-06 (EPIC-02, v8.9) — BLG-FEAT-90, Automated AI Post-Trade Debrief

New table, one row per `trade_history` row (unique on `trade_history_id`; on-demand regeneration overwrites the prior row rather than appending — a debrief is a current-best-effort artefact, not an append-only log). `summary_text` is deterministically computed from `trade_history`/`trade_plans` data server-side, never model-generated; `focus_area_text` is the one AI-generated, pattern-surfacing sentence, subject to the §13 review's Condition 9 output-side compliance checks (prescriptive-language scan, numeric cross-check) before persistence — see `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`. `focus_area_text` is nullable: null when AI generation is unavailable (`generation_status = "ai_unavailable"`) or when both compliance checks failed on both the original and the one permitted regeneration (`generation_status = "fallback_no_focus_area"`) — the row still persists with `summary_text` populated in either case, since that field is never model-generated and therefore never subject to the compliance-check fallback.

```sql
BEGIN;
CREATE TABLE IF NOT EXISTS trade_debriefs (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    trade_history_id        UUID NOT NULL UNIQUE REFERENCES trade_history(id) ON DELETE CASCADE,
    portfolio_id            UUID NOT NULL,
    summary_text            TEXT NOT NULL,
    focus_area_text         TEXT,
    focus_area_omitted_reason TEXT,
    model_version           TEXT NOT NULL,
    prompt_version          TEXT NOT NULL,
    generation_status       TEXT NOT NULL DEFAULT 'ok',
    generated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_trade_debriefs_portfolio ON trade_debriefs(portfolio_id);
COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|--------------|
| `trade_history_id` | UUID | NO | The closed trade this debrief covers. `ON DELETE CASCADE` — a debrief has no meaning independent of its trade. |
| `portfolio_id` | UUID | NO | Denormalised from `trade_history` for direct filtering; no FK (matches `trade_plans.portfolio_id`'s existing convention). |
| `summary_text` | TEXT | NO | Deterministic, non-AI factual plan-vs-reality summary. |
| `focus_area_text` | TEXT | YES | The one AI-generated pattern-surfacing sentence, or NULL — see `generation_status`. |
| `focus_area_omitted_reason` | TEXT | YES | Why `focus_area_text` is NULL (e.g. `"ai_unavailable"`, `"prescriptive_language_detected+numeric_cross_check_failed"`). NULL when `focus_area_text` is populated. |
| `model_version` / `prompt_version` | TEXT | NO | Recorded even when generation fell back, for audit traceability. |
| `generation_status` | TEXT | NO | `"ok"` / `"fallback_no_focus_area"` / `"ai_unavailable"`. |
| `generated_at` | TIMESTAMPTZ | NO | Last (re)generation time — overwritten on regenerate, not appended. |

Reversible: `DROP TABLE IF EXISTS trade_debriefs;`

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-08-20 (agent-mediated; new table, no existing schema touched, `ON DELETE CASCADE` matches the intent that a debrief cannot outlive its trade, upsert-on-regenerate shape confirmed intentional per the §13 review's own "regeneration overwrites" design)

---

## DS-17 — positions unique constraint on (portfolio_id, ticker, entry_date) for open positions (v2.33, 2026-09-14)

**Story:** ST-01 (EPIC-01, v9.4) — `BLG-BE-115`

DB-level safeguard against two open-position rows sharing the same ticker and entry date, which previously relied entirely on application-level checks (bypassable by a direct write or a race).

**Scoping decision (Head of Engineering, resolving the question raised in `delegation_log.md` DEL-20260914-01):** `BLG-BE-115`'s AC text names `(ticker, entry_date)` without `portfolio_id`, but `positions.portfolio_id` is a real FK and the schema does not itself enforce single-portfolio use. A bare `(ticker, entry_date)` partial unique index would incorrectly reject a second, independent portfolio's legitimate open position in the same ticker on the same date. Decision: scope the index to `(portfolio_id, ticker, entry_date)`. This still fully satisfies the AC's intent — a duplicate insert attempt within the scope the AC actually cares about (the same book of positions) is rejected at the DB layer with a clear error — while avoiding a cross-portfolio false-rejection bug the literal AC wording didn't anticipate. Verified in `tests/test_positions_open_ticker_entry_date_unique_migration.py::TestUniqueIndexEnforcement::test_allows_same_ticker_entry_date_across_different_portfolios`.

Partial index (`WHERE status = 'open'`) rather than a table-wide constraint — closed positions are historical records and are expected to legitimately share `(portfolio_id, ticker, entry_date)` with a later re-entry (e.g. a position closed and re-opened at the same ticker/date is not itself a data-integrity violation; only two simultaneously-*open* rows are).

**RISK-01 (no live DB access in this execution environment):** the migration's own pre-check `DO` block fails loudly with a full offending-rows report rather than relying on a separate manual pre-check against a live database — per the story's staging-only AC-03, a live pre-check against production-shaped data could not be run here (`DATABASE_URL` unavailable). Verified instead against a synthetic, positions-shaped SQLite fixture (`tests/test_positions_open_ticker_entry_date_unique_migration.py`) — a faithful proxy for the partial-unique-index mechanism, not a substitute for the real run. **AC-03 status: CONFIRMED APPLIED — see §Live Confirmation below.** The live pre-check and migration were run against actual production data by the Data Model & Domain Schema Owner directly (this execution environment never had production write access, per `RISK-01`'s own scope — the migration itself was applied outside this session, not by it).

**Live Confirmation (ST-22, EPIC-06, v9.6, BLG-SPEC-148, 2026-09-23):** the up-migration above was run against **production** Supabase directly by the Data Model & Domain Schema Owner (not this execution session — no production write access exists here, per `RISK-01`). It completed without raising the pre-check's `DS-17 migration aborted` exception (i.e. 0 open-position duplicate groups existed at apply time, consistent with the 0-groups reading at the 2026-09-18 staging re-check). The verification query was run immediately after and returned:

```json
[
  {
    "indexname": "idx_positions_open_ticker_entry_date_unique",
    "indexdef": "CREATE UNIQUE INDEX idx_positions_open_ticker_entry_date_unique ON public.positions USING btree (portfolio_id, ticker, entry_date) WHERE ((status)::text = 'open'::text)"
  }
]
```

This matches the migration's own definition exactly. **DS-17 is confirmed live in production as of 2026-09-23.**

**Live Confirmation — staging (ST-36, EPIC-06, v9.15, BLG-SPEC-197, 2026-11-05):** the Up Migration above (pre-check `DO` block included) was run against **staging** by the user (human, with live write access, acting for the Data Model & Domain Schema Owner) in the Supabase SQL editor. It completed without raising `DS-17 migration aborted`, so staging had 0 open-position duplicate groups. The Verification query then returned:

```json
[
  {
    "indexname": "idx_positions_open_ticker_entry_date_unique",
    "indexdef": "CREATE UNIQUE INDEX idx_positions_open_ticker_entry_date_unique ON public.positions USING btree (portfolio_id, ticker, entry_date) WHERE ((status)::text = 'open'::text)"
  }
]
```

This is identical to the production result above. **DS-17 is confirmed live on staging and production as of 2026-11-05.** A read-only `scripts/check_data_model_drift.py` run on staging the same day (execution session, with the user's permission) no longer lists the index as missing. `DEL-20261105-03` unblocked in-session.

**Staging rebuilds (ST-36 scope decision):** `reset-and-seed-staging.yml`'s migrate step is not changed. Its reset step (`scripts/reset_staging_db.sql`) uses `TRUNCATE ... CASCADE`, which keeps indexes, so the index survives every reset. No workflow drops and recreates `positions` on staging. If one is added later, it must apply DS-17 too.

### Up Migration (v2.32 → v2.33)

```sql
BEGIN;

-- Pre-check (RISK-01): fail loudly, with the offending rows listed, if any
-- existing open-position (portfolio_id, ticker, entry_date) group already
-- has >1 row — do not apply the constraint over live duplicate data.
DO $$
DECLARE
    dup_count INTEGER;
    dup_report TEXT;
BEGIN
    SELECT COUNT(*) INTO dup_count
    FROM (
        SELECT portfolio_id, ticker, entry_date
        FROM positions
        WHERE status = 'open'
        GROUP BY portfolio_id, ticker, entry_date
        HAVING COUNT(*) > 1
    ) dups;

    IF dup_count > 0 THEN
        SELECT string_agg(format('  - portfolio %s / %s / %s (%s rows)', portfolio_id, ticker, entry_date, cnt), E'\n')
        INTO dup_report
        FROM (
            SELECT portfolio_id, ticker, entry_date, COUNT(*) AS cnt
            FROM positions
            WHERE status = 'open'
            GROUP BY portfolio_id, ticker, entry_date
            HAVING COUNT(*) > 1
        ) t;

        RAISE EXCEPTION E'DS-17 migration aborted: % existing open-position duplicate (portfolio_id, ticker, entry_date) group(s) found -- resolve before applying this constraint:\n%', dup_count, dup_report;
    END IF;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS idx_positions_open_ticker_entry_date_unique
    ON positions (portfolio_id, ticker, entry_date)
    WHERE status = 'open';

COMMIT;
```

### Down Migration (v2.33 → v2.32)

```sql
BEGIN;
DROP INDEX IF EXISTS idx_positions_open_ticker_entry_date_unique;
COMMIT;
```

### Verification

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'positions'
  AND indexname = 'idx_positions_open_ticker_entry_date_unique';
```

A subsequent duplicate `INSERT` (same `portfolio_id`/`ticker`/`entry_date`, `status = 'open'`) must fail with a unique-violation error surfaced to the caller — the index shape itself (a standard partial unique btree index) guarantees this at the Postgres layer; not independently re-tested against a live duplicate insert in this confirmation pass (the pre-check already confirms 0 existing duplicates, and the SQLite fixture covers the enforcement mechanism).

**Sign-off:**
- Head of Engineering: Resolved the `portfolio_id` scoping question raised at delegation (DEL-20260914-01), finalised the migration, verified pre-check and index-enforcement logic against a synthetic SQLite fixture. 2026-09-14.
- Data Model & Domain Schema Owner: Accepted — 2026-09-14 (agent-mediated, §5.3, 2nd pass after 1 Blocked retry). First pass flagged a prematurely-written sign-off and a missing `BLG-SPEC-D` filing (charter §8 — live-schema confirmation not possible here per RISK-01); both corrected (`BLG-SPEC-D18` filed; this line rewritten post-review). Second pass confirmed both fixes and the underlying migration content: `(portfolio_id, ticker, entry_date)` scoping, partial-index shape, Up/Down consistency, and RISK-01 disclosure all sound. Live production pre-check remains explicitly pending, not claimed run.
- Data Model & Domain Schema Owner: **Confirmed applied** — 2026-09-23 (ST-22, EPIC-06, v9.6, `BLG-SPEC-148`). Migration run directly against production Supabase by the Data Model & Domain Schema Owner (outside this execution session — no production write access exists here); verification query output pasted back and matches the migration's own index definition exactly. See §Live Confirmation above. `ESC-EXEC-20260921-04` resolved.

---

## DS-18 — ai_output_boundary_samples table (v2.34, 2026-09-15)

**Story:** ST-23 (EPIC-05, v9.4) — BLG-AI-06, generation-time opt-in sampling hook for AI-output boundary-language audits

New table storing sampled real AI-generation output text, so `scripts/run_ai_output_boundary_sample_audit.py` can scan genuine (non-illustrative) output for §13.2 boundary-language drift. Unlike `gemini_audit_log` above (hashes only) or `claude_audit_log` above (no prompt/response representation at all, hash or text) — both per `docs/ops/claude_api_log_hygiene_policy.md`'s general text-avoidance principle — this table deliberately stores the actual text; that is a disclosed, narrow exception, not a broadening of what every other AI-call table retains — see `claude_api_log_hygiene_policy.md` §2.4 for the exception's own governance (opt-in, sampling-rate-bounded, 90-day retention). No FK to any other table — a sample outlives the request that produced it and has no meaningful cascade relationship.

```sql
BEGIN;
CREATE TABLE IF NOT EXISTS ai_output_boundary_samples (
    id             UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    feature        TEXT NOT NULL,
    output_text    TEXT NOT NULL,
    model_version  TEXT,
    sampled_at     TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_aobs_sampled_at ON ai_output_boundary_samples (sampled_at DESC);
COMMIT;
```

### Field Reference

| Field | Type | Nullable | Description |
|-------|------|----------|--------------|
| `feature` | TEXT | NO | Human-readable feature + endpoint tag, e.g. `"chat (POST /ai/chat)"` — matches the `source` labelling convention already used in `docs/ops/ai_output_boundary_sample_audit_20260910.md`'s sample table. |
| `output_text` | TEXT | NO | The actual generated AI output text — see the exception note above. |
| `model_version` | TEXT | YES | AI model + version string, when known at sample time. |
| `sampled_at` | TIMESTAMPTZ | NO | Sample timestamp, default `NOW()`. |

Reversible: `DROP TABLE IF EXISTS ai_output_boundary_samples;`

**Gating (not a schema concern, noted here for completeness):** writes only ever happen via `backend/services/ai_output_sampling_service.py::maybe_sample_output()` — opt-in (`AI_OUTPUT_SAMPLING_ENABLED`, default off) and rate-bounded (`AI_OUTPUT_SAMPLING_RATE`, default `0.1`, clamped `[0, 1]`). `create_ai_output_boundary_sample()`/`ensure_ai_output_boundary_samples_table()` do not themselves enforce this gate — same division of responsibility as `create_gemini_audit_entry()` vs. its callers. Wired into all 6 real AI-generation call sites — see `docs/specs/api_contracts/ai_endpoints.md`'s "AI Output Boundary-Language Sampling Hook" section for the full call-site table.

**Retention:** `purge_ai_output_boundary_samples_older_than_90_days()` exists and is unit-tested, matching `purge_gemini_audit_log_older_than_90_days`'s window, but is not yet wired to a scheduled job — out of this story's scope; wiring it up later is mechanical.

**Sign-off:**
- Data Model & Domain Schema Owner: Accepted — 2026-09-15 (agent-mediated, §5.3, 3rd pass after 2 Blocked retries). Both prior passes correctly caught the same factual-accuracy defect class (this document and `claude_api_log_hygiene_policy.md` claiming `claude_audit_log` stores "hashes" when it actually stores no prompt/response representation at all — 4 locations fixed on the 1st retry, 1 further missed instance fixed on the 2nd). Schema, DDL/documentation parity, header/footer version bump, and all four call-site/consumer ACs (1/2/3/5) confirmed sound throughout; the underlying migration content was never in question, only this cross-reference's accuracy.

---

## DS-19 — reflection_reminder alert type: CHECK extensions and one-per-trade index (v2.37, 2026-09-21)

**Story:** ST-04 (EPIC-01, v9.6) — BLG-FEAT-98, in-app reminder to complete a TradeReflection 48 hours after a trade closes

Additive, idempotent, applied by `ensure_alerts_tables()` at application startup (no manual step). No data is rewritten.

```sql
BEGIN;
-- notifications.alert_type: add 'reflection_reminder' (keeps 'custom_price_alert', added at v2.13)
ALTER TABLE notifications DROP CONSTRAINT IF EXISTS notifications_alert_type_check;
ALTER TABLE notifications ADD CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
    'daily_portfolio_summary', 'custom_price_alert', 'reflection_reminder'));

-- notification_preferences.alert_type: add 'reflection_reminder'
-- (the migration finds the existing alert_type CHECK by definition, not by an assumed name)
ALTER TABLE notification_preferences DROP CONSTRAINT IF EXISTS notification_preferences_alert_type_check;
ALTER TABLE notification_preferences ADD CONSTRAINT notification_preferences_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
    'daily_portfolio_summary', 'reflection_reminder'));

-- at most one reminder per trade, ever (idempotent per trade_id, including after read / dismissal / completion)
CREATE UNIQUE INDEX IF NOT EXISTS uq_notifications_reflection_reminder_trade
    ON notifications ((context->>'trade_id'))
    WHERE alert_type = 'reflection_reminder';
COMMIT;
```

Reversible: `DROP INDEX IF EXISTS uq_notifications_reflection_reminder_trade;` then `DELETE FROM notifications WHERE alert_type = 'reflection_reminder'; DELETE FROM notification_preferences WHERE alert_type = 'reflection_reminder';` and restore the prior CHECK lists.

**Reads/writes outside these tables:** the evaluation step reads `trade_history` (`created_at`, `exit_date`) and `trade_reflections`; saving a reflection (`upsert_trade_reflection`) marks that trade's unread `reflection_reminder` notification read (`UPDATE notifications SET read = TRUE ...`), isolated by a SAVEPOINT so it cannot fail the reflection save.

**Verification status:** the DDL and SQL above are covered by mocked-cursor unit tests (`tests/test_reflection_reminder.py`) that assert structure and parameters, **and have been confirmed applied against live staging Postgres** (ST-32, EPIC-05, v9.9, BLG-SPEC-167, 2026-10-01 — readonly staging `DATABASE_URL` was available this session). Both `SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid IN ('notifications'::regclass, 'notification_preferences'::regclass) AND contype = 'c';` and `SELECT indexdef FROM pg_indexes WHERE indexname = 'uq_notifications_reflection_reminder_trade';` were run directly: both `notifications_alert_type_check` and `notification_preferences_alert_type_check` include `'reflection_reminder'` in their value list, and `uq_notifications_reflection_reminder_trade` exists exactly as specified above (unique btree index on `(context->>'trade_id')` WHERE `alert_type = 'reflection_reminder'`). `ensure_alerts_tables()`'s startup-applied, idempotent migration is confirmed live.

---

## DS-20 — monthly_pnl_snapshots table (v2.38, 2026-09-22)

**Story:** ST-08 (EPIC-02, v9.6) — BLG-FR-05, month-end immutable snapshot of Monthly P&L (and the Tax Year table via a derived notice), with a restatement diff

New table, one row per closed calendar month per portfolio (unique on `(portfolio_id, year, month)`). Additive, idempotent (`CREATE TABLE IF NOT EXISTS`), applied lazily by `ensure_monthly_pnl_snapshots_table()` — called both at application startup and defensively at the top of every function that reads/writes the table, matching the existing `trade_debriefs`/DS-16 convention.

```sql
CREATE TABLE IF NOT EXISTS monthly_pnl_snapshots (
    id                  UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id        UUID NOT NULL,
    year                INTEGER NOT NULL,
    month               INTEGER NOT NULL,
    realised_pnl_gbp    NUMERIC(12, 2) NOT NULL,
    trade_count         INTEGER NOT NULL,
    snapshotted_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (portfolio_id, year, month)
);
```

**Baselining rule ("closed month"):** a month is "closed" once it is strictly before the current calendar month (`(year, month) < (current_year, current_month)`, server clock). `GET /reports/monthly-pnl` baselines a closed month the first time it is read with no existing snapshot row — inserting the month's *current* computed `realised_pnl_gbp`/`trade_count` as its permanent baseline (`INSERT ... ON CONFLICT (portfolio_id, year, month) DO NOTHING`). Per the addendum: **months already closed at ship are baselined once, not retroactively flagged** — the first post-ship read of a pre-existing closed month becomes its baseline, not some reconstructed original value. The current, in-progress month is never snapshotted.

**Immutability:** once a `(portfolio_id, year, month)` row exists it is never updated or replaced — `ON CONFLICT DO NOTHING` is the only write path. This is what makes the restatement diff meaningful: the stored row is the figure as first observed, and a later live recomputation that disagrees with it is by definition a restatement, not a second baseline.

**Restatement diff:** on every read, the live-computed total for an already-snapshotted month is compared to its stored snapshot. If they differ, the month is `restated: true` and the response carries both the current and snapshot figures plus the diff (see `reports_endpoints.md` §GET /reports/monthly-pnl). The Tax Year report (`GET /reports/tax-year`) does not get its own snapshot table per the addendum ("not a second snapshot") — its `summary.restated_month_count`/`restated_months_notice` fields are derived by re-checking, against this same table, whichever of its constituent calendar months already have a snapshot.

**Known boundary approximation (disclosed, not fixed, this story):** UK tax years run 6 April–5 April, splitting the calendar month of April across two tax years by day, while this table snapshots by whole calendar month. `get_tax_year_report()`'s restated-month count therefore treats April as "in" both the outgoing and incoming tax year when computing overlap, which can double-count or misattribute a restatement discovered in April against the wrong tax year in the rare case where entry_fees/exit_fees/pnl on an April-dated row actually changes. No live write path can currently change a closed trade's `pnl`/`exit_date` at all (see below), so this cannot yet occur in practice; tracked as a documented limitation rather than a code fix inside this story (RISK-02).

**Currently-unreachable in production (disclosed, per the `ESC-EXEC-20260910-01` honest-disclosure precedent):** as of this story, no live endpoint can alter a `trade_history` row's `pnl`, `total_cost`, `net_proceeds`, or `exit_date` after it is written at exit time — `trade_history` is written once and never updated by `exit_position()` (see `data_model.md` §3 header comment), and the only existing "edit a closed trade" endpoint, `PATCH /trades/{trade_id}/costs`, writes `commission_gbp`/`spread_cost_gbp` only, which feed `net_r_multiple` at query time, not `pnl`. AC2 ("editing a closed trade in a snapshotted month surfaces a restatement diff") is therefore built and unit-tested against a simulated stored-vs-live mismatch, not demonstrated end-to-end through any current live UI action — there is no live action today that would trigger one. The mechanism is real and will correctly detect a genuine drift (e.g. from a future correction endpoint, a manual DB fix, or a bug fix in the aggregation query itself) the moment one becomes possible.

**Reversible:** `DROP TABLE IF EXISTS monthly_pnl_snapshots;` — no other table references it (no FK from any other table points at it).

**Verification status:** DDL and read/write functions covered by mocked-cursor unit tests (`tests/test_monthly_pnl_snapshot.py`); not executed against a live PostgreSQL (no database access in the execution sandbox).

---

## DS-21 — trade_plans_status_check extended to the 7-value workflow status list (v2.43, 2026-09-29)

**Story:** ST-24 (EPIC-05, v9.8) — BLG-SPEC-154, documentation-only correction: `trade_plans_status_check` has allowed the 7-value list below in production since `ensure_trade_plans_extended_status()` shipped (predates this doc's own DS-numbering reaching this migration); this entry backfills the missing DS-xx record so the `CREATE TABLE` block (§DS-04, Trade Plan Object) and this migration history agree with the live schema.

Additive, idempotent — `ensure_trade_plans_extended_status()` drops and re-adds the named CHECK constraint on every application startup (no manual step, no data rewritten).

```sql
ALTER TABLE trade_plans DROP CONSTRAINT IF EXISTS trade_plans_status_check;
ALTER TABLE trade_plans ADD CONSTRAINT trade_plans_status_check
    CHECK (status IN (
        'draft', 'research_pending', 'research_complete',
        'entry_conditions_set', 'active', 'closed', 'abandoned'));
```

Original constraint (at table creation, v3.1) allowed only `('draft', 'active', 'closed')`. The frontend workflow (`docs/specs/frontend/pages/trade_plan.md` §9 Status Badge Scheme, v3.3) has used all 7 statuses correctly since that migration shipped — only this document's `CREATE TABLE`/CHECK-constraint documentation and migration history were stale.

**Reversible:** re-run with the original 3-value list — `CHECK (status IN ('draft', 'active', 'closed'))` — though this would break any row already carrying one of the 4 extended statuses (a real, in-use path per the frontend workflow), so reversal is documented for completeness only, not recommended.

**Verification status:** confirmed live via a direct query against this session's available `DATABASE_URL` (readonly staging) during ST-29/BLG-SPEC-142's DS-04 diagram research — `pg_get_constraintdef` on `trade_plans_status_check` returned exactly this 7-value list.

---

## DS-22 — Add stop_calculated_at and atr_calculated_at to positions (v2.44, 2026-10-01)

**Story:** ST-01 (EPIC-01, v9.9) — `BLG-BE-135`

Persists the timestamp of the most recent trailing-stop/ATR recalculation, and the ATR multiplier actually used to produce the current `current_stop`, alongside the existing `current_stop`/`atr` columns. Written by both recompute paths (`analyze_positions()`'s on-load recompute and `run_nightly_trailing_stop_update()`'s nightly job — see `services/position_service.py` and `strategy_rules.md` §7.1). Exposed on `GET /positions` per `position_endpoints.md`.

**RISK (no live DB write access in this execution environment):** the `DATABASE_URL` available in this sandbox is `readonly_staging`, granted `SELECT` only (confirmed via `information_schema.role_table_grants`; `ALTER TABLE` attempted and rejected with `InsufficientPrivilege: must be owner of table positions`). Same structural constraint as DS-17's original application. Confirmed via read-only query that none of the 3 new column names already exist on the live table prior to application. **Status: CONFIRMED APPLIED — see §Live Confirmation below.**

**Live Confirmation (ST-01, EPIC-01, v9.9, BLG-BE-135, 2026-10-01):** the Up Migration above was run against **both staging and production** Supabase directly by the Data Model & Domain Schema Owner (not this execution session — no write access exists here, per the RISK note above). Verification query output was pasted back for both environments, and independently re-confirmed by this session against the staging `readonly_staging` connection:

```json
[
  {"column_name": "active_atr_multiplier", "data_type": "numeric", "is_nullable": "YES"},
  {"column_name": "atr_calculated_at", "data_type": "timestamp with time zone", "is_nullable": "YES"},
  {"column_name": "stop_calculated_at", "data_type": "timestamp with time zone", "is_nullable": "YES"}
]
```

This matches the migration's own definition exactly (2 nullable `TIMESTAMPTZ`, 1 nullable `DECIMAL(4,2)`/`numeric`). **DS-22 is confirmed live in both staging and production as of 2026-10-01.**

### Up Migration (v2.43 → v2.44)

```sql
ALTER TABLE positions
    ADD COLUMN IF NOT EXISTS stop_calculated_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS atr_calculated_at TIMESTAMPTZ,
    ADD COLUMN IF NOT EXISTS active_atr_multiplier DECIMAL(4, 2);
```

Additive, nullable, no default — existing rows get `NULL` for all 3 new columns until their next recompute (on-load or nightly), at which point the application populates them. No backfill required; `GET /positions` treats `null` as "not yet recomputed since this migration." `active_atr_multiplier` mirrors `calculate_trailing_stop()`'s own `atr_multiplier` return value (`utils/calculations.py`) — currently 2 or 5 depending on profitability, `DECIMAL(4,2)` leaves headroom beyond today's two values.

### Down Migration (v2.44 → v2.43)

```sql
ALTER TABLE positions
    DROP COLUMN IF EXISTS stop_calculated_at,
    DROP COLUMN IF EXISTS atr_calculated_at,
    DROP COLUMN IF EXISTS active_atr_multiplier;
```

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions'
  AND column_name IN ('stop_calculated_at', 'atr_calculated_at', 'active_atr_multiplier');
```

Expect 3 rows: `stop_calculated_at` and `atr_calculated_at` both `timestamp with time zone`, `active_atr_multiplier` `numeric`, all nullable.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content reviewed and approved for application — additive, nullable, reversible, no pre-check required (no existing-row constraint to violate). Sprint Execution Engine (agent-mediated, Data Model & Domain Schema Owner role — §5.3), 2026-10-01.
- Data Model & Domain Schema Owner: **Confirmed applied** — 2026-10-01. Migration run directly against both staging and production Supabase (outside this execution session — no write access exists here); verification query output pasted back for both and independently re-confirmed against staging. See §Live Confirmation above. `DEL-20261001-01` resolved.

---

## DS-23 — Re-apply NOT NULL on positions.fees_paid (v2.46, 2026-10-05)

**Story:** ST-30 (EPIC-05, v9.9) — `BLG-SPEC-165` (follow-on to `BLG-SPEC-151`). Delegation `DEL-20261001-03`.

**Rationale:** `fees_paid` was made `NOT NULL` in the "Migration from v1.5 to v1.6" record, but the constraint was found absent on live staging at v9.5. The disposition is to re-enforce the original intent rather than accept nullable as permanent: every write path supplies a numeric value, `exit_position()` raises on a NULL value (so a NULL row is un-exitable, not merely imprecise), and no domain meaning for "fee unknown" exists in this system. See §2 Positions Table's "`fees_paid` nullability — disposition" note for the full evidence.

**Backward compatibility:** no application change required — every application and automated-seed insert supplies `fees_paid`. There is no column default in either environment (the `DEFAULT 0` previously shown in this document never existed live), so an insert omitting the column now fails; the one such insert, the chart-QA seed `backend/test_data/seed_chart_test_data.sql` (run against staging by `.github/workflows/seed-preview.yml`, or by hand), was updated to pass `fees_paid` explicitly in the same change.

**RISK (no live DB write access in this execution environment):** as with DS-22, the sandbox `DATABASE_URL` is `readonly_staging` (`SELECT` only). The Up Migration must be run by the Data Model & Domain Schema Owner directly against **both staging and production**, pre-check first. **Status: APPLIED LIVE 2026-10-05** (staging, then production — see Live Confirmation below).

### Pre-check (must return 0 / 0 in each environment before applying)

```sql
SELECT COUNT(*) AS null_fees_rows,
       COUNT(*) FILTER (WHERE status = 'open') AS null_fees_open_rows
FROM positions
WHERE fees_paid IS NULL;
```

If either count is non-zero, **do not apply** in that environment and do **not** backfill with `0` (that would record an unknown fee as a known zero). Report the affected row IDs to the Data Model & Domain Schema Owner for a per-row decision. No reconstruction formula is prescribed: the pre-check found no NULL rows in either environment (2026-10-05). Should one ever appear, reconstruct it per row from the original entry records — a formula from `total_cost`, `entry_price` and `shares` is unreliable because partial exits reduce `total_cost` and `fees_paid` proportionally. `entry_price` is GBP for every market (settled v2.60, `BLG-SPEC-183`); any per-row reconstruction of a US position's native cost uses `fill_price` and `fx_rate`. Even if the pre-check were skipped, `SET NOT NULL` fails atomically and changes nothing when a NULL row exists.

### Up Migration (v2.45 → v2.46)

```sql
ALTER TABLE positions ALTER COLUMN fees_paid SET NOT NULL;
```

Validates every row under an `ACCESS EXCLUSIVE` lock; `positions` is small, so this is near-instant. No data is rewritten.

### Down Migration (v2.46 → v2.45)

```sql
ALTER TABLE positions ALTER COLUMN fees_paid DROP NOT NULL;
```

### Verification

```sql
SELECT column_name, is_nullable, column_default
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name = 'fees_paid';
```

Expect 1 row: `fees_paid`, `is_nullable = NO`, `column_default = NULL` (no default — see Backward compatibility).

**Live Confirmation (2026-10-05):**

| Environment | Pre-check (null_fees_rows / null_fees_open_rows) | Before | After |
|---|---|---|---|
| Staging | 0 / 0 | not captured before the change | `is_nullable = NO`, `column_default = NULL` |
| Production | 0 / 0 | `is_nullable = YES`, `column_default = NULL` | `is_nullable = NO`, `column_default = NULL` |

**Sign-off:**
- Data Model & Domain Schema Owner: disposition and migration content approved — re-apply `NOT NULL` (outcome (a) of `BLG-SPEC-165`); reversible; pre-check mandatory. Sprint Execution Engine (agent-mediated, Data Model & Domain Schema Owner role — §5.3), 2026-10-05.
- **Live Confirmation — applied 2026-10-05:** pre-check, Up Migration and Verification run by the user (human, with live write access, acting for the Data Model & Domain Schema Owner) on staging, then production; outputs pasted into the session and recorded above. No-default disposition (option A) chosen 2026-10-05 after both environments were found to have no default. `DEL-20261001-03` unblocked in-session.

---

## DS-24 — Drop 4 orphaned columns from positions (v2.47, 2026-10-05)

**Story:** ST-29 (EPIC-05, v9.9) — `BLG-SPEC-164` (follow-on to `BLG-SPEC-150`). Delegation `DEL-20261001-02`.

**Rationale:** `atr_value`, `stop_price`, `fees` and `pnl_percent` were never documented, were NULL on every row, and had no read or write path in the codebase (re-verified 2026-10-05: `atr_value` appears only for the `signals` table and as a function argument in `portfolio_setup.py`; the analytics `stop_price` key is a SQL alias of `positions.initial_stop`; `fees` and `pnl_percent` are unreferenced). Their near-identical names beside the live columns (`fees` / `fees_paid`, `stop_price` / `current_stop`) invited a future write to the wrong column. No application change or deploy was required.

### Pre-check (all values must be NULL before dropping)

```sql
SELECT COUNT(*) AS total_rows,
       COUNT(atr_value) AS atr_value_non_null, COUNT(stop_price) AS stop_price_non_null,
       COUNT(fees) AS fees_non_null, COUNT(pnl_percent) AS pnl_percent_non_null
FROM positions;
```

| Environment | total_rows | atr_value | stop_price | fees | pnl_percent |
|---|---|---|---|---|---|
| Staging | 2 | 0 | 0 | 0 | 0 |
| Production | 27 | 0 | 0 | 0 | 0 |

### Up Migration (v2.46 → v2.47)

```sql
ALTER TABLE positions
  DROP COLUMN IF EXISTS atr_value,
  DROP COLUMN IF EXISTS stop_price,
  DROP COLUMN IF EXISTS fees,
  DROP COLUMN IF EXISTS pnl_percent;
```

Run without `CASCADE`, so the drop would have failed had any view or function depended on a column.

### Down Migration (v2.47 → v2.46)

```sql
ALTER TABLE positions
  ADD COLUMN IF NOT EXISTS atr_value NUMERIC,
  ADD COLUMN IF NOT EXISTS stop_price NUMERIC,
  ADD COLUMN IF NOT EXISTS fees NUMERIC,
  ADD COLUMN IF NOT EXISTS pnl_percent NUMERIC;
```

No data is lost either way: the pre-check showed every value was NULL. The columns' original numeric precision was never documented, so the Down Migration restores them as plain nullable `NUMERIC`.

### Verification

```sql
SELECT column_name FROM information_schema.columns
WHERE table_name = 'positions'
  AND column_name IN ('atr_value','stop_price','fees','pnl_percent');
```

Result: **0 rows** on both staging and production.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content approved — Sprint Execution Engine (agent-mediated, Data Model & Domain Schema Owner role — §5.3), 2026-10-05.
- **Live Confirmation — applied 2026-10-05:** pre-check, Up Migration and Verification run by the user (human, with live write access, acting for the Data Model & Domain Schema Owner) against staging, then production; outputs pasted into the session and recorded above. `DEL-20261001-02` unblocked in-session.

---

## DS-25 — Add atr_source to positions (v2.50, 2026-10-06)

**Story:** ST-02 (EPIC-01, v9.10) — `BLG-BE-139`. Delegation `DEL-20261006-02`.

**Rationale:** `add_position()` substitutes `entry_price × 0.02` when no ATR can be fetched, and stored the result exactly like a real ATR. Neither the user nor the Positions stop cell (ST-06, `BLG-FE-193`) could tell a fetched, a typed and an invented ATR apart. `atr_source` records which one it is. Written by `add_position()` at entry and by both recompute paths when they freshly fetch ATR. When a recompute reuses the stored ATR, the existing value is left alone. Exposed on `GET /positions` per `position_endpoints.md`.

**RISK (no live DB write access in this execution environment):** as with DS-22 to DS-24, the sandbox `DATABASE_URL` is staging and read-only. The Up Migration must be run against **both staging and production** by the Data Model & Domain Schema Owner before EPIC-01 merges: `add_position()`'s INSERT names the column, so a deploy without it fails every new position. **Status: CONFIRMED APPLIED, 2026-10-06** (staging and production; see Live Confirmation below).

### Up Migration (v2.49 → v2.50)

```sql
ALTER TABLE positions
    ADD COLUMN IF NOT EXISTS atr_source VARCHAR(10)
    CHECK (atr_source IN ('fetched', 'user', 'fallback'));
```

Additive and nullable, with no default and no backfill. Existing rows get `NULL`. Their provenance is unknown, and inventing one would repeat the defect this column fixes. A row becomes `fetched` the next time either recompute path freshly fetches its ATR.

### Down Migration (v2.50 → v2.49)

```sql
ALTER TABLE positions DROP COLUMN IF EXISTS atr_source;
```

### Verification

```sql
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name = 'atr_source';
```

Expect 1 row: `atr_source`, `character varying`, `10`, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive, nullable and reversible; no pre-check needed. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-06:** the Up Migration was run on staging, then production. Both returned "Success. No rows returned", as expected for DDL. The Verification query was then run in each environment, and the output was pasted into the execution session. Both environments returned identical results; DS-26's column was applied and verified in the same session:

```json
[
  {"column_name": "atr_source", "data_type": "character varying", "character_maximum_length": 10, "is_nullable": "YES"},
  {"column_name": "stop_calculation_source", "data_type": "character varying", "character_maximum_length": 10, "is_nullable": "YES"}
]
```

`DEL-20261006-02` unblocked in-session.

---

## DS-26 — Add stop_calculation_source to positions (v2.51, 2026-10-06)

**Story:** ST-01 (EPIC-01, v9.10) — `BLG-BE-138`. Delegation `DEL-20261006-04`.

**Rationale:** ST-06 (`BLG-FE-193`) shows the user when and how a stop was last recalculated. `stop_calculated_at` records when; this column records which path did it, `on_load` or `nightly`. Both paths now use the same fixed §11 parameters (ST-01 ruling (a)), so the source records provenance only, not a different calculation.

**RISK (no live DB write access in this execution environment):** as with DS-25, the sandbox `DATABASE_URL` is read-only staging. Both recompute paths now write this column, so the Up Migration must be applied to **staging and production** before EPIC-01 deploys. Otherwise every stop recompute fails. **Status: CONFIRMED APPLIED, 2026-10-06** (staging and production; see Live Confirmation below).

### Up Migration (v2.50 → v2.51)

```sql
ALTER TABLE positions
    ADD COLUMN IF NOT EXISTS stop_calculation_source VARCHAR(10)
    CHECK (stop_calculation_source IN ('on_load', 'nightly'));
```

Additive and nullable, with no default and no backfill. A row is populated on its next post-grace recompute.

### Down Migration (v2.51 → v2.50)

```sql
ALTER TABLE positions DROP COLUMN IF EXISTS stop_calculation_source;
```

### Verification

```sql
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name = 'stop_calculation_source';
```

Expect 1 row: `stop_calculation_source`, `character varying`, `10`, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive, nullable and reversible; no pre-check needed. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-06:** applied alongside DS-25 on staging, then production. The combined Verification output was identical in both environments (see DS-25's Live Confirmation): `stop_calculation_source`, `character varying`, `10`, `YES`. `DEL-20261006-04` unblocked in-session.

## DS-27 — Add prompt_hash and response_length to claude_audit_log (v2.53, 2026-10-08)

**Story:** ST-06 (EPIC-01, v9.11) — `BLG-AI-08`. Delegation `DEL-20261008-03`.

**Rationale:** AI governance policy requires the model ID, a prompt hash, the response length and a timestamp on every logged AI response. `claude_audit_log` had no prompt-hash or response-length column, so `POST /ai/daily-briefing` and `POST /ai/chat` could not meet it, and a model call that failed after retries wrote no row at all.

- `prompt_hash` — SHA-256 of the system prompt plus the user message (joined by a newline), first 16 hex characters. Non-reversible; the same form as `gemini_audit_log.input_hash` (`docs/ops/claude_api_log_hygiene_policy.md` §3.2). Written by the briefing and chat calls (success and failure rows) and by the debrief's failure row.
- `response_length` — the response text length in characters. Written on successful briefing and chat calls.
- **Failed calls:** a model call that raises after retries now writes a row with `compliance_check_result = 'model_call_failed'` (no token or cost values), from the briefing, chat and debrief paths. No new column is needed for the marker.

**RISK (no live DB write access in this execution environment):** the sandbox `DATABASE_URL` is staging and read-only. `create_claude_audit_entry()` runs `ensure_claude_audit_log_prompt_hash_columns()` before each insert, so the app adds the columns itself where its role may run DDL. The audit write is non-blocking either way (a failed insert logs a warning and never fails the AI response). The Up Migration is still applied explicitly to **staging and production** by the Data Model & Domain Schema Owner, with verification output (ST-06 AC 3). **Status: CONFIRMED APPLIED, 2026-10-12** (staging and production; see Live Confirmation below).

### Up Migration (v2.52 → v2.53)

```sql
ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS prompt_hash VARCHAR(16);
ALTER TABLE claude_audit_log ADD COLUMN IF NOT EXISTS response_length INTEGER;
```

Additive and nullable, with no default and no backfill. Existing rows keep `NULL`: their prompts were never hashed, and inventing a value would misstate the record.

### Down Migration (v2.53 → v2.52)

```sql
ALTER TABLE claude_audit_log DROP COLUMN IF EXISTS response_length;
ALTER TABLE claude_audit_log DROP COLUMN IF EXISTS prompt_hash;
```

### Verification

```sql
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'claude_audit_log' AND column_name IN ('prompt_hash', 'response_length')
ORDER BY column_name;
```

Expect 2 rows: `prompt_hash`, `character varying`, `16`, `YES`; `response_length`, `integer`, `NULL`, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive, nullable and reversible; no pre-check needed. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-12:** the Up Migration was run on staging, then production. The Verification query was then run in each environment, and the output was pasted into the execution session. Both environments returned identical results:

```json
[
  {"column_name": "prompt_hash", "data_type": "character varying", "character_maximum_length": 16, "is_nullable": "YES"},
  {"column_name": "response_length", "data_type": "integer", "character_maximum_length": null, "is_nullable": "YES"}
]
```

`DEL-20261008-03` unblocked in-session.

---

## DS-28 — Partial unique index on active price alerts (v2.54, 2026-10-08)

**Story:** ST-20 (EPIC-03, v9.11) — `BLG-OPS-175`. Delegation `DEL-20261008-04`. (DS-27 is EPIC-01's ST-06 on its own branch; this skips it so each change keeps a distinct number and version at merge.)

**Rationale:** `create_price_alert()` de-duplicates with a SELECT before its INSERT (ST-09, `BLG-OPS-174`, v9.9). Two genuinely concurrent requests can both pass that SELECT and create two identical active alerts. A partial unique index rejects the second INSERT at the database, mirroring DS-17 (`idx_positions_open_ticker_entry_date_unique`). The service runs the INSERT under a savepoint and, on a unique violation, returns the active alert the other request created.

**RISK (no live DB write access in this execution environment):** the sandbox `DATABASE_URL` is staging and read-only. The Up Migration is applied to **staging and production** by the Data Model & Domain Schema Owner. Deploy order is not a hard risk: without the index the service behaves exactly as before (the savepoint is harmless), and with it the concurrent case is closed. **Status: CONFIRMED APPLIED, 2026-10-09** (staging and production; see Live Confirmation below).

### Up Migration (v2.53 → v2.54)

```sql
BEGIN;

-- Pre-check: fail loudly, listing the groups, if any active duplicate already
-- exists. Do not apply the constraint over live duplicate data.
DO $$
DECLARE
    dup_count INTEGER;
    dup_report TEXT;
BEGIN
    SELECT COUNT(*) INTO dup_count
    FROM (
        SELECT portfolio_id, ticker, condition, threshold_price
        FROM price_alerts
        WHERE active = TRUE
        GROUP BY portfolio_id, ticker, condition, threshold_price
        HAVING COUNT(*) > 1
    ) dups;

    IF dup_count > 0 THEN
        SELECT string_agg(format('  - portfolio %s / %s %s %s (%s rows)', portfolio_id, ticker, condition, threshold_price, cnt), E'\n')
        INTO dup_report
        FROM (
            SELECT portfolio_id, ticker, condition, threshold_price, COUNT(*) AS cnt
            FROM price_alerts
            WHERE active = TRUE
            GROUP BY portfolio_id, ticker, condition, threshold_price
            HAVING COUNT(*) > 1
        ) t;

        RAISE EXCEPTION E'DS-28 migration aborted: % active duplicate price-alert group(s) found -- deactivate the extras before applying this constraint:\n%', dup_count, dup_report;
    END IF;
END $$;

CREATE UNIQUE INDEX IF NOT EXISTS idx_price_alerts_active_unique
    ON price_alerts (portfolio_id, ticker, condition, threshold_price)
    WHERE active = TRUE;

COMMIT;
```

### Down Migration (v2.54 → v2.53)

```sql
BEGIN;
DROP INDEX IF EXISTS idx_price_alerts_active_unique;
COMMIT;
```

### Verification

```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'price_alerts'
  AND indexname = 'idx_price_alerts_active_unique';
```

Expect 1 row: `CREATE UNIQUE INDEX idx_price_alerts_active_unique ON public.price_alerts USING btree (portfolio_id, ticker, condition, threshold_price) WHERE (active = true)`.

**Enforcement test:** `tests/test_price_alert_db_uniqueness.py` applies this Up Migration (read from this section) to a scratch schema on a real Postgres and runs a genuinely concurrent double-submit: one transaction inserts and holds its lock, `create_price_alert()` races it, blocks on the index, then absorbs the unique violation and returns the first alert. One active row results. The test runs in CI Phase B (real Postgres service) and skips where no database is reachable.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is a partial unique index with a duplicate pre-check, reversible. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-09:** the Up Migration was run on staging, then production. Both returned "Success. No rows returned" (the duplicate pre-check found no active duplicates). The Verification query was then run in each environment, and the output was pasted into the execution session. Both environments returned identical results:

```json
[
  {"indexname": "idx_price_alerts_active_unique", "indexdef": "CREATE UNIQUE INDEX idx_price_alerts_active_unique ON public.price_alerts USING btree (portfolio_id, ticker, condition, threshold_price) WHERE (active = true)"}
]
```

`DEL-20261008-04` unblocked in-session.

---

## DS-29 — Snapshot the strategy parameters in force onto trade_history (v2.56, 2026-10-09)

**Story:** ST-17 (EPIC-03, v9.11) — `BLG-FR-06`. Delegation `DEL-20261009-01`. (v2.55 is EPIC-05's ST-30 on its own branch; this skips it so each change keeps a distinct version at merge.)

**Rationale:** a closed trade recorded its prices and fees but not the multiplier, ATR and grace length that produced its stops. `active_atr_multiplier` exists on open positions only (DS-22), so a result could not be tied to the rules behind it once §11 or the strategy version changes. `exit_position()` now copies all four values onto the `trade_history` row it writes (`position_service.strategy_parameter_snapshot()`); partial exits carry them too. Field meanings are in §3's Fields table.

**RISK (no live DB write access in this execution environment):** as with DS-25 to DS-28, the sandbox `DATABASE_URL` is read-only staging. `create_trade_history()`'s INSERT names the four columns, so a deploy without them fails every exit. The Up Migration must be applied to **staging and production** before EPIC-03 deploys. **Status: CONFIRMED APPLIED, 2026-10-09** (staging and production; see Live Confirmation below).

### Up Migration (v2.55 → v2.56)

```sql
ALTER TABLE trade_history
    ADD COLUMN IF NOT EXISTS active_atr_multiplier NUMERIC(4, 2),
    ADD COLUMN IF NOT EXISTS atr NUMERIC(10, 4),
    ADD COLUMN IF NOT EXISTS grace_period_days INTEGER,
    ADD COLUMN IF NOT EXISTS parameter_source VARCHAR(40);
```

Additive and nullable, with no default and no backfill. Rows closed before this migration keep `NULL`: the parameters behind them were not recorded, and inferring them now would be invention, not a snapshot. `trade_history` stays write-once; the columns are set at INSERT only.

### Down Migration (v2.56 → v2.55)

```sql
ALTER TABLE trade_history
    DROP COLUMN IF EXISTS active_atr_multiplier,
    DROP COLUMN IF EXISTS atr,
    DROP COLUMN IF EXISTS grace_period_days,
    DROP COLUMN IF EXISTS parameter_source;
```

### Verification

```sql
SELECT column_name, data_type, numeric_precision, numeric_scale, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'trade_history'
  AND column_name IN ('active_atr_multiplier', 'atr', 'grace_period_days', 'parameter_source')
ORDER BY column_name;
```

Expect 4 rows, all `is_nullable = YES`: `active_atr_multiplier` numeric(4,2); `atr` numeric(10,4); `grace_period_days` integer; `parameter_source` character varying(40).

**Enforcement test:** `tests/test_trade_parameter_snapshot.py` runs the real `exit_position()` (DB layer mocked) and checks the written row for post-grace, in-grace, unknown-multiplier, missing-ATR and partial exits. It also checks that `create_trade_history()`'s INSERT names and binds all four columns.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive, nullable and reversible; no pre-check needed. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-09:** the Up Migration was run on staging, then production. The Verification query was then run in each environment, and the output was pasted into the execution session. Both environments returned identical results:

```json
[
  {"column_name": "active_atr_multiplier", "data_type": "numeric", "numeric_precision": 4, "numeric_scale": 2, "character_maximum_length": null, "is_nullable": "YES"},
  {"column_name": "atr", "data_type": "numeric", "numeric_precision": 10, "numeric_scale": 4, "character_maximum_length": null, "is_nullable": "YES"},
  {"column_name": "grace_period_days", "data_type": "integer", "numeric_precision": 32, "numeric_scale": 0, "character_maximum_length": null, "is_nullable": "YES"},
  {"column_name": "parameter_source", "data_type": "character varying", "numeric_precision": null, "numeric_scale": null, "character_maximum_length": 40, "is_nullable": "YES"}
]
```

`DEL-20261009-01` unblocked in-session.

---

## DS-30 — Add monthly_pnl_narratives (v2.57, 2026-10-09)

**Story:** ST-25 (EPIC-04, v9.11) — `BLG-FEAT-59`. No delegation needed (see Deploy order).

**Rationale:** the AI-assisted Monthly P&L summary (`reports.md` §AI Summary; `reports_endpoints.md` §GET/§POST /reports/monthly-pnl/narrative) is stored so a repeat view makes no model call (security checklist §2, ST-23 cost estimate). One row per portfolio and tax year, overwritten on each generation. `input_hash` is a SHA-256 of the exact figures the text was written from. A row is returned only when it matches the current figures, so a restatement makes stale text unreachable. This is its own table, deliberately not `monthly_pnl_snapshots` (DS-20): §13 Condition 5 keeps the narrative out of the financial record (`docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`).

**Deploy order:** not a risk. `database.ensure_monthly_pnl_narratives_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on first use, the same pattern as `trade_debriefs` (DS-16). Applying it ahead of deploy is optional. The Verification query confirms it either way.

### Up Migration (v2.56 → v2.57)

```sql
CREATE TABLE IF NOT EXISTS monthly_pnl_narratives (
    id                      UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    portfolio_id            UUID NOT NULL,
    tax_year                INTEGER NOT NULL,
    input_hash              VARCHAR(64) NOT NULL,
    narrative_text          TEXT NOT NULL,
    source                  VARCHAR(10) NOT NULL,
    compliance_check_result TEXT,
    model_version           TEXT NOT NULL,
    prompt_version          TEXT NOT NULL,
    generated_at            TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_monthly_pnl_narratives_year UNIQUE (portfolio_id, tax_year),
    CONSTRAINT ck_monthly_pnl_narratives_source CHECK (source IN ('ai', 'fallback'))
);
```

| Column | Meaning |
|--------|---------|
| `tax_year` | UK tax-year start year (2025 = 2025/26) |
| `input_hash` | SHA-256 hex of the figures the text was written from |
| `narrative_text` | The text shown: model text that passed every output check, or the code-written fallback |
| `source` | `ai` or `fallback` |
| `compliance_check_result` | The final check outcome (`pass`, `pass_on_regenerate`, `fail_fallback:<reasons>`), as also logged per call in `claude_audit_log` |

### Down Migration (v2.57 → v2.56)

```sql
DROP TABLE IF EXISTS monthly_pnl_narratives;
```

Only stored summaries are lost. The next request regenerates them; no figure is affected.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'monthly_pnl_narratives'
ORDER BY ordinal_position;
```

Expect 10 rows, `id` through `generated_at`, with only `compliance_check_result` nullable.

**Usage count (ST-26, v2.58):** generations are counted from `claude_audit_log`, not from this table. This table keeps only the latest summary per tax year, so its row count is not a usage count. A generation is one completed request, which ends with exactly one audit row carrying a terminal result:

```sql
SELECT COUNT(*) AS generations
FROM claude_audit_log
WHERE endpoint = 'POST /reports/monthly-pnl/narrative'
  AND (compliance_check_result IN ('pass', 'pass_on_regenerate')
       OR compliance_check_result LIKE 'fail\_fallback:%');
```

- Implemented as `database.count_monthly_pnl_narrative_generations(date_from, date_to)`, which also returns the `ai`/`fallback` split.
- Defined in `metrics_definitions.md` § AI Monthly P&L Narrative Usage, the evidence named by the 2027-01-03 AI feature usage review (`BLG-GOV-382`).
- No new table or column: it reads `claude_audit_log`'s existing `endpoint`, `compliance_check_result` (ST-06, v8.9) and `generated_at`. So there is no migration.

**Sign-off:**
- Data Model & Domain Schema Owner: new, self-contained table, reversible. No foreign key, so no impact on existing tables. Created at runtime by an idempotent ensure-function.

---

## DS-31 — Store journal-summary trade IDs as UUIDs in ai_audit_log (v2.59, 2026-10-13)

**Story:** ST-01 (EPIC-01, v9.12) — `BLG-BE-162`. Delegation `DEL-20261013-01`.

**Rationale:** `ai_audit_log` records each `POST /ai/journal-summary` run (BLG-AI-01; `services/ai_audit_service.py`). Its `trade_ids` column was `INTEGER[]`, but `trade_history.id` is a UUID, so the column could never hold a real trade ID. The request model had the same integer type, so every request from Trade History failed with HTTP 422 before reaching the AI or this table. The column becomes `UUID[]`, matching `trade_history.id`.

**Table reference — `ai_audit_log`** (created by `ensure_ai_audit_table()` at startup; not previously documented here):

| Column | Type | Nullable | Description |
|--------|------|----------|-------------|
| run_id | UUID | NO | Primary key |
| invoked_at | TIMESTAMP | NO | Request time (UTC) |
| trade_ids | UUID[] | YES | `trade_history.id` values summarised; `NULL` for a date-range request. `INTEGER[]` before v2.59. GIN index `idx_ai_audit_trade_ids` |
| date_from / date_to | DATE | YES | Date range used when `trade_ids` was not given |
| trade_count | INTEGER | NO | Closed trades whose notes were included (default 0) |
| model_version | VARCHAR(100) | YES | Model used (`docs/specs/ai_journal_model_contract.md`) |
| output_hash | VARCHAR(64) | YES | SHA-256 of the summary text; `NULL` when none was produced |
| summary_produced | BOOLEAN | NO | Whether a summary was returned (default false) |
| duration_ms | INTEGER | YES | Request duration |

**Existing integer values:** any `trade_ids` row written while the column was `INTEGER[]` names no trade (no `trade_history.id` is an integer), so the migration clears those values to `NULL` rather than casting. The rest of each row (time, count, model, hash) is kept. The Pre-check reports how many rows this affects.

**Deploy order:** `ensure_ai_audit_table()` runs the Up Migration's guarded block at startup, so the app converts the column itself where its role may run DDL. It is idempotent, and a no-op once the column is `UUID[]`. Until the column is converted, the audit insert fails (it casts to `uuid[]`). That failure is non-blocking: the router catches it and still returns the summary. The Up Migration is still applied explicitly to **staging and production** by the Data Model & Domain Schema Owner, with verification output (ST-01 AC 4). **Status: CONFIRMED APPLIED, 2026-10-13** (staging and production; see Live Confirmation below).

### Pre-check

```sql
SELECT udt_name AS current_type,
       (SELECT COUNT(*) FROM ai_audit_log WHERE trade_ids IS NOT NULL) AS rows_with_trade_ids
FROM information_schema.columns
WHERE table_name = 'ai_audit_log' AND column_name = 'trade_ids';
```

Expect `current_type` = `_int4` before the migration. `rows_with_trade_ids` is the number of rows whose integer IDs will be cleared.

### Up Migration (v2.58 → v2.59)

```sql
DO $$
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_name = 'ai_audit_log'
          AND column_name = 'trade_ids'
          AND udt_name = '_int4'
    ) THEN
        ALTER TABLE ai_audit_log ALTER COLUMN trade_ids TYPE UUID[] USING NULL;
    END IF;
END $$;
```

The GIN index `idx_ai_audit_trade_ids` is rebuilt automatically by the type change.

### Down Migration (v2.59 → v2.58)

```sql
ALTER TABLE ai_audit_log ALTER COLUMN trade_ids TYPE INTEGER[] USING NULL;
```

UUIDs cannot be cast to integers, so stored trade IDs are lost on rollback; the rest of each row is kept. Roll back the code first: the v2.58 code writes integers.

### Verification

```sql
SELECT column_name, data_type, udt_name, is_nullable
FROM information_schema.columns
WHERE table_name = 'ai_audit_log' AND column_name = 'trade_ids';
```

Expect 1 row: `trade_ids`, `ARRAY`, `_uuid`, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: type change on a column no live row used (0 rows with `trade_ids` in either environment), reversible. Applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation, applied 2026-10-13:** the Pre-check, Up Migration and Verification were run on staging, then production, in the Supabase SQL editor, and the output was pasted into the execution session. Both environments returned identical results. Pre-check (before the migration):

```json
[{"current_type": "_int4", "rows_with_trade_ids": 0}]
```

Up Migration: "Success. No rows returned" in both. No integer values were cleared, because none existed. Verification (after):

```json
[{"column_name": "trade_ids", "data_type": "ARRAY", "udt_name": "_uuid", "is_nullable": "YES"}]
```

`DEL-20261013-01` steps 2–3 were then completed the same day: a staging journal-summary run from Trade History returned generated content, and `ai_audit_log` run `f7ab028e-c76b-421c-b77c-23d964316e77` recorded 14 UUID `trade_ids`. `DEL-20261013-01` Unblocked.

## DS-32 — Add stop_frozen_reason to positions (v2.61, 2026-10-13)

**Story:** ST-15 (EPIC-02, v9.12) — `BLG-FE-202`. Delegation `DEL-20261013-04`.

**Rationale:** when no ATR is available, both stop recompute paths keep the stored stop. Until now only `GET /positions/analyze`'s response said so (`atr_unavailable`), and the nightly job skipped the position silently, so nothing reached `GET /positions`. The user could not tell that a stop had stopped trailing. This column records the reason the last post-grace recompute kept the stop, so `GET /positions` can return it (`stop_frozen_reason`) and the Positions page can show the frozen-stop indicator. It is an enum, not a boolean, so a later reason needs no new column (design record `docs/design/2026-10-12__release-v9.12/frozen-stop-indicator/decision_record.md` §2.1).

**RISK (no live DB write access in this execution environment):** as with DS-25/DS-26, the sandbox `DATABASE_URL` is read-only staging. Both recompute paths write this column after this change, so the Up Migration must be applied to **staging and production** before EPIC-02 deploys. Otherwise every post-grace stop recompute fails. **Status: CONFIRMED APPLIED, 2026-10-13** (staging and production; see Live Confirmation below; DEL-20261013-04).

### Up Migration (v2.60 → v2.61)

```sql
ALTER TABLE positions
    ADD COLUMN IF NOT EXISTS stop_frozen_reason VARCHAR(20)
    CHECK (stop_frozen_reason IN ('atr_unavailable'));
```

Additive and nullable, with no default and no backfill. A frozen position is marked on its next post-grace recompute without ATR.

### Down Migration (v2.61 → v2.60)

```sql
ALTER TABLE positions DROP COLUMN IF EXISTS stop_frozen_reason;
```

### Verification

```sql
SELECT column_name, data_type, character_maximum_length, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name = 'stop_frozen_reason';
```

Expect 1 row: `stop_frozen_reason`, `character varying`, `20`, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive, nullable and reversible; no pre-check needed. To be applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner).
- **Live Confirmation — staging, applied 2026-10-13:** Up Migration returned "Success. No rows returned". Verification: `stop_frozen_reason`, `character varying`, `20`, `YES` (1 row). Supplied in-session by the user (human, acting for the Data Model & Domain Schema Owner), DEL-20261013-04.
- **Live Confirmation — production, applied 2026-10-13:** Up Migration returned "Success. No rows returned". Verification: `stop_frozen_reason`, `character varying`, `20`, `YES` (1 row), identical to staging. Supplied in-session by the user, DEL-20261013-04.

## DS-33 — Add settings_change_log (v2.62, 2026-10-15)

**Story:** ST-26 (EPIC-04, v9.12) — `BLG-SEC-41`. Delegation `DEL-20261015-01`.

**Rationale:** settings writes overwrite values in place and nothing recorded who changed what or when. This table is an append-only audit trail: `POST /settings` and `PATCH /settings/{settings_id}` add one row per changed field in the same transaction as the write (`settings_endpoints.md` v1.5.0 §Settings change log), and `GET /settings` returns the latest save as `last_change` for the Settings page's last-change line (`settings.md` §Last Change Line). Values are stored as text so one column fits every settings type.

**RISK (no live DB write access in this execution environment):** as with DS-32, the sandbox `DATABASE_URL` is read-only staging. After this change every settings write inserts into this table and `GET /settings` reads it, so the Up Migration must be applied to **staging and production before EPIC-04 deploys**. Otherwise settings saves and `GET /settings` fail. **Status: CONFIRMED APPLIED, 2026-10-15** (staging and production, with RLS enabled; see Live Confirmation below; DEL-20261015-01).

### Up Migration (v2.61 → v2.62)

```sql
CREATE TABLE IF NOT EXISTS settings_change_log (
    id BIGSERIAL PRIMARY KEY,
    settings_id UUID NOT NULL REFERENCES settings(id) ON DELETE CASCADE,
    batch_id UUID NOT NULL,
    field VARCHAR(64) NOT NULL,
    old_value TEXT,
    new_value TEXT,
    changed_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    request_source VARCHAR(32) NOT NULL CHECK (request_source IN ('settings_page', 'api'))
);
CREATE INDEX IF NOT EXISTS idx_settings_change_log_changed_at
    ON settings_change_log (changed_at DESC, id DESC);
ALTER TABLE settings_change_log ENABLE ROW LEVEL SECURITY;
```

Additive. No backfill: history starts at the first write after the migration.

**Row Level Security (added 2026-10-15, at the staging run):** Supabase exposes `public` tables through its REST API under the anon and authenticated keys, and flagged this `CREATE TABLE` for having no RLS. RLS is enabled with **no policies**, so those roles get no access. The app does not use that path (no Supabase client or anon key in the repo); the backend connects directly with `DATABASE_URL` as the table owner, which bypasses RLS because it is not `FORCE`d.

### Fields

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| id | BIGSERIAL | NO | Primary key; also the order of rows within one save |
| settings_id | UUID | NO | The settings row written (FK `settings.id`) |
| batch_id | UUID | NO | Shared by every row one request wrote |
| field | VARCHAR(64) | NO | Settings column name |
| old_value | TEXT | YES | Value before the write, as text (numbers without trailing zeros); `NULL` for a column set on creation |
| new_value | TEXT | YES | Value after the write, as text |
| changed_at | TIMESTAMPTZ | NO | Database time of the write |
| request_source | VARCHAR(32) | NO | `settings_page` (request sent `X-Request-Source: settings_page`) or `api` |

### Down Migration (v2.62 → v2.61)

```sql
DROP TABLE IF EXISTS settings_change_log;
```

Deploy the pre-ST-26 backend first; the current backend writes and reads this table.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'settings_change_log'
ORDER BY ordinal_position;
SELECT indexname FROM pg_indexes WHERE tablename = 'settings_change_log' ORDER BY 1;
```

Expect 8 columns: `id` bigint NO, `settings_id` uuid NO, `batch_id` uuid NO, `field` character varying NO, `old_value` text YES, `new_value` text YES, `changed_at` timestamp with time zone NO, `request_source` character varying NO. Expect 2 indexes: `idx_settings_change_log_changed_at` and `settings_change_log_pkey`.

**Sign-off:**
- Data Model & Domain Schema Owner: migration content is additive and reversible; no pre-check needed. To be applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner), DEL-20261015-01.
- **Live Confirmation — staging, applied 2026-10-15 (with RLS enabled):** Up Migration returned "Success. No rows returned". Index verification: `idx_settings_change_log_changed_at`, `settings_change_log_pkey` (2 rows, as expected). Column verification: 8 rows exactly as expected (`id` bigint NO, `settings_id` uuid NO, `batch_id` uuid NO, `field` character varying NO, `old_value` text YES, `new_value` text YES, `changed_at` timestamp with time zone NO, `request_source` character varying NO). Role check: `postgres` has `rolbypassrls = true`; the SQL editor ran as `postgres`, so the table is owned by `postgres` (the editor showed only the last statement's result). Not yet confirmed: which role the deployed backend's `DATABASE_URL` uses. If it is `postgres` (or the pooler user `postgres.<ref>`), RLS does not block it. The first settings save on staging after EPIC-04 deploys is the end-to-end proof. Supplied in-session by the user (human, acting for the Data Model & Domain Schema Owner), DEL-20261015-01.
- **Live Confirmation — production, applied 2026-10-15 (with RLS enabled):** Up Migration returned "Success. No rows returned". Index verification: `idx_settings_change_log_changed_at`, `settings_change_log_pkey`. Column verification: 8 rows identical to staging. Role check: `postgres` has `rolbypassrls = true`. The deployed backend's `DATABASE_URL` role is still to be confirmed as for staging. Supplied in-session by the user, DEL-20261015-01.

## DS-34 — Allowed exit_reason values with CHECK constraints on positions and trade_history (v2.63, 2026-10-16)

**Story:** ST-02 (EPIC-01, v9.13) — `BLG-SPEC-186`. Delegation `DEL-20261016-01`.

**Rationale:** `exit_reason` was free text. `ExitModal.js` stores six title-case values, while older rows and older code used snake-case spellings (`stop_hit`, `market_regime`, …) that analytics and Trade Reflections could not group. `strategy_rules.md` §8 defines exactly three exit conditions, and three of the six values had no stated mapping to them. §3 Exit Reason Values now lists the allowed values with their §8 condition. This migration backfills legacy spellings, then adds a CHECK constraint to each table so that no other value can be stored.

**Legacy aliases backfilled** (matched case-insensitively, after trimming spaces):

| Stored spelling | Becomes |
|-----------------|---------|
| `stop_hit` | `Stop Loss Hit` |
| `trailing_stop` | `Trailing Stop` |
| `market_regime`, `risk_off`, `risk_off_signal` | `Risk-Off Signal` |
| `manual`, `manual_exit` | `Manual Exit` |
| `target`, `target_reached` | `Target Reached` |
| `partial`, `partial_profit_taking` | `Partial Profit Taking` |
| empty or blank | `NULL` (read as `Manual Exit`, §3 note) |

A title-case value with stray spaces (for example `"Stop Loss Hit "`) is trimmed to the allowed value. Any other value is not guessed at. The Pre-check lists it, and the Up Migration's `ADD CONSTRAINT` fails and rolls back the whole transaction, backfill included, until the Data Model & Domain Schema Owner decides that value's mapping.

**Deploy order:** the constraints and the code can go in either order. The v9.13 code writes only allowed values: `ExitModal`'s select, the API's 400 on anything else, and `position_manager.py`'s `Stop Loss Hit` / `Risk-Off Signal`. The Up Migration is applied to **staging and production** by the Data Model & Domain Schema Owner with the Infrastructure & Operations Owner (ST-02 AC 2, RISK-01, DS-23 pattern). The sandbox `DATABASE_URL` is read-only staging. **Status: CONFIRMED APPLIED, 2026-10-16** (staging and production; see Live Confirmation below; `DEL-20261016-01`).

### Pre-check

```sql
SELECT 'positions' AS table_name, exit_reason, COUNT(*) AS row_count,
       (exit_reason IS NULL OR exit_reason = ANY (ARRAY[
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    ])) AS allowed
FROM positions GROUP BY exit_reason
UNION ALL
SELECT 'trade_history', exit_reason, COUNT(*),
       (exit_reason IS NULL OR exit_reason = ANY (ARRAY[
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    ]))
FROM trade_history GROUP BY exit_reason
ORDER BY 1, 2;
```

Every row with `allowed = false` must be a legacy alias from the table above, or blank. Any other value must be resolved first. Record the full output as the pre-migration counts.

### Up Migration (v2.62 → v2.63)

```sql
BEGIN;

UPDATE positions SET exit_reason = CASE lower(btrim(exit_reason))
        WHEN 'stop_hit' THEN 'Stop Loss Hit'
        WHEN 'stop loss hit' THEN 'Stop Loss Hit'
        WHEN 'trailing_stop' THEN 'Trailing Stop'
        WHEN 'trailing stop' THEN 'Trailing Stop'
        WHEN 'market_regime' THEN 'Risk-Off Signal'
        WHEN 'risk_off' THEN 'Risk-Off Signal'
        WHEN 'risk_off_signal' THEN 'Risk-Off Signal'
        WHEN 'risk-off signal' THEN 'Risk-Off Signal'
        WHEN 'manual' THEN 'Manual Exit'
        WHEN 'manual_exit' THEN 'Manual Exit'
        WHEN 'manual exit' THEN 'Manual Exit'
        WHEN 'target' THEN 'Target Reached'
        WHEN 'target_reached' THEN 'Target Reached'
        WHEN 'target reached' THEN 'Target Reached'
        WHEN 'partial' THEN 'Partial Profit Taking'
        WHEN 'partial_profit_taking' THEN 'Partial Profit Taking'
        WHEN 'partial profit taking' THEN 'Partial Profit Taking'
        WHEN '' THEN NULL
        ELSE exit_reason END
WHERE exit_reason IS NOT NULL
  AND NOT (exit_reason = ANY (ARRAY[
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    ]));

UPDATE trade_history SET exit_reason = CASE lower(btrim(exit_reason))
        WHEN 'stop_hit' THEN 'Stop Loss Hit'
        WHEN 'stop loss hit' THEN 'Stop Loss Hit'
        WHEN 'trailing_stop' THEN 'Trailing Stop'
        WHEN 'trailing stop' THEN 'Trailing Stop'
        WHEN 'market_regime' THEN 'Risk-Off Signal'
        WHEN 'risk_off' THEN 'Risk-Off Signal'
        WHEN 'risk_off_signal' THEN 'Risk-Off Signal'
        WHEN 'risk-off signal' THEN 'Risk-Off Signal'
        WHEN 'manual' THEN 'Manual Exit'
        WHEN 'manual_exit' THEN 'Manual Exit'
        WHEN 'manual exit' THEN 'Manual Exit'
        WHEN 'target' THEN 'Target Reached'
        WHEN 'target_reached' THEN 'Target Reached'
        WHEN 'target reached' THEN 'Target Reached'
        WHEN 'partial' THEN 'Partial Profit Taking'
        WHEN 'partial_profit_taking' THEN 'Partial Profit Taking'
        WHEN 'partial profit taking' THEN 'Partial Profit Taking'
        WHEN '' THEN NULL
        ELSE exit_reason END
WHERE exit_reason IS NOT NULL
  AND NOT (exit_reason = ANY (ARRAY[
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    ]));

ALTER TABLE positions DROP CONSTRAINT IF EXISTS chk_positions_exit_reason;
ALTER TABLE positions ADD CONSTRAINT chk_positions_exit_reason CHECK (
    exit_reason IS NULL OR exit_reason IN (
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    )
);

ALTER TABLE trade_history DROP CONSTRAINT IF EXISTS chk_trade_history_exit_reason;
ALTER TABLE trade_history ADD CONSTRAINT chk_trade_history_exit_reason CHECK (
    exit_reason IS NULL OR exit_reason IN (
        'Stop Loss Hit',
        'Trailing Stop',
        'Risk-Off Signal',
        'Manual Exit',
        'Target Reached',
        'Partial Profit Taking'
    )
);

COMMIT;
```

The migration is idempotent: a second run updates no rows and recreates the same constraints.

### Down Migration (v2.63 → v2.62)

```sql
ALTER TABLE positions DROP CONSTRAINT IF EXISTS chk_positions_exit_reason;
ALTER TABLE trade_history DROP CONSTRAINT IF EXISTS chk_trade_history_exit_reason;
```

The backfill is not reversed: the original spellings are recorded in the Pre-check output, and the backfilled values mean the same thing. The v2.62 code also writes only allowed values, so no code rollback is needed.

### Verification

```sql
SELECT conrelid::regclass AS table_name, conname, pg_get_constraintdef(oid) AS definition
FROM pg_constraint
WHERE conname IN ('chk_positions_exit_reason', 'chk_trade_history_exit_reason')
ORDER BY 1;
```

Expect 2 rows, one per table, each `CHECK (((exit_reason IS NULL) OR ((exit_reason)::text = ANY (...))))` listing the six values. Then confirm that no value picked up a line break when the script was pasted (each value is on its own line above for this reason; see the staging Live Confirmation):

```sql
SELECT conrelid::regclass AS table_name, conname,
       pg_get_constraintdef(oid) LIKE '%''Partial Profit Taking''%' AS partial_literal_ok,
       position(E'\n' IN pg_get_constraintdef(oid)) = 0 AS no_line_breaks
FROM pg_constraint
WHERE conname IN ('chk_positions_exit_reason', 'chk_trade_history_exit_reason')
ORDER BY 1;
```

Expect 2 rows, both columns `true`. Then re-run the Pre-check: every row must show `allowed = true`.

**Sign-off:**
- Data Model & Domain Schema Owner: applied by the user (human, with live write access, acting for the Data Model & Domain Schema Owner with the Infrastructure & Operations Owner) on staging, then production, in the Supabase SQL editor, on 2026-10-16. Output pasted into the execution session.
- **Live Confirmation — staging, applied 2026-10-16.** Pre-check (before): `positions` NULL 2 (allowed); `trade_history` `manual` 1, `stop_hit` 5 and `target` 6 (not allowed, all legacy aliases), `Stop Loss Hit` 1 and `Trailing Stop` 1 (allowed). The Up Migration returned "Success. No rows returned". **Line-break incident:** the first Verification showed both constraints listing `'Partial \r\n  Profit Taking'`. The original one-line script had wrapped inside that literal when pasted into the SQL editor, so staging would have rejected a real `Partial Profit Taking` exit. The backfill was unaffected (its matched values were not wrapped, and no row held that value). Both constraints were dropped and re-added the same day with one value per line (in one transaction). The line-break check then returned 2 rows, both `partial_literal_ok = true` and `no_line_breaks = true`. This section's SQL was reformatted to one value per line, and the line-break check added to Verification, before production was run. Pre-check (after): `positions` NULL 2; `trade_history` `Manual Exit` 1, `Stop Loss Hit` 6, `Target Reached` 6, `Trailing Stop` 1; every row allowed. 12 rows backfilled, 14 `trade_history` rows before and after.
- **Live Confirmation — production, applied 2026-10-16** (reformatted script). Pre-check (before): `positions` `Manual Exit` 8, `Stop Loss Hit` 7, `Trailing Stop` 11, NULL 1; `trade_history` `Manual Exit` 8, `Stop Loss Hit` 7, `Trailing Stop` 12. The first Pre-check, run from the original one-line script, showed `trade_history` `Manual Exit` as not allowed while `positions`' `Manual Exit` was allowed. A byte-level diagnostic of `trade_history`'s non-allowed values (reformatted script) returned no rows, so the stored values were clean and the `false` came from a wrapped `'Manual Exit'` literal in that query, the same paste fault as on staging. The Up Migration returned "Success. No rows returned". Line-break check: 2 rows, both `partial_literal_ok = true` and `no_line_breaks = true`. Pre-check (after): identical counts, every row allowed. No rows needed backfilling.

## DS-35 — Add chat_answer_ratings (v2.64, 2026-10-27)

**Story:** ST-22 (EPIC-03, v9.13) — `BLG-FE-208`. Delegation `DEL-20261027-01` (Live Confirmation on staging and production).

**Rationale:** `metrics_definitions.md` § AI Chat Engagement defines a Response Acceptance Rate (answers rated useful ÷ answers rated) that had no data: nothing stored a rating. Each AI chat answer is one `claude_audit_log` row (`endpoint = 'POST /ai/chat'`), so a rating is stored against that row's `id`, which `POST /ai/chat` now returns as `answer_id`. A separate table, not a column on `claude_audit_log`: that table is an append-only call log written before any rating exists, and a rating is a later user action. The values follow DS-09 `thesis_feedback` (`useful` / `not_useful`). One rating per answer, enforced by a unique constraint; a second attempt is rejected, not overwritten (`ai_endpoints.md` §POST /ai/chat/{answer_id}/rating). Design source: `docs/design/2026-10-16__release-v9.13/chat-answer-rating/decision_record.md`.

**Deploy order:** not a risk. `database.ensure_chat_answer_ratings_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on first use, the same pattern as `monthly_pnl_narratives` (DS-30). Applying it ahead of deploy is optional. The Live Confirmation below is the Verification query run on each environment (sprint backlog ST-22, AC 2; RISK-01).

### Up Migration (v2.63 → v2.64)

```sql
CREATE TABLE IF NOT EXISTS chat_answer_ratings (
    id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    answer_id UUID NOT NULL REFERENCES claude_audit_log(id),
    rating    VARCHAR(20) NOT NULL,
    rated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_chat_answer_ratings_answer UNIQUE (answer_id),
    CONSTRAINT ck_chat_answer_ratings_rating CHECK (rating IN ('useful', 'not_useful'))
);
```

| Column | Meaning |
|--------|---------|
| `answer_id` | The rated answer: a `claude_audit_log.id` with `endpoint = 'POST /ai/chat'` that is not a failed call (checked by `database.create_chat_answer_rating()`). Unique: one rating per answer |
| `rating` | `useful` or `not_useful` |
| `rated_at` | When the rating was stored |

### Down Migration (v2.64 → v2.63)

```sql
DROP TABLE IF EXISTS chat_answer_ratings;
```

Only ratings are lost; the Response Acceptance Rate returns to `null`. No other table references this one.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'chat_answer_ratings'
ORDER BY ordinal_position;

SELECT conname, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE conrelid = 'chat_answer_ratings'::regclass
ORDER BY conname;
```

Expect 4 rows, `id` through `rated_at`, none nullable; and 4 constraints: `chat_answer_ratings_answer_id_fkey` (`FOREIGN KEY (answer_id) REFERENCES claude_audit_log(id)`), `chat_answer_ratings_pkey`, `ck_chat_answer_ratings_rating` and `uq_chat_answer_ratings_answer`.

**Response Acceptance Rate:** implemented as `database.get_response_acceptance_rate(date_from, date_to)`; the query is in `metrics_definitions.md` § AI Chat Engagement, measure 3.

**Sign-off:**
- Data Model & Domain Schema Owner: new, self-contained table, reversible. One foreign key to `claude_audit_log(id)` (that table's rows are never deleted by the app). Created at runtime by an idempotent ensure-function. Live Confirmation recorded below for staging and production, 2026-10-27 (`DEL-20261027-01`).
- **Live Confirmation — staging:** confirmed 2026-10-27 by the user (Data Model & Domain Schema Owner), Supabase SQL editor. Columns: `id` uuid, `answer_id` uuid, `rating` character varying, `rated_at` timestamp with time zone, all `is_nullable = NO`. Constraints: `chat_answer_ratings_answer_id_fkey` `FOREIGN KEY (answer_id) REFERENCES claude_audit_log(id)`; `chat_answer_ratings_pkey` `PRIMARY KEY (id)`; `ck_chat_answer_ratings_rating` `CHECK (((rating)::text = ANY ((ARRAY['useful'::character varying, 'not_useful'::character varying])::text[])))`; `uq_chat_answer_ratings_answer` `UNIQUE (answer_id)`. Matches the expected output.
- **Live Confirmation — production:** confirmed 2026-10-27 by the user (Data Model & Domain Schema Owner), Supabase SQL editor. Up Migration: "Success. No rows returned". Columns and constraints identical to staging: `id` uuid, `answer_id` uuid, `rating` character varying, `rated_at` timestamp with time zone, all `is_nullable = NO`; `chat_answer_ratings_answer_id_fkey`, `chat_answer_ratings_pkey`, `ck_chat_answer_ratings_rating` (`useful`, `not_useful`), `uq_chat_answer_ratings_answer`. Matches the expected output.

---

## DS-36 — Attribute provider calls in api_call_log, and time screener runs (v2.65, 2026-10-27)

**Stories:** ST-31 (`BLG-OPS-19`) and ST-32 (`BLG-OPS-23`), EPIC-05, v9.13. Live Confirmation delegated to the Data Model & Domain Schema Owner (staging and production).

**Rationale:** neither table appeared in this document before. Both are created and extended at runtime by `ensure_*` functions, so this entry records their full shape as well as the two new columns.
- `api_call_log` (created v9.3, ST-11) counts external API calls. ST-31 tags every market-data provider call with the route or job that triggered it, so a cost-by-feature report can be computed (`GET /ops/api-call-attribution`, `utils/api_attribution.py`). The tag is a new nullable `feature` column; existing rows and the per-call-site writers (`service = 'alpaca'`, `'research'`) leave it `NULL`.
- `screener_runs` (created v8.8) has one row per screener run but did not record how long the run took. ST-32 adds `duration_seconds`, so the full-run p50/p95 benchmark can be computed from run history (`GET /screener/history`).

**Deploy order:** not a risk. `database.ensure_api_call_log_table()` and `screener_batch_service.ensure_screener_results_table()` run the Up Migration's statements (`ADD COLUMN IF NOT EXISTS`, `CREATE INDEX IF NOT EXISTS`) on first use, the same pattern as DS-35. Both columns are nullable with no default, so adding them rewrites no rows. Applying the migration ahead of deploy is optional.

### Up Migration (v2.64 → v2.65)

```sql
ALTER TABLE api_call_log ADD COLUMN IF NOT EXISTS feature TEXT;
CREATE INDEX IF NOT EXISTS idx_acl_called_at_feature ON api_call_log (called_at DESC, feature);
ALTER TABLE screener_runs ADD COLUMN IF NOT EXISTS duration_seconds NUMERIC;
```

**`api_call_log` after this change:**

| Column | Type | Nullable | Meaning |
|--------|------|----------|---------|
| `id` | UUID | NO | Primary key, `gen_random_uuid()` |
| `service` | TEXT | NO | Who was called. Per-call-site rows: `alpaca` (`alpaca_service.get_ohlcv_bars`, one row per call), `research` (`routers/research.py`). Attribution rows (ST-31), one per HTTP request: `alpaca_data`, `alpaca_news`, `alpaca_paper`, `alpaca_trading`, `yahoo`, `twelve_data`, `stooq` |
| `endpoint` | TEXT | NO | Provider path called, e.g. `/v8/finance/chart/AAPL` |
| `session_id` | TEXT | YES | Research session UUID (`research` rows only) |
| `called_at` | TIMESTAMPTZ | NO | When the call was made, default `NOW()` |
| `success` | BOOLEAN | NO | `false` on an exception or an HTTP status of 400 or above. Attribution rows from 2026-11-13 (ST-15, v9.17, BLG-OPS-217): a 404 from `fc.yahoo.com` (yfinance's cookie request, answered 404 while setting the cookie) is `true`; earlier rows count it as `false` |
| `feature` | TEXT | YES | **New.** `"<METHOD> <route template>"` of the request that triggered the call (e.g. `POST /screener/run`), `startup`, or `unattributed`. `NULL` on per-call-site rows and on rows before v9.13 |

Indexes: `idx_acl_service_called_at (service, called_at DESC)`, `idx_acl_session_id (session_id)`, and **new** `idx_acl_called_at_feature (called_at DESC, feature)` for the attribution report. Retention: rows older than 90 days are purged by `POST /ops/purge-audit-logs` (`docs/ops/ai_audit_log_retention_policy.md`).

**`screener_runs` after this change:**

| Column | Type | Nullable | Meaning |
|--------|------|----------|---------|
| `run_id` | UUID | NO | Primary key |
| `run_timestamp` | TIMESTAMP | NO | Run start (UTC) |
| `tickers_evaluated` | INTEGER | YES | Tickers with OHLCV data, default 0 |
| `tickers_passed` | INTEGER | YES | Tickers that passed the screen, default 0 |
| `regime_us`, `regime_uk` | VARCHAR(10) | YES | Regime status per market for the run |
| `degraded_run` | BOOLEAN | NO | `true` when more than 20% of tickers had no OHLCV data, default `false` |
| `failure_rate` | NUMERIC | YES | Fraction of tickers with no OHLCV data |
| `tickers_requested` | INTEGER | YES | Tickers in the run's universe, default 0 |
| `failed_tickers` | JSONB | YES | Tickers with no OHLCV data, default `'[]'` |
| `duration_seconds` | NUMERIC | YES | **New.** Seconds from run start (ticker load) to persistence, to 0.1s. `NULL` for runs before v9.13 |

Index: `idx_screener_runs_ts (run_timestamp DESC)`.

### Down Migration (v2.65 → v2.64)

```sql
DROP INDEX IF EXISTS idx_acl_called_at_feature;
ALTER TABLE api_call_log DROP COLUMN IF EXISTS feature;
ALTER TABLE screener_runs DROP COLUMN IF EXISTS duration_seconds;
```

Only the attribution tags and run durations are lost. Deploy the previous backend first: this one writes both columns.

### Verification

```sql
SELECT table_name, column_name, data_type, is_nullable
FROM information_schema.columns
WHERE (table_name = 'api_call_log' AND column_name = 'feature')
   OR (table_name = 'screener_runs' AND column_name = 'duration_seconds');

SELECT indexname FROM pg_indexes WHERE indexname = 'idx_acl_called_at_feature';
```

Expect 2 rows, `feature` text YES and `duration_seconds` numeric YES, and 1 index row.

**Sign-off:**
- Data Model & Domain Schema Owner: two nullable columns and one index on existing tables, reversible, created at runtime by idempotent ensure-functions. Live Confirmation recorded below for staging, 2026-10-28, and production, 2026-11-11 (`DEL-20261027-04`, closed by v9.16 ST-13).
- **Live Confirmation — staging:** confirmed 2026-10-28 by the user (Data Model & Domain Schema Owner), Supabase SQL editor, after a screener run on the staging backend deployed from `exec/2026-10-16__release-v9.13/EPIC-05` (the ensure-functions created the columns and index; no manual migration). Columns: `screener_runs.duration_seconds` numeric `is_nullable = YES`; `api_call_log.feature` text `is_nullable = YES`. Index: `idx_acl_called_at_feature`. Matches the expected output.
- **Live Confirmation — production:** confirmed 2026-11-11 by the user (Data Model & Domain Schema Owner), production Supabase SQL editor, the Verification queries run one at a time (ST-13, EPIC-04, v9.16, `DEL-20261111-02`). Columns: `screener_runs.duration_seconds` numeric `is_nullable = YES`; `api_call_log.feature` text `is_nullable = YES`. Index: `idx_acl_called_at_feature`. Matches the expected output. Created by the ensure-functions after the 2026-11-02 production deploy; no manual migration.

---

## DS-37 — Add fx_rate_last_good (v2.66, 2026-10-29)

**Story:** ST-04 (EPIC-01, v9.14) — `BLG-BE-194`; the source field it feeds is ST-05 (`BLG-BE-169`).

**Rationale:** `utils.pricing.get_live_fx_rate()` fetches GBP/USD only from Yahoo Finance and, on failure, used the constant `DEFAULT_FX_RATE` (1.27), so an outage valued and sized every US position at a fixed rate. It now falls back to the last successfully fetched rate first. That rate has to outlive a process restart (Render restarts and spins down idle services), so it is stored here as well as in memory. One row per currency pair; each live fetch (at most one per 5-minute cache window) replaces it. `GET /portfolio`, `GET /positions` and `GET /market/status` report which rate was used (`fx_rate_source`: `live`, `last_known` or `constant`) and its `fetched_at` (`fx_rate_as_of`). Design source: `docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md`.

**Deploy order:** not a risk. `database.ensure_fx_rate_last_good_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on first use, the same pattern as `chat_answer_ratings` (DS-35). Reads and writes are fail-open: if the table cannot be read or written, the rate falls back to the in-memory copy and then the constant, and no request fails.

### Up Migration (v2.65 → v2.66)

```sql
CREATE TABLE IF NOT EXISTS fx_rate_last_good (
    pair       VARCHAR(10) PRIMARY KEY,
    rate       NUMERIC(12, 6) NOT NULL,
    fetched_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_fx_rate_last_good_rate CHECK (rate > 0)
);
```

| Column | Meaning |
|--------|---------|
| `pair` | Currency pair, `GBPUSD` (the only pair the app fetches) |
| `rate` | The last successfully fetched rate (USD per GBP) |
| `fetched_at` | When that rate was fetched (UTC) |

### Down Migration (v2.66 → v2.65)

```sql
DROP TABLE IF EXISTS fx_rate_last_good;
```

Only the stored rate is lost. Until the next live fetch, a failed fetch falls back to the 1.27 constant, as before v2.66. No other table references this one.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'fx_rate_last_good'
ORDER BY ordinal_position;

SELECT pair, rate, fetched_at FROM fx_rate_last_good;
```

Expect 3 rows (`pair`, `rate`, `fetched_at`), none nullable, and, once the app has fetched a live rate, one `GBPUSD` row with a recent `fetched_at`.

**Sign-off:**
- Data Model & Domain Schema Owner: new, self-contained single-row-per-pair table, reversible, created at runtime by an idempotent ensure-function; no existing table touched, no backfill (no historical rate is stored anywhere to backfill from). Live Confirmation recorded below for staging and production, 2026-10-30 (`BLG-OPS-203`).
- **Live Confirmation — staging:** confirmed 2026-10-30 by the execution session, read-only (`default_transaction_read_only = on`), with the user's permission, after EPIC-01 deployed (merge commit `48eab523`). Columns: `pair` character varying, `rate` numeric, `fetched_at` timestamp with time zone, all `is_nullable = NO`. One row: `GBPUSD`, `1.341000`, `fetched_at` 2026-10-30 08:16:33+00 (about 2 minutes before the query).
- **Live Confirmation — production:** confirmed 2026-10-30 by the user (acting for the Data Model & Domain Schema Owner), Supabase SQL editor. Columns identical to staging, all `is_nullable = NO`. One row: `GBPUSD`, `1.341000`, `fetched_at` 2026-10-30 08:15:42+00.

---

## DS-38 — Re-apply NOT NULL on positions.portfolio_id and positions.total_cost (v2.67, 2026-11-05)

**Story:** ST-35 (EPIC-06, v9.15) — `BLG-SPEC-196` (from §Drift Detector Triage row 3). Delegation `DEL-20261105-02`.

**Rationale:** both columns are `NOT NULL` in the §2 `CREATE TABLE` and the Fields table, but `information_schema` reported them nullable on live staging at 2026-10-13. The intent was never changed: every position belongs to a portfolio, and `total_cost` is the GBP cost basis that P&L, exits and the tax-year report read. This re-applies the documented constraint, following DS-23.

**Backward compatibility:** no application change required. `database.create_position()` always passes `portfolio_id` and `total_cost`, and every seed that inserts into `positions` (`scripts/seeds/seed_portfolio_trades.sql`, `backend/test_data/seed_chart_test_data.sql`) names both columns (checked 2026-11-05).

**RISK (no live DB write access in this execution environment):** the sandbox `DATABASE_URL` is `readonly_staging`. The Up Migration is run by the Data Model & Domain Schema Owner directly, staging first, production after the EPIC-06 merge (production confirmation is post-merge, tracked by `BLG-SPEC-217`).

### Pre-check (must return 0 / 0 in each environment before applying)

```sql
SELECT COUNT(*) FILTER (WHERE portfolio_id IS NULL) AS null_portfolio_id_rows,
       COUNT(*) FILTER (WHERE total_cost IS NULL)   AS null_total_cost_rows
FROM positions;
```

If either count is non-zero, **do not apply** in that environment and do not backfill a guessed value. List the rows (`SELECT id, ticker, status, entry_date, portfolio_id, total_cost FROM positions WHERE portfolio_id IS NULL OR total_cost IS NULL;`) and record their origin and a per-row backfill decision here first. Even if the pre-check is skipped, `SET NOT NULL` fails atomically and changes nothing when a NULL row exists.

### Up Migration (v2.66 → v2.67)

```sql
BEGIN;
ALTER TABLE positions ALTER COLUMN portfolio_id SET NOT NULL;
ALTER TABLE positions ALTER COLUMN total_cost SET NOT NULL;
COMMIT;
```

Validates every row under an `ACCESS EXCLUSIVE` lock; `positions` is small, so this is near-instant. No data is rewritten.

### Down Migration (v2.67 → v2.66)

```sql
BEGIN;
ALTER TABLE positions ALTER COLUMN portfolio_id DROP NOT NULL;
ALTER TABLE positions ALTER COLUMN total_cost DROP NOT NULL;
COMMIT;
```

### Verification

```sql
SELECT column_name, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name IN ('portfolio_id', 'total_cost')
ORDER BY column_name;
```

Expect 2 rows, both `is_nullable = NO`.

**Live Confirmation:**

| Environment | Pre-check (null_portfolio_id_rows / null_total_cost_rows) | Before | After |
|---|---|---|---|
| Staging | 0 / 0 | `portfolio_id` `is_nullable = YES`, `total_cost` `is_nullable = YES` | `portfolio_id` `is_nullable = NO`, `total_cost` `is_nullable = NO` |
| Production | 0 / 0 | `portfolio_id` `is_nullable = YES`, `total_cost` `is_nullable = YES` | `portfolio_id` `is_nullable = NO`, `total_cost` `is_nullable = NO` |

**Sign-off:**
- **Live Confirmation — staging, applied 2026-11-05:** pre-check, Verification (before), Up Migration and Verification (after) run by the user (human, with live write access, acting for the Data Model & Domain Schema Owner) in the Supabase SQL editor; outputs pasted into the session and recorded above. `DEL-20261105-02` unblocked in-session for staging.
- **Drift check (staging, 2026-11-05):** `scripts/check_data_model_drift.py docs/specs/data_model.md`, run by the execution session read-only (`default_transaction_read_only = on`) with the user's permission, exit 0, reports no nullable mismatch on any table, so neither column is flagged. Its remaining index and CHECK findings are the ones in §Drift Detector Triage (DS-17's index on staging is ST-36).
- **Live Confirmation — production, applied 2026-11-05:** after the EPIC-06 merge (PR #2193, merge commit `54c2895a`), the same four steps were run by the user (human, with live write access, acting for the Data Model & Domain Schema Owner) in the Supabase SQL editor; outputs pasted into the session and recorded above. This meets `BLG-SPEC-217`'s acceptance criterion. **DS-38 is confirmed live on staging and production as of 2026-11-05.**

---

## DS-39 — Add momentum_signal_runs (v2.68, 2026-11-05)

**Story:** ST-30 and ST-32 (EPIC-05, v9.15) — `BLG-OPS-190`, `BLG-OPS-192`.

**Rationale:** the month-end rebalance job (`POST /signals/rebalance-exit`, `strategy_rules.md` §8.4) ranks open positions against today's momentum signal run. Until v2.68 it read that ranking from the signal rows dated today, because `generate_momentum_signals` stored no record that a run had finished. Two cases could not be told apart. A run that found no qualifying tickers wrote no rows, so the job returned a false 503 and made none of the §8.4 recommendations the empty ranking implies (`BLG-OPS-192`). A run that failed part way could leave some rows, so the job ranked on an incomplete run without warning (`BLG-OPS-190`). Each completed run with the §8.4 settings now writes one row here, after its signals are saved, listing the tickers it ranked (possibly none). The rebalance job reads the latest row for today: none means the run is missing (503, unchanged); an empty list is an empty ranking.

**Which runs write a marker (v2.85, BLG-BE-207):** only runs with the `strategy_rules.md` §8.4 settings (252-day lookback, top 5, 200-day average). A run with other settings saves its signals and leaves the stored ranking as it was.

**Deploy order:** not a risk. `database.ensure_momentum_signal_runs_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on first use, the same pattern as `fx_rate_last_good` (DS-37). The first momentum run after deploy writes the first row. A month-end that falls between deploy and that run returns 503 (no marker yet), the same as a missing run before v2.68. The marker write is fail-safe: if it fails, the error is logged and the run still returns; the rebalance job then reports the run as missing (a false alert, never a ranking built from an incomplete run).

### Up Migration (v2.67 → v2.68)

```sql
CREATE TABLE IF NOT EXISTS momentum_signal_runs (
    id             SERIAL PRIMARY KEY,
    portfolio_id   UUID NOT NULL,
    run_date       DATE NOT NULL,
    completed_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    tickers_ranked JSONB NOT NULL DEFAULT '[]',
    ranked_count   INTEGER NOT NULL DEFAULT 0,
    CONSTRAINT ck_momentum_signal_runs_count CHECK (ranked_count >= 0)
);

CREATE INDEX IF NOT EXISTS idx_momentum_signal_runs_portfolio_date
ON momentum_signal_runs (portfolio_id, run_date DESC, completed_at DESC);
```

| Column | Meaning |
|--------|---------|
| `id` | Row key |
| `portfolio_id` | The portfolio the run generated signals for (`portfolios.id`; no foreign key constraint) |
| `run_date` | The run's `signal_date`, the date its signals are stamped with |
| `completed_at` | When the run finished saving its signals (UTC) |
| `tickers_ranked` | JSON array of the tickers the run ranked, the tickers of the signals it saved. `[]` when none qualified |
| `ranked_count` | Length of `tickers_ranked` |

One row per completed run with the §8.4 settings (above); a day with two runs (for example a manual `POST /signals/generate` after the scheduled one) has two rows, and the latest `completed_at` wins. Rows are not pruned: one or two rows per weekday is well under 1,000 a year.

### Down Migration (v2.68 → v2.67)

```sql
DROP TABLE IF EXISTS momentum_signal_runs;
```

The rebalance job then has no ranking source and returns 503 on every month-end until the code is rolled back to v2.67's signal-row ranking. Roll back the code first. No other table references this one.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'momentum_signal_runs'
ORDER BY ordinal_position;

SELECT indexname FROM pg_indexes WHERE tablename = 'momentum_signal_runs';

SELECT run_date, completed_at, ranked_count, tickers_ranked
FROM momentum_signal_runs ORDER BY completed_at DESC LIMIT 3;
```

Expect 6 columns, none nullable; `idx_momentum_signal_runs_portfolio_date` and the primary-key index; and, after the first weekday `daily-snapshot.yml` run following deploy, one row for that day whose `tickers_ranked` matches the tickers of that day's signals.

**Sign-off:**
- Data Model & Domain Schema Owner: new, self-contained append-only table, reversible, created at runtime by an idempotent ensure-function; no existing table touched, no backfill (no earlier run completion is recorded anywhere to backfill from). Live Confirmation on staging and production is post-merge (the table is created on first use after deploy), tracked by `BLG-OPS-212`.
- **Live Confirmation — production, read 2026-12-22 and 2026-12-23 (ST-22, v9.21):** 6 columns, none nullable, with the names and types above; `idx_momentum_signal_runs_portfolio_date` and `momentum_signal_runs_pkey` present; the row for 2026-12-04 ranks MRNA, CRL, PAYC, EPAM and PANW, the tickers of that day's signals. Read-only queries through the Supabase MCP connection, with the user's approval. The `evaluated_month_end` column and its unique index (`BLG-BE-251`) are added on the first momentum run after 2026-12-23's deploy, so they were not there yet.
- **Live Confirmation — staging: open.** Staging has no `momentum_signal_runs` table: `daily-snapshot.yml` runs on production only, so no momentum run has created it. Tracked by `BLG-OPS-212`.

### Addendum — `evaluated_month_end` (v2.79, 2026-12-23, BLG-BE-251)

The month-end job sets this, on the run whose ranking it used, to the month-end it evaluated. NULL means the run was not used for one. The unique index allows one evaluation per portfolio and month-end, so a late job can catch up a missed month-end and a later run cannot evaluate it twice. When one run supplies two month-ends (UK and US last sessions differ; ST-45, v9.21), the job adds a copy of the run's row for the second, because a row holds one.

```sql
-- Up (v2.78 → v2.79); run by ensure_momentum_signal_runs_table() on first use
ALTER TABLE momentum_signal_runs ADD COLUMN IF NOT EXISTS evaluated_month_end DATE;
CREATE UNIQUE INDEX IF NOT EXISTS uq_momentum_signal_runs_month_end
ON momentum_signal_runs (portfolio_id, evaluated_month_end);
-- Down (v2.79 → v2.78); roll back the code first
ALTER TABLE momentum_signal_runs DROP COLUMN IF EXISTS evaluated_month_end;
```

**Verification:** the DS-39 column query then returns 7 columns, of which only `evaluated_month_end` is nullable, and the index query also returns `uq_momentum_signal_runs_month_end`. Existing rows are not backfilled: no past month-end is within the 7-day catch-up window at deploy.

### Addendum — `markets_measured` and `evaluated_market` (v2.91, 2026-12-29, ST-41, BLG-BE-261)

A run whose SPY or FTSE download failed used to look the same as a risk-off market with nothing to rank, so the month-end job could recommend exiting every holding in that market. `markets_measured` lists the markets whose regime the run measured (`US`, `UK`; empty when neither was). A run supplies a ranking only to those markets. NULL, on rows written before v2.91, counts as both.

`evaluated_market` is the market that `evaluated_month_end` was evaluated for, so one market can be evaluated while the other waits for a later run. NULL with a month-end set, on older rows, means both. A run that supplies both markets has a second row, a copy, for the second. This replaces the one-evaluation-per-month-end index above.

```sql
-- Up (v2.90 → v2.91); run by ensure_momentum_signal_runs_table() on first use
ALTER TABLE momentum_signal_runs
ADD COLUMN IF NOT EXISTS markets_measured TEXT[],
ADD COLUMN IF NOT EXISTS evaluated_market VARCHAR(10);
CREATE UNIQUE INDEX IF NOT EXISTS uq_momentum_signal_runs_month_end_market
ON momentum_signal_runs (portfolio_id, evaluated_month_end, (COALESCE(evaluated_market, '')));
DROP INDEX IF EXISTS uq_momentum_signal_runs_month_end;
-- Down (v2.91 → v2.90); roll back the code first
DELETE FROM momentum_signal_runs a USING momentum_signal_runs b
WHERE a.portfolio_id = b.portfolio_id AND a.evaluated_month_end = b.evaluated_month_end AND a.id > b.id;
DROP INDEX IF EXISTS uq_momentum_signal_runs_month_end_market;
ALTER TABLE momentum_signal_runs DROP COLUMN IF EXISTS markets_measured, DROP COLUMN IF EXISTS evaluated_market;
CREATE UNIQUE INDEX IF NOT EXISTS uq_momentum_signal_runs_month_end
ON momentum_signal_runs (portfolio_id, evaluated_month_end);
```

The Down Migration first deletes the copies, because the old index allows one row per month-end. A month-end evaluated for one market only then counts as evaluated for both.

**Verification:** the DS-39 column query returns 9 columns, of which `evaluated_month_end`, `markets_measured` and `evaluated_market` are nullable, and the index query returns `uq_momentum_signal_runs_month_end_market` and not `uq_momentum_signal_runs_month_end`. Existing rows are not backfilled.

---

## DS-40 — Add stop_last_moved_date and previous_stop to positions (v2.69, 2026-11-12)

**Story:** ST-09 (EPIC-04, v9.17) — `BLG-BE-205`.

**Rationale:** `GET /positions` did not record when a position's stop last moved. `stop_calculated_at` is stamped on every recompute, whether or not the stop changed, and by both the on-load and nightly paths. The Dashboard Today list's Stops moved group (`dashboard.md` §1B, TL-09/TL-10) needs the date a stop was last raised and the stop before that move. Both recompute paths, `analyze_positions()` (`GET /positions/analyze`) and `run_nightly_trailing_stop_update()`, write both columns in the same update as the new `current_stop`, through `record_stop_move()`, and only when the value stored is above a non-null stored stop (`stop_to_store(new, stored) > stored`, the §7.3 ratchet raising it). The date is the UTC date of that recompute. A move is recorded only when the rise shows at 2 dp (`round(stored, 2) > round(previous, 2)`). When a stop is raised more than once on the same UTC day (for example the 16:00 snapshot and then the 22:30 nightly run), the date stays that day and `previous_stop` keeps the stop from before the day's first raise, so it shows the day's whole move (80 → 85 → 90 records `previous_stop` = 80). An unchanged stop, a NULL stored stop's first write, an in-grace position and a skipped position leave both columns as they were. The sealed scope named the nightly job only; the on-load path was added by ruling 2026-11-13, the user acting as Head of Specs Team and Data Model & Domain Schema Owner, because `daily-snapshot.yml` calls `GET /positions/analyze` at 16:00 UTC on weekdays and that call usually raises a stop before the 22:30 nightly run, which would then record nothing. If the columns cannot be added, both paths still ratchet stops and record no move.

**Deploy order:** not a risk. `database.ensure_stop_last_moved_columns()` runs the Up Migration's `ADD COLUMN IF NOT EXISTS` statements at startup (`main.py` `on_startup`), the same pattern as `last_reviewed_at`. Both columns are nullable with no default, so adding them rewrites no rows. Applying the migration ahead of deploy, staging first, is the planned Human-Delegation deploy step (sprint backlog ST-09 notes, RISK-03); if they cannot be added, `stop_move_columns_ready()` reports it and both recompute paths ratchet stops without recording moves, so nothing fails, but the Stops moved group stays empty until the Verification query passes.

### Up Migration (v2.68 → v2.69)

```sql
ALTER TABLE positions ADD COLUMN IF NOT EXISTS stop_last_moved_date DATE;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS previous_stop DECIMAL(10, 4);
```

Additive and nullable, with no default and no backfill. No earlier move is recorded, so each position gets its first values on its next move. `previous_stop` uses `current_stop`'s type, so the stored stop is kept to the same precision.

### Down Migration (v2.69 → v2.68)

```sql
ALTER TABLE positions DROP COLUMN IF EXISTS previous_stop;
ALTER TABLE positions DROP COLUMN IF EXISTS stop_last_moved_date;
```

Roll back the code first: v2.69's nightly job writes both columns when a stop moves, and the startup ensure-function would re-add them.

### Verification

```sql
SELECT column_name, data_type, numeric_precision, numeric_scale, is_nullable
FROM information_schema.columns
WHERE table_name = 'positions' AND column_name IN ('stop_last_moved_date', 'previous_stop')
ORDER BY column_name;
```

Expect 2 rows: `previous_stop`, `numeric`, `10`, `4`, `YES`; `stop_last_moved_date`, `date`, null, null, `YES`.

**Sign-off:**
- Data Model & Domain Schema Owner: additive, nullable and reversible; added at runtime by an idempotent ensure-function; no backfill. Recording on the on-load path as well as the nightly job: ruling 2026-11-13 (the user acting in this role and as Head of Specs Team, in session). Live Confirmation on staging and production is the Human-Delegation deploy step (Infrastructure & Operations Owner, RISK-03).
- **Live Confirmation — staging, applied 2026-11-13:** Up Migration returned "Success. No rows returned". Verification: `previous_stop`, `numeric`, `10`, `4`, `YES`; `stop_last_moved_date`, `date`, null, null, `YES` (2 rows, as expected). Supplied in-session by the user (human, with live write access, acting for the Data Model & Domain Schema Owner and Infrastructure & Operations Owner) after the EPIC-04 merge (PR #2257, merge commit `71e86455`).
- **Live Confirmation — production, applied 2026-11-13:** Up Migration returned "Success. No rows returned". Verification: `previous_stop`, `numeric`, `10`, `4`, `YES`; `stop_last_moved_date`, `date`, null, null, `YES` (2 rows), identical to staging. Supplied in-session by the user (same roles as staging). **DS-40 is confirmed live on staging and production as of 2026-11-13** (RISK-03 closed for ST-09).

---

## DS-41 — Close active trade plans whose linked position is closed (v2.70, 2026-11-13)

**Story:** ST-11 (EPIC-05, v9.17) — `BLG-BE-211`.

**Rationale:** §Trade Plan Lifecycle says a plan moves `active` → `closed` when its linked position closes, but before v9.17 no code path wrote `closed`, so every plan linked to a closed position stayed `active`. The Trade Plans list showed them as Active, and `pnl_reconciliation_service.py` raised `trade_history_plan_not_closed` for each fully exited trade. (Reconciliation still flags a partial exit's `trade_history` row while its plan correctly stays `active`, and a plan whose closed trade predates `trade_history.position_id` (BLG-TECH-07) as `closed_plan_no_trade_history`. Both are reconciliation-rule gaps, not lifecycle ones, tracked by BLG-BE-219.) From v9.17 the full-exit path of `POST /positions/{position_id}/exit` closes the linked `active` plan (`position_endpoints.md` v2.22.0, Side effects). This entry is the one-off data backfill for the plans left behind. No schema change.

**Deploy order:** not a risk. `database.backfill_closed_position_trade_plans()` runs the Up Migration at startup (`main.py` `on_startup`), after the DS-12 and DS-21 constraint ensure-functions, and logs `backfill_closed_position_trade_plans: closed N trade plan(s)`. It is idempotent: a second run matches no rows, so every later startup logs 0. The first startup's N on staging, then production, is the deploy-time row count (sprint backlog ST-11 notes, RISK-03; tracked post-merge by `BLG-BE-211`).

### Up Migration (v2.69 → v2.70)

```sql
UPDATE trade_plans tp
SET status = 'closed', updated_at = NOW()
FROM positions p
WHERE tp.position_id = p.id
  AND tp.portfolio_id = p.portfolio_id
  AND tp.status = 'active'
  AND p.status = 'closed'
RETURNING tp.id;
```

In the same statement and transaction (a CTE: `INSERT INTO trade_plan_audit_log ... SELECT ... FROM` the UPDATE's `RETURNING`), for each returned ID one `trade_plan_audit_log` row: `source = 'backfill-st11'`, `field = 'status'`, `before_value = 'active'`, `after_value = 'closed'`. Only `active` plans change; `abandoned`, `closed` and pre-entry statuses are left as they are. A plan whose `position_id` points at a position in another portfolio is not matched.

### Down Migration (v2.70 → v2.69)

```sql
UPDATE trade_plans
SET status = 'active', updated_at = NOW()
WHERE id IN (
  SELECT trade_plan_id FROM trade_plan_audit_log
  WHERE source = 'backfill-st11' AND field = 'status'
);
```

Roll back the code first: v2.70's startup backfill would close the plans again, and its exit path closes plans on every full exit. Reopening the plans restores the pre-v9.17 state, which `pnl_reconciliation_service.py` reports as `trade_history_plan_not_closed`.

### Verification

```sql
SELECT COUNT(*) AS active_plans_on_closed_positions
FROM trade_plans tp
JOIN positions p ON p.id = tp.position_id AND p.portfolio_id = tp.portfolio_id
WHERE tp.status = 'active' AND p.status = 'closed';

SELECT COUNT(*) AS backfilled FROM trade_plan_audit_log WHERE source = 'backfill-st11';
```

Expect `active_plans_on_closed_positions` = 0 after the first startup, and `backfilled` = the N that startup logged.

**Sign-off:**
- Data Model & Domain Schema Owner: data-only, idempotent and reversible through its audit rows; no schema change. Tested against a real Postgres in `tests/test_trade_plan_close_on_exit.py` (CI Phase B). Live Confirmation on staging and production (the first startup's logged N and the Verification query) is the post-merge deploy step tracked by `BLG-BE-211` (Infrastructure & Operations Owner, RISK-03).
- **Live Confirmation — production, applied 2026-11-16:** the first startup after the EPIC-05 merge (PR #2260, merge commit `cb65bb12`, Render service `trading-assistant-api-c0f9`) logged `backfill_closed_position_trade_plans: closed 3 trade plan(s)` at 2026-11-16T09:07:12Z, and startup completed. Verification: `active_plans_on_closed_positions` = 0; `backfilled` = 3, which equals the logged N. Supplied in session by the user (human, with production access, acting for the Data Model & Domain Schema Owner and the Infrastructure & Operations Owner).
- **Live Confirmation — staging, applied 2026-11-16:** the first startup after `cb65bb12` (Render service `trading-assistant-api-staging`) logged `backfill_closed_position_trade_plans: closed 0 trade plan(s)` at 2026-11-16T09:07:38Z, and startup completed. Staging had no `active` plan on a closed position. The backfill's UPDATE uses the same condition as the first Verification query, so at that moment `active_plans_on_closed_positions` = 0. The Verification audit query, run on staging by the user, returned `backfilled` = 0 (no `backfill-st11` rows; MIN/MAX `changed_at` null). Supplied in session by the user (same roles as production). **DS-41 is confirmed live on staging and production as of 2026-11-16** (RISK-03 closed for ST-11).

---

## DS-42 — Add position_split_adjustments (v2.72, 2026-11-23)

**Story:** ST-27 (EPIC-05, v9.18) — `BLG-BE-223`. Rule: `strategy_rules.md` §9.1 (v1.28). Display: `positions.md` §Split Detected State. Contract: `position_endpoints.md` v2.23.0.

**Rationale:** a stock split on a held ticker left the stored entry and stop in pre-split units against a post-split price, so a 2:1 split read as a stop breach. §9.1 records a split as an adjustment row against the position, not as an edit of its entry fields, so the original entry stays auditable.

**Deploy order:** not a risk. `database.ensure_position_split_adjustments_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on first use (the same lazy pattern as `position_state_history`). Every reader is fail-open: if the table cannot be read, positions are returned unadjusted. Applying the migration on production at deploy is a Human-Delegation deploy step (Infrastructure & Operations Owner), not an acceptance criterion (`sprint_backlog.md` ST-27 Notes).

### Up Migration (v2.71 → v2.72)

```sql
CREATE TABLE IF NOT EXISTS position_split_adjustments (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    position_id        UUID NOT NULL REFERENCES positions(id) ON DELETE CASCADE,
    ratio              NUMERIC(12,6) NOT NULL CHECK (ratio > 0),
    effective_date     DATE NOT NULL,
    source             VARCHAR(20) NOT NULL,
    detected_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    confirmed_at       TIMESTAMPTZ,
    shares_before      NUMERIC(14,4),
    shares_after       NUMERIC(14,4),
    UNIQUE (position_id, effective_date)
);
CREATE INDEX IF NOT EXISTS idx_position_split_adjustments_position_id
    ON position_split_adjustments(position_id);
```

| Column | Meaning |
|--------|---------|
| `ratio` | New shares per old share: 2:1 is `2`, a 1:10 reverse split is `0.1` |
| `effective_date` | The provider's split date, after the position's entry date (a split on the entry date is ignored). One row per position and date |
| `source` | Where the split was read: `yahoo` (Yahoo Finance chart split events) |
| `detected_at` | When the nightly run recorded it |
| `confirmed_at` | NULL while pending; set when the user confirms (`POST /positions/{position_id}/split-adjustment/confirm`) |
| `shares_before`, `shares_after` | The position's share count before and after this split, written at confirmation. Equal to quantity and quantity × ratio unless the user entered an odd-lot count |

**How readers apply it:** `get_positions()`, `get_position_by_id()`, `search_positions_by_tags()`, `get_open_positions_for_correlation()` and the two raw reads in `main.py` (`GET /positions/grace-period-alerts`, `GET /positions/{position_id}/stop-trail`) apply the position's **confirmed** rows on read (`database.apply_split_adjustments`, arithmetic in `utils/split_adjustments.py`): `entry_price`, `fill_price`, `user_fill_price` and `initial_stop` ÷ the product of ratios; `shares` × the product of `shares_after / shares_before`; `total_cost` less fees × (shares factor ÷ price factor), which is 1 unless an odd-lot count was entered. The stored columns are not edited. On confirmation the live fields `current_stop`, `previous_stop`, `atr` and `current_price` (none written while pending) are divided by the ratio in the same transaction, so the §7.3 ratchet continues in post-split units. A partial exit after a confirmed split writes its remainder back in stored units (`stored_units_for_split`). A **pending** row is not applied; value and P&L use the live price × ratio (pre-split units, `valuation_price`); the lifecycle state is not recomputed; and the position gets no stop alert, no exit recommendation (§8.1, §8.2, §8.4 paths), no stop or ATR recalculation, and an exit is refused (`409`).

### Down Migration (v2.72 → v2.71)

```sql
DROP TABLE IF EXISTS position_split_adjustments;
```

Roll back the code first: v2.72's readers would recreate the table. Dropping it removes every confirmation, so a confirmed position reverts to its stored, pre-split figures.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'position_split_adjustments'
ORDER BY ordinal_position;

SELECT COUNT(*) AS pending FROM position_split_adjustments WHERE confirmed_at IS NULL;
```

Expect 9 columns (`id` … `shares_after`; `confirmed_at`, `shares_before`, `shares_after` nullable). `pending` is 0 until the first split is detected.

**Sign-off:**
- Data Model & Domain Schema Owner: additive table, reversible, created at runtime by an idempotent ensure-function; no backfill; entry fields unchanged by design (§9.1 "original entry fields stay stored"). Pending agent-mediated review at the EPIC-05 DoQ.
- **Live Confirmation — staging and production:** pending, Human-Delegation deploy step (Infrastructure & Operations Owner).

---

## DS-43 — Add loop_events (v2.73, 2026-11-27)

**Story:** ST-17 (EPIC-03, v9.18) — `BLG-FEAT-103`. Definitions: `metrics_definitions.md` §Core Loop Metrics (v1.38.0). Contract: `digest_endpoints.md` v0.8 (`POST /digest/events`, `GET /digest/weekly` `loop`). Display: `weekly_digest.md` §2 This Week's Loop.

**Rationale:** two steps of the core loop leave no record in any existing table: opening the Weekly Digest and acting on a Today list row. This table records only those two events, so the Weekly Digest can count this week's reviews. There is no other page-view tracking.

**Deploy order:** not a risk. `database.ensure_loop_events_table()` runs the Up Migration's `CREATE TABLE IF NOT EXISTS` on the first `POST /digest/events` per process. Until the table exists, `GET /digest/weekly` returns `loop.reviews: null` and its other fields are unaffected (the failed query is rolled back). The production migration at deploy is a Human-Delegation step (Infrastructure & Operations Owner), not an AC.

### Up Migration (v2.72 → v2.73)

```sql
CREATE TABLE IF NOT EXISTS loop_events (
    id          BIGSERIAL PRIMARY KEY,
    event_type  VARCHAR(40) NOT NULL
                CHECK (event_type IN ('weekly_digest_opened', 'due_today_action')),
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_loop_events_type_created
    ON loop_events (event_type, created_at);
```

| Column | Meaning |
|--------|---------|
| `event_type` | `weekly_digest_opened`: one Weekly Digest page load (written once on mount, not on a refetch or Refresh). `due_today_action`: one click on a Today list link (recorded for analysis, not counted on the page) |
| `created_at` | When the event was written (UTC). `reviews` counts distinct UTC dates of `weekly_digest_opened` rows in the current ISO week |

No user, page or context columns: the app is single-user and nothing beyond the event and its time is needed.

### Down Migration (v2.73 → v2.72)

```sql
DROP TABLE IF EXISTS loop_events;
```

Roll back the code first: v2.73's `POST /digest/events` would recreate the table. Dropping it loses the recorded events; `loop.reviews` reads `null` until the table returns.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'loop_events'
ORDER BY ordinal_position;

SELECT event_type, COUNT(*) FROM loop_events GROUP BY event_type;
```

Expect 3 columns (`id`, `event_type`, `created_at`; none nullable). Counts are 0 until the first page load or Today list click after deploy.

**Sign-off:**
- Data Model & Domain Schema Owner: additive table, reversible, created at runtime by an idempotent ensure-function; no backfill; no existing table changed. Pending agent-mediated review at the EPIC-03 DoQ.
- **Live Confirmation — staging and production:** pending, Human-Delegation deploy step (Infrastructure & Operations Owner).

---

## DS-44 — Add idempotency_key to trade_history (v2.74, 2026-12-15)

**Story:** ST-21 (EPIC-03, v9.19) — `BLG-BE-228`. Cause record: `docs/ops/intc_duplicate_trade_history_20261215.md`. Contract: `position_endpoints.md` v2.26.0 (`POST /positions/{position_id}/exit` `idempotency_key`, `already_recorded`).

**Rationale:** two exit requests for the INTC position, 1.26 s apart on 2026-09-22, both read it as open and both wrote a trade row. The exit now writes the trade row, the position and cash in one transaction that locks the portfolio and position rows (`database.exit_transaction()`), so a second full exit sees the position closed. That alone would still allow a double-submitted *partial* exit, because the position stays open. The Exit dialog therefore sends one key per open, stored here and unique, so a repeat is recorded once. Two genuine partial exits at the same price and date come from separate opens, with different keys, so no unique rule on the exit's own fields was used (it would reject them). The generic `idempotency_keys` table (§Idempotency Keys Table) was not used: it checks and stores the key in separate transactions around the work, so it cannot stop two overlapping requests.

**Lock order:** an exit locks the portfolio row, then the position row, and re-checks the position's stored `shares`, `total_cost` and `fees_paid` and its confirmed and pending `position_split_adjustments` counts (DS-42). `create_pending_split_adjustment()` and `confirm_split_adjustment()` take the same position row lock first (no portfolio lock), so a split cannot be detected or confirmed between an exit's check and its commit.

**Deploy order:** not a risk. `database.ensure_trade_history_idempotency_key_column()` runs the Up Migration on the first keyed exit per process. A keyed exit before the column exists still runs under the lock, without its key, if the column cannot be added. The production migration at deploy is a Human-Delegation step (Infrastructure & Operations Owner), not an AC.

### Up Migration (v2.73 → v2.74)

```sql
ALTER TABLE trade_history ADD COLUMN IF NOT EXISTS idempotency_key UUID;
CREATE UNIQUE INDEX IF NOT EXISTS uq_trade_history_idempotency_key
    ON trade_history (idempotency_key);
```

No backfill: existing rows keep `NULL`, and NULLs do not conflict in a unique index.

**Pre-check:** none needed. The column is new, so no existing value can conflict.

### Down Migration (v2.74 → v2.73)

```sql
DROP INDEX IF EXISTS uq_trade_history_idempotency_key;
ALTER TABLE trade_history DROP COLUMN IF EXISTS idempotency_key;
```

Roll back the code first: v2.74's exit path would add the column again. Dropping it loses only the keys; trade rows are unchanged. The lock in `exit_transaction()` needs no schema and stays.

### Verification

```sql
SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_name = 'trade_history' AND column_name = 'idempotency_key';

SELECT indexname, indexdef FROM pg_indexes
WHERE tablename = 'trade_history' AND indexname = 'uq_trade_history_idempotency_key';

SELECT position_id, exit_date, exit_price, shares, COUNT(*)
FROM trade_history
GROUP BY position_id, exit_date, exit_price, shares
HAVING COUNT(*) > 1;
```

Expect one `uuid` nullable column, one unique index, and no rows from the duplicate query once the INTC duplicate is removed (DEL-20261215-01).

**Sign-off:**
- Data Model & Domain Schema Owner: design ruled by the user, 2026-12-15 (row lock plus key, named `idempotency_key`); additive nullable column, reversible, created by an idempotent ensure-function, no backfill. Pending agent-mediated review at the EPIC-03 DoQ.
- **Live Confirmation — staging and production:** pending, Human-Delegation deploy step (Infrastructure & Operations Owner).

---

## DS-45 — split_to_confirm alert type: CHECK extensions and one-per-split index (v2.75, 2026-12-14)

**Story:** ST-32 (EPIC-05, v9.19) — `BLG-BE-231`. Contract: `alerts_endpoints.md` v0.16. Display: `notifications.md` §Split to Confirm Row, `dashboard.md` §1B, `positions.md` §Split Deep Link. Design: `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.

**Rationale:** a detected stock split pauses the position's stop until the user confirms it (`strategy_rules.md` §9.1). `detect_position_splits()` now writes one `split_to_confirm` notification when it records a new pending split. Both `alert_type` CHECKs must accept the type, and the index makes "one notice per split" a database rule, whichever detection path runs first.

**Numbering:** DS-44 is left for EPIC-03's ST-21 in this cycle (merge order EPIC-03 → EPIC-05, `sprint_backlog.md` §Merge Order). If EPIC-03 merges without a migration, this one is renumbered DS-44 (v2.74) at the merge (CLAUDE.md §8 step 2a).

**Deploy order:** not a risk. `ensure_alerts_tables()` runs at startup and applies the Up Migration idempotently (it drops and re-adds each CHECK only when the definition lacks `split_to_confirm`). Until it has run, a split notice insert fails the CHECK; the failure is logged, the split record is kept, and the next nightly run writes the notice.

### Up Migration (v2.73 → v2.75)

```sql
ALTER TABLE notifications DROP CONSTRAINT IF EXISTS notifications_alert_type_check;
ALTER TABLE notifications ADD CONSTRAINT notifications_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
    'daily_portfolio_summary', 'custom_price_alert', 'reflection_reminder', 'split_to_confirm'));
-- notification_preferences: the CHECK is found by its definition (any name), dropped and re-added:
ALTER TABLE notification_preferences ADD CONSTRAINT notification_preferences_alert_type_check CHECK (alert_type IN (
    'stop_loss_approach', 'grace_period_warning', 'market_regime_change',
    'daily_portfolio_summary', 'reflection_reminder', 'split_to_confirm'));
CREATE UNIQUE INDEX IF NOT EXISTS uq_notifications_split_to_confirm
    ON notifications ((context->>'position_id'), (context->>'effective_date'))
    WHERE alert_type = 'split_to_confirm';
```

No SQL backfill. Splits already pending at deploy get their notice from the first nightly run after deploy: `detect_position_splits()` on the nightly path writes the notice for any pending split that has none (the unique index makes it a no-op otherwise). The same pass retries a notice whose first write failed. Preference rows are backfilled `email_enabled = TRUE` on the next `GET /notifications/preferences`; until then the default (`TRUE`) applies.

### Down Migration (v2.75 → v2.73)

```sql
DROP INDEX IF EXISTS uq_notifications_split_to_confirm;
DELETE FROM notifications WHERE alert_type = 'split_to_confirm';
DELETE FROM notification_preferences WHERE alert_type = 'split_to_confirm';
-- then restore both CHECKs without 'split_to_confirm' (DS-19 shape)
```

Roll back the code first: v2.75's `ensure_alerts_tables()` would re-add the type.

### Verification

```sql
SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint
WHERE conrelid IN ('notifications'::regclass, 'notification_preferences'::regclass) AND contype = 'c'
  AND pg_get_constraintdef(oid) ILIKE '%split_to_confirm%';
SELECT indexname FROM pg_indexes WHERE indexname = 'uq_notifications_split_to_confirm';
```

Expect two constraints and one index. Run on real Postgres by `tests/test_split_to_confirm_notice_postgres.py` (from the v9.18 shape).

**Sign-off:**
- Data Model & Domain Schema Owner: additive CHECK values and an index, reversible, applied by the existing idempotent ensure-function; no existing row changes. Pending agent-mediated review at the EPIC-05 DoQ.
- **Live Confirmation — staging and production:** pending, Human-Delegation deploy step (Infrastructure & Operations Owner).

---

## DS-46 — Row-level security on every public table (v2.76, 2026-12-18)

**Story:** ST-11 (EPIC-02, v9.20) — `BLG-BE-247`. Helper: `backend/db_rls.py`. CI check: `scripts/check_backend_rls.py` (`quality_gate.yml` job `backend_rls_step`).

**Decision (Cybersecurity & Trust Lead; Data Model & Domain Schema Owner):** every table in `public` has row-level security (RLS) **on, with no policies**. Supabase serves `public` tables through its REST API under the `anon` and `authenticated` roles; with RLS on and no policies those roles get no rows and can write none. Access is only through the backend, which connects with `DATABASE_URL` as `postgres`. That role owns every table and has `rolbypassrls`, and RLS is not `FORCE`d, so the app is unaffected. A policy is added only if a table is ever served through the Supabase client API (no Supabase client or anon key is in the repo today); that would be a new DS entry. Generalises the `settings_change_log` precedent (DS-33).

**Runtime tables:** every `CREATE TABLE` the backend runs (39 at v2.76: 28 in `database.py`, 11 in 6 services) is followed, in the same function and transaction, by `enable_rls(cur, "<table>")`. The helper reads `pg_class.relrowsecurity` and runs `ALTER TABLE <table> ENABLE ROW LEVEL SECURITY` only when it is off, so a table created before this change is switched on the next time its `ensure_*` runs, and the steady state takes no `ACCESS EXCLUSIVE` lock. `scripts/check_backend_rls.py` fails CI when a backend `CREATE TABLE` has no matching step (it skips `backend/mutants/`, `backend/tests/` and `TEMP` tables).

**Migration-created tables** (`portfolios`, `positions`, `trade_history`, `cash_transactions`, `portfolio_history`, `settings`, `signals`, `tickers`, `trade_reflections`, `settings_change_log`, and any other table not created by backend code): not covered by the runtime helper or the CI check. Any new hand-applied migration that creates a table ends with `ALTER TABLE <table> ENABLE ROW LEVEL SECURITY;`, as DS-33 does. The live check below covers them.

**Read-only roles:** a role that neither owns a table nor has `rolbypassrls` reads **no rows** from it once RLS is on, with no error. Production's Supabase MCP role `supabase_read_only_user` has `rolbypassrls` (read 2026-12-18), so it is unaffected. Staging's `readonly_staging` (the engine's `DATABASE_URL`, `docs/infrastructure/staging_setup.md`) does not, so it is given `BYPASSRLS` before staging's tables are switched on. It keeps `SELECT` only; it sees exactly what it saw with RLS off. Any new read-only role needs the same, or a count read through it is wrong.

### Up Migration (v2.75 → v2.76)

No hand-applied SQL is needed for runtime tables: the deployed backend's `ensure_*` functions switch RLS on. For a database where a migration-created table has RLS off, run for each table the Verification query lists:

```sql
ALTER TABLE <table> ENABLE ROW LEVEL SECURITY;
```

### Down Migration (v2.76 → v2.75)

```sql
ALTER TABLE <table> DISABLE ROW LEVEL SECURITY;
```

Not recommended: it re-opens the table to the REST API. Roll back the code first, or `ensure_*` switches it on again.

### Verification

```sql
SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity;
```

Expect no rows. `tests/test_backend_rls_postgres.py` runs every `ensure_*` that creates a table on an empty schema and asserts `relrowsecurity = true` for each (real Postgres, CI Phase B).

**Live reads:**
- **Production, 2026-12-17:** RLS was off on 41 of 44 public tables; the user (Cybersecurity & Trust Lead) switched all 41 on by hand (`BLG-BE-247` Problem). The read-back after this backend deploys is a post-merge AC, tracked by `BLG-BE-247`.
- **Staging, 2026-12-18 (read-only, Product Owner permission in session):** the Verification query returned 39 of 41 tables with RLS off. Enabling RLS there is a separate write, run only with the user's dated go-ahead; result recorded in `qa_evidence_EPIC-02.md`.
- **Staging, 2026-12-18 (write by the owner in the Supabase SQL editor, DEL-20261218-02):** `ALTER ROLE readonly_staging BYPASSRLS`, then the Up Migration's enable loop. Re-check through `readonly_staging` at 2026-12-18T13:00:56Z: the Verification query returns no rows (41 of 41 public tables with RLS on); `readonly_staging` has `rolbypassrls` true and still reads rows (`positions`: 2).
- **Production, 2026-12-23T12:21:34Z (read-only, Supabase MCP), after v9.21's first backend deploy (`4b56029a`):** no rows; 45 of 45 public tables have RLS on. This includes `us_earnings_calendar` (DS-50), which the deployed backend created itself that day, so the runtime step works on production. `nightly_job_runs` (DS-48) did not exist yet: its first nightly job creates it through the same step.
- **Staging, 2026-12-23T12:22:20Z (read-only, owner's permission in session):** no rows; 41 of 41 public tables have RLS on.

**Sign-off:**
- Data Model & Domain Schema Owner: no column, constraint or row changes; reversible; applied idempotently by the existing `ensure_*` functions. Pending agent-mediated review at the EPIC-02 DoQ.

---

## DS-47 — Rebalance Exit added to the exit_reason CHECKs (v2.78, 2026-12-22)

**Story:** ST-28 (EPIC-05, v9.20) — `BLG-SPEC-206`. Design: `docs/design/2026-12-17__release-v9.20/rebalance-exit-reason/decision_record.md`. Metrics: `metrics_definitions.md` §Exit Condition Category v1.44.0.

**Rationale:** `strategy_rules.md` §8.4 (v1.17) defines a month-end rebalance exit, but DS-34's seven-value list had no value for it, so a rebalance exit was stored as `Manual Exit` and counted under §8.3. `Rebalance Exit` is added as the eighth allowed value, mapped to §8.4.

**How it is applied (ruling, the user as Data Model & Domain Schema Owner, 2026-12-22: startup ensure, the DS-45 pattern):** DS-34's CHECKs were applied by hand. `database.ensure_exit_reason_checks()` runs at startup. For each of `chk_positions_exit_reason` and `chk_trade_history_exit_reason` it reads `pg_get_constraintdef`; if the definition lacks any value in `backend/exit_reasons.py`, it drops the constraint and re-adds it with the full list, in one transaction. Otherwise it does nothing, so the steady state takes no lock. It sets `lock_timeout = '5s'` first: if another transaction holds either table (for example the previous instance during a deploy), the step fails, is logged, and runs again on the next start, rather than queueing an `ACCESS EXCLUSIVE` lock that would stall every later read. It never adds a CHECK to a table that has none (DS-34 governs that). No hand-applied DDL is needed on staging or production.

**Deploy order:** not a risk. Until the new code has started once, a `Rebalance Exit` cannot be submitted (the old code's select does not offer it, and the old API returns 400). Once started, the CHECK accepts it before the first request is served. If the ensure step fails, it is logged at ERROR at startup, and a `Rebalance Exit` write fails the CHECK with the existing 500 path until the next start.

### Up Migration (v2.77 → v2.78)

What `ensure_exit_reason_checks()` runs when a CHECK lacks the value (shown for `positions`; `trade_history` is the same with `chk_trade_history_exit_reason`):

```sql
BEGIN;
ALTER TABLE positions DROP CONSTRAINT chk_positions_exit_reason;
ALTER TABLE positions ADD CONSTRAINT chk_positions_exit_reason CHECK (
    exit_reason IS NULL OR exit_reason IN (
        'Stop Loss Hit', 'Trailing Stop', 'Risk-Off Signal', 'Rebalance Exit',
        'Manual Exit', 'Target Reached', 'Partial Profit Taking'));
COMMIT;
```

No backfill. Rebalance exits recorded before v9.20 cannot be told apart from other `Manual Exit` rows and stay `Manual Exit` (§8.3).

### Down Migration (v2.78 → v2.77)

```sql
BEGIN;
UPDATE positions SET exit_reason = 'Manual Exit' WHERE exit_reason = 'Rebalance Exit';
UPDATE trade_history SET exit_reason = 'Manual Exit' WHERE exit_reason = 'Rebalance Exit';
-- then restore both CHECKs to the DS-34 six-value list
COMMIT;
```

Roll back the code first: v2.78's startup step would re-add the value.

### Verification

```sql
SELECT conname, pg_get_constraintdef(oid) LIKE '%''Rebalance Exit''%' AS rebalance_ok
FROM pg_constraint
WHERE conname IN ('chk_positions_exit_reason', 'chk_trade_history_exit_reason');
```

Expect two rows, both `true`, after the first start of the v9.20 backend. `tests/test_exit_reason_checks_postgres.py` runs the step against a real PostgreSQL database with the DS-34 six-value CHECKs: it re-creates both, accepts a `Rebalance Exit` row, still rejects an unlisted value, and leaves the constraints untouched on a second run.

**Sign-off:** Data Model & Domain Schema Owner (the user, ruling 2026-12-22): applied by the startup step, no hand-applied DDL. Live confirmation on staging and production: after the v9.20 deploy, by the Verification query (read-only).

---

## Drift Detector Triage (2026-10-13, v2.60)

**Story:** ST-34 (EPIC-05, `2026-10-12__release-v9.12`), BLG-SPEC-178. Triage of the findings `scripts/check_data_model_drift.py` reported on its first run (ST-28, v9.9, 2026-10-01) beyond the 5 known divergence classes.

**Evidence (read-only, staging):** on 2026-10-13, with the user's explicit permission and the session forced read-only (`default_transaction_read_only=on`), the detector was re-run (`--json`) against this document and against the revision it first ran on (`aba5e44b`). One catalog query (`pg_indexes`, `information_schema.tables`, `pg_constraint` for 7 tables and `settings`) and one count query on `positions` were also run. Production was read once, by a human acting for the Data Model & Domain Schema Owner (DEL-20261013-03, 2026-10-13): a read-only `pg_indexes` query for finding 1 and the 5 finding-5 names that are absent on staging and not false positives.

| # | Finding | Disposition | Action |
|---|---------|-------------|--------|
| 1 | DS-17's `idx_positions_open_ticker_entry_date_unique` absent on staging | **Needs live action, staging only.** Absent on staging, because the staging reset workflow clears data but has never applied DS-17. **Present on production** (2026-10-13): `CREATE UNIQUE INDEX idx_positions_open_ticker_entry_date_unique ON public.positions USING btree (portfolio_id, ticker, entry_date) WHERE ((status)::text = 'open'::text)`, matching DS-17. | Apply to staging: BLG-SPEC-197. Production needs no action. **Applied to staging 2026-11-05 (ST-36, v9.15); see DS-17 Live Confirmation.** |
| 2 | 3 undocumented `positions` columns: `last_reviewed_at`, `risk_off_exit`, `strategy_version_at_entry` | **Documentation fix — already applied (v2.55).** All three have Fields rows. They are not orphans: each has a live writer (`PATCH /positions/{id}/mark-reviewed`; the nightly risk-off job via `update_positions_risk_off_exit()`; `get_current_strategy_version()` at entry). Staging counts on 2026-10-13 (2 rows): `last_reviewed_at` 0 non-null, `risk_off_exit` 2, `strategy_version_at_entry` 0. With only 2 rows, these counts cannot show a column is always NULL; the live writers are what rule out dropping them. | None for the columns. `risk_off_exit`'s Fields row said nullable; live is `NOT NULL DEFAULT FALSE` (`ensure_risk_off_exit_column()`), corrected in v2.60. |
| 3 | 8 `positions` nullable mismatches (Fields table NO, live YES) | **Split.** `portfolio_id` and `total_cost` have `NOT NULL` in the `CREATE TABLE` but are nullable live: **needs live action**. `created_at`, `holding_days`, `pnl`, `pnl_pct`, `status` and `updated_at` have only a `DEFAULT` in the `CREATE TABLE` and are nullable live: the Fields table was wrong, so **documentation fix**. (BLG-SPEC-178 listed `status` with the explicit-`NOT NULL` group; the `CREATE TABLE` has `DEFAULT 'open'` and a CHECK, but no `NOT NULL`.) | `portfolio_id`, `total_cost`: BLG-SPEC-196 (pre-check, migration). **Applied to staging and production 2026-11-05 as DS-38 (ST-35, v9.15).** The other 6 Fields rows corrected to YES in v2.60. Whether to add `NOT NULL` to `status`/`created_at` is a separate hardening choice, noted in BLG-SPEC-196. |
| 4 | `notifications.updated_at` documented but not live | **Documentation fix.** `alerts_service.py`'s `CREATE TABLE notifications` has never created it and no code writes it. `GET /notifications` (`alerts_endpoints.md`) does not return it. | Removed from §9's `CREATE TABLE` and Fields table in v2.60. The v1.8 → v1.9 migration block is left as historical text. |
| 5 | 10 documented index names and 1 CHECK constraint name not found live | Checked one by one below. | See below. |

**Finding 5, name by name.** The detector, re-run against the original revision `aba5e44b`, now reports 8 of the 11 names missing. The same 8 are reported against this document. The other 3 are present live today, most likely created since 2026-10-01 by a backend `ensure_*` path. The v9.9 run did not record its 11 names, so these 3 cannot be identified. Every documented name other than the 8 below is confirmed present by the detector.

| Name | Live state (staging) | Production (2026-10-13) | Disposition |
|------|----------------------|-------------------------|-------------|
| `idx_positions_open_ticker_entry_date_unique` | Absent | Present, DS-17 definition | Needs live action on staging only: finding 1 above (BLG-SPEC-197). |
| `idx_trade_plans_ticker` | Absent. `idx_trade_plans_ticker_upper` is present. | Not queried (false positive) | **False positive.** The name appears only in the v2.21 → v2.22 migration's "Reversible:" rollback block. The detector reads rollback SQL: BLG-QA-223. |
| `idx_portfolio_history_portfolio` | Absent. The `UNIQUE (portfolio_id, snapshot_date)` index leads on `portfolio_id`. | Absent | **Documentation fix.** No index is missing in effect. Note added under §5; it also records that live `idx_portfolio_history_date` is `(portfolio_id, snapshot_date DESC)`. |
| `idx_trade_reflections_trade` | Absent. `trade_reflections_trade_id_key` (UNIQUE `trade_id`) is present. | Absent | **Documentation fix.** Redundant with the unique index. Note added; the live unique constraint name differs from the documented `uq_trade_reflections_trade`. |
| `settings_risk_percent_check` | Present as `settings_default_risk_percent_check`, same definition | Not queried (name-only) | **Documentation fix (name only).** Note added under §6. |
| `idx_position_audit_log_position_id` | Table `position_audit_log` does not exist on staging | Absent (table not checked) | **Matches known pattern.** The table and index are created together on first use by `database.py`'s `ensure_*` function (`CREATE ... IF NOT EXISTS`). Absent until that path runs. |
| `idx_sector_regime_history_portfolio_date` | Table `sector_regime_history` does not exist on staging | Present, `(portfolio_id, snapshot_date DESC)` | **Matches known pattern.** Same lazy `ensure_*` creation. |
| `idx_trade_plan_audit_log_trade_plan_id` | Table `trade_plan_audit_log` does not exist on staging | Present, `(trade_plan_id)` | **Matches known pattern.** Same lazy `ensure_*` creation. |

**Production read-back:** on production, the two lazily created indexes whose tables exist there are present, which confirms the pattern. `idx_position_audit_log_position_id` is also absent on production; whether its table exists there was not queried, and the pattern accounts for either case. The `portfolio_history` and `trade_reflections` indexes are absent on production too, so the documentation-fix dispositions hold in both environments.

**Sign-off:**
- Data Model & Domain Schema Owner: production `pg_indexes` read supplied in-session on 2026-10-13 (DEL-20261013-03, Human-Delegation, unblocked in-session). Triage review recorded in `qa_evidence_EPIC-05.md`.

### Addendum — first live default comparison (2026-12-22, v2.77)

**Story:** ST-24 (EPIC-04, `2026-12-17__release-v9.20`), BLG-SPEC-208. **Runs (read-only, with the user's permission):** staging through the script (`docs/ops/data_model_drift_runs/2026-12-22_staging.json`), production through the same catalog query run in the read-only Supabase MCP and compared offline with the script's own functions (`2026-12-22_production.json`). Triage: `docs/ops/data_model_drift_runs/2026-12-22_triage.md`.

| Finding | Staging | Production | Disposition |
|---------|---------|------------|-------------|
| `settings.min_hold_days` default 10 documented, 5 live | Yes | Yes | **Documentation note (§6) and live action filed.** Inert since v9.10; DS-52 aligns the live defaults (BLG-SPEC-247). |
| `settings.atr_multiplier_initial` default 5.0 documented, 2 live | Yes | Yes | Same (BLG-SPEC-247). |
| `settings.atr_multiplier_trailing` default 2.0 documented, 3 live | Yes | Yes | Same (BLG-SPEC-247). |
| Detector compared defaults only for the 5 tables with a "## N. <Name> Table" section | — | — | **Detector fix, in this story.** It now compares every table with documented defaults; the three findings above were found only this way. Column and nullability checks still cover those 5 tables only: BLG-SPEC-248. |

No other default mismatch is reported on either environment (124 documented defaults in 9 tables).

---

## DS-48 — Add nightly_job_runs (v2.80, 2026-12-23)

**Authority:** Data Model & Domain Schema Owner. ST-13 (BLG-OPS-239, EPIC-02, v9.21).

One row per nightly job, holding its last run. `GET /health/scheduler` reads it, so the status survives a restart of the free-plan instance. The job names are those of `health_service._NIGHTLY_JOB_NAMES`.

| Column | Type | Nullable | Description |
|---|---|---|---|
| `job_name` | TEXT, primary key | NO | `trailing_stop`, `rebalance_exit`, `inv_vol_sizing`, `custom_price_alerts`, `screener_refresh` or `risk_off_alerts` |
| `last_run_utc` | TIMESTAMPTZ | NO | When the last run finished |
| `last_status` | TEXT | NO | `ok` or `error`; `custom_price_alerts` also records `degraded` (some alerts failed) |
| `last_error` | TEXT | YES | The error of a failed run |
| `detail` | JSONB | YES | The job's result summary. `NULL` when there is none, or when it cannot be written as JSON |

**Writes:** `save_nightly_job_run()`, an upsert when a job finishes. A run older than the stored one is not written. A failed write is logged at ERROR and does not fail the job.

**Up Migration (applied by `database.ensure_nightly_job_runs_table()` on first use):**

```sql
CREATE TABLE IF NOT EXISTS nightly_job_runs (
    job_name     TEXT PRIMARY KEY,
    last_run_utc TIMESTAMPTZ NOT NULL,
    last_status  TEXT NOT NULL,
    last_error   TEXT,
    detail       JSONB
);
ALTER TABLE nightly_job_runs ENABLE ROW LEVEL SECURITY;  -- DS-46
```

**Down Migration:** `DROP TABLE IF EXISTS nightly_job_runs;` The table holds no history, so only the last status of each job is lost.

**Verification:**

```sql
SELECT job_name, last_run_utc, last_status FROM nightly_job_runs ORDER BY job_name;
```

**Sign-off:** staging and production are confirmed after the merge deploys (BLG-OPS-239).

---

## DS-49 — Add market_data_calls to screener_runs (v2.81, 2026-12-23)

**Authority:** Data Model & Domain Schema Owner. ST-19 (BLG-OPS-209, EPIC-02, v9.21).

Each screener run's row already holds its start (`run_timestamp`), duration (`duration_seconds`, DS-36) and ticker count (`tickers_requested`). This adds the number of provider requests the run made. The run's end is `run_timestamp` plus `duration_seconds`.

| Column | Type | Nullable | Description |
|---|---|---|---|
| `market_data_calls` | INTEGER | YES | HTTP requests the run sent to market-data providers, retries and index lookups included, up to when the row is written. `NULL` for runs before v9.21 |

**Up Migration (applied by `ensure_screener_results_table()` at startup):**

```sql
ALTER TABLE screener_runs ADD COLUMN IF NOT EXISTS market_data_calls INTEGER;
```

**Down Migration:** `ALTER TABLE screener_runs DROP COLUMN IF EXISTS market_data_calls;`

**Verification:**

```sql
SELECT run_timestamp, duration_seconds, tickers_requested, market_data_calls
FROM screener_runs ORDER BY run_timestamp DESC LIMIT 5;
```

**Sign-off:** staging and production are confirmed after the merge deploys, with DS-48.

---

## DS-50 — Add us_earnings_calendar (v2.82, 2026-12-23)

**Authority:** Data Model & Domain Schema Owner. ST-12 (BLG-OPS-238, EPIC-02, v9.21).

Holds the last US earnings calendar from Alpha Vantage, so one provider call a day serves every symbol and a restart does not spend another. The free key allows 25 calls a day. One row, replaced on each refresh.

| Column | Type | Nullable | Description |
|---|---|---|---|
| `id` | SMALLINT, primary key | NO | Always 1 |
| `last_attempt_at` | TIMESTAMPTZ | NO | When a call was last tried. A new one is allowed 2 hours later at the earliest |
| `fetched_at` | TIMESTAMPTZ | YES | When `dates` was fetched. `NULL` until the first success |
| `dates` | JSONB | NO | `{symbol: [report dates, ascending]}`. Symbols use `-` for a share class (`BRK-B`) |

**Up Migration (applied by `ensure_us_earnings_calendar_table()` on first use, with row-level security enabled):**

```sql
CREATE TABLE IF NOT EXISTS us_earnings_calendar (
    id              SMALLINT PRIMARY KEY DEFAULT 1 CHECK (id = 1),
    last_attempt_at TIMESTAMPTZ NOT NULL,
    fetched_at      TIMESTAMPTZ,
    dates           JSONB NOT NULL DEFAULT '{}'
);
```

**Down Migration:** `DROP TABLE IF EXISTS us_earnings_calendar;` Earnings lookups then use Yahoo Finance alone.

**Verification:**

```sql
SELECT last_attempt_at, fetched_at, (SELECT COUNT(*) FROM jsonb_object_keys(dates)) AS symbols
FROM us_earnings_calendar;
```

**Writers:** the app, when the stored calendar is a day old, and `us-earnings-calendar-refresh.yml` twice a day (`scripts/refresh_us_earnings_calendar.py`, one upsert that sets all three columns).

**Sign-off:** table present on production, read 2026-12-23 10:49 UTC; no calendar stored yet, because Alpha Vantage refused the app's first request (BLG-OPS-238).

---

## DS-51 — red_flag_events.position_id lifecycle (v2.86, 2026-12-24)

**Authority:** Data Model & Domain Schema Owner. ST-44 (BLG-BE-186) and ST-46 (BLG-BE-189), EPIC-05, v9.21. No DDL: it records when the existing nullable column is filled.

| Event | `position_id` when written | Later |
|---|---|---|
| `pre_entry_override`, `source: trade_entry` | The new position | Does not change |
| `pre_entry_override`, `source: trade_plan` | The plan's position, usually `NULL` | Set when the plan is linked: `update_trade_plan()` writing a `position_id` puts it on every override whose `context.plan_id` is that plan, if the plan still acknowledges the override |
| `checklist_skipped` | The plan's position, usually `NULL` | Not set by linking. A later save of the linked plan with an unticked judgement item sets it, if it is still `NULL` |

- **Finding a trade's events:** match `position_id`, or `context.plan_id` against the plans linked to the position (an override only while that plan's `pre_entry_override_acknowledged` is true). Never match by ticker alone.
- **`checklist_skipped` is not set by linking** because `metrics_definitions.md` §Rules Followed reads a linked plan's saved checklist, and counts a position-linked event only once no plan is left.
- **Overrides written before v9.21 have no `plan_id`**, so linking cannot reach them. Production, read 2026-12-24: 14 rows, all `trade_plan` overrides from 2026-05-26 to 2026-08-07, all with a `NULL` position. 6 of them were written within a second of saving a plan that is now linked to a position. The back-fill of those 6 is approved (`DEL-20261224-04`); the owner ran it on 2026-12-29 (Live Confirmation below).

```sql
-- Back-fill: matches an override to the plan saved within one second of it. Expect UPDATE 6.
BEGIN;
UPDATE red_flag_events e
SET position_id = p.position_id,
    context = e.context || jsonb_build_object('plan_id', p.id::text, 'backfilled', 'DEL-20261224-04')
FROM trade_plans p
WHERE e.event_type = 'pre_entry_override' AND e.context->>'source' = 'trade_plan'
  AND e.position_id IS NULL AND NOT (e.context ? 'plan_id')
  AND UPPER(p.ticker) = e.ticker AND p.position_id IS NOT NULL
  AND p.pre_entry_override_acknowledged IS TRUE
  AND e.created_at BETWEEN p.created_at AND p.created_at + INTERVAL '1 second';
-- 6 rows: COMMIT;   any other number: ROLLBACK;

-- Undo
UPDATE red_flag_events SET position_id = NULL, context = context - 'plan_id' - 'backfilled'
WHERE context->>'backfilled' = 'DEL-20261224-04';
```

- **Live Confirmation — production, applied 2026-12-29 by the owner.** The same `UPDATE` was run inside a `DO` block that raises an error, and so changes nothing, unless exactly 6 rows match. It returned "Success. No rows returned". A read-only count of rows with `context->>'backfilled' = 'DEL-20261224-04'` then returned 6. Do not run it again: it now matches 0 rows.

---

## DS-52 — Align the settings defaults of the fixed strategy columns (v2.92, 2026-12-29)

**Authority:** Data Model & Domain Schema Owner, decision 2026-12-29 (ST-55, EPIC-03, v9.22, BLG-SPEC-247): set the documented defaults, and keep the columns.

The live defaults of three `settings` columns are the values used before v9.10. No stop calculation reads these columns (§6), and only a new `settings` row takes a default, so no stop or existing row changes. The owner runs this in the Supabase SQL editor, on staging and then production.

```sql
-- Up
ALTER TABLE settings
  ALTER COLUMN min_hold_days SET DEFAULT 10,
  ALTER COLUMN atr_multiplier_initial SET DEFAULT 5.0,
  ALTER COLUMN atr_multiplier_trailing SET DEFAULT 2.0;

-- Down
ALTER TABLE settings
  ALTER COLUMN min_hold_days SET DEFAULT 5,
  ALTER COLUMN atr_multiplier_initial SET DEFAULT 2,
  ALTER COLUMN atr_multiplier_trailing SET DEFAULT 3;

-- Verification: expect 10, 5.0 and 2.0
SELECT column_name, column_default FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'settings'
  AND column_name IN ('min_hold_days', 'atr_multiplier_initial', 'atr_multiplier_trailing')
ORDER BY column_name;
```

**Live Confirmation:** pending on both environments (`DEL-20261229-03`). `scripts/check_data_model_drift.py` must then report no `settings` default mismatch.

---

**Document Version:** 2.92
**Maintained By:** Data Model & Domain Schema Owner
**Last Review:** 2026-12-29 (EPIC-03, v9.22 — ST-41, ST-53 and ST-54 (v2.91); ST-52 and ST-55 (v2.92))
