Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-15

# QA Evidence — EPIC-03: AI Output and Trade Data Correctness

**EPIC:** EPIC-03 — AI Output and Trade Data Correctness
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4, and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** `tests/test_exit_idempotency_postgres.py`, `tests/test_exit_idempotency_key.py`, `src/lib/exitIdempotencyKey.test.js`, `tests/e2e/positions-exit-modal.spec.js` (SC-PEM-02..05), `tests/e2e/monitor-exit-queue.spec.js` (SC-MEQ-02), `tests/test_debrief_service.py`, `tests/test_dashboard_ask_ai_contract.py`, `tests/e2e/ai-briefing-progressive-disclosure.spec.js` (SC-PD-06); read-only production queries (Supabase MCP); a local reproduction with the real model for ST-23; document inspection for ST-25

## Story Evidence

### Record each exit once

**Story:** ST-21 (BLG-BE-228)

**Cause, recorded before any data change (AC 1):** `docs/ops/intc_duplicate_trade_history_20261215.md`, from read-only production queries. Two exit requests for the same INTC position arrived 1.26 s apart. The Positions page let the Exit button be clicked twice, because `handleExit` returned no promise. `exit_position()` then checked the status and wrote the trade, position and cash in separate transactions, so both requests passed. Cash was credited once, so it needed no change.

**Data fix (AC 2):** the user ran the guarded delete in production on 2026-12-15. It returned one row (`6572f8da-c8d5-4065-b089-2e02560fe5ae`). Read-only checks afterwards: the duplicate query returns no rows, and the kept row `cad2bd50…` keeps its 1 debrief and 1 reflection (`DEL-20261215-01`, Resolved).

**Write-path fix (AC 3, `065cd63a`):**
- `exit_position()` runs in one transaction that locks the portfolio row and then the position row and re-checks the position under the lock.
- An optional `idempotency_key` (DS-44, a unique `trade_history.idempotency_key`) is generated once each time the Exit dialog opens. A repeated key returns the first result.
- The Positions page returns the exit promise, so the button is disabled while the request runs.
- Five high `/code-review` passes; all 11 CI workflows passed.
- Tests: `tests/test_exit_idempotency_postgres.py` (real Postgres, concurrent exits record one row); `tests/test_exit_idempotency_key.py`; `src/lib/exitIdempotencyKey.test.js`; SC-PEM-02..05 and SC-MEQ-02.

**Related open item:** `BLG-FE-241`'s ACs (show a failed Positions-page exit inside the Exit modal) are met by the same change. It was filed before this EPIC, so the same-branch banner rule does not cover it; post-ship closure STEP 3 reconciles it. `BLG-BE-244` (P3) was filed for the generic idempotency helper used by other create routes, which has the same check-then-create race; it is not used by the exit path.

### Measure debrief R from the plan stop when compared with the plan's target

**Story:** ST-22 (BLG-BE-226)

**Ruling before the code change (AC 1):** `DEL-20261215-02` (`91c0e3f5`), the user as Metrics Definitions & Analytics Owner. When the linked plan (not abandoned) has a stop below entry and an R target, R achieved and R vs target use the plan stop, and the summary names it. A trade with no usable plan stop keeps the 5×ATR basis. Analytics stays on 5×ATR.

**Fix (`1e419b6a`):** `derive_trade_figures` chooses the basis and returns `r_basis`/`r_stop`; the prompt states the basis; `PROMPT_VERSION` v1.2; the plan chooser prefers the traded plan. Spec: `metrics_definitions.md` 1.41.0, `trade_endpoints.md` 2.9.0.

**Tests:** `tests/test_debrief_service.py`:
- **AC 2:** `TestRMeasuredFromThePlanStop`, built from MU's real figures. +0.59R becomes +2.24R against a 2.2R target, from the planned stop of $868.00.
- **AC 3:** a trade with no plan keeps its R.
- **AC 4:** existing tests keep their results except where the ruling changes them.
- `test_focus_area_prompt_gets_the_same_plan_stop_figures` and `test_the_debrief_uses_the_traded_plan`.

**Production effect (read-only):** all 5 plan-linked trades change basis: MU 0.59→2.24R, SNDK 0.22→0.86R, INTC 0.38→1.52R. `BLG-BE-245` (P2, v9.20) was filed for the Trade History Plan vs Reality panel, which has the same mismatch.

### Accept the trade's own note amounts in the debrief number check

**Story:** ST-23 (BLG-AI-35)

