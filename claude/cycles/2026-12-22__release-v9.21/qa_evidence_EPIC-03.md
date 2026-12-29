Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-03: Access Control and Security

**EPIC:** EPIC-03 — Access Control and Security · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_no_store_header.py`, `tests/test_cors_allow_list.py`, `tests/test_edge_secret_middleware.py`, `tests/e2e/help-page.spec.js`; also `edge/deploy.test.mjs` and `edge/worker.test.mjs` (Node, `edge-worker-tests.yml`)
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-27 | `docs/ops/access_control_runbook.md` v1.2 §3 Part A step 6; `edge/deploy.sh` | `deploy.yml` deploys the Worker through `edge/deploy.sh`, which stops unless `EDGE_SHARED_SECRET` is stored as a Secret and prints only wrangler lines that cannot hold a value; `preview_urls = false`. `69662df99` | AC 1: `edge/deploy.test.mjs` runs the script with a stub wrangler: no secret, a plain-text value, a similar name, unreadable output and a failed listing each stop before `wrangler deploy`, naming the runbook step. AC 2: `post-merge` at seal, tracked by BLG-OPS-234. AC 3: runbook §3 Part A step 6 says so in bold, with the reason | Pass | None |
| ST-26 | `docs/ops/access_control_runbook.md` v1.3 §5.1; `docs/operations/credential_policy.md` v1.10 §1.1; `docs/security/threat_model.md` v1.3 | Live-check record; policy and threat model updated. No code. `48ec8756b`, `743719539` | AC 1: site and `/api/positions` answer 302 to the Access sign-in, the direct API 403, checked 2026-12-23. AC 2: owner's browser confirmed in session 2026-12-23; run IDs for 14 production workflows and `deploy.yml` in §5.1; PR CI unaffected. `si05-weekly-digest.yml` has not run since the lock (next 2026-12-27): `post-merge` at seal, tracked by BLG-SEC-48. AC 3: §1.1 records the remedy in place and the 2026-10-15 acceptance ended | Pass | None |
| ST-29 | `docs/infrastructure/cors_allow_list.md` §No credentials | `allow_credentials` removed from `backend/main.py`. `4fd9f7394` | AC 1 and AC 2: `post-merge` at seal, tracked by BLG-SEC-45. In-sprint: `tests/test_cors_allow_list.py` shows an accepted preflight and GET without the credentials header | Pass | None |
| ST-30 | `docs/specs/api_contracts/conventions.md` v1.6 §2.3; `docs/reference/openapi.yaml` v3.67.0 | `no_store_middleware` with `/health` as the only exempt path. `4ad2eb63c`, `743719539` | AC 1: `tests/test_no_store_header.py` asserts both headers on a 200 from 10 route groups and on 401, 403 and 404, and their absence on `/health`. AC 2: declared in `components/headers` and on 34 of 35 shared responses (`/health`'s excepted); drift gate passes | Pass | None |
| ST-28 | `docs/specs/data_model.md` v2.84 DS-46 Live reads | Dated live reads. No code. `d0f54f1fb` | AC 1: no table without row-level security on production (45 tables, 2026-12-23T12:21:34Z, after the first v9.21 backend deploy) and staging (41 tables, 12:22:20Z) | Pass | None |
| ST-26 (BLG-FE-373, added at the owner's request) | `docs/specs/frontend/pages/help.md` v0.4 §3.4, HW-04 | The Help page's list of outside services names Cloudflare instead of GitHub Pages, and gains GitHub (daily backup copy). `941cce993` | AC 1: SC-HW-08 checks both rows' text and that "GitHub Pages" is gone. AC 2: `help.md` table matches the page | Pass | None |

## Notes for the reviewer

- **ST-27 AC 2 wording.** "No Worker variable value" in the next deploy log is read as the secret and any plain-text variable set in the dashboard. `API_ORIGIN`, `ACCESS_TEAM_DOMAIN` and `ACCESS_AUD` still appear in the step's settings, because GitHub prints them. They are not confidential: the public sign-in redirect shows the last two, and the first is in this repository.
- **ST-28.** `nightly_job_runs` (new in v9.21) did not exist on production at the read; its first nightly job creates it. `us_earnings_calendar`, also new, was created by the deployed backend with row-level security on. `tests/test_backend_rls_postgres.py` covers both on real Postgres.
- **ST-26 check 3** was sent without an API key. That a valid key does not help is covered by `tests/test_edge_secret_middleware.py`.
- **First-time-right pass A** was recorded at commit time, after the build, for ST-27, ST-29 and ST-30.
- **Local test run:** 4,889 passed, 2 failed. Both failures (`tests/test_backend_import_path_isolation.py`) come from a leftover, git-ignored `backend/mutants/` folder on this machine, which CI does not have.

## Checks and coverage

**Checks:** AC coverage: all 5 stories, every AC named in its row · Frontend testing gate: SC-HW-08 (`tests/e2e/help-page.spec.js`) covers the one `src/` change, `src/pages/Help.js`; passed locally against a production build on 2026-12-23; its CI run is named in the PR review comment · Testing-gap consistency: none filed · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: N/A

**QA test coverage:** Scenarios run: every path under "Test scenarios used", plus the full backend suite locally (see Notes) and CI (see Comments) · Regression areas: Worker deploy and access checks, API key and edge-secret refusals, CORS, response headers on every route · Known deviations: none found

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — `Help.js` changes static copy only
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-23
- Comments: Approved by an agent-mediated Director of Quality review on 2026-12-23, on its second pass. The first pass was Blocked on three wrong record lines (a workflow count, a failed-run count and a version header); no acceptance criterion failed. They and its stale-text findings are fixed in `743719539`; the Help page's outdated GitHub Pages row was filed as BLG-FE-373 and then fixed here in `941cce993`. A second agent-mediated Director of Quality review on 2026-12-23 covered the branch at `941cce993` (Approved with Comments, no code defect); its record findings are fixed in the commit that follows. Code review (high): one important finding, fixed in `69662df99` before commit. Post-merge at seal: ST-26's weekly digest run (BLG-SEC-48), ST-27 AC 2 (BLG-OPS-234), ST-29 AC 1 and AC 2 (BLG-SEC-45). ST-27 AC 1's scripted test passed in CI: `edge-worker-tests.yml` run 51334260275 on `9a5233107`.

## Post-merge production check (2026-12-23)

- **ST-27 AC 2: met.** Deploy run 51348819003 confirmed the edge secret is stored as a Secret and deployed. Its log has no preview-URL warning and no secret or dashboard variable value; 17 other wrangler lines were counted, not shown.
- **ST-29 AC 1: met.** At 13:54 UTC a preflight from the Pages origin to production returned 200 with `access-control-allow-origin` and no `access-control-allow-credentials`.
- **ST-29 AC 2: met.** Dashboard and Positions load data in the owner's signed-in browser after the deploy (owner's confirmation). The front end is now the Worker, because GitHub Pages is off.
- **ST-30, live:** `/positions` sends `Cache-Control: no-store` and `Pragma: no-cache` on a 403; `/health` sends no `Cache-Control`.
- **BLG-FE-373, live:** the Help page lists Cloudflare and GitHub (owner's confirmation).
- **ST-26 AC 2: met, 2026-12-29.** `si05-weekly-digest.yml` ran on schedule after the lock and succeeded: run 52182846244, 2026-12-27T22:42:07Z. It was the last workflow outstanding (BLG-SEC-48, all criteria met; runbook §5.1).

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** confirmed by merge — sachiv1984 (the user, holding both roles), 2026-12-23T13:52:48Z, merge commit `fde06776`. No separate written confirmation was given. An agent-mediated review for both roles is on the PR (Approved with Comments); the later fixes `1031db538`, `839abbf95` and `c410f640c` were not re-reviewed.
- **Merge:** PR #2505, sachiv1984, 2026-12-23T13:52:48Z, merge commit `fde06776`; all 72 checks passed on the head, `c410f640c`.
- **P1/P2 found defects filed during this EPIC:** BLG-SEC-52 (P1, v9.22), BLG-OPS-245 (P1, v9.22) and BLG-SEC-53 (P2, v9.22), all older than or outside this EPIC's code. BLG-SEC-52 is complete (2026-12-29, the owner's decision). BLG-OPS-245 and BLG-SEC-53: accepted by the user as Product Owner and Director of Quality, in session, recorded 2026-12-29T16:15:16Z at sprint close, as known issues to fix in v9.22. Reasons: BLG-OPS-245's limits apply only while the repository is private, and it is public again; for BLG-SEC-53, the local pre-commit and pre-PR scans still run.
- **CI after the switch to private:** nine workflows lacked a read permission that a private repository needs, and eight of them failed or would have failed. Fixed on this branch, with `tests/test_workflow_permissions.py`. The smaller runners also made timing-based browser tests fail (SC-RAH-01, SC-SS-08b and visual baselines), none on a page this EPIC changes: Playwright now runs 2 workers instead of 4 and the tests wait for the event itself. SC-RAH-01 now also checks Positions and Settings, which sent no requests before. Filed: BLG-QA-296 (P3).
- **Branch protection:** off since the repository became private on 2026-12-23, so GitHub no longer blocks a merge with failing checks. Whoever merges must confirm the checks are green.
