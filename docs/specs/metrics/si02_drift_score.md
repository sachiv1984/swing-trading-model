**Owner:** Metrics Definitions & Analytics Canonical Owner; Head of Specs Team
**Class:** Planning Document (Class 4)
**Status:** Active
**Version:** 1.5
**Last Updated:** 2026-12-29 (ST-44, EPIC-03, v9.22, BLG-BE-196 — §3.4: a trade entered while the regime was `unknown` counts as a violation; no calculated value changes); prior — 2026-12-29 (ST-67, EPIC-07, v9.21, BLG-SPEC-249 — §2.4: the linked-plan count joins on `position_id`; the old join on `trade_history.id` always returned 0); prior — 2026-10-05 (ST-31, EPIC-05, v9.9, BLG-SPEC-166 — §2.4's deferred cross-reference note replaced: `current_roadmap.md`'s SI-02 block now cross-references this section; definition unchanged, no version bump); prior history retained — see prior entries in version control
**Cycle:** 2026-05-30__release-v4.5 (EPIC-03, ST-07, BLG-SPEC-41)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**§13 gate:** PASS — `docs/product/decisions/decisions--2026-05-30__release-v4.5--SI-02-section13-review.md`

---

# SI-02 Drift Detection Score — Metric Definition

## 1. Purpose

This document defines the canonical metric definitions for SI-02 Behavioural Drift Detection. It covers four drift metrics, their formulas, rolling windows, threshold bands (green/amber/red), warning state triggers, and SI-05 weekly digest integration points.

All formulas are deterministic. Per §13 PASS (decision record above), no ML inference, no probabilistic scoring, and no automated actions are permitted from these metrics.

---

## 2. Common Definitions

### 2.1 Analysis Window

**Default rolling window:** 90 calendar days

**Rationale:** 90 days provides a meaningful sample of trading activity for a solo swing trader operating on momentum signals. Shorter windows (30 days) produce statistically noisy signals when trade frequency is low; longer windows (180 days) reduce the sensitivity of drift detection to recent behavioural changes.

**Minimum trade threshold:** 10 closed trades within the analysis window. Below this threshold, the endpoint returns `status: "insufficient_data"` and no metric values are computed. This prevents false drift signals from a single outlier trade.

**Override:** The analysis window is hard-coded in the backend service at 90 days. It is not user-configurable in Sprint 1. If future configurability is required, a `settings` field addition requires a separate sprint and schema change.

**Exact window boundary (ST-38, EPIC-05, v9.1, BLG-SPEC-127):** the window is `[as_of - 89 days, as_of]`, inclusive at both ends — i.e. exactly 90 calendar days including `as_of` itself, not 90 days *before* `as_of` (which would be 91 days inclusive, or 90 days exclusive of `as_of`). Matches `backend/services/behavioural_drift_service.py`'s `_trade_count_as_of()`: `window_start = as_of - timedelta(days=window_days - 1)`, filtering `entry_date` in `[window_start, as_of]` inclusive.

**Timezone:** `as_of` defaults to `datetime.now(timezone.utc).date()` — UTC calendar date, not the trader's local timezone. A trade's `entry_date` is itself stored as a date (not a timestamp), so no intra-day timezone conversion applies to the boundary trades themselves; the only timezone-sensitive value is "today" as computed server-side (always UTC), which determines which calendar date the 90-day window's right edge falls on.

### 2.2 Metric Status States

Each metric is classified into one of three states:

| State | Value | Card colour | Meaning |
|-------|-------|-------------|---------|
| `ok` | Within threshold | Green | Measured value is within the acceptable range |
| `approaching` | Within 20% of threshold breach | Amber | Measured value is approaching the breach threshold — review warranted |
| `breached` | Beyond threshold | Red | Measured value has exceeded the acceptable threshold |

**Approaching band calculation:**

For `lte` metrics (measured value should be ≤ threshold):
- `ok`: measured ≤ threshold × 0.80
- `approaching`: threshold × 0.80 < measured ≤ threshold
- `breached`: measured > threshold

For `gte` metrics (measured value should be ≥ threshold):
- `ok`: measured ≥ threshold × 1.20
- `approaching`: threshold ≤ measured < threshold × 1.20
- `breached`: measured < threshold

