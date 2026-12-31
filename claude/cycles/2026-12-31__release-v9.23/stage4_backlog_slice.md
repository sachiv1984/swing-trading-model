Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-31
Cycle: 2026-12-31__release-v9.23
Release: v9.23

# Backlog Slice — v9.23

<!-- release-plan-marker: RP:v9.23:2026-12-31__release-v9.23 -->

108 stories across 7 EPICs, 55.10 estimated days, from 108 backlog items (one story each). The acceptance criteria below are the source of truth for Sprint Planning and Execution. Scope is sized to the **same doubled capacity band as v9.21 and v9.22, ~48–56 days**, on the user's instruction "use double capacity like the previous two releases" (2026-12-31). A ceremony reserve of 0.84 days comes out of that band first. The usual band is ~24–28 days (`workforce_capacity.md`). The doubling applies to this cycle only.

**Ready pool:** 111 items, 59.60 days, after calibration. It counts ready P2 and P3-next items, plus the two items seated by step 1d. P3-parked and P4 items (38 items, 15.70 days) are reported separately (`release_planning_prompt.md` v2.83 §1.4c).

**Selection method** (§1.4c):
0. **Programme-phase hold:** none. The roadmap has no open programme plan.
1. **P1, then P2 (9 items, 4.95d):** no P1 is ready. P2: ST-01 (`BLG-FE-385`), ST-02 (`BLG-FE-386`), ST-03 (`BLG-FE-387`), ST-04 (`BLG-FE-388`), ST-98 (`BLG-GOV-454`), ST-76 (`BLG-OPS-251`), ST-102 (`BLG-OPS-252`), ST-81 (`BLG-QA-302`), ST-75 (`BLG-SEC-56`).
2. **Steps 1a, 1b and 1c:** nothing more to seat.
3. **Step 1d (1.15d):** ST-71 (`BLG-AI-57`) and ST-108 (`BLG-SPEC-255`), from v9.22 closure §6 rows 6 and 8.
4. **Round-robin (97 items, 49.00d):** category-balanced and oldest first over P3-next. It ran 35 passes. The passes are listed in `run_manifest.md`.

**Restated ACs.** Scope and ACs are copied from the source item, which stays authoritative for Problem text. Changes are marked *(restated)*, *(met)*, *(done)* or *(remainder)* in: ST-10 (`BLG-FE-292`), ST-22 (`BLG-FE-301`), ST-51 (`BLG-BE-220`), ST-53 (`BLG-BE-227`), ST-60 (`BLG-BE-242`), ST-64 (`BLG-SPEC-250`), ST-73 (`BLG-AI-53`), ST-96 (`BLG-QA-296`), ST-98 (`BLG-GOV-454`).

**Planning estimate** is the figure used for capacity. **Effort** is the source item's own field, unchanged.

**`strategy_rules.md` writes:** no story names one. If a ruling turns out to need one, Sprint Planning must name the section and record the Strategy Rules & System Intent Owner's dated confirmation (named-file rule, case (c)).

**§13 clause-citation rule:** ST-72 (`BLG-AI-55`), ST-73 (`BLG-AI-53`), ST-74 (`BLG-AI-56`) answer §13.2's AI-text sentence and the §13.5 roster row for their feature. ST-71 (`BLG-AI-57`) reads outputs against each feature's own §13 review. ST-05 (`BLG-FE-380`) shows no allocation figure and no advice wording.

**Staging, production, owner and repeated-run ACs (Sprint Planning STEP 6.2 marks each one `post-merge` or files a tracking item).** Production reads go through the read-only Supabase MCP server, and each query is shown to the user first.
- **Staging:** ST-73 (`BLG-AI-53`), ST-74 (`BLG-AI-56`), ST-81 (`BLG-QA-302`), ST-80 (`BLG-QA-303`), ST-106 (`BLG-SPEC-248`).
- **Production:** ST-71 (`BLG-AI-57`), ST-75 (`BLG-SEC-56`), ST-54 (`BLG-QA-275`), ST-56 (`BLG-BE-248`), ST-66 (`BLG-BE-221`), ST-68 (`BLG-BE-253`).
- **Owner step:** ST-75 (`BLG-SEC-56`) (keys), ST-81 (`BLG-QA-302`) (approves the staging reset), ST-85 (`BLG-QA-305`) (required check on `main`), ST-86 (`BLG-QA-280`) (protected file), ST-97 (`BLG-QA-301`) (approves the verdict list), ST-98 (`BLG-GOV-454`) (build-share floor).
- **Repeated CI runs:** ST-77 (`BLG-OPS-255`), ST-92 (`BLG-QA-299`).
- **Next cycle:** ST-104 (`BLG-GOV-448`) (next closure record).

---

## EPIC-01 — Dashboard, Positions and Trade Entry (build-and-ship)

**Maps to:** S2-01 – S2-16
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering
**Description:** Ship the four P2 findings of the 2026-12-31 site review, put portfolio value in one Dashboard line, show failed earnings lookups, and finish the Positions table: stop movement, stop age, splits and narrow screens.
**Estimated days:** 7.25

---

### ST-01 — Open Positions on the decision-first table and remember the chosen view
**Source:** BLG-FE-385
**S2:** S2-01
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** First in the EPIC: it changes the default Positions view that later stories test.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- Open on the table on desktop when no choice is stored; store the last choice and reopen on it
- State in `positions.md` which view opens on a phone, where the table already becomes cards
- On the Grid View card, say "Not enforced (grace)" for an in-grace stop, as the table does
- Update the Playwright specs that rely on the card view opening first
**Acceptance Criteria:**
- With no stored choice, Positions opens on the table at desktop width (Playwright)
- After choosing cards and reloading, cards show (Playwright)
- An in-grace card does not show its stop as enforced (Playwright)
- `positions.md` states the default and the stored choice

---

### ST-02 — Make the Dashboard Screener Hits card count only today's new signals
**Source:** BLG-FE-386
**S2:** S2-02
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- Use the same date filter as the Today list (`TodayList.js:216`), from one shared function
- Link the card to Signals, or record in `dashboard.md` why it opens the Screener
**Acceptance Criteria:**
- With only older "new" signals, the card shows its empty state and matches "Due today" (Playwright)
- With N new signals dated today, both show N (Playwright)
- `dashboard.md` states the filter and the link

---

### ST-03 — Give Trade Entry's two "Fill Price" fields different names
**Source:** BLG-FE-387
**S2:** S2-03
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- Choose two distinct labels, and add a short hint to the optional field saying it is used only for slippage
- Update the field's error message, `position_form.md`, the glossary if needed, and the tests
**Acceptance Criteria:**
- No two fields on Trade Entry share a name (Playwright)
- The optional field says what it is used for (Playwright)
- `position_form.md` uses the new labels

---

### ST-04 — Show the real fee rate in cost breakdowns and limit fee rates in Settings
**Source:** BLG-FE-388
**S2:** S2-04
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** §1.4c step 1.
**Scope:**
- Build the fee label from the rate used in the calculation, on both forms
- Refuse an implausible stamp duty or FX fee rate in Settings and in the API, with a message that says how to fix it
- Decide whether Settings should take a percentage instead of a fraction; stored values stay fractions
**Acceptance Criteria:**
- With a rate of 0.002, both forms show 0.2% (Playwright)
- A rate of 0.15 is refused by Settings (Playwright) and by the API (pytest)
- The limits are stated in the Settings page spec and the API contract

---

### ST-05 — Show portfolio value, today's change and cash in one line on the Dashboard
**Source:** BLG-FE-380
**S2:** S2-05
**Priority:** P3
**Effort:** M (~1d)
**Planning estimate:** 1.0d
**Owner:** Product Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- One line under the Today list: portfolio value, today's change and cash, linking to Performance
- Design pass: settle what "today's change" is measured from (the last stored daily snapshot is the likely source), and what shows on a weekend, when a snapshot is missing and when cash was paid in or out that day
- No allocation figure and no advice wording (`strategy_rules.md` §13)
**Acceptance Criteria:**
- The Dashboard shows the three figures, and the value and cash match `GET /portfolio` (Playwright)
- A deposit or withdrawal is not counted in today's change (test)
- With no usable earlier snapshot, the change is left out rather than shown as zero (Playwright)

---

### ST-06 — Add a batch earnings lookup so the Dashboard makes one earnings request
**Source:** BLG-BE-241
**S2:** S2-06
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Before ST-07 (`BLG-FE-333`); both change the Dashboard Earnings card.
**UI-facing:** No
**Scope:**
- Add a batch read, e.g. `GET /earnings?tickers=AAA:US,BBB:UK`, returning the same per-ticker shape as today, including each ticker's `data_status`
- Contract in `docs/specs/api_contracts/` (`## GET /earnings`) and `docs/reference/openapi.yaml` in the same commit; register it in `backend/routers/test.py`, update the `src/pages/SystemStatus.js` fallback count and `SC-SS-01b`
- Switch EarningsAlertCard to one query
**Acceptance Criteria:**
- A Dashboard load with 3 open positions makes 1 earnings request (Playwright request count)
- A ticker whose `data_status` is `unavailable` still shows the Earnings card's error state (SC-QD-04b holds)

---

### ST-07 — Show failed earnings lookups on the Dashboard Earnings card
**Source:** BLG-FE-333
**S2:** S2-07
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** After ST-06 (`BLG-BE-241`).
**UI-facing:** Yes
**Scope:**
- Decide (Head of UX & Design) what the card shows when one or more lookups return `unavailable`, for example "+1 unknown"
- Implement it and spec it in the Dashboard page spec
**Acceptance Criteria:**
- With one position `ok` within 7 days and one `unavailable`, the card shows the one dated position and states that one lookup failed (Playwright)
- With every lookup `ok`, the card is unchanged

---

### ST-08 — Name the month of the signals shown, and warn when they are old
**Source:** BLG-FE-389
**S2:** S2-08
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Settle the wording at the design gate.
**UI-facing:** Yes
**Scope:**
- Take the month from the latest signal date
- Show a stale badge, as the Screener does, once the signals are older than a stated limit
**Acceptance Criteria:**
- With April signals viewed in December, the header names April and the stale badge shows (Playwright)
- With current signals there is no badge (Playwright)
- `signals.md` states the limit

---

