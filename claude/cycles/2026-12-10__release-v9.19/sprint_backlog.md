**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Sealed
**Last Updated:** 2026-12-10
**Cycle:** 2026-12-10__release-v9.19
**Release:** v9.19
**Sprint Goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Backlog Slice Source:** Original: `claude/cycles/2026-12-10__release-v9.19/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (design gate corrections to ST-01, ST-03, ST-04, ST-05, ST-18, ST-19, ST-32)

# Sprint Backlog — 2026-12-10__release-v9.19

## Merge Order

**EPIC merge sequence:** EPIC-01 → EPIC-06 → EPIC-04 → EPIC-03 → EPIC-05 → EPIC-02.
- **EPIC-01** goes first. It owns `accessibility-axe-scan.spec.js`/`runAxeScan` (ST-11), `design_system.md`, `glossary.md`, `navigation.md`/`help.md`, `public/index.html`, the copy strings and their tests, the Dashboard components and `dashboard.md`, and the Positions page.
- **EPIC-06** goes second. It is governance only (`execution_prompt.md`, `release_planning_prompt.md` or `roadmap_prompt.md`, `.githooks/pre-commit`, `OPERATIONAL_GUIDE.md`, `prompt_change_log.md`).
- **EPIC-04** goes third. It is ops documents and static files; ST-26 rebases `public/index.html` on EPIC-01.
- **EPIC-03** goes fourth. It owns `data_model.md` (ST-21) and `metrics_definitions.md` (ST-22). ST-25 rebases on EPIC-06 and takes the next `OPERATIONAL_GUIDE.md` version (CLAUDE.md §8 step 2a per co-bumped file).
- **EPIC-05** goes fifth. ST-34 follows EPIC-01's ST-11 and ST-09. ST-32 and ST-36 take the next DS migration numbers after EPIC-03. It owns `TradeHistory.js` (ST-33).
- **EPIC-02** goes last. ST-15 follows ST-08, ST-18 rebases `TradeHistory.js`, `metrics_definitions.md` and the contracts, ST-13 migrates every toast caller on `main`, ST-20 tests the finished pages, and the visual baselines are regenerated last.

**Fallback:** EPIC-06 and EPIC-04 may merge ahead of EPIC-01 if ready; EPIC-01 then rebases `public/index.html`. **ST-16** may merge on its own at any point.

**`execution_state.json` owner:** EPIC-01. Every other EPIC branch checks whether the file exists before creating its own. If it exists, the branch appends its own section and never overwrites. No story is `deferred_at_planning` or conditional.

**Shared files across EPICs:**
- **`accessibility-axe-scan.spec.js`, `runAxeScan`** (EPIC-01 ST-11; EPIC-05 ST-34): EPIC-01 owns.
- **`public/index.html`** (EPIC-01 ST-01; EPIC-04 ST-26; EPIC-02 ST-14): EPIC-01 owns.
- **Dashboard and `dashboard.md`** (EPIC-01 ST-07; EPIC-03 ST-24; EPIC-05 ST-32; EPIC-02 ST-14): EPIC-01 owns.
- **`openapi.yaml`, `api_changelog.md`, contracts** (ST-18, ST-32, ST-24/ST-36 if they change a contract): take the union of paths and the highest version (CLAUDE.md §8 step 3).
- **`data_model.md`** (EPIC-03 ST-21; EPIC-05 ST-32, ST-36): EPIC-03 owns; EPIC-05 takes the next migration.
- **`metrics_definitions.md`** (EPIC-03 ST-22; EPIC-05 ST-36; EPIC-02 ST-18): EPIC-03 owns.
- **`TradeHistory.js`, `trade_history.md`** (EPIC-05 ST-33; EPIC-02 ST-18): EPIC-05 owns.
- **Governance files** (EPIC-06 ST-38–ST-40; EPIC-03 ST-25): EPIC-06 first. Commits are sequential; follow CLAUDE.md §6, and §8 step 2a per co-bumped file.
- **`.github/workflows/`** (ST-16, ST-20, ST-29, ST-37, ST-42): separate jobs or files where possible.
- **Visual baselines:** each EPIC regenerates what it changes after rebasing; EPIC-02 goes last.
- **`claude/backlog/backlog.md`:** follow-ups via `/backlog-add` only; run `scripts/check_backlog_item_integrity.py` after each §8 merge (step 2c).

Full detail: `sprint_planning_notes.md § Shared-File Ownership Advisory`.

## Sprint Scope

### EPIC-01 — Site Structure & Usability Phase 4, Stage 3: Clarity (build-and-ship)

**Maps to:** S2-01 – S2-12
**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 9.80 days
**Risk IDs:** RISK-01, RISK-02
**Execution sequence:** 1

#### ST-01 — Say in the app what it is for, explain its core terms, and use one product name

**Owner:** Head of UX & Design; Product Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-01` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None (first in EPIC-01)

