Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-15

# Delegation Log — 2026-12-10__release-v9.19

## DEL-20261214-01

- **ST Item:** ST-31 — Populate the cost-by-feature-area report with a full month of production data
- **EPIC:** EPIC-04
- **Classification:** delegated_backend (Human-Delegation named at the sprint backlog seal: production read of November 2026 data)
- **Assigned to:** FinOps & Resource Architect; Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2348
- **Branch:** exec/2026-12-10__release-v9.19/EPIC-04
- **Delegated at:** 2026-12-14T12:24:16Z
- **What is needed:** the printed table from `DATABASE_URL=<production URL> python3 scripts/cost_by_feature_area.py --month 2026-11 --render-monthly-usd <November 2026 Render invoice amount>`, run read-only against production, plus the invoice amount used and the date of the read. The script reads `claude_audit_log` and `api_call_log` (no router, service or database-layer change is needed: the generator shipped at v9.14 ST-39). The engine can reach only the staging database, so it cannot run this itself. With the output, the engine fills `docs/ops/cost_by_feature_area.md` §6 and ticks the §7 sign-off line.
- **Spec reference:** `docs/ops/cost_by_feature_area.md#5. Producing the Monthly Table`
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; the read is run by hand, no GitHub Actions workflow is involved.
- **Unblock criteria:** the output and invoice amount are pasted in session; or the owner confirms the read is not available in-sprint, in which case AC 1 is `post-merge` and BLG-OPS-201 stays open (sealed `sprint_backlog.md` ST-31 Staging-only ACs).
- **Commit format required:** `[EPIC-04][ST-31] <description>` pushed to `exec/2026-12-10__release-v9.19/EPIC-04`
- **Supplied (2026-12-14, same session):** instead of the printed table, the user connected the Supabase MCP server to Claude Code read-only (production project, `database`/`debugging`/`docs` tools only, local scope) and the engine ran the script's two queries through it, then built the table with the script's own `partition()`/`render_markdown()`. Invoice amount: $0, as production is on Render's free plan (user, 2026-12-14).
- **Commit SHA:** adbdbdc8d88eb12816df43fee9482b1b07142568
- **Status:** Unblocked — Unblocked in-session — production read access supplied as a read-only Supabase MCP connection, by the user (Infrastructure & Operations Owner), same session as delegation; AC 1 met at `adbdbdc8` (`docs/ops/cost_by_feature_area.md` §6, November 2026, data date 2026-12-14)

## DEL-20261215-01