### ST-09 — Tidy three small inconsistencies in the Positions decision-first table
**Source:** BLG-FE-290
**S2:** S2-09
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** After ST-01 (`BLG-FE-385`).
**UI-facing:** Yes
**Scope:**
- Use one "grace ends today" helper in `ActionNeeded` and `TodayList.js`
- Expand a deep-linked row only when the Table view is active (or clear the expansion on a view switch)
- Key the `openPositions` memo on its real input without the eslint-disable, and pass the computed tier to `ActionNeeded`
**Acceptance Criteria:**
- A position with `grace_days_remaining: "1"` shows "Grace ends today" on both Home and Positions (Playwright)
- A `?position=` deep link opened in Grid view, then a switch to Table, shows no row expanded (Playwright)
- No `react-hooks/exhaustive-deps` disable remains on the `openPositions` memo

---

### ST-10 — Fix four small gaps in the Positions decision-first code
**Source:** BLG-FE-292
**S2:** S2-10
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** After ST-01 (`BLG-FE-385`).
**UI-facing:** Yes
**Note:** Counted at its remainder. v9.21 settled the first two gaps, and the query hook now exists.
**Scope:**
- ~~Guard `stopDistanceR` on a positive stop~~ Done 2026-12-23 (v9.21, EPIC-01): R comes from the server, and a missing or 0 stop uses the initial stop
- ~~Decide with the spec owner whether the distance and tier use the `stop_price` fallback, and apply the decision~~ Settled 2026-12-23 (v9.21, EPIC-01): every stop field falls back to the initial stop, so they agree (`position_endpoints.md` v2.30.0)
- *(done)* One `useDrawdownStatus()` hook is in use. *(remainder)* Fix the stale `DrawdownReviewPrompt` comment
- Drop `?grace=open` after it is handled, as `?position=` does, or re-open the entry on each arrival
**Acceptance Criteria:**
- *(met)* A position with no trailing stop uses its initial stop for R (v9.21)
- *(met)* One `drawdown-status` query definition remains
- Following `/Positions?grace=open` twice re-opens a collapsed grace entry (Playwright)

---

### ST-11 — Stop the Strategy Compliance panel clipping its table on narrow screens
**Source:** BLG-FE-293
**S2:** S2-11
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Make the compliance table reachable below `md` (an `overflow-x-auto` wrapper, or stacked rows)
- Extend SC-POSDC-02 to run with compliance rows present
**Acceptance Criteria:**
- At 390 px with compliance rows, every column of the compliance table can be reached and the page has no horizontal scroll (Playwright)

---

### ST-12 — Use stop_last_moved_date for the Strategy Compliance panel's Stop Age
**Source:** BLG-BE-216
**S2:** S2-12
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Stop Age = days since `stop_last_moved_date` when set; keep `holding_days` (or days since grace ended) when it is NULL, since no earlier move was recorded
- Update `positions.md` §Strategy Compliance Panel and the `compliance_service.py` docstrings to the new rule
- Unit tests for set, NULL and in-grace cases
**Acceptance Criteria:**
- With `stop_last_moved_date` set, Stop Age is the whole days since that date (pytest)
- With it NULL, Stop Age is unchanged from today's behaviour (pytest)
- The spec states both cases

---

### ST-13 — Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer
**Source:** BLG-BE-240
**S2:** S2-13
**Priority:** P3
**Effort:** M (~1 day)
**Planning estimate:** 1.0d
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner; Frontend Specifications & UX Documentation Owner
**Sequencing:** Adds a database migration; take the next free DS number at build time.
**UI-facing:** Yes
**Scope:**
- Add `positions.stop_distance_pct_at_run` and `stop_distance_run_date` (a new DS migration in `data_model.md`), written by `run_nightly_trailing_stop_update()` for each open position it processes
- Return both from `GET /positions` (contract and `openapi.yaml` in the same commit)
- Build the To stop cell cue exactly as `positions.md` §Stop Direction specifies (closer / further / no change within ±0.25 points; not shown in grace, while a split is pending, or before a run value exists)
**Acceptance Criteria:**
- A pytest shows the nightly run writes both columns for each open position it processes
- With a fixture where one position moved closer to its stop and one moved away, each shows the right direction, and a position with no run value shows no cue (Playwright)

---

### ST-14 — Show a confirmed stock split on Positions, Trade History and the tax-year report
**Source:** BLG-FE-329
**S2:** S2-14
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Before ST-15 (`BLG-FE-330`): both cover split display.
**UI-facing:** Yes
**Scope:**
- Design the confirmed-state display (e.g. one expanded-row line "2:1 split on 23 Nov 2026 applied: 10 → 20 shares, entry 200.00 → 100.00") and its tax-year and Trade History equivalent
- Return the adjustment with the trade row where the report needs it
- Implement and cover with Playwright
**Acceptance Criteria:**
- A position with a confirmed split shows the applied split and the original figures on Positions (Playwright)
- A trade closed after a confirmed split shows the adjustment on Trade History and the tax-year report (Playwright)

---

### ST-15 — Split dialog: word a cost increase correctly when the entered share count is above the exact result
**Source:** BLG-FE-330
**S2:** S2-15
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** After ST-14 (`BLG-FE-329`).
**UI-facing:** Yes
**Scope:**
- Show "cash in lieu" only when the cost falls. Otherwise word it as a cost change, or limit the input to floor(exact) if the Strategy Rules & System Intent Owner rules that brokers only round down
- `positions.md` §Split Detected State copy updated
**Acceptance Criteria:**
- Entering a count above the exact result shows no negative "cash in lieu" (Playwright)

---

### ST-16 — Make UK earnings behave the same on the Screener, Watchlist and Positions
**Source:** BLG-FE-334
**S2:** S2-16
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Decision first, at the design gate.
**UI-facing:** Yes
**Scope:**
- Decide at the next design gate whether UK rows on the Watchlist and Positions keep their earnings lookup, and record it in `watchlist.md` and `positions.md`
- Implement the decision
**Acceptance Criteria:**
- One recorded rule for UK earnings across the three surfaces
- Playwright covers a UK row on each surface under the rule

---

## EPIC-02 — Performance, Trade Plan and Records (build-and-ship)

**Maps to:** S2-17 – S2-33
**Owner:** Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner; Head of Engineering
**Description:** Add the portfolio value chart, say when there is too little history, make Performance links and headings reliable, settle the open plan and digest rules, and let the owner download all their records.
**Estimated days:** 8.75

---

### ST-17 — Say "not enough history" instead of "At Peak" or a 0% drawdown
**Source:** BLG-FE-390
**S2:** S2-17
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Sequencing:** Changes both Risk and Performance.
**UI-facing:** Yes
**Scope:**
- Return and show "no history" separately from a real zero, for the current drawdown, the peak value and the maximum drawdown
- Use the same wording on both pages
**Acceptance Criteria:**
- With no portfolio history, neither page shows a drawdown figure or "At Peak" (Playwright, pytest)
- With history and no fall, the current zero-drawdown display is kept
- The API contract states the no-history value

---

### ST-18 — Add a portfolio value chart to Performance
**Source:** BLG-FE-381
**S2:** S2-18
**Priority:** P3
**Effort:** M (~1.5d)
**Planning estimate:** 1.5d
**Owner:** Product Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- A chart of total portfolio value over time in Performance's Summary section, from `GET /portfolio/history`, following the page's period selector
- Mark deposits and withdrawals on the chart, so they do not look like profit or loss
- Retitle the existing chart so it says it covers closed trades only
- Name, one-sentence summary and Show data table, per `design_system.md` §Accessibility
**Acceptance Criteria:**
- The chart's last value matches the latest stored snapshot (Playwright)
- A deposit in the period is marked and named on the chart and in its data table (Playwright)
- Days with no snapshot are shown as gaps or joined by a stated rule, never as zero (test)
- The closed-trades chart's title says it covers closed trades

---

### ST-19 — Harden the section index and Performance deep links
**Source:** BLG-FE-302
**S2:** S2-19
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Before ST-20 (`BLG-FE-336`); both edit the section index.
**UI-facing:** Yes
**Scope:**
- Settle only after `fetching` stays 0 for a commit after the metrics load (or let AnalyticsSection report loaded)
- Return early from the link click on a non-primary button or a modifier key
- Demote the moved components' section headings to `<h3>` (or add a heading-level prop); correct the Arc 5 comment
- Set `formPopulated` when the edit query errors
**Acceptance Criteria:**
- `?section=compliance` lands on Compliance with a delayed analytics response (Playwright with a slow Cohort/Market Correlation stub)
- Ctrl-click on a section link does not change `?section=` in the current page (Playwright)
- The Performance page heading outline has the four section headings as the only `<h2>` (Playwright or axe `heading-order`)
- `/TradePlan?edit=<missing>&section=rules` jumps to Rules once the error state shows (Playwright)

---

### ST-20 — Keep the page's params and jump again when the palette opens a Performance section
**Source:** BLG-FE-336
**S2:** S2-20
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** After ST-19 (`BLG-FE-302`).
**UI-facing:** Yes
**Scope:**
- Decide in `navigation.md` §Global Command Palette whether a page entry for the current page keeps its params
- Make `SectionIndex` jump again on a new navigation to the same `?section=` (for example, on a new location key) without re-jumping after its own link clicks; it is shared by Trade Plan, Performance and Journal, so review it at high
**Acceptance Criteria:**
- The palette rule is recorded in `navigation.md`
- From the scenario above, picking "Strategy vs backtest" ends at the section heading with the params the rule says to keep (Playwright)
- Index-link clicks on Trade Plan, Performance and Journal still jump once (existing `section-index.spec.js` scenarios pass)

---

### ST-21 — Show the Discipline & Compliance window, or pass the page period to its endpoint
**Source:** BLG-FE-299
**S2:** S2-21
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide with the Metrics Definitions & Analytics Canonical Owner whether §17 should follow the page period
- Either add a `period` query to `GET /analytics/compliance-metrics` (contract, OpenAPI, service) and send it from `api.analytics.complianceMetrics`, or show the section's fixed window in its heading and stop refetching on a period change
- Update `analytics.md` §17 and `performance.md` §3
**Acceptance Criteria:**
- Either: changing the Performance period selector requests `/analytics/compliance-metrics` with that period and the §17 figures change (Playwright request capture); or: the section states its fixed window and is not refetched on a period change (Playwright)
- `performance.md` §3 and `analytics.md` §17 describe the chosen behaviour

---

