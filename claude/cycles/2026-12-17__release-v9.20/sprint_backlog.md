**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Sealed
**Last Updated:** 2026-12-17
**Cycle:** 2026-12-17__release-v9.20
**Release:** v9.20
**Sprint Goal:** Put access control in front of the site and the API, which closes the last open row of the DL-089 Phase 4 programme plan. Fix the WCAG 2.2 Level A and 320 px reflow failures that v9.19 recorded, including the three core-journey forms. Correct the v9.19 debrief, chat, Plan vs Reality and production-operations defects so that AI output, trade figures and production records are right.
**Backlog Slice Source:** Original: `claude/cycles/2026-12-17__release-v9.20/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (design gate corrections to ST-03, ST-05, ST-07, ST-09, ST-16, ST-17, ST-25, ST-26)

# Sprint Backlog — 2026-12-17__release-v9.20

## Merge Order

**EPIC merge sequence:** EPIC-01 → EPIC-06 → EPIC-02 → EPIC-03 → EPIC-04 → EPIC-05.
- **EPIC-01** goes first. It owns `wcag22-journeys.spec.js` and `fixtures/wcag22-checks.js` (ST-01–ST-03, ST-06), `ExitModal` and `TradePlan.js` (ST-05), the new `ErrorSummary` component, `design_system.md` (ST-03) and `flaky_test_quarantine_process.md` (ST-06).
- **EPIC-06** goes second. It is governance only: `execution_prompt.md` (ST-33), `roadmap_prompt.md` (ST-34), `qa_evidence_template.md` (ST-35), `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` and `Specs_Index.md` (ST-36).
- **EPIC-02** goes third. ST-13 rebases `execution_prompt.md`, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` on EPIC-06 and takes the next versions (CLAUDE.md §8 step 2a, checked per co-bumped file). It owns `credential_policy.md`, the workflow authentication changes (ST-09) and the `data_model.md` RLS decision (ST-11).
- **EPIC-03** goes fourth. It owns `debrief_service.py`, `plan_vs_reality_service.py`, `trade_endpoints.md`, `ai_endpoints.md` and `metrics_definitions.md` (ST-16, ST-17).
- **EPIC-04** goes fifth. It is ops documents and workflows. ST-21 and ST-23 rebase workflows on EPIC-02 ST-09; ST-24 rebases `data_model.md` on ST-11.
- **EPIC-05** goes last. ST-28 rebases `ExitModal` (EPIC-01), `data_model.md` (EPIC-02, EPIC-04) and `metrics_definitions.md` (EPIC-03). ST-29 rebases `TradePlan.js` (EPIC-01). ST-32 rebases `flaky_test_quarantine_process.md` (EPIC-01). ST-31 tests the finished Exit modal.

**Fallback:** EPIC-06 and EPIC-04 may merge ahead of their slot if ready, with the later EPIC rebasing. If ST-09 waits on the owner, EPIC-02 may merge after EPIC-03; then ST-09's workflow changes rebase EPIC-04's workflow edits instead.

**`execution_state.json` owner:** EPIC-01. Every other EPIC branch checks whether the file exists before creating its own. If it exists, the branch appends its own section and never overwrites. No story is `deferred_at_planning` or conditional.

