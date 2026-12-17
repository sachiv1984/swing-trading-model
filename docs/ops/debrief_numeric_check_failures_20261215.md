# Debrief Number Check Failures on Six Production Trades

**Owner:** AI Compliance & Governance Officer
**Class:** Class 3 (operational record)
**Status:** Final
**Story:** ST-23 (EPIC-03, cycle `2026-12-10__release-v9.19`), `BLG-AI-35`
**Date:** 2026-12-15

## What Was Run

The six production debriefs that left out the focus sentence (`focus_area_omitted_reason = numeric_cross_check_failed`, prompt `v1.1`) were reproduced locally, as ruled by the user (AI Compliance & Governance Officer) on 2026-12-15:

- Inputs: each trade's production `trade_history` row (including `entry_note`/`exit_note`), its position's stops, its linked plan and the ticker's five most recent red-flag events, read through the read-only production connection.
- Code: the real `generate_trade_debrief()` at prompt `v1.2` (ST-22), with the database reads patched to those rows and the model (`claude-haiku-4-5-20251001`) called for real with the user's key. Writes were captured, not made.
- Two runs per trade (each up to two model attempts: first output and regeneration). Only numbers were recorded, through `unmatched_numbers()`; no generated sentence was printed or kept.

## Failing Numbers Before the Fix

| Trade (exit) | Run | Attempt 1 unmatched | Attempt 2 unmatched | Focus shown |
|--------------|-----|---------------------|---------------------|-------------|
| WDC 2026-06-22 | 1 | 799.87, 62 | 62, 799.87 | No |
| WDC 2026-06-22 | 2 | 799.87, 62 | 799.87, 62 | No |
| SNDK 2026-06-23 | 1 | 14.75, 351.38 | 2354.39, 351 | No |
| SNDK 2026-06-23 | 2 | 351, 2354.39, 60 | 2354.39, 19.1, 351 | No |
| INTC 2026-07-01 | 1 | 140 | 140 | No |
| INTC 2026-07-01 | 2 | 140 | 140, 30 | No |
| WDC 2026-08-24 | 1 | 23, 536 | 23, 536 | No |
| WDC 2026-08-24 | 2 | 23 | 23 | No |
| INTC 2026-09-08 | 1 | — | — | Yes |
| INTC 2026-09-08 | 2 | — | — | Yes |
| DELL 2026-09-24 | 1 | 8.6, 18 | 8, 48.5 | No |
| DELL 2026-09-24 | 2 | 24, 48.5 | 8, 8.6, 18 | No |

No R multiple failed `r_value_check` in any attempt.

## Cause

33 of the 38 failing numbers appear in the trade's own entry or exit note: peak prices ("peaked at $2,354.39"), dates ("June 30", "September 18"), and moves ("a 23% gain on paper", "an extra ~$62 per share"). The notes are passed to the model as journal context, but `numeric_cross_check()` builds its allowed set from the trade figures only, so a note number the model repeats always fails. Every one of these six trades has a number-heavy exit note.

The other 5 were calculated by the model and must keep failing (Condition 2): 351.38 ($2,354.39 − $2,003.01), 48.5 ($548.50 entry − $500 plan stop, twice), and 14.75 and 60, which match no input.

INTC 2026-09-08 showed a focus sentence in both runs at `v1.2`. Its stored `v1.1` debrief failed; ST-22 changed its R figures (plan stop basis), which the `v1.1` prompt had compared on mismatched stops.

## Ruling

The user, as AI Compliance & Governance Officer, 2026-12-15, in session: a number that appears in the trade's own `entry_note` or `exit_note` passes the check, exactly as written (no extra roundings); narrowed the same day to numbers the note marks with `$`, `£` or `%` (see After the Fix). Calculated numbers still fail. The prompt is unchanged; the prescriptive scan and the `strategy_rules.md` §13.2 check are untouched.

