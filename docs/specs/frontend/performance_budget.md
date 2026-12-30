---
**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Frontend Specification (Class 2)
**Status:** Active
**Version:** 2.4
**Last Updated:** 2026-12-30 (ST-96, EPIC-07, v9.22, BLG-QA-274 — §5 names the commit behind each Performance row and whether it includes Strategy Benchmark); prior — 2026-12-29 (ST-60, EPIC-04, v9.22, BLG-OPS-249 — §4.1 skip rule for PRs that cannot change the app); prior — 2026-12-14 (EPIC-02 PR review, v9.19 — §3.3 note: the total before splitting corrected to 558.5 KB, matching §5.3); prior history retained — see prior entries in version control
**Story:** ST-06 (BLG-QA-271, v9.18 EPIC-01); originally ST-15 (BLG-FE-09, v2.6 EPIC-04)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
---

# Frontend Performance Budget

---

## 1. Purpose

This document defines the frontend's performance targets, how they are measured, and the measured baseline. It gives the Director of Quality a concrete reference when evaluating frontend PRs, and it is the before-picture for Phase 4 stage 4's speed work (`BLG-FE-315`, `BLG-FE-316`, `BLG-FE-317`, v9.19).

Since v2.0 (ST-06, v9.18) the targets are Google's Core Web Vitals, measured in CI on every PR that can change the app (§4.1), on a mobile and a desktop profile, and reported in the field by the app itself.

---

## 2. Relationship to API Latency Baseline (BLG-OPS-05)

The frontend performance budget must account for the known backend latency floor established in `docs/ops/api_performance_baseline.md` (v1.1, BLG-OPS-05). Key observed figures from the staging baseline:

| Endpoint category | Observed p95 (staging) |
|-------------------|------------------------|
| Fast (GET /, unauthenticated) | ~450ms |
| Standard data endpoints (trades, signals, settings) | 1,300–2,800ms |
| Heavy endpoints (portfolio, positions) | 4,600–6,200ms |

**Implication for frontend budgets:** the lab measurements in §4.2 answer the API instantly from a mock, so they measure the frontend's own cost (download, parse, render). Real users add the API latency floor above on data-dependent content. Field values (§4.3) include it.

---

## 3. Performance Targets

### 3.1 Core Web Vitals (v2.0)

Targets are the Core Web Vitals "good" thresholds. They are judged on the CI lab values (§4.1) on both profiles in §3.2. Field values (§4.3) are for inspecting one session in the browser; nothing collects them, so no field percentile is claimed.

| Metric | Target | Lab measurement (CI) | Field measurement |
|--------|--------|----------------------|-------------------|
| LCP (largest contentful paint) | ≤ 2,500 ms | Lighthouse LCP | `web-vitals` `onLCP` |
| INP (interaction to next paint) | ≤ 200 ms | Not measurable without interactions; **Total Blocking Time** is the lab proxy, against Lighthouse's own "good" TBT: ≤ 200 ms mobile, ≤ 150 ms desktop | `web-vitals` `onINP` |
| CLS (cumulative layout shift) | ≤ 0.1 | Lighthouse CLS | `web-vitals` `onCLS` |

