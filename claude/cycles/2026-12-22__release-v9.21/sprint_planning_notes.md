# Sprint Planning Notes — 2026-12-22__release-v9.21

**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-22
**Cycle:** 2026-12-22__release-v9.21

## Preflight Record

- **Invocation:** "plan sprint v9.21", read as `plan sprint --cycle 2026-12-22__release-v9.21` (the only active cycle), standard mode.
- **Lifecycle guard:** `Design_Gate_Passed` is a valid entry state. No amendment is active.
- **Release plan:** `Published`, `publish_eligible = true`, no open escalations, no deferred execution blockers.
- **Design gate:** Passed (2026-12-22). Bypass audit skipped.
- **Files, roles, write access, branch:** all present; write test passed; on `main`.
- **Open escalations (root state):** `ESC-EXEC-20260910-01` is Deferred and does not block. ST-43 can resolve it.

## Backlog Slice Source

Original: `claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice.md`, read with `stage4_backlog_slice_addendum.md` (12 corrections). No amendment.

## Carry-Forward Items

Carry-forward items reviewed: 4 items from cycle `2026-12-17__release-v9.20`.
1. Open P1/P2s: all seated except `BLG-OPS-235`, already met at v9.20 ST-21.
2. Post-merge ACs: seated as remainders (ST-26, ST-28, ST-33). `BLG-GOV-200` and `BLG-GOV-433` are met and wait for `groom backlog`.
3. `BLG-QA-229`: paired with `BLG-OPS-232` (ST-16, ST-17).
4. Rebalance before planning: done.

## Pre-sprint Required Decisions

| Decision | Owner | Status |
|----------|-------|--------|
| [RISK-02] Earnings and sector source without Yahoo's session token | Infrastructure & Operations Owner; FinOps & Resource Architect | **Resolved 2026-12-22** (the user, in session): Yahoo search for sectors, Alpha Vantage free tier for US earnings dates |
| [RISK-03] Access-layer switch-on window | Cybersecurity & Trust Lead; Infrastructure & Operations Owner | **Resolved 2026-12-22** (the user, in session): already on and working |

**RISK-02 evidence (probes from the sandbox, not from Render, 2026-12-22):**
- `query1.finance.yahoo.com/v1/finance/search` returned sector and industry for AAPL and VOD.L with no token. Yahoo's `v7/finance/quote` returned 401.
- Alpha Vantage `EARNINGS_CALENDAR` (3 months) returned 1,690 lines, one row per company, with its public demo key. The free tier allows 25 requests a day. Free-key access to this endpoint and its terms are not confirmed; ST-12 checks both first.
- Nasdaq's API closed the connection. Finnhub needs a key, and its free-tier access to the calendar was not confirmed.

**RISK-03 evidence (2026-12-22, no sign-in):** site and `/api/positions` return 302 to Cloudflare Access; the direct API returns 403 "Forbidden"; `/health` returns 200; the old Pages URL serves no app bundle. `EDGE_DEPLOY=worker` was set and `API_KEY` rotated on 2026-12-21. Since then `alert-evaluation` (50957511460), `nightly-stop-update` (50962571442), `risk-off-alerts` (50962214236), `rebalance-exit` (50964027621), `screener-refresh` (50958875247), `daily-snapshot` (51169971593), `ai-daily-cost-check` (51078522814) and `post-deploy-stop-health` (51092410945) succeeded. ST-26 can cite these.

**ST-08 miss rate (production, read-only, query shown and approved first, 2026-12-22):** `claude_audit_log` holds 5 calls to the two endpoints since 2026-10-16, all `POST /ai/chat` on 2026-12-22, all `pass`. There are no `POST /ai/daily-briefing` rows. Miss rate 0 of 5. **Resulting priority: P3, unchanged.** The sample is too small to show the notes are rare; the item stays in because its withheld-text part (ST-40) does not depend on the rate.

## Pre-Sprint Vulnerability Scan

