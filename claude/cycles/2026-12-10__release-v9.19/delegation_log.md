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
- **Status:** Open
