**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-10 (Cybersecurity & Trust Lead sign-off recorded); prior — 2026-12-10 (triage record created)
**Source:** GitHub issue #2315 (`dependency-vuln-rescan.yml`, 2026-12-02 scheduled run) — `[GOVERNANCE]` hotfix, out-of-cycle (`2026-11-18__release-v9.18` Sprint_Complete, post-ship closure complete)

# Monthly Rescan npm audit Findings — Triage (December 2026)

## 1. Purpose

The 2026-12-02 scheduled re-scan (`shared_standards.md` §20, Tier 3) filed issue #2315: 5 packages with advisory IDs absent from `docs/security/dependency_vuln_baseline.json`. pip-audit reported 0 findings. A fresh `npm audit` at triage time (2026-12-10) reported the same 5 packages, plus five further advisories disclosed since the scheduled run (two on `cross-spawn`, three on `websocket-driver`). This record dispositions all of them, following the method of `npm_audit_rescan_triage_2026-11-02.md`.

## 2. Method

For each package: (a) direct `package.json` dependency or transitive; (b) shipped in the production bundle or build/dev-toolchain only; (c) non-breaking fix available. Verification re-ran `scripts/check_dependency_vuln_rescan.py` (the workflow's own analysis script) against a real `pip-audit` (the workflow's flags) and a post-fix `npm audit --json`.

## 3. Findings and Disposition

### 3.1 Fixed (5 packages)

| Package | Severity | Version change | Advisories | Pulled in by | Ships to browser? |
|---------|----------|----------------|------------|--------------|-------------------|
| `react-router` / `react-router-dom` | high | 7.18.4 → 7.18.7 | `GHSA-2rq8-3rm6-2w8f`, `GHSA-qhgm-jj2j-75wj` | Direct dependency (`react-router-dom`) | **Yes** |
| `cross-spawn` | critical | 7.0.6 → 7.1.2 | `GHSA-ghv9-86vm-4v8m`, `GHSA-m6qr-m48x-3xhh`, `GHSA-w3gc-668g-rf8f` | `eslint`, `react-scripts` → `react-dev-utils`, `serve` → `clipboardy` → `execa` | No |
| `http-proxy-middleware` | high | 2.0.10 → 2.0.12 | `GHSA-hvp5-3mrg-q5hg`, `GHSA-vp89-2qrg-8fwc` | `react-scripts` → `webpack-dev-server` | No |
| `ws` | high | 7.5.13 → 7.5.15; 8.21.0 → 8.23.2 | `GHSA-37g9-w4hg-h9qr` | `react-scripts` → `jest` → `jsdom` (7.x); `webpack-dev-server` (8.x) | No |
| `websocket-driver` | critical | 0.7.5 → 0.8.3 | `GHSA-7487-9gcw-9w8w`, `GHSA-9g4r-f5gq-qjrr`, `GHSA-c4gv-fww2-jp3r`, `GHSA-v36f-rjg3-3v46`, `GHSA-v674-7268-hvqh`, `GHSA-j7r2-xppq-m353`, `GHSA-mxfr-rg9v-vp3c`, `GHSA-pgmr-8h6h-x8vv` | `react-scripts` → `webpack-dev-server` → `sockjs` (direct and via `faye-websocket`) | No |

**Remedies.**

- `react-router-dom`: `package.json` range raised `^7.18.4` → `^7.18.7` (patch release, same major). It is the only fixed package in the production bundle. Both advisories target server-side / framework-mode paths (route-manifest requests, `turbo-stream` deserialisation of loader data), which this client-only SPA does not run, but the bump removes the exposure outright.
- `cross-spawn`, `http-proxy-middleware`, `ws`: lockfile-only bump via `npm audit fix --legacy-peer-deps`. `cross-spawn`'s advisories also only apply on Windows.
- `websocket-driver`: `npm audit` offers only a breaking `react-scripts` change. `sockjs` and `faye-websocket` accept `websocket-driver >=0.5.1`, so a `package.json` override `"websocket-driver": ">=0.8.3"` applies the fix without touching `react-scripts` — the same approach as the existing `compression` override (October triage). It pulls `websocket-extensions` 0.1.4 → 0.3.0 with it.

The same lockfile refresh also changes four transitive build-time packages: `html-webpack-plugin` 5.6.6 → 5.6.8, `node-forge` 1.4.2 → 1.4.4, `set-cookie-parser` 2.7.2 → 2.7.3 (a `react-router` dependency, tree-shaken out of the bundle) and `terser` 5.46.0 → 5.51.4 (the production minifier, exercised by the build check below).

