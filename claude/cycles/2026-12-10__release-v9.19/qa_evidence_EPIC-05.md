Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-15

# QA Evidence — EPIC-05: Position, Test Reliability and Metric Fixes

**EPIC:** EPIC-05 — Position, Test Reliability and Metric Fixes
**Cycle:** 2026-12-10__release-v9.19
**Branch:** `exec/2026-12-10__release-v9.19/EPIC-05`
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** `tests/test_split_to_confirm_notice.py`, `tests/test_split_to_confirm_notice_postgres.py`, `tests/test_reflection_reminder.py`, `tests/e2e/split-to-confirm-notice.spec.js`, `tests/e2e/dashboard-today-list.spec.js`, `src/lib/rulesFilter.test.js`, `tests/e2e/rules-filter.spec.js`, `tests/e2e/accessibility-axe-scan.spec.js`, `tests/test_weekly_digest_postgres.py`, `tests/test_requirements_resolve_pinned_python.py`; a read-only staging read for ST-35

## Story Evidence

### Tell the user when a stock split is detected on a held position

**Story:** ST-32 (BLG-BE-231). Commit `1d410117`; state `14c20ad2`.

A newly recorded pending split writes one `split_to_confirm` notification inside `detect_position_splits()`, so all four detection paths (nightly, alerts, analyze, risk-off) are covered once per split (unique index on position and effective date, DS-45). The nightly run also writes the notice for any pending split that has none (review fix: a failed write is retried, and splits pending before deploy get their notice). The Dashboard Today list gains group 2 "Split to confirm", and Positions handles `?split=`. Date format "14 Dec 2026" on every surface: Head of UX & Design ruling 2026-12-14.

CI: all 11 workflows success on `1d410117` (Playwright E2E 49354424800, CI Pytest 49354424986).

### Restore the stored Trade History rules option every time

**Story:** ST-33 (BLG-FE-339). Commit `7d084f4a`.

The stored rules option is held in state from the first render until the URL carries it, and every URL update starts from the live hash (react-router 7 hands a functional update the params of the render it was made in). SC-RF-08 is un-quarantined, and its row in `docs/testing/flaky_test_quarantine_process.md` moved to "Released from quarantine". SC-RF-08, SC-RF-09 and SC-RF-10 passed 20 of 20 local runs each (`--repeat-each=20 --retries=0`). SC-RF-09 fails on the pre-fix build, and SC-RF-10 on the first fix. Three review rounds; all findings were fixed in the branch.

CI: Playwright E2E 49368965063 and CI Pytest 49368965224 success on `7d084f4a`.

### Let axe decide contrast on every Positions scan

**Story:** ST-34 (BLG-QA-281). Commit `f2c15b17`.

- New `app-card` token (white / solid slate-900) replaces 22 dark card gradients (Head of UX & Design ruling 2026-12-14). Measured: the loss pill was 4.49:1 at the gradient's slate-800 end and is now 5.40:1.
- `PositionCard` corner glow removed (ruling 2026-12-15). It was over the Exit text at 4.34:1 in light.
- Exit dialog cost panel is solid in dark. The FX row's `opacity-75` is removed: it was 3.8:1, found by the high review.
- `STRICT_INCOMPLETE_CONTRAST` grows from 21 to 56 of 99 scans, including every Positions scan.
- The first CI run (`f2c15b17`, Playwright 49500875689) failed 5 strict scans that passed locally, because of CI's wider font. On a position card, the stop provenance line ran past its box, fixed by letting it wrap. Research ticker's "No trade plan" line sits at the viewport edge, so both themes are left out of the set with that reason. The next run (`2444e933`, Playwright 49507107483) passed every strict scan. SC-SCP-09's own wider-font guard then still overflowed by 3 px in CI, so both lines now use `overflow-wrap:anywhere` (`eb4a2314`).
- The other 43 scans, each with its cause, are in `docs/testing/axe_incomplete_contrast_triage.md` and tracked by BLG-FE-358.

Locally: axe scan file 100/100, page specs for the changed cards 212/212, exit specs 31/31.

CI: all 11 workflows success on `eb4a2314` (Playwright E2E 49509124887, CI Pytest 49509124904).

### Repeat the Stop Freshness manual check with stamped positions

**Story:** ST-35 (BLG-QA-229). Returned to backlog (`23487e44`).

