**Owner:** Backend Engineering Patterns Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 0.2
**Last Updated:** 2027-01-01 (BLG-OPS-256 — migrations run through `database-migration.yml`; file fields, rollback files and §6–§7 rewritten to match); prior — 2026-03-17
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Database Migration Governance Standard

---

## 1. Purpose

This document defines the governance standard for all database schema migrations in the Momentum Trading Assistant backend. It ensures migrations are safe, reversible where possible, reviewed before application, and recoverable if they fail.

All schema changes — including `CREATE TABLE`, `ALTER TABLE`, `ADD COLUMN`, `DROP COLUMN`, `CREATE INDEX`, and constraint modifications — are subject to this standard.

---

## 2. When This Standard Applies

This standard applies to:
- Any change to the database schema (`schema.sql` or equivalent)
- Any Alembic migration script or raw SQL migration file
- Any data migration that modifies existing rows in a table used by the production API

It does **not** apply to:
- Read-only queries
- Application configuration changes with no schema effect
- Test database setup scripts (`tests/fixtures/`)

---

## 3. Migration File Naming Convention

```
YYYYMMDD_NNN_<short_description>.sql
```

| Component | Rule |
|-----------|------|
| `YYYYMMDD` | Date migration was authored (not applied) |
| `NNN` | Three-digit sequence number within that date (001, 002, ...) |
| `<short_description>` | Snake-case description of the change (max 50 chars) |

**Examples:**
- `20260317_001_add_entry_fx_rate_to_positions.sql`
- `20260317_002_create_user_notification_preferences.sql`

Migration files are stored in `backend/migrations/`.

---

## 4. Required Migration File Fields

Every migration file must include a header comment block with the following fields:

```sql
-- Migration: 20260317_001_add_entry_fx_rate_to_positions.sql
-- Description: Adds entry_fx_rate column to positions table for explicit FX rate tracking at entry
-- Author: <role or name>
-- Date: 2026-03-17
-- Reversible: Yes
-- Risk assessment: Low — additive column, nullable, no existing rows affected
-- Spec reference: docs/specs/api_contracts/reports_endpoints.md §entry_fx_rate
```

| Field | Required | Notes |
|-------|----------|-------|
| `Migration` | Yes | File name (self-referential) |
| `Description` | Yes | One sentence describing what changes and why |
| `Author` | Yes | Role or name |
| `Date` | Yes | Authoring date |
| `Reversible` | Yes | `Yes` or `No`. `Yes` needs a rollback file with the same name ending `.down.sql`; `No` must not have one |
| `Risk assessment` | Yes | Low / Medium / High with brief justification |
| `Spec reference` | Yes if applicable | Canonical spec section that requires this field |

If a migration is **not reversible** (e.g. `DROP COLUMN` with data loss), the `Risk assessment` must be `High` and the migration requires Head of Engineering + Data Model Domain & Schema Owner sign-off before application.

---

## 5. Review Requirements

| Migration type | Required reviewers |
|----------------|-------------------|
| Additive (ADD COLUMN, CREATE TABLE, CREATE INDEX) | Second engineer review |
| Structural (ALTER COLUMN type, RENAME) | Second engineer + Schema Owner |
| Destructive (DROP COLUMN, DROP TABLE, TRUNCATE) | Head of Engineering + Schema Owner |
| Data migration (UPDATE existing rows) | Head of Engineering + Director of Quality |

Review must be recorded as a pull request comment or sign-off commit before the migration is applied to staging or production.

---

## 6. Application Procedure

### 6.1 Pre-Application Checklist

Before applying any migration:

- [ ] Migration file follows naming convention (§3)
- [ ] All required header fields present (§4)
- [ ] Review completed and recorded (§5)
- [ ] Migration tested against a local or staging copy of the database
- [ ] Rollback SQL tested (for reversible migrations)
- [ ] Application is not currently under load (or a maintenance window is open)
- [ ] Current schema state backed up (or snapshot confirmed in staging)