### ST-22 — Tidy the Performance Summary card order and the "Not enough trades" call to action
**Source:** BLG-FE-301
**S2:** S2-22
**Priority:** P3
**Effort:** XS (<1h plus a Playwright check)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** The card order and the zero-trade wording already match the spec on `main`.
**Scope:**
- *(done)* The cards are in the §4 order; add the test
- *(done)* With some trades, the block suggests a longer period and has no button
- Show the block once (Summary) and a short pointer in Analytics, or decide to keep both
**Acceptance Criteria:**
- Card order matches `performance.md` §4 (Playwright)
- With 1+ trades and too few for analytics, the action is not "Enter Your First Position" (Playwright); with 0 trades it is
- `performance.md` §6 describes the chosen empty-state layout

---

### ST-23 — Make the dark-theme Monthly heatmap tiles stand out and show magnitude
**Source:** BLG-FE-307
**S2:** S2-23
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Give the dark theme a tile treatment that meets 3:1 against the card and reads larger results as stronger (for example a tile outline, or a dark-specific scale that keeps white text at 4.5:1)
- Record it in `analytics.md` §4 and `design_system.md` §Page Colour Token Sweep rule 6
**Acceptance Criteria:**
- In the dark theme each tile fill is at least 3:1 against the card, and white tile text stays at least 4.5:1
- Larger positive and negative months are visibly stronger than smaller ones in both themes
- Light-theme tiles are unchanged, or any change is recorded with its measured contrast

---

### ST-24 — Give the calendar's outside-month days a dark-theme colour
**Source:** BLG-FE-305
**S2:** S2-24
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Pair the outside-month day colour (for example `text-slate-400 dark:text-slate-500`) so it stays visibly secondary in both themes
**Acceptance Criteria:**
- Outside-month dates are readable but visibly muted in both themes (Playwright asserts the class pair on an outside day)
- The Trade History calendar axe scans still pass in both themes

---

### ST-25 — Trade History calendar: show the stale-price caveat with the live unrealised figure
**Source:** BLG-FE-331
**S2:** S2-25
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Show the same stale line under the calendar banner when `unrealised_price_stale_count > 0`; `trade_history.md` updated
**Acceptance Criteria:**
- With a stale count of 2, the calendar banner shows "⚠ 2 position prices stale"; with 0, no line (Playwright)

---

### ST-26 — Word "Not known" on Trade History by its reason
**Source:** BLG-FE-338
**S2:** S2-26
**Priority:** P3
**Effort:** XS (<1h, after the spec line)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide in `trade_history.md` §Rules Filter either one neutral wording ("Not known") or a reason per case; if per case, `GET /trades` needs a reason field (`trade_endpoints.md`)
- Build it
**Acceptance Criteria:**
- `trade_history.md` records the wording
- A trade with no position link and a trade in a failed-evidence response show the recorded wording (Playwright)

---

### ST-27 — Add the price and currency effect columns to the trade CSV exports
**Source:** BLG-FE-340
**S2:** S2-27
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Add `price_effect_gbp` and `fx_effect_gbp` columns to both exports (blank for non-US trades and trades the split excludes)
- Update the export contract and `openapi.yaml` description in the same commit
**Acceptance Criteria:**
- Both exports include the two columns, and for a closed US trade fixture their values match `GET /trades` (unit test and pytest)
- A non-US trade has both columns blank

---

### ST-28 — Word the Trade Plan stored-stop line for an untouched pre-filled stop, without "§5"
**Source:** BLG-FE-297
**S2:** S2-28
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Distinguish a pre-filled stop from a typed one in the line's copy
- Replace "§5" with plain wording such as "the strategy's 5×ATR rule"
- Update `trade_plan.md` §5f
**Acceptance Criteria:**
- With an untouched pre-filled stop and a changed entry, the line says the stop came from the signal (Playwright)
- The line contains no "§5"
- `trade_plan.md` §5f matches the copy

---

### ST-29 — Decide whether editing a trade plan may fill an empty "Regime at Entry" with today's regime
**Source:** BLG-FE-343
**S2:** S2-29
**Priority:** P3
**Effort:** S (~0.5 day, ruling plus a small change)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Rule on whether an edit may fill an empty regime, and whether the answer depends on plan status (draft vs entered)
- Implement the ruling in the display and the save payload together, so the field always shows what Save writes; record it in `trade_plan.md` §Regime at Entry Display
**Acceptance Criteria:**
- A dated ruling is recorded in `trade_plan.md`
- Playwright: editing a plan with an empty regime shows and saves exactly what the ruling says, for a draft and for an entered plan

---

### ST-30 — Record or block checklist edits on a plan linked to a position
**Source:** BLG-BE-237
**S2:** S2-30
**Priority:** P3
**Effort:** S (~0.5 day, decision then build)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide (Metrics Definitions & Analytics Owner, Product Owner): block `checklist_items` edits once a plan is linked, audit-log them, or snapshot the checklist when the plan is linked and judge from the snapshot
- Build the decision; update `trade_plan.md` §6.5 and `metrics_definitions.md` §Rules Followed
**Acceptance Criteria:**
- The decision is recorded in both specs
- Editing a linked plan's checklist after entry behaves as decided (pytest), and the rules-followed result for that trade follows the recorded rule

---

### ST-31 — Decide and ship the "Weekly review" rename of the Weekly Digest
**Source:** BLG-UX-22
**S2:** S2-31
**Priority:** P3
**Effort:** XS (<1h, plus label and test updates)
**Planning estimate:** 0.15d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Confirm the rename with the Head of UX & Design (or record why it is dropped)
- If kept: update `weekly_digest.md`, `navigation.md`, the sidebar, `src/components/CommandPalette.js`, `src/lib/pageLabels.js` and the page heading; keep the route or redirect the old one
**Acceptance Criteria:**
- A dated decision (rename or drop) is recorded in `weekly_digest.md`
- If renamed: no visible "Weekly Digest" label remains in the app, and Playwright covers the new heading and the sidebar and palette entries

---

### ST-32 — Make the Weekly Digest's realised P&L window 7 dates, or name it
**Source:** BLG-BE-238
**S2:** S2-32
**Priority:** P3
**Effort:** S (~0.5 day, decision then build)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide (Metrics Definitions & Analytics Owner, Product Owner): change the date window to 7 dates (`exit_date > today − 7`), or keep it and name it on the page
- Build the decision; update `digest_endpoints.md`, `metrics_definitions.md` §Journal Completion Rate (digest cutoff) and `weekly_digest.md` §2
**Acceptance Criteria:**
- The decision is recorded in `digest_endpoints.md` and `metrics_definitions.md`
- A pytest with a trade closed exactly 7 and exactly 8 dates ago shows which window each digest figure uses, matching the decision
- The Weekly Digest label for realised P&L matches its window

---

### ST-33 — Let the owner download all their records in one file
**Source:** BLG-FEAT-104
**S2:** S2-33
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Financial Reporting & Records Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- One Settings action, "Download all my data", producing a zip of one CSV per record type plus a JSON manifest (export date, row counts, schema version)
- A new endpoint with contract, `openapi.yaml` entry and endpoint-test registration (CLAUDE.md §2)
**Acceptance Criteria:**
- The download contains every listed record type, with row counts matching the database on a seeded fixture
- The endpoint is in a contract file, `openapi.yaml` and `backend/routers/test.py`
- Playwright covers the Settings action

---

## EPIC-03 — App Resilience, Accessibility and Notifications (build-and-ship)

**Maps to:** S2-34 – S2-48
**Owner:** Head of Engineering; Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Description:** Stop one failing component blanking the app, close the focus, motion and contrast gaps, and make notification delivery match what the pages say.
**Estimated days:** 6.00

---

### ST-34 — Add page-level error boundaries so one failing component does not blank the whole app
**Source:** BLG-FE-324
**S2:** S2-34
**Priority:** P3
**Effort:** S (~0.5-1 day)
**Planning estimate:** 0.75d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- One boundary around each routed page (inside the layout, so the sidebar stays) showing "This page hit an error" with Reload and a link to Dashboard, and logging the error to the console with the route
- One boundary around the AI chat widget so a chat failure never takes down the page under it
**Acceptance Criteria:**
- A test component that throws on render shows the fallback with the sidebar still present (Playwright or React Testing Library)
- No page renders blank on a thrown render error

---

### ST-35 — Give the app shell's gradient and overlapped text a contrast axe can decide
**Source:** BLG-FE-332
**S2:** S2-35
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Measure the light and dark contrast of each shell node by hand or with a computed-style check, and fix any below AA (the logo is the likely one)
- Remove the cause of the "partly covered" readings, or record why it is a false reading
- Once the shell logs no incomplete nodes, stop excluding it in `runAxeScan` (`nodesInAppShell`) and widen `STRICT_INCOMPLETE_CONTRAST`
**Acceptance Criteria:**
- A full-page scan logs "0 app shell" incomplete color-contrast nodes in both themes, or each remaining node has a recorded measured contrast of at least 4.5:1
- `runAxeScan` judges shell nodes like page content on strict scans

---

### ST-36 — Raise the shared UI primitives' focus ring to the design system's focus appearance
**Source:** BLG-FE-341
**S2:** S2-36
**Priority:** P3
**Effort:** S (~0.5 day, plus visual baselines)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Replace the primitives' 1 px ring with the shared `FOCUS_RING` from ST-08
- Regenerate the visual baselines the change touches
**Acceptance Criteria:**
- None of the nine primitives uses `ring-1` for focus (grep), and each shows the shared focus ring when focused by keyboard (Playwright class or screenshot assertion)
- Visual baselines updated; the axe scans pass

---

### ST-37 — Stop the components/ui enter and exit animations under reduced motion
**Source:** BLG-FE-344
**S2:** S2-37
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Add `motion-reduce:animate-none` (or the `data-[state]` equivalents) to each `components/ui` primitive that uses `animate-in`/`animate-out`, `zoom-*`, `slide-in-from-*` or `fade-*`, keeping open and close behaviour unchanged
- Update `design_system.md` §Hover & Focus States to drop the "Not yet covered" sentence
**Acceptance Criteria:**
- With `reducedMotion: 'reduce'` emulated, opening a dialog, a select and a toast shows no intermediate scale or translate frame (Playwright, the frame-sampling method of SC-FRM-09)
- Without it, the same elements still animate

---

