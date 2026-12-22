**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-22
**Window:** IW-20261222-01

# Idea Intake Summary — IW-20261222-01

## Window Status: Closed

Opened: 2026-12-22T20:52:49Z
Closed: 2026-12-22T20:53:15Z

*(Real shell timestamps: open = creation of `ideas_window.json`; close = this file's write. The surface reads and overlap greps behind the submissions ran before the window file was created, between 20:48 and 20:52 UTC.)*

Invoked inline as STEP -1.6 of `run roadmap --reason "scheduled"` (`2026-12-22__scheduled`). The register held 0 rows with `Status: Submitted`/`Parked-cycle-<n>`, below the 20-item threshold. No standalone window ran beforehand, so the standalone pre-run exception does not apply. Mode: `standard`.

**Full roster, by Product Owner choice.** All 22 eligible roles were opened. §4.1 would have permitted a reduced roster (the preceding window `IW-20261118-01` was full roster); the Product Owner (the user, in session, 2026-12-22) chose full roster. `eligible_agents` was built per STEP 0 (BLG-GOV-407): `_role_charter_template.md`, `facilitator.md` and `README.md` (no `**Role:**` line) were skipped, leaving 22 roles that match §4's list exactly. The §2.1 step 2a build-and-ship requirement applies to the 5 user-facing roles; a pull-forward is mandatory (the last rebalance recorded a §7.1 sustained-failure pull-forward).

**Stale-idea horizon check (STEP -0.5):** 0 rows at `Parked-cycle-2`, so no advisory.

**Parked queue pre-check (§2.0 steps 1–4):** no `Parked-cycle-<n>` rows exist, so there was nothing to resubmit.

**Backlog scope overlap check (§2.0 step 5):** every topic was grepped against `claude/backlog/backlog.md` (372 active items) and `backlog_archive.md` before it was finalised; each submission's result is recorded in `claude/cycles/2026-12-22__scheduled/cycle_record.md` § "Submission Details". Dropped for overlap: escaped-defect trend (`BLG-QA-273`), broker-statement reconciliation (`BLG-QA-122`, gated), stale Provisional-Target test (post-ship closure §6 stale-tag disposition already reports them), access-layer deploy checks (`BLG-OPS-234`).

**Codebase overlap check (§2.0 step 6):** mechanism-naming topics were checked in `backend/`, `src/`, `tests/e2e/` and `.github/workflows/`. Dropped as already implemented: a fixed-clock e2e helper (`clock.install`/`setSystemTime` already used in 5 specs), a watchlist "days on list" column (`WatchlistRow.js` `AddedCell`), stop provenance on Positions (`StopProvenance.js`). Confirmed absent: any momentum-rank field on GET /positions; any `month-end` reference in `src/pages/` (Positions, Dashboard, Help); any R-multiple on `Positions.js` (Trade History has one); any `source` key on the earnings response; any probe for an open API (`health-check-alert.yml` polls `/health` only).

**Method note:** the engine exercised each agent perspective per §2.1, the same convention every prior window used. Submissions are engine-generated under agent perspectives, not independent human input. Full template fields for each idea are recorded in `claude/cycles/2026-12-22__scheduled/cycle_record.md` § "Submission Details".

## Submission Counts

| Agent | New Submissions | Parked Resubmitted | Total |
|-------|-----------------|--------------------|-------|
| AI Compliance & Governance Officer | 1 | 0 | 1 |
| API Contracts & Documentation Owner | 1 | 0 | 1 |
| Backend Engineering Patterns Owner | 1 | 0 | 1 |
| Base44 Frontend Prompt Owner | 1 | 0 | 1 |
| Challenger | 2 | 0 | 2 |
| Cybersecurity & Trust Lead | 1 | 0 | 1 |
| Data Model & Domain Schema Owner | 1 | 0 | 1 |
| Director of HR | 1 | 0 | 1 |
| Director of Quality | 1 | 0 | 1 |
| Financial Reporting & Records Owner | 1 | 0 | 1 |
| FinOps & Resource Architect | 1 | 0 | 1 |
| Frontend Specifications & UX Documentation Owner | 1 | 0 | 1 |
| Head of Engineering | 1 | 0 | 1 |
| Head of Specs Team | 1 | 0 | 1 |
| Head of UX & Design | 1 | 0 | 1 |
| Infrastructure & Operations Owner | 1 | 0 | 1 |
| Metrics Definitions & Analytics Owner | 1 | 0 | 1 |
| PMO Lead | 1 | 0 | 1 |
| Product Owner | 1 | 0 | 1 |
| QA Lead | 1 | 0 | 1 |
| QA & Testing Owner | 1 | 0 | 1 |
| Strategy Rules & System Intent Owner | 1 | 0 | 1 |
| **Total** | **23** | **0** | **23** |

## Agents Without Minimum Submissions

21 of 22 roles submitted 1 net-new idea instead of 2: AI Compliance & Governance Officer, API Contracts & Documentation Owner, Backend Engineering Patterns Owner, Base44 Frontend Prompt Owner, Cybersecurity & Trust Lead, Data Model & Domain Schema Owner, Director of HR, Director of Quality, Financial Reporting & Records Owner, FinOps & Resource Architect, Frontend Specifications & UX Documentation Owner, Head of Engineering, Head of Specs Team, Head of UX & Design, Infrastructure & Operations Owner, Metrics Definitions & Analytics Owner, PMO Lead, Product Owner, QA Lead, QA & Testing Owner, Strategy Rules & System Intent Owner. `standard` mode records the shortfall and proceeds (§2.3). Each of these roles had a second topic dropped by the §2.0 step 5–6 overlap checks, or found none it could ground. No role submitted 0.

## Ideas Available for Roadmap STEP 4

| Idea ID | Agent | Title | Recommendation | Status |
|---------|-------|-------|----------------|--------|
| IDEA-ai-compliance-20261222-01 | AI Compliance & Governance Officer | Fold the 13 open §13.2 output-check items into the BLG-AI-43 sentence-and-clause rebuild and close the ones it subsumes | Now | Submitted |
| IDEA-api-contracts-20261222-01 | API Contracts & Documentation Owner | Name the reference-data provider in the earnings and sector responses | Now | Submitted |
| IDEA-backend-engineering-20261222-01 | Backend Engineering Patterns Owner | Return each held position's place in the latest completed momentum ranking on GET /positions | Now | Submitted |
| IDEA-base44-frontend-20261222-01 | Base44 Frontend Prompt Owner | Show the ticker's rank and momentum against the top-5 cut-off on the Month-End Exit signal card | Soon | Submitted |
| IDEA-challenger-20261222-01 | Challenger | Challenge: archive unseated P3 items that have missed six consecutive releases | Now | Submitted |
| IDEA-challenger-20261222-02 | Challenger | Challenge: is the 40% Skill-Silo ceiling reachable while 55–99% of recent stories are G/D/P? | Soon | Submitted |
| IDEA-cybersecurity-20261222-01 | Cybersecurity & Trust Lead | Probe daily that production refuses a request without the access token, once BLG-SEC-48 is on | Now | Submitted |
| IDEA-data-model-20261222-01 | Data Model & Domain Schema Owner | Store each completed momentum run's full ranking, not only the signalled top 5 | Soon | Submitted |
| IDEA-director-of-hr-20261222-01 | Director of HR | Read the §7.2 role-share ceiling from the split-credit tally, not the raw tally | Soon | Submitted |
| IDEA-director-of-quality-20261222-01 | Director of Quality | Run a read-only production health query set at Delivery Verification | Now | Submitted |
| IDEA-financial-reporting-20261222-01 | Financial Reporting & Records Owner | Check the tax-year report against v9.20 data before the 5 April 2027 year end | Soon | Submitted |
| IDEA-finops-20261222-01 | FinOps & Resource Architect | Split the P3 tier into 'next' and 'parked' so the ready pool counts only what a release could take | Now | Submitted |
| IDEA-frontend-specs-20261222-01 | Frontend Specifications & UX Documentation Owner | Add the month-end rebalance and the profit-aware stop to Help's daily routine and core terms | Now | Submitted |
| IDEA-head-of-engineering-20261222-01 | Head of Engineering | Show, on the last three trading days of the month, which holdings are outside the momentum ranking on the Dashboard Today list | Now | Submitted |
| IDEA-head-of-specs-20261222-01 | Head of Specs Team | Say whether one U-item counts toward both mandatory pull-forwards | Soon | Submitted |
| IDEA-head-of-ux-20261222-01 | Head of UX & Design | Show each open position's open R on Positions | Now | Submitted |
| IDEA-infra-ops-20261222-01 | Infrastructure & Operations Owner | Alert within one trading day when a data provider returns no successful call | Now | Submitted |
| IDEA-metrics-20261222-01 | Metrics Definitions & Analytics Owner | Define open R for an open position, including its currency basis | Now | Submitted |
| IDEA-pmo-lead-20261222-01 | PMO Lead | Make Release Planning check the age of the last scheduled rebalance | Soon | Submitted |
| IDEA-product-owner-20261222-01 | Product Owner | Flag on Positions which holdings are outside the momentum ranking, with the next month-end date | Now | Submitted |
| IDEA-qa-lead-20261222-01 | QA Lead | List at Sprint Planning the acceptance criteria that only production can show, and who checks each | Soon | Submitted |
| IDEA-qa-testing-20261222-01 | QA & Testing Owner | Seed staging and the e2e fixtures with a position in each stop and exit state | Soon | Submitted |
| IDEA-strategy-owner-20261222-01 | Strategy Rules & System Intent Owner | Plan the first §13.5 semi-annual re-attestation, due 2027-02-06 | Now | Submitted |

## Parked Ideas Carried Forward (Not Resubmitted)

None.

## Notes

Build-and-ship candidates (§2.1 step 2a): 5 — `IDEA-base44-frontend-20261222-01`, `IDEA-frontend-specs-20261222-01`, `IDEA-head-of-engineering-20261222-01`, `IDEA-head-of-ux-20261222-01`, `IDEA-product-owner-20261222-01`. All 5 user-facing roles (Product Owner, Head of UX & Design, Head of Engineering, Frontend Specifications & UX Documentation Owner, Base44 Frontend Prompt Owner) have one. User-facing roles with none: None.

Sibling dependencies within the window: `IDEA-product-owner-20261222-01` and `IDEA-head-of-engineering-20261222-01` need `IDEA-backend-engineering-20261222-01`; `IDEA-head-of-ux-20261222-01` needs `IDEA-metrics-20261222-01`; `IDEA-base44-frontend-20261222-01` is fuller with `IDEA-data-model-20261222-01`. Overlapping submissions STEP 4 may consolidate: the §8.4 month-end visibility cluster (5 ideas) and the ready-pool cluster (`IDEA-challenger-20261222-01`, `IDEA-finops-20261222-01`).

No `[FIELD REQUIRED]` flags: every submission completed all required template fields.