### 6.2 Running a Migration

Every migration file runs through the `Database Migration` workflow (`.github/workflows/database-migration.yml`), started from `main` once the file's pull request is merged. Its stages run in order, and a failure stops the run:

| Stage | What it proves |
|---|---|
| Check | The file follows §3 and §4, came through a merged pull request, and uses only allowed statements. Its text and checksum are shown on the run page |
| Trial | On a throwaway copy of the production schema, without rows: forward, back, forward again. The schema must match each time |
| Staging | It works on staging's real rows |
| Production | Only when the run targets production, and only after a person approves that run |

To run it: Actions → Database Migration → Run workflow → enter the file name. Choose `staging` first, run the integration tests, then run it again for `production`; staging answers "already applied". Read the text and checksum on the run page before approving.

Each database records what was applied in `migration_log.applied` (file name, checksum, run, time), in the same transaction as the change. A file that was applied is never edited: write a new one.

**Not allowed in a migration file:** transaction commands, `CONCURRENTLY`, `VACUUM`, `COPY`, `psql` commands, and creating or changing a role, user or database. A new table must enable row-level security in the same file.

**Data checks:** the trial has no rows, so a change that depends on them (such as `SET NOT NULL`) is first proved on staging. Check production's rows with a read-only query before approving.

**Schema changes at app startup** (`ensure_*` functions in `backend/database.py`) do not go through this workflow.

### 6.3 Production Controls

- The login that can change the production schema is `MIGRATION_DATABASE_URL`, a secret of the GitHub environment `production-database` only. It is never a repository secret.
- That environment needs a required reviewer, no administrator bypass, and `main` as its only branch. The workflow checks all three, and that this run was approved, and stops otherwise.
- "Prevent self-review" stays off: the repository has one owner, who would otherwise be unable to approve a run they started.
- No token used by automation may have the Deployments, Environments or Administration write permission, so automation cannot approve a run or change the rules.
- The last successful `production-db-backup.yml` run must be under 36 hours old and newer than the last migration. If not, run the backup and start again.
- Scheduled jobs use the `scheduled_jobs` login (`scripts/sql/create_scheduled_jobs_login.sql`): it reads every table, writes `us_earnings_calendar` only, and cannot change the schema.

---

## 7. Incident Procedure

### 7.1 A Migration Fails

The file runs in one transaction that waits at most 5 seconds for a lock and 2 minutes for a statement. A failure therefore leaves the database as it was. The log shows only the Postgres error code and object names, because run logs are public. Fix the file in a new pull request; do not run it again unchanged unless the cause was a lock timeout.

### 7.2 Undoing an Applied Migration

Run the workflow with the same file and the action `rollback`. It goes through the same trial, staging and approval. A rollback that drops a column or table loses what was written to it. If the migration is not reversible, escalate to the Head of Engineering, and restore from backup if data is at risk.

### 7.3 Post-incident

- Document the failure, root cause, and resolution in the migration's PR
- Add a post-incident note to `docs/ops/` if the failure reveals a gap in this governance standard

---

## 8. Cross-References

- Database schema: `docs/specs/data_model.md`
- Backend implementation patterns: see engineering standards (no standalone `backend_engineering_patterns.md` exists at time of writing — this document is a peer standard)
- Spec-driven schema changes: changes required by API contracts should reference the relevant spec section (see §4 `Spec reference` field)
- Staging environment: `docs/ops/` (staging runbook, if present)

---

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.2 | 2027-01-01 | BLG-OPS-256: migrations run through an approved workflow with a trial, a log table and tested rollback files. |
| 0.1 | 2026-03-17 | Initial version. ST-16 — EPIC-05 (Documentation & Standards Pack). v2.0 sprint cycle 2026-03-17__release-v2.0. Backend Engineering Patterns Owner + Head of Engineering sign-off. |
