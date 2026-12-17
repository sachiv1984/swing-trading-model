**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-17__release-v9.20
**Stories:** ST-05 (BLG-FE-342, P2 part) — EPIC-01

# Decision Record — Error Messages on the Exit Dialog, Trade Plan and Trade Entry

## 1. Scope of this record

Applies `design_system.md` v1.37 §Error Messages 1–4 (approved 2026-12-10) to three forms, and defines the shared error summary the nine remaining forms will reuse. The standard is already approved, so this record fixes only the per-form fields, the message text and the component.

Spec impact: `pages/trade_plan.md` v1.34 → v1.35 (§Validation and Error Summary). The Exit dialog and Trade Entry specs are component specs (`components/exit_modal.md`, `components/position_form.md`), outside this gate's write scope: Sprint Execution updates them in-story with the text below.

## 2. Shared component

`ErrorSummary` (new, `src/components/ui/ErrorSummary.js`):

- Props: `errors` (ordered list of `{ fieldId, message }`), `summaryRef`.
- Renders nothing when `errors` is empty. Otherwise: a `role="alert"` `tabIndex={-1}` box at the top of the form or dialog body, `border-rose-600` left border, heading "There is a problem" (`text-sm font-semibold`), then a list of links. Each link's text is the field's message; activating it focuses the field (`document.getElementById(fieldId).focus()`), with no navigation.
- Colours: the existing error tokens (`text-rose-700 dark:text-rose-400`); no new colour.
- The form calls `summaryRef.current.focus()` on a blocked submit.

Each field: `aria-invalid="true"` and `aria-describedby="{fieldId}-error"` while its message shows; the message is a `<p id="{fieldId}-error">` below the field (unchanged position and style).

**Submits stay enabled** (§Error Messages 2). They are disabled only while a request is in flight.

## 3. Messages per form

Messages show after the first submit attempt, then update live as the user types (canonical pattern). Wording follows §Error Messages 3.

### 3.1 Exit dialog (`ExitModal.js`)

| Field | Condition | Message |
|-------|-----------|---------|
| Shares to Exit | empty, 0 or more than held | "Enter between 0.01 and {held} shares." |
| Exit Price | empty or 0 or below | "Enter an exit price above 0." |
| FX rate (US only) | empty or 0 or below | "Enter the FX rate (USD per £1) to save a US exit." |

Whole-form failure: unchanged (already in the dialog with `role="alert"`, meets §4); remove any "please"/"failed to" wording if present.

### 3.2 Trade Plan (`TradePlan.js`)

| Field | Condition | Message |
|-------|-----------|---------|
| Ticker | empty | "Enter a ticker to save the plan." |
| Abandon reason (abandon dialog) | fewer than 10 characters | "Enter a reason of at least 10 characters." (single-field dialog: no summary) |

The story lists any other guard that today disables "Save Plan" (the slice names four); each gets a row in `trade_plan.md` §Validation and Error Summary written in this pattern before it is built. Save failure from the server: shown above the Save button with `role="alert"`: "The plan was not saved. Try again in a moment." (or the field messages, if the server names fields).

### 3.3 Trade Entry (`TradeEntry.js`)

| Field | Condition | Message |
|-------|-----------|---------|
| Ticker | empty | "Enter a ticker." |
| Shares | empty or 0 or below | "Enter a number of shares above 0." |
| Entry Price | empty or 0 or below | "Enter an entry price above 0." |
| FX rate (US) | missing | unchanged: "FX rate missing for US trades. Enter the rate to save." |
| ATR | invalid (existing check) | existing message, reworded to §3 if it says "invalid" |
| Stop (computed) | at or below 0 | "The stop works out at 0 or below. Check the entry price and ATR." (linked to the ATR field) |
| Pre-entry checks acknowledgement | required and not ticked | "Confirm you have read the pre-entry checks." |

Save failure (`TradeEntry.js:285`, today a toast only): shown above the submit with `role="alert"`: "The position was not added. Try again in a moment." A success toast stays.

## 4. Pre-approval checks (design gate STEP 2.2)

- **Data sources:** none in scope; no field displayed is added.
- **Writers:** "Exit dialog submit is disabled while fields are incomplete" holds (`ExitModal.js:106`, `:589`). "Trade Plan disables Save without saying why" holds (`TradePlan.js:1425`, `disabled={isPending || !form.ticker}`). "Trade Entry save failure is toast-only" holds (`TradeEntry.js:285`). Submit guards found: Trade Entry `:950` (`!isFormValid || showAtrError || costs.stopInvalid || preEntryAckRequired`), each covered in §3.3.
- **Worked examples:** Exit shares at 0, 0.01, held, held + 1, empty; exit price 0, 0.01, empty. One surface per form.
- **Dependent states:** summary × no error / one / several / all fixed (disappears); submit × idle / in flight (disabled only in flight); FX row × market UK / US.
- **Callers:** `ErrorSummary` is new; the three forms are its first callers. `ExitModal` is also edited by ST-28 and `TradePlan.js` by ST-29 (sequenced in the slice).

## 5. Approval

Head of UX & Design: approved, 2026-12-17 (agent-mediated, Design Gate Engine). Product Owner: approved, 2026-12-17 (the user, in session).