`backend/.venv/bin/pip-audit -r backend/requirements.txt`: 53 dependencies, **1 finding**. `pillow` 13.0.0, CVE-2026-137940 (GHSA-rr9w-vmjp-9cg9), moderate, no fixed version. An ImageMath divide or modulo by -1 on a crafted image can crash the process. Pillow comes in only through `reportlab`, and no code in `backend/` or `scripts/` imports it. It is not High or Critical, so no acceptance is required before seal. ST-50 re-checks it with the `reportlab` upgrade. Trend row appended to `docs/ops/pip_audit_trend_log.md`.

## Endpoint Test Coverage Audit

Pre-sprint endpoint coverage audit: clean. 95 route decorators in 27 files; 8 documented `KNOWN_GAPS`.

## Hygiene Advisories

- **Prompt change log gaps (date-scan):** none. Eight v1.0 files have no row; each is still at its first version.

## Pre-Sprint Backlog Advisory

No backlog item has `Provisional-Target: Before v9.21 sprint planning`.

## Scope Classification

All 90 slice items are `include`.
- **Stale-feature-target check:** ST-03, ST-06 and ST-07 target work that has mostly shipped (addendum). They stay in as small verify-and-close stories at 0.15d each.
- **Plan corrections found here:**
  - The release plan says no story writes `strategy_rules.md`. ST-45 AC 2 does (§8.4), and ST-12's source change makes §4.2.3's wording wrong.
  - ST-81 asks for a decision on `BLG-BE-136`, which is archived. The decision goes in the §13.5 re-attestation log.
  - ST-56 asks for backlog triage. Sprint Execution may not change backlog status, so it reports recommendations.
- **Owner fields:** non-canonical names in the slice are written as canonical roles; `check_sprint_backlog_owners.py` exits 0.

### Delegation Classes

| Class | Stories |
|-------|---------|
| autonomous | 67: ST-01, ST-02, ST-03, ST-04, ST-05, ST-06, ST-08, ST-09, ST-10, ST-11, ST-13, ST-15, ST-16, ST-18, ST-19, ST-21, ST-22, ST-23, ST-25, ST-26, ST-27, ST-28, ST-29, ST-30, ST-34, ST-37, ST-39, ST-43, ST-44, ST-45, ST-48, ST-49, ST-50, ST-51, ST-54, ST-55, ST-56, ST-57, ST-58, ST-59, ST-60, ST-61, ST-62, ST-63, ST-64, ST-65, ST-66, ST-67, ST-68, ST-69, ST-70, ST-72, ST-73, ST-76, ST-77, ST-78, ST-79, ST-80, ST-82, ST-83, ST-84, ST-85, ST-86, ST-87, ST-88, ST-89, ST-90 |
| delegated_backend | ST-12, ST-24, ST-32, ST-33 |
| delegated_qa | ST-17, ST-52, ST-53 |
| delegated_decision | ST-07, ST-14, ST-20, ST-31, ST-35, ST-36, ST-38, ST-40, ST-41, ST-42, ST-46, ST-47, ST-71, ST-74, ST-75, ST-81 |

No story is `delegated_frontend`: every UI story has a locked spec or design record. For LL-v2.2-SP-01, only ST-40 has a design artefact; the other decisions are single rulings recorded before the change (advisory).

### Named-File Write Check

- Named-file write: `strategy_rules.md` §8.4: remove the known-deviation line for exchange holidays once the live check uses the exchange calendar (ST-45 AC 2) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-22
- Named-file write: `strategy_rules.md` §4.2.3: change "earnings data sourced from Yahoo Finance" to name the new source, documentation only (ST-12) — authorised under execution_prompt.md §7 named-file rule case (c). Confirmation: Strategy Rules & System Intent Owner, 2026-12-22
- Named-file write: `BLG-AI-32`, `BLG-AI-33`, `BLG-AI-34`, `BLG-AI-36`, `BLG-AI-37`, `BLG-AI-38`, `BLG-AI-39`, `BLG-AI-40`, `BLG-AI-41`, `BLG-AI-43`, `BLG-AI-44`, `BLG-AI-45`, `BLG-AI-46` `Notes` line: dated subsumption ruling (ST-31 AC 1) — authorised under execution_prompt.md §7 named-file rule
- Named-file write: `claude/roadmap/product_value_ratio_history.md`: footnote beneath the History table (ST-90 AC 1) — authorised under execution_prompt.md §7 named-file rule
- Named-file write: `claude/roadmap/ready_pool_history.md`: P3-parked column or note (ST-79 Scope) — authorised under execution_prompt.md §7 named-file rule
- No write to `current_roadmap.md`: ST-67 hands its corrected query to the next `run roadmap`. `role_share_history.md` (ST-88) is written by Post-Ship Closure.

