**Owner:** Backend Engineering Patterns Owner; Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-14 (ST-31, EPIC-04, v9.19 — first production measurement added to the review log (§6)); prior — 2026-12-14 (ST-27/ST-28, BLG-BE-24/BLG-OPS-41, EPIC-04, v9.19 — created: retention policy (§3) and archiving strategy (§4)); prior history retained — see prior entries in version control
**Source:** ST-27 (BLG-BE-24) and ST-28 (BLG-OPS-41), EPIC-04, `2026-12-10__release-v9.19`
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Red Flag Events: Retention Policy and Archiving Strategy

## 1. Purpose and Gate

`red_flag_events` grows without bound: nothing deletes or moves its rows. This document sets how long rows are kept (§3, the retention policy, ST-27) and when and how they would be archived (§4, the archiving strategy, ST-28). The two stories share one document because they share one table and one decision.

**Gate: the table is more than 6 months old (verified 2026-12-14).** `red_flag_events` was created by commit `59a28c4b` (authored 2026-05-22T09:42:50Z, "[EPIC-03][ST-07][ST-08] Arc 5 Red Flag Journal — data model, backend, and frontend") and reached production with v4.0, shipped 2026-05-25. On 2026-12-14 it has been in production for over 6 months. Release Planning restated the gate on 2026-12-10 (`stage4_backlog_slice.md` ST-27, ST-28).

**Decision (2026-12-14):** the user, as Backend Engineering Patterns Owner and Infrastructure & Operations Owner, ruled in session at ST-27/ST-28 Pass A: keep every row in the active table; archiving review starts only when a size or query-time trigger fires; any future archive must stay readable by the table's readers; review once a year. §2 gives the reason.

## 2. The Table and Its Readers

**Schema** (`backend/database.py` `ensure_red_flag_events_table`, `ensure_red_flag_events_severity_column`): `id` UUID primary key, `event_type` TEXT NOT NULL, `ticker` TEXT NOT NULL, `position_id` UUID (nullable), `context` JSONB, `severity` VARCHAR(20) (default `info`), `created_at` TIMESTAMPTZ NOT NULL. Indexes: `idx_rfe_event_type` (`event_type`), `idx_rfe_ticker` (`UPPER(ticker)`), `idx_rfe_created_at` (`created_at DESC`).

**Writers:** one row per rule override or skipped check, written by:
- `POST /portfolio/position` (`main.py` `_write_trade_entry_override_event`): `pre_entry_override`, context `source: trade_entry`;
- trade plan save (`routers/trade_plans.py`): `pre_entry_override` and `checklist_skipped`, context `source: trade_plan` and the plan's `plan_id`.

Rows are written at most a few times per trade, so the table grows with the number of trades. It was not among the 10 largest tables in the first production storage snapshot (2026-08-08: every table outside the top 10 was under 168 kB, total database 16 MB; `docs/ops/cloud_infra_spend_by_epic.md`).

**Readers.** Several read old rows, not only recent ones:

| Reader | Window | What changes if old rows leave the table |
|--------|--------|------------------------------------------|
| `get_rules_followed_evidence` (`database.py`): Rules Followed for a position (`metrics_definitions.md` §Rules Followed (per closed trade)) | All events for the given positions, any age | A closed trade's Rules Followed result flips to "followed" when its override event is gone |
| `get_arc5_composite_for_range` (`database.py`): Arc 5 composite score | Any `[start_date, end_date)` range | Past ranges score as if no events happened |
| Monthly reports (`services/reports_service.py`): red flag event count and most frequent breach | The report's month | Past months' reports change when regenerated |
| `get_red_flag_events` (`database.py`): `GET /portfolio/red-flag-journal` | Paginated, filterable, all time | Old entries disappear from the journal |
| Arc 5 compliance (`GET /analytics/arc5-compliance`), weekly digest (`services/si05_digest_service.py`) | Last 7 days or the digest week | Nothing (recent rows only) |

Moving rows older than a fixed age (for example 12 months) out of the table would therefore silently change past results. That is why §3 keeps every row and §4 requires any archive to stay readable.

## 3. Retention Policy

### 3.1 Retention window

**Keep every row in `red_flag_events` indefinitely.** No age-based deletion or move. The table is a compliance record: it is the evidence behind Rules Followed and the Arc 5 scores for every past trade and period.

### 3.2 Minimum required fields

Every retained row, and any row moved to an archive under §4, keeps all of these fields unchanged:

| Field | Why it is required |
|-------|-------------------|
| `id` | Identity; lets an archive be reconciled with the active table |
| `event_type` | What rule was broken; every reader filters or groups on it |
| `ticker` | Journal filter and display; the `UPPER(ticker)` index |
| `position_id` | Links the event to a position for Rules Followed (nullable: plan-save events are written before the position exists) |
| `context` | Holds `plan_id`, which links plan-save events to the position later; `source` and `override_acknowledged` |
| `severity` | Journal display and filtering |
| `created_at` | Every date-window reader |