This sits within Condition 2 of the ST-06 §13 review (`docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`, attested CONDITIONAL in the `strategy_rules.md` §13.5 table): numbers "taken directly from the `trade_plans`/`trade_history`/SI-02 data passed into the prompt". The notes are `trade_history` data passed into the prompt.

## After the Fix

Same method, two runs per trade, with `note_numbers()` passed to the check:

| Trade (exit) | Run 1 | Run 2 |
|--------------|-------|-------|
| WDC 2026-06-22 | No focus sentence (2.4; then 0.39 — both calculated) | Shown |
| SNDK 2026-06-23 | Shown | Shown on regeneration (first attempt: 14.9, calculated) |
| INTC 2026-07-01 | Shown | Shown |
| WDC 2026-08-24 | Shown | Shown |
| INTC 2026-09-08 | Shown | Shown |
| DELL 2026-09-24 | Shown on regeneration (first attempt: 8.0; the note has "$8") | Shown |

11 of 12 runs show a focus sentence (2 of 12 before); every trade shows one in at least one run. The numbers that still fail are calculated by the model, or a rewritten form of a note number, as the ruling intends.

A third run kept the shown sentences locally for the §13.2 reading: all six passed `ai_service.parameter_change_failures()` (the §13.2 check used by the briefing and chat) and the prescriptive scan, and none suggested changing stops, sizing or setups. Two observations for the owner, neither a Condition 2 failure: DELL's sentence repeats the note's "$24" loss (USD) while the recorded P&L is +£0.29 (GBP, the exchange rate moved); SNDK's says its trailing stop "exit at 2048.82", which is the stop at exit, not the $2,003.01 fill.

**Narrowed rule (after the runs; the user, as AI Compliance & Governance Officer, 2026-12-15):** four code review passes each found a way a date or count in a note ("June 23") could pass back as a different quantity ("23%", "23 trading days", "23 shares") under rules that guessed a number's unit from nearby words. The ruling was narrowed to fail closed: only numbers the note marks with `$`, `£` or `%` are taken from the notes, and the output must carry the same symbol; a currency amount with decimals ("2,354.39") may be written bare, since it cannot be a date or a count. Dates, counts and other numbers in the notes do not count. Every number in the six shown sentences of the §13.2 run still passes (checked with `unmatched_numbers()` on those sentences). The model was not re-run (the key had been deleted); attempts that repeat a date from a note ("June 30", "September 18" in the runs above) now fail and regenerate, so the shown count may be somewhat below 11 of 12.

Regenerating the six production debriefs is a Human-Delegation step after deploy (`sprint_backlog.md` ST-23 note).

## Production Regeneration Result

On 2026-12-17 the user regenerated the six debriefs on production, after deploy (`DEL-20261215-03`).

| Trade (exit) | Focus sentence shown |
|--------------|----------------------|
| WDC 2026-06-22 | Yes |
| SNDK 2026-06-23 | No |
| INTC 2026-07-01 | Yes |
| WDC 2026-08-24 | Yes |
| INTC 2026-09-08 | Yes |
| DELL 2026-09-24 | Yes |

5 of 6 show a focus sentence (none of the six showed one before the fix, apart from INTC 2026-09-08), so ST-23 AC 3 is met. Each number in the five sentences is either a source value (R, R gap, slippage, P&L %) or a number the trade's own note marks with `$` or `%` ("an extra ~$62 per share", "$8"). The production log line for SNDK's failed attempts lists the unmatched numbers; it was not read for this record.

Two observations, neither a Condition 2 failure:
- DELL writes the plan stop as "500.0" (the raw prompt value, no `$`). Prompt labelling is BLG-AI-41.
- INTC 2026-09-08's summary sentence (deterministic, not model output) says "exited at $105.50 when the stop at $60.83 was hit". The position's `current_stop` was never trailed: it equals `initial_stop`, $60.83 (read-only check, 2026-12-17). Filed as BLG-BE-246.

