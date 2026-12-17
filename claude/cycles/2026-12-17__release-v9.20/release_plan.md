Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.20
Cycle: 2026-12-17__release-v9.20
Last Updated: 2026-12-17

# Release Plan — v9.20

## Readiness

Preflight (STEP -1) passed in full. The gate-by-gate record is in `run_manifest.md`. Notable items:
- **§-1.2:** cleared by the planned-release line. `current_roadmap.md` §1 names v9.20 (Product Owner, 2026-12-17), and the §3 Phase 4 programme plan (DL-089) places the access remedy there. v9.19 Carry-Forward #4 asked for `run roadmap` first, and no rebalance has run since the v9.19 closure. Under the v2.77 rule the Product Owner was asked first and confirmed: **proceed without rebalance** (2026-12-17).
- **§-1.6 SLA-breach check:** clear. No root `open_escalations` entry has `disposition: Open`.
- **v9.19 Carry-Forward:**
  - #1 applied: all 15 named P2 items are seated (`BLG-FE-342` by its P2 part).
  - #2: `BLG-GOV-430` is checked at this release's sprint start; `BLG-GOV-433` is not triggered (no rebalance ran).
  - #3: `BLG-QA-229` is not ready and not seated.
  - #4: skip confirmed by the Product Owner, as above.
- **v9.19 closure §6:** rows 4 and 6 are applied by override (`BLG-SPEC-245`; `BLG-FE-277`, `BLG-BE-215`). Row 3 (`BLG-GOV-419`) stays open because no gate was cleared this run.
- **§1.3a:** no date-lapsed gate. 12 gating-item-shipped items, each read, all kept gated (b). No backlog gate edits this run.
- **Not-ready exclusions:** 8 ungated items, 3.90d (`run_manifest.md`). `BLG-FEAT-73` (P1) is gated and still needs a production `trade_plans` count.

No story writes `strategy_rules.md`. Four ACs cite §13 clauses (ST-14, ST-15, ST-18, ST-19). No story is conditional under §1.4b.

## Scope

36 S2-items across 6 EPICs, 27.95 estimated days. Full table: `docs/product/scope/scope--2026-12-17__release-v9.20-access-control-accessibility-correctness.md`. Ready pool, selection method and every disposition: `run_manifest.md` Scope Construction.

## Execution Plan

| EPIC-ID | Scope items | Owner | Key risk | Sequencing constraint |
|---------|-------------|-------|----------|-----------------------|
| EPIC-01 — Accessibility and Phone Layout Fixes (build-and-ship) | S2-01–S2-08 | Head of Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner | RISK-01 | ST-01 → ST-02; ST-01–ST-03 → ST-06 |
| EPIC-02 — Access Control and Credential Hygiene | S2-09–S2-13 | Cybersecurity & Trust Lead; Infrastructure & Operations Owner; Head of Backend Engineering | RISK-02, RISK-03, RISK-05 | ST-09 first; ST-09 → ST-10 → ST-12 |
| EPIC-03 — AI Output and Trade Data Correctness | S2-14–S2-19 | AI Compliance & Governance Officer; Backend Engineering Patterns Owner; Metrics Definitions & Analytics Owner | RISK-03, RISK-04 | ST-14 → ST-17; ST-18 → ST-19 |
| EPIC-04 — Production Operations and Data Records | S2-20–S2-24 | Infrastructure & Operations Owner; FinOps & Resource Architect; Data Model Owner | RISK-03, RISK-06 | ST-21 → ST-23 |
| EPIC-05 — Positions, Trade Plans, Alerts and Exits | S2-25–S2-32 | Head of Backend Engineering; Frontend Specifications & UX Documentation Owner; QA & Testing Owner | RISK-01 | ST-25 → ST-26; ST-28 → ST-31 |
| EPIC-06 — Governance Process and Record Fixes | S2-33–S2-36 | Head of Specs Team; PMO Lead | RISK-05 | ST-33 and ST-13 (EPIC-02) commit in sequence |

**EPIC-01 note:** this EPIC covers:
- the WCAG 2.2 Level A and reflow failures v9.19's journey checks recorded (`BLG-FE-345`, `350`, `351`, `357`);
- the three core-journey forms the Product Owner raised to P2 (`BLG-FE-342`);
- the quarantined journey (`BLG-QA-287`), which gives no PR signal until it is fixed.

**EPIC-02 note:** `BLG-SEC-48` is the last open row of the DL-089 Phase 4 programme plan. When it ships, the plan can be retired at post-ship closure.

**EPIC-05 note:** `BLG-FE-277` and `BLG-BE-215` resolve the two spec deviations whose targets have passed (`DEV-v9.16-ST05-01`, `DEV-EPIC01-ST04-01`; v9.19 closure §6 row 6).

