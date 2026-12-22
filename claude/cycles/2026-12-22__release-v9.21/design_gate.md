**Owner:** PMO Lead
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-22
**Cycle:** 2026-12-22__release-v9.21

# Design Gate Record — 2026-12-22__release-v9.21

## Gate Status: PASSED

Completed: 2026-12-22
PMO Lead: confirmed
Head of UX & Design: confirmed (agent-mediated, Design Gate Engine)
Product Owner: confirmed (the user, in session, 2026-12-22). The Product Owner made four decisions and approved all five artefacts and the classifications:
- **ST-01:** the marker reads "Outside ranking", with no rank number; `momentum_rank` is the place in the stored ranking.
- **ST-02:** Open R uses the native price basis, matching Trade History's R.
- **ST-05:** no staleness threshold on Stop Freshness.
- **ST-08 and ST-40:** all code-written text in AI briefing and chat answers, including the withheld replacements, is carried in notes fields and marked "Added by the app".

All 90 items are classified and cleared. None is blocked.

| Classification | Count | Items |
|----------------|-------|-------|
| Design Required | 7 | ST-01, ST-02, ST-04, ST-05, ST-08, ST-10, ST-40 |
| Design Pre-Approved | 9 | ST-03, ST-06, ST-07, ST-11, ST-12, ST-52, ST-53, ST-70, ST-76 |
| Design Not Applicable | 74 | All other items |

**Classification notes:**
- **ST-03, ST-06 and ST-07 are Pre-Approved because they have already shipped.**
  - ST-03: v9.19 ST-21 made the Positions exit failure inline. The remainder removes three guard `alert()`s and adds a kept-values assertion.
  - ST-06: the stale flag and marker shipped at v9.14.
  - ST-07: the copy shipped at v9.19 and the in-form rejection at v9.20; the Strategy Rules owner's confirmation remains.

  Each verifies and closes (addendum), and Sprint Planning may lower their estimates.
- **ST-05 is Design Required:** its scope asks for a status indication if a threshold is adopted. The Product Owner rejected the threshold at this gate, so there is no display change.
- **ST-40 is Design Required for wording.** The design fixes the slots and the EXIT reasons. The AI Compliance & Governance Officer rules the final strings in-story (AC 1).
- **ST-52 and ST-53 are Pre-Approved with a condition.** They are dependency upgrades with no intended change. Any visible change in motion timing or easing, or in an icon, returns the story as Design Required (`design_gate_prompt.md` §6). The check list is in the addendum.
- **ST-12 is Pre-Approved.** It changes the data source, not the display.
- **Not Applicable with a condition:** ST-26 (provider sign-in), and ST-74 and ST-75 (a design pass if the decision changes a displayed figure).

## Item Classification Summary

