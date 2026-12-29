**Owner:** Strategy Rules & System Intent Owner
**Class:** Operational Record (Class 3)
**Status:** Operational Record
**Report Date:** 2026-12-29
**Filed:** 2026-12-29
**Last Updated:** 2026-12-29
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

# Section 13 Re-Attestation Log

Dated re-attestations under `strategy_rules.md` §13.5 (semi-annual) and §13.6 (SI-02 gate history). Append a new entry for each run. Never edit an earlier one.

---

## Entry 1 — 2026-12-29

**Trigger:** semi-annual (§13.5), first run. Due 2027-02-06, run early.
**Cycle and story:** `2026-12-22__release-v9.21`, ST-81 (BLG-GOV-444)
**Text attested against:** `strategy_rules.md` §13.1 to §13.6 as on this date
**Rulings:** `DEL-20261229-04`
**Next due:** 2027-06-29 (six months from this run)

### Weekend-Gap Deviation Decision (BLG-BE-136)

**Decision, 2026-12-29: resolved. The trigger is retired.** The gap flag's weekend-hold trigger marked every open position each Friday, which §13.3 excludes. It was removed in v9.10 (ST-14, PR #1917), and §13.3 has recorded that since v1.18. `tests/test_gap_risk.py::test_no_trigger_flags_every_position_identically` guards it. Binding Condition 6 is met. Nothing stays open for 2027-02-06. A new weekend trigger would need its own §13 review.

### Outcome per Feature

Method: each review record's binding conditions were read against the current code (writers, callers, stored data, output checks). The backend tests for the roster features were then run: 930 passed, 14 skipped. This is a code and test review. No production output was read for it.

| Feature | Changed since clearance? | Evidence | Outcome |
|---------|--------------------------|----------|---------|
| IT-06 (paper trading sync) | No, since its 2026-09-29 addendum | `alpaca_paper_sync_service.py` opens or closes a paper position only from the position entry and full-exit routes in `main.py`, after the user's own action. A replayed request does not sync twice. Paper data is read only by the paper-trading route | Unchanged |
| SI-01 (pre-entry advisory checks) | Yes: results are logged (v4.0) | No result blocks a save. The checks are fixed rules. `pre_entry_validation_log` is read only by the compliance metrics, the monthly report and the weekly digest | Unchanged, with Reading 1 |
| SI-02 (drift detection) | No | `behavioural_drift_service.py` has no write, no Alpaca call and one caller, the analytics route. There is no drift alert type. No §13.6 trigger was assessed here | Unchanged |
| SI-04 (strategy version comparison) | No | Read-only route. Fewer than 10 trades in a version returns 422 `insufficient_data`, which is stricter than the caveat in Condition 2 | Unchanged |
| BLG-FEAT-50/51 (daily briefing and chat) | Yes: output check (v9.18) and answer rating (v9.13) | No Alpaca call. Each call stands alone: no earlier question or answer is sent to the model. Text that suggests changing stops, sizing or setups is regenerated once, then withheld | Unchanged, with Reading 2 |
| PT-04 (Setup Quality Score) | No | Still 0.6 × win rate + 0.4 × average return, from 20 closed trades. It feeds nothing else | Unchanged |
| On-demand compliance recheck (BLG-FEAT-64) | No | Reuses the SI-01 checks for one position on request, and stores nothing | Unchanged |
| AI trade-plan generation (`POST /trade-plans/generate-plan`) | Yes: provider, prompt and reply handling | It fills text fields that the user edits and saves. It never sets the stop, size or target, and the target returned is the request's own. It has no standalone review and no check on its wording | Unchanged on its contract note; review filed as `BLG-AI-54` |
| ST-06 (AI post-trade debrief, CONDITIONAL) | Yes: stricter output checks (v9.21) | Prescriptive, number, R-value and stop-blame checks run on the output before it is stored. Every call is audited | Unchanged; 9 conditions stay in force |
| PO-05 (Replay, CONDITIONAL) | No | No write to positions or trade history, no Alpaca call, fixed current rules. The page shows the "Not a prediction of future performance" notice | Unchanged; 6 conditions stay in force |
| Gap Risk Flag (BLG-FEAT-65, CONDITIONAL) | Yes: earnings source and exchange calendar | Computed only on `GET /positions/{position_id}/gap-risk`, with one caller. Earnings is the only trigger. §13.3 standing confirmed | Unchanged; 9 conditions stay in force, Condition 6 met |
| Monthly P&L narrative (BLG-FEAT-59, CONDITIONAL) | Yes: stop, sizing and setup wording check (v9.21) | Number, direction and language checks run before it is stored in its own table. No report, export or snapshot service reads it, so Condition 5 holds | Unchanged; 12 conditions stay in force |
| AI journal summary (`POST /ai/journal-summary`) | No, since its v9.15 re-read | The output check still withholds wording that suggests changing stops, sizing or setups (`tests/test_journal_summary_language_check.py`) | Unchanged |

### Readings Given With This Run

1. **SI-01 Condition 6** ("returned to the frontend, and discarded server-side"): the condition bars using the results in signals, screener scoring, sizing or any automated decision. Logging them for the compliance report and the weekly digest is within the clearance.
2. **BLG-FEAT-50/51 Conditions 2 and 4** (writes limited to the audit log; no user interaction log): the conditions bar writes to strategy tables, and carrying one conversation into the next. Storing the user's useful / not-useful rating for the usage metric is within the clearance.

A use of either record in a signal, a score, a sizing rule or a later AI call needs a new §13 review.

### Sign-Off

Strategy Rules & System Intent Owner: approved. The deviation decision, both readings and the trade-plan outcome were ruled by the user, holding that role, in session on 2026-12-29. The ten outcomes with no open question were assessed by the Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3).