**Notes:** Addendum: product name "Momentum Trading Assistant" (Product Owner, 2026-12-10); help view `/Help`, "How this works" (`help.md` v0.1, `navigation.md` v2.8). In-story: `glossary.md` §UI Labels label, `design_system.md` §Overview rename, and the three test files asserting "Position Manager" titles, all in the same commit. Owns `public/index.html` (shared with ST-14, ST-26).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-02 — Fix or remove the sidebar "Docs" link that points nowhere

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-02`

**Dependencies:** ST-01 (`/Help` view)

**Notes:** Points the link at `/Help`; updates `navigation.md` §Sidebar Footer.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-03 — Tell the user where their data goes, and fix two misleading labels

**Owner:** Head of UX & Design; AI Compliance & Governance Officer
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-03` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-01 (the data note is a `/Help` section, `help.md` §3.4)

**Notes:** Addendum: chat name "Ask the AI" (decided 2026-12-10). The data line covers all five AI surfaces: three `AiDisclaimer` callers, plus Trade History AI Journal Summary and Post-Trade Debrief through `AiDataNote`. `ticker_universe.md` v1.4 deactivate wording.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-04 — Decide one rule for strategy-rule references (§) in user-visible copy

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-04` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None (sweep before ST-05)

**Notes:** Addendum: rule decided (plain words in visible text, § only in a tooltip; Product Owner, 2026-12-10). AC 1 is met when ST-04 writes it, dated 2026-12-10, into `glossary.md` §UI Labels or `design_system.md`. Stored exit-reason values contain no `§`; `SECTION_8_*` constants are display only, so no migration is needed (AC 2 still asserts this in a test). Folds in `BLG-UX-06`'s and `BLG-UX-09`'s copy parts (named-file `Notes` lines). Sweep of 84 places in 15 files; RISK-02.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-05 — Plain-language copy fixes found by the content review

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-05` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-04 (same copy files and tests)

**Notes:** Addendum: new wording fixed per string in `plain-language-copy/decision_record.md` §3 (11 rows); Gate Progress and Reports header say "…enough to judge results" / "Trades needed to judge results".

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-06 — Adopt one written standard for error messages

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-06`

**Dependencies:** None (early, so later stories can cite it)

**Notes:** AC is a dated Head of UX & Design approval of the new `design_system.md` "Error messages" section. No design artefact (LL-v2.2-SP-01 advisory).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-07 — Mark up the Dashboard's section titles as headings

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-07`

**Dependencies:** None

**Notes:** Design Pre-Approved (`design_system.md` v1.28 typography rule). Visual baselines unchanged.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-08 — Give custom controls a visible focus ring and respect reduced motion

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-08`

**Dependencies:** None (before ST-11 and EPIC-02 ST-15)

**Notes:** `polish-and-motion` decision record: `FOCUS_RING` and the focus-appearance rule go in `design_system.md`. Primitives are out of scope (filed `BLG-FE-341`).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-09 — Replace the decorative gradient buttons with one solid primary button

**Owner:** Base44 Frontend Prompt Owner; Head of UX & Design
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-09`

**Dependencies:** None (before ST-11 and EPIC-05 ST-34)

**Notes:** Primary button is the neutral default variant (gate). 23 button class strings in 16 files; card surfaces are `BLG-FE-304`'s. Regenerates visual baselines.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-10 — Use tabular (fixed-width) numerals for every price, P&L, R and % figure

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-10`

**Dependencies:** None

**Notes:** Rule recorded in `design_system.md`; regenerates visual baselines.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-11 — Widen the CI accessibility scan to WCAG 2.2 rules, dialogs and transient states

**Owner:** QA & Testing Owner; Head of Engineering
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-11`

**Dependencies:** ST-08, ST-09

**Notes:** Owns `accessibility-axe-scan.spec.js`/`runAxeScan` this sprint; EPIC-05 ST-34 rebases (RISK-01). New findings fixed or baselined with a backlog item.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-12 — Run one manual keyboard, screen-reader and reflow pass against WCAG 2.2 AA

