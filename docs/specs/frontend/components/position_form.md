# position_form.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.21
**Last Updated:** 2026-12-31 (v9.23 design gate — two distinct price labels; fee labels show the rate used); prior — 2026-12-30 (ST-18, EPIC-02, v9.22, PR #2642 review — a new ticker or market clears the pre-entry tick); prior — 2026-12-29 (v9.22 design gate — §Pre-Entry Checks: re-run when the numbers differ from the plan by more than 5%; tick reset and open panel); prior history retained — see prior entries in version control
**Design Source (v1.21 additions):** docs/design/2026-12-31__release-v9.23/trade-costs/decision_record.md
**Design Source (v1.19 additions):** docs/design/2026-12-29__release-v9.22/pre-entry-checks/decision_record.md
**Design Source (v1.17):** docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md §2, §3.3
**Design Source (v1.14):** docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/decision_record.md
**Design Source (v1.12):** docs/design/2026-11-03__release-v9.15/trade-entry-pre-entry-checks/decision_record.md, docs/design/2026-11-03__release-v9.15/trade-entry-fx-rate/decision_record.md
**Design Source (v1.10):** docs/design/2026-10-16__release-v9.13/initial-stop-at-or-below-zero/decision_record.md
**Design Source (v1.9):** docs/design/2026-10-12__release-v9.12/trade-entry-atr-preview/decision_record.md
**Design Source (v1.7):** docs/design/2026-10-06__release-v9.10/trade-entry-system-stop/decision_record.md
**Design Source (v1.4):** docs/design/2026-09-14__release-v9.4/trade-plan-required-nudge/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Purpose & Usage Context
The Position Form is used to manually create a new position in the portfolio.
It supports both UK and US markets, with dynamic fields that adjust based on the detected market.
This form appears on the Trade Entry page and is one of the core data‑entry workflows of the application.

Users rely on this form to:
- Enter accurate trade details
- Use the Position Sizing Calculator to determine the right share quantity
- Capture journal context at entry
- Apply strategy tags
- Review calculated fees and stop levels before confirming

---

## Inputs (Conceptual Props)

### Ticker (required)
- Text input
- Auto‑uppercase
- Market auto‑detected based on suffix (e.g., `.L` for UK)
- Max 20 characters

### Entry Date (required)
- Date picker
- Default: today
- Must not be in the future

### Entry Price (required)
- Number input
- **Labels (v1.21, ST-03, BLG-FE-387):** this field is "Entry Price ({symbol})". The optional `fill_price` field is "Broker Fill Price (optional)" with the hint "Only used to measure slippage." (linked by `aria-describedby`). Both were labelled "Fill Price" before
- In the position's native currency (GBP for UK, USD for US)
- Max 2 decimal places

### FX Rate (conditional)
- Only shown for US stocks
- Auto‑fetched but editable
- Format: 1.XXXX
- Max 6 decimal places
- **Label and hint (v1.12, ST-03, BLG-FE-246):** label "FX rate — USD per £1 (GBP/USD)". Hint under the field, linked by `aria-describedby` (`text-xs text-slate-600 dark:text-slate-400`): "How many US dollars £1 buys." Every FX input in the app uses this label and hint (`exit_modal.md` §FX Rate, `trade_plan.md` §5d.2). Replaces "FX Rate (USD/GBP)", which had the pair the wrong way round.
- **Pre-fill (v1.12, ST-02, BLG-FE-245):** from `GET /market/status`'s `fx_rate` (4 dp) when the market becomes US, unless the user has already typed a value, which is never overwritten. While the rate loads, the field is empty with placeholder "Fetching live rate…". No client-side constant is pre-filled (the former fixed `1.27` is removed). If the request fails, the field stays empty and the existing "FX rate missing for US trades" validation applies.
- **Source line (v1.12, ST-02):** under the hint, `data-testid="trade-entry-fx-source"`, from `fx_rate_source` and `fx_rate_as_of`:

  | State | Text | Style |
  |-------|------|-------|
  | `live` | "Live rate, {age}" | `text-xs text-slate-600 dark:text-slate-400` |
  | `last_known` | "Not live: last rate from {age}" | `text-xs text-amber-700 dark:text-amber-400` |
  | `constant` | "Fallback rate: no live rate is available" | `text-xs text-amber-700 dark:text-amber-400` |
  | Value edited by the user | "Entered by you (live rate {rate})", or "(no live rate)" when the source is `constant` | `text-xs text-slate-600 dark:text-slate-400` |
  | Request failed | "No rate available: enter the rate" | `text-xs text-amber-700 dark:text-amber-400` |

  `{age}`: "{m} min ago" under 1 h, "{h} h ago" under 48 h, then "{d} days ago" (v9.14 FX source indicator rule). Design source: `docs/design/2026-11-03__release-v9.15/trade-entry-fx-rate/decision_record.md`.

### ATR (14-day) (v1.7 — ST-07; v1.9 — ST-17/ST-18)
- Number input. Label "ATR (14-day)", placeholder "Fetched automatically if blank". Replaces "ATR Value (Optional)" / "For stop suggestion".
- **Unit in the label (v1.9, ST-18, BLG-FE-203):** "ATR (14-day, £)" for UK and "ATR (14-day, $)" for US. It stays "ATR (14-day)" until the market is known. A typed ATR is native currency.
- **ATR preview (v1.9, ST-17, BLG-BE-146):** once the ticker and market are known and the field is blank, Trade Entry calls `GET /market/atr/{ticker}?market=UK|US`, reusing the existing 300 ms input debounce (no new timing parameter). It is not called while a typed ATR is present. The fetched value is **never placed into the input**, so `atr_source` at save stays `system`. A hint shows under the field (`data-testid="atr-fetched-hint"`, `text-xs text-slate-600 dark:text-slate-400`): "Fetched: {atr} (14-day, {as_of d MMM})". It is hidden when the user types an ATR. A typed ATR always takes precedence.
- **ATR preview cache (v1.15, ST-31, BLG-FE-225):** the preview is a query keyed on `["market-atr", normalisedTicker, market]` with a 5-minute staleTime (`ATR_PREVIEW_STALE_TIME_MS`), one attempt, no refetch on window focus. Entering the same ticker and market again within 5 minutes reuses the fetched ATR without a second request; a different ticker or market is a different key. The 300 ms debounce and the idle / loading / ready / none states are unchanged. A failed fetch is not cached, so re-entering that ticker asks again.
- **Implausible typed ATR (v1.9, ST-18):** a typed ATR where `5 × ATR ≥ entry price` would put the stop at or below zero. It shows an inline error per the canonical form-validation pattern (`design_system.md` §Error States: blur-or-submit trigger, below the field, `text-xs text-rose-700 dark:text-rose-400`), `data-testid="atr-implausible-error"`: "This ATR puts the stop at or below zero. Check the unit: ATR is in {£|$}, not pence or cents." While it shows, **the save is blocked with a message** (v1.17, §Validation Errors), and the field has `aria-invalid="true"` and `aria-describedby` set to the message. `POST /portfolio/position` rejects the same input with a 400.
- If left blank, the backend fetches the 14-day ATR at save (falling back to 2% of entry if the fetch fails; ST-02 records this as `atr_source`).
- The former "Suggested stop: … (n× ATR)" hint is removed and superseded by Initial Stop below.

### Initial Stop (set by system) (v1.7 — ST-07, replaces Stop Price)
- **Read-only display, not an input.** The backend stores `entry_price − ({mult} × ATR)` and ignores any submitted stop. `{mult}` comes from ST-01's single parameter source (§11: 5), never a hard-coded value or a Settings-form fallback.
- `data-testid="system-initial-stop"`. Label "Initial Stop (set by system)".

| State | Value | Caption (muted `text-xs`) |
|-------|-------|---------------------------|
| Entry + ATR present | `Entry − {mult}× ATR`, native currency, 2 dp, `text-rose-400` | "Entry − {mult}× ATR. This is the stop that will be stored." |
| Entry present, ATR blank, preview fetching (v1.9) | "Fetching ATR…" (muted) | — |
| Entry present, ATR blank, preview ATR available (v1.9, ST-17) | `Entry − {mult}× ATR` using the fetched ATR, native currency, 2 dp, `text-rose-400` | "Entry − {mult}× ATR, using the fetched 14-day ATR. The stop is recalculated at save and may differ slightly if prices update before then." |
| Preview ATR available and `entry − {mult}× ATR ≤ 0` (v1.10, ST-06; Branch A, reject — ruled v1.11) | "No valid stop" (`text-rose-700 dark:text-rose-400`) | "{mult}× the fetched {ATR_PERIOD_DAYS}-day ATR ({ATR} {£\|$}) is at or above the entry price, so the stop would be at or below zero. Check the entry price; if it is right, the strategy has no stop for this trade, so skip it." (`data-testid="initial-stop-invalid"`, `role="status"`). Create Position stays enabled; **the save is blocked with a message** (v1.17, §Validation Errors). Risk shows "—"; the sizing widget shows its empty hint. |
| Entry present, ATR blank, preview `null` or failed | "Calculated on save" | "The system fetches the 14-day ATR for {TICKER} and sets the stop at Entry − {mult}× ATR." (no error banner) |
| Entry blank | "—" | — |

**At or below zero (v1.10, ST-06, BLG-BE-180; design source `docs/design/2026-10-16__release-v9.13/initial-stop-at-or-below-zero/decision_record.md`):** a stop at or below zero is never displayed. *(v1.11)* The Strategy Rules & System Intent Owner ruled **Branch A, reject** on 2026-10-17 (`ESC-EXEC-20261017-02`, agent-mediated, user-directed); Branch B (floor) is deleted. §5 gives no stop for such an entry, so `strategy_rules.md` is unchanged. `POST /portfolio/position` rejects a fetched ATR with `5 × ATR ≥ entry` with a 400, and that message shows in the Error Banner if the ATR moved between preview and save. The typed-ATR error (`atr-implausible-error`, §ATR) keeps precedence when the ATR field is filled; a typed ATR that would give a stop at or below zero shows the value as "—".

- **Trade plan prefill:** a plan `stop_price` is not placed into any input. A muted note under this panel (`data-testid="plan-stop-reference"`): "Trade plan stop: {value}. Shown for reference; the stored stop follows the strategy formula."
- **Risk (to stop)** summary row: computed from this system stop only. Shows "Calculated on save" when ATR is blank and no preview ATR is available (v1.9: the preview stop is used when shown).
- **On save:** the success toast appends "Initial stop {value}." from the response's `initial_stop` (existing toast-timing standard).
- **Implemented (v1.8, ST-07):** `src/pages/TradeEntry.js`. The submitted payload carries no `stop_price`. A Watchlist prefill's stop is likewise not placed into any input. The Position Sizing widget's empty state (`data-testid="sizing-empty-hint"`) reads "Enter an entry price and ATR to size this position." and does not show a result fetched for an earlier stop. Playwright: `tests/e2e/trade-entry-system-stop.spec.js` (SC-TES-01..06). Backend pin: `tests/test_add_position_stop_handling.py`.

### Position Sizing Calculator (always visible)
See **Position Sizing Calculator** section below.

### Shares (required)
- Number input
- Supports fractional values (e.g., 5.5)
- Minimum 0.0001
- Max 4 decimal places
- May be auto-filled by the Position Sizing Calculator

### Entry Note (optional)
- Text area
- Max 500 characters
- Character counter displayed
- Helps document reasoning, setup, risk, sentiment

### Tags (optional)
- Tag input with autocomplete
- Displayed as pills with remove icon
- Press Enter to add
- Valid tags: lowercase letters, numbers, hyphens
- Max 10 tags total
- Max 20 characters per tag

---

## Form Field Order

Fields render in this sequence:

1. Ticker
2. Entry Date
3. Entry Price + FX Rate (US only, side by side)
4. ATR (14-day)
5. Initial Stop (set by system), read-only (v1.7)
6. **Position Sizing Calculator widget** (always visible, directly above Shares)
7. Shares
8. Entry Note
9. Tags
10. Pre-Entry Checks panel (v1.12, ST-01), then the Trade Plan Linkage Advisory
11. Submit / Cancel

The widget's placement directly above Shares is intentional — it makes the relationship between the suggestion and the target field visually immediate.

---

## Position Sizing Calculator

### Purpose
An always-visible panel within the form that calculates the suggested share quantity based on the user's risk appetite and the trade setup. It calls `POST /portfolio/size` on a debounced basis as the user types. The result auto-fills the Shares field when conditions are met.

The calculator is decision support — it does not block form submission regardless of its state.

### Widget inputs
- **Risk %** — number input, pre-populated from `settings.default_risk_percent` on form load. Editable by the user within the widget. Represents percentage of portfolio value to risk on this trade (e.g. `1.00` = 1%).
- **Entry Price, Stop Price, FX Rate** — read passively from the corresponding form fields above. The widget does not duplicate these inputs. **(v1.7, ST-07):** the Stop Price is the read-only system initial stop (§Initial Stop), passed as `null` while ATR is blank. **(v1.9, ST-17):** when the ATR field is blank and a preview ATR is available, the preview stop is passed.

### Calculation trigger
The widget calls `POST /portfolio/size` 300ms after the user stops typing in any of: Entry Price, Stop Price, FX Rate, or the Risk % field within the widget. The frontend owns and implements the debounce. The backend performs all calculations — the frontend must not derive or recalculate any returned value.

### Widget output fields
When the result is valid, the widget displays:

| Field | Description |
|-------|-------------|
| Suggested shares | Returned as `suggested_shares` (4dp from backend; display to 2dp) |
| Risk amount | `risk_amount` in GBP |
| Estimated cost | `estimated_cost` in GBP |
| Available cash | `available_cash` in GBP |

---

### Widget States

#### Idle
Shown when Entry Price or Stop Price is empty or zero. No API call is made. (v1.7: with the system stop, this means Entry Price or ATR is blank.) An informational line reads "Enter an entry price and ATR to size this position."
- Output values display as `—`
- Risk % field is visible and editable
- No "Use suggested shares" button shown

#### Loading
Shown during the debounce window and while awaiting the API response.
- Output value areas show a shimmer/pulse animation
- Risk % field remains editable
- No "Use suggested shares" button shown
- Minimum display duration: 150ms (prevents flash for fast responses)

#### Valid — Shares field empty
`valid: true`, `cash_sufficient: true`, Shares field is empty.
- All four output values shown
- Shares field is **auto-filled** immediately with `suggested_shares`
- Shares field shows a brief background highlight transition (150ms fade) to signal it was just populated
- No "Use suggested shares" button shown

#### Valid — Shares field already has a value
`valid: true`, `cash_sufficient: true`, user has already manually entered a value in Shares.
- All four output values shown
- Shares field is **not overwritten**
- **"Use suggested shares"** button appears at the bottom of the widget
  - Label: `Use X.XX suggested shares`
  - Style: secondary/outline — understated, not a primary CTA
  - `aria-label`: `Use suggested shares: X.XX`
  - Clicking the button fills Shares with `suggested_shares` and hides the button
  - Button animates in with a 100ms fade

#### Insufficient cash
`valid: true`, `cash_sufficient: false`.
- Suggested shares shown with muted/strikethrough styling
- Risk amount shown normally
- Estimated cost shown in amber — signals it exceeds available cash
- Available cash shown normally
- Informational line below the grid: `Maximum affordable: X.XX shares based on available cash`
  - Styled in muted text (not amber, not red)
  - Uses `max_affordable_shares` from response
- Shares field is **not auto-filled**
- "Use suggested shares" button is **not shown**

#### Invalid — user input condition
`valid: false` with reason code `INVALID_STOP_DISTANCE`, `INVALID_ENTRY_PRICE`, `INVALID_STOP_PRICE`, or `INVALID_RISK_PERCENT`.
- Output values show `—`
- Inline amber message below the Risk % input

| Reason code | User-facing message |
|-------------|---------------------|
| `INVALID_STOP_DISTANCE` | Stop price must be below entry price |
| `INVALID_ENTRY_PRICE` | Enter a valid entry price above zero |
| `INVALID_FX_RATE` *(v1.19, ST-46, BLG-BE-199)* | Enter an exchange rate above zero |
| `INVALID_STOP_PRICE` | Enter a valid stop price above zero |
| `INVALID_RISK_PERCENT` | Risk % must be greater than zero |

- Amber styling (not red) — these are input states, not errors
- Shares field not auto-filled; "Use suggested shares" button not shown

#### Invalid — system condition
`valid: false` with reason code `NO_PORTFOLIO_VALUE_SNAPSHOT`.
- Output values show `—`
- Inline muted grey message (not amber — not the user's fault):
  `Portfolio value unavailable — sizing calculator requires a portfolio snapshot`
- Shares field not auto-filled; "Use suggested shares" button not shown

#### Form submitted / reset
After successful position creation:
- Widget resets to Idle state
- Risk % field **retains** the value last used (does not reset to settings default)
- This preserves workflow continuity when entering multiple trades in sequence

### Form submission behaviour
An invalid or cash-constrained sizing widget state does **not block form submission**. The user may enter shares manually and submit the form at any time. The sizing calculator is decision support, not a gate.

### Network failure behaviour
If the API call fails (network error, 500): the widget shows `—` in all output fields without an error message. The calculation retries automatically on the user's next keystroke after the debounce.

### Accessibility
- Risk % input has an associated `<label>` element
- Output areas that update dynamically use `aria-live="polite"`
- Loading state uses opacity/visibility rather than conditional rendering to preserve screen reader focus
- "Use suggested shares" button has a descriptive `aria-label` including the share count
- Amber and muted text must meet WCAG AA contrast against the dark panel background

---

## Pre-Entry Checks (v1.12, ST-01, EPIC-01, v9.15, BLG-FE-244)

**Design source:** `docs/design/2026-11-03__release-v9.15/trade-entry-pre-entry-checks/decision_record.md`

The `strategy_rules.md` §4.2 pre-entry checks, shown on Trade Entry for every route in (sidebar, Positions "New Position", `n`), using the Trade Plan form's existing panel (`trade_plan.md`, `PreEntryValidationPanel`) as a shared component and the existing `GET /portfolio/pre-entry-validation`. No new check logic.

**When it shows:**

**v1.14 (v9.16 design gate, ST-05, BLG-FE-271; `ESC-CLOSE-20261106-01` option (a)):** the plan-linked rows below replace v1.13's single "stored snapshot → not shown" row. Design source: `docs/design/2026-11-06__release-v9.16/plan-linked-pre-entry-checks/decision_record.md`. The snapshot's shape and the plan form's write are in `pages/trade_plan.md` §5e.

| Entry state | Panel |
|-------------|-------|
| No plan linked | Shown |
| Plan linked, no stored snapshot (or no `captured_at`) | Shown |
| Plan linked, snapshot **stale**: `captured_at` more than 24 hours before the plan was linked | Shown, with reason line "The linked plan's checks are more than a day old, so they have been run again." |
| *(v1.19, ST-19)* Plan linked, snapshot fresh, but Shares, Entry Price or the Initial Stop **differs from the plan's by more than 5%** | Shown, with reason line "Your {fields} differ from the linked plan by more than 5%, so the checks have been run again." |
| Plan linked, fresh snapshot, `advisory_status: pass` | Not shown. In its place, a muted line (`data-testid="pre-entry-checks-on-plan"`): "Pre-entry checks were run on the linked plan." |
| Plan linked, fresh snapshot, `warn`/`fail`, plan `pre_entry_override_acknowledged: true` | Not shown. On-plan line: "Pre-entry checks were run on the linked plan, and their warnings were acknowledged there." |
| Plan linked, fresh snapshot, `warn`/`fail`, plan acknowledgement not `true` | Shown, with reason line "The linked plan's checks had warnings that were not acknowledged." |

"Linked" means linked by prefill or by "Link to trade plan". The 24-hour age was set by the Product Owner on 2026-11-06. The reason line sits above the panel header (`data-testid="pre-entry-rerun-reason"`, `text-xs text-slate-600 dark:text-slate-400`) and shows only when the plan is why the panel is shown. A panel shown for a plan works exactly as on the no-plan route: checks run on Trade Entry's own inputs, and the acknowledgement rules below apply in full.

**Different numbers from the plan (v1.19, ST-19, BLG-SPEC-228; ruled by the user, in session, 2026-12-29).** Each value is compared with the snapshot's `inputs` (`quantity`, `entry_price`, `stop_price`), both in the native currency: `|entered − planned| ÷ planned × 100`, unrounded. More than 5 counts as different, in either direction; exactly 5 does not. `{fields}` names the ones that differ, in the order "shares", "entry price", "stop" ("Your shares and entry price differ from…"; one field: "Your shares differ from…", "Your entry price differs from…", "Your stop differs from…").
- A value that is empty or not yet known here, or `null` in the snapshot, is not compared.
- Compared 300 ms after typing stops (`INPUT_DEBOUNCE_MS`), so a half-typed number does not flash the panel.
- Rows are tested in this order: no snapshot, more than a day old, different numbers, then the pass and acknowledgement rows. Going back within 5% restores the plan's row.

The panel appears at most once, and never together with the on-plan line. Linking or unlinking a plan switches rows without losing form state.

**Placement:** after Tags, directly above the Trade Plan Linkage Advisory and Submit (§Form Field Order item 10).

**Inputs:** ticker, market, Shares (`quantity`), Entry Price and the system Initial Stop (as `stop_price`). Before Shares has a value, the panel header shows "Enter shares to run the pre-entry checks." (`data-testid="pre-entry-checks-waiting"`, `text-xs text-slate-600 dark:text-slate-400`).

**Content and states:** as the Trade Plan panel: rule labels, ✓/⚠/✗/— icons, the advisory badge, collapse toggle, `data-testid`s `pre-entry-checks-panel`, `pre-entry-panel-toggle`, `pre-entry-issue-count`, `override-acknowledgement-checkbox`, and "Validation unavailable — proceed with manual checks" on error. An unknown regime FAILs (`strategy_rules.md` §4.2.1 v1.20) and shows ✗, never a pass.

**Acknowledgement — acknowledge to proceed (v1.13; Branch A ruled 2026-11-04, `ESC-EXEC-20261104-01`, `strategy_rules.md` §4.2.6 and §4.2.1 v1.23).** The checkbox "I acknowledge the advisory warnings" shows when any check is WARN or FAIL. While a WARN/FAIL is unacknowledged, **the save is blocked with a message** (v1.17, §Validation Errors), and a helper line shows under Submit (`data-testid="pre-entry-ack-required"`, `text-xs text-amber-700 dark:text-amber-400`): "Tick the acknowledgement in Pre-Entry Checks to save." Submit's `aria-describedby` points to it. Under §4.2.6 v1.23 a one-click, user-passable acknowledgement is not a hard submission gate. The Branch B (advisory only) row is deleted. The Trade Plan form keeps its advisory-only checkbox.

An endpoint failure, or a check still loading, never disables Submit.

**Acknowledgement reset and open panel (v1.19, ST-18, BLG-FE-269).** As `pages/trade_plan.md` §5e: when the result key (`advisory_status` and the `{rule, status}` pairs) changes to a new `warn` or `fail`, the box is unticked, and if that cleared a tick the note reads "The check results changed, so your tick was cleared. Review them and tick again to acknowledge." (`acknowledgement-reset-note`, `data-reason="changed"`). The save is then blocked with the §Validation Errors message again; Create Position itself stays enabled. A result that changes only its detail text keeps the tick. *(v1.20; the user, 2026-12-30)* Changing the ticker or market always clears a tick, even if the new result is the same; the note then reads "You changed the ticker or market, so your tick was cleared. Review the results and tick again to acknowledge." (`data-reason="stock"`). While an acknowledgement is needed the panel is open and shows no collapse toggle.

**Override recording:** saving with the box ticked sends `pre_entry_override_acknowledged: true` on `POST /portfolio/position`. The backend writes one `red_flag_events` row (`event_type: "pre_entry_override"`, `context.source: "trade_entry"`), so the Red Flag Journal and the SI-05 digest count it like a plan-path override. A failed event write does not fail the save.

**§13 compliance:** existing deterministic §4.2 rules shown on one more route (SI-01 §13 review; §13.4 on-demand re-application). The acknowledgement is not a new hard gate (`strategy_rules.md` §4.2.6 v1.23), so no new §13 review is needed.

**Implemented (v1.13, ST-01):** `src/pages/TradeEntry.js`, using the shared `src/components/trades/PreEntryValidationPanel.js` (also used by `src/pages/TradePlan.js`). Backend: `POST /portfolio/position` `pre_entry_override_acknowledged` (`portfolio_endpoints.md` v2.15.0); test `tests/test_trade_entry_pre_entry_override.py`. Playwright: `tests/e2e/trade-entry-pre-entry-checks.spec.js`.

**Test coverage required:** Playwright for each route, the FAIL and unknown-regime cases (with the ruled Submit behaviour), and the plan-linked cases (v9.15 decision record §6; v9.16 `plan-linked-pre-entry-checks` decision record §6).

---

## Trade Plan Linkage Advisory (v1.4, ST-28, EPIC-06, v9.4, BLG-FEAT-95)

A non-blocking inline advisory banner, shown above the submit button, when no `trade_plan_id` is associated with the in-progress entry.

**Copy:** "No trade plan linked to this position. Consider creating one before entering — or continue without."

**Treatment:** advisory (amber) tone, not error/destructive — `bg-amber-50 dark:bg-amber-950/30` + amber icon, matching `strategy_rules.md` §4.2's existing pre-entry advisory panel convention, not a red/blocking warning. **Icon note (found live, CI):** use `Info` (lucide-react), not `AlertTriangle` — `PositionSizingWidget.js`'s concentration-reason note already renders an `AlertTriangle` unconditionally-absent-when-clean, asserted via `svg.lucide-triangle-alert` having count 0 in `tests/e2e/position-sizing-concentration.spec.js#V-SIZE-02`; this banner renders on the same page whenever no plan is linked (the common case), so using the same icon class breaks that unrelated test's absence assertion. `Info` avoids the collision and is the same icon already used for the Arc 5 low-trade-volume advisory's informational tone.

**Actions (both non-blocking):**
- **"Create Trade Plan"** — secondary-button link to the Trade Plan creation flow; does not discard in-progress form state.
- **Submit button remains enabled throughout** — no change to §Form submission behaviour above; this banner adds no new gate.

**Visibility:** renders only while `trade_plan_id` is absent; stops rendering once one becomes associated with the entry (e.g. user follows the Create Trade Plan link and returns with a plan attached). No manual dismiss control — condition-driven, per `strategy_rules.md` §4.2's advisory checks (not manually dismissed).

**§13 compliance:** surfaces an existing fact (plan-linkage absence); does not compute a recommendation or force a default action. Generalises `strategy_rules.md` §4.2's already-cleared advisory pattern — no new §13 review required.

**Test coverage required (CLAUDE.md frontend-visible-change standard):** Playwright coverage confirming (1) banner renders when `trade_plan_id` is absent, (2) does not render when present, (3) submission succeeds with the banner visible.

**Implementation confirmed (v1.5, ST-28, EPIC-06, v9.4):** `TradeEntry.js` renders the banner (`data-testid="trade-plan-linkage-advisory"`) immediately above the Submit section, gated on `!linkedPlanId`. All 3 required Playwright scenarios added in `tests/e2e/trade-plan-linkage-advisory.spec.js` (`SC-TPA-01`/`02`/`03`) and pass, including confirming the pre-existing `trade-plan-linked-banner` (ST-01, v7.3) and this new advisory are mutually exclusive.

Design source: `docs/design/2026-09-14__release-v9.4/trade-plan-required-nudge/decision_record.md`.

---

## User Interactions & States

### Dynamic Market Logic
- Entering a ticker triggers market detection
- For US stocks:
  - FX Rate field appears
  - ATR may be auto‑calculated
  - Sizing calculator passes `market: "US"` to `POST /portfolio/size`

### Real-Time Calculations
The form updates:
- Stop level (if ATR or price changes)
- Total cost including fees
- Any applicable stamp duty or FX fees. *(v1.21, ST-04, BLG-FE-388)* The labels are built from the rate used: "Stamp Duty ({rate}%)" and "FX Fee ({rate}%)", up to 3 decimals, trailing zeros dropped. A stored rate of 0 is used as 0, not replaced by the default. The Exit dialog's breakdown follows the same rule
- Sizing calculator output (debounced, 300ms)

### Validation Errors
All validation failures show inline error messages:
- Missing or invalid ticker
- Entry date in the future
- Shares zero or negative
- Price invalid or too many decimals
- Insufficient funds (with remaining cash shown)
- FX rate missing for US trades
- Tag format or tag count errors
- Entry note exceeding character limit
- Typed ATR implausible: `5 × ATR ≥ entry price` (v1.9, ST-18). See §ATR (14-day).
- Fetched ATR puts the stop at or below zero (v1.10, ST-06; Branch A ruled v1.11). See §Initial Stop.
- *(v1.17, ST-05, v9.20)* No validation disables Create Position any more; it is disabled only while the request is in flight (`design_system.md` §Error Messages 2). The two rules above and an unacknowledged WARN/FAIL pre-entry check now block the submit with a message instead.

#### Error summary and messages (v1.17, ST-05, EPIC-01, v9.20, BLG-FE-342)

Design source: `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md` §2, §3.3. Pressing Create Position with any check below failing shows the shared `ErrorSummary` above the form card ("There is a problem", one link per failing field in page order, `role="alert"`), moves focus to it, and shows each message below its field with `aria-invalid="true"` and `aria-describedby`. Following a link focuses the field. Messages first show on a submit attempt, then update as the user types; the summary disappears when all pass.

| Field (id) | Condition | Message |
|------------|-----------|---------|
| Ticker (`trade-entry-ticker`) | empty | "Enter a ticker." |
| Entry Price (`trade-entry-price`) | empty, 0 or below | "Enter an entry price above 0." |
| FX rate, US (`trade-entry-fx-rate`) | missing, 0 or below | "FX rate missing for US trades. Enter the rate to save." (unchanged) |
| ATR (`trade-entry-atr`) | typed ATR implausible | the existing §ATR (14-day) message (unchanged; it does not say "invalid") |
| ATR (`trade-entry-atr`) | fetched ATR puts the stop at or below zero | "The stop works out at 0 or below. Check the entry price and ATR." (the Initial Stop panel's "No valid stop" explanation stays) |
| Number of Shares (`trade-entry-shares`) | empty, 0 or below | "Enter a number of shares above 0." |
| Pre-entry acknowledgement (`trade-entry-pre-entry-ack`) | required and not ticked | "Confirm you have read the pre-entry checks." The Pre-Entry Checks panel opens so the box can take focus. Before a submit attempt the hint "Tick the acknowledgement in Pre-Entry Checks to save." shows under the button, as before. |

### Error Banner
Shown when the API request to create a position fails: above Create Position, `role="alert"`, and what the user typed is kept (v1.17, ST-05; it was a toast only). A success toast stays.
- The server refused with a reason (HTTP 400, e.g. insufficient funds): "The position was not added." with the server's reason on the next line.
- Any other failure (network, 5xx, no reason given): "The position was not added. Try again in a moment."

Wording ruling: Head of UX & Design (the user in session), 2026-12-17 — the reason replaces "Try again in a moment" when the server gives one, because retrying does not help a refusal such as insufficient funds.

---

## Output (What the Component Produces)
After successful validation and confirmation:
- Position is created with:
  - Ticker
  - Market
  - Entry date
  - Shares
  - Entry price
  - FX rate (US only)
  - ATR value (blank → fetched by the backend)
  - No stop price: the backend stores `initial_stop = entry − 5× ATR` (v1.8, ST-07)
  - Entry note
  - Tags
- Fees and total cost are calculated and returned
- User is redirected to the Positions page

---

## Accessibility Considerations
- All fields have clear labels
- Required fields are explicitly indicated
- Number inputs use accessible formatting
- Tag pills include keyboard-accessible remove buttons
- Notes area supports keyboard navigation and screen reader cues
- Form works fully via keyboard only
- Sizing calculator output areas use `aria-live="polite"` for dynamic updates

---

## Visual & UX Notes
- The form should feel lightweight and clean, even with dynamic fields
- Use tooltips or helper text for ATR, FX rate, and tags
- Keep a clear distinction between optional and required fields
- The confirmation button should only activate when all required field validation passes
- Error messages should be concise and contextual
- Preview elements (e.g., fees, stop levels) should update instantly as the user types
- The sizing calculator widget sits in a visually contained card panel with a subtle background tint and border radius — distinct from the surrounding form fields but not jarring
- The widget uses a two-column grid for output values and full-width for the Risk % input and informational lines
