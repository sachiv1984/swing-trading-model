**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-10__release-v9.19
**Stories:** ST-08 (BLG-FE-314), ST-09 (BLG-FE-321), ST-10 (BLG-FE-322) — EPIC-01; ST-13 (BLG-FE-315), ST-15 (BLG-FE-317) — EPIC-02

# Decision Record — Focus Ring, Reduced Motion, One Primary Button, Tabular Numerals, Route Loading and One Toast System

## 1. Scope of this record

Five stories that apply `design_system.md` §Design Direction (v1.28, adopted by DL-089, approved 2026-11-24) to the built app. The direction already sets the intent: one solid primary colour, tabular numerals for every figure, no entrance fades on headings, reduced motion respected everywhere, and one toast system. This record fixes the concrete values the direction leaves open.

ST-08, ST-13 and ST-15 are Design Required under the design gate's §6 motion/timing rule, because they change animation and loading timing.

`design_system.md` is outside this gate's write scope (`docs/specs/frontend/`, not `pages/`). Each story records its rule there in-story (slice scope for ST-08, ST-09 and ST-10), using the values below. Page-level effects (route loading) are in `pages/navigation.md` v2.8.

## 2. Focus ring

**The shared ring:** `focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background`, exported once as `FOCUS_RING` from `src/lib/focusRing.js` and applied to the 16 custom controls listed in BLG-FE-314 (`focus:outline-none` with a border-colour change only).

- **Why 2 px with a 2 px offset:** WCAG 2.2 2.4.13 Focus Appearance (AAA, adopted by the direction) asks for an indicator at least as large as a 2 CSS px perimeter, with 3:1 contrast between the focused and unfocused states. The `button.js` primitive's `ring-1` is 1 px. It stays as it is; only the custom controls change (§2.1).
- **Contrast:** `--ring` is `hsl(0 0% 3.9%)` in light (about 19:1 against the white `app-raised` surface) and `hsl(0 0% 83.1%)` in dark (about 13:1 against slate-950). The offset keeps the ring clear of a control's own border, so the 3:1 holds next to coloured fills too.
- **Rule recorded in `design_system.md`** (ST-08, in-story): "Every focusable control shows `FOCUS_RING` (or the `components/ui` primitive's built-in ring) on keyboard focus. Never `focus:outline-none` without a `focus-visible` ring."

### 2.1 Not changed

`components/ui` primitives keep their built-in ring: the direction says to build on them, and their ring already meets 1.4.11 (v1.4 focus indicator contrast). Raising the primitives to 2 px is a separate change with its own visual-baseline impact. It is not in BLG-FE-314.

## 3. Reduced motion

- **App-wide:** wrap the app root (`App.js`) in `<MotionConfig reducedMotion="user">`. With `prefers-reduced-motion: reduce`, framer-motion skips transform and layout animations in all 17 files that animate, and opacity changes apply at once.
- **CSS motion:** add `motion-reduce:transform-none motion-reduce:transition-none` wherever a class string uses `hover:scale-*` or `transition-transform` (the heatmap cells are the AC case).
- **Kept under reduced motion:** colour and opacity changes needed to show state, such as a hover background or a dialog's backdrop appearing. These are state, not motion.
- **`Positions.js:1182`'s own `matchMedia` check** stays (it controls scroll behaviour, not framer-motion).
- **AC check:** with `emulateMedia({ reducedMotion: 'reduce' })`, page entrance and heatmap hover animations do not run.

## 4. Page headers start visible

**Decision: `PageHeader` has no entrance animation at all.** The direction says "No entrance fades on headings" and "Almost none" for motion. A translate-only entrance would still move the largest element in view on every navigation. Removing it is simpler, and it is the same at rest, so the visual baselines do not change.

- `PageHeader.js`: the `motion.div` becomes a plain `div`, and the framer-motion import goes. Classes, spacing and markup are otherwise unchanged.
- Other page-level `motion.div` containers (sections below the header) keep their fades. They are not the largest paint, and the motion-vs-contrast guideline (`design_system.md` §Accessibility, 500 ms ceiling) still governs them.
- **AC check:** the `h1`'s computed opacity is 1 immediately after navigation.

