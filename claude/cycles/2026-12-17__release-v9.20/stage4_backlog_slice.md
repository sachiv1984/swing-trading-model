Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-17
Cycle: 2026-12-17__release-v9.20
Release: v9.20

# Backlog Slice — v9.20

<!-- release-plan-marker: RP:v9.20:2026-12-17__release-v9.20 -->

36 stories across 6 EPICs, 27.95 estimated days. The acceptance criteria below are the source of truth for Sprint Planning and Execution. Scope is sized to the top of the confirmed ~24–28 day capacity band, per the explicit user instruction "use full capacity" (2026-12-17).

**Ready pool:** 273 items, 129.05 days (after the STEP 4 calibration raises, applied to the whole pool before selection). Nothing is held by §1.4c step 0: the only open Phase 4 programme row, the access remedy, is provisional v9.20, this release.

**Selection method** (`release_planning_prompt.md` §1.4c, v2.77):
0. **Programme-phase hold (step 0):** none. The DL-089 Phase 4 plan's only open row is the conditional access remedy (`BLG-SEC-48`), provisional v9.20.
1. No ready P1 item (`BLG-FEAT-73` is gated). The 15 ready P2 items in ascending ID order: `BLG-AI-41`, `BLG-AI-42`, `BLG-BE-245`, `BLG-BE-246`, `BLG-BE-247`, `BLG-FE-342` (its P2 part: three forms), `BLG-FE-345`, `BLG-FE-350`, `BLG-FE-351`, `BLG-FE-357`, `BLG-OPS-226`, `BLG-OPS-227`, `BLG-QA-287`, `BLG-SEC-48` and `BLG-SEC-51`. `BLG-TECH-21` stays deferred (standing override). `BLG-GOV-430` is excluded: its remainder is v9.19 ST-38 AC 2, a check at this release's sprint start, not sprint work.
2. Step 1a, deferred lessons-learnt patch items targeted at v9.20: `BLG-GOV-435` (`LL-v9.19-P3-01`/`-03`) and `BLG-OPS-231` (`LL-v9.19-P3-04`).
3. Step 1b, current programme phase tier: the access-remedy row's only item, `BLG-SEC-48`, is already seated by step 1.
4. Step 1c, release-section commitments: none. v9.20 has no §3 release section (no rebalance ran; see `run_manifest.md`).
5. Overrides on the v9.19 closure's §6 Outstanding Actions (Product Owner to confirm): `BLG-FE-277` and `BLG-BE-215` (row 6, two spec deviations whose targets have passed; deadline "next Release Planning run") and `BLG-SPEC-245` (row 4, deadline v9.20). 1.15d.
6. A category-balanced, oldest-first round-robin over P3/P4, run until 0.05 days were left: pass 1 `BLG-BE-183`, `BLG-QA-230`, `BLG-OPS-53`, `BLG-SPEC-206`, `BLG-GOV-200`, `BLG-FE-229`, `BLG-AI-30`; pass 2 `BLG-BE-184`, `BLG-QA-231`, `BLG-OPS-208`, `BLG-SPEC-208`, `BLG-GOV-201`, `BLG-FE-230`, `BLG-AI-31`; pass 3 `BLG-BE-185`, `BLG-QA-232`.

**Where an item's own AC is stale, untestable, met elsewhere or names a cleared gate, the AC below restates it.** Each change from the source backlog item is marked *(restated)* with the reason. Scope bullets and ACs are copied from the source item; the source item stays authoritative for Problem text. **Planning estimate** is the figure used for capacity (calibrated where noted); **Effort** is the source item's field, unchanged.

**Calibration (STEP 4, whole pool before selection):** seven seated P2 items are raised one tier: ST-09 (`BLG-SEC-48`, 1.5d → 2.5d, live verification), and 0.5d → 1.0d for ST-11 (`BLG-BE-247`, staging and production reads), ST-14 (`BLG-AI-41`, production regeneration), ST-15 (`BLG-AI-42`, post-release review of real answers), ST-16 (`BLG-BE-245`, stored production rows), ST-17 (`BLG-BE-246`, production count) and ST-20 (`BLG-OPS-226`, production read and run). ST-24 (`BLG-SPEC-208`) carries its v9.15 raise. ST-03 and ST-21 are sweeps held at their estimate because the count is named (see each story).

