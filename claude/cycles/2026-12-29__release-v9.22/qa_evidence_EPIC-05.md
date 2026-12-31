Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-05: Security and Operations

**EPIC:** EPIC-05 — Security and Operations · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_check_access_refused.py`, `tests/test_pre_pr_secret_scan.py`, `tests/test_workflow_untrusted_text.py`, `edge/worker.test.mjs`, `tests/test_check_dependency_vulns.py`, `tests/test_check_dependency_vuln_rescan.py`, `tests/test_frontend_build_secrets.py`, `tests/test_cost_monitoring.py`, `tests/test_ai_output_samples_purge_postgres.py`, `tests/test_cost_by_feature_area.py`
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-66 | `docs/ops/access_control_runbook.md` §6.1 | Daily refusal check with a Telegram alert. `efd80a5bd` | AC 1: scheduled 06:25 UTC daily; the first scheduled run is post-merge (BLG-OPS-243). Recorded dry run against production, 2026-12-30T13:11:51Z: the site, `/api/positions` and Render's `/positions` all refused (302, 302, 403). With the open `/health` route added, it was reported as answered (200) and the alert text was printed, not sent. Live test after the merge, 2026-12-30T14:04Z (run 52765878932, `test_open_route`): the three real addresses refused, the open test route was reported, and the user confirmed in session that the TEST Telegram message arrived | Pass | None |
| ST-67 | N/A — CI tooling | Secret Scan covers every commit of a pull request or push. `efd80a5bd` | AC 1: `test_a_secret_in_any_commit_fails_even_when_a_later_commit_removes_it` (commits 1, 31 and 34 of 35). AC 2: history scanned once on 2026-12-30 with gitleaks 8.30.1: all branches, 83 commits found only on pull request refs, and 286 merges with their hand edits; no leaks found, so nothing to deal with | Pass | None |
| ST-68 | N/A — CI tooling | Titles and branch names reach scripts through `env`. `efd80a5bd` | AC 1: `test_no_script_has_pull_request_text_pasted_into_it`, every workflow and action. AC 2: `test_the_title_check_reads_the_title_as_plain_text` and two more run the real steps with double quotes, `$(...)` and backticks | Pass | None |
| ST-69 | `docs/ops/alpaca_key_rotation_policy.md` "Rotation Schedule" | 12 months everywhere; real variable names. `38be294d4` | AC 1: the grep, run 2026-12-30, finds only a table of code readings in `staging_parity_report_v4.3.md`, not an instruction. AC 2: all five documents say 12 months, decided 2026-12-30 by the Cybersecurity & Trust Lead (the user, in session) | Pass | None |
| ST-70 | `docs/operations/credential_policy.md` §1.1 | Closed as not needed. `38be294d4` | AC 2 (the alternative): `BLG-SEC-48` recorded as the reason; Pages is off, and the host-root `robots.txt` and the old site address answered 404 on 2026-12-30 | Pass | None |
| ST-71 | N/A — `edge/worker.js` | API redirects stay on the site. `237f1cd9f` | AC 1 and 2: nine redirect cases in `edge/worker.test.mjs`; 43 pass across `worker.test.mjs` (31) and `deploy.test.mjs` (12). AC 3: Edge Worker Tests passed on the pull request, run 52761690243 | Pass | None |
| ST-72 | N/A — CI tooling | Severity rule and one list of accepted risks for both scans. `97ecd4f7b` | AC 1: `test_one_medium_and_one_high_blocks_on_the_high_and_lists_both`; also run on four old packages against live data (11 high or critical blocked, 7 medium or low listed only). AC 2: `test_a_finding_with_no_severity_blocks_and_says_so`. AC 3: `--ignore-vuln` is replaced by `docs/security/accepted_dependency_risks.json`; every report lists each ID, package and backlog item. AC 4: both headers rewritten | Pass | None |
| ST-73 | `docs/security/api_key_security_register.md` entry 6 | A test keeps secrets out of `REACT_APP_*`. `97ecd4f7b` | AC 1: with the Anthropic line put back into a copy of `deploy.yml`, the test failed on that file. AC 2: passes on the branch; `REACT_APP_API_KEY` is the only allowed name | Pass | None |
| ST-74 | `docs/ops/render_log_retention_policy.md` §2 | Render retention confirmed. `237f1cd9f` | AC 1: both policies say 7 days on the free plan, confirmed 2026-12-30. AC 2: the Infrastructure & Operations Owner (the user) read 7 days for production and staging in the Render dashboard on 2026-12-30 (DEL-20261230-01) | Pass | None |
| ST-75 | `docs/specs/api_contracts/ops_endpoints.md` v1.7; `docs/specs/data_model.md` DS-18 | The daily clean-up deletes old AI samples. `237f1cd9f` | AC 1: `test_samples_older_than_90_days_go_and_newer_ones_stay`, real Postgres. AC 2: `test_a_purge_that_cannot_delete_is_reported`. AC 3: contract, `openapi.yaml` 3.75.0, retention policy and data model updated. AC 4: post-merge, live before 2027-03-24 (BLG-OPS-247) | Pass | None |
| ST-76 | `docs/ops/cost_by_feature_area.md` §2 | Signal generation is its own area. `237f1cd9f` | AC 1: §2 records the decision by the FinOps & Resource Architect and Product Owner (the user, in session), 2026-12-30. AC 2: `test_classify` covers `POST /signals/generate` | Pass | None |

**Notes for the reviewer**

- **Found while building ST-66:** Cloudflare answers Python's default client with a 403 of its own, which would have read as a refusal even on an open site. The check names its own client and counts a 403 only when it is JSON.
- **The code review (high) found nine problems, all fixed before the commits.** The most serious: gitleaks exits as clean when git rejects an option, so the scan would have passed without scanning.
- **ST-67 also covers merges:** text typed while resolving a conflict is scanned, which a plain commit range misses.
- **ST-72, an outage:** if OSV cannot be reached, a pull request that has a finding is blocked and the comment says to re-run.
- **Reviews on #2643 (`34c73472f`):** Director of Quality and Product Owner agents, both Approved with Comments (comment 8222792856). Fixed here: the daily check now also reports Access being off while the Worker still refuses; a message about one lock no longer says the data may be open; the pygments exception is gone, because the scan no longer finds it; both policies say sampling is on in production; test limits stated.
- **Post-merge:** ST-66's first daily run and one run with the test box ticked (BLG-OPS-243); ST-75 live (BLG-OPS-247).

**Checks:** AC coverage: all eleven stories, every AC named in its row · Frontend testing gate: N/A, no visible change · Testing-gap consistency: none filed · Governance self-consistency: no governance prompt changed

**QA test coverage:** Scenarios run: full suite, CI run 52760283880 at `38be294d4` (Phase A and all three Phase B parts passed), and the files above. The ST-67 scans need gitleaks, which that run does not install: they pass locally (16) and run in the Secret Scanning workflow on the pull request · Regression areas: secret scan, title check, dependency scans, audit-log purge, Worker forwarding, cost report · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Approved at `38be294d4`: CI run 52760283880 passed, including the ST-75 Postgres tests; the ST-67 and ST-71 tests were re-run locally and pass. Accepted as recorded, not re-checked: the ST-66 production dry run, the pull-request-only commits, the live package scan and the owner's in-session answers. The two conditions are met: Edge Worker Tests run 52761690243 (ST-71) and the pull request's Secret Scan jobs (ST-67) passed. Post-merge: BLG-OPS-243 (ST-66), BLG-OPS-247 (ST-75).

## Post-Merge Checks

Read from GitHub on 2026-12-31 by the Sprint Execution Engine, at sprint close.

- **ST-66 AC 1: open.** The alert half is met (row above). No scheduled run has appeared yet; the first was due on 2026-12-31 at 06:25 UTC, and GitHub often starts scheduled runs late (BLG-OPS-243).
- **ST-75 AC 4: met.** The production clean-up of 2026-12-30 21:46 UTC (run 52845791790) returned `ai_output_boundary_samples_rows_deleted: 0` and an empty `possible_silent_failure`, so the purge is live before 2027-03-24 (BLG-OPS-247).

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-30 for PR #2643 at head `2cf6ef32f`; recorded in PR comment 8223017067
- **Product Owner acceptance:** Product Owner (the user, human), given in the same answer and recorded in the same comment
- **Merge:** PR #2643 at head `2cf6ef32f`, merged by Claude Code at the user's request in the same answer, under the account sachiv1984, 2026-12-30T13:51:42Z, merge commit `7359024c9`. CI on that head: 62 checks passed, 5 skipped
- **P1/P2 found defects filed during this EPIC:** BLG-OPS-252 (P2, v9.23, recurring duties are missed) and BLG-SEC-56 (P2, v9.23, Alpaca key age unknown and paper key undocumented). Both were filed after the merge, from the API key audit of 2026-12-30, and were not caused by this EPIC; before the merge there were no P1/P2 defects. The user, who holds the Product Owner and Director of Quality roles, set both to P2 for v9.23 in session on 2026-12-30: planned work, nothing known to be exposed. Also filed after the merge and not caused by this EPIC: BLG-QA-302 (P2, v9.23, the quarterly Playwright and staging re-run is overdue), its priority and release set by the user in session the same day. BLG-OPS-252, BLG-SEC-56 and BLG-QA-302: accepted by the Product Owner and the Director of Quality (the user, human, holding both roles) on 2026-12-31 as known issues to fix in v9.23, given in session and recorded in PR #2646 comment 8248185031
