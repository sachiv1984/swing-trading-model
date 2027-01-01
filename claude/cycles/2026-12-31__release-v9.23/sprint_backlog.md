**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Sealed
**Last Updated:** 2027-01-01
**Cycle:** 2026-12-31__release-v9.23
**Release:** v9.23
**Sprint Goal:** Ship the nine P2 stories, make screens show correct figures and stay usable when something fails, and clear the rest of the 108-story slice, including the AI output reviews, the Alpaca key rotation and the quarterly test re-run that are due.
**Backlog Slice Source:** Original: `claude/cycles/2026-12-31__release-v9.23/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (design-gate corrections) and the Acceptance Criteria Corrections below

# Sprint Backlog — 2026-12-31__release-v9.23

## Merge Order

**EPIC merge sequence:** EPIC-05 → EPIC-04 → EPIC-01 → EPIC-02 → EPIC-03 → EPIC-07 → EPIC-06.
- **EPIC-05** first: the AI output reviews are due from 2027-01-05, and the shorter failing runs help every later pull request.
- **EPIC-04** second: ST-61 must precede ST-32, and ST-64 must precede ST-06.
- **EPIC-01, EPIC-02, EPIC-03** next: the screen work. ST-48 (EPIC-03) uses the page name ST-31 (EPIC-02) sets.
- **EPIC-07** sixth: ST-105 corrects `openapi.yaml` before ST-95 corrects the mocks.
- **EPIC-06** last: mocks, scans and the suite review run over every other EPIC's tests.

**ST-13 exception:** its migration file merges ahead of EPIC-01, on its own pull request, so the columns exist in production before the code that uses them.

**ST-04 and ST-80:** after EPIC-01 merges, staging Settings refuses to save until both stored rates are corrected. Do that in one save through the Settings page; ST-80 then fixes the seed files, in the same release.

**If the sprint must stop early,** the P3 stories of EPIC-06 leave first, through the amendment cycle or carry-over.

**`execution_state.json`:** Sprint Execution STEP 0 creates the file on `main`. Every EPIC branch starts from main's copy and updates its own section; no branch creates or overwrites it. Designated owner: EPIC-05, first in execution order.

**Shared files across EPICs:** later EPICs merge `main` into their branch after an earlier one lands, before they finish the file.

| Shared file | EPICs / stories | Owner EPIC | Rule |
|---|---|---|---|
| `execution_state.json` | all | EPIC-05 | Starts on `main`; update own section only |
| `openapi.yaml`, contracts, `api_changelog.md` | EPIC-01 to EPIC-05, EPIC-07 | First to merge | Union of paths, highest version (CLAUDE.md §8 step 3) |
| `earnings_endpoints.md` | EPIC-04 ST-63, ST-64; EPIC-01 ST-06 | EPIC-04 | ST-06 follows |
| `position_endpoints.md` | EPIC-01 ST-12, ST-13; EPIC-07 ST-107 | EPIC-01 | ST-107 follows |
| `analytics_service.py`, `routers/analytics.py`, `database.py` | EPIC-04 ST-60, ST-61, ST-66; EPIC-02 ST-17, ST-32 | EPIC-04 | ST-32 after ST-61 |
| `data_model.md`, `backend/migrations/` | EPIC-01 ST-13; EPIC-04 ST-65, ST-66; EPIC-07 ST-106 | EPIC-01 | Take the next free DS number at build time |
| `metrics_definitions.md` | EPIC-02 ST-17, ST-30, ST-32; EPIC-04 ST-55, ST-61 | EPIC-04 | Rebase |
| `Performance.js`, `SectionIndex` | EPIC-02 ST-18 to ST-22, ST-32 | EPIC-02 | One EPIC; ST-19 before ST-20 |
| `Positions.js`, `positions.md`, `dashboard.md` | EPIC-05 ST-74; EPIC-01; EPIC-03 ST-34, ST-38 | EPIC-01 | Rebase |
| `.github/workflows/*` | EPIC-05 ST-76 to ST-78; EPIC-07 ST-102, ST-104; EPIC-06 ST-84, ST-85, ST-91, ST-96 | EPIC-05 | Keep required check names |
| `backend/routers/test.py`, `SystemStatus.js`, `SC-SS-01b` | EPIC-01 ST-06; EPIC-02 ST-33 | EPIC-01 | Each adds one endpoint; recount on rebase |
| `mock-schema-known-mismatches.json` | EPIC-07 ST-105; EPIC-06 ST-95 | EPIC-07 | ST-95 follows |
| `accessibility-axe-scan.spec.js`, `tests/e2e/*` | EPIC-01 to EPIC-03; EPIC-06 | EPIC-06 | ST-97 last |
| `release_planning_prompt.md`, `roadmap_prompt.md`, `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` | EPIC-07 | EPIC-07 | One bump per file where stories share it; re-read the top row first |
| `backlog.md` | ST-53, ST-56 (Notes); new follow-up items | — | Run `check_backlog_item_integrity.py` after each merge |

## Acceptance Criteria Corrections

The sealed slice is not edited. The Product Owner agreed this on 2027-01-01 (`sprint_planning_prompt.md` §4.3). It takes precedence over the slice.

| Story | Criterion as written | Read it as | Why |
|-------|----------------------|------------|-----|
| ST-90 AC 3 | `grep -rn "claude/cycles" tests/` shows no test reading a file under `claude/cycles/` as a fixture | No sample file made for a test is kept under `claude/cycles/`. Tests that read real cycle records may stay | At least four other test files read real records from closed cycles on purpose, and the slice does not ask to change them |

## Sprint Scope

### EPIC-01 — Dashboard, Positions and Trade Entry (build-and-ship)

**Maps to:** S2-01 – S2-16
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 8.35 days
**Risk IDs:** RISK-03, RISK-06, RISK-08
**Execution sequence:** 3

#### ST-01 — Open Positions on the decision-first table and remember the chosen view

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-01` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-385 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-02 — Make the Dashboard Screener Hits card count only today's new signals

**Owner:** Head of Engineering
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-02` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-386 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-03 — Give Trade Entry's two "Fill Price" fields different names

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-03`

**Dependencies:** None

**Notes:** BLG-FE-387 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-04 — Show the real fee rate in cost breakdowns and limit fee rates in Settings

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-04` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-388 (P2). On staging, Settings cannot be saved until both stored rates are valid: correct both in one save (ST-80).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-05 — Show portfolio value, today's change and cash in one line on the Dashboard

**Owner:** Product Owner; Head of UX & Design
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-05` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-380 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-06 — Add a batch earnings lookup so the Dashboard makes one earnings request

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-06` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-64 (EPIC-04) (must complete first)

**Notes:** BLG-BE-241 (P3). After ST-64 (EPIC-04) merges: same contract file.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-07 — Show failed earnings lookups on the Dashboard Earnings card

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-07`

**Dependencies:** ST-06 (must complete first)

**Notes:** BLG-FE-333 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-08 — Name the month of the signals shown, and warn when they are old

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-08` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-389 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-09 — Tidy three small inconsistencies in the Positions decision-first table

**Owner:** Head of Engineering
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-09` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-01 (must complete first)

**Notes:** BLG-FE-290 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-10 — Fix four small gaps in the Positions decision-first code

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-10`

**Dependencies:** ST-01 (must complete first)

**Notes:** BLG-FE-292 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-11 — Stop the Strategy Compliance panel clipping its table on narrow screens

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-11` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-293 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-12 — Use stop_last_moved_date for the Strategy Compliance panel's Stop Age

**Owner:** Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-12` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-216 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-13 — Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer

**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-13` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-240 (P3). **Two pull requests.** The migration file merges first and runs on staging, then production (the user approves that run); the code that needs the columns merges after. Next free DS number today: DS-53.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-14 — Show a confirmed stock split on Positions, Trade History and the tax-year report

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-14` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-329 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-15 — Split dialog: word a cost increase correctly when the entered share count is above the exact result

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-15`

**Dependencies:** ST-14 (must complete first)

**Notes:** BLG-FE-330 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-16 — Make UK earnings behave the same on the Screener, Watchlist and Positions

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-16` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-334 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-02 — Performance, Trade Plan and Records (build-and-ship)

**Maps to:** S2-17 – S2-33
**Owner:** Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner; Head of Engineering
**Estimated effort:** 8.00 days
**Risk IDs:** RISK-03, RISK-08
**Execution sequence:** 4

#### ST-17 — Say "not enough history" instead of "At Peak" or a 0% drawdown

**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-17` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-390 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-18 — Add a portfolio value chart to Performance

**Owner:** Product Owner; Head of UX & Design
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-18` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-381 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-19 — Harden the section index and Performance deep links

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-19` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-302 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-20 — Keep the page's params and jump again when the palette opens a Performance section

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-20` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-19 (must complete first)

**Notes:** BLG-FE-336 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-21 — Show the Discipline & Compliance window, or pass the page period to its endpoint

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-21`

**Dependencies:** None

**Notes:** BLG-FE-299 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-22 — Tidy the Performance Summary card order and the "Not enough trades" call to action

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-22`

**Dependencies:** None

**Notes:** BLG-FE-301 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-23 — Make the dark-theme Monthly heatmap tiles stand out and show magnitude

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-23` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-307 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-24 — Give the calendar's outside-month days a dark-theme colour

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-24`

**Dependencies:** None

**Notes:** BLG-FE-305 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-25 — Trade History calendar: show the stale-price caveat with the live unrealised figure

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-25`

**Dependencies:** None

**Notes:** BLG-FE-331 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-26 — Word "Not known" on Trade History by its reason

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-26` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-338 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-27 — Add the price and currency effect columns to the trade CSV exports

**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-27` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-340 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-28 — Word the Trade Plan stored-stop line for an untouched pre-filled stop, without "§5"

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-28` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-297 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-29 — Decide whether editing a trade plan may fill an empty "Regime at Entry" with today's regime

**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-29` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-343 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-30 — Record or block checklist edits on a plan linked to a position

**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-30` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-237 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-31 — Decide and ship the "Weekly review" rename of the Weekly Digest

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-31` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-UX-22 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-32 — Make the Weekly Digest's realised P&L window 7 dates, or name it

**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-32` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-61 (EPIC-04) (must complete first)

**Notes:** BLG-BE-238 (P3). After ST-61 (EPIC-04), which changes the same functions.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-33 — Let the owner download all their records in one file

**Owner:** Financial Reporting & Records Owner; Head of Engineering
**Estimated effort:** 2.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-33` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FEAT-104 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-03 — App Resilience, Accessibility and Notifications (build-and-ship)

**Maps to:** S2-34 – S2-48
**Owner:** Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 5.90 days
**Risk IDs:** RISK-03, RISK-08
**Execution sequence:** 5

#### ST-34 — Add page-level error boundaries so one failing component does not blank the whole app

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-34` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-324 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-35 — Give the app shell's gradient and overlapped text a contrast axe can decide

**Owner:** Head of UX & Design; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-35`

**Dependencies:** None

**Notes:** BLG-FE-332 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-36 — Raise the shared UI primitives' focus ring to the design system's focus appearance

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-36`

**Dependencies:** None

**Notes:** BLG-FE-341 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-37 — Stop the components/ui enter and exit animations under reduced motion

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-37`

**Dependencies:** None

**Notes:** BLG-FE-344 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-38 — Return focus to the opener when the journeys' dialogs, panels and command palette close

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-38` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-346 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-39 — Keep the Signals market filter label readable with WCAG text spacing

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-39`

**Dependencies:** None

**Notes:** BLG-FE-348 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-40 — Give resolved Signal cards an AA-safe de-emphasis

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-40`

**Dependencies:** None

**Notes:** BLG-FE-306 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-41 — Decide how Settings handles unsaved edits when the user follows a link

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-41` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-337 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-42 — Remove the one-time legacy localStorage clean-up

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-42`

**Dependencies:** None

**Notes:** BLG-FE-354 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-43 — Check that notification re-delivery never sends rows created while a preference was off

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-43` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-224 (P3). If the reason needs a new column: same two-step order as ST-13.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-44 — Stop re-delivery from sending a backlog of alerts once Telegram is configured

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-44` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-43 (must complete first)

**Notes:** BLG-BE-225 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-45 — Make Telegram the canonical alert channel and resolve DEV-ST04-01

**Owner:** API Contracts & Documentation Owner; Head of Engineering; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-45`

**Dependencies:** ST-44 (must complete first)

**Notes:** BLG-SPEC-253 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-46 — Show on Notification Preferences when Telegram is not configured

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-46`

**Dependencies:** None

**Notes:** BLG-FE-326 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-47 — Make the Notification History "Notified" column match actual delivery

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-47` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-44 (must complete first)

**Notes:** BLG-FE-327 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-48 — Rename the SI-05 digest links to the current page names

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-48` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-31 (EPIC-02) (must complete first)

**Notes:** BLG-BE-222 (P3). After ST-31 (EPIC-02), which renames the page.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-04 — Backend Data Correctness

**Maps to:** S2-49 – S2-70
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Estimated effort:** 10.40 days
**Risk IDs:** RISK-01, RISK-06, RISK-08
**Execution sequence:** 2

#### ST-49 — Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-49`

**Dependencies:** None

**Notes:** BLG-BE-217 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-50 — Convert screener and ATR prices for UK listings from the quote currency, not always by 100

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-50`

**Dependencies:** ST-49 (must complete first)

**Notes:** BLG-BE-218 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-51 — Stop the Research View and the AI thesis reading a US signal's GBP ATR as dollars

**Owner:** Head of Engineering; AI Compliance & Governance Officer
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-51` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-220 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-52 — Stop P&L reconciliation flagging partial exits and closed trades from before the position link was stored

**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-52`

**Dependencies:** None

**Notes:** BLG-BE-219 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-53 — Debrief summary shows stops that do not fit the exit

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-53`

**Dependencies:** None

**Notes:** BLG-BE-227 (P3). AC 2 writes the causes to `BLG-BE-227` **Notes** (named-file write). Production reads: each query shown to the user first.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-54 — Test the post-trade debrief against recorded real trades and model sentences

**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-54`

**Dependencies:** ST-53 (must complete first)

**Notes:** BLG-QA-275 (P3). The fixture set comes from read-only production queries, each shown to the user first. The repository is public: the user agrees what the recorded trades may show before they are committed.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-55 — Put a plan's prices in post-split units when a closed trade had a stock split

**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-55`

**Dependencies:** ST-53 (must complete first)

**Notes:** BLG-BE-262 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-56 — Find why two stop exits recorded a stop the trade never traded at

**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-56`

**Dependencies:** None

**Notes:** BLG-BE-248 (P3). AC 1 writes the causes to `BLG-BE-248` **Notes** (named-file write). Correcting a record needs the user's go-ahead and goes through the Database Migration workflow.

**Staging-only ACs:** AC 1 and AC 2 (read-only production queries, in-sprint; each shown to the user first)

**Status at sprint open: ready**

---

#### ST-57 — Split-adjust the trade plan stop in the grace-period alert read

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-57`

**Dependencies:** None

**Notes:** BLG-BE-230 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-58 — Tidy the split read path: internal keys in tag search, and the lifecycle reason while pending

**Owner:** Head of Engineering; API Contracts & Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-58`

**Dependencies:** None

**Notes:** BLG-BE-232 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-59 — Keep closed and abandoned trade plans terminal

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-59`

**Dependencies:** None

**Notes:** BLG-BE-214 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-60 — Scope the analytics trade read to the portfolio and stop a null P&L breaking Trade History

**Owner:** Head of Engineering
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-60`

**Dependencies:** None

**Notes:** BLG-BE-242 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-61 — Use the UTC date for the analytics period cutoffs

**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-61` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-239 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-62 — Make the generic idempotency-key pattern stop overlapping requests

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-62`

**Dependencies:** None

**Notes:** BLG-BE-244 (P3). Needs a migration if the key claim needs a new constraint: same two-step order as ST-13.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-63 — Tell a failed earnings lookup apart in the pre-entry check and Research

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-63` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-233 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-64 — Name the provider in the earnings and sector responses

**Owner:** API Contracts & Documentation Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-64`

**Dependencies:** ST-63 (must complete first)

**Notes:** BLG-SPEC-250 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-65 — Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it

**Owner:** Head of Engineering
**Estimated effort:** 1.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-65` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-BE-259 (P3). Correcting stored sector names is a data change: a migration file, staging, then production with the user's approval. Show the rows first.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-66 — Stop two outdated signals status ensure-functions logging false errors at every production startup

**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-66`

**Dependencies:** None

**Notes:** BLG-BE-221 (P3).

**Staging-only ACs:** AC 2 (production start-up log): `post-merge`, tracked by BLG-BE-221

**Status at sprint open: ready**

---

#### ST-67 — Surface a failed startup schema-ensure step on GET /health

**Owner:** Infrastructure & Operations Owner; Data Model & Domain Schema Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-67`

**Dependencies:** None

**Notes:** BLG-BE-249 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-68 — GET /health always reports the AI journal as unavailable

**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-68`

**Dependencies:** None

**Notes:** BLG-BE-253 (P3). Mostly met: v9.22 reads the columns by name and tests dictionary rows. Left: log the exception behind "unavailable", with a test, and the production check.

**Staging-only ACs:** AC 3 (production `GET /health`): `post-merge`, tracked by BLG-BE-253

**Status at sprint open: ready**

---

#### ST-69 — Wrap long tags in the tax-year PDF

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-69`

**Dependencies:** None

**Notes:** BLG-BE-254 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-70 — Send the monthly P&L summary through the fail-safe sampling wrapper

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-70`

**Dependencies:** None

**Notes:** BLG-BE-260 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-05 — AI Output, Security and Operations

**Maps to:** S2-71 – S2-78
**Owner:** AI Compliance & Governance Officer; Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 4.55 days
**Risk IDs:** RISK-01, RISK-02, RISK-08
**Execution sequence:** 1

#### ST-71 — Review real production outputs of the AI features changed in v9.20 to v9.22

**Owner:** AI Compliance & Governance Officer
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-71`

**Dependencies:** None

**Notes:** BLG-AI-57 (P3). Start at once: first rows due 2027-01-05, then 01-12 and 01-14. The Register is in `docs/governance/ai_output_review.md`.

**Staging-only ACs:** AC 1 and AC 2 (real production outputs, in-sprint)

**Status at sprint open: ready**

---

#### ST-72 — Trading-change check: catch plain advice that still passes

**Owner:** AI Compliance & Governance Officer
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-72`

**Dependencies:** None

**Notes:** BLG-AI-55 (P3). Ruling recorded before the code change.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-73 — Stop "Improve with AI" describing the planned entry as a breakout level

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-73`

**Dependencies:** ST-72 (must complete first)

**Notes:** BLG-AI-53 (P3). The 10 staging drafts are paid calls: go-ahead first.

**Staging-only ACs:** AC 3 (10 real drafts on staging): `post-merge`, tracked by BLG-AI-53

**Status at sprint open: ready**

---

#### ST-74 — Say an in-grace stop is held by rule, not "not recalculated since entry"

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-74` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-AI-56 (P3). Ruling recorded before the code change.

**Staging-only ACs:** AC 4 (staging briefing): `post-merge`, tracked by BLG-AI-56

**Status at sprint open: ready**

---

#### ST-75 — Rotate the Alpaca key and bring the paper trading key into the key documents

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-75`

**Dependencies:** None

**Notes:** BLG-SEC-56 (P2). The owner creates the new key; prices are seen to load; only then is the old key revoked (RISK-02).

**Staging-only ACs:** AC 1 (prices load in production on the new key, after the old one is revoked) and AC 2 (owner states whether the paper key is set): `post-merge`, tracked by BLG-SEC-56

**Status at sprint open: ready**

---

#### ST-76 — Stop a Playwright shard after 10 failures

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-76`

**Dependencies:** None

**Notes:** BLG-OPS-251 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-77 — Bring pull-request runs of the backend tests back under 5 minutes

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-77`

**Dependencies:** None

**Notes:** BLG-OPS-255 (P3).

**Staging-only ACs:** AC 1 (10 consecutive pull-request runs): `post-merge`, tracked by BLG-OPS-255

**Status at sprint open: ready**

---

#### ST-78 — Run the stop health check after each deploy again

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-78`

**Dependencies:** None

**Notes:** BLG-OPS-254 (P3). The trigger was corrected on 2027-01-01 (`f86caeed3`). AC 1 is met by `tests/test_workforce_checks.py`. Left: the 429 retry and the run on `main`.

**Staging-only ACs:** AC 3 (a run started by a deploy): `post-merge`, tracked by BLG-OPS-254

**Status at sprint open: ready**

---

### EPIC-06 — Test Coverage and Reliability

**Maps to:** S2-79 – S2-97
**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 10.45 days
**Risk IDs:** RISK-01, RISK-05, RISK-07, RISK-08
**Execution sequence:** 7

#### ST-79 — Give the chart test-data seeds UK prices in pounds

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-79`

**Dependencies:** None

**Notes:** BLG-QA-283 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-80 — Seed staging with fee rates as fractions, not percentages

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-80` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-QA-303 (P3).

**Staging-only ACs:** AC 2 (test buy on staging): `post-merge`, tracked by BLG-QA-303

**Status at sprint open: ready**

---

#### ST-81 — Run the overdue quarterly Playwright and staging re-run

**Owner:** Director of Quality
**Estimated effort:** 1.00
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-81`

**Dependencies:** ST-79; ST-80 (must complete first)

**Notes:** BLG-QA-302 (P2). The user approves the staging reset at the time, before it runs.

**Staging-only ACs:** AC 1, AC 2 and AC 3 (suite run on `main`, staging reset): `post-merge`, tracked by BLG-QA-302

**Status at sprint open: ready**

---

#### ST-82 — Make Phase B tests refuse a database that is not the CI or a local throwaway one

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-82`

**Dependencies:** None

**Notes:** BLG-QA-284 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-83 — Stop `test_replay_router.py` breaking later tests when it imports the app first

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-83`

**Dependencies:** None

**Notes:** BLG-QA-304 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-84 — Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly

**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-84`

**Dependencies:** None

**Notes:** BLG-QA-298 (P3). Ruling needed: whether the v9.0 parity tests stay.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-85 — Make a failing Jest check block a merge

**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-85`

**Dependencies:** None

**Notes:** BLG-QA-305 (P3). The owner adds the required check in GitHub settings.

**Staging-only ACs:** AC 1 and AC 2 (required check on `main`): `post-merge`, tracked by BLG-QA-305

**Status at sprint open: ready**

---

#### ST-86 — Give src unit tests a Jest override in eslint.config.mjs

**Owner:** QA & Testing Owner; Product Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-86`

**Dependencies:** None

**Notes:** BLG-QA-280 (P3). Protected file: Product Owner sign-off before the edit.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-87 — Make the ESLint feedback hook's findings reach the agent

**Owner:** Head of Specs Team; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-87`

**Dependencies:** None

**Notes:** BLG-QA-278 (P3). Product Owner decides the `no-comments` question.

**Staging-only ACs:** AC 1 and AC 2 (hand-run writes in a session; not reproducible in CI)

**Status at sprint open: ready**

---

#### ST-88 — Fix the stale mutmut pilot sizing test so the pilot can run

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-88`

**Dependencies:** None

**Notes:** BLG-QA-282 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-89 — Replace the source-text checks for split suppression with behavioural tests

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-89`

**Dependencies:** None

**Notes:** BLG-QA-277 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-90 — Move the ST-35 QA evidence sample fixture out of the cycle folder

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-90`

**Dependencies:** None

**Notes:** BLG-QA-292 (P3). AC 3 is corrected: see Acceptance Criteria Corrections.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-91 — Turn on the JavaScript bundle budget check now that the route split has landed

**Owner:** Director of Quality; Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-91`

**Dependencies:** None

**Notes:** BLG-QA-286 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-92 — Stop the dark Positions table accessibility test failing on its first try

**Owner:** QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-92`

**Dependencies:** None

**Notes:** BLG-QA-299 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-93 — Add dark-theme axe scans of the populated Positions card and table views

**Owner:** QA & Testing Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-93`

**Dependencies:** None

**Notes:** BLG-QA-288 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-94 — Share one set of position-state fixtures across the Positions and Dashboard tests

**Owner:** QA & Testing Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-94`

**Dependencies:** None

**Notes:** BLG-QA-295 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-95 — Correct the Playwright mocks that do not match the API

**Owner:** QA & Testing Owner
**Estimated effort:** 2.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-95`

**Dependencies:** ST-94; ST-105 (EPIC-07) (must complete first)

**Notes:** BLG-QA-297 (P3). After ST-94, and after EPIC-07 (ST-105) merges.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-96 — Regenerate the out-of-date visual baselines and decide whether they block a merge

**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 0.25
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-96`

**Dependencies:** None

**Notes:** BLG-QA-296 (P3). Two rulings: blocking or advisory, and the tolerance.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-97 — Review the Playwright suite and merge the overlapping scans

**Owner:** QA & Testing Owner
**Estimated effort:** 1.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-97`

**Dependencies:** ST-93; ST-94; ST-95 (must complete first)

**Notes:** BLG-QA-301 (P3). The Product Owner approves the verdict list before any test is removed.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-07 — Governance Process and Specifications

**Maps to:** S2-98 – S2-108
**Owner:** Head of Specs Team; PMO Lead; API Contracts & Documentation Owner
**Estimated effort:** 7.70 days
**Risk IDs:** RISK-04, RISK-08
**Execution sequence:** 6

#### ST-98 — Review the release seating method (Release Planning §1.4c) as one rule

**Owner:** Head of Specs Team; PMO Lead; Product Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-98`

**Dependencies:** None

**Notes:** BLG-GOV-454 (P2). The Product Owner decides the build-share floor.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-99 — Make Release Planning check how long ago the last scheduled rebalance ran

**Owner:** PMO Lead
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-99`

**Dependencies:** ST-98 (must complete first)

**Notes:** BLG-GOV-443 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-100 — Say whether one U-item counts toward both mandatory pull-forwards

**Owner:** Head of Specs Team
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-100`

**Dependencies:** ST-98 (must complete first)

**Notes:** BLG-GOV-442 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-101 — Read §7.2's role-share ceiling from the split-credit tally

**Owner:** Director of HR; PMO Lead
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-101`

**Dependencies:** ST-100 (must complete first)

**Notes:** BLG-GOV-441 (P3).

**Staging-only ACs:** AC 1, second half (the next rebalance records it): `post-merge`, tracked by BLG-GOV-441

**Status at sprint open: ready**

---

#### ST-102 — Open an issue for every recurring duty when it falls due

**Owner:** Infrastructure & Operations Owner; Head of Specs Team
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-102`

**Dependencies:** ST-99 (must complete first)

**Notes:** BLG-OPS-252 (P2). `scripts/reconcile_issue.py` and the daily `workforce-watch.yml` (both new since the plan) already open and close issues: reuse them.

**Staging-only ACs:** AC 2, live half (one Telegram test run from `main`): `post-merge`, tracked by BLG-OPS-252

**Status at sprint open: ready**

---

#### ST-103 — Name the defect table and the evidence-log check in the governance prompts

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-103`

**Dependencies:** None

**Notes:** BLG-GOV-453 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-104 — Settle leftover GitHub issues at release close, and report a failed issue close

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-104`

**Dependencies:** None

**Notes:** BLG-GOV-448 (P3).

**Staging-only ACs:** AC 2 (the next closure record): `post-merge`, tracked by BLG-GOV-448

**Status at sprint open: ready**

---

#### ST-105 — Bring openapi.yaml response schemas up to what the API returns

**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-105`

**Dependencies:** None

**Notes:** BLG-SPEC-252 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-106 — Extend check_data_model_drift.py's column checks beyond the five "Table" sections

**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Estimated effort:** 2.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-106`

**Dependencies:** None

**Notes:** BLG-SPEC-248 (P3).

**Staging-only ACs:** AC 2 (staging run, read-only, in-sprint, with the user's go-ahead)

**Status at sprint open: ready**

---

#### ST-107 — Correct the currency of `initial_stop` in the positions contract

**Owner:** API Contracts & Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-107`

**Dependencies:** None

**Notes:** BLG-SPEC-254 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-108 — Close the out-of-date DEV-01 news panel record in `screener_results.md`

**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-108`

**Dependencies:** None

**Notes:** BLG-SPEC-255 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

## Production-only ACs

Each query is shown to the user before it runs, through the read-only Supabase MCP server. No check here writes or triggers a job.

| ST | AC | Read-only check | Owner | When |
|----|----|-----------------|-------|------|
| ST-66 | AC 2: no `signals_status_check` error at start-up | Read the production service's latest start-up log in the Render dashboard | Infrastructure & Operations Owner | First production start after EPIC-04 deploys |
| ST-68 | AC 3: the AI journal metrics show | Read production `GET /health`: `ai_journal` has `usage_rate`, `error_rate` and `p95_latency_ms` | Infrastructure & Operations Owner | After EPIC-04 deploys, in a week with AI activity |
| ST-75 | AC 1: prices load after the old key is revoked | Open Positions in production: US prices load and are current | Cybersecurity & Trust Lead | Straight after the old key is revoked |
| ST-78 | AC 3: a run started by a deploy finishes | Read the latest `post-deploy-stop-health.yml` run with event `workflow_run` on `main` | Infrastructure & Operations Owner | First deploy after EPIC-05 merges |

## Capacity Summary

| Metric | Value |
|--------|-------|
| Total confirmed capacity | 56.00 (doubled band, this cycle only): 0.84 ceremony reserve, 55.16 for stories |
| Total estimated effort (in-scope) | 55.35 days (108 stories, 7 EPICs) |
| Utilisation | 100.3% of the ceiling, reserve included |
| Over-allocation | Yes, 0.19d (accepted by PO) |

## Items Deferred This Sprint

| Item | EPIC | Reason |
|------|------|--------|
| — | — | None. All 108 slice items are in scope. |

## Outstanding Actions at Planning Seal

| Action | Owner | Blocker? |
|--------|-------|---------|
| Create the new Alpaca key, revoke the old one once prices load, and say whether the paper key is set (ST-75) | Cybersecurity & Trust Lead | No |
| Approve the production runs of the database migrations (ST-13, ST-65, and ST-43 or ST-62 if they need one) | Product Owner | No |
| Approve the staging reset at the time (ST-81) | Product Owner | No |
| Add the Jest check to `main`'s required list (ST-85) | Infrastructure & Operations Owner | No |
| Go-ahead for the paid AI outputs: production samples (ST-71) and 10 staging drafts (ST-73) | Product Owner | No |
| Rulings before build: ST-56 (any record correction), ST-71, ST-72, ST-74, ST-84, ST-86, ST-87, ST-96, ST-97, ST-98 | Named owners | No |
| Agree what the recorded real trades may show in a public repository (ST-54) | Product Owner | No |
| Check each `post-merge` AC when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the pull request opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Outside this sprint: the AI feature usage review falls due 2027-01-03 (`BLG-GOV-382`) | Product Owner | No |

---

## Product Owner Sign-Off

**Sprint goal confirmed:** Confirmed (as drafted), 2027-01-01
**Scope confirmed:** Confirmed: 108 stories across 7 EPICs in a single sprint; none deferred, none conditional, 2027-01-01
**Capacity confirmed:** Confirmed: 55.35d against 55.16d for stories; the 0.19d over-allocation is accepted, 2027-01-01
**Deferred execution blockers accepted (if any):** N/A (none)
**Acceptance criteria corrections:** Agreed: ST-90 AC 3, 2027-01-01
**Release-plan judgement calls:** Confirmed, 2027-01-01: `BLG-SPEC-255` filed as P3 (XS, v9.23); `BLG-FE-304` left out as already met; seven items counted at their remainder and six estimates raised; `BLG-TECH-21` stays deferred; `BLG-FE-382`, `BLG-FE-391` and `BLG-FE-392` did not fit

### Named-file writes

- `claude/backlog/backlog.md` `BLG-BE-227`, **Notes**: the cause of each of the three debrief stop cases (ST-53 AC 2). For information.
- `claude/backlog/backlog.md` `BLG-BE-248`, **Notes**: the cause for each of the two trades (ST-56 AC 1). For information.

For information, outside the named-file rule: EPIC-07 edits engine prompts, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist.

**Signed off by:** Product Owner
**Date:** 2027-01-01
