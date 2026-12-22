# exit_modal.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.4
**Last Updated:** 2026-12-22 (ST-28, EPIC-05, v9.20, BLG-SPEC-206 — §Exit Reason gains Rebalance Exit); prior — 2026-12-17 (ST-05, EPIC-01, v9.20, BLG-FE-342 — §Error Messages: per-field messages, error summary, Confirm Exit stays enabled); prior — 2026-11-03 (v9.15 design gate — ST-03/BLG-FE-246: FX input label "FX rate — USD per £1 (GBP/USD)" with hint); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

## Purpose & Usage Context
The Exit Modal allows users to **close a position**, either fully or partially.  
It provides real‑time fee calculations, P&L previews, and optional journal notes.  
This component is accessed from the Positions page when the user clicks **Exit** on any active position.

Users rely on the Exit Modal to:
- Enter or adjust exit‑specific data  
- Understand the financial impact before confirming  
- Record exit‑related notes and reasoning  
- Complete the exit safely with appropriate validation  

---

## Inputs (Conceptual Props)

### Shares to Exit (optional)
- Number input  
- Default: all shares in the position  
- Maximum: the number of shares currently held  
- Supports fractional values  
- Display example: “Shares to exit (Total: X.XX)”

### Exit Price (required)
- Number input  
- Pre‑populated with current market price  
- Editable by user  
- Label adapts by market (USD or GBP)  

### Exit Date (optional)
- Date picker  
- Default: today  
- Can be backdated for reconciliation  
- Must not be before the entry date  

### Exit Reason (optional)
Dropdown options include:
- Manual Exit (default)  
- Stop Loss Hit  
- Target Reached  
- Risk‑Off Signal  
- Rebalance Exit *(v1.4 — ST-28, BLG-SPEC-206: §8.4 Month-end rebalance exit; listed after Risk-Off Signal in the select, which follows `src/constants/exitReasons.js` order. Not pre-selected from anywhere yet: no screen opens this dialog from a Month-End Exit signal; follow-up BLG-FE-360)*  
- Trailing Stop  
- Partial Profit Taking  

### FX Rate (conditional, required for US positions)
- Number input  
- Shown only for US stocks  
- Pre‑populated with current FX rate  
- Editable  
- Format: 1.XXXX  
- **Label and hint (v1.2, ST-03, BLG-FE-246):** label "FX rate — USD per £1 (GBP/USD)"; hint under the field, linked by `aria-describedby`: "How many US dollars £1 buys." Same as every FX input (`position_form.md` §FX Rate). Replaces "FX Rate (GBP/USD)". Design source: `docs/design/2026-11-03__release-v9.15/trade-entry-fx-rate/decision_record.md`.  

### Exit Note (optional)
- Text area  
- Up to 500 characters  
- Character counter shown  
- Pre‑fills with suggested reflection prompts  
- Helps capture thinking, emotions, or strategy adjustments

---

## Validation & Error Behavior

### Validation Rules
- Shares:  
  - Must be > 0  
  - Must not exceed total shares  
- Exit price:  
  - Must be > 0  
- Exit date:  
  - Must be valid  
  - Must be on or after position’s entry date  
- FX rate:  
  - Required for US stocks  
  - Must be > 0  
- Exit note:  
  - Max 500 characters  

### Error Messages
*(v1.3, ST-05, EPIC-01, v9.20, BLG-FE-342. Design source: `docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md` §2, §3.1; standard: `design_system.md` §Error Messages 1–4.)*

**Confirm Exit stays enabled**; it is disabled only while the exit request is in flight. Pressing it with an invalid field shows the shared `ErrorSummary` at the top of the dialog body ("There is a problem", one link per invalid field in field order, `role="alert"`), moves focus to the summary, and shows each field's message below it. Each invalid field has `aria-invalid="true"` and `aria-describedby` pointing at its message (`{field id}-error`, after the FX hint on the FX field). Following a summary link focuses its field. Messages first show on a submit attempt, then update as the user types; the summary disappears when every field is valid. Opening the dialog for another position starts clean.

| Field | Condition | Message |
|-------|-----------|---------|
| Shares to Exit | empty, 0, or more than held | "Enter between 0.01 and {held} shares." |
| Exit Price | empty, 0 or below | "Enter an exit price above 0." |
| FX rate (US only) | empty, 0 or below | "Enter the FX rate (USD per £1) to save a US exit." |

Not checked in the dialog today: the exit date against the entry date and the note's 500-character limit (Validation Rules above); neither has a message.

### API Error Handling
If submission fails:
- Modal shows error banner inside the dialog, `role="alert"` (unchanged in v1.3; meets `design_system.md` §Error Messages 4)  
- Modal remains open so the user doesn’t lose input  
- Retry action is available  

---

## Preview (Before Confirmation)
The modal continuously recalculates preview values as the user edits fields.

Preview includes:
- Entry cost (pro‑rated for partial exits)  
- Gross proceeds (native currency)  
- Fee breakdown  
  - Commission  
  - FX fee  
- Total fees  
- Net proceeds (native currency and GBP)  
- Realized P&L (GBP)  
- Realized P&L %  

---

## Confirmation Flow
1. User fills the form  
2. Preview updates in real time  
3. User clicks **Confirm Exit**  
4. API call is submitted  
5. On success:  
   - Modal closes  
   - Positions page refreshes  
6. On failure:  
   - Error shown  
   - Form stays open  

---

## User Interactions & States

### Loading State
- Disabled confirm button during API call  
- Preview shows static values until data returns  

### Partial Exit Behavior
- Users can reduce the shares field  
- Remaining shares update automatically after confirmation  
- Trade history receives a record for the exited portion  

---

## Accessibility Considerations
- Labels match input purpose and market context  
- Keyboard‑navigable fields and buttons  
- Focus is trapped inside the modal while open  
- Error states use accessible messaging and clear contrast  
- Buttons and fields announce purpose to screen readers  

---

## Visual & UX Notes
- The fee and P&L preview should visually stand out to ensure clarity  
- Risk‑related exits (Stop Loss Hit, Risk‑Off Signal) may be highlighted but not required  
- Use spacing to separate form inputs from the financial preview  
- Exit note text area should feel inviting and helpful, not burdensome  
- Ensure confirmation action feels safe and reversible only until submission  

---
