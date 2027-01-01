**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-34 (BLG-FE-324), ST-35 (BLG-FE-332), ST-36 (BLG-FE-341), ST-37 (BLG-FE-344), ST-38 (BLG-FE-346) — EPIC-03

# Decision Record — App Shell, Focus and Motion

Spec impact: `pages/navigation.md` v2.12 (§Route Loading, §Global Command Palette, §Header Name, §Reduced Motion). `design_system.md` changes are made in-story.

## 1. Page errors

*Covers ST-34.*

- `RouteLoadErrorBoundary` already catches a page that cannot be downloaded. It will also catch a page that fails while drawing: "This page hit an error." with a **Reload** button and a "Go to Dashboard" link (`data-testid="route-render-error"`, `role="alert"`). The link is left out on the Dashboard.
- The sidebar stays. The message clears when the route changes. The error is logged to the console with the route.
- The AI chat has its own boundary. If it fails, the page stays and the chat's place reads "The assistant isn't available. Reload the page to try again."

## 2. App name

*Covers ST-35.*

Solid `text-cyan-700 dark:text-cyan-400` replaces the gradient text (5.36:1 on white, 11.16:1 on the dark page). Today's gradient is 1.81:1 to 2.72:1 on white. The icon tile keeps its gradient: it is not text.

## 3. Focus ring

*Covers ST-36.*

The nine shared controls use `FOCUS_RING` (2 px, 2 px offset), as `design_system.md` §Hover & Focus States already requires.

## 4. Reduced motion

*Covers ST-37.*

Under reduced motion, every shared overlay opens and closes at once: `motion-reduce:animate-none`, and `motion-reduce:transition-none` on sheet and toast. Without the setting, durations and easing are unchanged. The heatmap tooltip follows the same rule.

## 5. Where focus goes when an overlay closes

*Covers ST-38.*

| Overlay | Focus returns to |
|---|---|
| Exit Position dialog, cancelled | the row's Exit button |
| Exit Position dialog, exit confirmed | the row if still listed; otherwise the Positions page heading |
| Daily Position Monitor | the "Daily Monitor" button |
| Screener add-to-watchlist panel | the row's "Add to Watchlist" button |
| Ask the AI chat | its open button |
| Command palette, closed without a choice | whatever had focus before it opened |
| Command palette, page chosen | the new page, as for any navigation |

## 6. Pre-approval checks (design gate STEP 2.2)

**Data sources:** none shown; no API field.

**Writers**

| Claim | Found | Holds? | How closed |
|---|---|---|---|
| "One failing component blanks the app" (slice) | `RouteBoundary.js:78` catches only chunk failures and passes other errors on | Yes | ST-34 extends it |
| "Nine primitives use the 1 px ring" | button, input, textarea, select, checkbox, radio-group, slider, toggle, resizable | Yes | ST-36 |

**Worked examples:** no threshold or date rule. Contrast is measured in §2.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Page message | error type | chunk failure / drawing error / none | "This page couldn't load." / "This page hit an error." / page |
| Page message | route | changed / same | cleared / stays |
| Exit focus | position after exit | partial, still listed / closed / request failed | row / page heading / dialog stays open |
| Opener gone | row removed by a refetch | — | page heading, never the body |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `RouteBoundary` | `App.js:33` | Yes |
| `AiChatWidget` | `Signals.js:444`, `Positions.js:479` | Both wrapped |
| App name | `Layout.js:548`, `:716` | Both |
| `animate-in` | 11 files in `components/ui`, `MonthlyHeatmap.js:137` | Yes |
| Fixed `ring-1` outside the primitives | `TradePlan.js:306–1573`, `NotificationsHistory.js:168`, `ProspectiveHeatPanel.js:148`, `ReportViews.js:906` | Not in ST-36's scope; observation for filing |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
