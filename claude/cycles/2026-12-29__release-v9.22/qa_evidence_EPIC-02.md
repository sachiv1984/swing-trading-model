Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-30

# QA Evidence — EPIC-02: Trade Plan, Trade History, Reports and Theme

**EPIC:** EPIC-02 — Trade Plan, Trade History, Reports and Theme (build-and-ship) · **Cycle:** 2026-12-29__release-v9.22 · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** the `test_scenarios` paths listed under QA test coverage
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-18 | position_form.md §Pre-Entry Checks; trade_plan.md §5e | Trade Entry clears the tick when the check result changes, with the rule Trade Plan already used, now one hook; the panel stays open until the warning is answered; `03f8a7ce0` | AC1 SC-TEPC-16 (Trade Entry), SC-TPAR-01 (Trade Plan). Added at the PR review: a new ticker or market also clears the tick, SC-TEPC-19, SC-TPAR-14. AC2 SC-TEPC-17, SC-TPAR-13 and pre-entry-panel-badge.spec.js. AC3 both specs describe it | Pass | None |
| ST-19 | position_form.md §Pre-Entry Checks | Shares, entry or stop more than 5% from the plan run the checks again and say which differ; `03f8a7ce0` | AC1 rule and dated ruling (the user, 2026-12-29) in v1.19. Built: SC-TEPC-18; boundary cases in preEntryChecks.test.js | Pass | None |
| ST-20 | N/A (accessibility) | Every Trade Entry control has a label; `03f8a7ce0` | AC1 as corrected: `KNOWN_VIOLATIONS` is empty for TradeEntry:light and TradeEntrySetupThesisDigest:light, and both scans pass | Pass | None |
| ST-21 | research_view.md §4.7; pre_trade_research_endpoints.md v0.2 | "Create Trade Plan" carries the price and signal of a new or watchlisted signal; a `new` signal now wins on a shared date; `03f8a7ce0` | AC1 (price and Signal Context panel) and AC2 SC-RCPM-04 (four cases). AC3 same; test_research_signal_lookup.py covers the sort | Pass | None |
| ST-22 | trade_plan.md §10.1; trade_plan_endpoints.md 0.26 | "Start Trade from Plan" appears after a save and uses the saved values; `03f8a7ce0` | AC1 SC-STAS-01, SC-STAS-02. AC2 SC-STAS-01 to SC-STAS-04 | Pass | None |
| ST-23 | signals.md §"Plan this" Action | "Plan this" sits beside the watchlist banner; `03f8a7ce0` | AC1 decision: Head of UX & Design, 2026-12-29, signals.md v0.14. Layout: SC-PT-07 | Pass | None |
| ST-24 | trade_plan.md §5b | Spec text only; `03f8a7ce0` | AC1 no `HAS_AI` in §5b, which matches `TradePlan.js`. AC2 DEV-v9.16-ST12-01 reads Resolved | Pass | None |
| ST-25 | trade_history.md 1.30 | Spec text only; `03f8a7ce0` | AC1 and AC2 read against `TradeHistory.js`, SC-ONW-08 and SC-ONW-09 | Pass | None |
| ST-26 | trade_history.md 1.30 §Calendar View | The Calendar says it shows all tickers; `03f8a7ce0` | AC1 SC-ONW-09b. AC2 written in v1.30 | Pass | None |
| ST-27 | N/A (test only) | The Trade History scan covers the whole page; `03f8a7ce0` | AC1 the TradeHistoryExpanded:light scan passes. AC2 its `include: 'table'` is removed | Pass | None |
| ST-28 | reports.md §AI Summary; reports_endpoints.md 0.26 | A failed Regenerate keeps the stored AI summary and says so; `03f8a7ce0` | AC1 decision (Product Owner, 2026-12-29) and reason in reports.md v0.36. AC2 test_monthly_pnl_narrative.py, SC-MPN-13 | Pass | None |
| ST-29 | N/A (decision) | Nothing to build | AC1 the Product Owner's decision of 2026-12-29 is on `BLG-FE-274`; `BLG-FE-380` and `BLG-FE-381` are filed | Pass | None |
| ST-30 | analytics.md §19.1 (2.7) | The section link jumps once the page has been idle for 150 ms; a user who scrolls the page or uses a control first is not moved; `03f8a7ce0`, `fbcadac6b` | AC1 SC-SEC-08. AC2 SC-SEC-01 to SC-SEC-07; SC-SEC-09 covers a wheel over the sidebar, SC-SEC-10 an open menu, by mouse and by keyboard; a scrollbar press `src/lib/sectionJump.test.js` | Pass | None |
| ST-31 | signals.md §Month-End Exit Badge | Test only; `03f8a7ce0` | AC1 SC-RB-05 in both themes, against each colour of the card's gradient, because axe cannot judge text over a gradient. AC2 v0.14 names the colour | Pass | None |
| ST-32 | strategy_benchmark.md v0.15 | Nothing to build: the chart is retired | AC1 the page has no such chart; the spec names it only in its first change-log row. AC2 N/A (not built) | Pass | None |
| ST-33 | design_system.md rule 5 | The Dashboard card label is secondary text; `03f8a7ce0` | AC1 rule 5 names `app-muted`, the decision (Head of UX & Design, 2026-12-29) and the contrast. AC2 `DashboardCard.js` matches | Pass | None |
| ST-34 | design_system.md 1.43 §Page Colour Token Sweep | The shared components use the colour tokens; `03f8a7ce0` | AC1 test_page_colour_tokens.py now reads every component; white text on a parent's coloured fill is listed by file and count. AC2 the light axe scans pass. Two light-theme colours change: see Comments | Pass | None |
| ST-35 | N/A (test only) | A test for the System Status times; `03f8a7ce0` | AC1 no `moment` in `src/` or `package.json`. AC2 SC-SS-09h2 | Pass | None |
| ST-36 | navigation.md 2.11 | Spec text and test: the collapse state resets with the browser tab; `03f8a7ce0` | AC1 spec matches `Layout.js` (sessionStorage). AC2 SC-SNV-07 rewritten to that rule | Pass | None |
| ST-37 | dashboard.md 4.25 §1A | Spec text only; `03f8a7ce0` | AC1 §1A names `/Positions`, as `EarningsAlertCard.js` does | Pass | None |

