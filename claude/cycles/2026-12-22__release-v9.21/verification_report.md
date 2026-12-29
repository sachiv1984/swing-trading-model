Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active — Signed off 2026-12-29
Last Updated: 2026-12-29
Cycle: 2026-12-22__release-v9.21

---

# Delivery Verification Report — 2026-12-22__release-v9.21

## §1 — Verification Status

```
Status: Verified_with_deviations
Sprint goal: Restore earnings dates, sectors and gap-risk warnings on production, and show before month end which holdings fall outside the momentum ranking and each open position's R. Close the DL-089 access-control row with recorded live checks, and settle which AI output checks the planned rebuild replaces while fixing the debrief focus sentence. Clear the rest of the 90-story backlog slice: dependency upgrades, test-suite health, spec corrections, and engine prompts and state file back under the single-read limit.
Cycle: 2026-12-22__release-v9.21
Backlog slice source: claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice.md (with stage4_backlog_slice_addendum.md)
Verification run: 2026-12-29T16:31:58Z
Mode: standard
```

All preflight checks passed. The branch is `main`, `execution_state.json` is sealed, and the slice path matches `backlog_slice_source` (no amendment). All three readiness fields in `sprint_close.md` say Yes. Each of the eight merged EPICs has a signed, dated QA evidence log, and GitHub confirms its PR is `MERGED` at the recorded time.

The status is `Verified_with_deviations` because 13 found P1/P2 defects are open: 2 at P1 and 11 at P2. Each already has a recorded acceptance from the Product Owner and the Director of Quality (§4). No result is `Fail`, no P0 is open, and all three production read checks passed (§7).

**One part of the sprint goal is not confirmed live:** nobody has recorded seeing a gap-risk warning on production. The earnings calendar behind it is fresh (§7, check 1), and no acceptance criterion asked for the warning itself.

## §2 — Traceability Matrix

All 90 slice stories have a record: 86 merged and 4 returned to the backlog.