**Rationale for 20% approaching band:** Gives the user an early warning before a threshold is breached. Consistent with the amber/warn pattern used in SI-01 pre-entry validation (sector concentration, earnings proximity).

### 2.3 Deviation Percentage Formula

```
deviation_pct = ((measured_value - threshold_value) / threshold_value) × 100
```

For `gte` metrics (higher is better), a positive deviation_pct is favourable; a negative deviation_pct indicates breach. The frontend displays the absolute magnitude with directional language ("below threshold" or "above threshold") rather than raw signed percentage.

### 2.4 Canonical "Linked Trade Plan" Count (ST-23, EPIC-06, v9.7, BLG-SPEC-147)

**Purpose:** the SI-02 sprint-planning gate's condition (1) — "≥20 closed trades with linked trade_plans in production database" — has been well-specified as a query in `claude/roadmap/current_roadmap.md` (§SI-02 gate confirmation status) since 2026-07-08, but had no formal canonical definition document of its own, unlike this file's own drift-score threshold definitions above. This section is that formal definition, for gate purposes specifically (distinct from — and narrower than — the drift metrics §3 below, which consume trade/plan data for a different purpose and do not themselves require the *linked* relationship).

**Canonical definition:** a closed trade "has a linked trade plan" when its `trade_history.position_id` equals the `position_id` of some `trade_plans` row, and its `pnl` is non-NULL (i.e. the trade has closed). Both columns hold a `positions.id` (`data_model.md`), so the two rows meet through the position they share. The count for gate purposes is:

```sql
SELECT COUNT(*) FROM trade_history th
JOIN trade_plans tp ON tp.position_id = th.position_id
WHERE th.pnl IS NOT NULL
```

**Notes:**
- Never join on `trade_history.id`. Version 1.3 of this document did (`th.id = tp.position_id`); that compares a trade's id with a position's id, so it always counts 0, whatever the data. A `trade_plans` row with a NULL `position_id` (never converted into an actual trade) does not contribute to this count, by construction of the `JOIN`.
- `WHERE th.pnl IS NOT NULL` is the closed-trade filter — an open position with a linked plan does not count toward the gate's "closed trades" requirement.
- The count is one per exit, because `trade_history` holds one row per exit: two partial exits of one planned position count as 2.
- This count is intentionally **not** deduplicated further: if two `trade_plans` rows point at the same position (not expected under normal use, since a position is opened from at most one plan), each of its exits counts twice. On 2026-12-29 production had no such case: the count, the distinct trades and the distinct positions were the same number.
- Historical readings of this count are recorded inline in `current_roadmap.md`'s SI-02 gate confirmation status field (not duplicated here) — this section defines *what* is counted, not the running history of readings.

**Cross-reference:** `current_roadmap.md`'s SI-02 gate confirmation status block cross-references this section ("Canonical "linked trade plan" definition" line) — added ST-31, EPIC-05, v9.9 (BLG-SPEC-166), under Head of Specs Team write-scope ruling ESC-EXEC-20261001-05, completing ST-23's originally-scoped acceptance criteria.

---

## 3. Metric Definitions

### 3.1 Entry Timing Drift

**metric_id:** `entry_timing_drift`
**Label:** Entry Timing
**Description:** Average days from signal date to actual trade entry date across the analysis window

**What it measures:** How promptly the user acts on signals. A large average lag suggests the user is entering late relative to the signal, which can reduce the quality of entries (missed breakouts, higher entry prices relative to the setup).

**Formula:**

```
entry_timing_drift = AVG(positions.entry_date - signals.signal_date)
                     WHERE trade_plans.signal_id IS NOT NULL
                       AND positions.entry_date >= NOW() - INTERVAL '90 days'
```

**Prerequisite:** DS-07 migration must be deployed (adds `signal_id` column to `trade_plans` and `idx_trade_plans_signal` index).

**Measured unit:** days (positive = lag; negative = entry before signal, which is anomalous and should surface as a data quality flag)

**Handling entries without linked signal:** Entries where `trade_plans.signal_id IS NULL` are excluded from this metric calculation. The `advisory_note` must include the count of excluded entries: "X of Y trades in the window have no linked signal and are excluded from timing analysis."

