Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# QA Evidence — EPIC-05: Backend Correctness and Dependency Upgrades

**EPIC:** EPIC-05 — Backend Correctness and Dependency Upgrades · **Cycle:** 2026-12-22__release-v9.21 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** `tests/test_red_flag_trade_link_postgres.py`, `tests/test_debrief_service.py`, `tests/test_month_end_late_start.py`, `tests/test_momentum_evaluated_postgres.py`, `tests/test_uk_market_calendar.py`, `tests/test_positions_month_end_ranking.py`, `tests/test_red_flag_checklist_skipped.py`, `tests/test_monthly_pnl_narrative.py`, `tests/test_tax_year_pdf.py`, `tests/test_gemini_claude_retry_backoff.py`, `tests/test_upstream_call_helper.py`, and the full Playwright suite
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-44 | `data_model.md` DS-51; `red_flag_journal.md` v1.3.0; `trade_endpoints.md` v2.14.0 | A plan's override events store its `plan_id` and gain the position when the plan is linked. The debrief reads only the trade's own flags. `4f8622607` | AC 1: `test_red_flag_trade_link_postgres.py` on real Postgres, through the router's writer and `update_trade_plan`. AC 2: same file, dates either side of the window. The window runs from entry to exit, each as dated or as recorded, and from the linked plan's creation if earlier. Scope back-fill: 6 production rows match by timing; the SQL is in DS-51, approved (DEL-20261224-04) and not yet run | Pass with notes | None; the back-fill is waiting for the owner to run it |
| ST-45 | `strategy_rules.md` v1.30; `signal_endpoints.md` v1.16; `position_endpoints.md` v2.31.0 | Each market's month-end comes from its exchange calendar (NYSE; new `uk_market_calendar.py`). `4f8622607` | AC 1: `test_month_end_late_start.py` (March 2024, May 2027, August 2026). AC 2: the §8.4 line is removed. The job and `GET /positions` share one test | Pass with notes | The backtest uses one combined calendar, so UK exits differ in a month whose last weekday is a London-only holiday (next August 2037); recorded in the v1.30 row |
| ST-46 | `red_flag_journal.md` v1.3.0 | At most one `checklist_skipped` event per plan. `4f8622607` | Decision: DEL-20261224-01. Repeated and simultaneous saves of one plan: `test_red_flag_trade_link_postgres.py` | Pass | None |
| ST-47 | `reports_endpoints.md` v0.24 | The monthly narrative answers 503, with no model call, when the restatement status is unknown; GET returns no summary. `4f8622607` | Decision: DEL-20261224-02. `test_monthly_pnl_narrative.py` | Pass | None |
| ST-48 | `backend/requirements.txt` | anthropic 0.105.2 → 2.25.0. `6a6cae8c5` | AC 1: CI Pytest passed on Python 3.11.18 (run in Comments). Render and the AC name 3.11.0: there, only a dry-run install of all the new pins was checked, and it succeeded; the staging build (BLG-TECH-25) is the first real run. AC 2: `test_upstream_call_helper.py`, `test_gemini_claude_retry_backoff.py`. AC 3: `post-merge` at seal, BLG-TECH-25 | Pass with notes | None |
| ST-49 | `backend/requirements.txt` | Unused `sqlalchemy` pin removed. `ea40a20c0` | CI Pytest passed without it; no code imports it. Staging build: `post-merge` at seal, BLG-TECH-26 | Pass | None |
| ST-50 | `backend/requirements.txt` | reportlab 4.2.5 → 5.2.0, and the first test that builds the PDF. Fixes `P&L;` in the title and disclaimer, printed by both versions. `df9cf97a6` | AC 1: `test_tax_year_pdf.py` passed on 4.2.5 and on 5.2.0, locally. AC 2: `post-merge` at seal, BLG-TECH-27; a local old/new comparison showed no difference. Pillow 13.0.0 is the latest and CVE-2026-137940 has no fix yet | Pass | None |
| ST-51 | `backend/requirements.txt` | uvicorn 0.24.0 → 0.58.0, the latest (the title says 0.54). `8e942b7f6` | AC 1: CI Pytest (run in Comments). AC 2: `post-merge` at seal, BLG-TECH-28; both versions run locally print the same access log line | Pass | None |
| ST-52 | `package.json` | framer-motion 12.43.0 → 14.14.0. `7c7a4751b` | AC 1: Playwright (run in Comments). AC 2: staging design check not done, tracked by BLG-TECH-29. Locally, each motion pattern in `src/` ran on both versions for 150 frames; the largest difference was 0.03 px | Pass | None |
| ST-53 | `package.json` | lucide-react 0.563.0 → 1.96.0. `5178bf37b` | AC 1: Playwright (run in Comments), including the specs that select icons by class. AC 2: staging design check not done, tracked by BLG-TECH-30. 17 of 120 icons change shape, accepted from an old/new picture by the Head of UX & Design (DEL-20261224-03) | Pass | None |

