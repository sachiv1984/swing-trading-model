**Owner:** PMO Lead
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 12.8 — v9.22 row, breakdown and the v9.20–v9.22 rolling line appended via `scripts/compute_role_share_history.py`); prior — 2026-12-29 (post-ship closure `2026-12-22__release-v9.21` STEP 12.8 — v9.21 row, breakdown and the v9.19–v9.21 rolling line appended via `scripts/compute_role_share_history.py`); prior — 2026-12-22 (roadmap rebalance `2026-12-22__scheduled` §7.2 — v9.18, v9.19 and v9.20 rows, breakdowns and the v9.18–v9.20 rolling line appended via `scripts/compute_role_share_history.py`); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Created by:** ST-33 (BLG-GOV-341, EPIC-06, v9.8) — interim; migrated to this canonical home by ST-26 (BLG-GOV-353, EPIC-04, v9.9)

---

# Role-Share Tally History

## Provenance

Migrated verbatim from the interim cycle-scoped copy `claude/cycles/2026-09-28__release-v9.8/role_share_history.md` (left in place as a dated historical snapshot), with the v9.8 row added via `scripts/compute_role_share_history.py`. Created under Head of Specs Team write-scope ruling `ESC-EXEC-20261001-04` (agent-mediated, `execution_prompt.md` §5.3, 2026-10-05); appended thereafter by the Roadmap Engine per `roadmap_prompt.md` §4 and §7.2.

## Purpose

`roadmap_prompt.md` §7.2 (Cross-Role Workload Balance Check) tallies each shipped cycle's `sprint_backlog.md` `**Owner:**` field per role, to catch a single role silently carrying a disproportionate share of delivery across the rolling 3-cycle window. Before this file existed, §7.2 re-derived this tally by re-reading and re-parsing the raw `sprint_backlog.md` text at every rebalance — the same class of re-derivation-variance risk `product_value_ratio_history.md` already exists to avoid for the PVR metric. §7.2 now reads this file instead, appending the newest shipped cycle's row before taking its rolling window.

