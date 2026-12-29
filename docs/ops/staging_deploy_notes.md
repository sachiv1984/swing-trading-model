**Owner:** Infrastructure & Operations Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 1.7
**Last Updated:** 2026-12-29 (ST-57, EPIC-04, v9.22, BLG-OPS-245 — §3: the free-tier conclusion states the visibility and what CI as a whole uses); prior — 2026-11-11 (ST-15, EPIC-04, v9.16, BLG-OPS-199 — §4: a missing `render_service_id` now fails the smoke host check; expected ID read from `STAGING_SERVICES`); prior — 2026-10-28 (BLG-OPS-196 — §4: retired `RENDER_STAGING_DEPLOY_HOOK` deleted after the first green two-service run on `main`); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Staging Deploy Notes

---

## 1. Overview

Automated staging re-deployment is configured via `.github/workflows/staging-deploy.yml` (BLG-OPS-27, ST-09, v4.0). This document records the design rationale, build minute impact assessment, and operational notes.

---

## 2. Design: Path-Filter Approach (RISK-03)

The deploy workflow triggers only on pushes to `main` that include changes to source files:

| Trigger paths | Effect |
|---------------|--------|
| `src/**`, `backend/**`, `public/**` | Trigger staging deploy |
| `package.json`, `package-lock.json`, `requirements.txt` | Trigger staging deploy |
| `docs/**`, `claude/**`, `*.md` | **No trigger** — docs-only commits are filtered out |

This ensures governance-only commits (sprint artefacts, changelogs, audit records) do not consume build minutes or cause unnecessary staging restarts.

**Decision authority:** Product Owner accepted RISK-03 (path-filter approach) 2026-05-24. ESC-RISK-03 resolved.

---

## 3. Build Minute Impact Assessment

**Updated (ST-13, BLG-OPS-25, EPIC-03, v9.0):** the `deploy-staging` job now polls for the new deploy to actually go live (`scripts/wait_for_staging_deploy_live.py`, via the Render platform API — same mechanism `staging-deploy-drift-check.yml` already uses, not a fixed sleep) and then runs a post-deploy smoke test suite (`scripts/staging_smoke_test.py`). A second, independent workflow (`staging-smoke-test.yml`) runs the same smoke suite on a schedule. All additions are still well within free-tier budget.

| Factor | Value |
|--------|-------|
| GitHub-hosted runner | ubuntu-latest |
| `deploy-staging` job runtime per trigger | ~1–3 minutes typically (curl call + deploy-status poll, usually well under its 8-minute timeout for a free-tier build + smoke test suite, ST-13) |
| Expected code-change merges per sprint | 5–15 |
| Expected monthly minutes from `deploy-staging` | ~30–135 minutes (wider range than a fixed-sleep design, since actual build time varies) |
| `staging-smoke-test.yml` schedule | every 6 hours (4×/day) |
| `staging-smoke-test.yml` job runtime per run | well under 1 minute typically (4 GET requests + wake-up ping) |
| Expected monthly minutes from `staging-smoke-test.yml` | ~120 runs/month × <1 min ≈ well under 120 minutes |
| Combined expected monthly minutes | ~150–255 minutes |
| GitHub free tier (private repos) | 2,000 minutes/month |
| Projected monthly utilisation | ~8–13% of free-tier quota |

**Conclusion (2026-12-29, ST-57, v9.22):** the repository is public, so these minutes are not billed. If it becomes private they fit 2,000 minutes on their own, but CI as a whole uses about 18,700 a month: see "If the repository becomes private" in `scheduled_workflows_inventory.md`. `deploy-staging`'s smoke test only runs on real deploy-triggering pushes (same path-filter as before, §2); `staging-smoke-test.yml`'s cadence (every 6 hours) was chosen to catch a between-deploys regression within a reasonable window without approaching a meaningful fraction of the quota — if usage patterns ever warrant tightening it, the cron expression is the only thing that needs to change. The deploy-status poll's 8-minute timeout is a worst-case ceiling, not a typical runtime — it only consumes that much if the build genuinely takes that long or gets stuck, in which case the job correctly fails fast rather than running the smoke test against an unconfirmed deploy (see `staging-deploy.yml`'s own comments).

---

## 4. Render Deploy Hook Setup