The user approved two read-only staging reads in session (2026-12-14). The database read at 2026-12-14T19:41:23Z ran the `metrics_definitions.md` §Stop Freshness manual-check query in a read-only transaction. Both open positions (BARC.L, LGEN.L) still had a NULL `stop_calculated_at`, so no age could be compared. `GET /positions/stop-freshness` on the staging API timed out after 90 s. Returned in flight per STEP 5.2, under the deferral the user agreed when approving the reads. BLG-QA-229 carries the return note.

### Define Alerts Dismissed (7d) as alerts raised in the window that are now read

**Story:** ST-36 (BLG-SPEC-205). Commit `d6a1e832`.

Metrics Definitions & Analytics Owner ruling 2026-12-14: change the definition to match the computation. `notifications` has no read time, and the page line and its Feed link already use the raised date. New `metrics_definitions.md` §Weekly Digest Alert Counts (v1.40.0); `digest_endpoints.md` v0.9; `openapi.yaml` 3.58.1; router docstring. A real-Postgres test shows an old alert read inside the window is not counted.

CI: CI Pytest 49376724986 success.

### Check backend requirements resolve on the pinned Python before merge

**Story:** ST-37 (BLG-TECH-24). Commit `5aa15c56`.

`scripts/check_requirements_resolve_pinned_python.py` resolves both requirement files, with every dependency, for the version in `backend/.python-version`. The new workflow `requirements-resolve-pinned-python.yml` runs it on every PR that changes a requirements file. Run for real: the current pins resolve; a `numpy==2.5.3` sample fails. `dependency_upgrade_cadence.md` v1.1 names the step (3a) and holds numpy at 2.4.x for the Q1 2027 review.

CI: CI Pytest 49375241917 success. The new workflow first runs on this EPIC's PR, since it triggers on PRs and pushes to main/develop.

## EPIC Consolidation

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-32 | `notifications.md` v0.18; `dashboard.md` v4.14; `alerts_endpoints.md` v0.16; `position_endpoints.md` v2.25.0; `data_model.md` DS-45 (v2.75); `openapi.yaml` 3.58.0 | `split_to_confirm` notice once per split, nightly catch-up, Today list group 2, Positions `?split=` (`1d410117`) | AC 1 one notice naming ticker, ratio and date: unit and real-Postgres tests. AC 2 on the Today list while pending, not after: SC-TL-32/33. AC 3 §13.1/§13.2, states the fact, recommends nothing: copy test and SC-SPN-01 | Pass | None. DS-45 numbering assumes EPIC-03 takes DS-44; renumber at merge if it does not (CLAUDE.md §8 step 2a) |
| ST-33 | `trade_history.md` §Rules Filter; `flaky_test_quarantine_process.md` v1.5 | Restore race fixed; URL updates from the live hash; SC-RF-08 un-quarantined (`7d084f4a`) | AC 1 SC-RF-08 20 consecutive passes: 20/20. AC 2 fixme removed and row moved: done. AC 3 stored option survives arrival and is not overwritten with All: SC-RF-09 | Pass | None |
| ST-34 | `design_system.md` v1.37; `reflections.md` v0.5; `axe_incomplete_contrast_triage.md` v1.0 | `app-card` token on 22 cards, glow removed, Exit panel solid, opacity row fixed; strict set 21 → 56 of 99 (`f2c15b17`; CI fixes `2444e933`, `eb4a2314`) | AC 1 every Positions scan strict and passing in CI: Playwright 49509124887 on `eb4a2314`. AC 2 strict set at least half (56/99), and each excluded scan has a recorded reason. AC 3 every page-content node found below 4.5:1 fixed (loss pill, Exit text under the glow, FX row) | Pass | None. Unmeasured nodes on the 43 non-strict scans tracked by BLG-FE-358 (scope item 3, "file a frontend item") |
| ST-35 | `metrics_definitions.md` §Stop Freshness → Manual check | Staging read run; no stamped position to compare (`23487e44`) | Not met: no non-NULL `stop_calculated_at` on staging | Returned to backlog | BLG-QA-229 (return note) |
| ST-36 | `metrics_definitions.md` v1.40.0 §Weekly Digest Alert Counts; `digest_endpoints.md` v0.9; `openapi.yaml` 3.58.1 | Definition aligned with the computation (`d6a1e832`) | AC 1 definition and computation match, unit test with an old alert read inside the window: `test_weekly_digest_postgres.py` | Pass | None |
| ST-37 | `dependency_upgrade_cadence.md` v1.1 | Resolve check script, workflow, review step 3a, numpy held pin (`5aa15c56`) | AC 1 a requirements change that does not resolve fails before merge: workflow on PRs; numpy 2.5.3 sample fails locally. AC 2 the quarterly method names the step: step 3a | Pass | None. The workflow's first CI run is this PR |

