**Owner:** Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.8
**Last Updated:** 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — §4: expected Alpha Vantage row); prior — 2026-12-23 (ST-15, EPIC-02, v9.21, BLG-OPS-244 — §5: daily alert for a provider feature with failures and no success, and for a stale Alpha Vantage calendar); prior — 2026-12-22 (ST-20, EPIC-04, v9.20, BLG-OPS-226 — §4: Yahoo failures 286 and 317 a week traced to a session-token refusal since 2026-12-02, a 24-hour token back-off added, and the Yahoo failure baseline re-recorded 21 → 85; §5 names top features by failures for a failures advisory); prior history retained — see prior entries in version control
**Source:** ST-30 (`BLG-OPS-18`), EPIC-05, cycle `2026-10-16__release-v9.13`

# Data Pipeline Cost Baseline

## 1. Purpose

A combined weekly baseline for the market-data pipeline's three external sources (Alpaca, Yahoo Finance and the news API), so that a change in cost or usage can be noticed. It also defines the advisory threshold: more than 2× baseline.

The gate for this item, Alpaca call instrumentation (`BLG-OPS-17`), shipped in v9.3 and was verified at Release Planning on 2026-10-16.

## 2. What Each Source Costs

| Source | Service names in `api_call_log` | Plan | Price per call | Limit that matters |
|--------|-------------------------------|------|----------------|--------------------|
| Alpaca Market Data API (bars, prices) | `alpaca_data` | Free, IEX feed (`ALPACA_DATA_FEED` unset or `iex`; `sip` is paid) | $0 | 200 requests per minute (`alpaca_service.py`) |
| Alpaca News API (the "news API") | `alpaca_news` | Included with the free data plan | $0 | Same 200 per minute |
| Alpaca Paper Trading API | `alpaca_paper` | Free | $0 | — |
| Yahoo Finance (chart API and `yfinance`) | `yahoo` | No account, no key | $0 | Unpublished; throttles or blocks at high volume |

There is no newsapi.org account: news comes from Alpaca (`news_service.py`; `docs/operations/data_provider_risk_assessment.md` §1). Stooq and Twelve Data fetchers exist in the code but are not called.

**The combined weekly cost baseline is therefore $0.00.** Every source is free at current usage, so dollars cannot show a change. The baseline that can is **call volume**. Volume is what free tiers limit and what Yahoo blocks on, and it is what any future per-call price would multiply.

## 3. How Volume Is Measured

Since v9.13 every HTTP request to a market-data provider is written to `api_call_log` with its provider and the feature that triggered it (ST-31, DS-36, `backend/utils/api_attribution.py`). Each HTTP attempt is one row, so retries count, matching how providers count quota.

`GET /ops/api-call-attribution?window=weekly` returns the last 7 days' calls by provider (`by_service`) and by feature (`by_feature`), with the estimated cost from `UNIT_COST_USD`. This document's baseline is the `by_service` totals from that report.

Before v9.13 only Alpaca bar calls were counted (`service = 'alpaca'`, `GET /ops/alpaca-call-report`). Yahoo and news calls were not recorded anywhere, so no earlier volume baseline can be reconstructed.

## 4. Weekly Baseline

| Source | Calls per week | Failures per week | Cost per week |
|--------|---------------|-------------------|---------------|
| Alpaca data (`alpaca_data`) | 2,564 | 0 | $0.00 |
| Alpaca news (`alpaca_news`) | 1 | 0 | $0.00 |
| Alpaca paper (`alpaca_paper`) | 0 | 0 | $0.00 |
| Yahoo Finance (`yahoo`) | 3,690 | 85 | $0.00 |
| Alpha Vantage (`alpha_vantage`) | 7 | 3 | $0.00 |
| **Combined** | **6,262** | **88** | **$0.00** |

*Alpha Vantage row added 2026-12-23 (ST-12, BLG-OPS-238, v9.21): expected, not measured, at one calendar call a day with a few retries. Re-record it after the first full week with the key set.*

