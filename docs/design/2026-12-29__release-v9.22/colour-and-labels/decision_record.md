**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-31 (BLG-FE-267), ST-33 (BLG-UX-10) — EPIC-02

# Decision Record — Month-End Exit Badge and Dashboard Card Label

Spec impact: `pages/signals.md` v0.14 (§Month-End Exit Badge); `pages/dashboard.md` v4.23 (§Heading Outline).

## 1. Measured contrast

| Text | Light | Dark | Needed |
|---|---|---|---|
| Month-End Exit badge, on its own fill over the card | 6.08:1 | 7.44:1 | 4.5:1 |
| Card label, `text-app-fg` (today) | 17.85:1 | 17.79:1 | 4.5:1 |
| Card label, `text-app-muted` (new) | 7.58:1 | 6.94:1 | 4.5:1 |

Calculated from the Tailwind values on a white card and the dark raised surface. The stories confirm with axe in both themes.

## 2. Signals badge

The colours the spec named were never built. The shipped amber "Month-End Exit" badge passes, so it stays and the spec now describes it. The story adds the axe check. The spec's "Stop Exit" badge is removed: no such signal exists.

## 3. Dashboard card label

The label returns to `text-app-muted`. Label and figure have the same colour today, so size alone separates them. At 12 px in capitals the label is meant to be read second. Both colours pass, so this is a hierarchy choice, made by the Head of UX & Design. The story also corrects `design_system.md` rule 5, which names a "sub-label" that does not exist.

## 4. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Badge | Signals; signals with `exit_rebalance` | `GET /signals` | `status` | Yes | — |
| Label | the nine Dashboard cards | static | none | Yes | — |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "`exit_rebalance` is written by the month-end job" | `database.py:5860`; `:1372–1374` keeps it from being overwritten | Yes | — |
| "No `stop_exit` signal exists" | no `stop_exit` status in the constraint (`database.py:5841`) | Yes | Badge removed from the spec |

**Worked examples**

| Surface | Light | Dark |
|---|---|---|
| Badge | amber-800 on amber tint | amber-400 on amber tint |
| Card label | slate-600 | slate-400 |

No threshold or date rule.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Badge | signal status | `exit_rebalance` / other | shown / that status's badge |
| Label | card state | loading, error, empty, ready | same colour in each |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `DashboardCard` label | `DashboardCard.js:43`; nine card components render through it | Yes, all; visual baselines regenerate |
| Badge | `SignalCard.js:77` | No code change |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. ST-31, ST-33: Head of UX & Design, 2026-12-29. Head of Specs Team amends `design_system.md` rule 5 in-story.