- **ST Item:** ST-21 — INTC 2026-09-08 trade appears twice in trade history
- **EPIC:** EPIC-03
- **Classification:** delegated_backend (Human-Delegation named at the sprint backlog seal: production data change with the user's dated go-ahead)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2338
- **Branch:** exec/2026-12-10__release-v9.19/EPIC-03
- **Delegated at:** 2026-12-15T11:00:39Z
- **What is needed:** run, in the Supabase SQL editor on production, the guarded delete in `docs/ops/intc_duplicate_trade_history_20261215.md` §Data Fix for row `6572f8da-c8d5-4065-b089-2e02560fe5ae` (the duplicate with no debrief or reflection attached). The engine's production connection is read-only. Go-ahead: the user, 2026-12-15, in session. The engine then re-runs the duplicate query read-only to confirm one row.
- **Spec reference:** `docs/ops/intc_duplicate_trade_history_20261215.md#Data Fix`
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; the change is run by hand, no GitHub Actions workflow is involved.
- **Unblock criteria:** the user confirms the delete ran and the read-only duplicate query returns no rows; or the owner defers it, in which case AC 2 is `post-merge` and BLG-BE-228 stays open (sealed `sprint_backlog.md` ST-21 Staging-only ACs).
- **Commit format required:** `[EPIC-03][ST-21] <description>` pushed to `exec/2026-12-10__release-v9.19/EPIC-03`
- **Status:** Resolved — 2026-12-15T14:23:14Z. The user ran the guarded delete in the Supabase SQL editor; it returned one row (`6572f8da-c8d5-4065-b089-2e02560fe5ae`, INTC, 2026-09-08). Read-only confirmation by the engine: the duplicate query returns no rows, and the kept row `cad2bd50-60f9-4ca0-8783-bcc46c4a2e1f` keeps its 1 debrief and 1 reflection.

## DEL-20261215-02

- **ST Item:** ST-22 — Debrief "R achieved" uses the position's starting stop but is compared with the plan's R target
- **EPIC:** EPIC-03
- **Classification:** delegated_decision (basis ruling by the Metrics Definitions & Analytics Owner before the code change)
- **Assigned to:** Metrics Definitions & Analytics Owner (the user)
- **GitHub Issue:** #2339
- **Branch:** exec/2026-12-10__release-v9.19/EPIC-03
- **Delegated at:** 2026-12-15T13:51:02Z
- **What is needed:** a ruling on which stop R achieved uses in the debrief when a plan exists. Evidence (read-only production query, 2026-12-15): `positions.initial_stop` is the strategy's 5×ATR stop (`INITIAL_ATR_MULTIPLIER = 5.0`, strategy_rules §5) set when the position is entered (INTC 5.00×; MU 5.30× and SNDK 5.62× against the since-refreshed stored ATR); the plan stop is the stop the user planned, and the plan's R target is measured from it. All 5 plan-linked production trades (6 rows, INTC duplicated) have a plan stop below entry and differ from the initial stop by over 1%. MU: +0.59R on $702.85, +2.24R on the plan's $868.00, against 2.2R.
- **Ruling (the user, 2026-12-15, in session):** when the linked plan has a stop below entry and an R target, the debrief's R achieved and R vs target use the plan stop, and the summary names it ("+2.24R against a 2.2R target, measured from your planned stop of $868.00"); the focus-area prompt gets the same figures. A trade with no plan, or no usable plan stop, keeps the 5×ATR basis. Analytics (R distribution) stays on the canonical 5×ATR basis. The Trade History Plan vs Reality panel (stored `plan_vs_reality`, same mismatch) is filed as a backlog item, not fixed in ST-22.
- **Spec reference:** `docs/specs/metrics_definitions.md` (new Debrief R vs plan target entry), the debrief spec
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; a ruling, no workflow.
- **Unblock criteria:** ruling recorded (met at delegation).
- **Commit format required:** `[EPIC-03][ST-22] <description>` pushed to `exec/2026-12-10__release-v9.19/EPIC-03`
- **Status:** Resolved — ruling given 2026-12-15T13:51:02Z

## DEL-20261215-03

- **ST Item:** ST-23 — Debrief focus sentence withheld: the number check fails on numbers taken from the trade's own notes
- **EPIC:** EPIC-03
- **Classification:** human_delegation (production regeneration after deploy; AC 3 production part)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2340
- **Branch:** exec/2026-12-10__release-v9.19/EPIC-03
- **Delegated at:** 2026-12-15T15:36:31Z
- **What is needed:** after `39cbca10` is deployed to production, regenerate the debrief for each of the six production trades in `docs/ops/debrief_numeric_check_failures_20261215.md` (WDC 2026-06-22, SNDK 2026-06-23, INTC 2026-07-01, WDC 2026-08-24, INTC 2026-09-08, DELL 2026-09-24) from Trade History, then confirm with a read-only query that `trade_debriefs.generation_status` is `complete` with a focus sentence on most of them. The local reproduction (real model, production rows read-only) showed a focus sentence on 11 of 12 runs under the digits-only rule; the narrowed symbol rule may show somewhat fewer.
- **Rulings recorded:** note numbers pass exactly as written (the user, AI Compliance & Governance Officer, 2026-12-15); narrowed the same day to numbers the note marks with `$`, `£` or `%`, same symbol, after four review passes found date/count leaks.
- **Spec reference:** `docs/specs/api_contracts/trade_endpoints.md` v2.9.0 (generation_status), `docs/ops/debrief_numeric_check_failures_20261215.md`
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; a manual regeneration through the app, no workflow.
- **Unblock criteria:** six debriefs regenerated after deploy and the read-only check recorded in the ops record. Post-merge; does not block the EPIC-03 PR.
- **Commit format required:** `[EPIC-03][ST-23] <description>` (or a post-merge `[GOVERNANCE]` record)
- **Status:** Resolved — 2026-12-17. The user regenerated the six debriefs on production after deploy and pasted the results in session. 5 of 6 show a focus sentence (WDC 2026-06-22, INTC 2026-07-01, WDC 2026-08-24, INTC 2026-09-08, DELL 2026-09-24); SNDK 2026-06-23 shows none. ST-23 AC 3 ("most of the six") met. Every number in the five focus sentences is a source value or a `$`/`%`-marked note number (e.g. "an extra ~$62 per share", "$8"). Review finding filed as BLG-BE-246 (the summary names an untrailed stop as hit: INTC 2026-09-08, read-only check 2026-12-17).