**Split:** ST-05 seats only the P2 part of `BLG-FE-342` (the Exit dialog, Trade Plan and Trade Entry; 1.5d of the item's 3.5d), as the item's Effort note allows. The nine P3 forms stay in the backlog.

**Gates cleared this run (§1.3a):** none. No date-lapsed gate; all 12 "gating item shipped — verify" items keep an unmet condition. ST-22's AC naming the gate cleared on 2026-12-10 is restated.

**`strategy_rules.md` writes:** none planned.

**§13 clause-citation rule (v2.61):** ST-14 cites §13.2's AI-text sentence and the §13.5 ST-06 debrief row; ST-15 cites §13.2 and the §13.5 BLG-FEAT-50/51 row, and states no §13 clause names the market regime or the risk-off flag; ST-18 and ST-19 cite §13.2 and the §13.5 AI journal summary row. No other seated AC requires a §13 review.

**Post-merge, production and staging ACs (Sprint Planning STEP 6.2):** production: ST-09 (unauthenticated refusal on the live site and API), ST-11 (RLS read on production and staging), ST-14 (six production debriefs), ST-15 AC 3 (five real chat answers after release), ST-16 (stored-row recompute, with the owner's go-ahead), ST-17 (production count), ST-20 (the next scheduled volume check), ST-23 (production size snapshot run), ST-24 (live drift run, with the user's permission). Next-cycle: ST-34 AC 4 (the next rebalance appends its Skill-Silo row). Carried: `BLG-GOV-430` (v9.19 ST-38 AC 2) is checked at this release's sprint start. Sprint Planning marks each `post-merge` or files a tracking item.

**Conditional stories (§1.4b):** none. No seated item has a date gate inside the sprint window.

---

## EPIC-01 — Accessibility and Phone Layout Fixes (build-and-ship)

**Maps to:** S2-01 – S2-08
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Description:** Fix the WCAG 2.2 Level A and reflow failures the v9.19 journey checks found (keyboard sorting and row expansion, chart text alternatives, 320 px reflow, the three core-journey forms against the error-message standard), end the Daily Position Monitor journey quarantine, separate the Trade Reflections no-match state, and assert the button colours v9.13 left untested.
**Estimated days:** 5.75

---

### ST-01 — Make sortable table column headers work from the keyboard
**Source:** BLG-FE-345
**S2:** S2-01
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Sequencing:** First in EPIC-01: builds the shared sortable-header component; edits `TradeHistoryTable.js` before ST-02.
**UI-facing:** Yes
**Scope:**
- Put a `<button>` inside each sortable `<th>` (one shared sortable-header component), with `FOCUS_RING` and the existing sort icon
- Set `aria-sort` on the active column's `<th>`
- Remove the KNOWN entries for these headers in `tests/e2e/wcag22-journeys.spec.js`
**Acceptance Criteria:**
- Each listed header can be focused with Tab and sorts with Enter and Space (Playwright)
- The active column has `aria-sort="ascending"` or `"descending"`
- `wcag22-journeys.spec.js` reports no 2.1.1 finding for these pages with their KNOWN entries removed

---

### ST-02 — Let Trade History rows expand from the keyboard
**Source:** BLG-FE-351
**S2:** S2-02
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** After ST-01 (same file, `TradeHistoryTable.js`).
**UI-facing:** Yes
**Scope:**
- Make the chevron a `<button aria-expanded aria-controls>` (the pattern Alert History uses since v9.18 ST-01), keeping the row click for the mouse
- Remove the row entries from KNOWN in `tests/e2e/wcag22-journeys.spec.js`
**Acceptance Criteria:**
- Tab reaches each expandable row's toggle; Enter and Space expand and collapse it; `aria-expanded` follows (Playwright)

---

### ST-03 — Give every chart a text alternative
**Source:** BLG-FE-350
**S2:** S2-03
**Priority:** P2
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Sequencing:** Independent; edits `wcag22-journeys.spec.js` KNOWN entries, so merge in order with ST-01, ST-02 and ST-06.
**UI-facing:** Yes
**Note:** Count check (STEP 4 calibration, 2026-12-17): 18 files under `src/` import a Recharts chart component (the item says 15 chart components). Held at the item's estimate with the count named.
**Scope:**
- Give each chart a short name (`title`) and a one-sentence summary of what it shows (`desc`, or a visible summary linked by `aria-describedby`), written per `design_system.md` §Accessibility; record the rule there
- For charts whose data is not already on the page as text, add a "Show data" table or equivalent
- Remove the 1.1.1 KNOWN entries in `tests/e2e/wcag22-journeys.spec.js`; extend the journeys to any chart page not yet covered
**Acceptance Criteria:**
- Every rendered chart in `src/` has a non-empty accessible name and description (Playwright `chartsWithoutTextAlternative` reports none on every page that shows a chart)
- The rule is in `design_system.md` §Accessibility with its approval date

---

### ST-04 — Stop the Signals card and two Performance rows scrolling the page sideways on a 320 px phone
**Source:** BLG-FE-357
**S2:** S2-04
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Head of UX & Design; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Let each row wrap (or stack) below `sm`, keeping the order and touch targets
- Remove `Signals` and `Performance` from `KNOWN_FAILURES` in `tests/e2e/phone-reflow.spec.js`
**Acceptance Criteria:**
- SC-PHR-01 passes for Signals and Performance at 320 × 640 with no `test.fail()` marker
- No change to the desktop layout (existing Signals and Performance specs pass)

---

### ST-05 — Bring the Exit dialog, Trade Plan and Trade Entry forms into line with the error-message standard
**Source:** BLG-FE-342
**S2:** S2-05
**Priority:** P2
**Effort:** L (~3–4 days; can be split per form)
**Planning estimate:** 1.5d *(the P2 part only: 3 of the item's 12 forms, split per its own Effort note ("can be split per form"); the nine P3 forms stay in BLG-FE-342)*
**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Sequencing:** Independent within EPIC-01. The Exit dialog is also edited by ST-28 and the Trade Plan form by ST-29 (both EPIC-05), so whichever merges second rebases on the first.
**UI-facing:** Yes
**Note:** The Product Owner raised these three forms to P2 at the v9.19 EPIC-01 PR review (2026-12-11; ST-12 recorded WCAG 3.3.1/3.3.3 Fail on these core journeys). The other nine forms keep P3 and `Provisional-Target: TBD` in the source item.
**Scope:**
- For the Exit dialog, Trade Plan and Trade Entry forms only: inline messages with `aria-invalid` and `aria-describedby`; an error summary with focus move for multi-field forms; an enabled submit; wording per §Error Messages 3; whole-form failures shown in the form, not only in a toast *(restated: the P2 part of the source item)*
- Build the error summary as a shared component the nine remaining forms can reuse
- Remove these three forms' rows from §Error Messages 5; narrow `BLG-FE-342` to the nine remaining forms *(restated)*
**Acceptance Criteria:**
- Each of the three forms meets §Error Messages 1–4 (Playwright per form: a blocked submit shows the summary, focus moves to it, each summary link focuses its field, and the field has `aria-invalid="true"`) *(restated: three forms, not twelve)*
- §Error Messages 5 no longer lists the Exit dialog, Trade Plan or Trade Entry, and `BLG-FE-342` names only the nine forms still listed *(restated: "lists no form" is the source item's whole-item AC)*

---

### ST-06 — Make the WCAG 2.2 Daily Position Monitor journey reliable and end its quarantine
**Source:** BLG-QA-287
**S2:** S2-06
**Priority:** P2
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** QA & Testing Owner; Director of Quality
**Sequencing:** After ST-01–ST-03 (same spec file); the overlay wait applies to every overlay journey.
**UI-facing:** No
**Scope:**
- Reproduce with `--repeat-each` and the trace; tell an animation overlap from a real obscured row (record which)
- If animation: wait for the dialog's animations to finish (or for its final transform) before the Tab walk, in the journey or in `fixtures/wcag22-checks.js` for every overlay
- If real: fix the Daily Position Monitor so a focused row is never covered, and add the case to KNOWN until then, with its own item
- Remove the `FLAKY-QUARANTINE` `test.fixme` in `wcag22-journeys.spec.js` and move its row in `docs/testing/flaky_test_quarantine_process.md` out of Quarantined
**Acceptance Criteria:**
- The Daily Position Monitor journey passes 20 consecutive local runs in both themes (`--repeat-each=20`)
- The cause (animation or real) is recorded in this item
- No `FLAKY-QUARANTINE` marker remains for this journey

---

### ST-07 — Trade Reflections says "No closed trades yet" when a ticker search has no match
**Source:** BLG-FE-229
**S2:** S2-07
**Priority:** P3
**Effort:** XS (~0.25 day)
**Planning estimate:** 0.25d
**Owner:** Base44 Frontend Prompt Owner
**Sequencing:** Independent.
**UI-facing:** Yes
**Scope:**
- Separate no-match empty state with a clear-search action
**Acceptance Criteria:**
- [ ] With ≥1 closed trade and a non-matching search, the page shows a no-match message (Playwright)

---

### ST-08 — Assert the ST-25 colour changes that have no Playwright coverage
**Source:** BLG-QA-232
**S2:** S2-08
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** Independent; re-read the v9.19 primary-button change (ST-09, `BLG-FE-321`) before writing the expected colours.
**UI-facing:** No
**Note:** Premise check (2026-12-17): `tests/e2e/coloured-button-fills.spec.js` exists; 8 `hover:bg-rose-700` uses remain in `src/`; the Cash Management deposit fill is still `bg-emerald-700`. v9.19 ST-09 (`BLG-FE-321`) replaced gradient primary buttons, so confirm each expected colour against the current class before asserting it.
**Scope:**
- Extend `tests/e2e/coloured-button-fills.spec.js`: hover each of the seven rose-600 confirm buttons and assert `rgb(190, 18, 60)`; assert the deposit and withdraw submit fills and white text; assert Refresh Health's white text in dark theme
- Scoped axe colour-contrast on each, both themes
**Acceptance Criteria:**
- Each listed state has a passing Playwright assertion in CI
- No `color-contrast` violation on those buttons in either theme

---

## EPIC-02 — Access Control and Credential Hygiene

**Maps to:** S2-09 – S2-13
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner; Head of Backend Engineering
**Description:** Put access control in front of the site and the API (the DL-089 conditional access remedy), register the Supabase MCP sign-in, keep row-level security on for runtime-created tables, remove the unused bearer-token path, and run the secret scan before a PR opens.
**Estimated days:** 4.65

---

### ST-09 — Put access control in front of the front end and the API
**Source:** BLG-SEC-48
**S2:** S2-09
**Priority:** P2
**Effort:** M (~1–2 days)
**Planning estimate:** 2.5d *(raised one tier from 1.5d: live verification against the deployed site and API)*
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Sequencing:** First in EPIC-02: the access layer decides how CI, scheduled jobs and health checks authenticate. Human-Delegation for the provider set-up (the owner's accounts).
**UI-facing:** No
**Note:** This is the DL-089 Phase 4 programme plan's conditional access-remedy row, provisional v9.20. Setting up the provider is Human-Delegation: it runs in the owner's own accounts, and no governed routine creates or stores the credential (see `BLG-SEC-37`'s gate for the same rule).
**Scope:**
- Choose and set up an authenticating layer in front of the GitHub Pages site and the Render API (for example Cloudflare Access, or an authenticating proxy), so only the owner can load the app or call the API
- Keep CI, scheduled workflows and health checks working (service tokens or an allowlist), and document how they authenticate
- Update `credential_policy.md` §1.1, the threat model and the deploy/runbook docs; end the write-scope acceptance
**Acceptance Criteria:**
- An unauthenticated request to the site URL and to an API route is refused (recorded check, dated)
- The owner's browser, CI workflows and scheduled jobs still work (each listed with evidence)
- `credential_policy.md` §1.1 records the remedy as in place and the 2026-10-15 acceptance as ended

---

### ST-10 — Add the read-only Supabase MCP sign-in to the credential register
**Source:** BLG-SEC-51
**S2:** S2-10
**Priority:** P2
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Cybersecurity & Trust Lead
**Sequencing:** After ST-09 (same file, `credential_policy.md`).
**UI-facing:** No
**Scope:**
- Add a row for the Supabase MCP sign-in to `credential_policy.md`: owner, where it is stored, the configured scope versus the OAuth grant's scope, the rule that each query is shown to the user before it runs, and how to revoke it (`claude mcp remove supabase` plus revoking the app under Supabase account settings)
- Set a review or rotation rule
**Acceptance Criteria:**
- `credential_policy.md` lists the Supabase MCP sign-in with owner, both scopes, revocation steps and a review rule

---

### ST-11 — Turn on row-level security for every table the backend creates, and check it in CI
**Source:** BLG-BE-247
**S2:** S2-11
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: staging and production reads)*
**Owner:** Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner
**Sequencing:** Independent. Staging and production reads are Human-Delegation (read-only, query shown first).
**UI-facing:** No
**Note:** Count check (2026-12-17): 29 `CREATE TABLE IF NOT EXISTS` in `backend/database.py` and 12 in 7 other modules (`alerts_service`, `ticker_universe_service`, `screener_batch_service`, `saved_filters_service`, `ai_audit_service`, `watchlist_service`, `routers/digest.py`). `backend/mutants/` holds mutation-testing copies of those modules; the CI check must skip that folder.
**Scope:**
- Make every runtime `CREATE TABLE` also run `ALTER TABLE ... ENABLE ROW LEVEL SECURITY` (one shared helper, idempotent), including the 12 creators outside `database.py`
- Add a CI check (script plus test) that fails when a backend `CREATE TABLE` has no matching RLS step
- Run the same check on staging's Supabase project and enable RLS there if needed (Human-Delegation; read-only query first)
- Record the decision in `data_model.md`: every public table has RLS on with no policies; access is only through the backend's `postgres` role; a policy is added only if a table is ever served through the Supabase client API
- The CI check skips `backend/mutants/` (mutation-testing copies) *(restated: found at the count check)*
**Acceptance Criteria:**
- A test creates each table through its `ensure_*` function on a scratch Postgres and finds `relrowsecurity = true` on all of them
- The CI check fails on a deliberately added `CREATE TABLE` with no RLS step, and passes on the current backend
- `SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity;` returns no rows on production and staging, with the date of each read recorded

---

### ST-12 — Remove dead Base44 client methods and the unused bearer-token path
**Source:** BLG-FE-230
**S2:** S2-12
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Base44 Frontend Prompt Owner; Cybersecurity & Trust Lead
**Sequencing:** After ST-09 and ST-10 (same file, `credential_policy.md`).
**UI-facing:** No
**Scope:**
- Delete the uncalled methods, `getToken`/`setToken` and the `Authorization` header
- Note in `credential_policy.md` that the frontend sends only `X-API-Key`
**Acceptance Criteria:**
- [ ] No client method targets a route missing from `openapi.yaml`
- [ ] No request carries an `Authorization` header
- [ ] Full frontend and e2e suites pass

---

### ST-13 — Run the secret scan before a PR opens, and stop example UUIDs failing it
**Source:** BLG-OPS-231
**S2:** S2-13
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Sequencing:** Independent; edits `execution_prompt.md`, also edited by ST-33 (EPIC-06): commit in sequence, re-reading the Change Log top row before each bump (§9.1).
**UI-facing:** No
**Scope:**
- Make gitleaks available to the agent execution environment, or add a pre-PR step in `execution_prompt.md` that runs the scan over `origin/main..HEAD` and halts when the tool is missing, rather than skipping silently
- Decide (Cybersecurity & Trust Lead) whether `.gitleaks.toml` should allowlist UUID-shaped values for `generic-api-key` in `docs/reference/openapi.yaml` and `docs/specs/api_contracts/`, so a spec example does not need a per-commit fingerprint
**Acceptance Criteria:**
- A branch containing a UUID example value is scanned before its PR opens, in the execution environment, and the result is visible before `gh pr create`
- The allowlist decision is recorded with its owner and date; if adopted, a deliberately bad sample (a real-format API key in the same files) still fails the scan

---

## EPIC-03 — AI Output and Trade Data Correctness

**Maps to:** S2-14 – S2-19
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Description:** Fix the debrief, chat and Plan vs Reality defects found by v9.19's production debrief regeneration and staging checks, and close the journal-summary check's form (6) and sentence-boundary false results.
**Estimated days:** 5.00

---

### ST-14 — Label what each number in the debrief prompt is, so the focus sentence states it correctly
**Source:** BLG-AI-41
**S2:** S2-14
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: re-runs six production debriefs)*
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** First in EPIC-03 (debrief prompt). Production rows are read with Human-Delegation.
**UI-facing:** No
**Scope:**
- In `_FOCUS_AREA_USER_TEMPLATE`, label P&L as GBP and P&L % as the GBP return, the exit price as the fill, the stop at exit as the stop level (not the fill), and the notes as the user's own words, so note figures are attributed to the note
- Bump `PROMPT_VERSION`; update `trade_endpoints.md`
- Re-run the ST-23 reproduction (six production rows, real model, numbers and §13.2 checks) before and after
**Acceptance Criteria:**
- In the re-run, DELL's sentence does not call the trade a loss without saying it is the USD price move, and SNDK's does not give the stop level as the exit price
- At least as many of the six show a focus sentence as at v9.19 (11 of 12 runs), and every shown sentence passes the §13.2 parameter-change check and the prescriptive scan; the sign-off answers §13.2's AI-text sentence and the §13.5 ST-06 debrief row *(restated: §13 clause-citation rule, v2.61)*
- The number check is unchanged (no Condition 2 change)

---

### ST-15 — Give the chat the market regime and label the risk-off flag it reads
**Source:** BLG-AI-42
**S2:** S2-15
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: a post-release review of real chat answers)*
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Independent (chat prompt).
**UI-facing:** No
**Scope:**
- Add a market regime line to the chat context (US: SPY vs 200-day MA, UK: FTSE vs 200-day MA, risk-on / risk-off / unknown), from the same source the daily briefing uses
- Replace `risk_off=` with a labelled line, e.g. "market risk-off exit (strategy_rules.md §8.2): flagged / not flagged, as of the last risk-off run"
- Bump `CHAT_PROMPT_VERSION` and update `ai_endpoints.md`; name the §13 review the chat answers to (the post-release STEP 12.7 review applies)
**Acceptance Criteria:**
- A test asserts the chat context carries the regime for each market with an open position, and no raw `risk_off=` field
- With a risk-off regime and a position flagged, the context states both; with a stale (unflagged) position in a risk-off market, the context shows the regime so the two can be told apart
- 5 real chat answers to regime questions are reviewed after release (STEP 12.7) and recorded in `docs/governance/ai_output_review.md`
- The §13 review named in `ai_endpoints.md` cites §13.2's AI-text sentence (which names the chat) and the §13.5 BLG-FEAT-50/51 row; no §13 clause names the market regime or the risk-off flag *(restated: §13 clause-citation rule, v2.61)*

---

### ST-16 — Make the Plan vs Reality panel compare R with the plan target on the plan's stop
**Source:** BLG-BE-245
**S2:** S2-16
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: recomputes stored production rows)*
**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Sequencing:** Independent; the stored-row recompute needs the owner's dated go-ahead.
**UI-facing:** Yes
**Scope:**
- Apply the debrief basis to `compute_plan_vs_reality()`: the plan stop when the plan has an `r_target` and a stop below entry, else `positions.initial_stop`, and return which basis was used
- Show the basis in the panel when it is the plan stop, in the debrief's wording
- Recompute the stored `plan_vs_reality` for existing plan-linked trades (5 in production on 2026-12-15) with the owner's dated go-ahead, or state why not
- Update `metrics_definitions.md`, the trade contract and the Trade History page spec
**Acceptance Criteria:**
- MU (2026-09-30) shows +2.24R and +0.04R vs target in the panel, in a test built from its real figures
- A trade with no plan, no plan stop, a plan stop at or above entry, or no R target keeps its current figures
- The stored rows are recomputed, or the decision not to is recorded with its reason
- The panel and the debrief show the same R achieved for the same trade

---

### ST-17 — Stop the debrief summary saying a stop was hit when the exit was far above it
**Source:** BLG-BE-246
**S2:** S2-17
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: read-only production count)*
**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Sequencing:** After ST-14 (both edit the debrief focus-area prompt inputs and `PROMPT_VERSION`).
**UI-facing:** Yes
**Scope:**
- Decide (Metrics Definitions & Analytics Owner) when a recorded stop counts as the one that closed the trade: for example, the exit price is at or below the stop, or within a set tolerance above it (gap fills, as DELL 2026-09-24 exited at $540.50 under a $548.50 stop)
- When it does not, state the exit reason without naming the stop ("exited at $105.50 (Trailing Stop)"), and tell the focus-area prompt the recorded stop was not the exit level, or leave it out
- Count closed trades whose `current_stop` is far below a stop-type exit price (read-only production query) to see how many debriefs are affected
- Update `trade_endpoints.md` (debrief `summary_text`) and bump `PROMPT_VERSION` if the prompt inputs change
**Acceptance Criteria:**
- A test built from INTC 2026-09-08's real figures produces a summary that does not say the $60.83 stop was hit
- A trade that exits at or just under its stop (DELL 2026-09-24's figures) still says the stop was hit
- The count of affected production trades is recorded in this item or the ops record

---

### ST-18 — Journal summary check: form (6) noun false positives and reported-speech gaps
**Source:** BLG-AI-30
**S2:** S2-18
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** Ruling first (AI Compliance & Governance Officer); one ruling can cover ST-19 too.
**UI-facing:** No
**Scope:**
- Ask the AI Compliance & Governance Officer whether to narrow form (6) (e.g. require a determiner or object after the verb) and to limit (ii) to the trader or notes as speaker and to the reported clause only
- Implement the ruled forms; add the sentences above as cases
**Acceptance Criteria:**
- The ruling is recorded before the code change, and answers §13.2's AI-text sentence (which names the journal summary) and the §13.5 AI journal summary row *(restated: §13 clause-citation rule, v2.61)*
- Each sentence above gets the result the ruling assigns, in a test
- Every ST-15, v9.13 ST-18 and v9.15 ST-25/ST-27 case keeps its result

---

### ST-19 — Journal summary check: past-tense "cut" and abbreviation or line-break sentence ends
**Source:** BLG-AI-31
**S2:** S2-19
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Sequencing:** After ST-18 (same form (6) and `_in_reported_speech()` code).
**UI-facing:** No
**Scope:**
- Ask the AI Compliance & Governance Officer how form (6) treats verbs whose past tense matches the imperative, and whether abbreviations and single line breaks end a sentence
- Implement the ruling and correct the contract's past-tense statement
**Acceptance Criteria:**
- The ruling is recorded before the code change, and answers §13.2's AI-text sentence and the §13.5 AI journal summary row (this cycle's ST-18 ruling may cover both) *(restated: §13 clause-citation rule, v2.61)*
- Each sentence above gets the ruled result, in a test
- Every ST-15, v9.13 ST-18 and v9.15 ST-25/ST-27 case keeps its result