**Failing numbers before the fix (AC 1, `a2412a41`):**
- Source: `docs/ops/debrief_numeric_check_failures_20261215.md`, from a local reproduction with the real model on the six production trades (rows read only).
- The focus sentence was shown in 2 of 12 runs.
- 33 of 38 failing numbers came from the trade's own entry/exit notes; 5 were calculated by the model.

**Ruling:** the user as AI Compliance & Governance Officer. Note numbers pass exactly as written. Narrowed the same day, after review passes found date and count leaks, to numbers the note marks with `$`, `£` or `%`, with the same symbol in the output.

**Fix (`39cbca10`):** `note_numbers`, `_from_notes`, `_scaled` and `unmatched_numbers` in `debrief_service.py`. Eight high `/code-review` passes; every finding was fixed in the commit.

**Tests:**
- **AC 2:** `TestNoteNumbersAreSourced`: a number not in the inputs still fails; dates, counts and scaled amounts from notes fail; correctly repeated amounts pass.
- **AC 4:** the code and the tests cite `strategy_rules.md` §13.2 and the §13.5 row for the ST-06 review (Condition 2), at `debrief_service.py:203`, `:244` and `test_debrief_service.py:645`.

**AC 3 (seal-marked post-merge, tracked by `BLG-AI-35`):**
- Local result after the fix (digits-only rule): 11 of 12 runs showed a focus sentence.
- All six shown sentences pass the §13.2 checks, and still pass under the final symbol rule.
- The production regeneration is `DEL-20261215-03`, after deploy.
- **Production result (2026-12-17, `DEL-20261215-03` Resolved): AC 3 met.** 5 of the 6 regenerated debriefs show a focus sentence; SNDK 2026-06-23 shows none. Each number in the five sentences is a source value or a `$`/`%`-marked note number. One defect in the deterministic summary (not the AI text) filed as `BLG-BE-246`.

`BLG-AI-41` (P2, v9.20) was filed for prompt labelling. DELL shows a "$24 loss" beside a +£0.29 P&L; SNDK calls the stop the exit.

### Send only the question from the Dashboard briefing card's Ask the AI

**Story:** ST-24 (BLG-FE-328)

**Ruling:** the user, 2026-12-15. Send no context, as the floating widget does. Placeholder "Ask about your portfolio…".

**Fix (`b5218702`):** `AiDailyBriefing.js` posts `{question}` only. Spec: `dashboard.md` 4.15 (4.14 is held by EPIC-05).

**AC 2:** one request body, `tests/fixtures/dashboard_ask_ai_request.json`, tested from both ends:
- `tests/test_dashboard_ask_ai_contract.py` posts it to the real `/ai/chat` route and `ChatRequest` model (200). The old body, with the summary as `context`, gets a 422.
- SC-PD-06 asserts that the card posts exactly that body and shows the answer.
- 56 briefing-related Playwright scenarios passed locally on a production build.

**AC 1 (seal-marked staging, post-merge, tracked by `BLG-FE-328`):** a question asked from the card gets a model answer on staging.
- **Staging result (2026-12-17): AC 1 met.** The user asked two questions from the Dashboard briefing card on staging and got model answers. A first attempt that morning showed the card error; the staging audit log has no `POST /ai/chat` row for it, so it failed before the model call (not reproduced). The answer review filed `BLG-AI-42` (the chat has no market regime and reads the raw risk-off flag) and `BLG-OPS-232` (the nightly position jobs do not run against staging).

**Review:** medium, clean. The locator check flagged SC-AB-01, SC-E03-02 and SC-E03-06; `getByText` does not match a placeholder, so they are unchanged.

### Review real output of each changed AI feature after release

**Story:** ST-25 (BLG-GOV-431)

**Rulings:** the user as Head of Specs Team and AI Compliance & Governance Officer, 2026-12-15. Post-ship STEP 12.7; due 14 days after release; the Officer generates on-demand outputs; the review is recorded in `docs/ops/ai_output_review_<release>.md`.

**Change (`ad8a5c96`, self-row fix `1356f6ac`):** `post_ship_closure.md` 2.51→2.52, new STEP 12.7, with the register path added to §5 write scope. New `docs/governance/ai_output_review.md` v1.0: procedure, feature-to-§13-review table, worked example and register.

