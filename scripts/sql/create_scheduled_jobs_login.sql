-- The login used by scheduled jobs: reads everything, writes one table, cannot
-- change the schema (BLG-OPS-256). Run by the owner in the Supabase SQL editor.
--
-- 1. Replace PUT_A_LONG_RANDOM_PASSWORD_HERE below (letters and digits only, 30 or
--    more). Never save the real password in this file, a commit or a chat.
-- 2. Run the whole script. The last result must say "ready" on every row.
-- Safe to run again: it sets a new password and the same rights.

BEGIN;

SELECT set_config('jobs.password', 'PUT_A_LONG_RANDOM_PASSWORD_HERE', true) IS NOT NULL AS password_read;

DO $$
DECLARE
  password text := current_setting('jobs.password');
BEGIN
  IF password LIKE 'PUT\_A%' OR password !~ '^[A-Za-z0-9]{30,}$' THEN
    RAISE EXCEPTION 'Replace the placeholder with a password of 30 or more letters and digits';
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'scheduled_jobs') THEN
    CREATE ROLE scheduled_jobs LOGIN;
  END IF;
  -- BYPASSRLS: without it a login that owns no table reads no rows, with no error.
  EXECUTE format('ALTER ROLE scheduled_jobs WITH LOGIN BYPASSRLS NOCREATEDB NOCREATEROLE PASSWORD %L', password);
END $$;

GRANT pg_read_all_data TO scheduled_jobs;

-- us-earnings-calendar-refresh.yml replaces the one row of this table.
GRANT INSERT, UPDATE ON public.us_earnings_calendar TO scheduled_jobs;

COMMIT;

SELECT check_name, CASE WHEN ok THEN 'ready' ELSE 'PROBLEM' END AS result
FROM (VALUES
  ('reads tables',            has_table_privilege('scheduled_jobs', 'public.portfolios', 'SELECT')),
  ('reads past row security', (SELECT rolbypassrls FROM pg_roles WHERE rolname = 'scheduled_jobs')),
  ('writes the calendar',     has_table_privilege('scheduled_jobs', 'public.us_earnings_calendar', 'INSERT')
                              AND has_table_privilege('scheduled_jobs', 'public.us_earnings_calendar', 'UPDATE')),
  ('cannot write elsewhere',  NOT EXISTS (
      SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
      WHERE n.nspname = 'public' AND c.relkind IN ('r', 'p') AND c.relname <> 'us_earnings_calendar'
        AND has_table_privilege('scheduled_jobs', c.oid, 'INSERT, UPDATE, DELETE, TRUNCATE'))),
  ('owns nothing',            NOT EXISTS (
      SELECT 1 FROM pg_class WHERE relowner = (SELECT oid FROM pg_roles WHERE rolname = 'scheduled_jobs'))),
  ('cannot create tables',    NOT has_schema_privilege('scheduled_jobs', 'public', 'CREATE'))
) AS checks (check_name, ok);