**Checks:** AC coverage: every AC of ST-18 to ST-37 is named in its row · Frontend testing gate: Playwright IDs above for every observable AC; no staging run needed · Testing-gap consistency: none filed · Governance self-consistency: N/A · AI evidence: ST-28 changes which stored text is returned, not a prompt or a check

**QA test coverage:** Scenarios run: full suite, CI run 52748543315 (head `afcc8c41b`, 2,002 browser tests), which includes every `test_scenarios` path for this EPIC, with CI Pytest Suite run 52748543385 · Regression areas: Trade Plan, Trade Entry, Trade History, Research, Signals, Performance, Dashboard, every shared component · Known deviations: None found — all stories' deviation checks completed with nothing to file

## DoQ Sign-Off

- [x] All acceptance criteria verified against canonical spec
- [x] No unresolved P0 or P1 deviations
- [x] Regression areas checked
- [x] Direct URL construction (not via api.*) exposes its URL-base variable: confirmed — `TradePlan.js` loads a plan it has just created through the file's existing `API_BASE` (`REACT_APP_API_URL`)
- [x] Strategy values checked: N/A — no stop, grace, ATR, exit or sizing logic touched; the 5% plan-difference limit (ST-19) is a display rule ruled by the user, 2026-12-29
- Signed off by: Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)
- Date: 2026-12-30
- Comments: Decisions relied on, all 2026-12-29: the user (ST-19), Head of UX & Design (ST-23, ST-33), Product Owner (ST-28, ST-29). ST-34: the rendered text, background and border colours of 99 scanned page states were compared before and after, and were the same. Two states those pages do not show did change in the light theme, found by the PR review: the AI Daily Briefing's error text (rose-400 to rose-700) and the trailing-stop explainer icon's hover (slate-300 to slate-700). Both were too pale on white. The user, as Head of UX & Design, accepted both changes and the control rule in `analytics.md` §19.1, in session, 2026-12-30. The visual baselines were regenerated in CI on 2026-12-30: no image was outside the tolerance, so none changed. Two code-review findings were fixed before `03f8a7ce0`. CI at `03f8a7ce0` (run 52741730876) failed in all eight browser shards: ST-30's later jump moved the page under an open period menu, one Open R check had the wrong class, and two axe scans read a fade half way; fixed in `fbcadac6b`. SC-USFX-07 then centred its block before the jump; fixed in `afcc8c41b`. The control rule added to `analytics.md` §19.1 was written during execution, not at the design gate. At `afcc8c41b` two tests passed on retry: SC-ARC5-13b, caused by ST-30 and fixed in the commit after it, and a Positions scan that is already tracked as flaky in the backlog.

## Merge Gate Confirmations

- **QA sign-off:** Director of Quality (the user, human), given in session 2026-12-30 for PR #2642 at head `ea0d48f4b`
- **Product Owner acceptance:** Product Owner (the user, human), given in the same message for ST-18 to ST-37
- **Head of UX & Design:** the user, human, in session 2026-12-30: accepted the two ST-34 light-theme colour changes and the section-jump control rule (ST-30)
- **Merge:** PR #2642 at head `ea0d48f4b`, sachiv1984 (the user), 2026-12-30T13:00:47Z, merge commit `448e33adf`. CI on that head: 82 checks passed, 5 skipped; the 2 shown as failed belong to a cancelled duplicate Lighthouse run whose replacement passed
- **P1/P2 found defects filed during this EPIC:** BLG-OPS-251 (P2, v9.23), a CI speed gap: accepted by the user as Product Owner and Director of Quality, in session 2026-12-30, as a known issue to fix in v9.23