Staging has two Render services, and a deploy hook deploys exactly one. Each has its own secret (ST-29, BLG-OPS-189, v9.13):

| Service | Render ID | Secret |
|---|---|---|
| `trading-assistant-api-staging` (backend) | `srv-d6rtdg94tr6s73ce2j6g` | `RENDER_STAGING_BACKEND_DEPLOY_HOOK` |
| `trading-assistant-staging` (frontend) | `srv-d6rtdg94tr6s73ce2j60` | `RENDER_STAGING_FRONTEND_DEPLOY_HOOK` |

For each service:

1. Open the Render dashboard → that service → **Settings** → **Deploy Hook**
2. Copy the deploy hook URL (format: `https://api.render.com/deploy/srv-xxxxx?key=yyyy`)
3. Add it to GitHub repository secrets under that service's secret name above:
   - Repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**

`RENDER_STAGING_DEPLOY_HOOK` is retired and was deleted on 2026-10-28, after the first two-service run on `main` passed (run 40680643380, BLG-OPS-196).

**What `staging-deploy.yml` does with them.** For each service, `scripts/trigger_staging_deploy.py` calls the hook with `?ref=<the run's commit>` (so the service builds that commit, not whatever its Branch setting points at), reads the deploy ID from the hook's response and looks it up under the expected service (`GET /v1/services/{id}/deploys/{deployId}`, using `RENDER_PLATFORM_API_KEY`). A 404 there means the secret holds another service's hook, and the step fails with that message. `scripts/wait_for_staging_deploy_live.py --service <name> --deploy-id <id>` then follows that deploy until it is live on the run's commit, and fails at once if it ends as `build_failed`, `update_failed`, `pre_deploy_failed`, `canceled` or `deactivated`. A missing secret fails its trigger step with the setup instructions. `tests/test_staging_deploy_both_services.py` fails if the workflow calls only one hook, waits on a service it did not deploy, or still reads the retired secret.

**The smoke test confirms the host behind `STAGING_API_URL`.** `scripts/staging_smoke_test.py` reads `GET /health/detailed`'s `render_service_id` (Render's `RENDER_SERVICE_ID`, `health_endpoints.md` v1.8) and fails with `WRONG STAGING HOST` unless it is `srv-d6rtdg94tr6s73ce2j6g`. A host that does not report the field also fails, with `UNIDENTIFIED STAGING HOST` (ST-15, BLG-OPS-199, v9.16; it was a warning until `BLG-OPS-196` showed the field on staging). The expected ID is defined once, in `scripts/check_staging_deploy_drift.py`'s `STAGING_SERVICES`, which the smoke test imports. This runs in both `staging-deploy.yml` and the scheduled `staging-smoke-test.yml`.

**History.** Found 2026-10-15 (ST-29, v9.12, BLG-OPS-181): the single `RENDER_STAGING_DEPLOY_HOOK` held the frontend's hook, and the frontend's branch was `exec/2026-09-09__release-v9.3/EPIC-02`. Every run from 2026-09-03 deployed the frontend from that old branch and timed out waiting on the backend, which changed only by manual deploy (Render auto-deploy is off). Also found 2026-10-15: `STAGING_API_URL` pointed at a host other than the staging backend, which answered as `90099bec` after both staging services were live on `efdd9494`; the user reset the secret, and the smoke test then passed (run 38721722314). Both now fail loudly instead (above). No Build Filters are set on staging (checked 2026-10-15).

---

## 5. BLG-OPS-25 Dependency (Smoke Test Integration)

BLG-OPS-25 (automated staging smoke test) requires a deployed staging environment as a trigger. The deploy hook mechanism introduced by this workflow (BLG-OPS-27) satisfies BLG-OPS-25's gate condition. When BLG-OPS-25 is implemented, the smoke test workflow can trigger after `staging-deploy` completes using `workflow_run` event:

```yaml
on:
  workflow_run:
    workflows: ["Deploy to Staging (Render)"]
    types: [completed]
    branches: [main]
```

---

## 6. Known Limitations