Net `npm audit` change: critical 2 → 0, high 12 → 7, moderate 38 → 37, low 4 → 4, total 56 → 48.

### 3.2 Unchanged Accept-Risk

`postcss`, `svgo`, `webpack-dev-server` and `webpack-dev-middleware` remain HIGH and keep their existing accept-risk records (`npm_audit_baseline_review_2026-08-16.md`, `npm_audit_rescan_triage_2026-10-06.md`), review-by 2027-02-16. Each is fixable only through BLG-TECH-21 (CRA → Vite). `@svgr/plugin-svgo`, `@svgr/webpack` and `react-scripts` are reported HIGH with no advisory of their own; they inherit from the packages above.

## 4. Verification (2026-12-10, branch `hotfix/npm-rescan-triage-2315`)

- **Rescan script:** `new_finding_count` 5 → **0**, `pip_audit_status=ok`, `npm_audit_status=ok`. The remaining 7 HIGH packages are all `known` or inherited.
- **Install:** `npm ci --legacy-peer-deps` succeeds. `npm audit signatures`: 1,494 registry signatures and 137 attestations verified.
- **Production build:** `CI=false PUBLIC_URL=/ npx react-scripts build` succeeds with the ESLint plugin enabled.
- **Production bundle contents:** a source-map inspection finds `react-router` in the bundle and none of the other changed packages (`cross-spawn`, `http-proxy-middleware`, `ws`, `websocket-driver`, `websocket-extensions`, `node-forge`, `terser`, `set-cookie-parser`, `html-webpack-plugin`).
- **Static serve:** `serve -s build` returns 200 for `/`, a client-side route (`/positions`) and the main JS bundle.
- **Jest:** 10 suites, 427 tests pass, identical to `main` (exercises `jsdom` → `ws` 7.5.15).
- **Dev server:** `npm start` compiles, serves `/` and `/positions`, and its HMR WebSocket (`ws` 8.23.2) delivers `hot`, `liveReload`, `hash` and `overlay` messages to a client.
- **sockjs path:** a `sockjs` server echoed a message to a `faye-websocket` client over its WebSocket transport with `websocket-driver` 0.8.3 / `websocket-extensions` 0.3.0.
- **Playwright E2E:** runs in CI on the PR (covers client-side routing after the `react-router` bump).

## 5. Baseline File Update

`docs/security/dependency_vuln_baseline.json`: `_comment` and `note` updated for this triage. No advisory ID is added, because every new ID is fixed rather than accepted; none is removed, because all 15 existing IDs are still reported. `high_critical_count` stays at 4.

## 6. Escalation Condition Check

The October sign-off's condition (3) requires escalation to the Head of Engineering if a new rescan finding can be fixed only through BLG-TECH-21 before 2027-02-16. `websocket-driver` was reported by `npm audit` as fixable only by a breaking `react-scripts` change, but the override in §3.1 fixes it without the migration, so the condition is not met. It is the second month running in which a `react-scripts`-pinned dependency needed a workaround rather than a plain lockfile bump; BLG-TECH-21's Provisional-Target remains v10.0.

## 7. Sign-off

- [x] All 5 newly-reported packages (and the 5 advisories disclosed since the scheduled run) individually assessed
- [x] All 5 fixed — one `package.json` bump, one override, three lockfile bumps — verified via install, build, serve, Jest, dev server and sockjs
- [x] Rescan analysis script reports `new_finding_count=0` post-fix
- [x] Full PR CI passes, including Playwright E2E (PR #2316, 41 checks passed and 1 skipped at `32e8c0ee`; all 8 Playwright E2E shards passed)
- [x] After merge: `dependency-vuln-rescan.yml` run by `workflow_dispatch` on `main` at `8bc64e3a` (run 48532828321) finished green, `0 new finding(s)`, no issue filed; #2315 closed 2026-12-10 when PR #2316 merged
- Signed off by: Cybersecurity & Trust Lead — **Approved** (agent-mediated, acting in role at the Product Owner's request)
- Date: 2026-12-10

**Independence.** The same agent session prepared this triage and recorded this sign-off; it is not a review by a separate person. The Product Owner accepted and merged PR #2316 separately.

**Conditions carried forward:** (1) review-by 2027-02-16 stands for the remaining accept-risk findings (§3.2), and this approval does not extend it; (2) a new rescan finding that can be fixed only through BLG-TECH-21 before that date triggers the escalation to the Head of Engineering (§6).
