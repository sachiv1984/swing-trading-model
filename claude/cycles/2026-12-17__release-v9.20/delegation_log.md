Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-22 (DEL-20261218-01 outcome recorded at sprint close); prior — 2026-12-22 (DEL-20261221-01 production re-run result)

# Delegation Log — 2026-12-17__release-v9.20

## DEL-20261218-01

- **ST Item:** ST-09 — Put access control in front of the front end and the API
- **EPIC:** EPIC-02
- **Classification:** delegated_backend (Human-Delegation named at the sprint backlog seal: provider set-up in the owner's own accounts and the live checks)
- **Assigned to:** Cybersecurity & Trust Lead; Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2375
- **Branch:** exec/2026-12-17__release-v9.20/EPIC-02
- **Delegated at:** 2026-12-18T10:24:40Z
- **What is needed:** the owner set-up in `docs/ops/access_control_runbook.md` §3, steps 1–8, in order: (1) confirm Cloudflare Access can be enabled on the Worker's `workers.dev` hostname on the free plan (if not, stop: escalate, do not buy a domain); (2) create the shared secret and store it as the GitHub secret and the Worker secret `EDGE_SHARED_SECRET` (Render last); (3) a Cloudflare API token scoped to Workers Scripts: Edit, as GitHub secrets `CLOUDFLARE_API_TOKEN`/`CLOUDFLARE_ACCOUNT_ID`; (4) first Worker deploy and the Access application (as set up 2026-12-18: Cloudflare account members, optionally an Emails rule for the owner; 1-month session; record which Include rule is live at the §5 checks) with its AUD tag and team domain; (5) GitHub variables `EDGE_API_ORIGIN`, `EDGE_ACCESS_TEAM_DOMAIN`, `EDGE_ACCESS_AUD`, `EDGE_APP_URL`, then `EDGE_DEPLOY=worker` and a `deploy.yml` run; Render `FRONTEND_URL`; (6) one API workflow dispatched successfully, then `EDGE_SHARED_SECRET` set on Render production; (7) any other public front-end copy suspended; (8) `API_KEY`/`REACT_APP_API_KEY` rotated. Then the §5 checks, each with its date and output. The in-repo layers are built by the engine on this branch: router/middleware `backend/main.py` `edge_secret_middleware` (off until the Render secret is set), the Worker `edge/`, `deploy.yml`'s Worker path, and the edge header in every production-calling workflow and script (§4 inventory). No service or database-layer change.
- **Spec reference:** `docs/ops/access_control_runbook.md#3. Owner Set-Up (Human-Delegation)`; decision `sprint_backlog.md` §Product Owner Sign-Off (RISK-02, 2026-12-17)
- **Workflow-viability pre-check (LL-v9.10-P3-01):** `deploy.yml` last success 2026-12-18T09:54:51Z (run 50270755561); `alert-evaluation.yml` (the step-6 test dispatch) last success 2026-12-18T00:55:56Z (run 50196758994). The Worker path of `deploy.yml` has not run yet: it needs the step 2–5 secrets and variables, which its first step checks by name.
- **Unblock criteria:** the §5 checks recorded with dates (unauthenticated site and API refused; the owner's browser works; each production workflow in §4 has a successful run after the lock), supplied in session or found on resume; then the engine records `credential_policy.md` §1.1 as in place with the 2026-10-15 acceptance ended (AC 3). If not met in-sprint: AC 1–2 are `post-merge`, tracked by BLG-SEC-48, which stays open (sealed `sprint_backlog.md` ST-09 Staging-only ACs).
- **Commit format required:** `[EPIC-02][ST-09] <description>` pushed to `exec/2026-12-17__release-v9.20/EPIC-02`
- **Progress (2026-12-18T14:32:53Z):** Part A of runbook §3 done by the owner in session. Premise confirmed: Cloudflare Access is offered on the Worker's `workers.dev` address on the free plan (Worker URL → protect → All traffic; Cloudflare account login; policy session 1 month). Engine checks (read-only): GitHub secrets `EDGE_SHARED_SECRET`, `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` present; variables `EDGE_ACCESS_AUD`, `EDGE_ACCESS_TEAM_DOMAIN` (`steep-base-d8d3.cloudflareaccess.com`, certs endpoint serves RS256 keys), `EDGE_API_ORIGIN` (matches the production API URL used by the workflows), `EDGE_APP_URL` set; `EDGE_DEPLOY` unset; the app URL unauthenticated returns 302 to the Access login. Worker secret not visible to the engine (owner-confirmed). Part B (switch, lock, rotate, §5 checks) needs the merged code on `main`, so AC 1–2 become post-merge, tracked by BLG-SEC-48.
- **Status:** Unblocked (in-sprint part) — recorded at sprint close 2026-12-22. ST-09 merged with EPIC-02 (PR #2405; story commit `1d9d1fc5`). Runbook §3 Part B was started after the merge: the first Worker deploy ran on 2026-12-21 (deploy run 50764929008; its secret-type failure is filed as BLG-OPS-234). The §5 checks and AC 3 (`credential_policy.md` §1.1 "in place") are not yet recorded, so AC 1–3 are carried post-merge under BLG-SEC-48, which stays open.

## DEL-20261218-02

- **ST Item:** ST-11 — Turn on row-level security for every table the backend creates, and check it in CI
- **EPIC:** EPIC-02
- **Classification:** autonomous story; this staging write is a Human-Delegation (sealed `sprint_backlog.md` ST-11 notes: "Any staging read or `ENABLE ROW LEVEL SECURITY` on staging needs the user's dated go-ahead")
- **Assigned to:** Data Model & Domain Schema Owner; Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2377
- **Branch:** exec/2026-12-17__release-v9.20/EPIC-02
- **Delegated at:** 2026-12-18T10:24:40Z
- **What is needed:** the go-ahead was given in session (2026-12-18, read then enable), but the engine's staging role `readonly_staging` owns no table, and all 41 are owned by `postgres` (read 2026-12-18T10:06:27Z), so the ALTERs cannot run from here. Run, in the Supabase SQL editor on **staging**, first `ALTER ROLE readonly_staging BYPASSRLS;` (without it the engine's role reads no rows once RLS is on: `data_model.md` DS-46 Read-only roles; if Supabase refuses it, stop and tell the engine, which escalates to the Data Model & Domain Schema Owner rather than switching RLS on), then `ALTER TABLE <t> ENABLE ROW LEVEL SECURITY;` for each table `SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity;` lists (39 on 2026-12-18), for example with `DO $$ DECLARE t text; BEGIN FOR t IN SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND NOT rowsecurity LOOP EXECUTE format('ALTER TABLE public.%I ENABLE ROW LEVEL SECURITY', t); END LOOP; END $$;`. The engine then re-runs the read-only query and records the date and the 0-row result, and confirms `SELECT count(*) FROM positions` through `readonly_staging` is unchanged from before (non-zero).
- **Spec reference:** `docs/specs/data_model.md#DS-46 — Row-level security on every public table (v2.76, 2026-12-18)`
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; the change is run by hand, no GitHub Actions workflow is involved.
- **Unblock criteria:** the user confirms the block ran on staging and the engine's read-only re-check returns no rows. Production is `post-merge` by the sealed plan (RLS reaches production's runtime tables when the merged backend deploys; production was enabled by hand on 2026-12-17), tracked by BLG-BE-247.
- **Commit format required:** `[EPIC-02][ST-11] <description>` pushed to `exec/2026-12-17__release-v9.20/EPIC-02`
- **Status:** Resolved — 2026-12-18T13:00:56Z. The owner ran `ALTER ROLE readonly_staging BYPASSRLS` and the enable block on staging. Read-only re-check by the engine: the Verification query returns no rows (41/41 tables with RLS on); `readonly_staging` has `rolbypassrls` true and reads `positions` (2 rows). Production stays post-merge (BLG-BE-247).

## DEL-20261218-03

- **ST Item:** ST-13 — Run the secret scan before a PR opens, and stop example UUIDs failing it
- **EPIC:** EPIC-02
- **Classification:** delegated_decision (the `.gitleaks.toml` UUID allowlist, decided by the Cybersecurity & Trust Lead)
- **Assigned to:** Cybersecurity & Trust Lead (the user)
- **GitHub Issue:** #2379
- **Branch:** exec/2026-12-17__release-v9.20/EPIC-02
- **Delegated at:** 2026-12-18 (asked in session with the other EPIC-02 rulings; exact time not recorded)
- **What is needed:** a ruling on whether the `generic-api-key` rule should let a bare UUID through in API spec files. Evidence: example and fixture UUIDs in `docs/reference/openapi.yaml` and `docs/specs/api_contracts/*.md` failed CI Secret Scan (v9.18 and v9.19 precedents, each fixed by a `.gitleaksignore` fingerprint after the PR had opened). Options: adopt a narrow allowlist (UUID-shaped values only, the two spec paths only, `generic-api-key` only); or keep per-finding fingerprints.
- **Ruling (the user, 2026-12-18, in session):** adopt the allowlist. Scope as above: a value that is exactly a UUID, in `docs/reference/openapi.yaml` or `docs/specs/api_contracts/*.md`, for `generic-api-key` only. Every other rule still runs on those files, and a real-format key in them still fails (`tests/test_gitleaks_uuid_allowlist.py`, run in CI by `secret-scanning.yml` job `uuid-allowlist-proof`).
- **Spec reference:** `.gitleaks.toml` (`[[rules.allowlists]]` under `generic-api-key`); `claude/system/execution_prompt.md` §3.2.B Pre-PR secret scan
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; a ruling, no workflow.
- **Unblock criteria:** ruling recorded (met at delegation).
- **Commit format required:** `[EPIC-02][ST-13] <description>` pushed to `exec/2026-12-17__release-v9.20/EPIC-02`
- **Status:** Resolved — ruling given 2026-12-18

## DEL-20261221-01

- **ST Item:** ST-14 — Label what each number in the debrief prompt is, so the focus sentence states it correctly
- **EPIC:** EPIC-03
- **Classification:** delegated_backend; the engine builds the prompt change (as ST-09), and the real-model re-run is a Human-Delegation (sealed `sprint_backlog.md` ST-14 notes: `ANTHROPIC_API_KEY` is not in the execution environment)
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2380
- **Branch:** exec/2026-12-17__release-v9.20/EPIC-03
- **Delegated at:** 2026-12-21T14:09:32Z
- **What is needed:** re-run the v9.19 ST-23 reproduction (`docs/ops/debrief_numeric_check_failures_20261215.md` §What Was Run) on the six production trades at prompt `v1.3`: inputs read through the read-only Supabase MCP (each query shown first), the real `generate_trade_debrief()` with writes captured, and the model called with the user's key, two runs per trade. Recorded: the number of runs showing a focus sentence (v9.19 baseline 11 of 12), DELL's and SNDK's sentences against AC 1, and each shown sentence through `ai_service.parameter_change_failures()` and the prescriptive scan (AC 2). Run after ST-17 (which also changes the prompt inputs), so one re-run covers both.
- **Spec reference:** `docs/specs/api_contracts/trade_endpoints.md#POST /trades/{trade_id}/debrief` (`prompt_version` v1.3)
- **Workflow-viability pre-check (LL-v9.10-P3-01):** not applicable; a local run, no GitHub Actions workflow.
- **Unblock criteria:** the key supplied for the run in session (or the run done by the user) and the results recorded in the ops record. If not met in-sprint, AC 1–2 are `post-merge`, tracked by BLG-AI-41 (sealed plan).
- **Commit format required:** `[EPIC-03][ST-14] <description>` pushed to `exec/2026-12-17__release-v9.20/EPIC-03`
- **Status:** Post-merge — the user chose, 2026-12-21 in session, to leave AC 1–2 post-merge as the sealed plan allows: regenerate the six debriefs on production after deploy and record the result. Tracked by BLG-AI-41 (stays open until met). **Re-run 2026-12-22 (production, v1.3, two runs):** AC 1 SNDK met, DELL not testable; AC 2 not met (8 of 12 show a sentence; all shown pass §13.2 and the prescriptive scan); cause: note dates repeated by the model, failed by the 2026-12-15 ruling. The user (AI Compliance & Governance Officer) kept BLG-AI-41 open pending the v1.4 prompt fix BLG-AI-44; BLG-AI-45 filed. Record: `docs/ops/debrief_numeric_check_failures_20261215.md` §v1.3 Production Re-run.