## Checks and coverage

**Checks:** AC coverage: all 10 stories, every AC named in its row · Frontend testing gate: ST-52 and ST-53 change dependencies only; Playwright plus staging checks tracked by BLG-TECH-29 and BLG-TECH-30 · Testing-gap consistency: none filed · Governance self-consistency: N/A (no `claude/system/` file changed) · AI evidence: ST-44 changes which red flags the debrief sees, and ST-47 removes a model call; ST-45 lets the daily briefing's month-end input line say "Yes, UK positions only" (or US); no prompt template or output rule changed

**QA test coverage:** Scenarios run: every path under "Test scenarios used" · Regression areas: rules followed, debrief, Red Flag Journal, month-end rebalance and its countdown, AI retries, PDF export, animations, icons · Known deviations: none found — all deviation checks completed

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: N/A — no `src/` file changed
- [x] Strategy values checked: ST-45 — §8.4 month-end rebalance (last trading day, precedence, ranking source); only the calendar behind "last trading day" changed
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-24
- Comments: Signed by the engine that built the work; no separate review agent was used for the sign-off. An independent high-effort code review of ST-44 to ST-47 ran before their commit: 9 findings, 8 fixed; the ninth is an untracked local folder outside this branch. A second high-effort code review, of the whole PR at `c2f3daf2a` with those fixes, found no important findings. An agent-mediated Director of Quality and Product Owner review is on the PR; it changed ST-48 to `Pass with notes` for the Python version. Rulings by the user: DEL-20261224-01 to -04. CI Pytest Suite, all success: ST-44 to ST-47 51571071403 (`4f8622607`), ST-49 51562557741 (`ea40a20c0`), ST-51 51571400441 (`8e942b7f6`), ST-50 51571415180 (`df9cf97a6`), ST-48 51571429677 (`6a6cae8c5`), ST-52 51571443831 (`7c7a4751b`), ST-53 51571458186 (`5178bf37b`). Playwright E2E, all shards: ST-52 51571444064, ST-53 51571457980. ST-52's Lighthouse run was cancelled when ST-53 was pushed; ST-53's passed (51571457971) with both upgrades. Open after merge: BLG-TECH-25 (ST-48 AC 3), BLG-TECH-26 (ST-49 staging build), BLG-TECH-27 (ST-50 AC 2), BLG-TECH-28 (ST-51 AC 2), BLG-TECH-29 (ST-52 AC 2), BLG-TECH-30 (ST-53 AC 2), and the ST-44 back-fill

## Merge Gate Confirmations