| ST Item | Title | Outcome | Spec Reference | Backlog Entry |
|---------|-------|---------|---------------|---------------|
| ST-01 | Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end | merged | `docs/specs/frontend/pages/positions.md` (+4) | N/A |
| ST-02 | Show each open position's open R on Positions | merged | `docs/specs/metrics_definitions.md` (+3) | N/A |
| ST-03 | Positions page exit failures still use a browser alert; adopt ExitModal's inline error | merged | `docs/specs/frontend/pages/positions.md` | N/A |
| ST-04 | Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states | merged | `docs/specs/frontend/pages/system_status.md` | N/A |
| ST-05 | Decide whether Stop Freshness needs a staleness threshold | merged | `docs/specs/metrics_definitions.md` | N/A |
| ST-06 | Mark a position's price as stale when the live price fetch fails | merged | `docs/specs/frontend/pages/positions.md` | N/A |
| ST-07 | Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors | merged | `docs/specs/frontend/components/position_form.md` (+1) | N/A |
| ST-08 | Mark code-written notes in AI briefing and chat answers as system-added | merged | `docs/specs/api_contracts/ai_endpoints.md` (+3) | N/A |
| ST-09 | Remove five uncalled state-changing client methods | merged | spec_reference_not_applicable: Removes uncalled client methods; no spec describes them | N/A |
| ST-10 | Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop | merged | `docs/specs/frontend/pages/positions.md` | N/A |
| ST-11 | Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle | merged | `docs/specs/frontend/patterns/gate_status_indicator.md` | N/A |
| ST-12 | Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token | merged | `docs/specs/api_contracts/earnings_endpoints.md` (+2) | N/A |
| ST-13 | Keep the nightly-stop staleness check meaningful when the free instance restarts | merged | `docs/specs/api_contracts/health_endpoints.md` (+1) | N/A |
| ST-14 | Review api_call_log retention: 24 MB, 57% of the production database | merged | `docs/ops/ai_audit_log_retention_policy.md` (+1) | N/A (open criterion: `BLG-OPS-240` ✓) |
| ST-15 | Alert within one trading day when a data provider feature has no successful call | merged | `docs/ops/data_pipeline_cost_baseline.md#5` | N/A |
| ST-16 | Run the nightly position jobs against staging, or say on staging that they do not run | merged | `docs/infrastructure/staging_setup.md#6` | N/A |
| ST-17 | Repeat the Stop Freshness manual check with stamped positions | merged | `docs/specs/metrics_definitions.md` | N/A |
| ST-18 | Check the tax-year report against current data before the 5 April 2027 year end | merged | `docs/specs/api_contracts/reports_endpoints.md` | N/A |
| ST-19 | Log the nightly screener run's server-side duration | merged | `docs/specs/data_model.md#DS-49` | N/A |
| ST-20 | Choose an automated path for the monthly CI usage report's pull request | merged | `docs/ops/scheduled_workflows_inventory.md` | N/A |
| ST-21 | Confirm on main that governance-only PRs skip the five code-test suites | merged | `docs/ops/ci_pipeline_baseline.md` | N/A |
| ST-22 | Record DS-39 momentum_signal_runs Live Confirmation on staging and production | merged | `docs/specs/data_model.md#DS-39` | N/A (open criterion: `BLG-OPS-212` ✓) |
| ST-23 | Give the visual snapshot workflow permission to push regenerated baselines | merged | `.github/workflows/update-visual-snapshots.yml` | N/A |
| ST-24 | Update the Anthropic key's Scope and key type in the credential inventory and security register | merged | `docs/security/api_key_security_register.md` (+2) | N/A |
| ST-25 | Poll the GitHub Pages front end as well as the API's /health | merged | `docs/ops/scheduled_workflows_inventory.md` | N/A |
| ST-26 | Put access control in front of the front end and the API | merged | `docs/ops/access_control_runbook.md` (+2) | N/A |
| ST-27 | Check the Worker's edge secret before deploying it, and turn off Worker preview URLs | merged | `docs/ops/access_control_runbook.md` (+1) | N/A |
| ST-28 | Turn on row-level security for every table the backend creates, and check it in CI | merged | `docs/specs/data_model.md` | N/A |
| ST-29 | Drop the unused allow_credentials flag from the API's CORS middleware | merged | `docs/infrastructure/cors_allow_list.md` | N/A |
| ST-30 | Send `Cache-Control: no-store` on every API response that carries portfolio data | merged | `docs/specs/api_contracts/conventions.md` (+1) | N/A |
| ST-31 | Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes | merged | `claude/strategy/strategy_rules.md#13.2` (+1) | N/A |
| ST-32 | Stop the debrief focus sentence repeating note dates and rewording note numbers | merged | `docs/specs/api_contracts/trade_endpoints.md` | N/A |
| ST-33 | Label what each number in the debrief prompt is, so the focus sentence states it correctly | merged | `docs/specs/api_contracts/trade_endpoints.md` | N/A |
| ST-34 | Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see | merged | `docs/specs/api_contracts/trade_endpoints.md` | N/A |
| ST-35 | Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss | merged | `docs/specs/api_contracts/trade_endpoints.md` (+1) | N/A |
| ST-36 | Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause | returned_to_backlog | N/A (returned) | `BLG-AI-32` ✓ |
| ST-37 | Make the reported-speech check linear and close its test gaps | returned_to_backlog | N/A (returned) | `BLG-AI-33` ✓ |
| ST-38 | Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to" | returned_to_backlog | N/A (returned) | `BLG-AI-34` ✓ |
| ST-39 | One shared set of advice and non-advice sentences for every §13.2 output check | merged | `docs/specs/qa/ai_s13_boundary_test_suite.md` (+1) | N/A |
| ST-40 | Withheld briefing and chat copy hints at the advice it hides and invites rephrasing | merged | `docs/specs/api_contracts/ai_endpoints.md` (+1) | N/A |
| ST-41 | Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check | merged | `docs/specs/qa/ai_s13_boundary_test_suite.md` (+1) | N/A |
| ST-42 | Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed | returned_to_backlog | N/A (returned) | `BLG-AI-40` ✓ |
| ST-43 | Review the first live quarterly AI output sample from production | merged | `claude/strategy/strategy_rules.md#13.2` (+1) | N/A |
| ST-44 | Link override events to their position, and bound the AI debrief's flags to the trade's window | merged | `docs/specs/data_model.md#DS-51` (+2) | N/A |
| ST-45 | Detect the live month-end on the exchange calendar, not weekdays only | merged | `claude/strategy/strategy_rules.md#8.4` (+2) | N/A |
| ST-46 | Decide whether checklist_skipped should count plans rather than saves | merged | `docs/specs/api_contracts/red_flag_journal.md` | N/A |
| ST-47 | Monthly P&L narrative treats missing restatement fields as "not restated" | merged | `docs/specs/api_contracts/reports_endpoints.md` | N/A |
| ST-48 | Upgrade the anthropic Python SDK from 0.105 to 2.x | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-49 | Remove the unused SQLAlchemy dependency | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-50 | Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-51 | Upgrade uvicorn from 0.24 to 0.54 | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-52 | Upgrade framer-motion from 12 to 14 with a design check | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-53 | Upgrade lucide-react from 0.563 to 1.x with a design check | merged | spec_reference_not_applicable: Dependency version change only; no spec describes it | N/A |
| ST-54 | Validate the shared Playwright mocks against the OpenAPI response schemas in CI | merged | `scripts/check_e2e_mock_schemas.py` (+4) | N/A |
| ST-55 | Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix | merged | `tests/test_pnl_fx_mutation_gaps.py` (+3) | N/A |
| ST-56 | Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report | merged | `docs/testing/test_health_report_2026-12-29.md` (+3) | N/A |
| ST-57 | Regenerate the state-changing action inventory from a full-suite call log | merged | `docs/testing/state_changing_action_coverage.md` (+2) | N/A |
| ST-58 | Keep the state-changing action inventory in step with the code | merged | `tests/test_state_changing_action_inventory.py` (+3) | N/A |
| ST-59 | Assert the Post-Trade Debrief button text colour directly | merged | `tests/e2e/trade-debrief.spec.js` | N/A |
| ST-60 | Stop the frontend route check passing a literal path through a parameter route | merged | `scripts/check_frontend_api_calls.py` (+1) | N/A |
| ST-61 | Test that live signal generation gives no entry signals for an unknown market | merged | `claude/strategy/strategy_rules.md` (+2) | N/A |
| ST-62 | Rebalance the Playwright shards: shard 1 sets the E2E critical path | merged | `scripts/playwright_shards.py` (+4) | N/A (open criterion: `BLG-QA-241` ✓) |
| ST-63 | Stub the backoff sleep in the retry tests instead of sleeping for real | merged | `backend/utils/retry.py` (+2) | N/A |
| ST-64 | Add pytest --durations output to the CI Pytest Suite | merged | `.github/workflows/ci-tests.yml` (+1) | N/A |
| ST-65 | Suppress the ⌘K tip toast in Playwright by default | merged | `tests/e2e/fixtures/api-status-guard.js` | N/A |
| ST-66 | Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan | merged | `tests/e2e/strategy-benchmark.spec.js` | N/A |
| ST-67 | Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id | merged | `docs/specs/metrics/si02_drift_score.md` (+1) | N/A |
| ST-68 | check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives | merged | `docs/specs/data_model.md` (+2) | N/A |
| ST-69 | Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers | merged | `docs/ops/external_api_dependency_register.md` (+2) | N/A |
| ST-70 | Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs | merged | `docs/specs/api_contracts/position_endpoints.md` (+4) | N/A |
| ST-71 | Remove the retired generate-thesis endpoint from live documents | merged | `docs/specs/metrics_definitions.md` (+2) | N/A |
| ST-72 | Strategy version comparison contract defines `win_rate` by R, the code by P&L | merged | `docs/specs/api_contracts/strategy_version_comparison_contract.md` (+1) | N/A |
| ST-73 | Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)` | merged | `docs/specs/metrics_definitions.md` (+1) | N/A |
| ST-74 | Open-position unrealised pnl uses a different basis from realised pnl | merged | `docs/specs/data_model_positions_dictionary.md` (+1) | N/A |
| ST-75 | positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says | merged | `docs/specs/data_model_positions_dictionary.md` (+2) | N/A |
| ST-76 | List "Daily Monitor" as a secondary button in design_system.md | merged | `docs/specs/frontend/design_system.md` | N/A |
| ST-77 | Archive Resolved escalation records out of .claude_current_state.json | merged | `claude/system/state_schema.json` (+3) | N/A |
| ST-78 | Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row | merged | `scripts/check_p1p2_acceptance.py` (+1) | N/A |
| ST-79 | Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take | merged | `claude/system/release_planning_prompt.md` (+2) | N/A (open criterion: `BLG-GOV-439` ✓) |
| ST-80 | Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification | merged | `claude/system/sprint_planning_prompt.md` (+1) | N/A (open criterion: `BLG-QA-293` ✓) |
| ST-81 | Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06 | merged | `claude/strategy/strategy_rules.md` (+1) | N/A |
| ST-82 | Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write | merged | `claude/system/roadmap_prompt.md` (+1) | N/A (open criterion: `BLG-GOV-429` ✓) |
| ST-83 | Split `execution_prompt.md` into a core plus an appendix so it fits a single read | merged | `claude/system/execution_prompt.md` (+1) | N/A |
| ST-84 | Split `shared_standards.md` into a core plus an appendix so it fits a single read | merged | `claude/system/shared_standards.md` (+1) | N/A |
| ST-85 | Trim or split `post_ship_closure.md` so it fits a single read | merged | `claude/system/post_ship_closure.md` (+1) | N/A |
| ST-86 | Split `release_planning_prompt.md` so it fits a single read | merged | `claude/system/release_planning_prompt.md` (+1) | N/A |
| ST-87 | Let compute_effort_weighted_pvr.py take the window as an argument | merged | `scripts/compute_effort_weighted_pvr.py` (+2) | N/A |
| ST-88 | Append the role-share history row at post-ship closure | merged | `claude/system/post_ship_closure.md` | N/A (open criterion: `BLG-GOV-394` ✓) |
| ST-89 | Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections | merged | `claude/system/release_planning_prompt.md` | N/A (open criterion: `BLG-GOV-396` ✓) |
| ST-90 | Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md` | merged | `claude/roadmap/product_value_ratio_history.md` | N/A |