**Recorded:** 2026-11-24, from one production `GET /ops/api-call-attribution?window=weekly` report (the last 7 days, about 2026-11-17 to 2026-11-24, all after the ST-15 fix in PR #2259, merged 2026-11-13), supplied by the user (Infrastructure & Operations Owner) in session (ST-32, EPIC-06, v9.18, `DEL-20261124-01`). `total_calls` 6,254; `top_contributors`: `POST /screener/run` (3,089 calls: 2,535 Alpaca data, 554 Yahoo; 14 failures), `POST /signals/generate` (3,035 Yahoo; 0 failures), `GET /positions` (32 calls: 28 Yahoo, 4 Alpaca data; 7 failures). No call was made to `alpaca_news`, `alpaca_paper`, `alpaca_trading`, `twelve_data` or `stooq`. **Kept, not re-recorded:** `alpaca_news` stays at 1 call a week (2026-11-11 figure), because a 0 baseline would make §5 flag every news view; the Combined row is therefore 6,255, one more than the report's total. All other figures are this report's.

**Failures re-recorded (2026-12-22, ST-20, EPIC-04, v9.20, `BLG-OPS-226`).** The Yahoo and Combined failure figures were raised from 21 to 85 by Infrastructure & Operations Owner ruling (the user, in session, 2026-12-22): Yahoo has refused production's session-token requests since 2026-12-02, which is external and not fixable in the code, and the 24-hour token back-off added by ST-20 limits, but does not remove, the failures that follow. 85 is the back-off replayed over the production failures of the week to 2026-12-14 (the higher of the two weeks below; the week to 2026-12-21 replays to 57). It is a projection, not a measured week: the first scheduled `market-data-volume-check.yml` run after the back-off is deployed checks it (ST-20 AC 2, post-merge, tracked by `BLG-OPS-226`). The calls figures and the other rows are the 2026-11-24 figures below, unchanged. Re-record from a measured weekly report if Yahoo issues tokens to production again (failures then fall back towards the 2026-11-24 level of 21).

**Session-token refusal (ST-20, `BLG-OPS-226`, recorded 2026-12-22).** The weekly report for 2026-12-07 to 2026-12-14 showed 286 Yahoo failures and the one for 2026-12-14 to 2026-12-21 showed 317, against a baseline of 21. Production `api_call_log` reads through the read-only Supabase MCP, with each query shown to the user first (2026-12-22), give the failures by feature for each report's window (Yahoo failures; Alpaca had none):

| Feature | Week to 2026-12-14 12:33 UTC | Week to 2026-12-21 17:42 UTC |
|---|---|---|
| `GET /positions` | 137 | 153 |
| `GET /earnings/{ticker}` | 56 | 99 |
| `GET /reports/tax-year` | 48 | 13 |
| `GET /reports/monthly-pnl` | 26 | 6 |
| `POST /screener/run` | 10 | 10 |
| `GET /positions/{position_id}/gap-risk` | 9 | 18 |
| `GET /positions/{position_id}/compliance-recheck` | 0 | 9 |
| `GET /portfolio/pre-entry-validation` | 0 | 9 |
| **Total** | **286** | **317** |

- **One cause for every feature: Yahoo stopped issuing its session token to production.** Every failure in both weeks is a call that needs the token: `getcrumb` itself, then `quoteSummary` and `v7/finance/quote`. The last successful `getcrumb` on production was **2026-12-02 04:51 UTC**; the other 250 token requests from 2026-12-02 to 2026-12-22 09:30 UTC all failed, while `v8/finance/chart` price calls, which need no token, failed 0 times in 9,848 over the same days. The failures fall in a few minutes a day (2 to 10 failing minutes), one cluster per page load, not in bursts: a steady refusal, unlike the 2026-11-09 burst below.
- **Not a code change.** No commit reached `main` between 2026-11-29 and 2026-12-03, and `yfinance` (1.7.0), `requests` and `backend/utils/yahoo_info.py` were unchanged since 2026-11-20. The same yfinance 1.7.0 obtained a token and a full `Ticker.info` for WDC from the engine's sandbox on 2026-12-22. Staging, also on Render, was refused on most days in the same period, with occasional successes (2026-11-26, 11-28, 11-29, 12-01, 12-05, 12-06, 12-12, 12-19 and 12-20; read-only staging read approved by the user, 2026-12-22). Yahoo is therefore refusing Render's outbound addresses, every time for production and most of the time for staging: an external block (YFM-02 in `docs/operations/data_provider_risk_assessment.md`).
- **Why each feature rose.** Each feature that reads `Ticker.info` or `Ticker.calendar` (sector on `GET /positions` and the reports that list positions, earnings, gap risk, pre-entry validation, compliance recheck) failed on every page load. A failed lookup is never cached (`yahoo_info.py`, so that a throttled answer is not kept as "no data"), so each load re-sent about 7 failing calls: `getcrumb` 3 times, `quoteSummary` and `quote` twice each. The week-to-week mix follows which pages were opened (the reports in the first week, pre-entry and compliance checks in the second), not a change in the cause. `POST /screener/run`'s 10 a week are its own token requests (2 a night).
- **What the user sees.** Since 2026-12-02, production has shown "earnings unknown", no sector and no gap-risk earnings warning for every position whose answer was not already cached. Restoring that data needs a source that does not depend on Yahoo's token (`BLG-OPS-238`, P2).
- **Fix (ST-20): a 24-hour token back-off** (`backend/utils/yahoo_info.py`). Once token requests have failed on two lookups 60 seconds to 6 hours apart with no token issued in between, no `Ticker.info` or `Ticker.calendar` lookup is sent until 24 hours after the latest refusal; the lookup fails at once and the screens show "unknown", as they already did. Requiring two lookups means a single network blip, timeout or 5xx (one lookup's three token attempts) does not turn lookups off for a day, and the 6-hour limit keeps two unrelated blips hours apart from doing so. A token answer counts as issued only when its body is shaped like a token (not empty, at most 64 characters, no spaces and no `<`, which rejects an HTML page or "Too Many Requests"), so `api_call_log` records an HTTP 200 refusal as a failure. The refusals are kept in memory and, because the free instance restarts after sleeping, also read from `api_call_log` on a separate connection with 3 s connect, 5 s TCP and 2 s statement timeouts; the first read after a restart holds other lookups for up to 5 s. Cached answers are still served. Token requests that do not go through the back-off end it early when Yahoo issues a token again, and extend it while Yahoo still refuses: the weekday screener run's own token request (`screener_data_service`) and the direct `Ticker.info` calls of the watchlist and the ticker universe. If Yahoo lifts the block, lookups therefore resume after the next weekday screener run at the latest. Render's free instance sleeps when idle and restarts on the next request, which would empty an in-memory window, so the latest refusal and success are also read from `api_call_log` (every 5 minutes at most). Replayed over the two weeks' production failures, the back-off leaves 85 and 57 failures instead of 286 and 317: the refused page loads that confirm a refusal when no window is open, and the screener's own token requests. Lookups that call `yf.Ticker(...).info` directly (watchlist details, ticker universe) do not use the back-off; none of them failed in either week.
- **The weekly advisory now names features by failures.** The 2026-12-14 advisory named the source's top features by calls (`POST /signals/generate`, 3,035 calls, no failures), so the failing feature was not visible from it. For a failures advisory, `check_market_data_volume.py` now ranks features by their failure count (§5).

**Previous baseline (2026-11-11, ST-13, v9.16, `DEL-20261111-02`):** Alpaca data 2,616 calls / 0 failures, Alpaca news 1 / 0, Yahoo 4,488 / 665, combined 7,105 / 665. Of its 665 Yahoo failures, 652 came from four on-demand features: `GET /earnings/{ticker}` (373 of 427), `GET /positions` (201 of 331), `GET /positions/{position_id}/gap-risk` (57 of 64) and `GET /research/{ticker}` (21 of 24); their causes and fixes are below.

**Post-fix failures (ST-32, `BLG-OPS-217`, recorded 2026-11-24).** Yahoo failures fell from 665 to 21 a week (14.8% to 0.6% of Yahoo calls). By feature, 2026-11-11 week → 2026-11-24 week (Yahoo calls and failures; the report's per-feature failure count covers all providers, and Alpaca had none):

| Feature | Before: calls | Before: failures | After: calls | After: failures |
|---|---|---|---|---|
| `GET /earnings/{ticker}` | 427 | 373 | 0 | 0 |
| `GET /positions/{position_id}/gap-risk` | 64 | 57 | 0 | 0 |
| `GET /research/{ticker}` | 24 | 21 | 0 | 0 |
| `GET /positions` | 331 | 201 | 28 | 7 |

- **Earnings, gap risk, research: no Yahoo calls, so no failures.** These three now read the 12-hour `Ticker.info` cache that `GET /positions`' sector lookup fills on the same symbols (`backend/utils/yahoo_info.py`), so a Positions page load answers the gap-risk and earnings lookups that follow it. Research was not opened in the week. No failure rate can be measured on zero calls; none failed.
- **`GET /positions`: 7 of 28 Yahoo calls (25%), documented as expected.** A production `api_call_log` read of every Yahoo call from this feature in the week, supplied by the user in session (`DEL-20261124-01`), shows four Positions page loads (2026-11-18 16:40, 11-19 16:42, 11-20 16:18 and 11-24 08:41 UTC), each about six calls for the one open position (WDC): the FX chart, the cookie request, `getcrumb`, `quoteSummary`, `v7/finance/quote` and `fundamentals-timeseries`. Three loads succeeded in full. **All 7 failures are the 2026-11-19 16:42 load**, in one minute: Yahoo refused its session token (`getcrumb` 3 of 3 attempts failed), so the two calls that need it failed too (`quoteSummary` 2, `v7/finance/quote` 2), while the calls that do not (the FX `chart`, `fundamentals-timeseries`) succeeded. It is one token refusal on one quiet page load, not a page-load burst (6 calls) and not a broken symbol (the same WDC calls succeeded on the other three days). That is an external, transient Yahoo failure; the sector lookup's failed answer is not cached, so the next load fetched it again and succeeded. With so few calls a week, one refusal is a large percentage; the count is what to watch.
- **Nightly jobs:** `POST /screener/run` 14 failures in 554 Yahoo calls (2.5%; was 13 in 539); signal generation, stop update and alerts 0.

While the 2026-11-24 baseline stood, §5's failure rule fired above 42 Yahoo failures a week (2× 21); since the 2026-12-22 re-record above it fires above 170 (2× 85).

**Causes (ST-15, `BLG-OPS-217`, v9.17, recorded 2026-11-13).** From a production `api_call_log` read for the 7 days to 2026-11-13, supplied by the user (Infrastructure & Operations Owner) in session (`DEL-20261113-01`; queries Q1–Q3 in that record), with a read-only staging read and a sandbox probe of the live calls. In that week the four features had 488 failed Yahoo calls. Yahoo calls that need its session token ("crumb": `getcrumb`, then `quoteSummary` and `v7/finance/quote`) failed almost every time, while calls that do not need it (`v8/finance/chart`: 3 failures in 3,569; `fundamentals-timeseries`: 0 in 60) did not. The time breakdown shows why: **418 of the 488 failures (86%) came in one two-minute burst on 2026-11-09 15:37–15:38** (471 calls), when a page fired one earnings lookup per row at about four Yahoo calls each, and Yahoo stopped issuing the token. Quiet page loads succeeded apart from the cookie request below.

| Feature | Cause | Share in the burst or a burst-like cluster | Fix (v9.17, ST-15) |
|---|---|---|---|
| `GET /earnings/{ticker}` | Page-load burst: one lookup per row, each a `Ticker.info` fetch needing the token | 344 of 366 in the 2026-11-09 burst | `Ticker.info` cached 12 h per symbol and at most 4 Yahoo lookups at once (`backend/utils/yahoo_info.py`); funds skip the calendar lookup |
| `GET /positions/{position_id}/gap-risk` | Each position's gap-risk request runs an earnings lookup, so a Positions page load is itself a burst | 29 of 30 in three clusters (09:29, 11:32, 15:37) | Same cache and cap (shares `get_earnings()`) |
| `GET /positions` | The per-position sector/industry lookup (`Ticker.info`) failing during bursts; on quiet loads the only failure was the cookie request | 44 of 71 in the burst; the cookie request was 6 more | Same cache and cap; the cookie request is no longer counted as a failure |
| `GET /research/{ticker}` | Three `Ticker.info` fetches per symbol (sector, market cap, earnings), all in the burst | 21 of 21 | One shared, cached fetch per symbol |

Two further findings, also fixed in ST-15: yfinance's cookie request to `fc.yahoo.com` is answered 404 while setting the cookie, and was counted as a failure every time (it now counts as a success); and on staging, UK positions stored without `.L` were priced as US tickers (`chart/BARC` 31 of 31 failed; production UK rows carry `.L`). A separate defect found while checking what the user sees, also fixed: the earnings lookup returned the last report date rather than the next one. While earnings lookups failed, the earnings badge and the gap-risk warning showed nothing, the same as "no upcoming earnings"; that display gap (`BLG-FE-294`) is fixed in v9.18 ST-33, which shows a muted "unknown" for a failed lookup. The post-fix production weekly report (ST-15 AC 2) and the re-recorded §4 figures (AC 3) were recorded on 2026-11-24 by ST-32 (above).

**Measurement window:** the first full 7 days of production data after the deploy that ships DS-36. The volumes are filled in from `GET /ops/api-call-attribution?window=weekly` run on production at the end of that week, with the date and the report's `top_contributors` recorded here. That measurement is delegated to the Infrastructure & Operations Owner (needs production API access).

**Expected shape (estimate, not a baseline):** most calls come from the nightly screener run, which fetches each active ticker's bars once, from Alpaca for US and from Yahoo for UK, falling back to Yahoo for US. Next come the nightly stop update and position views (prices, ATR, FX and regime). News calls only happen when news is viewed.

## 5. Advisory Threshold

An advisory is raised when, for any source, the last 7 days exceed **2× the baseline**:

1. **Volume:** weekly calls to a source more than 2× its baseline calls per week, or combined weekly calls more than 2× the combined baseline.
2. **Cost:** combined weekly estimated cost more than 2× the baseline cost. While the baseline is $0.00, this means **any non-zero estimated cost**, which only happens if a unit cost in `UNIT_COST_USD` is set because a source has started charging.
3. **Failures:** the volume rule above, applied to failures. A sudden rise in failures usually means a provider is throttling or down, and the risk assessment's fail-open regime and frozen FX follow.

An advisory is a prompt to check the attribution report's `by_feature` breakdown for the feature that grew, not an automatic action.

**Automated check (ST-16, `BLG-OPS-195`, v9.17).** `.github/workflows/market-data-volume-check.yml` runs every Monday at 08:00 UTC. It runs `scripts/check_market_data_volume.py`, which calls `GET /ops/api-call-attribution?window=weekly` on production and compares the result with the §4 table. When any figure is more than 2× its baseline, it sends a Telegram message naming the source, the figure, the baseline and the source's top 3 features: by calls for a calls advisory, and by failures for a failures advisory (ST-20, `BLG-OPS-226`, v9.20). A feature's failure count in the report covers all providers. A failed report call, missing secrets or an unreadable §4 table fail the run and send a failure message, as `ai-daily-cost-check.yml` does; a failed call is never read as zero.

**Report call timing (ST-29, `BLG-OPS-223`, v9.19).** The report call hit the script's 60 s read timeout on the 2026-11-16 and 2026-11-23 runs, and the 2026-11-30 and 2026-12-07 runs passed in about 59 s and 49 s. The script now wakes the API with `GET /health` first (up to 3 attempts of 60 s, retried on a timeout, a connection error, or a 502, 503 or 504 from Render's proxy while the instance starts), then calls the report with a 120 s timeout. It prints the duration of each warm-up attempt and of the report call, so each run's log shows how long the instance took to wake and how long the report took. The job's timeout is 10 minutes.

- **The §4 table is the only copy of the baseline.** The script reads it at run time, so re-recording §4 changes the check. Keep its layout: one row per source with the service name in backticks, and a **Combined** row. The script fails loudly if it cannot read them.
- **Exactly 2× is not an advisory**; the rule is "more than".
- **A zero baseline exceeds on any non-zero figure.** This applies to the $0.00 cost baseline (rule 2), to a source whose §4 calls or failures are 0 (for example one Alpaca data failure), and to a source not in §4 at all (`alpaca_trading`, `twelve_data`, `stooq`). Those are sources this baseline expects to be idle, so any use is worth a look.
- Per-source failures are compared per source; the combined row compares the sum across sources.

**Daily zero-success check (ST-15, `BLG-OPS-244`, v9.21).** The weekly thresholds cannot see a feature that fails every call at low volume, as Yahoo's lookups did from 2026-12-03. `.github/workflows/provider-outage-check.yml` runs at 00:05 UTC, Tuesday to Saturday, and checks the weekday that just ended. It sends a Telegram message for each provider feature with failures on at least two endpoints and no success that day. Alpaca news and Alpha Vantage have one endpoint each, so two failures are enough for them. It also sends one when Yahoo has refused the session token to page loads and has issued none since, for up to 7 days after the last refusal, because the 24-hour back-off (§4) stops the lookups that would otherwise fail. It also sends one when the Alpha Vantage calendar was asked for that day but none was stored in the 36 hours before, because a refused key is answered with HTTP 200 and logged as a success. Yahoo prices, lookups that need the token, and requests that do not are judged separately. Closing a position with no Alpaca paper copy answers 404, which counts as a normal answer. `scripts/check_provider_zero_success.py` holds the rule.

The threshold is reviewed when a baseline is first recorded, and whenever the active ticker universe grows by more than 25% (screener volume scales with it).

## 6. Sign-Off

- [x] Combined cost baseline across Alpaca, Yahoo Finance and the news API: $0.00 per week, with the basis for each source (§2)
- [x] Weekly call-volume baseline per source: recorded 2026-11-11 from one production weekly report (§4; ST-13, v9.16); re-recorded 2026-11-24 from the post-fix weekly report (§4; ST-32, v9.18); failures re-recorded 2026-12-22 (21 → 85) for the Yahoo session-token refusal (§4; ST-20, v9.20)
- [x] Advisory threshold defined: more than 2× baseline volume, cost or failures (§5)
- [x] Gate (`BLG-OPS-17`) verified at Release Planning 2026-10-16
- Prepared by: Sprint Execution Engine (ST-30)
- Date: 2026-10-27
