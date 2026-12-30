**Owner:** Infrastructure & Operations Owner; Head of Engineering
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.2
**Last Updated:** 2026-12-30 (ST-74/ST-75, EPIC-05, v9.22, BLG-OPS-247 — Render retention confirmed at 7 days; `ai_output_boundary_samples` added); prior — 2026-12-23 (ST-14, BLG-OPS-240, EPIC-02, v9.21 — `api_call_log` review outcome: 90 days kept); prior — 2026-12-22 (ST-22, BLG-OPS-53, EPIC-04, v9.20 — created)
**Story:** ST-22 (BLG-OPS-53, EPIC-04, `2026-12-17__release-v9.20`)

---

# Application Log Retention Policy

## Purpose and scope

This policy brings every log the application relies on under one page: how long each kind is kept, who controls that, and when to review or archive it. It covers:

- **Supabase platform logs**: the Postgres, API gateway, PostgREST and Supavisor logs that Supabase records for the project, and Postgres's own query statistics (`pg_stat_statements`). These are the "Supabase query logs" of BLG-OPS-53, defined here for the first time.
- **The application's own log tables** in the database: `claude_audit_log`, `gemini_audit_log` and `api_call_log`. Their retention is already defined and enforced; this policy cites it and does not define a second one.
- **Render application logs** (stdout and stderr), cited from `docs/ops/render_log_retention_policy.md`.

The data in all of them belongs to the system's single user: their own trades, positions, settings and AI prompts. No third party's personal data is stored.

## Retention by log

| Log | Retention | Who controls it | Source |
|---|---|---|---|
| `claude_audit_log` | **730 days**, hard delete, daily | This system: `purge_claude_audit_log_older_than_730_days()` via `POST /ops/purge-audit-logs` from `daily-snapshot.yml` | `docs/ops/ai_audit_log_retention_policy.md` (ruled the policy in force, 2026-12-22; see below) |
| `gemini_audit_log` | 90 days, hard delete, daily | This system, same route | `docs/ops/ai_audit_log_retention_policy.md`; `docs/ops/gemini_cost_tracking.md` |
| `api_call_log` | 90 days, hard delete, daily | This system, same route | `docs/ops/ai_audit_log_retention_policy.md` (scope extension, v9.5) |
| `ai_output_boundary_samples` (sampled AI answers, full text; sampling is off by default and has been on in production since 2026-12-24) | 90 days, hard delete, each weekday | This system, same route (since v9.22) | `docs/ops/ai_audit_log_retention_policy.md`; `docs/ops/claude_api_log_hygiene_policy.md` §2.4 |
| Supabase platform logs (Postgres, API gateway, PostgREST, Supavisor) | Set by Supabase from the project's pricing plan; production is on the Free plan. Not configurable on that plan | Supabase | Supabase docs, "Logs" (supabase.com/docs/guides/observability/logs, read 2026-12-22): "Log retention is based on your project's pricing plan" |
| `pg_stat_statements` | Aggregate counts and timings per normalised statement, held until reset or until Postgres evicts the least-used entries | Postgres, on Supabase | Postgres documentation |
| Render application logs | 7 days on the free plan (confirmed in the Render dashboard for production and staging by the Infrastructure & Operations Owner, 2026-12-30) | Render | `docs/ops/render_log_retention_policy.md` |

**`claude_audit_log` ruling (2026-12-22, AI Compliance & Governance Officer, the user, in session).** Two documents disagreed. `docs/governance/ai_audit_log_retention_policy.md` (v1.0, 2026-06-09) set 12 months and said the purge was not yet wired. ST-13 (v9.3, BLG-OPS-94) then wired a 730-day purge and recorded it in `docs/ops/ai_audit_log_retention_policy.md`, without updating the governance document. The owner ruled that **730 days stands**. The governance document now carries a note pointing to the ops policy.

## Supabase query logs

### What they hold, and the privacy rule

Supabase's Postgres logs record errors, warnings, connection events and statements that Postgres is configured to log. On the defaults this system uses, ordinary queries are not logged with their parameter values. `pg_stat_statements` stores statements with their constants replaced by placeholders (`$1`, `$2`), so it holds no row values.

**Rule:** do not turn on statement logging that records parameter values (`log_statement = 'all'` or `'mod'`, or `log_min_duration_statement` with parameters) as a lasting setting. It would copy the user's trades, notes and AI prompts into a second store with its own retention, outside the purges above. If a diagnosis needs it, turn it on for no more than **7 days**, record the dates in the incident or story evidence, and turn it off again.

### Retention

Supabase sets the retention of platform logs from the project's plan, and the Free plan offers no setting to change it. This system does not export or drain them anywhere. They are a short-lived diagnostic aid, not a record. Anything that must be kept is written by the application to its own tables, which follow the purges above.

`pg_stat_statements` may be reset (`SELECT pg_stat_statements_reset()`) after a performance investigation. It is not a record either.

## Archiving

### Method

All the application log tables use **hard delete, not archive**: no archive store exists (`docs/ops/ai_audit_log_retention_policy.md`, "Method"). Supabase and Render logs expire on the providers' side. This policy adds no archive.

### Cadence and triggers

The purges are **time-based and run daily** (`daily-snapshot.yml` → `POST /ops/purge-audit-logs`). On top of that, a retention review (shorter windows, or an archive) is due when **any** of these holds, using the same triggers as `docs/ops/red_flag_events_retention_policy.md` §4.1:

| Trigger | Threshold | How to measure |
|---|---|---|
| Log table size | Any of the log tables over 50 MB, or over 10% of the database | `.github/workflows/db-storage-size-snapshot.yml` (top 10 tables), or a read-only production query |
| Database headroom | Total database over 80% of the Supabase plan's limit (Free plan: 500 MB) | Same |
| Purge failure | `POST /ops/purge-audit-logs` reports rows past retention that were not deleted, or fails on two consecutive days | The route's counts (`docs/ops/ai_audit_log_retention_policy.md`, silent-purge-failure visibility) and `daily-snapshot.yml` runs |

**Review cadence:** quarterly, with the database storage snapshot (`cloud_infra_spend_by_epic.md`, "Database Storage Growth Trend"). Each quarter, the Infrastructure & Operations Owner reads the log tables' sizes from the snapshot and records whether any trigger holds. **First reading (2026-12-22, `db-storage-size-snapshot.yml` run 51036717503):** the database is 42 MB, 8% of the Free plan's limit. `api_call_log` is 24 MB, **57% of the database**, which passes the 10% trigger, so its 90-day retention was reviewed (BLG-OPS-240). **Outcome (2026-12-23, the owners, in session):** 90 days kept, no change; reasons and figures in `docs/ops/ai_audit_log_retention_policy.md`. The table is expected to level off at about 33 MB, so it will keep passing the 10% trigger at each quarterly reading. `claude_audit_log` and `gemini_audit_log` are 64 kB each, 0.1% (run 51038343636).

## Sign-off

- [x] Supabase query log retention defined (platform-controlled, Free plan; no parameter-value statement logging beyond 7 days)
- [x] Existing `claude_audit_log` policy cited, not redefined: 730 days, ruled the policy in force on 2026-12-22
- [x] Archiving cadence defined: daily time-based purge, a quarterly review with the storage snapshot, and size or failure triggers. First check (2026-12-22): `api_call_log` trigger met, review filed as BLG-OPS-240
- [x] Gate condition (6+ months of audit log data): met, cleared 2026-12-10 (`claude_audit_log` introduced 2026-05-28, commit `1381d82d`)
- Prepared by: Sprint Execution Engine (ST-22)
- Date: 2026-12-22
