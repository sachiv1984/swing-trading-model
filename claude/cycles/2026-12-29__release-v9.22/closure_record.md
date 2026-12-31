Owner: PMO Lead
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-31 (created)
Cycle: 2026-12-29__release-v9.22

---

# Post-Ship Closure Record — 2026-12-29__release-v9.22

## §1 — Closure Status

```
Status: Closed_with_actions
Release: v9.22 — Data Loading Speed, CI Capacity and Backlog Clearance
Ship date: 2026-12-31
Cycle: 2026-12-29__release-v9.22
Verification status: Verified_with_deviations
Backlog slice source: claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice.md (original; amended_backlog_slice_path empty)
Closure run: started 2026-12-31T09:29:00Z (closure_state.json started_utc); mode standard; invoked as "Run post ship"
```

Cadence advisories (STEP 0):
- Audit: not due at the start (count 98). This closure makes the count 99, so an audit becomes due.
- ⚠ REBALANCE DUE — completed_cycle_count = 98 (even). Run `run roadmap --reason "scheduled"` before the next `plan release`. v9.23 is named but not scoped.

## §2 — Documents Updated

| Step | Document | Action | Status |
|------|----------|--------|--------|
| 1 | docs/product/changelog.md | v9.22 entry written: 8 EPIC rows, 120 stories tagged (D 63, U 32, G 25), 4 accepted P2s | ✅ |
| 1.5 | Telegram changelog digest | Attempted: `sent: false` (credentials not configured in this environment). Non-blocking | ✅ (attempted) |
| 2 | claude/roadmap/current_roadmap.md | §1 current version → v9.22 ✅; next planned release v9.23, not yet scoped (Product Owner); §8 row added | ✅ |
| 3 | claude/backlog/backlog.md | 123 items complete. 11 kept open under case (i) with remainder estimates. 12 Arc 5 priorities written on the Product Owner's direction, which completes `BLG-GOV-428`. 0 Phase 4 additions missing | ✅ |
| 4 | Scope document | Superseded | ✅ |
| 4 | Decisions record | Superseded. `decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md` stays Active: it is a standing §13 determination | ✅ |
| 5 | Canonical specs (deviation compliance) | No `DEV-*` filed this sprint. 0 fields corrected | ✅ |
| 5.1 | docs/governance/deviation_consolidation_review_2026-12-31.md | Eleventh run: 0 new records, 6 resolved, 1 older open record added (`DEV-01`). Confirmed by the Director of Quality (the user, in session) | ✅ |
| 6 | Operational docs | `velocity_metrics.md`: v9.22 rows in all three tables (120 of 120; rolling 0.99; 4 accepted P2s; 47 process-only commits, 0.39 per story). System status report and `validation_system.md` needed no correction. Endpoint coverage: no drift | ✅ |
| 7 | docs/specs/Specs_Index.md | §62 added with 2 gaps. **STEP 7.3 full-document sweep: 0 Open TSG entries checked, 0 resolved.** Freshness check passed | ✅ |
| 8 | Lessons learnt review | Release Planning (3 items), Phase 3 (3) and Phase 4 (2), plus 1 closure finding | ✅ |
| 8 | claude/system/ prompts | `execution_prompt.md` v3.110, `execution_prompt_appendix.md` v1.3, `sprint_planning_prompt.md` v3.28, `delivery_verification_prompt.md` v3.25, `release_planning_prompt.md` v2.83, `OPERATIONAL_GUIDE.md` v4.295, with changelogs. One bump per file; the patch queue is empty. Size budget holds | ✅ |
| 8.5 | lessons_learnt_closure.md | Created | ✅ |
| 11 | claude/roadmap/manage_roadmap_log_20261231.md | 0 retired, 0 stale, 1 pointer pruned. §5.5 audit not due | ✅ |
| 12 | claude/backlog/backlog_health_20261231.md | `GROOM-20261231-01`: 123 archived; 25 out-of-date targets reset; P3-next refilled to 55.95 of 56 days; spec-debt deep review run, 0 items filed | ✅ |
| 12.5 | claude/ideas/ideas_register.md | 0 rows archived, 1 kept. All open revival conditions Unmet. Pipeline healthy | ✅ |
| 12.6 | AI feature usage review trigger | 0 date-lapsed gates. None currently due (next: 2027-01-03, `BLG-GOV-382`) | ✅ |
| 12.7 | docs/governance/ai_output_review.md | 5 v9.22 rows opened, due 2027-01-14. No row past due | ✅ |
| 12.8 | claude/roadmap/role_share_history.md | v9.22 row appended (120 stories; top share 8.3%). No script warning | ✅ |
| 12.9 | CI Check Review (below) | 25 workflows read. 1 sustained overrun, filed as `BLG-OPS-255`. All kept | ✅ |

