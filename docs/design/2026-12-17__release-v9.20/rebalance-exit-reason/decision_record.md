**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-28 (BLG-SPEC-206) — EPIC-05

# Decision Record — "Rebalance Exit" Label and Badge

## 1. Scope of this record

A seventh stored exit reason for `strategy_rules.md` §8.4 month-end rebalance exits. This record sets its labels, badge colour and Exit dialog behaviour, extending `docs/design/2026-10-16__release-v9.13/exit-reason-badges/decision_record.md`.

Spec impact: `pages/trade_history.md` v1.23 → v1.24 (§Exit Reason Labels and Badges row). `components/exit_modal.md` is updated in-story (outside this gate's write scope).

## 2. Product Owner decision, 2026-12-17

**Teal** (the user, in session). It matches the teal "Rebalance" label Strategy Benchmark already uses (`StrategyBenchmark.js:30`). Slate stays reserved for unknown values (v9.13 record, line 31).

## 3. Values

| Stored value | Full label | Short label | Colour family | Category |
|--------------|------------|-------------|---------------|----------|
| `Rebalance Exit` | Rebalance Exit | Rebalance | teal | §8.4 Month-end rebalance exit |

Badge classes: `bg-teal-100 text-teal-800 border-teal-200 dark:bg-teal-500/20 dark:text-teal-400 dark:border-teal-500/30` (the v9.13 pattern).

Contrast (computed 2026-12-17, the v9.13 method): light `teal-800` on `teal-100` 6.73:1; dark `teal-400` on `teal-500/20` over the `slate-800/50` card on `slate-900` 6.17:1. Both pass AA for normal text. Teal is near Trailing Stop's cyan in hue; the label carries the meaning, so colour is never the only signal (v9.13 rule).

## 4. Exit dialog

- "Rebalance Exit" is offered in the Exit Reason select, after "Risk-Off Signal" (the strategy-driven exits together).
- Opened from an `exit_rebalance` signal (Signals "Month-End Exit" card), the select is pre-selected to "Rebalance Exit"; the user can change it.
- Opened anywhere else, the default is unchanged.

## 5. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** the value is stored in `trade_history.exit_reason` and returned by `GET /trades` for every closed trade (unchanged field).
- **Writers:** "a stored `exit_reason` comes from the user's exit" holds. Grep of `backend/` and `scripts/` (2026-12-17): the exit path writes the value the user chose; `portfolio_setup.py:218` (legacy in-memory set-up) writes "Manual Exit"; `position_service.py:706` is an analyze action, not stored; `backend/test_data/` seeds use legacy aliases. The month-end workflow (`rebalance-exit.yml:44` → `POST /signals/rebalance-exit`, `main.py:911`) writes `exit_rebalance` **signals**, never a trade, so no automated writer needs the new value.
- **Worked examples:** badge for `Rebalance Exit` (teal, "Rebalance"), unknown value (slate, as stored), null ("—"). One rule, every surface that uses `exitReasons.js`.
- **Dependent states:** Exit dialog pre-selection × opened from a rebalance signal / from elsewhere.
- **Callers:** `src/constants/exitReasons.js` consumers (badges on Trade History, reports, Journal) and `backend/exit_reasons.py` consumers, plus `tests/test_exit_reason_values.py` and `tests/e2e/exit-reason-badges.spec.js` (slice AC 2). Covered.

## 6. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session), including the §2 decision.