**AC evidence (document inspection):**
- **AC 1:** STEP 12.7 cites `BLG-BE-226`, `BLG-BE-227`, `BLG-AI-35` and `BLG-AI-36`.
- **AC 2:** the worked example applies the step to v9.11's `BLG-BE-152` release and finds MU (+0.59R vs +2.24R against 2.2R, `BLG-BE-226`).
- **AC 3:** CLAUDE.md §6 checklist complete:
  - version bump and changelog row;
  - `OPERATIONAL_GUIDE.md` 4.271 (§10 source-prompt line and §14 table);
  - `prompt_change_log.md` rows;
  - the §3.2.A three-way self-consistency check found the §14 self-row at 4.270, fixed in `1356f6ac`.
- **AC 4:** STEP 12.7 names each feature's §13 review (§13.5, §13.2), and the example cites §13.2 and the ST-06 review.

The prompt size baseline was raised from 74,592 to 75,750 bytes, with the reason in `prompt_change_log.md`.

## EPIC Consolidation

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-21 | `data_model.md` DS-44; `position_endpoints.md` 2.26.0; `openapi.yaml` 3.59.0; `positions.md` 2.34; `backend_engineering_patterns.md` 1.8 | Locked exit transaction, `idempotency_key`, button disabled while exiting (`065cd63a`); duplicate row deleted in production by the user | AC 1 cause recorded first; AC 2 one INTC row, no other duplicates (read-only check 2026-12-15); AC 3 real-Postgres concurrency test records one row | Pass | None. `BLG-BE-244` (P3) filed for the generic helper |
| ST-22 | `metrics_definitions.md` 1.41.0; `trade_endpoints.md` 2.9.0 | Debrief R from the plan stop when compared with the plan target (`1e419b6a`) | AC 1 ruling `DEL-20261215-02` first; AC 2 MU test from real figures; AC 3 no-plan R unchanged; AC 4 existing tests unchanged except as ruled | Pass | None. `BLG-BE-245` (P2) filed for the Plan vs Reality panel |
| ST-23 | `trade_endpoints.md` 2.9.0; `docs/ops/debrief_numeric_check_failures_20261215.md` | Note amounts (`$`/`£`/`%`) accepted as written; failing numbers logged (`39cbca10`) | AC 1 recorded first (`a2412a41`); AC 2 tests; AC 3 local 11/12, production regeneration post-merge (seal-marked, `BLG-AI-35`, `DEL-20261215-03`); AC 4 §13.2 and ST-06 Condition 2 cited | Pass | None. `BLG-AI-41` (P2) filed for prompt labelling |
| ST-24 | `dashboard.md` 4.15; `ai_endpoints.md` (unchanged) | Briefing card posts the question only; placeholder changed (`b5218702`) | AC 1 staging answer post-merge (seal-marked, `BLG-FE-328`); AC 2 contract test 200/422 and SC-PD-06 | Pass | None |
| ST-25 | `post_ship_closure.md` 2.52; `docs/governance/ai_output_review.md` 1.0 | Post-ship STEP 12.7, procedure, worked example, register (`ad8a5c96`, `1356f6ac`) | AC 1–4 by document inspection | Pass | None |

**QA test coverage:**
- **Scenarios run:** the tests above, in CI on each story commit. ST-21: 11 workflows passed. ST-22 and ST-23: 7 each passed. ST-24 (`b5218702`): 11 passed. ST-25: `e3827a6e` and `1356f6ac` (branch head): 7 each passed. The backend suite was also run locally at ST-23: 4,294 passed; 2 failures came from the git-ignored local `backend/mutants/` folder.
- **Regression areas checked:**
  - exit paths (Positions modal, Daily Monitor queue);
  - debrief generation, the prompt-selection and golden-output suites;
  - the AI briefing card and chat (56 Playwright scenarios locally);
  - API contract drift (no drift, 155 endpoints).