**Shared files across EPICs:**
- **`ExitModal`** (EPIC-01 ST-05; EPIC-05 ST-28, ST-31) and **`TradePlan.js`** (EPIC-01 ST-05; EPIC-05 ST-29): EPIC-01 owns.
- **`execution_prompt.md`, `OPERATIONAL_GUIDE.md`, `prompt_change_log.md`** (EPIC-06 ST-33–ST-35; EPIC-02 ST-13): EPIC-06 first. Commits are sequential; re-read each Change Log top row before bumping (§9.1); follow CLAUDE.md §6.
- **`openapi.yaml`, `api_changelog.md`, contracts** (ST-16 `trade_endpoints.md`; ST-27 `GET /health`; ST-29 trade plan PUT; ST-30 positions; ST-26 `alerts_endpoints.md`): take the union of paths and the highest version (CLAUDE.md §8 step 3).
- **`data_model.md`** (EPIC-02 ST-11; EPIC-04 ST-24; EPIC-05 ST-28): EPIC-02 owns; ST-28 takes the next DS-xx number.
- **`metrics_definitions.md`** (EPIC-03 ST-16, ST-17; EPIC-05 ST-28): EPIC-03 owns.
- **`flaky_test_quarantine_process.md`** (EPIC-01 ST-06; EPIC-05 ST-32): EPIC-01 owns.
- **`.github/workflows/`** (EPIC-02 ST-09 service authentication, ST-11 RLS check, ST-13 scan; EPIC-04 ST-21 `health-check-alert.yml`, ST-23 `db-storage-size-snapshot.yml`): EPIC-02 owns; use separate jobs or files where possible.
- **`backend/routers/test.py`, `SystemStatus.js` fallback count, `SC-SS-01b`** (ST-30 if a route changes): one owner, EPIC-05.
- **Visual baselines:** each EPIC regenerates what it changes after rebasing; EPIC-05 goes last.
- **`claude/backlog/backlog.md`:** follow-ups via `/backlog-add` only; run `scripts/check_backlog_item_integrity.py` after each §8 merge (step 2c).

Full detail: `sprint_planning_notes.md § Shared-File Ownership Advisory`.

## Sprint Scope

### EPIC-01 — Accessibility and Phone Layout Fixes (build-and-ship)

**Maps to:** S2-01 – S2-08
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Estimated effort:** 5.65 days
**Risk IDs:** RISK-01
**Execution sequence:** 1

#### ST-01 — Make sortable table column headers work from the keyboard

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-01`

**Dependencies:** None (first in EPIC-01)

**Notes:** Builds the shared sortable-header component. Edits `TradeHistoryTable.js` before ST-02 and the `wcag22-journeys.spec.js` KNOWN entries before ST-02, ST-03 and ST-06 (RISK-01).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-02 — Let Trade History rows expand from the keyboard

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-02`

**Dependencies:** ST-01 (same file, `TradeHistoryTable.js`)

**Notes:** Follows the Alert History toggle pattern (v9.18 ST-01).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-03 — Give every chart a text alternative

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-03` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None; merge its `wcag22-journeys.spec.js` edits in order with ST-01, ST-02 and ST-06

**Notes:** Addendum: 12 rendered charts in 9 files (`chart-text-alternatives` §4), not 18. Every chart gets the collapsed "Show data" toggle (Product Owner, 2026-12-17). The Monthly heatmap is out of scope. The `design_system.md` §Accessibility rule needs its approval date.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-04 — Stop the Signals card and two Performance rows scrolling the page sideways on a 320 px phone

**Owner:** Head of UX & Design; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-04`

**Dependencies:** None

**Notes:** Layout per the design gate record. Desktop specs must still pass.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-05 — Bring the Exit dialog, Trade Plan and Trade Entry forms into line with the error-message standard

**Owner:** Frontend Specifications & UX Documentation Owner; Head of Engineering
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-05` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None within EPIC-01. Cross-EPIC: `ExitModal` (ST-28, ST-31) and `TradePlan.js` (ST-29) in EPIC-05 rebase on EPIC-01

**Notes:** P2 part of `BLG-FE-342` only (3 of 12 forms). Addendum: update `components/exit_modal.md` and `components/position_form.md` per `form-errors` decision record §2, §3.1, §3.3 **before** the build. The shared `ErrorSummary` component is reused by the nine P3 forms later. AC 2 narrows `BLG-FE-342` (named-file write; see sign-off).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-06 — Make the WCAG 2.2 Daily Position Monitor journey reliable and end its quarantine

**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-06`

**Dependencies:** ST-01, ST-02, ST-03 (same spec file)

**Notes:** Record the cause (animation or real) in `BLG-QA-287` Notes (named-file write). Owns `flaky_test_quarantine_process.md` for this cycle (ST-32 rebases).

**Staging-only ACs:** None (the 20 repeated runs are local, not staging)