## Deferred Items

| Item | Reason | Next Sprint Candidate? |
|------|--------|----------------------|
| — | None. | — |

## Dependency Map

| Item | Depends On | Type | Status |
|------|-----------|------|--------|
| ST-02 | ST-01 | Internal | Open: sequenced |
| ST-04 | ST-05 | Internal | Open: sequenced |
| ST-17 | ST-16 | Internal | Open: sequenced |
| ST-28 | The first v9.21 backend deploy | External | Open: sequenced |
| ST-32 | ST-31 | Internal | Open: sequenced |
| ST-33 | ST-32 deployed | External | Open: sequenced |
| ST-34 | ST-31; ships with ST-32 (same prompt) | Internal | Open: sequenced |
| ST-35 | ST-31; after ST-32 (same prompt) | Internal | Open: sequenced |
| ST-36 | ST-31 | Internal | Open: sequenced |
| ST-37 | ST-31 | Internal | Open: sequenced |
| ST-38 | ST-31; with ST-36 (same detector) | Internal | Open: sequenced |
| ST-39 | ST-31, ST-36, ST-38 | Internal | Open: sequenced |
| ST-40 | ST-31. Cross-EPIC: ST-08 (EPIC-01) merges first | Cross-EPIC | Open: sequenced |
| ST-41 | ST-31, ST-38, ST-39 | Internal | Open: sequenced |
| ST-42 | ST-31, ST-38, ST-39 | Internal | Open: sequenced |
| ST-45 | Cross-EPIC: ST-01 (EPIC-01), shared month-end helper | Cross-EPIC | Open: sequenced |
| ST-48 | Cross-EPIC: EPIC-04 merged first, so AI tests run on the final prompts | Cross-EPIC | Open: sequenced |
| ST-56 | ST-54, ST-55 (its report covers all three) | Internal | Open: sequenced |
| ST-57 | All front-end EPICs merged (EPIC-01, EPIC-05) | Internal | Open: sequenced |
| ST-58 | ST-57 | Internal | Open: sequenced |
| ST-62 | ST-54, ST-65, ST-66 (final spec files) | Internal | Open: sequenced |
| ST-69 | Cross-EPIC: ST-24 and ST-12 (EPIC-02), same credential inventory and register | Cross-EPIC | Open: sequenced |
| ST-83 | ST-77, ST-78, ST-80 (content patches first) | Internal | Open: sequenced |
| ST-84 | ST-83 | Internal | Open: sequenced |
| ST-85 | ST-83; after ST-77 and ST-88 | Internal | Open: sequenced |
| ST-86 | ST-79, ST-89; same pattern as ST-83 | Internal | Open: sequenced |
| ST-87 | Cross-EPIC: ST-73 (EPIC-07), same script | Cross-EPIC | Open: sequenced |

No circular dependency.

## Execution Sequence

1. **EPIC-02:** ST-12 first (ask for the key at sprint start). ST-13, ST-14, ST-15, ST-19, ST-20, ST-23, ST-24, ST-25; ST-16 → ST-17; live reads ST-18, ST-21, ST-22.
2. **EPIC-03:** ST-27 → ST-26; ST-29, ST-30; ST-28 after the first backend deploy.
3. **EPIC-01:** ST-01 → ST-02; ST-05 → ST-04; ST-08; ST-03, ST-06, ST-07, ST-09, ST-10, ST-11.
4. **EPIC-04:** ST-31 → (ST-32 with ST-34) → ST-35; (ST-36, ST-38), ST-37 → ST-39 → ST-41, ST-42; ST-40; ST-43. ST-33 after deploy.
5. **EPIC-05:** ST-49, ST-44, ST-45, ST-46, ST-47; then one upgrade at a time: ST-51, ST-50, ST-48, ST-52, ST-53.
6. **EPIC-07:** ST-67; ST-74 with ST-75; ST-68–ST-73, ST-76.
7. **EPIC-06:** ST-54, ST-55, ST-59, ST-60, ST-61, ST-63–ST-66; ST-62; ST-57 → ST-58; ST-56 last.
8. **EPIC-08:** ST-77; ST-78, ST-79, ST-80, ST-82, ST-88, ST-89, ST-87, ST-90; ST-81; then ST-83 → ST-84, ST-85; ST-86.