Full `spec_references` are in `sprint_close.md` § Items Done. Every file path was checked during this run and exists. The seven stories marked `spec_reference_not_applicable` are exempt, not gaps.

`Traceability gaps: 0 | Items returned: 4 | Backlog entries added this run: 0`

## §3 — QA Evidence Summary

| EPIC | Items | Pass | Fail | Sign-off | Notes |
|------|-------|------|------|----------|-------|
| EPIC-01 | 11 | 11 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-23; human QA + PO 2026-12-23 | All `Pass` |
| EPIC-02 | 14 | 14 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-23; human confirmation by merge 2026-12-23 | ST-15, ST-18, ST-21, ST-24 and ST-25 `Pass with notes`; ST-22 `Pass_with_deviation` (`BLG-OPS-212`) |
| EPIC-03 | 5 | 5 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-23; human confirmation by merge 2026-12-23 | All `Pass`; every post-merge criterion met by 2026-12-29 |
| EPIC-04 | 9 merged, 4 returned | 9 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-23; human confirmation by merge 2026-12-24 | ST-32, ST-33, ST-34 and ST-43 `Pass with notes`; ST-34 AC 3 not met and accepted (§4) |
| EPIC-05 | 10 | 10 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-24; human QA + PO 2026-12-24 | ST-44, ST-45 and ST-48 `Pass with notes`; every post-merge check done by 2026-12-29 |
| EPIC-06 | 13 | 13 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-29; human QA + PO 2026-12-29 | All `Pass`; ST-62 AC 1 open (`BLG-QA-241`) |
| EPIC-07 | 10 | 10 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-29; human QA + PO 2026-12-29 | All `Pass` |
| EPIC-08 | 14 | 14 | 0 | ✓ agent-mediated DoQ (§5.3) 2026-12-29; human QA + PO 2026-12-29 | ST-87 `Pass_with_deviation`; five post-merge criteria open (§5) |
| **Total** | **86 merged** | **86** | **0** | | |