| Item ID | Title | Classification | Rationale | Design Artefact | Frontend Spec | Gate Status | Confirmed by |
|---------|-------|----------------|-----------|-----------------|---------------|-------------|--------------|
| ST-01 (BLG-FEAT-105) | Show which holdings are outside the momentum ranking on Positions and the Dashboard, before month end | Design Required | New marker, header date and Today list group | `docs/design/2026-12-22__release-v9.21/month-end-ranking/decision_record.md` | `pages/positions.md` v2.36 → v2.37 (§Month-End Ranking); `pages/dashboard.md` v4.15 → v4.16 (§1B group 4) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-02 (BLG-FEAT-106) | Show each open position's open R on Positions | Design Required | New column; metric definition | `docs/design/2026-12-22__release-v9.21/open-r/decision_record.md` | `pages/positions.md` v2.37 (§Open R) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-03 (BLG-FE-232) | Positions page exit failures still use a browser alert; adopt ExitModal's inline error | Design Pre-Approved | Already shipped at v9.19 ST-21; remainder removes three guard alerts | N/A | `pages/positions.md` v2.37 (locked: §Exit Submit, v2.34) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-04 (BLG-FE-233) | Stop Freshness panel: fix the 48 h and negative-age formats, follow page refresh, and explain its states | Design Required | Changed format, new Retry and hint, refresh behaviour | `docs/design/2026-12-22__release-v9.21/stop-freshness/decision_record.md` §3–§5 | `pages/system_status.md` v1.4 → v1.5 (§Stop Freshness Panel) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-05 (BLG-FEAT-100) | Decide whether Stop Freshness needs a staleness threshold | Design Required | Possible status indication; decided at this gate: no threshold | `stop-freshness` §2 | `pages/system_status.md` v1.5 (Neutral display) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-06 (BLG-FE-234) | Mark a position's price as stale when the live price fetch fails | Design Pre-Approved | Already shipped at v9.14; verify and close | N/A | `pages/positions.md` v2.37 (locked: §Stale Price Marker, v2.21) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-07 (BLG-UX-06) | Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors | Design Pre-Approved | Copy shipped at v9.19, in-form rejection at v9.20; owner confirmation remains | N/A | `components/position_form.md` v1.17 (locked) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-08 (BLG-UX-07) | Mark code-written notes in AI briefing and chat answers as system-added | Design Required | New system-added treatment; response shape | `docs/design/2026-12-22__release-v9.21/ai-system-text/decision_record.md` §3–§4 | `pages/dashboard.md` v4.16 (§App-Written Notes); `pages/positions.md` v2.37 (§Ask the AI Widget → App-Written Notes) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-09 (BLG-FE-235) | Remove five uncalled state-changing client methods | Design Not Applicable | No visible change (dead client code) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-10 (BLG-FE-236) | Daily Position Monitor footer says "All positions healthy" while an in-grace position is below its stop | Design Required | Changed footer wording | `docs/design/2026-12-22__release-v9.21/monitor-footer/decision_record.md` | `pages/positions.md` v2.37 (§Monitor Suggestions footer) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-11 (BLG-FE-238) | Add `aria-expanded` and `aria-controls` to the SI-02 Gate Status toggle | Design Pre-Approved | Implements the pattern spec as written | N/A | `patterns/gate_status_indicator.md` v1.0 (locked: §Accessibility item 2) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-12 (BLG-OPS-238) | Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token | Design Pre-Approved | Restores existing displays (earnings, sector, gap risk); no UI change | N/A | `pages/positions.md` v2.37 (locked: §Alerts Column, §Earnings Unknown, §Gap Risk Badge) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-13 (BLG-OPS-239) | Keep the nightly-stop staleness check meaningful when the free instance restarts | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-14 (BLG-OPS-240) | Review api_call_log retention: 24 MB, 57% of the production database | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-15 (BLG-OPS-244) | Alert within one trading day when a data provider feature has no successful call | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-16 (BLG-OPS-232) | Run the nightly position jobs against staging, or say on staging that they do not run | Design Not Applicable | Workflows or runbook; no app screen | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-17 (BLG-QA-229) | Repeat the Stop Freshness manual check with stamped positions | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-18 (BLG-QA-294) | Check the tax-year report against current data before the 5 April 2027 year end | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-19 (BLG-OPS-209) | Log the nightly screener run's server-side duration | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-20 (BLG-OPS-210) | Choose an automated path for the monthly CI usage report's pull request | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-21 (BLG-OPS-211) | Confirm on main that governance-only PRs skip the five code-test suites | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-22 (BLG-OPS-212) | Record DS-39 momentum_signal_runs Live Confirmation on staging and production | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-23 (BLG-OPS-216) | Give the visual snapshot workflow permission to push regenerated baselines | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-24 (BLG-OPS-219) | Update the Anthropic key's Scope and key type in the credential inventory and security register | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-25 (BLG-OPS-222) | Poll the GitHub Pages front end as well as the API's /health | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-26 (BLG-SEC-48) | Put access control in front of the front end and the API | Design Not Applicable | Provider sign-in; no app screen changes (condition in addendum) | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-27 (BLG-OPS-234) | Check the Worker's edge secret before deploying it, and turn off Worker preview URLs | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-28 (BLG-BE-247) | Turn on row-level security for every table the backend creates, and check it in CI | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-29 (BLG-SEC-45) | Drop the unused allow_credentials flag from the API's CORS middleware | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-30 (BLG-SEC-47) | Send `Cache-Control: no-store` on every API response that carries portfolio data | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-31 (BLG-AI-47) | Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-32 (BLG-AI-44) | Stop the debrief focus sentence repeating note dates and rewording note numbers | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-33 (BLG-AI-41) | Label what each number in the debrief prompt is, so the focus sentence states it correctly | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-34 (BLG-AI-45) | Check the debrief focus sentence's day counts and stop-history claims, which the number check cannot see | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-35 (BLG-AI-36) | Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-36 (BLG-AI-32) | Journal summary check: advisory phrasings outside the ruled forms, and attribution after the clause | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-37 (BLG-AI-33) | Make the reported-speech check linear and close its test gaps | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-38 (BLG-AI-34) | Daily briefing and chat check: catch "too loose/tight", halve/double/trail and "don't hesitate to" | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-39 (BLG-AI-37) | One shared set of advice and non-advice sentences for every §13.2 output check | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-40 (BLG-AI-38) | Withheld briefing and chat copy hints at the advice it hides and invites rephrasing | Design Required | Changed user-visible copy; code-written EXIT reasons | `ai-system-text` §5 (drafts; final wording by the AI Compliance & Governance Officer in-story) | `pages/dashboard.md` v4.16 (§App-Written Notes) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-41 (BLG-AI-39) | Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-42 (BLG-AI-40) | Briefing and chat check: two-verb negations withheld, and pronoun or "just" advice missed | Design Not Applicable | AI output check or prompt (backend); covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-43 (BLG-GOV-399) | Review the first live quarterly AI output sample from production | Design Not Applicable | Sample review; no output change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-44 (BLG-BE-186) | Link override events to their position, and bound the AI debrief's flags to the trade's window | Design Not Applicable | Backend data and AI prompt inputs; covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-45 (BLG-BE-187) | Detect the live month-end on the exchange calendar, not weekdays only | Design Not Applicable | Backend rule; shares the month-end helper with ST-01's date fields (addendum) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-46 (BLG-BE-189) | Decide whether checklist_skipped should count plans rather than saves | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-47 (BLG-BE-191) | Monthly P&L narrative treats missing restatement fields as "not restated" | Design Not Applicable | Backend; covered §13 review (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-48 (BLG-TECH-25) | Upgrade the anthropic Python SDK from 0.105 to 2.x | Design Not Applicable | SDK upgrade; no AI behaviour change; covered §13 reviews (below) | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-49 (BLG-TECH-26) | Remove the unused SQLAlchemy dependency | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-50 (BLG-TECH-27) | Upgrade reportlab from 4.2 to 5.x and test the tax-year PDF build | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-51 (BLG-TECH-28) | Upgrade uvicorn from 0.24 to 0.54 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-52 (BLG-TECH-29) | Upgrade framer-motion from 12 to 14 with a design check | Design Pre-Approved | Dependency upgrade; no intended change; staging design check (condition in addendum) | N/A | All page specs unchanged (locked at their current versions) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-53 (BLG-TECH-30) | Upgrade lucide-react from 0.563 to 1.x with a design check | Design Pre-Approved | As ST-52, for icons | N/A | All page specs unchanged (locked at their current versions) | ✅ Cleared (addendum) | Head of UX & Design + Product Owner |
| ST-54 (BLG-QA-291) | Validate the shared Playwright mocks against the OpenAPI response schemas in CI | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-55 (BLG-QA-291) | Mutation-test the P&L, FX and exit paths and refresh the strategy-rule traceability matrix | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-56 (BLG-QA-291) | Cut fixed waits, record shard durations, triage skips and open QA items, and file the test-health report | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-57 (BLG-QA-289) | Regenerate the state-changing action inventory from a full-suite call log | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-58 (BLG-QA-236) | Keep the state-changing action inventory in step with the code | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-59 (BLG-QA-233) | Assert the Post-Trade Debrief button text colour directly | Design Not Applicable | Test of an existing colour | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-60 (BLG-QA-234) | Stop the frontend route check passing a literal path through a parameter route | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-61 (BLG-QA-239) | Test that live signal generation gives no entry signals for an unknown market | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-62 (BLG-QA-241) | Rebalance the Playwright shards: shard 1 sets the E2E critical path | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-63 (BLG-QA-242) | Stub the backoff sleep in the retry tests instead of sleeping for real | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-64 (BLG-QA-243) | Add pytest --durations output to the CI Pytest Suite | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-65 (BLG-QA-244) | Suppress the ⌘K tip toast in Playwright by default | Design Not Applicable | Test harness only | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-66 (BLG-QA-245) | Cover the Strategy Benchmark unmapped exit-reason fallback in the Trade Log contrast scan | Design Not Applicable | Test coverage only | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-67 (BLG-SPEC-249) | Correct the SI-02 linked-trade-plan definition: join trade_history.position_id, not trade_history.id | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-68 (BLG-SPEC-207) | check_data_model_drift.py: strip SQL comments only outside quotes, and fix two default-normalisation false positives | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-69 (BLG-SPEC-209) | Correct the external API dependency register and credential inventory for Alpaca news and the inactive Stooq and Twelve Data fetchers | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-70 (BLG-SPEC-210) | Document the unknown-regime response shapes on three endpoints, and drop the unruled branches from two page specs | Design Pre-Approved | Spec debt: removes unruled branches from two page specs; no UI change | N/A | `pages/dashboard.md` v4.16, `pages/signals.md` v0.12 (edited in-story) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-71 (BLG-SPEC-211) | Remove the retired generate-thesis endpoint from live documents | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-72 (BLG-SPEC-212) | Strategy version comparison contract defines `win_rate` by R, the code by P&L | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-73 (BLG-SPEC-213) | Effort-weighted PVR weighs every hour-scale estimate at 0.15 days, including `M (~10 hrs)` | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-74 (BLG-SPEC-218) | Open-position unrealised pnl uses a different basis from realised pnl | Design Not Applicable | Decision first; a displayed-figure change needs a design pass (condition in addendum) | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-75 (BLG-SPEC-219) | positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says | Design Not Applicable | As ST-74 | N/A | N/A | ✅ Cleared (condition in addendum) | Head of UX & Design + Product Owner |
| ST-76 (BLG-SPEC-220) | List "Daily Monitor" as a secondary button in design_system.md | Design Pre-Approved | Spec correction to match the shipped secondary button | N/A | `design_system.md` v1.39 (edited in-story; cites `positions.md` v2.24) | ✅ Cleared | Head of UX & Design + Product Owner |
| ST-77 (BLG-GOV-424) | Archive Resolved escalation records out of .claude_current_state.json | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-78 (BLG-GOV-437) | Fail a new P1/P2 backlog item for the active cycle that has no Merge Gate acceptance row | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-79 (BLG-GOV-439) | Split P3 into P3-next and P3-parked so the ready pool counts only what a release could take | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-80 (BLG-QA-293) | Plan production-only acceptance checks at Sprint Planning and run them at Delivery Verification | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-81 (BLG-GOV-444) | Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06 | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-82 (BLG-GOV-429) | Roadmap §7.2: compute the role-share rows read-only, and append them only in the STEP 9 write | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-83 (BLG-GOV-379) | Split `execution_prompt.md` into a core plus an appendix so it fits a single read | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-84 (BLG-GOV-380) | Split `shared_standards.md` into a core plus an appendix so it fits a single read | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-85 (BLG-GOV-381) | Trim or split `post_ship_closure.md` so it fits a single read | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-86 (BLG-GOV-383) | Split `release_planning_prompt.md` so it fits a single read | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-87 (BLG-GOV-384) | Let compute_effort_weighted_pvr.py take the window as an argument | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-88 (BLG-GOV-394) | Append the role-share history row at post-ship closure | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-89 (BLG-GOV-396) | Release Planning §1.3a: read the gate scan's "explicitly ungated" and "known non-gate dates" sections | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |
| ST-90 (BLG-GOV-402) | Footnote the corrected v9.1–v9.5 and v9.3–v9.7 effort-weighted readings in `product_value_ratio_history.md` | Design Not Applicable | Backend, operations, CI, tests, specs or governance; no user-visible change | N/A | N/A | ✅ Cleared | Head of UX & Design |

