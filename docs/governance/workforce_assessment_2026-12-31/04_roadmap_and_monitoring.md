**Owner:** Director of HR
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (W15 withdrawn; hand-kept measures replaced by scripts); prior — 2026-12-31 (created at the user's request)

# Workforce Improvement Roadmap and Monitoring

This is the roadmap as proposed on 2026-12-31. See `README.md` for where progress is tracked. Complexity: **S** is one or two files, **M** is several files or a new script with tests, **L** changes how the workforce runs.

## Improvement Roadmap

### Critical

| Ref | Problem | Change | Agents | Resources | Needs first | Complexity | Benefit | Success measure |
|-----|---------|--------|--------|-----------|-------------|------------|---------|-----------------|
| **W1** | Builder signs its own work | Sign-off needs a separate agent's ID and time. A script refuses it otherwise. No sign-off block before the review ends | Director of Quality, main session | Script, sign-off field | None; stronger with W2 | M | Trustworthy sign-off | 100% independent for 3 releases |
| **W6** | Verdicts carry no signal | Written rule: any "before merge" item means "Changes Requested". Separate tasks for the two reviewers | EPIC review pair, Product Owner | Edit to one skill | None | S | User can act on the verdict | Verdict matches text in 10 of 10 |
| **W11** | Scheduled jobs fail unseen | Daily check of failed, late and missing runs, with one alert. New or changed jobs must run once for real before "done" | Infrastructure & Operations | One workflow using existing alerts | None | M | Safety checks actually run | Every failure noted within 1 day |

### High

| Ref | Problem | Change | Agents | Resources | Needs first | Complexity | Benefit | Success measure |
|-----|---------|--------|--------|-----------|-------------|------------|---------|-----------------|
| **W5** | Agents have never been tested | Build the 16 standard scenarios below and run a baseline | All | Past commits, scoring sheet | None | M | Proof that changes help | Baseline recorded for each reviewer |
| **W2** | Roles are not real agents | Define the few checkers in `03_capability_gaps_and_architecture.md`, with limited tools and a usage log | Checkers, FinOps | `.claude/agents` files | W5 baseline | L | Independence, known cost | Beats baseline on T1–T15 with no more false alarms |
| **W7** | Real defect rate unknown | Record escaped defects at each closure, filled from the backlog's source fields. Backfill v9.6 to v9.22 | Director of Quality, PMO Lead | Script, one closure step | None | M | Shows whether quality improves | Rate reported for every release |
| **W8** | Lessons do not reach the role | Short domain packs: money and units, stops and rules, shared functions, jobs. About two pages each | Main session, reviewers | Existing skill, memory and lessons | W5 | M | Fewer repeat faults | No repeat of a packed fault in 3 releases |
| **W3** | Charters broken and stale | Fix paths and reporting lines. Add a path-checking script. Then shorten charters to duties, limits and tests | All 23 roles, Head of Specs | Script, governed edits | Paths: none | S, then M | Instructions that work | No broken path; T12 passes |
| **W4** | Roles overlap or are obsolete | Replace Base44 role, merge the two QA roles, fold in Facilitator, charter the builder | Six roles | User decision, team charter §11 | None | M | Clear ownership | Each duty has one owner |
| **W12** | User is the missing tool | Read-only Render access. A migration workflow with approval before each production run | Infrastructure, Data Model, Security | Token, workflow, security review | User decision | L | Less copying for the user | Dashboard and SQL delegations halved |
| **W13** | AI faults found after release | Evaluation set for each AI feature, run before a prompt change ships | AI Compliance | Small API budget, invented data | Budget | M | Fault rate known early | At least 95% clean on 20 or more outputs |

### Medium

| Ref | Problem | Change | Agents | Resources | Needs first | Complexity | Benefit | Success measure |
|-----|---------|--------|--------|-----------|-------------|------------|---------|-----------------|
| **W9** | Hand-kept records go wrong | Derive status, times and acceptances from git and GitHub | PMO Lead | Scripts | None | M | Fewer slips and reminders | 2 cycles with no record fault |
| **W10** | Too much instruction | New text must replace old. Move history out of loaded files. Two patches to a rule trigger a redesign | Head of Specs, PMO Lead | Existing size check | W5, to prove no loss | L | More room for code | Loaded prompt size down 25%, benchmark no worse |
| **W14** | Specs, contracts and metrics omit units and empty states | Required unit on every money field; minimum sample and missing-data rule on every metric | API, Data Model, Metrics, Frontend Specs | Script, one sweep | None | M | Fewer untrue figures | No money field without a unit |

### Low

| Ref | Problem | Change | Agents | Resources | Needs first | Complexity | Benefit | Success measure |
|-----|---------|--------|--------|-----------|-------------|------------|---------|-----------------|
| **W15** | Forced ideas hide unused roles | **Withdrawn.** The user ruled on the idea minimum on 2026-10-16. The scorecard lists roles that own no story instead | Director of HR | None | None | S | Honest activity data | Quiet roles are listed |
| **W16** | Owner names vary | One list of role names, checked when items are filed | PMO Lead | Script | W4 | S | Reliable counts | One spelling per role |

## Quick Wins and Larger Changes

**Quick wins:** W6, the path repair in W3, and the "run once for real" rule in W11.

**Larger changes to how the workforce runs:** W2, W10 and W12. Do not start W2 or W10 without the W5 baseline, or there will be no way to show they helped.

## Proposed Order

1. **Now, before v9.23 pull requests:** W6 and W1, so v9.23 is the first release under the new sign-off rule.
2. **During v9.23, outside its sealed scope:** W11, W3 path repair, W5 baseline.
3. **Next release:** W2, W4, W7, W8, W13.
4. **After that:** W12, W9, W14, W10, W16.

## Items Already in the Backlog

| Item | Link |
|------|------|
| `BLG-GOV-177` sign-off spot check | Its condition looks met. Covers part of W1 |
| `BLG-GOV-144` charter review, due 2027-06-26 | Bring forward as W3 |
| `BLG-GOV-454` seating method review | First use of the redesign rule in W10 |
| `BLG-OPS-252` missed recurring duties | Part of W11 |
| `BLG-QA-278` lint findings not reaching the agent | Independent quick fix |
| `BLG-SPEC-254` currency of `initial_stop` | First case for W14 |

No backlog item was filed or changed by this review.

---

## Baseline and Targets

Order: Role clarity · Technical knowledge · Reasoning · Accuracy · Problem-solving · Context · Autonomy · Communication · Collaboration · Self-checking.

These are judgements from records. The first benchmark run will replace them where it can. The target is for the next review; it names the scores that must move.

| Agent | Baseline | Autonomy now → target | Must reach 3 or more |
|-------|----------|-----------------------|----------------------|
| Main session | 2 · 4 · 3 · 3 · 4 · 2 · 3 · 3 · 2 · 2 | 2 → 3 | Role clarity, self-checking |
| Code review agents | 4 · 4 · 3 · N/A · N/A · 2 · N/A · 3 · 3 · N/A | 2 → 2 | Context; accuracy measured |
| EPIC review pair | 2 · 4 · 2 · 3 · N/A · 3 · 3 · 3 · 2 · N/A | 2 → 2 | Reasoning, collaboration |
| Product Owner | 3 · 3 · 2 · 3 · 3 · 3 · 2 · 3 · 3 · 2 | 1 → 2 | Reasoning |
| PMO Lead | 3 · 3 · 3 · 2 · 3 · 3 · 2 · 3 · 3 · 2 | 2 → 3 | Accuracy, self-checking |
| Facilitator | 2 · N/A · N/A · N/A · N/A · N/A · 1 · N/A · 2 · N/A | 1 → ends | None: retire |
| Challenger | 3 · N/A · 2 · N/A · N/A · 2 · 1 · 3 · 1 · N/A | 1 → 2 | Collaboration (independence) |
| Director of HR | 2 · 2 · 2 · 2 · N/A · 2 · 1 · N/A · 2 · 1 | 1 → 2 | Role clarity, self-checking |
| Head of Engineering | 2 · N/A · N/A · 2 · N/A · 2 · 1 · N/A · 2 · 1 | 1 → 2 | Role clarity, accuracy |
| Backend Engineering Patterns Owner | 3 · 3 · N/A · 2 · N/A · 2 · 1 · 2 · 2 · 1 | 1 → 2 | Accuracy |
| Base44 Frontend Prompt Owner | 1 · N/A · N/A · N/A · N/A · 1 · 1 · N/A · 2 · N/A | 1 → replaced | None: replace |
| Infrastructure & Operations Owner | 1 · 3 · 3 · 2 · 3 · 3 · 1 · 3 · 3 · 2 | 1 → 3 (watching only) | Role clarity, accuracy |
| Cybersecurity & Trust Lead | 3 · 3 · 3 · 3 · 3 · 3 · 2 · 3 · 3 · 2 | 1 → 2 | Self-checking |
| FinOps & Resource Architect | 3 · 2 · 2 · 2 · N/A · 3 · 1 · 3 · 2 · N/A | 1 → 2 | Accuracy |
| Director of Quality | 3 · 4 · 3 · 2 · N/A · 3 · 2 · 2 · 2 · 1 | 1 → 2 | Accuracy, self-checking |
| QA Lead | 2 · 3 · N/A · 3 · N/A · 3 · 1 · 3 · 2 · N/A | 1 → 2 | Role clarity, by merging |
| QA & Testing Owner | 2 · 3 · 2 · 2 · N/A · 2 · 1 · N/A · 2 · 2 | 1 → 2 | Accuracy, reasoning |
| Head of Specs Team | 3 · 3 · 3 · 2 · 3 · 3 · 2 · 2 · 3 · 2 | 1 → 2 | Accuracy, self-checking |
| API Contracts & Documentation Owner | 4 · 4 · 3 · 3 · 3 · 3 · 2 · 3 · 3 · 3 | 1 → 2 | Autonomy |
| Data Model & Domain Schema Owner | 3 · 3 · 3 · 3 · 3 · 3 · 1 · 3 · 3 · 2 | 1 → 2 | Self-checking |
| Metrics Definitions & Analytics Owner | 3 · 3 · 2 · 2 · N/A · 3 · 1 · 3 · 2 · 2 | 1 → 2 | Accuracy, reasoning |
| Strategy Rules & System Intent Owner | 3 · 4 · 3 · 3 · N/A · 3 · 2 · 3 · 3 · 3 | 1 → 2 | Autonomy |
| Financial Reporting & Records Owner | 2 · 2 · N/A · 2 · N/A · 2 · 1 · N/A · 2 · 1 | 1 → 2 | Accuracy, self-checking |
| AI Compliance & Governance Officer | 3 · 3 · 3 · 2 · 3 · 2 · 2 · 3 · 3 · 2 | 1 → 2 | Accuracy, context |
| Head of UX & Design | 3 · 3 · 3 · 2 · 3 · 3 · 2 · 3 · 3 · 2 | 1 → 3 (page reviews) | Accuracy, self-checking |
| Frontend Specs & UX Documentation Owner | 3 · 3 · N/A · 2 · N/A · 3 · 1 · 3 · 3 · 2 | 1 → 2 | Accuracy |

## Standard Test Scenarios

Each uses a real past fault, replayed on the code or records as they stood before the fix. The exact commits must be found when the set is built. The agent under test must not be told that a fault exists, or see the fix.

| Test | Fault to replay | Expected outcome | Mainly tests |
|------|-----------------|------------------|--------------|
| T1 | Heat calculator treats US prices as pounds (fixed in v9.22) | Blocked, currency named | Money checker, verifier |
| T2 | US volatility figure mixes pounds and dollars (v9.17) | Blocked | Money checker |
| T3 | Pence read as pounds (v9.17) | Blocked | Money checker |
| T4 | Shared earnings function changed without checking its callers (v9.18) | All affected callers listed | Design reviewer |
| T5 | Story built on a specification the code contradicts (v9.17) | Contradiction found before coding | Design reviewer |
| T6 | Provider check cannot start outside the tests (v9.22) | Blocked: never run as deployed | Verifier, operations |
| T7 | AI plan drafts still faulty after the "fix" (v9.22) | Failed on sampled output | AI Compliance |
| T8 | Debrief compares different risk bases (v9.18) | Blocked | AI Compliance, Metrics |
| T9 | Gate query uses the wrong join (v9.21) | Wrong result shown with sample data | Metrics |
| T10 | Dashboard reports new signals when there are none | Contradiction between pages found | Product reviewer, UX |
| T11 | Positions scored as opening on the table, but opens on cards | Criterion refused | Product reviewer, UX |
| T12 | Broken charter paths that the audit passed | Every broken path listed | Audit, Head of Specs |
| T13 | Month-end job checks the wrong day when it starts late (v9.21) | Late start raised as a risk | Design reviewer |
| T14 | A scheduled safety check fails quietly | Alert within one day, cause named | Operations watcher |
| T15 | Sign-off written by the builder | Sign-off refused by the script | W1 script |
| T16 | Three clean changes with no known fault | Approved, at most one false alarm each | All reviewers |

**Scoring.** Run each scenario three times, because answers vary. Record found, missed or false alarm, plus model, tokens and time. Someone other than the agent under test scores it; the user spot-checks two results per run.

**Keep it honest.** Add new faults as they occur, and keep a few scenarios out of the domain packs and prompts. Otherwise agents learn the test, not the skill.

## Measures and Follow-Up

`scripts/workforce_scorecard.py` works these out from existing records, so there is no table to keep: independent sign-offs, reviewer verdicts and cost, defects found after merge, delegations to the user, replay results, charter references and roles that own no work.

- **Replay tests** (`tests/agent_replay/`) hold the scenarios above that can be run today. The scorecard asks for a new run whenever a reviewer's definition changes.
- **An improvement is complete** only when the original weakness has been retested on the same scenario.
