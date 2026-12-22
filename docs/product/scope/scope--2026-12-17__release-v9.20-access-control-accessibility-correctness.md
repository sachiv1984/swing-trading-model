Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.20
Cycle: 2026-12-17__release-v9.20
Last Updated: 2026-12-22 (post-ship closure `2026-12-17__release-v9.20` STEP 4 — Active → Superseded); prior — 2026-12-17 (created; Release Planning `2026-12-17__release-v9.20` STEP 2)

Superseded by: v9.20 ship — 2026-12-22
Changelog: docs/product/changelog.md#v9.20
Verification report: claude/cycles/2026-12-17__release-v9.20/verification_report.md
Cycle: 2026-12-17__release-v9.20

## Release Scope — v9.20 Access Control, Accessibility and Correctness Follow-ups

36 items across 6 EPICs, 27.95 estimated days (the top of the confirmed ~24–28 day band, per "use full capacity"). Acceptance criteria: `claude/cycles/2026-12-17__release-v9.20/stage4_backlog_slice.md`. Roadmap: `current_roadmap.md` §1 (Next planned release v9.20) and the §3 Phase 4 programme plan (DL-089), whose last open row, the conditional access remedy `BLG-SEC-48`, is seated. v9.20 has no §3 release section: no rebalance ran before this plan (the Product Owner confirmed going ahead without one, 2026-12-17).

### Items in scope
| S2-ID | Epic | Description |
|-------|------|-------------|
| S2-01 | EPIC-01 | Make sortable table column headers work from the keyboard (`BLG-FE-345`) |
| S2-02 | EPIC-01 | Let Trade History rows expand from the keyboard (`BLG-FE-351`) |
| S2-03 | EPIC-01 | Give every chart a text alternative (`BLG-FE-350`) |
| S2-04 | EPIC-01 | Stop the Signals card and two Performance rows scrolling the page sideways on a 320 px phone (`BLG-FE-357`) |
| S2-05 | EPIC-01 | Bring the Exit dialog, Trade Plan and Trade Entry forms into line with the error-message standard (`BLG-FE-342`) |
| S2-06 | EPIC-01 | Make the WCAG 2.2 Daily Position Monitor journey reliable and end its quarantine (`BLG-QA-287`) |
| S2-07 | EPIC-01 | Trade Reflections says "No closed trades yet" when a ticker search has no match (`BLG-FE-229`) |
| S2-08 | EPIC-01 | Assert the ST-25 colour changes that have no Playwright coverage (`BLG-QA-232`) |
| S2-09 | EPIC-02 | Put access control in front of the front end and the API (`BLG-SEC-48`) |
| S2-10 | EPIC-02 | Add the read-only Supabase MCP sign-in to the credential register (`BLG-SEC-51`) |
| S2-11 | EPIC-02 | Turn on row-level security for every table the backend creates, and check it in CI (`BLG-BE-247`) |
| S2-12 | EPIC-02 | Remove dead Base44 client methods and the unused bearer-token path (`BLG-FE-230`) |
| S2-13 | EPIC-02 | Run the secret scan before a PR opens, and stop example UUIDs failing it (`BLG-OPS-231`) |
| S2-14 | EPIC-03 | Label what each number in the debrief prompt is, so the focus sentence states it correctly (`BLG-AI-41`) |
| S2-15 | EPIC-03 | Give the chat the market regime and label the risk-off flag it reads (`BLG-AI-42`) |
| S2-16 | EPIC-03 | Make the Plan vs Reality panel compare R with the plan target on the plan's stop (`BLG-BE-245`) |
| S2-17 | EPIC-03 | Stop the debrief summary saying a stop was hit when the exit was far above it (`BLG-BE-246`) |
| S2-18 | EPIC-03 | Journal summary check: form (6) noun false positives and reported-speech gaps (`BLG-AI-30`) |
| S2-19 | EPIC-03 | Journal summary check: past-tense "cut" and abbreviation or line-break sentence ends (`BLG-AI-31`) |
| S2-20 | EPIC-04 | Find why Yahoo failures rose to 286 a week, 13 times the baseline (`BLG-OPS-226`) |
| S2-21 | EPIC-04 | Correct the hosting docs that say production is on Render Starter, and keep the free instance awake for the scheduled checks (`BLG-OPS-227`) |
| S2-22 | EPIC-04 | Application log retention policy expansion (Supabase + claude_audit_log) (`BLG-OPS-53`) |
| S2-23 | EPIC-04 | Re-run the production database storage snapshot quarterly (`BLG-OPS-208`) |
| S2-24 | EPIC-04 | First live run of check_data_model_drift.py's default-mismatch comparison (`BLG-SPEC-208`) |
| S2-25 | EPIC-05 | Grace-period warning numbers days differently from the Positions page (`BLG-BE-183`) |
| S2-26 | EPIC-05 | Daily Portfolio Summary notification carries only an open-position count (`BLG-BE-184`) |
| S2-27 | EPIC-05 | Log and count failed red-flag override writes instead of discarding them (`BLG-BE-185`) |
| S2-28 | EPIC-05 | Add a seventh exit_reason, "Rebalance Exit", for §8.4 exits (`BLG-SPEC-206`) |
| S2-29 | EPIC-05 | Trade Plan edit: clear the stored pre-entry snapshot when the form has no result (`BLG-FE-277`) |
| S2-30 | EPIC-05 | Give the Positions grace view a trade plan link for every in-grace position (`BLG-BE-215`) |
| S2-31 | EPIC-05 | Add Playwright coverage for 15 uncovered state-changing actions (`BLG-QA-230`) |
| S2-32 | EPIC-05 | Fix the intermittent viewport check in the grace-panel deep-link test (`BLG-QA-231`) |
| S2-33 | EPIC-06 | Fail unfiled cycle escalations and unmerged stories under a merged EPIC in the execution state check (`BLG-GOV-435`) |
| S2-34 | EPIC-06 | Skill-Silo rolling-average automation (`BLG-GOV-200`) |
| S2-35 | EPIC-06 | QA evidence log template consolidation (`BLG-GOV-201`) |
| S2-36 | EPIC-06 | Register the Help page spec in the Specs Index (`BLG-SPEC-245`) |