## 5. One primary button

**Decision: the primary button is the existing `default` variant of `components/ui/button.js` (`bg-primary text-primary-foreground hover:bg-primary/90`).** No new colour token.

- **Why neutral, not a new brand colour:** the direction says "Colour means something or is absent." A coloured primary button would add a sixth meaning to a palette where colour already means positive, negative, warning and the regime states. The neutral solid is the calm instrument-panel look the direction asks for, it needs no new token, and it already passes contrast: light `#171717` fill with `#fafafa` text is about 17:1; dark `#fafafa` fill with `#171717` text is about 17:1.
- **Replace** each of the 23 `bg-gradient-to-*` button class strings (16 files; 2026-12-10 grep in the slice) with `<Button>` and no colour classes, which gives the default variant. Drop the `shadow-lg shadow-violet-500/25` that goes with them. Card surfaces using `bg-gradient-to-*` are `BLG-FE-304`'s and are not touched.
- **Unchanged:** buttons with a semantic fill under §Coloured Button Fills (positive emerald-700, destructive rose-600 or red-600, caution amber-700, neutral slate-800) keep it. A primary button whose action is destructive or positive keeps its semantic fill.
- **Rule recorded in `design_system.md`** §Buttons (ST-09, in-story): "Primary action: `<Button>` default variant. Secondary: `variant="outline"`. Tertiary/inline: `variant="ghost"` or `"link"`. No gradient fills on buttons."
- **AC check:** `grep -rn "bg-gradient-to" src/` returns no button class strings; the visual baselines are regenerated; the contrast scan passes on the touched pages.

## 6. Tabular numerals

- **Where:** every numeric figure in a table cell, card value or summary tile: prices, P&L (£ and %), R, percentages, share counts, ATR and dates shown in tables.
- **How:** add `tabular-nums` to the numeric slots of the shared components: `DataTable` numeric columns, `StatsCard` value, the Dashboard `DashboardCard` value slot, and the Positions, Trade History and Performance cell renderers that bypass them. Prefer the shared component over per-cell classes.
- **Not applied to:** prose sentences that contain a number (alignment does not matter there) and headings.
- **Rule recorded in `design_system.md`** §Typography (ST-10, in-story): "Every figure in a table, card or tile uses `tabular-nums`."
- **AC check:** one numeric cell each on Positions, Dashboard, Performance and Trade History has computed `font-variant-numeric: tabular-nums`.

## 7. Route-level loading

Splitting the bundle by route (`React.lazy` + `Suspense`) creates a new state: the route's code is loading.

- **Fallback:** `RouteFallback`, a page-shell skeleton built from the `components/ui/skeleton.js` primitive. It shows one title bar (`h-8 w-48`), one description line (`h-4 w-80`) and three content blocks (`h-32`). It sits in the content area only: the sidebar and header stay rendered and usable. `role="status"`, `aria-busy="true"`, `aria-label="Loading page"`, `data-testid="route-fallback"`.
- **Navigation between routes:** React Router v7 runs navigations as React transitions, so while the next route's chunk loads, the previous page stays on screen and the `Suspense` fallback is not shown. ST-13 keeps that behaviour; it must not opt out of transitions.
- **Delay before showing: 200 ms, wherever the fallback would show** (first load of a lazy route, including a deep link, or any update not run as a transition). The fallback renders nothing for its first 200 ms; the skeleton appears only if the chunk is still loading after that. This prevents a skeleton flash on fast loads. 200 ms is below the 0.3–0.5 s point at which a wait becomes noticeable.
- **The build checks which case applies** with a Playwright run that throttles chunk requests: on navigation the previous page's `h1` stays until the new `h1` appears; on a deep link the skeleton appears after 200 ms. If the router turns out not to keep the previous page, the 200 ms rule applies to navigations too, and the worked examples below are the spec.
- **Under reduced motion:** the skeleton's pulse animation does not run (`motion-reduce:animate-none`).
- **Chunk load failure** (offline, or a stale deploy removed the chunk): the content area shows "This page couldn't load." with a "Reload" button (`window.location.reload()`), `data-testid="route-load-error"`. The sidebar stays usable.
- **One `Suspense` boundary around the routed content**, not one per route, so the fallback position is always the same.