## §13 Boundary Pre-Check

**AI-calling items: no flags.** No item introduces a new AI-calling endpoint, so the AI endpoint security checklist is not triggered. Items that touch an existing AI call or its output each have a covering §13 review:
- **Post-trade debrief:** ST-32, ST-33, ST-34, ST-35, ST-44. Covered by `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`. Each AI-output story's check cites §13.2's AI-text sentence and the §13.5 ST-06 debrief row (slice §13 clause-citation rule).
- **Journal summary:** ST-36, ST-37. Covered by `docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md` (§13.5 AI journal summary row).
- **Daily briefing and chat:** ST-08, ST-38, ST-39, ST-40, ST-41, ST-42. Covered by `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` (§13.5 BLG-FEAT-50/51 row).
  - ST-08 moves code-written text into separate fields and never edits model text.
  - ST-40's EXIT reasons restate §8 conditions the app already shows (Exits due) and name no parameter change.
- **Monthly P&L narrative:** ST-47. Covered by `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`. Either branch (503 with no model call, or an explicit restatement-unavailable input) narrows what the model is told; neither adds output.
- **SDK upgrade:** ST-48 changes the client library only; prompts, models and outputs are unchanged. The reviews above continue to apply.
- **Governance and sample review:** ST-43 (the first live quarterly sample) and ST-81 (the §13.5 re-attestation) review existing features and change no AI call.