**Tallying method ("raw-tally"):** each ST item's `**Owner:**` field is tallied verbatim, including compound multi-role strings (e.g. `"Head of Engineering; Head of UX & Design"`) as their own distinct bucket — not split into separate per-role counts. This matches `roadmap_prompt.md` §7.2's own established method (see `decision_log.md`'s `2026-09-28__scheduled` entry: "raw-tally method — Owner-field canonicalisation patch still unapplied, 2nd carry, condition-gated, not yet stale"). A future canonicalisation patch is a separate, deferred item — not applied here.

**Split-credit secondary tally (ST-44, BLG-GOV-372, v9.12; Director of HR + PMO Lead approval, `ESC-EXEC-20261013-04`):** the script also emits a split-credit tally. Each story's credit of 1 is shared equally across the roles in its Owner string, split on `"; "`, with trailing qualifiers stripped and repeated names counted once. It is recorded in the History table's rightmost column and in a "Split-credit" sub-table under each cycle's breakdown. It is **secondary and advisory**: §7.2's 40% ceiling reads the raw tally only. Back-filled for all recorded cycles by ST-44.

**Computed with:** `scripts/compute_role_share_history.py <sprint_backlog.md path> [...]` — re-run this script at each rebalance rather than hand-tallying.

## History (one row per cycle — top role by raw-tally share)

| Cycle | Date | Total Stories | Top Role | Top Role Count | Top Role Share | Split-Credit Top Role |
|-------|------|----------------|----------|-----------------|-----------------|-----------------------|
| 2026-09-15__release-v9.5 | 2026-09-15 | 43 | Infrastructure & Operations Owner | 8 | 18.6% | Infrastructure & Operations Owner — 8.00 (18.6%) |
| 2026-09-21__release-v9.6 | 2026-09-21 | 32 | Head of Engineering; Head of UX & Design | 3 | 9.4% | Infrastructure & Operations Owner — 4.50 (14.1%) |
| 2026-09-23__release-v9.7 | 2026-09-23 | 31 | Head of Engineering | 7 | 22.6% | Head of Engineering — 7.00 (22.6%) |
| 2026-09-28__release-v9.8 | 2026-09-28 | 39 | Head of Specs Team | 12 | 30.8% | Head of Specs Team — 13.00 (33.3%) |
| 2026-09-30__release-v9.9 | 2026-09-30 | 35 | Director of Quality; QA & Testing Owner — tied with Head of Specs Team; PMO Lead | 9 | 25.7% | Head of Specs Team — 8.00 (22.9%) |
| 2026-10-06__release-v9.10 | 2026-10-06 | 21 | Frontend Specifications & UX Documentation Owner; Head of UX & Design | 3 | 14.3% | Head of Engineering — 3.67 (17.5%) |
| 2026-10-08__release-v9.11 | 2026-10-08 | 43 | QA & Testing Owner | 6 | 14.0% | QA & Testing Owner — 6.50 (15.1%) |
| 2026-10-12__release-v9.12 | 2026-10-12 | 48 | Head of Engineering; Strategy Rules & System Intent Owner | 5 | 10.4% | Head of Engineering — 6.83 (14.2%) |
| 2026-10-16__release-v9.13 | 2026-10-16 | 40 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 5 | 12.5% | Backend Engineering Patterns Owner — 5.50 (13.8%) |
| 2026-10-29__release-v9.14 | 2026-10-29 | 53 | QA & Testing Owner | 6 | 11.3% | Backend Engineering Patterns Owner — 12.67 (23.9%) |
| 2026-11-03__release-v9.15 | 2026-11-03 | 44 | Frontend Specifications & UX Documentation Owner | 5 | 11.4% | Frontend Specifications & UX Documentation Owner — 8.50 (19.3%) |
| 2026-11-06__release-v9.16 | 2026-11-06 | 30 | Head of Engineering | 5 | 16.7% | Head of Engineering — 8.00 (26.7%) |
| 2026-11-11__release-v9.17 | 2026-11-11 | 20 | Head of Engineering; Head of UX & Design | 6 | 30.0% | Head of Engineering — 7.33 (36.7%) |
| 2026-11-18__release-v9.18 | 2026-11-18 | 40 | Head of UX & Design; Frontend Specifications & UX Documentation Owner | 5 | 12.5% | Head of Engineering — 9.83 (24.6%) |
| 2026-12-10__release-v9.19 | 2026-12-10 | 42 | Infrastructure & Operations Owner | 4 | 9.5% | Frontend Specifications & UX Documentation Owner — 6.83 (16.3%) |
| 2026-12-17__release-v9.20 | 2026-12-17 | 36 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 4 | 11.1% | Backend Engineering Patterns Owner — 4.83 (13.4%) |
| 2026-12-22__release-v9.21 | 2026-12-22 | 90 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 8 | 8.9% | Infrastructure & Operations Owner — 11.50 (12.8%) |
| 2026-12-29__release-v9.22 | 2026-12-29 | 120 | QA & Testing Owner | 10 | 8.3% | Frontend Specifications & UX Documentation Owner and Head of Engineering — 15.50 each (12.9%) |

**Rolling 3-cycle aggregate (v9.7–v9.9, 105 total stories — appended by roadmap rebalance `2026-10-06__scheduled`):** Head of Specs Team (solo bucket) leads at 17 stories (16.2%) — 5 (v9.7) + 12 (v9.8) + 0 (v9.9). Next: Director of Quality 13 (12.4%), Frontend Specifications & UX Documentation Owner 11 (10.5%), Head of Specs Team; PMO Lead 10 (9.5%), Director of Quality; QA & Testing Owner 9 (8.6%). Raw-tally method. Below the 40% advisory ceiling — no advisory required. **Method note:** every one of v9.9's 35 Owner values is a compound string, so v9.9 contributes nothing to any solo bucket; the raw tally under-reports single-role load for that cycle. A split-credit secondary tally is tracked as `BLG-GOV-372`.

**Rolling 3-cycle aggregate (v9.8–v9.10, 95 total stories — appended by roadmap rebalance `2026-10-08__scheduled`):** Head of Specs Team (solo bucket) leads at 12 stories (12.6%) — 12 (v9.8) + 0 (v9.9) + 0 (v9.10). Next: Head of Specs Team; PMO Lead 11 (11.6%), Director of Quality; QA & Testing Owner 9 (9.5%), Director of Quality 8 (8.4%), Frontend Specifications & UX Documentation Owner 6 (6.3%). Raw-tally method. Below the 40% advisory ceiling — no advisory required. 17 of v9.10's 21 Owner values are compound strings (`BLG-GOV-372` tracks a split-credit tally). *(Corrected from 19 on 2026-10-17, ST-40, EPIC-06, v9.13, BLG-GOV-387: re-derived with `scripts/compute_role_share_history.py`; 4 of the 21 have no `"; "` separator.)*

**Rolling 3-cycle aggregate (v9.10–v9.12, 112 total stories — appended by roadmap rebalance `2026-10-16__scheduled`, which also appended the v9.11 and v9.12 rows; neither had been added because no rebalance ran between them):** Infrastructure & Operations Owner (solo bucket) leads at 9 stories (8.0%) — 1 (v9.10) + 4 (v9.11) + 4 (v9.12). Next: QA & Testing Owner 8 (7.1%), Frontend Specifications & UX Documentation Owner; Head of UX & Design 6 (5.4%), Head of Engineering; Strategy Rules & System Intent Owner 5 (4.5%), API Contracts & Documentation Owner 4 (3.6%). Raw-tally method. Below the 40% advisory ceiling — no advisory required. Split-credit (secondary): Head of Engineering 14.00 (12.5%), Infrastructure & Operations Owner 12.33 (11.0%), QA & Testing Owner 11.00 (9.8%).

**Rolling 3-cycle aggregate (v9.12–v9.14, 141 total stories — appended by roadmap rebalance `2026-11-03__scheduled`, which also appended the v9.13 and v9.14 rows; neither had been added because no rebalance ran between them):** AI Compliance & Governance Officer; Backend Engineering Patterns Owner (compound bucket) leads at 13 stories (9.2%) — 4 (v9.12) + 5 (v9.13) + 4 (v9.14). Next: QA & Testing Owner 10 (7.1%), Infrastructure & Operations Owner 7 (5.0%). Raw-tally method. Below the 40% advisory ceiling.

**Rolling 3-cycle aggregate (v9.15–v9.17, 94 total stories — appended by roadmap rebalance `2026-11-18__scheduled`, which also appended the v9.15, v9.16 and v9.17 rows; none had been added because no rebalance ran between them):** Head of Engineering (single-role bucket) and Head of Engineering; Head of UX & Design (compound bucket) tie at 10 stories each (10.6%) — 4 + 5 + 1 and 0 + 4 + 6. Next: Frontend Specifications & UX Documentation Owner 7 (7.4%). Raw-tally method. Below the 40% advisory ceiling. Split-credit leader: Head of Engineering 22.33 (23.8%).

**Rolling 3-cycle aggregate (v9.18–v9.20, 118 total stories — appended by roadmap rebalance `2026-12-22__scheduled`, which also appended the v9.18, v9.19 and v9.20 rows; none had been added because no rebalance ran between them):** three buckets tie at 7 stories each (5.9%): Head of UX & Design; Frontend Specifications & UX Documentation Owner (5 + 2 + 0), Frontend Specifications & UX Documentation Owner; Head of Engineering, and Head of Engineering (single-role). Raw-tally method. Below the 40% advisory ceiling. Split-credit leader: Head of Engineering 20.99 (17.8%).

**Rolling 3-cycle aggregate (v9.19–v9.21, 168 total stories — appended by post-ship closure `2026-12-22__release-v9.21` STEP 12.8):** AI Compliance & Governance Officer; Backend Engineering Patterns Owner (compound bucket) leads at 13 stories (7.7%) — 1 (v9.19) + 4 (v9.20) + 8 (v9.21). Next: Infrastructure & Operations Owner 10 (6.0%), Head of Specs Team 9 (5.4%). Raw-tally method. Below the 40% advisory ceiling. Split-credit leader: Infrastructure & Operations Owner 21.50 (12.8%).

**Rolling 3-cycle aggregate (v9.20–v9.22, 246 total stories — appended by post-ship closure `2026-12-29__release-v9.22` STEP 12.8):** AI Compliance & Governance Officer; Backend Engineering Patterns Owner leads at 17 stories (6.9%) — 4 (v9.20) + 8 (v9.21) + 5 (v9.22). Next: Head of Specs Team 15 (6.1%), QA & Testing Owner 11 (4.5%), Frontend Specifications & UX Documentation Owner 10 (4.1%). Raw-tally method. Below the 40% advisory ceiling. Split-credit leader: Head of Engineering 24.66 (10.0%).

*Prior window, kept for reference:* v9.6–v9.8 (102 total stories): Head of Specs Team leads at 18 stories (17.6%), as used by the `2026-09-30__scheduled` rebalance. Below the 40% advisory ceiling.

## Full Per-Role Breakdown (backing data for the rolling-window computation)

### 2026-09-15__release-v9.5 (43 stories)

| Role | Count | Share |
|------|-------|-------|
| Infrastructure & Operations Owner | 8 | 18.6% |
| QA & Testing Owner | 7 | 16.3% |
| API Contracts & Documentation Owner | 5 | 11.6% |
| Backend Engineering Patterns Owner | 4 | 9.3% |
| Base44 Frontend Prompt Owner | 4 | 9.3% |
| FinOps & Resource Architect | 3 | 7.0% |
| Data Model & Domain Schema Owner | 3 | 7.0% |
| Head of Specs Team | 3 | 7.0% |
| Director of HR | 2 | 4.7% |
| Frontend Specifications & UX Documentation Owner | 1 | 2.3% |
| PMO Lead | 1 | 2.3% |
| Director of Quality | 1 | 2.3% |
| Product Owner | 1 | 2.3% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Infrastructure & Operations Owner | 8.00 | 18.6% |
| QA & Testing Owner | 7.00 | 16.3% |
| API Contracts & Documentation Owner | 5.00 | 11.6% |
| Backend Engineering Patterns Owner | 4.00 | 9.3% |
| Base44 Frontend Prompt Owner | 4.00 | 9.3% |
| Data Model & Domain Schema Owner | 3.00 | 7.0% |
| FinOps & Resource Architect | 3.00 | 7.0% |
| Head of Specs Team | 3.00 | 7.0% |
| Director of HR | 2.00 | 4.7% |
| Director of Quality | 1.00 | 2.3% |
| Frontend Specifications & UX Documentation Owner | 1.00 | 2.3% |
| PMO Lead | 1.00 | 2.3% |
| Product Owner | 1.00 | 2.3% |

### 2026-09-21__release-v9.6 (32 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Engineering; Head of UX & Design | 3 | 9.4% |
| Backend Engineering Patterns Owner | 3 | 9.4% |
| Infrastructure & Operations Owner | 3 | 9.4% |
| Director of Quality | 3 | 9.4% |
| Financial Reporting & Records Owner | 2 | 6.2% |
| Strategy Rules & System Intent Owner | 2 | 6.2% |
| Product Owner; Head of Engineering | 1 | 3.1% |
| Head of UX & Design | 1 | 3.1% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 1 | 3.1% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | 1 | 3.1% |
| Backend Engineering Patterns Owner; Financial Reporting & Records Owner | 1 | 3.1% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 1 | 3.1% |
| QA Lead | 1 | 3.1% |
| Data Model & Domain Schema Owner; Infrastructure & Operations Owner | 1 | 3.1% |
| Frontend Specifications & UX Documentation Owner | 1 | 3.1% |
| Head of Engineering | 1 | 3.1% |
| Metrics Definitions & Analytics Owner | 1 | 3.1% |
| Head of Specs Team; Product Owner | 1 | 3.1% |
| Product Owner | 1 | 3.1% |
| Head of Specs Team | 1 | 3.1% |
| AI Compliance & Governance Officer; Infrastructure & Operations Owner | 1 | 3.1% |
| PMO Lead | 1 | 3.1% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Infrastructure & Operations Owner | 4.50 | 14.1% |
| Backend Engineering Patterns Owner | 4.00 | 12.5% |
| Director of Quality | 3.00 | 9.4% |
| Head of Engineering | 3.00 | 9.4% |
| Head of UX & Design | 3.00 | 9.4% |
| Financial Reporting & Records Owner | 2.50 | 7.8% |
| Strategy Rules & System Intent Owner | 2.50 | 7.8% |
| Product Owner | 2.00 | 6.2% |
| Frontend Specifications & UX Documentation Owner | 1.50 | 4.7% |
| Head of Specs Team | 1.50 | 4.7% |
| Metrics Definitions & Analytics Owner | 1.00 | 3.1% |
| PMO Lead | 1.00 | 3.1% |
| QA Lead | 1.00 | 3.1% |
| AI Compliance & Governance Officer | 0.50 | 1.6% |
| Data Model & Domain Schema Owner | 0.50 | 1.6% |
| FinOps & Resource Architect | 0.50 | 1.6% |

### 2026-09-23__release-v9.7 (31 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Engineering | 7 | 22.6% |
| Frontend Specifications & UX Documentation Owner | 6 | 19.4% |
| Head of Specs Team | 5 | 16.1% |
| Director of Quality | 5 | 16.1% |
| Data Model & Domain Schema Owner | 3 | 9.7% |
| Infrastructure & Operations Owner | 2 | 6.5% |
| Financial Reporting & Records Owner | 1 | 3.2% |
| PMO Lead | 1 | 3.2% |
| Cybersecurity & Trust Lead | 1 | 3.2% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 7.00 | 22.6% |
| Frontend Specifications & UX Documentation Owner | 6.00 | 19.4% |
| Director of Quality | 5.00 | 16.1% |
| Head of Specs Team | 5.00 | 16.1% |
| Data Model & Domain Schema Owner | 3.00 | 9.7% |
| Infrastructure & Operations Owner | 2.00 | 6.5% |
| Cybersecurity & Trust Lead | 1.00 | 3.2% |
| Financial Reporting & Records Owner | 1.00 | 3.2% |
| PMO Lead | 1.00 | 3.2% |

### 2026-09-28__release-v9.8 (39 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Specs Team | 12 | 30.8% |
| Director of Quality | 8 | 20.5% |
| Frontend Specifications & UX Documentation Owner | 5 | 12.8% |
| Infrastructure & Operations Owner | 3 | 7.7% |
| PMO Lead | 3 | 7.7% |
| Head of UX & Design | 2 | 5.1% |
| Head of Engineering | 1 | 2.6% |
| Financial Reporting & Records Owner | 1 | 2.6% |
| Cybersecurity & Trust Lead | 1 | 2.6% |
| Data Model & Domain Schema Owner | 1 | 2.6% |
| Strategy Rules & System Intent Owner (disposition); Head of Specs Team (documentation) | 1 | 2.6% |
| Head of Specs Team; PMO Lead | 1 | 2.6% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Specs Team | 13.00 | 33.3% |
| Director of Quality | 8.00 | 20.5% |
| Frontend Specifications & UX Documentation Owner | 5.00 | 12.8% |
| PMO Lead | 3.50 | 9.0% |
| Infrastructure & Operations Owner | 3.00 | 7.7% |
| Head of UX & Design | 2.00 | 5.1% |
| Cybersecurity & Trust Lead | 1.00 | 2.6% |
| Data Model & Domain Schema Owner | 1.00 | 2.6% |
| Financial Reporting & Records Owner | 1.00 | 2.6% |
| Head of Engineering | 1.00 | 2.6% |
| Strategy Rules & System Intent Owner | 0.50 | 1.3% |

### 2026-09-30__release-v9.9 (35 stories)

| Role | Count | Share |
|------|-------|-------|
| Director of Quality; QA & Testing Owner | 9 | 25.7% |
| Head of Specs Team; PMO Lead | 9 | 25.7% |
| Data Model & Domain Schema Owner; Head of Specs Team | 7 | 20.0% |
| Head of Engineering; Backend Engineering Patterns Owner | 5 | 14.3% |
| Infrastructure & Operations Owner; Cybersecurity & Trust Lead | 4 | 11.4% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 1 | 2.9% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Specs Team | 8.00 | 22.9% |
| Director of Quality | 4.50 | 12.9% |
| PMO Lead | 4.50 | 12.9% |
| QA & Testing Owner | 4.50 | 12.9% |
| Data Model & Domain Schema Owner | 3.50 | 10.0% |
| Backend Engineering Patterns Owner | 2.50 | 7.1% |
| Head of Engineering | 2.50 | 7.1% |
| Cybersecurity & Trust Lead | 2.00 | 5.7% |
| Infrastructure & Operations Owner | 2.00 | 5.7% |
| Frontend Specifications & UX Documentation Owner | 0.50 | 1.4% |
| Head of UX & Design | 0.50 | 1.4% |

### 2026-10-06__release-v9.10 (21 stories)

| Role | Count | Share |
|------|-------|-------|
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 3 | 14.3% |
| Head of Engineering; Strategy Rules & System Intent Owner (ruling); Infrastructure & Operations Owner (production read) | 1 | 4.8% |
| Head of Engineering; Backend Engineering Patterns Owner | 1 | 4.8% |
| API Contracts & Documentation Owner; Head of Engineering | 1 | 4.8% |
| QA & Testing Owner; Head of Engineering | 1 | 4.8% |
| Strategy Rules & System Intent Owner (ruling); Backend Engineering Patterns Owner | 1 | 4.8% |
| Strategy Rules & System Intent Owner (ruling); Head of Specs Team | 1 | 4.8% |
| Head of UX & Design; Head of Engineering | 1 | 4.8% |
| Strategy Rules & System Intent Owner (ruling) | 1 | 4.8% |
| Head of Engineering; Head of UX & Design; Strategy Rules & System Intent Owner (sign-off) | 1 | 4.8% |
| AI Compliance & Governance Officer; Product Owner and Strategy Rules & System Intent Owner (sign-off) | 1 | 4.8% |
| AI Compliance & Governance Officer (sign-off); Head of Engineering | 1 | 4.8% |
| Infrastructure & Operations Owner; Cybersecurity & Trust Lead | 1 | 4.8% |
| Infrastructure & Operations Owner | 1 | 4.8% |
| QA & Testing Owner | 1 | 4.8% |
| Head of Specs Team; Strategy Rules & System Intent Owner (acknowledgement) | 1 | 4.8% |
| Head of Specs Team; PMO Lead | 1 | 4.8% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 4.8% |
| Frontend Specifications & UX Documentation Owner | 1 | 4.8% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 3.67 | 17.5% |
| Strategy Rules & System Intent Owner | 3.17 | 15.1% |
| Frontend Specifications & UX Documentation Owner | 3.00 | 14.3% |
| Head of UX & Design | 2.33 | 11.1% |
| Infrastructure & Operations Owner | 1.83 | 8.7% |
| Head of Specs Team | 1.50 | 7.1% |
| QA & Testing Owner | 1.50 | 7.1% |
| AI Compliance & Governance Officer | 1.00 | 4.8% |
| Backend Engineering Patterns Owner | 1.00 | 4.8% |
| API Contracts & Documentation Owner | 0.50 | 2.4% |
| Cybersecurity & Trust Lead | 0.50 | 2.4% |
| PMO Lead | 0.50 | 2.4% |
| Product Owner and Strategy Rules & System Intent Owner | 0.50 | 2.4% |

### 2026-10-08__release-v9.11 (43 stories)

| Role | Count | Share |
|------|-------|-------|
| QA & Testing Owner | 6 | 14.0% |
| Infrastructure & Operations Owner | 4 | 9.3% |
| Backend Engineering Patterns Owner | 3 | 7.0% |
| Head of Engineering; API Contracts & Documentation Owner | 3 | 7.0% |
| API Contracts & Documentation Owner | 3 | 7.0% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 2 | 4.7% |
| Metrics Definitions & Analytics Owner | 2 | 4.7% |
| Backend Engineering Patterns Owner; AI Compliance & Governance Officer | 1 | 2.3% |
| AI Compliance & Governance Officer; Infrastructure & Operations Owner | 1 | 2.3% |
| AI Compliance & Governance Officer; Data Model & Domain Schema Owner | 1 | 2.3% |
| AI Compliance & Governance Officer | 1 | 2.3% |
| Head of Engineering | 1 | 2.3% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 2.3% |
| Frontend Specifications & UX Documentation Owner | 1 | 2.3% |
| Strategy Rules & System Intent Owner; Head of Engineering | 1 | 2.3% |
| Financial Reporting & Records Owner; Data Model & Domain Schema Owner | 1 | 2.3% |
| Data Model & Domain Schema Owner; Infrastructure & Operations Owner | 1 | 2.3% |
| Head of Specs Team | 1 | 2.3% |
| Head of Specs Team; Metrics Definitions & Analytics Owner | 1 | 2.3% |
| Head of Specs Team; Strategy Rules & System Intent Owner | 1 | 2.3% |
| Director of Quality; QA & Testing Owner | 1 | 2.3% |
| Financial Reporting & Records Owner | 1 | 2.3% |
| Financial Reporting & Records Owner; Strategy Rules & System Intent Owner; Head of UX & Design | 1 | 2.3% |
| Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner | 1 | 2.3% |
| Head of UX & Design | 1 | 2.3% |
| Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | 1 | 2.3% |
| Data Model & Domain Schema Owner | 1 | 2.3% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| QA & Testing Owner | 6.50 | 15.1% |
| API Contracts & Documentation Owner | 5.00 | 11.6% |
| Infrastructure & Operations Owner | 5.00 | 11.6% |
| Backend Engineering Patterns Owner | 3.50 | 8.1% |
| Head of Engineering | 3.50 | 8.1% |
| Data Model & Domain Schema Owner | 3.00 | 7.0% |
| Frontend Specifications & UX Documentation Owner | 3.00 | 7.0% |
| Metrics Definitions & Analytics Owner | 3.00 | 7.0% |
| AI Compliance & Governance Officer | 2.50 | 5.8% |
| Head of UX & Design | 2.33 | 5.4% |
| Head of Specs Team | 2.00 | 4.7% |
| Financial Reporting & Records Owner | 1.83 | 4.3% |
| Strategy Rules & System Intent Owner | 1.33 | 3.1% |
| Director of Quality | 0.50 | 1.2% |

### 2026-10-12__release-v9.12 (48 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Engineering; Strategy Rules & System Intent Owner | 5 | 10.4% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 4 | 8.3% |
| Infrastructure & Operations Owner | 4 | 8.3% |
| Director of Quality; QA & Testing Owner | 3 | 6.2% |
| Data Model & Domain Schema Owner | 2 | 4.2% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 2 | 4.2% |
| Backend Engineering Patterns Owner; AI Compliance & Governance Officer | 1 | 2.1% |
| PMO Lead; Head of Specs Team | 1 | 2.1% |
| Head of Specs Team; Head of Engineering | 1 | 2.1% |
| Head of Engineering; Head of Specs Team | 1 | 2.1% |
| Metrics Definitions & Analytics Owner; Head of Specs Team | 1 | 2.1% |
| Head of Specs Team; Product Owner | 1 | 2.1% |
| Director of HR; PMO Lead | 1 | 2.1% |
| QA & Testing Owner; PMO Lead | 1 | 2.1% |
| QA & Testing Owner | 1 | 2.1% |
| QA Lead | 1 | 2.1% |
| API Contracts & Documentation Owner | 1 | 2.1% |
| Head of Specs Team; Frontend Specifications & UX Documentation Owner | 1 | 2.1% |
| Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner | 1 | 2.1% |
| Strategy Rules & System Intent Owner; Head of Specs Team | 1 | 2.1% |
| Head of Engineering; Financial Reporting & Records Owner | 1 | 2.1% |
| Head of Engineering | 1 | 2.1% |
| Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | 1 | 2.1% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | 1 | 2.1% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 1 | 2.1% |
| Head of Specs Team; Frontend Specifications & UX Documentation Owner; Director of HR | 1 | 2.1% |
| Head of UX & Design; Product Owner | 1 | 2.1% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 1 | 2.1% |
| Frontend Specifications & UX Documentation Owner | 1 | 2.1% |
| Infrastructure & Operations Owner; Backend Engineering Patterns Owner | 1 | 2.1% |
| Cybersecurity & Trust Lead | 1 | 2.1% |
| Cybersecurity & Trust Lead; Product Owner | 1 | 2.1% |
| Infrastructure & Operations Owner; Head of Engineering | 1 | 2.1% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 1 | 2.1% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 6.83 | 14.2% |
| Infrastructure & Operations Owner | 5.50 | 11.5% |
| Frontend Specifications & UX Documentation Owner | 4.17 | 8.7% |
| Head of Specs Team | 3.83 | 8.0% |
| Backend Engineering Patterns Owner | 3.50 | 7.3% |
| Data Model & Domain Schema Owner | 3.00 | 6.2% |
| QA & Testing Owner | 3.00 | 6.2% |
| Strategy Rules & System Intent Owner | 3.00 | 6.2% |
| AI Compliance & Governance Officer | 2.50 | 5.2% |
| Cybersecurity & Trust Lead | 1.50 | 3.1% |
| Director of Quality | 1.50 | 3.1% |
| Head of UX & Design | 1.50 | 3.1% |
| PMO Lead | 1.50 | 3.1% |
| Product Owner | 1.50 | 3.1% |
| API Contracts & Documentation Owner | 1.33 | 2.8% |
| Metrics Definitions & Analytics Owner | 1.00 | 2.1% |
| QA Lead | 1.00 | 2.1% |
| Director of HR | 0.83 | 1.7% |
| FinOps & Resource Architect | 0.50 | 1.0% |
| Financial Reporting & Records Owner | 0.50 | 1.0% |

### 2026-10-16__release-v9.13 (40 stories)

| Role | Count | Share |
|------|-------|-------|
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 5 | 12.5% |
| Strategy Rules & System Intent Owner | 3 | 7.5% |
| QA & Testing Owner | 3 | 7.5% |
| Head of Engineering; Head of UX & Design | 2 | 5.0% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 2 | 5.0% |
| Director of Quality; QA & Testing Owner | 2 | 5.0% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 2 | 5.0% |
| Infrastructure & Operations Owner | 2 | 5.0% |
| Head of Specs Team; PMO Lead | 2 | 5.0% |
| Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner | 1 | 2.5% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 2.5% |
| Backend Engineering Patterns Owner; Head of UX & Design | 1 | 2.5% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | 1 | 2.5% |
| Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner | 1 | 2.5% |
| API Contracts & Documentation Owner; Backend Engineering Patterns Owner | 1 | 2.5% |
| Backend Engineering Patterns Owner | 1 | 2.5% |
| Metrics Definitions & Analytics Owner; Head of Engineering | 1 | 2.5% |
| Metrics Definitions & Analytics Owner | 1 | 2.5% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 2.5% |
| Head of Engineering; Data Model & Domain Schema Owner | 1 | 2.5% |
| Director of Quality; API Contracts & Documentation Owner | 1 | 2.5% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 1 | 2.5% |
| FinOps & Resource Architect; Head of Engineering | 1 | 2.5% |
| Head of Engineering | 1 | 2.5% |
| Data Model & Domain Schema Owner; Head of Specs Team | 1 | 2.5% |
| PMO Lead | 1 | 2.5% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Backend Engineering Patterns Owner | 5.50 | 13.8% |
| Head of Engineering | 4.50 | 11.2% |
| QA & Testing Owner | 4.00 | 10.0% |
| Strategy Rules & System Intent Owner | 4.00 | 10.0% |
| Infrastructure & Operations Owner | 3.50 | 8.8% |
| AI Compliance & Governance Officer | 2.50 | 6.2% |
| Head of UX & Design | 2.50 | 6.2% |
| FinOps & Resource Architect | 2.00 | 5.0% |
| Frontend Specifications & UX Documentation Owner | 2.00 | 5.0% |
| Metrics Definitions & Analytics Owner | 2.00 | 5.0% |
| PMO Lead | 2.00 | 5.0% |
| Data Model & Domain Schema Owner | 1.50 | 3.8% |
| Director of Quality | 1.50 | 3.8% |
| Head of Specs Team | 1.50 | 3.8% |
| API Contracts & Documentation Owner | 1.00 | 2.5% |

### 2026-10-29__release-v9.14 (53 stories)

| Role | Count | Share |
|------|-------|-------|
| QA & Testing Owner | 6 | 11.3% |
| Backend Engineering Patterns Owner | 5 | 9.4% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 4 | 7.5% |
| Backend Engineering Patterns Owner; Head of UX & Design | 3 | 5.7% |
| Frontend Specifications & UX Documentation Owner | 3 | 5.7% |
| Infrastructure & Operations Owner; Head of Engineering | 2 | 3.8% |
| Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner | 2 | 3.8% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 2 | 3.8% |
| Financial Reporting & Records Owner; Frontend Specifications & UX Documentation Owner | 2 | 3.8% |
| Head of Specs Team; PMO Lead | 2 | 3.8% |
| Metrics Definitions & Analytics Owner | 2 | 3.8% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner; Head of UX & Design | 1 | 1.9% |
| Infrastructure & Operations Owner; Backend Engineering Patterns Owner | 1 | 1.9% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 1 | 1.9% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | 1 | 1.9% |
| Backend Engineering Patterns Owner; API Contracts & Documentation Owner | 1 | 1.9% |
| Data Model & Domain Schema Owner | 1 | 1.9% |
| FinOps & Resource Architect; Backend Engineering Patterns Owner | 1 | 1.9% |
| Infrastructure & Operations Owner | 1 | 1.9% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 1 | 1.9% |
| Backend Engineering Patterns Owner; API Contracts & Documentation Owner; Strategy Rules & System Intent Owner | 1 | 1.9% |
| AI Compliance & Governance Officer; Infrastructure & Operations Owner | 1 | 1.9% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 1.9% |
| Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | 1 | 1.9% |
| API Contracts & Documentation Owner | 1 | 1.9% |
| Strategy Rules & System Intent Owner; Head of Specs Team | 1 | 1.9% |
| PMO Lead; Challenger | 1 | 1.9% |
| Head of Specs Team | 1 | 1.9% |
| Director of Quality; Head of UX & Design | 1 | 1.9% |
| QA & Testing Owner; API Contracts & Documentation Owner | 1 | 1.9% |
| QA & Testing Owner; Backend Engineering Patterns Owner | 1 | 1.9% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Backend Engineering Patterns Owner | 12.67 | 23.9% |
| QA & Testing Owner | 7.00 | 13.2% |
| Frontend Specifications & UX Documentation Owner | 6.50 | 12.3% |
| Infrastructure & Operations Owner | 4.50 | 8.5% |
| API Contracts & Documentation Owner | 2.83 | 5.3% |
| Head of UX & Design | 2.83 | 5.3% |
| AI Compliance & Governance Officer | 2.50 | 4.7% |
| Head of Specs Team | 2.50 | 4.7% |
| Metrics Definitions & Analytics Owner | 2.00 | 3.8% |
| Strategy Rules & System Intent Owner | 1.67 | 3.1% |
| FinOps & Resource Architect | 1.50 | 2.8% |
| Head of Engineering | 1.50 | 2.8% |
| PMO Lead | 1.50 | 2.8% |
| Data Model & Domain Schema Owner | 1.00 | 1.9% |
| Financial Reporting & Records Owner | 1.00 | 1.9% |
| Challenger | 0.50 | 0.9% |
| Cybersecurity & Trust Lead | 0.50 | 0.9% |
| Director of Quality | 0.50 | 0.9% |

### 2026-11-03__release-v9.15 (44 stories)

| Role | Count | Share |
|------|-------|-------|
| Frontend Specifications & UX Documentation Owner | 5 | 11.4% |
| Head of Engineering | 4 | 9.1% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 4 | 9.1% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 3 | 6.8% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 2 | 4.5% |
| Head of Engineering; Strategy Rules & System Intent Owner | 2 | 4.5% |
| Strategy Rules & System Intent Owner | 2 | 4.5% |
| Data Model & Domain Schema Owner | 2 | 4.5% |
| QA & Testing Owner | 2 | 4.5% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 2 | 4.5% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 2.3% |
| Metrics Definitions & Analytics Owner; Frontend Specifications & UX Documentation Owner | 1 | 2.3% |
| Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | 1 | 2.3% |
| Strategy Rules & System Intent Owner; Financial Reporting & Records Owner | 1 | 2.3% |
| Head of Engineering; Financial Reporting & Records Owner | 1 | 2.3% |
| Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner | 1 | 2.3% |
| API Contracts & Documentation Owner | 1 | 2.3% |
| Head of Specs Team; PMO Lead | 1 | 2.3% |
| Director of Quality; Head of Specs Team | 1 | 2.3% |
| QA & Testing Owner; Backend Engineering Patterns Owner | 1 | 2.3% |
| Director of Quality; QA & Testing Owner | 1 | 2.3% |
| PMO Lead | 1 | 2.3% |
| Product Owner | 1 | 2.3% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 1 | 2.3% |
| Infrastructure & Operations Owner | 1 | 2.3% |
| Infrastructure & Operations Owner; Strategy Rules & System Intent Owner | 1 | 2.3% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Frontend Specifications & UX Documentation Owner | 8.50 | 19.3% |
| Head of Engineering | 7.00 | 15.9% |
| Strategy Rules & System Intent Owner | 4.00 | 9.1% |
| Backend Engineering Patterns Owner | 3.00 | 6.8% |
| Data Model & Domain Schema Owner | 3.00 | 6.8% |
| Infrastructure & Operations Owner | 3.00 | 6.8% |
| QA & Testing Owner | 3.00 | 6.8% |
| AI Compliance & Governance Officer | 2.00 | 4.5% |
| Head of UX & Design | 1.50 | 3.4% |
| PMO Lead | 1.50 | 3.4% |
| API Contracts & Documentation Owner | 1.00 | 2.3% |
| Director of Quality | 1.00 | 2.3% |
| FinOps & Resource Architect | 1.00 | 2.3% |
| Financial Reporting & Records Owner | 1.00 | 2.3% |
| Head of Specs Team | 1.00 | 2.3% |
| Metrics Definitions & Analytics Owner | 1.00 | 2.3% |
| Product Owner | 1.00 | 2.3% |
| Cybersecurity & Trust Lead | 0.50 | 1.1% |

### 2026-11-06__release-v9.16 (30 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Engineering | 5 | 16.7% |
| Head of Engineering; Head of UX & Design | 4 | 13.3% |
| Frontend Specifications & UX Documentation Owner | 2 | 6.7% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 2 | 6.7% |
| Infrastructure & Operations Owner | 2 | 6.7% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 2 | 6.7% |
| QA Lead | 2 | 6.7% |
| Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner | 1 | 3.3% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 3.3% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 3.3% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 1 | 3.3% |
| API Contracts & Documentation Owner; Backend Engineering Patterns Owner | 1 | 3.3% |
| Data Model & Domain Schema Owner | 1 | 3.3% |
| QA Lead; Head of Specs Team | 1 | 3.3% |
| Head of UX & Design | 1 | 3.3% |
| Head of Specs Team; PMO Lead | 1 | 3.3% |
| PMO Lead | 1 | 3.3% |
| Base44 Frontend Prompt Owner | 1 | 3.3% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 8.00 | 26.7% |
| Frontend Specifications & UX Documentation Owner | 3.50 | 11.7% |
| Infrastructure & Operations Owner | 3.50 | 11.7% |
| Head of UX & Design | 3.00 | 10.0% |
| QA Lead | 2.50 | 8.3% |
| Backend Engineering Patterns Owner | 1.50 | 5.0% |
| PMO Lead | 1.50 | 5.0% |
| AI Compliance & Governance Officer | 1.00 | 3.3% |
| Base44 Frontend Prompt Owner | 1.00 | 3.3% |
| Cybersecurity & Trust Lead | 1.00 | 3.3% |
| Data Model & Domain Schema Owner | 1.00 | 3.3% |
| Head of Specs Team | 1.00 | 3.3% |
| API Contracts & Documentation Owner | 0.50 | 1.7% |
| FinOps & Resource Architect | 0.50 | 1.7% |
| Strategy Rules & System Intent Owner | 0.50 | 1.7% |

### 2026-11-11__release-v9.17 (20 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of Engineering; Head of UX & Design | 6 | 30.0% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 2 | 10.0% |
| Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner | 2 | 10.0% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 2 | 10.0% |
| Head of Engineering; Head of UX & Design; Metrics Definitions & Analytics Owner | 1 | 5.0% |
| Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | 1 | 5.0% |
| Head of Engineering | 1 | 5.0% |
| Infrastructure & Operations Owner; Head of Engineering | 1 | 5.0% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 1 | 5.0% |
| Head of Engineering; Financial Reporting & Records Owner | 1 | 5.0% |
| Head of Specs Team; PMO Lead | 1 | 5.0% |
| QA & Testing Owner; Data Model & Domain Schema Owner | 1 | 5.0% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 7.33 | 36.7% |
| Head of UX & Design | 3.33 | 16.7% |
| Frontend Specifications & UX Documentation Owner | 3.00 | 15.0% |
| Data Model & Domain Schema Owner | 1.00 | 5.0% |
| Infrastructure & Operations Owner | 1.00 | 5.0% |
| Strategy Rules & System Intent Owner | 1.00 | 5.0% |
| Backend Engineering Patterns Owner | 0.50 | 2.5% |
| FinOps & Resource Architect | 0.50 | 2.5% |
| Financial Reporting & Records Owner | 0.50 | 2.5% |
| Head of Specs Team | 0.50 | 2.5% |
| PMO Lead | 0.50 | 2.5% |
| QA & Testing Owner | 0.50 | 2.5% |
| Metrics Definitions & Analytics Owner | 0.33 | 1.7% |

### 2026-11-18__release-v9.18 (40 stories)

| Role | Count | Share |
|------|-------|-------|
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 5 | 12.5% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 3 | 7.5% |
| Frontend Specifications & UX Documentation Owner | 3 | 7.5% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 3 | 7.5% |
| Head of Engineering | 3 | 7.5% |
| QA & Testing Owner | 2 | 5.0% |
| Head of Specs Team; Head of Engineering | 2 | 5.0% |
| Infrastructure & Operations Owner; Head of Engineering | 2 | 5.0% |
| Cybersecurity & Trust Lead; Product Owner | 1 | 2.5% |
| QA & Testing Owner; Frontend Specifications & UX Documentation Owner | 1 | 2.5% |
| Product Owner; Head of UX & Design | 1 | 2.5% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 2.5% |
| Metrics Definitions & Analytics Owner; API Contracts & Documentation Owner | 1 | 2.5% |
| Product Owner; Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner | 1 | 2.5% |
| Head of Specs Team; Head of UX & Design | 1 | 2.5% |
| QA & Testing Owner; Head of Engineering | 1 | 2.5% |
| Head of Specs Team; QA & Testing Owner | 1 | 2.5% |
| Head of Specs Team | 1 | 2.5% |
| Backend Engineering Patterns Owner; Data Model & Domain Schema Owner; Strategy Rules & System Intent Owner | 1 | 2.5% |
| Head of Engineering; Metrics Definitions & Analytics Owner | 1 | 2.5% |
| Infrastructure & Operations Owner | 1 | 2.5% |
| Infrastructure & Operations Owner; QA & Testing Owner | 1 | 2.5% |
| Director of Quality; Head of Engineering | 1 | 2.5% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 1 | 2.5% |
| AI Compliance & Governance Officer; Product Owner | 1 | 2.5% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Head of Engineering | 9.83 | 24.6% |
| Frontend Specifications & UX Documentation Owner | 9.33 | 23.3% |
| QA & Testing Owner | 4.00 | 10.0% |
| Head of UX & Design | 3.83 | 9.6% |
| Head of Specs Team | 3.00 | 7.5% |
| Infrastructure & Operations Owner | 2.50 | 6.2% |
| Product Owner | 1.83 | 4.6% |
| Metrics Definitions & Analytics Owner | 1.33 | 3.3% |
| AI Compliance & Governance Officer | 1.00 | 2.5% |
| Backend Engineering Patterns Owner | 0.83 | 2.1% |
| Data Model & Domain Schema Owner | 0.67 | 1.7% |
| API Contracts & Documentation Owner | 0.50 | 1.2% |
| Cybersecurity & Trust Lead | 0.50 | 1.2% |
| Director of Quality | 0.50 | 1.2% |
| Strategy Rules & System Intent Owner | 0.33 | 0.8% |

### 2026-12-10__release-v9.19 (42 stories)

| Role | Count | Share |
|------|-------|-------|
| Infrastructure & Operations Owner | 4 | 9.5% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 3 | 7.1% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 2 | 4.8% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 2 | 4.8% |
| QA & Testing Owner; Head of UX & Design | 2 | 4.8% |
| Head of Engineering | 2 | 4.8% |
| Head of Specs Team; PMO Lead | 2 | 4.8% |
| Head of Specs Team | 2 | 4.8% |
| Head of UX & Design; Product Owner | 1 | 2.4% |
| Head of UX & Design; AI Compliance & Governance Officer | 1 | 2.4% |
| Frontend Specifications & UX Documentation Owner | 1 | 2.4% |
| Base44 Frontend Prompt Owner; Head of UX & Design | 1 | 2.4% |
| QA & Testing Owner; Head of Engineering | 1 | 2.4% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 2.4% |
| Head of Engineering; Head of UX & Design | 1 | 2.4% |
| Metrics Definitions & Analytics Owner; Head of Engineering | 1 | 2.4% |
| QA Lead | 1 | 2.4% |
| Backend Engineering Patterns Owner; Data Model & Domain Schema Owner | 1 | 2.4% |
| Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner | 1 | 2.4% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 1 | 2.4% |
| Frontend Specifications & UX Documentation Owner; Backend Engineering Patterns Owner | 1 | 2.4% |
| AI Compliance & Governance Officer; Head of Specs Team | 1 | 2.4% |
| Cybersecurity & Trust Lead; Frontend Specifications & UX Documentation Owner | 1 | 2.4% |
| Backend Engineering Patterns Owner; Infrastructure & Operations Owner | 1 | 2.4% |
| FinOps & Resource Architect; Infrastructure & Operations Owner | 1 | 2.4% |
| Product Owner; Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 2.4% |
| Head of Engineering; QA & Testing Owner | 1 | 2.4% |
| Infrastructure & Operations Owner; QA & Testing Owner | 1 | 2.4% |
| Metrics Definitions & Analytics Owner | 1 | 2.4% |
| Head of Engineering; Infrastructure & Operations Owner | 1 | 2.4% |
| Head of Specs Team; Frontend Specifications & UX Documentation Owner | 1 | 2.4% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Frontend Specifications & UX Documentation Owner | 6.83 | 16.3% |
| Head of Engineering | 6.83 | 16.3% |
| Infrastructure & Operations Owner | 6.00 | 14.3% |
| Head of UX & Design | 5.00 | 11.9% |
| Head of Specs Team | 4.00 | 9.5% |
| Backend Engineering Patterns Owner | 2.50 | 6.0% |
| QA & Testing Owner | 2.50 | 6.0% |
| Metrics Definitions & Analytics Owner | 2.00 | 4.8% |
| AI Compliance & Governance Officer | 1.50 | 3.6% |
| PMO Lead | 1.00 | 2.4% |
| QA Lead | 1.00 | 2.4% |
| Product Owner | 0.83 | 2.0% |
| Base44 Frontend Prompt Owner | 0.50 | 1.2% |
| Cybersecurity & Trust Lead | 0.50 | 1.2% |
| Data Model & Domain Schema Owner | 0.50 | 1.2% |
| FinOps & Resource Architect | 0.50 | 1.2% |

### 2026-12-17__release-v9.20 (36 stories)

| Role | Count | Share |
|------|-------|-------|
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 4 | 11.1% |
| Director of Quality; QA & Testing Owner | 3 | 8.3% |
| Head of Engineering | 2 | 5.6% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 2 | 5.6% |
| Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner | 2 | 5.6% |
| Infrastructure & Operations Owner | 2 | 5.6% |
| Head of Specs Team | 2 | 5.6% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 2.8% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner; Head of UX & Design | 1 | 2.8% |
| Head of UX & Design; Head of Engineering | 1 | 2.8% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 2.8% |
| QA & Testing Owner; Director of Quality | 1 | 2.8% |
| Base44 Frontend Prompt Owner | 1 | 2.8% |
| Cybersecurity & Trust Lead | 1 | 2.8% |
| Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner | 1 | 2.8% |
| Base44 Frontend Prompt Owner; Cybersecurity & Trust Lead | 1 | 2.8% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 1 | 2.8% |
| Infrastructure & Operations Owner; Head of Engineering | 1 | 2.8% |
| Data Model & Domain Schema Owner | 1 | 2.8% |
| Frontend Specifications & UX Documentation Owner | 1 | 2.8% |
| Product Owner; Backend Engineering Patterns Owner | 1 | 2.8% |
| Backend Engineering Patterns Owner | 1 | 2.8% |
| Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner | 1 | 2.8% |
| Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | 1 | 2.8% |
| Metrics Definitions & Analytics Owner | 1 | 2.8% |
| QA Lead | 1 | 2.8% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Backend Engineering Patterns Owner | 4.83 | 13.4% |
| Head of Engineering | 4.33 | 12.0% |
| Infrastructure & Operations Owner | 4.00 | 11.1% |
| Cybersecurity & Trust Lead | 2.83 | 7.9% |
| Frontend Specifications & UX Documentation Owner | 2.83 | 7.9% |
| Metrics Definitions & Analytics Owner | 2.50 | 6.9% |
| AI Compliance & Governance Officer | 2.00 | 5.6% |
| Director of Quality | 2.00 | 5.6% |
| Head of Specs Team | 2.00 | 5.6% |
| QA & Testing Owner | 2.00 | 5.6% |
| Data Model & Domain Schema Owner | 1.83 | 5.1% |
| Base44 Frontend Prompt Owner | 1.50 | 4.2% |
| QA Lead | 1.00 | 2.8% |
| Head of UX & Design | 0.83 | 2.3% |
| API Contracts & Documentation Owner | 0.50 | 1.4% |
| FinOps & Resource Architect | 0.50 | 1.4% |
| Product Owner | 0.50 | 1.4% |

### 2026-12-22__release-v9.21 (90 stories)

| Role | Count | Share |
|------|-------|-------|
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 8 | 8.9% |
| Head of Specs Team | 5 | 5.6% |
| Infrastructure & Operations Owner | 4 | 4.4% |
| Head of Engineering; Backend Engineering Patterns Owner | 3 | 3.3% |
| QA & Testing Owner; Director of Quality | 3 | 3.3% |
| Director of Quality; QA & Testing Owner | 3 | 3.3% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner; API Contracts & Documentation Owner | 2 | 2.2% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 2 | 2.2% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 2 | 2.2% |
| Infrastructure & Operations Owner; QA & Testing Owner | 2 | 2.2% |
| Infrastructure & Operations Owner; Cybersecurity & Trust Lead | 2 | 2.2% |
| Head of Engineering; Head of UX & Design | 2 | 2.2% |
| Metrics Definitions & Analytics Owner | 2 | 2.2% |
| Data Model & Domain Schema Owner; Metrics Definitions & Analytics Owner | 2 | 2.2% |
| Product Owner; Head of Engineering; Backend Engineering Patterns Owner | 1 | 1.1% |
| Head of UX & Design; Metrics Definitions & Analytics Owner | 1 | 1.1% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| Product Owner; Metrics Definitions & Analytics Owner; Strategy Rules & System Intent Owner | 1 | 1.1% |
| Infrastructure & Operations Owner; Head of UX & Design | 1 | 1.1% |
| Base44 Frontend Prompt Owner | 1 | 1.1% |
| Infrastructure & Operations Owner; Head of Engineering | 1 | 1.1% |
| Financial Reporting & Records Owner | 1 | 1.1% |
| Infrastructure & Operations Owner; Backend Engineering Patterns Owner | 1 | 1.1% |
| Data Model & Domain Schema Owner; Infrastructure & Operations Owner | 1 | 1.1% |
| Cybersecurity & Trust Lead | 1 | 1.1% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 1 | 1.1% |
| Cybersecurity & Trust Lead; Data Model & Domain Schema Owner; Backend Engineering Patterns Owner | 1 | 1.1% |
| Cybersecurity & Trust Lead; Backend Engineering Patterns Owner | 1 | 1.1% |
| Cybersecurity & Trust Lead; API Contracts & Documentation Owner | 1 | 1.1% |
| AI Compliance & Governance Officer | 1 | 1.1% |
| Backend Engineering Patterns Owner; QA & Testing Owner | 1 | 1.1% |
| AI Compliance & Governance Officer; QA & Testing Owner | 1 | 1.1% |
| AI Compliance & Governance Officer; Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| AI Compliance & Governance Officer; Infrastructure & Operations Owner | 1 | 1.1% |
| Data Model & Domain Schema Owner; AI Compliance & Governance Officer | 1 | 1.1% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | 1 | 1.1% |
| Product Owner; Strategy Rules & System Intent Owner | 1 | 1.1% |
| Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner | 1 | 1.1% |
| Head of Engineering; Infrastructure & Operations Owner | 1 | 1.1% |
| Director of Quality; API Contracts & Documentation Owner | 1 | 1.1% |
| QA & Testing Owner | 1 | 1.1% |
| QA & Testing Owner; Head of Engineering | 1 | 1.1% |
| QA & Testing Owner; Backend Engineering Patterns Owner | 1 | 1.1% |
| Director of Quality; Infrastructure & Operations Owner | 1 | 1.1% |
| Director of Quality | 1 | 1.1% |
| QA & Testing Owner; Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| Metrics Definitions & Analytics Owner; Data Model & Domain Schema Owner | 1 | 1.1% |
| Data Model & Domain Schema Owner | 1 | 1.1% |
| PMO Lead; Infrastructure & Operations Owner | 1 | 1.1% |
| API Contracts & Documentation Owner; Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| API Contracts & Documentation Owner; AI Compliance & Governance Officer; Metrics Definitions & Analytics Owner | 1 | 1.1% |
| API Contracts & Documentation Owner; Metrics Definitions & Analytics Owner | 1 | 1.1% |
| Frontend Specifications & UX Documentation Owner | 1 | 1.1% |
| PMO Lead | 1 | 1.1% |
| Head of Specs Team; QA & Testing Owner | 1 | 1.1% |
| Head of Specs Team; PMO Lead; FinOps & Resource Architect | 1 | 1.1% |
| Director of Quality; QA Lead | 1 | 1.1% |
| Strategy Rules & System Intent Owner | 1 | 1.1% |
| Director of HR; PMO Lead | 1 | 1.1% |
| Head of Specs Team; PMO Lead | 1 | 1.1% |
| Head of Specs Team; Metrics Definitions & Analytics Owner | 1 | 1.1% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Infrastructure & Operations Owner | 11.50 | 12.8% |
| Backend Engineering Patterns Owner | 9.17 | 10.2% |
| QA & Testing Owner | 8.00 | 8.9% |
| AI Compliance & Governance Officer | 7.33 | 8.1% |
| Head of Specs Team | 6.83 | 7.6% |
| Metrics Definitions & Analytics Owner | 5.67 | 6.3% |
| Director of Quality | 5.50 | 6.1% |
| Frontend Specifications & UX Documentation Owner | 5.17 | 5.7% |
| Head of Engineering | 4.83 | 5.4% |
| Head of UX & Design | 4.17 | 4.6% |
| Cybersecurity & Trust Lead | 3.83 | 4.3% |
| Data Model & Domain Schema Owner | 3.83 | 4.3% |
| API Contracts & Documentation Owner | 3.00 | 3.3% |
| PMO Lead | 2.83 | 3.1% |
| Strategy Rules & System Intent Owner | 2.83 | 3.1% |
| FinOps & Resource Architect | 1.33 | 1.5% |
| Product Owner | 1.17 | 1.3% |
| Base44 Frontend Prompt Owner | 1.00 | 1.1% |
| Financial Reporting & Records Owner | 1.00 | 1.1% |
| Director of HR | 0.50 | 0.6% |
| QA Lead | 0.50 | 0.6% |

### 2026-12-29__release-v9.22 (120 stories)

| Role | Count | Share |
|------|-------|-------|
| QA & Testing Owner | 10 | 8.3% |
| Frontend Specifications & UX Documentation Owner | 8 | 6.7% |
| Head of Specs Team | 8 | 6.7% |
| Head of Engineering | 7 | 5.8% |
| Frontend Specifications & UX Documentation Owner; Head of UX & Design | 7 | 5.8% |
| AI Compliance & Governance Officer; Backend Engineering Patterns Owner | 5 | 4.2% |
| Head of Engineering; Head of UX & Design | 4 | 3.3% |
| Head of Specs Team; PMO Lead | 4 | 3.3% |
| Cybersecurity & Trust Lead | 3 | 2.5% |
| PMO Lead; Head of Specs Team | 3 | 2.5% |
| Strategy Rules & System Intent Owner; Product Owner | 2 | 1.7% |
| Head of UX & Design; Frontend Specifications & UX Documentation Owner | 2 | 1.7% |
| Backend Engineering Patterns Owner | 2 | 1.7% |
| Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner | 2 | 1.7% |
| Head of Engineering; Backend Engineering Patterns Owner | 2 | 1.7% |
| Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner | 2 | 1.7% |
| Infrastructure & Operations Owner | 2 | 1.7% |
| Infrastructure & Operations Owner; Head of Engineering | 2 | 1.7% |
| Cybersecurity & Trust Lead; Infrastructure & Operations Owner | 2 | 1.7% |
| Product Owner | 2 | 1.7% |
| Financial Reporting & Records Owner; Head of UX & Design | 1 | 0.8% |
| Head of UX & Design | 1 | 0.8% |
| Head of Engineering; Frontend Specifications & UX Documentation Owner | 1 | 0.8% |
| Frontend Specifications & UX Documentation Owner; Strategy Rules & System Intent Owner | 1 | 0.8% |
| Product Owner; Financial Reporting & Records Owner; Head of UX & Design | 1 | 0.8% |
| Product Owner; Head of UX & Design | 1 | 0.8% |
| Frontend Specifications & UX Documentation Owner; Product Owner | 1 | 0.8% |
| Head of UX & Design; Head of Specs Team | 1 | 0.8% |
| Frontend Specifications & UX Documentation Owner; Head of Engineering | 1 | 0.8% |
| Head of Engineering; Infrastructure & Operations Owner | 1 | 0.8% |
| Head of Engineering; Director of Quality | 1 | 0.8% |
| Head of Engineering; FinOps & Resource Architect | 1 | 0.8% |
| Financial Reporting & Records Owner; Frontend Specifications & UX Documentation Owner | 1 | 0.8% |
| Strategy Rules & System Intent Owner; Financial Reporting & Records Owner | 1 | 0.8% |
| Head of Engineering; Financial Reporting & Records Owner | 1 | 0.8% |
| Data Model & Domain Schema Owner; Head of Engineering | 1 | 0.8% |
| Head of Engineering; Data Model & Domain Schema Owner | 1 | 0.8% |
| Data Model & Domain Schema Owner | 1 | 0.8% |
| Infrastructure & Operations Owner; FinOps & Resource Architect | 1 | 0.8% |
| Infrastructure & Operations Owner; QA & Testing Owner | 1 | 0.8% |
| Infrastructure & Operations Owner; Director of Quality | 1 | 0.8% |
| QA & Testing Owner; Infrastructure & Operations Owner | 1 | 0.8% |
| Head of Engineering; QA & Testing Owner | 1 | 0.8% |
| Infrastructure & Operations Owner; Cybersecurity & Trust Lead | 1 | 0.8% |
| Cybersecurity & Trust Lead; Director of Quality | 1 | 0.8% |
| Infrastructure & Operations Owner; AI Compliance & Governance Officer | 1 | 0.8% |
| FinOps & Resource Architect; Product Owner | 1 | 0.8% |
| Strategy Rules & System Intent Owner; AI Compliance & Governance Officer | 1 | 0.8% |
| Director of Quality; QA Lead | 1 | 0.8% |
| Data Model & Domain Schema Owner; QA & Testing Owner | 1 | 0.8% |
| QA & Testing Owner; Frontend Specifications & UX Documentation Owner | 1 | 0.8% |
| QA Lead; QA & Testing Owner | 1 | 0.8% |
| Director of Quality | 1 | 0.8% |
| QA & Testing Owner; Head of Specs Team | 1 | 0.8% |
| Director of HR; FinOps & Resource Architect | 1 | 0.8% |
| Head of Specs Team; Director of Quality | 1 | 0.8% |
| QA Lead | 1 | 0.8% |
| Head of Specs Team; Base44 Frontend Prompt Owner | 1 | 0.8% |
| Strategy Rules & System Intent Owner; PMO Lead | 1 | 0.8% |
| Data Model & Domain Schema Owner; Head of Specs Team | 1 | 0.8% |
| Head of Specs Team; Metrics Definitions & Analytics Owner | 1 | 0.8% |

Split-credit (secondary; each story's credit shared equally across its named roles):

| Role | Split Credit | Share |
|------|--------------|-------|
| Frontend Specifications & UX Documentation Owner | 15.50 | 12.9% |
| Head of Engineering | 15.50 | 12.9% |
| Head of Specs Team | 14.50 | 12.1% |
| QA & Testing Owner | 13.50 | 11.2% |
| Head of UX & Design | 9.33 | 7.8% |
| Backend Engineering Patterns Owner | 7.50 | 6.2% |
| Infrastructure & Operations Owner | 7.50 | 6.2% |
| Cybersecurity & Trust Lead | 5.00 | 4.2% |
| Strategy Rules & System Intent Owner | 5.00 | 4.2% |
| Product Owner | 4.83 | 4.0% |
| PMO Lead | 4.00 | 3.3% |
| AI Compliance & Governance Officer | 3.50 | 2.9% |
| Director of Quality | 3.50 | 2.9% |
| Data Model & Domain Schema Owner | 3.00 | 2.5% |
| Financial Reporting & Records Owner | 2.33 | 1.9% |
| FinOps & Resource Architect | 2.00 | 1.7% |
| QA Lead | 2.00 | 1.7% |
| Base44 Frontend Prompt Owner | 0.50 | 0.4% |
| Director of HR | 0.50 | 0.4% |
| Metrics Definitions & Analytics Owner | 0.50 | 0.4% |