No field may be dropped, truncated or summarised to save space. If storage ever forces a choice, archive whole rows under §4 instead.

### 3.3 Review cadence

**Once a year,** in the first sprint after each anniversary of this policy (next: on or after 2027-12-14), the Infrastructure & Operations Owner checks the §4.1 triggers and records the figures in §6. The check is also due whenever any §4.1 trigger is seen outside the yearly review (for example in a `db-storage-size-snapshot.yml` run).

## 4. Archiving Strategy

### 4.1 Triggers (size-based and query-time, not age-based)

Archiving is reviewed, not started automatically, when **any** of these holds:

| Trigger | Threshold | How to measure |
|---------|-----------|----------------|
| Table size | `pg_total_relation_size('red_flag_events')` over 50 MB, or over 10% of the database | Production read-only query, or `.github/workflows/db-storage-size-snapshot.yml` (lists the top 10 tables) |
| Database headroom | Total database over 80% of the Supabase plan's limit (Free plan: 500 MB) | Same |
| Query time | The journal query (`get_red_flag_events`, first page, no filter) or `get_rules_followed_evidence` for 50 positions takes over 100 ms of execution time | `EXPLAIN ANALYZE` on production, read-only |

The 100 ms query-time threshold is on the query's own execution time, not endpoint latency: endpoint p95 is dominated by the Supabase connection floor (about 1.1 s or more, `docs/ops/api_performance_baseline.md` §3) and would not show a slow query.

A trigger firing starts a review by the Infrastructure & Operations Owner and the Backend Engineering Patterns Owner. Their first options are cheaper than archiving: an index for the slow query, or a larger plan. Archiving is chosen only if those do not fix the trigger.

### 4.2 Procedure, if archiving is chosen

1. Create `red_flag_events_archive` in the same database, with the same columns and types as §3.2 and indexes on `created_at`, `position_id` and `UPPER(ticker)`. Record it as a new DS-xx block in `docs/specs/data_model.md`.
2. Change every reader in §2 that reads old rows to read both tables (a `UNION ALL` view, or the archive joined in) **before** any row moves. Add a test per reader that a moved row gives the same answer as before the move.
3. Move rows in one transaction: `INSERT INTO red_flag_events_archive SELECT ... WHERE created_at < <cutoff>` then `DELETE` the same rows, with the cutoff chosen at the review. Compare counts before and after.
4. Record the run (date, cutoff, rows moved, sizes before and after) in §6.

Cold storage outside the database (files or object storage) is not used: no reader could read it, and Rules Followed and the Arc 5 scores would change (§2).

### 4.3 What is out of scope

This document sets policy only. It adds no purge, no archive table and no scheduled job; none is needed until a §4.1 trigger fires. `POST /ops/purge-audit-logs` does not and must not touch `red_flag_events`.

## 5. Related Documents

- `docs/ops/ai_audit_log_retention_policy.md`: hard-delete retention for the audit and call-log tables, which, unlike this one, have no long-range reader.
- `docs/ops/cloud_infra_spend_by_epic.md` §Database Storage Growth Trend: the storage snapshot this policy's size triggers read.
- `docs/specs/metrics_definitions.md` §Rules Followed (per closed trade); `docs/specs/api_contracts/red_flag_journal.md`.

## 6. Review Log

| Date | Reviewer | Table size | Database size | Journal query time | Trigger fired? | Action |
|------|----------|-----------:|--------------:|-------------------:|----------------|--------|
| 2026-12-14 | Policy created (ST-27/ST-28) | not measured | 16 MB on 2026-08-08 | not measured | No (no measurement exceeds a threshold; table outside the top 10 on 2026-08-08) | None |
| 2026-12-14 | Sprint Execution Engine (production read, read-only Supabase connection, during ST-31) | 80 kB (14 rows, oldest 2026-05-26) | 39 MB (about 8% of the free plan's 500 MB) | not measured | No (table 0.2% of the database; every measured value far below its threshold) | None |

## 7. Sign-Off

- [x] Retention policy produced, with the retention window (§3.1), minimum required fields (§3.2) and review cadence (§3.3): ST-27
- [x] Archiving strategy produced, with the trigger (§4.1, size- and query-time-based) and procedure (§4.2): ST-28
- [x] Gate (table 6+ months old) verified before commencing: §1
- Decision: the user, as Backend Engineering Patterns Owner and Infrastructure & Operations Owner, 2026-12-14 (in session)
- Prepared by: Sprint Execution Engine (ST-27, ST-28)
- Date: 2026-12-14
