**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-22__release-v9.21
**Stories:** ST-10 (BLG-FE-236) — EPIC-01

# Decision Record — Daily Position Monitor Footer With an In-Grace Breach

## 1. Scope of this record

The Monitor footer (`MonitorModal.js:198–204`) reads "All positions healthy" whenever nothing is selected and nothing is suggested. That includes a Monitor that lists a position in grace below its stop ("In grace: stop not enforced", `positions.md` §Monitor Suggestions). This record fixes the footer wording.

Spec impact: `pages/positions.md` v2.37 (§Monitor Suggestions, footer table).

## 2. Footer rule

Let `s` = selected count, `e` = exit suggestions (`getPositionStatus(p).status === "exit"`), and `g` = in-grace breaches (rows whose reason is "In grace: stop not enforced"). First match wins:

| Condition | Footer |
|-----------|--------|
| `s > 0` | "{s} position{s} selected for exit" (unchanged) |
| `e > 0`, `g = 0` | "{e} exit suggestion{s}" (unchanged) |
| `e > 0`, `g > 0` | "{e} exit suggestion{s} · {g} in grace below {its stop \| their stops}" |
| `e = 0`, `g > 0` | "No exits suggested · {g} in grace below {its stop \| their stops}" |
| `e = 0`, `g = 0` | "All positions healthy" (unchanged) |

"its stop" is used when `g = 1` and "their stops" when `g > 1`. The footer keeps its style (`text-sm text-slate-600 dark:text-slate-400`) and gets `data-testid="monitor-footer-status"`. §13: display only; it adds a count of rows already listed.

## 3. Pre-approval checks (design gate STEP 2.2)

**Data sources:** none new; the Monitor's rows come from `GET /positions` via `DailyMonitor.js`.

**Writers**

| Claim | Found | Holds? |
|-------|-------|--------|
| "An in-grace breach is listed as hold with 'In grace: stop not enforced'" | `MonitorModal.js:35–36` | Yes |

**Worked examples** (one surface; the Dashboard has no equivalent line). There is no date rule: grace is the row's `grace_period` flag at load.

| Rows | Footer |
|------|--------|
| 1 healthy | "All positions healthy" |
| 1 in-grace breach | "No exits suggested · 1 in grace below its stop" |
| 2 in-grace breaches | "No exits suggested · 2 in grace below their stops" |
| 1 stop hit, 1 in-grace breach | "1 exit suggestion · 1 in grace below its stop" |
| 2 stop hit, 0 in grace | "2 exit suggestions" |
| 1 in-grace breach, 1 stop hit selected | "1 position selected for exit" |
| In-grace breach that is also risk-off | counted in `e` ("Market risk off"); not in `g` |
| No open positions | Monitor empty state (unchanged); the footer reads "All positions healthy" |

**Dependent states**

| Rule | Depends on | State | Result |
|------|------------|-------|--------|
| `g` count | row reason | "In grace: stop not enforced" / other | counted / not |
| Footer | selection | none / some | per table / selected count |

**Callers:** `MonitorModal.js` only. A collision grep of `tests/e2e` for "All positions healthy" finds `monitor-grace-aware-suggestions.spec.js:77` (SC-MGS-01). That test expects the old text for an in-grace breach and changes to "No exits suggested · 1 in grace below its stop" in ST-10.

## 4. Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-22. Wording from the slice's own example. Product Owner: approved at the gate (`design_gate.md`).