**Status at sprint open: ready**

---

#### ST-07 — Trade Reflections says "No closed trades yet" when a ticker search has no match

**Owner:** Base44 Frontend Prompt Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-07` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** Addendum: already shipped (`ReflectionsSection.js:57–64`, `tests/e2e/journal.spec.js:327`). Verify-only: confirm the AC against current code and test, record the evidence, close the item. No build. Estimate lowered from 0.25d to 0.15d (Product Owner, 2026-12-17).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-08 — Assert the ST-25 colour changes that have no Playwright coverage

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-08`

**Dependencies:** None

**Notes:** Re-read v9.19 ST-09 (`BLG-FE-321`) primary-button classes before writing expected colours.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-02 — Access Control and Credential Hygiene

**Maps to:** S2-09 – S2-13
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Estimated effort:** 4.65 days
**Risk IDs:** RISK-02, RISK-03, RISK-05
**Execution sequence:** 3

#### ST-09 — Put access control in front of the front end and the API

**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 2.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-09` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None (first in EPIC-02). RISK-02 pre-sprint decision taken 2026-12-17 (see Product Owner Sign-Off)

**Notes:** Human-Delegation: the provider is set up in the owner's own accounts; no governed routine creates or stores the credential. Switch on only after the service-token path is tested. Decided layer (2026-12-17): a Cloudflare Worker on `workers.dev` serves the front end and forwards `/api`, behind Cloudflare Access (free plan). Render rejects requests without the Worker's shared secret, and GitHub Pages is switched off or redirected. Confirm at the start that Access covers the `workers.dev` hostname; if it does not, escalate rather than pay for a domain. About 23 workflows in `.github/workflows/` call the site or API, and each must be listed with how it authenticates (AC 2). Addendum: Design Not Applicable, with a condition. If an expired session changes what the app shows (a redirect or an HTML page instead of JSON), take it to the Head of UX & Design before building.

**Staging-only ACs:** AC 1 (unauthenticated refusal on the live site and API) and AC 2 (owner browser, CI and scheduled jobs still work, each with evidence) need the live deployment (Human-Delegation). If not met in-sprint, they are `post-merge`, tracked by **BLG-SEC-48** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-10 — Add the read-only Supabase MCP sign-in to the credential register

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-10`

**Dependencies:** ST-09 (same file, `credential_policy.md`)

**Notes:** —

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-11 — Turn on row-level security for every table the backend creates, and check it in CI

**Owner:** Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-11`

**Dependencies:** None

**Notes:** 41 runtime `CREATE TABLE`s (29 in `database.py`, 12 in 7 other modules). The CI check skips `backend/mutants/`. Owns the `data_model.md` RLS decision text (EPIC-04 ST-24 and EPIC-05 ST-28 rebase). Production read through the read-only Supabase MCP, with each query shown first. Any staging read or `ENABLE ROW LEVEL SECURITY` on staging needs the user's dated go-ahead first.

**Staging-only ACs:** AC 3 (`pg_tables` read on production and staging). Staging is read in-sprint, with permission. Production is `post-merge`: RLS reaches production only when the merged backend deploys and its `ensure_*` functions run. Tracked by **BLG-BE-247** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-12 — Remove dead Base44 client methods and the unused bearer-token path

**Owner:** Base44 Frontend Prompt Owner; Cybersecurity & Trust Lead
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-12`

**Dependencies:** ST-09, ST-10 (same file, `credential_policy.md`)

**Notes:** If ST-09's layer needs a header from the frontend, align with it before removing the `Authorization` path.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-13 — Run the secret scan before a PR opens, and stop example UUIDs failing it

**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-13`

**Dependencies:** None in-EPIC. Cross-EPIC: edits `execution_prompt.md` after ST-33 (EPIC-06) and takes the next version (§9.1 re-read; CLAUDE.md §8 step 2a per co-bumped file)

**Notes:** The Cybersecurity & Trust Lead records the `.gitleaks.toml` UUID allowlist decision with owner and date. The sandbox has no gitleaks (see the gitleaks UUID false-positive precedent). CLAUDE.md §6 checklist and the prompt size budget apply.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-03 — AI Output and Trade Data Correctness

**Maps to:** S2-14 – S2-19
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 5.00 days
**Risk IDs:** RISK-03, RISK-04
**Execution sequence:** 4

#### ST-14 — Label what each number in the debrief prompt is, so the focus sentence states it correctly

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-14`

