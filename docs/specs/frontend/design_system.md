# design_system.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 1.44
**Last Updated:** 2026-12-30 (ST-94, EPIC-07, v9.22, BLG-QA-267 — the colour token check reads class names with a JS parser); prior — 2026-12-30 (ST-34, EPIC-02, v9.22, BLG-FE-288 — the token sweep covers every shared component); prior — 2026-12-30 (ST-33, EPIC-02, v9.22, BLG-UX-10 — rule 5: the `DashboardCard` label is `app-muted`); prior history retained — see prior entries in version control
**Header remediation note (v6.7 ST-03, shared_standards.md §9):** this document previously had no lifecycle header. Header applied now (version stamped at 1.0, reflecting no prior tracked version history) rather than backfilling an assumed version — content itself is unchanged by this remediation.
**v1.36 (ST-15, EPIC-02, v9.19, BLG-FE-317):** §Accessibility motion-vs-contrast guideline: `PageHeader` has no entrance animation (plain `div`, title at full opacity on first paint); the fades below the header are unchanged. Design source: `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §4.
**v1.44 (ST-94, EPIC-07, v9.22, BLG-QA-267):** §Page Colour Token Sweep names the new check, `src/lib/pageColourTokens.test.js`, which also reads multi-line strings and template literals. No colour or rule change.
**v1.43 (ST-34, EPIC-02, v9.22, BLG-FE-288):** §Page Colour Token Sweep now covers every file in `src/components/`; a light/dark pair whose two values are a token's is written as the token. Two light-theme colours change, both dark-only shades that were too pale on white: the AI Daily Briefing's error text (rose-400 to `app-negative`) and the trailing-stop explainer icon's hover (slate-300 to slate-700).
**v1.42 (ST-33, EPIC-02, v9.22, BLG-UX-10):** §Semantic Colour Tokens rule 5: the `DashboardCard` label is `app-muted`; the "sub-label" it named does not exist.
**v1.41 (ST-05, EPIC-01, v9.22):** §Light-Theme Colour Tokens rule 4 names `bg-orange-700` for filled orange badges.
**v1.40 (ST-76, EPIC-07, v9.21, BLG-SPEC-220):** §Buttons lists "Daily Monitor" as a secondary action.

**v1.39 (ST-05, EPIC-01, v9.20, BLG-FE-342):** §Error Messages 5 drops the Exit dialog, Trade Plan and Trade Entry, which now meet §1–§4 with the shared `ErrorSummary` component.
**v1.38 (ST-03, EPIC-01, v9.20, BLG-FE-350):** §Accessibility gains the chart text alternatives rule: every chart has a name (`title`), a one-sentence summary (`desc`, from `src/lib/chartSummary.js`) and a "Show data" table (`ChartDataToggle`). Head of UX & Design approval 2026-12-17.

**v1.37 (ST-34, EPIC-05, v9.19, BLG-QA-281):** §Semantic Colour Tokens gains a ninth token, `app-card` (white / solid slate-900), for the themed card. It replaces the 22 `bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800` cards (Head of UX & Design ruling 2026-12-14): axe cannot judge text contrast over a gradient, and the loss pill measured 4.49:1 at the slate-800 end. Light theme unchanged except that the `PositionCard` corner glow is removed (ruling 2026-12-15).
**v1.35 (ST-13, EPIC-02, v9.19, BLG-FE-315):** §Toast Notification Timing: one toast system (`sonner`, mounted once in `App.js`); the Radix toaster (`ui/toast.js`, `toaster.js`, `use-toast.js`) is removed. Its four error toasts (Notifications "mark all as read"; Performance PDF and two CSV downloads) now use `toast.error` at 8 s, worded to §Error Messages (Head of UX & Design ruling, the user in session, 2026-12-11). Design source: `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §8.
**v1.34 (EPIC-01 PR review, v9.19, Director of Quality, 2026-12-11):** §Typography: native `input`, `select`, `textarea` and `button` inherit tabular numerals (the browser resets them).
**v1.33 (ST-10, EPIC-01, v9.19, BLG-FE-322):** §Typography gains the tabular-numerals rule, built app-wide on `body` by ruling 2026-12-11; the Design Direction row no longer cites a stale count.
**v1.32 (ST-09, EPIC-01, v9.19, BLG-FE-321):** §Buttons gains the button-variant rule (default variant for primary, no gradient fills, layout classes only) and the selected-state rule (ruling 2026-12-11); the stale "disabled when validation fails" bullet now points to §Disabled States.
**v1.31 (ST-08, EPIC-01, v9.19, BLG-FE-314):** §Hover & Focus States gains the focus appearance rule (`FOCUS_RING`, 2 px ring with 2 px offset, keyboard focus) and the reduced motion rule (MotionConfig with skipAnimations; `motion-reduce` pairs for CSS movement).
**v1.30 (ST-06, EPIC-01, v9.19, BLG-SPEC-240):** new **§Error Messages** under §Error States, adapting the GOV.UK error pattern: inline message with `aria-invalid`/`aria-describedby`, an error summary for multi-field forms, wording rules, when a toast is acceptable, and the list of forms that do not yet meet it. Head of UX & Design approval: see the section.
**v1.29 (ST-01, EPIC-01, v9.19, BLG-UX-16):** §Overview names the product "Momentum Trading Assistant" (Product Owner decision 2026-12-10, `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §2). No design rule changes.
**v1.28 (ST-07, EPIC-02, v9.18, BLG-UX-21):** new **§Design Direction** after §Overview. It records the Phase 4 target-state design direction (visual character, typography, spacing, colour, imagery, components, interaction, motion) adopted in whole by DL-089 from `docs/ux/site_structure_rereview_2026-11-17.md` §14.5. It is a direction for new and revised work, not a description of what is built today; each gap names the backlog item that closes it. No existing rule in this document changes.
**v1.27 (ST-08, EPIC-03, v9.17, BLG-FE-265):** new **§Page Colour Token Sweep** under §Semantic Colour Tokens. Every page in `src/pages/`, and every component that failed axe `color-contrast` on a routed page in the light theme, now uses the `app-*` tokens or a light/dark pair; bare `text-white` remains only on coloured fills. The three cards that review pass 4 kept dark in both themes (`TradePlans`, `Watchlist`, `Notifications`) and `PositionCard` are now themed, so the `dark`-class rule is no longer used by any page. Rule 5 and review passes 2 and 4 below are updated to match. No token value changes.
**v1.26 (ST-09/ST-10, EPIC-03, v9.16, BLG-FE-264/BLG-FE-223):** §Semantic Colour Tokens and §Input Text Colours are now built, so their "spec ahead of the code" notes are removed. §Semantic Colour Tokens gains the **content fixes** made in ST-09: the design record's §5 rule (light-theme axe findings inside the converted shells on the four AC pages) and the Product Owner's 2026-11-10 ruling extending them to every other shell consumer (Trade History table, Weekly Digest, the nine Dashboard cards), all fixed with explicit pairs or tokens and notes that the `PageHeader` title is now solid `app-fg` text rather than a gradient. No token value changes.
**v1.25 (v9.16 design gate, ST-09/ST-10, BLG-FE-264/BLG-FE-223):** added **§Semantic Colour Tokens** and **§Input Text Colours** under §Theme & Colors. There are eight `app-*` tokens built from the v1.23 measured pairs, with no new colours, and the placeholder and typed-text pair for inputs. The code is built by ST-09 and ST-10 (design source `docs/design/2026-11-06__release-v9.16/semantic-colour-tokens/decision_record.md`).
**v1.24 (ST-25, EPIC-04, v9.13, BLG-FE-221):** added **§Coloured Button Fills** under §Shared UI Components → Buttons. `cn()` now merges with `tailwind-merge`, so a `<Button>`'s authored colour fill wins over the variant's `bg-primary`; the rule fixes white text and AA rest/hover shades for each fill role. Design source: `docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md` §2.
**v1.23 (ST-23, EPIC-03, v9.12, BLG-FE-200):** added **§Light-Theme Colour Tokens** under §Theme & Colors. Light mode is a supported theme (Head of UX & Design with the Product Owner, 2026-10-12, resolving RISK-03). The light+dark pairs for card surfaces, nested rows, primary/strong/secondary text, P&L, warning and accent text, with measured contrast and four usage rules. Applied in-story to Reports (Monthly, Tax Year) and Notifications (Preferences, History). Design source: `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md` §3.
**v1.22 (ST-24, EPIC-06, v9.6, BLG-SPEC-144):** added the **Canonical Chart Data Palette** subsection (§Accessibility, immediately after the v1.6 chart contrast checklist) — an 8-colour categorical palette (Okabe–Ito, 2008) documented with its source and CVD-type rationale, giving the existing checklist's "each series colour meets contrast" and "no two adjacent series rely on hue alone" rules a concrete default to check against, where none existed before. Cross-referenced from this document only (spec debt, `BLG-SPEC-144`) — no chart component adopts it in this story; adoption is a UI change requiring its own design-gate pass (noted as a follow-up, not filed as a new backlog item since the existing `BLG-SPEC-144` item itself already covers "spec + adoption is separate").
**v1.21 (ST-05 + ST-06, EPIC-01, v9.6, BLG-FE-181 + BLG-FE-182):** (1) §Data States gains the **Next-action rule** — every user-facing empty state renders exactly one primary next-action link/button (`emptyAction`, or the enclosing `DashboardCard`'s `to` link), with a system-populated-only exclusion; the 20-site audit baseline lives in the design record. (2) §Consistency Rules gains **Number and Currency Formatting** — the canonical money/percentage/R-multiple/missing-value formats (typographic minus `−`, en-GB grouping, 2 dp money, signed P&L, `—` for missing) that the shared formatting helper implements; none existed in any spec before, so the story's "identical negative/decimal conventions" AC had nothing to be measured against. Design sources: `docs/design/2026-09-21__release-v9.6/empty-state-next-action/decision_record.md`, `docs/design/2026-09-21__release-v9.6/number-format-convention/decision_record.md`.
**v1.18 (ST-30, EPIC-04, v9.5, BLG-SPEC-143):** Confirm-and-document re-check of the v9.1 ST-29 empty-state consolidation (§Data States) — swept all 18 page specs currently referencing empty states; confirmed no page re-derives the shared `DataState` mechanism (each supplies page-specific copy following the v1.8 microcopy pattern, which is expected variety, not duplication). Found 5 stray-trailing-period headings; 3 were spec-only staleness (shipped code already matches the no-trailing-period rule, spec corrected: `notifications.md`, `trade_plan.md`, `watchlist.md`) and 2 are genuine shipped-code violations of the v1.8 pattern, filed as `BLG-FE-178`/`BLG-FE-179` rather than fixed inline — this story's design gate scoped it as confirm-and-document only, with any actual copy change requiring its own design-gate pass. No change to this document's own pattern definitions.
**v1.17 (ST-27, EPIC-06, v9.4, BLG-UX-04):** Toast Notification Timing (§Shared UI Components) — completed the non-conforming-screens inventory deferred at v1.15's design gate. Read all 18 real toast-creation call sites across 8 files (17 match a `toast.(success|error|warning|info|message)(` grep; the 18th, `ConfirmationModal.js`'s undo-window toast, uses `toast.custom(...)` and was found by reading the file directly); found 9 non-conforming (8 missing a severity-appropriate `duration` override on `toast.error(...)` calls, 1 carrying an incorrect explicit duration on an info toast). Documentation only — no call-site fix in this cycle, per this story's own AC. **Correction (same-session, agent-mediated review):** the count first recorded here (17 sites, 8 non-conforming across 5 files) undercounted both the `toast.custom` call site and one `Positions.js` error toast; corrected to 18/9/6 after independent re-verification.
**v1.16 (ST-14, EPIC-04, v9.4, BLG-SPEC-137):** added the Currency-Basis Correctness Pattern for US-Market Positions subsection (§Consistency Rules) — names two *opposite* currency-basis failure modes that both hit in the same release (v8.9): `DEV-EPIC01-ST02-01` (Trail Stop tile, `positions.md` — a value was already GBP-converted but displayed with a native-currency label; fixed by surfacing a dedicated native field, not by FX division) and `DEV-v8.9-ST05-02` (R at Risk, `trade_plan.md` — a value needed GBP conversion but had none applied; fixed by dividing by `fx_rate_used`). Documents both failure modes and their distinct fixes, keyed by which one applies, so a third instance is caught before shipping rather than after. No shipped UI change — pure spec debt.
**v1.15 (ST-27, EPIC-06, v9.4, BLG-UX-04):** added the Toast Notification Timing standard (§Shared UI Components → Toast Notification Timing) — severity-based duration table (success/info 4s unchanged, warning 6s, error 8s-or-manual-dismiss, undo-actionable unchanged 5s) plus a message-length floor (≥80 chars → minimum 6s). Classified Design Required under the §6 motion/timing special rule (BLG-FE-131) despite no shipped call-site change this cycle — standard-setting only, full non-conforming-screen inventory deferred to ST-27's own execution-phase deliverable. Design source: `docs/design/2026-09-14__release-v9.4/toast-timing-standard/decision_record.md`.
**v1.14 (ST-13 + ST-22, EPIC-04 + EPIC-05, v9.4, BLG-SPEC-136 + BLG-AI-05):** (1) Motion-vs-contrast guideline — the 4 known non-compliant components (§Accessibility, added v1.12) now carry a target release (v9.5) and per-component remediation approach, closing the "no target release" gap in the AC. (2) New AdvisoryBadge shared component (§Shared UI Components) — extracted from the Dashboard AI Daily Briefing Card's existing "AI Advisory" badge (shipped since v2.5/`BLG-UX-01`, colour-fixed v3.4/`BLG-FE-165`), generalised for reuse by any future AI-generated/advisory-only output surface. No shipped UI change — both entries generalise/extend already-approved decisions. Design sources: `docs/design/2026-09-14__release-v9.4/motion-timing-target-release/decision_record.md`, `docs/design/2026-09-14__release-v9.4/ai-advisory-disclosure-badge/decision_record.md`.
**v1.13 (ST-47, EPIC-05, v9.2, BLG-SPEC-123):** added the Component Prop-Naming Conventions section (bottom of document) — codifies the two valid callback-prop forms (imperative action-request vs. past-tense completion-notification) and the two valid boolean-prop forms (`is`/`has`-prefixed vs. bare-word mirroring an underlying primitive's own prop name), based on a codebase-wide audit that found existing naming already substantially consistent (no component renames required). Frontend Specifications & UX Documentation Owner sign-off recorded in the new section itself.
**v1.12 (ST-05, EPIC-02, v9.2, BLG-SPEC-134):** Accessibility — added the motion-vs-contrast guideline for text-element entrance animations: accepts the transient reduced-contrast window during opacity fade-ins as an intentional trade-off (capped at a 500ms time-to-full-opacity ceiling), and requires automated contrast scans to evaluate the settled post-animation state rather than a mid-transition frame. Confirms the existing `tests/e2e/accessibility-axe-scan.spec.js` `runAxeScan()` fix (originally scoped to the Settings-page `BLG-FE-169` finding) already applies uniformly to the 4 axe-scanned pages (does not by itself confirm the same for every page in the app — see guideline text). Delay-based stagger animations found not yet compliant with the ceiling; follow-up filed as `BLG-SPEC-136`. Design source: `docs/design/2026-09-07__release-v9.2/motion-contrast-guideline-standard/decision_record.md`.
**v1.11 (ST-16, EPIC-03, v8.8, BLG-FE-159):** Modal / Dialog Theming §Known non-compliant instances — removed `PositionEntryModal.js`. Confirmed dead/unreachable code (no live import/mount anywhere in `src/`) and deleted from the codebase rather than converted; no longer applicable to this list either way. Design source: `docs/design/2026-08-14__release-v8.8/position-entry-modal-dead-code-removal/decision_record.md`.
**v1.10 (ST-21, EPIC-07, v8.7, BLG-SPEC-124):** added the `gated` `DataState` variant (§Shared UI Components → Cards → Data States) — a dedicated branch for feature surfaces that exist but are not yet unlocked, evaluated before `loading`/`error`/`empty` (a gated feature never fires its data fetch). `Lock` icon, distinct copy pattern from the `empty` microcopy rule ("<Feature> — Locked" heading, states the gate condition rather than a live progress count), no default CTA (not user-actionable), optional `gatedProgress` subtext. Design source: `docs/design/2026-08-12__release-v8.7/gated-datastate-variant/decision_record.md`.
**v1.9 (ST-07, EPIC-03, v8.6, BLG-FE-150):** added the Modal / Dialog Theming subsection (§Shared UI Components) — confirms dark-only modal styling is unintentional legacy drift, not an intentional design choice; modals should use the shared theme-aware token set (`bg-background`/`text-foreground` or `bg-popover`/`text-popover-foreground`), matching `CommandDialog`'s already-correct reference implementation. Follow-up implementation item filed (`BLG-FE-156`, PMO Lead, 2026-08-11) for the 4 known non-compliant consumers. Design source: `docs/design/2026-08-11__release-v8.6/modal-light-theme-support/decision_record.md`.
**v1.8 (ST-10, EPIC-04, v8.5, BLG-FE-92):** added the empty-state microcopy pattern (§Shared UI Components → Cards → Data States) — heading/body wording and punctuation rules for `DataState`'s `empty` branch. The underlying component/layout mechanism was already consistently applied across the app; the gap was copy-tone consistency only. Design source: `docs/design/2026-08-08__release-v8.5/empty-state-microcopy-pattern/decision_record.md`.
**v1.7 (ST-12 + ST-13 + ST-21, EPIC-03 + EPIC-04, v8.3, BLG-FE-121 + BLG-FE-126 + BLG-SPEC-108):** added three new patterns, all genuinely new (no prior artefact existed for any of them): the `ConfirmationModal` shared component with an optional undo-window variant (§Shared UI Components → Confirmation Modal), a `Skeleton` loading-placeholder primitive and `DataState` `loadingVariant="skeleton"` prop (§Shared UI Components → Data States), and the canonical form-validation error-message pattern — trigger timing, placement, wording, and a corrected light-theme colour token closing a dark-only-token contrast gap found in two shipped instances (§Interaction States → Error States). Design sources: `docs/design/2026-08-05__release-v8.3/shared-confirmation-modal-undo-window/decision_record.md`, `docs/design/2026-08-05__release-v8.3/loading-skeleton-pattern/decision_record.md`, `docs/design/2026-08-05__release-v8.3/form-validation-error-message-pattern/decision_record.md`.
**v1.6 (ST-11, EPIC-11, v7.9, BLG-FE-130):** added a chart colour palette contrast checklist to §Accessibility — the existing WCAG contrast standard (v1.4) covered text and focus indicators but not chart data-ink. Documentation addendum only, no shipped UI change.
**v1.5 (ST-01, EPIC-01, v7.8, BLG-FE-128):** added optional `errorHeading`/`errorBody` props to `DataState` (§Shared UI Components → Cards → Data States) so a context needing a more specific error message (e.g. the What's New panel's "Unable to load release notes") can override the default "Something went wrong" copy without duplicating the shared error UI. Both default to the original strings — existing call sites unaffected. Design source: `docs/design/2026-07-24__release-v7.8/whats-new-panel/ux_spec.md`.
**v1.4 (ST-03 + ST-04, EPIC-03 + EPIC-04, v7.8, BLG-FE-127 + BLG-FE-125):** added the Focus Indicator contrast standard (§Hover & Focus States — ≥3:1 WCAG 1.4.11 threshold, previously unmeasured) for the EPIC-03 notification accessibility audit; and fixed scope/method for the EPIC-04 consolidated dark-mode contrast audit across all Base44-generated pages (§Accessibility). Both are audit-standard-setting entries — the audits themselves run during v7.8 sprint execution, findings recorded in each story's QA evidence. Design sources: `docs/design/2026-07-24__release-v7.8/notification-accessibility-audit/decision_record.md`, `docs/design/2026-07-24__release-v7.8/base44-dark-mode-contrast-audit/decision_record.md`.
**v1.3 (ST-04, EPIC-04, v7.7, BLG-FE-120):** added the `StandingAlert` / `StandingAlertStack` shared primitive (§Shared UI Components → Standing Alert) — a manually-dismissed, in-flow banner distinct from transient `sonner` toasts, for conditions requiring sustained user awareness until acknowledged. Enabler for `BLG-FE-116`'s future live custom-price-alert surfacing (integration point identified, not wired this cycle). Design source: `docs/design/2026-07-21__release-v7.7/standing-alert-component/ux_spec.md`.
**v1.2 (ST-01, EPIC-01, v7.5, BLG-FE-115):** formalised the `DataState` `inline` empty-state variant (§Shared UI Components → Cards → Data States) for compact-list contexts (e.g. the global command palette results list) where even the `compact` icon+heading+body stack is too tall. Generalises the decision approved for the command palette in `docs/design/2026-07-17__release-v7.5/command-palette/ux_spec.md` §2.5 (AC-06, per `docs/specs/blg_fe_115_pre_implementation_readiness_pass.md` §7).
**v1.1 (ST-04, EPIC-03, v7.2, BLG-SPEC-90):** formalised the `DataState` compact empty-state variant (§Shared UI Components → Cards → Data States) and defined primary vs secondary dashboard card treatment (§Shared UI Components → Cards → Card Hierarchy). Both generalise decisions already approved for `DashboardHome.js` in `docs/design/2026-07-15__release-v7.2/dashboard-empty-states/ux_spec.md` (ST-05) and `dashboard-briefing-hierarchy/ux_spec.md` (ST-06) so future cards/pages can reuse the same pattern without re-deriving it.

## Overview
The Design System defines the shared visual language, interaction patterns, and reusable UI elements for Momentum Trading Assistant (the product name, Product Owner decision 2026-12-10; was "the Position Manager Web App"). Its purpose is to ensure consistency, clarity, and accessibility across all pages and components.

---

## Design Direction

**Source:** `docs/ux/site_structure_rereview_2026-11-17.md` §14.5, adopted in whole by the Product Owner in DL-089 (`claude/roadmap/decision_log.md`, roadmap rebalance `2026-11-18__scheduled`) as the brief for Site Structure & Usability Phase 4.

This section sets the direction for every new or revised page and component. It describes where the app is going, not what is built today: where the code does not yet match, the gap is named with the backlog item that closes it. When a rule elsewhere in this document is more specific, that rule applies; when a new rule is written, it should follow this direction.

| Aspect | Direction | Today's gap and tracking item |
|--------|-----------|-------------------------------|
| **Visual character** | A calm instrument panel: neutral surfaces, dense information where decisions are made (tables, the Today list, the trade plan), and quiet everywhere else. A quiet day looks quiet. | The quiet-day Dashboard folds empty cards into one line (`dashboard.md` §3A, BLG-UX-11) |
| **Typography** | Keep the system font stack: no web fonts. One heading scale, used semantically (one `h1` per page, sections in order). **Every figure uses tabular (fixed-width) numerals** (`tabular-nums`), so prices, P&L and R line up in tables and lists. | Heading levels: BLG-FE-313. `tabular-nums` is set app-wide on `body` since v9.19 ST-10 (§Typography).|
| **Spacing** | The existing Tailwind 4 px grid. Tight spacing inside tables and lists, generous spacing between page sections. Spacing shows importance, not decoration. | None |
| **Colour** | **Colour means something or is absent.** Use the semantic tokens only (§Semantic Colour Tokens): positive, negative and warning carry rule states; regime badges keep their text labels. One solid primary colour for primary buttons, in place of the decorative cyan-to-violet gradients. Both themes pass AA contrast; focus appearance meets AAA. | Gradient buttons: BLG-FE-288. Focus and reduced-motion: BLG-FE-314 |
| **Imagery** | No photography or illustration. Charts only where a trend matters (Performance, Risk, Strategy vs backtest), each with a text summary as its alternative. Icons (lucide) are always paired with text; decorative icons are hidden from screen readers. | None new |
| **UI components** | One component per job: one toast system, one dialog (with dialog semantics), one table/card pattern, one status pill set, one error pattern. Build on the shared `components/ui` primitives, which carry focus rings. No clickable `div`s. | BLG-FE-311, BLG-FE-315 |
| **Interaction** | Keyboard-first and direct. Keyboard shortcuts and the command palette stay. Pre-fill everything the system already knows. Show consequences as values change (for example risk in £ and R while the stop is typed). Confirm only irreversible actions. Ask for a one-line reason only where it feeds the journal. | None new |
| **Motion** | Almost none. No entrance fades on headings. Short state transitions only (expand, open a dialog). Respect reduced motion everywhere. Never animate a number that matters. | Heading fades: BLG-FE-317. Reduced motion: BLG-FE-314 |

**Head of UX & Design approval:** approved 2026-11-24 (the user, in session, holding the role; ST-07, EPIC-02, v9.18, `ESC-EXEC-20261124-01`). The same approval covers `navigation.md` v2.5 (the two §14.2 moves).

---

## Theme & Colors

### Theme Modes
- Default theme: **Dark Mode**
- Optional: **Light Mode toggle** available in the header
- Theme preference is persisted locally so the user’s choice is retained on reload

### Color Usage
The original specification does not define hex values, but design intent indicates consistent usage:

- **Profit and loss colors**  
  - Positive values use a green/positive tone  
  - Negative values use a red/negative tone  

- **Status indicators**  
  - GRACE, PROFITABLE, and LOSING badges have distinct colors to differentiate positions  
  - Tags appear as visually distinct colored pills  

- **Error colors**  
  - Inline errors and error banners use a strong, high‑contrast color to remain visible in dark mode

- **Secondary/label text (canonical token, v6.7)**
  - Canonical class pair: `text-slate-600 dark:text-slate-400`
  - Use for all de-emphasised/label text (small `text-xs`/`text-sm` captions, sub-labels, muted values) that is not a status indicator, P&L value, or error
  - Contrast: `text-slate-400` = 5.71:1 vs `bg-slate-800` (dark, PASS); `text-slate-600` = 6.92:1 vs `bg-slate-100` (light, PASS) — both ≥4.5:1 WCAG-AA for normal-size text
  - Do not use a bare (non-`dark:`-paired) `text-slate-400` or `text-slate-500` value — Tailwind's `darkMode: ["class"]` strategy requires an explicit `dark:` variant to differ by theme; a bare class renders identically in both themes and will fail one of them
  - **Exception — elevated/compliance disclaimer text:** surfaces carrying §13 compliance-disclosure weight (e.g. AI Trade Advisor footer, Dashboard Advisory Label) may use a stronger-than-generic value for extra headroom on a compliance-sensitive surface (e.g. `text-slate-700 dark:text-slate-300`); do not collapse an existing elevated instance onto the generic token
  - Icon-only usages (Lucide icon `text-slate-*` classes, WCAG 1.4.11 non-text contrast) are governed separately and are not required to use this token
  - Design source: `docs/design/2026-07-06__release-v6.7/secondary-text-contrast/ux_spec.md` §3, §4, §6 (BLG-FE-87/88/89)

### Light-Theme Colour Tokens (v1.23, ST-23, EPIC-03, v9.12, BLG-FE-200)

Light mode is a supported theme (Head of UX & Design with the Product Owner, 2026-10-12; design source `docs/design/2026-10-12__release-v9.12/light-theme-support/decision_record.md`). The light page background is `bg-slate-100` (`#f1f5f9`) and cards are white. Contrast is measured with the WCAG 2.1 relative-luminance formula. The dark values are the existing ones, unchanged.

| Role | Light | Dark | Light contrast (on white / on slate-100) |
|------|-------|------|------------------------------------------|
| Card surface | `bg-white border-slate-200` | `bg-slate-800/50 border-slate-700/50` | — |
| Nested row surface | `bg-slate-50` | `bg-slate-800/40` | — |
| Primary text (headings, figures) | `text-slate-900` | `text-white` | 17.85 / 16.30 |
| Strong body text | `text-slate-800` | `text-slate-200` | 14.63 / 13.35 |
| Secondary / label text (existing) | `text-slate-600` | `text-slate-400` | 7.58 / 6.92 |
| Positive P&L | `text-emerald-700` | `text-emerald-400` | 5.48 / 5.01 |
| Negative P&L | `text-rose-700` | `text-rose-400` | 6.29 / 5.74 |
| Warning / information text | `text-amber-700` | `text-amber-400` | 5.02 / 4.58 |
| Accent: active tab, link | `text-cyan-700` | `text-cyan-400` | 5.36 / 4.89 |

**Rules:**
1. Every themed surface uses the pair as `light dark:dark`, for example `text-emerald-700 dark:text-emerald-400`. A bare dark value is a defect.
2. The 700-shade colour tokens (emerald, amber, cyan) pass only on white, `slate-50` and `slate-100`. On `slate-200` they measure 4.07–4.45:1 and fail. Measure any other light surface before use.
3. `text-amber-600` fails on white (3.19:1). Use `text-amber-700 dark:text-amber-400`.
4. Filled badges with white text keep a fixed, theme-independent background, for example `bg-amber-700` (5.02:1) or `bg-orange-700` (`#C2410C`, 5.18:1; `bg-orange-600` fails at 3.56:1).

Skeleton placeholders keep their own pair, `bg-slate-300/60 dark:bg-slate-700/60` (§Data States). Verified by the light-theme axe scans of Reports (Monthly, Tax Year) and Notifications (Preferences, History) in `tests/e2e/accessibility-axe-scan.spec.js`, which pass with no `color-contrast` baseline entry.

### Semantic Colour Tokens

*Added v1.25 (v9.16 design gate; ST-09, BLG-FE-264).*

**Design source:** `docs/design/2026-11-06__release-v9.16/semantic-colour-tokens/decision_record.md`

Built in ST-09 (EPIC-03, v9.16).

These are single-class tokens for the nine shell roles. Each maps to a pair already measured in §Light-Theme Colour Tokens, so no new colours are introduced. They are defined as CSS custom properties on `:root` and `.dark` in `src/index.css`, and exposed in `tailwind.config.js` under an `app` namespace. The namespace keeps them apart from shadcn's `--background`, `--card` and `--border`.

| Token | Role | Light | Dark |
|-------|------|-------|------|
| `app-surface` | Page base (`body`) | slate-100 `#f1f5f9` | slate-950 `#020617` |
| `app-raised` | Card and table shell | white `#ffffff` | `rgb(30 41 59 / 0.5)` (slate-800/50) |
| `app-card` | Themed page card (v1.37) | white `#ffffff` | slate-900 `#0f172a`, solid |
| `app-fg` | Primary text and typed input text | slate-900 `#0f172a` | white `#ffffff` |
| `app-muted` | Secondary and label text | slate-600 `#475569` | slate-400 `#94a3b8` |
| `app-line` | Borders and dividers | slate-200 `#e2e8f0` | `rgb(51 65 85 / 0.5)` (slate-700/50) |
| `app-positive` | Positive P&L and status | emerald-700 `#047857` | emerald-400 `#34d399` |
| `app-negative` | Negative P&L and status | rose-700 `#be123c` | rose-400 `#fb7185` |
| `app-warning` | Warning and information text | amber-700 `#b45309` | amber-400 `#fbbf24` |

**Rules:**
1. Use as `bg-app-surface`, `bg-app-raised`, `bg-app-card`, `text-app-fg`, `text-app-muted`, `border-app-line`, `text-app-positive`, `text-app-negative` and `text-app-warning`. A token class themes itself, so it takes no `dark:` partner.
2. Opacity modifiers (`bg-app-raised/70`) are not supported. A surface that needs a different alpha keeps an explicit `light dark:dark` pair.
3. Rule 2 of §Light-Theme Colour Tokens still applies: `app-positive` and `app-warning` pass only on white, slate-50 and slate-100.
4. Filled badges keep their fixed fills (rule 4 above) and are not tokenised.
5. **Converted in ST-09:** `body` (`bg-app-surface text-app-fg`), `DashboardCard` (`bg-app-raised border-app-line`; card label `app-muted`: ST-33, v9.22, Head of UX & Design 2026-12-29, so the label is read after the figure; 7.58:1 light, 6.94:1 dark, against 4.5:1 needed), `DataTable` (container `bg-app-raised border-app-line`; header cells `app-muted`, body cells `app-fg`, dividers `app-line`) and `PageHeader` (title `app-fg`, subtitle `app-muted`). Content inside these shells moved to tokens or pairs in ST-08 (v9.17, `BLG-FE-265`; §Page Colour Token Sweep below). Explicit pairs remain valid where no token covers the role. New code uses the tokens for these eight roles.
6. **`PageHeader` title:** solid `text-app-fg`. The earlier gradient-clipped title (`bg-clip-text text-transparent`) is removed; axe `color-contrast` cannot measure gradient text.
7. **Card surface (v1.37, ST-34, Head of UX & Design ruling 2026-12-14):** a themed page card uses `bg-app-card`, not a dark gradient. axe `color-contrast` cannot judge text over a gradient, so it reports it as incomplete; every text pair on the solid slate-900 measures at least 5.40:1 (the loss pill, rose-400 on rose-500/20). Do not add a new gradient or blurred decorative layer behind text. The `PositionCard` corner glow (a blurred 20% rose/emerald circle) is removed for the same reason (ruling 2026-12-15): it sat over the Exit button (4.34:1 in light). The Exit dialog's cost breakdown panel is solid `dark:bg-slate-800` (was `/50`), so its text is decided when scrolled out of view.
8. **Hover fills** on the converted shells (`DashboardCard`, `DataTable` rows) and the `DataTable` header band keep explicit pairs (`hover:bg-slate-50 dark:hover:bg-slate-800/70`, `bg-slate-50 dark:bg-slate-800/50`), per rule 2.

**Content fixes made in ST-09 (design record §5).** Once the shells turned white in the light theme, the light-theme axe scans found dark-only content inside them on the four AC pages. Each element was fixed with an explicit pair or a token; the shell list was not widened:
- `DataState` empty and error headings: `text-slate-900 dark:text-white`. `DataState` is shared, so this reaches every consumer; consumers inside a container dark in both themes rely on that container's `dark` class (review pass 4, below).
- `WhatsNewCard` (Dashboard): card surface `bg-white dark:bg-slate-800/50 border-slate-200 dark:border-slate-700/50`, heading `text-slate-900 dark:text-white`.
- `GateProgressStrip` (Dashboard): strip `bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800`, track `bg-slate-200 dark:bg-slate-700`, unlocked text `text-emerald-700 dark:text-emerald-400`.
- Market pill on `PositionCard` and the Positions table: `bg-slate-100 dark:bg-slate-800 border-slate-200 dark:border-slate-700`.
- Positions table rows: ticker `text-slate-900 dark:text-white`; price and share cells `text-slate-700 dark:text-slate-300`; stop and P&L cells `text-app-negative`/`text-app-positive`; grace pill text `text-amber-700 dark:text-amber-400`.

**Shell consumers outside the AC pages (Product Owner scope ruling, 2026-11-10).** Before ST-09 the table and card shells were dark in both themes, so dark-only content inside them stayed readable in light. Once they turned white, that content had to be paired too. ST-09 paired the bare dark-only text, fill, border and hover classes in every other consumer, following the §Light-Theme Colour Tokens table: `TradeHistoryTable` (rows, sort headers, expanded journal row and empty state), `PlanVsReality` (filled lifecycle badges keep white text, rule 4), `WeeklyDigest`, and the nine Dashboard cards (`OpenPositionsCard`, `PortfolioHeatCard`, `RecentActivityCard`, `GracePeriodCard`, `ComplianceCard`, `ScreenerHitsCard`, `ExitZoneCard`, `RedFlagsCard`, `EarningsAlertCard`). Regions of the Trade History page outside the table were already dark-only before ST-09 and are tracked by `BLG-FE-285`.

**Review pass 1 fixes (agent-mediated Director of Quality and Head of UX & Design review, 2026-11-10).**
- **Containers around token-coloured inputs (Product Owner ruling, 2026-11-10):** §Input Text Colours puts `text-app-fg` on every input, which is only correct when the input's container follows the theme. The Trade Entry form cards (`bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800`), the Edit Position and Exit modals (`DialogContent` `bg-white dark:bg-slate-900`) and the panels inside the Trade Entry card (`PositionSizingWidget`, `PreEntryValidationPanel`) now carry light/dark pairs. Their input fills are `bg-slate-100 dark:bg-slate-800/50`.
- **Text on a tinted `/15`–`/20` fill:** a 700 shade is only measured on white, slate-50 and slate-100 (rule 2 above). On a tint it can fall below 4.5:1 (amber-700 on amber-500/20 over slate-50 measured 4.15:1). Use the 800 shade in light: `PlanVsReality` adherence badges (emerald/amber/rose-800, 5.85–6.12:1) and the Positions grace pill (amber-800 on amber-500/15 over white, 6.32:1).
- **Review pass 2:** the same tinted-fill rule applied to elements paired in pass 1: `PreEntryValidationPanel` pass/warn/fail badges (emerald/amber/red-800 on `/20` over slate-100, 5.63–5.89:1), cyan tag chips on Trade Entry and the Edit Position modal (cyan-800, 5.59–6.04:1) and the Trade Entry success banner (emerald-800). The `PositionSizingWidget` concentration warning and the Positions table's review-cadence flag move from `text-amber-600` (rule 3 above) to `text-amber-700`. `PositionCard` kept `text-amber-600` while its surface was dark in both themes; ST-08 (v9.17) themed the card, so its review-cadence flag is now `text-amber-700 dark:text-amber-400` too.
- **Review pass 3:** Positions table earnings badges (Today, and near-term within 5 days) on `amber-500/15` inside the now-white table take `text-amber-800 dark:text-amber-400` (6.32:1 on white).
- **Review pass 4 — containers dark in both themes:** a shared component's light value has to hold wherever it renders. `DataState`'s headings became `text-slate-900 dark:text-white` in ST-09, which is right on light surfaces but dark-on-dark inside the three cards that stay dark in both themes (`TradePlans`, `Watchlist`, `Notifications`; about 1.0:1 in light). Rule: **a container that is dark in both themes carries the `dark` class.** Tailwind's class strategy scopes `dark:` variants to descendants of `.dark`, and the `app-*` variables are set on `.dark`, so everything inside resolves to its dark value in light mode too. Those three cards carried it until ST-08 (v9.17, `BLG-FE-265`) themed them (`bg-white dark:bg-gradient-to-br dark:from-slate-900 dark:to-slate-800 border-app-line`) and removed the class; their contents were paired in the same story. The rule still holds for any future container that has to stay dark in both themes.
- **Icon-only buttons in a converted shell** take a 700 light shade (WCAG 1.4.11 non-text 3:1): the Positions table row actions (`text-cyan-700 dark:text-cyan-500/70`, `text-violet-700 dark:text-violet-400`, `text-amber-700 dark:text-amber-400/80`, `text-rose-700 dark:text-rose-400`).

Verified by the light-theme scans in `tests/e2e/accessibility-axe-scan.spec.js` (ST-09), all with no baseline entry: Dashboard (empty and populated), Positions (empty, populated card view and populated table view), Trade Plan, Settings, Weekly Digest, and the Trade History table with a journal row expanded.

### Page Colour Token Sweep

*Added v1.27 (ST-08, EPIC-03, v9.17, BLG-FE-265).*

**Scope (RISK-02, PMO Lead and Product Owner, 2026-11-12):** every file in `src/pages/`, plus any component that fails axe `color-contrast` on a routed page in the light theme. That covered the components rendered by Trade History (its table, summary cards, filters, calendar view and reflection modal: `TradeHistoryTable`, `StatsCard`, `CalendarView`, `TradeReflectionModal`; this meets `BLG-FE-285`), Trade Plan, Signals, Risk Dashboard, Journal and Performance (`analytics/`, `risk/`, `journal/`, `signals/`, `performance/`, `reports/`, `SavedFiltersControl`, `EntryChecklist`), the children of the three newly themed cards (`watchlist/`, `NotificationRow`, `BulkActionToolbar`, `EmptyStateAction`, `DataState`) and `PositionCard`. It also covers the components that render only in a page state reached by an action (PR #2262 review, `BLG-FE-303`): the What-if sizing panel on Trade Plan, the Setup Thesis Digest on Trade Entry, the AI spend trend chart on Settings, the Manage Cash and Daily Monitor modals, and the open Advisor chat, with their shared children (`StatusBadge`, the chat's rating buttons) and the sidebar's Manage Cash balance (no longer faded, rule 5). The remaining components followed in v9.22 (ST-34, `BLG-FE-288`), so the scope is now every file in `src/pages/` and `src/components/`.

**Tokens before pairs (v1.43, ST-34).** In `src/components/`, a pair whose light and dark values are exactly a token's is written as the token: `text-slate-600 dark:text-slate-400` is `text-app-muted`, and likewise `app-fg`, `app-positive`, `app-negative`, `app-warning`, `app-line` and `app-raised`, with their `hover:` and `placeholder:` forms. `ConfirmationModal`, its undo toast and `UserNotRegisteredError` are dark in both themes, so they carry the `dark` class (review pass 4 rule). `bg-white dark:bg-slate-900` stays a pair on dialogs and popovers, because `app-card` names the page card only.

**Mapping.** Dark values are unchanged, apart from bare `text-slate-500`, which moves to `app-muted` (slate-400 in dark, a contrast gain).

| Dark-only class | Replacement |
|-----------------|-------------|
| `text-white` (not on a coloured fill) | `text-app-fg` |
| `text-slate-400`, `text-slate-500`, bare `text-slate-600` | `text-app-muted` |
| `text-slate-300` / `text-slate-200` / `text-slate-100` | `text-slate-700` / `-800` / `-900` paired with the dark value |
| `text-emerald-400`, `text-rose-400`, `text-amber-400` | `text-app-positive`, `text-app-negative`, `text-app-warning` |
| Other 400-shade text (cyan, blue, violet, red, green, orange…) | the 700 shade paired with it, e.g. `text-cyan-700 dark:text-cyan-400` |
| 300-shade text | the 800 shade paired with it |
| `bg-slate-800/50` | `bg-app-raised` |
| `bg-slate-900` / `bg-slate-800` / `bg-slate-700` | `bg-white` / `bg-slate-100` / `bg-slate-200` paired with the dark value; with an alpha, `bg-slate-50` (`-100` for slate-700) |
| `bg-gradient-to-* from-slate-900 to-slate-800` | `bg-white dark:bg-gradient-to-* dark:from-slate-900 dark:to-slate-800` (v1.37: now `bg-app-card`) |
| `border-slate-700/50`, `divide-slate-700/50` | `border-app-line`, `divide-app-line` |
| Other `border-slate-600`–`-800` | `border-slate-200` (`-300` for slate-600) paired with the dark value |
| `hover:` variants of the above | the same light value under `hover:`, paired with `dark:hover:` |

**Rules added in the sweep:**
1. **White text stays on a coloured fill**, whether the fill is in the same class string, a sibling config value (`bg:` key, `cfg.bg`), an inline `style={{ backgroundColor }}` or a parent chip (icons inside a gradient chip, a checkbox's checkmark). Everything else uses `text-app-fg`.
2. **Text on a tinted fill** (`bg-<hue>-500/10` to `/30`) uses the 800 shade in light, never the 700 shade or an `app-*` colour token (review pass 1 rule, applied across the sweep; cyan-700 on cyan-500/20 measured 4.27:1).
3. **Filter pills with white text** use `bg-cyan-700 border-cyan-600` (5.36:1). `bg-cyan-600` measured 3.68:1.
4. Mid-grey solid fills (`bg-slate-500`/`-600`) are theme-neutral and kept; their `hover:` variants are paired.
5. **No opacity fades on readable content.** A whole-row or whole-card fade (`opacity-60`–`-80`) takes text and filled badges below 4.5:1 in the light theme. The state is shown by the status badge instead: abandoned Trade Plans rows (Head of UX & Design and Product Owner ruling, 2026-11-17, `trade_plan.md` v1.29) and Signal cards that are not new (Product Owner ratification 2026-11-17, on the Head of UX & Design recommendation; `signals.md` v0.10 §Resolved Card States). Faded secondary text (`text-white/70`, `text-emerald-400/70`) is replaced with a solid token.
6. **Monthly heatmap tiles** use the §Coloured Button Fills shades (`bg-emerald-800`/`-700`, `bg-slate-600`, `bg-rose-700`/`-800`) under white text, in both themes (`analytics.md` v2.5).

**Checks:** `src/lib/pageColourTokens.test.js` (Jest, in CI on every `src/` change; it replaces `tests/test_page_colour_tokens.py` since v1.44) fails on any bare `text-white` in `src/pages/` or `src/components/` outside a coloured fill (the AC). Across the same files it also fails on an unpaired dark-only class: dark slate surfaces, light slate text, a solid `bg-<hue>-800`–`-950` without white text, and 300/400-shade hue text. In `src/components/` it fails on a pair that has a token (v1.43). It parses each file and reads every string and template literal, across lines. A class glued to an expression (`bg-${x}`) is not read, and a fill on a parent element is listed by file in the test, so it is a static backstop, not the rendered check. `tests/e2e/accessibility-axe-scan.spec.js` scans every routed page, and each of those action-reached states, in the light theme with populated data (fixtures in `tests/e2e/fixtures/routed-pages-populated.js`), with no `color-contrast` baseline entry.

### Input Text Colours

*Added v1.25 (v9.16 design gate; ST-10, BLG-FE-223).*

**Design source:** `docs/design/2026-11-06__release-v9.16/semantic-colour-tokens/decision_record.md` §2.3

Every text, number and search input, and every textarea:

- **Placeholder:** `placeholder:text-slate-600 dark:placeholder:text-slate-400`
- **Typed text:** `text-app-fg`. Built in ST-10 (EPIC-03, v9.16) across the 18 sites the grep check found (8 files); verified by `tests/e2e/input-text-colours.spec.js` (SC-ITC-01..04, contrast measured against the composited background including gradients).
- **Container rule:** `text-app-fg` is only correct inside a container that follows the theme. An input inside a container that is dark in both themes needs that container paired first (see §Semantic Colour Tokens, review pass 1 fixes).
- **Defect pattern:** a bare `dark:text-*` written next to a `placeholder:` class colours the typed text, not the placeholder. `grep -rnE 'placeholder:text-[a-z]+-[0-9]+ +dark:text-' src/` must return nothing.

---

## Typography

No explicit font tokens are defined, but the system consistently uses clear hierarchy across:

- Page titles  
- Section headers  
- Card titles  
- Form labels  
- Data values  

Form labels use consistent patterns such as:
- Title case  
- Required vs optional noted explicitly (e.g., “Exit Note (Optional)”)  
- Inline helper text or character counters where applicable (journal notes)

**Tabular numerals (v1.33, ST-10, EPIC-01, v9.19, BLG-FE-322; decision record `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §6, amended by ruling 2026-12-11):** every figure uses `tabular-nums`, so digits line up down a column and do not shift as values update. Built as one base rule on `body` (`src/index.css`), so every table, card, tile and list gets it with no per-element class. Native `input`, `select`, `textarea` and `button` elements inherit it through a second base rule (`font-variant-numeric: inherit`), because the browser's own control styles reset it (EPIC-01 Director of Quality review, 2026-12-11). **Ruling (2026-12-11, Head of UX & Design, the user):** the record applied it to figures only, excluding prose and headings; the first build added it per element and the code review found about 20 figure tiles it missed, while the shared card and table carriers already passed it to card titles and table headers. App-wide was chosen instead: headings and prose get fixed-width digits too, which changes only digit widths (the "1" widens slightly), not glyph shapes. Do not add `normal-nums` or another `font-variant-numeric` utility to a figure; it would drop the inherited value.

---

## Spacing & Layout Principles

### Global Layout
The UI follows a consistent structure across pages:

- **Header** with navigation links and theme toggle  
- **Footer** with version and support links  
- **Mobile‑first layout**, adapting upward to larger screens  

### Responsive Behavior
The layout adapts at standard breakpoints:

- Tables collapse into card layouts on mobile  
- Sidebar-style navigation condenses into a mobile menu where applicable  
- Modals become full‑screen on smaller devices  
- Forms stack vertically on narrow viewports  

### Page Composition
Common layout elements include:
- Summary cards (Dashboard, Trade History)  
- Tables (Positions, Trade History)  
- Cards with expandable sections (Journal views)  

Consistent spacing ensures readability and clarity between sections.

---

## Shared UI Components

### Buttons
Buttons follow consistent conventions across pages:

- **Primary actions:**  
  “Enter New Position”, “Confirm Exit”, “Save”

- **Secondary actions:**  
  “Edit Note”, “Edit Tags”, “Go to Positions”, “Daily Monitor” (Positions page header, `positions.md` v2.24)

- **Critical/destructive actions:**  
  Exit flows trigger modals with clear confirmation steps

**Button variants (v1.32, ST-09, EPIC-01, v9.19, BLG-FE-321; decision record `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §5):** Primary action: `<Button>` default variant (`bg-primary text-primary-foreground`, about 17:1 in both themes). Secondary: `variant="outline"`. Tertiary/inline: `variant="ghost"` or `"link"`. No gradient fills on buttons. A primary button carries layout classes only (height, width, margin, text size), never a colour, `text-white`, `border-0` or a coloured shadow; `text-white` on the default variant is invisible in the dark theme, where the fill is near-white. Buttons with a semantic fill keep it (§Coloured Button Fills).

**Selected state (v1.32, ST-09; ruling 2026-12-11, Head of UX & Design):** a toggle or segmented button that is on, and the sidebar's active page link, use `bg-secondary text-secondary-foreground` plus a `primary` edge (`border-primary` on bordered toggles, `border border-primary` on ghost icon buttons too, with `FOCUS_RING` so keyboard focus stays distinct from the selected edge, `border-l-primary` on the nav link). The edge carries the state in the light theme, where `bg-secondary` is close to white. Toggles set `aria-pressed`; the nav link sets `aria-current="page"`.

Buttons include:
- Hover states  
- Disabled states only while a request is in flight or an action is unavailable, with the reason shown (§Disabled States; v1.30 §Error Messages)  
- Clear loading/error handling where relevant  

#### Coloured Button Fills

*Added v1.24 (ST-25, EPIC-04, v9.13, BLG-FE-221).*

A `<Button>` given a colour fill through `className` (e.g. `bg-emerald-700`) renders **that fill with `text-white`**. `cn()` (`src/lib/utils.js`) resolves Tailwind conflicts with `tailwind-merge`, so the authored fill replaces the variant's `bg-primary` regardless of CSS order. Do not use `!bg-` to force a fill.

Both the rest and the hover fill must meet **4.5:1** against white text (button labels are normal-size text). A coloured button never relies on the variant's `text-primary-foreground`, which is near-black in the dark theme.

| Role | Rest | Hover |
|------|------|-------|
| Positive action | `bg-emerald-700` (5.48:1) | `hover:bg-emerald-800` (7.68:1) |
| Destructive action | `bg-rose-600` (4.70:1) | `hover:bg-rose-700` (6.29:1) |
| Destructive (red) | `bg-red-600` (4.83:1) | `hover:bg-red-700` (6.47:1) |
| Caution action | `bg-amber-700` (5.02:1) | `hover:bg-amber-800` (7.09:1) |
| Neutral solid | `bg-slate-800` (14.63:1) | `hover:bg-slate-700` (10.35:1) |

Not allowed with white text: `emerald-600` (3.77:1), `rose-500` (3.67:1). Source: `docs/design/2026-10-16__release-v9.13/coloured-button-fills/decision_record.md` §2.

### Tables
Used primarily for Positions and Trade History:

- Columns include values such as ticker, prices, P&L, tags, exit reason  
- Support expandable rows for journals  
- Collapse into cards on mobile  

### Cards
Cards appear across:
- Grid view of positions  
- Journal view (open and closed positions)  
- Expandable rows in trade history  

Cards support:
- Title area (ticker/market)  
- Metrics (P&L, dates)  
- Tag display  
- Expand/collapse interactions  

### Data States

The shared `DataState` component (`src/components/ui/DataState.js`) is the canonical wrapper for API-backed content: `loading` → `error` → `empty` → children, evaluated in that priority order. Full-page and table contexts use the default sizing (`py-16` outer padding, `w-10 h-10` icon).

**Compact variant** — for content living inside a small grid card (e.g. a dashboard status card sharing a row with 2–3 siblings), pass `compact` to shrink the `empty` branch only; `loading` and `error` are unaffected by `compact`:

| Element | Default (`compact=false`) | `compact=true` |
|---------|---------------------------|-----------------|
| Outer padding | `py-16` | `py-4` |
| Icon size | `w-10 h-10` | `w-6 h-6` |
| Gap | `gap-3` | `gap-2` |
| Heading | `text-sm font-semibold` | `text-xs font-semibold` |
| Body | `text-xs` (unchanged) | `text-xs` (unchanged) |

A genuinely empty card (e.g. "no open positions") must render `DataState`'s `empty` branch (icon + heading + body) rather than a bare muted zero/blank line — this applies wherever the underlying value's absence is meaningful (contrast with a card whose zero is itself a valid data point, e.g. "0% portfolio heat", which is not an empty state and should render normally). Card-level `emptyAction` CTAs are optional and should generally be omitted when the card already has a click-through destination (e.g. the whole card links to `/Positions`) — a second CTA competes with that existing affordance. See `docs/design/2026-07-15__release-v7.2/dashboard-empty-states/ux_spec.md` for the worked example this pattern was generalised from.

**Inline variant** — for a compact-list context (e.g. the global command palette's results list, or any other single-line result row list) where even `compact`'s icon+heading+body stack is too tall for the surrounding component, pass `inline` to render `emptyHeading` (or `emptyBody` if no heading is given) alone as a single centered text line, no icon, no gap stack: `text-sm text-slate-600 dark:text-slate-400 text-center py-6`. `loading` and `error` are unaffected by `inline`. First used by the command palette's "No results for '{query}'." state (`src/components/CommandPalette.js`, via `cmdk`'s `CommandEmpty` — see `docs/design/2026-07-17__release-v7.5/command-palette/ux_spec.md` §2.5).

**Custom error copy (v1.5, ST-01, EPIC-01, v7.8, BLG-FE-128)** — pass `errorHeading`/`errorBody` to override the default "Something went wrong" / "Unable to load data. Please try again." text for a context where a more specific message is warranted. Both default to the original strings, so existing call sites render unchanged. First used by the What's New panel's "Unable to load release notes" error state (`src/components/dashboard/home/WhatsNewCard.js`).

**Empty-state microcopy pattern (v1.8, ST-10, EPIC-04, v8.5, BLG-FE-92)** — the `empty` branch's `emptyHeading`/`emptyBody` copy follows a shared wording pattern, distinct from the layout/sizing variants above:

- **Heading:** 2–5 words, sentence case, no trailing period (it's a label, not a sentence). Use `"No <noun>"` / `"No <noun> yet"` for content that accrues over time (notifications, positions, trade plans), or `"Your <noun> is empty"` for content the user actively curates (the watchlist).
- **Body:** exactly one sentence, present tense, states the concrete next action that would populate the view. Ends with a full stop.
- **Icon:** contextual to the content type, per existing call sites.

Design source: `docs/design/2026-08-08__release-v8.5/empty-state-microcopy-pattern/decision_record.md`.

**Next-action rule (v1.21, ST-05, BLG-FE-181)** — the microcopy pattern above puts the next action in the *body text*; this rule additionally requires a clickable route to it. Every user-facing empty state renders **exactly one** primary next-action link or button, labelled `"<Verb> <object>"` (2–4 words, sentence case, no trailing period — e.g. "Run the screener", "Create a trade plan"), leading to the place that would populate the view. It is satisfied by either:

- `DataState`'s `emptyAction` node inside the empty region (page- and section-level empty states); or
- for `DashboardCard` empty states, the enclosing card's `to` link (the whole card is already a `<Link>` when `to` is set — a second inner CTA would compete with it, per the compact-variant note above). A card with no `to` gains one rather than an inner button.

**Exclusion:** an empty state is exempt only when *no user action could populate it* (the view is filled exclusively by the system, e.g. the AI daily briefing, the What's New feed). Exemptions must be recorded with their reason in the audit table — never silently skipped. Design source: `docs/design/2026-09-21__release-v9.6/empty-state-next-action/decision_record.md` (holds the 20-site audit baseline; re-run `grep -rn emptyHeading src` at build time).

**Gated variant (v1.10, ST-21, EPIC-07, v8.7, BLG-SPEC-124)** — for feature surfaces that exist but are not yet unlocked (roadmap-gated features — see `BLG-GOV-303`'s Roadmap Unlock Tracker for the current list), pass `gated`. Evaluated **before** `loading`/`error`/`empty`: `gated → loading → error → empty → children` — a gated feature never fires its underlying data fetch, so there is no loading/error/empty state to reach.

| Element | Spec |
|---------|------|
| Icon | `Lock` (lucide-react), `text-slate-400 dark:text-slate-500` — explicit light+dark pair |
| Sizing | Same default/`compact` tiers as `empty` — `gated` is a content-branch choice, not a new sizing system |
| CTA | None by default — a gated surface is not user-actionable, so `emptyAction` does not apply to `gated` |

Copy is intentionally distinct from the `empty` microcopy pattern (v1.8), so "not unlocked" is never mistaken for "no data yet, add some":

- **Heading:** `"<Feature name> — Locked"` (not `"No <noun>"`).
- **Body:** one sentence, present tense, states the gate *condition* (e.g. `"Unlocks once 20 closed trades are linked to a plan."`) — not a live progress count, which goes stale unless a consumer explicitly wires one.
- **Optional `gatedProgress`:** a muted subtext line (e.g. `"3 of 20"`) for consumers that already have the live count on hand. Omitting it is not a gap.

The gated content region is inert — no hover/focus affordances underneath, same full-region-replacement mechanism as `empty`. Design source: `docs/design/2026-08-12__release-v8.7/gated-datastate-variant/decision_record.md`.

**Skeleton loading variant (v1.7, ST-13, EPIC-03, v8.3, BLG-FE-126)** — pass `loadingVariant="skeleton"` (default remains `"spinner"`, unchanged) plus a `loadingSkeleton` node to render a content-shaped placeholder instead of the centered spinner for card-shaped async regions. Backing primitive: `src/components/ui/Skeleton.js` — a single rounded-rectangle `<div>` with `animate-pulse` (Tailwind default: `2s` ease, infinite), coloured `bg-slate-300/60 dark:bg-slate-700/60` (explicit light+dark pair — no dark-only token). Default card composition: 3 stacked bars (`h-4 w-3/5` title, `h-3 w-full` and `h-3 w-4/5` body lines, `gap-2`) — a starting point, not a mandate; a consumer may compose its own bar arrangement from the `Skeleton` primitive. Not retrofitted to any existing card this cycle — adoption is per-consumer. Design source: `docs/design/2026-08-05__release-v8.3/loading-skeleton-pattern/decision_record.md`.

### Card Hierarchy

Not all cards on a given page carry equal weight. Two treatment tiers apply:

- **Primary / intelligence-section cards** — cards presenting start-of-day or advisory intelligence rather than live position/portfolio status (e.g. a "briefing" section). These should be visually distinguished from the surrounding grid: an enclosing panel with an explicit (light+dark paired) background/border tint, a section label at `text-sm font-semibold` with a leading icon establishing a shared "intelligence section" visual language, distinct from the plain card shell below it. Related sections of this kind should share the same icon-and-label visual language even if their container treatment differs (e.g. one section already has strong inherent contrast via its own background), so a user recognises both as the same category of content at a glance.
- **Secondary / status cards** — cards presenting live, glanceable position/portfolio state (open positions count, heat level, grace period, signal status, recent activity). These use the plain shared card shell (`bg-slate-800/50 border border-slate-700/50`, no enclosing panel, no elevated label treatment) — the neutral default.

Any new background/border/label token introduced for a primary-tier treatment must ship as an explicit light+dark pair from the start, never a bare dark-only class — this project has twice shipped a dark-only-token-on-light-theme contrast defect (`BLG-FE-87/88`, `BLG-FE-95`). See `docs/design/2026-07-15__release-v7.2/dashboard-briefing-hierarchy/ux_spec.md` for the worked example this pattern was generalised from.

### Modal / Dialog Theming (v1.9, ST-07, EPIC-03, v8.6, BLG-FE-150)

Modals/dialogs are **not** an intentional dark-only exception — they follow the same light/dark theme-awareness as every other themed surface in the app. Use the shared `bg-background`/`text-foreground` token pair (or `bg-popover`/`text-popover-foreground` where a popover-elevation surface reads better than the page background) rather than hardcoded `bg-slate-900`/`text-white`.

**Canonical reference implementation:** `CommandDialog` (`src/components/ui/command.js`) — already uses the theme-aware token set correctly.

**Known non-compliant instances (pending their own follow-up implementation item, `BLG-FE-156`, not fixed by this decision alone):** `WatchlistModal.js`, `ExportModal.js`, `WidgetLibrary.js` — found hardcoding `bg-slate-900 ... text-white` unconditionally at the v8.5 dark/light contrast audit (ST-13). Sequencing note: their conversion should not land before `bg-popover`/`text-popover-foreground` are registered in `tailwind.config.js` (this cycle's ST-04/BLG-FE-147), to avoid reproducing the "empty CSS rule" failure mode BLG-FE-147 exists to close. `PositionEntryModal.js` (originally in this list) was found to be dead/unreachable code and removed from the codebase entirely at v8.8 (ST-16, `BLG-FE-159`) rather than converted — no longer applicable here.

Design source: `docs/design/2026-08-11__release-v8.6/modal-light-theme-support/decision_record.md`.

### Confirmation Modal (with optional undo window)

**Component:** `src/components/ui/ConfirmationModal.js` (v1.7, ST-12, EPIC-03, v8.3, BLG-FE-121) — shared reusable confirmation-modal component, extracted ahead of `BLG-FE-116`/`BLG-FE-117` to avoid near-duplicate implementations.

Props: `message` (required), `confirmLabel`/`cancelLabel` (default `"Confirm"`/`"Cancel"`), `destructive` (bool), `undoWindow` (`{ enabled, durationSeconds }`, default `{ enabled: false }`).

- **Standard variant** (`undoWindow.enabled = false`): Confirm executes on click, modal closes; Cancel dismisses without action. Formalises the existing shipped pattern (`positions.md` §Exit action, `watchlist.md` §Remove Confirmation Prompt) as the component default — no behaviour change for existing consumers migrating onto it.
- **Undo-window variant** (`undoWindow.enabled = true`): Confirm closes the modal and executes the action optimistically immediately (same optimistic-update precedent as "Mark Reviewed"/watchlist "Keep"); a `sonner` toast then shows the action's past-tense confirmation text plus an **"Undo (Ns)"** button whose label carries the countdown as text (never colour/shape alone). Default `durationSeconds = 5` — an explicit override of `sonner`'s ~4s auto-dismiss default, since this toast is actionable, not purely informational. Undo before expiry reverses the action and shows a brief `"Undone."` toast (default `sonner` duration); no click before expiry finalises the action silently.

Modal accessibility: focus trap + restoration (existing `Dialog` primitive convention), Escape = Cancel. Design source: `docs/design/2026-08-05__release-v8.3/shared-confirmation-modal-undo-window/decision_record.md`.

### Standing Alert

**Component:** `src/components/ui/StandingAlert.js` — exports `StandingAlert` (single banner) and `StandingAlertStack` (parent-owned array wrapper).

A condition requiring sustained user awareness until acknowledged is a distinct case from a transient toast (`sonner`):

| | Toast (`sonner`) | `StandingAlert` |
|---|---|---|
| Dismissal | Auto-dismiss (~4s) | Manual only (explicit ✕), or programmatic clear when the underlying condition resolves |
| Position | Floating, corner-anchored, overlays content | Inline banner, in document flow (does not overlay content) |
| Use case | Transient system feedback | Sustained condition requiring acknowledgement |
| Stacking | Library-managed stack | Parent-owned array; component renders what it's given |

**Layout:** full-width banner at the top of the page content area, below `PageHeader` and above primary content. Left-to-right: severity icon, message, optional action link, dismiss `✕` (right-aligned).

**Severity variants** (explicit light+dark pair, per Card Hierarchy precedent below — no dark-only token):

| Severity | Icon | Classes |
|----------|------|---------|
| Info | `Info` | `bg-blue-50 border-blue-200 text-blue-800 dark:bg-blue-950 dark:border-blue-800 dark:text-blue-200` |
| Warning | `AlertTriangle` | `bg-amber-50 border-amber-200 text-amber-800 dark:bg-amber-950 dark:border-amber-800 dark:text-amber-200` |
| Critical | `AlertOctagon` | `bg-red-50 border-red-200 text-red-800 dark:bg-red-950 dark:border-red-800 dark:text-red-200` |

**Stacking:** `StandingAlertStack` renders newest-first, vertically, capped at 3 visible; beyond that, a trailing "+N more" row expands the rest inline (no modal).

**Dismissal:** manual (`✕` → `onDismiss(id)`, optimistic removal, no undo) or programmatic (parent clears when the underlying condition resolves, same `onDismiss(id)` path). Not persisted across page reload — an in-session surface, distinct from the persisted Notification Feed row.

**Accessibility:** `role="alert"`, `aria-live="polite"` (Info/Warning) or `"assertive"` (Critical). Dismiss button has `aria-label="Dismiss alert"`.

**Integration point (identified, not wired this cycle):** the Notification Feed page (`/notifications`, top of content area, above the notification list) is the landing zone for `BLG-FE-116`'s future live-evaluation work — when implemented, a triggered custom price alert renders here as a `StandingAlert` in addition to (not instead of) the persisted Feed row.

### Toast Notification Timing (v1.15, ST-27, EPIC-06, v9.4, BLG-UX-04)

**One toast system (v1.35, ST-13, v9.19):** every toast is a `sonner` toast (`import { toast } from "sonner"`), shown by the one `<Toaster />` mounted in `App.js`. The Radix toaster was removed; do not add another provider. Its four error toasts moved with this wording (§Error Messages):

| Where | Toast |
|-------|-------|
| Notifications, "Mark all as read" fails | `toast.error("Notifications were not marked as read. Try again in a moment.", { duration: 8000 })` |
| Performance → Reports, tax-year PDF download fails | `toast.error("The PDF was not created. Try again in a moment.", { duration: 8000 })` |
| Performance → Reports, tax-year or monthly CSV download fails | `toast.error("The CSV was not created. Try again in a moment.", { duration: 8000 })` |

Standard duration for transient `sonner` toasts, by severity — supersedes ad hoc per-call-site duration choices:

| Severity | Duration | Notes |
|----------|----------|-------|
| Success / informational (default) | 4s (`sonner` default, unchanged) | The common case — no regression |
| Warning | 6s | Needs more read time than a routine confirmation |
| Error | 8s, or manual dismiss if the message includes a required next action | Must not disappear before the user can read and respond |
| Undo-actionable (`ConfirmationModal` undo-window, §Confirmation Modal above) | Unchanged — 5s default, carries its own countdown | Pre-existing exception, not superseded by this table |

**Message-length floor:** any toast whose body text exceeds ~80 characters gets a minimum 6s duration regardless of the severity table above (reading time) — a floor, not a replacement value.

**Non-conforming screens — HISTORICAL, all 9 sites now conform (fixed ST-42, EPIC-06, v9.5, BLG-FE-176):** the table below is retained as a record of the original inventory (ST-27, EPIC-06, v9.4, BLG-UX-04 — every real toast-creation call site in `src/` read directly, 18 call sites across 8 files) and its resolution; it no longer reflects current non-conformance. All 9 sites identified below now carry the correct duration: `Layout.js`'s ⌘K hint had its incorrect `duration: 8000` removed (reverts to the 4s info default, correct for its ~62-char message); the other 8 `toast.error(...)` call sites each gained an explicit `duration: 8000` second-argument option. `PositionCard.js`'s and `Positions.js`'s duplicate-message code smell (noted in the original inventory) was left as-is — out of this story's scope, unchanged by this fix.

| Screen / file | Conforming call sites | Non-conforming call sites (as originally inventoried) | Why (historical) |
|----------------|------------------------|------------------------------|-----|
| `Layout.js` (app shell) | — | 1 (`toast.info`, ⌘K search hint) | Explicit `duration: 8000` on an info toast whose ~62-char message is under the 80-char floor — should be the 4s info default, not 8s. The only site where a *wrong* explicit duration existed; every other non-conforming site was simply missing an override, not carrying an incorrect one. |
| `Settings.js` | 1 (`toast.success`, "Settings saved successfully") | 2 (`toast.error` ×2 — form-validation and save-failure messages) | Both errors rendered at the 4s default; standard calls for 8s or manual dismiss. |
| `Signals.js` | 2 (`toast.success` dismiss confirmation; `toast.info` "Already on your watchlist") | 2 (`toast.error` ×2 — add-to-watchlist failure, status-update failure) | Same 4s-default-on-error gap. |
| `Positions.js` | 1 (`toast.success`, stop-updated confirmation) | 2 (`toast.error` ×2 — stop-update failure, mark-reviewed failure) | Same gap. |
| `PositionCard.js` (rendered on the Positions screen) | — | 1 (`toast.error`, mark-reviewed failure) | Same gap; also a pre-existing duplicate-message code smell — this string is identical to `Positions.js`'s own mark-reviewed-failure message, hardcoded independently in both files — noted here but out of this story's scope to fix. |
| `TradeEntry.js` | 2 (`toast.success` plan-linked; `toast.info` no-match-logged) | 0 | No error-severity toast on this screen — nothing to bring into line. |
| `useWatchlistModal.js` (used from Signals/Watchlist surfaces) | 1 (`toast.success`, "kept on watchlist") | 1 (`toast.error`, "Failed to keep ⟨ticker⟩") | Same gap. |
| `ConfirmationModal.js` (shared component, multiple screens) | 2 (undo-window toast, `toast.custom(...)` — explicit `duration: durationSeconds * 1000`, defaults to 5s, matches the Undo-actionable row exactly; post-undo `toast.success` confirmation — 4s default, correct for success) | 0 | Already conformed — the undo-window mechanism was built with its own explicit duration before this standard existed, and happened to match it. |

**Net finding (resolved):** 9 non-conforming call sites across 6 files (`Layout.js` was a wrong-duration-value error; the other 8 were `toast.error(...)` calls with no severity override at all — summing the table above: `Layout.js` 1 + `Settings.js` 2 + `Signals.js` 2 + `Positions.js` 2 + `PositionCard.js` 1 + `useWatchlistModal.js` 1 = 9). 0 files required a *new* mechanism — `sonner`'s `duration` option already supported everything the standard needed; remediation was a per-call-site prop addition, not new infrastructure. Design source: `docs/design/2026-09-14__release-v9.4/toast-timing-standard/decision_record.md`.

### AdvisoryBadge (v1.14, ST-22, EPIC-05, v9.4, BLG-AI-05)

A small, static provenance label for any surface displaying an AI-generated, advisory-only output alongside deterministic system output, per `strategy_rules.md` §13.1/§13.2 (human-in-the-loop, non-blocking). Extracted verbatim from the Dashboard AI Daily Briefing Card's existing badge (`dashboard.md` §5, shipped since v2.5/`BLG-UX-01`, colour-fixed v3.4/`BLG-FE-165`) — no visual change to that instance.

**Composition:** badge (`bg-amber-700` background, white text — fixed, does not vary by theme, unlike most badges, since this is a compliance-disclosure surface) plus an optional inline caption below it. Both the badge label (e.g. `"AI Advisory"`) and any caption (e.g. `"All actions require your confirmation"`) are **non-dismissible** wherever used — there is no `onDismiss` prop.

**Distinct from `StandingAlert` above:** `StandingAlert` is for conditions requiring sustained *acknowledgement* (dismissible, in-flow); `AdvisoryBadge` is a static label with no dismiss/acknowledge affordance — it does not go away on interaction, only when the underlying content it labels is no longer shown.

**First applied instance:** Dashboard AI Daily Briefing Card (§5 of `dashboard.md`) — already conformant, no code change. Future AI-generated/advisory output surfaces (e.g. Gemini thesis generation, AI Trade Advisor) should reuse this component rather than re-deriving badge styling; not applied retroactively to those surfaces this cycle. Design source: `docs/design/2026-09-14__release-v9.4/ai-advisory-disclosure-badge/decision_record.md`.

### Inputs & Form Controls
Common input types used across multiple pages:

- **Number inputs** (shares, prices, ATR, FX rate) with decimal rules  
- **Date pickers** (entry date, exit date, transaction date)  
- **Text areas** with character counters for journal notes  
- **Tag input** with autocomplete, pill rendering, and removal  
- **Radio buttons** (for deposit/withdrawal)  
- **Dropdowns** (exit reason selection)

All follow shared validation rules defined in the system.

---

## Interaction States

### Hover & Focus States
- Cards and expandable sections respond visually on hover  
- Buttons show hover and focus states  
- Form fields show focus outlines for accessibility  

**Focus indicator contrast (v1.4, ST-03, EPIC-03, v7.8, BLG-FE-127):** any element receiving keyboard focus (buttons, dismiss controls, links, form fields) must render a focus indicator with ≥3:1 contrast against its immediately adjacent colour(s), per WCAG 2.1 SC 1.4.11 (Non-text Contrast), in both light and dark theme. The default browser/Tailwind `focus-visible` ring token satisfies this where the ring colour has not been overridden; any component with a custom focus style must be checked individually against this threshold. Design source: `docs/design/2026-07-24__release-v7.8/notification-accessibility-audit/decision_record.md`.

**Focus appearance (v1.31, ST-08, EPIC-01, v9.19, BLG-FE-314; decision record `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §2):** every focusable control shows `FOCUS_RING` (or the `components/ui` primitive's built-in ring) on keyboard focus. Never `focus:outline-none` without a `focus-visible` ring. `FOCUS_RING` (`src/lib/focusRing.js`) is `focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background`: 2 px in the `--ring` token (about 19:1 on white, 13:1 on slate-950) with a 2 px offset, which meets WCAG 2.2 2.4.13 Focus Appearance. A border-colour change alone is not a focus indicator. The `components/ui` primitives' 1 px ring is `BLG-FE-341`'s.

**Reduced motion (v1.31, ST-08, same record §3):** with `prefers-reduced-motion: reduce`, page and component movement stops. `App.js` wraps the app in `<MotionConfig reducedMotion="user" skipAnimations>` (skip set from `usePrefersReducedMotion()`, which follows an OS change without a reload): framer-motion drops transform and layout animations, and other animations such as opacity fades jump to their end state (`reducedMotion` alone keeps opacity fades in framer-motion 12). CSS motion pairs each `hover:scale-*` with `motion-reduce:hover:transform-none` (a bare `motion-reduce:transform-none` loses to the `:hover` rule) and each `transition-transform`/`transition-all` used for movement with `motion-reduce:transition-none`. Colour and opacity changes that show state (a hover background, a dialog backdrop) still happen, at once. Loading spinners keep turning: they show state, not decoration. Bouncing loading dots stay still (`motion-reduce:animate-none`); the dots themselves still show that an answer is loading. Not yet covered: the `components/ui` primitives' `tailwindcss-animate` enter and exit animations (dialog, popover, select and tooltip zoom; sheet and toast slide), tracked by `BLG-FE-344`.

### Disabled States
Used when:
- A request is in flight (to stop a double submit)
- An action is not available in the current state, and the reason is shown next to it

*(v1.30, ST-06: a form submit is no longer disabled because required fields are incomplete or a validation rule fails. It stays enabled, and pressing it shows the error summary and inline messages (§Error Messages 2). Head of UX & Design approval 2026-12-10. The forms that still disable their submit are listed in §Error Messages 5.)*

### Loading States
Used during:
- API data retrieval (Dashboard, Positions, Trade History, Journal)  
- Form submissions (Position Entry, Exit Modal, Cash Management)

### Error States
Errors appear consistently as:
- **Global error banner** for major API failures  
- **Inline field errors** for form-specific issues  
- Contextual messages (e.g., “Insufficient funds”, “FX rate required”)

**Canonical form-validation error-message pattern (v1.7, ST-21, EPIC-04, v8.3, BLG-SPEC-108)** — generalises two previously-divergent shipped instances (`WatchlistModal.js` submit-triggered, `TradePlan.js` blur-triggered) into one rule:
- **Trigger:** show a field's inline error when (a) the field has been blurred at least once and is currently invalid, **or** (b) a submit attempt has occurred, regardless of touched state. Clears immediately on the next input change that satisfies the rule.
- **Placement:** directly below the field, above any helper/example text, full field width, no icon.
- **Wording:** sentence case, ends with a period, plain language stating the violated rule (no backend/technical vocabulary); one message per field at a time.
- **Colour (v1.7):** `text-xs text-rose-700 dark:text-rose-400` — closes a dark-only-token gap present in both checked shipped instances (bare `text-rose-400`, no light-mode pair; same defect class as `BLG-FE-87/88/95`). `rose-700` measured 5.74:1 on `bg-slate-100` (light); `rose-600` measured 4.29:1, below the 4.5:1 AA threshold, so `rose-700` is used instead. `rose-400` on `bg-slate-800` (dark) measured 5.43:1, unchanged.

Design source: `docs/design/2026-08-05__release-v8.3/form-validation-error-message-pattern/decision_record.md`.

### Error Messages

*Added v1.30 (ST-06, EPIC-01, v9.19, BLG-SPEC-240). Adapts the GOV.UK Design System error pattern (`docs/ux/site_structure_rereview_2026-11-17.md` §13.2, §9.1 "Error handling"). It builds on the canonical form-validation pattern above, which still governs when an inline error shows, where it sits and its colour. This section adds the summary, the wording rules, the markup and when a toast is acceptable.*

**Approval:** Head of UX & Design, 2026-12-10 (the user in session, holding the role; `ESC-EXEC-20261210-01`, option (a)): approved as written, including §2's rule that a submit is not disabled to signal invalid input. §Disabled States is amended to match.

#### 1. Inline message

- Every invalid field shows its own message, directly below it, under the trigger and placement rules of the canonical pattern above.
- The field carries `aria-invalid="true"` while the message shows, and `aria-describedby` points at the message's `id` (with any helper text `id` after it). The message is a `<p>` with a stable `id`; it is not a live region itself (the summary or the focus move announces it).
- A field's label stays visible; the message never replaces it.

#### 2. Error summary (forms with more than one field that can fail on submit)

- When a submit is blocked by one or more field errors, an error summary appears at the top of the form (or dialog body): heading "There is a problem", then one link per invalid field, in the order of the fields. Each link's text is the field's inline message, and following it moves focus to that field.
- On a blocked submit, focus moves to the summary (`role="alert"`, `tabIndex={-1}`), so a screen reader reads it at once.
- The summary updates as fields are fixed and disappears when none are invalid. A single-field form (one input and a button) needs no summary: the inline message is enough.
- A submit button is not disabled to signal invalid input. It stays enabled, and pressing it shows the summary and the inline messages. A disabled button gives no reason. *(Disabling while a request is in flight, to stop a double submit, is still correct; see §Disabled States.)*

#### 3. Wording

- Say what went wrong **and** how to fix it, in plain words: "Enter an exit price above 0", "Enter a ticker of 1 to 10 letters or numbers", "FX rate missing for US trades. Enter the rate to save."
- Do not use "invalid", "error", "please", "oops" or "failed to"; do not blame the user.
- Name the field as its label does. Use the same message in the summary and inline.
- For a save that the server refused, say what happened and what the user can do: "The settings were not saved. Check the highlighted fields and save again." or "The alert rule was not saved. Try again in a moment."
- Sentence case, ending with a full stop (canonical pattern above). No technical text (status codes, `Value error`, exception messages) reaches the user.

#### 4. When a toast is acceptable

- A toast (`sonner`, timing per §Toast Notification Timing) is acceptable only for the outcome of an action that is **not** a form submission tied to fields: a one-click action such as Dismiss, Add to watchlist or Mark reviewed failing, or a background save with nothing on screen to point at.
- A form submission error never appears **only** in a toast. If the server rejects fields, show them inline with the summary. If it fails as a whole, show the message inside the form (above the submit button, `role="alert"`) where the user is looking, and keep what they typed.
- A success toast after a form save stays acceptable.

#### 5. Forms that do not yet meet this standard

Inventory of `src/` on 2026-12-10 (branch `exec/2026-12-10__release-v9.19/EPIC-01`), every component with form inputs that the user submits. "Summary" applies only where §2 requires one. Later stories bring each form into line (tracked by `BLG-FE-342`); this table is the list they work from. *(v1.39, ST-05, EPIC-01, v9.20: the Exit dialog, Trade Plan and Trade Entry meet the standard and are removed; they use the shared `ErrorSummary` (`src/components/ui/ErrorSummary.js`, with `FieldError` and `fieldErrorProps`), which the forms below reuse.)*

| Form (file) | Gaps against this standard |
|-------------|----------------------------|
| Settings (`Settings.js`) | Blocked save shows the toast "Please fix the errors below before saving" instead of a summary; inline field errors have no `aria-invalid`/`aria-describedby`; server messages pass through with "Value error, " stripped but otherwise raw, with the fallback "Invalid value"; save failure only in a toast ("…please check your values and try again"). `BLG-UX-06` covers one save-time case. |
| Alert thresholds (`AlertThresholdsSection.js`) | Inline validation message with no `aria-invalid`/`aria-describedby`; save failure "Failed to save alert rule. Please try again." breaks §3. |
| Custom price alerts (`CustomPriceAlertsSection.js`) | Messages "Invalid format. Use 1–10 alphanumeric characters." and "Ticker is required." break §3 ("invalid"; no fix stated); no `aria-invalid`/`aria-describedby`. |
| Cash Management (`CashManagementModal.js`) | A failed transaction shows only in a toast, with raw server text possible; amount validation by disabled button only. |
| Ticker Universe add form (`TickerUniverse.js`) | "Ticker is required" (no full stop, no fix stated); server error text shown raw; the error box is not tied to the field; no `aria-invalid`. |
| Watchlist entry (`WatchlistEntryFields.js`, `WatchlistModal.js`) | Inline ticker message (canonical pattern v1.7) without `aria-invalid`/`aria-describedby`. |
| Saved filters (`SavedFiltersControl.js`) | "Failed to save preset. Please try again." breaks §3; the duplicate-name message has no `aria-invalid` on the name field. |
| Split confirmation (`SplitConfirmDialog.js`) | Whole-form error in the dialog with `role="alert"` (meets §4); fallback text "…Please try again." breaks §3; raw server `detail` may show. |
| Trade reflection (`TradeReflectionModal.js`) | Save error is shown in the modal; no field-level marking. Needs a check against §1 and §3 wording when brought into line. |

Not in the table: single-input search or ask boxes (AI chat, briefing chat, Research, Screener, Replay), which have nothing to validate beyond "not empty" and keep their button disabled while empty and while a request runs; and read-only panels.

---

## Accessibility

The application adheres to core accessibility principles:

- Semantic HTML structure  
- Full keyboard navigation  
- Screen reader announcements for dynamic content  
- Color contrast meeting WCAG AA in both dark mode and light mode (v6.7 — secondary/label text now uses an explicit paired `dark:` class per theme; see §Color Usage "Secondary/label text" token)  
- **Consolidated dark-mode contrast audit (v1.4, ST-04, EPIC-04, v7.8, BLG-FE-125):** a systematic per-page dark-theme contrast pass across all Base44-generated pages runs this cycle, checking for the same dark-only/light-only token pairing defect class previously found twice (`BLG-FE-87/88`, `BLG-FE-95` — see §Card Hierarchy note below). Findings filed as a single consolidated backlog item, or fixed directly if trivial. Standard, scope and method fixed in `docs/design/2026-07-24__release-v7.8/base44-dark-mode-contrast-audit/decision_record.md`; results recorded in ST-04 QA evidence.
- Focus trapping and restoration in modals  
- ARIA labels where needed (tables, buttons, inputs)  
- **Chart colour palette contrast checklist (v1.6, ST-11, EPIC-11, v7.9, BLG-FE-130):** the WCAG contrast standard above covers text and focus indicators but not chart data-ink. For any new or modified chart (line, bar, area, heatmap, or other data-encoding colour use), confirm all of the following before shipping:
  - Each series/segment colour meets WCAG AA non-text contrast (≥3:1) against its immediate background, checked independently in both light mode and dark mode — a palette tuned for one theme does not automatically pass in the other (the same defect class as `BLG-FE-87/88/95/125`, but for chart fills/strokes rather than text).
  - No two adjacent series in the same chart rely on hue alone to be distinguished — pair colour with a second channel (position, pattern/dash style, or a direct label) so the chart remains legible for colour-vision-deficient users.
  - Any colour that also carries a semantic meaning elsewhere in the app (e.g. red = risk-off / loss, green = risk-on / profit) is used consistently in charts — do not introduce a chart-local palette that contradicts an existing status-colour convention.
  - Record the check (pass, or findings + fix) in the story's QA evidence log — the same location as other observable-AC staging/Playwright evidence.
- **Canonical Chart Data Palette (v1.22, ST-24, EPIC-06, v9.6, BLG-SPEC-144):** the checklist above (v1.6) requires new/modified charts to pass a contrast + hue-alone check but named no default palette to check against — each chart component invented its own (see `AllocationChart.js`'s existing 6-colour set as one example). This entry fixes that gap with a canonical categorical palette, adopted from a recognised colour-blind-safe source rather than picked ad hoc:

  **Source:** Okabe, M. & Ito, K. (2008), *Color Universal Design (CUD) — How to Make Figures and Presentations that are Friendly to Colorblind People*. Designed and validated to remain distinguishable under the three common forms of colour-vision deficiency (protanopia, deuteranopia, tritanopia); in wide use as a default categorical palette (e.g. IBM Design Language, matplotlib/seaborn `"colorblind"`).

  | Order | Name | Hex |
  |-------|------|-----|
  | 1 | Orange | `#E69F00` |
  | 2 | Sky Blue | `#56B4E9` |
  | 3 | Bluish Green | `#009E73` |
  | 4 | Yellow | `#F0E442` |
  | 5 | Blue | `#0072B2` |
  | 6 | Vermillion | `#D55E00` |
  | 7 | Reddish Purple | `#CC79A7` |
  | 8 | Black (neutral/reference only — not used as a data series colour on the dark theme's near-black background) | `#000000` |

  **Usage rule:** for a new or modified chart with ≤7 data series, assign colours from this table in order 1–7 (skip 8). For a chart needing more than 7 distinguishable series, do not extend this table by inventing additional hues — fall back to a secondary channel (pattern/dash style, direct labelling, or splitting into multiple charts) per the existing "no hue alone" rule above, since colour-only distinction degrades for CVD users well before 8 categories regardless of palette.

  **Per-theme contrast:** this table gives hue, not final on-canvas colour — each value must still individually pass the v1.6 checklist's ≥3:1 non-text contrast check against both the light-theme and dark-theme chart background before use (a palette validated for CVD-distinguishability is not automatically validated for contrast against this app's specific backgrounds).

  **Adoption status (spec debt, out of scope for this story):** no existing chart component (`PnLBarChart.js`, `PortfolioChart.js`, `AllocationChart.js`, `AiSpendTrendChart.js`, `WinRateChart.js`, and others under `src/components/charts/`, `src/components/reports/`, `src/components/analytics/`) has been migrated to this table yet — each currently uses its own hand-picked hex values (e.g. `AllocationChart.js`'s `['#22d3ee', '#a78bfa', '#f472b6', '#fb923c', '#4ade80', '#facc15']`), none audited against the CUD source. Migrating a chart to this palette is a visible UI change and requires its own design-gate pass per this story's own scope note — this entry establishes the target, it does not migrate any component.
- **Chart text alternatives (v1.38, ST-03, EPIC-01, v9.20, `BLG-FE-350`; Head of UX & Design, approved 2026-12-17).** Every chart has a name, a one-sentence summary and a data table. Design source: `docs/design/2026-12-17__release-v9.20/chart-text-alternatives/decision_record.md` §3.
  - **Name.** The card's visible title ("Portfolio Growth"), passed as the chart's `title` (Recharts renders it as the SVG `<title>`), or `aria-labelledby` on the chart's wrapper pointing at the visible title. A visible title is preferred; a chart with none (the backtest R-multiple comparison) passes a short hidden one. A card with several charts names each one "{card title}: {chart}" ("Time-Based Analysis: Monthly").
  - **Summary.** One sentence passed as the chart's `desc`, built from the data the chart draws with the helpers in `src/lib/chartSummary.js`: "{What} from {start} to {end}: {headline}." for a series over time, "{What} for {n} {units}: highest … , lowest … ." for categories, "{What} for {n} trades across {n} ranges: most in {range} ({count})." for a distribution. Figures are formatted as the tooltip formats them. Plain words: no "chart showing", no colour names. A single point reads "… on {date}: {value}."; a chart that renders nothing (loading, empty, error) has no description, and its state text is the alternative. Points with no value are left out, never read as 0.
  - **Show data.** Under every chart, right-aligned, the shared `ChartDataToggle` (`src/components/ui/ChartDataToggle.js`): a `text-xs` ghost button "Show data" / "Hide data" with `aria-expanded` and `aria-controls`, collapsed by default and not remembered. It reveals a table with the x value first (a row header) and one column per plotted series, headed as the legend or axis names them, one row per point in the chart's order, values formatted as the tooltip formats them. The table sits in a `role="region"` labelled "{chart name} data", `tabIndex={0}`, `max-h-64 overflow-auto`, with a sticky header.
  - Recharts' keyboard `accessibilityLayer` stays on.
  - `tests/e2e/wcag22-journeys.spec.js` checks success criterion 1.1.1 on every chart page (a chart passes with a non-empty SVG `<title>` or a label on its wrapper); `tests/e2e/chart-text-alternatives.spec.js` checks the summary and the Show data table for each chart.
- **Motion-vs-contrast guideline for text-element entrance animations (v1.12, ST-05, EPIC-02, v9.2, BLG-SPEC-134):** framer-motion opacity fade-ins (`initial={{opacity: 0}}` → `animate={{opacity: 1}}`, used on page-level `motion.div` containers below the page header) mean any text element inside one renders at transiently-reduced contrast until it reaches full opacity. Decision: this is an accepted, intentional trade-off, not a defect to eliminate — the motion itself is a deliberate design element (signals page-load completion, gives the UI a less abrupt feel). Rather than requiring text elements to skip opacity animation (which would remove the effect from every animated section), the guideline is:
  - **Page headers do not animate (v1.36, ST-15, EPIC-02, v9.19, `BLG-FE-317`).** `PageHeader` renders a plain `div`: the page title paints at full opacity on first paint and does not move. Design source: `docs/design/2026-12-10__release-v9.19/polish-and-motion/decision_record.md` §4. The sections below the header keep their fades, under the rules that follow.
  - The bound is **total time-to-full-opacity — `delay` + `duration` combined — not `duration` alone.** A single, non-staggered fade (no `delay`, Framer Motion's default tween of ~0.3–0.5s) stays comfortably under a 500ms ceiling. A **staggered list** (each item's `delay` a function of its index, e.g. `delay: index * 0.05`) does not automatically comply — for a long enough list, the last item's own `delay + duration` can exceed 500ms even though no single item's `duration` was changed. Do not introduce any opacity-animated, text-bearing element (staggered or not) whose own total time-to-full-opacity exceeds 500ms.
  - **Known non-compliant instances:** none remaining as of v1.19 — all 4 instances tracked since v1.12 were brought into compliance at `2026-09-15__release-v9.5` (ST-41, `BLG-FE-175`), per the target release and remediation approach fixed in advance at `docs/design/2026-09-14__release-v9.4/motion-timing-target-release/decision_record.md`:
    - `src/pages/SystemStatus.js` — both index-scaled delays (`tests` list, `validations` list) now use a fixed stagger cap (`delay: Math.min(index, N) * step`, `N` = 9 for the `0.02` step / `N` = 3 for the `0.05` step) plus an explicit `duration: 0.3`, verified against the component's actual value rather than assumed. Max combined: `9×0.02 + 0.3 = 0.48s` and `3×0.05 + 0.3 = 0.45s`, both ≤500ms regardless of list length.
    - `src/pages/Signals.js` — `filteredSignals` stagger now uses the same fixed cap (`delay: Math.min(index, 3) * 0.05`) plus explicit `duration: 0.3` (`0.15 + 0.3 = 0.45s` max). `topN` remains user-editable with only a `min` enforced, per the decision record's own confirmation that this was never itself the defect.
    - `src/pages/Reports.js` — all 4 hardcoded per-card delays (`0.05`–`0.2`) now carry an explicit `duration: 0.3` (max: `0.2 + 0.3 = 0.5s`, at but not over the ceiling).
    - `src/components/dashboard/widgets/RecentTradesWidget.js` — its already-bounded stagger (`slice(0, 5)`, max delay `0.2`) now carries an explicit `duration: 0.3` (`0.2 + 0.3 = 0.5s`).
    - All 4 components' explicit `duration: 0.3` was cross-checked against `framer-motion`'s actual default tween duration (`node_modules/framer-motion/dist/cjs/index.js`, `defaultDuration = defaultTransition.duration || 0.3`) for this project's installed version (12.43.0) — the assumption in the target-release decision record is confirmed correct, and making it explicit removes any dependency on that default going forward.
  - Automated accessibility scans (axe-core or equivalent) must evaluate contrast against the element's **settled** (post-animation) state, not a mid-transition frame — an animation-timing race is a scan artifact, not a real contrast defect. `tests/e2e/accessibility-axe-scan.spec.js`'s shared `runAxeScan()` helper already does this (a fixed pre-scan wait past the entrance-animation window) for the 4 pages it scans (DashboardHome, Positions, TradePlan, Settings) — this confirms only those 4; other pages using the same fade-in pattern (including the 4 listed above) are not currently axe-scanned at all, so this guideline does not claim their scan behaviour is already correct, only that the *pattern* for doing so exists.
  - This guideline covers *entrance*-animation contrast only; a text element that is deliberately kept at reduced opacity in its steady state (e.g. a disabled/placeholder token) is a colour-token contrast question, governed by §Color Usage above, not this bullet.

---

## Consistency Rules

- Journal notes across the system share identical behaviors:
  - Optional  
  - Max 500 characters  
  - Character counter in editors  
  - Same inline editing pattern  

- Tag rules are consistent everywhere:
  - Lowercase only  
  - Hyphens and numbers allowed  
  - Max 20 characters per tag  
  - Max 10 tags per position  

- Forms across pages reuse consistent validation patterns:
  - Positive numeric values where appropriate  
  - Decimal place limits (e.g., shares, prices, FX rate)  
  - Date validity and ordering  
  - Error messages use consistent phrasing  

### Currency-Basis Correctness Pattern for US-Market Positions (ST-14, BLG-SPEC-137, v9.4)

**Why this is named explicitly:** two independent currency-basis bugs shipped in the same release (`v8.9`), before either fix noticed the other. Both involve a US-market position's form value and `fx_rate_used`, but they are **opposite failure modes** — do not treat them as one converged rule. Check which mode applies before fixing or building a new display:

**Mode 1 — a value is GBP-converted but the display claims it is native currency.**
- Precedent: `positions.md`'s Trail Stop tile (`DEV-EPIC01-ST02-01`, P0, `BLG-BE-103`). Canonical requirement was "Native currency, 2dp," but `current_trailing_stop` (already GBP-converted server-side) was rendered next to the native currency symbol for US-market positions — two numerically different values both labelled "$".
- **Fix pattern:** do not divide by `fx_rate_used` to "correct" this — the field is already GBP-basis and the label is what's wrong. Surface a genuinely native-currency field instead (the resolution added a dedicated `current_trailing_stop_native` field and rendered that). Applies when the spec calls for a native-currency display but the value in hand has already had FX conversion applied to it somewhere upstream.

**Mode 2 — a value should be GBP-basis but no FX conversion was applied at all.**
- Precedent: `trade_plan.md`'s R at Risk (`DEV-v8.9-ST05-02`, P2, `BLG-FEAT-91`) — implemented as a raw `(entry − stop) × shares` with no FX conversion for any market, contradicting its own spec wording ("FX-converted for US market").
- **Fix pattern:** read `fx_rate_used` off the relevant sizing/portfolio response (e.g. `POST /portfolio/size`) and divide the raw native-currency figure by it before display, for US-market positions — matching `TradeEntry.js`'s existing `costs.totalRisk` convention. Applies when the spec calls for a GBP-basis display and the value in hand is still in native currency.

**Rule of thumb:** before shipping any new currency display for a value that can represent a US-market position, identify (a) what the spec/label actually claims the currency basis is, and (b) what the underlying value's *actual* currency basis is (native, or already GBP-converted). If they already match, no fix is needed. If the label claims native but the value is GBP-converted, apply Mode 1's fix (surface/request a native field — never divide, that would double-convert). If the label claims GBP-basis but the value is still native, apply Mode 2's fix (divide by `fx_rate_used`). Do not assume either is true from the label alone — check the underlying field, as both shipped bugs did exactly that.

### Number and Currency Formatting (v1.21, ST-06, BLG-FE-182)

**Design source:** `docs/design/2026-09-21__release-v9.6/number-format-convention/decision_record.md`

The canonical output formats, implemented by a single shared helper (one module, returning strings only — colour stays at the call site):

| Kind | Format | Examples |
|------|--------|----------|
| Money, unsigned amount (prices, stops, cash, fees) | symbol + `en-GB` grouping + 2 dp | `£1,234.50`, `$48.20` |
| Money, signed amount (P&L, differences) | sign, then symbol, 2 dp; zero is unsigned | `+£150.00`, `−£80.00`, `£0.00` |
| Percentage (default) | 1 dp; signed when a change/return | `+4.2%`, `−1.8%`, `12.5%` |
| Percentage (small-magnitude cost metrics — slippage, fee drag) | 2 dp | `+0.35%` |
| R-multiple, computed/realised | signed, 2 dp, `R` suffix | `+1.25R`, `−0.50R` |
| R-multiple, user-entered target | as entered, up to 2 dp, trailing zeros trimmed, unsigned | `2.5R`, `3R` |
| Missing value (`null`/`undefined`/`NaN`) | em dash `—` (U+2014) | `—` |

- **Negative sign:** the typographic minus `−` (U+2212), placed **before** the currency symbol. A negative value is never conveyed by colour alone.
- **Zero** renders unsigned in the neutral tone (green > 0, red < 0, neutral = 0 — the Reports rule).
- **Currency** is an argument (`GBP`/`USD`); the helper never converts. The display basis stays the caller's decision under `strategy_rules.md` §4.1.5 and the Currency-Basis Correctness Pattern above.
- **Exports are exempt:** CSV exports write plain numeric values, never these presentation strings.
- **Migration:** first applied to Positions, TradeHistory and TradePlans (v9.6); the remaining `toFixed`/`toLocaleString` call sites are follow-ups. Known discrepancy left for a follow-up: `trade_reflection.md` §4 specifies `"–"` (en dash) for a missing R-multiple.

---

## Component Prop-Naming Conventions (ST-47, BLG-SPEC-123, v9.2)

**Audit finding:** a codebase-wide grep of `src/components/`/`src/pages/` prop names (callback and boolean props) found the naming already substantially consistent — no renames are required by this story. This section formalises the pattern already in near-universal use, so future components follow it deliberately rather than by accident, and documents the one legitimate exception already present.

**Callback props — two valid forms, chosen by what the callback means:**
- **Imperative / action-request** (`onSubmit`, `onSave`, `onCancel`, `onConfirm`, `onRetry`, `onSelect`) — used when the child is asking the parent to *perform* an action. Prefer this form for anything triggered by a direct user action inside the child (button click, form submit, selection).
- **Past-tense / completion-notification** (`onAdded`, `onUpdated`, `onDeleted`, `onSuccess`) — used when the child is *informing* the parent that an async operation it already carried out (typically an API call) has completed, so the parent can react (close a modal, refetch a list, show a toast). Do not use the imperative form for this case (e.g. do not name it `onAdd` when the child already performed the add and is reporting completion) — the tense signals which side owns the action.
- Internal handler implementations are conventionally named `handleX` (e.g. `handleSubmit`) and passed to a child as the differently-named `onX` prop (e.g. `onSubmit={handleSubmit}`) — `handleX` should never itself be the prop name a component exposes; it is implementation-local by convention.

**Boolean props — two valid forms:**
- **`is`/`has`-prefixed** (`isLoading`, `isEditing`, `isSelected`, `hasResearch`) — the default for a component-specific state or flag this design system introduced.
- **Bare-word, unprefixed** (`open`, `checked`, `disabled`, `active`, `selected`, `visible`) — the deliberate exception, used only when the prop mirrors an underlying primitive/library component's own API (Radix/shadcn `Dialog`'s `open`, `Checkbox`'s `checked`, native `disabled`, etc.). Do not rename these to an `is`-prefixed form when wrapping or extending a primitive — matching the primitive's own prop name keeps the wrapper's API predictable to anyone who already knows the underlying library.

**Frontend Specifications & UX Documentation Owner sign-off:** Confirmed — audit complete, both patterns above reflect actual current usage (verified via grep across `src/components/`, `src/pages/`), no component renames required. 2026-09-08.

---

``