- **QA sign-off and Product Owner acceptance:** given by the user, holding both roles, in session 2026-12-24, before the merge and at the merged head `6001b9013`; recorded in PR comment 8032291002. The agent-mediated reviews are PR comment 8031868914 (both Approved with Comments).
- **Merge:** PR #2512, 2026-12-24T12:05:24Z, merge commit `af8972068`, run by the engine under the user's GitHub account (sachiv1984) once both approvals were given; 55 checks passed and 5 docs-only skips on the head.
- **Post-merge checks:** the user will do them: BLG-TECH-25 to BLG-TECH-30, including the staging design checks for ST-52 and ST-53. The ST-44 back-fill (`data_model.md` DS-51) is also open.
- **P1/P2 found defects filed during this EPIC:** none before the merge. Filed after it, during the staging checks: BLG-BE-255, BLG-BE-257 and BLG-BE-258 (all P2). Accepted by the user as Product Owner and Director of Quality, in session 2026-12-29 (PR #2517 comment 8190855443), as known issues to fix in v9.22.
- **Post-merge results, recorded 2026-12-27:**
  - **BLG-TECH-26 (ST-49): Pass.** The Render staging backend built and started without `sqlalchemy` on `af8972068`, and all 4 staging smoke checks passed (workflow run 51581332906, 2026-12-24).
  - **BLG-TECH-28 (ST-51): Pass.** Same staging start. The Render log supplied by the user (2026-12-24, 12:08 to 12:09 UTC) shows access lines in the unchanged format, `INFO:     <client address>:0 - "GET /health HTTP/1.1" 200 OK`, with the forwarded client address. The 401s on `/` are Render's own unauthenticated probes; only `GET /health` is exempt from the API key check.
  - **BLG-TECH-27 (ST-50): Pass with notes** (recorded 2026-12-29). The user supplied the 2025/26 PDF, generated 2026-12-27 after the staging deploy; the engine checked it. One landscape page; title and disclaimer read "P&L"; pound signs, dashes, profit and loss colours and the header row are right; the summary matches its 14 trades. Three of its trade rows, rebuilt with `build_tax_year_pdf` on reportlab 4.2.5 and 5.2.0, gave identical page content and the same Helvetica fonts. Note: a trade with two tags ("breakout, momentum") overflows the Tags column. It does so on 4.2.5 too, so the upgrade did not cause it. Filed as BLG-BE-254 (P3).
  - **BLG-TECH-25 (ST-48): Pass with notes** (recorded 2026-12-29). The user ran every AI feature on staging and pasted the text; the engine checked it. The final run was on `4a2418149`, with hotfixes #2513 and #2514 in.
    - Improve with AI: failed without prices on the first run. PR #2514 (BLG-BE-256) fixed it. The re-run filled the form with and without prices and kept R Target (2) and the app's regime label ("Risk-on (US)"). Note: with prices, one sentence treats the planned entry as the breakout level; accepted by the user, filed as BLG-AI-53 (P3).
    - Journal summary: pass, no stray marks after PR #2513 (BLG-FE-376).
    - Trade debrief: pass, no stray marks; its two parts agree.
    - Monthly summary: pass, three months add up to £907.20 over 14 trades. Note: "to date" for a finished tax year, filed as BLG-AI-52 (P3).
    - Chat and daily briefing: pass, no advice to change a stop, and the BARC.L stop matches the Positions page. Note: both give an out-of-date P&L (BARC.L +£96 against about +£2,412), filed as BLG-BE-255, now P2. The upgrade did not cause it.
    - The staging deploy of `ee1a8098b` timed out (workflow run 52493666948), and the old backend code answered the first two re-runs, although Render listed the new commit as live. Those results were discarded. The redeploy (run 52497341570) succeeded and passed all 4 smoke checks.
  - **BLG-TECH-29 (ST-52): Pass** (2026-12-29). Staging design check of the animations by the user, as Head of UX & Design. The user noted that pages with data load slowly.
  - **BLG-TECH-30 (ST-53): Pass** (2026-12-29). Staging design check of the icons in light and dark mode by the user, as Head of UX & Design.
  - **ST-44 back-fill: done** (2026-12-29). The user ran it in production; a read-only count then returned 6 (`data_model.md` DS-51).
  - **Still open:** none.
