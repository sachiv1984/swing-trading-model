Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-22
Cycle: 2026-12-22__release-v9.21
Release: v9.21

# Backlog Slice — v9.21

<!-- release-plan-marker: RP:v9.21:2026-12-22__release-v9.21 -->

90 stories across 8 EPICs, 55.95 estimated days, from 88 backlog items (`BLG-QA-291` is split into three stories). The acceptance criteria below are the source of truth for Sprint Planning and Execution. Scope is sized to the top of a **doubled capacity band of ~48–56 days**, per the explicit user instruction "double the capacity to help clear backlog" (2026-12-22). The usual band is ~24–28 days (`workforce_capacity.md`). The doubling applies to this cycle only and is recorded as this cycle's capacity assumption.

**Ready pool:** 290 items, 142.35 days, after the STEP 4 calibration raises, which were applied to the whole pool before selection. Nothing is held by §1.4c step 0: the only open Phase 4 programme row, the access remedy, is provisional v9.20, which is earlier and unfinished.

**Selection method** (`release_planning_prompt.md` §1.4c, v2.78):
0. **Programme-phase hold (step 0):** none.
1. **P1, then P2, in ascending ID order:**
   - P1: `BLG-OPS-238`.
   - P2: `BLG-AI-41` (remainder), `BLG-AI-44`, `BLG-BE-247` (remainder), `BLG-FEAT-105`, `BLG-FEAT-106`, `BLG-GOV-424`, `BLG-GOV-437`, `BLG-GOV-439`, `BLG-GOV-444`, `BLG-OPS-234`, `BLG-OPS-239`, `BLG-OPS-240`, `BLG-OPS-244`, `BLG-QA-291`, `BLG-QA-293`, `BLG-QA-294`, `BLG-SEC-48` (remainder), `BLG-SPEC-249`.
   - `BLG-TECH-21` stays deferred (standing override).
   - `BLG-OPS-235` is excluded as already met: both ACs were met at v9.20 ST-21 (commit `ce663565`, on `main`).
   - `BLG-GOV-438` is excluded as complete: the rebalance ran.
2. **Step 1a:** `BLG-QA-289` (`LL-v9.20` deferred action, targeted at v9.21). `BLG-GOV-437` and `BLG-OPS-234` also qualify and are already seated. `BLG-GOV-419` qualifies but is not ready.
3. **Step 1b:** the DL-089 access-remedy row (`BLG-SEC-48`, `BLG-OPS-234`, `BLG-OPS-235`) is already covered by step 1.
4. **Step 1c:** the v9.21 §3 section's 11 committed items. Ten are P1/P2, already seated or excluded (`BLG-OPS-235`). `BLG-GOV-429` (P3) is a step 1c seat.
5. **Step 1d:** v9.20 closure §6 rows 1 and 3 (`BLG-SEC-48`, `BLG-AI-41`) and Carry-Forward #1, all already seated.
6. **Overrides (Product Owner to confirm):**
   - `BLG-OPS-232` with `BLG-QA-229`: v9.20 Carry-Forward #3 says to pair them.
   - `BLG-AI-47`: the subsumption ruling, sequenced ahead of the AI check patches.
7. **Round-robin:** a category-balanced, oldest-first round-robin over P3/P4 across Backend, QA, Ops/Security, Spec/Doc, Governance, Frontend/UX/Product and AI. It ran 10 passes and stopped with 0.05 days left. The pass-by-pass list is in `run_manifest.md`.

**Where an item's own AC is stale or already partly met, the AC below restates it.** Each change from the source backlog item is marked *(restated)* with the reason:
- `BLG-SEC-48`, `BLG-BE-247` and `BLG-AI-41` are seated for their remainders only.

Scope bullets and ACs are copied from the source item, which stays authoritative for Problem text. **Planning estimate** is the figure used for capacity (calibrated where noted). **Effort** is the source item's field, unchanged.

**Calibration (STEP 4, whole pool before selection, Scope and AC text):** 14 items raised one tier, 9 of them seated:
- P1/P2:
  - `BLG-OPS-238` 1.5d → 2.5d.
  - 0.5d → 1.0d: `BLG-AI-44`, `BLG-OPS-234`, `BLG-OPS-239`, `BLG-OPS-240`, `BLG-SPEC-249`.
  - `BLG-QA-294` 0.75d → 1.25d.
- P3 seated: `BLG-QA-289` and `BLG-OPS-232` 0.5d → 1.0d.
- P3 unseated: `BLG-AI-46`, `BLG-SPEC-247`, `BLG-OPS-241` and `BLG-OPS-242` 0.15d → 0.5d; `BLG-SPEC-248` 1.5d → 2.5d.
- Carried raises: `BLG-BE-186` and `BLG-TECH-25` (seated), `BLG-BE-210` and `BLG-QA-250` (+0.5d each).

**Gates cleared this run (§1.3a):** none. There are no date-lapsed gates, and all 12 "gating item shipped — verify" items still have part of their condition unmet.

**`strategy_rules.md` writes:** none planned.

**§13 clause-citation rule (v2.61).** Each AI-output story's §13.2 check cites §13.2's AI-text sentence and the matching §13.5 roster row:
- **Debrief** (`BLG-AI-44`, `41`, `45`, `36`): the ST-06 debrief row.
- **Journal summary** (`BLG-AI-32`, `33`): the AI journal summary row.
- **Briefing and chat** (`BLG-AI-34`, `37`, `38`, `39`, `40`): the BLG-FEAT-50/51 row.

`BLG-GOV-444` re-attests every §13.5 roster feature against §13.1/§13.2. `BLG-GOV-399`'s AC already cites every §13 clause that names AI output.

**Post-merge, production and staging ACs (Sprint Planning STEP 6.2).** Production reads go through the read-only Supabase MCP server, each query shown to the user first. Production:
- `BLG-OPS-238`: earnings and sector on a day Yahoo refuses the token.
- `BLG-OPS-239`: dispatched staleness run.
- `BLG-OPS-240`: snapshot on or after 2027-01-01.
- `BLG-SEC-48`: live refusal checks.
- `BLG-BE-247`: RLS re-reads.
- `BLG-AI-44` and `BLG-AI-41`: debrief regenerations.
- `BLG-SPEC-249`: corrected SI-02 query.
- `BLG-QA-294`: tax-year reconciliation.
- `BLG-GOV-399`: 10 AI outputs.
- `BLG-OPS-212`: DS-39 live confirmation.

