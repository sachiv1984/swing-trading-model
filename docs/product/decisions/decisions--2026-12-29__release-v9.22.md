Owner: Product Owner
Class: Planning Document (Class 4)
Status: Superseded
Release: v9.22
Cycle: 2026-12-29__release-v9.22
Last Updated: 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 4 — Active → Superseded); prior — 2026-12-29 (RISK-01 resolved: the repository stays public, Product Owner decision); prior — 2026-12-29 (created; Release Planning `2026-12-29__release-v9.22` STEP 3)

Superseded by: v9.22 ship — 2026-12-31
Changelog: docs/product/changelog.md#v9.22
Verification report: claude/cycles/2026-12-29__release-v9.22/verification_report.md
Cycle: 2026-12-29__release-v9.22

## Planning Decisions — v9.22

### Scope decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| Fill the doubled band: 55.90 of a 56.00-day ceiling (~48–56 days), this cycle only | Explicit user instruction: "plan release v9.22 use double capacity as v9.21". Read as the same band as v9.21, not doubled again. `workforce_capacity.md` is unchanged. 0.10d is left; the smallest remaining item is 0.15d. | Product Owner (direct user instruction) | 2026-12-29 |
| Plan without the rebalance that v9.21's closure asked for | The closure record and roadmap §1 both ask for `run roadmap` first. Asked in session, the Product Owner answered "Plan without rebalance". This is the fourth of the last six releases planned that way (v9.17, v9.19, v9.20, v9.22). | Product Owner (the user, in session) | 2026-12-29 |
| Seat the P1 and all 14 ready P2 items (14.05d) | §1.4c step 1. Covers all 12 items in v9.21 Carry-Forward #2. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Seat `BLG-OPS-245` (P1) with restated ACs | The item says to re-scope it first, because the repository is public again. It is seated at its own estimate, and the owner's decision is a pre-sprint requirement (RISK-01). | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Clear the gate on `BLG-OPS-243` and seat it | Its whole condition is met: `BLG-SEC-48` shipped at v9.21 ST-26 (PR #2505) with its live checks recorded. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Seat `BLG-GOV-451` and `BLG-QA-300` (step 1a), though both are P3-parked | Their `Source` names a v9.21 closure STEP 8 action and their target is v9.22. Steps 0 to 1d ignore the tier. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| File `BLG-GOV-452` and seat it (step 1d) | v9.21 closure §6 row 10 names the work for v9.22 Release Planning, which cannot write `scripts/`. §1.3a says to file it. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Fill the rest by round-robin: 102 items, 40.70d, 17 passes | Category-balanced and oldest first, from P3-next only. P3-next did not run out. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Leave out 24 ungated items as not ready (11.40d at item estimates) | Each was re-read this run. Four are already met in shipped code. Reasons are in the scope document. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Seat `BLG-TECH-31` and `BLG-FE-285` for their remainders only (0.15d each) | `moment` was removed at v9.19 ST-13. Trade History was themed at v9.17 ST-08. One test is left in each. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Calibrate the whole pool before selection | Six new one-tier raises (+4.00d, all seated): `BLG-BE-255`, `BLG-BE-257`, `BLG-BE-258`, `BLG-OPS-250`, `BLG-AI-51`, `BLG-AI-53`. Six carried raises (+3.05d, five seated). | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Restate ACs on seven items | Listed in the slice header: out-of-date facts, remainders, and exact file names for the named-file rule. | Release Planning Engine (Head of Specs Team role) | 2026-12-29 |
| Keep the repository public; no paid GitHub plan or spending (resolves RISK-01) | The Product Owner's words: "i dont want to pay so it will need to stay public". `BLG-OPS-245` (ST-57) is therefore scoped to a public repository: its paid-plan and spending-limit options are ruled out, and its documents describe a public repository. Sprint Planning applies this to the RISK-01 checklist entry in `cycle_summary.md`. | Product Owner (the user, in session) | 2026-12-29 |

### Sequencing decisions

| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| ST-04 before the other stories that edit `Positions.js`; ST-03 → ST-17 | Splitting the page first keeps later changes small. The lint rule needs a config that loads. | Head of Specs Team | 2026-12-29 |
| ST-08 to ST-10 and ST-11 decided together; ST-09 → ST-13 | They settle one set of grace-view and warning-strip rules. Card 3 counts by that rule. | Head of Specs Team | 2026-12-29 |
| ST-25 → ST-26; ST-21 → ST-22; ST-33 → ST-34 | Spec before build, one form at a time, and the card label token before the colour sweep. | Head of Specs Team | 2026-12-29 |
| ST-38 first in EPIC-03; ST-42 → ST-43 | The timing work gives the baseline. The logging change must settle before the old logger goes. | Head of Specs Team | 2026-12-29 |
| ST-57 → ST-58 → ST-59; ST-65 last in EPIC-04 | The allowance decides how much parallel CI is affordable. The review should time the finished set-up. | Head of Specs Team | 2026-12-29 |
| ST-78 → ST-79; ST-81 → ST-82 | Both chat stories bump `CHAT_PROMPT_VERSION`. The review uses the new check's result. | Head of Specs Team | 2026-12-29 |
| ST-83 → ST-84; ST-54 → ST-91 (cross-EPIC) | IDs settle before the index is rebuilt. The staging protocol reads the planned entry. | Head of Specs Team | 2026-12-29 |
| EPIC-08 in story order, one prompt file at a time: ST-99, ST-101 → ST-102; ST-104 → ST-105; ST-110 → ST-111; ST-115 → ST-116 | Several stories edit the same prompts. Re-read each Change Log's top row before a version bump. | Head of Specs Team | 2026-12-29 |
| ST-65 (EPIC-04) and ST-103, ST-114 (EPIC-08) not in parallel | All three edit `post_ship_closure.md`. Parallel branches could take the same version number (CLAUDE.md §8 step 2a). | Head of Specs Team | 2026-12-29 |

### Accepted risks

None. No escalation was raised this run.

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-29__release-v9.22
