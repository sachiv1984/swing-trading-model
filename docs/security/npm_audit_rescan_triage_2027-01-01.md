**Owner:** Cybersecurity & Trust Lead
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2027-01-01 (Cybersecurity & Trust Lead sign-off and Head of Engineering decision recorded); prior — 2027-01-01 (triage record created, sign-off pending)
**Source:** GitHub issue #2650 (`dependency-vuln-rescan.yml`, 2027-01-01 scheduled run) — `[GOVERNANCE]` hotfix, out-of-cycle (`2026-12-31__release-v9.23` Sprint_Planning_Complete, execution not started)

# Monthly Rescan npm audit Findings — Triage (January 2027)

## 1. Purpose

The 2027-01-01 scheduled re-scan (`shared_standards.md` §20, Tier 3) filed issue #2650: 6 packages with advisory IDs absent from `docs/security/dependency_vuln_baseline.json`. pip-audit reported 0 findings; the accepted `pillow` risk (`CVE-2026-137940`, BLG-OPS-236) is still present. A fresh `npm audit` at triage time reported the same 6 packages. This record dispositions all of them, following the method of `npm_audit_rescan_triage_2026-12-10.md`.

## 2. Method

For each package: (a) direct `package.json` dependency or transitive; (b) shipped in the production bundle or build/dev-toolchain only; (c) non-breaking fix available. Verification re-ran `scripts/check_dependency_vuln_rescan.py` against a real `pip-audit` and a post-fix `npm audit --json`.

## 3. Findings and Disposition

### 3.1 Fixed (4 packages)

