**Owner:** QA & Testing Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2027-01-02 (ST-54, EPIC-04, v9.23, BLG-QA-275 — first version)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Recorded Trades for the Post-Trade Debrief

## Purpose

`tests/test_debrief_recorded_trades.py` runs the post-trade debrief over ten real trades and the model sentences production stored for them. It calls no live model. It catches faults that made-up trades miss: a plan stop that differs from the starting stop, a stop that moved after the exit, and a correct sentence that the number check refuses.

## What the Set Holds

`tests/fixtures/debrief_recorded_trades.json` was read from production on 2027-01-02. The repository is public, so by the user's ruling it holds only prices, stops, plan prices, the R target, dates, days held, the exit reason and P&L %. It must never hold a P&L in pounds, a share count, a database ID or the text of a note. A note's amounts are listed without its words, and an amount that gives away the share count (a whole-trade total) is left out. A test fails on a new field or a pound sign.

| Field | Meaning |
|-------|---------|
| `trade.recorded_on` | The day the exit was entered in the app. Later than `exit_date` means the recorded stop may not be the one in force at the exit |
| `position` | The starting stop, the last stored stop, and the day the position was entered |
| `plan` | The linked plan's prices, or null |
| `note_amounts` | The amounts marked with `$` or `%` in the trade's notes |
| `sentences` | Each stored model sentence, its prompt version, and the agreed result: `pass` or `fail` |
| `rejected_numbers` | Numbers the check refused in production. Their sentences were never stored |

The figures are as they were recorded. MU 2026-09-30's exit reason was corrected to "Manual Exit" afterwards (`20270102_001_correct_mu_exit_reason.sql`).

## Adding a Trade

1. Read the trade's row from production with a read-only query, shown to the user first.
2. Add an entry with the fields above. Leave out anything the ruling does not allow.
3. Add the stored sentence with the result it should get. Agree that result with the AI Compliance & Governance Officer when the check's answer is in doubt; do not copy what the code returns.
4. Add the expected summary to `SUMMARIES` in the test, written by hand from the figures.
5. Run the test before fixing the defect: the new entry must fail. Fix, and run it again.