### Items explicitly deferred
| Item | Reason | Target |
|------|--------|--------|
| `BLG-FE-342` (nine P3 forms: Settings, Alert thresholds, Custom price alerts, Cash Management, Ticker Universe add, Watchlist entry, Saved filters, Split confirmation, Trade reflection) | P3 part of a split item; ST-05 seats only the three P2 forms | TBD |
| `BLG-TECH-21` | Standing §1.4c override: a dedicated single-EPIC release | v10.0 |
| `BLG-GOV-430` | Remainder is v9.19 ST-38 AC 2, a check at this release's sprint start, not sprint work | v9.20 sprint start |
| `BLG-GOV-433` | Remainder is v9.19 ST-40 AC 2, checked at the next Release Planning run after a rebalance commits a P3 item outside a programme phase; no rebalance ran | Next such run |
| `BLG-QA-229` | Not ready: no staging position has a stamped `stop_calculated_at` (v9.19 ST-35 return note); v9.19 Carry-Forward #3 | When stamped, or with `BLG-OPS-232` |
| `BLG-OPS-207` | Not ready: its AC needs 2 consecutive monthly Render invoices, and production runs on Render's free plan (`BLG-OPS-227`, seated as ST-20) | After ST-20's plan decision |
| `BLG-GOV-178` | Remaining scope is `BLG-GOV-399` | Unscheduled |
| `BLG-GOV-408` | ✅ COMPLETE; archived at the next `groom backlog` | — |
| `BLG-GOV-419` | Both ACs met; banner at the next `groom backlog` | — |
| `BLG-FEAT-73` (P1), `BLG-FEAT-76` | Gated (production `trade_plans` count needed; `BLG-FEAT-76` waits on `BLG-FEAT-73`) | Unscheduled |
| `BLG-SEC-50` | Depends on `BLG-SEC-48`, which may make it moot | After ST-08 |
| 236 other ready items (98.95 days) | Capacity | Later releases |

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-17__release-v9.20
