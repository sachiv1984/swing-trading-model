**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-01 (BLG-FE-378) — EPIC-01

# Decision Record — Prospective Heat Calculator

Spec impact: `pages/risk_dashboard.md` v0.1.19 (§7); `pages/research_view.md` v1.6 (data sources).

## 1. Design

- Add a Market select (US, UK) beside Ticker. It follows the ticker until the user changes it: UK for `.L`, otherwise US.
- Entry and stop price labels carry the market's currency sign, because the endpoint takes native prices.
- Show `prospective_heat_percent` with its level pill, and `incremental_heat_percent` as the increase. The panel reads `projected_heat_percent` today, which the endpoint never returns.
- When the answer is `valid: false`, show "Couldn't calculate: {reason}" in plain words and no result row.
- Every request sends `market`.

## 2. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Projected heat, increase, error | Risk Dashboard panel; one hypothetical trade | `GET /portfolio/prospective-heat` | `portfolio_endpoints.md:552`: `prospective_heat_percent`, `incremental_heat_percent`, `valid`, `error` | Yes | — |
| Prospective heat | Research View | same | same | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Without `market` the API assumes UK" | the endpoint's default; no caller sends it | Yes | Both callers send it |

**Worked examples**

| Input | Panel |
|---|---|
| AAPL, US, 10 shares, 200 / 190 | dollar labels; request has `market=US`; heat, pill and increase |
| VOD.L | market changes to UK; pound labels |
| VOD.L, then the user picks US, then edits the ticker | stays US: the user has chosen |
| heat 9.9% / 10.0% / 20.0% / 30.0% | Low / Moderate / High / Extreme |
| stop equal to entry | the form's own check: "must be < entry price", no request |
| portfolio value 0 | "Couldn't calculate: the portfolio has no value yet" |
| HTTP 500 | "Unable to calculate — please try again" |

The pill bands are tested on the unrounded value. No date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Result row | the answer | valid / `valid: false` / failed / input edited since | result / reason / generic error / result cleared until the next Calculate |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `prospectiveHeat()` | `base44Client.js:300–303`, called by `ProspectiveHeatPanel.js` (on `RiskDashboard.js:120`) | Yes: gains `market` |
| the endpoint | `Research.js:137–147`: sends no `market` today | Yes: sends the plan's market, which also joins the query key |
| `POST /portfolio/size` `heat_impact_percent` | `WhatIfSizingPreview.js:93` | A different field, already correct |
| Mocks | `mock-schema-known-mismatches.json:100–102`; `risk-dashboard.spec.js` | Entries removed in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: with the gate's artefacts.