**Owner:** QA & Testing Owner; Head of UX & Design
**Estimated effort:** 1.50
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-12`

**Dependencies:** ST-01 – ST-11 (last in EPIC-01)

**Notes:** Human staging run (VoiceOver or NVDA), dated. Each failure is filed through `/backlog-add`.

**Staging-only ACs:** All ACs: manual human staging run (keyboard, screen reader, 320 px and 400% zoom reflow), recorded with its date in `docs/qa/`. If it is not done in-sprint, the ACs are `post-merge`, tracked by **BLG-QA-270** (source item stays open until met)

**Status at sprint open: ready**

---

### EPIC-02 — Site Structure & Usability Phase 4, Stage 4: Speed and Polish (build-and-ship)

**Maps to:** S2-13 – S2-20
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 6.45 days
**Risk IDs:** RISK-01, RISK-03, RISK-06
**Execution sequence:** 6

#### ST-13 — Split the JavaScript bundle by route and drop duplicate libraries to meet the performance budget

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-13`

**Dependencies:** None (first in EPIC-02)

**Notes:** RISK-03. Route-loading state with a 200 ms delay before the skeleton; keep React Router transition behaviour; Playwright check with throttled chunks (`polish-and-motion` §7). A revised budget needs the Head of Engineering's dated approval. Merges last, so it migrates any toast calls added by earlier EPICs.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-14 — Stop the Dashboard fetching the same data several times on load

**Owner:** Head of Engineering
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-14`

**Dependencies:** ST-13

**Notes:** Design Pre-Approved. Adds `<link rel="preconnect">` to `public/index.html` (rebase on EPIC-01 and EPIC-04).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-15 — Stop page headers starting invisible, so they do not delay the largest paint

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-15`

**Dependencies:** ST-08 (EPIC-01) on `main`

**Notes:** `PageHeader` has no entrance animation (gate).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-16 — Stop publishing the front-end source map on GitHub Pages

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-16`

**Dependencies:** None

**Notes:** May merge on its own ahead of the sequence.

**Staging-only ACs:** AC 1 (live `main.*.js.map` returns 404) is `post-merge`: it needs the next deploy from `main`. Tracked by **BLG-OPS-221** (source item stays open until met). The `deploy.yml` setting is verified in-sprint

**Status at sprint open: ready**

---

#### ST-17 — Remove the legacy placeholder data written to localStorage on every load

**Owner:** Head of Engineering
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-17`

**Dependencies:** None

**Notes:** One-release clean-up of the four keys, then removal (scope).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-18 — Separate price movement from currency movement in US trade P&L

**Owner:** Metrics Definitions & Analytics Owner; Head of Engineering
**Estimated effort:** 1.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-18` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** `metrics_definitions.md` §Price and Currency Effect written and signed before the build

**Notes:** Addendum: adds `price_effect_gbp`, `fx_effect_gbp` to `GET /trades` and `summary.us_price_effect_gbp`, `us_fx_effect_gbp`, `us_fees_gbp`, `us_split_trade_count`, `us_split_excluded_count` to `GET /analytics/metrics`, each in its contract and `openapi.yaml` in the same commit. No new route. Confirms that no `trade_history` row came from the legacy `portfolio_setup.py` path. RISK-06; slippage watch item. Owner normalised from "Metrics Definitions & Analytics Canonical Owner". CSV export follow-up filed (`BLG-FE-340`).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-19 — Show on Positions whether each position is getting closer to its stop

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-19` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** Addendum: decided, not built (Product Owner, 2026-12-10). AC 1 is met by `positions.md` v2.32 §Stop Direction; AC 2 does not apply in v9.19. The build is filed as `BLG-BE-240`. Estimate held at 1.00d (Product Owner).

**Staging-only ACs:** None (AC 2 not applicable)

**Status at sprint open: ready**

---

#### ST-20 — Test the phone path: 320 px reflow on every route, and the Telegram-link → Dashboard journey on a mobile profile

**Owner:** QA Lead
**Estimated effort:** 1.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-20`

**Dependencies:** EPIC-01 and ST-13 – ST-15

**Notes:** Last in the sprint. Known failures at introduction are listed with backlog IDs.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-03 — AI Output and Trade Data Correctness

**Maps to:** S2-21 – S2-25
**Owner:** Backend Engineering Patterns Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Owner
**Estimated effort:** 4.00 days
**Risk IDs:** RISK-04, RISK-05
**Execution sequence:** 4

#### ST-21 — INTC 2026-09-08 trade appears twice in trade history

**Owner:** Backend Engineering Patterns Owner; Data Model & Domain Schema Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-21`

