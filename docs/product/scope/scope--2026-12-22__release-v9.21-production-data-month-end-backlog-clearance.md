Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.21
Cycle: 2026-12-22__release-v9.21
Last Updated: 2026-12-29 (post-ship closure `2026-12-22__release-v9.21` STEP 4 — Active → Superseded); prior — 2026-12-22 (created; Release Planning `2026-12-22__release-v9.21` STEP 2)

Superseded by: v9.21 ship — 2026-12-29
Changelog: docs/product/changelog.md#v9.21
Verification report: claude/cycles/2026-12-22__release-v9.21/verification_report.md
Cycle: 2026-12-22__release-v9.21

## Release Scope — v9.21 Production Data Correctness, Month-End Visibility and Backlog Clearance

90 items (S2-IDs) across 8 EPICs, from 88 backlog items, 55.95 estimated days. Capacity is doubled to ~48–56 days for this cycle by user instruction ("double the capacity to help clear backlog", 2026-12-22). Acceptance criteria are in `claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice.md`. Roadmap: `current_roadmap.md` §3 "v9.21 — Production data correctness and month-end visibility (DL-091)".

### Items in scope
| S2-ID | Epic | Description |
|-------|------|-------------|
| S2-01 | EPIC-01 | Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end (`BLG-FEAT-105`) |
| S2-02 | EPIC-01 | Show each open position's open R on Positions (`BLG-FEAT-106`) |
| S2-03 | EPIC-01 | Positions page exit failures still use a browser alert; adopt ExitModal's inline error (`BLG-FE-232`) |
| S2-04 | EPIC-01 | Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states (`BLG-FE-233`) |
| S2-05 | EPIC-01 | Decide whether Stop Freshness needs a staleness threshold (`BLG-FEAT-100`) |
| S2-06 | EPIC-01 | Mark a position's price as stale when the live price fetch fails (`BLG-FE-234`) |
| S2-07 | EPIC-01 | Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors (`BLG-UX-06`) |
| S2-08 | EPIC-01 | Mark code-written notes in AI briefing and chat answers as system-added (`BLG-UX-07`) |
| S2-09 | EPIC-01 | Remove five uncalled state-changing client methods (`BLG-FE-235`) |
| S2-10 | EPIC-01 | Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop (`BLG-FE-236`) |
| S2-11 | EPIC-01 | Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle (`BLG-FE-238`) |
| S2-12 | EPIC-02 | Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token (`BLG-OPS-238`) |
| S2-13 | EPIC-02 | Keep the nightly-stop staleness check meaningful when the free instance restarts (`BLG-OPS-239`) |
| S2-14 | EPIC-02 | Review api_call_log retention: 24 MB, 57% of the production database (`BLG-OPS-240`) |
| S2-15 | EPIC-02 | Alert within one trading day when a data provider feature has no successful call (`BLG-OPS-244`) |
| S2-16 | EPIC-02 | Run the nightly position jobs against staging, or say on staging that they do not run (`BLG-OPS-232`) |
| S2-17 | EPIC-02 | Repeat the Stop Freshness manual check with stamped positions (`BLG-QA-229`) |
| S2-18 | EPIC-02 | Check the tax-year report against current data before the 5 April 2027 year end (`BLG-QA-294`) |
| S2-19 | EPIC-02 | Log the nightly screener run's server-side duration (`BLG-OPS-209`) |
| S2-20 | EPIC-02 | Choose an automated path for the monthly CI usage report's pull request (`BLG-OPS-210`) |
| S2-21 | EPIC-02 | Confirm on main that governance-only PRs skip the five code-test suites (`BLG-OPS-211`) |
| S2-22 | EPIC-02 | Record DS-39 momentum_signal_runs Live Confirmation on staging and production (`BLG-OPS-212`) |
| S2-23 | EPIC-02 | Give the visual snapshot workflow permission to push regenerated baselines (`BLG-OPS-216`) |
| S2-24 | EPIC-02 | Update the Anthropic key's Scope and key type in the credential inventory and security register (`BLG-OPS-219`) |
| S2-25 | EPIC-02 | Poll the GitHub Pages front end as well as the API's /health (`BLG-OPS-222`) |
| S2-26 | EPIC-03 | Put access control in front of the front end and the API (`BLG-SEC-48`) |
| S2-27 | EPIC-03 | Check the Worker's edge secret before deploying it, and turn off Worker preview URLs (`BLG-OPS-234`) |
| S2-28 | EPIC-03 | Turn on row-level security for every table the backend creates, and check it in CI (`BLG-BE-247`) |
| S2-29 | EPIC-03 | Drop the unused allow_credentials flag from the API's CORS middleware (`BLG-SEC-45`) |
| S2-30 | EPIC-03 | Send `Cache-Control: no-store` on every API response that carries portfolio data (`BLG-SEC-47`) |
| S2-31 | EPIC-04 | Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes (`BLG-AI-47`) |
| S2-32 | EPIC-04 | Stop the debrief focus sentence repeating note dates and rewording note numbers (`BLG-AI-44`) |
| S2-33 | EPIC-04 | Label what each number in the debrief prompt is, so the focus sentence states it correctly (`BLG-AI-41`) |
| S2-34 | EPIC-04 | Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see (`BLG-AI-45`) |
| S2-35 | EPIC-04 | Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss (`BLG-AI-36`) |
| S2-36 | EPIC-04 | Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause (`BLG-AI-32`) |
| S2-37 | EPIC-04 | Make the reported-speech check linear and close its test gaps (`BLG-AI-33`) |
| S2-38 | EPIC-04 | Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to" (`BLG-AI-34`) |
| S2-39 | EPIC-04 | One shared set of advice and non-advice sentences for every §13.2 output check (`BLG-AI-37`) |
| S2-40 | EPIC-04 | Withheld briefing and chat copy hints at the advice it hides and invites rephrasing (`BLG-AI-38`) |
| S2-41 | EPIC-04 | Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check (`BLG-AI-39`) |
| S2-42 | EPIC-04 | Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed (`BLG-AI-40`) |
| S2-43 | EPIC-04 | Review the first live quarterly AI output sample from production (`BLG-GOV-399`) |
| S2-44 | EPIC-05 | Link override events to their position, and bound the AI debrief's flags to the trade's window (`BLG-BE-186`) |
| S2-45 | EPIC-05 | Detect the live month-end on the exchange calendar, not weekdays only (`BLG-BE-187`) |
| S2-46 | EPIC-05 | Decide whether checklist_skipped should count plans rather than saves (`BLG-BE-189`) |
| S2-47 | EPIC-05 | Monthly P&L narrative treats missing restatement fields as "not restated" (`BLG-BE-191`) |
| S2-48 | EPIC-05 | Upgrade the anthropic Python SDK from 0.105 to 2.x (`BLG-TECH-25`) |
| S2-49 | EPIC-05 | Remove the unused SQLAlchemy dependency (`BLG-TECH-26`) |
| S2-50 | EPIC-05 | Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build (`BLG-TECH-27`) |
| S2-51 | EPIC-05 | Upgrade uvicorn from 0.24 to 0.54 (`BLG-TECH-28`) |
| S2-52 | EPIC-05 | Upgrade framer-motion from 12 to 14 with a design check (`BLG-TECH-29`) |
| S2-53 | EPIC-05 | Upgrade lucide-react from 0.563 to 1.x with a design check (`BLG-TECH-30`) |
| S2-54 | EPIC-06 | Validate the shared Playwright mocks against the OpenAPI response schemas in CI (`BLG-QA-291`) |
| S2-55 | EPIC-06 | Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix (`BLG-QA-291`) |
| S2-56 | EPIC-06 | Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report (`BLG-QA-291`) |
| S2-57 | EPIC-06 | Regenerate the state-changing action inventory from a full-suite call log (`BLG-QA-289`) |
| S2-58 | EPIC-06 | Keep the state-changing action inventory in step with the code (`BLG-QA-236`) |
| S2-59 | EPIC-06 | Assert the Post-Trade Debrief button text colour directly (`BLG-QA-233`) |
| S2-60 | EPIC-06 | Stop the frontend route check passing a literal path through a parameter route (`BLG-QA-234`) |
| S2-61 | EPIC-06 | Test that live signal generation gives no entry signals for an unknown market (`BLG-QA-239`) |
| S2-62 | EPIC-06 | Rebalance the Playwright shards: shard 1 sets the E2E critical path (`BLG-QA-241`) |
| S2-63 | EPIC-06 | Stub the backoff sleep in the retry tests instead of sleeping for real (`BLG-QA-242`) |
| S2-64 | EPIC-06 | Add pytest --durations output to the CI Pytest Suite (`BLG-QA-243`) |
| S2-65 | EPIC-06 | Suppress the ⌘K tip toast in Playwright by default (`BLG-QA-244`) |
| S2-66 | EPIC-06 | Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan (`BLG-QA-245`) |
| S2-67 | EPIC-07 | Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id (`BLG-SPEC-249`) |
| S2-68 | EPIC-07 | check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives (`BLG-SPEC-207`) |
| S2-69 | EPIC-07 | Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers (`BLG-SPEC-209`) |
| S2-70 | EPIC-07 | Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs (`BLG-SPEC-210`) |
| S2-71 | EPIC-07 | Remove the retired generate-thesis endpoint from live documents (`BLG-SPEC-211`) |
| S2-72 | EPIC-07 | Strategy version comparison contract defines `win_rate` by R, the code by P&L (`BLG-SPEC-212`) |
| S2-73 | EPIC-07 | Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)` (`BLG-SPEC-213`) |
| S2-74 | EPIC-07 | Open-position unrealised pnl uses a different basis from realised pnl (`BLG-SPEC-218`) |
| S2-75 | EPIC-07 | positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says (`BLG-SPEC-219`) |
| S2-76 | EPIC-07 | List "Daily Monitor" as a secondary button in design_system.md (`BLG-SPEC-220`) |
| S2-77 | EPIC-08 | Archive Resolved escalation records out of .claude_current_state.json (`BLG-GOV-424`) |
| S2-78 | EPIC-08 | Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row (`BLG-GOV-437`) |
| S2-79 | EPIC-08 | Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take (`BLG-GOV-439`) |
| S2-80 | EPIC-08 | Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification (`BLG-QA-293`) |
| S2-81 | EPIC-08 | Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06 (`BLG-GOV-444`) |
| S2-82 | EPIC-08 | Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write (`BLG-GOV-429`) |
| S2-83 | EPIC-08 | Split `execution_prompt.md` into a core plus an appendix so it fits a single read (`BLG-GOV-379`) |
| S2-84 | EPIC-08 | Split `shared_standards.md` into a core plus an appendix so it fits a single read (`BLG-GOV-380`) |
| S2-85 | EPIC-08 | Trim or split `post_ship_closure.md` so it fits a single read (`BLG-GOV-381`) |
| S2-86 | EPIC-08 | Split `release_planning_prompt.md` so it fits a single read (`BLG-GOV-383`) |
| S2-87 | EPIC-08 | Let compute_effort_weighted_pvr.py take the window as an argument (`BLG-GOV-384`) |
| S2-88 | EPIC-08 | Append the role-share history row at post-ship closure (`BLG-GOV-394`) |
| S2-89 | EPIC-08 | Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections (`BLG-GOV-396`) |
| S2-90 | EPIC-08 | Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md` (`BLG-GOV-402`) |