**Dependencies:** None (first in EPIC-03)

**Notes:** Re-runs the v9.19 ST-23 reproduction (six production rows, real model) before and after. Production inputs are read through the read-only Supabase MCP, with each query shown first. The real-model run needs the owner (Human-Delegation; `ANTHROPIC_API_KEY` is not in the execution environment). Bumps `PROMPT_VERSION`. §13: decision `decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` (Condition 2 unchanged).

**Staging-only ACs:** AC 1 and AC 2 need production debrief inputs and a real-model run (Human-Delegation). If not met in-sprint, they are `post-merge`, tracked by **BLG-AI-41** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-15 — Give the chat the market regime and label the risk-off flag it reads

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-15`

**Dependencies:** None

**Notes:** Same regime source as the daily briefing. Bumps `CHAT_PROMPT_VERSION`; updates `ai_endpoints.md`.

**Staging-only ACs:** AC 3 (5 real chat answers reviewed after release, STEP 12.7) is `post-merge`. Tracked by **BLG-AI-42** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-16 — Make the Plan vs Reality panel compare R with the plan target on the plan's stop

**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-16` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** Addendum: one shared plan-choice and R-basis helper with the debrief (`trade-figures` §2.1–§2.2). AC 3 is met by recording "not recomputed: no writer; computed on read". A read-only production check is optional, with the owner's go-ahead. New `r_basis` and `r_stop` fields go in `trade_endpoints.md` and `openapi.yaml` in the same commit. Owns `metrics_definitions.md` for this cycle with ST-17 (EPIC-05 ST-28 rebases).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-17 — Stop the debrief summary saying a stop was hit when the exit was far above it

**Owner:** Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-17` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-14 (debrief focus-area prompt inputs and `PROMPT_VERSION`)

**Notes:** The Metrics Definitions & Analytics Owner sets tolerance `T` in `metrics_definitions.md` before the code change (2% suggested; `trade-figures` §3). Addendum: it applies to both stop sentences in `_build_summary_text()`. The production count (AC 3) is a read-only Supabase MCP query, shown first. If it is recorded in the item, that is a `BLG-BE-246` Notes line (named-file write).

**Staging-only ACs:** AC 3 (production count) is a production read, done in-sprint through the read-only MCP. If not done in-sprint, it is `post-merge`, tracked by **BLG-BE-246** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-18 — Journal summary check: form (6) noun false positives and reported-speech gaps

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-18`

**Dependencies:** None. The ruling comes before the code

**Notes:** The AI Compliance & Governance Officer's ruling may also cover ST-19. §13: `decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-19 — Journal summary check: past-tense "cut" and abbreviation or line-break sentence ends

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-19`

**Dependencies:** ST-18 (same form (6) and `_in_reported_speech()` code; ruling may be shared)

**Notes:** —

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-04 — Production Operations and Data Records

**Maps to:** S2-20 – S2-24
**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect; Data Model & Domain Schema Owner
**Estimated effort:** 3.65 days
**Risk IDs:** RISK-03, RISK-06
**Execution sequence:** 5

#### ST-20 — Find why Yahoo failures rose to 286 a week, 13 times the baseline

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-20`

**Dependencies:** None (first in EPIC-04)

**Notes:** Production `api_call_log` and weekly-report read through the read-only Supabase MCP, with each query shown first. RISK-06: if the fix is larger than 1.0d, use the AC's documented re-record of §4 instead.

**Staging-only ACs:** AC 1 is a production read, done in-sprint. AC 2 (the next scheduled `market-data-volume-check.yml` run after the fix) is `post-merge`. Tracked by **BLG-OPS-226** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-21 — Correct the hosting docs that say production is on Render Starter, and keep the free instance awake for the scheduled checks