| Limitation | Notes |
|------------|-------|
| Deploy hook does not confirm deploy success | Render returns HTTP 200 on hook receipt, not on deploy completion. `wait_for_staging_deploy_live.py` follows each hook's deploy to `live` (§4). |
| Staging-only AC deferred | Live deploy verification requires a configured Render environment with both `RENDER_STAGING_BACKEND_DEPLOY_HOOK` and `RENDER_STAGING_FRONTEND_DEPLOY_HOOK` set (§4; `RENDER_STAGING_DEPLOY_HOOK` until v9.13). Tracked in BLG-OPS-28, then BLG-OPS-189. |
| Render auto-deploy may conflict | If Render's own GitHub integration auto-deploy is also enabled, deploys may double-trigger. Disable Render's native auto-deploy if using this hook approach. |

---

## 7. Stale-Staging Detection (Post-Merge Redeploy Verification)

*Added by ST-17 (BLG-OPS-169, EPIC-04, v9.8).*

**Background:** Staging was found on 2026-09-24 still running pre-v9.6 code — a merged schema change (`alert_type` CHECK constraint gaining `reflection_reminder`) had not actually taken effect on staging, because this application applies schema changes via startup-run `ensure_*()` functions rather than a separate migration step, and nothing checked that staging had actually restarted with the new code. The only thing that surfaced it was a manual verification story.

**Decision (Infrastructure & Operations Owner, ESC-EXEC-20260929-01, 2026-09-29):** Extend the existing `staging-smoke-test.yml` scheduled workflow, rather than a new dedicated workflow or a cycle-close verification step. This workflow already runs every 6 hours against the same staging environment, so no new infrastructure is needed, and it keeps the build-minute footprint change to zero new jobs (§3 above).

**Mechanism:**
1. `backend/services/health_service.py`'s `get_deployed_commit_sha()` reads Render's `RENDER_GIT_COMMIT` environment variable (auto-set for every Render service, no `render.yaml` change needed), falling back to a local `git rev-parse HEAD` for non-Render environments. Exposed as `deployed_commit_sha` on `GET /health/detailed` (contract: `docs/specs/api_contracts/health_endpoints.md` v1.7).
2. `staging-smoke-test.yml` passes `EXPECTED_COMMIT_SHA: ${{ github.sha }}` (the tip of `main` this scheduled run checked out) to `scripts/staging_smoke_test.py`.
3. `staging_smoke_test.py`'s `check_deployed_commit()` compares the two. A mismatch fails the job (same Telegram-alert mechanism as any other smoke-test failure, §5) with a `STALE STAGING DEPLOY` message naming both SHAs.
4. **Comparison target (ST-18, BLG-OPS-171, v9.10):** the script first narrows `EXPECTED_COMMIT_SHA` to the latest commit at or before it that touches a `staging-deploy.yml` `on.push.paths` entry (`latest_deploy_commit()`; the workflow checks out with `fetch-depth: 0` for this). A commit outside those paths, such as a governance-only commit, never redeploys staging, so comparing against `main`'s tip reported a false `STALE STAGING DEPLOY` (run 37596800197, 2026-10-07). Staging running a descendant of the target (e.g. after a manual `staging-deploy.yml` dispatch) also counts as current (`git merge-base --is-ancestor`). If git cannot resolve either step, the check falls back to the strict tip comparison. Known limit: the ancestor check accepts any descendant of the target, so a staging deploy of an unmerged branch commit built on top of it also passes.

**Known limits (what can't be verified from the repo alone):**
- **Detection lag:** bounded by the scheduled workflow's 6-hour cadence, not immediate — a stale deploy can go undetected for up to ~6 hours after the merge that should have redeployed staging.
- **Schema-bearing changes are not distinguished from any other change.** The check has no way to inspect *which* merged commits changed a startup-applied schema function versus any other code — it flags *any* commit divergence between staging and `main` identically. This is the deliberate, conservative choice: treating every divergence as worth alerting on always covers the schema-bearing case too, at the cost of also alerting on non-schema staleness (which is itself still useful signal, just not the specific failure mode this story was filed for).
- **A `null`/missing `deployed_commit_sha`** (e.g. an older staging deploy from before this field existed) is reported as a `::warning::`, not a failure — the check cannot distinguish "genuinely stale" from "field not populated yet" without more information than it has.
- **Confirming the alert fires on a real stale-staging condition is a staging-only AC** — this cannot be reproduced in CI (there is no way to genuinely desynchronize a CI sandbox's "staging" from "main"). Tracked as `BLG-OPS-171`; see the ST-17 QA evidence log for this cycle for disposition.

---
