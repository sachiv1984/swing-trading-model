Owner: Head of Specs Team
Class: Planning Document (Class 4)
Status: Active
Release: v9.23
Cycle: 2026-12-31__release-v9.23
Last Updated: 2026-12-31 (created; Release Planning `2026-12-31__release-v9.23` STEP 2)

## Release Scope — v9.23 Page Clarity, App Resilience and Backlog Clearance

108 items (S2-IDs) across 7 EPICs, one per backlog item, 55.10 estimated days. Capacity is ~48–56 days for this cycle, the same doubled band as v9.21 and v9.22, by user instruction (2026-12-31). Acceptance criteria are in `claude/cycles/2026-12-31__release-v9.23/stage4_backlog_slice.md`. Roadmap: `current_roadmap.md` §1 names v9.23 as the next planned release. It has no §3 section, because the Product Owner chose to plan without a rebalance (2026-12-31).

### Items in scope
| S2-ID | Epic | Description |
|-------|------|-------------|
| S2-01 | EPIC-01 | Open Positions on the decision-first table and remember the chosen view (`BLG-FE-385`) |
| S2-02 | EPIC-01 | Make the Dashboard Screener Hits card count only today's new signals (`BLG-FE-386`) |
| S2-03 | EPIC-01 | Give Trade Entry's two "Fill Price" fields different names (`BLG-FE-387`) |
| S2-04 | EPIC-01 | Show the real fee rate in cost breakdowns and limit fee rates in Settings (`BLG-FE-388`) |
| S2-05 | EPIC-01 | Show portfolio value, today's change and cash in one line on the Dashboard (`BLG-FE-380`) |
| S2-06 | EPIC-01 | Add a batch earnings lookup so the Dashboard makes one earnings request (`BLG-BE-241`) |
| S2-07 | EPIC-01 | Show failed earnings lookups on the Dashboard Earnings card (`BLG-FE-333`) |
| S2-08 | EPIC-01 | Name the month of the signals shown, and warn when they are old (`BLG-FE-389`) |
| S2-09 | EPIC-01 | Tidy three small inconsistencies in the Positions decision-first table (`BLG-FE-290`) |
| S2-10 | EPIC-01 | Fix four small gaps in the Positions decision-first code (`BLG-FE-292`) |
| S2-11 | EPIC-01 | Stop the Strategy Compliance panel clipping its table on narrow screens (`BLG-FE-293`) |
| S2-12 | EPIC-01 | Use stop_last_moved_date for the Strategy Compliance panel's Stop Age (`BLG-BE-216`) |
| S2-13 | EPIC-01 | Store each position's distance to stop at the nightly run, and show on Positions whether it moved closer (`BLG-BE-240`) |
| S2-14 | EPIC-01 | Show a confirmed stock split on Positions, Trade History and the tax-year report (`BLG-FE-329`) |
| S2-15 | EPIC-01 | Split dialog: word a cost increase correctly when the entered share count is above the exact result (`BLG-FE-330`) |
| S2-16 | EPIC-01 | Make UK earnings behave the same on the Screener, Watchlist and Positions (`BLG-FE-334`) |
| S2-17 | EPIC-02 | Say "not enough history" instead of "At Peak" or a 0% drawdown (`BLG-FE-390`) |
| S2-18 | EPIC-02 | Add a portfolio value chart to Performance (`BLG-FE-381`) |
| S2-19 | EPIC-02 | Harden the section index and Performance deep links (`BLG-FE-302`) |
| S2-20 | EPIC-02 | Keep the page's params and jump again when the palette opens a Performance section (`BLG-FE-336`) |
| S2-21 | EPIC-02 | Show the Discipline & Compliance window, or pass the page period to its endpoint (`BLG-FE-299`) |
| S2-22 | EPIC-02 | Tidy the Performance Summary card order and the "Not enough trades" call to action (`BLG-FE-301`) |
| S2-23 | EPIC-02 | Make the dark-theme Monthly heatmap tiles stand out and show magnitude (`BLG-FE-307`) |
| S2-24 | EPIC-02 | Give the calendar's outside-month days a dark-theme colour (`BLG-FE-305`) |
| S2-25 | EPIC-02 | Trade History calendar: show the stale-price caveat with the live unrealised figure (`BLG-FE-331`) |
| S2-26 | EPIC-02 | Word "Not known" on Trade History by its reason (`BLG-FE-338`) |
| S2-27 | EPIC-02 | Add the price and currency effect columns to the trade CSV exports (`BLG-FE-340`) |
| S2-28 | EPIC-02 | Word the Trade Plan stored-stop line for an untouched pre-filled stop, without "§5" (`BLG-FE-297`) |
| S2-29 | EPIC-02 | Decide whether editing a trade plan may fill an empty "Regime at Entry" with today's regime (`BLG-FE-343`) |
| S2-30 | EPIC-02 | Record or block checklist edits on a plan linked to a position (`BLG-BE-237`) |
| S2-31 | EPIC-02 | Decide and ship the "Weekly review" rename of the Weekly Digest (`BLG-UX-22`) |
| S2-32 | EPIC-02 | Make the Weekly Digest's realised P&L window 7 dates, or name it (`BLG-BE-238`) |
| S2-33 | EPIC-02 | Let the owner download all their records in one file (`BLG-FEAT-104`) |
| S2-34 | EPIC-03 | Add page-level error boundaries so one failing component does not blank the whole app (`BLG-FE-324`) |
| S2-35 | EPIC-03 | Give the app shell's gradient and overlapped text a contrast axe can decide (`BLG-FE-332`) |
| S2-36 | EPIC-03 | Raise the shared UI primitives' focus ring to the design system's focus appearance (`BLG-FE-341`) |
| S2-37 | EPIC-03 | Stop the components/ui enter and exit animations under reduced motion (`BLG-FE-344`) |
| S2-38 | EPIC-03 | Return focus to the opener when the journeys' dialogs, panels and command palette close (`BLG-FE-346`) |
| S2-39 | EPIC-03 | Keep the Signals market filter label readable with WCAG text spacing (`BLG-FE-348`) |
| S2-40 | EPIC-03 | Give resolved Signal cards an AA-safe de-emphasis (`BLG-FE-306`) |
| S2-41 | EPIC-03 | Decide how Settings handles unsaved edits when the user follows a link (`BLG-FE-337`) |
| S2-42 | EPIC-03 | Remove the one-time legacy localStorage clean-up (`BLG-FE-354`) |
| S2-43 | EPIC-03 | Check that notification re-delivery never sends rows created while a preference was off (`BLG-BE-224`) |
| S2-44 | EPIC-03 | Stop re-delivery from sending a backlog of alerts once Telegram is configured (`BLG-BE-225`) |
| S2-45 | EPIC-03 | Make Telegram the canonical alert channel and resolve DEV-ST04-01 (`BLG-SPEC-253`) |
| S2-46 | EPIC-03 | Show on Notification Preferences when Telegram is not configured (`BLG-FE-326`) |
| S2-47 | EPIC-03 | Make the Notification History "Notified" column match actual delivery (`BLG-FE-327`) |
| S2-48 | EPIC-03 | Rename the SI-05 digest links to the current page names (`BLG-BE-222`) |
| S2-49 | EPIC-04 | Remove the remaining UK pence guesses: the ATR "above 100" rule and price alerts without a market (`BLG-BE-217`) |
| S2-50 | EPIC-04 | Convert screener and ATR prices for UK listings from the quote currency, not always by 100 (`BLG-BE-218`) |
| S2-51 | EPIC-04 | Stop the Research View and the AI thesis reading a US signal's GBP ATR as dollars (`BLG-BE-220`) |
| S2-52 | EPIC-04 | Stop P&L reconciliation flagging partial exits and closed trades from before the position link was stored (`BLG-BE-219`) |
| S2-53 | EPIC-04 | Debrief summary shows stops that do not fit the exit (`BLG-BE-227`) |
| S2-54 | EPIC-04 | Test the post-trade debrief against recorded real trades and model sentences (`BLG-QA-275`) |
| S2-55 | EPIC-04 | Put a plan's prices in post-split units when a closed trade had a stock split (`BLG-BE-262`) |
| S2-56 | EPIC-04 | Find why two stop exits recorded a stop the trade never traded at (`BLG-BE-248`) |
| S2-57 | EPIC-04 | Split-adjust the trade plan stop in the grace-period alert read (`BLG-BE-230`) |
| S2-58 | EPIC-04 | Tidy the split read path: internal keys in tag search, and the lifecycle reason while pending (`BLG-BE-232`) |
| S2-59 | EPIC-04 | Keep closed and abandoned trade plans terminal (`BLG-BE-214`) |
| S2-60 | EPIC-04 | Scope the analytics trade read to the portfolio and stop a null P&L breaking Trade History (`BLG-BE-242`) |
| S2-61 | EPIC-04 | Use the UTC date for the analytics period cutoffs (`BLG-BE-239`) |
| S2-62 | EPIC-04 | Make the generic idempotency-key pattern stop overlapping requests (`BLG-BE-244`) |
| S2-63 | EPIC-04 | Tell a failed earnings lookup apart in the pre-entry check and Research (`BLG-BE-233`) |
| S2-64 | EPIC-04 | Name the provider in the earnings and sector responses (`BLG-SPEC-250`) |
| S2-65 | EPIC-04 | Fill in sector and industry when adding a ticker, and stop Yahoo refusals blocking it (`BLG-BE-259`) |
| S2-66 | EPIC-04 | Stop two outdated signals status ensure-functions logging false errors at every production startup (`BLG-BE-221`) |
| S2-67 | EPIC-04 | Surface a failed startup schema-ensure step on GET /health (`BLG-BE-249`) |
| S2-68 | EPIC-04 | GET /health always reports the AI journal as unavailable (`BLG-BE-253`) |
| S2-69 | EPIC-04 | Wrap long tags in the tax-year PDF (`BLG-BE-254`) |
| S2-70 | EPIC-04 | Send the monthly P&L summary through the fail-safe sampling wrapper (`BLG-BE-260`) |
| S2-71 | EPIC-05 | Review real production outputs of the AI features changed in v9.20 to v9.22 (`BLG-AI-57`) |
| S2-72 | EPIC-05 | Trading-change check: catch plain advice that still passes (`BLG-AI-55`) |
| S2-73 | EPIC-05 | Stop "Improve with AI" describing the planned entry as a breakout level (`BLG-AI-53`) |
| S2-74 | EPIC-05 | Say an in-grace stop is held by rule, not "not recalculated since entry" (`BLG-AI-56`) |
| S2-75 | EPIC-05 | Rotate the Alpaca key and bring the paper trading key into the key documents (`BLG-SEC-56`) |
| S2-76 | EPIC-05 | Stop a Playwright shard after 10 failures (`BLG-OPS-251`) |
| S2-77 | EPIC-05 | Bring pull-request runs of the backend tests back under 5 minutes (`BLG-OPS-255`) |
| S2-78 | EPIC-05 | Run the stop health check after each deploy again (`BLG-OPS-254`) |
| S2-79 | EPIC-06 | Give the chart test-data seeds UK prices in pounds (`BLG-QA-283`) |
| S2-80 | EPIC-06 | Seed staging with fee rates as fractions, not percentages (`BLG-QA-303`) |
| S2-81 | EPIC-06 | Run the overdue quarterly Playwright and staging re-run (`BLG-QA-302`) |
| S2-82 | EPIC-06 | Make Phase B tests refuse a database that is not the CI or a local throwaway one (`BLG-QA-284`) |
| S2-83 | EPIC-06 | Stop `test_replay_router.py` breaking later tests when it imports the app first (`BLG-QA-304`) |
| S2-84 | EPIC-06 | Run the 11 pytest tests that skip in every CI run, and fail CI when a test skips unexpectedly (`BLG-QA-298`) |
| S2-85 | EPIC-06 | Make a failing Jest check block a merge (`BLG-QA-305`) |
| S2-86 | EPIC-06 | Give src unit tests a Jest override in eslint.config.mjs (`BLG-QA-280`) |
| S2-87 | EPIC-06 | Make the ESLint feedback hook's findings reach the agent (`BLG-QA-278`) |
| S2-88 | EPIC-06 | Fix the stale mutmut pilot sizing test so the pilot can run (`BLG-QA-282`) |
| S2-89 | EPIC-06 | Replace the source-text checks for split suppression with behavioural tests (`BLG-QA-277`) |
| S2-90 | EPIC-06 | Move the ST-35 QA evidence sample fixture out of the cycle folder (`BLG-QA-292`) |
| S2-91 | EPIC-06 | Turn on the JavaScript bundle budget check now that the route split has landed (`BLG-QA-286`) |
| S2-92 | EPIC-06 | Stop the dark Positions table accessibility test failing on its first try (`BLG-QA-299`) |
| S2-93 | EPIC-06 | Add dark-theme axe scans of the populated Positions card and table views (`BLG-QA-288`) |
| S2-94 | EPIC-06 | Share one set of position-state fixtures across the Positions and Dashboard tests (`BLG-QA-295`) |
| S2-95 | EPIC-06 | Correct the Playwright mocks that do not match the API (`BLG-QA-297`) |
| S2-96 | EPIC-06 | Regenerate the out-of-date visual baselines and decide whether they block a merge (`BLG-QA-296`) |
| S2-97 | EPIC-06 | Review the Playwright suite and merge the overlapping scans (`BLG-QA-301`) |
| S2-98 | EPIC-07 | Review the release seating method (Release Planning §1.4c) as one rule (`BLG-GOV-454`) |
| S2-99 | EPIC-07 | Make Release Planning check how long ago the last scheduled rebalance ran (`BLG-GOV-443`) |
| S2-100 | EPIC-07 | Say whether one U-item counts toward both mandatory pull-forwards (`BLG-GOV-442`) |
| S2-101 | EPIC-07 | Read §7.2's role-share ceiling from the split-credit tally (`BLG-GOV-441`) |
| S2-102 | EPIC-07 | Open an issue for every recurring duty when it falls due (`BLG-OPS-252`) |
| S2-103 | EPIC-07 | Name the defect table and the evidence-log check in the governance prompts (`BLG-GOV-453`) |
| S2-104 | EPIC-07 | Settle leftover GitHub issues at release close, and report a failed issue close (`BLG-GOV-448`) |
| S2-105 | EPIC-07 | Bring openapi.yaml response schemas up to what the API returns (`BLG-SPEC-252`) |
| S2-106 | EPIC-07 | Extend check_data_model_drift.py's column checks beyond the five "Table" sections (`BLG-SPEC-248`) |
| S2-107 | EPIC-07 | Correct the currency of `initial_stop` in the positions contract (`BLG-SPEC-254`) |
| S2-108 | EPIC-07 | Close the out-of-date DEV-01 news panel record in `screener_results.md` (`BLG-SPEC-255`) |