### CI Check Review

Pull-request runs since 2026-12-29, compared with v9.21 (`scripts/review_ci_check_timings.py`). The Director of Quality (the user, in session, 2026-12-31) agreed to keep all 25. "Failed runs" counts what the script reads; the last column also names failed runs found in the run history.

| Workflow | Limit (s) | Median now | Over limit | Median, previous release | Failed runs | Timing | Caught / repeated by / decision |
|---|---:|---:|---:|---:|---:|---|---|
| `backlog-item-integrity.yml` | 90 | 38s | 0 of 10 | 24s | 0 | Within limit | Nothing failed. Local hook covers staged IDs and P1/P2 acceptance, not item bodies. **Keep** |
| `ci-tests.yml` | 300 | 287s | 4 of 10 | 311s | 1 | **Sustained overrun** | A state-changing call missing from the action inventory (52714969249) and a defect in the new PR review hook on the CI Python (52611746274, 52610084892). `golden-outputs`, `integration-tests` and `service-coverage` repeat small parts of it. Overrun: `BLG-OPS-255`. **Keep** |
| `edge-worker-tests.yml` | 60 | 31s | 0 of 2 | 20s | 0 | Too few runs to judge | Nothing failed. The only check of the Worker. **Keep** |
| `endpoint-coverage.yml` | 90 | 40s | 1 of 10 | 30s | 0 | Within limit | Nothing failed. A report; no other check gives it. **Keep** |
| `execution-state-schema-check.yml` | 90 | 42s | 0 of 10 | 40s | 0 | Within limit | Nothing failed. The only check of the state file shape. **Keep** |
| `frontend-production-build.yml` | 180 | 90s | 0 of 10 | 90s | 0 | Within limit | Nothing failed. Lighthouse also builds, but this one builds as the deploy does and checks the inline-script policy. **Keep** |
| `frontend-unit-tests.yml` | 120 | 64s | 0 of 10 | 52s | 0 | Within limit | Nothing failed. The only run of the Jest tests and page size limit. **Keep** |
| `golden-outputs.yml` | 150 | 68s | 0 of 10 | 62s | 0 | Within limit | Nothing failed. Overlaps `ci-tests`; kept as a separate, named gate on trading figures. **Keep** |
| `integration-tests.yml` | 150 | 58s | 0 of 10 | 66s | 0 | Within limit | Nothing failed. Overlaps `ci-tests`; kept as a separate portfolio gate. **Keep** |
| `lighthouse-ci.yml` | 420 | 302s | 0 of 10 | 286s | 0 | Within limit | Nothing failed. The only bundle size and page speed check. **Keep** |
| `non-registry-dependency-check.yml` | 90 | 29s | 0 of 10 | 27s | 0 | Within limit | Nothing failed. Its script's tests run in `ci-tests`; this is the gate itself. **Keep** |
| `openapi-drift.yml` | 120 | 32s | 0 of 10 | 32s | 0 | Within limit | Nothing failed. The local hook checks staged contracts only. **Keep** |
| `playwright-skip-only-check.yml` | 90 | 26s | 0 of 10 | 26s | 0 | Within limit | Nothing failed. The only gate on skipped browser tests. **Keep** |
| `playwright.yml` | 600 | 364s | 2 of 10 | 487s | 0 | Within limit | Colour contrast in both themes (52747279802), WCAG journeys, visual baselines and mocks that no longer matched the API (52720984146, 52721395715, 52719714984), a taller Performance page (52714969420) and wide breakage in EPIC-02 (52741730876). `smoke-tests` repeats the critical paths. **Keep** |
| `prompt-size-budget.yml` | 90 | 25s | 0 of 10 | 50s | 0 | Within limit | Nothing failed. Repeats the local hook, which can be bypassed. **Keep** |
| `quality_gate.yml` | 120 | 62s | 1 of 10 | 52s | 1 | Within limit | A pull request title in the wrong format (52485785106, PR #2514). No other check repeats it. **Keep** |
| `requirements-resolve-pinned-python.yml` | 90 | 23s | 0 of 10 | 30s | 0 | Within limit | Nothing failed. The only check that the packages install on the production Python. **Keep** |
| `secret-scanning.yml` | 120 | 46s | 0 of 10 | 34s | 0 | Within limit | Nothing failed. The local hook scans staged changes only. **Keep** |
| `service-coverage.yml` | 150 | 58s | 0 of 10 | 70s | 0 | Within limit | Nothing failed. Overlaps `ci-tests`; the only coverage threshold. **Keep** |
| `smoke-tests.yml` | 300 | 160s | 1 of 10 | 141s | 0 | Within limit | Nothing failed. Repeats part of `playwright`, in under half the time. **Keep** |
| `sprint_close_reminder.yml` | 60 | 14s | 0 of 10 | 13s | 0 | Within limit | Nothing failed. A reminder, not a check. **Keep** |
| `strategy-copy.yml` | 90 | 34s | 1 of 10 | 30s | 0 | Within limit | Nothing failed. The only check of strategy wording. **Keep** |
| `ui-copy-boundary-lint.yml` | 90 | 33s | 0 of 10 | 28s | 0 | Within limit | Nothing failed. Its script's tests run in `ci-tests`; this is the gate itself. **Keep** |
| `validate-analytics.yml` | 120 | 58s | 0 of 10 | 50s | 0 | Within limit | Nothing failed. The only check of the analytics figures as a whole. **Keep** |
| `vulnerability-scan.yml` | 150 | 62s | 0 of 10 | 58s | 0 | Within limit | Nothing failed. The monthly scan repeats it, later. **Keep** |

- **Sustained overrun:** `ci-tests.yml`, 4 of 10 runs over 300s (304s, 336s, 338s, 365s). In three, the first job waited 72 to 107 seconds for a runner. In the 304s run, part 1 of the suite took 211 seconds. `BLG-OPS-255`.
- **Not judged:** `edge-worker-tests.yml`, 2 successful runs. Read it again at the next closure.
- **Failed runs that proved a check on purpose** (52607357422, 52607357440) are not counted as catches.

## §3 — Backlog Additions This Run

- **Phase 4 additions:** none needed.
- `BLG-OPS-255` (P3, v9.23): Bring pull-request runs of the backend tests back under 5 minutes (STEP 12.9).
- `BLG-AI-57` (P3, v9.23): Review real production outputs of the AI features changed in v9.20 to v9.22 (age limit, §6 row 6).

## §4 — Deviation Compliance Summary

No `DEV-*` record was filed this sprint. All compliant: **Yes**. The four accepted P2 findings are in the changelog. No `strategy_rules.md` entry needed routing. The cross-cycle review is in step 5.1 above.

## §5 — Lessons Learnt Action Summary

Records reviewed: Release Planning `lessons_learnt.md`; `lessons_learnt_cycle.md` Phase 3 and Phase 4; the v9.21 closure's deferred patches (4, all shipped in v9.22) and Carry-Forward (4); this closure's own finding.

**Immediate: 7**
1. `LL-v9.22-P3-01`: a decision answered in session is still logged. `execution_prompt.md` v3.110.
2. `LL-v9.22-P3-02`: a number in the sprint goal uses its criterion's measure. `sprint_planning_prompt.md` v3.28.
3. `LL-v9.22-P3-03`: the path check at close covers `test_scenarios`. `execution_prompt_appendix.md` v1.3.
4. `LL-v9.22-P4-01`: failed runs on `main` get a recorded cause. `delivery_verification_prompt.md` v3.25.
5. `LL-v9.22-P4-02`: a post-merge criterion that was run and not met is a deviation. `delivery_verification_prompt.md` v3.25.
6. `LL-v9.22-Release-01`: items already met are looked for at seating and at close. `release_planning_prompt.md` v2.83 and `execution_prompt_appendix.md` v1.3.
7. `LL-v9.22-Release-02`: criteria are checked against the sprint write scope. `release_planning_prompt.md` v2.83.

**Deferred: 0. decision_required: 0. Observations: 2** (Release Planning FI-3; Closure FI-1, whose method change is recorded in the deviation review).

Full detail: `claude/cycles/2026-12-29__release-v9.22/lessons_learnt_closure.md`.

## §6 — Outstanding Actions

| # | Description | Owner | Deadline | Escalation path | Resolution |
|---|-------------|-------|----------|-----------------|------------|
| 1 | `BLG-BE-251` (P1): read `momentum_signal_runs.evaluated_month_end` on production for the 2026-12-31 month-end. A ranking completed by the end of 2027-01-04 UTC counts. | Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | From 2027-01-01; retries end 2027-01-07 | `BLG-BE-251` | *(open)* |
| 2 | `BLG-OPS-246`: live look at the month-end row and an "Added by the app:" line. | Product Owner | 2026-12-31, or a later month-end | `BLG-OPS-246` | *(open)* |
| 3 | **Case (i) trackers from v9.21:** `BLG-OPS-240` AC 2 (storage snapshot on or after 2027-01-01), `BLG-OPS-212` staging half, `BLG-GOV-429` AC 2 (next rebalance). | The items' owners | v9.23; `BLG-OPS-240` by 2027-01-08 | The items themselves | *(open)* |
| 4 | **Case (i) trackers from v9.22:** `BLG-OPS-250`, `BLG-OPS-249`, `BLG-OPS-243`, `BLG-AI-53`, `BLG-GOV-425`, `BLG-GOV-426`, `BLG-GOV-427`, `BLG-GOV-436`, `BLG-GOV-434`, `BLG-GOV-403`, `BLG-SPEC-251`. The remaining criterion is noted in each. | The items' owners | v9.23 | The items themselves | *(open)* |
| 5 | **Accepted P2s:** `BLG-OPS-251`, `BLG-OPS-252`, `BLG-SEC-56`, `BLG-QA-302`. | The items' owners | v9.23 | Release Planning §1.4c | *(open)* |
| 6 | Review 5–10 real production outputs of each AI feature with an Open Register row. The v9.20 journal summary row was carried into its 3rd closure, so all Open rows are converted to one item. | AI Compliance & Governance Officer | 2027-01-05 (v9.20), 2027-01-12 (v9.21), 2027-01-14 (v9.22) | `BLG-AI-57`; `docs/governance/ai_output_review.md` Register | Converted 2026-12-31; *(item open)* |
| 7 | AI feature usage review falls due. `BLG-UX-17` waits on it. | Metrics Definitions & Analytics Owner; Product Owner | 2027-01-03 | `BLG-GOV-382` | *(open)* |
| 8 | `DEV-01` in `screener_results.md` looks out of date: the Screener has a news panel. Check it against §9 and mark it Resolved, or give it a backlog item. | Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner | v9.23 | `docs/governance/deviation_consolidation_review_2026-12-31.md` Recommendation 1 | *(open)* |
| 9 | Lifecycle audit due (count 99). | PMO Lead | Before v9.23 Sprint Planning | `run audit` | *(open)* |
| 10 | Telegram changelog digest not delivered (no credentials in this environment). Send it from an environment with them, if wanted. | Infrastructure & Operations Owner | Optional | — | *(open)* |

**Closed from the v9.21 closure's §6:**
- Row 3 (`BLG-QA-241`): met by three `main` runs at +13%, +11% and +8% over the mean.
- Row 4: `BLG-GOV-439`, `BLG-GOV-396` and `BLG-QA-293` met; `BLG-GOV-429` is in row 3 here.
- Rows 7 and 8 (AI reviews): row 6 here.
- Row 10 (`BLG-OPS-53` entry): done (`BLG-GOV-452`). Row 11 (`BLG-OPS-243` gate): cleared, and the check shipped.
- Row 12 (v9.21 digest): superseded by row 10 here.
- Rows 1, 2, 5, 6 and 9 are still inside their dates, or have their own item: rows 3, 1, 2 and 7 here.

## §7 — Closure Confirmation

```
Post-ship closure complete — 2026-12-29__release-v9.22 — 2026-12-31
Release: v9.22 — Data Loading Speed, CI Capacity and Backlog Clearance
Verification status: Verified_with_deviations
Lessons learnt applied: 7 immediate | 0 deferred | 0 escalated
Outstanding actions carried forward: 10 in §6
Next cycle may now open.
```
