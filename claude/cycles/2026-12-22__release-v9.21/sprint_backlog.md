**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Sealed
**Last Updated:** 2026-12-22
**Cycle:** 2026-12-22__release-v9.21
**Release:** v9.21
**Sprint Goal:** Restore earnings dates, sectors and gap-risk warnings on production, and show before month end which holdings fall outside the momentum ranking and each open position's R. Close the DL-089 access-control row with recorded live checks, and settle which AI output checks the planned rebuild replaces while fixing the debrief focus sentence. Clear the rest of the 90-story backlog slice: dependency upgrades, test-suite health, spec corrections, and engine prompts and state file back under the single-read limit.
**Backlog Slice Source:** Original: `claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice.md`, read together with `stage4_backlog_slice_addendum.md` (12 design-gate corrections)

# Sprint Backlog — 2026-12-22__release-v9.21

## Merge Order

**EPIC merge sequence:** EPIC-02 → EPIC-03 → EPIC-01 → EPIC-04 → EPIC-05 → EPIC-07 → EPIC-06 → EPIC-08.
- **EPIC-02** first: it holds the P1 (ST-12) and the monitoring fixes.
- **EPIC-03** second: small, and ST-27 protects every later Worker deploy.
- **EPIC-01** third: the month-end view. Merging before 2026-12-29 would let it show for this month's rebalance window; that is a wish, not a gate.
- **EPIC-04** fourth: rebases `ai_service.py` on EPIC-01 ST-08.
- **EPIC-05** fifth: upgrades run on the finished front end and AI prompts.
- **EPIC-07** sixth: specs, after the code they describe has settled.
- **EPIC-06** seventh: the call log, inventory and shard balance measure the final front end.
- **EPIC-08** last: prompt splits do not change the running engine's prompt mid-sprint.

**Fallback:** EPIC-07 and EPIC-06 may swap. No EPIC waits for another's `post-merge` check. If the sprint must stop early, EPIC-08's splits (ST-83–ST-86, 7.0d) are the first to leave, through the amendment cycle or carry-over.

**`execution_state.json` owner:** EPIC-02. Every other EPIC branch checks whether the file exists before creating its own, and appends its section.

**Shared files across EPICs:**

| Shared file | EPICs / stories | Owner EPIC | Rule |
|---|---|---|---|
| `execution_state.json` | all | EPIC-02 | Check it exists before creating; append own section, never overwrite |
| `backend/main.py` | EPIC-02 ST-13; EPIC-03 ST-29, ST-30; EPIC-01 ST-01 | EPIC-03 | Rebase |
| `ai_service.py`, `ai_endpoints.md` | EPIC-01 ST-08; EPIC-04 ST-36–ST-42 | EPIC-04 | ST-08 merges first; EPIC-04 rebases |
| `debrief_service.py`, `PROMPT_VERSION`, `trade_endpoints.md` | EPIC-04 ST-32–ST-35; EPIC-05 ST-44 | EPIC-04 | In-EPIC order; ST-44 rebases |
| Month-end helper in `signal_service.py` | EPIC-01 ST-01; EPIC-05 ST-45 | EPIC-01 | ST-45 changes the one shared helper; both callers use it |
| `backend/requirements.txt`, lockfiles | EPIC-05 ST-48–ST-53 | EPIC-05 | One upgrade per commit, each with its own CI run |
| `metrics_definitions.md` | EPIC-01 ST-02, ST-05; EPIC-07 ST-71–ST-74 | EPIC-01 | Rebase |
| `data_model.md` | EPIC-02 ST-13, ST-14, ST-22; EPIC-05 ST-44; EPIC-07 ST-67 | EPIC-02 | Ascending migration blocks; take the next DS-xx |
| `openapi.yaml`, contracts, `api_changelog.md` | EPIC-01, 02, 03, 05, 07 | First to merge | Union of paths, highest version (CLAUDE.md §8 step 3) |
| Credential inventory, dependency register | EPIC-02 ST-12, ST-24; EPIC-07 ST-69 | EPIC-02 | ST-69 rebases |
| `.github/workflows/*` | EPIC-02 ST-13, ST-16, ST-20, ST-23, ST-25; EPIC-03 ST-27; EPIC-06 ST-54, ST-57, ST-58, ST-62, ST-64; EPIC-08 ST-78 | EPIC-02 | Separate jobs or files; rebase |
| `tests/e2e/fixtures/*` | EPIC-01; EPIC-06 ST-54, ST-65 | EPIC-01 | EPIC-06 rebases and validates the final mocks |
| `compute_effort_weighted_pvr.py` | EPIC-07 ST-73; EPIC-08 ST-87 | EPIC-07 | ST-87 rebases |
| `strategy_rules.md`, `strategy_version_registry.py` | EPIC-02 ST-12; EPIC-05 ST-45 | EPIC-02 | ST-45 takes the next version; one commit each with Change Log row, registry entry and §15 re-run |
| `execution_prompt.md`, `release_planning_prompt.md`, `post_ship_closure.md`, `shared_standards.md`, `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` | EPIC-08 | EPIC-08 | Sequential commits: content patches first, splits last (RISK-04) |
| `backlog.md` | follow-up filings; ST-31 ruling lines | — | `/backlog-add` for new items; run `check_backlog_item_integrity.py` after each merge |