**Dependencies:** None (first in EPIC-03)

**Notes:** RISK-04. The cause and both rows are recorded before any change; the row is deleted only with the user's dated go-ahead. A unique constraint takes the next DS migration (EPIC-03 owns `data_model.md`).

**Staging-only ACs:** AC 2 needs a production data change (Human-Delegation, with the user's dated go-ahead). If it is not done in-sprint, AC 2 is `post-merge`, tracked by **BLG-BE-228** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-22 — Debrief "R achieved" uses the position's starting stop but is compared with the plan's R target

**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-22`

**Dependencies:** R-basis ruling recorded first; ST-21

**Notes:** RISK-05. MU (2026-09-30) test built from its real figures (first-time-right #18). EPIC-03 owns `metrics_definitions.md`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-23 — Debrief number check leaves out the focus sentence on every trade that went to plan

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-23`

**Dependencies:** ST-21, ST-22

**Notes:** Cites `strategy_rules.md` §13.2 and the §13.5 row for the ST-06 debrief review (Condition 2). Logs numbers only, never the sentence.

**Staging-only ACs:** AC 1 needs the six trades' production debrief inputs (Human-Delegation, read only). AC 3 (regenerate the six debriefs) is `post-merge`: the fix must be deployed to production first. Tracked by **BLG-AI-35** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-24 — Dashboard briefing "Ask the AI" sends the summary as a string, so every question is rejected

**Owner:** Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-24`

**Dependencies:** None

**Notes:** Design Pre-Approved. API contract test against the real `ChatRequest` model. Owner normalised from "Frontend Specifications & UX Owner".

**Staging-only ACs:** AC 1 (a model answer from the Dashboard briefing card on staging) is staging-only, with the user's permission. If staging cannot run the branch before merge, AC 1 is `post-merge`, tracked by **BLG-FE-328** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-25 — Review a sample of real output soon after any change to AI-generated text ships

**Owner:** AI Compliance & Governance Officer; Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-25`

**Dependencies:** ST-22 (MU worked example)

**Notes:** RISK-07. Governance prompt edit (post-ship closure or delivery verification, Head of Specs Team decides) under the CLAUDE.md §6 checklist and the size budget. Rebase on EPIC-06 and take the next `OPERATIONAL_GUIDE.md` version (§8 step 2a). Cites §13.2 and the §13.5 ST-06 row.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-04 — Data Retention, Discoverability and Production Operations

**Maps to:** S2-26 – S2-31
**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead; Backend Engineering Patterns Owner
**Estimated effort:** 3.45 days
**Risk IDs:** RISK-04
**Execution sequence:** 3

#### ST-26 — Add noindex and a disallow-all robots.txt to the front end

**Owner:** Cybersecurity & Trust Lead; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-26`

**Dependencies:** None (early)

**Notes:** Interim step before `BLG-SEC-48` (v9.20). `public/index.html` is shared with EPIC-01 ST-01.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-27 — Red flag events retention policy

**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-27`

**Dependencies:** With ST-28

**Notes:** Gate met (restated AC: commit `59a28c4b`, 2026-05-22; v4.0). Owner normalised from "Head of Backend Engineering".

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-28 — Red flag events table archiving strategy

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-28`

**Dependencies:** With ST-27

**Notes:** Gate met (restated AC). Cross-references ST-27's policy.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-29 — Stop the weekly market-data volume check timing out on the production report

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-29`

**Dependencies:** None

**Notes:** Time a warm call and the query before choosing the fix (first-time-right #14).

**Staging-only ACs:** AC 1 and AC 2 need a production run. They are met in-sprint if a `workflow_dispatch` run on the EPIC branch exercises the fix. If the fix needs a backend deploy (index or query), they are `post-merge`, tracked by **BLG-OPS-223** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-30 — Confirm the v9.18 tables exist on production after deploy

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-30`

**Dependencies:** None (early)

**Notes:** Production read done by the user on 2026-12-10: `position_split_adjustments` matched DS-42; `loop_events` was absent, so the user ran the DS-43 Up Migration and re-checked. Record in `qa_evidence_EPIC-04.md` and banner `BLG-OPS-224` (named-file write).

**Staging-only ACs:** AC 1 production read: done by the user, 2026-12-10 (Human-Delegation complete); recorded in-sprint

**Status at sprint open: ready**

---

#### ST-31 — Populate the cost-by-feature-area report with a full month of production data

**Owner:** FinOps & Resource Architect; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-31`

**Dependencies:** None

**Notes:** November 2026 is the first complete month. Report: `docs/ops/cost_by_feature_area.md`.

**Staging-only ACs:** AC 1 needs a production read of November 2026 data (Human-Delegation). If not available in-sprint, AC 1 is `post-merge`, tracked by **BLG-OPS-201** (source item stays open until met)

**Status at sprint open: ready**

---

### EPIC-05 — Position, Test Reliability and Metric Fixes

**Maps to:** S2-32 – S2-37
**Owner:** Head of Engineering; QA & Testing Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 3.15 days
**Risk IDs:** RISK-01, RISK-04
**Execution sequence:** 5

#### ST-32 — Tell the user when a stock split is detected on a held position

**Owner:** Product Owner; Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-32` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** Addendum: written inside `detect_position_splits()` when `create_pending_split_adjustment()` returns `True` (four writer paths, once per split); alert type `split_to_confirm`, Telegram default On; Today group 2 "Split to confirm"; deep link `/Positions?split={position_id}`. Extend both CHECK constraints (next DS migration after EPIC-03), set `PREFERENCE_DEFAULTS`, update the "new types default Off" comment, update `dashboard.md` TL tests. `alert_type` in the alerts contract and `openapi.yaml`. §13.1/§13.2: no recommendation.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-33 — Make Trade History restore the stored rules option every time

**Owner:** Head of Engineering; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-33`

**Dependencies:** None

**Notes:** Owns `TradeHistory.js` this sprint; EPIC-02 ST-18 rebases.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-34 — Triage page-content incomplete colour-contrast on the non-strict axe scans and widen the strict set

**Owner:** QA & Testing Owner; Head of UX & Design
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-34`

**Dependencies:** ST-11 and ST-09 (EPIC-01) on `main`

**Notes:** Design Pre-Approved: existing tokens only; any new colour comes back as a filed item.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-35 — Repeat the Stop Freshness manual check with stamped positions

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-35`

**Dependencies:** None

**Notes:** Read-only staging query with the user's permission.

**Staging-only ACs:** AC 1 and AC 2 need a staging read (panel and query), with the user's permission. If not done in-sprint, they are `post-merge`, tracked by **BLG-QA-229** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-36 — "Alerts Dismissed (7d)" computation differs from its definition

**Owner:** Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-36`

**Dependencies:** None

**Notes:** If `read_at` is added: DS migration after EPIC-03's, contract and `openapi.yaml` in the same commit. Rebases `metrics_definitions.md` on EPIC-03.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-37 — numpy 2.5 needs Python 3.12; check pinned bumps resolve on the pinned Python before they land

**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-37`

**Dependencies:** None

**Notes:** Separate CI job or file.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-06 — Governance Process Fixes

**Maps to:** S2-38 – S2-42
**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 1.10 days
**Risk IDs:** RISK-07
**Execution sequence:** 2

#### ST-38 — Commit execution_state.json to main with the Executing status at sprint start

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-38`

**Dependencies:** None (first in EPIC-06)

**Notes:** `execution_prompt.md` edit under the CLAUDE.md §6 checklist; commit before ST-39.

**Staging-only ACs:** AC 2 is `post-merge`: shown at the next sprint start (v9.20). Tracked by **BLG-GOV-430** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-39 — Fail future-dated and round-number timestamps in the execution state consistency check

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-39`

**Dependencies:** ST-38 (same prompt, sequential bumps)

**Notes:** Run the new checks on 3 real states to confirm they stay quiet on good samples (first-time-right #3). No prompt size baseline raised.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-40 — Give Release Planning a seating tier for items a rebalance commits outside a programme phase

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-40`

**Dependencies:** None

**Notes:** Option (a) or (b), recorded with date and deciding roles (agent-mediated).

**Staging-only ACs:** AC 2 is `post-merge`: shown at the next `plan release` after a rebalance commits a P3 item. Tracked by **BLG-GOV-433** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-41 — Check at commit time that every backlog ID the diff mentions exists

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-41`

**Dependencies:** None

**Notes:** `.githooks/pre-commit` owned by EPIC-06. Must read open `origin/exec/**` branches.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-42 — Decide whether the strategy-copy lint should fail CI, and whether the 200-day MA belongs in the constants module

**Owner:** Head of Specs Team; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-42`

**Dependencies:** None

**Notes:** Dated ruling (agent-mediated Head of Specs Team), applied to the workflow, lint and constants.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

## Capacity Summary

| Metric | Value |
|--------|-------|
| Total confirmed capacity | ~24–28 working-day-equivalent units (28.00 ceiling) |
| Total estimated effort (in-scope) | 27.95 days (42 stories, 6 EPICs); all firm, none conditional |
| Utilisation | 99.8% of the band ceiling, above the 95% advisory buffer floor. Product Owner chose to proceed with ST-19 held at 1.00d, 2026-12-10 |
| Over-allocation | No |

## Items Deferred This Sprint

| Item | EPIC | Reason |
|------|------|--------|
| — | — | None. All 42 slice items are in scope. |

## Outstanding Actions at Planning Seal

| Action | Owner | Blocker? |
|--------|-------|---------|
| Human-Delegations at sprint start: ST-21 production comparison and the dated go-ahead for the data fix; ST-23 production debrief inputs; ST-31 November 2026 production cost read | Infrastructure & Operations Owner; AI Compliance & Governance Officer; FinOps & Resource Architect | No |
| ST-12 manual accessibility pass (human staging run) | QA & Testing Owner; Head of UX & Design | No |
| In-story sign-offs before build: ST-18 metric definition; ST-22 R-basis ruling; ST-06 dated approval | Metrics Definitions & Analytics Owner; Head of UX & Design | No |
| Staging-read permission: ST-24, ST-35 | Product Owner | No |
| Post-merge ACs tracked by their source items, which stay open until met: BLG-OPS-221 (ST-16 AC 1), BLG-AI-35 (ST-23 AC 3), BLG-GOV-430 (ST-38 AC 2), BLG-GOV-433 (ST-40 AC 2); and, if not met in-sprint, BLG-QA-270 (ST-12), BLG-BE-228 (ST-21 AC 2), BLG-FE-328 (ST-24 AC 1), BLG-OPS-223 (ST-29), BLG-OPS-201 (ST-31), BLG-QA-229 (ST-35) | Sprint Execution Engine; Post-Ship Closure Engine | No |
| For any other staging-only AC whose sign-off is deferred past merge, file a backlog item before the PR opens (CLAUDE.md §2) | QA & Testing Owner | No |
| `BLG-GOV-421` AC 3 check at the first in-sprint PR touching `claude/system/` (v9.18 Carry-Forward #3) | Sprint Execution Engine | No |
| HoST design session for ST-06 (LL-v2.2-SP-01, advisory) | Head of Specs Team | No |

---

## Product Owner Sign-Off

**Sprint goal confirmed:** Confirmed (as drafted), 2026-12-10
**Scope confirmed:** Confirmed: 42 stories across 6 EPICs in a single sprint; none deferred, none conditional, 2026-12-10
**Capacity confirmed:** Confirmed: 27.95 / 28.00 (99.8%), ST-19 held at 1.00d (the proposed 0.15d was declined), proceeding above the 95% buffer floor, 2026-12-10
**Deferred execution blockers accepted (if any):** N/A (none)
**Release-plan judgement calls:** Confirmed, 2026-12-10: `BLG-OPS-224` seated by override (v9.18 Carry-Forward #1); five P2 stories raised 0.5d → 1.0d (ST-21, ST-23, ST-24, ST-29, ST-34); `BLG-GOV-421` left out (its remainder is a check); `BLG-OPS-224`'s AC restated to record evidence in this cycle
**Pre-seal backlog filings:** BLG-BE-240, BLG-FE-340, BLG-FE-341 (design gate observations), authorised and filed 2026-12-10

### Named-file writes

- `BLG-UX-06` `Notes` line and `BLG-UX-09` `Notes` line: copy part delivered by ST-04's sweep. For information.
- `BLG-OPS-224` ✅ COMPLETE banner (ST-30 AC 2). For information.

No `claude/roadmap/*` write is planned. No `strategy_rules.md` write is planned. No write to an existing `backlog.md` item's `Scope`, `Acceptance Criteria` or `Gate criteria` field is planned.

For information, outside the named-file rule: ST-25, ST-38, ST-39 and ST-40 edit `execution_prompt.md`, `post_ship_closure.md` or `delivery_verification_prompt.md`, `release_planning_prompt.md` or `roadmap_prompt.md`, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist.

**Signed off by:** Product Owner
**Date:** 2026-12-10