### ST-38 — Return focus to the opener when the journeys' dialogs, panels and command palette close
**Source:** BLG-FE-346
**S2:** S2-38
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Return focus to the opening control on close for the five overlays (an explicit `onCloseAutoFocus`, or keep a ref to the opener)
- For the Exit dialog, return focus to the row's Exit button, or to the row if the position has gone
- Remove the 2.4.3 KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`
**Acceptance Criteria:**
- Opening each overlay with Enter and closing it (Escape, or its own Close/Cancel control) leaves focus on its opener (Playwright, both themes)
- After a confirmed exit, focus lands on a sensible element in the Positions table, not on the body

---

### ST-39 — Keep the Signals market filter label readable with WCAG text spacing
**Source:** BLG-FE-348
**S2:** S2-39
**Priority:** P3
**Effort:** XS (<1 h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Use a minimum width (`min-w-32`) or let the trigger size to its content
- Remove the 1.4.12 KNOWN entry in `tests/e2e/wcag22-journeys.spec.js`
**Acceptance Criteria:**
- With the text-spacing overrides applied, "All Markets" is not clipped (Playwright, via `textSpacingClipping`)

---

### ST-40 — Give resolved Signal cards an AA-safe de-emphasis
**Source:** BLG-FE-306
**S2:** S2-40
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide, with the Product Owner, between a muted card surface for resolved states (AA-safe tokens, no opacity) and listing new and watchlisted cards first within rank (a product behaviour change)
- Record the choice in `signals.md` §Resolved Card States and build it
**Acceptance Criteria:**
- Resolved cards are visibly secondary to new cards in both themes, with no opacity applied to readable content
- axe `color-contrast` passes in light and dark with new and resolved cards on the Signals page (`accessibility-axe-scan.spec.js` Signals entries)
- If ordering changes, a Playwright test asserts the order

---

### ST-41 — Decide how Settings handles unsaved edits when the user follows a link
**Source:** BLG-FE-337
**S2:** S2-41
**Priority:** P3
**Effort:** S (~0.5 day, spec line then build)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Decide in `settings.md` whether leaving with unsaved edits warns, saves first, or is accepted as is
- Build the decision if it changes behaviour
**Acceptance Criteria:**
- `settings.md` records the decision
- If a warning or save is chosen: changing Theme and then clicking the "Ticker Universe" link behaves as recorded (Playwright)

---

### ST-42 — Remove the one-time legacy localStorage clean-up
**Source:** BLG-FE-354
**S2:** S2-42
**Priority:** P3
**Effort:** XS (<1 hour)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Delete `src/lib/legacyStorage.js`, `src/lib/legacyStorage.test.js`, the call in `src/index.js` and `tests/e2e/legacy-storage-cleanup.spec.js`
- Update any spec text that describes the clean-up as live
**Acceptance Criteria:**
- None of the 4 key names appears in `src/`; the build passes
- No spec describes the clean-up as live

---

### ST-43 — Check that notification re-delivery never sends rows created while a preference was off
**Source:** BLG-BE-224
**S2:** S2-43
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Before ST-44 (`BLG-BE-225`).
**UI-facing:** No
**Scope:**
- Read the re-delivery query and state whether it selects rows with `delivery_attempts = 0` created while the preference was off
- If it does, exclude them (for example by the recorded not-sent reason), with a pytest
**Acceptance Criteria:**
- A pytest stores a notification with its preference off, turns the preference on, runs re-delivery, and asserts nothing is sent
- The behaviour is recorded in `notifications.md` (or the alerts contract)

---

### ST-44 — Stop re-delivery from sending a backlog of alerts once Telegram is configured
**Source:** BLG-BE-225
**S2:** S2-44
**Priority:** P3
**Effort:** XS (~1–2h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** After ST-43 (`BLG-BE-224`); both change the re-delivery query.
**UI-facing:** No
**Scope:**
- Add an age cap to the re-delivery query (or skip rows whose error is 'Telegram not configured' once the config is present), with a pytest
- Record the rule in `alerts_endpoints.md` §Delivery status derivation
**Acceptance Criteria:**
- A pytest stores an unconfigured row older than the cap, configures Telegram, runs re-delivery and asserts nothing is sent
- The contract states the rule and what `delivery_status` the row reports

---

### ST-45 — Make Telegram the canonical alert channel and resolve DEV-ST04-01
**Source:** BLG-SPEC-253
**S2:** S2-45
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** API Contracts & Documentation Owner; Head of Engineering; Infrastructure & Operations Owner
**Sequencing:** After ST-44 (`BLG-BE-225`); both edit `alerts_endpoints.md`.
**UI-facing:** No
**Scope:**
- `alerts_endpoints.md`: describe delivery as Telegram, and mark `DEV-ST04-01` Resolved, citing the ruling of 2026-12-29
- ADR-003: add a dated amendment that Telegram is the delivery channel; the background-task decision is unchanged
- Say that the stored field `email_enabled` is a historical name for the per-alert Telegram setting. Renaming it is out of scope
**Acceptance Criteria:**
- `alerts_endpoints.md` states no email delivery as current or required behaviour, and `DEV-ST04-01` is Resolved
- ADR-003 carries the dated amendment

---

### ST-46 — Show on Notification Preferences when Telegram is not configured
**Source:** BLG-FE-326
**S2:** S2-46
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Add a derived, non-secret `telegram_configured` boolean to an existing endpoint (e.g. `GET /notifications/preferences`), with the contract and `openapi.yaml` in the same commit
- Show a muted notice under the Telegram Alerts heading when it is false (wording ruled by Head of UX & Design)
- Update `notifications.md` §Section 1
**Acceptance Criteria:**
- With Telegram unconfigured, the notice shows and the toggles stay usable (Playwright, both themes, axe)
- With Telegram configured, no notice shows (Playwright); a pytest covers the field and confirms no token value is exposed

---

### ST-47 — Make the Notification History "Notified" column match actual delivery
**Source:** BLG-FE-327
**S2:** S2-47
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** After ST-44 (`BLG-BE-225`), which sets the delivery rule.
**UI-facing:** Yes
**Scope:**
- Decide (Head of UX & Design, with the API contract owner) whether to relabel the column (e.g. "Telegram requested") or derive it from the linked notification's `delivery_status`
- Update `notifications.md` §Notification History and the decision record; contract and `openapi.yaml` if the response changes
**Acceptance Criteria:**
- With Telegram unconfigured, History and the Feed no longer contradict each other for the same alert (Playwright)
- The spec's column definition matches what the backend writes

---

### ST-48 — Rename the SI-05 digest links to the current page names
**Source:** BLG-BE-222
**S2:** S2-48
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Relabel the links to match the canonical labels (for example "Journal: Red flags" and "Performance: Compliance"), checked with the Frontend Specifications & UX Documentation Owner
- Update `tests/test_si05_digest_service.py` and the digest spec if it names the labels
**Acceptance Criteria:**
- The digest footer uses the agreed labels (pytest)
- No digest link text uses a label listed as legacy in `glossary.md` §UI Labels

---

## EPIC-04 — Backend Data Correctness

**Maps to:** S2-49 – S2-70
**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Description:** Remove the remaining UK pence and US currency guesses, correct debrief and reconciliation figures, keep closed plans closed, and make failed lookups and failed start-up steps visible.
**Estimated days:** 10.40

---

### ST-49 — Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market
**Source:** BLG-BE-217
**S2:** S2-49
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Before ST-50 (`BLG-BE-218`).
**UI-facing:** No
**Scope:**
- Give `calculate_atr()` (or its UK data path) the bar currency and convert pence ATRs to pounds at the source, as `to_major_currency_units()` does for prices; remove the `atr_value > 100` rule
- Price alerts: store or derive the market (or require `.L` on UK alert tickers) and pass it to `get_current_price()`; state the units of the alert threshold in the alerts contract
**Acceptance Criteria:**
- A UK ATR of 8.5p and one of 250p both reach the stop calculation as £0.085 and £2.50; a pounds-quoted ATR is unchanged (unit tests)
- A UK price alert on a ticker without `.L` is priced from the `.L` symbol (unit test)

---

### ST-50 — Convert screener and ATR prices for UK listings from the quote currency, not always by 100
**Source:** BLG-BE-218
**S2:** S2-50
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** After ST-49 (`BLG-BE-217`).
**UI-facing:** No
**Scope:**
- Carry the bar data's currency through the screener and ATR paths (Yahoo chart `meta.currency`), and convert with `pricing.to_major_currency_units()`
- Unit tests for a pence-quoted and a pounds-quoted London listing in both paths
**Acceptance Criteria:**
- A `GBp` listing's price and ATR are divided by 100 and a `GBP` listing's are kept, in signal generation and in `calculate_atr()` (unit tests)

---

### ST-51 — Stop the Research View and the AI thesis reading a US signal's GBP ATR as dollars
**Source:** BLG-BE-220
**S2:** S2-51
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.25d
**Owner:** Head of Engineering; AI Compliance & Governance Officer
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** Counted at its remainder: the Research View half.
**Scope:**
- *(remainder)* Give the Research View the native ATR (for example `(current_price − initial_stop) / 5` when `initial_stop` is present), or have `GET /research/{ticker}` return a native `atr`
- *(done)* The thesis call already describes the stop from the native ATR; confirm its test
**Acceptance Criteria:**
- For a US signal, the Research View's "ATR (14d)" equals `(entry_price − stop_price) / 5` in USD (Playwright or unit test with a real-shaped US signal)
- *(met, confirm the test)* For a US signal whose stop is entry − 5 × native ATR, the thesis input describes the stop as "5.0×ATR below entry"

---

### ST-52 — Stop P&L reconciliation flagging partial exits and closed trades from before the position link was stored
**Source:** BLG-BE-219
**S2:** S2-52
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Title reworded from the source item, which cites an early ID that has no backlog heading. Scope and ACs are unchanged.
**Scope:**
- Flag `trade_history_plan_not_closed` only when the position itself is closed
- Match legacy `trade_history` rows by ticker, market and exit date when `position_id` is NULL, or exclude them and report a separate legacy count
- Update `pnl_export_reconciliation.md` §3
**Acceptance Criteria:**
- A partial exit on a plan-linked position produces no mismatch (pytest)
- A closed plan whose `trade_history` row has `position_id` NULL is not reported as `closed_plan_no_trade_history`, or is reported in a separate legacy count (pytest)
- §3 describes both rules

---

### ST-53 — Debrief summary shows stops that do not fit the exit
**Source:** BLG-BE-227
**S2:** S2-53
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.25d
**Owner:** Backend Engineering Patterns Owner
**Sequencing:** Before ST-54 (`BLG-QA-275`), whose fixtures assert the fix.
**UI-facing:** No
**Note:** Counted at its remainder. v9.20 ST-17 already stops the summary naming a stop far below the exit.
**Scope:**
- Find where each shown stop comes from and when it was last written, for these three trades
- *(remainder)* v9.20 leaves out a stop far below the exit. Cover a stop above a manual exit (STX): show the stop in force at exit, or leave the figure out, and say which
- Do not pass an unreliable stop to the focus-area prompt
**Acceptance Criteria:**
- For STX 2026-05-06, SNDK 2026-06-23 and INTC 2026-09-08, the summary shows no stop that contradicts the exit, in tests built from their real figures
- The cause of each case is recorded in the item before the fix

---

### ST-54 — Test the post-trade debrief against recorded real trades and model sentences
**Source:** BLG-QA-275
**S2:** S2-54
**Priority:** P3
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Sequencing:** After ST-53 (`BLG-BE-227`). Its other dependencies have shipped.
**UI-facing:** No
**Scope:**
- Record a fixture set from production: the 10 trades sampled on 2026-11-20 (inputs only, figures as stored) and the model sentences generated for them, including the ones rejected (once BLG-AI-35 logs them)
- Run the deterministic summary and the number check over the set in CI, asserting the agreed result for each
- Document how to add a trade to the set when a new debrief defect is found
**Acceptance Criteria:**
- The fixture set runs in CI with no live API call
- MU 2026-09-30 reports R on one consistent basis (after BLG-BE-226), and STX 2026-05-06 shows no stop above the exit (after BLG-BE-227), in tests from the set
- Each recorded sentence gets its agreed number-check result

---

### ST-55 — Put a plan's prices in post-split units when a closed trade had a stock split
**Source:** BLG-BE-262
**S2:** S2-55
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Sequencing:** After ST-53 (`BLG-BE-227`); both change the debrief figures.
**UI-facing:** No
**Scope:**
- Divide the plan's planned entry and planned stop by the position's confirmed split ratio before the debrief and R basis use them
- Do it in one shared place, so the debrief and Plan vs Reality cannot differ, and only for splits that took effect after the plan was created, as `exit_position` does
- Handle a plan whose price was edited after the split: nothing records when the price was last changed, so `exit_position` divides it as if it were pre-split
- Update `trade_endpoints.md` and `metrics_definitions.md` §Debrief R Achieved Against the Plan Target
**Acceptance Criteria:**
- pytest: a planned trade entered on plan, then split 2:1 and closed, has an entry slippage of 0% in the debrief
- pytest: the same trade gives the same R as an identical trade with no split, in the debrief and in Plan vs Reality
- pytest: a trade with no split is unchanged

---

### ST-56 — Find why two stop exits recorded a stop the trade never traded at
**Source:** BLG-BE-248
**S2:** S2-56
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 1.0d
**Owner:** Backend Engineering Patterns Owner; Data Model Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Raised from 0.5d: unknown cause, production reads.
**Scope:**
- For the 2 trades, read the position's state history, stop-trail record and exit path (read-only, each query shown to and approved by the user first) to find which it is
- File the fix (stop persistence or exit-reason default), or correct the two records with the owner's go-ahead
**Acceptance Criteria:**
- The cause for each of the 2 trades is recorded in this item
- A fix item is filed, or the records are corrected with the owner's go-ahead, with the evidence in the executing cycle's QA evidence log

---

### ST-57 — Split-adjust the trade plan stop in the grace-period alert read
**Source:** BLG-BE-230
**S2:** S2-57
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Divide `stop_level` by the position's split price factor in that read (`split_factors` from `utils/split_adjustments.py`), or return it with the factor applied wherever a plan price is shown next to adjusted position figures
**Acceptance Criteria:**
- With a confirmed 2:1 split, the grace-period alert's `stop_level` is half the stored `planned_stop_price` (test)
- With no split, it is unchanged (test)

---

### ST-58 — Tidy the split read path: internal keys in tag search, and the lifecycle reason while pending
**Source:** BLG-BE-232
**S2:** S2-58
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; API Contracts & Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Remove the four internal keys from the tag-search response (or document them)
- While a split is pending, return the stored state's reason (`missing_data` for `UNKNOWN`)
**Acceptance Criteria:**
- The tag-search response for a position with a confirmed split has no `split_original` or `split_factors` key (test)
- A pending-split position whose stored state is `UNKNOWN` returns `lifecycle_reason: "missing_data"` (test)

---

### ST-59 — Keep closed and abandoned trade plans terminal
**Source:** BLG-BE-214
**S2:** S2-59
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `update_plan()`: return 400 when the stored status is `closed` or `abandoned` and the update changes `status`
- `add_position()`: do not link an explicit `trade_plan_id` whose status is `active`, `closed` or `abandoned`, and report `trade_plan_linked: false`
- Document the new 400 in `docs/specs/api_contracts/trade_plan_endpoints.md` and `docs/reference/openapi.yaml`
**Acceptance Criteria:**
- The 5 `xfail` tests tagged `BLG-BE-214` in `tests/test_lifecycle_transitions.py` pass with their markers removed
- The contract and OpenAPI entries list the 400 for a status change on a terminal plan

---

### ST-60 — Scope the analytics trade read to the portfolio and stop a null P&L breaking Trade History
**Source:** BLG-BE-242
**S2:** S2-60
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.25d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Note:** Counted at its remainder: the portfolio filter.
**Scope:**
- Filter the analytics read by the portfolio, as `GET /trades` does (or record that only one portfolio can exist, with the reason)
- *(remainder)* Confirm that a null `pnl` / `pnl_pct` in `GET /trades` returns `null`, shows as "—" and is left out of the stats; build only what is missing
- Update `trade_endpoints.md` / `analytics_endpoints.md` if a field can now be `null`
**Acceptance Criteria:**
- With two portfolios, `GET /analytics/metrics` totals match the trades `GET /trades` lists (real-Postgres test)
- A `trade_history` row with `pnl` NULL: `GET /trades` returns 200, the row's `pnl` is `null`, and the Trade History table shows "—" for it

---

### ST-61 — Use the UTC date for the analytics period cutoffs
**Source:** BLG-BE-239
**S2:** S2-61
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering; Metrics Definitions & Analytics Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Compute both `_period_to_since_date` cutoffs from the UTC date
- Note the UTC basis in `metrics_definitions.md` for the period filter
**Acceptance Criteria:**
- A pytest with a frozen clock just after UTC midnight, in a non-UTC local zone, shows the analytics cutoff equal to the digest's
- `weekly_digest.md`'s UTC caveat on the realised P&L link is removed

---

### ST-62 — Make the generic idempotency-key pattern stop overlapping requests
**Source:** BLG-BE-244
**S2:** S2-62
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Make the key check and the create one unit: claim the key with a unique insert before running `_create()` (in the same transaction, or with a pending marker the replay waits on), or apply the exit variant (the key stored on the created row and checked under a lock)
- Update `backend_engineering_patterns.md` §Idempotency-key pattern to state the fixed behaviour
**Acceptance Criteria:**
- A test against a real Postgres sends two overlapping same-key requests to each endpoint and finds one created resource
- A completed request repeated with the same key still returns the cached response
- §Idempotency-key pattern no longer lists the overlap limit

---

### ST-63 — Tell a failed earnings lookup apart in the pre-entry check and Research
**Source:** BLG-BE-233
**S2:** S2-63
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Sequencing:** Before ST-64 (`BLG-SPEC-250`); both change the Research earnings payload.
**UI-facing:** Yes
**Scope:**
- Pre-entry: a distinct detail for `unavailable` (for example "Earnings lookup failed; try again"), status still `skipped`; update `pre_entry_validation` contract wording
- Research: pass `data_status` through in the earnings block (contract and OpenAPI), and do not cache, or cache briefly, a response whose earnings block is `unavailable`
**Acceptance Criteria:**
- A failed lookup gives the pre-entry earnings rule a detail that differs from "no upcoming date" (unit test)
- `GET /research/{ticker}` carries `earnings.data_status`, and an `unavailable` earnings block is not served from cache for the full TTL (unit test)

---

### ST-64 — Name the provider in the earnings and sector responses
**Source:** BLG-SPEC-250
**S2:** S2-64
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.25d
**Owner:** API Contracts & Documentation Owner
**Sequencing:** After ST-63 (`BLG-BE-233`). Not in parallel with ST-06 (`BLG-BE-241`): both edit `earnings_endpoints.md`.
**UI-facing:** No
**Note:** Counted at its remainder. The earnings response already names its provider in `data_source`.
**Scope:**
- *(restated)* Earnings already returns `data_source`. Add `data_source` to the `GET /research/{ticker}` sector payload; contract and `openapi.yaml` in the same commit
**Acceptance Criteria:**
- *(restated)* The earnings and sector payloads both carry `data_source`, documented in the contract and `openapi.yaml`, with tests for each provider path

---

### ST-65 — Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it
**Source:** BLG-BE-259
**S2:** S2-65
**Priority:** P3
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- When sector or industry is blank, keep the saved value, or look it up with `get_sector_and_industry` if there is none; a typed value always wins
- Use one set of sector names, and correct existing rows that differ
- Skip the Yahoo check for tickers already in the list; for new ones, fall back to Yahoo's search
- Give "Yahoo is unavailable" its own message and status code, and show errors when Reactivate fails
- Update the API contract, `openapi.yaml` and page spec
**Acceptance Criteria:**
- Test: adding a US and a UK ticker with both fields blank saves the sector and industry Yahoo returns
- Test: typed values are kept, and blank fields never clear saved ones
- Test: if no sector is found, the ticker is still added with the fields empty
- Test: two banks, one from the starter list and one looked up, get the same sector name
- Test: a switched-off ticker can be reactivated while Yahoo is refusing requests, and a refusal is never reported as "not found"
- Playwright: a failed Reactivate shows an error message

---

### ST-66 — Stop two outdated signals status ensure-functions logging false errors at every production startup
**Source:** BLG-BE-221
**S2:** S2-66
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Give all three functions one shared, complete status list (or make the two older ones no-ops that defer to the newest), so none re-adds a narrower constraint
- Keep the constraint's live definition unchanged; update `data_model.md` if its signals status documentation needs it
- Add a test that runs the three functions in startup order against a table holding `allocation_insufficient` and `exit_rebalance` rows
**Acceptance Criteria:**
- Running the three functions in startup order against a real Postgres (CI Phase B) with rows in every status raises no error, and the constraint allows the full status list afterwards (pytest)
- The next production startup log has no `signals_status_check` error line (post-merge, recorded in the QA evidence)

---

### ST-67 — Surface a failed startup schema-ensure step on GET /health
**Source:** BLG-BE-249
**S2:** S2-67
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; Data Model & Domain Schema Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Record the outcome of each startup schema-ensure step (exit_reason CHECKs and the existing DS-45 pattern) and expose it on `GET /health`
- Consider one retry after a lock timeout
- Update `health_endpoints.md` and `openapi.yaml`
**Acceptance Criteria:**
- A forced failure of the ensure step shows on `GET /health` with the step name and error (unit test)
- A successful step reports as ok

---

### ST-68 — GET /health always reports the AI journal as unavailable
**Source:** BLG-BE-253
**S2:** S2-68
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Read the columns by name (give the aggregates aliases), including the latency query
- Log the exception that leads to "unavailable"
- Make the tests use dictionary rows, as the database returns
**Acceptance Criteria:**
- With dictionary rows and recent activity, a test shows all three metrics
- With no activity, or a failed query, the result is still "unavailable", and the failed query is logged
- After deployment, production `GET /health` shows the metrics when there was AI activity in the last 7 days

---

### ST-69 — Wrap long tags in the tax-year PDF
**Source:** BLG-BE-254
**S2:** S2-69
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Backend Engineering Lead
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Wrap the tags inside their cell in `build_tax_year_pdf` (`backend/services/reports_service.py`)
- Add a test with several tags to `tests/test_tax_year_pdf.py`
**Acceptance Criteria:**
- A trade with three tags stays inside the Tags column, checked by a test
- Rows with one tag or none look the same as now

---

### ST-70 — Send the monthly P&L summary through the fail-safe sampling wrapper
**Source:** BLG-BE-260
**S2:** S2-70
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Call `sample_ai_output()` instead
- Add the feature to `tests/test_ai_sampling_failsafe.py`
- Remove the exception from `ai_endpoints.md` §AI Output Boundary-Language Sampling Hook
**Acceptance Criteria:**
- A test shows a failing sampling import leaves the monthly summary returned and stored

---

## EPIC-05 — AI Output, Security and Operations

**Maps to:** S2-71 – S2-78
**Owner:** AI Compliance & Governance Officer; Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Description:** Read the AI outputs that are due for review, close the wording gaps found in v9.22, rotate the Alpaca key, and shorten failing and slow CI runs.
**Estimated days:** 4.55

---

### ST-71 — Review real production outputs of the AI features changed in v9.20 to v9.22
**Source:** BLG-AI-57
**S2:** S2-71
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** AI Compliance & Governance Officer
**Sequencing:** First in the EPIC, before the stories that change AI wording. The first review is due 2027-01-05.
**UI-facing:** No
**Note:** §1.4c step 1d (closure §6 row 6). Raised from 0.5d: 5 to 10 real outputs for each feature.
**Scope:**
- Generate and read 5 to 10 production outputs of each feature with an Open row in the Register. One sample taken now answers every Open row for the same feature
- Record the review in `docs/ops/ai_output_review_v9.22.md` and mark the Register rows Done
**Acceptance Criteria:**
- No Register row for v9.20, v9.21 or v9.22 is Open
- Each record names the outputs read, the prompt version and the §13 review they were read against
- Every unsuitable output has a backlog item

---

### ST-72 — Trading-change check: catch plain advice that still passes
**Source:** BLG-AI-55
**S2:** S2-72
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer
**Sequencing:** Before ST-73 (`BLG-AI-53`); both extend the output checks.
**UI-facing:** No
**Scope:**
- Rule on the expected result of each sentence and its close variants before the code change
- Add them to `tests/fixtures/ai_output_sentences.json` and extend `backend/services/trading_change_check.py`
- Update `ai_endpoints.md`
**Acceptance Criteria:**
- The ruling is recorded before the code change
- Each sentence above gets its ruled result in every check that shares the detector, in tests
- `tests/test_trading_change_corpus.py` and every already labelled sentence keep their results

---

### ST-73 — Stop "Improve with AI" describing the planned entry as a breakout level
**Source:** BLG-AI-53
**S2:** S2-73
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.75d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After ST-72 (`BLG-AI-55`).
**UI-facing:** No
**Note:** Counted at its remainder (0.75d). v9.22 ST-81 shipped the first check; 6 of 10 staging drafts still failed.
**Scope:**
- *(done)* The prompt has examples of what not to say (v9.22 ST-81)
- *(remainder)* Widen the reply check for the wording missed in 6 of 10 staging drafts, following the 2026-12-31 ruling
- Update `ai_thesis_generation.md`
**Acceptance Criteria:**
- Tests: the six sentences in the 2026-12-31 ruling fail the check
- *(met, must stay met)* Tests: both original sentences fail the check, and "Entry is planned at $250.0" and "Exit at the $235.0 stop" pass
- 10 real AI drafts for Breakout plans with prices and no signal, run on staging, contain neither problem; the results are in the QA evidence log of the cycle that does the work

---

### ST-74 — Say an in-grace stop is held by rule, not "not recalculated since entry"
**Source:** BLG-AI-56
**S2:** S2-74
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Rule on the wording for an in-grace stop, for example "initial stop, held during the grace period (6 days left)"
- Use it in the briefing and chat context and in the app-written stop note, and make the stop-time check accept it
- Keep the present wording for a stop with no recalculation time after grace
- Update `ai_endpoints.md`
**Acceptance Criteria:**
- The wording ruling is recorded before the code change
- Tests show the new wording in the briefing context, the chat context and the app note for an in-grace position, and the present wording after grace, for UK and US
- Tests show that an answer using the new wording gets no extra stop-time note
- On staging, a briefing that mentions an in-grace position's stop does not call it stale or overdue

---

### ST-75 — Rotate the Alpaca key and bring the paper trading key into the key documents
**Source:** BLG-SEC-56
**S2:** S2-75
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1. The owner creates and revokes the keys.
**Scope:**
- The owner rotates the main Alpaca key with `docs/ops/alpaca_key_rotation_policy.md`, and checks the key list and access in the Alpaca account and the bot settings in @BotFather (Human-Delegation)
- The owner says whether the paper key is set on Render, production and staging. If it is, rotate it too
- Add the paper key pair to the register, the credential inventory, the credential policy and the audit schedule, marked as set or not in use
- Correct the main key's scope, the Telegram token's storage, and the last rotation dates in `credential_policy.md` §1
- Add a test that fails when the backend reads a key, token or secret that the register does not list
**Acceptance Criteria:**
- The new key's rotation date and next due date (12 months later) are in all five interval documents, and prices load in production after the old key is revoked, recorded in the executing cycle's QA evidence log
- The paper key pair is in the register with its state on Render, as told by the owner
- The two "part done" rows of the 2026-12-30 audit are completed
- The test fails when a new, unlisted key name is read by the backend, checked by mutation

---

### ST-76 — Stop a Playwright shard after 10 failures
**Source:** BLG-OPS-251
**S2:** S2-76
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Set a limit of 10 failures per shard in CI
- Say in the job log when a shard stopped early, because later failures are then not shown
**Acceptance Criteria:**
- A test branch with a deliberate, widespread failure finishes the browser suite in under 8 minutes and still fails the check; the run ID is recorded in the QA evidence log of the cycle that executes this item
- The log of a shard that stopped early says so
- A passing run executes the same number of tests as before the change

---

### ST-77 — Bring pull-request runs of the backend tests back under 5 minutes
**Source:** BLG-OPS-255
**S2:** S2-77
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Raised from 0.5d: 10 consecutive timed runs.
**Scope:**
- Refresh `tests/part-durations.json` so the three parts take similar times
- Find out why jobs wait for a runner, for example how many jobs one pull-request push starts at once, and reduce it
- Do not raise the limit in `docs/ops/ci_pipeline_baseline.md` §8.2
**Acceptance Criteria:**
- Fewer than 3 of 10 consecutive successful pull-request runs of `ci-tests.yml` take over 300s, recorded with run IDs in the executing cycle's QA evidence log
- The slowest part's test step is within 20% of the mean on 3 runs
- No test is dropped: the collected count is the same before and after

---

### ST-78 — Run the stop health check after each deploy again
**Source:** BLG-OPS-254
**S2:** S2-78
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Trigger the check on "Deploy front end"
- Test that every workflow name in a `workflow_run` trigger matches a real workflow
- Retry a 429 during the wake-up, as a timeout or a 502 is retried now
**Acceptance Criteria:**
- The new test fails on the old workflow name and passes on the new one
- A test shows that a 429 during the wake-up is retried
- After the merge, one run started by a deploy finishes on `main`; its run ID is in the QA evidence log of the cycle that does the work

---

## EPIC-06 — Test Coverage and Reliability

**Maps to:** S2-79 – S2-97
**Owner:** QA & Testing Owner; Director of Quality
**Description:** Run the overdue quarterly re-run on corrected seed data, bring the mocks in line with the API, make skipped and failing checks count, and merge overlapping scans.
**Estimated days:** 10.45

---

### ST-79 — Give the chart test-data seeds UK prices in pounds
**Source:** BLG-QA-283
**S2:** S2-79
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Before ST-81 (`BLG-QA-302`), which re-seeds staging.
**UI-facing:** No
**Scope:**
- Convert the seeds' UK prices to pounds (or pass an explicit stop and ATR in the same units)
- Add a one-off cleanup of bare-ticker `[SEED]` rows to `seed-preview.yml`, or document that a reset is needed
**Acceptance Criteria:**
- A fresh chart seed fills all 7 R-multiple buckets with the R values its docstring lists
- A preview database seeded before v9.18 ends with `.L` tickers after the workflow runs, or the runbook says to reset it

---

### ST-80 — Seed staging with fee rates as fractions, not percentages
**Source:** BLG-QA-303
**S2:** S2-80
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Before ST-81 (`BLG-QA-302`), which re-seeds staging.
**UI-facing:** No
**Scope:**
- Correct both rates in the two seed files
- Correct the staging settings row, through the Settings page
- Production needs no change: a read-only query on 2026-12-30 showed 0.0015 and 0.005
**Acceptance Criteria:**
- Both seed files give `fx_fee_rate` 0.0015 and `stamp_duty_rate` 0.005
- A US test buy on staging shows an FX fee of 0.15% of its value

---

### ST-81 — Run the overdue quarterly Playwright and staging re-run
**Source:** BLG-QA-302
**S2:** S2-81
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1.0d
**Owner:** Director of Quality
**Sequencing:** After ST-79 (`BLG-QA-283`) and ST-80 (`BLG-QA-303`).
**UI-facing:** No
**Note:** §1.4c step 1. Raised from 0.5d: a full suite re-run plus a staging reset.
**Scope:**
- Part 1: run `playwright.yml` on `main` by hand and record the result
- Part 2: the user approves the reset at the time, because it wipes the staging data; then run `reset-and-seed-staging.yml`
- Check the seeded tables with read-only queries, each approved by the user first
- Record both parts in the procedure's Run Log and set the next due date in every place the procedure states it
- Fix or file any real failure found
**Acceptance Criteria:**
- The Run Log has a dated entry for each part, with the run links, the result, and the checked row counts against the counts the workflow reports
- The user's approval of the staging reset is recorded before the run, in the executing cycle's QA evidence log
- Every "Next scheduled run" line in the procedure gives the same new date, three months after the run
- Each real failure is fixed or has a backlog item

---

### ST-82 — Make Phase B tests refuse a database that is not the CI or a local throwaway one
**Source:** BLG-QA-284
**S2:** S2-82
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- One shared guard for Phase B tests: run only when the host is `localhost`/`127.0.0.1` or an explicit CI-only flag is set, and skip otherwise
**Acceptance Criteria:**
- With a non-localhost `DATABASE_URL` and no CI flag, every Phase B test skips
- CI Phase B still runs them

---

### ST-83 — Stop `test_replay_router.py` breaking later tests when it imports the app first
**Source:** BLG-QA-304
**S2:** S2-83
**Priority:** P3
**Effort:** S (1-3h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Make the import leave the stubbed app in place whatever the order
- Check every other test file that uses `real_database_imports()` for the same effect
**Acceptance Criteria:**
- `pytest tests/test_replay_router.py tests/test_reports_integration.py` passes
- Each other test file that uses `real_database_imports()` passes when run directly before `tests/test_reports_integration.py`

---

### ST-84 — Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly
**Source:** BLG-QA-298
**S2:** S2-84
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Infrastructure & Operations Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Give Phase B full git history, gitleaks (`scripts/install_gitleaks.sh`), `age` and `BACKUP_TEST_DATABASE_URL`, or run these tests in a separate job
- The parity tests compare with the strategy engine as of v9.0: decide whether they stay once the engine's rules change
- Fail Phase B when a test skips that is not on a short list with reasons
**Acceptance Criteria:**
- The 11 tests run and pass in CI, with the run ID recorded
- A seeded unexpected skip fails CI

---

### ST-85 — Make a failing Jest check block a merge
**Source:** BLG-QA-305
**S2:** S2-85
**Priority:** P3
**Effort:** S (1-3h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner; Infrastructure & Operations Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** The owner adds the required check in the GitHub settings.
**Scope:**
- Make the workflow report a result on every pull request, skipping the tests when no relevant path changed
- Ask the repository owner to add the check to the required list for `main`
**Acceptance Criteria:**
- A pull request that changes no frontend path shows the check as passed or skipped and can merge
- A pull request with a failing Jest test cannot merge

---

### ST-86 — Give src unit tests a Jest override in eslint.config.mjs
**Source:** BLG-QA-280
**S2:** S2-86
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner; Product Owner (eslint.config.mjs is protected)
**Sequencing:** Independent.
**UI-facing:** No
**Note:** `eslint.config.mjs` is a protected file: the edit needs Product Owner sign-off.
**Scope:**
- Add an override for `src/**/*.test.js` and `src/test-utils/**` with Jest globals and comments allowed, as the Playwright block already does for `tests/e2e`
- Product Owner sign-off for the protected file
**Acceptance Criteria:**
- `npx eslint src/lib/*.test.js src/test-utils/` reports no `no-undef` or comment errors
- Non-test `src/` files keep their current rules

---

### ST-87 — Make the ESLint feedback hook's findings reach the agent
**Source:** BLG-QA-278
**S2:** S2-87
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Return the findings in a form the agent sees (for example `hookSpecificOutput.additionalContext`, or `decision: "block"` with the reason). Check with a hand-run Write that the text arrives
- Decide with the Product Owner whether the `no-comments` rule should report on files that already carry comments, since every existing `src/` file does; otherwise the feedback will be noise
- Key the attempt counter by session, or drop it
**Acceptance Criteria:**
- Writing a `src/` file with an ESLint error shows the error to the agent in the same turn
- Writing a clean file shows nothing
- The `no-comments` decision is recorded in the hook or in `eslint.config.mjs`

---

### ST-88 — Fix the stale mutmut pilot sizing test so the pilot can run
**Source:** BLG-QA-282
**S2:** S2-88
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Check the expected value against the fees-inside-allocation rule and the canonical `size_batch` tests in `tests/`
- Fix the pilot test's expectation, or the code if the pilot is right
**Acceptance Criteria:**
- `cd backend && python3 -m pytest mutmut_pilot_tests/test_pilot.py` passes
- A clean `cd backend && python3 -m mutmut run` gets past stats collection

---

### ST-89 — Replace the source-text checks for split suppression with behavioural tests
**Source:** BLG-QA-277
**S2:** S2-89
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Test `evaluate_alerts()` with a fake cursor returning a position whose stop is within the threshold and whose split is pending
- Test `generate_rebalance_exit_signals()` on a month-end day with a pending-split position outside the top 5
**Acceptance Criteria:**
- With a pending split, no `stop_loss_approach` notification is inserted; without it, one is (test)
- With a pending split, no rebalance exit signal is created; without it, one is (test)

---

### ST-90 — Move the ST-35 QA evidence sample fixture out of the cycle folder
**Source:** BLG-QA-292
**S2:** S2-90
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Move the file to `tests/fixtures/qa_evidence_sample_log.md` (`git mv`).
- Repoint `SAMPLE` in `tests/test_qa_evidence_template.py`.
- Do not register a one-off fixture in §13.
**Acceptance Criteria:**
- The fixture lives under `tests/fixtures/`, and no copy remains in `claude/cycles/`.
- `tests/test_qa_evidence_template.py` reads it from the new path and passes (`backend/.venv/bin/python3 -m pytest tests/test_qa_evidence_template.py`).
- `grep -rn "claude/cycles" tests/` shows no test reading a file under `claude/cycles/` as a fixture; the evidence goes in the QA evidence log of the cycle that executes this item.

---

### ST-91 — Turn on the JavaScript bundle budget check now that the route split has landed
**Source:** BLG-QA-286
**S2:** S2-91
**Priority:** P3
**Effort:** XS (<1 hour)
**Planning estimate:** 0.15d
**Owner:** Director of Quality; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Run `check_bundle_size.py --enforce` in `lighthouse-ci.yml` for the §3.3 bundle measures (main ≤ 200 KB, app chunk ≤ 80 KB, JS one route loads ≤ 450 KB); Lighthouse lab values stay report-only unless the Director of Quality decides otherwise
- Update `performance_budget.md` §Report only to say which measures now fail the PR
**Acceptance Criteria:**
- A PR whose main bundle is over 200 KB gzip fails the Lighthouse CI bundle step (shown with a deliberate over-budget test build or a unit test of the enforce path in `tests/test_check_bundle_size.py`)
- `main` passes the enforced check
- `performance_budget.md` records the change and its date

---

### ST-92 — Stop the dark Positions table accessibility test failing on its first try
**Source:** BLG-QA-299
**S2:** S2-92
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Find out which of the two it is. If the pop-up can stay open once focus has moved on, fix the page; otherwise wait for it to close before the check
**Acceptance Criteria:**
- 20 repeats of the test pass with no retry

---

### ST-93 — Add dark-theme axe scans of the populated Positions card and table views
**Source:** BLG-QA-288
**S2:** S2-93
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Head of UX & Design
**Sequencing:** Before ST-97 (`BLG-QA-301`).
**UI-facing:** No
**Scope:**
- Add `PositionsPopulated:dark` and `PositionsPopulatedTable:dark`, using the same populated fixtures as the light scans plus a frozen stop and a pending split
- Add both to `STRICT_INCOMPLETE_CONTRAST`
- Fix any node they find, or file it
**Acceptance Criteria:**
- Both scans exist, are in `STRICT_INCOMPLETE_CONTRAST` and pass in CI
- Every page-content node measured below 4.5:1 is fixed or has a filed item

---

### ST-94 — Share one set of position-state fixtures across the Positions and Dashboard tests
**Source:** BLG-QA-295
**S2:** S2-94
**Priority:** P3
**Effort:** S (~1d)
**Planning estimate:** 1.0d
**Owner:** QA & Testing Owner
**Sequencing:** Before ST-95 (`BLG-QA-297`): move the fixtures first, then correct them once.
**UI-facing:** No
**Scope:**
- One shared e2e fixture module with one position per state, and a staging seed script for the same set; move the Positions and Dashboard specs onto it
**Acceptance Criteria:**
- The module exists and at least the Positions and Dashboard specs use it; CI passes

---

### ST-95 — Correct the Playwright mocks that do not match the API
**Source:** BLG-QA-297
**S2:** S2-95
**Priority:** P3
**Effort:** M (~1–2 days)
**Planning estimate:** 2.5d
**Owner:** QA & Testing Owner
**Sequencing:** After ST-94 (`BLG-QA-295`) and ST-105 (`BLG-SPEC-252`) (EPIC-07), so mocks are corrected against a correct `openapi.yaml`.
**UI-facing:** No
**Note:** Raised from 1.5d: 212 known mismatch entries.
**Scope:**
- Work through the entries tagged with this ID, correcting each mock and deleting its entry
- Error bodies: some routes really return FastAPI's `{detail}`. For those, correct `openapi.yaml` instead
- If a corrected mock makes a test fail, find out whether the page is wrong before changing the test
**Acceptance Criteria:**
- No entry in `mock-schema-known-mismatches.json` carries this ID
- The mock check passes in CI
- Each page defect found on the way is fixed or filed

---

### ST-96 — Regenerate the out-of-date visual baselines and decide whether they block a merge
**Source:** BLG-QA-296
**S2:** S2-96
**Priority:** P3
**Effort:** S (half a day)
**Planning estimate:** 0.25d
**Owner:** QA & Testing Owner; Director of Quality
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Counted at its remainder. v9.22 regenerated the baselines on the CI runner (2026-12-30).
**Scope:**
- *(done)* Baselines were regenerated on the CI runner on 2026-12-30; confirm none was skipped within tolerance
- Decide whether the baselines block a merge or are advisory, and make the config and its comments match
- Decide whether 2% is the right tolerance
**Acceptance Criteria:**
- Every baseline shows the current product name and navigation
- The baselines run either in the blocking shards or in the advisory job, as decided, and not in both

---

### ST-97 — Review the Playwright suite and merge the overlapping scans
**Source:** BLG-QA-301
**S2:** S2-97
**Priority:** P3
**Effort:** M (~1–2 days)
**Planning estimate:** 1.5d
**Owner:** QA & Testing Owner
**Sequencing:** Last in the EPIC, after ST-93 (`BLG-QA-288`), ST-94 (`BLG-QA-295`) and ST-95 (`BLG-QA-297`).
**UI-facing:** No
**Scope:**
- Give every spec file a keep, merge or remove verdict, with the canonical spec section it protects
- Merge the overlapping accessibility and contrast scans
- Replace class-name colour checks with checks of the displayed colour where the colour matters
**Acceptance Criteria:**
- The verdict list covers every file in `tests/e2e/`, and the Product Owner has approved it before any test is removed
- Every page and theme scanned for accessibility before the change is still scanned after it
- The total test time before and after is recorded in the QA evidence log of the cycle that executes this item

---

## EPIC-07 — Governance Process and Specifications

**Maps to:** S2-98 – S2-108
**Owner:** Head of Specs Team; PMO Lead; API Contracts & Documentation Owner
**Description:** Rewrite the release seating method as one rule, open an issue for every recurring duty, settle the open rebalance rules, and bring the API and data model documents up to what the code does.
**Estimated days:** 7.70

---

### ST-98 — Review the release seating method (Release Planning §1.4c) as one rule
**Source:** BLG-GOV-454
**S2:** S2-98
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team; PMO Lead; Product Owner
**Sequencing:** First in the EPIC: it rewrites the section the next stories edit.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Review §1.4c and its appendix wording as one method, and rewrite it if the review calls for it (CLAUDE.md §6 checklist)
- Put the build-share floor question to the Product Owner
**Acceptance Criteria:**
- Steps 0 to 2 are one ordered table, each with its reason and the patch it came from
- The already-met check is stated once and applies to every step
- *(restated)* The Product Owner's decision on a build-share floor is recorded with its date in `release_planning_prompt.md` §1.4c
- A dry run on the v9.22 pool seats the same items, or each difference is explained in the QA evidence log of the cycle that executes this item

---

### ST-99 — Make Release Planning check how long ago the last scheduled rebalance ran
**Source:** BLG-GOV-443
**S2:** S2-99
**Priority:** P3
**Effort:** XS (~0.25d)
**Planning estimate:** 0.25d
**Owner:** PMO Lead
**Sequencing:** After ST-98 (`BLG-GOV-454`). Shares one version bump of `release_planning_prompt.md` with it.
**UI-facing:** No
**Scope:**
- `release_planning_prompt.md` §-1.2: if no scheduled rebalance has run since the last two releases were planned, stop and ask the Product Owner for a dated reason to continue (CLAUDE.md §6 checklist)
**Acceptance Criteria:**
- §-1.2 carries the check, and it reads `last_scheduled_rebalance_utc`

---

### ST-100 — Say whether one U-item counts toward both mandatory pull-forwards
**Source:** BLG-GOV-442
**S2:** S2-100
**Priority:** P3
**Effort:** XS (~0.25d)
**Planning estimate:** 0.25d
**Owner:** Head of Specs Team
**Sequencing:** After ST-98 (`BLG-GOV-454`). Shares its version bumps.
**UI-facing:** No
**Scope:**
- `roadmap_prompt.md` STEP 2.4 and 7.1, and Release Planning's scope check: the requirements overlap and the larger count governs (CLAUDE.md §6 checklist)
**Acceptance Criteria:**
- Both prompts state the overlap rule

---

### ST-101 — Read §7.2's role-share ceiling from the split-credit tally
**Source:** BLG-GOV-441
**S2:** S2-101
**Priority:** P3
**Effort:** XS (~0.25d)
**Planning estimate:** 0.25d
**Owner:** Director of HR; PMO Lead
**Sequencing:** With ST-100 (`BLG-GOV-442`): one bump of `roadmap_prompt.md`.
**UI-facing:** No
**Scope:**
- `roadmap_prompt.md` §7.2: the 40% ceiling reads the split-credit share; raw tally stays as context (CLAUDE.md §6 checklist)
**Acceptance Criteria:**
- §7.2 names split-credit as the ceiling's reading, and the next rebalance records it

---

### ST-102 — Open an issue for every recurring duty when it falls due
**Source:** BLG-OPS-252
**S2:** S2-102
**Priority:** P2
**Effort:** M (~1–2d)
**Planning estimate:** 1.5d
**Owner:** Infrastructure & Operations Owner; Head of Specs Team
**Sequencing:** After ST-99 (`BLG-GOV-443`): it also edits `release_planning_prompt.md`.
**UI-facing:** No
**Note:** §1.4c step 1.
**Scope:**
- Search the documents for every recurring duty and put them in one list: name, owner, interval, last done, next due, and the document with the steps. The known ones include the API key audit and rotations, the AI usage review (due 2027-01-03), the AI output sample, the AI chat self-audit, hosting cost, dependency upgrades, log retention review, and the Playwright and staging re-run
- A daily workflow opens one GitHub issue for each duty that falls due, with the owner and the steps; it never opens a second for the same due date
- An issue closed without the new last-done date in the list is reopened
- A Telegram message when a duty is overdue
- Release Planning must put every due issue in the release, or record the Product Owner's decision to defer it with a new date (a governed prompt change, with its §6 steps)
- Move the two existing reminder workflows onto the list, or record why one stays separate
- A check that fails when a document sets a recurring duty that is not in the list
**Acceptance Criteria:**
- Tests show: a duty due today opens one issue; a second run opens none; closing without a recorded date reopens it; recording the date moves the next due date on
- An overdue duty sends one Telegram message, shown by a test and one live test run recorded in the executing cycle's QA evidence log
- Every recurring duty found in the documents is in the list with an owner and a last-done date, or "never"
- The list or the workflow cannot be read: the run fails and never reports that nothing is due
- Release Planning's prompt names the step, and `OPERATIONAL_GUIDE.md` matches

---

### ST-103 — Name the defect table and the evidence-log check in the governance prompts
**Source:** BLG-GOV-453
**S2:** S2-103
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Add the table to STEP 6 of `post_ship_closure.md`
- Add the evidence-log rule to §9.2 of `execution_prompt.md` and to its appendix where the script is described
- Follow the governance file edit checklist (`CLAUDE.md` §6)
**Acceptance Criteria:**
- STEP 6 tells the engine to add the release's row to Accepted Defects per Release
- §9.2 names the evidence-log rule and what makes a log pass

---

### ST-104 — Settle leftover GitHub issues at release close, and report a failed issue close
**Source:** BLG-GOV-448
**S2:** S2-104
**Priority:** P3
**Effort:** S (<0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- `governance_sync.yml`: fail the run when closing an issue fails and the issue is still open; an issue that is already closed is not a failure
- `post_ship_closure.md`: list the issues still open with the release's label and settle each one: completed for a finished story; not planned, with a comment naming the backlog item, for a returned one
- Look once for open issues from earlier releases
**Acceptance Criteria:**
- A test shows that a failed close fails the run, and that an already-closed issue does not
- The next closure record lists the release's open issues and what was done with each, or says there were none
- If the issue list cannot be read, the step says so and does not report a pass

---

### ST-105 — Bring openapi.yaml response schemas up to what the API returns
**Source:** BLG-SPEC-252
**S2:** S2-105
**Priority:** P3
**Effort:** M (~1–2 days)
**Planning estimate:** 1.5d
**Owner:** API Contracts & Documentation Owner; Head of Specs Team
**Sequencing:** Before ST-95 (`BLG-QA-297`) (EPIC-06).
**UI-facing:** No
**Scope:**
- For each entry tagged with this ID, compare with the backend code and the API contract, then correct `openapi.yaml` and, if needed, the contract
- Where the backend does not return the field, move the entry to `BLG-QA-297` and correct the mock
**Acceptance Criteria:**
- No entry in `mock-schema-known-mismatches.json` carries this ID
- The mock check and the OpenAPI drift check pass in CI
- `openapi.yaml`'s version is bumped

---

### ST-106 — Extend check_data_model_drift.py's column checks beyond the five "Table" sections
**Source:** BLG-SPEC-248
**S2:** S2-106
**Priority:** P3
**Effort:** M (~1–2d)
**Planning estimate:** 2.5d
**Owner:** Data Model & Domain Schema Owner; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Raise carried from v9.21 and v9.22.
**Scope:**
- Parse the Fields tables wherever they appear (or a declared table list), and report which live tables have no documented Fields table
- Triage the first run's new findings
**Acceptance Criteria:**
- The detector reports column and nullability drift for every table with a Fields table in `data_model.md`, and lists live tables with none (pytest)
- A staging run's findings are triaged and recorded in the executing cycle's QA evidence log

---

### ST-107 — Correct the currency of `initial_stop` in the positions contract
**Source:** BLG-SPEC-254
**S2:** S2-107
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** API Contracts & Documentation Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Correct the `initial_stop` row in `position_endpoints.md` and add a version row
- Check that the currency given for the other stop and price fields in that table matches `get_positions_with_prices()`
**Acceptance Criteria:**
- The row says native currency: USD for US, GBP for UK
- Each stop and price field in the table states the currency the code returns, with the check recorded in the QA evidence log of the cycle that executes the item

---

### ST-108 — Close the out-of-date DEV-01 news panel record in `screener_results.md`
**Source:** BLG-SPEC-255
**S2:** S2-108
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent.
**UI-facing:** No
**Note:** §1.4c step 1d (closure §6 row 8). Filed this run.
**Scope:**
- Compare the built panel with §9 News Panel
- If it matches, mark the `DEV-01` row Resolved, with the release, story and date; if not, reword the row to the gap that is left and file it
**Acceptance Criteria:**
- The `DEV-01` row says Resolved with its evidence, or names the remaining gap and its `BLG-xx` item
- `Specs_Index.md` and `screener_results.md` agree

---