Staging: `BLG-OPS-232`, `BLG-QA-229`, `BLG-QA-294`. Next-cycle: `BLG-QA-293` (the next cycle's table and queries) and `BLG-GOV-439` (the first Release Planning run after it). Sprint Planning marks each one `post-merge` or files a tracking item.

**Conditional stories (§1.4b):** none. No seated item has a date gate inside the sprint window. `BLG-GOV-444` (by 2027-02-06) and `BLG-QA-294` (by 2027-03-01) carry deadlines, not gates.

---

## EPIC-01 — Month-End Visibility and Frontend Fixes (build-and-ship)

**Maps to:** S2-01 – S2-11
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Description:** Ship the two build-and-ship U-items the rebalance committed (month-end ranking on Positions and the Dashboard, open R on Positions) and clear the oldest frontend and UX debt: inline exit errors, Stop Freshness formats and threshold decision, stale-price marking, plain-language stop guidance, system-added note marking and small accessibility and clean-up fixes.
**Estimated days:** 7.35

---

### ST-01 — Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end
**Source:** BLG-FEAT-105
**S2:** S2-01
**Priority:** P2
**Effort:** M (~2–3 days)
**Planning estimate:** 2.5d
**Owner:** Product Owner; Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** First in EPIC-01: adds the ranking fields to `GET /positions` that ST-02 reads alongside.
**UI-facing:** Yes
**Note:** §1.4c step 1 and step 1c (build-and-ship U-item; STEP 7.1 and STEP 2.4 pull-forwards).
**Scope:**
- GET /positions: add `momentum_rank` (int or null), `in_top_ranking` (bool) and the ranking run's date to each row, read from the latest completed momentum run; contract and `openapi.yaml` updated in the same commit
- Positions: mark each holding outside the ranking ("Outside top 5 — rank N"); show the next month-end evaluation date in the page header
- Dashboard Today list: on the last three trading days of a month, an item "Month-end rebalance on <date>: N holdings outside the top 5" linking to Positions
- Use the same last-trading-day rule as §8.4's signal generation (`BLG-BE-187` covers exchange holidays separately)
**Acceptance Criteria:**
- GET /positions returns the three fields for every open position, and a ticker absent from the latest run returns `in_top_ranking: false`
- Positions shows the outside-ranking marker for such a holding and the next month-end date; Playwright covers both
- On a mocked last-three-trading-days date with one holding outside the ranking, the Dashboard Today list shows the month-end item; on other dates it does not (Playwright, fixed clock)

---

### ST-02 — Show each open position's open R on Positions
**Source:** BLG-FEAT-106
**S2:** S2-02
**Priority:** P2
**Effort:** M (~1.5–2 days)
**Planning estimate:** 1.75d
**Owner:** Head of UX & Design; Metrics Definitions & Analytics Owner
**Sequencing:** After ST-01 (both edit the Positions table).
**UI-facing:** Yes
**Note:** §1.4c step 1 and step 1c (build-and-ship U-item).
**Scope:**
- `docs/specs/metrics_definitions.md`: define Open R (unrealised P&L ÷ initial risk), its sterling basis, the NULL `entry_fx_rate` case and rounding, consistent with Trade History's R
- Positions decision-first table: an "Open R" column formatted like Trade History's R, with "—" and a reason where it cannot be computed
**Acceptance Criteria:**
- The definition is in `metrics_definitions.md` and Trade History's R matches it for closed trades
- Positions shows Open R for a UK and a US position, and "—" with its reason for a US position with NULL `entry_fx_rate`; unit tests cover the three cases and Playwright covers the column

---

### ST-03 — Positions page exit failures still use a browser alert; adopt ExitModal's inline error
**Source:** BLG-FE-232
**S2:** S2-03
**Priority:** P3
**Effort:** XS (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Positions page passes an awaitable `onConfirm` so `ExitModal` shows its inline error, "Exiting…" and retry; remove the `alert()`
- Update `positions.md` §Exit Dialog to say the failure state applies everywhere
**Acceptance Criteria:**
- A failed Positions-page exit shows `exit-error` with the backend detail and keeps entered values (Playwright)

---

### ST-04 — Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states
**Source:** BLG-FE-233
**S2:** S2-04
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Engineering Lead; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Round first, then choose the branch; clamp negative ages to 0 (or state the intended rounding in `system_status.md`)
- Refetch the panel from the page's Refresh button and auto-refresh
- Add a retry action to the unavailable state and a muted hint to the never-recalculated state (grace period, on-load recompute, nightly job)
- Correct SC-SS-09b's comment and expectation; update `system_status.md`
**Acceptance Criteria:**
- 47.96 h renders "2 d 0 h" (or the spec states otherwise and the test matches); a negative age renders "0.0 h"
- Playwright: clicking Refresh, and auto-refresh, re-request `GET /positions/stop-freshness` and update "As of"
- The unavailable state's retry works; the never-recalculated hint renders only when `never_recalculated > 0`

---

### ST-05 — Decide whether Stop Freshness needs a staleness threshold
**Source:** BLG-FEAT-100
**S2:** S2-05
**Priority:** P4
**Effort:** XS (<1h) for the decision; S if adopted
**Planning estimate:** 0.15d
**Owner:** Product Owner; Metrics Definitions & Analytics Owner; Strategy Rules & System Intent Owner
**Sequencing:** Decision first; ST-04 (`BLG-FE-233`) applies any threshold it sets.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Decide whether a threshold is wanted; if so, define a trading-day-aware one in `metrics_definitions.md` §Stop Freshness and add a design record for a status indication on the panel
**Acceptance Criteria:**
- A dated decision is recorded
- If adopted: the definition is in `metrics_definitions.md` and the panel shows the status for a stale case, covered by Playwright; if rejected: the rationale is on the "Threshold: none" line

---

### ST-06 — Mark a position's price as stale when the live price fetch fails
**Source:** BLG-FE-234
**S2:** S2-06
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Return a flag from the positions response when the live price fetch failed and a stored price is used
- Show a stale-price marker on that position
**Acceptance Criteria:**
- With the price fetch mocked to fail, the response flags the stored price (test)
- The positions view shows the stale marker for that position (Playwright)

---

### ST-07 — Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors
**Source:** BLG-UX-06
**S2:** S2-07
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner (400 wording)
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Decide, with a decision record, whether user-facing errors drop document references; revise the `initial-stop-invalid` caption and the fetched-ATR 400 to plain language with a next step, keeping the ATR, its source and the entry figures
- Build the 400 from `ATR_PERIOD_DAYS`
- Decide whether the save-time rejection should stay visible on the form rather than only in a toast
- Update `position_form.md`, `portfolio_endpoints.md` (and `settings_endpoints.md` if its wording changes), SC-TAP-06 and SC-TAP-08
**Acceptance Criteria:**
- No hard-coded ATR period in the message (a test patches the constant)
- If adopted, the caption and messages contain no document or section references and state a next step; contract text matches the code exactly
- The Strategy Rules & System Intent Owner confirms the reject behaviour is unchanged

---

### ST-08 — Mark code-written notes in AI briefing and chat answers as system-added
**Source:** BLG-UX-07
**S2:** S2-08
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner (response shape)
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 5.
**Scope:**
- Before planning: pull the `[STOP-TIME-MISSING]` miss rate (with the user's permission for the read-only DB query) and set priority from it
- Choose how the notes are carried (separate field such as `system_notes`, or a delimiter) and record it in `ai_endpoints.md` and `openapi.yaml`
- Style the notes as system-added in the Daily Briefing card and the AI Trade Advisor widget, covering both note kinds
**Acceptance Criteria:**
- The miss rate and resulting priority are recorded before the item enters a sprint
- Both note kinds render with a visible system-added treatment that passes AA contrast in both themes (Playwright, including an axe scan)
- Model text is still never edited; the contract and `openapi.yaml` describe the new shape

---

### ST-09 — Remove five uncalled state-changing client methods
**Source:** BLG-FE-235
**S2:** S2-09
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Base44 Frontend Prompt Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Delete the five methods
**Acceptance Criteria:**
- grep finds no definition or caller for any of them
- Frontend and e2e suites pass

---

### ST-10 — Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop
**Source:** BLG-FE-236
**S2:** S2-10
**Priority:** P3
**Effort:** XS (<1h plus test)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Decide the footer wording when one or more in-grace breaches are listed and nothing is suggested (e.g. "No exits suggested · 1 in grace below its stop"), via a design note
- Implement it and update `positions.md` §Monitor Suggestions
**Acceptance Criteria:**
- With only an in-grace breach listed, the footer no longer reads "All positions healthy" (Playwright)
- With no breach at all, the footer is unchanged

---

### ST-11 — Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle
**Source:** BLG-FE-238
**S2:** S2-11
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Set `aria-expanded={!collapsed}` on the toggle and `aria-controls` pointing at an `id` on the section body
- Extend `tests/e2e/reports-si02-gate-status.spec.js` SC-SI02-01 to assert `aria-expanded` before and after the click
**Acceptance Criteria:**
- The toggle reports `aria-expanded="false"` collapsed and `"true"` expanded, and `aria-controls` names the body element's `id` (Playwright)
- `gate_status_indicator.md` §Accessibility item 2 drops its "reference does not set either yet" note

---

## EPIC-02 — Production Data and Operations

**Maps to:** S2-12 – S2-25
**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Description:** Restore earnings dates, sectors and gap-risk warnings on production (P1), fix the nightly-stop staleness check after a free-instance restart, decide `api_call_log` retention, alert on a provider feature with no successful call, run the nightly jobs on staging and repeat the Stop Freshness check on stamped positions, check the tax-year report before year end, and clear the oldest operations items.
**Estimated days:** 9.4

---

### ST-12 — Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token
**Source:** BLG-OPS-238
**S2:** S2-12
**Priority:** P1
**Effort:** M (~1–2d)
**Planning estimate:** 2.5d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** First in EPIC-02 (P1).
**UI-facing:** Yes
**Note:** P1 by Product Owner ruling (2026-12-22). §1.4c step 1 and step 1c (v9.21 §3 section). Planning estimate raised one tier (1.5d → 2.5d): its ACs are checked on production.
**Scope:**
- Find a source for the next earnings date and for sector/industry that needs no Yahoo session token (another provider, or a token-free Yahoo endpoint), or a way for production to obtain the token
- Wire it into `earnings_service` and `sector_service` behind the existing cache, keeping `data_status: "unavailable"` for a genuine failure
- Reassess the risk assessment's YFM-02 row and record the outcome
**Acceptance Criteria:**
- On a day Yahoo still refuses production's token, production `GET /earnings/{ticker}` returns `data_status: "ok"` with a date for a held US equity that has an upcoming report, recorded with the date in the executing cycle's `qa_evidence_EPIC-xx.md`
- Held positions show their sector on production's Positions page on such a day
- The YFM-02 reassessment is recorded, with date and owner, in `docs/operations/data_provider_risk_assessment.md`

---

### ST-13 — Keep the nightly-stop staleness check meaningful when the free instance restarts
**Source:** BLG-OPS-239
**S2:** S2-13
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 and step 1c. Planning estimate raised one tier (0.5d → 1.0d): dispatched run against production.
**Scope:**
- Make the trailing_stop job's last run and status survive a restart: store it when `POST /positions/nightly-stop-update` finishes (a small table or an existing run record), and have `GET /health/scheduler` read it
- Or have the staleness script judge from stored data the nightly job writes (e.g. the latest `stop_calculated_at`), if that is a faithful signal for weekdays and holidays
- Update `health_endpoints.md` and `openapi.yaml` if the response changes
**Acceptance Criteria:**
- After a restart, `GET /health/scheduler` reports the trailing_stop job's real last run and status (pytest covering a restart)
- A dispatched `nightly-stop-update-staleness-check.yml` run against a freshly woken production instance reports OK after a successful nightly run, with the run ID recorded in the executing cycle's QA evidence log

---

### ST-14 — Review api_call_log retention: 24 MB, 57% of the production database
**Source:** BLG-OPS-240
**S2:** S2-14
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 and step 1c. Planning estimate raised one tier (0.5d → 1.0d): production snapshot after 2027-01-01.
**Scope:**
- Confirm the daily purge deletes rows past 90 days on production (the purge route's counts)
- Measure rows per day by service and feature, and decide: a shorter window, a daily aggregate table that replaces raw rows after N days, or no change with the reason recorded
- Record the decision in `docs/ops/ai_audit_log_retention_policy.md` and the application log policy
**Acceptance Criteria:**
- The decision is recorded with its owner and date, and any change ships with tests
- The next storage snapshot (2027-01-01 or later) shows `api_call_log` within the decided bound, with the run ID recorded in the executing cycle's QA evidence log

---

### ST-15 — Alert within one trading day when a data provider feature has no successful call
**Source:** BLG-OPS-244
**S2:** S2-15
**Priority:** P2
**Effort:** S (~0.5–1d)
**Planning estimate:** 0.75d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 (P2).
**Scope:**
- A zero-success rule over `api_call_log`: if a provider feature records failures and no success for one trading day, alert through the existing channel
**Acceptance Criteria:**
- A replay of 2026-12-02–03 `api_call_log` rows (or a fixture of them) makes the rule alert; a normal day does not

---

### ST-16 — Run the nightly position jobs against staging, or say on staging that they do not run
**Source:** BLG-OPS-232
**S2:** S2-16
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Seated by override on v9.20 closure Carry-Forward #3 (pair with `BLG-QA-229`). Product Owner to confirm. Planning estimate raised one tier (0.5d → 1.0d): staging run.
**Scope:**
- Add a staging target to the three workflows (a matrix over production and staging, with `STAGING_API_URL`/`STAGING_API_KEY` secrets), or a separate staging schedule
- If the staging runs are not wanted (cost, free-tier sleep), document in `docs/infrastructure/staging_setup.md` that these jobs do not run there, and how to trigger them by hand before a staging check
**Acceptance Criteria:**
- After one scheduled or manual run against staging, staging's open positions have `risk_off_exit` matching the current regime and a non-NULL `stop_calculated_at`; or the runbook states the manual trigger, and it has been used once with the run ID recorded

---

### ST-17 — Repeat the Stop Freshness manual check with stamped positions
**Source:** BLG-QA-229
**S2:** S2-17
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** After `BLG-OPS-232` (needs a stamped staging position; v9.20 closure Carry-Forward #3).
**UI-facing:** No
**Note:** Seated by override on v9.20 closure Carry-Forward #3, paired with `BLG-OPS-232`. Product Owner to confirm.
**Scope:**
- Once at least one (ideally two or more) open staging position has a non-NULL `stop_calculated_at` (for example after loading Positions for a position past day 10), read the panel and run the read-only query in `metrics_definitions.md` §Stop Freshness → Manual check at about the same time
- Record both in the QA evidence of the cycle that runs it
**Acceptance Criteria:**
- The panel's median, oldest age and oldest ticker match the query's non-NULL `age_hours` median, maximum and ticker (allowing for the seconds between reads), with date and environment recorded
- Any mismatch is filed as a defect

---

### ST-18 — Check the tax-year report against current data before the 5 April 2027 year end
**Source:** BLG-QA-294
**S2:** S2-18
**Priority:** P2
**Effort:** S (~0.5–1d)
**Planning estimate:** 1.25d
**Owner:** Financial Reporting & Records Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1. Planning estimate raised one tier (0.75d → 1.25d): staging and production runs. Must complete before 2027-03-01.
**Scope:**
- Run the tax-year report read-only on staging and production data, reconcile its totals to Trade History, file defects at P2
**Acceptance Criteria:**
- The reconciliation and any defects are recorded, dated before 2027-03-01, in the executing cycle's QA evidence log

---

### ST-19 — Log the nightly screener run's server-side duration
**Source:** BLG-OPS-209
**S2:** S2-19
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Record each run's start, end, ticker count and market-data call count (for example in the screener run's result row or a structured log line)
- Add the median and maximum to the cost review when re-run
**Acceptance Criteria:**
- Each `POST /screener/run` records its server-side duration and ticker count, and a test covers the recording

---

### ST-20 — Choose an automated path for the monthly CI usage report's pull request
**Source:** BLG-OPS-210
**S2:** S2-20
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Decide between: allowing Actions to create PRs (repository setting), a GitHub App or fine-grained token with only `contents` and `pull-requests` on this repository, or keeping the manual step and adding a reminder when a report branch has no PR
- Record the decision and its security review in `docs/ops/scheduled_workflows_inventory.md`
- Apply the chosen path to `ci-usage-report.yml` and record the next scheduled run's result
**Acceptance Criteria:**
- The decision and the Cybersecurity & Trust Lead's review of the token or setting are recorded
- The next scheduled `ci-usage-report.yml` run opens a PR whose required checks start without a manual close and reopen, or the manual path is documented with a reminder that fires when a report branch has no open PR

---

### ST-21 — Confirm on main that governance-only PRs skip the five code-test suites
**Source:** BLG-OPS-211
**S2:** S2-21
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- On the first governance-only or docs-only PR to `main` after ST-31 merges, read the PR's checks
- Record the PR number, the required checks reported and the suites skipped in ST-31's QA evidence or `docs/ops/`
**Acceptance Criteria:**
- One governance-only PR on `main` shows every required check reported (pass-through) and none of the five code-test suites run, with its PR number recorded
- If a required check is missing or a suite still runs, a defect item is filed

---

### ST-22 — Record DS-39 momentum_signal_runs Live Confirmation on staging and production
**Source:** BLG-OPS-212
**S2:** S2-22
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Data Model & Domain Schema Owner; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 5.
**Scope:**
- After the EPIC-05 deploy and the next weekday `daily-snapshot.yml` run, run DS-39's Verification queries on staging and production
- Record both outputs under DS-39's Sign-off
**Acceptance Criteria:**
- DS-39 records, for staging and production: 6 columns, none nullable; `idx_momentum_signal_runs_portfolio_date` present; one row for a weekday after deploy whose `tickers_ranked` matches that day's signals

---

### ST-23 — Give the visual snapshot workflow permission to push regenerated baselines
**Source:** BLG-OPS-216
**S2:** S2-23
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Add `permissions: contents: write` to the workflow job
- Correct the stale header comment (it names only visual-snapshots.spec.js)
**Acceptance Criteria:**
- A dispatch against an exec branch commits and pushes changed baselines with no 403

---

### ST-24 — Update the Anthropic key's Scope and key type in the credential inventory and security register
**Source:** BLG-OPS-219
**S2:** S2-24
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Check in the console whether the 2026-11-11 key is workspace-scoped and whether it belongs to a service account
- Update the Scope row in both documents, and `anthropic_api_key_scope_review.md` if its finding is out of date
- If the key is personal or not workspace-scoped, record that, and plan the change for the 2027-10-28 rotation
**Acceptance Criteria:**
- Both Scope rows match the console's current options and state the key's workspace and owner type, with the check date
- The 2027-10-28 rotation entry says whether the next key should be workspace-scoped and owned by a service account

---

### ST-25 — Poll the GitHub Pages front end as well as the API's /health
**Source:** BLG-OPS-222
**S2:** S2-25
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Extend the same workflow to fetch the front-end URL and check for HTTP 200 and the expected bundle marker (for example the `<div id="root">` page and a JS asset that returns 200); reuse the existing 3-consecutive-failure rule and Telegram alert
**Acceptance Criteria:**
- A `workflow_dispatch` run against a deliberately wrong front-end URL sends one alert; a correct URL sends none

---

## EPIC-03 — Access Control and Security

**Maps to:** S2-26 – S2-30
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Description:** Switch on the access control built at v9.20 and record its live checks (closing the DL-089 access-remedy row), harden the Worker deploy, record the production and staging RLS re-reads, and close two small API security items.
**Estimated days:** 2.3

---

### ST-26 — Put access control in front of the front end and the API
**Source:** BLG-SEC-48
**S2:** S2-26
**Priority:** P2
**Effort:** M (~1–2 days)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Sequencing:** First in EPIC-03. Owner switch-on is Human-Delegation (runbook §3 Part B, `DEL-20261218-01`).
**UI-facing:** No
**Note:** Seated for its remainder only (v9.20 closure §6 row 1, remainder ~0.5d): the build merged at v9.20 ST-09. §1.4c step 1, step 1b (DL-089 access-remedy row), step 1c and step 1d.
**Scope:**
- Choose and set up an authenticating layer in front of the GitHub Pages site and the Render API (for example Cloudflare Access, or an authenticating proxy), so only the owner can load the app or call the API
- Keep CI, scheduled workflows and health checks working (service tokens or an allowlist), and document how they authenticate
- Update `credential_policy.md` §1.1, the threat model and the deploy/runbook docs; end the write-scope acceptance
**Acceptance Criteria:**
- An unauthenticated request to the site URL and to an API route is refused (recorded check, dated) *(restated: the v9.20 build is merged; this is the owner switch-on per `access_control_runbook.md` §3 Part B and its §5 live checks)*
- The owner's browser, CI workflows and scheduled jobs still work (each listed with evidence)
- `credential_policy.md` §1.1 records the remedy as in place and the 2026-10-15 acceptance as ended; the DL-089 access-remedy row can then close

---

### ST-27 — Check the Worker's edge secret before deploying it, and turn off Worker preview URLs
**Source:** BLG-OPS-234
**S2:** S2-27
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Sequencing:** Before the next Worker deploy, so the switch-on deploy is checked.
**UI-facing:** No
**Note:** §1.4c step 1, step 1a, step 1b and step 1c. Planning estimate raised one tier (0.5d → 1.0d): dispatched run and a live Worker deploy.
**Scope:**
- In `deploy.yml`, before `wrangler deploy`, run `wrangler secret list` and fail with a runbook pointer unless `EDGE_SHARED_SECRET` is listed as a secret
- Keep wrangler's config-diff output out of the log, or confirm the deploy can no longer print a plain-text Worker variable (with no plain-text variable left in the dashboard, the diff has none to print)
- Set `preview_urls = false` in `edge/wrangler.toml`
- Runbook §3 Part A step 6: say in bold that the Worker value must be type **Secret**, and why
**Acceptance Criteria:**
- A deploy against a Worker without the `EDGE_SHARED_SECRET` secret fails before `wrangler deploy`, with a message naming the runbook step (shown by a dispatched run or a scripted test, run ID recorded in the executing cycle's QA evidence log)
- The next Worker deploy log has no preview-URL warning and no Worker variable value
- `access_control_runbook.md` §3 Part A says the Worker value must be a Secret

---

### ST-28 — Turn on row-level security for every table the backend creates, and check it in CI
**Source:** BLG-BE-247
**S2:** S2-28
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner
**Sequencing:** After this release's first backend deploy.
**UI-facing:** No
**Note:** Seated for its remainder only (v9.20 closure §6 row 2, ~0.1d): AC 3 re-reads. ACs 1 and 2 were met at v9.20 ST-11.
**Scope:**
- Make every runtime `CREATE TABLE` also run `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` (one shared helper, idempotent), including the 12 creators outside `database.py`
- Add a CI check (script plus test) that fails when a backend `CREATE TABLE` has no matching RLS step
- Run the same check on staging's Supabase project and enable RLS there if needed (Human-Delegation; read-only query first)
- Record the decision in `data_model.md`: every public table has RLS on with no policies; access is only through the backend's `postgres` role; a policy is added only if a table is ever served through the Supabase client API
**Acceptance Criteria:**
- `SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity;` returns no rows on production and staging, with the date of each read recorded *(restated: AC 3 only; ACs 1–2 met at v9.20 ST-11)*

---

### ST-29 — Drop the unused allow_credentials flag from the API's CORS middleware
**Source:** BLG-SEC-45
**S2:** S2-29
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Set `allow_credentials=False` (or remove it) in `backend/main.py`
- Update `tests/test_cors_allow_list.py`, which currently asserts the credentials header, and `docs/infrastructure/cors_allow_list.md`
- Confirm the Pages frontend still loads data after deploy
**Acceptance Criteria:**
- A preflight from the Pages origin to production returns `200` with `access-control-allow-origin` and no `access-control-allow-credentials: true`, recorded with the date
- The Pages frontend loads data after the change, confirmed with the date

---

### ST-30 — Send `Cache-Control: no-store` on every API response that carries portfolio data
**Source:** BLG-SEC-47
**S2:** S2-30
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; API Contracts & Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Add `Cache-Control: no-store` (and `Pragma: no-cache`) to every response from routes returning portfolio, position, trade, cash, journal, plan or AI data, by one middleware with an explicit allow-list for public, cacheable routes (for example `/health`)
- Declare the header in `docs/reference/openapi.yaml` as a shared response header, and in `docs/specs/api_contracts/` once
**Acceptance Criteria:**
- A backend test asserts the header on a representative route from each group, and its absence on `/health`
- `openapi.yaml` declares the header; the OpenAPI drift gate passes

---

## EPIC-04 — AI Output Correctness

**Maps to:** S2-31 – S2-43
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Description:** Rule first which open §13.2 check items the `BLG-AI-43` rebuild subsumes, then fix the debrief focus sentence (note dates, day counts, gap-through-stop wording) and re-test `BLG-AI-41`, close the open journal-summary and briefing/chat check gaps that stay independent, and review the first live quarterly AI output sample from production.
**Estimated days:** 6.3

---

### ST-31 — Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes
**Source:** BLG-AI-47
**S2:** S2-31
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer
**Sequencing:** First in EPIC-04: its ruling decides whether each later check story in this EPIC ships as its own patch or returns to the backlog as a `BLG-AI-43` acceptance test.
**UI-facing:** No
**Note:** Seated by override so the subsumption ruling comes before the check patches the round-robin seats (net-neutral swap of capacity). Product Owner to confirm.
**Scope:**
- For each open BLG-AI check item, rule: subsumed by `BLG-AI-43` (becomes one of its acceptance tests), or independent
- Record the ruling on each item and on `BLG-AI-43`
**Acceptance Criteria:**
- Each listed item carries a dated ruling; subsumed items name the `BLG-AI-43` test that covers them and are closed when it ships

---

### ST-32 — Stop the debrief focus sentence repeating note dates and rewording note numbers
**Source:** BLG-AI-44
**S2:** S2-32
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After the AI-47 ruling.
**UI-facing:** No
**Note:** §1.4c step 1 and step 1c. Planning estimate raised one tier (0.5d → 1.0d): post-merge production regenerations.
**Scope:**
- In `_FOCUS_AREA_SYSTEM` / `_FOCUS_AREA_USER_TEMPLATE` (`backend/services/debrief_service.py`): say not to write day numbers or dates from the notes (refer to them as "the note's late-June peak" or "after the peak"), to write a note number only exactly as the note writes it, and not to work out new differences between figures
- Bump `PROMPT_VERSION` to v1.4 and update `trade_endpoints.md` and the golden fixture
- No change to the number check (Condition 2) or the 2026-12-15 ruling
**Acceptance Criteria:**
- A prompt test asserts the three instructions are present
- Post-merge, two production regenerations of the six BLG-AI-41 trades show a sentence on at least 11 of 12 runs, every shown sentence passes §13.2 and the prescriptive scan, and DELL's sentence does not call the trade a loss without saying it is the USD price move (closes BLG-AI-41 AC 1–2); recorded in the QA evidence log of the cycle that ships it
- The number check is unchanged

---

### ST-33 — Label what each number in the debrief prompt is, so the focus sentence states it correctly
**Source:** BLG-AI-41
**S2:** S2-33
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.15d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After `BLG-AI-44` merges and deploys (re-test only).
**UI-facing:** No
**Note:** Seated for its remainder only (v9.20 closure §6 row 3, ~0.1d; the AI Compliance & Governance Officer kept it open until `BLG-AI-44` ships). §1.4c step 1 and step 1d.
**Scope:**
- In `_FOCUS_AREA_USER_TEMPLATE`, label P&L as GBP and P&L % as the GBP return, the exit price as the fill, the stop at exit as the stop level (not the fill), and the notes as the user's own words, so note figures are attributed to the note
- Bump `PROMPT_VERSION`; update `trade_endpoints.md`
- Re-run the ST-23 reproduction (six production rows, real model, numbers and §13.2 checks) before and after
**Acceptance Criteria:**
- After `BLG-AI-44` deploys, in the re-run, DELL's sentence does not call the trade a loss without saying it is the USD price move, and SNDK's does not give the stop level as the exit price *(restated: SNDK met 2026-12-22; DELL not yet testable)*
- At least 11 of 12 runs show a focus sentence, and every shown sentence passes the §13.2 parameter-change check and the prescriptive scan *(restated: re-test after `BLG-AI-44`, which carries the same check as its own AC 2)*
- The number check is unchanged (no Condition 2 change)

---

### ST-34 — Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see
**Source:** BLG-AI-45
**S2:** S2-34
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Make the number check read numbers written as words (one to thirty) as numbers, so "six days" is checked against the source values like "6 days"
- If a day count between a note date and the exit is wanted, pass it as a computed figure; otherwise the BLG-AI-44 instruction not to use note dates covers it
- Tell the prompt that only the stop at exit is known, and not to describe how the stop moved during the hold
- Bump `PROMPT_VERSION` with BLG-AI-44 if shipped together
**Acceptance Criteria:**
- Tests: "six days earlier" fails when no source value is 6, and passes when the computed day count is 6; existing number-check cases unchanged
- A prompt test asserts the stop-history instruction
- The re-run for BLG-AI-44 shows no sentence describing the stop before the exit

---

### ST-35 — Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss
**Source:** BLG-AI-36
**S2:** S2-35
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After the AI-47 ruling.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Ask the AI Compliance & Governance Officer whether causal framing of an unmoved stop is a §13.2 failure, and rule a check form or prompt wording
- Pass the gap (exit below stop) to the prompt as a computed input so the sentence can state it
**Acceptance Criteria:**
- The ruling is recorded before the code change
- The STX 2026-07-02 sentence gets the ruled result, in a test
- Existing debrief check tests keep their results

---

### ST-36 — Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause
**Source:** BLG-AI-32
**S2:** S2-36
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Ask the AI Compliance & Governance Officer to rule on each sentence above, and on recording that the regex forms are not a complete set (residual risk)
- Implement the ruled forms, and state the residual risk in `ai_endpoints.md` and B-JS-04
**Acceptance Criteria:**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every ST-15, v9.13 ST-18 and v9.15 ST-25/ST-27 case keeps its result

---

### ST-37 — Make the reported-speech check linear and close its test gaps
**Source:** BLG-AI-33
**S2:** S2-37
**Priority:** P3
**Effort:** XS (<1h plus tests)
**Planning estimate:** 0.15d
**Owner:** Backend Engineering Patterns Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Find the last sentence end before the match in one pass (e.g. `max(text.rfind(c, 0, start) for c in ...)`) instead of `finditer` from 0
- Add tests for the untested paths above
**Acceptance Criteria:**
- 100 KB of reported matches is checked in under 0.5 s, in a test
- Each untested path above has a test with the ruled (A″) result
- All existing journal-summary tests pass

---

### ST-38 — Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to"
**Source:** BLG-AI-34
**S2:** S2-38
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** With `BLG-AI-32` (same detector).
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Ask the AI Compliance & Governance Officer to rule on the forms above, together with BLG-AI-32's sentences
- Extend the detector for the ruled forms
- Add them as caught cases, and nearby descriptive sentences as passing cases (e.g. "The stop trailed higher as price rose.", "Position size was halved after the loss."), to B-JS-04, B-DB-06 and B-CH-07 in `ai_s13_boundary_test_suite.md`
- Add the forms to `scripts/run_ai_output_boundary_sample_audit.py`
**Acceptance Criteria:**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result in the journal summary, briefing and chat checks, in tests
- The descriptive past-tense cases pass
- Every existing journal-summary, briefing and chat test keeps its result
- The sample audit reports the new forms

---

### ST-39 — One shared set of advice and non-advice sentences for every §13.2 output check
**Source:** BLG-AI-37
**S2:** S2-39
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; QA & Testing Owner
**Sequencing:** After `BLG-AI-32` and `BLG-AI-34`.
**UI-facing:** No
**Note:** §1.4c round-robin pass 5.
**Scope:**
- Create one fixture of labelled sentences: advice that must fail (with the §13.2 subject), and near misses that must pass (negations, refusals, reported or past-tense wording, rule-based recommendations)
- Run every §13.2 checker and the audit script against it in CI, with each checker's known exceptions listed explicitly
- Seed it from the B-JS-04, B-DB-06 and B-CH-07 cases and the sentences in BLG-AI-32 and BLG-AI-34
**Acceptance Criteria:**
- Every checker and the audit script run against the shared fixture in CI
- A sentence a checker gets wrong is either fixed or listed as a named exception with a backlog ID
- Adding a sentence to the fixture is the documented way to record a newly found phrasing

---

### ST-40 — Withheld briefing and chat copy hints at the advice it hides and invites rephrasing
**Source:** BLG-AI-38
**S2:** S2-40
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Frontend Specifications & UX Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Ask the AI Compliance & Governance Officer to re-rule the three strings (the copy is ruled verbatim)
- For a withheld action, use a code-written reason from the deterministic data where one exists (for example "stop breached" for EXIT)
- Chat: say what the assistant cannot do and what it can help with instead, without inviting a rephrase
**Acceptance Criteria:**
- The re-ruling is recorded before the change
- Backend tests assert the new strings; the Dashboard card and chat widget show them, checked by Playwright or a recorded staging run
- No withheld string implies which parameter the AI wanted to change

---

### ST-41 — Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check
**Source:** BLG-AI-39
**S2:** S2-41
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After `BLG-AI-34` and `BLG-AI-37`.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Ask the AI Compliance & Governance Officer whether wording that cites the strategy's own rule for a deterministic change passes, and on what evidence (for example the figure matches the computed trailing stop)
- Implement the ruled result and add the sentences to B-DB-06/B-CH-07 and the BLG-AI-37 shared set
**Acceptance Criteria:**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every existing briefing, chat and journal-summary test keeps its result

---

### ST-42 — Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed
**Source:** BLG-AI-40
**S2:** S2-42
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After `BLG-AI-34` and `BLG-AI-37`.
**UI-facing:** No
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Ask the AI Compliance & Governance Officer to rule on each sentence
- Extend the negation removal to coordinated verbs ("not be moved or tightened") and the declined form to "not able to advise on whether", if ruled
- Resolve a pronoun subject ("it", "them") to the stop or position size named earlier in the same sentence or the one before, if ruled
**Acceptance Criteria:**
- The ruling is recorded before the code change
- Each sentence above gets the ruled result, in a test
- Every existing briefing, chat and journal-summary test keeps its result

---

### ST-43 — Review the first live quarterly AI output sample from production
**Source:** BLG-GOV-399
**S2:** S2-43
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Infrastructure & Operations Owner
**Sequencing:** Production read through the read-only Supabase MCP server, each query shown to the user first.
**UI-facing:** No
**Note:** Its production-read dependency is now met by the read-only Supabase MCP server (2026-12-14). Meeting it can resolve the deferred `ESC-EXEC-20260910-01` (trigger: `BLG-GOV-399`).
**Scope:**
- Draw 10 production AI outputs from `ai_output_sampling_service`
- Check each against §13.2 and the §13.5 roster row for its feature (daily briefing + chat, Gemini thesis generation, post-trade debrief, monthly P&L narrative)
**Acceptance Criteria:**
- A dated audit doc records the outcome for each of the 10 outputs, citing every §13 clause that names AI output
- Each finding is filed as a backlog item

---

## EPIC-05 — Backend Correctness and Dependency Upgrades

**Maps to:** S2-44 – S2-53
**Owner:** Backend Engineering Patterns Owner; Head of Engineering
**Description:** Link override events to their position, detect month-end on the exchange calendar, settle the checklist-skip count and the monthly narrative restatement default, and upgrade or remove five ageing dependencies.
**Estimated days:** 5.9

---

### ST-44 — Link override events to their position, and bound the AI debrief's flags to the trade's window
**Source:** BLG-BE-186
**S2:** S2-44
**Priority:** P3
**Effort:** S (~1 day)
**Planning estimate:** 1.5d
**Owner:** Data Model & Domain Schema Owner; AI Compliance & Governance Officer
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Planning estimate carries its v9.15 calibration raise (+0.5d).
**Scope:**
- Set `position_id` on a plan's override events when the plan is linked to a position; back-fill existing linked rows; document the column lifecycle in `data_model.md`
- Debrief: filter flags by `position_id`, or by the trade's own date window
**Acceptance Criteria:**
- [ ] Override events for plan-linked trades carry `position_id`
- [ ] The debrief cites no flag dated outside the trade's window (unit test)

---

### ST-45 — Detect the live month-end on the exchange calendar, not weekdays only
**Source:** BLG-BE-187
**S2:** S2-45
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Detect the last session per market on its exchange calendar (reuse the NYSE observance rules from v9.12 ST-14's gap-risk session calendar; add LSE)
- Correct `rebalance-exit.yml`'s header comment about which job feeds the ranking
- Remove the §8.4 known-deviation line from `strategy_rules.md` (needs its own `strategy_rules.md` write route at the planning that seats this item)
**Acceptance Criteria:**
- A month whose last weekday is an exchange holiday is detected on its true last session (pytest)
- The §8.4 known-deviation line is removed

---

### ST-46 — Decide whether checklist_skipped should count plans rather than saves
**Source:** BLG-BE-189
**S2:** S2-46
**Priority:** P3
**Effort:** XS (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Product Owner; Strategy Rules & System Intent Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Product Owner decides: one event per save (as now), per plan, or only when the unchecked count changes
- If changed: implement in `trade_plans.py::_maybe_write_checklist_skipped_event` and update the contract
**Acceptance Criteria:**
- Decision recorded; if changed, pytest covers repeated saves of the same incomplete plan

---

### ST-47 — Monthly P&L narrative treats missing restatement fields as "not restated"
**Source:** BLG-BE-191
**S2:** S2-47
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Lead; Strategy Rules & System Intent Owner (§13 check)
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Decide the behaviour: fail closed (503, no model call) or pass an explicit restatement-unavailable flag in the inputs and prompt
- Update `build_inputs` and the input hash accordingly
- Update `reports_endpoints.md` §POST /reports/monthly-pnl/narrative
**Acceptance Criteria:**
- With the snapshot read mocked to fail, the narrative endpoint either returns 503 without calling the model or sends inputs that mark restatement as unavailable (unit test)
- No stored narrative row records `restated: false` for a month whose restatement status was unknown
- The contract documents the behaviour

---

### ST-48 — Upgrade the anthropic Python SDK from 0.105 to 2.x
**Source:** BLG-TECH-25
**S2:** S2-48
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Planning estimate carries its v9.15 calibration raise (+0.5d).
**Scope:**
- Bump `anthropic` to the latest 2.x in `backend/requirements.txt`, and confirm it resolves on Python 3.11.0 (BLG-TECH-24)
- Port `tests/test_upstream_call_helper.py` and `tests/test_gemini_claude_retry_backoff.py` to build errors from `httpx2`
- Run one live call per AI feature on staging
**Acceptance Criteria:**
- The backend installs and the full pytest suite passes on Python 3.11.0 with anthropic 2.x
- `utils/upstream_call.py` still retries on the four anthropic error types (tests)
- Each AI feature returns generated content on staging after the upgrade

---

### ST-49 — Remove the unused SQLAlchemy dependency
**Source:** BLG-TECH-26
**S2:** S2-49
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Delete the `sqlalchemy` line from `backend/requirements.txt`
**Acceptance Criteria:**
- `grep -ri sqlalchemy backend scripts tests` finds no import
- The full pytest suite passes and the Render staging backend builds and starts without it

---

### ST-50 — Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build
**Source:** BLG-TECH-27
**S2:** S2-50
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Add a pytest that builds a PDF from a fixed report and checks the bytes parse as a PDF with the expected page count
- Bump `reportlab` to the latest 5.x, confirming it resolves on Python 3.11.0 (BLG-TECH-24)
- Compare one exported tax-year PDF before and after
**Acceptance Criteria:**
- The new PDF build test passes on 4.2.5 before the bump and on 5.x after it
- An exported tax-year PDF from staging is checked for layout and fonts after the upgrade, with the result recorded

---

### ST-51 — Upgrade uvicorn from 0.24 to 0.54
**Source:** BLG-TECH-28
**S2:** S2-51
**Priority:** P3
**Effort:** XS (~0.25d)
**Planning estimate:** 0.25d
**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Bump `uvicorn[standard]` to the latest release, confirming it resolves on Python 3.11.0 (BLG-TECH-24)
**Acceptance Criteria:**
- The full pytest suite passes
- The Render staging backend starts and its access log lines keep their current format

---

### ST-52 — Upgrade framer-motion from 12 to 14 with a design check
**Source:** BLG-TECH-29
**S2:** S2-52
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Bump `framer-motion` to the latest 14.x and update the lockfile
- Run the Playwright suite
- Head of UX & Design checks the animated surfaces (modals, panels, page transitions) on staging
**Acceptance Criteria:**
- All Playwright shards pass in CI
- A recorded staging design check of the animated surfaces finds no unwanted change

---

### ST-53 — Upgrade lucide-react from 0.563 to 1.x with a design check
**Source:** BLG-TECH-30
**S2:** S2-53
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c round-robin pass 10.
**Scope:**
- Bump `lucide-react` to the latest 1.x and update the lockfile
- Run the Playwright suite
- Head of UX & Design checks the most-used icons on staging
**Acceptance Criteria:**
- All Playwright shards pass in CI, including the four specs that select icons by class
- A recorded staging design check finds no unwanted icon change

---

## EPIC-06 — Test Suite Health

**Maps to:** S2-54 – S2-66
**Owner:** QA & Testing Owner; Director of Quality
**Description:** Audit the test suite (mock drift against OpenAPI, mutation scores on money paths, traceability, flakiness and dead tests), regenerate and keep the state-changing action inventory current, rebalance the Playwright shards and close the oldest QA items.
**Estimated days:** 7.75

---

### ST-54 — Validate the shared Playwright mocks against the OpenAPI response schemas in CI
**Source:** BLG-QA-291
**S2:** S2-54
**Priority:** P2
**Effort:** L (~3–5 days, time-boxed; Release Planning may split it into stories, mock drift first)
**Planning estimate:** 1.5d
**Owner:** QA & Testing Owner; Director of Quality
**Sequencing:** Split into three stories (mock drift first, as the item asks).
**UI-facing:** No
**Note:** §1.4c step 1. Split into three stories as the item's Effort note allows (4.0d total; counts named in the item: 108 `waitForTimeout` calls in 54 specs, 33 pytest skips, 3 Playwright skip/fixme).
**Scope:**
- Mock drift: build a CI check that validates the API responses returned by the shared Playwright mocks (`tests/e2e/fixtures/api-mocks.js`, and inline `page.route` bodies where practical) against the response schemas in `docs/reference/openapi.yaml`, reporting each mismatch
**Acceptance Criteria:**
- The mock-vs-OpenAPI check runs in CI on every PR that touches `tests/e2e/` or `docs/reference/openapi.yaml`. It fails on a seeded mismatch and passes on `main`, with every mismatch on `main` fixed or filed. The run ID is recorded in the executing cycle's QA evidence log

---

### ST-55 — Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix
**Source:** BLG-QA-291
**S2:** S2-55
**Priority:** P2
**Effort:** L (~3–5 days, time-boxed; Release Planning may split it into stories, mock drift first)
**Planning estimate:** 1.5d
**Owner:** QA & Testing Owner; Director of Quality
**Sequencing:** Split into three stories (mock drift first, as the item asks).
**UI-facing:** No
**Note:** §1.4c step 1. Split into three stories as the item's Effort note allows (4.0d total; counts named in the item: 108 `waitForTimeout` calls in 54 specs, 33 pytest skips, 3 Playwright skip/fixme).
**Scope:**
- Mutation testing: apply the pilot's method (`docs/testing/mutation_testing_pilot_sizing_and_stop_ratchet.md`) to the P&L, FX and exit code paths, and triage the survivors
- Traceability: re-check the strategy-rule traceability matrix against every `strategy_rules.md` change since 2026-10-17 (including §8.4 Rebalance Exit and grace-day numbering)
**Acceptance Criteria:**
- A mutation score is recorded for the P&L, FX and exit modules, and each surviving mutant is triaged (test added, equivalent, or filed)
- The traceability matrix carries a dated row for each strategy rule changed since 2026-10-17

---

### ST-56 — Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report
**Source:** BLG-QA-291
**S2:** S2-56
**Priority:** P2
**Effort:** L (~3–5 days, time-boxed; Release Planning may split it into stories, mock drift first)
**Planning estimate:** 1.0d
**Owner:** QA & Testing Owner; Director of Quality
**Sequencing:** Split into three stories (mock drift first, as the item asks).
**UI-facing:** No
**Note:** §1.4c step 1. Split into three stories as the item's Effort note allows (4.0d total; counts named in the item: 108 `waitForTimeout` calls in 54 specs, 33 pytest skips, 3 Playwright skip/fixme).
**Scope:**
- Flakiness and speed: list every `waitForTimeout` and replace each with a condition wait or justify it; record the CI duration of each Playwright shard; fold in BLG-QA-75's flake-rate tracking
- Clean-up: review the 33 pytest skip markers and the 3 Playwright `skip`/`fixme` tests; triage the open BLG-QA items (merge duplicates, close met or obsolete ones)
- Write the findings to a dated report under `docs/testing/`, and file a backlog item for each finding the story does not fix
**Acceptance Criteria:**
- The `waitForTimeout` count is lower, and each one kept has a comment saying why. The per-shard CI duration is recorded in the report
- Each pytest skip and Playwright `skip`/`fixme` that is kept has a reason and a tracking item. The open BLG-QA items are triaged, with each outcome listed in the report
- The findings report is filed and linked from the executing cycle's QA evidence log

---

### ST-57 — Regenerate the state-changing action inventory from a full-suite call log
**Source:** BLG-QA-289
**S2:** S2-57
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1a (deferred lessons-learnt action, Provisional-Target v9.21). Planning estimate raised one tier (0.5d → 1.0d): a full-suite run (~3 hours locally).
**Scope:**
- Run the full suite with `API_CALL_LOG` set where it can finish: a CI job that uploads the call log from every shard as an artifact, or a local machine with enough CPU
- Regenerate every row of the inventory from that log, including call sites added since 2026-10-28 (re-run `scripts/check_frontend_api_calls.py`)
- Record the run (date, commit, test count) in §How This Was Produced
**Acceptance Criteria:**
- The inventory's run line names a full-suite run (all specs, every shard) dated after 2026-12-22
- Every state-changing call site that `scripts/check_frontend_api_calls.py` lists has a row
- Any action the regenerated log shows as uncovered is listed with a tracking item, recorded in the QA evidence log of the cycle that executes this item

---

### ST-58 — Keep the state-changing action inventory in step with the code
**Source:** BLG-QA-236
**S2:** S2-58
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** After ST for `BLG-QA-289` (regenerated inventory).
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- A CI check comparing the state-changing call sites from `check_frontend_api_calls.py`'s extractor with the inventory's call-site column, failing on a call site missing from the document
**Acceptance Criteria:**
- Adding an unlisted state-changing call fails the check (test)
- The check passes on the current tree and document

---

### ST-59 — Assert the Post-Trade Debrief button text colour directly
**Source:** BLG-QA-233
**S2:** S2-59
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Add `toHaveCSS('color', …)` assertions for both buttons in `tests/e2e/trade-debrief.spec.js`, in both themes
**Acceptance Criteria:**
- Generate and Regenerate assert slate-800 (`rgb(30, 41, 59)`) in light and slate-300 (`rgb(203, 213, 225)`) in dark, passing in CI

---

### ST-60 — Stop the frontend route check passing a literal path through a parameter route
**Source:** BLG-QA-234
**S2:** S2-60
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Director of Quality; API Contracts & Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- A call whose resolved path has no `{param}` must match a literal openapi path, or be listed in an allow-list with its reason (e.g. a hard-coded parameter value)
- A test for each case
**Acceptance Criteria:**
- `GET /positions/complainse` and `DELETE /trade-plans/bluk` fail the check (test)
- The check still passes on the real `src/` tree

---

### ST-61 — Test that live signal generation gives no entry signals for an unknown market
**Source:** BLG-QA-239
**S2:** S2-61
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Add a test with SPY data unavailable and FTSE data available: no US signals, UK signals unaffected, and `market_regime.spy_risk_on` is None in the response
**Acceptance Criteria:**
- The test fails if an unknown market is treated as risk-on again

---

### ST-62 — Rebalance the Playwright shards: shard 1 sets the E2E critical path
**Source:** BLG-QA-241
**S2:** S2-62
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 5.
**Scope:**
- Split the two largest shard-1 specs (for example the axe scan's light and dark describe blocks into separate files), or turn on `fullyParallel` if the suite tolerates it
- Re-measure per-shard test time on 3 `main` runs
**Acceptance Criteria:**
- The slowest shard's test phase is within 20% of the mean shard test phase on 3 `main` runs, recorded with run IDs
- No spec's scenarios are lost (the scenario count before and after is the same)

---

### ST-63 — Stub the backoff sleep in the retry tests instead of sleeping for real
**Source:** BLG-QA-242
**S2:** S2-63
**Priority:** P3
**Effort:** XS (<0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Patch the sleep used by `bounded_upstream_call` and the other backoff helpers in these files (or a shared fixture), keeping assertions on the number of attempts and the delays requested
**Acceptance Criteria:**
- The six files' summed Phase B time falls below 5s on a CI run, with the run ID recorded
- Each test still asserts the attempt count, and at least one asserts the requested backoff delays

---

### ST-64 — Add pytest --durations output to the CI Pytest Suite
**Source:** BLG-QA-243
**S2:** S2-64
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Director of Quality; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Add `--durations=25` (or similar) to the CI Pytest Suite's pytest invocations
- Note the change in `docs/ops/ci_pipeline_baseline.md`
**Acceptance Criteria:**
- A CI Pytest Suite run on `main` prints the slowest 25 tests with their setup, call and teardown times
- `ci_pipeline_baseline.md` says where to read per-test timing

---

### ST-65 — Suppress the ⌘K tip toast in Playwright by default
**Source:** BLG-QA-244
**S2:** S2-65
**Priority:** P3
**Effort:** XS (<1h plus test)
**Planning estimate:** 0.15d
**Owner:** Director of Quality
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Set `command-palette-tooltip-seen` in the shared `tests/e2e/fixtures/api-status-guard` fixture (or a base fixture) for every test
- Let the command-palette specs that test the tip opt back in
- Remove the per-spec `addInitScript` copies
**Acceptance Criteria:**
- No spec outside the command-palette tests sets `command-palette-tooltip-seen` itself
- The tip-toast tests still pass, and the full Playwright suite is green in CI

---

### ST-66 — Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan
**Source:** BLG-QA-245
**S2:** S2-66
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Add a seeded trade with an unmapped `exit_reason` (e.g. `'Manual Exit'`) to `tests/e2e/strategy-benchmark.spec.js`, updating the SC-SB-04b/c row and badge counts it changes
- Assert the fallback renders and include it in SC-SB-08a/b
**Acceptance Criteria:**
- SC-SB-08a/b scan five exit-reason elements, including the fallback, with no color-contrast violation in either theme

---

## EPIC-07 — Specifications and Data Definitions

**Maps to:** S2-67 – S2-76
**Owner:** Head of Specs Team; Data Model & Domain Schema Owner
**Description:** Correct the SI-02 linked-trade-plan definition found live at the rebalance, fix the drift checker and dependency register, document the unknown-regime responses, remove the retired thesis endpoint from live documents and align four contract and data-dictionary definitions with the code.
**Estimated days:** 3.4

---

### ST-67 — Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id
**Source:** BLG-SPEC-249
**S2:** S2-67
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 and step 1c. Planning estimate raised one tier (0.5d → 1.0d): read-only production run; the sweep is three live documents (`data_model.md`, `metrics/si02_drift_score.md`, `infrastructure/staging_setup.md`; grep 2026-12-22).
**Scope:**
- §2.4: replace the definition and query with the `trade_history.position_id = trade_plans.position_id` join (or the two-hop join through `positions`), with a changelog row
- Check whether `BLG-FEAT-30`'s attribution, `metrics_definitions.md` and any backend count use the same wrong join, and list them
- Tell the Roadmap Rebalance Engine to replace the query in `current_roadmap.md` §5 (this rebalance records both readings)
**Acceptance Criteria:**
- §2.4 carries the corrected join and a changelog row; a read-only production run of the corrected query is recorded with its date in the executing cycle's QA evidence log
- Every other place using `th.id = tp.position_id` is listed with its outcome (fixed or filed)

---

### ST-68 — check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives
**Source:** BLG-SPEC-207
**S2:** S2-68
**Priority:** P4
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Strip `--` comments only outside single-quoted literals
- Compare NaN/Infinity numeric defaults as text, and normalise empty-array forms (`ARRAY[]` and `'{}'`) to one form
- Add tests in `tests/test_check_data_model_drift.py` for each case
**Acceptance Criteria:**
- A fixture with `DEFAULT '--'` followed by another column parses both columns correctly
- `'NaN'::numeric` vs `'NaN'::numeric` and `ARRAY[]::text[]` vs `'{}'::text[]` do not report a mismatch
- The existing drift/orphan/dashboard tests still pass

---

### ST-69 — Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers
**Source:** BLG-SPEC-209
**S2:** S2-69
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** PMO Lead; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Rewrite the News API entry for Alpaca news
- Correct MIT-08 to say Stooq and Twelve Data are not active, and why
- In `docs/ops/external_api_credential_inventory.md`, retire the `NEWS_API_KEY` (newsapi.org) entry and record the Alpaca entry's cost tier (free while `ALPACA_DATA_FEED` is `iex`)
- Delete the two unused fetchers from `screener_data_service.py`, or record why they are kept
**Acceptance Criteria:**
- The register and the credential inventory match the code for news and screener fallbacks
- The two fetchers are either removed with tests still passing, or their retention is documented

---

### ST-70 — Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs
**Source:** BLG-SPEC-210
**S2:** S2-70
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** API Contracts & Documentation Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Update `position_endpoints.md` (§POST /positions/risk-off-alerts, §GET /positions/analyze), `signal_endpoints.md` (generate response) and `openapi.yaml` for the nullable/added fields
- Remove branches (b) and (c) from `dashboard.md` §Card 4 and `signals.md` §Market Status Bar, keeping the ruling (a) sentence
**Acceptance Criteria:**
- Each of the three contracts documents the unknown case, with `openapi.yaml` matching
- Neither page spec mentions "last known" or "risk-on with a warning" as a live behaviour

---

### ST-71 — Remove the retired generate-thesis endpoint from live documents
**Source:** BLG-SPEC-211
**S2:** S2-71
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** API Contracts & Documentation Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Canonical Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Redefine the thesis adoption rate on `POST /trade-plans/generate-plan` (or retire it), as a metrics decision
- Update the anomaly check's endpoint list and its contract text to the 5 live AI endpoints; keep historical audit rows readable
- Mark the endpoint retired in the three registers
**Acceptance Criteria:**
- `grep -rn "generate-thesis"` over `docs/specs`, `docs/governance`, `docs/ops` (excluding dated audit, decision and changelog records) and `backend/` finds only historical references
- The thesis adoption rate has a live denominator or is marked retired

---

### ST-72 — Strategy version comparison contract defines `win_rate` by R, the code by P&L
**Source:** BLG-SPEC-212
**S2:** S2-72
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** API Contracts & Documentation Owner; Metrics Definitions & Analytics Canonical Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 5.
**Scope:**
- Correct the contract's `win_rate` definition to `pnl > 0` over all closed trades in the window, citing §Win Rate, and keep the 0.0–1.0 scale note
- Add a one-line note to `metrics_definitions.md` §Win Rate naming this endpoint's proportion scale
**Acceptance Criteria:**
- The contract's `win_rate` definition matches the code and §Win Rate
- §Win Rate names the endpoint's 0.0–1.0 scale

---

### ST-73 — Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)`
**Source:** BLG-SPEC-213
**S2:** S2-73
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Metrics Definitions & Analytics Canonical Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Change the hour-scale row to convert hours to days (e.g. hours ÷ 8, minimum 0.15) and accept `m` as minutes; update the script and table together
- Update `tests/test_compute_effort_weighted_pvr.py` with `M (~10 hrs)`, `S (~4 hrs)` and `XS (~30m)` cases
- Appendix D changelog row
**Acceptance Criteria:**
- `M (~10 hrs)` weighs 1.25 days and `XS (<1h)` still weighs 0.15 (tests)
- Appendix F's table and the script still weight exactly the same values (parity test passes)
- The five backfilled readings are unchanged on re-run

---

### ST-74 — Open-position unrealised pnl uses a different basis from realised pnl
**Source:** BLG-SPEC-218
**S2:** S2-74
**Priority:** P3
**Effort:** S (~0.5d, plus a design pass if the code changes)
**Planning estimate:** 0.5d
**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Decide whether open-position `pnl` should move to the realised basis (`current value in GBP at the live rate − total_cost`)
- If yes: change `calculate_position_pnl()` and its callers (`get_positions_with_prices()`, `portfolio_service.py`, the nightly stored `pnl`), with a design pass, because displayed P&L changes on Positions, Dashboard and Portfolio
- If no: record the decision and the reason in `data_model_positions_dictionary.md` §5.2 and `metrics_definitions.md` §Realized / Unrealized P&L Split
**Acceptance Criteria:**
- The decision is recorded with its rationale by the Data Model & Domain Schema Owner
- Either the two bases agree in code and spec, or the dictionary states why they differ

---

### ST-75 — positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says
**Source:** BLG-SPEC-219
**S2:** S2-75
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 8.
**Scope:**
- Data Model & Domain Schema Owner decides which is canonical
- Align the losing side; a code change that alters the displayed percentage needs a design pass
**Acceptance Criteria:**
- §5.3 and the `pnl_pct` row state the same formula as the code that produces the displayed figure, or a code change brings the code to the spec
- The decision is recorded with its rationale

---

### ST-76 — List "Daily Monitor" as a secondary button in design_system.md
**Source:** BLG-SPEC-220
**S2:** S2-76
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 9.
**Scope:**
- Move "Daily Monitor" to the secondary actions list in `design_system.md` §Buttons, citing `positions.md` v2.24
**Acceptance Criteria:**
- `design_system.md` §Buttons lists "Daily Monitor" as a secondary action and no longer as primary

---

## EPIC-08 — Governance Process and Record Fixes

**Maps to:** S2-77 – S2-90
**Owner:** Head of Specs Team; PMO Lead
**Description:** Archive resolved escalations out of the state file (P2, over the single-read cap), split the four largest prompts so each fits a single read, add the P1/P2 Merge Gate check, the P3-next/P3-parked split and the production-only AC step, run the first §13.5 re-attestation, and clear the oldest governance items.
**Estimated days:** 13.55

---

### ST-77 — Archive Resolved escalation records out of .claude_current_state.json
**Source:** BLG-GOV-424
**S2:** S2-77
**Priority:** P2
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** PMO Lead
**Sequencing:** First in EPIC-08 (P2; state file over the single-read cap).
**UI-facing:** No
**Note:** §1.4c step 1 (P2).
**Scope:**
- Move `Resolved` escalation records to a registered archive (for example `claude/escalations/resolved_archive.json`), with an `OPERATIONAL_GUIDE.md` §13 row
- Update `execution_prompt.md` STEP -1.2A and the `post_ship_closure.md` SLA mirror rule to read open and deferred records only (CLAUDE.md §6 checklist)
- Update `scripts/validate_state_schema.py` / `state_schema.json` if the escalation map's shape changes
**Acceptance Criteria:**
- Every `Resolved` record is in the archive, and none remains in `.claude_current_state.json`
- The archive has an `OPERATIONAL_GUIDE.md` §13 row
- `execution_prompt.md` STEP -1.2A and the `post_ship_closure.md` SLA mirror name open and deferred records only
- `python3 scripts/validate_state_schema.py` reports `VALID`
- `.claude_current_state.json` is under 15,000 bytes after migration
- `.claude/hooks/inject_current_state.py` output is unchanged (same header fields and unresolved escalations)

---

### ST-78 — Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row
**Source:** BLG-GOV-437
**S2:** S2-78
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 (P2).
**Scope:**
- Add a commit-time check (in `scripts/check_staged_backlog_ids.py` or a sibling script run by `.githooks/pre-commit` and CI) that fails when a staged new `backlog.md` item at P1 or P2 has a `**Source:**` naming the active cycle (`.claude_current_state.json.active_cycle`) and no `qa_evidence_EPIC-*.md` `## Merge Gate Confirmations` row of that cycle names its ID
- Give a clear failure message naming the item and the row to add; allow an explicit, dated override line for an item filed before the QA log exists
- Keep `execution_prompt.md` STEP 5.3 as the backstop, and name the new check in STEP 4 (CLAUDE.md §6 checklist; no prompt size baseline raised)
**Acceptance Criteria:**
- A test stages a new P2 item whose Source names the active cycle with no Merge Gate row, and the check fails; with the row added it passes; an item for another cycle, or a P3, passes
- The check runs on commit and in CI
- `execution_prompt.md` STEP 4 names the check

---

### ST-79 — Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take
**Source:** BLG-GOV-439
**S2:** S2-79
**Priority:** P2
**Effort:** S (~0.5–1d)
**Planning estimate:** 0.75d
**Owner:** Head of Specs Team; PMO Lead; FinOps & Resource Architect
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 (P2).
**Scope:**
- `release_planning_prompt.md` §1.4c and `backlog_management_prompt.md`: within P3, a `P3-next` tag capped at ~2 releases of capacity (counted in the ready pool) and `P3-parked` (reported separately); how items move between them at `groom backlog`
- `ready_pool_history.md`: a column or note for the P3-parked days from the first release that uses the split
- CLAUDE.md §6 checklist for each prompt changed
**Acceptance Criteria:**
- Both prompts define the split and its cap; the first Release Planning run after it records ready-pool days with P3-parked excluded and reported

---

### ST-80 — Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification
**Source:** BLG-QA-293
**S2:** S2-80
**Priority:** P2
**Effort:** S (~0.5–1d)
**Planning estimate:** 0.75d
**Owner:** Director of Quality; QA Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1 (P2).
**Scope:**
- Sprint Planning: a "production-only ACs" table in `sprint_backlog.md` (AC, read-only check, owner, when)
- Delivery Verification: a fixed set of read-only production queries through the Supabase MCP (e.g. latest earnings `data_status`, nightly job timestamps, last stop recalculation), each shown to the user before it runs, results in `verification_report.md`
- CLAUDE.md §6 checklist for each prompt changed
**Acceptance Criteria:**
- Both prompts carry the step; the next cycle's `sprint_backlog.md` has the table and its `verification_report.md` the query results

---

### ST-81 — Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06
**Source:** BLG-GOV-444
**S2:** S2-81
**Priority:** P2
**Effort:** M (~1.5–2 days)
**Planning estimate:** 1.75d
**Owner:** Strategy Rules & System Intent Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1. Must complete before 2027-02-06. Held at its estimate: the roster is the §13.5 table.
**Scope:**
- Re-attest each feature on the §13.5 roster against §13.1/§13.2 and record the outcome per feature
- Decide `BLG-BE-136`'s deviation (resolve, renew with a new date, or retire the trigger)
**Acceptance Criteria:**
- A dated re-attestation record covers every roster feature, and `BLG-BE-136` carries a dated decision, both before 2027-02-06

---

### ST-82 — Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write
**Source:** BLG-GOV-429
**S2:** S2-82
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1c: committed in the v9.21 §3 section (a P3 outside a programme phase; this seat also meets `BLG-GOV-433` AC 2).
**Scope:**
- `roadmap_prompt.md` §7.2 step 1 (and §2.4 "Structured history" for the PVR row): compute the row read-only during the step; append it at STEP 9 as an item of the STEP 8.5.B write plan (CLAUDE.md §6 checklist)
**Acceptance Criteria:**
- §7.2 step 1 and §2.4 name the STEP 9 append and the write-plan row
- The next rebalance's `run_manifest.md` is the first file written in its cycle

---

### ST-83 — Split `execution_prompt.md` into a core plus an appendix so it fits a single read
**Source:** BLG-GOV-379
**S2:** S2-83
**Priority:** P3
**Effort:** L (~3–5d)
**Planning estimate:** 4.0d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 1.
**Scope:**
- Split `execution_prompt.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.
**Acceptance Criteria:**
- `wc -c claude/system/execution_prompt.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### ST-84 — Split `shared_standards.md` into a core plus an appendix so it fits a single read
**Source:** BLG-GOV-380
**S2:** S2-84
**Priority:** P3
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** Head of Specs Team
**Sequencing:** After `BLG-GOV-379` (same pattern).
**UI-facing:** No
**Note:** §1.4c round-robin pass 2.
**Scope:**
- Split `shared_standards.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.
**Acceptance Criteria:**
- `wc -c claude/system/shared_standards.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### ST-85 — Trim or split `post_ship_closure.md` so it fits a single read
**Source:** BLG-GOV-381
**S2:** S2-85
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** After `BLG-GOV-379` (same pattern).
**UI-facing:** No
**Note:** §1.4c round-robin pass 3.
**Scope:**
- Split `post_ship_closure.md` into a core plus an appendix, following the `BLG-GOV-343` method (rationale and detail to the appendix; mandatory process steps stay in the core with one-line pointers).
- Update every reference to the moved sections, CLAUDE.md §1 if the load instruction changes, and the OPERATIONAL_GUIDE.md §13 and §14 rows for the new appendix file.
- Apply the CLAUDE.md §6 checklist.
**Acceptance Criteria:**
- `wc -c claude/system/post_ship_closure.md` is at most 68,500 bytes.
- The appendix exists with a Class 6 header and is registered in OPERATIONAL_GUIDE.md §13 and §14.
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is either still in the core or reached by an explicit pointer from it).
- `governance-drift` reports all versions in sync.

---

### ST-86 — Split `release_planning_prompt.md` so it fits a single read
**Source:** BLG-GOV-383
**S2:** S2-86
**Priority:** P3
**Effort:** M (~1d)
**Planning estimate:** 1.0d
**Owner:** Head of Specs Team
**Sequencing:** Splits `release_planning_prompt.md`; independent of the other three splits but uses the same core-plus-appendix pattern as `BLG-GOV-379`.
**UI-facing:** No
**Note:** §1.4c round-robin pass 4.
**Scope:**
- Move rationale, history and worked examples into a new `claude/system/release_planning_prompt_appendix.md`, following the `roadmap_prompt.md` / `roadmap_prompt_appendix.md` pattern, leaving every mandatory STEP in the core or reached by an explicit pointer
- Register the appendix in `OPERATIONAL_GUIDE.md` §13 and §14 under the CLAUDE.md §6 checklist
**Acceptance Criteria:**
- The core file is at or under 68,500 bytes (`wc -c`)
- No mandatory STEP is moved out of the core (every STEP heading in the pre-split file is still in the core or reached by an explicit pointer from it)
- `governance-drift` reports all versions in sync

---

### ST-87 — Let compute_effort_weighted_pvr.py take the window as an argument
**Source:** BLG-GOV-384
**S2:** S2-87
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 5.
**Scope:**
- Add a `--window vA-vB` argument; derive each version's cycle folder from `claude/cycles/*__release-<v>` instead of the hard-coded map
- Keep the current no-argument run reproducing Appendix F's 5 backfilled readings
- Update STEP 2.4's script sentence via the CLAUDE.md §6 checklist once the script no longer needs editing per window
**Acceptance Criteria:**
- `python3 scripts/compute_effort_weighted_pvr.py --window v9.6-v9.10` prints 0.327 with 155/155 coverage, with no source edit
- The no-argument run still prints 0.457 / 0.115 / 0.109 / 0.021 / 0.093

---

### ST-88 — Append the role-share history row at post-ship closure
**Source:** BLG-GOV-394
**S2:** S2-88
**Priority:** P3
**Effort:** XS (~0.25 day)
**Planning estimate:** 0.25d
**Owner:** Director of HR; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 6.
**Scope:**
- Post-ship closure runs `scripts/compute_role_share_history.py` for the closed cycle and appends the row
**Acceptance Criteria:**
- [ ] After the next closure the file includes that cycle's row

---

### ST-89 — Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections
**Source:** BLG-GOV-396
**S2:** S2-89
**Priority:** P3
**Effort:** XS (~0.25 day)
**Planning estimate:** 0.25d
**Owner:** Head of Specs Team; PMO Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 7.
**Scope:**
- Add both sections to §1.3a's read list: record the explicitly-ungated count in `run_manifest.md`, and review any allow-list entry flagged `REVIEW DUE` or no longer present, keeping it with a new review date or raising its removal
- Apply the CLAUDE.md §6 governance edit checklist (version bump, OPERATIONAL_GUIDE.md §14, `prompt_change_log.md`)
**Acceptance Criteria:**
- §1.3a names both sections and the disposition for each
- The next Release Planning run's `run_manifest.md` records the explicitly-ungated count and any allow-list review outcome

---

### ST-90 — Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md`
**Source:** BLG-GOV-402
**S2:** S2-90
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c round-robin pass 9.
**Scope:**
- At the next `run roadmap` (STEP 2.4), add a dated footnote beneath the History table naming both rows, the old and corrected effort-weighted readings, and ST-48 as the cause. Do not edit the rows themselves
**Acceptance Criteria:**
- `product_value_ratio_history.md` has a footnote stating 0.021 → 0.024 (v9.1–v9.5) and 0.093 → 0.104 (v9.3–v9.7), citing ST-48 / `BLG-SPEC-191`
- The two History rows are unchanged

---