- **Known deviations:** none. Two ACs are post-merge as marked at the seal (ST-23 AC 3, ST-24 AC 1), each tracked by its source item.
- **Frontend testing gate:** ST-21's exit modal behaviour is covered by SC-PEM-02..05 and SC-MEQ-02; ST-24's request and answer by SC-PD-06. ST-24 AC 1 (a real model answer on staging) is the only observable AC without Playwright coverage. It is seal-marked post-merge with tracking item `BLG-FE-328`, which stays open until it is met.
- **Story-level authority rulings (BLG-GOV-14), all cleared:**
  - ST-21: Backend Engineering Patterns Owner (fix design, key name, error copy) and Infrastructure & Operations Owner (go-ahead for the data fix).
  - ST-22: Metrics Definitions & Analytics Owner (`DEL-20261215-02`).
  - ST-23: AI Compliance & Governance Officer (note numbers, then the narrowing).
  - ST-24: Frontend Specifications & UX Owner and Backend Engineering Patterns Owner.
  - ST-25: Head of Specs Team and AI Compliance & Governance Officer.

  Each was ruled by the user in session on 2026-12-15.

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] For any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object: N/A, no direct URL construction added (the exit key is added to the body inside `src/api/base44Client.js`; the briefing card calls `api.ai.chat`)
- [x] Strategy values checked: ST-22 reads the 5×ATR initial stop (`INITIAL_ATR_MULTIPLIER` 5.0, unchanged) and the plan stop; no stop, grace, ATR, exit or sizing logic is changed
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-15
- Comments: Frontend-visible changes (ST-21, ST-24), so the autonomous class does not apply. Signed under the user's explicit direction in session, 2026-12-15. All five stories graded from their own evidence above. CI green at the branch head (`1356f6ac`) and on every story commit. Two ACs are post-merge as marked at the seal: ST-23 AC 3 (`BLG-AI-35`, `DEL-20261215-03`) and ST-24 AC 1 (`BLG-FE-328`). The story-level authority rulings are listed under QA test coverage and are cleared.

---

## Merge Gate Confirmations

- **Director of Quality QA sign-off:** agent-mediated: Sprint Execution Engine in the Director of Quality role, under the user's explicit direction in session, 2026-12-15 (DoQ Sign-Off above). Re-confirmed by the user, as Director of Quality, in session, 2026-12-15T17:36:19Z, after the PR #2365 review (⚠️ Approved with Comments) at head `73c2db36`: the review's two fixes (`ecbde842` gitleaks false-positive suppression, `0da79bbf` comment correction) are in, and all 59 PR checks pass, including Secret Scan (gitleaks). Not a separate human sign-off of the evidence above.
- **Product Owner acceptance:** the user, as Product Owner, in session, 2026-12-15T17:36:19Z, PR #2365. Accepted as reviewed (⚠️ Approved with Comments), including the two post-merge ACs: ST-23 AC 3 (`DEL-20261215-03`, regenerate the six production debriefs) and ST-24 AC 1 (`BLG-FE-328`, staging answer from the Dashboard card). Recorded as a comment on PR #2365 by the engine at the user's instruction.
- **Merge:** PR #2365 merged by the user (`sachiv1984`, holder of the Director of Quality and Product Owner roles), 2026-12-15T17:55:57Z, merge commit `ea0cd0cf81729f5129a93e0178d8d34fc90561fc`.

**P1/P2 found defects filed during this EPIC (LL-v9.16-P3-05):** no P1.

| Item | Priority | PO acceptance | DoQ acceptance | Rationale |
|---|---|---|---|---|
| BLG-BE-245 Plan vs Reality R basis | P2, v9.20 | Accepted 2026-12-15 | Accepted 2026-12-15 | Pre-existing: the panel compares R on the initial stop with the plan target; ST-22's ruling covered the debrief only |
| BLG-AI-41 label debrief prompt numbers | P2, v9.20 | Accepted 2026-12-15 | Accepted 2026-12-15 | Follow-up to ST-23's fail-closed rule (accepted narrowing); no Condition 2 leak remains |
| BLG-BE-244 generic idempotency race | P3, v9.20 | Accepted 2026-12-15 | Accepted 2026-12-15 | Pre-existing in `utils/idempotency.py`; no frontend sends a key there and the table is not in production |
| BLG-OPS-231 secret scan before PR open | P3, v9.20 | Accepted 2026-12-15 | Accepted 2026-12-15 | Found at the PR review; the finding itself was a false positive, suppressed in-branch |
| BLG-AI-42 give the chat the market regime and label the risk-off flag (filed after merge, 2026-12-17) | P2 | Accepted 2026-12-17 (the user, in session, sprint close) | Accepted 2026-12-17 (the user, in session, sprint close) | Found in the ST-24 staging answer review; predates ST-24, whose AC 1 is met |
| BLG-BE-246 debrief summary names an untrailed stop as hit (filed after merge, 2026-12-17) | P2 | Accepted 2026-12-17 (the user, in session, sprint close) | Accepted 2026-12-17 (the user, in session, sprint close) | A fault in the deterministic summary that predates ST-23, found in the production regeneration review; ST-23 AC 3 is met |
