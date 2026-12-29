**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Sealed
**Last Updated:** 2026-12-29
**Cycle:** 2026-12-29__release-v9.22
**Release:** v9.22
**Sprint Goal:** Make the data pages load on staging within 5 seconds and the backend tests finish within 5 minutes on a pull request, fix the P2 defects in the heat calculator, stored P&L, endpoint test and month-end ranking, and clear the rest of the 120-story slice.
**Backlog Slice Source:** Original: `claude/cycles/2026-12-29__release-v9.22/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (design-gate corrections) and the Acceptance Criteria Corrections below

# Sprint Backlog — 2026-12-29__release-v9.22

## Merge Order

**EPIC merge sequence:** EPIC-04 → EPIC-03 → EPIC-05 → EPIC-01 → EPIC-02 → EPIC-06 → EPIC-07 → EPIC-08.
- **EPIC-04** first: it holds the P1 (ST-57), and faster checks help every later pull request.
- **EPIC-03** second: the slow-loading fix and three of the P2 backend defects. ST-91 needs ST-54 on staging.
- **EPIC-05** third: small and independent. Its workflow changes follow EPIC-04's.
- **EPIC-01** fourth: splits the Positions page before the colour sweep.
- **EPIC-02** fifth: ST-34's colour sweep runs over the split components.
- **EPIC-06** sixth: `ai_service.py`, after the P&L and breach data settle.
- **EPIC-07** seventh: scenario IDs and the coverage index, once every other EPIC's specs are in.
- **EPIC-08** last: prompt changes do not alter the running engine mid-sprint.

**Fallback:** EPIC-05 and EPIC-01 may swap. No EPIC waits for another's `post-merge` check, except ST-91, which needs ST-54 deployed to staging. If the sprint must stop early, EPIC-08's P3 stories are the first to leave, through the amendment cycle or carry-over.

**`execution_state.json`:** Sprint Execution STEP 0 creates the file on `main`. Every EPIC branch starts from main's copy and updates its own section; no branch creates or overwrites it. Designated owner: EPIC-04, first in execution order.

**Shared files across EPICs:**

| Shared file | EPICs / stories | Owner EPIC | Rule |
|---|---|---|---|
| `execution_state.json` | all | EPIC-04 | Starts on `main`; update own section only |
| `.github/workflows/*` | EPIC-04 all; EPIC-05 ST-66, ST-67, ST-68, ST-72; EPIC-01 ST-17; EPIC-07 ST-84 | EPIC-04 | Rebase. Keep required check names |
| `position_service.py`, `portfolio_service.py` | EPIC-03 ST-38, ST-39; EPIC-01 ST-06 | EPIC-03 | ST-06 rebases |
| `monthly_pnl_narrative_service.py` | EPIC-03 ST-48; EPIC-02 ST-28; EPIC-06 ST-80 | EPIC-03 | In that order |
| `ai_service.py`, `ai_endpoints.md`, `CHAT_PROMPT_VERSION` | EPIC-03 ST-51; EPIC-06 ST-77 to ST-79 | EPIC-06 | ST-78 before ST-79 |
| `strategy_rules.md`, `strategy_version_registry.py` | EPIC-03 ST-46, ST-50, ST-56; EPIC-06 ST-82 | EPIC-03 | One commit each, taking the next version, with its Change Log row, registry entry and §15 re-run |
| `openapi.yaml`, contracts, `api_changelog.md` | EPIC-01, 02, 03, 05, 06 | First to merge | Union of paths, highest version (CLAUDE.md §8 step 3) |
| `data_model.md` | EPIC-03 ST-41, ST-53, ST-54, ST-55; EPIC-05 ST-75; EPIC-08 ST-116, ST-117 | EPIC-03 | Ascending migration blocks; take the next DS number. ST-116 last |
| `src/components/**` | EPIC-01 ST-04 to ST-15; EPIC-02 ST-34; EPIC-03 ST-46 | EPIC-01 | EPIC-02 rebases before ST-34 |
| `positions.md`, `dashboard.md`, `trade_plan.md` | EPIC-01; EPIC-02; EPIC-07 ST-87 | EPIC-01 | Rebase |
| `tests/e2e/*` | EPIC-01, 02, 03, 07 | EPIC-07 | ST-83 renames after the others merge |
| `velocity_metrics.md` | EPIC-07 ST-95; EPIC-08 ST-101 | EPIC-07 | ST-101 rebases |
| `post_ship_closure.md` | EPIC-04 ST-65; EPIC-08 ST-101, ST-103, ST-106, ST-114 | EPIC-04 | ST-65 merges before EPIC-08 starts these |
| `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` | EPIC-04 ST-65; EPIC-08 | EPIC-08 | Re-read the top row before each bump (CLAUDE.md §8 step 2a) |
| `backlog.md` | new follow-up items | — | `/backlog-add`; run `check_backlog_item_integrity.py` after each merge |

## Acceptance Criteria Corrections

The sealed slice is not edited. The Product Owner agreed these on 2026-12-29 (`sprint_planning_prompt.md` §4.3). They take precedence over the slice.

| Story | Criterion as written | Read it as | Why |
|-------|----------------------|------------|-----|
| ST-05 AC 2 | Each pill label has one component, used in `Positions.js` and `TodayList.js` | …used in the Positions table and cards (wherever ST-04 puts them) and in `TodayList.js` | ST-04 moves that code out of `Positions.js` |
| ST-20 AC 1 | `label` and `button-name` are removed from `KNOWN_VIOLATIONS['TradeEntry:light']` | …and from `['TradeEntrySetupThesisDigest:light']` | The second scan of the same page lists the same two findings |
| ST-57 AC 2 | An alert fires before either allowance runs out | A scheduled check alerts if the repository stops being public, and the forecast against the free private-plan limits is recorded | The repository stays public, where standard runner minutes are not billed |
| ST-105 AC 2 | The executing cycle's logs average at least 30% fewer bytes per story than v9.19's | The logs of the next release, created from the new template, do | EPIC-08 merges last, after most of this release's logs are written |

## Sprint Scope

### EPIC-01 — Positions Page and Trading Screen Fixes (build-and-ship)

**Maps to:** S2-01 – S2-17
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 7.00 days
**Risk IDs:** RISK-05, RISK-08, RISK-06
**Execution sequence:** 4

#### ST-01 — Fix the Prospective Heat Calculator: it shows no result and treats US prices as pounds

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-01` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-378 (P2). Two callers: the panel and Research View.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-02 — Say on the tax-year report that HMRC's share-matching rules are not applied

**Owner:** Financial Reporting & Records Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-02` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-366 (P2). The CSV headings move to row 8.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-03 — Make the ESLint 9 flat config load an ESLint-9-compatible react-hooks plugin

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-03`

**Dependencies:** None

**Notes:** BLG-TECH-33 (P3). Removing the hooks rules instead needs Product Owner sign-off (protected file).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-04 — Split src/pages/Positions.js into smaller modules

**Owner:** Head of Engineering
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-04`

**Dependencies:** None

**Notes:** BLG-TECH-34 (P3). `Positions.js` is 1,672 lines today.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-05 — Share the breach test and exit pills across the Positions decision-first table

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-05` and the Acceptance Criteria Corrections above

**Dependencies:** ST-04

**Notes:** BLG-FE-289 (P3). AC 2 corrected (see Acceptance Criteria Corrections).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-06 — Decide one basis for the Positions "To stop" % so it matches the Risk Dashboard

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-06` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04

**Notes:** BLG-SPEC-232 (P3). Adds `stop_distance_pct` to `GET /positions`. The breach test does not change. Estimate 0.5d to 0.75d: new API field and one shared helper.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-07 — Decide where an in-grace position already below its stop sorts on Positions

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-07` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04

**Notes:** BLG-SPEC-233 (P3). Display only: an in-grace position is never given an exit suggestion (§13). Estimate 0.15d to 0.25d: order and cell text built in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-08 — Settle three grace display rules left open by the single grace view

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-08` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04; built with ST-09

**Notes:** BLG-SPEC-234 (P3). The grace sentence moves to n − 1. Estimate 0.15d to 0.25d: day count and row ID built in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-09 — Decide whether the grace view lists positions whose grace has just ended

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-09` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04; built with ST-08

**Notes:** BLG-SPEC-235 (P3). Lists only positions in grace now. Estimate 0.15d to 0.25d: list rule built in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-10 — Decide whether a fresh "Data as of" line belongs in the Positions warning strip

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-10` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04; built with ST-11

**Notes:** BLG-SPEC-236 (P3). A strip shows only for a real warning or a failed check. Estimate 0.15d to 0.25d: strip rule built in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-11 — State what a Positions warning strip entry shows when its source query fails

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-11` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04; built with ST-10

**Notes:** BLG-SPEC-244 (P3). Change both `["drawdown-status"]` queries together. Estimate 0.15d to 0.5d: failed-check entries with Retry, on two queries.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-12 — Reword the Today list Stops moved rules to match how stop moves are recorded

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-12` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-238 (P3). Remainder: the empty-state text and its test.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-13 — Count Dashboard Card 3 with the same in-grace rule as the grace view it opens

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-13` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-09

**Notes:** BLG-FE-291 (P3). Shipped at v9.18. Remainder: the Playwright case.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-14 — Make the Trail Stop footnote cover positions at a loss

**Owner:** Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-14` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04

**Notes:** BLG-FE-270 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-15 — Today list: treat a non-array GET /positions response as an error, not an empty list

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-15` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-280 (P3). All five groups that read `GET /positions`, plus signals and market status.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-16 — Decide whether the Exit Zone badge should follow the trade plan's R target instead of a fixed 2R

**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-16` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-239 (P3). Fixed 2R, decided by the user. No `strategy_rules.md` change. Estimate 0.5d to 0.15d: decided at the gate; constant and registry remain.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-17 — Add two source guards: a page-size warning and a shared grace predicate lint

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-17`

**Dependencies:** ST-03, ST-04, ST-13

**Notes:** BLG-TECH-35 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship)

**Maps to:** S2-18 – S2-37
**Owner:** Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 8.55 days
**Risk IDs:** RISK-05, RISK-06
**Execution sequence:** 5

#### ST-18 — Reset the pre-entry acknowledgement when the checks change

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-18` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-269 (P3). On Trade Plan the tick is advisory; AC 1 covers the cleared tick only there.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-19 — position_form.md: decide whether Trade Entry inputs that differ from the plan snapshot make it stale

**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-19` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-18

**Notes:** BLG-SPEC-228 (P3). Checks run again when shares, entry or stop differ from the plan by more than 5%. Estimate 0.15d to 0.5d: 5% comparison built in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-20 — Label the Trade Entry Risk % and date inputs and the market Select

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-20` and the Acceptance Criteria Corrections above

**Dependencies:** None

**Notes:** BLG-FE-286 (P3). AC 1 corrected (see Acceptance Criteria Corrections).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-21 — Carry entry price and signal from Research View's "Create Trade Plan"

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-21` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-283 (P3). Also corrects the signal status values in the contract. The gate found that Research View may pick the wrong signal when a ticker has two on one day (`backend/routers/research.py:171–175`): fix it here if small, otherwise file it.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-22 — Offer "Start Trade from Plan" right after a new plan is saved

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-22` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-21

**Notes:** BLG-FE-284 (P3). Documents the three planned fields in the contract.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-23 — Review "Plan this" placement on watchlisted cards and the "§4.1" wording in the suggested-size line

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-23` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-UX-09 (P3). Remainder: the button placement.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-24 — trade_plan.md §5b: drop the `HAS_AI` gate from the "Improve with AI" description

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-24`

**Dependencies:** None

**Notes:** BLG-SPEC-229 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-25 — trade_history.md: document the `?ticker=` URL filter

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-25`

**Dependencies:** None

**Notes:** BLG-SPEC-227 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-26 — Trade History: show the `?ticker=` banner only where the filter applies

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-26`

**Dependencies:** ST-25

**Notes:** BLG-FE-276 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-27 — Give the Trade History filters, AI summary and view toggle light-theme colours

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-27` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-285 (P3). Remainder: the unscoped scan.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-28 — Decide whether a failed Regenerate should keep the existing AI monthly summary

**Owner:** Product Owner; Financial Reporting & Records Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-28` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None. Cross-EPIC: ST-48 (EPIC-03) merges first, same service

**Notes:** BLG-FE-272 (P3). Adds `kept_previous`. The same service is edited by ST-48 and ST-80. Estimate 0.15d to 0.5d: keeping the stored summary is now a build.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-29 — Decide whether the portfolio value and allocation charts removed with the legacy Dashboard should return

**Owner:** Product Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-29` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-274 (P3). Later builds are BLG-FE-380 and BLG-FE-381. Estimate 0.5d to 0.15d: decided at the gate; verify and close.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-30 — Analytics section link: keep the section in view while sections above it finish loading

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-30` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-275 (P3). AC 1 as restated in the addendum. Idle must hold for 150 ms; restore the user-scroll rule and SC-SEC-07.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-31 — Make the Signals "Rebalance Exit" badge meet WCAG AA contrast

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-31` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-267 (P3). The badge is amber "Month-End Exit" and already passes. Estimate 0.5d to 0.25d: no colour change; axe check only.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-32 — Build or retire the Strategy vs backtest P&L bar chart in strategy_benchmark.md §5.2

**Owner:** Frontend Specifications & UX Documentation Owner; Product Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-32` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-246 (P3). Later work is BLG-FE-382. Estimate 0.5d to 0.15d: retired at the gate; verify and close.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-33 — Decide whether the DashboardCard label should stay primary text or return to secondary

**Owner:** Head of UX & Design; Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-33` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-UX-10 (P3). Label returns to `text-app-muted`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-34 — Move the remaining shared components onto the semantic colour tokens

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 3.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-34` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-33. Cross-EPIC: EPIC-01 merged first

**Notes:** BLG-FE-288 (P3). The largest story. No visible change is intended; a deliberate colour change returns it to the design gate.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-35 — Replace moment with date-fns on System Status and remove moment

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-35` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-TECH-31 (P3). Remainder: one Playwright test.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-36 — navigation.md §Default Expansion: state when the sidebar collapse state resets

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-36` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-226 (P3). Documents shipped behaviour; changing `Layout.js` returns it to the design gate.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-37 — Align dashboard.md §1A Earnings Alert click target with the shipped card

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-37`

**Dependencies:** None

**Notes:** BLG-SPEC-241 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-03 — Backend Speed and Data Correctness

**Maps to:** S2-38 – S2-56
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Estimated effort:** 12.15 days
**Risk IDs:** RISK-02, RISK-03, RISK-08, RISK-06
**Execution sequence:** 2

#### ST-38 — Find and fix the slow data loading on staging and the live app

**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Estimated effort:** 2.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-38`

**Dependencies:** None

**Notes:** BLG-BE-257 (P2). If the targets cannot be met in code, record the cause and take the choice to the Product Owner (RISK-03). Ask before any query on the staging database.

**Staging-only ACs:** AC 2 and AC 3 (staging timings after the fix deploys) are `post-merge`. Tracked by **BLG-BE-257** (source item stays open until met). The AC 1 timings on staging and production are reads, done in-sprint

**Status at sprint open: ready**

---

#### ST-39 — Keep stored P&L in step with the price in the nightly job

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-39` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-255 (P2). Also fixes the P&L that the AI briefing and chat read.

**Staging-only ACs:** AC 2 and AC 3 (staging, after a nightly run) are `post-merge`. Tracked by **BLG-BE-255** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-40 — Make the System Status endpoint test safe to run and its result meaningful

**Owner:** Head of Engineering; Director of Quality
**Estimated effort:** 2.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-40` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-258 (P2). Adds `summary.skipped`. An unknown environment counts as production.

**Staging-only ACs:** AC 4 (two staging runs in a row) is `post-merge`. Tracked by **BLG-BE-258** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-41 — Stop a failed index download from counting as a valid momentum ranking

**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-41`

**Dependencies:** None

**Notes:** BLG-BE-261 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-42 — Write attributed provider calls off the response path and on shutdown

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-42`

**Dependencies:** None

**Notes:** BLG-BE-195 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-43 — Retire the per-call-site Alpaca call logging now that every Alpaca call is attributed

**Owner:** Head of Engineering; FinOps & Resource Architect
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-43`

**Dependencies:** ST-42

**Notes:** BLG-TECH-32 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-44 — Decide how Regime Adherence counts a trade plan saved while the regime was unknown

**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-44` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-196 (P3). If the ruling needs a new label or figure on screen, the story returns to the design gate.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-45 — Fire the risk-off regime alert for a measured market while the other market is unknown

**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-45` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-197 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-46 — Reject a non-positive FX override in POST /portfolio/size

**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-46` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-199 (P3). §4.1.4 line confirmed. The three sizing surfaces need the amber message. Estimate 0.15d to 0.25d: message for the sizing widget and a Playwright case.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-47 — Run the remaining ensure_* DDL calls once per process

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-47`

**Dependencies:** None

**Notes:** BLG-BE-200 (P3). Rows 27 and 28 of the listing are the open ones.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-48 — Use the typographic minus in the monthly P&L summary fallback

**Owner:** Financial Reporting & Records Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-48` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-201 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-49 — Reuse one connection for the monthly P&L exit-condition breakdown

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-49`

**Dependencies:** None

**Notes:** BLG-BE-202 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-50 — Move strategy v1.17 and v1.20 effective dates to their deploy dates

**Owner:** Strategy Rules & System Intent Owner; Financial Reporting & Records Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-50`

**Dependencies:** None

**Notes:** BLG-BE-203 (P3). Dates confirmed: 17 and 30 October 2026. v1.20's window becomes empty because v1.21 also starts on 30 October; the registry allows this. If the production stamps disagree with the dates, stop and ask.

**Staging-only ACs:** AC 2 (production listing) is a read, done in-sprint; if not done it is `post-merge`. Tracked by **BLG-BE-203** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-51 — Return journal-summary history trade_ids as an array of UUID strings

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-51`

**Dependencies:** None

**Notes:** BLG-BE-206 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-52 — Net R-multiple must not treat a US trade's USD risk as GBP when entry_fx_rate is NULL

**Owner:** Head of Engineering; Financial Reporting & Records Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-52` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-209 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-53 — Record or correct US lifecycle-state history written from v9.12 to v9.16

**Owner:** Data Model & Domain Schema Owner; Head of Engineering
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-53`

**Dependencies:** None

**Notes:** BLG-BE-210 (P3). Correcting production rows needs the owner’s go-ahead first.

**Staging-only ACs:** AC 1 needs a production count, done in-sprint; if not done it is `post-merge`. Tracked by **BLG-BE-210** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-54 — Snapshot Plan vs Reality's planned entry from the linked plan, not the signal's price at exit

**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-54` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-212 (P3). The Data Model & Domain Schema Owner decides whether the signal fallback stays.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-55 — Align the settings table's live defaults for the fixed strategy columns

**Owner:** Data Model & Domain Schema Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-55`

**Dependencies:** None

**Notes:** BLG-SPEC-247 (P3). The owner decides between new defaults and dropping the columns, then runs the migration on both environments.

**Staging-only ACs:** AC 1 (drift check on staging and production after the migration) is `post-merge`. Tracked by **BLG-SPEC-247** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-56 — Cross-reference §9.1's exit refusal from §8.3 manual exit

**Owner:** Strategy Rules & System Intent Owner; Product Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-56`

**Dependencies:** None

**Notes:** BLG-SPEC-243 (P3). Ruling given 2026-12-29: the refusal stands. §8.3 wording is under Named-file writes.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-04 — CI Capacity and Speed

**Maps to:** S2-57 – S2-65
**Owner:** Infrastructure & Operations Owner; Head of Engineering; Director of Quality
**Estimated effort:** 6.15 days
**Risk IDs:** RISK-01, RISK-04, RISK-07, RISK-06
**Execution sequence:** 1

#### ST-57 — Keep the scheduled trading jobs running within the private repository's CI allowance

**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-57` and the Acceptance Criteria Corrections above

**Dependencies:** None

**Notes:** BLG-OPS-245 (P1). The only P1. The repository stays public (RISK-01, decided 2026-12-29). AC 2 corrected. AC 3 re-confirmed 2026-12-29: five required checks, administrators can bypass. The owner reads the billing page. Estimate 1.5d to 1d: public repository: no paid-plan or usage-limit work.

**Staging-only ACs:** AC 2 (first scheduled run of the visibility check on `main`) is `post-merge`. Tracked by **BLG-OPS-245** (source item stays open until met). The alert itself is tested in CI

**Status at sprint open: ready**

---

#### ST-58 — Run the full backend test suite in parallel jobs, once per pull-request push

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 1.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-58`

**Dependencies:** ST-57

**Notes:** BLG-OPS-250 (P2). The owner adds the check to the required list on `main`. Keep the current check name.

**Staging-only ACs:** AC 3 (the block, once the check is required on `main`) and AC 4 (the first docs-only pull request) are `post-merge`. Tracked by **BLG-OPS-250** (source item stays open until met). AC 1 and AC 2 are runs on the branch

**Status at sprint open: ready**

---

#### ST-59 — Make the backend coverage report faster: reuse the base figure and cancel superseded runs

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-59`

**Dependencies:** ST-58

**Notes:** BLG-OPS-248 (P3).

**Staging-only ACs:** AC 1 (needs a base figure stored by a run on `main`) is `post-merge`. Tracked by **BLG-OPS-248** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-60 — Skip the Lighthouse check on pull requests that cannot change the app

**Owner:** Infrastructure & Operations Owner; Director of Quality
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-60`

**Dependencies:** None

**Notes:** BLG-OPS-249 (P3). Needs the Director of Quality’s agreement before the change.

**Staging-only ACs:** AC 1 (the skip seen on a later pull request) is `post-merge`. Tracked by **BLG-OPS-249** (source item stays open until met). The rule itself is tested in CI

**Status at sprint open: ready**

---

#### ST-61 — Make the pinned-Python requirements check block merges

**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-61`

**Dependencies:** None

**Notes:** BLG-OPS-230 (P3). The owner adds the check to the required list on `main`.

**Staging-only ACs:** AC 1 and AC 2 (once the check is required on `main`) are `post-merge`. Tracked by **BLG-OPS-230** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-62 — Unit-test the detect-code-changes action's fail-safe paths

**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-62`

**Dependencies:** None

**Notes:** BLG-QA-252 (P3).

**Staging-only ACs:** AC 2 (live push runs on `main`) is `post-merge`. Tracked by **BLG-QA-252** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-63 — Select tests that reach runtime readers of docs/ in the docs-coupled subset

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-63`

**Dependencies:** None

**Notes:** BLG-QA-253 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-64 — Make the visual-baseline workflow survive a modified tracked file and report the real cause

**Owner:** Head of Engineering; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-64`

**Dependencies:** None

**Notes:** BLG-OPS-225 (P3). Remainder: the dispatched run, two messages and the `build/404.html` decision.

**Staging-only ACs:** AC 1 (dispatched run on the EPIC branch) is live, done in-sprint; if not done it is `post-merge`. Tracked by **BLG-OPS-225** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-65 — Review the speed and value of every CI check at post-ship closure

**Owner:** Head of Specs Team
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-65`

**Dependencies:** ST-57 to ST-64 (times the finished set-up)

**Notes:** BLG-GOV-447 (P2). Edits `post_ship_closure.md`; merges before ST-103 and ST-114.

**Staging-only ACs:** AC 1 (the next release's closure record) is `post-merge`. Tracked by **BLG-GOV-447** (source item stays open until met)

**Status at sprint open: ready**

---

### EPIC-05 — Security and Operations

**Maps to:** S2-66 – S2-76
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 3.40 days
**Risk IDs:** RISK-02, RISK-06
**Execution sequence:** 3

#### ST-66 — Probe daily that production refuses a request without the access token

**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-66`

**Dependencies:** None

**Notes:** BLG-OPS-243 (P2). Calls the site and one data endpoint without a token. Log only the status code, never the body.

**Staging-only ACs:** AC 1 (the daily run) is `post-merge`. Tracked by **BLG-OPS-243** (source item stays open until met). The dry run that shows the alert is done in-sprint

**Status at sprint open: ready**

---

#### ST-67 — Scan every commit of a pull request for secrets, not only the first 30

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-67`

**Dependencies:** None

**Notes:** BLG-SEC-53 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-68 — Stop two workflows running a pull request's title as part of a command

**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-68`

**Dependencies:** None

**Notes:** BLG-SEC-54 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-69 — Correct the Alpaca key names in the rotation steps and settle the rotation interval

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-69`

**Dependencies:** None

**Notes:** BLG-SEC-55 (P2). Five instructions still use the old names today.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-70 — Serve a disallow-all robots.txt at the GitHub Pages host root

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-70`

**Dependencies:** None

**Notes:** BLG-SEC-50 (P3). `robots.txt` returned 404 on 2026-12-29. Close under AC 2: BLG-SEC-48 has shipped.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-71 — Rewrite API redirect Location headers in the access-layer Worker

**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-71`

**Dependencies:** None

**Notes:** BLG-OPS-233 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-72 — Make the dependency scan block only high and critical findings, and list the CVEs it ignores

**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-72`

**Dependencies:** ST-67 if both edit the same workflow

**Notes:** BLG-OPS-237 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-73 — Fail CI when a deploy workflow or .env file passes a third-party secret into a REACT_APP_ variable

**Owner:** Cybersecurity & Trust Lead; Director of Quality
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-73`

**Dependencies:** None

**Notes:** BLG-QA-261 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-74 — Confirm Render's log retention on the free plan

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-74`

**Dependencies:** None

**Notes:** BLG-OPS-242 (P3). The owner reads the Render dashboard.

**Staging-only ACs:** AC 1 needs the Render dashboard (owner), done in-sprint; if not done it is `post-merge`. Tracked by **BLG-OPS-242** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-75 — Delete AI output samples after 90 days in the daily clean-up

**Owner:** Infrastructure & Operations Owner; AI Compliance & Governance Officer
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-75`

**Dependencies:** None

**Notes:** BLG-OPS-247 (P3). Deadline 2027-03-24.

**Staging-only ACs:** AC 4 (live in production before 2027-03-24) is `post-merge`. Tracked by **BLG-OPS-247** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-76 — Decide which feature area signal generation belongs to in the cost report

**Owner:** FinOps & Resource Architect; Product Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-76`

**Dependencies:** None

**Notes:** BLG-OPS-229 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-06 — AI Output Correctness

**Maps to:** S2-77 – S2-82
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 4.65 days
**Risk IDs:** RISK-02, RISK-08, RISK-06
**Execution sequence:** 6

#### ST-77 — Rebuild the §13.2 trading-change check on a sentence and clause model

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-77` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-AI-43 (P3). When it ships, `groom backlog` can close BLG-AI-32, 33, 34 and 40.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-78 — Have the chat report a rule-based exit as what the rule says, not as its own advice

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-78` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-AI-46 (P3). §8.2 is quoted, not changed.

**Staging-only ACs:** AC 2 (the production answer after release) is `post-merge`. Tracked by **BLG-AI-46** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-79 — Chat: always say when a position's stop has been breached

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-79` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-78

**Notes:** BLG-AI-51 (P3). Adds the `stop_breach` note. The AI Compliance & Governance Officer confirms the wording.

**Staging-only ACs:** AC 4 (three answers after deployment) is `post-merge`. Tracked by **BLG-AI-51** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-80 — Stop the monthly summary describing a finished tax year as "to date"

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-80` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None. Cross-EPIC: ST-28 and ST-48 merge first, same service

**Notes:** BLG-AI-52 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-81 — Stop "Improve with AI" describing the planned entry as a breakout level

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-81` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-AI-53 (P3). Adds `withheld_fields`. The 10 drafts are paid model calls: ask for the go-ahead first.

**Staging-only ACs:** AC 2 (10 real drafts on staging) is `post-merge`. Tracked by **BLG-AI-53** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-82 — Give AI trade-plan generation its own §13 review and decide whether it needs an output check

**Owner:** Strategy Rules & System Intent Owner; AI Compliance & Governance Officer
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-82` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-81

**Notes:** BLG-AI-54 (P3). §13.5 row confirmed. If the review asks for a check that is more than small, file it.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-07 — Test Coverage and Quality Records

**Maps to:** S2-83 – S2-97
**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 5.55 days
**Risk IDs:** RISK-02, RISK-06
**Execution sequence:** 7

#### ST-83 — Make the remaining duplicated Playwright scenario IDs unique (SC-CSV, SC-GP, SC-LS, SC-MRU, SC-TP)

**Owner:** QA & Testing Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-83`

**Dependencies:** None

**Notes:** BLG-QA-250 (P3). 19 duplicated IDs in five families today.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-84 — Re-derive the Playwright coverage matrix spec index (55 of 159 specs missing)

**Owner:** Director of Quality; QA Lead
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-84`

**Dependencies:** ST-83

**Notes:** BLG-QA-259 (P3). 100 of 205 spec files are missing today (the title says 55 of 159).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-85 — Retarget the removed popover and border token tests to a live dialog

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-85`

**Dependencies:** None

**Notes:** BLG-QA-246 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-86 — Guard positions.portfolio_id and total_cost NOT NULL in the seed/insert invariant test

**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-86`

**Dependencies:** None

**Notes:** BLG-QA-249 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-87 — Cover UK (.L) tickers in the "Plan this" flow and settle the ticker form

**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-87`

**Dependencies:** None

**Notes:** BLG-QA-254 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-88 — Mobile coverage for the Signals card action row and the Screener action cell

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-88`

**Dependencies:** None

**Notes:** BLG-QA-255 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-89 — Fix order-dependent log capture in the sizing fail-open test

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-89`

**Dependencies:** None

**Notes:** BLG-QA-256 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-90 — Confirm on staging that US lifecycle badges and View Trail show correctly after ST-17

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-90`

**Dependencies:** None

**Notes:** BLG-QA-257 (P3).

**Staging-only ACs:** AC 1 (staging look at two US positions) is staging-only, done in-sprint; if not done it is `post-merge`. Tracked by **BLG-QA-257** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-91 — Run the Arc 2 protocol's backend write-through checks on staging once

**Owner:** QA Lead; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-91`

**Dependencies:** Cross-EPIC: ST-54 (EPIC-03) on staging

**Notes:** BLG-QA-258 (P3). M-04 was fixed at v9.17. ST-54 should clear the M-06 gap.

**Staging-only ACs:** AC 1 (M-01 to M-06 on staging) is staging-only, done in-sprint after ST-54 deploys; if not done it is `post-merge`. Tracked by **BLG-QA-258** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-92 — Test the Today list Stops moved window on weekend and mid-week clocks

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-92`

**Dependencies:** None

**Notes:** BLG-QA-263 (P3). Unit tests for `stopsMovedWindow` are now possible (BLG-QA-262 shipped).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-93 — Make SC-JNL-17 prove the red-flag debounce restarts on each keystroke

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-93`

**Dependencies:** None

**Notes:** BLG-QA-266 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-94 — Make the page colour token check read JSX class names, not single-line strings

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-94`

**Dependencies:** None. Cross-EPIC: ST-34 (EPIC-02) merges first

**Notes:** BLG-QA-267 (P3). "ST-08" in AC 2 is a v9.17 story and has merged.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-95 — Track escaped defects per release as a quality trend

**Owner:** Director of Quality
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-95`

**Dependencies:** None

**Notes:** BLG-QA-273 (P3). Backfills `velocity_metrics.md`.

**Staging-only ACs:** AC 1, second half (the next shipped release) is `post-merge`. Tracked by **BLG-QA-273** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-96 — Record whether the Performance CWV baseline includes the Strategy Benchmark section

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-96`

**Dependencies:** None

**Notes:** BLG-QA-274 (P3). "ST-08" is the v9.17 Strategy Benchmark story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-97 — Fail a QA evidence log that neither names its scenario files nor cites a full CI run

**Owner:** QA & Testing Owner; Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-97`

**Dependencies:** None

**Notes:** BLG-QA-300 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-08 — Governance Process and Record Fixes

**Maps to:** S2-98 – S2-120
**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 8.45 days
**Risk IDs:** RISK-04, RISK-06
**Execution sequence:** 8

#### ST-98 — Make the P1/P2 commit check require a written acceptance, not only the item's ID

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-98`

**Dependencies:** None

**Notes:** BLG-GOV-449 (P2). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-99 — Review sprint close reconciliation as one mechanism, and list every criterion not met as written

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-99`

**Dependencies:** None

**Notes:** BLG-GOV-450 (P2). Its new step should also cover this sprint’s own close if it ships in time. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-100 — Ask for the first-time-right line before the first code edit, not at commit

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-100`

**Dependencies:** None

**Notes:** BLG-GOV-451 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-101 — Measure per-story ceremony and reserve sprint capacity for it

**Owner:** Director of HR; FinOps & Resource Architect
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-101`

**Dependencies:** None

**Notes:** BLG-GOV-425 (P3).

**Staging-only ACs:** AC 1 (next shipped release) and AC 2 (next `sprint_capacity.md`) are `post-merge`. Tracked by **BLG-GOV-425** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-102 — Write each story's routine records in one commit

**Owner:** PMO Lead; Head of Specs Team
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-102`

**Dependencies:** ST-99, ST-101

**Notes:** BLG-GOV-426 (P3). Uses ST-101’s script for the measurement. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (first release after the change) is `post-merge`. Tracked by **BLG-GOV-426** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-103 — Apply non-urgent governance prompt patches in one batch at post-ship closure

**Owner:** Head of Specs Team
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-103`

**Dependencies:** None. Cross-EPIC: ST-65 (EPIC-04) merges first, same prompt

**Notes:** BLG-GOV-427 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (first full release after the change) is `post-merge`. Tracked by **BLG-GOV-427** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-104 — Add the §25 DoQ checks as checkbox lines in the QA evidence template

**Owner:** Head of Specs Team; Director of Quality
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-104`

**Dependencies:** None

**Notes:** BLG-GOV-418 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-105 — QA evidence template: make the row-concision part of the 30% saving enforceable

**Owner:** QA Lead
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-105` and the Acceptance Criteria Corrections above

**Dependencies:** ST-104

**Notes:** BLG-GOV-436 (P3). AC 2 corrected (see Acceptance Criteria Corrections). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (measured in the next release, as corrected) is `post-merge`. Tracked by **BLG-GOV-436** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-106 — Split-achievability case (ii): carry an open escalation onto the follow-up item before bannering the source

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-106`

**Dependencies:** None

**Notes:** BLG-GOV-417 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-107 — Sprint Execution: a fix that clears a recorded known false positive updates that record in the same commit

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-107`

**Dependencies:** None

**Notes:** BLG-GOV-423 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-108 — Align Sprint Planning's execution_state.json ownership rule with the sprint-start commit on main

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-108`

**Dependencies:** None

**Notes:** BLG-GOV-434 (P3). This backlog’s Merge Order already says the file starts on `main`. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (the next sealed `sprint_backlog.md`) is `post-merge`. Tracked by **BLG-GOV-434** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-109 — Add the Base44 prompt file field to the delegation record schema and the Base44 owner charter

**Owner:** Head of Specs Team; Base44 Frontend Prompt Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-109`

**Dependencies:** None

**Notes:** BLG-GOV-416 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-110 — Settle whether a non-blocking escalation open 72h halts under the SLA Breach Rule

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-110`

**Dependencies:** None

**Notes:** BLG-GOV-410 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-111 — Use one disposition set across the three escalation SLA checks

**Owner:** PMO Lead; Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-111`

**Dependencies:** ST-110

**Notes:** BLG-GOV-411 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-112 — Give the 10-cycle product-scope exclusions re-confirmation a trigger

**Owner:** Strategy Rules & System Intent Owner; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-112`

**Dependencies:** None

**Notes:** BLG-GOV-412 (P3). The next review is due at 101 completed cycles; 98 are complete.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-113 — Wire the spec debt aging report into Release Planning §1.1 or `groom backlog`

**Owner:** Head of Specs Team
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-113`

**Dependencies:** None

**Notes:** BLG-GOV-403 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (the next run of the chosen engine) is `post-merge`. Tracked by **BLG-GOV-403** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-114 — Make the arc velocity report an arc-close output and a Release Planning input for arc-boundary cycles

**Owner:** PMO Lead; Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-114`

**Dependencies:** None. Cross-EPIC: ST-65 (EPIC-04) merges first, same prompt

**Notes:** BLG-GOV-415 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-115 — Settle the clash between the no-IDs-in-headings rule and DEV-xxx deviation headings

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-115`

**Dependencies:** None

**Notes:** BLG-GOV-409 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-116 — Decide whether data_model.md migration headings may carry their DS-nn identifier

**Owner:** Data Model & Domain Schema Owner; Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-116`

**Dependencies:** ST-115

**Notes:** BLG-SPEC-237 (P3). 49 headings carry a DS number today (the item says 40). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-117 — Replace the SI-02 gate query in the roadmap with the corrected join

**Owner:** Product Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-117`

**Dependencies:** None

**Notes:** BLG-SPEC-251 (P2). Named-file write. Use the query in `si02_drift_score.md` §2.4.

**Staging-only ACs:** AC 2 (the next SI-02 reading) is `post-merge`. Tracked by **BLG-SPEC-251** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-118 — Re-rate the 12 gated Arc 5 items held at P1 since 2026-07-28

**Owner:** Product Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-118`

**Dependencies:** None

**Notes:** BLG-GOV-428 (P3). Record only. Grooming writes the priorities.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-119 — Review whether the 40% Skill-Silo ceiling still discriminates

**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-119`

**Dependencies:** None

**Notes:** BLG-GOV-440 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-120 — Remove the expired BLG-OPS-53 entry from the backlog gate scan's allow-list

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-120`

**Dependencies:** None

**Notes:** BLG-GOV-452 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

## Production-only ACs

Each query is shown to the user before it runs, through the read-only Supabase MCP server. No check here writes or triggers a job.

| ST | AC | Read-only check | Owner | When |
|----|----|-----------------|-------|------|
| ST-55 | AC 1 (production half): no `settings` default mismatch | `SELECT column_name, column_default FROM information_schema.columns WHERE table_name = 'settings' AND column_name IN ('min_hold_days','atr_period','atr_multiplier_initial','atr_multiplier_trailing')` | Data Model & Domain Schema Owner | After the owner runs the migration on production |
| ST-66 | AC 1: the probe runs daily | Read the latest scheduled run of the new probe workflow: it succeeded, and both calls were refused | Cybersecurity & Trust Lead | The day after merge |
| ST-75 | AC 4: live in production before 2027-03-24 | Read the latest `daily-snapshot.yml` run: its clean-up result lists `ai_output_boundary_samples`. From 2027-03-24 also `SELECT COUNT(*) FROM ai_output_boundary_samples WHERE sampled_at < NOW() - INTERVAL '90 days'`, which should be 0 | Infrastructure & Operations Owner | First daily run after deploy |
| ST-78 | AC 2: the answer to "should i exit if regime is off?" | Read the answer in the chat when the owner next asks it: it states the §8.2 rule and the flag, with no "Yes" or "you should exit" | AI Compliance & Governance Officer | After deploy |
| ST-79 | AC 4: a breached position’s answers mention the breach | Read three answers in the chat when the owner asks about a breached position: each states the breach, or the app’s note does. Staging may be used instead | AI Compliance & Governance Officer | After deploy, when a position is breached |
| ST-117 | AC 2: the next SI-02 reading uses the corrected query | `SELECT COUNT(*) FROM trade_history th JOIN trade_plans tp ON tp.position_id = th.position_id WHERE th.pnl IS NOT NULL` | Product Owner | The next SI-02 reading |

## Capacity Summary

| Metric | Value |
|--------|-------|
| Total confirmed capacity | ~48–56 working-day-equivalent units, doubled for this cycle (56.00 ceiling) |
| Total estimated effort (in-scope) | 55.90 days (120 stories, 8 EPICs), all firm |
| Utilisation | 99.8% of the ceiling, above the 95% advisory buffer floor |
| Over-allocation | No |

## Items Deferred This Sprint

| Item | EPIC | Reason |
|------|------|--------|
| — | — | None. All 120 slice items are in scope. |

## Outstanding Actions at Planning Seal

| Action | Owner | Blocker? |
|--------|-------|---------|
| Read the billing page and record the figures (ST-57) | Infrastructure & Operations Owner | No |
| Add the new checks to `main`'s required list once each has run there (ST-58, ST-61) | Infrastructure & Operations Owner | No |
| Run the `settings` migration on staging and production (ST-55) | Data Model & Domain Schema Owner | No |
| Read Render's log retention for both services (ST-74) | Infrastructure & Operations Owner | No |
| Go-ahead for the 10 paid AI drafts on staging (ST-81) and for any production data correction (ST-53) | Product Owner | No |
| Staging checks (ST-90, ST-91) | QA & Testing Owner | No |
| In-story rulings before build: ST-44, ST-53, ST-54, ST-60, ST-69, ST-76, ST-79, ST-82, ST-87, ST-110, ST-111, ST-115, ST-116, ST-118, ST-119 | Named owners | No |
| Each `post-merge` AC is checked when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the pull request opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Design-session advisory (LL-v2.2-SP-01): of the `delegated_decision` stories, only ST-79 has a design record | Head of Specs Team | No |
| For `groom backlog`: close `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101`, `BLG-FE-279`, `BLG-GOV-396`, `BLG-GOV-419` and `BLG-GOV-439` if not yet bannered (release plan) | PMO Lead | No |

---

## Product Owner Sign-Off

**Sprint goal confirmed:** Confirmed (as drafted), 2026-12-29
**Scope confirmed:** Confirmed: 120 stories across 8 EPICs in a single sprint; none deferred, none conditional, 2026-12-29
**Capacity confirmed:** Confirmed: 55.90 / 56.00 (99.8%), with 14 stories re-estimated; proceeding above the 95% buffer floor, 2026-12-29
**Deferred execution blockers accepted (if any):** N/A (none)
**Acceptance criteria corrections:** Agreed: ST-05, ST-20, ST-57 and ST-105, 2026-12-29
**Release-plan judgement calls:** Confirmed, 2026-12-29: `BLG-GOV-452` filed as P3 (XS, Head of Specs Team, v9.22); `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101` and `BLG-FE-279` left out as already met; `BLG-TECH-21` stays deferred
**RISK-01 pre-sprint decision:** Decided, 2026-12-29 (Product Owner): the repository stays public, with no paid plan or spending (`decisions--2026-12-29__release-v9.22.md`)

### Named-file writes

- `strategy_rules.md` §8.3: replace "Available at any time." with "Available at any time, except while a detected stock split is unconfirmed (§9.1): confirm the split first." (ST-56 AC 1). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-29
- `strategy_rules.md` Change Log, Date cells of rows 1.17 and 1.20: 17 October 2026 and 30 October 2026 (ST-50 AC 1). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-29
- `strategy_rules.md` §4.1.4: add "`FxRate <= 0`, when the user supplies the rate for a US position" to the invalid list (ST-46 Scope). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-29
- `strategy_rules.md` §13.5, generate-plan roster row: cite the new review record (ST-82 AC 2). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-29
- `claude/roadmap/current_roadmap.md` §5, Arc 5, SI-02 gate text only (the table row and the readings block beneath it): corrected query, and old readings marked as wrong-join readings (ST-117 AC 1). For information.

For information, outside the named-file rule: ST-65 and EPIC-08 edit engine prompts, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist. No story writes an existing `backlog.md` item; ST-118 records its decision for grooming to apply.

**Signed off by:** Product Owner
**Date:** 2026-12-29