**Build-and-ship share:** 20 frontend and backend build items, 15.00d (54% of effort), against v9.19's 59%. EPIC-01 leads the table (STEP 3 rotation advisory). This release's P2 tier is mostly defects and operations follow-ups.

### Risk Register Summary

| RISK-ID | Relates to | Description | Priority | Mitigation | escalation_ref |
|---------|------------|-------------|----------|------------|----------------|
| RISK-01 | EPIC-01, EPIC-05 | Files edited across stories: `wcag22-journeys.spec.js` (ST-01, ST-02, ST-03, ST-06), `TradeHistoryTable.js` (ST-01, ST-02), `ExitModal` (ST-05, ST-28, ST-31), `TradePlan.js` (ST-05, ST-29), `alerts_service.py` and `NotificationPreferences.js` (ST-25, ST-26). | Medium | In-EPIC orders are fixed in the slice. ST-05's overlaps with ST-28 and ST-29 cross EPICs, so whichever merges second rebases on the first. Merges follow CLAUDE.md §8, including step 2c's backlog integrity check. | null |
| RISK-02 | EPIC-02 | ST-09's access layer can lock out CI, scheduled workflows, health checks and staging Playwright runs if a service path is missed. The provider is set up in the owner's own accounts, which no governed routine can do. | High | Human-Delegation at sprint start. List every workflow that calls the site or API before switching on (AC 2 asks for each, with evidence), and switch on only after the service-token path is tested. The provider choice and the service-path list are made before Sprint Planning seals (`cycle_summary.md` Pre-sprint Planning Required Decisions). | null |
| RISK-03 | EPIC-02, EPIC-03, EPIC-04 | Production and staging steps: ST-09 (live refusal check), ST-11 (RLS reads), ST-14 (six production debriefs), ST-15 AC 3 (real chat answers after release), ST-16 (stored-row recompute), ST-17 (production count), ST-20 (log read and next run), ST-23 (production snapshot run), ST-24 (live drift run). The governed environment has staging access only. Production reads go through the read-only Supabase MCP, with each query shown first. | Medium | Human-Delegation at sprint start (v9.11–v9.19 precedent). ST-16 recomputes only with the owner's dated go-ahead. Post-merge ACs get tracking items at Sprint Planning STEP 6.2. | null |
| RISK-04 | EPIC-03 | Two debrief prompt changes (ST-14, ST-17) and one chat prompt change (ST-15) alter AI output under §13.2's AI-text sentence. A late ruling on form (6) stalls ST-18 and ST-19. | Medium | ST-14 runs before ST-17, each bumping `PROMPT_VERSION`. The v9.19 ST-23 reproduction is re-run before and after. ST-18's ruling is recorded before its code and may cover ST-19. | null |
| RISK-05 | EPIC-02, EPIC-06 | Governance-prompt edits: `execution_prompt.md` (ST-13, ST-33), `roadmap_prompt.md` (ST-34), `qa_evidence_template.md` (ST-35). Each needs the CLAUDE.md §6 bump of `OPERATIONAL_GUIDE.md`. `execution_prompt.md` is already 151,160 bytes, over the single-read cap, and ST-33's AC allows no size baseline raise. | Medium | Commit in sequence, re-reading each Change Log's top row before bumping (§9.1). The pre-commit size budget check runs on each commit; ST-33 offsets any growth. | null |
| RISK-06 | EPIC-04 | ST-20's cause may need a code fix larger than 1.0d. ST-21's plan decision (stay on Render's free plan or not) is a FinOps decision that may change hosting cost. | Low | ST-20's AC allows a documented re-record of §4. ST-21 records the decision with its owner and date; any plan change is a separate item. | null |

## Capacity Check

**Effort Band Lookup (ST-14):** `scored_initiatives.md` holds 0 active initiatives (CPS=N/A), so there are no pre-assigned bands. All figures are inline STEP 4 estimates under `workforce_capacity.md`'s precedence rule.

**STEP 4 calibration check, run on the whole ready pool before selection (v2.63), reading Scope and AC text (v2.71):** +6.50d in all.
- Seven seated raises (+4.00d): ST-09 1.5d → 2.5d; ST-11, ST-14, ST-15, ST-16, ST-17 and ST-20 0.5d → 1.0d.
- ST-24 carries its v9.15 raise.
- ST-03 and ST-21 are held, with their sweep counts named.

| EPIC | Stories | Days |
|------|---------|------|
| EPIC-01 | 8 | 5.75 |
| EPIC-02 | 5 | 4.65 |
| EPIC-03 | 6 | 5.00 |
| EPIC-04 | 5 | 3.65 |
| EPIC-05 | 8 | 5.75 |
| EPIC-06 | 4 | 3.15 |
| **Total** | **36** | **27.95** |

Confirmed capacity band: **~24–28 working days** (`claude/roadmap/workforce_capacity.md`). 27.95 / 28.00 = **99.8% of the band's top edge**. That is within band, at the ceiling, per the explicit "use full capacity" instruction. No story is conditional; firm scope is 27.95d.

```yaml
artifacts.stage4_5_capacity_check: pass
attributes.capacity_feasible: pass
```

No Phasing Recommendation subsection: the outcome is `pass`, not `warn`. The largest story is ST-09 (`BLG-SEC-48`, 2.5d). 20 of 36 stories are under one day, so per-story overhead (branch, review, DoQ) is the main schedule risk.

## Integrity Validation

### 3.5 Local Model Integrity

Each of the 36 S2-items maps to exactly one EPIC:
- S2-01…08 → EPIC-01
- S2-09…13 → EPIC-02
- S2-14…19 → EPIC-03
- S2-20…24 → EPIC-04
- S2-25…32 → EPIC-05
- S2-33…36 → EPIC-06

No item is unmapped or double-mapped. All 6 RISK-IDs declare a `Relates to` EPIC.

The cross-EPIC pairs have no required order: ST-13/ST-33 commit in sequence, and ST-05 with ST-28/ST-29 rebases. The in-EPIC orders contain no cycles:
- ST-01 → ST-02
- ST-01–ST-03 → ST-06
- ST-09 → ST-10 → ST-12
- ST-14 → ST-17
- ST-18 → ST-19
- ST-21 → ST-23
- ST-25 → ST-26
- ST-28 → ST-31

```yaml
artifacts.stage3_5_model_integrity: pass
attributes.plan_executable: true
```

### 5.5 Cross-Stage Integrity

- All 36 S2-IDs map to an EPIC in the Execution Plan table: confirmed.
- The EPIC-IDs in `stage4_backlog_slice.md` and `stage4_issue_manifest.json` (EPIC-01 to EPIC-06) match the Execution Plan: confirmed.
- All RISK-IDs in the EPIC table (RISK-01 to RISK-06) appear in the Risk Register: confirmed.
- ST-01 to ST-36 in the slice match the issue manifest one to one (36 entries, same S2-ID order, same source IDs), and the source set equals the selection output: confirmed by script.
- No orphaned references.

```yaml
artifacts.stage5_5_cross_stage_integrity: pass
attributes.cross_stage_integrity: pass
```

### 5.7 Decision Record Integrity

Not applicable. This session raised no escalations (`artifacts.escalations = not_present`). `decisions--2026-12-17__release-v9.20.md` is present and populated.

```yaml
artifacts.stage5_7_decision_record_integrity: not_applicable
attributes.decisions_validated: not_applicable
```

## Publish Gate Evaluation

All STEP 6 conditions hold:
- This cycle's `open_escalations` is empty.
- There are no deferred escalations or `deferred_execution_blockers` for this cycle.
- `stage4_5_capacity_check` = pass; `stage5_5_cross_stage_integrity` = pass; `stage5_7` = not_applicable.
- `stage1_readiness` and `stage3_5_model_integrity` = pass.
- `plan_structured`, `plan_executable` and `backlog_committed` = true.
- The backlog and roadmap locks are released.

→ `status = Validated`, `publish_eligible = true`.

## Product Owner Sign-off Summary

- **Confirmed in session:** plan without the rebalance v9.19 Carry-Forward #4 asked for (§-1.2, 2026-12-17). This is the third release in four planned without one. A `run roadmap --reason "scheduled"` before v9.21 would set a theme and retire the finished DL-089 plan.
- **Gate edits (informational):** none this run.
- **Overrides to confirm:** `BLG-FE-277` and `BLG-BE-215` (v9.19 closure §6 row 6) and `BLG-SPEC-245` (row 4), 1.15d in all. The standing `BLG-TECH-21` deferral continues.
- **Judgement calls to confirm:**
  - `BLG-FE-342` split: only its three P2 forms are seated (1.5d).
  - Seven P2 items raised for production, staging or live work: `BLG-SEC-48` 1.5d → 2.5d, the other six 0.5d → 1.0d.
  - Excluded as not ready: `BLG-QA-229` (no stamped staging position) and `BLG-OPS-207` (no Render invoice on the free plan). `BLG-GOV-430`'s remainder is a sprint-start check, not sprint work.
- **For `groom backlog`:**
  - Banner `BLG-GOV-419` and archive `BLG-GOV-408`.
  - Remove `BLG-OPS-53`'s scan allow-list entry (review was due 2026-11-22; ST-22 closes the item).
- **For the Product Owner:**
  - `BLG-FEAT-73` (P1) is still due a re-check against production `trade_plans` (fifth run raising it). The read-only Supabase MCP now makes that possible.
  - `BLG-QA-229` can be seated with `BLG-OPS-232` (staging runs the nightly jobs) in a later release.