- **Sign-off format (STEP -1.3):** all eight use the accepted agent-mediated format. None needs a counter-signature.
- **Independence:** the sign-offs for EPIC-05, 06, 07 and 08 were given by the engine that built the work, as their logs say. Separate agent-mediated PR reviews and the user's own sign-off followed.
- **Comments:** every `Pass with notes` and `Pass_with_deviation` row has a substantive comment.
- **Criteria check (STEP 2.2):** two criteria were not met as written although their rows show no deviation: ST-12 AC 2 and ST-34 AC 3. Both came to light after the merge, have an Owner ruling, and are in §4. ST-25's dropped bundle marker was a scope line, not a criterion.

## §4 — Deviation Register

No canonical-spec `DEV-*` record was filed, so there is no Known Deviations entry to check. Each tracking item's priority was read from `backlog.md` during this run.

**Narrowed or unmet criteria**

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| ST-22 AC 1 (Pass_with_deviation) | ST-22 | P3 | The staging half of the DS-39 confirmation is open | Recorded | `BLG-OPS-212` (P3, open) |
| ST-87 AC 2 (Pass_with_deviation) | ST-87 | P3 | Two figures in the criterion were out of date when written | Recorded; nothing remains to do | `BLG-GOV-402` (P3, met by ST-90) |
| ST-12 AC 2 | ST-12 | P3 | The criterion names the Positions page, which has never shown a sector; the Research page shows it | Recorded; Product Owner ruling 2026-12-23 accepts the Research page (`qa_evidence_EPIC-02.md`) | `BLG-FE-368` (position card, open) |
| ST-34 AC 3 | ST-34 | P3 | 1 of 11 re-run debrief sentences describes how the stop moved; the statement is correct | Recorded; accepted by the AI Compliance & Governance Officer 2026-12-24, no remainder (`docs/ops/debrief_numeric_check_failures_20261215.md`) | `BLG-AI-45` (closed) |