| Threshold | Value | Rationale |
|-----------|-------|-----------|
| Green (ok) | avg ≤ 0.80 days | Entries within 1 day of signal (same-day or next morning), no approaching band |
| Amber (approaching) | 0.80 < avg ≤ 1.0 days | Entering same-day to next-day — within acceptable range but trending toward late |
| Red (breached) | avg > 1.0 days | Consistently entering more than 1 day after signal — meaningful momentum loss possible |

**Rationale for 1-day threshold:** Momentum signals are time-sensitive. A 1-day entry lag is operationally unavoidable (signals generated after market close, entered next morning). A consistent lag beyond 1 day suggests either hesitation (waiting for additional confirmation not in the strategy rules) or systematic delay in workflow. This aligns with the strategy's intent to capture breakout momentum promptly.

**SI-05 integration:** Weekly digest surfaces: "Entry timing: X days avg (within threshold / approaching / breached)." If breached: "Consider reviewing your entry workflow — you are averaging X days after signal date."

---

### 3.2 Sizing Adherence

**metric_id:** `sizing_adherence`
**Label:** Sizing Adherence
**Description:** Average risk % used per trade vs. the strategy-defined maximum

**What it measures:** Whether the user is consistently applying their stated risk per trade. Sizing above the stated maximum indicates a systematic over-risk pattern; sizing significantly below may indicate hesitation or position sizing calculator avoidance.

**Formula:**

```
sizing_adherence = AVG(trade_plans.risk_percent_used)
                   WHERE trade_plans.risk_percent_used IS NOT NULL
                     AND positions.entry_date >= NOW() - INTERVAL '90 days'
```

**Prerequisite:** DS-07 migration must be deployed (adds `risk_percent_used` column to `trade_plans`).

**Handling entries without risk_percent_used:** Entries where `risk_percent_used IS NULL` are excluded and counted in the advisory note.

**Reference value:** The threshold uses `settings.default_risk_percent` at query time. Note: this is the current setting, not the historical setting at entry time. For entries with `effective_settings_snapshot` captured (post DS-07), the snapshot value is used instead. For pre-migration entries, `settings.default_risk_percent` is the proxy.

**Measured unit:** pct_of_portfolio (e.g. 1.5 = 1.5% of portfolio value per trade)

| Threshold | Value | Rationale |
|-----------|-------|-----------|
| Over-sizing (lte threshold) | measured ≤ settings.default_risk_percent × 1.20 | Within 20% of plan max is acceptable — approaching band applies |
| Under-sizing advisory | measured < settings.default_risk_percent × 0.50 | Consistently sizing at less than 50% of plan rate — not a breach, but flagged as a note |
| Amber | plan_max × 0.80 < measured ≤ plan_max | Approaching the plan maximum |
| Red (breached) | measured > plan_max | Consistently over plan maximum |

**Under-sizing treatment:** Under-sizing is advisory only (a separate `advisory_note` field), not a threshold breach. Consistent under-sizing may reflect appropriate caution or may indicate the position sizing calculator is not being used. It is surfaced as informational text, not as an amber/red state.

**SI-05 integration:** Weekly digest: "Sizing adherence: avg X% vs plan max Y% (within threshold / approaching / breached)." If breached: "Average risk per trade is above your plan maximum. Review recent entry sizing."

---

### 3.3 Post-Loss Sizing

**metric_id:** `consecutive_loss_sizing`
**Label:** Post-Loss Sizing
**Description:** Average risk % used in trades entered after 2 or more consecutive losing trades

**What it measures:** Whether the user increases or maintains position size after a run of losses — a common behavioural drift pattern ("sizing up to recover losses") that increases drawdown risk during unfavourable periods.

**Formula:**

