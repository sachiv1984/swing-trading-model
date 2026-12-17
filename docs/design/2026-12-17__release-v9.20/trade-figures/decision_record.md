**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-16 (BLG-BE-245), ST-17 (BLG-BE-246) — EPIC-03

# Decision Record — Plan vs Reality R Basis and Debrief "Stop Was Hit" Wording

## 1. Scope of this record

Two figures in the Trade History expanded row that disagree with the trade's facts. ST-16 makes the Plan vs Reality panel measure R the way the debrief does (v9.19 ST-22). ST-17 stops the debrief summary saying a stop was hit when the exit was far above it.

Spec impact: `pages/trade_history.md` v1.23 → v1.24 (§Plan vs Reality R Basis; §Debrief Summary Stop Wording). `metrics_definitions.md` and `trade_endpoints.md` are updated in-story (slice scope; outside this gate's write scope).

## 2. Plan vs Reality R basis (ST-16)

### 2.1 Rule

The panel uses the debrief's rule (`metrics_definitions.md` §Debrief R Achieved Against the Plan Target, v1.41.0; `debrief_service.py:410–422`): the plan stop when the plan is not abandoned, has `r_target > 0`, and has `0 < planned_stop_price < entry_price`; otherwise `positions.initial_stop`. **One shared helper** computes the plan choice, the basis and R for both the panel and the debrief, so they cannot drift (slice AC 4).

### 2.2 Which plan — gap found, closed in-story

The panel and the debrief pick different plans today:

- Panel (`plan_vs_reality_service.py:157–158`): first plan with status `active`, `completed` or `draft`, else the newest. `trade_plans.status` has no `completed`, so a closed trade's `closed` plan is skipped.
- Debrief (`debrief_service.py:641–644`, v9.19 ST-22): `active` or `closed` first, then any not `abandoned`, then any.

ST-16 moves the panel to the debrief's choice (the shared helper). Without it, AC 4 ("the panel and the debrief show the same R achieved") fails whenever a position has more than one plan. Recorded in the addendum.

### 2.3 Display

- Response gains `r_basis` (`"planned_stop" | "initial_stop" | null`) and `r_stop` (number or null), as the debrief's figures already carry them.
- When `r_basis = "planned_stop"`: under the R Achieved value, `text-xs text-app-muted`: "Measured from your planned stop of {price}" (the debrief's wording, `debrief_service.py:523`, price in the trade's native currency symbol).
- When `r_basis = "initial_stop"` or null: no basis line (unchanged display).
- R achieved, R target and "vs target" values and colours are otherwise unchanged.

### 2.4 Stored rows — premise does not hold

The slice and `BLG-BE-245` say the panel's figures are stored in `trade_history.plan_vs_reality` when a trade closes. A grep of `backend/`, `scripts/` and `.github/workflows/` finds **no writer and no reader** of that column: `database.py:2326` only adds it, and `GET /trades/{id}/plan-vs-reality` computes on every read (`plan_vs_reality_service.py:162`). After the code change every panel shows the new basis with no recompute. ST-16 records "not recomputed: the column has no writer and the panel computes on read" for AC 3 (the AC already allows "or the decision not to is recorded"). Whether any production row holds a non-null value is a read-only check the story may make with the owner's go-ahead. Recorded in the addendum.

### 2.5 Worked examples

| Case | Panel R achieved | Panel vs target | Panel basis line | Debrief summary |
|------|------------------|-----------------|------------------|-----------------|
| MU 2026-09-30 (plan stop below entry, target 2.2) | +2.24R | +0.04R vs target | "Measured from your planned stop of $…" | "+2.24R against a 2.2R target, measured from your planned stop of $…" |
| No plan linked | panel shows its no-plan state (unchanged) | — | — | "{R} achieved" on initial stop |
| Plan stop null | on initial stop | vs target if target set | none | "{R} against a {T}R target" |
| Plan stop at entry | on initial stop | as above | none | as above |
| Plan stop above entry | on initial stop | as above | none | as above |
| R target null or 0 | on initial stop | "—" (no delta) | none | "{R} achieved" |
| Plan abandoned (only plan) | on initial stop | as above | none | as above |
| Two plans: one `closed`, one newer `draft` | uses the `closed` plan | | | uses the `closed` plan (same) |

No date or "latest" rule; the run date does not apply.

## 3. Debrief "stop was hit" wording (ST-17)

### 3.1 Rule

The Metrics Definitions & Analytics Owner sets a tolerance `T` in-story (slice scope; suggested 2%). A recorded stop counts as the exit level when the exit reason is a stop exit **and** `exit_price ≤ stop_at_exit × (1 + T)`. This applies to both branches of `_build_summary_text()` (`debrief_service.py:503–511`): the trailing-stop branch and the plain stop branch.

### 3.2 Wording

| Case | Summary sentence 1 |
|------|--------------------|
| Counted, trailing (stop above entry) | unchanged: "… exited at {exit} when the trailing stop (raised from {initial} to {stop}) was hit …" |
| Counted, not trailing | unchanged: "… exited at {exit} when the stop at {stop} was hit …" |
| Not counted | "… exited at {exit} ({exit reason label}) …" — no stop named |
| Not a stop exit | unchanged: "… exited at {exit} (exit reason: {reason}) …" |

Focus-area prompt: when not counted, the "Stop at exit" input is labelled as the recorded stop, not the exit level (or left out), consistent with ST-14's labelling.

### 3.3 Worked examples (one surface: the debrief summary; the focus sentence follows the prompt input)

| Input | Counted? | Sentence |
|-------|----------|----------|
| DELL 2026-09-24: exit $540.50, stop $548.50, "Stop Loss Hit" | yes (exit below stop) | "… when the stop at $548.50 was hit …" |
| exit = stop | yes | stop named |
| exit = stop × (1 + T) | yes (boundary inclusive) | stop named |
| exit just above stop × (1 + T) | no | "… exited at {exit} (Stop Loss Hit) …" |
| INTC 2026-09-08: exit $105.50, stop $60.83, "Trailing Stop" | no | "… exited at $105.50 (Trailing Stop) …" |
| stop_at_exit null | no | no stop named (unchanged) |
| exit reason "Manual Exit" | n/a | unchanged |

## 4. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** `r_basis` and `r_stop` are added to `GET /trades/{trade_id}/plan-vs-reality` (`trade_endpoints.md:303`) in-story, with `openapi.yaml`; the endpoint serves every closed plan-linked trade the panel shows. No other field.
- **Writers:** "stored `plan_vs_reality` is written when a trade closes" — **contradicted** (§2.4); closed by the story's AC 3 decision branch. "`stop_at_exit` is the position's `current_stop`" holds (`debrief_service.py:406`).
- **Worked examples:** §2.5 (8 rows, two surfaces) and §3.3 (7 rows). No date rule.
- **Dependent states:** basis line × `r_basis` (planned / initial / null); panel × loading / error / no plan / trade open / ready (unchanged states).
- **Callers:** `compute_plan_vs_reality()` has one caller (`plan_vs_reality_service.py:162`); `derive_trade_figures()` two (`debrief_service.py:478`, `:656`); `_build_summary_text()` one (`:658`). The panel's reader is `PlanVsReality.js:87`. All covered.

## 5. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session).