### Items explicitly deferred
| Item | Reason | Target |
|------|--------|--------|
| `BLG-TECH-21` (P2) | Standing override: needs its own release (target v10.0). Its AC names the 2027-02-16 accept-risk review date | v10.0 |
| `BLG-BE-251` (P1) | Shipped. Waits for the production month-end read, from 2027-01-01 | TBD |
| `BLG-OPS-240` (P2) | Shipped. Waits for a storage snapshot on or after 2027-01-01 | TBD |
| `BLG-OPS-243` (P2) | Shipped. Waits for the first scheduled run: only the 2026-12-30 manual run exists (checked 2026-12-31) | TBD |
| `BLG-OPS-250` (P2) | Shipped. Waits for the first docs-only pull request | TBD |
| `BLG-OPS-249` (P3) | Shipped. Waits for the first pull request that skips Lighthouse | TBD |
| `BLG-SPEC-251` (P2) | Waits for the next SI-02 reading | TBD |
| `BLG-GOV-403` (P3) | AC 2 is met by this run: the aged spec-debt count is recorded below | TBD |
| `BLG-GOV-425` (P3) | Waits for the next `sprint_capacity.md`. This plan already takes the reserve out | TBD |
| `BLG-GOV-434` (P3) | Waits for the next `sprint_backlog.md` | TBD |
| `BLG-GOV-426` (P3) | Waits for this release's commit figures | TBD |
| `BLG-GOV-427` (P3) | Waits for this release's prompt bumps | TBD |
| `BLG-GOV-436` (P3) | Waits for this release's evidence logs | TBD |
| `BLG-GOV-429` (P3) | Waits for the next rebalance | TBD |
| `BLG-GOV-446` (P3) | Waits for the next rebalance | TBD |
| `BLG-OPS-212` (P3) | Waits for the first staging momentum run | TBD |
| `BLG-OPS-246` (P3) | A live look, 29 to 31 December, or the last three trading days of January | TBD |
| `BLG-OPS-228` (P3) | Needs its fourth scheduled run, about 2027-01-04 | TBD |
| `BLG-OPS-241` (P3) | Needs two full weeks after 2026-12-23 | TBD |
| `BLG-OPS-207` (P3) | No invoice exists: production runs on Render's free plan | TBD |
| `BLG-OPS-236` (P3) | No fixed pillow version exists: 13.0.0 is still the latest (checked 2026-12-31) | TBD |
| `BLG-FE-304` (P3) | Already met: v9.19 ST-34 added the `app-card` token, and the old class string has 0 matches in `src/` | groom backlog |
| `BLG-GOV-445` (P3) | Already complete (banner, 2026-12-31) | groom backlog |
| `BLG-FE-382` (P3) | Capacity: 1.5d did not fit in the last 0.06d | TBD |
| `BLG-FE-391` (P3) | Capacity: 1.5d did not fit in the last 0.06d | TBD |
| `BLG-FE-392` (P3) | Capacity: 1.5d did not fit in the last 0.06d | TBD |
| `BLG-FEAT-73` (P1, gated) | SI-02 not met: 5 linked closed trades of the 20 needed (last read 2026-12-29) | Gate |
| 38 P3-parked and P4 items (15.70 days) | Outside the ready pool (§1.4c P3 split) | TBD |

### Supersession note
*To be completed at Post-Ship Closure — do not populate at planning time.*

Superseded by: [TBD]
Changelog: [TBD]
Verification report: [TBD]
Cycle: 2026-12-31__release-v9.23