**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-21`

**Dependencies:** None

**Notes:** The FinOps & Resource Architect decides the plan and the wake-up rule, recorded with date and owner in `docs/ops/`. Mark superseded reasoning in dated reviews; do not rewrite them. Edits `health-check-alert.yml` after EPIC-02 ST-09 changes workflows.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-22 — Application log retention policy expansion (Supabase + claude_audit_log)

**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-22`

**Dependencies:** None

**Notes:** The `claude_audit_log` half is already met: cite `ai_audit_log_retention_policy.md`. After this story, `groom backlog` removes `BLG-OPS-53`'s scan allow-list entry (release plan sign-off).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-23 — Re-run the production database storage snapshot quarterly

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-23`

**Dependencies:** ST-21 (records against the corrected hosting picture)

**Notes:** Runs `db-storage-size-snapshot.yml` against production by `workflow_dispatch` (the workflow is already on `main`).

**Staging-only ACs:** AC 1 (second production reading, with run ID) is a production workflow run, done in-sprint. If it cannot run in-sprint, it is `post-merge`, tracked by **BLG-OPS-208** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-24 — First live run of check_data_model_drift.py's default-mismatch comparison

**Owner:** Data Model & Domain Schema Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-24`

**Dependencies:** None. Rebases `data_model.md` on EPIC-02 ST-11

**Notes:** Read-only live run needs the user's permission: staging first, production if permitted (the sandbox `DATABASE_URL` is staging).

**Staging-only ACs:** AC 1 and AC 2 need a live database run, with the user's permission. If not done in-sprint, they are `post-merge`, tracked by **BLG-SPEC-208** (source item stays open until met)

**Status at sprint open: ready**

---

### EPIC-05 — Positions, Trade Plans, Alerts and Exits

**Maps to:** S2-25 – S2-32
**Owner:** Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Estimated effort:** 5.75 days
**Risk IDs:** RISK-01
**Execution sequence:** 6

#### ST-25 — Grace-period warning numbers days differently from the Positions page

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-25` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None (before ST-26: `alerts_service.py`, `NotificationPreferences.js`)

**Notes:** Addendum: Alert History (`alertHistoryValues.js:42`) is a third surface. Add a new `GRACE_WARNING_DAYS = 2` constant beside `GRACE_PERIOD_DAYS` (`notification-content` §2.3–§2.4; `notifications.md` v0.19).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-26 — Daily Portfolio Summary notification carries only an open-position count

**Owner:** Product Owner; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-26` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-25

**Notes:** Addendum: the five fields and the "change since {date}" definition (Product Owner, 2026-12-17; `notification-content` §3.2–§3.6). Document the context keys in `alerts_endpoints.md` in-story.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-27 — Log and count failed red-flag override writes instead of discarding them

**Owner:** Backend Engineering Patterns Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-27`

**Dependencies:** None

**Notes:** New `GET /health` field: contract and `openapi.yaml` in the same commit.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-28 — Add a seventh exit_reason, "Rebalance Exit", for §8.4 exits

**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-28`

**Dependencies:** None (before ST-31). Rebases `ExitModal` on EPIC-01 ST-05, `data_model.md` on EPIC-02/EPIC-04, `metrics_definitions.md` on EPIC-03

**Notes:** Takes the next DS-xx constraint number after any EPIC-02/EPIC-04 `data_model.md` change. Badge colour per the exit-reason-badges decision record.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-29 — Trade Plan edit: clear the stored pre-entry snapshot when the form has no result

**Owner:** Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-29`

**Dependencies:** None. Rebases `TradePlan.js` on EPIC-01 ST-05

**Notes:** Seated by override (v9.19 closure §6 row 6; Product Owner to confirm). Pre-Approved: implement §5e as written (named PUT exception, in contract and `openapi.yaml`), or the spec owner amends §5e. Closes `DEV-v9.16-ST05-01`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-30 — Give the Positions grace view a trade plan link for every in-grace position

**Owner:** Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-30`

