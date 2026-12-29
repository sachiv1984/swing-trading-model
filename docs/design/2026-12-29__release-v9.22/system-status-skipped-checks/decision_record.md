**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-40 (BLG-BE-258) — EPIC-03

# Decision Record — Skipped Checks on System Status

Spec impact: `pages/system_status.md` v1.6 (§Endpoint Test Results).

## 1. Design

On the live app, checks that change data are not run. They are listed, not hidden, so the page does not claim they passed. They have their own count, a neutral row, and no part in the success rate. One line says why. An expected refusal counts as a pass and shows its status code.

## 2. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| `skipped` status and count | System Status; every registered check | `POST /test/endpoints` | `total, passed, failed, errors, success_rate` today | No | **Gap, in ST-40's scope:** `summary.skipped`, the `skipped` status and a reason, in `health_endpoints.md` and `openapi.yaml` in one commit |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Only the server decides what is skipped" | `backend/routers/test.py:375–460`; the page sends no list | Yes | — |
| "A 2xx is the only pass today" | `test.py:419` | Yes | Replaced by each check's expected codes |

**Worked examples**

| Total / passed / failed / errors / skipped | Rate | Note |
|---|---|---|
| 80 / 60 / 0 / 0 / 20 | 100.0% | "20 checks change data, so they are not run on the live app." |
| 80 / 59 / 1 / 0 / 20 | 98.3% | same |
| 80 / 79 / 0 / 0 / 1 | 100.0% | "1 check changes data, so it is not run on the live app." |
| 80 / 80 / 0 / 0 / 0 | 100.0% | no note, no Skipped count |
| 5 / 0 / 0 / 0 / 5 | "—" | note |

Counts are examples. No date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Skipped rows | environment | production / staging / unknown | shown / none / treated as production: checks that change data are skipped |
| Category badge | its checks | some run / all skipped | passed ÷ run / "Skipped" |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `POST /test/endpoints` | `SystemStatus.js:234`; `health_service.py:438` (doc comment) | Yes |
| `testStatusConfig` | `SystemStatus.js:352–357` area | Yes: gains `skipped` |
| `success_rate` | `SystemStatus.js` summary row | Yes; computed on the server, excluding skipped |
| Tests | `system-status.spec.js` SC-SS-02 and its mocks | Updated in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: with the gate's artefacts.