```
-- Step 1: classify each trade as win/loss based on pnl
-- Step 2: identify trades entered after ≥2 consecutive losses
-- Step 3: compute avg risk_percent_used for those trades

WITH ranked_trades AS (
  SELECT
    tp.id,
    tp.risk_percent_used,
    p.entry_date,
    th.pnl,
    ROW_NUMBER() OVER (PARTITION BY p.portfolio_id ORDER BY p.entry_date) AS rn
  FROM positions p
  JOIN trade_plans tp ON tp.position_id = p.id
  LEFT JOIN trade_history th ON th.position_id = p.id
  WHERE p.entry_date >= NOW() - INTERVAL '90 days'
),
loss_streaks AS (
  SELECT
    r.id,
    r.risk_percent_used,
    r.entry_date,
    -- count consecutive losses immediately preceding this trade
    (
      SELECT COUNT(*)
      FROM ranked_trades r2
      WHERE r2.rn BETWEEN r.rn - 3 AND r.rn - 1
        AND r2.pnl < 0
        AND r2.rn = (
          SELECT MAX(r3.rn) FROM ranked_trades r3
          WHERE r3.rn < r.rn AND r3.pnl >= 0
        ) + ROW_NUMBER() OVER (PARTITION BY r.id ORDER BY r2.rn)
    ) AS preceding_losses
  FROM ranked_trades r
)
SELECT AVG(risk_percent_used) AS post_loss_sizing
FROM loss_streaks
WHERE preceding_losses >= 2
  AND risk_percent_used IS NOT NULL
```

**Implementation note:** The exact SQL implementation may be simplified at the backend engineering level (the pattern above is the intent). The key invariant: trades entered after 2+ consecutive closed losing trades (by entry date order). The threshold is 2 consecutive losses — not 2 total losses in the window.

**Minimum sample requirement:** This metric requires at least 3 post-loss-streak trades in the window to compute. Below this, `measured_value: null` and `status: "insufficient_data"` for this metric only (not the full endpoint).

**Measured unit:** pct_of_portfolio

| Threshold | Value | Rationale |
|-----------|-------|-----------|
| Reference | `settings.default_risk_percent` | The plan-stated risk maximum |
| Green (ok) | post_loss_avg ≤ plan_max × 0.80 | Sizing down or maintaining conservative sizing after losses |
| Amber (approaching) | plan_max × 0.80 < post_loss_avg ≤ plan_max | Near plan max after losses — borderline acceptable |
| Red (breached) | post_loss_avg > plan_max | Sizing above plan max after losses — classic recovery-seeking pattern |

**Rationale:** The strategy's §7 (trailing stop framework) and §10 (risk summary) establish that losses are tolerated and recoveries are defended — the strategy does not prescribe increasing risk to recover losses. Sizing above plan max during a loss streak is inconsistent with the strategy's risk management intent.

**SI-05 integration:** Weekly digest: "Post-loss sizing: X% avg after consecutive losses (within threshold / breached)." If breached: "You are sizing above plan maximum after consecutive losses. This increases drawdown risk during unfavourable periods."

---

### 3.4 Regime Adherence

**metric_id:** `regime_context`
**Label:** Regime Adherence
**Description:** Percentage of trades entered in a regime declared valid at entry time

**What it measures:** Whether the user is consistently applying the regime gate rule (§8.2 — risk-off regime is an exit condition and advisory caution at entry via §4.2.1). A user who enters positions during risk-off regimes is drifting from the strategy's market-awareness intent.

**Formula:**

```
regime_adherence_pct =
  (COUNT(*) FILTER (WHERE regime_context_at_entry IN ('risk_on', 'neutral', null))
   / NULLIF(COUNT(*), 0)) * 100
FROM positions p
JOIN trade_plans tp ON tp.position_id = p.id
WHERE p.entry_date >= NOW() - INTERVAL '90 days'
```

**Measured unit:** pct (e.g. 92 = 92% of trades entered in valid regime)

**Regime classification:**
- `risk_on`: market index above 200-day MA — strategy-aligned entry
- `neutral`: regime not determinable at entry (e.g. regime_context_at_entry is null due to pre-feature trades) — counted as not a violation
- `risk_off`: market index below 200-day MA — entry during risk-off (flag as potential drift)
- `unknown`: the index could not be measured when the plan was saved — counted as a violation, because `strategy_rules.md` §4.2.1 blocks entries while the regime is unknown (ruling 2026-12-29, BLG-BE-196). A plan with no recorded regime (null) is still not a violation

**Direction:** `gte` — higher is better (more trades in valid regime)