**Found P1/P2 defects, open (13)**

| Deviation Ref | ST Item | Priority | Description | Disposition | Backlog Item |
|---------------|---------|----------|-------------|-------------|-------------|
| Found | ST-22 | P1 | The month-end exit check ran for the wrong day when its job started late. The fix is live (PR #2501); the 2026-12-31 month-end is its first real test | Accepted — PO + DoQ 2026-12-29 | `BLG-BE-251` |
| Found | EPIC-03 | P1 | Scheduled trading jobs depend on CI minutes while the repository is private | Accepted — PO + DoQ 2026-12-29 | `BLG-OPS-245` |
| Found | EPIC-02 | P2 | A failed index download counts as a valid momentum ranking | Accepted — PO + DoQ 2026-12-29 | `BLG-BE-261` |
| Found | ST-18 | P2 | The tax-year report does not say that HMRC share-matching rules are left out | Accepted — PO + DoQ 2026-12-29 | `BLG-FE-366` |
| Found | EPIC-03 | P2 | The pull-request secret scan covers only the first 30 commits | Accepted — PO + DoQ 2026-12-29 | `BLG-SEC-53` |
| Found | ST-48 | P2 | Stored P&L falls out of step with the price | Accepted — PO + DoQ 2026-12-29 | `BLG-BE-255` |
| Found | ST-52 | P2 | Slow data loading on staging and production | Accepted — PO + DoQ 2026-12-29 | `BLG-BE-257` |
| Found | EPIC-05 | P2 | The System Status endpoint test makes real changes and is hard to read | Accepted — PO + DoQ 2026-12-29 | `BLG-BE-258` |
| Found | ST-54 | P2 | The Prospective Heat Calculator shows no result | Accepted — PO + DoQ 2026-12-29 | `BLG-FE-378` |
| Found | ST-67 | P2 | The roadmap's SI-02 gate query uses the wrong join | Accepted — PO + DoQ 2026-12-29 | `BLG-SPEC-251` |
| Found | ST-69 | P2 | Alpaca key names are wrong in the rotation steps | Accepted — PO + DoQ 2026-12-29 | `BLG-SEC-55` |
| Found | EPIC-07 | P2 | CI check speed and value are not reviewed | Accepted — PO + DoQ 2026-12-29 | `BLG-GOV-447` |
| Found | EPIC-07 | P2 | The full backend suite runs serially and more than once per push | Accepted — PO + DoQ 2026-12-29 | `BLG-OPS-250` |

**Found P1/P2 defects, resolved before this run (5).** The LL-v8.6-P4-03 carve-out applies; each item is marked complete in `backlog.md`: `BLG-SEC-52` (P1, closed by the owner 2026-12-29), `BLG-FE-371` (P2, PR #2504), `BLG-BE-252` (P2, PR #2507), `BLG-AI-50` (P2, PR #2510), `BLG-BE-256` (P2, PR #2514).

**Hard blocks:** none unaccepted.

**Acceptance records (P1/P2).** The user gave all of these in session, as Product Owner and Director of Quality:
- **`BLG-BE-251`:** the fix has shipped, and the item stays open until the production evaluation is read on or after 2027-01-01 (`qa_evidence_EPIC-02.md`).
- **`BLG-OPS-245`:** its limits apply only while the repository is private, and it is public again (`qa_evidence_EPIC-03.md`).
- **`BLG-SEC-53`:** the local pre-commit and pre-PR scans still run (`qa_evidence_EPIC-03.md`).
- **`BLG-BE-261`:** no wrong exit has been seen, and exits need confirmation (`qa_evidence_EPIC-02.md`).
- **`BLG-FE-366`:** the report already tells the user to verify the figures and take tax advice (`qa_evidence_EPIC-02.md`).
- **`BLG-FE-378`:** accepted before the merge; the fault dates from March 2026 (`qa_evidence_EPIC-06.md`).
- **`BLG-BE-255`, `BLG-BE-257`, `BLG-BE-258`, `BLG-SPEC-251`, `BLG-SEC-55`, `BLG-GOV-447`, `BLG-OPS-250`:** known issues to fix in v9.22 (`qa_evidence_EPIC-05.md`, `qa_evidence_EPIC-07.md`; PR #2517 comment 8190855443).

## §5 — Outstanding Items and Deferred Execution Blockers

### (a) Outstanding items carried to backlog

| Item | Type | Outcome | Backlog ref |
|------|------|---------|-------------|
| Production evaluation of the 2026-12-31 month-end | Last criterion of a P1 | Open. Read `momentum_signal_runs.evaluated_month_end` from 2027-01-01. A ranking completed by the end of 2027-01-04 UTC counts; the exit check retries until 2027-01-07 | `BLG-BE-251` ✓ |
| ST-14 AC 2 | Post-merge | Open: storage snapshot on or after 2027-01-01 | `BLG-OPS-240` ✓ |
| ST-22, staging half | Post-merge | Open until a staging momentum run creates the table | `BLG-OPS-212` ✓ |
| ST-62 AC 1 | Post-merge | Open: one of three `main` runs exists, 27% over the mean against a 20% target | `BLG-QA-241` ✓ |
| ST-79 AC 1, second part | Post-merge | Open until the next Release Planning | `BLG-GOV-439` ✓ |
| ST-80 AC 1, second part | Post-merge | Open. This report has the query results (§7), but the criterion names the next cycle's sprint backlog and report | `BLG-QA-293` ✓ |
| ST-82 AC 2 | Post-merge | Open until the next rebalance | `BLG-GOV-429` ✓ |
| ST-88 AC 1 | Post-merge | Due at this cycle's post-ship closure | `BLG-GOV-394` ✓ |
| ST-89 AC 2 | Post-merge | Open until the next Release Planning | `BLG-GOV-396` ✓ |
| ST-01 and ST-08 live look | Follow-up, not a criterion | Due 29 to 31 December 2026, or the last three trading days of a later month | `BLG-OPS-246` ✓ |
| Returned: ST-36, ST-37, ST-38, ST-42 | Returned to backlog | Replaced by the `BLG-AI-43` rebuild (`DEL-20261223-06`); each entry names this cycle | `BLG-AI-32`, `-33`, `-34`, `-40` ✓ |

All 19 delegations are closed and no escalation is open. This run filed no backlog item.

**Watch before month end:** the momentum ranking comes from `daily-snapshot.yml`, whose scheduled runs failed on 2026-12-23 and 2026-12-25. The latest run (52415811127, 2026-12-29) succeeded.

### (b) Deferred execution blocker dispositions

No deferred execution blockers: the list in `state.json` is empty.

### Stale parked items

Not applicable: the slice has no `parked` items.

## §6 — Test Coverage Assessment

| EPIC | `test_scenarios` | Status |
|------|------------------|--------|
| EPIC-01 | 25 files | 9 named by path; the log says "every path in `test_scenarios`" for the rest. Full suites green on `c8acd3347`: Pytest 51365743926, Playwright 51365743876, Frontend Unit 51365744178 |
| EPIC-02 | 10 files | All named |
| EPIC-03 | 3 files | All named |
| EPIC-04 | 10 files | 2 named by path; the log says "every path in `test_scenarios`" for the rest. Pytest 51402119204 green on `99268d06a`; all 57 checks passed on the merged head |
| EPIC-05 | 11 files | All named |
| EPIC-06 | 14 files | All named |
| EPIC-07 | 3 files | All named |
| EPIC-08 | 6 files | All named |

Every scenario path exists. No story replaced a core algorithm, so no earlier scenario file needed retiring. The EPIC-01 and EPIC-04 wording is a citation shortcut, not missing coverage; it is recorded in the Phase 4 lessons learnt.

### Test Scenario Gaps — Structured Register

N/A. No test scenario gaps identified.

## §7 — System Status Confirmation

**Corrected.** The section for this cycle in `docs/System_status_report.md` lists all eight merged EPICs and the four returned stories, with their references. Changes made:
- The status line now reads `Verified_with_deviations — 2026-12-29` (routine).
- The EPIC-02 row now notes ST-12 AC 2, and the EPIC-04 row now notes ST-34 AC 3. Neither was mentioned.

### Production read checks

Run through the read-only Supabase MCP server. Each query was shown to the user before it ran. Run time is approximate: about 2026-12-29T16:31Z for all three.

| # | Check | Result | Outcome |
|---|-------|--------|---------|
| 1 | US earnings data is fresh | Fetched 2026-12-29 12:47 UTC; 2,500 symbols | **Pass** |
| 2 | Nightly jobs ran and passed | All six jobs present and `ok`, with no error. Last runs 2026-12-29: 03:57 to 04:16 UTC for four jobs, and 15:59 UTC for `rebalance_exit` and `inv_vol_sizing` (a dispatched run; their scheduled run also succeeded, 52448584081) | **Pass** |
| 3 | Stops were recalculated | 1 position due, 1 recalculated; oldest 2026-12-29 04:16 UTC | **Pass** |

Queries:

```sql
SELECT last_attempt_at, fetched_at, (SELECT COUNT(*) FROM jsonb_object_keys(dates)) AS symbols FROM us_earnings_calendar;
SELECT job_name, last_run_utc, last_status, last_error FROM nightly_job_runs ORDER BY job_name;
SELECT COUNT(*) AS due, COUNT(*) FILTER (WHERE p.stop_calculated_at::date >= r.last_run_utc::date) AS recalculated, MIN(p.stop_calculated_at) AS oldest FROM positions p JOIN nightly_job_runs r ON r.job_name = 'trailing_stop' WHERE p.status = 'open' AND p.entry_date::date + 10 <= r.last_run_utc::date AND NOT EXISTS (SELECT 1 FROM position_split_adjustments s WHERE s.position_id = p.id AND s.confirmed_at IS NULL);
```

**Planned set:** none. This cycle's sprint backlog was sealed before the `Production-only ACs` table existed.

## §9 — Sign-off Block

## Director of Quality Sign-off

- [x] Traceability complete (or gaps documented with rationale)
- [x] QA evidence reviewed and accepted
- [x] Deviation register reviewed; all P0/P1/P2 dispositions confirmed
- [x] Test coverage gaps actioned (backlog items created)
- [x] System status report confirmed accurate
- [x] Deferred execution blockers dispositioned

Signed off by: Director of Quality (the user, human, in session)
Date: 2026-12-29
Comments: Signed off in session at delivery verification. The user was shown the 13 open found defects, the two criteria not met as written (ST-12 AC 2, ST-34 AC 3), and that no gap-risk warning has been recorded as seen on production.

## Product Owner Acceptance

- [x] Outstanding items confirmed in backlog
- [x] P1/P2 deviation acceptances confirmed (if any)
- [x] Deferred execution blocker outcomes acknowledged
- [x] Next cycle cleared to open

Accepted by: Product Owner (the user, human, in session)
Date: 2026-12-29
Comments: Accepted in session. The open post-merge criteria, `BLG-BE-251` and `BLG-OPS-246` are acknowledged as backlog work. The next cycle is cleared to open.
