# positions.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Class 1
**Status:** Canonical
**Version:** 2.49
**Last Updated:** 2026-12-31 (v9.23 design gate — table opens first and the view is remembered; split applied line; stop direction to be built; UK earnings; compliance panel width and Stop Age; in-grace stop wording); prior — 2026-12-30 (ST-79, EPIC-06, v9.22, BLG-AI-51 — chat breach note: wording confirmed, and when it shows); prior — 2026-12-30 (ST-07, ST-08, EPIC-01, v9.22, PR #2641 review — the GRACE badge reads "Day N of 10"; the grid card explains an in-grace price below the stop); prior history retained — see prior entries in version control
**Design Source (v2.45 additions):** docs/design/2026-12-29__release-v9.22/positions-stop-cells/decision_record.md, docs/design/2026-12-29__release-v9.22/grace-and-warning-strip/decision_record.md, docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md
**Design Source (v9.14 additions):** docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md, docs/design/2026-10-29__release-v9.14/monitor-grace-aware-suggestions/decision_record.md, docs/design/2026-10-29__release-v9.14/last-reviewed-ended-grace/decision_record.md
**Design Source (v9.21 additions):** docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md, docs/design/2026-12-22__release-v9.21/open-r/decision_record.md, docs/design/2026-12-22__release-v9.21/monitor-footer/decision_record.md, docs/design/2026-12-22__release-v9.21/ai-system-text/decision_record.md
**Design Source (v9.13 additions):** docs/design/2026-10-16__release-v9.13/monitor-exit-queue/decision_record.md, docs/design/2026-10-16__release-v9.13/chat-answer-rating/decision_record.md
**Design Source (v9.11 additions):** docs/design/2026-10-08__release-v9.11/grace-alert-calendar-days/decision_record.md
**Design Source (v9.10 additions):** docs/design/2026-10-06__release-v9.10/stop-cell-provenance/decision_record.md, docs/design/2026-10-06__release-v9.10/exit-condition-surfacing/decision_record.md, docs/design/2026-10-06__release-v9.10/lifecycle-badge-grace-calendar-days/decision_record.md, docs/design/2026-10-06__release-v9.10/gap-risk-trigger-label-alignment/decision_record.md
**Design Source (v8.2 additions):** docs/design/2026-08-04__release-v8.2/compliance-recheck-all-pass-state/decision_record.md
**Design Source (v7.9 additions):** docs/design/2026-07-27__release-v7.9/trailing-stop-explainer-tooltip/ux_spec.md
**Design Source (v7.0 additions):** docs/design/2026-07-12__release-v7.0/combined-badge-differentiation/decision_record.md, docs/design/2026-07-12__release-v7.0/position-review-cadence-nudge/ux_spec.md
**Design Source (v6.9 additions):** docs/design/2026-07-10__release-v6.9/on-demand-compliance-recheck/ux_spec.md, docs/design/2026-07-10__release-v6.9/gap-risk-flag/ux_spec.md
**Design Source (v2.3 additions):** docs/design/2026-03-24__release-v2.3/compliance-panel/ux_spec.md
**Design Source (v3.3 additions):** docs/design/2026-05-09__release-v3.3/position-lifecycle-display/ux_spec.md, docs/design/2026-05-09__release-v3.3/grace-period-alert/ux_spec.md, docs/design/2026-05-09__release-v3.3/stop-management-workflow/ux_spec.md
**Design Source (v3.4 additions):** docs/design/2026-05-14__release-v3.4/drawdown-review-prompt/ux_spec.md, docs/design/2026-05-14__release-v3.4/concentration-limits-warning/ux_spec.md
**Design Source (v3.5 additions):** docs/ux_specs/paper-trading/ux_spec.md
**Design Source (v6.2 additions):** docs/design/2026-06-24__release-v6.2/trailing-stop-display/ux_spec.md, docs/design/2026-06-24__release-v6.2/risk-off-exit-alert/ux_spec.md, docs/design/2026-06-24__release-v6.2/ai-chat-widget/ux_spec.md
**Design Source (v6.4 additions):** docs/specs/qa/ai_disclaimer_visibility_assessment.md (BLG-UX-02 remediation)
**Design Source (v6.7 additions):** docs/design/2026-07-06__release-v6.7/secondary-text-contrast/ux_spec.md (BLG-FE-88 remediation)
**Design Source (v9.17 additions):** docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

## Change Log

| Version | Date | Change |
|---------|------|--------|
| 2.49 | 2026-12-31 | v9.23 design gate: table opens first and the view is remembered; split applied line; stop direction to be built; UK earnings; compliance panel width and Stop Age; in-grace stop wording. Design sources: `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md`, `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md`, `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md`. Approved by Head of UX & Design + Product Owner. |
| 2.48 | 2026-12-30 | (ST-79, EPIC-06, v9.22, BLG-AI-51) §App-Written Notes: breach note wording confirmed (`DEL-20261230-02`); when the answer names no ticker, the position the question names is used; no note while a split is unconfirmed. |
| 2.47 | 2026-12-30 | PR #2641 review. (ST-08, BLG-SPEC-234) The GRACE badge, its tooltip and its `aria-label` read "Day N of 10", as the grace view counts; the user, in session, 2026-12-30. (ST-07, BLG-SPEC-233) §Trailing Stop Column, Grid View: in grace, no breach icon; the card shows the Action needed text. (ST-11, BLG-SPEC-244) §Warning Strip: a failed line when neither grace source answers. (ST-05) Breach badge and STOP REACHED pill are `#C2410C` for AA contrast; Head of UX & Design, agent-mediated at the user's request, 2026-12-30. |
| 2.46 | 2026-12-30 | (ST-09, EPIC-01, v9.22, BLG-SPEC-235) §Last Reviewed Column suppression no longer covers ended grace, because the grace view no longer lists it. Follows from v2.45; found in code review. |
| 2.45 | 2026-12-29 | v9.22 design gate. (ST-06) §Stop Distance: `stop_distance_pct` on the native basis, as the Risk Dashboard; the breach test is unchanged. (ST-07) §Urgency Order: in-grace positions at or below their stop come first in tier 4, with their own Action needed text. (ST-08, ST-09) §Grace Period View: lists only in-grace positions; one day convention; row ID per position; the last-day sentence. (ST-10, ST-11) §Warning Strip: only stale data is a warning; failed drawdown and concentration checks say so with Retry. (ST-14) Trail footnote covers a loss. (ST-16) Exit Zone stays a fixed 2R. (ST-79) §App-Written Notes: breach note |
| 2.44 | 2026-12-29 | BLG-FE-376 (user report): §Ask the AI Widget — a `# ` heading line in an answer shows as bold without its marks. |
| 2.43 | 2026-12-24 | BLG-FE-375 (user report): §Ask the AI Widget — `*word*` in an answer shows as italic. |
| 2.42 | 2026-12-24 | BLG-FE-374 (user request): §Ask the AI Widget — `**word**` in an answer shows as bold and its line breaks are kept. |
| 2.41 | 2026-12-23 | ST-02 (EPIC-01, v9.21): §Stop Distance R comes from `GET /positions` `stop_distance_r` (unrounded prices), the same basis as §Open R; from the PR #2506 review. |
| 2.40 | 2026-12-23 | ST-10 (EPIC-01, v9.21, BLG-FE-236): §Monitor Suggestions footer excludes split-pending rows from the in-grace count, a high-review finding. |
| 2.39 | 2026-12-23 | ST-02 (EPIC-01, v9.21, BLG-FEAT-106): §Open R value comes from `GET /positions` `open_r` (unrounded prices) instead of the row's 2 dp prices, a high-review finding; table cell padding `px-3`. |
| 2.38 | 2026-12-23 | ST-01 (EPIC-01, v9.21, BLG-FEAT-105) implementation: §Month-End Ranking — `next_rebalance_date` stays on a month-end the job has not evaluated yet; the marker also shows on the decision card used at phone width. |
| 2.37 | 2026-12-22 | v9.21 design gate (BLG-FEAT-105, BLG-FEAT-106, BLG-FE-236, BLG-UX-07): new §Month-End Ranking ("Outside ranking" marker, expanded-row line, header date; five new `GET /positions` fields) and §Open R (native price basis, same formula as Trade History's R; Product Owner decisions 2026-12-22). §Default Columns adds both. §Monitor Suggestions adds the footer rule for in-grace breaches. §Ask the AI Widget adds app-written notes (`response_notes`). Design sources: `docs/design/2026-12-22__release-v9.21/` `month-end-ranking`, `open-r`, `monitor-footer`, `ai-system-text`. To be built in v9.21 EPIC-01; until then the shipped page is planned work, not a deviation. |
| 2.36 | 2026-12-22 | ST-32, EPIC-05, v9.20, BLG-QA-231: §Position Deep Link step 2 — while the 2000 ms highlight lasts, a layout change that moves the row or card out of the viewport scrolls it back to the centre (the cause of SC-GPL-01's intermittent viewport failure). No rule change. |
| 2.35 | 2026-12-22 | ST-30, EPIC-05, v9.20, BLG-BE-215: Known Deviation DEV-EPIC01-ST04-01 resolved — §Grace Period View reads `GET /positions/grace-period-alerts?all=true`, so every in-grace row has its trade plan line. No rule change. |
| 2.33 | 2026-12-10 | ST-04 (EPIC-01, v9.19, BLG-UX-14): ATR trail footnote and no-raise note drop "(§7.2)" and "(§7.3)". Rule: `glossary.md` §UI Labels "Strategy-rule references" (§ only in tooltips). |
| 2.32 | 2026-12-10 | v9.19 design gate. (ST-03, BLG-UX-18) §AI Trade Advisor Widget renamed §Ask the AI Widget: launcher and header "Ask the AI" (Product Owner and AI Compliance & Governance Officer decision 2026-12-10); footer gains the AI data note. (ST-32, BLG-BE-231) new §Split Deep Link `?split={position_id}`. (ST-19, BLG-UX-20) new §Stop Direction (decided, not built; Product Owner decision 2026-12-10). Design sources: `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` §5, `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §2, §3.4 |
| 2.31 | 2026-11-23 | (ST-27, EPIC-05, v9.18, BLG-BE-223) §Split Detected State shipped: non-whole share count input and cost line (Strategy Rules & System Intent Owner ruling 2026-11-23, `strategy_rules.md` §9.1), Grid view line, focus return, exit refused while pending, implementation and test pointers. |
| 2.30 | 2026-11-18 | v9.18 design gate. (ST-27, BLG-BE-223) new urgency tier 0 "Split to confirm" and §Split Detected State: Action needed line, paused stop cells, expanded-row line, confirmation dialog with Before → After, worked example. (ST-33, BLG-FE-294) new §Earnings Unknown: muted "Earnings: unknown" for `data_status: unavailable`, no GAP RISK badge on missing data, not cached. Design source: `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md`. Head of UX & Design sign-off: 2026-11-18. Product Owner approved: 2026-11-18. Head of Specs Team confirmed. |
| 2.29 | 2026-11-17 | ST-08 (EPIC-03, v9.17, BLG-FE-265), semantic colour token sweep: §Review Cadence "Flagged display" `text-amber-600` → `text-amber-700 dark:text-amber-400` (amber-600 is 3.19:1 on white; the table moved in v9.16 ST-09, and the Grid View card is now themed, so both use it). No behaviour change. |
| 2.28 | 2026-11-16 | (ST-05, EPIC-02, v9.17, BLG-FE-258, per `journal.md` §2 and §5) The Journal View leaves Positions. §View Switcher: Grid and Table only, plus a "Position notes" header link to `/Journal?section=notes` before the Daily Monitor button; the heading is always "Positions". §Journal View is marked superseded by `journal.md` §4 (its content stays here as the reference that section cites). Keyboard requirements, "Hidden in Journal View" notes, Responsive Behavior, Empty State and API Dependencies no longer name a journal view. |
| 2.27 | 2026-11-13 | (ST-19, EPIC-07, v9.17, BLG-SPEC-202) §Position Lifecycle State Badge: PROFITABLE and EXIT ZONE tooltips take the design record §7 option (b) wording, which states no R multiple (Strategy Rules & System Intent Owner, RISK-05, 2026-11-12). The option (a) wording and its `{EXIT_ZONE_R_MULTIPLE}` placeholder are removed. No `strategy_rules.md`, constants or lint change. |
| 2.26 | 2026-11-12 | (ST-04, EPIC-01, v9.17, BLG-FE-257) §Grace Period Alert Zone becomes a "Superseded" stub that points to §Grace Period View (design gate obligation, `decision_record.md` §5). `GracePeriodView` (`src/components/positions/GracePeriodView.js`) ships as the §Warning Strip grace entry's content; the alert cards, Dismiss and the `grace_alert_dismissed_*` keys are removed. No change to §Grace Period View's rules. New Known Deviation DEV-EPIC01-ST04-01: rows with more than 2 days of grace left show no trade plan line, because the alerts endpoint returns only positions with 2 days or fewer (BLG-BE-215). |
| 2.25 | 2026-11-11 | v9.17 design gate. (ST-01, BLG-FE-260) new §Decision-First Table: urgency tiers (exit condition met → stop reached → near stop ≤ 5% → other), six default columns (Ticker, Price, Stop, To stop in R and %, P&L %, Action needed) plus expand and Actions, every other field in an expandable row. (ST-02, BLG-FE-261) §Responsive Behavior: the Table view renders decision cards below `md`. (ST-03, BLG-FE-262) new §Warning Strip replaces the four stacked banners. (ST-04, BLG-FE-257) §Grace Period Alert Zone replaced by §Grace Period View, the only per-position grace detail in the app, listing every in-grace position, no dismiss; `?grace=open`. (ST-19, BLG-SPEC-202) §Position Lifecycle State Badge: PROFITABLE and EXIT ZONE tooltips follow the Strategy Rules & System Intent Owner's choice. Design source: `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md`. Approved: Head of UX & Design and Product Owner, 2026-11-11. |
| 2.24 | 2026-11-04 | (ST-12, EPIC-02, v9.15, BLG-FE-247) §Daily Position Monitor Exit Queue: the Monitor's entry point moves to a "Daily Monitor" button in the Positions page header (`DailyMonitor.js`), because the legacy widget Dashboard and its Quick Actions widget are removed. `MonitorModal`, the exit queue and the pre-select rules are unchanged. Product Owner ruling `ESC-EXEC-20261104-05` option (a), 2026-11-04; Head of UX & Design placement and Head of Specs Team confirmation: see the v9.15 `qa_evidence_EPIC-02.md` ST-12 entry. |
| 2.23 | 2026-11-04 | (ST-05, EPIC-01, v9.15, BLG-FE-222) §Exit Dialog Deep Link: `?exit=` uses the same open-position test as `?position=` (`status === "open"`); it previously accepted any status other than `closed`. Implemented in `Positions.js`. |
| 2.22 | 2026-11-03 | v9.15 design gate. (ST-06, BLG-BE-173) §Trail Stop Action footnote states the §7.2 profit formula with the breakeven floor and no literal multiplier; `atr_trail_stop` uses `calculate_trailing_stop`. (ST-17, BLG-FE-218) modal heading "View Trail — {TICKER}", row "Difference vs current stop", disabled tooltip no longer asks the user to add a stop. Design source: `docs/design/2026-11-03__release-v9.15/trail-stop-modal-wording/decision_record.md`. Head of UX & Design + Product Owner approved. Head of Specs Team confirmed. |
| 2.21 | 2026-10-29 | v9.14 design gate. (ST-07/ST-08, BLG-BE-168/BLG-FE-214) new §Stale Price Marker on the Table and Grid views, the shared focusable `StaleMarker` from `risk_dashboard.md` §6.6. (ST-11, BLG-FE-231) new §Monitor Suggestions under §Daily Position Monitor Exit Queue: suggestions come from `getExitCondition()`, so an in-grace breach is not suggested; the "Stop price hit" note names the trailing stop and grace. (ST-14, BLG-SPEC-192) §Last Reviewed Column suppression covers stored GRACE with null `grace_days_remaining` and `holding_days ≥ 10`. Design sources: `docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md`, `.../monitor-grace-aware-suggestions/decision_record.md`, `.../last-reviewed-ended-grace/decision_record.md`. Head of UX & Design sign-off: 2026-10-29. Product Owner approved: 2026-10-29. Head of Specs Team confirmed. |
| 2.20 | 2026-10-16 | v9.13 design gate. (ST-01, BLG-FE-226) New §Daily Position Monitor Exit Queue: the Monitor's exits run one `ExitModal` per selected position through `POST /positions/{id}/exit`, with Monitor-sourced pre-selection, a queue indicator and a failure state that keeps the queue. (ST-22, BLG-FE-208) §AI Trade Advisor Widget gains §Answer Rating. Design sources: `docs/design/2026-10-16__release-v9.13/monitor-exit-queue/decision_record.md`, `docs/design/2026-10-16__release-v9.13/chat-answer-rating/decision_record.md`. Head of UX & Design sign-off: 2026-10-16. Product Owner approved: 2026-10-16. Head of Specs Team confirmed. |
| 2.19 | 2026-10-13 | v9.12 sprint execution (ST-14, EPIC-02, BLG-BE-148): §Gap Risk Badge and §Gap Risk Reason Labels — "next trading day" is the next NYSE session on the US market date (Revised Ruling 3, `ESC-EXEC-20261013-07`). Label text unchanged. |
| 2.18 | 2026-10-13 | v9.12 sprint execution (ST-10, EPIC-02, BLG-BE-159): §Trail Stop Action — the Strategy Rules & System Intent Owner ruled Branch B (ESC-EXEC-20261013-06: no manual stop change). Branch A ("Raise stop to …", `PATCH /positions/{id}/stop`) and the conditional note are deleted. The button is "View Trail", and the modal is read-only with the no-raise note. |
| 2.17 | 2026-10-13 | v9.12 sprint execution (ST-35, BLG-SPEC-179): §Gap Risk Badge — data source confirmed as `GET /positions/{position_id}/gap-risk` (already corrected at 2.14); the trigger line now says `gap_risk.*` refers to that endpoint's `data` object and that `GET /positions` has no `gap_risk` field. The v6.9 UX spec's §9 API Dependency row was corrected to match (`ux_spec.md` v1.2). Documentation only. |
| 2.16 | 2026-10-12 | v9.12 design gate. (ST-10, BLG-BE-159) §Trail Stop Action rewritten: no control may propose a lower stop (§7.3); a no-raise note when `trail_difference ≤ 0`; Branch A (manual raise permitted: "Raise stop to …" via `PATCH /positions/{id}/stop`, ratchet-validated) or Branch B (read-only, button renamed "View Trail"), pending the ruling. The story deletes the branch not taken. (ST-15, BLG-FE-202) New §Frozen Stop Indicator from `stop_frozen_reason`: "Stop frozen · ATR unavailable" in amber, post-grace only. (ST-22, BLG-FE-207) New §Position Deep Link `?position={id}`: scroll, 2000 ms highlight, parameter stripped. (ST-24, BLG-FE-210) Gap Risk badge `#D97706` → `#B45309` and AI Advisor "Advisory" badge `bg-amber-600` → `bg-amber-700` (white text 3.19:1 → 5.02:1). Design sources: `docs/design/2026-10-12__release-v9.12/` (trail-stop-action, frozen-stop-indicator, grace-panel-position-link). Head of UX & Design sign-off: 2026-10-12. Product Owner approved: 2026-10-12. Head of Specs Team confirmed. |
| 2.15 | 2026-10-08 | v9.11 design gate (ST-14, EPIC-02, BLG-BE-147): §Grace Period Alert Zone — trigger is `grace_days_remaining ≤ 2` (≥ 8 calendar days since entry), sub-label "Day {min(11 − grace_days_remaining, 10)} of 10", ended state at `grace_days_remaining = 0`, no `days_in_state` fallback. §Last Reviewed Column suppression rule uses the same predicate. Design source: `docs/design/2026-10-08__release-v9.11/grace-alert-calendar-days/decision_record.md`. Head of UX & Design sign-off: 2026-10-08. Product Owner approved: 2026-10-08. Head of Specs Team confirmed. |
| 2.12 | 2026-10-06 | ST-06 (BLG-FE-193, EPIC-02, v9.10): §Stop Provenance Line and Per-Row Stop Details finalised. The recalculation-source field is `stop_calculation_source` (`on_load` \| `nightly` \| `null`, `position_endpoints.md` v2.10.0, shipped with ST-01). Implementation: `src/components/positions/StopProvenance.js`, used by both views. Playwright: `tests/e2e/stop-cell-provenance.spec.js` (SC-SCP-01..07). |
| 2.14 | 2026-10-07 | v9.10 sprint execution (ST-13/ST-14, BLG-GOV-365/BLG-BE-136): §Gap Risk Badge — `weekend_hold` removed (trigger removed under §13 Binding Condition 6; no replacement label). Earnings label "Earnings due by next trading session", with the ruled scope: US positions only, earnings after today and on or before the next trading day, no day 0 (Strategy Rules & System Intent Owner ruling, `ESC-EXEC-20261006-04`). Data source line corrected to the dedicated `GET /positions/{position_id}/gap-risk` endpoint. Playwright SC-GR-03/04/06/08. |
| 2.13 | 2026-10-07 | v9.10 sprint execution (ST-11, BLG-SPEC-185): §Position Lifecycle State Badge — the badge defers to `strategy_rules.md` §9 (Strategy Rules & System Intent Owner ruling, `ESC-EXEC-20261006-03`). Post-grace LOSING/PROFITABLE follow the P&L sign; EXIT ZONE is a display sub-state of PROFITABLE. LOSING tooltip corrected (the ±0.5 ATR exit rule it described no longer exists). `flat_after_grace` removed; `missing_data` tooltip no longer names ATR. Wording-only (FI-P3-02); Playwright SC-LBG-04/05. |
| 2.11 | 2026-10-06 | v9.10 design gate. (ST-06, BLG-FE-193) §Trailing Stop Column: always-visible provenance line (`{mult}× ATR {atr}`) and per-row "How this stop was set" tooltip (ATR, multiplier, §7.2 formula, §7.3 ratchet, last-recalculated time + source); header explainer drops the static "recalculated daily" claim. Needs a new on-load/nightly source field on `GET /positions`. (ST-08/ST-09, BLG-FE-198/199) New §Exit Dialog Pre-Selection and Deep Link: shared `getExitCondition` predicate, Exit Reason pre-selection with a one-line note, `?exit={id}` deep link. (ST-12, BLG-FE-196) §Position Lifecycle State Badge: GRACE takes precedence during grace; label `GRACE — {grace_days_remaining}d left`; calendar-day tooltip; UNKNOWN tooltip by backend reason; §Grace Period Alert Zone days-left basis is `grace_days_remaining`, with no "trading day" wording. (ST-14, BLG-BE-136) §Gap Risk Badge: earnings label "Earnings due by next trading session"; weekend label conditional on the ST-14 disposition. Design sources: v9.10 additions listed above. Head of UX & Design sign-off: 2026-10-06. Product Owner approved: 2026-10-06. Head of Specs Team confirmed. |
| 2.10 | 2026-09-28 | ST-05 (BLG-SPEC-158, EPIC-01, v9.8): §Responsive Behavior corrected to match `src/components/ui/DataTable.js`'s actual implementation — Table view scrolls horizontally (no card collapse, no column-hiding); Grid view is the view that reflows to cards (CSS Grid breakpoints, unchanged). Documentation-only; no implementation change. |
| 2.9 | 2026-09-04 | v9.1 ST-07 (BLG-SPEC-99, EPIC-01): added §Keyboard Navigation Requirements — documentation-only baseline covering View Switcher, Table View row/control tab order, Trail Stop Modal / Compliance Recheck Panel focus trap and restoration, Grid/Journal View tab order, Paper Account Panel, and focus-indicator contrast. No implementation change. |
| 2.8 | 2026-08-17 | v8.9 ST-02 (BLG-BE-103, EPIC-01): §Trailing Stop Column — corrected currency-basis defect. `current_trailing_stop` (GBP-converted for US positions) was being rendered next to the native currency symbol alongside `initial_stop` (native), producing two numerically different values that were really the same stop. Table View and Grid View now render the new `current_trailing_stop_native` field, matching this section's pre-existing "Display format: Native currency" rule (which the implementation had not satisfied since v6.2). No column layout or design change — value-source correction only. |
| 2.7 | 2026-08-04 | v8.2 design gate — ST-02 (EPIC-01, BLG-FE-105): §Compliance Recheck Panel (Modal) — all-rules-pass state specified explicitly. Adds an affirmation line ("All 5 checks passed — no action needed.", `text-emerald-400`, existing pass colour token) in the same layout slot as the warn/fail acknowledgement block, shown only when `overall_status === "pass"`. Closes the previously-undesigned asymmetry between the warn/fail path (explicit acknowledgement block) and the pass path (nothing). No new colour or interactive element introduced. Design source: `docs/design/2026-08-04__release-v8.2/compliance-recheck-all-pass-state/decision_record.md`. Head of UX & Design sign-off: 2026-08-04. Product Owner approved: 2026-08-04. Head of Specs Team confirmed. |
| 2.6 | 2026-07-27 | ST-05 (BLG-FEAT-87, EPIC-05, v7.9) implementation: corrected §Trailing Stop Column's tooltip placement description — the v6.2-described separate "Trail Stop" column/stat label does not exist in the shipped UI (Table View has one combined "Stop" header; Grid View has no standalone label). Placed the explainer icon on the actual anchors instead (combined "Stop" header; inline with the "Init:" subtext line in the Grid tile) — closest faithful placement given the real UI, pre-existing gap noted but not fixed (out of this story's scope). |
| 2.5 | 2026-07-27 | v7.9 design gate: (ST-03, BLG-FEAT-87) §Trailing Stop Column — added "Why is my stop moving?" explainer tooltip (info icon after the "Trail Stop" column header / Grid View stat label; hover/focus reveals plain-language explanation of §7.2 profit-aware stop logic and §7.3 stop-movement constraint, reviewed against `strategy_rules.md` §7 for accuracy). Static text, no API dependency, no change to the underlying calculation or Trail Stop Modal. Design source: trailing-stop-explainer-tooltip/ux_spec.md. Approved: Product Owner 2026-07-27. Head of Specs Team confirmed. |
| 2.4 | 2026-07-14 | v7.1 sprint execution: (ST-03, BLG-FE-107) Closed `DEV-EPIC01-ST05-01` — Table View's `AlertsCell` RISK OFF badge brought into spec compliance (`#1E40AF` blue-800, label "RISK OFF", no icon), matching the v7.0 Grid View badge. No spec text change — §Alerts Column was already correct; only §Known Deviations updated to record the resolution. (ST-04, BLG-BE-61) §Last Reviewed Column — documented `NULL`/backfill semantics for `last_reviewed_at` (falls back to `entry_date`, verified against production data). §Position Lifecycle State Badge — added explicit confirmation that review-cadence is a metadata annotation, not a 5th lifecycle state (4 states unchanged). No visual/behavioural change — documentation only. |
| 2.3 | 2026-07-13 | v7.0 sprint execution: (ST-01, BLG-SPEC-80) Added explicit Grid View badge-placement subsection to §Alerts Column — documents the dedicated alert row (below header, above stat tiles) where RISK OFF/GAP RISK badges render in Grid View, closing the gap that was the root cause of `BLG-FE-102` (Grid View never had separately-specified badge placement, only Table View's Alerts column was documented in this much detail). No visual/behavioural change — documentation only, confirms placement ST-02 implements. |
| 2.2 | 2026-07-12 | v7.0 design gate: (ST-05, BLG-FE-104) Combined GAP RISK / RISK OFF badge differentiation review — confirmed existing hue (blue-800 vs amber-600) + mandatory text label already satisfy distinguishability; added stacking spacing rule (4px min gap, RISK OFF above GAP RISK, no truncation) for the previously-unreviewed combined/stacked state, Table and Grid View. (ST-15, BLG-FEAT-68) Last Reviewed column added — Table View (after Alerts, before Actions) and Grid View card footer; `last_reviewed_at` field; amber flag + clock icon at ≥14 days, suppressed when position already flagged by Grace Period or Drawdown prompts; inline "Mark Reviewed" icon-button calls `PATCH /positions/{id}/mark-reviewed`. §13 compliant — display-only, no automated action beyond explicit user-triggered timestamp update. Design sources: v7.0 additions listed above. Head of UX & Design sign-off: 2026-07-12. Product Owner approved: 2026-07-12. Head of Specs Team confirmed. |
| 2.1 | 2026-07-10 | v6.9 design gate: (ST-01, BLG-FEAT-64) Compliance Recheck Panel — "Recheck Compliance" action added to Table View Actions column and Grid View card footer for all open positions; opens modal reusing `PreEntryValidationPanel`'s pass/warn/fail visual pattern against the same 5 SI-01 rules, evaluated against current (not entry-time) conditions; session-local override acknowledgement, no persisted state. §13 compliant — re-application of existing deterministic rules, no new automation. (ST-02, BLG-FEAT-65) Gap Risk Badge added to the existing Alerts column — "GAP RISK" badge (amber-600 `#D97706`) when an earnings date falls before the next session or on Friday-close weekend holds; tooltip shows reason(s) plus historical average gap magnitude for the ticker or "insufficient history"; stacks with existing RISK OFF badge in the same cell. §13 compliant — informational only, no gap direction/magnitude prediction. Design sources: v6.9 additions listed above. Head of UX & Design sign-off: 2026-07-10. Product Owner approved: 2026-07-10. Head of Specs Team confirmed. |
| 2.0 | 2026-07-06 | v6.7 design gate — AI Trade Advisor Widget footer disclaimer light-theme fix (ST-02, BLG-FE-88): `text-slate-400` → `text-slate-600 dark:text-slate-400` (bare class had no light-mode companion; was 2.34–2.56:1 FAIL in light theme). Dark-theme value unchanged — already matches the canonical secondary-text token. Design source: `docs/design/2026-07-06__release-v6.7/secondary-text-contrast/ux_spec.md` §4. Head of UX & Design sign-off: 2026-07-06. Head of Specs Team confirmed. |
| 1.9 | 2026-07-02 | v6.4 design gate — AI Trade Advisor Widget footer disclaimer contrast fix (ST-10, BLG-UX-02): `text-slate-600` → `text-slate-400` (≈1.9:1 → ≥4.5:1 on `bg-slate-800`, WCAG AA); `data-testid="ai-chat-advisory-footer"` added to footer container to enable Playwright assertion (resolves coverage gap noted in QA assessment). Design source: `docs/specs/qa/ai_disclaimer_visibility_assessment.md` (finding C5, approved 2026-06-29). Head of UX & Design sign-off: 2026-07-02. Head of Specs Team confirmed. |
| 1.8 | 2026-06-24 | v6.2 design gate: (ST-02) Trail Stop column added to Table View — displays `current_trailing_stop` alongside existing Initial Stop (renamed from "Stop"); breach badge "⚠ BREACH" (orange #EA580C) shown inline when `current_price ≤ current_trailing_stop`; Grid View adds Trail value and ⚠ icon. (ST-05) Alerts column added to Table View — shows "RISK OFF" badge (deep blue #1E40AF) when `risk_off_exit = true`; US/UK market isolation server-enforced. (ST-09) AI Trade Advisor Widget — fixed-position floating chat button (bottom-right); expands to 350×480px panel; display-only advisory; stateless per request; §13 compliant. Design sources: v6.2 additions listed above. Approved: Product Owner 2026-06-24. |
| 1.7 | 2026-05-15 | v3.5 design gate: (ST-03 IT-06) Paper Account Panel — collapsible panel below Strategy Compliance Panel in Table View; conditionally rendered when `ALPACA_PAPER_API_KEY` configured; displays US-market paper positions (ticker, paper entry price, current price, paper P&L $ and %, date opened, size); error state "Paper tracking temporarily unavailable"; hidden entirely when credentials absent. §13 compliant display-only. Design source: docs/ux_specs/paper-trading/ux_spec.md. Approved: Product Owner 2026-05-15. |
| 1.6 | 2026-05-14 | v3.4 design gate: (ST-05) Drawdown review prompt — amber banner above positions table when portfolio drawdown threshold breached; displays drawdown %, threshold, portfolio heat %, regime status, positions by lifecycle state counts; session-scoped dismissal; §13 compliant display-only. (ST-06) Concentration limits warning — amber summary card listing positions/sectors exceeding configurable thresholds; persistent (no dismiss); graceful degradation when DS-03 sector data absent. Design sources: v3.4 additions listed above. Approved: Product Owner 2026-05-14. |
| 1.5 | 2026-05-09 | v3.3 design gate: (ST-03) Arc 3 position lifecycle state badge — five-state set (GRACE/LOSING/PROFITABLE/EXIT ZONE/UNKNOWN) with days_in_state inline and next-trigger tooltip; (ST-05) Grace period alert zone at top of page for GRACE positions ≥ day 8; (ST-07) Trail Stop action and guided modal for PROFITABLE/EXIT ZONE positions. Design sources listed above. Approved: Product Owner 2026-05-09. |
| 1.4 | 2026-03-24 | ST-01 (BLG-FEAT-11, v2.3): §Strategy Compliance Panel — collapsible panel below Table View showing per-position ATR compliance data. Display-only. Design source: docs/design/2026-03-24__release-v2.3/compliance-panel/ux_spec.md. Approved: Product Owner 2026-03-24. Design gate: 2026-03-24__release-v2.3. |
| 1.3 | 2026-03-18 | (no change to positions.md — version increment noted for lineage) |
| 1.2 | 2026-02-26 | BLG-FEAT-06 (A-S08): Add `grace_days_remaining` column specification to Table View. Display format, null behaviour, and data source documented. Dependent on `position_endpoints.md` v1.8.3. |
| 1.1 | 2026-02-18 | Add Journal View. Tag filter. Expandable journal cards. View switcher. |
| 1.0 | — | Initial version. |

---

## Purpose & User Goals

The Positions page provides an overview of all **open positions**, including their performance, stop levels, days held, and journal information.
Its primary purpose is to help users:

- Monitor active trades
- Identify positions requiring attention (e.g., approaching stops, in grace period)
- Access entry/exit workflows
- Review or edit journal notes and tags (reading them across positions is on the Journal page, `journal.md`)
- Switch between the grid and table views

---

## Layout Structure

### View Switcher

A two‑way toggle enabling users to switch between:

1. **Grid View** – Card‑based layout showing key metrics
2. **Table View** – Detailed, sortable table of positions

**Which view opens (v2.49, ST-01, BLG-FE-385).** With no stored choice, the page opens on the Table view at every width; below `md` that view shows decision cards. The last choice is stored in the browser (`localStorage` key `positions.viewMode`, `table` or `grid`) and reused. Any other value, or blocked storage, opens the table. Design source: `docs/design/2026-12-31__release-v9.23/positions-table/decision_record.md` §1.

Each view replaces the entire main content area. Switching views does not trigger a new data fetch — the same position data drives both views. The page heading is always "Positions".

**Position notes link (v2.28, ST-05, BLG-FE-258):** the Journal View moved to the Journal page (`journal.md` §4, Position notes). In its place, a "Position notes" text link in the page header actions, before the Daily Monitor button, goes to `/Journal?section=notes`.

---

## Decision-First Table (v2.25)

**Design source:** `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §2–§4

> **§13 Compliance:** Display-only. The tiers apply the existing §7/§8 tests and the Risk Dashboard's existing stop-distance band. No new score, ranking signal or recommendation. "Action needed" reuses existing copy. Nothing submits an exit.

### Urgency Order

One shared module, `src/lib/positionUrgency.js` (`getUrgencyTier`, `compareByUrgency`), orders the Table view, the narrow-screen cards and the Grid view. First match wins:

| Tier | Name | Test |
|------|------|------|
| 0 | Split to confirm *(v2.30, ST-27, BLG-BE-223)* | A split detected on the position's ticker and not yet confirmed (§Split Detected State). Its stop and exit tests are paused, so it must not fall to tier 4 |
| 1 | Exit condition met | `getExitCondition(position).riskOff` (`src/lib/exitCondition.js`) |
| 2 | Stop reached | `isPostGraceStopBreach(position)` |
| 3 | Near stop | Post-grace, not tier 1–2, stop distance ≤ 5.0% (the `risk_dashboard.md` §6 rose band) |
| 4 | Other | Everything else, including every in-grace position |

**In-grace positions at or below their stop come first in tier 4** *(v2.45, ST-07, BLG-SPEC-233; Head of UX & Design, 2026-12-29)*: in tier 4, an in-grace position whose price is at or below its trailing stop (the breach test's comparison, without its grace condition) sorts first, by `grace_days_remaining` ascending, then ticker A–Z. Its Action needed cell reads "In grace: stop not enforced" (`text-xs text-app-warning`, the Monitor's wording), or "Grace ends today: price at or below stop" on its last day. The stop is not enforced in grace (`strategy_rules.md` §6), so this is order and wording only: no exit is suggested.

Otherwise, within a tier: stop distance % ascending, then ticker A–Z; a null distance sorts last in its tier. A deep link does not change the order. Headers are not sortable. A muted caption above the table reads "Sorted by what needs attention first" (`data-testid="urgency-caption"`).

### Split Detected State (v2.30 — ST-27, BLG-BE-223)

**Design source:** `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md` §2. The arithmetic is the `strategy_rules.md` split rule (ST-27 sub-step 1, Strategy Rules & System Intent Owner approval before the build); this section fixes only the display.

- **Action needed:** "Split detected — confirm adjustment", a link-styled button (`text-xs font-medium text-app-warning`, `data-testid="split-detected-{ticker}"`) that opens the confirmation dialog. Same line in Grid view and the narrow-screen cards.
- **Stop and To stop cells:** "Paused: split to confirm" (`text-xs text-app-muted`); no breach badge, no colour band. **P&L %:** the value with a muted "pre-split basis" second line.
- **Expanded row:** "{ratio} split on {effective date} ({source}). Stop alerts and exit suggestions are paused for this position until you confirm."
- **Confirmation dialog** (shared `Dialog`; focus trap; Escape = Cancel): title "Confirm {TICKER} {ratio} split"; a Before → After table for Shares, Entry price and Stop; "Cost unchanged: {cost}"; buttons "Confirm adjustment" (primary) and "Cancel". Confirm applies the adjustment in one request; the position then takes its normal tier.
- No "Not a split" option in v9.18. Cancel leaves the position in tier 0.
- **Non-whole share count (v2.31 — ST-27; Strategy Rules & System Intent Owner ruling 2026-11-23, `strategy_rules.md` §9.1):** when quantity × ratio is not whole (`split_pending.shares_after_is_whole` false), the dialog adds a "Post-split shares" input (`data-testid="split-shares-input"`) with the hint "{shares} × {ratio} is {exact}, not a whole number. Enter the share count your broker shows." Confirm adjustment stays disabled until a positive number is entered. Entry and stop are still ÷ ratio; the cost line reads "Cost: {before} → {after} (cash in lieu: {difference})" when the entered count is below the exact result, "Cost unchanged: {cost}" when equal, and "Cost: {before} → {after} (up {difference}: your count is above the exact {exact})" when above *(v2.49, ST-15, BLG-FE-330)* (before entry, "Cost before: {before}"). The count is sent as `shares`; a server refusal (more than 1 share from the exact result) shows its message in the dialog (`role="alert"`) and the dialog stays open.
- **Grid view (v2.31):** the card shows the same Action needed button with the expanded-row line under it, the stop tile reads "Paused: split to confirm" with no breach icon, and the P&L % has the "pre-split basis" line.
- **Focus (v2.31):** closing the dialog (Cancel, Escape or after a confirmation that keeps the row) returns focus to the button that opened it.
- **Exit while pending (v2.31):** `POST /positions/{position_id}/exit` returns `409` until the split is confirmed (`position_endpoints.md` v2.23.0), and the exit dialog shows that message. Monitor and Dashboard exit suggestions leave the position out (`getExitCondition` returns no condition while a split is pending).
- **Implementation (v2.31):** `src/components/positions/SplitConfirmDialog.js` (dialog, `SplitDetectedButton`, `splitPausedLine`), tier 0 `URGENCY_TIER.SPLIT_TO_CONFIRM` in `src/lib/positionUrgency.js`, `isSplitPending` in `src/lib/exitCondition.js`. Data: `GET /positions` `split_pending` (dialog figures, native) and `split_adjustments`. Tests: `tests/e2e/positions-split-detected.spec.js` (SC-SPL-01..09), `src/lib/positionUrgency.split.test.js`.
- **Notice (v2.32, ST-32):** a newly detected split also writes one `split_to_confirm` notification (`notifications.md` §Split to Confirm Row) and appears in the Dashboard Today list's Split to confirm group (`dashboard.md` §1B). Both link to §Split Deep Link.
- **Worked example:** 10 shares at 200.00 USD, stop 180.00, 2:1 split on day D, price 104.00. Before confirm: tier 0, stop cell paused, no breach. After: 20 shares at 100.00 (cost 2,000.00 unchanged), stop 90.00, tier 4 (13.5% to stop). Without this state, 104.00 < 180.00 would read as STOP REACHED.

### Split Applied Line

*Added v2.49 (ST-14, BLG-FE-329). Design source: `docs/design/2026-12-31__release-v9.23/splits-and-earnings/decision_record.md` §3.*

The expanded row shows one line per confirmed split, oldest first: "{ratio} split on {d MMM yyyy} applied: {before} → {after} shares, entry {before} → {after}" (`text-xs text-app-muted`, `data-testid="split-applied-{ticker}"`). Data: `split_adjustments` on `GET /positions`, with the entry prices before and after worked out by the server. No line while the split is pending (§Split Detected State) or when there is none.

### Split Deep Link

*Added v2.32 (ST-32, BLG-BE-231).*

**Design source:** `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §3.4.

`/Positions?split={position_id}`, handled with the existing `?exit=` and `?position=` parameters once positions have loaded, then removed (replace navigation):

| The position | Result |
|--------------|--------|
| Open, `split_pending` set | `SplitConfirmDialog` opens for it; on close, focus returns to the row's "Split detected — confirm adjustment" button |
| Open, split already confirmed | Acts as `?position={position_id}` (row scrolled to and highlighted) |
| Unknown id or closed | Parameter ignored |

### Stop Direction

*Added v2.32 (ST-19, BLG-UX-20).*

**Design source:** `docs/design/2026-12-10__release-v9.19/position-cues/decision_record.md` §2. **Product Owner decision, 2026-12-10:** record the indicator and its data need; do not build in v9.19. *(v2.49)* Built in v9.23 by ST-13 (BLG-BE-240) as written here, plus one rule: the cue is not shown when `stop_distance_run_date` is more than 4 calendar days old (UTC), so an old run is never called the last one.

- **Data source (before v9.23):** `GET /positions` returns today's price and stop, and `previous_stop` (written only when the stop moves). No earlier price or distance to stop is stored per position, so a direction since the last run cannot be computed.
- **Indicator, when built:** in the To stop cell, under the value, `text-xs`: "▼ {n} pts closer since last run" (`text-app-negative`), "▲ {n} pts further since last run" (`text-app-muted`), or "No change since last run" within ±0.25 points. The measure is the To stop % (§Stop Distance), compared with the value stored at the last nightly run. The arrow is `aria-hidden`; no composite score. Not shown in grace, while a split is pending, or before a run value exists.
- **Data (v9.23):** `positions.stop_distance_pct_at_run` and `stop_distance_run_date`, written by `run_nightly_trailing_stop_update()` for each open position it processes (a new DS migration). `GET /positions` returns both.

### Stop Distance

- **%:** `stop_distance_pct` on the `GET /positions` row *(v2.45, ST-06, BLG-SPEC-232)*: `(current price − trailing stop) ÷ current price × 100` in the position's native currency, from unrounded prices, rounded to 2 dp by the server and shown to 1 dp. It is the same basis and rounding as `risk_dashboard.md` §6.2, so both pages show the same figure. The near-stop tier and the colour bands below test the 2 dp value. `null` shows "—"; a pending split shows no distance, as before. The breach test (`isPostGraceStopBreach`, GBP values rounded to the penny) is unchanged, so within about a penny of the stop a row can read "Stop reached" beside "0.0%". Was: worked out in the browser from the penny-rounded GBP values.
- **R:** `(price − trailing stop) ÷ (entry − initial stop)`, all native, 1 decimal place. *(v2.41)* It is `stop_distance_r` on the `GET /positions` row, from unrounded prices like §Open R; "—" when it is null (no usable initial stop). A position with no stored trailing stop uses its initial stop in every stop field.
- **Cell:** "{x.x}R · {y.y}%", `data-testid="stop-distance"`. ≤ 5% `text-app-negative`, ≤ 15% `text-app-warning`, otherwise `text-app-fg`.
- **In grace:** "Not enforced (grace)", `text-xs text-app-muted`, no colour band (as `risk_dashboard.md` §6.2a).

### Default Columns

Expand chevron · **Ticker** (with market pill; *v2.37:* the "Outside ranking" marker under it, §Month-End Ranking) · **Price** (with stale marker) · **Stop** (trailing stop, breach badge, frozen indicator; in grace "Not enforced (grace)") · **To stop** · **P&L %** · **Open R** (*v2.37*, §Open R) · **Action needed** · Actions (unchanged icon buttons).

**Action needed** (`data-testid="action-needed"`): tier 0 "Split detected — confirm adjustment" (§Split Detected State); tier 1 the existing "RISK OFF" pill; tier 2 the existing "STOP REACHED" pill; tier 3 "Near stop" (`text-xs font-medium text-app-negative`); in grace with `grace_days_remaining = 1` "Grace ends today" (`text-xs text-app-warning`); in grace with the price at or below the stop, the §Urgency Order text *(v2.45)*; otherwise "—".

### Expanded Row

The chevron (`aria-expanded`, `aria-controls="position-detail-{id}"`, `aria-label="Show details for {TICKER}"`) opens a full-width row `data-testid="position-detail"` with a label/value grid (2 columns below `lg`, 4 at `lg`): Entry price · Initial stop · Shares · P&L (GBP) · Days held · State (lifecycle badge) · Grace (days-remaining pill) · Earnings · Alerts · Last reviewed · Momentum ranking (*v2.37*, §Month-End Ranking) · stop provenance line. Collapsed by default; several may be open; not persisted; a `?position=` deep link opens its row. No animation.

### Month-End Ranking

*Added v2.37 (v9.21 design gate). Design source: `docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md`. Product Owner decision 2026-12-22: no rank number.*

Shows, before month end, which holdings are outside the momentum ranking that the month-end rebalance exit (`strategy_rules.md` §8.4) tests.

- **Data:** each `GET /positions` row carries:
  - `in_top_ranking`: bool, or null when no run has ever completed.
  - `momentum_rank`: the holding's 1–5 place in the latest run's stored ranking, or null. It is not displayed.
  - `ranking_run_date`.
  - `next_rebalance_date` and `trading_days_to_rebalance`, both from the month-end job's own last-trading-day helper for the row's market. *(v2.38)* The job often starts after midnight UTC: until it has evaluated a month-end, for up to 7 days, that date stays and the count is 0.

  The browser never computes a month-end date.
- **Outside:** `in_top_ranking === false`, and none of these: `getExitCondition` returns `riskOff` or `stopBreach` (that condition governs), or a split is pending. The shared predicate is `isOutsideRanking` (`src/lib/exitCondition.js`). It applies in grace.
- **Marker:** under the ticker (Table view, Grid card and, *v2.38*, the narrow decision card), an "Outside ranking" text button, `text-xs font-medium text-app-warning`, `data-testid="outside-ranking-{ticker}"`. It is focusable and has the `StaleMarker` hover/focus/tap tooltip: "Not in the latest momentum ranking ({d MMM yyyy} run): the top 5 tickers by 12-month momentum that are above their 200-day average in a risk-on market. If it is still outside on {d MMM yyyy}, it meets the month-end rebalance exit condition."
- **Expanded row:** "Momentum ranking" reads one of:
  - "In ranking ({d MMM} run)"
  - "Outside ranking ({d MMM} run)"
  - "Outside ranking — {risk-off | stop reached | split to confirm} applies"
  - "Not available" (no run)
- **Header:** the description reads "{n} active positions · Next month-end rebalance: {EEE d MMM yyyy}" (`data-testid="next-rebalance-date"`). When the markets' dates differ: "US {EEE d MMM} · UK {EEE d MMM}". There is no line with no open positions.
- The urgency order is unchanged; the marker sets no tier.
- **§13:** display only. It shows the state of an existing strategy test; nothing is labelled a recommendation before the evaluation day, and no rank or score is displayed.
- **Worked examples and dependent states:** design record §6.3–§6.4.

### Open R

*Added v2.37 (v9.21 design gate). Design source: `docs/design/2026-12-22__release-v9.21/open-r/decision_record.md`. Product Owner decision 2026-12-22: native price basis.*

- **Formula:** `(current_price_native − entry_price) ÷ (entry_price − initial_stop)`, all native. *(v2.39)* It is `open_r` on the `GET /positions` row, computed from unrounded prices: the row's own prices have 2 dp, which misstates R for a share priced under £1. It is the same formula as Trade History's R-Multiple column (`trade_history.md` §R-Multiple Column), so a closed trade's R equals its last Open R at the exit price. No FX enters it. `src/lib/openR.js` (`computeOpenR`) adds the reason when it is null.
- **Format:** `formatR`, signed 2 dp ("+0.85R"). Positive `text-emerald-700 dark:text-emerald-400`, negative `text-rose-700 dark:text-rose-400`, zero neutral. Cell `data-testid="open-r"`, right-aligned, after P&L %. Grid card: an "Open R" tile after P&L %.
- **Cannot be computed:** "—" (`text-app-muted`) with a `text-xs text-app-muted` reason below it. First match wins: "Split to confirm" (split pending), "No initial stop" (null or ≤ 0), "Stop at or above entry", "No price".
- A stale price still shows the figure; the Price cell's marker explains it. The figure is shown in grace.
- **Width** *(v2.39)*: the table's cells use `px-3` instead of the shared `px-6`, so nine columns fit a 1280px page and the row's actions stay on screen.

---

## Warning Strip (v2.25)

**Design source:** as §Decision-First Table, §6

One `PositionsWarningStrip` (`data-testid="positions-warning-strip"`, `role="region"`, `aria-label="Warnings"`) replaces `MetricsStalenessIndicator`, `DrawdownReviewPrompt`, `ConcentrationLimitsWarning` and `GracePeriodAlertZone` stacked between the header and the view content. It renders only when at least one warning is active.

| Order | Entry (`data-testid`) | Summary line | Expands to |
|-------|----------------------|--------------|------------|
| 1 | `warning-entry-drawdown` | "Drawdown review: {current}% against a {threshold}% threshold" | `DrawdownReviewPrompt` content, unchanged |
| 2 | `warning-entry-concentration` | "Concentration limit exceeded: {n} breach(es)" | `ConcentrationLimitsWarning` content, unchanged |
| 3 | `warning-entry-grace` | "{n} position(s) in grace · next ends {dd MMM}" | §Grace Period View (before ST-04: the §Grace Period Alert Zone content) |
| 4 | `warning-entry-staleness` | The indicator's one-line text, only when the data is 4 hours old or more *(v2.45)* | `MetricsStalenessIndicator` detail, unchanged |

Each entry: icon in the warning's existing accent colour, summary line, and a "Show details" / "Hide details" button (`aria-expanded`, `aria-controls`). All start collapsed, except that `?grace=open` opens the grace entry. Surface `bg-app-raised border border-app-line rounded-xl`, entries divided by `border-app-line`. The per-warning `role="alert"` live regions are removed. No animation. No new API call.

**Only real warnings (v2.45, ST-10, BLG-SPEC-236; Product Owner, 2026-12-29).** The staleness entry is active only when `isMetricsStale` holds (last sync 4 hours old or more). Data under 4 hours old shows nothing on this page. With fresh data and no other entry, the strip does not render.

**When a check cannot run (v2.45, ST-11, BLG-SPEC-244; Product Owner, 2026-12-29).** A failed source must not look like "no warning". Failed means the request failed after its retries, the response was not 2xx, or it had no `data` object.

| Entry | While loading | When its source fails |
|-------|---------------|-----------------------|
| Drawdown | Nothing | "Couldn't check the drawdown limit." with a "Retry" text button |
| Concentration | Nothing | "Couldn't check the concentration limits." with a "Retry" text button |
| Grace | Nothing | `GET /positions` failed: §Grace Period View, stand-in rows. `GET /positions/grace-period-alerts` failed: rows show without their trade plan line, as before. Neither has answered and the alerts failed *(v2.47)*: "Couldn't check the grace periods." with a "Retry" text button that asks the alerts again |
| Staleness | Nothing | Nothing: with no last-sync time there is no age to state |

A failed entry keeps its place in the order and has no Show details button: a muted `AlertCircle` icon and `text-sm text-app-muted` text, `data-testid="warning-entry-{kind}-failed"`. Retry refetches that source only and is named "Retry drawdown check" or "Retry concentration check".

---

## Grace Period View (v2.25)

**Design source:** as §Decision-First Table, §5

`GracePeriodView` (`data-testid="grace-period-view"`) is the only component in the app that renders per-position grace detail. It is the expanded content of the §Warning Strip grace entry.

- **Lists exactly the open positions in grace** *(v2.45, ST-09, BLG-SPEC-235)*: those for which `isInGrace` holds (`grace_period === true` from `GET /positions`), joined to `GET /positions/grace-period-alerts` for the trade plan summary. Order: `grace_days_remaining` ascending, then ticker. A position whose grace has ended is not listed, even if its stored state is still GRACE. The strip's count is the number of rows, and equals the Risk Dashboard panel's and Dashboard Card 3's count for the same data. **Stand-in rows:** only while `GET /positions` is loading or has failed, the alerts with `grace_days_remaining` of 1 or more supply the rows.
- **Row** (`data-testid="grace-row-{position_id}"`, v2.45, ST-08, BLG-SPEC-234; was the ticker, which two positions can share): ticker linking to `/Positions?position={id}` · "Day {min(11 − grace_days_remaining, 10)} of 10" · the sentence below · the trade plan block (Thesis, Stop, R-target) or "No trade plan linked." · "View Trade Plan" link when linked.
- **Sentence (v2.45, ST-08 and ST-09):** n = `grace_days_remaining`, and n = 1 is the last day, so a value n ends in n − 1 days, as `risk_dashboard.md` §5.2 counts it.
  - n = 1: "Your grace period ends today. The trailing stop applies from the next session."
  - n = 2: "Your grace period ends in 1 day. Review your original thesis before the window closes."
  - n ≥ 3: "Your grace period ends in {n − 1} days. Review your original thesis before the window closes."
  - n is null: "Your grace period is ending. Review your original thesis before the window closes."
  - The "Grace period has ended…" sentence is removed: no such row is listed.
- Rows with `grace_days_remaining ≤ 2` keep the amber accent (left border, `text-app-warning` day label).
- **No dismiss.** The `grace_alert_dismissed_*` keys are no longer read.
- **Deep link:** `/Positions?grace=open` opens the grace entry and scrolls it into view (instant). The parameter is then removed (replace), so following the link again opens the entry again *(v2.49, ST-10, BLG-FE-292)*.
- **Not grace detail, so unchanged elsewhere:** the days-remaining pill (now in the expanded row), Dashboard Card 3's count and next-expiry line, the Today list's "Grace ends today" rows, and the Risk Dashboard's "Not enforced (grace)" cells.
- **Other surfaces link here:** Dashboard Card 3 (`dashboard.md` v4.2) and the Risk Dashboard Grace panel (`risk_dashboard.md` v0.1.16 §5) → `/Positions?grace=open`.

---

### Table View (default)

> **v2.25 (v9.17, ST-01):** the column set below is the full field list. From ST-01 the table shows six of them by default and the rest in an expandable row; see §Decision-First Table above for order, columns and expansion.

Displays each open position as a row with:

- Ticker
- Market flag (US / UK)
- Entry price (native currency)
- Current price (native currency) *(followed by the stale marker when `price_is_stale` is true — v2.21, see §Stale Price Marker)*
- Initial Stop *(renamed from "Stop"; shows £0.00 / $0.00 during grace period)*
- Trail Stop *(v6.2 — ST-02; see §Trailing Stop Column)*
- Shares (supports fractional values)
- P&L (GBP)
- P&L %
- Days held
  - Grace period indicator if under minimum hold days
- Status (lifecycle state badge — see §Position Lifecycle State Badge)
- Grace Days Remaining *(BLG-FEAT-06)*
- Alerts *(v6.2 — ST-05; see §Alerts Column)*
- Tags (as colored pills)
- Actions:
  - **Exit** (opens exit modal)
  - **View Trail** (opens the read-only trail stop modal — see §Trail Stop Action; visible only for PROFITABLE/EXIT ZONE positions)
  - **Recheck Compliance** *(v6.9 — ST-01; see §Compliance Recheck Panel)*
  - **View Journal** (opens position detail modal)

---

#### Position Lifecycle State Badge (v3.3 — ST-03 IT-01)

**Design source:** docs/design/2026-05-09__release-v3.3/position-lifecycle-display/ux_spec.md

**Data sources:** `position_state`, `days_in_state` from `GET /positions` (Arc 3 fields).

**Column label:** "Status" (replaces prior GRACE/PROFITABLE/LOSING badge set).

**Badge format:** `STATE — Nd` (e.g. "GRACE — 3d"). **Superseded for GRACE (v9.10, ST-12):** the GRACE badge reads `GRACE — Day {n} of 10`, n = min(11 − `grace_days_remaining`, 10), the grace view's label *(v2.47, ST-08; the user, 2026-12-30; it read "{n}d left" before)* (calendar days, `strategy_rules.md` §6.2), falling back to plain "GRACE" when `grace_days_remaining` is null. See §Grace Precedence and UNKNOWN Reasons below.
- Filled pill, white text on state colour
- Width: content-fit

**State colour scheme:**

| State | Colour | Hex |
|-------|--------|-----|
| GRACE | Blue | `#2563EB` |
| LOSING | Red | `#DC2626` |
| PROFITABLE | Green | `#16A34A` |
| EXIT ZONE | Purple | `#7C3AED` |
| UNKNOWN | Grey | `#6B7280` |

**Tooltip (hover/focus on badge):**

| State | Tooltip |
|-------|---------|
| GRACE | ~~"Exits grace when position moves > 0.5 ATR or after 10 trading days"~~ → (v9.10; day count v2.47) "Grace period: Day {n} of 10. The stop is tracked but not enforced until the grace period ends (10 calendar days, §6)." |
| LOSING | ~~"Exits when price rises above entry by 0.5 ATR"~~ → (v9.10 ST-11) "Past grace with P&L at or below zero: wide stop (§7.2). Becomes PROFITABLE when the price rises above entry." |
| PROFITABLE | ~~"Advances to Exit Zone when P&L reaches 2R target"~~ → (v2.27, ST-19, BLG-SPEC-202) "Advances to Exit Zone when the price is well above the initial risk taken. The app's lifecycle labels mark this; it is not a strategy rule." |
| EXIT ZONE | ~~"Position has reached R-target. Review stop or exit."~~ → (v2.27, ST-19) "The price is well above the initial risk taken. Review the stop or exit." |
| UNKNOWN | (v9.10) By backend reason. See §Grace Precedence and UNKNOWN Reasons below. The prior "Set a stop and R-target…" copy is retired. |

**Exit Zone tooltips state no number (v2.27, ST-19, BLG-SPEC-202).** `strategy_rules.md` defines no R-multiple rule; the 2R test exists only in `backend/services/position_lifecycle_service.py`. The Strategy Rules & System Intent Owner chose option (b) of the design record §7 on 2026-11-12 (RISK-05): reword without a number, with no `strategy_rules.md` §11 entry and no `src/constants/strategy.js` constant. Design source: `docs/design/2026-11-11__release-v9.17/positions-decision-first/decision_record.md` §7.

**The Exit Zone threshold is a fixed 2R (v2.45, ST-16, BLG-SPEC-239; the user, in session, 2026-12-29).** The badge does not follow the linked trade plan's R target. `strategy_rules.md` sets no profit target, so the badge is a display marker that means the same on every position. The threshold is a named constant in `backend/services/position_lifecycle_service.py`, not a bare literal. Nothing shown changes.

**Null handling:** If `position_state` is null (pre-Arc 3 position pending back-fill), display UNKNOWN badge. Never display a dash or empty cell.

**§13 constraint:** Display-only. No automated recommendation generated from state display.

**Accessibility:** Badge has `aria-label="Position state: {STATE}, {N} days in state"`. Colour is never the sole differentiator — state label text is always present.

**Grace Precedence and UNKNOWN Reasons (v9.10 — ST-12, BLG-FE-196).** Design source: `docs/design/2026-10-06__release-v9.10/lifecycle-badge-grace-calendar-days/decision_record.md`.

- **Post-grace states follow §9 (v9.10 — ST-11, BLG-SPEC-185):** after grace the badge is LOSING when the native price is at or below entry and PROFITABLE above it, the same test that selects the §7.2 stop multiplier. EXIT ZONE is a PROFITABLE position at or beyond entry + 2R. There is no neutral zone. See `docs/specs/position_lifecycle_states_registry.md` §Relationship to strategy_rules.md §9.
- **Grace precedence:** while `grace_period` is true, the state is GRACE regardless of price relative to entry. The backend classifies grace first, using the same calendar-day rule as `grace_period`; the frontend does not re-derive it.
- **`aria-label` (GRACE):** "Position state: GRACE, Day {n} of 10" *(v2.47)*.
- **UNKNOWN tooltip**, by the backend reason field `lifecycle_reason` (finalised in `position_endpoints.md` v2.9.0 / `openapi.yaml` by ST-12):

| Reason | Tooltip |
|--------|---------|
| `missing_data` | "No lifecycle state: price or entry data is missing for this position." (v9.10 ST-11: ATR is no longer an input, so it is not named.) |
| ~~`flat_after_grace`~~ | Removed (v9.10 ST-11). §9 governs post-grace, so this case no longer occurs and the value is dropped from the contract. An unrecognised reason falls back to the null/absent tooltip. |
| null / absent | "No lifecycle state is available for this position." |

**Review-cadence is not a lifecycle state (v7.1 — ST-04, BLG-BE-61):** The position review-cadence nudge (`last_reviewed_at`, §Last Reviewed Column) is a metadata annotation only — a display flag tracking when a human last looked at a position — and does not participate in this state machine. The lifecycle state machine remains exactly the 4 states above (GRACE → LOSING → PROFITABLE → EXIT ZONE, with UNKNOWN as a display fallback for null/pending back-fill, not a 5th reachable state). A stale/flagged review status has no bearing on `position_state` or `days_in_state`, does not gate any transition between the 4 states, and is computed and stored entirely independently (`last_reviewed_at` on the `positions` row vs. `position_state`/`days_in_state` derived from price/stop logic).

---

#### Grace Days Remaining Column

**Data source:** `grace_days_remaining` from `GET /positions` (`position_endpoints.md` v1.8.3).

**Display when in grace period** (`grace_days_remaining` is an integer):
Display the string `"Day {min(11 − grace_days_remaining, 10)} of 10"` *(v2.45, ST-08: the one day convention on this page; it gives the same number as the former `holding_days + 1` throughout grace)*.

Examples:
| `grace_days_remaining` | Display |
|----------------|---------|
| 10 | Day 1 of 10 |
| 9 | Day 2 of 10 |
| 5 | Day 6 of 10 |
| 1 | Day 10 of 10 |

**Display when not in grace period** (`grace_days_remaining` is null):
Display a dash (`—`) or leave the cell visually empty. Do not display `"Day 0 of 10"`, `"0"`, or `"null"`.

**Column visibility:** Always present in the Table View for all open positions. The column is not hidden when a position is post-grace — the cell simply shows a dash.

**No sorting required.** This column is informational only; sorting is not required for v1.6.1.

---

### Grid View

*(v2.49, ST-01, BLG-FE-385)* In grace, the card's stop tile reads "Not enforced (grace)", the same text as the table, not a stop price.

Cards show a summarized snapshot of each position including:

- Ticker & market
- Entry vs current price *(stale marker after the current price when `price_is_stale` is true — v2.21)*
- P&L
- Stop level
- Days held
- Tags
- Alert badges (Trail Stop breach, RISK OFF, Gap Risk — *v6.9 addition, see §Alerts Column*)
- Last Reviewed indicator *(v7.0 addition, see §Last Reviewed Column)*
- Quick links to exit, recheck compliance *(v6.9 — ST-01)*, or view notes

Designed for readability and scannability.

---

### Journal View

> **Superseded by `journal.md` §4 (v2.28, ST-05, BLG-FE-258).** This view is no longer on Positions; it is the Journal page's Position notes section. The text below stays as the content reference `journal.md` §4 cites. Where `journal.md` v1.1 differs (closed positions come from `GET /trades`; P&L shown in GBP; the "no results match" state), `journal.md` governs.

The Journal View is a dedicated reflection interface accessible from the view switcher. It exists to support trade review, pattern recognition, and learning — the user's goal here is different from the Table and Grid views. They are not monitoring live positions; they are reading their own documented reasoning and outcomes.

#### Scope

- Shows **all positions** — both open and closed — unlike Table and Grid views which show only open positions.
- No live price refresh is needed. The data is sourced from the same position dataset already held by the page.

#### Filter Bar

The filter bar appears above the timeline and contains four independent filters that combine (AND logic — a position must satisfy all active filters):

| Filter | Type | Behaviour |
|--------|------|-----------|
| **Search** | Text input | Searches entry note and exit note content. Case-insensitive. Hides positions with no match in either note field |
| **Tag filter** | Multi-select dropdown | Selecting one or more tags hides positions that do not have at least one of the selected tags. Selected tags appear as dismissible pills below the dropdown |
| **Win / Loss** | Single-select (All / Winners / Losers) | Winners: P&L ≥ 0. Losers: P&L < 0. Defaults to All |
| **Date range** | From / To date inputs | Filters on entry date. Either bound is optional |

Active tag selections persist as dismissible pills below the filter row, allowing users to see and clear individual tag selections without reopening the dropdown.

Clearing all filters returns the full position list. Filters do not persist across view switches or page reloads.

#### Position Cards (Timeline Layout)

Positions are displayed as a vertical timeline of cards, ordered with the most recently entered position first.

Each card always shows:
- **Ticker** and market badge
- **CLOSED** badge (for closed positions only)
- **Entry date**
- **P&L badge** — profit/loss amount with percentage, color-coded (green / red). For open positions, reflects current unrealised P&L. For closed positions, reflects realised P&L
- **Entry note** — displayed in full if present. No truncation in this view; the Journal View is a reading experience
- **Tags** — all tags displayed as pills

For **closed positions only**, an expand control appears at the bottom of the card if an exit note exists:
- Label: "Exit Details" with chevron icon and the exit date shown on the right
- Clicking expands to reveal the exit note beneath
- The section collapses and expands with animation
- Only one position's exit details can be expanded at a time

#### Empty States

Two distinct empty states:

- **No positions at all**: Shown when the user has no positions of any kind. The card should explain the view is empty and offer a path to enter a position.
- **No results match current filters**: Shown when positions exist but none match the active filter combination. The message should indicate filters are hiding results and make it easy to clear them. Does not offer a "enter new position" action — the user is in a review context, not an entry context.

---

---

## Grace Period Alert Zone — Superseded

> **Superseded by §Grace Period View (v2.26, ST-04, BLG-FE-257, v9.17).** The alert cards, their ≤ 2-days-left trigger, the one-card-per-alert layout, the Dismiss button and the `grace_alert_dismissed_{position_id}` session keys are removed. §Grace Period View lists every in-grace position with no dismiss, as the expanded content of the §Warning Strip grace entry. Two parts carry over unchanged: the day convention ("Day {min(11 − grace_days_remaining, 10)} of 10", entry day = Day 1) and the body copy, including the `grace_days_remaining = 0` sentence. The full v3.3–v2.25 text of this section is in version control (`git log -p -- docs/specs/frontend/pages/positions.md`). Data source unchanged: `GET /positions/grace-period-alerts` (`grace_period_alert_endpoint.md`) supplies the trade plan summary.

---

## Trail Stop Action (v3.3 — ST-07 IT-03; revised v2.16 — ST-10, BLG-BE-159)

**Design source:** docs/design/2026-05-09__release-v3.3/stop-management-workflow/ux_spec.md; **v2.16:** `docs/design/2026-10-12__release-v9.12/trail-stop-action/decision_record.md`; **v2.22:** `docs/design/2026-11-03__release-v9.15/trail-stop-modal-wording/decision_record.md`

> **v2.18 — ruled: read-only (ST-10, BLG-BE-159).** Before v2.16 this section said the confirm button "calls `PUT /positions/{id}`", and the shipped code called `PATCH /positions/{id}`. Neither route existed, so every apply failed. The Strategy Rules & System Intent Owner ruled on 2026-10-13 (ESC-EXEC-20261013-06) that a user may not set or raise a stop manually: under the §7.3 ratchet a manual raise becomes a permanent, user-chosen floor, which §13.2 excludes, and the modal's formula is not the §7.2 live formula (§12.3). The modal is a read-only comparison. No stop-write route exists.

### Trail Stop Button

- Placement: Actions column, after "Exit", before "View Journal"
- Label (title and accessible name of the icon button): **"View Trail"**
- Style: secondary (outlined)
- **Shown** for positions where `position_state` is `PROFITABLE` or `EXIT ZONE`
- **Disabled** (with tooltip "No stop is recorded for this position yet, so there is no trail to compare." — v2.22, ST-17; was "No current stop set. Add a stop to use trail management.", which implied a manual action the read-only ruling excludes) when `current_stop` is null
- **Hidden** for GRACE, LOSING, UNKNOWN states

### Trail Stop Modal

Opened by clicking the enabled button. Data source: `GET /positions/{id}/stop-trail`.

**Modal header:** "View Trail — {TICKER}" (v2.22, ST-17; was "Trail Stop — {TICKER}")

**Data rows:**

| Label | Source | Format |
|-------|--------|--------|
| Current Stop | `current_stop` | Native currency, 2dp |
| ATR Trail Stop | `atr_trail_stop` | Native currency, 2dp |
| Difference vs current stop (v2.22, ST-17; was "Raise by") | `trail_difference` | "+£X.XX" (positive) or "−£X.XX" (negative, `text-amber-700 dark:text-amber-400`) |
| Trail in R | `trail_r_terms` | "+X.XR" |

**Footnote (static, v2.45, ST-14, BLG-FE-270):** "ATR trail stop = current price − (ATR multiplier × 14-day ATR). The multiplier depends on whether the position is in profit or at a loss. In profit, the stop is never below your entry price." No literal multiplier. The view opens only for PROFITABLE and EXIT ZONE positions, but the price can fall below entry after the state was stored, so the text covers both. `atr_trail_stop` is the value `calculate_trailing_stop` produces from the same inputs, floor included, so when the floor binds the row shows the entry price.

**Behaviour:**
- No label or control may propose a lower stop. The former "Lower stop to {value}" and "Update stop to {value}" labels are removed (§7.3).
- When `trail_difference ≤ 0`: no apply control. Note (`data-testid="trail-stop-no-raise-note"`, `text-xs text-slate-600 dark:text-slate-400`): "The ATR trail stop is at or below your current stop. Stops never move down, so there is nothing to apply."

**Read-only (no manual stop change):**
- No confirm button. Controls: "Close" (secondary), Escape, ✕.
- Note under the footnote (`data-testid="trail-stop-readonly-note"`): "The system updates stops automatically when positions load and each night. This view is for reference only."

**Dismiss:** "Close" (secondary); Escape key; ✕ button (accessible name "Close") — no change made.

**§13 constraint:** System presents the calculation; the human only reviews it. No manual or automated stop update from this modal.

---

## Compliance Recheck Panel (v6.9 — ST-01 BLG-FEAT-64)

**Design source:** docs/design/2026-07-10__release-v6.9/on-demand-compliance-recheck/ux_spec.md

### Recheck Compliance Button

- Placement: Actions column (Table View) / card footer (Grid View), after "View Trail", before "View Journal"
- Label: "Recheck Compliance"
- Style: secondary (outlined)
- **Shown** for all open positions in Table View and Grid View
- Loading state: inline spinner, button disabled during request

### Compliance Recheck Panel (Modal)

Opened by clicking "Recheck Compliance". Data source: `GET /positions/{id}/compliance-recheck`.

**Modal header:** "Compliance Recheck — {TICKER}" with overall status badge (Pass / Warn / Fail — same palette as `PreEntryValidationPanel`).

**Context line (static):** "Checked against current conditions, not entry-time."

**Check list:** the same 5 SI-01 rules, labels, and pass/warn/fail iconography already canonical in `PreEntryValidationPanel` (`src/pages/TradePlan.js`), evaluated against current regime/signal/heat/sizing state rather than the entry-time snapshot:

| Rule Key | Display Label |
|----------|---------------|
| `regime_gate` | Regime Gate |
| `cash_constraint` | Cash Constraint |
| `sector_concentration` | Sector Concentration |
| `earnings_proximity` | Earnings Proximity |
| `sizing_validity` | Sizing Validity |

**Override acknowledgement:** checkbox "I acknowledge the advisory result" shown only when overall status is Warn or Fail — display-only, session-local, not persisted (no state change on the position).

**All-pass affirmation (v2.7 — ST-02, BLG-FE-105):** when `overall_status === "pass"`, an affirmation line is shown in the same layout slot the acknowledgement block occupies for Warn/Fail — text **"All 5 checks passed — no action needed."**, `text-emerald-400` (existing pass colour token, no new colour introduced), plain text with no interactive element. Design source: `docs/design/2026-08-04__release-v8.2/compliance-recheck-all-pass-state/decision_record.md`.

**States:**

| State | Panel |
|-------|-------|
| Loading | Spinner in modal body, header shows ticker only |
| Success | Full check list |
| Error | "Recheck unavailable — try again" with retry button |

**Dismiss:** ✕ button, click-outside, or Escape — no persisted state change; this is a point-in-time check only.

**§13 constraint:** Re-application of the existing deterministic SI-01 rule set against current inputs — no new statistical model, scoring, or automated action. Does not replace or duplicate SI-02 (drift detection).

**Accessibility:** Modal is keyboard-navigable with focus trap. Status badge and each check-item carry `aria-label` text equivalents — colour/icon is never the sole differentiator.

---

## Paper Account Panel (v3.5 — ST-03 IT-06)

**Design source:** docs/ux_specs/paper-trading/ux_spec.md

**Placement:** Collapsible panel appended below the Strategy Compliance Panel in Table View only. Hidden in Grid View.

**Conditional rendering:** Panel rendered only when `ALPACA_PAPER_API_KEY` is configured. When credentials are absent, `GET /portfolio/paper-positions` returns `{"paper_tracking_enabled": false}` and the panel is not rendered — no unconfigured state visible to the user.

**§13 constraint:** Display-only tracking view. Positions created only by human action via primary system workflow. No automated order execution.

### Panel Header

- Label: **"Paper Account"**
- Sub-label (static, muted): "Hypothetical tracking — US market positions only. Not real capital."
- Expand/collapse chevron. Default: expanded when positions present; collapsed when no positions.

### Paper Positions Table

| Column | Source Field | Format |
|--------|-------------|--------|
| Ticker | `ticker` | Uppercase |
| Paper Entry | `paper_entry_price` | USD to 2dp |
| Current Price | `current_market_price` | USD to 2dp |
| Paper P&L ($) | `paper_pnl_usd` | Signed USD, 2dp; green if positive, red if negative |
| Paper P&L (%) | `paper_pnl_pct` | Signed percentage, 2dp; green if positive, red if negative |
| Date Opened | `date_opened` | `DD MMM YYYY` |
| Size | `position_size` | Integer or decimal shares |

### Empty State (credentials configured, no paper positions)

Message: "No paper positions tracked. Open a US market position to begin tracking." Panel collapsed by default.

### Error State

When `GET /portfolio/paper-positions` returns 5xx or timeout: display **"Paper tracking temporarily unavailable."** (muted, no icon). Does not break the Positions page.

### API Dependency

| Endpoint | Purpose |
|----------|---------|
| `GET /portfolio/paper-positions` | Returns paper account positions with P&L comparison. Returns `{"paper_tracking_enabled": false}` when credentials absent. |

---

## Trailing Stop Column (v6.2 — ST-02)

**Design source:** docs/design/2026-06-24__release-v6.2/trailing-stop-display/ux_spec.md

**Data source:** `current_trailing_stop` from `GET /positions` (new field; nightly update by ST-01). **Correction (v8.9 — ST-02, BLG-BE-103):** `current_trailing_stop` is GBP-converted for US-market positions — it does not satisfy the "Display format: Native currency" rule below on its own. The frontend renders `current_trailing_stop_native` (added v8.9) instead; `current_trailing_stop` remains in the response for GBP-basis consumers (e.g. portfolio-level aggregation) but must not be paired with the native currency symbol.

**Column label:** "Trail Stop" (added after "Initial Stop" — existing "Stop" column renamed).

**Display format:** Native currency, 2dp (matches Initial Stop format). Null: dash ("—"). Prior to v8.9 this was violated for US-market positions — see Data source correction above.

**Breach Badge:**

Shown when `current_price ≤ current_trailing_stop`:

| Element | Spec |
|---------|------|
| Label | "⚠ BREACH" |
| Background | `#C2410C` (orange-700, 5.18:1 with white text; `#EA580C` gave 3.56:1) *(v2.47)* |
| Text | White, weight 500, 11px |
| Shape | Rounded pill |
| Placement | Below trailing stop value in same cell |
| `aria-label` | "Trailing stop breach: current price is at or below trailing stop level" |

Not shown when price is above trailing stop (no reserved space).

**Grid View:** Trailing stop value shown in card summary alongside Initial Stop. Breach: ⚠ icon appended inline (icon only, no pill), on the badge's own test, so never in grace *(v2.47, ST-07)*. An in-grace card at or below its stop shows the §Urgency Order text instead: "In grace: stop not enforced", or "Grace ends today: price at or below stop" on its last day.

**§13 constraint:** Display-only. No automated action.

### "Why Is My Stop Moving" Explainer Tooltip (v7.9 — ST-05, BLG-FEAT-87)

**Design source:** docs/design/2026-07-27__release-v7.9/trailing-stop-explainer-tooltip/ux_spec.md

**Placement correction (implementation, agent-mediated Head of UX & Design review):** the section above (v6.2) describes a separate "Trail Stop" column "added after 'Initial Stop' — existing 'Stop' column renamed." The shipped Table View does not have this — `Positions.js` renders a single combined **"Stop"** header (`title="Initial stop (entry) / Current trailing stop (computed)"`), and Grid View's tile (`PositionCard.js`) has no standalone "Trail Stop" label either, only an "Init: {value}" subtext above the trailing-stop value. This is a pre-existing spec/implementation gap from v6.2, not introduced by this story — noted here rather than fixed, since restructuring the Stop column is out of this story's scope (a display-only tooltip addition). The info icon was placed on the actual anchors available: immediately after the combined "Stop" header text (Table View), and inline with the "Init:" subtext line in the tile (Grid View) — closest faithful placement to "next to the Trail Stop element" given what the real UI has.

An info icon (`ⓘ`) hover or keyboard focus reveals a static tooltip explaining the profit-aware stop logic (§7.2) and the never-loosens stop-movement rule (§7.3), reviewed against `strategy_rules.md` §7 for accuracy. One tooltip per view covers all rows — not a per-row/per-position value. Tunable parameters (`InitialATRMultiplier`, `ProfitATRMultiplier`) are not surfaced in the copy; the explainer describes behaviour, not internal constants subject to change control (§12).

No API dependency — static client-side text, no loading/error state.

**Copy change (v9.10, ST-06):** the sentence "ATR is recalculated daily (14-day period)." is replaced with "ATR (14-day) is recalculated when positions load and by a nightly update. Each stop's details show when it was last recalculated." The row-specific recalculation event is shown only in the per-row tooltip below.

### Stop Provenance Line and Per-Row Stop Details (v9.10 — ST-06, BLG-FE-193)

**Design source:** `docs/design/2026-10-06__release-v9.10/stop-cell-provenance/decision_record.md`

**Data sources:** `atr_value`, `active_atr_multiplier`, `stop_calculated_at` (v9.9, `BLG-BE-135`); `atr_source` (ST-02, optional); `stop_calculation_source` (`on_load` | `nightly` | `null`; `position_endpoints.md` v2.10.0, ST-01 BLG-BE-138), which records which path last recalculated the stop.

**Implementation:** `src/components/positions/StopProvenance.js` (`StopProvenanceLine`, `StopDetailsTrigger`), shared by Table View (`Positions.js`) and Grid View (`PositionCard.js`). The tooltip's formula row is omitted when the multiplier is null. Multipliers at or below the §11 profit multiplier (2×) are described as profitable; higher ones as losing or flat. Timestamps are shown in the viewer's local time.

**Provenance line** (Table View, under the trailing-stop value; Grid View, under the Stop tile value): `text-xs text-slate-600 dark:text-slate-400`, `data-testid="stop-provenance"`.

| Data | Text |
|------|------|
| multiplier + ATR | `{mult}× ATR {atr}` (e.g. "2× ATR $3.21"; ATR in native currency, 2 dp; multiplier with no decimals if whole, else 1 dp) |
| ATR only | `ATR {atr}` |
| no ATR | `ATR unavailable` |

Append ` · estimated` when `atr_source = fallback` and ` · entered` when it is `user`.

**Per-row tooltip:** the trailing-stop value is a `button` with a dotted underline and `aria-label="Stop calculation details for {TICKER}"`. It uses the existing `Tooltip` with a 200 ms delay, `data-testid="stop-details-tooltip"`. Content: title "How this stop was set"; ATR (14-day); multiplier with its state (2× profitable, tight / 5× losing or flat, wide; "not recorded yet" if null); formula ("Price − {m}× ATR, never below entry (§7.2)" or "Price − {m}× ATR (§7.2)"); the ratchet line "A stop never loosens: the stop shown is the highest level reached (§7.3)."; "Last recalculated {d MMM yyyy, HH:mm} — nightly update | when positions loaded" (timestamp only if the source is null; "Not recalculated since recalculation tracking began." if `stop_calculated_at` is null); and the grace line "Grace period: the stop is tracked but not enforced (§6.3)." when `grace_period` is true.

The `Init:` line, breach badge and column header are unchanged. **§13:** display-only.

**§13 constraint:** Display-only reference text. No automated action, no change to the trailing-stop calculation or Trail Stop Modal.

### Frozen Stop Indicator (v2.16 — ST-15, BLG-FE-202)

**Design source:** `docs/design/2026-10-12__release-v9.12/frozen-stop-indicator/decision_record.md`

**Data source:** `stop_frozen_reason` on `GET /positions`: `"atr_unavailable"` or `null`. Written by both the on-load recompute and the nightly job when they keep the stop because ATR was unavailable. Cleared by the next recompute that has an ATR.

**Shown when** `stop_frozen_reason` is set **and** `grace_period` is false. During grace the stop is frozen by rule (§6.3), which the per-row tooltip's grace line already states.

| Element | Spec |
|---------|------|
| Table View | Under the trailing-stop value, **in place of** the provenance line |
| Grid View | Under the Stop tile value, in place of the provenance line |
| Content | `PauseCircle` icon (12 px, `aria-hidden`) + "Stop frozen · ATR unavailable" |
| Style | `text-xs text-amber-700 dark:text-amber-400` (a warning: the stop is still enforced at its last level) |
| Test id | `data-testid="stop-frozen-indicator"` |

**Per-row tooltip:** one extra row after "Last recalculated": "Not updated at the last recalculation because ATR was unavailable. The stop stays at its current level until ATR returns."

The trailing-stop value, `Init:` line, breach badge and column header are unchanged. **§13:** display-only.

---

## Alerts Column (v6.2 — ST-05)

**Design source:** docs/design/2026-06-24__release-v6.2/risk-off-exit-alert/ux_spec.md

**Data source:** `risk_off_exit` (boolean) from `GET /positions` (new field; nightly regime check by ST-05).

**Column label:** "Alerts" (rightmost column before Actions).

**Risk-Off Badge:**

Shown when `risk_off_exit = true`:

| Element | Spec |
|---------|------|
| Label | "RISK OFF" |
| Background | `#1E40AF` (blue-800) |
| Text | White, weight 500, 11px |
| Shape | Rounded pill |
| `aria-label` | "Risk-off exit alert: regime signal indicates exit this {US/UK} position" |

No alert: dash ("—").

**Market isolation:** US positions flag only when SPY < MA200; UK positions flag only when FTSE < MA200. Enforced server-side — frontend renders `risk_off_exit` as-is.

**Alert clearing:** When `risk_off_exit = false` (regime recovered), badge absent automatically. No manual dismiss.

**§13 constraint:** Display-only. No automated exit triggered.

### Earnings Unknown (v2.30 — ST-33, BLG-FE-294)

**Design source:** `docs/design/2026-11-18__release-v9.18/position-data-states/decision_record.md` §4. `GET /earnings/{ticker}` and the gap-risk response gain `data_status: ok | unavailable` (ST-33).

| `data_status` | `days_until_earnings` | Earnings cell / expanded row | Alerts cell |
|---------------|-----------------------|------------------------------|-------------|
| ok | n ≥ 0 | unchanged | unchanged (Gap Risk Badge when flagged) |
| ok | null | nothing (unchanged) | unchanged |
| unavailable | null | "Unknown" in the labelled expanded row; "Earnings: unknown" on the Grid card *(v2.49)* | no GAP RISK badge; "Earnings: unknown" when the gap-risk earnings input is unavailable |

- "Earnings: unknown": `text-xs text-app-muted`, tooltip and `aria-describedby` "The earnings date could not be fetched. It will be retried." Muted, never the GAP RISK amber or wording: it is missing data, not a flag. Not a new gap-risk trigger under the §13 gap-risk review (`decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md`); ST-33 cites its binding conditions.
- An `unavailable` answer is held for 60 seconds, then the next render retries; it is never cached for the session *(v2.49; Product Owner ruling 2026-11-24)*. A failed request counts as `unavailable`.
- **UK positions (v2.49, ST-16, BLG-FE-334; Product Owner decision 2026-12-31):** no earnings lookup is made. The Earnings field reads "— US shares only" (`text-app-muted`), and the Alerts cell shows nothing about earnings.

### Gap Risk Badge (v6.9 — ST-02)

**Design source:** docs/design/2026-07-10__release-v6.9/gap-risk-flag/ux_spec.md

**Data source:** `GET /positions/{position_id}/gap-risk`, fetched per position (`src/hooks/useGapRisk.js`); server-computed from the DS-04 earnings calendar and historical OHLCV. (v9.10: corrected from "`gap_risk` object from `GET /positions`", which was never shipped.)

Shown when the endpoint's `data.flagged` is `true` (this section writes the response's `data` object as `gap_risk`; `GET /positions` itself carries no `gap_risk` field). The only trigger is an earnings date that falls after today (the US market date) and on or before the next NYSE session, for a US position (v9.10 — ST-13 ruling, ST-14; v9.12 — ST-14, NYSE calendar). The weekend-hold trigger was removed. See §Gap Risk Reason Labels below.

| Element | Spec |
|---------|------|
| Label | "GAP RISK" |
| Background | `#B45309` (amber-700). *(v2.16 — ST-24, BLG-FE-210: was `#D97706` amber-600, white text 3.19:1, below WCAG AA 4.5:1; now 5.02:1. Same rule as `BLG-FE-165`, v9.1.)* |
| Text | White, weight 500, 11px |
| Shape | Rounded pill |
| `aria-label` | "Gap risk flag: {reason}, average gap {value or insufficient history}" |

**Stacking:** RISK OFF and GAP RISK badges are independent alert types and stack vertically in the same Alerts cell when both apply to a position — this realises the "future alert types" placeholder already noted in the v6.2 Alerts Column design.

**Stacked-state spacing (v7.0 — ST-05):** Minimum `4px` vertical gap between stacked badges (prevents visual merging). Stack order: RISK OFF above GAP RISK. Neither label may truncate — if horizontal space is insufficient (Grid View narrow card), badges wrap to full width individually rather than sharing a row. Reviewed and confirmed distinguishable per existing hue (blue-800 vs amber-600; amber-700 from v2.16) + mandatory text label; no colour/label change required. Design source: `docs/design/2026-07-12__release-v7.0/combined-badge-differentiation/decision_record.md`.

**Grid View badge placement (v7.0 — ST-01):** RISK OFF and GAP RISK badges render in a dedicated alert row within the position card — below the ticker/market header, above the Entry/Current/Trail Stop stat tiles. This is the "alert-icon row" referenced elsewhere in this document (see §Grid View and §Last Reviewed Column). When both badges apply to the same position, they stack vertically in this row per the Stacked-state spacing rule above (RISK OFF above GAP RISK, `4px` minimum gap, full-width wrap rather than truncation). When neither applies, the alert row is omitted entirely (no reserved space, no dash placeholder — unlike the Table View's Alerts column, which always renders a dash when empty). Same visual treatment (colour, label, pill shape) as Table View — no Grid-View-specific styling variant.

**Tooltip / expanded detail:** Hover or focus reveals the earnings reason plus historical average gap magnitude for the ticker (`gap_risk.avg_gap_pct`, `gap_risk.event_count`), or "insufficient history" when `gap_risk.insufficient_history = true`. Tooltip content is also exposed via `aria-describedby` for keyboard/screen-reader access.

**No alert:** dash ("—"), consistent with existing Alerts column convention.

#### Gap Risk Reason Labels (v9.10 — ST-14, BLG-BE-136)

**Design source:** `docs/design/2026-10-06__release-v9.10/gap-risk-trigger-label-alignment/decision_record.md`

| `reasons` value | Label (Table and Grid View) |
|-----------------|-----------------------------|
| `earnings` | "Earnings due by next trading session". Shown for a US position when earnings fall after today and on or before the next NYSE session: usually tomorrow on Monday to Thursday and Monday on Friday to Sunday, and the day after an NYSE holiday when one intervenes (e.g. Tuesday on the Friday before a Monday holiday). Computed server-side (`position_endpoints.md` v2.15.0). Earnings today (day 0) are not flagged. UK positions are never flagged (ST-13 ruling; `strategy_rules.md` §4.2.3 is US-only). |
| ~~`weekend_hold`~~ | Removed (v9.10 ST-14 disposition: trigger removed). The value and label are gone, and the enum shrank in `position_endpoints.md` v2.12.0 / `openapi.yaml` 3.22.0. |

Tooltip structure, `aria-label` pattern, colour, stacking and clearing are unchanged.

**Alert clearing:** Fully server-driven: the flag clears on the earnings day itself (day 0 is not flagged). No manual dismiss.

**§13 constraint:** Display-only. Surfaces a known calendar event and historical statistic — no prediction of gap direction or magnitude.

---

## Exit Dialog Pre-Selection and Deep Link (v9.10 — ST-08/ST-09, BLG-FE-198/199)

**Design source:** `docs/design/2026-10-06__release-v9.10/exit-condition-surfacing/decision_record.md`

**Shared predicate:** `getExitCondition(position)` (one `src/lib/` module, also used by the Dashboard Exit Conditions Met row, `dashboard.md` §1A):

| Priority | Condition | Pre-selected Exit Reason |
|----------|-----------|--------------------------|
| 1 | `risk_off_exit === true` | "Risk-Off Signal" |
| 2 | `grace_period === false` and `current_trailing_stop > 0` and `current_price <= current_trailing_stop` (same GBP-basis comparison as the breach badge) | "Stop Loss Hit" |
| — | otherwise | "Manual Exit" (unchanged default) |

**Note under the Exit Reason select** (`data-testid="exit-reason-preselect-note"`, `text-xs`, muted, `Info` icon): "Pre-selected because the {US|UK} market is in a risk-off regime (index below its 200-day average)." / "Pre-selected because the price is at or below the trailing stop and the grace period has ended." When both apply, the risk-off text is followed by "The price is also at or below the trailing stop." The note is hidden once the user selects a different reason, and never shown for Manual Exit.

**Deep link:** `/#/Positions?exit={position_id}` opens `ExitModal` for that open position (with pre-selection), then removes the parameter via `replace`. Unknown or not-open ids are ignored silently. *(v2.23, ST-05, BLG-FE-222)* "Open" is `status === "open"`, the same test `?position=` uses.

**§13:** the pre-selection is a default the user must confirm. No exit is submitted automatically.

---

## Exit Submit (v2.34 — ST-21, BLG-BE-228)

Applies to `ExitModal` wherever it opens: the Positions page and the Daily Position Monitor queue.

- **One key per open:** each time the dialog opens it generates an `idempotency_key` (UUID, `src/lib/exitIdempotencyKey.js`) and sends it with every Confirm Exit from that open, including retries after a failure. The backend records an exit once per key and replays a recorded one when the confirm repeats it (`position_endpoints.md` v2.26.0; `data_model.md` DS-44), so a retry after a lost response closes the dialog as a success. A new open gets a new key, so two genuine identical exits from separate opens are both recorded. After an uncertain failure the page behind the dialog is refetched, so a user who closes and reopens sees what was recorded.
- **In flight:** on both pages the confirm button reads "Exiting…" and is disabled until the request settles. Before v2.34 the Positions page did not wait for the request, so the button stayed live; a second click recorded the INTC 2026-09-08 exit twice (`docs/ops/intc_duplicate_trade_history_20261215.md`).
- **Failure on the Positions page:** the same inline `exit-error` block as the Monitor queue, with the response `detail`. No `window.alert`. This closes `BLG-FE-241`.
- **Failure copy, both pages** (wording ruled by the user, 2026-12-15). The first line depends on the answer; the response `detail` follows on a second line, except for the reused-key case:

  | Answer | First line |
  |--------|------------|
  | `409` whose detail starts "An exit was already recorded from this dialog" | "An exit for {TICKER} was already recorded from this dialog, with different details. Close this dialog and check Positions before recording another exit." (no detail line) |
  | Any other `4xx` (nothing was written) | "Could not record the exit for {TICKER}. Nothing was changed for this position." |
  | `5xx`, timeout or dropped connection (may have been recorded) | "The exit for {TICKER} may not have been recorded. Confirm again to finish it: an exit already recorded will not be recorded twice." |

  Once a failure in one open was uncertain, a later `4xx` in the same open (e.g. "Position already closed") uses the uncertain line too: it may follow a recorded exit. After any failure the positions (and, on Positions, portfolio) queries are refetched.
- **Position changed mid-exit (`409`):** shown as a failure with the API's detail, "This position changed while the exit was being recorded. Reload Positions and check it before exiting again." Nothing was recorded.

## Daily Position Monitor Exit Queue (v2.20 — ST-01, BLG-FE-226)

**Design source:** `docs/design/2026-10-16__release-v9.13/monitor-exit-queue/decision_record.md`

The Daily Position Monitor (Positions page header → **Daily Monitor** button, `DailyMonitor.js` → `MonitorModal.js`; v2.24 — before v9.15 it opened from the legacy Dashboard's Quick Actions) records exits only through `ExitModal` and `POST /positions/{id}/exit`. No code path calls `PATCH /positions/{id}`.

**Flow:** "Exit Selected" starts a queue of the selected positions, in display order. The Monitor closes, and `ExitModal` opens for the first position. Only one dialog is open at a time.
- **Success:** the next queued position's `ExitModal` opens. After the last one, a toast reads "Exited {n} position{s}." and the positions, portfolio, `portfolioApi` and trades queries are invalidated. The Trade Reflection prompt is not opened inside the queue.
- **Cancel / ✕ / Escape:** ends the queue. The Monitor reopens with the positions not yet exited still selected. Exits already recorded stay recorded.

**Queue indicator:** while `n > 1`, `ExitModal`'s description reads "Exit {i} of {n} from the Daily Position Monitor. You are about to close your position in {TICKER}." (`data-testid="exit-queue-progress"`).

**Pre-selection:** the queue passes the Monitor's suggestion. It overrides `getExitCondition()` for that open:

| Monitor suggestion | Pre-selected Exit Reason | Note (`exit-reason-preselect-note`) |
|--------------------|--------------------------|-------------------------------------|
| "Stop price hit" | "Stop Loss Hit" | "Pre-selected from the Daily Position Monitor: the price is at or below the trailing stop and the grace period has ended." *(v2.21 — ST-11)* |
| "Market risk off" | "Risk-Off Signal" | "Pre-selected from the Daily Position Monitor: the {US\|UK} market is in a risk-off regime." |

**Failure** (network error or non-2xx): `ExitModal` stays open with every entered value and the queue intact. An inline error appears at the top of the body: `AlertTriangle` + "Could not record the exit for {TICKER}. Nothing was changed for this position." for a `4xx`, or the uncertain line in §Exit Submit for anything else *(v2.34)*, plus the response `detail` on a second line if present. `role="alert"`, `data-testid="exit-error"`, `text-rose-700 dark:text-rose-400` on `bg-rose-50 dark:bg-rose-500/10`, `border-rose-200 dark:border-rose-500/30`. The confirm button re-enables for a retry. While a submit is in flight it reads "Exiting…" and is disabled.

**§13:** each exit is confirmed by the user, one position at a time. Nothing is submitted automatically.

### Monitor Suggestions (v2.21 — ST-11, BLG-FE-231)

**Design source:** `docs/design/2026-10-29__release-v9.14/monitor-grace-aware-suggestions/decision_record.md`

The Monitor derives each row from the shared predicate `getExitCondition()` (`src/lib/exitCondition.js`), the same one the Positions exit dialog and the Dashboard "Exit Conditions Met" row use. It no longer compares `current_price` with `stop_price` or reads the regime itself.

| `getExitCondition` result | Status | Reason line |
|---------------------------|--------|-------------|
| `riskOff` | exit | "Market risk off" |
| `stopBreach` (post-grace, at or below the trailing stop), not `riskOff` | exit | "Stop price hit" |
| At or below the trailing stop, but in grace | hold | "In grace: stop not enforced" |
| Neither | hold | "Position OK" |

Risk-off takes precedence when both apply. An in-grace position is never suggested for a stop exit (`strategy_rules.md` §8.1).

**Footer** *(v2.37; design source `docs/design/2026-12-22__release-v9.21/monitor-footer/decision_record.md`)*. `s` = selected, `e` = exit suggestions, `g` = rows reading "In grace: stop not enforced"; *(v2.40)* a row with a split waiting to be confirmed is not one, because its stored stop is on the pre-split basis. First match wins; `data-testid="monitor-footer-status"`:

| Condition | Footer |
|-----------|--------|
| `s > 0` | "{s} position{s} selected for exit" |
| `e > 0`, `g = 0` | "{e} exit suggestion{s}" |
| `e > 0`, `g > 0` | "{e} exit suggestion{s} · {g} in grace below {its stop \| their stops}" |
| `e = 0`, `g > 0` | "No exits suggested · {g} in grace below {its stop \| their stops}" |
| `e = 0`, `g = 0` | "All positions healthy" |

---

## Stale Price Marker (v2.21 — ST-07/ST-08, BLG-BE-168/BLG-FE-214)

**Design source:** `docs/design/2026-10-29__release-v9.14/stale-price-marker/decision_record.md`

When a position's `price_is_stale` (`GET /positions`) is `true`, the shared `StaleMarker` follows the current price: in the Table view's Current price cell, and in the Grid view card's entry-vs-current line. It is the `risk_dashboard.md` §6.6 marker (`Clock` + "stale", `text-xs text-amber-700 dark:text-amber-400`, a focusable button with a hover/focus/tap tooltip, `data-testid="price-stale-marker"`). Nothing is shown when the field is false, null or absent.

Explanation (accessible description and tooltip): "Live price unavailable, so the last stored price is shown. Value and P&L use this price until a live price is fetched. Reload the page to try again." Prices here are native, so the text does not mention heat or a GBP conversion.

---

## Position Deep Link (v2.16 — ST-22, BLG-FE-207)

**Design source:** `docs/design/2026-10-12__release-v9.12/grace-panel-position-link/decision_record.md`

**Link:** `/#/Positions?position={position_id}`. Used by the Risk Dashboard's Grace Period panel rows (`risk_dashboard.md` §5.2).

**Behaviour:**
1. Find the position in the current view (Table or Grid). The view and the filters are not changed. In the Table view its row is also expanded; in the Grid view nothing is expanded, and a later switch to the table shows no row expanded *(v2.49, ST-09, BLG-FE-290)*.
2. Scroll it to the centre of the viewport. The scroll is smooth, or instant under `prefers-reduced-motion`. While the highlight lasts, if a later layout change (a row expanding, data arriving) moves the row or card out of the viewport, scroll it back to the centre, unless the user has scrolled (wheel, touch or a key) since the link opened (v2.36, ST-32).
3. Apply `ring-2 ring-cyan-500` and `data-highlighted="true"` to the row or card for **2000 ms**, then remove them with no transition.
4. Remove the parameter with `replace`, as `?exit=` does.

If the position is not in the list (closed, unknown, or filtered out), the parameter is removed and nothing else happens. **§13:** navigation only.

---

## Last Reviewed Column (v7.0 — ST-15)

**Design source:** docs/design/2026-07-12__release-v7.0/position-review-cadence-nudge/ux_spec.md

**Purpose:** Existing prompts (Grace Period Alert Zone, Drawdown Review Prompt) only fire on price/performance triggers — a quietly-performing position can go unreviewed indefinitely. This is a low-priority, ongoing informational nudge, not a new Alert Zone banner.

**Placement:** Table View — new "Last Reviewed" column, after "Alerts", before "Actions". Grid View — card footer, after the alert-icon row, before the Actions row.

**Data source:** `last_reviewed_at` (ISO timestamp, nullable) — new field on `GET /positions`.

**NULL / backfill semantics (v7.1 — ST-04, BLG-BE-61):** The column was added via `ALTER TABLE ... ADD COLUMN IF NOT EXISTS last_reviewed_at` with no default, so every position that existed before this feature shipped (v7.0) has `last_reviewed_at = NULL` and stays that way until explicitly marked reviewed — there is no retroactive backfill migration. `days_since_review` for a `NULL` value is computed against `entry_date`, not treated as `0` (which would hide a genuinely stale position) or as "infinite"/pre-flagged (which would mass-flag every pre-existing position the instant this feature shipped, regardless of how recently it was actually opened). This means a pre-existing position that was opened recently is correctly not flagged, while one opened long ago is correctly flagged immediately — the same rule a freshly-created position would get. Verified against production data 2026-07-14: 1 open position (`INTC`, entered 2026-07-02), `last_reviewed_at = NULL`, `days_since_review` = 12 (< 14 threshold) → correctly not flagged.

| Element | Spec |
|---------|------|
| Display (not flagged) | "Reviewed {N}d ago" — `text-slate-500 dark:text-slate-400` (existing secondary-text token, BLG-FE-89) |
| Display (never reviewed) | "Not yet reviewed" — same styling |
| Flag threshold | `days_since_review ≥ 14` (default; server-configurable constant, not user-editable this cycle) |
| Flagged display | Text switches to `text-amber-700 dark:text-amber-400` (v2.29, ST-08: was `text-amber-600`, 3.19:1 on white) + small clock icon prefix; label unchanged. Icon + colour only — no separate badge/pill, keeps it visually subordinate to the Alerts column's pill badges |
| `aria-label` | "Position not reviewed in {N} days — consider reviewing" (flagged) / "Last reviewed {N} days ago" (not flagged) |

**Mark Reviewed action:** Small inline checkmark icon-button next to the text (not a full Actions-column button). Click → `PATCH /positions/{id}/mark-reviewed` (sets `last_reviewed_at = now()` server-side) → text resets to "Reviewed 0d ago", flagged state clears immediately (optimistic update). No confirmation modal.

**Suppression rule (AC-04):** The flagged/amber state does not fire when the position is already surfaced by the Grace Period Alert Zone (`position_state = 'GRACE'` AND `grace_days_remaining ≤ 2`; *v2.46 — ST-09, BLG-SPEC-235: v2.21 also suppressed a position whose grace had ended (`grace_days_remaining` null), because the grace view then listed it. The grace view now lists only positions in grace, so that position's overdue review is highlighted. One shared helper serves the table and grid*) or the Drawdown Review Prompt (position included in the portfolio-level drawdown banner's position count). The "Last Reviewed" text still renders in both cases (informational); only the amber/flagged styling is suppressed. `days_since_review` continues counting underneath — if the position later exits GRACE/drawdown scope while still stale, the flag can fire on the next refresh.

**§13 constraint:** Display-only. No automated action beyond timestamp update on explicit user click.

---

## Ask the AI Widget

*Added v6.2 (ST-09) as the AI Trade Advisor Widget; renamed v2.32 (ST-03, BLG-UX-18).*

**Design source:** docs/design/2026-06-24__release-v6.2/ai-chat-widget/ux_spec.md

**Placement:** Fixed-position floating widget, `bottom: 24px; right: 24px; z-index: 100`. Present on Positions page; also on Signals page (AC-01: "signals or portfolio page").

### Collapsed State

Rounded pill button: chat icon + "Ask the AI" text *(v2.32: was "Ask Advisor")* (white on `#1D4ED8` blue-700). Hover: `#1E3A8A`.

### Expanded State

350px × 480px floating panel above the collapsed button.

| Element | Spec |
|---------|------|
| Header | "Ask the AI" *(v2.32: was "AI Trade Advisor"; close button `aria-label="Close Ask the AI"`)* + amber "Advisory" badge (`bg-amber-700`, white text, fixed in both themes — v2.16, ST-24, BLG-FE-210: was `bg-amber-600`, 3.19:1) + ✕ close button |
| Messages area | Scrollable; user bubbles right-aligned (blue); AI bubbles left-aligned (grey). *(v2.42, BLG-FE-374)* In AI bubbles `**word**` shows as bold (`<strong>`, `font-semibold`, shared `AiText`), `*word*` as italic (`<em>`, v2.43, BLG-FE-375), a line starting with one to six `#` and a space as bold without those marks (v2.44, BLG-FE-376; "#1" stays as written) and line breaks are kept; no other Markdown is read, a mark with no partner stays visible, and the question is shown as typed. Playwright: SC-AC-08 |
| Input row | Text field ("Ask about your portfolio…") + "Ask" button |
| Footer | Static advisory text: "AI responses are advisory only. All trade decisions require human confirmation.", then *(v2.32, ST-03)* the AI data note "Uses Anthropic: your question and portfolio details are sent to answer it. Where your data goes" (link → `/Help#data`, `text-xs text-app-muted`, `data-testid="ai-data-note"`). (`text-slate-600 dark:text-slate-400` italic, 11px, non-dismissible — contrast ≥4.5:1 on both `bg-slate-800` (dark) and `bg-slate-100` (light); was bare `text-slate-400` (dark-only, no light companion) prior to v2.0/BLG-FE-88, and `text-slate-600` (dark-only) prior to v1.9/BLG-UX-02); `data-testid="ai-chat-advisory-footer"` on footer container |

### States

| State | Behaviour |
|-------|-----------|
| Empty (just opened) | Prompt: "Ask about your portfolio, positions, or signals." |
| Loading (API call) | Typing indicator (three dots); input + Ask disabled |
| Error | Inline error in messages area: "Unable to get a response. Please try again." Input re-enabled |
| ✕ close | Collapses to button; message history cleared |

### Answer Rating (v2.20 — ST-22, BLG-FE-208)

**Design source:** `docs/design/2026-10-16__release-v9.13/chat-answer-rating/decision_record.md`

Each AI answer that `POST /ai/chat` returns with an `answer_id` (a model response) shows a rating control directly under its bubble. Fixed fallback messages ("Unable to get a response…", "Unable to load portfolio data.", the not-configured message) and user bubbles have none.

- `role="group"`, `aria-label="Rate this answer"`, `data-testid="chat-rating"`. Two `<button>`s with `aria-pressed`: `ThumbsUp` + "Useful" (`chat-rating-useful`) and `ThumbsDown` + "Not useful" (`chat-rating-not-useful`). Lucide 12 px, `text-xs`, `gap-3`, `mt-1`.
- The panel is a fixed dark surface in both themes, so single dark tokens apply, as for the bubbles.

| State | Display |
|-------|---------|
| Unrated | Both `text-slate-400`, hover `text-slate-200` |
| Saving | Both disabled; the clicked one in its selected colour |
| Rated | Useful `text-emerald-400` / Not useful `text-rose-400`, both disabled (one rating per answer). "Thanks — recorded." (muted) for 3 s. |
| Save failed | Both re-enabled, unselected. `text-xs text-rose-400` "Couldn't save your rating. Try again." (`role="status"`) |
| Already rated (server reports a prior rating) | Shown as Rated with the stored value |

The rating is stored server-side against the answer and feeds the Response Acceptance Rate (`metrics_definitions.md` § AI Chat Engagement). It changes nothing else. Widget history still clears on close.

### App-Written Notes

*Added v2.37 (v9.21 design gate). Design source: `docs/design/2026-12-22__release-v9.21/ai-system-text/decision_record.md` §3–§4.*

`POST /ai/chat` returns `response` (model text only) and `response_notes` (`[{kind, text}]`, kind `stop_time`, `stop_breach` or `withheld`). Under the answer bubble's model text, each note is its own line (`data-testid="ai-app-note"`, `data-kind`): an `Info` icon (`aria-hidden`), "**Added by the app:**", then the text, `text-xs text-app-muted`. A withheld answer has an empty `response` and shows only its note. The withheld wording is ruled by the AI Compliance & Governance Officer (design record §5). The same `AppNote` component is used on the Dashboard briefing card (`dashboard.md` §5).

**Breach note (v2.45, ST-79, BLG-AI-51).** A third kind, `stop_breach`, shows when an answer names a position whose stored price is at or below its stop and the answer does not say so. When the answer names no ticker, the position the question names is used:
- After grace: "{TICKER}'s price is at or below its stop."
- In grace: "{TICKER}'s price is at or below its stop. Stops are not enforced during the grace period."

One note per position, before any stop-time note. None on a withheld answer, or while a split is unconfirmed. Wording confirmed by the AI Compliance & Governance Officer, 2026-12-30 (`DEL-20261230-02`). Design source: `docs/design/2026-12-29__release-v9.22/ai-notes-and-drafts/decision_record.md` §2.

### In-Grace Stop Wording

*Added v2.49 (ST-74, BLG-AI-56). Design source: `docs/design/2026-12-31__release-v9.23/notifications/decision_record.md` §4.* For a position in grace, the stop-time note reads "{TICKER}'s stop is its initial stop, held during the grace period (Day {n} of 10).", without the bracket when no day count is known. After grace the wording is unchanged. The AI Compliance & Governance Officer confirms the text in-story. The Dashboard briefing uses the same note.

### Stateless per request

Each POST /ai/chat is stateless (no session state persisted to backend; the v2.20 answer rating is stored per answer and does not make the conversation stateful). In-memory conversation display only — cleared on widget close.

**§13 constraint:** Display-only advisory. No trade entry, exit, or modification action executable from widget.

---

## Key Components Used

- Position cards
- Positions table
- Exit Position Modal
- Daily Monitor button (`DailyMonitor.js`, page header) → Daily Position Monitor (`MonitorModal.js`) and its exit queue (v2.24)
- Position Detail Modal (journal editor)
- Tag pills (see `journal_components.md` — Tag List)
- Tag editor with autocomplete (see `journal_components.md` — Tag Editor)
- View switcher control (Grid / Table) and the "Position notes" link

---

## States

### Loading State

- Skeleton rows or card placeholders
- During initial load or refresh after exit

### Empty State

Shown when no open positions exist (Table / Grid views):
- Message explaining there are no active trades
- Action: "Enter New Position"

### Error State

- Global error banner if positions list fails to load
- Retry option for re‑fetching data

---

## API Dependencies

| Endpoint | Purpose |
|----------|---------|
| `GET /positions` | Primary data source for both views. Returns open positions with live pricing, journal fields, `grace_days_remaining`, `position_state`, `state_entered_at`, `days_in_state`. |
| `GET /positions/tags` | Tag autocomplete source for the Position Detail Modal's tag editor |
| `GET /positions/compliance` | *(v2.3 — ST-01)* Strategy Compliance Panel data source. Returns ATR-based per-position stop compliance, stop age, and size compliance flags. Display-only; §13.3 constraint applies. |
| `GET /positions/grace-period-alerts` | *(v3.3 — ST-05)* Returns positions in GRACE state with `grace_days_remaining ≤ 2` (v2.15 — ST-14; was `days_in_state ≥ 8`), including trade plan context. Source for Grace Period Alert Zone. |
| `GET /positions/{id}/stop-trail` | *(v3.3 — ST-07)* Returns ATR trail stop calculation for a single position. Source for Trail Stop Modal. |
| `PUT /positions/{id}` | *(v3.3 — ST-07)* Updates stop price after user confirms trail stop action. |
| `GET /portfolio/paper-positions` | *(v3.5 — ST-03)* Paper Account Panel data source. Returns Alpaca paper positions with P&L. Returns `{"paper_tracking_enabled": false}` when ALPACA_PAPER_API_KEY absent. |
| `GET /positions` (extended) | *(v6.2 — ST-02/ST-05)* Now returns two new fields per position: `current_trailing_stop` (number \| null) for Trail Stop column; `risk_off_exit` (boolean) for Alerts column. |
| `GET /positions` (extended, v7.0 — ST-15) | Now also returns `last_reviewed_at` (ISO timestamp \| null) for Last Reviewed column. |
| `PATCH /positions/{id}/mark-reviewed` (v7.0 — ST-15) | New endpoint — sets `last_reviewed_at = now()` for the given position. |
| `POST /ai/chat` | *(v6.2 — ST-09)* Ask the AI widget (named AI Trade Advisor until v2.32). Accepts `{ question: string, context?: { ticker?, position_id? } }`. Returns AI response grounded in live portfolio state. |

> For full dependency behaviour rules, see `patterns/api_dependencies.md`.

---

## Responsive Behavior

The page has two view modes (Grid, Table — toggle in the page header); each behaves differently below `md` (768px):

| View | Narrow-width (<768px) behaviour | Column/content priority |
|------|----------------------------------|--------------------------|
| **Grid** (*v2.49:* no longer the default; v2.25: cards follow the §Decision-First Table urgency order) | `PositionCard`s reflow via CSS Grid: `grid-cols-1` below `md`, `grid-cols-2` at `md`, `grid-cols-3` at `lg` — 1 card per row on mobile, no card content is hidden | N/A — cards show all fields; no priority ordering |
| **Table** | Does **not** collapse to cards. Uses the shared `DataTable` component (`overflow-x-auto` wrapper): all 13 data columns (Ticker, Entry Price, Current Price, Stop, Shares, P&L (GBP), P&L %, Days, State, Grace, Earnings, Alerts, Last Reviewed) plus Actions render unconditionally — the user scrolls horizontally to reach columns past the viewport width. No column-hiding/priority logic exists | None — no column is hidden at any width |
| **Table (v2.25, ST-02)** | Replaces the row above when ST-02 merges. Renders one decision card per position (`data-testid="position-decision-card"`) in urgency order, with Ticker, market pill, Action needed, Price, Stop, To stop and P&L %; a Details button opens the expanded-row fields in 2 columns; the row's action buttons sit in the card footer (44 × 44 px minimum). No horizontal page scroll at 390 px. See §Decision-First Table. | Urgency tier, then stop distance |

- Filter bar stacks vertically on narrow screens; tag pills wrap
- Tags wrap gracefully on narrow screens (Grid/Journal card content)

**Corrected v2.10 (ST-05, BLG-SPEC-158):** the prior "Table collapses to cards on smaller screens" bullet did not match `src/components/ui/DataTable.js`'s actual implementation (horizontal scroll only) — see the Table row above.

---

## Strategy Compliance Panel (v2.3 — ST-01 BLG-FEAT-11)

**Design source:** docs/design/2026-03-24__release-v2.3/compliance-panel/ux_spec.md
**Scope constraint (§13.3):** Display-only — no automated notification, alert, or action generated by this panel. Strategy Rules & System Intent Owner DoQ sign-off required at delivery verification.

### Placement

Collapsible panel appended below the Table View only. Hidden in Grid View.

Label: **"Strategy Compliance"** with expand/collapse chevron.

### Narrow Screens

*(v2.49, ST-11, BLG-FE-293)* The panel body has no fixed height. The table scrolls sideways inside a focusable region named "Strategy compliance table", so every column can be reached at 390 px and the page itself does not scroll sideways. The open and close height change does not run under reduced motion.

### Panel Header

- Overall status badge: **"Compliant"** (green) / **"Needs Attention"** (amber) / **"Review Required"** (red)
- Summary label: "N of M positions fully compliant"
- Default: expanded if any position is non-compliant; collapsed if all compliant

### Per-Position Table

| Column | Source | Display |
|--------|--------|---------|
| Ticker | positions | text |
| Stop Compliance | backend compliance flag | ✅ / ⚠️ |
| Stop Age | *(v2.49, ST-12, BLG-BE-216)* whole UTC days since `stop_last_moved_date`; with no recorded move, days held; null in grace | "N days" / "Not set" (in grace) |
| Size Compliance | backend compliance flag | ✅ / ⚠️ |

### States

- Loading: spinner; panel collapses until data ready
- No positions: panel hidden
- All compliant: green header; collapsed by default
- Non-compliant present: amber/red header; expanded by default

### API Dependency

Backend must provide compliance flags per position (new endpoint or extension to `GET /positions`). openapi.yaml must be updated in same commit as implementation.

---

## UX Notes

- Grace period must be visually clear and distinguishable from normal stop logic
- Tags should be easily scannable and visually grouped
- Exit action should always feel safe — a modal confirmation protects from accidental exits
- Journal editing should feel lightweight, using inline editors where possible
- The user should be able to switch between views without losing filtering or scroll position
- Data should update smoothly after exits or journal edits
- The Journal View (now the Journal page's Position notes, `journal.md`) is a **reading and reflection experience**, not a live monitoring surface. Layout and density decisions should reflect this: more vertical space per entry, no live price indicators, no stop-level warnings

---

## Keyboard Navigation Requirements (v2.9 — ST-07, BLG-SPEC-99, EPIC-01, v9.1)

Documentation-only requirements baseline for this table-based page — no implementation change ships with this addition; conformance is verified per-component as each is next touched.

- **View Switcher:** the two view toggles (Grid / Table) are reachable via Tab in visual order and activate on Enter or Space; the currently-active view is exposed to assistive tech (`aria-pressed` or equivalent) so its state is announced, not just visually indicated.
- **Table View:** row order is the DOM/tab order (no visual-only reordering that diverges from tab order). Each row's interactive controls (Trail Stop button, Recheck Compliance button, Exit action, tag editor) are individually reachable via Tab; arrow-key row-to-row navigation is not required, but Tab must never skip an entire row's controls.
- **Trail Stop Modal / Compliance Recheck Panel (Modal):** on open, focus moves into the modal (first focusable control, or the modal heading if no control precedes it); Escape closes the modal and returns focus to the control that opened it (the Trail Stop / Recheck Compliance button); Tab is trapped within the modal while open (see design_system.md's "Focus trapping and restoration in modals" principle — this section names the two on-page instances it applies to).
- **Grid View:** cards follow the same "Tab order = visual order" rule as Table View rows; inline journal editors (notes, tags) are reachable and editable via keyboard alone — see position_detail_modal.md §Accessibility Considerations for the equivalent tag-input keyboard pattern this page's inline editors should match.
- **Paper Account Panel:** its table follows the same row/control tab-order rule as the main Table View.
- **Focus indicator:** every interactive element above renders a focus indicator meeting design_system.md's "Focus indicator contrast" rule (≥3:1 against adjacent colour, both themes).

---

## Known Deviations

### Failed earnings lookup is held 60 seconds, not retried on every render

- **ID:** DEV-EPIC06-ST33-01
- **Description:** §Earnings Unknown says an `unavailable` answer "is not cached for the session; the next render retries." The shipped hooks (`src/hooks/useEarnings.js`, `src/hooks/useGapRisk.js`, via `createAnswerCache` in `src/lib/earningsDataStatus.js`) hold an `unavailable` answer for 60 seconds, so the first render after that retries. It is still never cached for the session. A non-2xx response or a failed request is treated as `unavailable` too, for a US position. A UK position makes no earnings lookup and gap risk never flags it, so its failed gap-risk request is held 60 seconds but shows nothing in the Alerts cell (BLG-FE-335).
- **Canonical requirement:** §Earnings Unknown: "An `unavailable` answer is not cached for the session; the next render retries."
- **Reason:** the ST-33 high code review found no backoff anywhere (the backend does not cache failures either), so every remount re-sent every failed lookup while Yahoo throttled, each holding a worker up to 30 s for one of 4 Yahoo slots: the 2026-11-09 burst pattern ST-15 fixed. Product Owner ruling, in session, 2026-11-24: hold 60 s, then retry.
- **Priority:** P3
- **Target resolution release:** Resolved 2026-12-31 (v9.23 design gate, v2.49): §Earnings Unknown now states the 60 seconds
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** Accepted as-is (Product Owner ruling); recorded in `claude/cycles/2026-11-18__release-v9.18/qa_evidence_EPIC-06.md`

### Expanded row shows "Unknown", not "Earnings: unknown"

- **ID:** DEV-EPIC06-ST33-02
- **Description:** §Earnings Unknown gives "Earnings: unknown" for the Earnings cell / expanded row. The expanded row already labels the value "Earnings", so the shipped row shows "Unknown" there (`PositionEarningsValue`, `src/pages/Positions.js`). The Alerts cell and the Grid view card keep "Earnings: unknown", which have no label.
- **Canonical requirement:** §Earnings Unknown table, row `unavailable`: Earnings cell / expanded row "Earnings: unknown".
- **Reason:** "Earnings  Earnings: unknown" repeats the label. Product Owner ruling, in session, 2026-11-24.
- **Priority:** P3
- **Target resolution release:** Resolved 2026-12-31 (v9.23 design gate, v2.49): §Earnings Unknown now gives the shipped wording
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** Accepted as-is (Product Owner ruling); recorded in `qa_evidence_EPIC-06.md`

### DEV-EPIC01-ST05-01 — Positions Table View: RISK OFF badge colour/label diverges from spec

- **Description:** §Alerts Column specifies the RISK OFF badge as Label "RISK OFF", Background `#1E40AF` (blue-800). The shipped Table View implementation (`src/pages/Positions.js`, `AlertsCell` component) instead renders `bg-amber-900/60 text-amber-300` (amber, not blue), label "Risk-Off" (not "RISK OFF"), plus a `ShieldAlert` icon not mentioned in spec. Pre-existing since v6.2 — confirmed by the existing passing test `SC-RO-02` (`tests/e2e/epic01-v62-stops-alerts.spec.js`), which encodes the amber colour as expected. Discovered 2026-07-13 while building the v7.0 Grid View RISK OFF badge (ST-02), which correctly uses the spec's blue `#1E40AF` — Table View and Grid View are now visually inconsistent for the same badge. This also means the v7.0 combined-badge differentiation decision record's "hue separation" rationale (blue-800 vs amber-600) does not hold for Table View as shipped — both RISK OFF and GAP RISK render in the amber family there.
- **Canonical requirement:** §Alerts Column — Risk-Off Badge: Label "RISK OFF", Background `#1E40AF` (blue-800).
- **Priority:** P2
- **Target resolution release:** v7.1
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-FE-107 (filed sprint execution 2026-07-13, cycle 2026-07-12__release-v7.0, ST-05)
- **Resolution:** Resolved by ST-03, cycle 2026-07-14__release-v7.1. Design gate confirmed the spec was and always had been correct (option (a) — bring Table View into compliance; accepting amber as canonical was rejected as it would invalidate the combined-badge decision record's hue-separation rationale). `AlertsCell` (`src/pages/Positions.js`) now renders `#1E40AF` (blue-800), label "RISK OFF", no icon — matching the v7.0 Grid View badge (`PositionCard.js`). `SC-RO-02` updated in the same commit to assert the spec-correct values. Changelog: `docs/product/changelog.md#v71` (recorded at v7.1 post-ship closure)

### DEV-EPIC01-ST02-01 — Trail Stop tile rendered GBP-converted value with native currency symbol for US-market positions

- **Description:** §Trailing Stop Column specifies "Display format: Native currency, 2dp." The shipped implementation (`PositionCard.js`, `Positions.js`) rendered `current_trailing_stop` — GBP-converted for US-market positions — next to the native currency symbol derived from `position.market`, while the adjacent "Init:" subtext correctly used the native `initial_stop`. For a US position this produced two numerically different "$"-labelled values on the same tile that were really the same underlying stop expressed in two currencies. Pre-existing since v6.2; discovered 2026-08-17 during a live WDC position review (BLG-BE-103).
- **Canonical requirement:** §Trailing Stop Column — Display format: Native currency, 2dp (matches Initial Stop format).
- **Priority:** P0
- **Target resolution release:** v8.9
- **Owner:** Backend Engineering Patterns Owner; Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-BE-103 (filed 2026-08-17, cycle 2026-08-17__release-v8.9)
- **Resolution:** Resolved by ST-02, cycle 2026-08-17__release-v8.9. Backend now returns `current_trailing_stop_native` (`get_positions_with_prices()`, `backend/services/position_service.py`); `PositionCard.js` and the Table View row (`Positions.js`) render it instead of the GBP-converted `current_trailing_stop`. Existing e2e fixtures (`epic01-v62-stops-alerts.spec.js`, `epic01-v70-grid-badge-parity.spec.js`) updated to populate the new field; new coverage added (`tests/e2e/position-stop-currency-basis.spec.js`, `tests/test_position_currency_basis.py`).

### DEV-EPIC02-ST05-03 — Positions Table View: P&L (GBP) column absent

- **Description:** The v2.3 implementation of the Positions Table View renders "P&L %" (percentage uplift) in green for positive positions but does not display the "P&L (GBP)" absolute value column. Only % is visible; the absolute £ value is absent.
- **Canonical requirement:** §Table View column list specifies both "P&L (GBP)" and "P&L %" as separate columns in the Table View.
- **Priority:** P2
- **Target resolution release:** v2.4
- **Owner:** Frontend Specifications & UX Documentation Owner
- **Backlog reference:** BLG-FE-06 (filed delivery verification 2026-03-30, cycle 2026-03-24__release-v2.3)
- **Resolution:** Resolved by ST-04, cycle 2026-03-31__release-v2.4 (shipped 2026-04-03). P&L (GBP) column added. Changelog: docs/product/changelog.md#v24

### Grace Period View: trade plan shown only for positions within 2 days of the end of grace (resolved v9.20)

**DEV-EPIC01-ST04-01**

- **Description:** §Grace Period View lists every in-grace position and joins each to `GET /positions/grace-period-alerts` for its trade plan summary. That endpoint returns only positions with `grace_days_remaining ≤ 2` (`grace_period_alert_endpoint.md`), so a position with 3 or more days left has no alert row, and the view cannot tell whether a plan is linked. Those rows show no trade plan line and no "View Trade Plan" link, rather than a "No trade plan linked." that may be wrong. Rows with 2 days or fewer left are as specified. Found by the ST-04 pre-commit code review, cycle `2026-11-11__release-v9.17`.
- **Canonical requirement:** §Grace Period View, Row: "the trade plan block (Thesis, Stop, R-target) or "No trade plan linked." · "View Trade Plan" link when linked", for every in-grace position.
- **Priority:** P3
- **Target resolution release:** v9.18
- **Owner:** Head of Engineering
- **Backlog reference:** BLG-BE-215 (filed 2026-11-12, cycle 2026-11-11__release-v9.17)
- **Resolution:** Resolved by ST-30 (EPIC-05, cycle `2026-12-17__release-v9.20`). The view requests `GET /positions/grace-period-alerts?all=true` (`grace_period_alert_endpoint.md` v1.3.0), which returns every in-grace position, so every row shows its trade plan block or "No trade plan linked." (Playwright SC-POSGV-01, SC-POSGV-09). An exit, a new position and a trade plan save each fetch the alerts again, so a closed position leaves the view at once and a newly linked plan shows without waiting for the 60-second cache (Playwright SC-POSGV-10).