---

## EPIC-04 — Production Operations and Data Records

**Maps to:** S2-20 – S2-24
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect; Data Model Owner
**Description:** Find the Yahoo failure rise, correct the hosting-plan docs, define the remaining log retention, take a second database size reading, and make the first live data-model drift run.
**Estimated days:** 3.65

---

### ST-20 — Find why Yahoo failures rose to 286 a week, 13 times the baseline
**Source:** BLG-OPS-226
**S2:** S2-20
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d: production log read and a following production run)*
**Owner:** Infrastructure & Operations Owner
**Sequencing:** First in EPIC-04. Production `api_call_log` read is Human-Delegation.
**UI-facing:** No
**Scope:**
- Read the production weekly report's `by_feature` failure counts (or `api_call_log` failures by feature and day, read-only) for the week to 2026-12-14
- Find the cause per failing feature (a Yahoo block or burst, a ticker format, a code change since 2026-11-24) using the cause-separating queries of BLG-OPS-217
- Fix the cause, or document it as expected and re-record §4 with the reason
**Acceptance Criteria:**
- Failures by feature for the week are recorded in `data_pipeline_cost_baseline.md`, with the cause of each feature's rise
- The next scheduled `market-data-volume-check.yml` run after the fix reports Yahoo failures within 2x the §4 baseline, or §4 is re-recorded with a documented reason

