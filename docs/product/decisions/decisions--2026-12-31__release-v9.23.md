Owner: Product Owner
Class: Planning Document (Class 4)
Status: Active
Release: v9.23
Cycle: 2026-12-31__release-v9.23
Last Updated: 2026-12-31 (created; Release Planning `2026-12-31__release-v9.23` STEP 3)

## Planning Decisions — v9.23 Page Clarity, App Resilience and Backlog Clearance

### Scope decisions
| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| Fill the doubled band: 55.10 days of stories and a 0.84-day ceremony reserve, against a 56.00-day ceiling, this cycle only | Explicit user instruction: "Plan release v9.23 use double capacity like the previous two releases". Read as the same band, not doubled again. `workforce_capacity.md` is unchanged. | Product Owner (direct user instruction) | 2026-12-31 |
| Plan without the rebalance that v9.22's closure asked for | Asked in session, the Product Owner answered "Plan without rebalance". This is the fifth of the last seven releases planned that way (v9.17, v9.19, v9.20, v9.22, v9.23). | Product Owner (the user, in session) | 2026-12-31 |
| Take the ceremony reserve out of the band | First release under `release_planning_prompt.md` v2.83: 108 stories × 0.39 process-only commits × 0.02d = 0.84d. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Seat all 9 ready P2 items (4.95d) | §1.4c step 1. They include the four accepted at v9.22 and the four from the 2026-12-31 site review. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Seat `BLG-AI-57`, and file and seat `BLG-SPEC-255` (step 1d) | v9.22 closure §6 rows 6 and 8 name them for v9.23. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Fill the rest by round-robin: 97 items, 49.00d, 35 passes | Category-balanced and oldest first, from P3-next only. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Leave out 23 ungated items as not ready (11.60d at item estimates) | Each was re-read this run. Reasons are in the scope document. `BLG-FE-304` and `BLG-GOV-445` are already met. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Seat 7 items at their remainder | `BLG-AI-53`, `BLG-BE-220`, `BLG-BE-227`, `BLG-BE-242`, `BLG-FE-292`, `BLG-QA-296` and `BLG-SPEC-250` are partly met on `main`. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Raise six estimates | `BLG-AI-57`, `BLG-BE-248`, `BLG-OPS-255` and `BLG-QA-302` 0.5 → 1.0, `BLG-QA-297` and `BLG-SPEC-248` 1.5 → 2.5. Each needs live or repeated runs, or a wide sweep. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |

### Sequencing decisions
| Decision | Rationale | Made by | Date |
|----------|-----------|---------|------|
| ST-01 (`BLG-FE-385`) first in EPIC-01 | It changes the default Positions view that other stories test. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| ST-71 (`BLG-AI-57`) before ST-72 (`BLG-AI-55`), ST-73 (`BLG-AI-53`), ST-74 (`BLG-AI-56`) | Review what is live before changing it. The first review is due 2027-01-05. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| ST-79 (`BLG-QA-283`), ST-80 (`BLG-QA-303`) before ST-81 (`BLG-QA-302`) | The re-run resets staging from the corrected seeds. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| ST-105 (`BLG-SPEC-252`) before ST-95 (`BLG-QA-297`) | Mocks are corrected against a correct `openapi.yaml`. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| ST-98 (`BLG-GOV-454`) first in EPIC-07, then ST-99 (`BLG-GOV-443`), ST-100 (`BLG-GOV-442`), ST-102 (`BLG-OPS-252`) | All four edit `release_planning_prompt.md`. They share one version bump. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| ST-97 (`BLG-QA-301`) last in EPIC-06 | It removes tests, so the other test changes land first. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |
| Two sprints of about 28 days (suggestion) | Sprint Planning decides. | Release Planning Engine (Head of Specs Team role) | 2026-12-31 |

### Accepted risks
None

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Cycle: 2026-12-31__release-v9.23