**Dependencies:** None

**Notes:** Seated by override (v9.19 closure §6 row 6; Product Owner to confirm). If a route or query option changes, update the contract, `openapi.yaml`, `backend/routers/test.py`, the `SystemStatus.js` fallback count and `SC-SS-01b` in the same commit. Closes `DEV-EPIC01-ST04-01`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-31 — Add Playwright coverage for 15 uncovered state-changing actions

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-31`

**Dependencies:** ST-28 (Exit modal submit)

**Notes:** Regenerate the action inventory after the tests land.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-32 — Fix the intermittent viewport check in the grace-panel deep-link test

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-32`

**Dependencies:** None. Rebases `flaky_test_quarantine_process.md` on EPIC-01 ST-06

**Notes:** Record the incident against BLG-QA-75's gate.

**Staging-only ACs:** None (the 20 repeated runs are local)

**Status at sprint open: ready**

---

### EPIC-06 — Governance Process and Record Fixes

**Maps to:** S2-33 – S2-36
**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 3.15 days
**Risk IDs:** RISK-05
**Execution sequence:** 2

#### ST-33 — Fail unfiled cycle escalations and unmerged stories under a merged EPIC in the execution state check

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-33`

**Dependencies:** None (first in EPIC-06; before EPIC-02 ST-13 on `execution_prompt.md`)

**Notes:** CLAUDE.md §6 checklist. No prompt size baseline raised: `execution_prompt.md` is already over the single-read cap, so offset any growth.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-34 — Skill-Silo rolling-average automation

**Owner:** Metrics Definitions & Analytics Owner
**Estimated effort:** 1.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-34`

**Dependencies:** None

**Notes:** Edits `roadmap_prompt.md` STEP 7.1 (CLAUDE.md §6 checklist, no size baseline raised). Backfill at least 3 rebalances from the decision log.

**Staging-only ACs:** AC 4 (the next rebalance appends its row and reports the same average) is `post-merge`: next `run roadmap`. Tracked by **BLG-GOV-200** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-35 — QA evidence log template consolidation

**Owner:** QA Lead
**Estimated effort:** 1.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-35`

**Dependencies:** None

**Notes:** Edits `claude/system/templates/qa_evidence_template.md` (CLAUDE.md §6 checklist). Use the new template for later EPIC logs in this cycle only if it lands before they are created.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-36 — Register the Help page spec in the Specs Index

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-36`

**Dependencies:** None

**Notes:** Seated by override (v9.19 closure §6 row 4, deadline v9.20; Product Owner to confirm).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

## Capacity Summary

| Metric | Value |
|--------|-------|
| Total confirmed capacity | ~24–28 working-day-equivalent units (28.00 ceiling) |
| Total estimated effort (in-scope) | 27.85 days (36 stories, 6 EPICs); all firm, none conditional |
| Utilisation | 99.5% of the band ceiling, above the 95% advisory buffer floor. Product Owner chose to proceed with ST-07 lowered to 0.15d, 2026-12-17 |
| Over-allocation | No |

## Items Deferred This Sprint

| Item | EPIC | Reason |
|------|------|--------|
| — | — | None. All 36 slice items are in scope. |

## Outstanding Actions at Planning Seal