---

### ST-21 — Correct the hosting docs that say production is on Render Starter, and keep the free instance awake for the scheduled checks
**Source:** BLG-OPS-227
**S2:** S2-21
**Priority:** P2
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Sequencing:** Independent; the plan decision needs the FinOps & Resource Architect.
**UI-facing:** No
**Note:** Count check (2026-12-17): `grep -rli starter docs/ | xargs grep -il render` lists 15 documents, matching the item's "about 15". Held at the item's estimate.
**Scope:**
- Correct every document that states the production plan, recording the free plan, its sleep behaviour and the date it was confirmed; mark superseded reasoning instead of rewriting dated reviews
- Decide, with the FinOps & Resource Architect, whether to stay on the free plan; if staying, decide whether scheduled jobs that call the API should wake it first (as ST-29's volume check now does) and record the decision
- Record in `health-check-alert.yml`'s header comment that GitHub's schedule does not run it every 15 minutes
**Acceptance Criteria:**
- `grep -rli starter docs/ | xargs grep -il render` lists only documents that say production was once described as Starter, or that discuss Starter as an option
- The plan decision and the wake-up rule for scheduled jobs are recorded in `docs/ops/`, with the date and the deciding owner

---

### ST-22 — Application log retention policy expansion (Supabase + claude_audit_log)
**Source:** BLG-OPS-53
**S2:** S2-22
**Priority:** P3
**Effort:** S (~1 day)
**Planning estimate:** 1d
**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Sequencing:** Independent.
**UI-facing:** No
**Note:** The `claude_audit_log` half of the scope is already met: `docs/governance/ai_audit_log_retention_policy.md` sets a 12-month rolling retention with an automated purge (backlog audit 2026-08-13). The gate was cleared 2026-12-10 by Release Planning `2026-12-10__release-v9.19` (§1.3a disposition (a)).
**Scope:**
- Cite the existing `claude_audit_log` policy (`docs/governance/ai_audit_log_retention_policy.md`, 12 months rolling) rather than define a second one *(restated: half pre-met)*
- Define Supabase query log retention consistent with data privacy obligations
- Define archiving trigger (log volume threshold or time-based)
- Document policy in docs/operations/
**Acceptance Criteria:**
- Retention policy document produced covering Supabase query logs, and citing the existing `claude_audit_log` policy *(restated: half pre-met)*
- Archiving cadence defined
- Gate condition (6+ months of audit log data): met; cleared 2026-12-10 (`claude_audit_log` introduced 2026-05-28, commit `1381d82d`) *(restated: names a cleared gate; §1.3a bound 5)*

---

### ST-23 — Re-run the production database storage snapshot quarterly
**Source:** BLG-OPS-208
**S2:** S2-23
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Infrastructure & Operations Owner
**Sequencing:** After ST-21 (records against the corrected hosting picture). Production workflow run is Human-Delegation.
**UI-facing:** No
**Scope:**
- Add a quarterly `schedule` to `db-storage-size-snapshot.yml` (it is `workflow_dispatch` only), or a calendar reminder, and run it now
- Append each reading, with the largest tables, to `cloud_infra_spend_by_epic.md`
**Acceptance Criteria:**
- A second production size reading is recorded with its run ID, and the next quarterly run is scheduled

---

### ST-24 — First live run of check_data_model_drift.py's default-mismatch comparison
**Source:** BLG-SPEC-208
**S2:** S2-24
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 1d *(raised one tier from 0.5d at v9.15–v9.19: live database run; carried)*
**Owner:** Data Model & Domain Schema Owner
**Sequencing:** Independent. Needs the user's permission for the live run (staging; production if permitted).
**UI-facing:** No
**Scope:**
- With the user's permission, run `python3 scripts/check_data_model_drift.py docs/specs/data_model.md` read-only against staging (and production, if permitted)
- Triage every default mismatch: correct `data_model.md`, or record it as a known false positive in §Drift Detector Triage
**Acceptance Criteria:**
- The run is recorded with its date and target environment
- Every reported default mismatch has a recorded disposition

---

## EPIC-05 — Positions, Trade Plans, Alerts and Exits

**Maps to:** S2-25 – S2-32
**Owner:** Head of Backend Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Description:** Fix the grace-period day numbering, give the daily summary its promised figures, log failed override writes, add a Rebalance Exit reason, resolve two open spec deviations (trade plan snapshot, grace view plan link), cover 15 state-changing actions with Playwright, and fix the grace-panel flaky test.
**Estimated days:** 5.75

---

### ST-25 — Grace-period warning numbers days differently from the Positions page
**Source:** BLG-BE-183
**S2:** S2-25
**Priority:** P3
**Effort:** XS (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner
**Sequencing:** Before ST-26 (both edit `alerts_service.py` and `NotificationPreferences.js`).
**UI-facing:** Yes
**Scope:**
- Use entry-day-is-Day-1 numbering in the alert message and context
- Preference copy: "Notify on the last 2 days of the grace period", built from `GRACE_PERIOD_DAYS`
**Acceptance Criteria:**
- [ ] For a position on its last grace day, feed/email and Positions show the same day number
- [ ] Preference copy contains no hard-coded day numbers

---

### ST-26 — Daily Portfolio Summary notification carries only an open-position count
**Source:** BLG-BE-184
**S2:** S2-26
**Priority:** P3
**Effort:** S (~1 day)
**Planning estimate:** 1d
**Owner:** Product Owner; Backend Engineering Patterns Owner
**Sequencing:** After ST-25.
**UI-facing:** Yes
**Scope:**
- Add total unrealised P&L (GBP), the day's change, positions within the stop-approach threshold and grace periods ending in ≤2 days, from existing computations; numeric only
**Acceptance Criteria:**
- [ ] The daily summary row and email contain the 5 fields (unit test)
- [ ] No narrative text is generated

---

### ST-27 — Log and count failed red-flag override writes instead of discarding them
**Source:** BLG-BE-185
**S2:** S2-27
**Priority:** P3
**Effort:** XS (~0.25 day)
**Planning estimate:** 0.25d
**Owner:** Backend Engineering Patterns Owner
**Sequencing:** Independent; adds a `GET /health` field (contract and `openapi.yaml` in the same commit).
**UI-facing:** No
**Scope:**
- Keep it non-blocking; log at WARNING with ticker and event type; expose a failure count on `GET /health`
**Acceptance Criteria:**
- [ ] A forced insert failure produces a log line and increments the count (unit test)

---

### ST-28 — Add a seventh exit_reason, "Rebalance Exit", for §8.4 exits
**Source:** BLG-SPEC-206
**S2:** S2-28
**Priority:** P3
**Effort:** S (~1 day)
**Planning estimate:** 1d
**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Sequencing:** Before ST-31; touches `ExitModal`, also edited by ST-05 (EPIC-01).
**UI-facing:** Yes
**Scope:**
- Add "Rebalance Exit" (category "§8.4 Month-end rebalance exit") to `backend/exit_reasons.py`, `data_model.md` §3 with a DS-xx constraint update, `metrics_definitions.md` §Exit Condition Category and `src/constants/exitReasons.js` (label, short label, badge colour per the exit-reason-badges decision record)
- Offer it in `ExitModal`; pre-select it when exiting from an `exit_rebalance` signal
**Acceptance Criteria:**
- `POST /positions/{id}/exit` and the CHECK constraint accept the value
- `tests/test_exit_reason_values.py` and `tests/e2e/exit-reason-badges.spec.js` cover it

---

### ST-29 — Trade Plan edit: clear the stored pre-entry snapshot when the form has no result
**Source:** BLG-FE-277
**S2:** S2-29
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner
**Sequencing:** Independent; touches `TradePlan.js`, also edited by ST-05 (EPIC-01).
**UI-facing:** Yes
**Note:** Seated by override on v9.19 closure §6 row 6 (deviation review 2026-12-17, Finding 2: `DEV-v9.16-ST05-01`'s v9.17 target has passed; deadline: next Release Planning run). Product Owner to confirm.
**Scope:**
- Decide how to clear the snapshot on edit. One option is a named PUT exception where an explicit `null` clears this field, documented in `trade_plan_endpoints.md` and `openapi.yaml`. The other is to amend §5e.
- Implement the decision in `TradePlan.js` and `backend/routers/trade_plans.py` / `database.update_trade_plan`, or amend the spec.
**Acceptance Criteria:**
- An edited plan saved with no panel result stores no snapshot (backend test + Playwright), or the Frontend Specifications & UX Documentation Owner amends §5e
- `DEV-v9.16-ST05-01` is marked resolved in `trade_plan.md` Known Deviations

---

### ST-30 — Give the Positions grace view a trade plan link for every in-grace position
**Source:** BLG-BE-215
**S2:** S2-30
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Engineering
**Sequencing:** Independent; if a route changes, the contract, `openapi.yaml` and `backend/routers/test.py` change in the same commit.
**UI-facing:** Yes
**Note:** Seated by override on v9.19 closure §6 row 6 (deviation review 2026-12-17, Finding 2: `DEV-EPIC01-ST04-01`'s v9.18 target has passed; deadline: next Release Planning run). Product Owner to confirm.
**Scope:**
- Return the trade plan link and summary for every open in-grace position, either by adding an option to `GET /positions/grace-period-alerts` (for example `?all=true`) or by adding `trade_plan_id` and the summary to `GET /positions`
- Update the API contract and `docs/reference/openapi.yaml` in the same commit, and the endpoint test entry if a route changes
- Switch `GracePeriodView` to the new data and close DEV-EPIC01-ST04-01's labelled fields
**Acceptance Criteria:**
- An in-grace position with 6 days left and a linked plan shows the Thesis, Stop and R-target block and a "View Trade Plan" link in the grace view (Playwright)
- One with no plan shows "No trade plan linked."
- `positions.md` DEV-EPIC01-ST04-01 is marked resolved

---

### ST-31 — Add Playwright coverage for 15 uncovered state-changing actions
**Source:** BLG-QA-230
**S2:** S2-31
**Priority:** P3
**Effort:** M (~1-2 days)
**Planning estimate:** 1.5d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** After ST-28 (the Exit modal submit it covers changes there).
**UI-facing:** No
**Scope:**
- A test per uncovered action (inventory rows 2, 6, 7, 8, 11, 16, 17, 19, 24, 26, 30, 34, 39, 46, 52) asserting method, path and body
- Mock `/positions/{id}/mark-reviewed` in `position-review-cadence-nudge.spec.js` SC-RCN-06, whose PATCH is unanswered today
**Acceptance Criteria:**
- Each listed action is Covered in the regenerated inventory
- SC-RCN-06's PATCH receives a mocked response

---

### ST-32 — Fix the intermittent viewport check in the grace-panel deep-link test
**Source:** BLG-QA-231
**S2:** S2-32
**Priority:** P3
**Effort:** S (~0.5 day)
**Planning estimate:** 0.5d
**Owner:** Director of Quality; QA & Testing Owner
**Sequencing:** Independent.
**UI-facing:** No
**Scope:**
- Find why the highlighted card is sometimes not scrolled into view (scroll timing vs. layout settling after the Positions list renders) and fix the test or the scroll
- Decide quarantine per the Flaky-Test Disposition Addendum if the fix is not immediate, and record the incident against BLG-QA-75's gate
**Acceptance Criteria:**
- SC-GPL-01 passes in 20 consecutive local runs under `--repeat-each=20 --workers=4`
- The quarantine process doc's Currently-Known Flaky Tests section reflects the outcome

---

## EPIC-06 — Governance Process and Record Fixes

**Maps to:** S2-33 – S2-36
**Owner:** Head of Specs Team; PMO Lead
**Description:** Add the two missing execution-state checks, automate the Skill-Silo rolling average, slim the QA evidence template, and register the Help page spec.
**Estimated days:** 3.15

---

### ST-33 — Fail unfiled cycle escalations and unmerged stories under a merged EPIC in the execution state check
**Source:** BLG-GOV-435
**S2:** S2-33
**Priority:** P3
**Effort:** S (~0.5d)
**Planning estimate:** 0.5d
**Owner:** Head of Specs Team
**Sequencing:** First in EPIC-06; edits `execution_prompt.md` §9.2 (see ST-13).
**UI-facing:** No
**Scope:**
- Add a check: fail any `ESC-EXEC-*` key in `open_escalations` whose `cycle` is this cycle and which has no `## <ID>` heading in the sibling `execution_escalations.md`
- Add a check: fail any EPIC whose `pr_status` is `merged` while its own `status`, or any story's `status` other than `returned_to_backlog` or `deferred_at_planning`, is not `merged`
- Name both checks in `claude/system/execution_prompt.md` §9.2, applying the CLAUDE.md §6 checklist and the prompt size budget
**Acceptance Criteria:**
- A fixture with an unfiled this-cycle escalation makes the script exit non-zero, naming the ID
- A fixture with a merged EPIC holding a `done` story makes the script exit non-zero, naming the EPIC and story; `returned_to_backlog` and `deferred_at_planning` stories pass
- The script passes on the sealed `2026-12-10__release-v9.19` `execution_state.json`
- `execution_prompt.md` §9.2 names both checks, with no prompt size baseline raised; results recorded in the executing cycle's QA evidence log

---

### ST-34 — Skill-Silo rolling-average automation
**Source:** BLG-GOV-200
**S2:** S2-34
**Priority:** P3
**Effort:** S (~0.5-2 days)
**Planning estimate:** 1.25d
**Owner:** Metrics Definitions & Analytics Owner
**Sequencing:** Independent; edits `roadmap_prompt.md` (CLAUDE.md §6 checklist).
**UI-facing:** No
**Note:** ACs added 2026-12-17 at v9.19 post-ship closure (§6 age-limit disposition: keep, with ACs), so the item is ready for the first time. AC 4 is a next-rebalance AC (post-merge).
**Scope:**

**Acceptance Criteria:**
*ACs added 2026-12-17 by the PMO Lead at the item owner's direction (the user, in session), post-ship closure `2026-12-10__release-v9.19` §6 (age-limit disposition: keep, with ACs).*
- A structured per-rebalance record (one row per rebalance: cycle, date, Skill-Silo %) exists, backfilled for at least the last 3 rebalances from the decision log
- A script computes the rolling 3-rebalance average from that record, and a unit test covers it, including a record with fewer than 3 rows
- `roadmap_prompt.md` STEP 7.1 reads the script's output instead of re-deriving the average from decision-log prose, with the CLAUDE.md §6 checklist applied and no prompt size baseline raised
- The next rebalance appends its row and reports the same average the script prints; recorded in that cycle's run manifest

---

### ST-35 — QA evidence log template consolidation
**Source:** BLG-GOV-201
**S2:** S2-35
**Priority:** P3
**Effort:** S (~0.5-2 days)
**Planning estimate:** 1.25d
**Owner:** QA Lead
**Sequencing:** Independent; edits `qa_evidence_template.md` (CLAUDE.md §6 checklist). Use the new template for this cycle's later EPIC logs only if it lands before they are created.
**UI-facing:** No
**Note:** ACs added 2026-12-17 at v9.19 post-ship closure (§6 age-limit disposition: keep, with ACs), so the item is ready for the first time.
**Scope:**

**Acceptance Criteria:**
*ACs added 2026-12-17 by the PMO Lead at the item owner's direction (the user, in session), post-ship closure `2026-12-10__release-v9.19` §6 (age-limit disposition: keep, with ACs).*
- `claude/system/templates/qa_evidence_template.md` moves the guidance text that every EPIC log repeats (result-value notes, sign-off instructions) into a section the logs reference, so a new EPIC log carries only EPIC-specific content
- Every field and checkbox that Delivery Verification STEP -1 and STEP 2.1–2.3 read is still present in a log created from the new template
- A log created from the new template for a sample EPIC is at least 30% shorter than the v9.19 `qa_evidence_EPIC-06.md` it is modelled on, with the comparison recorded in the executing cycle's QA evidence log
- The CLAUDE.md §6 checklist is applied to the template change

---

### ST-36 — Register the Help page spec in the Specs Index
**Source:** BLG-SPEC-245
**S2:** S2-36
**Priority:** P3
**Effort:** XS (<1h)
**Planning estimate:** 0.15d
**Owner:** Head of Specs Team
**Sequencing:** Independent.
**UI-facing:** No
**Note:** Seated by override on v9.19 closure §6 row 4 (deadline v9.20). Product Owner to confirm.
**Scope:**
- Review the file and add it to `Specs_Index.md` §8b Frontend — Pages, with its owner and status
**Acceptance Criteria:**
- `python3 scripts/check_specs_index_freshness.py` passes with no ADDITIONS
- The §8b row names the file's owner; the change is recorded in the executing cycle's QA evidence log

---