| Threshold | Value | Rationale |
|-----------|-------|-----------|
| Green (ok) | ≥ 95% valid regime | Occasional risk-off entry acceptable — signal ambiguity, multi-market portfolios |
| Amber (approaching) | 90% ≤ regime_pct < 95% | Noticeably entering positions during risk-off — worth reviewing |
| Red (breached) | < 90% | More than 1 in 10 trades entered during risk-off — systematic drift from strategy intent |

**Rationale for 90% threshold:** A 100% threshold would be unrealistic for multi-market portfolios (US and UK regimes are independent; a position in a risk-on market while the other is risk-off is valid). 90% allows a 1-in-10 tolerance for market ambiguity while flagging systematic risk-off entry patterns.

**SI-05 integration:** Weekly digest: "Regime adherence: X% of trades in valid regime (within threshold / breached)." If breached: "Review recent entries — X% of trades in the window were entered during a risk-off regime signal."

---

### 3.5 Insufficient-Data Streak (v1.1 — ST-05, EPIC-01, v8.2, BLG-FEAT-86)

**Field:** `insufficient_data_streak_days` (+ `streak_capped`, `trade_count_trend`)
**Not a drift metric** — this is a data-availability indicator surfaced alongside the existing SI-02 gate note (`claude/roadmap/current_roadmap.md` §5), not one of the 4 drift metrics in §3.1–§3.4. Only computed and present in the response when the top-level `status` is `insufficient_data`.

**What it measures:** How long the rolling 90-day trailing window has held fewer than the minimum 10 closed trades — i.e. how long the four drift metrics above have been unavailable, and whether trade activity is trending toward or away from clearing the threshold.

**Formula (`insufficient_data_streak_days`):**

Walking backward day-by-day from today, re-evaluate what `trade_count_in_window` would have been on each day using the same rolling 90-day window and the entry-date filter §2.1 uses. The streak is the number of consecutive days (ending today) for which that recomputed count was below 10. The walk is capped at 180 days (`streak_capped: true` if the cap is hit before a sufficient day is found — the true streak may be longer).

```
for day in [today, today-1, today-2, ...]:
    window_count = COUNT(closed trades with entry_date in [day-89, day])
    if window_count >= 10: streak ends
    else: streak_days += 1
cap at 180 days walked
```

**Formula (`trade_count_trend`):** Compares today's `trade_count_in_window` against the same rolling-window count computed as of 30 days ago. `"increasing"` if higher, `"decreasing"` if lower, `"flat"` if equal.

**Measured unit:** days (streak); enum (trend)

**§13 compliance:** Display-only derived count — no automated recommendation, no inference beyond deterministic arithmetic on already-fetched trade dates.

**SI-05 integration:** Not currently included in the weekly digest (out of scope for this story — the digest already cites `insufficient_data` state manually; this field is additive detail for the Reports page UI only). May be added to the digest in a future story.

---

## 4. Overall Endpoint Status Logic

The top-level `status` field in the API response is determined as follows:

| Status | Condition |
|--------|-----------|
| `insufficient_data` | Fewer than 10 closed trades in the 90-day window |
| `no_drift` | All metrics with sufficient data are in `ok` state |
| `drift_detected` | At least one metric is in `approaching` or `breached` state |
| `error` | Service computation failure — response includes error details; no metrics returned |

---

## 5. SI-05 Weekly Digest Integration Points

SI-05 (Weekly Digest — scheduled for a future arc) will consume drift data. The following integration contract is defined here so SI-05 sprint planning can reference it without re-deriving.

### 5.1 Digest data source

SI-05 should consume from a pre-computed `drift_snapshots` table (if implemented as a background job per `si02_background_job_adr.md`) OR call `GET /analytics/behavioural-drift` directly at digest generation time.

Recommended path: direct API call at digest generation time (simpler, no snapshot staleness). The background job is a performance optimisation for high-frequency use, not a requirement for SI-05.

### 5.2 Digest content per metric

For each metric, SI-05 should include:
1. **Status badge** — green/amber/red indicator (single word: "On track" / "Approaching limit" / "Drifting")
2. **Current value vs threshold** — "X days avg vs 1.0 day limit" (with unit)
3. **Trend note** (if data available from prior week) — "improved from X / unchanged / worsened from X"
4. **Advisory note** — from `metrics[].advisory_note` (only when status is `approaching` or `breached`)

### 5.3 Digest section heading