## Sprint Scope

### EPIC-01 — Month-End Visibility and Frontend Fixes (build-and-ship)

**Maps to:** S2-01 – S2-11
**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner
**Estimated effort:** 6.30 days
**Risk IDs:** RISK-06
**Execution sequence:** 3

#### ST-01 — Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end

**Owner:** Product Owner; Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 2.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-01` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FEAT-105 (P2). Marker reads "Outside ranking", no rank number; adds `next_rebalance_date` and `trading_days_to_rebalance` from the month-end job's own helper. No new route.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-02 — Show each open position's open R on Positions

**Owner:** Head of UX & Design; Metrics Definitions & Analytics Owner
**Estimated effort:** 1.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-02` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-01

**Notes:** BLG-FEAT-106 (P2). Native price basis; AC 2 restated in the addendum.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-03 — Positions page exit failures still use a browser alert; adopt ExitModal's inline error

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-03` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-232 (P3). Mostly shipped at v9.19 ST-21. Remainder: three guard `alert()`s and the kept-values assertion. Estimate lowered 0.5d to 0.15d.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-04 — Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states

**Owner:** Head of Engineering; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-04` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-05

**Notes:** BLG-FE-233 (P3). No threshold to apply (ST-05). SC-SS-09b changes to "2 d 0 h".

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-05 — Decide whether Stop Freshness needs a staleness threshold

**Owner:** Product Owner; Metrics Definitions & Analytics Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-05` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FEAT-100 (P4). Decided at the design gate (no threshold). Record the rationale on the "Threshold: none" line.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-06 — Mark a position's price as stale when the live price fetch fails

**Owner:** Infrastructure & Operations Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-06` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-234 (P3). Shipped at v9.14. Verify, record the evidence and close. Estimate lowered 0.5d to 0.15d.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-07 — Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-07` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-UX-06 (P3). Shipped at v9.19 and v9.20. Remainder: the Strategy Rules & System Intent Owner confirms the reject behaviour is unchanged. Estimate lowered 0.5d to 0.15d.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-08 — Mark code-written notes in AI briefing and chat answers as system-added

**Owner:** Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-08` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None. Cross-EPIC: ST-40 (EPIC-04) moves its strings into the `withheld` notes

**Notes:** BLG-UX-07 (P3). AC 1 met at planning: 0 misses in 5 logged calls (production, 2026-10-16 to 2026-12-22; all chat, no briefing calls). Priority stays P3; the sample is small. See `sprint_planning_notes.md`.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-09 — Remove five uncalled state-changing client methods

**Owner:** Base44 Frontend Prompt Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-09`

**Dependencies:** None

**Notes:** BLG-FE-235 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-10 — Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-10` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-FE-236 (P3). Changes SC-MGS-01 (addendum).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-11 — Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle

**Owner:** Frontend Specifications & UX Documentation Owner; Head of UX & Design
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-11`

**Dependencies:** None

**Notes:** BLG-FE-238 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-02 — Production Data and Operations

**Maps to:** S2-12 – S2-25
**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Estimated effort:** 9.40 days
**Risk IDs:** RISK-01, RISK-02
**Execution sequence:** 1

#### ST-12 — Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 2.50
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-12`

**Dependencies:** None in-repo. External: the owner creates the free Alpha Vantage key

**Notes:** BLG-OPS-238 (P1). Source decided 2026-12-22 (RISK-02): sectors from Yahoo's token-free search endpoint; US earnings dates from Alpha Vantage `EARNINGS_CALENDAR`, one cached call a day, on a free key. Before building, check from Render that both endpoints answer, that the free key covers the endpoint, and its terms. The key follows `credential_policy.md` and enters the credential inventory. UK earnings dates stay "unknown". `strategy_rules.md` §4.2.3 names Yahoo Finance as the earnings source, so this story corrects that wording (named-file write).

**Staging-only ACs:** AC 1 and AC 2 (production earnings and sector on a day Yahoo refuses the token) are `post-merge`. Tracked by **BLG-OPS-238** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-13 — Keep the nightly-stop staleness check meaningful when the free instance restarts

**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-13`

**Dependencies:** None

**Notes:** BLG-OPS-239 (P2). When the last run survives a restart, UNKNOWN goes back to being an alert (source item, Interim note).

**Staging-only ACs:** AC 2 (dispatched staleness run against production) is `post-merge`. Tracked by **BLG-OPS-239** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-14 — Review api_call_log retention: 24 MB, 57% of the production database

**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Estimated effort:** 1.00
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-14`

**Dependencies:** None

