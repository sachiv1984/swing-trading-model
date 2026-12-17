# Sprint Planning Notes — 2026-12-17__release-v9.20

**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-17
**Cycle:** 2026-12-17__release-v9.20

## Preflight Record

- **Lifecycle guard:** `status = Design_Gate_Passed` is a valid entry state (`shared_standards.md` §10.1). Amendment guard: none active.
- **Release plan:** `state.json` has `status = Published`, `publish_eligible = true`, empty `open_escalations` and empty `deferred_execution_blockers`.
- **Design gate:** `design_gate_required = true`, `design_gate_status = Passed` (`design_gate.md`, 2026-12-17T14:18:33Z). Entered from `Design_Gate_Passed`, so the bypass audit is skipped.
- **Files, roles and write access:** all §5 inputs are present, and so are the §4 role files and `lessons_learnt_prompt.md`. The write test passed.
- **Branch:** `main`. The first invocation halted at STEP 0 on `governance/2026-12-17-release-v9.20`. PR #2366 then merged (`a909d1b7`), and this run started on `main`.
- **Open escalations (root state):** ESC-EXEC-20260910-01 is Deferred and does not block execution.

## Backlog Slice Source

Original: `claude/cycles/2026-12-17__release-v9.20/stage4_backlog_slice.md`, read with `stage4_backlog_slice_addendum.md` (8 design-gate corrections: ST-03, ST-05, ST-07, ST-09, ST-16, ST-17, ST-25, ST-26). No amendment (`amended_backlog_slice_path` empty).

## Carry-Forward Items

Carry-forward items reviewed: 4 items from cycle `2026-12-10__release-v9.19`.
1. **Seat the open P2s.** Applied at Release Planning: all 15 are seated (ST-01–ST-06, ST-09–ST-11, ST-14–ST-17, ST-20, ST-21).
2. **`BLG-GOV-430` / `BLG-GOV-433`.** `BLG-GOV-430` is checked at this sprint's start (outstanding action for Sprint Execution). `BLG-GOV-433` is not triggered, because no rebalance ran.
3. **`BLG-QA-229`.** Not seated: no stamped staging position.
4. **Run a rebalance first.** Skipped, with Product Owner confirmation at Release Planning. The release plan recommends `run roadmap --reason "scheduled"` before v9.21.

## Pre-sprint Required Decisions

From `cycle_summary.md ## Pre-sprint Planning Required Decisions`:

| Decision | Owner | Status |
|----------|-------|--------|
| [RISK-02] Choose `BLG-SEC-48`'s access provider and list every service path (CI workflows, scheduled jobs, health checks, staging Playwright runs) with how each authenticates | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | **Resolved 2026-12-17.** The owner set the constraint "the solution needs to work on a free basis" and accepted: Cloudflare Worker on a free `workers.dev` address serves the front end and forwards `/api` calls to the Render API, protected by Cloudflare Access (free plan, up to 50 users). Render rejects any request without a shared secret that the Worker adds, so direct calls to the public `onrender.com` URL are refused. The GitHub Pages site is switched off or turned into a redirect. The 23 workflows that call the site or API authenticate with that secret (a GitHub secret) or a free Access service token. Staging is unchanged. Free tier only (owner's constraint). |

Facts gathered for the decision (read-only):
- The front end is served at `https://sachiv1984.github.io/swing-trading-model` (no `CNAME`, no custom domain). An edge provider such as Cloudflare Access needs a domain it proxies, so any option that puts a provider in front of the site also needs a custom domain or a different host.
- 23 workflows in `.github/workflows/` call the site or the API: `ai-daily-cost-check`, `ai-endpoint-anomaly-check`, `alert-evaluation`, `api-key-cross-environment-check`, `api-performance-baseline-measurement`, `backtest`, `daily-snapshot`, `health-check-alert`, `lighthouse-ci`, `market-data-volume-check`, `nightly-stop-update-staleness-check`, `nightly-stop-update`, `post-deploy-stop-health`, `rebalance-exit`, `risk-off-alerts`, `screener-refresh`, `seed-preview`, `si05-weekly-digest`, `smoke-tests`, `st08-proxy-ip-verification`, `staging-deploy`, `staging-smoke-test`, `update-visual-snapshots`. ST-09 AC 2 needs each one listed with how it authenticates.

## Pre-Sprint Vulnerability Scan

