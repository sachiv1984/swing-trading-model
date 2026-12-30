**Owner:** FinOps & Resource Architect; Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.3
**Last Updated:** 2026-12-30 (ST-76, EPIC-05, v9.22, BLG-OPS-229 — signal generation is its own area; §6 says how to compare November); prior — 2026-12-29 (ST-71, EPIC-07, v9.21, BLG-SPEC-211 — §2: retired endpoint listed as historical rows only); prior — 2026-12-14 (ST-31, BLG-OPS-201, EPIC-04, v9.19 — November 2026 figures recorded (§6); production is on Render's free plan, so the dyno charge is $0 (§3, §4); §5 command uses the backend virtualenv); prior history retained — see prior entries in version control
**Cycle:** 2026-10-29__release-v9.14 (ST-39)

---

# Cost by Feature Area

## 1. Purpose

No view partitioned the system's cost by feature area (BLG-OPS-85). This report does, monthly, for four areas: **AI endpoints**, the **screener**, **signal generation** and **core CRUD**. It reads the per-call data `claude_audit_log` (BLG-OPS-74, v6.8) and `api_call_log` (BLG-OPS-19, v9.13) now provide, and states how the shared Render dyno's cost is allocated.

**Gate (verified at Release Planning, `run_manifest.md`, 2026-10-29):** `BLG-OPS-74` shipped in v6.8.

## 2. Feature Areas

`api_call_log.feature` holds the `<METHOD> <route template>` of the request that made each market-data call. `scripts/cost_by_feature_area.py` maps it to an area:

| Area | Routes | Notes |
|------|--------|-------|
| AI endpoints | `/ai/*`; `POST /trade-plans/generate-plan`; `/reports/monthly-pnl/narrative`; `POST /trades/{trade_id}/debrief` | Every `claude_audit_log` row is in this area, including older rows from `generate-thesis`, retired in v9.14. Market-data calls these routes make (e.g. the daily briefing's prices) count here too. |
| Screener | `/screener/*`; `/ticker-universe/*` | Mostly the weeknight `POST /screener/run` batch. |
| Signal generation | `POST /signals/generate` | The nightly signal batch. Its own area since 2026-12-30 (decision below). |
| Core CRUD | Every other route | Positions, portfolio, reading signals, trade plans, reports, settings, market, research, ops. |
| Unattributed | `feature = 'unattributed'` | Calls made outside a request (start-up, threads that did not copy the request context). Shown separately rather than guessed. |

**Decision (2026-12-30, FinOps & Resource Architect and Product Owner, the user, in session; ST-76, BLG-OPS-229):** signal generation is its own area. In core CRUD it hid what the rest of core uses: it made 12,140 of core's 13,712 market-data calls in November 2026.

## 3. Cost Sources

| Cost | Source | How it is split |
|------|--------|-----------------|
| Claude API | `claude_audit_log.cost_usd`, one row per call | Directly: all AI endpoints |
| Market-data providers | `api_call_log` rows × `UNIT_COST_USD` (`backend/utils/api_attribution.py`), one row per HTTP attempt | Directly, by the route's area. Every unit cost is $0 today (`data_pipeline_cost_baseline.md` §2), so this column shows volume until a provider charges. |
| Render production dyno | The month's invoice (Render reports no per-route usage). Production runs on Render's free plan (confirmed by the user, 2026-12-14), so the charge is $0 | Allocated (§4); $0 while on the free plan |
| Supabase, GitHub Actions | — | Not allocated: Supabase is on the Free plan and Actions minutes are not billed for this public repository. Add a row if either starts charging. |

## 4. How the Shared Render Dyno Cost Is Allocated

The dyno is a fixed monthly charge: one instance serves every feature, and using a feature less does not lower the bill. Production is on Render's free plan today, so there is no charge to split and every area's dyno share is $0.00; the rule below applies from the first month the plan is paid. Allocating it is for visibility, to show which area the fixed spend mainly serves, not a marginal cost.

**Rule:** each area's share of the month's dyno charge equals its share of **work units**, where one work unit is one Claude call (`claude_audit_log` row) or one market-data call (`api_call_log` row).

**Why this proxy:** the dyno's work is mostly waiting on and processing outbound calls. Screener runs are bar fetches per ticker; AI requests wait on Claude; research views fan out to providers. Request counts and server time per route are not recorded anywhere, so these two per-call tables are the only per-feature measure of dyno work.

**What it misses:** routes that only read the database (most core CRUD reads) make no outbound call and get no share, so core CRUD is under-allocated. A Claude call and a market-data call weigh the same, though a Claude call holds the request open longer (`claude_audit_log.latency_ms` is reported alongside so the difference can be seen). If per-route request timing is ever recorded (BLG-OPS-209 adds it for the screener), switch the key to server time.

## 5. Producing the Monthly Table

Run against production (read-only; a single `SET TRANSACTION READ ONLY` session), with the dyno charge from that month's Render invoice (BLG-OPS-207):

```bash
DATABASE_URL=<production URL> backend/.venv/bin/python3 scripts/cost_by_feature_area.py --month 2026-11 --render-monthly-usd <invoice amount>
```

Use the backend virtualenv (CLAUDE.md §9): the script imports `backend/utils/api_attribution.py`, whose dependencies (pandas among them) the system `python3` does not have. Pass `--render-monthly-usd 0` while production is on the free plan.

Without a production `DATABASE_URL`, the same figures can be produced through a read-only Supabase connection (the Supabase MCP server in read-only mode): run the script's `CLAUDE_SQL` and `MARKET_SQL` queries with the month's UTC bounds and the `PROVIDER_SERVICES` list written in, then pass the rows to the script's `partition()` and `render_markdown()`. November 2026 was produced this way.

Paste the printed table into §6 under its month, with the date it was read. Months are UTC calendar months, and only complete months are recorded. `tests/test_cost_by_feature_area.py` covers the area mapping, the month bounds and the allocation.

## 6. Monthly Figures

**Comparing months:** the November 2026 table was made before signal generation had its own area, so its core CRUD row includes it. Split the new way, November's work units are signal generation 12,140 (46.6%) and core CRUD 1,572 (6.0%); the other rows do not change. Failed calls were not recorded separately for signal generation.

### 2026-11

Data read 2026-12-14 (production, read-only Supabase connection, §5). Render dyno charge allocated: $0.00 (free plan).

| Feature area | Claude calls | Claude cost | Market-data calls (failed) | Market-data cost | Work-unit share | Render dyno share | Total |
|--------------|-------------:|------------:|---------------------------:|-----------------:|----------------:|------------------:|------:|
| AI endpoints | 12 | $0.0133 | 0 (0) | $0.0000 | 0.0% | $0.00 | $0.01 |
| Screener | 0 | $0.0000 | 12328 (58) | $0.0000 | 47.3% | $0.00 | $0.00 |
| Core CRUD | 0 | $0.0000 | 13712 (800) | $0.0000 | 52.6% | $0.00 | $0.00 |
| Unattributed (outside a request) | 0 | $0.0000 | 0 (0) | $0.0000 | 0.0% | $0.00 | $0.00 |
| **Total** | 12 | $0.0133 | 26040 (858) | $0.0000 | 100% | $0.00 | $0.01 |

What the month shows:

- **The whole month cost $0.01.** Every provider's unit cost is $0, Render and Supabase are on free plans, and the only billed spend was 12 Claude calls (10 trade debriefs, 2 trade plans). The AI share rounds to 0.0% of work units (12 of 26,052).
- **Core CRUD's volume is mostly signal generation.** `POST /signals/generate` made 12,140 of core's 13,712 market-data calls. It sat in core under the mapping of the time, but it is the same nightly batch pattern as the screener; with it counted as screener work, the screener would carry about 94% of work units.
- **Failures cluster on three Yahoo-backed routes:** `GET /earnings/{ticker}` (393 of 448 failed), `GET /positions` (301 of 468) and `GET /positions/{position_id}/gap-risk` (68 of 76). Together they make 762 of November's 858 failures, so they are the first place to look for the weekly Yahoo exceedance in BLG-OPS-226.
- **Nothing was unattributed:** every market-data call ran inside a request.

## 7. Sign-Off

- [x] Report partitions cost by feature area (AI endpoints, screener, signal generation, core CRUD) from `claude_audit_log` and the API-call attribution data (§2, §3, §5)
- [x] Shared Render dyno allocation stated (§4)
- [x] Populated for at least one complete month of production data: November 2026, read 2026-12-14 (§6; ST-31, BLG-OPS-201)
- Prepared by: Sprint Execution Engine (ST-39; §6 populated ST-31)
- Date: 2026-10-30; populated 2026-12-14