**Notes:** BLG-OPS-240 (P2). Any purge or schema change needs the decision first. Never delete production rows by hand.

**Staging-only ACs:** AC 2 (storage snapshot on or after 2027-01-01) is `post-merge`. Tracked by **BLG-OPS-240** (source item stays open until met). The production purge and row counts are reads, done in-sprint

**Status at sprint open: ready**

---

#### ST-15 — Alert within one trading day when a data provider feature has no successful call

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-15`

**Dependencies:** None

**Notes:** BLG-OPS-244 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-16 — Run the nightly position jobs against staging, or say on staging that they do not run

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-16`

**Dependencies:** None

**Notes:** BLG-OPS-232 (P3). Seated by override (v9.20 Carry-Forward #3). Staging secrets already exist in GitHub.

**Staging-only ACs:** AC 1 (a run against staging, with run ID) is staging-only. Done in-sprint; if not, it is `post-merge`, tracked by **BLG-OPS-232**

**Status at sprint open: ready**

---

#### ST-17 — Repeat the Stop Freshness manual check with stamped positions

**Owner:** Infrastructure & Operations Owner; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-17`

**Dependencies:** ST-16

**Notes:** BLG-QA-229 (P3). Seated by override with ST-16.

**Staging-only ACs:** AC 1 (staging panel read against the staging query) is staging-only. Done in-sprint after ST-16; if not, tracked by **BLG-QA-229**

**Status at sprint open: ready**

---

#### ST-18 — Check the tax-year report against current data before the 5 April 2027 year end

**Owner:** Financial Reporting & Records Owner
**Estimated effort:** 1.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-18`

**Dependencies:** None

**Notes:** BLG-QA-294 (P2). Must finish before 2027-03-01. Defects are filed at P2.

**Staging-only ACs:** AC 1 needs staging and production reads, done in-sprint through the read-only route. If not done, tracked by **BLG-QA-294** (deadline 2027-03-01)

**Status at sprint open: ready**

---

#### ST-19 — Log the nightly screener run's server-side duration

**Owner:** Infrastructure & Operations Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-19`

**Dependencies:** None

**Notes:** BLG-OPS-209 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-20 — Choose an automated path for the monthly CI usage report's pull request

**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-20`

**Dependencies:** None

**Notes:** BLG-OPS-210 (P3).

**Staging-only ACs:** AC 2 (the next scheduled `ci-usage-report.yml` run), if the automated path is chosen, is `post-merge`. Tracked by **BLG-OPS-210** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-21 — Confirm on main that governance-only PRs skip the five code-test suites

**Owner:** Infrastructure & Operations Owner; FinOps & Resource Architect
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-21`

**Dependencies:** None

**Notes:** BLG-OPS-211 (P3). Lead: PR #2410 (governance) still ran Pytest Phases A and B. Check its changed paths before judging; a real miss is filed as a defect (AC 2).

**Staging-only ACs:** AC 1 needs a governance-only PR on `main`. Read in-sprint from existing PRs; if none qualifies it is `post-merge`, tracked by **BLG-OPS-211**

**Status at sprint open: ready**

---

#### ST-22 — Record DS-39 momentum_signal_runs Live Confirmation on staging and production

**Owner:** Data Model & Domain Schema Owner; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-22`

**Dependencies:** None

**Notes:** BLG-OPS-212 (P3).

**Staging-only ACs:** AC 1 (DS-39 queries on staging and production) is a live read, done in-sprint. If not done, tracked by **BLG-OPS-212**

**Status at sprint open: ready**

---

#### ST-23 — Give the visual snapshot workflow permission to push regenerated baselines

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-23`

**Dependencies:** None

**Notes:** BLG-OPS-216 (P3).

**Staging-only ACs:** AC 1 (a dispatch pushes baselines with no 403) is a live workflow run on the exec branch, done in-sprint. If not done, tracked by **BLG-OPS-216**

**Status at sprint open: ready**

---

#### ST-24 — Update the Anthropic key's Scope and key type in the credential inventory and security register

**Owner:** Cybersecurity & Trust Lead
**Estimated effort:** 0.15
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-24`

**Dependencies:** None

**Notes:** BLG-OPS-219 (P3). Owner reads the Anthropic console.

**Staging-only ACs:** AC 1 needs the Anthropic console (owner). Done in-sprint; if not, tracked by **BLG-OPS-219**

**Status at sprint open: ready**

---

#### ST-25 — Poll the GitHub Pages front end as well as the API's /health

**Owner:** Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-25`

**Dependencies:** None

**Notes:** BLG-OPS-222 (P3).

**Staging-only ACs:** AC 1 (two dispatched runs, one real Telegram alert) needs a live workflow. If it cannot run on the branch it is `post-merge`, tracked by **BLG-OPS-222**

**Status at sprint open: ready**

---

### EPIC-03 — Access Control and Security

**Maps to:** S2-26 – S2-30
**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 2.30 days
**Risk IDs:** RISK-01, RISK-03
**Execution sequence:** 2

#### ST-26 — Put access control in front of the front end and the API

**Owner:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-26` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None (access is already on)

**Notes:** BLG-SEC-48 (P2). RISK-03 has closed: the switch-on is done. Checked 2026-12-22 without signing in: the site and `/api` redirect to Cloudflare Access, the direct API returns 403, `/health` returns 200. The owner confirmed the browser works. Remainder: record runbook §5 evidence for each workflow and update `credential_policy.md` §1.1.

**Staging-only ACs:** AC 1 and AC 2 are live production checks. Access is already on, so both are recorded in-sprint; any workflow not yet seen to run is `post-merge`, tracked by **BLG-SEC-48**

**Status at sprint open: ready**

---

#### ST-27 — Check the Worker's edge secret before deploying it, and turn off Worker preview URLs

**Owner:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-27`

**Dependencies:** None

**Notes:** BLG-OPS-234 (P2). `deploy.yml` already deploys the Worker on every push to `main`, so this check should land early.

**Staging-only ACs:** AC 2 (the next Worker deploy log) is `post-merge`. Tracked by **BLG-OPS-234** (source item stays open until met). AC 1 may use the scripted test in CI

**Status at sprint open: ready**

---

#### ST-28 — Turn on row-level security for every table the backend creates, and check it in CI

**Owner:** Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-28`

**Dependencies:** The first v9.21 backend deploy

**Notes:** BLG-BE-247 (P2).

**Staging-only ACs:** AC 1 (production re-read after the first v9.21 backend deploy) is `post-merge`. Tracked by **BLG-BE-247** (source item stays open until met). The staging read is done in-sprint

**Status at sprint open: ready**

---

#### ST-29 — Drop the unused allow_credentials flag from the API's CORS middleware

**Owner:** Cybersecurity & Trust Lead; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-29`

**Dependencies:** None

**Notes:** BLG-SEC-45 (P3).

**Staging-only ACs:** AC 1 and AC 2 (production preflight; the signed-in front end loads data) are `post-merge`. Tracked by **BLG-SEC-45** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-30 — Send `Cache-Control: no-store` on every API response that carries portfolio data

**Owner:** Cybersecurity & Trust Lead; API Contracts & Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-30`

**Dependencies:** None

**Notes:** BLG-SEC-47 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-04 — AI Output Correctness

**Maps to:** S2-31 – S2-43
**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 6.30 days
**Risk IDs:** RISK-01, RISK-05
**Execution sequence:** 4

#### ST-31 — Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes

**Owner:** AI Compliance & Governance Officer
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-31`

**Dependencies:** None

**Notes:** BLG-AI-47 (P3). Records a dated ruling line on 13 items (named-file write). A story ruled "subsumed" leaves the sprint as a scope reduction, not a deviation (RISK-05).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-32 — Stop the debrief focus sentence repeating note dates and rewording note numbers

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-32`

**Dependencies:** ST-31

**Notes:** BLG-AI-44 (P2). Bumps `PROMPT_VERSION`. Regeneration on production uses the real model, so ask the user before running it.

**Staging-only ACs:** AC 2 (two production regenerations of six trades) is `post-merge`. Tracked by **BLG-AI-44** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-33 — Label what each number in the debrief prompt is, so the focus sentence states it correctly

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_backend

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-33`

**Dependencies:** ST-32 deployed

**Notes:** BLG-AI-41 (P2). Re-test only.

**Staging-only ACs:** AC 1 and AC 2 (the same production re-run) are `post-merge`. Tracked by **BLG-AI-41** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-34 — Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-34`

**Dependencies:** ST-31; ships with ST-32 (same prompt)

**Notes:** BLG-AI-45 (P3). Shares the `PROMPT_VERSION` bump with ST-32.

**Staging-only ACs:** AC 3 (read from the ST-32 production re-run) is `post-merge`. Tracked by **BLG-AI-45** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-35 — Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-35`

**Dependencies:** ST-31; after ST-32 (same prompt)

**Notes:** BLG-AI-36 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-36 — Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-36`

**Dependencies:** ST-31

**Notes:** BLG-AI-32 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-37 — Make the reported-speech check linear and close its test gaps

**Owner:** Backend Engineering Patterns Owner; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-37`

**Dependencies:** ST-31

**Notes:** BLG-AI-33 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-38 — Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to"

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-38`

**Dependencies:** ST-31; with ST-36 (same detector)

**Notes:** BLG-AI-34 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-39 — One shared set of advice and non-advice sentences for every §13.2 output check

**Owner:** AI Compliance & Governance Officer; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-39`

**Dependencies:** ST-31, ST-36, ST-38

**Notes:** BLG-AI-37 (P3). Extend `tests/fixtures/trading_change_corpus.json` if it already does this job; do not build a second corpus.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-40 — Withheld briefing and chat copy hints at the advice it hides and invites rephrasing

**Owner:** AI Compliance & Governance Officer; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-40` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** ST-31. Cross-EPIC: ST-08 (EPIC-01) merges first

**Notes:** BLG-AI-38 (P3). Officer rules the final strings before the change. Run `scripts/check_ui_copy_forbidden_phrases.py`.

**Staging-only ACs:** None planned: AC 2 is covered by Playwright. If a staging run is used instead, record its date

**Status at sprint open: ready**

---

#### ST-41 — Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-41`

**Dependencies:** ST-31, ST-38, ST-39

**Notes:** BLG-AI-39 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-42 — Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed

**Owner:** AI Compliance & Governance Officer; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-42`

**Dependencies:** ST-31, ST-38, ST-39

**Notes:** BLG-AI-40 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-43 — Review the first live quarterly AI output sample from production

**Owner:** AI Compliance & Governance Officer; Infrastructure & Operations Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-43`

**Dependencies:** None

**Notes:** BLG-GOV-399 (P3). Meeting it can resolve `ESC-EXEC-20260910-01`. Only 5 briefing or chat calls are logged since 2026-10-16, so 10 samples may not exist yet; other features may supply the rest.

**Staging-only ACs:** AC 1 reads production samples through the read-only route, in-sprint. If fewer than 10 samples exist it is `post-merge`, tracked by **BLG-GOV-399**

**Status at sprint open: ready**

---

### EPIC-05 — Backend Correctness and Dependency Upgrades

**Maps to:** S2-44 – S2-53
**Owner:** Backend Engineering Patterns Owner; Head of Engineering
**Estimated effort:** 5.90 days
**Risk IDs:** RISK-07
**Execution sequence:** 5

#### ST-44 — Link override events to their position, and bound the AI debrief's flags to the trade's window

**Owner:** Data Model & Domain Schema Owner; AI Compliance & Governance Officer
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-44`

**Dependencies:** None in-EPIC. Cross-EPIC: rebase `debrief_service.py` on EPIC-04

**Notes:** BLG-BE-186 (P3). Back-fill of existing rows: count them first, and ask before any production write.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-45 — Detect the live month-end on the exchange calendar, not weekdays only

**Owner:** Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-45`

**Dependencies:** Cross-EPIC: ST-01 (EPIC-01), shared month-end helper

**Notes:** BLG-BE-187 (P3). Removes the §8.4 known-deviation line (named-file write). The release plan says no story writes `strategy_rules.md`; this AC does.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-46 — Decide whether checklist_skipped should count plans rather than saves

**Owner:** Product Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-46`

**Dependencies:** None

**Notes:** BLG-BE-189 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-47 — Monthly P&L narrative treats missing restatement fields as "not restated"

**Owner:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-47`

**Dependencies:** None

**Notes:** BLG-BE-191 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-48 — Upgrade the anthropic Python SDK from 0.105 to 2.x

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-48`

**Dependencies:** Cross-EPIC: EPIC-04 merged first, so AI tests run on the final prompts

**Notes:** BLG-TECH-25 (P3).

**Staging-only ACs:** AC 3 (each AI feature returns content on staging) is `post-merge`. Tracked by **BLG-TECH-25** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-49 — Remove the unused SQLAlchemy dependency

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-49`

**Dependencies:** None

**Notes:** BLG-TECH-26 (P3).

**Staging-only ACs:** AC 2, staging part (Render staging builds and starts) is `post-merge`. Tracked by **BLG-TECH-26** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-50 — Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build

**Owner:** Head of Engineering; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-50`

**Dependencies:** None

**Notes:** BLG-TECH-27 (P3). Also re-check Pillow: `reportlab` is its only parent (CVE-2026-137940, moderate, no fix yet).

**Staging-only ACs:** AC 2 (exported staging PDF checked) is `post-merge`. Tracked by **BLG-TECH-27** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-51 — Upgrade uvicorn from 0.24 to 0.54

**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-51`

**Dependencies:** None

**Notes:** BLG-TECH-28 (P3).

**Staging-only ACs:** AC 2 (Render staging starts; access-log format unchanged) is `post-merge`. Tracked by **BLG-TECH-28** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-52 — Upgrade framer-motion from 12 to 14 with a design check

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-52` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-TECH-29 (P3).

**Staging-only ACs:** AC 2 (recorded staging design check) is staging-only and must be done **before** merge approval, or tracked by **BLG-TECH-29**

**Status at sprint open: ready**

---

#### ST-53 — Upgrade lucide-react from 0.563 to 1.x with a design check

**Owner:** Head of Engineering; Head of UX & Design
**Estimated effort:** 0.50
**Delegation class:** delegated_qa

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-53` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-TECH-30 (P3).

**Staging-only ACs:** AC 2 (recorded staging design check) is staging-only and must be done **before** merge approval, or tracked by **BLG-TECH-30**

**Status at sprint open: ready**

---

### EPIC-06 — Test Suite Health

**Maps to:** S2-54 – S2-66
**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 7.75 days
**Risk IDs:** RISK-06
**Execution sequence:** 7

#### ST-54 — Validate the shared Playwright mocks against the OpenAPI response schemas in CI

**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-54`

**Dependencies:** None

**Notes:** BLG-QA-291 (P2). First in EPIC-06.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-55 — Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix

**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-55`

**Dependencies:** None

**Notes:** BLG-QA-291 (P2).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-56 — Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report

**Owner:** QA & Testing Owner; Director of Quality
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-56`

**Dependencies:** ST-54, ST-55 (its report covers all three)

**Notes:** BLG-QA-291 (P2). The report lists each open BLG-QA item with a recommended outcome. Closing, merging or re-prioritising items is left to `groom backlog`, because Sprint Execution may not change backlog status fields.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-57 — Regenerate the state-changing action inventory from a full-suite call log

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-57`

**Dependencies:** All front-end EPICs merged (EPIC-01, EPIC-05)

**Notes:** BLG-QA-289 (P3). Collect the call log from CI shards; the full suite takes about 3 hours locally.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-58 — Keep the state-changing action inventory in step with the code

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-58`

**Dependencies:** ST-57

**Notes:** BLG-QA-236 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-59 — Assert the Post-Trade Debrief button text colour directly

**Owner:** Director of Quality; QA & Testing Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-59`

**Dependencies:** None

**Notes:** BLG-QA-233 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-60 — Stop the frontend route check passing a literal path through a parameter route

**Owner:** Director of Quality; API Contracts & Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-60`

**Dependencies:** None

**Notes:** BLG-QA-234 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-61 — Test that live signal generation gives no entry signals for an unknown market

**Owner:** QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-61`

**Dependencies:** None

**Notes:** BLG-QA-239 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-62 — Rebalance the Playwright shards: shard 1 sets the E2E critical path

**Owner:** QA & Testing Owner; Head of Engineering
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-62`

**Dependencies:** ST-54, ST-65, ST-66 (final spec files)

**Notes:** BLG-QA-241 (P3).

**Staging-only ACs:** AC 1 (three `main` runs) is `post-merge`. Tracked by **BLG-QA-241** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-63 — Stub the backoff sleep in the retry tests instead of sleeping for real

**Owner:** QA & Testing Owner; Backend Engineering Patterns Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-63`

**Dependencies:** None

**Notes:** BLG-QA-242 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-64 — Add pytest --durations output to the CI Pytest Suite

**Owner:** Director of Quality; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-64`

**Dependencies:** None

**Notes:** BLG-QA-243 (P3).

**Staging-only ACs:** AC 1 (a `main` run prints the slowest 25) is `post-merge`. Tracked by **BLG-QA-243** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-65 — Suppress the ⌘K tip toast in Playwright by default

**Owner:** Director of Quality
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-65`

**Dependencies:** None

**Notes:** BLG-QA-244 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-66 — Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan

**Owner:** QA & Testing Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-66`

**Dependencies:** None

**Notes:** BLG-QA-245 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-07 — Specifications and Data Definitions

**Maps to:** S2-67 – S2-76
**Owner:** Head of Specs Team; Data Model & Domain Schema Owner
**Estimated effort:** 3.40 days
**Risk IDs:** RISK-01
**Execution sequence:** 6

#### ST-67 — Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id

**Owner:** Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-67`

**Dependencies:** None

**Notes:** BLG-SPEC-249 (P2). `current_roadmap.md` §5 is not edited here: hand the corrected query to the next `run roadmap`.

**Staging-only ACs:** AC 1 (production run of the corrected query) is a production read, done in-sprint. If not done, tracked by **BLG-SPEC-249**

**Status at sprint open: ready**

---

#### ST-68 — check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives

**Owner:** Data Model & Domain Schema Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-68`

**Dependencies:** None

**Notes:** BLG-SPEC-207 (P4).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-69 — Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers

**Owner:** PMO Lead; Infrastructure & Operations Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-69`

**Dependencies:** Cross-EPIC: ST-24 and ST-12 (EPIC-02), same credential inventory and register

**Notes:** BLG-SPEC-209 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-70 — Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs

**Owner:** API Contracts & Documentation Owner; Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-70`

**Dependencies:** None

**Notes:** BLG-SPEC-210 (P3). Also check whether `dashboard.md` §Card 4 is still a live section (design gate observation).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-71 — Remove the retired generate-thesis endpoint from live documents

**Owner:** API Contracts & Documentation Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-71`

**Dependencies:** None

**Notes:** BLG-SPEC-211 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-72 — Strategy version comparison contract defines `win_rate` by R, the code by P&L

**Owner:** API Contracts & Documentation Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-72`

**Dependencies:** None

**Notes:** BLG-SPEC-212 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-73 — Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)`

**Owner:** Metrics Definitions & Analytics Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-73`

**Dependencies:** None

**Notes:** BLG-SPEC-213 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-74 — Open-position unrealised pnl uses a different basis from realised pnl

**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-74` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-218 (P3). A code change that alters a displayed figure needs a design note first (addendum).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-75 — positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says

**Owner:** Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.15
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-75` (read with `stage4_backlog_slice_addendum.md`)

**Dependencies:** None

**Notes:** BLG-SPEC-219 (P3). Decide with ST-74. A displayed-figure change needs a design note first (addendum).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-76 — List "Daily Monitor" as a secondary button in design_system.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-76`

**Dependencies:** None

**Notes:** BLG-SPEC-220 (P3).

**Staging-only ACs:** None

**Status at sprint open: ready**

---

### EPIC-08 — Governance Process and Record Fixes

**Maps to:** S2-77 – S2-90
**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 13.55 days
**Risk IDs:** RISK-04
**Execution sequence:** 8

#### ST-77 — Archive Resolved escalation records out of .claude_current_state.json

**Owner:** PMO Lead
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-77`

**Dependencies:** None (first in EPIC-08)

**Notes:** BLG-GOV-424 (P2). P2. Moves only `Resolved` records. The AC authorises the edit to the `open_escalations` map and the new archive file. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-78 — Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row

**Owner:** Head of Specs Team; QA & Testing Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-78`

**Dependencies:** None

**Notes:** BLG-GOV-437 (P2). No prompt size baseline raised. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-79 — Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take

**Owner:** Head of Specs Team; PMO Lead; FinOps & Resource Architect
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-79`

**Dependencies:** None

**Notes:** BLG-GOV-439 (P2). Adds the P3-parked note or column to `ready_pool_history.md` (named-file write). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 1, second part (the first Release Planning run after it) is `post-merge`. Tracked by **BLG-GOV-439** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-80 — Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification

**Owner:** Director of Quality; QA Lead
**Estimated effort:** 0.75
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-80`

**Dependencies:** None

**Notes:** BLG-QA-293 (P2). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 1, second part (the next cycle's table and query results) is `post-merge`. Tracked by **BLG-QA-293** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-81 — Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06

**Owner:** Strategy Rules & System Intent Owner
**Estimated effort:** 1.75
**Delegation class:** delegated_decision

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-81`

**Dependencies:** None

**Notes:** BLG-GOV-444 (P2). Must finish before 2027-02-06. `BLG-BE-136` is archived and its trigger was removed at v9.10, so its dated decision is recorded in `docs/product/decisions/section13_reattestation_log.md` (§13.5 Maintenance), not on the item. A finding that needs new §13 text is escalated.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-82 — Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write

**Owner:** Head of Specs Team
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-82`

**Dependencies:** None

**Notes:** BLG-GOV-429 (P3). Committed in the v9.21 roadmap section. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (the next rebalance's `run_manifest.md` is written first) is `post-merge`. Tracked by **BLG-GOV-429** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-83 — Split `execution_prompt.md` into a core plus an appendix so it fits a single read

**Owner:** Head of Specs Team
**Estimated effort:** 4.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-83`

**Dependencies:** ST-77, ST-78, ST-80 (content patches first)

**Notes:** BLG-GOV-379 (P3). Largest story (4.0d). Runs late so the engine's own prompt does not change shape mid-sprint. CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-84 — Split `shared_standards.md` into a core plus an appendix so it fits a single read

**Owner:** Head of Specs Team
**Estimated effort:** 1.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-84`

**Dependencies:** ST-83

**Notes:** BLG-GOV-380 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-85 — Trim or split `post_ship_closure.md` so it fits a single read

**Owner:** Head of Specs Team
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-85`

**Dependencies:** ST-83; after ST-77 and ST-88

**Notes:** BLG-GOV-381 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-86 — Split `release_planning_prompt.md` so it fits a single read

**Owner:** Head of Specs Team
**Estimated effort:** 1.00
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-86`

**Dependencies:** ST-79, ST-89; same pattern as ST-83

**Notes:** BLG-GOV-383 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-87 — Let compute_effort_weighted_pvr.py take the window as an argument

**Owner:** Metrics Definitions & Analytics Owner
**Estimated effort:** 0.50
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-87`

**Dependencies:** Cross-EPIC: ST-73 (EPIC-07), same script

**Notes:** BLG-GOV-384 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

#### ST-88 — Append the role-share history row at post-ship closure

**Owner:** Director of HR; PMO Lead
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-88`

**Dependencies:** None

**Notes:** BLG-GOV-394 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 1 (the row appended at the next closure) is `post-merge`. Tracked by **BLG-GOV-394** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-89 — Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections

**Owner:** Head of Specs Team; PMO Lead
**Estimated effort:** 0.25
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-89`

**Dependencies:** None

**Notes:** BLG-GOV-396 (P3). CLAUDE.md §6 checklist applies to each prompt edited.

**Staging-only ACs:** AC 2 (the next Release Planning run's manifest) is `post-merge`. Tracked by **BLG-GOV-396** (source item stays open until met)

**Status at sprint open: ready**

---

#### ST-90 — Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md`

**Owner:** Head of Specs Team; Metrics Definitions & Analytics Owner
**Estimated effort:** 0.15
**Delegation class:** autonomous

**Acceptance Criteria:** see `stage4_backlog_slice.md#ST-90`

**Dependencies:** None

**Notes:** BLG-GOV-402 (P3). Named-file write. The two History rows are not edited.

**Staging-only ACs:** None

**Status at sprint open: ready**

---

## Capacity Summary

| Metric | Value |
|--------|-------|
| Total confirmed capacity | ~48–56 working-day-equivalent units, doubled for this cycle (56.00 ceiling) |
| Total estimated effort (in-scope) | 54.90 days (90 stories, 8 EPICs), all firm |
| Utilisation | 98.0% of the ceiling, above the 95% advisory buffer floor |
| Over-allocation | No |

## Items Deferred This Sprint

| Item | EPIC | Reason |
|------|------|--------|
| — | — | None. All 90 slice items are in scope. |

## Outstanding Actions at Planning Seal

| Action | Owner | Blocker? |
|--------|-------|---------|
| Create a free Alpha Vantage key and add it to Render production and staging (ST-12) | Infrastructure & Operations Owner | No |
| Read the Anthropic key's workspace and owner type in the console (ST-24) | Cybersecurity & Trust Lead | No |
| Go-ahead for the production debrief regenerations (ST-32, ST-33) | Product Owner | No |
| Staging design checks before merge (ST-52, ST-53) | Head of UX & Design | No |
| In-story rulings before build: ST-07, ST-14, ST-20, ST-31, ST-35, ST-36, ST-38, ST-40, ST-41, ST-42, ST-46, ST-47, ST-71, ST-74, ST-75, ST-81 | Named owners | No |
| Each `post-merge` AC is checked when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the PR opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Design-session advisory: only ST-40 among the `delegated_decision` stories has a design record (LL-v2.2-SP-01) | Head of Specs Team | No |
| Close or archive items for `groom backlog`: `BLG-OPS-235`, `BLG-GOV-438`, `BLG-GOV-200`, `BLG-GOV-433` (release plan) | PMO Lead | No |

---

## Product Owner Sign-Off

**Sprint goal confirmed:** Confirmed (as drafted), 2026-12-22
**Scope confirmed:** Confirmed: 90 stories across 8 EPICs in a single sprint; none deferred, none conditional, 2026-12-22
**Capacity confirmed:** Confirmed: 54.90 / 56.00 (98.0%), with ST-03, ST-06 and ST-07 lowered to 0.15d each; proceeding above the 95% buffer floor, 2026-12-22
**Deferred execution blockers accepted (if any):** N/A (none)
**Release-plan judgement calls:** Confirmed, 2026-12-22: overrides `BLG-OPS-232` with `BLG-QA-229` and `BLG-AI-47`; `BLG-OPS-235` left out as already met; `BLG-QA-291` split into three; 14 calibration raises (9 seated); three items seated for remainders only; `BLG-TECH-21` stays deferred
**RISK-02 pre-sprint decision:** Decided, 2026-12-22 (Infrastructure & Operations Owner; FinOps & Resource Architect): sectors from Yahoo's token-free search endpoint; US earnings dates from Alpha Vantage's free tier. No paid provider.
**RISK-03 pre-sprint decision:** Closed, 2026-12-22 (Cybersecurity & Trust Lead; Infrastructure & Operations Owner): access control is already on and works in the owner's browser.

### Named-file writes

- `strategy_rules.md` §8.4: remove the known-deviation line for exchange holidays once the live check uses the exchange calendar (ST-45 AC 2). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-22
- `strategy_rules.md` §4.2.3: change "earnings data sourced from Yahoo Finance" to name the new source, documentation only (ST-12). Confirmed by the Strategy Rules & System Intent Owner: 2026-12-22
- `BLG-AI-32`, `BLG-AI-33`, `BLG-AI-34`, `BLG-AI-36`, `BLG-AI-37`, `BLG-AI-38`, `BLG-AI-39`, `BLG-AI-40`, `BLG-AI-41`, `BLG-AI-43`, `BLG-AI-44`, `BLG-AI-45`, `BLG-AI-46` `Notes` line: dated subsumption ruling (ST-31 AC 1). For information.
- `claude/roadmap/product_value_ratio_history.md`: footnote beneath the History table (ST-90 AC 1). For information.
- `claude/roadmap/ready_pool_history.md`: P3-parked column or note (ST-79 Scope). For information.

For information, outside the named-file rule: EPIC-08 edits engine prompts, `OPERATIONAL_GUIDE.md` and `prompt_change_log.md` under the CLAUDE.md §6 checklist, and ST-77 moves `Resolved` records out of `.claude_current_state.json`.

**Signed off by:** Product Owner
**Date:** 2026-12-22