**QA test coverage:**
- **Scenarios run:** the files above, plus `tests/e2e/stop-cell-provenance.spec.js` (SC-SCP-09 guard, new SC-SCP-12). Locally: axe scan file 100/100; Trade History-related specs 122/122; card page specs 212/212; exit specs 31/31; dashboard, Positions split and notice specs 85/85; full backend suite at ST-32 (4222 passed, 2 failures in `test_backend_import_path_isolation.py` from a local `backend/mutants/` directory, not tracked and not in CI); real-Postgres tests for ST-32 and ST-36.
- **Regression areas checked:** notification preferences and feed (ST-32); Trade History URL parameters `?reflect=`, `?ticker=` and presets (ST-33); every dark-theme card page (ST-34); Weekly Digest fields (ST-36).
- **Known deviations:** none. ST-35 is returned to backlog, not a deviation.
- **Frontend testing gate:** every observable AC has Playwright coverage. ST-32: SC-SPN-01..07, SC-TL-02/15b/24b/26/32/33/34. ST-33: SC-RF-08/09/10. ST-34: the axe scans in `STRICT_INCOMPLETE_CONTRAST`. No AC is "code review only".
- **Story-level authority rulings (BLG-GOV-14), all cleared:**
  - ST-32: Head of UX & Design, date format, the user 2026-12-14.
  - ST-34: Head of UX & Design, `app-card` token on all 22 cards (2026-12-14) and glow removal (2026-12-15), the user.
  - ST-35: the user approved the staging reads and the deferral, 2026-12-14.
  - ST-36: Metrics Definitions & Analytics Owner, change the definition, the user 2026-12-14.

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] For any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object: N/A, no new direct URL construction
- [x] Strategy values checked: N/A — no stop/grace/ATR/exit/sizing logic changed (ST-32 notifies about the existing split pause and changes no stop value)
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3), on the user's explicit direction (2026-12-15)
- Date: 2026-12-15
- Comments: ST-32, ST-33, ST-34, ST-36 and ST-37 meet their ACs, with Playwright and pytest evidence above. All 11 CI workflows pass on `eb4a2314`. ST-35 went back to the backlog (BLG-QA-229, with a return note) because the staging API timed out; no AC is claimed for it. No deviations were filed. Follow-up: BLG-FE-358 (the 43 non-strict axe scans). The new requirements-resolve workflow (ST-37) first runs on this PR and must pass before merge. Merge order: after EPIC-03; DS-45 / data_model v2.75 leaves DS-44 to EPIC-03 (renumber at merge if EPIC-03 has no migration).

## Merge Gate Confirmations

- **Director of Quality QA sign-off:** agent-mediated: Sprint Execution Engine in the Director of Quality role, under the user's explicit direction in session, 2026-12-15T10:52:44Z (DoQ Sign-Off above; PR #2364 review comment). Not a separate human sign-off.
- **Product Owner acceptance:** the user, as Product Owner, in session, 2026-12-15T10:52:44Z. Recorded as a comment on PR #2364 by the engine at the user's instruction. ST-35 is excluded (returned to backlog, BLG-QA-229).
- **Merge:** PR #2364 merged by the user (`sachiv1984`, holder of the Director of Quality and Product Owner roles), 2026-12-16T08:06:11Z, merge commit `3abd5f7dd13f2094e21b4c79676c0f04b635ec97`, after EPIC-03 (merge order held; main merged in with §8 conflict resolution at `e79924c4`).

**P1/P2 found defects filed during this EPIC (LL-v9.16-P3-05):** none. The items filed (BLG-QA-288, BLG-OPS-230) are P3, and BLG-FE-358 (P3) was fixed in-branch. Recorded at sprint close, 2026-12-17.