**Non-AI §13 notes** (recorded, not blocking):
- **ST-01:** display of an existing strategy test's state. Nothing is labelled a recommendation before the evaluation day, and no rank or score is shown. The Today group is a link, like every Today item.
- **ST-02:** a figure computed from the user's own position, with no suggestion to act.
- **ST-10:** counts rows the Monitor already lists.

## Blocked Items

None.

## Pre-Approval Checks

The full tables are in each design record. Each item below cites its record's section, with what the check found and how each gap is closed. Every gap is closed by a story in the slice or by an artefact or spec change; filing a backlog item closed none.

### ST-01 — Month-end ranking on Positions and the Dashboard

`month-end-ranking` §6.
- **Data sources — three gaps, each closed by artefact change** (addendum):
  - The rank number "N" has no source: the run marker stores tickers only (`database.py:4390`). Closed by the Product Owner decision: no N.
  - No field gives the header's next month-end date.
  - No field gives the "last three trading days" window.

  The last two are closed by `next_rebalance_date` and `trading_days_to_rebalance`, from the job's own helper. Every field covers every open position (`position_endpoints.md:94`).
- **Writers:** "The ranking is written only by the momentum run" holds. The only writer is `record_momentum_signal_run` (`database.py:4403`), called from `signal_service.py:413` (via `:342`, `:386`), on `POST /signals/generate` (`main.py:1470`), scheduled by `daily-snapshot.yml:48` at 16:00 UTC on weekdays. The "same last-trading-day rule" holds for `signal_service.py:418`, which ST-45 replaces this cycle; both use one helper (addendum).
- **Worked examples:** 16 rows across the Positions marker, the expanded row, the header and the Today list. They cover the window edges (7, 2 and 0 trading days), the month-end day before the run and after the job, UTC midnight, a weekend before a Monday month end, a UK bank holiday after ST-45, a stale run (8 days), no run ever, risk-off, stop reached, split pending, in grace, an empty ranking, and the position closing. Run-date source: `GET /positions` `ranking_run_date`.
- **Dependent states:** the marker against the exit condition, the split, and `in_top_ranking` true / false / null; the Today group against the window and the `GET /positions` state.
- **Callers:** `GET /positions` (additive; 12 `src/` readers listed); `get_positions_with_prices()` is not changed (`main.py:719`, `reports_service.py:186`, `health_service.py:379`); the month-end helper is used at `signal_service.py:484` and by the new fields.

