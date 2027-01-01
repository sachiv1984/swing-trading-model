# Frontend Specification — Dashboard Homepage

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Canonical Specification (Class 1)
**Status:** Canonical
**Version:** 4.26
**Last Updated:** 2026-12-31 (v9.23 design gate — portfolio value line; New Signals card; Earnings card unknown lookups; no UK earnings; in-grace stop wording); prior — 2026-12-30 (ST-37, EPIC-02, v9.22 — §1A: the Earnings Alert card opens Positions); prior — 2026-12-30 (ST-05, EPIC-01, v9.22, PR #2641 review — the STOP REACHED pill is `#C2410C`); prior history retained — see prior entries in version control
**Design Source (v4.23 additions):** docs/design/2026-12-29__release-v9.22/today-list-copy/decision_record.md, docs/design/2026-12-29__release-v9.22/colour-and-labels/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Release:** v8.8
**EPIC:** EPIC-03
**Design Source (v4.0):** docs/design/2026-11-03__release-v9.15/site-structure-phase1/decision_record.md §2.2 (ST-09)
**Design Source (v3.10):** docs/design/2026-10-29__release-v9.14/market-regime-unknown/decision_record.md (ST-03), docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md (ST-04/ST-05), docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md (ST-08)
**Design Source (v3.8):** docs/design/2026-10-08__release-v9.11/risk-price-integrity/decision_record.md (ST-10 stale-price sub-line); `design_system.md` §Consistency Rules → Number and Currency Formatting (v1.21) for ST-15 — pre-existing canonical rule, no new design artefact
**Design Source (v3.6):** `design_system.md` §Consistency Rules → Number and Currency Formatting (v1.21) — pre-existing canonical rule ("zero renders unsigned in the neutral tone"); no new design artefact authored, applied to a second element (icon badge) within an already-conforming component (the card's own P&L value text already used the same three-way logic)
**Design Source (v3.5):** docs/design/2026-09-14__release-v9.4/ai-advisory-disclosure-badge/decision_record.md (BLG-AI-05)
**Design Source (v3.4):** docs/design/2026-09-03__release-v9.1/dashboardhome-ai-advisory-badge-contrast/decision_record.md (BLG-FE-165)
**Design Source (v3.3):** docs/design/2026-08-14__release-v8.8/whats-new-user-benefit-copy/decision_record.md (BLG-FE-161)
**Design Source (v3.2):** docs/design/2026-07-24__release-v7.8/whats-new-panel/ux_spec.md (BLG-FE-128)
**Design Source (v3.1):** docs/design/2026-07-15__release-v7.2/dashboard-briefing-hierarchy/ux_spec.md (BLG-FE-111)
**Design Source (v3.0):** docs/design/2026-07-15__release-v7.2/dashboard-empty-states/ux_spec.md (BLG-FE-110)
**Design Source (v2.8):** docs/design/2026-07-12__release-v7.0/heading-light-theme-contrast/decision_record.md (BLG-FE-95 remediation)
**Design Source (v2.6):** docs/design/2026-07-06__release-v6.7/secondary-text-contrast/ux_spec.md (BLG-FE-88 remediation)
**Design Source (v2.5):** docs/specs/qa/ai_disclaimer_visibility_assessment.md (BLG-UX-01 remediation)
**Design Source (v2.4):** docs/design/2026-06-26__release-v6.3/morning-briefing-progressive-disclosure/ux_spec.md
**Design Source (v2.3):** docs/design/2026-06-24__release-v6.2/ai-daily-briefing-card/ux_spec.md
**Design Source (v2.2):** docs/design/2026-06-22__release-v6.1/gate-proximity-indicator/ux_spec.md
**Design Source (v2.1):** docs/design/2026-06-19__release-v6.0/morning-briefing/ux_spec.md
**Design Source (v2.0):** docs/design/2026-03-06__release-v1.9/dashboard-home/ux_spec.md
**Confirmed by:** Head of Specs Team — 2026-07-24

---

## 1. Purpose & User Goals

The Dashboard Homepage is the primary entry point for daily use. It provides an at-a-glance session summary across five key data categories (v4.0: led by the Today list, §1B, with Card 4 merged into it), enabling the user to understand their current position, risk, and market status in a single view.

**Route:** `/` (root / home)

**v4.0:** the page leads with the Today list (§1B): the decisions due today, in a fixed order, each linking to where the user acts. The status summary follows below it.

Users should immediately see:
- What needs attention today: the market regime, exits due, grace periods ending, stops moved and new signals (§1B)
- How many positions are open and in what states
- Current portfolio heat level (risk exposure)
- How many positions are in grace period and when the next expires
- Current market regime signals and today’s signal count
- Recent trade activity (closes, opens, stop updates)

---

## 1B. Today List

*Added v4.0 (ST-09, EPIC-02, v9.15, BLG-SPEC-215). Design brief: `docs/design/2026-11-03__release-v9.15/site-structure-phase1/decision_record.md` §2.2. Built by `BLG-FE-254` (v9.16); until then `DashboardHome.js` keeps the v3.11 layout, which is planned work, not a deviation.*

The first thing on the page, directly under the page title: what needs the user's attention today, in a fixed order, each item linking to the place where the user acts on it. Nothing on the list executes anything.

### Groups and order

The list has seven groups, always in this order *(v4.9: Split to confirm added as group 2, ST-32; v4.16: Month-end rebalance added as group 4, design source `docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md` §5)*. Within a group, the item order is fixed by the rule in the table. The rules are mechanical (strategy reason, alphabet, screener order); none ranks or scores an item.

| Order | Group | Data source | Item | Item order | Link |
|-------|-------|-------------|------|------------|------|
| 1 | **Market regime** | `GET /market/status` (as Card 4 today) | One row per market: "US (SPY)" and "UK (FTSE)", with the regime badge RISK-ON ✓, RISK-OFF ✗ or UNKNOWN ? (the v3.10 unknown state, its accessible description and tooltip unchanged) | US, then UK | Row links to `/Signals` |
| 2 | **Split to confirm** *(v4.9, ST-32, BLG-BE-231)* | `GET /positions`: open positions with `split_pending` not null (the shared `isSplitPending`, `src/lib/exitCondition.js`) | Ticker · "{ratio_label} split on {effective_date} — stop paused" · "Review split" link. `effective_date` reads `d MMM yyyy` (e.g. "14 Dec 2026"), as Positions shows it (v4.14, Head of UX & Design ruling 2026-12-14) | A–Z by ticker | "Review split" → `/Positions?split={position_id}` (`positions.md` §Split Deep Link), `aria-label="Review split for {TICKER}"`, `data-testid="today-split-{ticker}"` |
| 3 | **Exits due** | `GET /positions`, filtered by the shared `getExitCondition` predicate (`positions.md` §Exit Dialog Pre-Selection and Deep Link): a post-grace stop breach or `risk_off_exit` | Ticker · reason pill ("RISK OFF" `#1E40AF` or "STOP REACHED" `#C2410C`, existing pills) · "Review exit" link | Risk-off first, then stop reached (the predicate's own precedence); A–Z by ticker within each | "Review exit" → `/Positions?exit={position_id}`, `aria-label="Review exit for {TICKER}"` |
| 4 | **Month-end rebalance** *(v4.16)* | `GET /positions`: open positions for which `isOutsideRanking` holds (`positions.md` §Month-End Ranking) with `trading_days_to_rebalance ≤ 2` and a non-null ranking | One row: "Month-end rebalance on {d MMM}: {N} holding{s} outside the ranking". When the counted holdings' `next_rebalance_date` values differ: "on {d MMM} (UK) and {d MMM} (US)". When `ranking_run_date` is before the previous trading day, " (ranking from {d MMM})" is added | One row | Row links to `/Positions`; its accessible name is its visible text *(v4.17)*, `data-testid="today-item-rebalance"` |
| 5 | **Grace ends today** | `GET /positions`: open positions in grace with `grace_days_remaining = 1` (Day 10 of 10, `positions.md` §Grace Period Alert Zone day convention) | Ticker · "Grace ends today — the trailing stop applies from the next session" | A–Z by ticker | Row links to `/Positions?position={position_id}` |
| 6 | **Stops moved** | `GET /positions` field `stop_last_moved_date` and `previous_stop` (read-only). Listed when the date (UTC) is today or the previous weekday, `previous_stop` is set and the current stop is above it *(v4.23, ST-12)* | Ticker · "Stop moved from {previous} to {current}" in the position's native currency | A–Z by ticker | Row links to `/Positions?position={position_id}` |
| 7 | **New signals** | `GET /signals`, today's rows by the same filter Card 4 uses today: `signal_date` equals the user's local date, or `created_date` starts with it (`SignalStatusCard.js`). Every status counts, as in Card 4's count | Ticker · market · "Research" link · "Plan this" link (v4.4, `new` and `watchlisted` only) | The order the screener produced them (`signal_date DESC, rank ASC`, the API's order). The rank number is not shown | "Research" → `/research/{ticker}`, `aria-label="Research {TICKER}"`. "Plan this" → `/TradePlan?ticker={ticker}&market={market}&entry_price={current_price}&signal_id={id}` (`entry_price` omitted when null), `aria-label="Plan this: {TICKER}"`, `data-testid="today-plan-{ticker}"` — the `signals.md` §"Plan this" Action route |

- **Caps:** groups 2, 3 and 5–7 show at most 5 items (group 4 has one row). Overflow shows a "+N more" link: Split to confirm, Exits due, Grace ends today and Stops moved → `/Positions`; New signals → `/Signals`.
- **Split to confirm (v4.9, ST-32):** design source `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.3. A position with a pending split never appears in Exits due: `getExitCondition` returns no condition while a split is pending. The group shows the detected split and that the stop is paused; it recommends no action (§13.1, §13.2; no §13 clause names stock splits).
- **Exits due sub-line:** under the Exits due group header, the v9.10 muted sub-line stays: "These positions meet a strategy exit condition. Nothing is exited automatically."
- **Links are router-relative:** routes in this section omit the HashRouter `/#` prefix (`/Positions?exit={id}` is `/#/Positions?exit={id}` in the address bar), as in §8.
- **Group headers:** the group name and its count, e.g. "Exits due · 2". The Market regime header shows its name only, "Market regime", with no count: its rows are the two markets, not items due. *(v4.16)* The Month-end rebalance header is also its name only: its one row carries the count. A group with no items is not shown, except Market regime, which always shows.
- **"Stop changes due" in the brief (clarification, Product Owner ruling 2026-11-04):** the app has no manual stop change (`positions.md` §Trail Stop Action, ruling `ESC-EXEC-20261013-06`), so the brief's "stop changes due" is met by two display-only groups: **Grace ends today** (a stop starts being enforced at the next session; existing data) and **Stops moved** (stops the nightly job raised; needs `BLG-BE-205`). Neither offers a stop action.
- **Stops moved, why it is here** *(v4.23, ST-12, BLG-SPEC-238)*: the strategy raises stops automatically (`strategy_rules.md` §7.1). A raise is recorded by either recompute path: `GET /positions/analyze` (page loads and the 16:00 UTC daily snapshot) or the nightly job (22:30 UTC, Monday to Friday). The group shows recent raises; it offers no stop action.
- **Window (Stops moved)** *(v4.23, ST-12)*: `GET /positions` returns `stop_last_moved_date` (UTC) and `previous_stop`, and no run date. A row shows when the date is today or the previous weekday, so the window always covers the last run: on a Saturday, Sunday or Monday it still includes Friday. When one UTC day has several raises, `previous_stop` is the stop before that day's first one. On a weekday afternoon the group can hold both the previous weekday's and today's moves.

### Quiet day

When groups 2–7 are all empty, the list collapses to one line under its title:

"Nothing due today · US {RISK-ON ✓ | RISK-OFF ✗ | UNKNOWN ?} · UK {…}"

The regime badges keep their colours and the unknown badge keeps its accessible description. No empty-state box, icon or illustration.

### States

| State | Rendering |
|-------|-----------|
| Loading | Each group shows one single-line skeleton row until its own source resolves; groups whose source has resolved render at once. No spinner. Before any source resolves, that is one skeleton row per group. |
| Ready | Groups per the table above, or the quiet-day line |
| One source fails | That group shows one muted line, "Couldn't load {group name}." with a "Retry" text button that refetches that source only. Other groups render normally. A failed `GET /positions` affects Split to confirm, Exits due, Month-end rebalance *(v4.16)*, Grace ends today and Stops moved; a failed `GET /signals` affects New signals; a failed `GET /market/status` shows the Market regime group's error line. The quiet-day line is never shown while any source has failed. |
| All sources fail | One line, "Today's list is unavailable." with "Retry" (refetches all three) |

### Container and placement

- Full-width `DashboardCard` styling, title "Due today" (`text-sm font-semibold`), `data-testid="today-list"`. The title is not "Today", because that is the name of the navigation area the Dashboard sits in (`glossary.md` §UI Labels). Each group `data-testid="today-group-{regime|splits|exits|rebalance|grace|stops|signals}"`; each item row `data-testid="today-item-{group}-{ticker or market}"`; the quiet line `data-testid="today-quiet"`.
- Placed directly below the page title and above everything else (§3 Layout).
- On mobile the groups stack in the same order, full width.

### What moves or merges

| Today | v3.11 home | Change |
|-------|------------|--------|
| Market regime | Card 4 Signal Status regime rows | Moves here. Card 4 is removed (its signal count becomes the New signals group count). |
| Exits due | §1A Exit Conditions Met row | Moves here, with the same predicate, pills, link, aria-label and sub-line. The row is removed from the Morning Briefing. **Deliberate change:** rows are ordered risk-off first, then A–Z (the shipped row keeps API order). |
| Grace ends today | Card 3 In Grace Today shows a count and the next expiry date | New group. Card 3 stays as the grace summary. |
| New signals | Card 4 "N new signals today" | Becomes this group. |
| Stops moved | — (Recent Activity's "Stop updated" entry reads a field the API does not send) | New. Recent Activity drops its dead "Stop updated" branch when `BLG-BE-205` ships, so stop moves appear in one place. |

The five Morning Briefing cards, the AI Daily Briefing, Cards 1, 2, 3 and 5, Gate Progress and What's New are unchanged and sit below the list (§3).

### Strategy constraints (§13)

- Display-only: every item is a link to a page; no item executes or confirms an action. *(v4.4, ST-11, BLG-UX-13; Product Owner decision 2026-11-18)* "Plan this" opens the Trade Plan form, which pre-fills on arrival and saves nothing until the user saves, exactly as from Signals (`signals.md` §"Plan this" Action, whose §13 note covers it). It is the same label on every eligible row, not a ranking or a "do this".
- New signals lists signals the screener already produced, in the screener's order. The list adds no ranking, score, highlight or "do this" wording (brief §2.2 constraint), so no separate §13 confirmation is needed. Changing that needs its own §13 confirmation first.
- Exits due reuses the v9.10 Exit Conditions Met copy, already checked. The Grace ends today and Stops moved copy is new, display-only, and covered by TL-20. All list copy must pass `scripts/check_ui_copy_forbidden_phrases.py`.

### Testable acceptance criteria

*For `BLG-FE-254`. Every observable behaviour in this section has a row.*

| ID | Behaviour | Test |
|----|-----------|------|
| TL-01 | The Today list is the first element after the page title | Playwright: `today-list` precedes every other card in DOM order |
| TL-02 | Groups render in the order regime, splits, exits, rebalance, grace, stops, signals (v4.14: splits added; v4.16: rebalance added) | Playwright with all seven populated |
| TL-03 | Market regime always shows US then UK, with RISK-ON/RISK-OFF/UNKNOWN badges; UNKNOWN keeps its accessible description | Playwright with a mocked unknown SPY |
| TL-04 | A regime row links to `/Signals` | Playwright click |
| TL-05 | Exits due lists exactly the positions the `getExitCondition` predicate selects (in-grace breaches excluded) | Playwright: one post-grace breach, one in-grace breach, one risk-off, one healthy → 2 rows |
| TL-06 | Exits due order: risk-off before stop reached, A–Z within each | Playwright with two of each |
| TL-07 | "Review exit" goes to `/Positions?exit={id}` and opens that position's exit dialog; accessible name "Review exit for {TICKER}" | Playwright |
| TL-08 | More than 5 exits: 5 rows and "+N more" → `/Positions` | Playwright with 7 |
| TL-09 | *(v4.23, ST-12)* Stops moved lists positions whose `stop_last_moved_date` (UTC) is today or the previous weekday, with a `previous_stop` below the current stop, "Stop moved from {previous} to {current}" in native currency | Playwright |
| TL-10 | A Stops moved row links to `/Positions?position={id}` | Playwright (after `BLG-BE-205`) |
| TL-11 | New signals lists today's signals in API order with no rank or score text | Playwright: three signals in a given order render in that order; no digit-only rank cell |
| TL-12 | "Research" links to `/research/{ticker}` | Playwright |
| TL-13 | An empty group (other than regime) is not rendered | Playwright with no signals → no `today-group-signals` |
| TL-14 | Quiet day: no pending splits, exits, grace endings, stops or signals → only `today-quiet`, reading exactly "Nothing due today · US {badge} · UK {badge}" with both regime badges | Playwright |
| TL-15 | Loading: each group shows one skeleton row until its source resolves; resolved groups render while others still load; no spinner | Playwright with one delayed response |
| TL-16 | A failed source shows "Couldn't load {group}." with Retry; other groups render; Retry refetches only that source | Playwright: `GET /signals` 500 |
| TL-17 | All sources failing shows "Today's list is unavailable." with Retry | Playwright: all three 500 |
| TL-18 | Card 4 and the Morning Briefing Exit Conditions Met row are gone | Playwright: no `exit-conditions-card`, and no element with the text "Signal Status" |
| TL-19 | Nothing in the list is a button that changes data; every item control is a link | Playwright: no `button` inside `today-list` except Retry |
| TL-20 | List copy passes the forbidden-phrases check | `scripts/check_ui_copy_forbidden_phrases.py` in CI |
| TL-21 | Each group header except Market regime shows the group name and its count, e.g. "Exits due · 2". The Market regime header reads exactly "Market regime" (v4.1) | Playwright |
| TL-22 | Exits due shows the sub-line "These positions meet a strategy exit condition. Nothing is exited automatically." | Playwright |
| TL-23 | Grace ends today lists exactly the open positions in grace with `grace_days_remaining = 1`, A–Z, each linking to `/Positions?position={id}` | Playwright: remaining 1, 2 and null → 1 row |
| TL-24 | More than 5 items in Split to confirm, Grace ends today, Stops moved or New signals: 5 rows and "+N more" (→ `/Positions`, `/Positions`, `/Positions`, `/Signals`) | Playwright with 7 in each (v4.14: splits added) |
| TL-25 | The quiet-day line is not shown while any source has failed | Playwright: `GET /signals` 500, no exits or grace endings → error line, no `today-quiet` |
| TL-26 | A failed `GET /positions` shows error lines for Exits due, Grace ends today and Stops moved; a failed `GET /market/status` shows the regime error line | Playwright |
| TL-27 | Mobile (375px): groups stack full width in the same order | Playwright at 375px |
| TL-28 | With Card 4 removed, Recent Activity spans the full width of its row (§3) | Playwright: Recent Activity card width equals the row width at 1440px |
| TL-29 | New signals uses Card 4's date filter (local `signal_date`, or `created_date` starting with it) and counts every status | Playwright with one signal of each status dated today and one dated yesterday |
| TL-30 | *(v4.4, ST-11)* A New signals row with status `new` or `watchlisted` shows "Plan this", which opens Trade Plan pre-filled with the signal's ticker and market; rows with other statuses show only "Research"; "Plan this" is a link, so TL-19 still holds | Playwright: statuses `new`, `entered`, `watchlisted` → "Plan this" on the first and third; click opens `/TradePlan` with ticker and market filled |
| TL-31 | *(v4.8, ST-17)* A click on a Today list item link (Review exit, a Grace ends today or Stops moved row, Research, Plan this) writes one `due_today_action` event (`POST /digest/events`, `metrics_definitions.md` §Core Loop Metrics) and navigates as before; the regime rows and "+N more" links write nothing. The write is fire-and-forget: it never prevents, delays or changes the navigation, and a failed write shows nothing | Playwright: each of the four links sends exactly one `due_today_action` POST and lands on its target; a regime row and an overflow link send none |
| TL-32 | *(v4.14, ST-32)* Split to confirm lists exactly the open positions with `split_pending`, A–Z, each reading "{TICKER} {ratio_label} split on {d MMM yyyy} — stop paused" with a "Review split" link (accessible name "Review split for {TICKER}") to `/Positions?split={id}`; a pending-split position is not in Exits due | Playwright: two pending (NVDA, AAPL) and one healthy → AAPL then NVDA; a pending split below its stop is not in Exits due |
| TL-33 | *(v4.14, ST-32)* After the split is confirmed (no `split_pending`), the item is gone on the next load | Playwright |
| TL-34 | *(v4.14, ST-32)* "Review split" opens Positions' split dialog for that position (`positions.md` §Split Deep Link) | Playwright |
| TL-35 | *(v4.16)* Month-end rebalance shows "Month-end rebalance on {d MMM}: {N} holding{s} outside the ranking" when at least one outside position has `trading_days_to_rebalance ≤ 2`; not shown at 3 or more | Playwright: mocked rows with 2 → shown; 3 → absent |
| TL-36 | *(v4.16)* Positions where risk-off, a post-grace stop breach or a pending split applies are not counted; an in-grace outside position is | Playwright: four outside rows (risk-off, stop reached, split, in grace) → "1 holding" |
| TL-37 | *(v4.16)* Different market dates read "on {d MMM} (UK) and {d MMM} (US)" | Playwright: UK 28 Aug (0), US 31 Aug (1) |
| TL-38 | *(v4.16)* A ranking older than the previous trading day adds " (ranking from {d MMM})"; `in_top_ranking` null on every row → group absent | Playwright |
| TL-39 | *(v4.16)* The row links to `/Positions` (accessible name: the row's visible text, *v4.17*) and writes one `due_today_action` event | Playwright |
| TL-40 | *(v4.16)* A failed `GET /positions` shows "Couldn't load Month-end rebalance." with the other position groups' error lines | Playwright |


### Known Deviations

**DEV-EPIC04-ST10-01 — Stops moved: data written by both stop recompute paths; "latest nightly run date" read as today or the previous weekday**
- **Description:** §1B says stops are moved only by the nightly trailing-stop job and that `stop_last_moved_date` is written by it. In fact `GET /positions/analyze` also raises stops (the 16:00 UTC `daily-snapshot.yml` call and page loads), usually before the 22:30 UTC nightly run, so v9.17 ST-09 records a move from either path (ruling 2026-11-13, the user in session as Head of Specs Team and Data Model & Domain Schema Owner; `data_model.md` DS-40, `position_endpoints.md` v2.21.0). `GET /positions` carries no run date of its own, so `TodayList.js` (ST-10) reads TL-09's "latest nightly run date" as a window: positions whose `stop_last_moved_date` (UTC) is today or the previous weekday, A–Z (ruling 2026-11-13, the user in session as Frontend Specifications & UX Documentation Owner and Head of UX & Design). The nightly job runs 22:30 UTC Monday to Friday and the snapshot recompute 16:00 UTC, so the window always holds the last run; older moves never show, so the quiet-day line still appears. A row also needs `previous_stop` and a current stop above it. When one UTC day has several raises, `previous_stop` is the stop before that day's first move, and a rise hidden at 2 dp is not recorded (ST-09 follow-up). On a weekday afternoon the group can show both the previous weekday's and today's moves.
- **Canonical requirement:** §1B Stops moved row, "Stops moved, why it is here", "Data dependency (Stops moved)" and TL-09.
- **Priority:** P3 (display-only; the group never shows a stop that did not move).
- **Target resolution release:** next release that seats `BLG-SPEC-238`.
- **Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design.
- **Backlog reference:** `BLG-SPEC-238` (reword §1B and TL-09 to the window rule, or replace it with an API run date).
- **Status:** Resolved by v4.23 (2026-12-29, v9.22 design gate, ST-12, BLG-SPEC-238): §1B and TL-09 now state the shipped rule.
---

## 1C. Portfolio Value Line

*Added v4.26 (ST-05, BLG-FE-380). Design source: `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md` §3.*

One line under the Today list; the whole line links to `/Performance?section=summary` (`data-testid="portfolio-value-line"`):

"Portfolio {£ value} · {±£ change} since {EEE d MMM} · Cash {£ cash}"

- **Value and cash:** `total_value` and `cash` from `GET /portfolio`.
- **Change:** `change_since_snapshot_gbp` and `change_since_date` from `GET /portfolio` (new in ST-05): today's `total_pnl` less that of the latest usable snapshot dated before today and at most 7 days back. Deposits and withdrawals are not counted. When both are null, the middle part is left out; it is never shown as zero. Zero reads "£0.00" in the neutral colour.
- The date is always named: snapshots are taken at 16:00 UTC on weekdays.
- **Loading:** a one-line skeleton of the same height, so nothing below moves. **Failure:** "Couldn't load your portfolio value." with "Retry". **Stale prices:** "⚠ {n} position price(s) stale".
- **§13:** no allocation figure and no advice.

---

## 1A. Morning Briefing Section

**Design source:** `docs/design/2026-06-19__release-v6.0/morning-briefing/ux_spec.md`

A new section at the top of `DashboardHome.js`, placed **above** the existing five session-summary cards. (v4.0: it sits below the Today list, §1B and §3.) It provides start-of-day intelligence across five focused cards. The section is always visible and not collapsible.

### Section Container & Header (v7.2 — ST-06)

The section is wrapped in an enclosing panel to visually separate it from the session-summary card grid below: `rounded-2xl border border-slate-300/60 dark:border-slate-800 bg-slate-100/60 dark:bg-slate-900/40 p-4` (explicit light/dark pair — see design source for rationale re: prior bare-dark-token contrast defects).

Label: **"Trader's Morning Briefing"** — preceded by a `Sunrise` icon (`text-amber-500 dark:text-amber-400`), `text-sm font-semibold text-slate-700 dark:text-slate-300` (upgraded from plain caption weight to establish a shared "intelligence section" visual language with the AI Daily Briefing Card, §5).

Design source: `docs/design/2026-07-15__release-v7.2/dashboard-briefing-hierarchy/ux_spec.md`.

### Layout

**Desktop (> 768px):** Five equal-width cards in a single horizontal row.

```
[ New Signals ] [ Positions to Act On ] [ Red Flags ] [ Earnings Alert ] [ Compliance ]
```

**Mobile (≤ 768px):** Cards stack vertically in the order listed above.

### Exit Conditions Met Row (v9.10 — ST-09, BLG-FE-199)

**v4.0:** moves into the Today list as its Exits due group (§1B) when `BLG-FE-254` ships; it is then removed from the Morning Briefing. Until then it stays as specified below.

**Design source:** `docs/design/2026-10-06__release-v9.10/exit-condition-surfacing/decision_record.md`

- **Visibility:** rendered only when at least one open position matches the shared `getExitCondition` predicate (`positions.md` §Exit Dialog Pre-Selection and Deep Link): a post-grace stop breach or `risk_off_exit`. Absent while loading, on error, and when nothing qualifies. No empty state, no skeleton.
- **Placement:** full-width row inside the Morning Briefing section, above the five-card grid (first in the mobile stack). The grid layout is unchanged.
- **Container:** `DashboardCard` styling with a 4px left border, orange-600 `#EA580C` (existing breach colour); `data-testid="exit-conditions-card"`.
- **Header:** "Exit Conditions Met" + count. **Sub-line:** "These positions meet a strategy exit condition. Nothing is exited automatically."
- **Rows (max 5):** ticker · reason pill ("RISK OFF" `#1E40AF`, or "STOP REACHED" `#C2410C`, existing pill styles) · "Review exit" link → `/#/Positions?exit={position_id}` (`aria-label="Review exit for {TICKER}"`). Overflow: "+N more" → `/#/Positions`.
- **§13:** display-only. All copy must pass `scripts/check_ui_copy_forbidden_phrases.py`.
- **Observation (not changed here):** the Cards table below names a "Positions to Act On" card. The shipped card is "Positions to Watch" (`ExitZoneCard.js`, grace-period alerts). This pre-existing drift is outside this row's scope.

### Cards

| Card | Primary Metric | Sub-Label / Detail | Empty State | Data Source | Click Target |
|------|----------------|--------------------|-------------|-------------|--------------|
| New Signals *(v4.26, ST-02, BLG-FE-386; was "Screener Hits", which never counted Screener hits)* | Count of today's signals whose status is `new`. "Today's signals" is the Today list's own filter, `selectTodaySignals`, shared by both | "new signals today"; when some of today's signals are no longer new, "{n} new of {m} signals today" | "No new signals"; folds into the quiet-day line (§3A) | `GET /signals` | `/Signals` |
| Positions to Watch *(v4.4, ST-10; was "Positions to Act On", never the shipped name)* | Count of in-grace positions (§4B) | "{n} in grace", plus " · {m} ending within 2 days" when any has `grace_days_remaining ≤ 2`. No "exit zone" wording | Folds into the quiet-day line (§3A) | `GET /positions` (`isInGrace`) | `/Positions?grace=open` when the count is above 0, else `/Positions` |
| Red Flags | Count of new events since last weekly digest | "since last digest" | "No new red flags" | `GET /portfolio/red-flag-journal` | `/red-flag-journal` |
| Earnings Alert | Count of open US positions with earnings in the next 7 days *(v4.26: as built; UK positions make no lookup, ST-16, BLG-FE-334)* | Up to 2 tickers; "+N more" on overflow; then " · {n} unknown" when lookups failed beside dated results *(v4.26, ST-07, BLG-FE-333)*. With nothing dated and a failed lookup, the card shows its error state | "No earnings in 7 days" | `GET /earnings` for all tickers in one request *(v4.26, ST-06, BLG-BE-241)* | `/Positions` |
| Compliance | Current Arc 5 compliance score | Trend arrow ↑↓→ vs prior week; "vs last week" | N/A — score always present when endpoint available | `GET /analytics/arc5-compliance` | `/analytics` |

**Compliance card colour coding:** ≥ 80%: green; 60–79%: amber; < 60%: red.

### Shared Card Behaviour

| Behaviour | Specification |
|-----------|---------------|
| Loading | Skeleton placeholder (same height as loaded card); no section-level spinner |
| Card error | "Unable to load" in muted text; other cards unaffected |
| Click affordance | Entire card surface clickable; hover: subtle border highlight or shadow lift |

---

## 2. Data Sources

| Card | Endpoint | Key field(s) |
|------|----------|-------------|
| Open Positions | `GET /positions` (active filter) | count, state breakdown |
| Portfolio Heat | `GET /portfolio` | `portfolio_heat_percent` |
| In Grace Today | `GET /portfolio` or `GET /positions` | `grace_days_remaining`, earliest expiry |
| Signal Status | `GET /market/status`, `GET /signals` | regime per market, signals today |
| Recent Activity | `GET /trades` or activity endpoint | last 3–5 trade events |
| Today list (v4.0, §1B) | `GET /market/status`, `GET /positions`, `GET /signals` | regime per market; `getExitCondition` inputs; `stop_last_moved_date`/`previous_stop` (`BLG-BE-205`); today's signals in API order; `grace_days_remaining` for Grace ends today |

A composite endpoint (`GET /dashboard/summary`) may be introduced to reduce page-load request count. This is an engineering decision to be confirmed at pre-alignment. If introduced, it must be documented in `docs/specs/api_contracts/` and added to `docs/reference/openapi.yaml`. Composite endpoint must only aggregate — no new server-side computations.

### Shared Requests and Caching

Added in v4.13 (ST-14, `BLG-FE-316`).


- **One request per resource.** Every Dashboard element that reads `GET /positions` (Today list, Open Positions, In Grace Today, Positions to Watch, Earnings) shares one query, `["positions"]`; every element that reads `GET /signals` (Today list, Screener Hits) shares `["signals"]` (`src/hooks/useSharedQueries.js`). A Dashboard load requests each once. Positions, Signals, Performance and the journal already use these keys for the same data, so their writes refresh the Dashboard too.
- **30-second freshness (app-wide).** Data fetched in the last 30 s is shown from the cache with no new request, so leaving the Dashboard and coming back within 30 s refetches nothing. Head of Engineering ruling, 2026-12-11.
- **A write marks every query stale.** After any successful write through `useMutation`, every query on the default freshness is marked stale (with no request on the page that wrote), so the next page to show it refetches. A query with a longer freshness of its own (the per-ticker earnings, 5 minutes) keeps it. The Daily Monitor's queued exit and the trade reflection save, which do not use `useMutation`, do the same by hand.
- **Retry refetches at once**, whatever the cache age: the Today list's Retry, and the all-failed Retry, which now also covers the earnings lookups and the gate progress strip (missing from its list before).
- **Earnings.** *(v4.26, ST-06, BLG-BE-241)* The Earnings card makes one batch request for all open US positions.
- **Preconnect.** `public/index.html` asks the browser to open the connection to the API origin while the JS loads.

| AI Briefing | Endpoint | Key fields |
|-------------|----------|------------|
| AI Daily Briefing Card | `POST /ai/daily-briefing` | `summary`, `actions[]`, `generated_at`, `advisory: true` |

---

## 3. Layout

### Page order (v4.0)

From the top: page title → **Today list (§1B)** → *(v4.26)* **portfolio value line (§1C)** → quiet-day line (§3A) → briefing panel (Morning Briefing §1A, AI Daily Briefing §5) → status cards (§4) → Gate Progress (§6) → What's New (§6A). Until `BLG-FE-254` ships, the v3.11 order (no Today list; Card 4 present) applies.

### Desktop (>768px)

```
Row 1: [ Open Positions ] [ Portfolio Heat ] [ In Grace Today ]
Row 2: [ Signal Status                    ] [ Recent Activity              ]
```

**v4.0:** Card 4 (Signal Status) is removed (§1B What moves or merges), so Row 2 holds Recent Activity alone at full width.

- Row 1: three equal-width cards
- Row 2: two wider cards (Signal Status slightly wider; layout implementation choice within this constraint)

### Mobile (<768px)

All 5 cards stack vertically in order: Open Positions → Portfolio Heat → In Grace Today → Signal Status → Recent Activity. (v4.0: Signal Status is removed, so four cards stack; the Today list stacks above them, §1B.)

### Quiet-Day Collapse (v4.4 — ST-09, BLG-UX-11)

**Design source:** `docs/design/2026-11-18__release-v9.18/dashboard-quiet-day/decision_record.md` §2

Below the Today list, an element whose data has loaded and is empty **folds**: it is not rendered, and its name joins one text line instead. "Empty" is the element's existing `empty` test; nothing new decides it.

| Element | Folds when | Name in the line | Entry goes to |
|---------|-----------|------------------|---------------|
| New Signals *(v4.26; was Screener Hits)* | `newHits === 0` | New signals | `/Signals` |
| Positions to Watch | in-grace count = 0 | Positions to watch | `/Positions?grace=open` |
| Red Flags | `total === 0` | Red flags | `/Journal?section=red-flags` |
| Earnings Alert | `count === 0` | Earnings | `/Positions` |
| Compliance | `score == null` | Compliance | `/Performance?section=compliance` |
| AI Daily Briefing | no briefing for today | AI briefing | disclosure (below) |
| Card 1 Open Positions | `open.length === 0` | Open positions | `/Positions` |
| Card 2 Portfolio Heat | `heat == null` | Portfolio heat | `/RiskDashboard` |
| Card 3 In Grace Today | in-grace count = 0 | In grace | `/Positions?grace=open` |
| Card 5 Recent Activity | `recent.length === 0` | Recent activity | `/TradeHistory` |
| What's New (§6A) | `changes.length === 0` | What's new | disclosure (below) |

- **The line:** directly below the Today list. "Nothing to show: " then the folded names in table order, separated by " · ", each a link. `text-sm text-app-muted`; names `text-app-fg`, underline on hover. `data-testid="dashboard-nothing-to-show"`. Not shown when nothing folds. No icon, box or illustration. Not "All clear": the page does not judge that the portfolio is safe (§13), and it is wrong for a missing compliance score.
- **Disclosure entries:** "AI briefing" and "What's new" are `<button aria-expanded="false">`. Activating one renders that card unfolded in its normal position for the rest of the visit (not persisted), so the AI briefing's Regenerate control stays reachable.
- **Containers:** when all six briefing elements fold, the briefing panel is not rendered; when Cards 1–3 all fold, their row is not rendered. Cards with data keep their v4.0 positions and order; the grid re-flows with no gaps.
- **Loading and error:** an element renders its own skeleton while loading, and joins the line only once loaded and empty. An error is not empty: an element that fails shows its error state in place.
- **Never fold:** the Today list (it has its own quiet line, §1B), the portfolio value line (§1C) and Gate Progress (§6).

| ID | Behaviour | Test |
|----|-----------|------|
| QD-01 | With the quiet-day fixture, at most 1 empty-state element is below "Due today": the line, listing all 11 names | Playwright, light and dark |
| QD-02 | A card with data keeps its v4.0 position (one open position: Cards 1 and 2 in Row 1; Card 3 folds) | Playwright |
| QD-03 | Each line entry goes to its target; "AI briefing" reveals the AI Daily Briefing card with Regenerate and sets `aria-expanded="true"` | Playwright |
| QD-04 | A failing element shows its error in place and is not in the line | Playwright: `GET /signals` 500 (v4.5: the Screener Hits card reads `GET /signals` via `api.signals.list()`, not `GET /screener/results`) |

**Build notes (v4.5, ST-09, built 2026-11-24):** Each element reports its fold state to the page (`src/components/dashboard/home/QuietDay.js`); the rules (fold test, table order, container counts) are in `src/lib/quietDay.js` with unit tests. A folded element stays mounted and renders nothing, so its query keeps running and a Refresh can unfold it. A container whose elements have all folded (the briefing panel, the Morning Briefing grid, the Cards 1–3 row, the Recent Activity row) is hidden with the `hidden` class rather than removed, and a grid with fewer cards shown uses that many columns from `md` up, so no gap is left. The two disclosure buttons toggle: a second activation folds the card again (`aria-expanded` follows); neither state is persisted. Folded entries keep `data-testid="nothing-to-show-{key}"`. Tests: `tests/e2e/dashboard-quiet-day.spec.js` (SC-QD-01 to SC-QD-06).

### Page Title (v7.0 — ST-08)

**Subtitle (v4.9, ST-05, BLG-FE-310):** "What the strategy says to do today" (was "Session summary — live data"; `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 row 1).

`<h1>` "Dashboard" — `text-slate-900 dark:text-white` (was bare `text-white`, invisible on light theme, ~1.1:1 contrast). Reuses the app's existing primary-text pairing (`Layout.js`, dark-mode toggle), no new colour token introduced. Light: `text-slate-900` on `bg-slate-100` ≈17.9:1 (AAA). Dark: `text-white` unchanged, no regression. Sizing/weight unchanged. Design source: `docs/design/2026-07-12__release-v7.0/heading-light-theme-contrast/decision_record.md`.


### Heading Outline

**Card label colour (v4.23, ST-33, BLG-UX-10; Head of UX & Design, 2026-12-29).** The `DashboardCard` label uses `text-app-muted`, so the figure under it reads first. Design source: `docs/design/2026-12-29__release-v9.22/colour-and-labels/decision_record.md` §3.

*Added v4.11 (ST-07, EPIC-01, v9.19, BLG-FE-313).* Every visible section title is a heading, so screen-reader users can move between sections by heading (WCAG 2.2 1.3.1). Styles are unchanged (Tailwind's preflight resets heading size, weight and margin, so each element keeps the classes it had as a `<p>` or `<span>`).

| Level | Titles |
|-------|--------|
| `h1` | Page title |
| `h2` | "Due today" (§1B); "Morning Briefing" (§1A); Open Positions, Portfolio Heat, In Grace Today and Recent Activity (§4, `DashboardCard` `headingLevel={2}`); "What's New" (§6A) |
| `h3` | Each Due today group label (§1B, `today-header`); the five Morning Briefing cards (§1A, `DashboardCard` default); "Today's Briefing" (§5, in the same panel as Morning Briefing; `h2` when Morning Briefing is hidden, see below) |

**Ruling (2026-12-10, Frontend Specifications & UX Documentation Owner, the user in session):** the four top-level cards are `h2`, not `h3` as the backlog scope wrote, because they sit outside Morning Briefing and as `h3` a heading list would show them as part of it. Empty-state headings inside cards stay `<p>` (`DataState`), so they add no level. When all five briefing cards fold (§3A) the Morning Briefing `h2` is hidden, so "Today's Briefing" becomes an `h2`; as an `h3` it would be listed under "Due today". `DashboardCard` takes `headingLevel` 2 or 3 only (another value renders `h3` with a development warning).
---

## 4. Card Specifications

### Card 1 — Open Positions

- **Primary:** count of open positions (integer, large)
- **Sub-label:** state breakdown: “N profitable / N losing / N in grace”. *(v4.4, ST-10)* "in grace" counts `isInGrace` (§4B), not `grace_days_remaining > 0 || status === "GRACE"`.
- **Source:** `GET /positions` (active filter)
- **Click target:** navigates to `/positions`

---

### Card 2 — Portfolio Heat

- **Primary:** `portfolio_heat_percent` value (percentage, 1dp)
- **Sub-label:** delta vs prior day (from `portfolio_history` if available; omit if unavailable — do not show stale delta)
- **Colour coding:**
  - < 15%: green
  - 15–25%: amber
  - > 25%: red
- **Stale-price sub-line (v3.8 — ST-10, BLG-BE-154; revised v3.10 — ST-08, BLG-FE-214):** when one or more open positions in `GET /portfolio` have `price_is_stale = true`, an extra line appears under the value: "⚠ {N} position price(s) stale", `text-xs text-amber-700 dark:text-amber-400`, `data-testid="dashboard-price-stale-notice"`. The sub-line is not focusable, because the whole card is one link. Instead the card link's accessible description (`aria-describedby`, `sr-only`) is: "Live price unavailable, so the last stored price is shown. Value, P&L and heat use this price until a live price is fetched. Reload the page to try again." The `title` tooltip is removed. It does not change the colour coding or the click target. The per-row markers are on `/risk` (`risk_dashboard.md` §6.6). Design source: `docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md`.
- **FX source sub-line (v3.10 — ST-04/ST-05, BLG-BE-194/BLG-BE-169):** when `GET /portfolio`'s `fx_rate_source` is not `live`, a line appears under the value, after the stale-price sub-line if both show. `text-xs text-amber-700 dark:text-amber-400`, `data-testid="dashboard-fx-source-notice"`. Text: "⚠ FX rate not live: GBP/USD {rate} from {age}" (`last_known`) or "⚠ FX rate unavailable: using fixed GBP/USD {rate}" (`constant`). Its explanation is added to the card link's accessible description. Nothing is shown for `live`. Copy, age format and description: `docs/design/2026-10-29__release-v9.14/fx-rate-source-indicator/decision_record.md` §2.2.
- **Source:** `GET /portfolio`
- **Click target:** navigates to `/risk`

---

### Card 3 — In Grace Today

- **Primary:** count of positions currently in grace period (integer), by `isInGrace` (§4B) *(v4.4, ST-10)*
- **Sub-label** *(v4.4, ST-10; was “Next expires: {date}” from `grace_end_date`, a field no endpoint returns)*: the Risk Dashboard grace panel's text (`risk_dashboard.md` §5.2), from the minimum `grace_days_remaining` among in-grace positions: 1 → “Ends today”; n ≥ 2 → “Next ends in {n − 1} day(s)”; no in-grace position has a day count → no sub-label. One function, `nextEndsText` in `src/lib/positionUrgency.js`, serves both pages. If none in grace: the card folds (§3A).
- **Source:** `GET /portfolio` or `GET /positions`
- **Click target:** navigates to `/Positions?grace=open`, which opens the single grace view (`positions.md` v2.25 §Grace Period View) *(v4.2 — ST-04, BLG-FE-257; was `/risk`, scrolled to the grace panel)*

---

### Card 4 — Signal Status

**Removed in v9.15 (`BLG-FE-254`).** Its regime rows became the Today list's Market regime group and its signal count the New signals group count (§1B). Only the unknown-regime wording below is still live: the Today list and the Signals page (`signals.md` §Market Status Bar) use it. The rest is history.

- **Market regime per market:**
  - SPY: RISK-ON ✓, RISK-OFF ✗ or UNKNOWN ?
  - FTSE: RISK-ON ✓, RISK-OFF ✗ or UNKNOWN ?
- **Unknown regime (v3.10 — ST-03, BLG-BE-193):** when `GET /market/status` reports a market's `regime_status` as `unknown` (`is_risk_on: null`), the badge reads "UNKNOWN ?" in neutral slate (`bg-slate-200 text-slate-800 dark:bg-slate-500/20 dark:text-slate-300`), `data-testid="regime-unknown-{SPY|FTSE}"`. It never falls back to RISK-OFF or RISK-ON. The badge's accessible description and hover/focus tooltip: "{US|UK} market regime could not be measured: index data is unavailable." plus "New entries in this market are blocked until it is measured." (`strategy_rules.md` §4.2.1; `src/lib/regime.js`).
- **Signals today:** count of signals generated today (“N new signals today”)
- **Source:** `GET /market/status` (regime), `GET /signals` (today filter)
- **Click target:** navigates to `/signals`

---

### Card 5 — Recent Activity

- **Content:** last 3–5 trade events in reverse chronological order
- **Each entry:** ticker + event type + brief value + relative date
  - Closed: “{ticker} closed (+{R}R)” or “{ticker} closed ({P&L})”
  - Opened: “{ticker} opened” *(v4.23: not reachable today, because `GET /trades` returns closed trades only)*
  - *(v4.23, ST-12)* No “Stop updated” entry: stop moves show in the Today list's Stops moved group (§1B)
- **Source:** `GET /trades` (last N, or activity endpoint — engineering to confirm)
- **Click target:** navigates to `/trades`
- **Icon badge colour (v3.6 — ST-35, BLG-FE-192):** the entry icon's background/foreground colour is three-way, matching the adjacent P&L value text — emerald for `pnl > 0`, rose for `pnl < 0`, neutral slate for `pnl === 0` — per `design_system.md` §Consistency Rules → Number and Currency Formatting (zero renders in the neutral tone). Previously used two-way (`>= 0`) logic, which incorrectly rendered zero-P&L entries in the emerald (win) colour.

- **Icon glyph (v3.7 — ST-10, BLG-FE-194):** the glyph is three-way as well: `TrendingUp` for `pnl > 0`, `TrendingDown` for `pnl < 0`, `Minus` for `pnl === 0` (null treated as 0), decorative (`aria-hidden`). Design source: `docs/design/2026-10-06__release-v9.10/recent-trades-neutral-glyph/decision_record.md`.

- **Zero means "displays as £0.00" (v3.8 — ST-15, BLG-FE-204):** the three-way glyph and badge colour test the P&L **as displayed**, rounded to 2 decimal places, not the raw value. A `pnl` of `0.004` displays as "£0.00", so it gets the neutral `Minus` glyph and slate colour. A `pnl` of `0.01` still gets `TrendingUp` and emerald. This is the `design_system.md` v1.21 rule ("zero renders unsigned in the neutral tone") applied to the displayed figure, so the glyph never disagrees with the adjacent "£0.00" text.

If no recent activity: show “No recent trade activity”

---

## 4B. One Grace Definition (v4.4 — ST-10, BLG-FE-308)

**Design source:** `docs/design/2026-11-18__release-v9.18/dashboard-quiet-day/decision_record.md` §3

Every Dashboard grace count uses one predicate: `isInGrace(position)` from `src/lib/positionUrgency.js` (`grace_period === true` from `GET /positions`), the predicate of `positions.md` §Grace Period View. That is Positions to Watch, Card 1's "N in grace" and Card 3. The Today list's Grace ends today group is a subset: `isInGrace` and `grace_days_remaining = 1`.

`GET /positions` sets `grace_period = holding_days < 10` and `grace_days_remaining = 10 − holding_days` only when in grace (else `null`), so the two agree on that endpoint. The stored `status` and `grace_end_date` (never returned) are not used.

| Position | `grace_period` | `grace_days_remaining` | stored `status` | In grace | Grace ends today |
|----------|----------------|------------------------|-----------------|----------|------------------|
| held 0 days | true | 10 | GRACE | Yes | No |
| held 9 days | true | 1 | GRACE | Yes | Yes |
| held 10 days | false | null | GRACE (stale) | No | No |
| held 8 days | true | 2 | OPEN | Yes | No |
| held 30 days | false | null | PROFITABLE | No | No |

With these five, every grace count is 3; Card 3 reads "Ends today"; Positions to Watch reads "3 in grace · 2 ending within 2 days".

| ID | Behaviour | Test |
|----|-----------|------|
| GD-01 | With a fixture where `grace_period` and `grace_days_remaining`/`status` disagree for one position, every Dashboard grace count shows the same number | Playwright |
| GD-02 | Positions to Watch opens `/Positions?grace=open` when its count is above 0 | Playwright |

**Build notes (v4.6, ST-10, built 2026-11-24):** The predicate and its helpers are in `src/lib/positionUrgency.js` (`isInGrace`, `graceDaysRemaining`, `isGraceEndingToday`, `isGraceEndingWithin`, `minGraceDaysRemaining`, `nextEndsText`), with unit tests in `positionUrgency.grace.test.js`. A day count is read only for an in-grace position and only when it is a finite number. The Risk Dashboard grace panel uses the same `nextEndsText`, so a minimum of 0 or below reads "Grace period has ended" on both. The "stored `status`" in the table above is `position_state`: `GET /positions` sends `status: "open"` for every open position (`position_service.py`), so Card 1's old `status === "GRACE"` branch never matched. Positions to Watch no longer calls `GET /positions/grace-period-alerts`. Tests: `tests/e2e/dashboard-grace-definition.spec.js` (SC-GD-01 to SC-GD-03).

---

## 4A. Card Empty States (v7.2 — ST-05)

**Design source:** `docs/design/2026-07-15__release-v7.2/dashboard-empty-states/ux_spec.md`

`DataState`'s `compact` variant (canonical definition: `docs/specs/frontend/design_system.md` §Data States) is used for these cards' `empty` branch, since they live inside fixed-height card grids where the default sizing is oversized. `loading`/`error` branches are unaffected by `compact`.

Applied with `compact` to the following cards' own content (inside `DashboardCard`, below the always-visible title label; `DashboardCard`'s own loading/error short-circuit is untouched):

| Card | Empty condition | Icon | Heading | Body | CTA |
|------|-----------------|------|---------|------|-----|
| Open Positions | 0 open positions | `Inbox` | "No open positions" | "Positions you open will appear here." | None |
| In Grace Today | 0 positions in grace | `ShieldCheck` | "No positions in grace" | "You'll be notified as positions approach review." | None |
| Recent Activity | 0 recent trade events | `Activity` | "No recent activity" | "Trades you close will appear here." *(v4.23, ST-12: `GET /trades` returns closed trades only; stop moves are in the Today list)* | None |

No CTA on any of the three — the existing whole-card click-through (§8 Navigation Targets) already provides the next step; a second CTA would compete with it.

**Explicitly out of scope** (not missing data, so no empty state applies; v4.0: Signal Status leaves with Card 4, §1B): Portfolio Heat (0% is a meaningful value, not absence of data), Signal Status (0 signals today is a valid count). Morning Briefing's five sub-cards and the AI Daily Briefing Card's existing "No briefing yet" state already have appropriately-scaled empty copy for their contexts and are unchanged by this story.

---

## 5. AI Daily Briefing Card (v6.2 — ST-07)

**Design source:** `docs/design/2026-06-24__release-v6.2/ai-daily-briefing-card/ux_spec.md`
**Story:** ST-07 (BLG-FEAT-50)

A full-width card placed below the session-summary cards (§4) and above the Gate Progress Indicator strip (§6). The card synthesises trailing stop alerts, rebalance exits, regime status, and new entries into a plain-English action plan.

### Placement

Full-width card spanning the content area. Does not replace or modify any existing section.

### Card Header

| Element | Position | Spec |
|---------|----------|------|
| Icon (v7.2 — ST-06) | Left, before Title | `Sparkles` (`text-violet-500 dark:text-violet-400`) — same icon used for the "AI draft" badge convention (`trade_plan.md` §5b), establishing a shared "intelligence section" visual language with the Morning Briefing panel (§1A) |
| Title | Left | "Today's Briefing" |
| Timestamp | Centre-right | "Generated HH:MM" (muted, 12px) |
| Regenerate button | Right | Secondary/outlined style; disabled during load |

Design source (icon addition): `docs/design/2026-07-15__release-v7.2/dashboard-briefing-hierarchy/ux_spec.md`. No other change to this card's container, states, or behaviour.

### Advisory Label

Below header bar, above body — this is the first applied instance of the shared `AdvisoryBadge` component (`design_system.md` §Shared UI Components → AdvisoryBadge, v1.14, ST-22/BLG-AI-05, v9.4). No visual change from this citation — the markup below is unchanged, now named/generalised rather than page-local:
- Amber badge "AI Advisory" (`#B45309` background — `bg-amber-700`, white text; darkened from `#D97706`/`bg-amber-600` v9.1 design gate, WCAG AA colour-contrast fix — see §9 v3.4)
- Inline static text: "All actions require your confirmation" (`text-slate-700 dark:text-slate-300` italic, 12px — contrast ≥4.5:1 on both `bg-slate-800` (dark) and `bg-slate-100` (light); dark value unchanged since v2.5/BLG-UX-01, light companion added v2.6/BLG-FE-88; was bare `text-slate-500` prior to v2.5/BLG-UX-01)
- **Non-dismissible**
- **AI data note (v4.9, ST-03, BLG-UX-18; wording v4.10):** under the badge line, "Uses Anthropic: your question and portfolio details are sent to answer it. Where your data goes" (`text-xs text-app-muted`, not italic, `data-testid="ai-data-note"`; the link goes to `/Help#data`, `data-testid="ai-data-note-link"`). It comes from the shared `AiDisclaimer` badge variant, so the Monthly P&L AI summary shows it too, with the no-question wording "Uses Anthropic: portfolio details are sent to generate this." *(v4.10: the briefing card uses the question wording because its chat box sends a typed question to `POST /ai/chat`; the design record's premise that the briefing has no question did not hold. Product Owner and AI Compliance & Governance Officer ruling, the user in session, 2026-12-10, raised by the ST-03 pre-commit code review.)* It is shown in the card's ready, empty and error states, but not while loading. Design source: `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §5.2.

### Card Body

| Section | Content |
|---------|---------|
| Summary | `response.summary` — plain paragraph, 2–4 sentences |
| Actions | `response.actions[]` — ordered list: type chip + bold ticker + description |
| Bold text | *(v4.19, BLG-FE-374)* `**word**` in the summary, an action description or an Ask the AI answer shows as bold, `*word*` as italic *(v4.20, BLG-FE-375)*, and a `# ` heading line as bold without its marks *(v4.21, BLG-FE-376)*, by the same rule as `positions.md` §Ask the AI Widget (shared `AiText`). Playwright: SC-AB-07 |
| App-written notes | *(v4.16)* `summary_notes` under the summary and `actions[i].description_notes` under each action; `response_notes` under an Ask the AI answer. See §App-Written Notes below |
| Ask the AI | *(v4.15, ST-24, BLG-FE-328)* A question box (placeholder "Ask about your portfolio…", `data-testid="briefing-chat-input"`) and send button. It posts `POST /ai/chat` with the question only (`{"question": …}`), like the floating Ask the AI widget: `context` accepts only `{ticker, position_id}` (`ai_endpoints.md`), and the chat builds the portfolio context itself, so the answer does not see the briefing's wording. Before v9.19 the card sent the summary string as `context`, which the API rejected, so every question showed "Unable to get a response. Try again." |

**Action type chips:**

| Type | Chip Colour | Label |
|------|------------|-------|
| `EXIT` | `#DC2626` (red) | "EXIT" |
| `ENTER` | `#16A34A` (green) | "ENTER" |
| `MONITOR` | `#B45309` (amber-700) (v3.9, ST-24, BLG-FE-210: was `#D97706`/`bg-amber-600`, white text 3.19:1, below WCAG AA; `bg-amber-700` is 5.02:1. Same rule as `BLG-FE-165`, v9.1) | "MONITOR" |
| `HOLD` | `#6B7280` (grey) | "HOLD" |

### States

| State | Behaviour |
|-------|-----------|
| No briefing yet | "No briefing for today. Regenerate to get today's summary." + Regenerate button enabled *(v4.9, ST-05: was "…Click Regenerate to generate your daily summary.")* |
| Loading | Skeleton body (2-line summary, 3-row actions); Regenerate disabled |
| Normal | Summary + action list |
| Empty actions | Summary shown; "No specific actions required today." (muted) |
| Error | "Unable to generate briefing. Try regenerating." (muted red); Regenerate enabled |

### App-Written Notes

*Added v4.16 (v9.21 design gate). Design source: `docs/design/2026-12-22__release-v9.21/ai-system-text/decision_record.md` §3–§5. Product Owner decision 2026-12-22: all code-written text is marked.*

- **What counts:** the stop-time note, the ticker caveat and the withheld replacements, carried as `{kind, text}` notes (`stop_time`, `ticker_outside_context`, `withheld`) beside the model text, which they no longer extend. `summary`, `description` and `response` hold model text only; a withheld field is `""` with one `withheld` note.
- **Display:** each note is its own line under its field (`data-testid="ai-app-note"`, `data-kind`): an `Info` icon (`aria-hidden`), "**Added by the app:**", then the text, `text-xs text-app-muted`. The shared component is `AppNote`. A withheld action reads "[EXIT] NVDA", then its note line.
- **Withheld wording** (built v9.21, ST-40; AI Compliance & Governance Officer ruling 2026-12-23, `DEL-20261223-09`): summary "The AI summary isn't shown because it didn't pass the strategy-advice check. Select Regenerate for a new summary."; a withheld EXIT action "Exit condition met: market risk-off." or "Exit condition met: stop reached." from the briefing's own snapshot (risk-off wins); any other withheld action "Description not shown: it didn't pass the strategy-advice check."; Ask the AI "The assistant doesn't advise on changing the strategy's settings. It can explain your positions, signals, stops and the strategy's rules." No string names the parameter the model wanted to change or invites a rephrase. The strings are written by the backend (`ai_endpoints.md`).
- **Contrast:** AA in both themes, checked by an axe scan.
- **In-grace stops (v4.26, ST-74, BLG-AI-56):** the stop-time note for a position in grace follows `positions.md` §In-Grace Stop Wording.

### Interactions

**Regenerate button:** Calls `POST /ai/daily-briefing`. Card enters Loading state. On success: updates summary, actions, and timestamp. On error: Error state.

Card content is **display-only** — action items are informational only; no one-click trade execution.

### Constraints

**§13 compliance:** Advisory-only. No action type is executable from this card. Advisory label is non-dismissible. `response.advisory = true` must be verified client-side; if absent or false, show error.

### Progressive Disclosure — Section Collapse (v6.3 — ST-12)

**Design source:** `docs/design/2026-06-26__release-v6.3/morning-briefing-progressive-disclosure/ux_spec.md`

The card body sections are individually collapsible. The advisory label and card header remain always visible (§13 requirement).

#### Collapsible Sections

| Section Key | Section Label | Content |
|------------|--------------|---------|
| `summary` | **Market Context** | `response.summary` paragraph |
| `actions` | **Suggested Actions** | `response.actions[]` ordered list |

#### Section Header Row

Each section is preceded by a header row:

| Element | Spec |
|---------|------|
| Section label | Left-aligned, `text-sm font-semibold text-slate-300` |
| Toggle icon | `ChevronDown` (expanded) / `ChevronRight` (collapsed) — Lucide; right-aligned; `text-slate-400` |
| Separator | `border-t border-slate-700/50` above each section header (except the first) |
| Hover | `hover:bg-slate-700/20`; `cursor-pointer` on full header row width |
| Click target | Full width of section header row |

#### Collapse Behaviour

- Each section collapses and expands independently
- Collapsed state: content hidden; section header visible
- Expanded state: content fully visible below section header
- Transition: instant toggle; smooth 150ms height transition preferred

#### localStorage Persistence

**Key:** `ai-briefing-collapse-state-v1`

**Value:**
```json
{ "summary": false, "actions": false }
```

`false` = expanded (default); `true` = collapsed.

- On mount: read and apply stored state
- On toggle: update localStorage synchronously
- If key absent or parse error: default all expanded; do not throw
- No server-side persistence

#### Default State

All sections expanded — ensures no content is hidden for first-time users.

#### States Integration

| Card State | Section Header Behaviour |
|-----------|------------------------|
| Loading | Section headers shown; toggle disabled; skeleton body |
| No briefing yet | Section headers not shown; placeholder fills card body |
| Error | Section headers not shown; error message fills card body |
| Normal | Section headers shown; localStorage state applied |

#### Playwright Coverage

Test ID `SC-BRIEF-01`: expand all → collapse Market Context → reload → assert Market Context collapsed, Suggested Actions expanded.

---

## 6. Gate Progress Indicator

**Design source:** `docs/design/2026-06-22__release-v6.1/gate-proximity-indicator/ux_spec.md`
**Story:** ST-07 (BLG-FE-78)

A compact full-width strip placed below the 5 session-summary cards. Does not replace or modify any existing section. Lighter visual weight than session-summary cards (no card frame).

**Section label:** “Gate Progress” — left-aligned, muted text (consistent with Morning Briefing label weight)

**Data source:** `GET /portfolio/gate-metrics` (existing endpoint, BLG-BE-34)

### Display

| State | Format |
|-------|--------|
| Gate not met | `{closed_trades}/{threshold} closed trades · {remaining} more before there are enough to judge results` muted sub-label + progress percentage + blue progress bar *(v4.9, ST-05: was "…more to unlock quality insights")* |
| Gate met | `Enough closed trades to judge results ✓` in green + `{closed_trades} closed trades` muted sub-label *(v4.9, ST-05: was "Quality insights unlocked ✓")* |
| Loading | Single-line skeleton placeholder |
| Error | Strip hidden silently — gate-metrics failure must not affect Dashboard primary content |

**Progress bar:** 4px height (`h-1.5`), full content width. Fill proportional to `closed_trades / gate_threshold`. Blue while in progress; strip switches to a green-tinted container once `gate_met = true` (no progress bar shown in the met state).

**Threshold:** sourced from `gate_threshold` field in API response — not hardcoded client-side (client-side `GATE_THRESHOLD = 20` constant used only as a fallback default if the field is absent).

**Interaction:** Display-only. No click, no navigation. Refreshes on page load (no polling).

**Wording rationale (ST-10, BLG-SPEC-73 resolution):** The copy intentionally avoids surfacing internal story/gate code names (`PT-04`/`SI-02`) to end users, using a benefit-oriented "quality insights" framing instead. This table now documents the shipped copy verbatim as canonical — see Change Log v2.9. *(v4.9, ST-05: the copy now states what the gate measures, a sufficiency bar of closed trades, rather than naming "quality insights", which no page defines.)*

---

## 6A. What's New Panel (v7.8 — ST-01, BLG-FE-128)

**Design source:** `docs/design/2026-07-24__release-v7.8/whats-new-panel/ux_spec.md`

A full-width secondary-tier card placed below the §6 Gate Progress Indicator strip. Shows the most recent release's `### Changes shipped` entries, parsed server-side from `docs/product/changelog.md`'s most recent `## vX.Y` block — not a hardcoded copy, so it requires no manual wiring on future releases.

**Header:** `Sparkles` icon (muted) + **"What's New — v{X.Y}"** (version from the changelog's most recent heading). **v3.11 (ST-14, BLG-FE-266):** when the payload has no version, the header is **"What's New"** with no suffix — never "What's New — undefined". The sidebar footer shows the same version (`navigation.md` §Sidebar Footer and Height). Design source: `docs/design/2026-11-03__release-v9.15/site-structure-phase1/decision_record.md` §3.4.

**Body (v3.3 — ST-13, BLG-FE-161):** bullet list of the `User Impact` column (not `Description`) from the most recent `### Changes shipped` table, max 8 bullets shown with a non-interactive "+N more" trailer if the table has more rows. `Description` is the engineering record and is never shown here. Rows with an empty/`—` `User Impact` cell are excluded from the parsed feed entirely — an EPIC with no user-facing change does not produce a bullet. `User Impact` copy is curated, present-tense, second-person, one to two sentences, written for what a user can see/click/notice — never raw implementation nouns (endpoint, table, or component names) or ticket IDs. Authoring convention applies at `changelog.md` authoring time (post-ship closure), not at render time — component rendering itself (bullet list, cap, trailer) is unchanged from v3.2. Design source: `docs/design/2026-08-14__release-v8.8/whats-new-user-benefit-copy/decision_record.md`.

**States:** follows `DataState` default (non-`compact`) sizing per `design_system.md` §Shared UI Components → Cards → Data States:

| State | Rendering |
|-------|-----------|
| Loading | `DataState` `loading` branch |
| Error | `DataState` `error` branch — "Unable to load release notes" |
| Empty | `DataState` `empty` branch — "Nothing to show" / "Check back after the next release." |
| Ready | Title + bullet list per above |

**Interaction:** Display-only. No dismiss/collapse, no click-through, no navigation.

**Backend dependency:** requires a new endpoint to parse and serve the changelog's most recent version block (does not exist yet — implementation detail for sprint execution; contract to be added to `docs/specs/api_contracts/` in the same commit per `CLAUDE.md` §2).

---

## 7. States

| State | Behaviour |
|-------|-----------|
| Page loading | Skeleton cards for all 5 (4 from v4.0, Card 4 removed) (loading animation); the Today list has its own states (§1B) |
| All loaded | All 5 cards (4 from v4.0) render with live data |
| Individual card error | Card shows error indicator (“Unable to load”); other cards render normally |
| All endpoints failed | Full page error with “Retry” button |

Individual card failure must not break other cards, and a Today list source failure affects only its own group (§1B). Each card fetches its data independently (or receives it from a composite endpoint that returns partial results). The §6A What's New Panel fetches independently and its failure does not affect any other section (per its own Error state above).

---

## 8. Navigation Targets

| Card | Click navigates to |
|------|--------------------|
| Open Positions | `/positions` |
| Portfolio Heat | `/risk` |
| In Grace Today | `/risk` |
| Signal Status | `/signals` |
| Recent Activity | `/trades` |
| Today list items (v4.0) | Per item: `/Signals`, `/Positions?exit={id}`, `/Positions?position={id}`, `/research/{ticker}`; "+N more" → `/Positions` or `/Signals` (§1B) |

Cards are fully clickable (entire card surface is the click target). Visual affordance: subtle hover state (border highlight or shadow lift). The §6A What's New Panel is not clickable (display-only, no navigation target).

---

## 9. Change Log

| Version | Date | Change |
|---------|------|--------|
| 4.26 | 2026-12-31 | v9.23 design gate: portfolio value line; New Signals card; Earnings card unknown lookups; no UK earnings; in-grace stop wording. Design sources: `docs/design/2026-12-31__release-v9.23/dashboard-and-signals/decision_record.md`, `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`, `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 4.25 | 2026-12-30 | ST-37 (EPIC-02, v9.22): §1A Earnings Alert click target is `/Positions`, as built. No UI change. |
| 4.24 | 2026-12-30 | (ST-05, PR #2641 review) STOP REACHED pill `#EA580C` → `#C2410C`: white text goes from 3.56:1 to 5.18:1 (AA needs 4.5:1). The card's left border keeps `#EA580C`. |
| 4.23 | 2026-12-29 | v9.22 design gate. (ST-12) §1B Stops moved: both recompute paths and the today-or-previous-weekday window; TL-09 to match; DEV-EPIC04-ST10-01 resolved. §4 Card 5 and §4A: no stop entries; empty copy "Trades you close will appear here." (ST-33) Card labels are secondary text |
| 4.22 | 2026-12-29 | ST-70 (EPIC-07, v9.21, BLG-SPEC-210): §Card 4 marked as removed in v9.15. Its unknown-regime text states the ruling in force; the branches not chosen are gone. No UI change. |
| 4.21 | 2026-12-29 | BLG-FE-376 (user report): §5 — a `# ` heading line in the same texts shows as bold without its marks. |
| 4.20 | 2026-12-24 | BLG-FE-375 (user report): §5 — `*word*` in the same texts shows as italic. |
| 4.19 | 2026-12-24 | BLG-FE-374 (user request): §5 — `**word**` in the summary, action descriptions and Ask the AI answer shows as bold. |
| 4.18 | 2026-12-23 | ST-40 (EPIC-04, v9.21, BLG-AI-38): §App-Written Notes gives the withheld wording as ruled and built. |
| 4.17 | 2026-12-23 | ST-01 (EPIC-01, v9.21, BLG-FEAT-105) implementation: §1B group 4 and TL-39 drop the row's `aria-label` "Review holdings outside the ranking". It replaced the date, the count and the old-ranking note for screen readers (WCAG 2.5.3 Label in Name). |
| 4.16 | 2026-12-22 | v9.21 design gate (BLG-FEAT-105, BLG-UX-07, BLG-AI-38): §1B adds group 4 Month-end rebalance (later groups renumber; caps, quiet-day and failure rules updated; TL-02 updated; TL-35 to TL-40 added). §5 adds §App-Written Notes: code-written text in the briefing and its Ask the AI answer moves into `*_notes` fields and renders as "Added by the app" lines. Design sources: `docs/design/2026-12-22__release-v9.21/month-end-ranking`, `ai-system-text`. Product Owner decisions 2026-12-22. To be built in v9.21 EPIC-01 and EPIC-04. |
| 4.15 | 2026-12-15 | ST-24 (EPIC-03, v9.19, BLG-FE-328): the AI Daily Briefing card's Ask the AI posts `POST /ai/chat` with the question only (it sent the summary string as `context`, rejected with 422, so every question failed); placeholder "Ask about your portfolio…" (was "Ask about today's briefing…"; the answer does not see the briefing's wording). Rulings: the user (Frontend Specifications & UX Owner; Backend Engineering Patterns Owner), 2026-12-15. Numbered 4.15 because EPIC-05 holds 4.14 (CLAUDE.md §8 step 2a). |
| 4.14 | 2026-12-14 | ST-32 (EPIC-05, v9.19, BLG-BE-231): built §1B group 2 Split to confirm. The item's date reads `d MMM yyyy` ("14 Dec 2026"), as Positions shows it (Head of UX & Design ruling 2026-12-14, the user in session; the v4.9 worked example showed ISO). TL-02, TL-14 and TL-24 include the new group; new TL-32 to TL-34. Not a `due_today_action` (TL-31 lists the counted links; `metrics_definitions.md` §Core Loop Metrics unchanged). |
| 4.13 | 2026-12-11 | ST-14 (EPIC-02, v9.19, BLG-FE-316): new §2 Shared Requests and Caching. One shared query each for `GET /positions` and `GET /signals` across the Dashboard elements (each requested once per load); app-wide 30 s staleTime and a write marks every query stale (Head of Engineering ruling 2026-12-11); Retry unchanged; per-position earnings requests kept (batch endpoint `BLG-BE-241`); API preconnect. Built in the same story. |
| 4.12 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): Exits due sub-line drops "(§8)" (§1B, §1A, TL-22). Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 4.11 | 2026-12-10 | ST-07 (EPIC-01, v9.19, BLG-FE-313): new §3 Heading Outline. Morning Briefing and the four top-level cards are `h2` (ruling 2026-12-10: the scope said `h3` for every card); briefing cards, Today's Briefing and Due today group labels are `h3`. Styles unchanged. |
| 4.10 | 2026-12-10 | ST-03 (EPIC-01, v9.19, BLG-UX-18) build ruling: the AI Daily Briefing card's data note says "Uses Anthropic: your question and portfolio details are sent to answer it.", because the card's chat box sends a typed question. The Monthly P&L AI summary keeps "…portfolio details are sent to generate this." Product Owner and AI Compliance & Governance Officer ruling (the user in session), 2026-12-10, raised by the pre-commit code review. |
| 4.9 | 2026-12-10 | v9.19 design gate. (ST-32, BLG-BE-231) §1B new group 2 "Split to confirm" (`GET /positions` `split_pending`; link `/Positions?split={id}`); later groups renumber; quiet day is groups 2–6 empty. (ST-05, BLG-FE-310) §Page Title subtitle "What the strategy says to do today"; §5 States no-briefing text "Regenerate to get today's summary."; §6 Gate Progress copy states what the gate measures. (ST-03, BLG-UX-18) §5 Advisory Label gains the AI data note. Design sources: `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.3, `docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §3 rows 1–3, `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §5.2 |
| 4.8 | 2026-11-27 | ST-17 (EPIC-03, v9.18, BLG-FEAT-103): §1B item links (Review exit, Grace ends today and Stops moved rows, Research, Plan this) record one `due_today_action` event per click through `POST /digest/events`, fire-and-forget; regime rows and overflow links record nothing (TL-31). The event is recorded for analysis and not shown anywhere (Metrics Definitions & Analytics Owner ruling 2026-11-27). |
| 4.7 | 2026-11-24 | ST-11 (EPIC-02, v9.18, BLG-UX-13): §1B "Plan this" built on `new` and `watchlisted` New signals rows with the shared `planThisUrl` and `PLAN_THIS_SIGNAL_STATUSES` (`src/lib/planThis.js`), the same route and parameters as the Signals card; `data-testid="today-plan-{ticker}"`. TL-30: `dashboard-today-list.spec.js` SC-TL-30. No behaviour change to the spec. |
| 4.6 | 2026-11-24 | ST-10 (EPIC-02, v9.18, BLG-FE-308): §4B built; build notes added (helpers in `positionUrgency.js`, shared `nextEndsText`, `status` vs `position_state`, the grace-period-alerts query dropped). No behaviour change to the spec. |
| 4.5 | 2026-11-24 | ST-09 (EPIC-02, v9.18, BLG-UX-11): §3A built; build notes added; QD-04's failing request corrected to `GET /signals`, the request the Screener Hits card makes. No behaviour change to the spec. |
| 4.4 | 2026-11-18 | v9.18 design gate. (ST-09, BLG-UX-11) New §3A Quiet-Day Collapse: zero-state elements below the Today list fold into one "Nothing to show:" line with links (QD-01–QD-04). (ST-10, BLG-FE-308) New §4B One Grace Definition (`isInGrace`); §1A card renamed to the shipped "Positions to Watch" and redefined on it, linking to the grace view; Card 1 and Card 3 use it; Card 3 sub-label from `grace_days_remaining` (the `grace_end_date` it read is never returned). (ST-11, BLG-UX-13) §1B New signals rows gain "Plan this" for `new`/`watchlisted` (Product Owner decision); §13 bullet amended; TL-30. Design source: `docs/design/2026-11-18__release-v9.18/dashboard-quiet-day/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 4.3 | 2026-11-13 | ST-10 (EPIC-04, v9.17, BLG-FE-254): §1B Known Deviations added: DEV-EPIC04-ST10-01 (Stops moved written by both stop recompute paths per the 2026-11-13 ruling; TL-09's latest nightly run date read as today or the previous weekday (UTC), ruling 2026-11-13; `BLG-SPEC-238`). Deviation documentation only; no other text changed. |
| 4.2 | 2026-11-11 | v9.17 design gate. (ST-04, BLG-FE-257) Card 3 — In Grace Today: click target changes from `/risk` to `/Positions?grace=open`, the single grace view (`positions.md` v2.25 §Grace Period View). Count and next-expiry line unchanged. The Morning Briefing "Positions to Watch" card is already a count and a link and is unchanged. Design source: `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §5.3. Approved: Head of UX & Design and Product Owner, 2026-11-11. |
| 4.1 | 2026-11-09 | ST-06 (EPIC-02, v9.16, BLG-FE-254). §1B Group headers and TL-21: the Market regime header shows its name only, "Market regime", with no count, because its rows are the two markets, not items due. Clarification, no behaviour change. Recommended by the Frontend Specifications & UX Documentation Owner (agent-mediated, §5.3) after the EPIC-02 DoQ review; edited on user direction, 2026-11-09. |
| 4.0 | 2026-11-04 | ST-09 (EPIC-02, v9.15, BLG-SPEC-215) against the `site-structure-phase1` §2.2 brief. New §1B Today list ("Due today"), first on the page: Market regime (US, UK; unknown state kept), Exits due (the `getExitCondition` predicate, risk-off first, v9.10 sub-line kept), Grace ends today (`grace_days_remaining = 1`), Stops moved (needs `BLG-BE-205`'s read-only `stop_last_moved_date`/`previous_stop`; not rendered until then), New signals (screener order, no rank shown, "Research" link). Fixed group order, caps of 5 with "+N more", a one-line quiet-day state, loading/per-source error/all-failed states, and testable ACs TL-01..TL-29 for `BLG-FE-254`. The brief's "stop changes due" is met by the Grace ends today and Stops moved groups (Product Owner ruling 2026-11-04). Card 4 and the §1A Exit Conditions Met row merge into the list; §3 page order, §7 and §8 updated. §13: display-only, no new ranking, score or "do this" wording. Built by `BLG-FE-254` (v9.16); v3.11 layout stands until then. Head of UX & Design and Head of Specs Team review: see the v9.15 `qa_evidence_EPIC-02.md` ST-09 entry. |
| 3.11 | 2026-11-03 | v9.15 design gate — (ST-14, EPIC-02, BLG-FE-266) §6A What's New header drops the version suffix when the payload has no version; the sidebar footer shows the same version (`navigation.md` v1.8). Design source: `docs/design/2026-11-03__release-v9.15/site-structure-phase1/decision_record.md`. Head of UX & Design + Product Owner approved. Head of Specs Team confirmed. |
| 3.10 | 2026-10-29 | v9.14 design gate — (ST-03, EPIC-01, BLG-BE-193) §4 Card 4 gains a neutral UNKNOWN ? regime state with a ruling-dependent description. (ST-04/ST-05, EPIC-01, BLG-BE-194/BLG-BE-169) §4 Card 2 FX source sub-line when the FX rate is last-known or the fixed fallback. (ST-08, EPIC-01, BLG-FE-214) §4 Card 2 stale-price explanation moves from `title` to the card link's accessible description, with new copy and the light-theme amber pair. Design sources: `docs/design/2026-10-29__release-v9.14/market-regime-unknown/decision_record.md`, `.../fx-rate-source-indicator/decision_record.md`, `.../stale-price-marker/decision_record.md`. Head of UX & Design sign-off: 2026-10-29. Product Owner approved: 2026-10-29. Head of Specs Team confirmed. |
| 3.9 | 2026-10-12 | v9.12 design gate — (ST-24, EPIC-03, BLG-FE-210) §5 AI Daily Briefing `MONITOR` action badge `#D97706` → `#B45309` (`bg-amber-700`): white text 3.19:1 → 5.02:1, WCAG AA. Same rule as `BLG-FE-165` (v9.1, §9 v3.4); no new decision record. Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 3.8 | 2026-10-08 | v9.11 design gate — (ST-10, EPIC-02, BLG-BE-154) §4 Card 2 stale-price sub-line from `price_is_stale`; design source `docs/design/2026-10-08__release-v9.11/risk-price-integrity/decision_record.md`. (ST-15, EPIC-02, BLG-FE-204) §4 Card 5 three-way glyph and colour test the P&L rounded to 2 dp, so a value that displays as £0.00 is break-even; pre-existing `design_system.md` v1.21 rule, no new decision record. Head of UX & Design sign-off: 2026-10-08. Product Owner approved: 2026-10-08. Head of Specs Team confirmed. |
| 3.7 | 2026-10-06 | v9.10 design gate — (ST-09, EPIC-02, BLG-FE-199) §1A new conditional "Exit Conditions Met" full-width row above the five-card grid, sharing the `getExitCondition` predicate with the Positions exit dialog; each row links to `/#/Positions?exit={id}`. (ST-10, EPIC-02, BLG-FE-194) §4 Card 5 icon glyph made three-way (`Minus` for break-even). Head of UX & Design sign-off: 2026-10-06. Product Owner approved: 2026-10-06. Head of Specs Team confirmed. |
| 3.6 | 2026-10-01 | v9.9 design gate — Card 5 Recent Activity icon-badge colour fix (ST-35, EPIC-06, BLG-FE-192): icon background/foreground changed from two-way (`>= 0`) to three-way colour logic, giving `pnl === 0` a neutral slate treatment instead of the emerald (win) colour, matching the card's own P&L value text and `design_system.md`'s existing zero-neutral rule (§Consistency Rules → Number and Currency Formatting, v1.21). Design source: pre-existing canonical rule, no new decision record required — see Design Source (v3.6) above. Head of UX & Design sign-off: 2026-10-01. Product Owner approved: 2026-10-01. Head of Specs Team confirmed. |
| 3.5 | 2026-09-14 | v9.4 design gate — (ST-22, EPIC-05, BLG-AI-05): §5 Advisory Label now cites the new shared `AdvisoryBadge` component (`design_system.md` §Shared UI Components) as its first applied instance — no markup/visual change, page-local prose replaced with a component citation. (ST-25, EPIC-06, BLG-FE-174): confirmed this page's card-level loading skeletons already conform to the canonical loading-skeleton pattern (shared `Skeleton` primitive) — no content change. Design sources: `docs/design/2026-09-14__release-v9.4/ai-advisory-disclosure-badge/decision_record.md`, `docs/design/2026-09-14__release-v9.4/loading-skeleton-standardisation/decision_record.md`. Head of UX & Design sign-off: 2026-09-14. Product Owner approved: 2026-09-14. Head of Specs Team confirmed. |
| 3.4 | 2026-09-03 | v9.1 design gate — Advisory Label badge colour fix (ST-01, EPIC-01, BLG-FE-165): background darkened `bg-amber-600` (`#D97706`) → `bg-amber-700` (`#B45309`), white text unchanged — was 3.18:1 (FAIL vs. WCAG AA 4.5:1 for 12px semibold text), now 5.02:1 (PASS). Same amber hue family, one shade darker; no other property changed. Design source: `docs/design/2026-09-03__release-v9.1/dashboardhome-ai-advisory-badge-contrast/decision_record.md`. Head of UX & Design sign-off: 2026-09-03. Product Owner approved: 2026-09-03. Head of Specs Team confirmed. |
| 3.3 | 2026-08-14 | v8.8 design gate — §6A What's New Panel body source changed (ST-13, EPIC-03, BLG-FE-161): now reads a new `User Impact` column from `changelog.md`'s `### Changes shipped` table instead of `Description`; rows with an empty `User Impact` cell are excluded from the feed. `Description` unchanged, retained as the engineering record. No component/layout/rendering change to `WhatsNewCard.js` itself. Design source: `docs/design/2026-08-14__release-v8.8/whats-new-user-benefit-copy/decision_record.md`. Head of UX & Design sign-off: 2026-08-14. Product Owner approved: 2026-08-14. Head of Specs Team confirmed. |
| 3.2 | 2026-07-24 | v7.8 design gate — §6A What's New Panel added (ST-01, EPIC-01, BLG-FE-128): new full-width secondary-tier card below the Gate Progress Indicator strip, showing the most recent release's `### Changes shipped` entries parsed server-side from `docs/product/changelog.md` (no hardcoded copy, no manual re-wiring per release). `DataState` default sizing (loading/error/empty per `design_system.md`). Display-only, no dismiss/collapse, no navigation. Backend endpoint to parse the changelog does not exist yet — flagged as a sprint-execution implementation dependency requiring an API contract entry in the same commit. Design source: `docs/design/2026-07-24__release-v7.8/whats-new-panel/ux_spec.md`. Head of UX & Design sign-off: 2026-07-24. Product Owner approved: 2026-07-24. Head of Specs Team confirmed. |
| 3.1 | 2026-07-15 | v7.2 design gate — §1A Morning Briefing Section (ST-06, BLG-FE-111): enclosing panel added around the section (`bg-slate-100/60 dark:bg-slate-900/40`, explicit light/dark pair) to visually separate it from the session-summary grid; section label upgraded to `Sunrise` icon + `text-sm font-semibold` (from plain caption weight). §5 AI Daily Briefing Card: `Sparkles` icon added to the header, matching the "AI draft" badge convention, to share the same "intelligence section" visual language as the Morning Briefing panel. No change to any card's data, queries, or the `dashboard-retry-root` retry behaviour. Design source: dashboard-briefing-hierarchy/ux_spec.md. Approved: Product Owner 2026-07-15. Head of Specs Team confirmed. |
| 3.0 | 2026-07-15 | v7.2 design gate — §4A Card Empty States added (ST-05, BLG-FE-110): `DataState` gains a `compact` prop (non-breaking); applied to Open Positions, In Grace Today, and Recent Activity cards' zero-count states (icon + heading + body, no CTA), replacing bare muted text/raw-zero rendering. Portfolio Heat and Signal Status explicitly out of scope (0 is a meaningful value for both, not missing data). Morning Briefing sub-cards and AI Daily Briefing's existing empty state unchanged. Loading/error states unaffected. Design source: dashboard-empty-states/ux_spec.md. Approved: Product Owner 2026-07-15. Head of Specs Team confirmed. |
| 2.9 | 2026-07-13 | v7.0 sprint execution (ST-10, BLG-SPEC-73): Resolved the §6 Gate Progress Indicator copy divergence flagged at v2.7 — updated the Display table to document the shipped `GateProgressStrip.js` copy verbatim as canonical (`{closed}/{threshold} closed trades · {remaining} more to unlock quality insights`, `Quality insights unlocked ✓`) instead of the original, never-implemented `PT-04/SI-02`-coded wording. Removed the §6 Known Deviations note (superseded — no longer a deviation now that spec matches shipped code). No code change; `GateProgressStrip.js` and `tests/e2e/gate-progress.spec.js` were already correct. Wording-only change — FI-P3-02 exception applies (CLAUDE.md), code review of static JSX/text substitutes for staging sign-off. |
| 2.8 | 2026-07-12 | v7.0 design gate — Page-title light-theme contrast fix (ST-08, BLG-FE-95): `text-white` → `text-slate-900 dark:text-white` on the "Dashboard" `<h1>` (light-mode value was missing entirely; ~1.1:1 fail). Same defect class as BLG-FE-87/88, now extended to primary heading text (no prior token existed for this class). No layout change. Design source: `docs/design/2026-07-12__release-v7.0/heading-light-theme-contrast/decision_record.md`. Head of UX & Design sign-off: 2026-07-12. Head of Specs Team confirmed. |
| 2.7 | 2026-07-09 | ST-11 (BLG-QA-64, EPIC-03, v6.8) — Known Deviations added to §6 Gate Progress Indicator: shipped `GateProgressStrip.js` copy ("closed trades... quality insights", "Quality insights unlocked ✓") diverges from this section's specified copy ("{N}/20 trades (PT-04/SI-02 gate)", "Gate cleared ✓"). Filed as BLG-SPEC-73. No layout/behaviour change — text-only finding surfaced while fixing dark Playwright spec `gate-progress.spec.js`. |
| 2.6 | 2026-07-06 | v6.7 design gate — Advisory Label disclaimer light-theme fix (ST-02, BLG-FE-88): added `dark:` companion — `text-slate-700 dark:text-slate-300` (light-mode value was missing entirely; dark-theme value unchanged, already passing since v2.5/BLG-UX-01). No layout or badge change. Design source: `docs/design/2026-07-06__release-v6.7/secondary-text-contrast/ux_spec.md` §4. Head of UX & Design sign-off: 2026-07-06. Head of Specs Team confirmed. |
| 2.5 | 2026-07-02 | v6.4 design gate — Advisory Label disclaimer text contrast fix (ST-09, BLG-UX-01): `text-slate-500` → `text-slate-300` (≈2.7:1 → ≥4.5:1 on `bg-slate-800`, WCAG AA). No layout or badge change. Design source: `docs/specs/qa/ai_disclaimer_visibility_assessment.md` (finding C5, approved 2026-06-29). Head of UX & Design sign-off: 2026-07-02. Head of Specs Team confirmed. |
| 2.4 | 2026-06-26 | v6.3 design gate — §5 progressive disclosure added (ST-12, BLG-FE-80): AI Daily Briefing Card sections (Market Context, Suggested Actions) are individually collapsible; section header rows with ChevronDown/Right toggle; localStorage key ai-briefing-collapse-state-v1 persists state across reloads; default all expanded; §13 advisory label remains non-dismissible and always visible; Playwright test SC-BRIEF-01 required. Design source: morning-briefing-progressive-disclosure/ux_spec.md. Approved: Product Owner 2026-06-26. Head of Specs Team confirmed. |
| 2.3 | 2026-06-24 | v6.2 design gate — §5 AI Daily Briefing Card added (ST-07, BLG-FEAT-50): full-width card below session-summary cards; Regenerate button calls POST /ai/daily-briefing; summary paragraph + ordered action list with type chips (EXIT/ENTER/MONITOR/HOLD); advisory label non-dismissible; §13 compliant display-only; advisory=true verified client-side. Sections renumbered (old §5 Gate Progress→§6, §6 States→§7, §7 Navigation→§8, §8 Change Log→§9). Design source: ai-daily-briefing-card/ux_spec.md. Approved: Product Owner 2026-06-24. Head of Specs Team confirmed. |
| 2.2 | 2026-06-22 | v6.1 design gate — §5 Gate Progress Indicator added (ST-07, BLG-FE-78): compact full-width strip below session-summary cards showing closed-trade count vs 20-trade PT-04/SI-02 gate threshold; uses existing GET /portfolio/gate-metrics endpoint; display-only; error hidden silently. Sections renumbered (old §5→§6, §6→§7, §7→§8). Design source: gate-proximity-indicator/ux_spec.md. Approved: Product Owner 2026-06-22. Head of Specs Team confirmed. |
| 2.1 | 2026-06-19 | v6.0 design gate — §1A Morning Briefing Section added: new section at top of DashboardHome above existing cards; 5 intelligence cards (Screener Hits, Positions to Act On, Red Flags, Earnings Alert, Compliance); horizontal desktop layout, vertical mobile stack; per-card loading/error/empty state behaviour; Compliance card colour-coded by score. Design source: morning-briefing/ux_spec.md. Approved: Product Owner 2026-06-19. Head of Specs Team confirmed. |
| 2.0 | 2026-03-06 | Full rewrite for v1.9 EPIC-03 (ST-05). Dashboard Homepage session summary with 5 data cards. Governance header upgraded to Class 1 compliant format. Design source: docs/design/2026-03-06__release-v1.9/dashboard-home/ux_spec.md. |
| 1.0 | 2026-02-18 | Initial version (pre-governance, general portfolio overview). |