## Multi-EPIC Execution Notes

- **`execution_state.json` owner:** EPIC-02, first in execution order. Other branches check for the file and append.
- **Merge order:** EPIC-02 → EPIC-03 → EPIC-01 → EPIC-04 → EPIC-05 → EPIC-07 → EPIC-06 → EPIC-08.

## Shared-File Ownership Advisory

See the table in `sprint_backlog.md § Merge Order`.

## Risk Flags

| Risk ID | Associated Item | Mitigation Status |
|---------|----------------|------------------|
| RISK-01 | EPIC-02, 03, 04, 07 | Valid: production reads go through the read-only Supabase MCP server, each query shown first. Production writes and paid model runs need the user's go-ahead |
| RISK-02 | EPIC-02 ST-12 | **Changed:** source decided 2026-12-22 (below). Free, but it needs one new credential |
| RISK-03 | EPIC-03 ST-26 | **Closed:** the switch-on had already happened by 2026-12-21 |
| RISK-04 | EPIC-08 | Valid: one EPIC, fixed order, merged last |
| RISK-05 | EPIC-04 | Valid: ST-31 runs first. Up to 4.15d may return to the backlog |
| RISK-06 | Release-level | Valid, and higher than planned: one 90-story sprint, 2.5 times v9.20. Each EPIC merges on its own, so value ships early if the sprint runs long |
| RISK-07 | EPIC-05 | Valid: one story and one CI run per upgrade |

- **Multi-vehicle fix-choice check:** RISK-02 named alternative sources. The choice is made; ST-12 keeps 2.5d, which covers two integrations and a new credential.
- **Possible shortfall:** ST-43 needs 10 production AI outputs, and few AI calls are logged since October.

## Capacity

54.90 / 56.00 = 98.0%. Outcome `pass`, so no WARN acknowledgement is needed. The optional two-sprint phasing was offered and **declined** by the Product Owner on 2026-12-22: one plan, one sprint.

## Outstanding Actions

| Action | Owner | Required Before Seal? |
|--------|-------|----------------------|
| Confirm goal, scope, capacity and release-plan judgement calls | Product Owner | Done: confirmed, 2026-12-22 |
| Confirm the two `strategy_rules.md` named-file writes | Strategy Rules & System Intent Owner | Done: confirmed, 2026-12-22 |
| Create a free Alpha Vantage key and add it to Render production and staging (ST-12) | Infrastructure & Operations Owner | No |
| Read the Anthropic key's workspace and owner type in the console (ST-24) | Cybersecurity & Trust Lead | No |
| Go-ahead for the production debrief regenerations (ST-32, ST-33) | Product Owner | No |
| Staging design checks before merge (ST-52, ST-53) | Head of UX & Design | No |
| In-story rulings before build: ST-07, ST-14, ST-20, ST-31, ST-35, ST-36, ST-38, ST-40, ST-41, ST-42, ST-46, ST-47, ST-71, ST-74, ST-75, ST-81 | Named owners | No |
| Each `post-merge` AC is checked when its event happens; its source item stays open until then | Sprint Execution Engine; Post-Ship Closure Engine | No |
| Any other staging-only AC deferred past merge gets a backlog item before the PR opens (CLAUDE.md §2) | QA & Testing Owner | No |
| Design-session advisory: only ST-40 among the `delegated_decision` stories has a design record (LL-v2.2-SP-01) | Head of Specs Team | No |
| Close or archive items for `groom backlog`: `BLG-OPS-235`, `BLG-GOV-438`, `BLG-GOV-200`, `BLG-GOV-433` (release plan) | PMO Lead | No |

## Observations for Filing

- `positions.md` and `dashboard.md` have headings that carry story IDs, against CLAUDE.md §2 (carried from the v9.20 and v9.21 design gates). Not filed here: this routine may not write `backlog.md`.