Pre-sprint pip-audit: clean. `backend/.venv/bin/pip-audit -r backend/requirements.txt` scanned 53 dependencies and found no known vulnerabilities (pip-audit 2.10.1; the system `pip-audit` is not on PATH, so the project venv's was used). A trend row was appended to `docs/ops/pip_audit_trend_log.md`.

## Endpoint Test Coverage Audit

Pre-sprint endpoint coverage audit: clean. `scripts/audit_endpoint_test_coverage.py` scanned 95 route decorators in 27 router files: 8 are documented `KNOWN_GAPS`, with no undocumented gaps (exit 0).

## Hygiene Advisories

- **Prompt change log gaps (date-scan method):** none. The scan first flagged `roadmap_prompt.md` and `sprint_planning_prompt.md`. Both were parser false positives: an `OPERATIONAL_GUIDE.md` row naming the file, and a same-date ordering. Checked by hand: `roadmap_prompt.md` v9.39 has its row dated 2026-12-14, and `sprint_planning_prompt.md` v3.24 has its row dated 2026-10-29.

## Pre-Sprint Backlog Advisory

No backlog item has `Provisional-Target: Before v9.20 sprint planning`.

## Scope Classification

All 36 slice items are `include`. None is `defer` or `flag`.
- **Stale-feature-target check:** ST-07 (`BLG-FE-229`) is the only story whose target had already shipped (addendum: `ReflectionsSection.js:57–64`, `journal.spec.js:327`). The design gate turned it into a verify-and-close story, so it stays `include`. The Product Owner lowered its estimate from 0.25d to 0.15d (2026-12-17). No other story targets a feature that already shipped.
- **Owner fields:** the slice's EPIC owners "Head of Backend Engineering" (EPIC-02, EPIC-05) and "Data Model Owner" (EPIC-04) are not canonical role names. In `sprint_backlog.md` they are written as `Backend Engineering Patterns Owner` and `Data Model & Domain Schema Owner`. `check_sprint_backlog_owners.py` exits 0.

### Delegation Classes

| Class | Stories |
|-------|---------|
| autonomous | ST-01–ST-08, ST-10–ST-12, ST-15, ST-16, ST-20, ST-22–ST-36 (29) |
| delegated_backend | ST-09 (provider set-up in the owner's accounts and live checks), ST-14 (real-model re-run on production inputs) |
| delegated_decision | ST-13 (gitleaks allowlist ruling), ST-17 (stop tolerance `T`), ST-18, ST-19 (form (6) rulings), ST-21 (plan and wake-up decision) |

- All frontend stories are `autonomous` under the BLG-GOV-72 fast-path: each has a locked spec or design record from the design gate. No `delegated_frontend` story, so LL-v2.0-P4-2 does not apply.
- **LL-v2.2-SP-01 (`delegated_decision` design artefacts):** ST-17 has `docs/design/2026-12-17__release-v9.20/trade-figures/decision_record.md` §3. No design artefact was found for ST-13, ST-18, ST-19 or ST-21. A HoST design session should be scheduled before sprint start for each; this is advisory only. Each is a single owner ruling that the AC records before the code change.

### Named-File Write Check

- Named-file write: `BLG-FE-342` `Scope` and `Acceptance Criteria` (narrow to the nine remaining forms; ST-05 AC 2), authorised under the execution_prompt.md §7 named-file rule. Confirmed by the Product Owner, 2026-12-17 (Scope/AC field).
- Named-file write: `BLG-QA-287` `Notes` (cause of the flake; ST-06 AC 2), authorised under the execution_prompt.md §7 named-file rule.
- Named-file write: `BLG-BE-246` `Notes` (affected production count, if recorded in the item; ST-17 AC 3), authorised under the execution_prompt.md §7 named-file rule.
- Named-file write: `BLG-FE-229` `Notes` (verification evidence; ST-07, addendum), authorised under the execution_prompt.md §7 named-file rule.
- No `claude/roadmap/*` write and no `strategy_rules.md` write. Retiring the DL-089 plan after ST-09 is a post-ship closure action, not story work.

## Deferred Items

| Item | Reason | Next Sprint Candidate? |
|------|--------|----------------------|
| — | None. All 36 slice items are in scope. | — |

## Dependency Map

| Item | Depends On | Type | Status |
|------|-----------|------|--------|
| ST-02 | ST-01 | Internal (`TradeHistoryTable.js`, `wcag22-journeys.spec.js`) | Open: sequenced |
| ST-06 | ST-01, ST-02, ST-03 | Internal (`wcag22-journeys.spec.js`) | Open: sequenced |
| ST-09 | Owner's Cloudflare account (RISK-02 decision taken 2026-12-17) | External (Human-Delegation) | Open |
| ST-10 | ST-09 | Internal (`credential_policy.md`) | Open: sequenced |
| ST-12 | ST-09, ST-10 | Internal (`credential_policy.md`) | Open: sequenced |
| ST-13 | ST-33 (EPIC-06) | Cross-EPIC (`execution_prompt.md`) | Open: merge order |
| ST-14 | Owner's real-model run; production inputs | External (Human-Delegation) | Open |
| ST-17 | ST-14; tolerance `T` ruling | Internal; spec ruling | Open: sequenced |
| ST-18 | AI Compliance & Governance Officer ruling | Spec ruling | Open |
| ST-19 | ST-18 | Internal (form (6) code; shared ruling) | Open: sequenced |
| ST-21 | FinOps & Resource Architect decision | Decision | Open |
| ST-23 | ST-21 | Internal (hosting picture) | Open: sequenced |
| ST-24 | User's permission for a live run; ST-11 (`data_model.md`) | External; cross-EPIC | Open |
| ST-26 | ST-25 | Internal (`alerts_service.py`, `NotificationPreferences.js`) | Open: sequenced |
| ST-28 | ST-05 (EPIC-01 `ExitModal`); ST-11, ST-24 (`data_model.md`); ST-16, ST-17 (`metrics_definitions.md`) | Cross-EPIC | Open: merge order |
| ST-29 | ST-05 (EPIC-01 `TradePlan.js`) | Cross-EPIC | Open: merge order |
| ST-31 | ST-28 | Internal (Exit modal submit) | Open: sequenced |
| ST-32 | ST-06 (`flaky_test_quarantine_process.md`) | Cross-EPIC | Open: merge order |
| ST-05, ST-16, ST-25, ST-26 | Spec updates in-story before build (addendum) | Spec dependency | Open |

No circular dependency.

## Execution Sequence

Autonomous work goes first in each EPIC where order allows, so that delegated steps are unblocked early.
1. **EPIC-01:** ST-01 → ST-02 → ST-03 → ST-06; ST-04, ST-05, ST-07, ST-08 in parallel.
2. **EPIC-06:** ST-33 → (ST-34, ST-35, ST-36). Governance commits are sequential.
3. **EPIC-02:** start the ST-09 Human-Delegation at sprint start. Meanwhile run ST-11, then ST-13 (after ST-33 merges) and ST-10. ST-12 follows ST-09 and ST-10.
4. **EPIC-03:** request the ST-17 and ST-18 rulings at sprint start. ST-14 → ST-17; ST-15 and ST-16 in parallel; ST-18 → ST-19.
5. **EPIC-04:** request the ST-21 decision and the ST-24 permission at sprint start. ST-20; ST-21 → ST-23; ST-22; ST-24.
6. **EPIC-05:** ST-25 → ST-26; ST-28 → ST-31; ST-27, ST-29, ST-30, ST-32.

## Multi-EPIC Execution Notes

- **`execution_state.json` owner:** EPIC-01, the first EPIC in execution order. Every other EPIC branch checks whether the file exists before creating its own; if it exists, the branch appends its own section and never overwrites.
- **Merge order:** EPIC-01 → EPIC-06 → EPIC-02 → EPIC-03 → EPIC-04 → EPIC-05 (rationale in `sprint_backlog.md § Merge Order`).

## Shared-File Ownership Advisory

| Shared file | EPICs / stories | Owner EPIC | Rule for later EPICs |
|-------------|-----------------|-----------|----------------------|
| `ExitModal` | EPIC-01 ST-05; EPIC-05 ST-28, ST-31 | EPIC-01 | Rebase on `main` after EPIC-01 merges |
| `TradePlan.js` | EPIC-01 ST-05; EPIC-05 ST-29 | EPIC-01 | Rebase |
| `wcag22-journeys.spec.js` | EPIC-01 ST-01, ST-02, ST-03, ST-06 | EPIC-01 | In-EPIC order |
| `flaky_test_quarantine_process.md` | EPIC-01 ST-06; EPIC-05 ST-32 | EPIC-01 | Rebase |
| `execution_prompt.md`, `OPERATIONAL_GUIDE.md`, `prompt_change_log.md` | EPIC-06 ST-33–ST-35; EPIC-02 ST-13 | EPIC-06 | Re-read the Change Log top row (§9.1); take the next version; CLAUDE.md §8 step 2a per co-bumped file |
| `credential_policy.md` | EPIC-02 ST-09, ST-10, ST-12 | EPIC-02 | In-EPIC order |
| `.github/workflows/*` | EPIC-02 ST-09, ST-11, ST-13; EPIC-04 ST-21, ST-23 | EPIC-02 | Separate jobs or files; rebase |
| `data_model.md` | EPIC-02 ST-11; EPIC-04 ST-24; EPIC-05 ST-28 | EPIC-02 | Keep migration blocks ascending; ST-28 takes the next DS-xx |
| `metrics_definitions.md` | EPIC-03 ST-16, ST-17; EPIC-05 ST-28 | EPIC-03 | Rebase |
| `openapi.yaml`, `api_changelog.md`, contracts | EPIC-03 ST-16; EPIC-05 ST-26, ST-27, ST-29, ST-30 | First to merge | Union of paths, highest version (CLAUDE.md §8 step 3) |
| `debrief_service.py`, `PROMPT_VERSION` | EPIC-03 ST-14, ST-16, ST-17 | EPIC-03 | In-EPIC order (ST-14 → ST-17) |
| `claude/backlog/backlog.md` | Follow-up filings; named-file writes | — | `/backlog-add` only; run `check_backlog_item_integrity.py` after each §8 merge (step 2c) |

## Risk Flags

| Risk ID | Associated Item | Mitigation Status |
|---------|----------------|------------------|
| RISK-01 | EPIC-01, EPIC-05 (shared UI files) | Valid: merge order fixed above |
| RISK-02 | EPIC-02 ST-09 | **Changed:** there is no custom domain, and the owner requires a free solution. Decided 2026-12-17: Worker + Cloudflare Access on `workers.dev`, with a shared-secret lock on Render. Lock-out mitigation is unchanged: test the service-token path before switching on |
| RISK-03 | EPIC-02, EPIC-03, EPIC-04 (production and staging steps) | Valid: production reads go through the read-only Supabase MCP, with each query shown first. Post-merge ACs are tracked by their source items |
| RISK-04 | EPIC-03 ST-14, ST-15, ST-17, ST-18, ST-19 | Valid: ST-14 → ST-17, each bumping `PROMPT_VERSION`; rulings before code |
| RISK-05 | EPIC-02 ST-13, EPIC-06 | Valid: sequential governance commits; `execution_prompt.md` offset rule |
| RISK-06 | EPIC-04 ST-20, ST-21 | Valid |

- **Multi-vehicle fix-choice check:** RISK-02 names alternative vehicles ("Cloudflare Access, or an authenticating proxy"). Their effort differs: an edge provider also needs a custom domain or a move off `github.io`, while a proxy needs a hosted component. There is no Phasing Recommendation (capacity outcome `pass`). The choice was made before seal: the Worker plus Access option, which needs no domain and no hosted component beyond a free Worker. ST-09's 2.5d is held. Workers static assets and Access are both free-tier.
- **Materialised since release planning:** none known.

## Capacity

27.85 / 28.00 = 99.5%, above the 95% advisory buffer floor (STEP 1.5). The capacity check outcome is `pass`, so no WARN acknowledgement is required. **Product Owner, 2026-12-17:** ST-07 lowered from 0.25d to 0.15d; proceed above the floor with all 36 stories.

## Outstanding Actions

| Action | Owner | Required Before Seal? |
|--------|-------|----------------------|
| RISK-02 pre-sprint decision: access provider and service-path list | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | Done: decided 2026-12-17 |
| Confirm the sprint goal | Product Owner | Done: confirmed as drafted, 2026-12-17 |
| Confirm scope, capacity (buffer floor: proceed / trim) and release-plan judgement calls (overrides ST-29, ST-30, ST-36; calibration raises; `BLG-FE-342` split) | Product Owner | Done: confirmed, ST-07 lowered to 0.15d, 2026-12-17 |
| Confirm the `BLG-FE-342` Scope/AC named-file write | Product Owner | Done: confirmed, 2026-12-17 |
| Human-Delegations: ST-09 provider set-up and live checks; ST-14 real-model run | Owner roles | No |
| Permission for live database access: ST-11 staging; ST-24 drift run | Product Owner | No |
| In-story rulings: ST-13, ST-17, ST-18/ST-19, ST-21 | Named owners | No |
| `BLG-GOV-430` sprint-start check | Sprint Execution Engine | No |
| HoST design sessions for ST-13, ST-18, ST-19, ST-21 (advisory) | Head of Specs Team | No |