| Action | Owner | Blocker? |
|--------|-------|---------|
| RISK-02 pre-sprint decision: resolved 2026-12-17 (Worker + Cloudflare Access on `workers.dev`, shared-secret lock on Render; see sign-off). ST-09 lists each of the 23 workflows with its authentication method (AC 2) | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | No |
| Human-Delegations at sprint start: ST-09 provider set-up and live checks; ST-14 real-model debrief re-run | Cybersecurity & Trust Lead; Infrastructure & Operations Owner; AI Compliance & Governance Officer | No |
| Production reads through the read-only Supabase MCP, each query shown first: ST-11, ST-14, ST-17, ST-20 | Sprint Execution Engine | No |
| Permission for live or staging database access: ST-11 staging read/enable, ST-24 drift run | Product Owner | No |
| In-story rulings before build: ST-13 allowlist (Cybersecurity & Trust Lead); ST-17 tolerance `T` (Metrics Definitions & Analytics Owner); ST-18/ST-19 form (6) rulings (AI Compliance & Governance Officer); ST-21 plan and wake-up rule (FinOps & Resource Architect) | Named owners | No |
| Post-merge ACs tracked by their source items, which stay open until met: BLG-AI-42 (ST-15 AC 3), BLG-OPS-226 (ST-20 AC 2), BLG-BE-247 (ST-11 AC 3 production), BLG-GOV-200 (ST-34 AC 4); and, if not met in-sprint, BLG-SEC-48 (ST-09 AC 1–2), BLG-AI-41 (ST-14 AC 1–2), BLG-BE-246 (ST-17 AC 3), BLG-OPS-208 (ST-23), BLG-SPEC-208 (ST-24) | Sprint Execution Engine; Post-Ship Closure Engine | No |
| For any other staging-only AC whose sign-off is deferred past merge, file a backlog item before the PR opens (CLAUDE.md §2) | QA & Testing Owner | No |
| `BLG-GOV-430` (v9.19 ST-38 AC 2): check at this sprint's start that `execution_state.json` is committed to `main` with the Executing status, then banner the item (v9.19 Carry-Forward #2) | Sprint Execution Engine | No |
| HoST design-session advisory for the `delegated_decision` stories ST-13, ST-17, ST-18, ST-19, ST-21 (LL-v2.2-SP-01); design records exist for ST-17 (`trade-figures` §3) | Head of Specs Team | No |

---

## Product Owner Sign-Off

**Sprint goal confirmed:** Confirmed (as drafted), 2026-12-17
**Scope confirmed:** Confirmed: 36 stories across 6 EPICs in a single sprint; none deferred, none conditional, 2026-12-17
**Capacity confirmed:** Confirmed: 27.85 / 28.00 (99.5%), with ST-07 lowered 0.25d → 0.15d; proceeding above the 95% buffer floor, 2026-12-17
**Deferred execution blockers accepted (if any):** N/A (none)
**Release-plan judgement calls:** Confirmed, 2026-12-17: overrides `BLG-FE-277` (ST-29), `BLG-BE-215` (ST-30), `BLG-SPEC-245` (ST-36); seven P2 calibration raises (ST-09 2.5d; ST-11, ST-14, ST-15, ST-16, ST-17, ST-20 1.0d); `BLG-FE-342` split (ST-05)
**RISK-02 pre-sprint decision:** Decided, 2026-12-17 (Cybersecurity & Trust Lead; Infrastructure & Operations Owner): Cloudflare Worker on a free `workers.dev` address serves the front end and forwards `/api` calls to the Render API, protected by Cloudflare Access (free plan, up to 50 users). Render rejects any request without a shared secret that the Worker adds, so direct calls to the public `onrender.com` URL are refused. The GitHub Pages site is switched off or turned into a redirect. The 23 workflows that call the site or API authenticate with that secret (a GitHub secret) or a free Access service token. Staging is unchanged. Free tier only (owner's constraint).

### Named-file writes

- `BLG-FE-342` `Scope` and `Acceptance Criteria`: narrowed to the nine forms still listed in §Error Messages 5 (ST-05 AC 2). Confirmed by the Product Owner, 2026-12-17
- `BLG-QA-287` `Notes` line: the cause of the flake, animation or real (ST-06 AC 2). For information.
- `BLG-BE-246` `Notes` line: the count of affected production trades, if recorded in the item rather than the ops record (ST-17 AC 3). For information.
- `BLG-FE-229` `Notes` line: verification evidence that the no-match state shipped at v9.17 (ST-07, addendum). For information.

No `claude/roadmap/*` write is planned. No `strategy_rules.md` write is planned.

For information, outside the named-file rule: ST-13, ST-33, ST-34 and ST-35 edit `execution_prompt.md`, `roadmap_prompt.md`, `qa_evidence_template.md`, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist.

**Signed off by:** Product Owner
**Date:** 2026-12-17