| Package | Severity | Version change | New advisory IDs | Pulled in by | Ships to browser? |
|---------|----------|----------------|------------------|--------------|-------------------|
| `es-toolkit` | high | 1.44.0 → 1.54.0 | 1 (`GHSA-mc5p-3gj7-h877`) | `recharts` | **Yes** |
| `node-forge` | high | 1.4.4 → 1.7.0 | 29 (listed in issue #2650) | `react-scripts` → `webpack-dev-server` → `selfsigned` | No |
| `ws` | high | 7.5.15 → 7.5.16; 8.23.2 → 8.23.4 | 2 (`GHSA-25qv-j4h4-x525`, `GHSA-8862-65x6-997w`) | `react-scripts` → `jest` → `jsdom` (7.x); `webpack-dev-server` (8.x) | No |
| `js-yaml` | high | 3.15.2 → 3.15.3; 4.3.2 → 4.4.0 | 1 (`GHSA-2xrw-5p2q-h55j`) | `eslint`; `react-scripts` → `svgo` and `babel-jest` | No |

**Remedy.** A lockfile-only bump via `npm audit fix --legacy-peer-deps`; `package.json` is unchanged. The `es-toolkit` advisory is in `compat/template`. `recharts` does not import it, and the built bundle does not contain it, so the app was not exposed.

The same refresh also changes `semver` (6.3.1 → 6.3.2, 7.7.3 → 7.8.6) and `postcss-selector-parser` (6.1.5 → 6.1.6, 7.1.6 → 7.2.1), and removes `cssesc`, which nothing requires any more. None of them is in the production bundle.

Net `npm audit` change: critical 0 → 0, high 16 → 12, moderate 12 → 10, low 9 → 9, total 37 → 31.

### 3.2 Accept-Risk (2 packages — build toolchain, no non-breaking fix)

| Package | Advisories | Pulled in by | Why not fixed |
|---------|-----------|--------------|---------------|
| `html-minifier-terser` 6.1.0 | `GHSA-64vc-xmc6-68xc`, `GHSA-8hjf-fpv2-qp3w`, `GHSA-8qm5-hj8f-2jcg`, `GHSA-fqqw-8w82-9whr`, `GHSA-rhj3-8v7v-9x9v`, `GHSA-w94h-pxwq-2r67`, `GHSA-xj2w-hgmw-33h3`, `GHSA-xwg2-h89f-j6f4` | `react-scripts` → `html-webpack-plugin` | No patched release: every version up to 8.0.0 (the latest) is affected |
| `domutils` 1.7.0 and 2.8.0 | `GHSA-42h4-gpjh-8xhf`, `GHSA-5pwf-qwq7-cwxj`, `GHSA-67qx-9g9r-35qr`, `GHSA-f3vc-4w2g-4762`, `GHSA-pvqx-4ghw-x6gp` | `react-scripts` → `@svgr/webpack` → `svgo` → `css-select`; `html-webpack-plugin` → `pretty-error` → `renderkid` | Affected up to 4.0.2. The fixed 4.1.0+ is two or more majors ahead of what the callers expect, and the latest (4.2.0) is ESM-only. An override was judged too risky and was not tried |

- **Owner:** Cybersecurity & Trust Lead
- **Rationale:** neither package is in the production bundle, and both read only files from this repository at build time. `html-minifier-terser` minifies our own `public/index.html`; its advisories need crafted markup in that input. Its output is the deployed `index.html`, so the residual risk is a change to that template, which goes through pull request review. `domutils` is reached through `svgo`, which has no input because no file in `src/` imports an `.svg`, and through `renderkid`, which formats build error messages.
- **Review-by date:** 2027-02-16, aligned with the other build-toolchain findings. Re-assess sooner if `html-minifier-terser` publishes a patched release that `html-webpack-plugin` can use.
- **Durable fix path:** BLG-TECH-21 (CRA → Vite).

### 3.3 Unchanged Accept-Risk

`postcss`, `svgo`, `webpack-dev-server` and `webpack-dev-middleware` remain HIGH and keep their existing accept-risk records, review-by 2027-02-16. `@svgr/plugin-svgo`, `@svgr/webpack`, `css-select`, `htmlparser2`, `react-scripts` and `renderkid` are reported HIGH with no advisory of their own; they inherit from the packages above.

## 4. Verification (2027-01-01, branch `hotfix/npm-rescan-triage-2650`)

- **Rescan script:** `new_finding_count` 6 → 2 after the lockfile fix, then **0** with the §3.2 IDs in the baseline. `pip_audit_status=ok`, `npm_audit_status=ok`.
- **Install:** `npm ci --legacy-peer-deps` succeeds. `npm audit signatures`: 1,487 registry signatures and 151 attestations verified.
- **Production build:** succeeds with the ESLint plugin enabled (lint warnings only).
- **Production bundle contents:** a source-map inspection finds `es-toolkit` and none of the other changed or accepted packages. No `es-toolkit` `template` module is present.
- **Static serve:** `serve -s build` returns 200 for `/`, `/positions` and the main JS bundle.
- **Jest:** 34 suites, 908 tests pass.
- **Dev server:** run with `HTTPS=true`, it generates a certificate (`selfsigned` → `node-forge` 1.7.0), serves `/` and `/positions`, and its HMR WebSocket (`ws` 8.23.4) delivers `hot`, `liveReload`, `hash` and `overlay` messages.
- **Playwright E2E:** not run locally. All 8 shards passed in CI on PR #2764 at `27a017e4`, covering the `recharts` charts on `es-toolkit` 1.54.0.

## 5. Baseline File Update

`docs/security/dependency_vuln_baseline.json`: the 13 IDs in §3.2 added, `high_critical_count` 4 → 6, `_comment` and `note` updated. None of the 15 existing IDs is removed, because all are still reported. The additions took effect when PR #2764 merged. The sign-off in §7 was given before then, but its record missed that merge and reached `main` in a follow-up pull request.

## 6. Escalation to the Head of Engineering

The 2026-12-10 sign-off requires escalation if a new rescan finding can be fixed only through BLG-TECH-21 before 2027-02-16. **The condition is met** by both packages in §3.2: no non-breaking fix is available for either today.

- **Position:** BLG-TECH-21 is P2, Provisional-Target v10.0. Release planning deferred it in v9.21, v9.22 and v9.23 because it needs its own release. Accepted build-toolchain advisories rise from 15 to 28 with this triage.
- **Decision needed:** schedule BLG-TECH-21 as a dedicated release before 2027-02-16, or confirm that the accept-risk review will be held on that date instead.
- **Triage recommendation:** schedule it. This is the third month running in which `react-scripts`-pinned packages needed a workaround or an accepted risk.
- **Head of Engineering decision:** Schedule BLG-TECH-21 as a dedicated release before 2027-02-16 — decided by the user, 2027-01-01, accepting the triage recommendation. BLG-TECH-21's `Provisional-Target` is moved from v10.0 to v9.24, the next release to be planned; Release Planning confirms the seat.

## 7. Sign-off

- [x] All 6 newly-reported packages individually assessed
- [x] 4 fixed by a lockfile-only bump, verified via install, build, serve, Jest and dev server
- [x] 2 accept-risk with owner, rationale and review-by date
- [x] Escalation condition checked, raised and decided (§6)
- [x] Full PR CI passes, including Playwright E2E (PR #2764, 50 of 50 checks passed at `27a017e4`)
- [x] After merge: `dependency-vuln-rescan.yml` run by `workflow_dispatch` on `main` at `be3661f2` (run 53197640476) finished green, `0 new finding(s)`, no issue filed; #2650 closed 2027-01-01
- Signed off by: Cybersecurity & Trust Lead — **Approved** (decision given by the user; recorded by the Sprint Execution Engine)
- Date: 2027-01-01

**Independence.** The agent session that prepared this triage also recommended approval. The approval itself is the user's.

**Conditions carried forward:** (1) review-by 2027-02-16 stands for all accept-risk findings (§3.2, §3.3), and this approval does not extend it; (2) if BLG-TECH-21 has not shipped by that date, the review is held on schedule.