## 8. One toast system

**Keep `sonner`; remove the Radix toaster.** `sonner` has 15 importing files and is the system `design_system.md` §Toast Notification Timing is written for. The Radix `Toaster` (`components/ui/toaster.js`, `use-toast.js`) has 2 calling files.

| Caller | Today | After |
|--------|-------|-------|
| `src/pages/Notifications.js:117` | `toast({ … })` (Radix) | `toast.success`/`toast.error` from `sonner` by the call's variant: `variant: "destructive"` → `toast.error(msg, { duration: 8000 })`; otherwise `toast.success(msg)` |
| `src/components/performance/ReportViews.js:79`, `:104`, `:751` | `toast({ … })` (Radix) | Same mapping |

- `App.js` mounts only `<SonnerToaster />`. `toaster.js`, `use-toast.js` and `toast.js` are deleted if nothing else imports them.
- Titles and descriptions: a Radix `title` + `description` pair becomes `toast.x(title, { description })`.
- Durations follow §Toast Notification Timing (errors 8 s; ≥ 80 characters at least 6 s).

## 9. Pre-approval checks (design gate STEP 2.2)

### 9.1 Data sources

None in scope: no story here displays a new field. ST-10 changes how existing figures are set, not which figures.

### 9.2 Writers

| Claim | Writers found | Holds? |
|-------|---------------|--------|
| "Only `Notifications.js` and `ReportViews.js` use the Radix toast" | grep `use-toast\|useToast\|components/ui/toast` (2026-12-10): `App.js` (mount), `Notifications.js`, `ReportViews.js`, and the `toaster.js`/`use-toast.js` files themselves | Yes |
| "Only `Positions.js` reads `prefers-reduced-motion`" | grep `MotionConfig\|useReducedMotion\|prefers-reduced-motion`: `Positions.js:1182` only | Yes |
| "`moment` is imported only by `SystemStatus.js`" | BLG-FE-315 Problem; the story re-greps before removing the dependency | Recheck in-story |

### 9.3 Worked examples — route fallback timing (§7)

| Chunk load time | Navigation from another page (transition) | Deep link / first load (fallback shows) |
|-----------------|-------------------------------------------|----------------------------------------|
| 0 ms (already cached) | New page at once | New page at once |
| 150 ms | Previous page for 150 ms, then the new page | Empty content area for 150 ms (sidebar rendered), then the new page; no skeleton |
| exactly 200 ms | Previous page, then the new page | No skeleton: the render wins the tie (`>` 200 ms shows it, not `>=`) |
| 800 ms | Previous page for 800 ms, then the new page | Empty for 200 ms, skeleton for 600 ms, then the new page |
| Never (chunk 404 or offline) | "This page couldn't load." with Reload once the import rejects | Empty for 200 ms, skeleton, then "This page couldn't load." with Reload |

### 9.4 Dependent states

| Rule | Depends on | State | Result |
|------|-----------|-------|--------|
| Skeleton pulse runs | `prefers-reduced-motion` | no preference | pulse runs |
| | | reduce | static skeleton |
| `PageHeader` animation | — | any | none (removed) |
| Focus ring shows | input modality | keyboard (`:focus-visible`) | ring shown |
| | | mouse click | no ring (`:focus-visible` false for pointer on buttons) |

### 9.5 Callers

| Changed | Callers | Covered |
|---------|---------|---------|
| `PageHeader` (animation removed) | every routed page using `PageHeader` (grep in-story); behaviour is identical at rest | §4; visual baselines unchanged |
| `button.js` default variant | unchanged component; new call sites only | §5 |
| Radix `toast` | `Notifications.js:117`, `ReportViews.js:79`, `:104`, `:751` | §8 table |

## 10. Approval

- **Head of UX & Design:** approved 2026-12-10 (agent-mediated, Design Gate Engine). The neutral primary button (§5) is a Head of UX & Design call within the adopted direction. The Product Owner approves it with the gate record.
- **Product Owner:** artefact approval recorded in `claude/cycles/2026-12-10__release-v9.19/design_gate.md`.