FCP and Speed Index are reported for context, with no target. **TTI is dropped:** Lighthouse no longer reports it (v1.0's TTI ≤ 3,000 ms target is withdrawn).

### 3.2 Profiles

| Profile | Lighthouse setting | Represents |
|---------|-------------------|------------|
| Mobile | Lighthouse default: Moto G Power emulation, simulated slow 4G, 4× CPU slowdown | A phone on a typical connection |
| Desktop | `desktop-config.js`: 1350×940, simulated fast connection, no CPU slowdown | The primary trading-desk use |

v1.0 targeted an unthrottled desktop only; the mobile profile is new in v2.0.

### 3.3 JavaScript Bundle Size

Measured from `build/static/js/*.js`, gzip level 9, 1 KB = 1,024 bytes.

| Measure | Maximum size (gzipped) |
|---------|----------------------|
| Main bundle (`main.*.js`) | ≤ 200 KB |
| JS one route loads: the main bundle plus every chunk of that route's `page-<Key>` chunk group (a first visit, cold cache) | ≤ 450 KB |
| Per app chunk (any non-main chunk with code from `src/`, and every `page-<Key>` chunk) | ≤ 80 KB |
| Per vendor chunk (only `node_modules` code) | exempt, reported |
| Total JS (all files) | no limit, reported |

**v2.2 (Head of Engineering ruling, 2026-12-11; ST-13, BLG-FE-315).** With pages split into chunks (`navigation.md` §Route Loading), the sum of all files is no longer what a user downloads: each route loads the main bundle and its own chunks, and shared code is repeated in more than one chunk, so the total rises with splitting (558.5 → 652.3 KB, §5.3) while every route falls. The total limit (≤ 500 KB, v1.0) is replaced by a per-route limit of 450 KB, set above the heaviest route measured (Performance, 404.7 KB) so it catches growth without failing today's build. Library-only chunks are exempt because their size is set by the library, not by this code: the largest, the charting library chunk shared by Performance, Risk and Settings, is 107.6 KB. The total is still reported, for the regression note below.

### 3.4 Route Transitions### 3.4 Route Transitions (Client-Side Navigation)

Unchanged from v1.0: route transition to a visible skeleton ≤ 200 ms; with data, API latency floor + ≤ 200 ms frontend overhead. Not measured automatically.

### 3.5 Enforcement

**Report only.** CI reports every value on every PR that can change the app (§4.1) and marks those over target, but does not fail the PR on a budget miss. Since ST-13 (v9.19) the bundle measures are all within §3.3; several §5.1 lab values were over target before it. Once the remaining Phase 4 stage 4 stories land, the Director of Quality may turn on enforcement (`check_bundle_size.py --enforce`, and a Lighthouse threshold) in a later story.

**Regression note (from v1.0):** a PR that increases total gzipped JS by more than **10 KB** relative to `main` explains the increase in its PR description. The workflow does not run on `main`, so compare its bundle table with the run of the most recently merged PR that was measured.

---

## 4. Measurement Methodology

### 4.1 CI: Lighthouse and bundle size on every PR that can change the app

Workflow: `.github/workflows/lighthouse-ci.yml` (job "Lighthouse (mobile + desktop) and bundle size"), on pull requests to `main`, and on pushes to `exec/**` branches that touch `package*.json`, `src/**`, `public/**`, `scripts/perf/**` or the workflow. A push and its PR share one concurrency group, so a change runs once.

**When a pull request skips it (since v9.22):** only when every changed file is under `docs/`, `claude/`, `backend/` or `.claude/`, or is `CLAUDE.md` or `.claude_current_state.json`. The build reads nothing in those paths and the measurement uses a mock API. Any other file runs it, and so does a file list that cannot be read in full. A renamed file counts under its old and new path. The workflow always starts and its first job decides, so no build input has to be listed; a skip states its reason in the run's summary. The list is `NOT_APP_PREFIXES` and `NOT_APP_FILES` in `scripts/ci_code_changes.py`. `tests/` is not on it, because the mock API loads `tests/e2e/fixtures`. This replaces the v9.18 rule of measuring every pull request. **Agreed by the Director of Quality, 2026-12-29** (the owner, after an agent-mediated review).

1. Builds the app with `REACT_APP_API_URL=http://localhost:4173/api` and fake auth, with webpack stats (`npm run build -- --stats` writes `build-perf/bundle-stats.json`).
2. `scripts/perf/check_bundle_size.py --stats build-perf/bundle-stats.json` reports §3.3: each file, and each route's JS (main plus its `page-<Key>` chunk group). It exits with an error if the stats file is missing, has no module list, or names no `page-*` group.
3. `scripts/perf/mock_api_server.js` serves the build (text assets gzip, as GitHub Pages does) and a populated mock API on one origin (the app's Content-Security-Policy allows `connect-src 'self'` and `https:` only, so a mock on another port would be blocked).
4. `scripts/perf/run_lighthouse.mjs` (Lighthouse 13.6.0, installed with `npm ci` from `scripts/perf/lighthouse/`) runs Dashboard (`/#/DashboardHome`), Positions (`/#/Positions`), Trade Plan (`/#/TradePlan`) and Performance (`/#/Performance`) on both profiles, 3 runs each, and reports the median of each metric.
5. Both tables go to the job summary of the run; the raw Lighthouse JSON is the `lighthouse-results-<run id>` artifact (7 days).

### 4.2 Locally

```bash
BUILD_PATH=build-perf CI=false PUBLIC_URL=/ REACT_APP_API_URL=http://localhost:4173/api \
  REACT_APP_DEV_FAKE_AUTH=true DISABLE_ESLINT_PLUGIN=true GENERATE_SOURCEMAP=false npm run build -- --stats
python3 scripts/perf/check_bundle_size.py build-perf --stats build-perf/bundle-stats.json
node scripts/perf/mock_api_server.js --port 4173 --static build-perf &
# copy scripts/perf/lighthouse/package*.json and scripts/perf/run_lighthouse.mjs to a temp dir, run `npm ci` there, then:
node run_lighthouse.mjs --base http://localhost:4173 --runs 3
```

Local numbers vary with the machine; compare like with like, and use the CI run for the record.

### 4.3 Field reporting (`web-vitals`)

`src/lib/reportWebVitals.js` (called from `src/index.js`) uses `web-vitals` 6.2.3 to record LCP, INP, CLS, FCP and TTFB. Every change to each value is reported (`reportAllChanges`), and the latest value with its rating is kept on `window.__WEB_VITALS__`; in development each is also logged to the console (`[web-vitals] LCP 1235 ms (good)`). Nothing is sent over the network: there is no analytics endpoint, so these are per-session values for inspection, not a field dataset.

### 4.4 When to Measure

- Every PR that can change the app (automatic, §4.1).
- Record a new baseline (§5) after any change meant to move these numbers, and at least once per release that changes the frontend substantially.

---

## 5. Baseline

**Baseline 2026-11-19 (re-recorded, v2.1)** — measured by `lighthouse-ci.yml` run [44560607996](https://github.com/sachiv1984/swing-trading-model/actions/runs/44560607996) (`pull_request`, PR #2307) on commit `31008092`, GitHub `ubuntu-latest` runner, Lighthouse 13.6.0 (pinned tree, `scripts/perf/lighthouse/`), median of 3 runs, mocked API, **static assets served gzip** as GitHub Pages serves them (the main bundle transfers 563 KB, not its 2.0 MB raw size). Measured **before** ST-08 (EPIC-02, v9.18) merged: the Performance page does **not** yet include the Strategy Benchmark section (BLG-QA-274). Performance was measured again after ST-08 merged: see the table below and §5.3.

**What each Performance measurement includes (v2.4, BLG-QA-274).** ST-08 (v9.18, `874ffedf`) moved Strategy Benchmark into the Performance page, where it loads its own data. Compare a Performance figure only with one that has the same content.

| Performance row | Commit measured | Run | Strategy Benchmark section |
|-----------------|-----------------|-----|----------------------------|
| §5.1 baseline (v9.18) | `31008092` | 44560607996 | Not included (before ST-08) |
| §5.3 "before" | `f9f4a4e4` | 48801632918 | Included |
| §5.3 "after", the current reference | `d6d2db42` | 48817531964 | Included |

From the first row to the second, mobile LCP went from 5,026 to 5,053 ms and TBT from 778 to 751 ms. The second commit also carries all other v9.18 work and part of v9.19, so the change is not ST-08's alone.

*Superseded:* the first recording (run 44513135043 on `9847fb03`, v2.0) served the bundle uncompressed, which added about 7 s of simulated mobile download (mobile LCP 12.8 s Dashboard, 11.9 s Performance). Found in the PR #2307 review; do not compare against those figures.

### 5.1 Lab values

| Page | Profile | Score | FCP ms | LCP ms | CLS | TBT ms | Speed Index ms |
|------|---------|-------|--------|--------|-----|--------|----------------|
| Dashboard | Mobile | 74 | 901 | **4,926** ⚠ | 0.060 | **324** ⚠ | 901 |
| Positions | Mobile | 96 | 901 | 901 | 0.000 | **216** ⚠ | 2,272 |
| Trade Plan | Mobile | 96 | 901 | 901 | 0.000 | **225** ⚠ | 2,145 |
| Performance (`31008092`, without Strategy Benchmark) | Mobile | 52 | 3,918 | **5,026** ⚠ | 0.088 | **778** ⚠ | 3,918 |
| Dashboard | Desktop | 98 | 240 | 1,026 | 0.049 | 5 | 295 |
| Positions | Desktop | 100 | 241 | 241 | 0.000 | 2 | 301 |
| Trade Plan | Desktop | 100 | 241 | 241 | 0.000 | 1 | 578 |
| Performance (`31008092`, without Strategy Benchmark) | Desktop | 93 | 765 | 765 | **0.145** ⚠ | 70 | 765 |

⚠ = over the §3.1 target. On mobile, Dashboard and Performance miss LCP by about 2×, and every page's TBT is over the 200 ms INP proxy (Positions and Trade Plan only just); on desktop only Performance's CLS misses.

### 5.2 Bundle

| File | Raw KB | Gzip KB | Budget KB |
|------|--------|---------|-----------|
| `main.0ac9a53f.js` (single bundle, no code splitting) | 2,029.5 | **548.3** ⚠ | 200 (main) |
| **Total JS** | | **548.3** ⚠ | 500 |

Both the main-bundle and the total budget are exceeded; there are no split chunks. This is the starting point for `BLG-FE-315`/`316`/`317`.

### 5.3 Bundle after route splitting (v2.2, ST-13)

Measured locally on the ST-13 change (EPIC-02, v9.19) with `react-scripts build --stats` and `check_bundle_size.py --stats` (2026-12-11). Before it, `main` at `a914b70c` was still one bundle of **558.5 KB** gzip (the §5.2 figure plus later features).

| Measure | Before | After | Budget |
|---------|--------|-------|--------|
| Main bundle | 558.5 | **197.2** | ≤ 200 |
| Largest app chunk (`page-Performance`) | — | 46.7 | ≤ 80 |
| Largest vendor chunk (charting library) | — | 107.6 | exempt |
| Total JS (all files) | 558.5 | 652.3 | no limit |

JS one route loads (main plus its chunks, cold cache), KB gzip, all within 450: Performance 404.7 · Risk Dashboard 345.6 · Settings 342.1 · Positions 261.6 · Trade History 254.7 · Trade Entry 243.4 · Signals 236.6 · Trade Plan 235.3 · Dashboard 235.0 · Notification History 226.9 · Research 219.3 · Journal 215.9 · System Status 215.6 · Trade Plans 213.3 · Watchlist 210.4 · Screener 208.4 · Notifications 205.2 · Notification Preferences 204.8 · Replay 204.0 · Ticker Universe 202.3 · Weekly Digest 201.5 · Help 200.6.

The main bundle has 2.8 KB of headroom: code added to the shell (Layout, the sidebar, shared UI used by the Layout) goes there. CI measured the same build at main 196.6 KB and Performance 404.4 KB (run 48817531964).

**Lab values, before → after ST-13.** `lighthouse-ci.yml` run [48801632918](https://github.com/sachiv1984/swing-trading-model/actions/runs/48801632918) (EPIC-01 head `f9f4a4e4`, one bundle) → run [48817531964](https://github.com/sachiv1984/swing-trading-model/actions/runs/48817531964) (`d6d2db42`), same runner type and method as §5, median of 3:

| Page | Profile | Score | LCP ms | CLS | TBT ms |
|------|---------|-------|--------|-----|--------|
| Dashboard | Mobile | 41 → 68 | 4,953 → 3,720 | 0.491 → 0.318 | 877 → 267 |
| Positions | Mobile | 95 → 96 | 901 → 902 | 0.000 → 0.000 | 239 → 231 |
| Trade Plan | Mobile | 96 → 96 | 901 → 905 | 0.000 → 0.000 | 223 → 222 |
| Performance (`f9f4a4e4` → `d6d2db42`, both with Strategy Benchmark) | Mobile | 52 → 59 | 5,053 → 5,398 | 0.088 → 0.000 | 751 → 943 |
| Dashboard | Desktop | 96 → 94 | 241 → 241 | 0.127 → 0.156 | 10 → 0 |
| Positions | Desktop | 100 → 100 | 241 → 242 | 0.000 → 0.000 | 3 → 2 |
| Trade Plan | Desktop | 100 → 100 | 241 → 244 | 0.000 → 0.001 | 3 → 0 |
| Performance (`f9f4a4e4` → `d6d2db42`, both with Strategy Benchmark) | Desktop | 93 → 91 | 769 → 1,106 | 0.145 → 0.146 | 76 → 109 |

The Dashboard gains most on mobile (TBT 877 → 267 ms, LCP 4.95 → 3.72 s). Its CLS was already over target before ST-13 (0.491 mobile): both runs attribute the shift to the briefing panel (`dashboard-briefing-panel`) appearing after the Today list, not to route loading (`BLG-FE-355`). Performance on mobile is slightly slower (LCP +345 ms, TBT +192 ms): it loads the most chunks (11) and the most JS (404 KB), so it gains least from the split. These values replace §5.1 as the current reference; §5.1 stays as the v9.18 record.

---

## 6. Scope Limitations

- These targets apply to the React frontend served from `src/`.
- No backend or API performance targets are defined here — those are in `docs/ops/api_performance_baseline.md`.
- Lab runs use a mock API with a fixed, small data set; pages with much more data (a long trade history) can be slower in real use.
- The bundle check sees JavaScript only, not CSS, images or fonts.

---

## 7. Change Log

| Version | Date | Change |
|---------|------|--------|
| 2.4 | 2026-12-30 | ST-96 (BLG-QA-274, v9.22 EPIC-07). §5: each Performance row names the commit measured and whether the Strategy Benchmark section was in the page, checked with `git merge-base --is-ancestor` against ST-08's commit. The re-measurement after ST-08 already existed (§5.3). No target or measured value changed. |
| 2.3 | 2026-12-29 | ST-60 (BLG-OPS-249, v9.22 EPIC-04). §4.1: a PR that changes only listed paths skips the measurement (Director of Quality agreement 2026-12-29); §1, §3.5, §4.4 worded to match. §3.5: the regression comparison named a `main` run that does not exist; it now names the last measured merged PR. Artifact kept 7 days, not 14 (ST-57). |
| 2.2.1 | 2026-12-14 | EPIC-02 PR review (v9.19): the §3.3 v2.2 note said the total rose "548 → 652 KB"; 548.3 is the older §5.2 figure. Corrected to 558.5 → 652.3 KB, as §5.3 measures. No budget change. |
| 2.2 | 2026-12-11 | ST-13 (BLG-FE-315, v9.19 EPIC-02). §3.3: total JS limit (≤ 500 KB) replaced by "JS one route loads" ≤ 450 KB; vendor (library-only) chunks exempt and reported; the total reported with no limit; main ≤ 200 KB and app chunks ≤ 80 KB kept. Approved by the Head of Engineering, 2026-12-11. §4.1/§4.2 build with `--stats`. New §5.3: main 558.5 → 197.2 KB after pages became chunks, per-route figures, and the CI Lighthouse values before and after (runs 48801632918 → 48817531964). §3.5 updated (bundle within budget). |
| 2.1 | 2026-11-19 | ST-06 follow-up (PR #2307 agent-mediated DoQ review, finding 1): the mock server now serves static assets gzip, as GitHub Pages does, and Lighthouse installs from a pinned lockfile. §5 re-recorded from run 44560607996 on `31008092`; the v2.0 figures (uncompressed bundle, mobile LCP ~12 s) are superseded. |
| 2.0 | 2026-11-19 | ST-06 (BLG-QA-271, v9.18 EPIC-01). Targets become Core Web Vitals (LCP ≤ 2.5 s, INP ≤ 200 ms with TBT ≤ 200/150 ms mobile/desktop as the lab proxy, CLS ≤ 0.1) on a mobile and a desktop profile; TTI and the FCP target dropped. New CI workflow `lighthouse-ci.yml` runs Lighthouse (4 pages × 2 profiles) and the bundle-size check on every PR (unfiltered) and reports the values (report only, §3.5). `web-vitals` field reporting added. Dated baseline in §5 from the first CI run, measured before ST-08 (BLG-QA-274). |
| 1.0 | 2026-04-11 | Initial version — ST-15 (BLG-FE-09, v2.6 EPIC-04). Page load targets (FCP ≤ 1,500ms, LCP ≤ 2,500ms, TTI ≤ 3,000ms), bundle size targets (main ≤ 200KB gzip, total ≤ 500KB gzip), route transition overhead ≤ 200ms. Aligned to BLG-OPS-05 API latency baseline (staging p95 1,300–6,200ms floor documented). |