### ST-02 — Open R

`open-r` §4.
- **Data sources:** `current_price_native`, `entry_price` and `initial_stop` on every `GET /positions` row.
- **Writers — gap, closed by the Product Owner decision:** the slice's "sterling basis, consistent with Trade History's R" is contradicted by `TradeHistoryTable.js:28–35` (native, no FX; `stop_price` = `positions.initial_stop`, `database.py:6547–6551`). Open R uses the native basis, and AC 2 is restated (addendum).
- **Worked examples:** 8 rows on the table, the grid and Trade History. They cover UK, US with NULL `entry_fx_rate`, breakeven, null stop, stop = entry, null price, split pending, and non-exact rounding (0.5308 → "+0.53R"). No date rule.
- **Dependent states:** split pending; price live / stale / null.
- **Callers:** the new `computeOpenR` in the table and `PositionCard.js`; the R entries in `metrics_definitions.md`.

### ST-04, ST-05 — Stop Freshness panel

`stop-freshness` §6.
- **Data sources:** none new.
- **Writers:** the hint's claim holds (`metrics_definitions.md` §Stop Freshness Source). "Refresh re-requests the panel" does not hold today (`SystemStatus.js:383`, `:206`); that is the defect ST-04 fixes.
- **Worked examples:** 10 format rows: null, −0.4, 0, 18.44, 47.94, 47.96, 48.0, 71.6, 77.4, and 150.2 (stale for a week). Server-computed ages, so UTC midnight and weekends change no rule. No threshold (Product Owner decision).
- **Dependent states:** the Auto-refresh switch; `never_recalculated` 0 or more; query error or ok.
- **Callers:** `formatStopAge` at `SystemStatus.js:76`, `:86`; SC-SS-09b's expectation changes (addendum).