### Items explicitly deferred
| Item | Reason |
|------|--------|
| `BLG-TECH-21` (P2) | Standing §1.4c override: dedicated single-EPIC release (`Provisional-Target: v10.0`). Its AC names the 2027-02-16 accept-risk review-by date |
| `BLG-OPS-235` (P2, v9.21 §3 committed) | Already met: both ACs met at v9.20 ST-21 (commit `ce663565`, on `main`; production run 51035584696). For `groom backlog` to archive |
| `BLG-GOV-438` (P2) | ✅ COMPLETE: the rebalance `2026-12-22__scheduled` ran before this plan |
| `BLG-GOV-200` (P3) | ✅ COMPLETE: AC 4 met at the 2026-12-22 rebalance |
| `BLG-GOV-433` (P3) | AC 2 is met by this run (`BLG-GOV-429` is seated by §1.4c step 1c without an override). Nothing left to build; for `groom backlog` to banner |
| `BLG-GOV-419` (P3) | AC 2 waits for a Release Planning run that clears a gate. This run clears none |
| `BLG-GOV-178` (P3) | The remaining scope is `BLG-GOV-399` (seated, ST-43) |
| `BLG-OPS-207` (P3) | Production runs on Render's free plan, so there is no monthly invoice to record |
| 202 further ready items (86.40 days) | Capacity |

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-22__release-v9.21