Suggested: "Behavioural Drift — Weekly Summary" with an "Advisory" badge consistent with the main panel.

### 5.4 Digest minimal viable output (when `insufficient_data`)

When fewer than 10 closed trades exist: "Behavioural drift analysis requires 10 or more closed trades in the last 90 days. Currently X trades recorded — no drift analysis available."

---

## 6. Threshold Rationale Summary

| Metric | Threshold | Value | Source |
|--------|-----------|-------|--------|
| Entry timing drift | Max lag | 1.0 day | Operational constraint: same-day/next-morning entry is expected; lag beyond 1 day suggests systematic hesitation |
| Sizing adherence | Max risk% | `settings.default_risk_percent` (live) | Directly from user's stated plan; over-sizing is a risk management deviation |
| Post-loss sizing | Max risk% after losses | `settings.default_risk_percent` (live) | Consistent with general sizing rule; no additional tolerance granted for recovery-seeking |
| Regime adherence | Min valid entry % | 90% | Tolerates 1-in-10 multi-market ambiguity; flags systematic risk-off entry patterns |

All thresholds are deterministic and documented. No configurable thresholds in Sprint 1. Future configurability requires a settings schema change and a new sprint.

---

## 7. Sign-Off

| Role | Status | Date |
|------|--------|------|
| Metrics Definitions & Analytics Canonical Owner | ✅ Approved | 2026-05-30 |
| Head of Specs Team | ✅ Approved | 2026-05-30 |

**Metrics Definitions & Analytics Canonical Owner sign-off notes:** All four metrics are deterministic aggregations against stored trade data. Formulas reference explicit strategy rules (§4.2.1 regime gate, §7 risk framework, §10 risk management summary). Threshold values are calibrated for a solo swing trader operating on a daily cadence with 10–30 trades per 90-day window. The approaching band (20% of threshold) provides actionable early warning without generating excessive amber states during normal operation.

**Head of Specs Team sign-off notes:** AC-01–04 from `stage4_backlog_slice.md#ST-07` are met: (AC-01) user-facing format (Option B — percentage deviation display, per `si02_fe_component_predesign.md §5`), rolling window (90 days), threshold bands (green/amber/red per §2.2), and warning state triggers defined; (AC-02) SI-05 integration points documented in §5; (AC-03) both owners signed; (AC-04) document filed at canonical path `docs/specs/metrics/si02_drift_score.md`.

**v1.1 addendum (2026-08-04, ST-05, EPIC-01, v8.2, BLG-FEAT-86):** §3.5 Insufficient-Data Streak added — a data-availability indicator (not a 5th drift metric), computed only when `status == "insufficient_data"`. Metrics Definitions & Analytics Canonical Owner sign-off: formula is deterministic (backward-walk recount against the same §2.1 window/threshold definitions already governing the 4 metrics above), bounded (180-day cap), and §13-compliant (display-only, no inference). Approved — 2026-08-04.

**v1.2 addendum (2026-09-07, ST-38, EPIC-05, v9.1, BLG-SPEC-127):** §2.1 gains two previously-unspecified details, both verified directly against `backend/services/behavioural_drift_service.py`: (1) the exact window boundary — `[as_of - 89 days, as_of]` inclusive at both ends (90 calendar days total including `as_of`, not 90 days *before* `as_of`); (2) timezone handling — `as_of` defaults to UTC calendar date (`datetime.now(timezone.utc).date()`), and since `entry_date` is itself stored as a date (not a timestamp) no intra-day timezone conversion applies to boundary trades. Metrics Definitions & Analytics Canonical Owner sign-off: both details are read directly from the implementing service's own code, not inferred or assumed — no behavioural change, documentation-only. Approved — 2026-09-07.

**v1.4 addendum (2026-12-29, ST-67, EPIC-07, v9.21, BLG-SPEC-249):** §2.4 corrected. v1.3 (2026-09-24) joined `trade_history.id` to `trade_plans.position_id`, which hold ids of different tables, so the gate count was always 0. The join is now on `position_id` in both tables, as `data_model.md` and the backend already have it. The note on one row per exit is new. What the gate asks for (20 closed trades with a linked plan) is unchanged. `current_roadmap.md` still carries the old query until the next roadmap rebalance.