### ST-08, ST-40 — App-written text in AI answers

`ai-system-text` §6.
- **Data sources — gap, in the story's own scope:** no notes field exists today. ST-08 adds `summary_notes`, `actions[i].description_notes` and `response_notes`, with the contract and `openapi.yaml`. The EXIT reason comes from the briefing's own snapshot (`get_positions`, `ai_service.py:1005`), which covers every open position.
- **Writers:** "only code appends to the three fields" holds (`ai_service.py:299–300`, `:1121–1122`, `:1124–1126`, `:1429`, `:1446`). "Model text is never edited" holds (`_finalise`, `:1110–1127`).
- **Worked examples:** 11 rows across the briefing card, the briefing chat answer and the chat widget (Positions and Signals). They cover no note, a stop-time note, the ticker caveat, a withheld summary, a withheld EXIT (risk-off; both conditions), a withheld HOLD, all withheld, a withheld chat answer, and two notes together. No date rule.
- **Dependent states:** notes empty or present; EXIT reason by condition; card states unchanged.
- **Callers:** `AiDailyBriefing.js:81`, `:107`; `AiChatWidget.js:115`; the three withheld constants and the tests that assert them; the stop-time and caveat appenders. ST-08 and ST-40 are sequenced (addendum).

### ST-10 — Monitor footer

`monitor-footer` §3.
- **Data sources:** none new.
- **Writers:** the in-grace "hold" reason holds (`MonitorModal.js:35–36`).
- **Worked examples:** 8 rows: healthy; one and two in-grace breaches; mixed; two exits; a selection; risk-off in grace; no positions.
- **Dependent states:** row reason; selection.
- **Callers:** `MonitorModal.js` only. Collision grep: SC-MGS-01 (`monitor-grace-aware-suggestions.spec.js:77`) changes (addendum).

## Notes

### Invocation

Invoked as "run design gate v9.21". The prompt's exact form is `run design-gate --cycle <cycle_id>`. The request was read as `run design-gate --cycle 2026-12-22__release-v9.21`, the only active cycle (state `Release_Planning_Complete`), as at v7.9 and v9.20. Recorded so the next run uses the exact form.

### Post-gate-correction addendum

`claude/cycles/2026-12-22__release-v9.21/stage4_backlog_slice_addendum.md` was created with 12 entries: ST-01, ST-02, ST-03, ST-06, ST-07, ST-08, ST-10, ST-04 and ST-05 together, ST-40, ST-52 and ST-53 together, ST-74 and ST-75 together, and ST-26. Sprint Planning and Sprint Execution must read it with the sealed slice. No entry changes scope. The ST-03, ST-06 and ST-07 entries record what has already shipped; Sprint Planning may lower their estimates.

### Artefacts produced and specs updated

- **Design artefacts:** 5 decision records under `docs/design/2026-12-22__release-v9.21/`:
  - `month-end-ranking` (ST-01)
  - `open-r` (ST-02)
  - `stop-freshness` (ST-04, ST-05)
  - `ai-system-text` (ST-08, ST-40)
  - `monitor-footer` (ST-10)
- **Frontend specs:** 3 updated, each logged in `prompt_change_log.md`:
  - `positions.md` 2.36→2.37
  - `dashboard.md` 4.15→4.16
  - `system_status.md` 1.4→1.5

### Decisions still open before or during the build (not design-gate items)

- **ST-08:** Sprint Planning pulls the `[STOP-TIME-MISSING]` miss rate before it seals. This is a read-only production query through the Supabase MCP server, shown to the user first (the slice's Scope bullet 1).
- **ST-40:** the AI Compliance & Governance Officer's re-ruling of the strings, before the change (AC 1).
- **ST-07:** the Strategy Rules & System Intent Owner's confirmation that the reject behaviour is unchanged (AC 3).
- **ST-46, ST-47, ST-74, ST-75:** their own decisions (Product Owner; Data Model & Domain Schema Owner).

### Obligations passed to Sprint Execution (outside this gate's write scope)

- **New API fields:**
  - `GET /positions`: `in_top_ranking`, `momentum_rank`, `ranking_run_date`, `next_rebalance_date` and `trading_days_to_rebalance` (ST-01), in `position_endpoints.md` and `openapi.yaml` in the same commit.
  - `POST /ai/daily-briefing`: `summary_notes`, `actions[i].description_notes`. `POST /ai/chat`: `response_notes` (ST-08), in `ai_endpoints.md` and `openapi.yaml`.

  No new route, so `backend/routers/test.py` and the System Status endpoint count are unchanged.
- **ST-02:** the Open R entry in `metrics_definitions.md` (native basis, `formatR` rounding).
- **ST-05:** the rationale on `metrics_definitions.md` §Stop Freshness's "Threshold: none" line (`stop-freshness` §2).
- **ST-11:** drop the "reference does not set either yet" note from `patterns/gate_status_indicator.md` §Accessibility item 2 (AC 2).
- **ST-01 copy and ST-40 strings:** run `scripts/check_ui_copy_forbidden_phrases.py`.

### Observations for filing (outside this gate's write scope; `/backlog-add` at Sprint Planning)

- **`positions.md` and `dashboard.md` headings carry story IDs** (carried from v9.20's observation; for example "Exit Submit (v2.34 — ST-21, BLG-BE-228)"). CLAUDE.md §2 forbids IDs in headings. The sections this gate added carry none.
- **The Today list spec's "Card 4" references** (`dashboard.md` §4 Card 4 Signal Status) describe a card §1B removed at v4.0. ST-70 edits that section, so it should check whether the card section is still live.
