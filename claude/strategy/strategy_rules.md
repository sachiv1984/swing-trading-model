# Production Strategy – Momentum Trading System

**Owner:** Strategy Rules & System Intent Owner  
**Status:** Canonical  
**Version:** 1.34
**Last Updated:** 2026-12-30 (ST-82, EPIC-06, v9.22, BLG-AI-54 — §13.5 roster row for AI trade-plan generation cites its own §13 review; documentation only); prior — 2026-12-29 (ST-46, EPIC-03, v9.22, BLG-BE-199 — §4.1.4 lists a user-supplied US FX rate of zero or less as invalid; no valid sizing result changes); prior — 2026-12-29 (ST-56, EPIC-03, v9.22, BLG-SPEC-243 — §8.3 names the split exception to manual exit; documentation only); prior — prior history retained — see prior entries in version control
**Applies to:** Production backtests, live system, and documentation  

---

## Change log

| Version | Date | Summary |
|---|---|---|
| 1.34 | 30 December 2026 | §13.5 roster row for AI trade-plan generation cites the feature's own §13 review, in place of its contract's compliance note (ST-82, EPIC-06, v9.22, `BLG-AI-54`) — Documentation only. Rationale: the feature had been on the roster since v1.6 with no review record of its own. Impact: documentation only; no rule, parameter, live-logic or backtest change, so §12.3's comparability acknowledgement does not apply. §13 reference: `docs/product/decisions/decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md` (CONDITIONAL, 8 conditions). §15 re-run: 76 `.md` and `.py` files cite a `strategy_rules.md` version; the citations of v1.29 or later are dated v9.21 and v9.22 cycle records; 0 actionable findings. Authorised by `claude/cycles/2026-12-29__release-v9.22/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-29). |
| 1.33 | 29 December 2026 | §4.1.4 lists `FxRate <= 0`, when the user supplies the rate for a US position, as an invalid sizing input (ST-46, EPIC-03, v9.22, `BLG-BE-199`) — Documentation only under the 2026-10-06 coverage rule: no valid input gives a different size, so the trades are the same. Rationale: the API already refused such a rate, with a validation error the sizing forms could not explain, and §4.1.4 did not list it; it now returns `INVALID_FX_RATE`. Impact: live sizing refuses an input that had no meaning; no backtest change, because the backtest does not call `size_position()`, so §12.3's comparability acknowledgement does not apply. §13 reference: none (no AI or automation boundary touched). §15 re-run: 124 files cite a `strategy_rules.md` version; the only citations of v1.29 or later are dated v9.21 cycle records; 0 actionable findings. Authorised by `claude/cycles/2026-12-29__release-v9.22/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-29). |
| 1.32 | 29 December 2026 | §8.3 says a manual exit waits while a detected stock split is unconfirmed (§9.1) (ST-56, EPIC-03, v9.22, `BLG-SPEC-243`) — Documentation only. Rationale: §9.1 (v1.28) already refuses the exit and the live system returns 409, while §8.3 still said "at any time"; ruling 2026-12-29: the refusal stands. Impact: documentation only; no rule, parameter, live-logic or backtest change, so §12.3's comparability acknowledgement does not apply. §13 reference: none (no AI or automation boundary touched). §15 re-run: 124 files cite a `strategy_rules.md` version; the only citations of v1.29 or later are dated v9.21 cycle records; 0 actionable findings. Authorised by `claude/cycles/2026-12-29__release-v9.22/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-29). |
| 1.31 | 29 December 2026 | Change Log rows 1.17 and 1.20 dated to the days their code reached `main` and deployed: 17 October 2026 (was 16 October) and 30 October 2026 (was 29 October) (ST-50, EPIC-03, v9.22, `BLG-BE-203`) — Documentation only. Rationale: v1.24 set that rule for behavioural versions and left these two for this item. Impact: documentation and records only; no rule, parameter, live-logic or backtest change, so §12.3's comparability acknowledgement does not apply. v1.20 and v1.21 deployed on the same day, so v1.20's window in the SI-04 comparison is empty, as v1.1's is. No production position was entered on 9–11, 16, 17, 29 or 30 October 2026, so no trade changes version. §13 reference: none (no AI or automation boundary touched). §15 re-run: 124 files cite a `strategy_rules.md` version; the only citations of v1.29 or later are dated v9.21 cycle records; 0 actionable findings. Authorised by `claude/cycles/2026-12-29__release-v9.22/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-29). |
| 1.30 | 24 December 2026 | §8.4 Known deviation (v1.17) removed: the live last-trading-day check now uses each market's exchange calendar, holidays included (ST-45, EPIC-05, v9.21, `BLG-BE-187`) — Documentation only. Rationale: the live code now does what §8.4 says, so the entry is resolved, as v1.27 did for v1.26. One small difference stays: the backtest takes one month-end from its combined US and UK price index, so in a month whose last weekday is a holiday in London only (next: August 2037) it rebalances UK positions on the US date. Impact: documentation only; no rule, parameter or backtest change, so §12.3's comparability acknowledgement does not apply. The live job moves only in a month whose last weekday is an exchange holiday (next: US and UK 28 May 2027). §13 reference: none (no AI or automation boundary touched). §15 re-run: 79 files cite a `strategy_rules.md` version; the only citation of v1.28 or later is a dated QA evidence row (v1.29, EPIC-02, v9.21); 0 actionable findings. Authorised by `claude/cycles/2026-12-22__release-v9.21/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-22). |
| 1.29 | 23 December 2026 | §4.2.3 names the earnings sources, Alpha Vantage's earnings calendar and then Yahoo Finance, instead of Yahoo Finance alone (ST-12, EPIC-02, v9.21, `BLG-OPS-238`) — Documentation only. Rationale: Yahoo refused its session token to production from 2026-12-02, so US earnings dates now come from a second provider first. Impact: documentation only. The 5-day window, the WARN status and the US-only scope are unchanged, and backtests do not use earnings dates, so §12.3's comparability acknowledgement does not apply. §13 reference: none (no AI or automation boundary touched). §15 re-run: 67 files cite a `strategy_rules.md` version; none cites v1.28 or later; 0 actionable findings. Authorised by `claude/cycles/2026-12-22__release-v9.21/sprint_backlog.md` §Named-file writes (Strategy Rules & System Intent Owner, 2026-12-22). |
| 1.28 | 23 November 2026 | New §9.1 "Stock split on an open position" (a split effective after the entry date; ratio r: quantity × r; entry, initial and trailing stop ÷ r; ATR from split-adjusted history; per-share risk ÷ r so cost, currency risk and R are unchanged; no stop-breach alert or exit recommendation until the user confirms; a unit change, not a §7.3 movement; original entry fields kept; non-whole quantities entered by the user, entry ÷ r) and a §8.1 cross-reference (ST-27, EPIC-05, v9.18, `BLG-BE-223`) — Behavioural. Rationale: a split on a held ticker made the stored entry and stop read as a stop breach (e.g. price 104 against a 180 stop after a 2:1 split); the rule makes the adjustment explicit and auditable. Impact: live logic (detection, suppression, confirmed adjustment) and documentation; backtests use split-adjusted history and are unaffected, so results stay comparable. Approved by the Strategy Rules & System Intent Owner under §12.3 on 23 November 2026 (RISK-05 direction 18 November 2026). If the PR merges after this date, this row's date and the registry's effective date move to the merge date (effective-date rule, `backend/strategy_version_registry.py`). |
| 1.27 | 9 November 2026 | §4.2.1 Known deviation (v1.26) marked resolved: a plan-linked Trade Entry whose plan snapshot is more than 24 hours old, or holds a WARN/FAIL the plan did not acknowledge, now re-runs the checks on Trade Entry and disables Submit until the acknowledgement is ticked; the save writes one `pre_entry_override` event (`source: trade_entry`) (ST-05, EPIC-02, v9.16, `BLG-FE-271`) — Documentation only. Rationale: the code fix this entry was waiting for has shipped, so the entry records its resolution, as the v1.21 entry did for v1.19. Impact: documentation only. No §4–§13 rule, parameter, backtest or live-logic change, so §12.3's comparability acknowledgement does not apply; the rule (§4.2.1 v1.23, §4.2.6) is unchanged and the frontend now meets it (`position_form.md` v1.14, `trade_plan.md` v1.22 §5e). §13 reference: none (the acknowledgement is not a hard gate under §4.2.6). §15 re-run: 39 files cite a `strategy_rules.md` version; 1 cites v1.26 (the dated `2026-11-03__release-v9.15` closure escalations record), none cites v1.27; 0 actionable findings. Written under `execution_prompt.md` §7 named-file rule case (c), authorised by ST-05 AC 3 in the sealed `2026-11-06__release-v9.16` sprint backlog, Strategy Rules & System Intent Owner confirmation 2026-11-09. |
| 1.26 | 6 November 2026 | §4.2.1 gains a Known deviation entry: a plan-linked Trade Entry over a stored WARN/FAIL snapshot saves without the acknowledgement this section requires (post-ship closure `2026-11-03__release-v9.15`, `ESC-CLOSE-20261106-01`, `BLG-FE-271`) — Documentation only. Rationale: the Strategy Rules & System Intent Owner ruled that §4.2.1's "blocked" rule (v1.23) covers the plan-linked route, since §4.2.6 applies acknowledge-to-proceed to every route into Trade Entry. The shipped v9.15 behaviour therefore diverges, and the PO + DoQ P2 acceptance needs a recorded entry. Impact: documentation only. No §4–§13 rule, parameter, backtest or live-logic change, so §12.3's comparability acknowledgement does not apply; the code fix ships under `BLG-FE-271` (v9.16). §13 reference: none (no AI or automation boundary touched; §4.2.6 already classes the acknowledgement as not a hard gate). §15 re-run: 73 files cite a `strategy_rules.md` version; 2 cite v1.25 (a dated backlog item and the dated ST-28 decision record), none cites v1.26; 0 actionable findings. Written by the Strategy Rules & System Intent Owner under `ESC-CLOSE-20261106-01` option (a), agent-mediated (§5.3), user-directed, 2026-11-06. |
| 1.25 | 5 November 2026 | §13.2 gains a sentence stating that AI-written text describing the user's data (daily briefing, chat, post-trade debrief, monthly P&L narrative, journal summary) must not suggest changing stops, position sizing, setups or any other strategy parameter, and §13.5 adds the AI journal summary (`POST /ai/journal-summary`) to the re-attestation roster (ST-28, EPIC-04, v9.15, `BLG-GOV-194`) — Documentation-only. Rationale: the dated re-read (`docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`) found that §13.1 and §13.2 hold for the journal summary, but three rulings (`ESC-EXEC-20261027-03`, `ESC-EXEC-20261030-02`, `ESC-EXEC-20261105-01`) had each inferred this exclusion from §13.2's "discretionary or adaptive rule system" because the text did not state it, and the summary was missing from the roster. Impact: documentation only. No rule, parameter, backtest or live behaviour changes, so results stay comparable (§12.3). The journal summary, debrief and monthly narrative already have output checks. The daily briefing and chat have no check enforcing the sentence yet, tracked by `BLG-AI-29`. §13 gate: this is a §13.2 clarification. The journal summary enters the §13.5 roster for the 2027-02-06 re-attestation. §15 re-run: 27 files outside this one cite a `strategy_rules.md` version (`strategy_rules.md v[0-9]` in `*.md`), all dated, point-in-time records (decision records, cycle artefacts, scope documents, dated roadmap and status rows); 0 actionable findings. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261105-02`, outcome (1), given in session by the user acting in that role, 2026-11-05; written under case (c) of the plan-authorised named-file rule (confirmed at seal, 2026-11-03). |
| 1.24 | 4 November 2026 | Change Log row 1.15's Date changed from 9 October 2026 (the ruling date) to 12 October 2026 (the day PR #1970 merged to `main` and deployed), and the rule that a behavioural version takes effect on the date its code reaches production recorded in `backend/strategy_version_registry.py`'s docstring (ST-20, EPIC-03, v9.15, `BLG-BE-171`) — Documentation-only. Rationale: `strategy_version_at_entry` is stamped from the registry in the code that is live, so positions entered 9–11 October were stamped "1.4" while the 9 October window put them in the v1.15 cohort; both attribution methods now agree. Impact: documentation and records only; no rule, parameter or live behaviour changes, and no backtest change. Trades entered 9–11 October move from the v1.15 cohort to v1.4 in the SI-04 version comparison, matching their stamps; v1.17 and v1.20 have the same one-day lag and are tracked by `BLG-BE-203`. §15 re-run: 60 files cite a `strategy_rules.md` version; the only v1.15/9 October citation is `BLG-BE-171`'s own Problem text, a dated backlog record; 0 actionable findings. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261104-03`, given in-session by the user acting in that role, 2026-11-04; written under case (c) of the plan-authorised named-file rule (confirmed at seal). |
| 1.23 | 4 November 2026 | §4.2.6 states that a one-click, user-passable acknowledgement of WARN/FAIL pre-entry checks is not a hard submission gate, and §4.2.1 states that an unknown-regime entry is "blocked" by requiring that acknowledgement before save (ST-01, EPIC-01, v9.15, `BLG-FE-244`) — Behavioural. Rationale: §4.2.6 said the advisory panel must never gate a submission, while §4.2.1 (v1.20) said unknown-regime entries are blocked; ST-01 brings the pre-entry checks to every route into Trade Entry and needed one reading of both. Impact: live logic only. Trade Entry keeps Save disabled until a WARN/FAIL is acknowledged, and an acknowledged entry writes a `pre_entry_override` event (`source: trade_entry`) that the Red Flag Journal and the SI-05 digest count. No check, parameter or threshold changes, and the Trade Plan form is unchanged. No backtest change: the backtest has no entry form, so comparability is unaffected. §13 reference: the §4.2 rules are existing deterministic checks (SI-01 §13 review); this version records that the acknowledgement is not a new hard gate under §4.2.6, so no new §13 review is needed. §15 re-run: see the ST-01 commit. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261104-01`, Branch A, given in-session by the user acting in that role, 2026-11-04; written under case (c) of the plan-authorised named-file rule (confirmed at seal). |
| 1.22 | 30 October 2026 | §13.5 roster row "Gemini thesis generation" cites the surviving contract `ai_thesis_generation.md` and records the retirement of `POST /trade-plans/{plan_id}/generate-thesis` (ST-22, EPIC-03, v9.14, `BLG-BE-163`) — Documentation-only. Rationale: the row cited `gemini_thesis_generation.md`, which this story merges into `ai_thesis_generation.md` and deletes. Impact: documentation only; no rule, parameter or live strategy behaviour changes, so backtests and live trades stay comparable. The feature's §13 standing is unchanged: `generate-plan` was already the endpoint in use; this is a §13.5 roster change, not a new §13 review. Strategy Rules & System Intent Owner confirmation recorded at sprint seal (`sprint_backlog.md` Named-file writes, 2026-10-29). §15 re-run: 0 actionable findings. |
| 1.21 | 30 October 2026 | §4.1.3 states the US share formula: FX is GBP/USD quoted as USD per £1, a native stop distance converts to GBP as `StopDistance / FX`, so `RawShares = RiskAmount × FX / StopDistance`; §4.1.5's Known Deviation is resolved (ST-09, EPIC-02, v9.14, `BLG-BE-190`) — Behavioural. Rationale: `size_position()` multiplied the stop distance by FX, so a US suggestion risked about `RiskAmount / FX²` (roughly 53–62% of the §4.1.2 budget at FX 1.27–1.37), and §4.1.3 did not say which currency the stop distance was in. Impact: live logic only. US suggested share counts rise by a factor of FX² (e.g. 7.874 → 12.7 shares for £100 risk, $10 stop, FX 1.27); UK sizing is unchanged. No backtest change: the production backtest sizes by inverse volatility in GBP and does not call `size_position()`, so comparability is unaffected. §13 reference: none (deterministic calculation; no AI or automation boundary touched). §15 re-run: 87 files cite a `strategy_rules.md` version; every v1.19/v1.20 hit is a dated record or a code comment citing §8.2, which v1.21 leaves unchanged; 0 actionable findings. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261030-01`, given in-session by the user acting in that role, 2026-10-30; written under case (c) of the plan-authorised named-file rule (confirmed at seal). |
| 1.20 | 30 October 2026 | §4.2.1 and §8.2 define an unknown regime, a market whose index data could not be measured from any source: new entries there are blocked until it is measured, and an unknown regime never triggers the market risk-off exit (ST-03, EPIC-01, v9.14, `BLG-BE-193`) — Behavioural. Rationale: when SPY or FTSE data could not be fetched, the live system defaulted that market to risk-on, so an unmeasured regime passed the entry gate and looked measured on every surface. Impact: live logic only. The pre-entry regime gate FAILs for an unknown market, live signal generation produces no entry signals for it, and the nightly risk-off job and position analysis leave an unknown market's exit state unchanged (stops still apply, §8.1). SPY falls back to Alpaca daily bars before it is unknown (ST-02). No backtest change: the backtest reads complete historical index series, so comparability is unaffected and no new backtest is needed. §13 reference: none (deterministic gate; no AI or automation boundary touched). §15 re-run: 68 files cite a `strategy_rules.md` version; the one v1.19 citation is a dated closure record; 0 actionable findings. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261029-01`, option (a), given in-session by the user acting in that role, 2026-10-29; written under case (c) of the plan-authorised named-file rule (confirmed at seal). |
| 1.19 | 29 October 2026 | Known Deviations entries: a new §4.1.5 entry for the US sizing FX-direction inversion, and the §8.4 entry's Priority, Target resolution, Owner and backlog ID completed (post-ship closure `2026-10-16__release-v9.13`, `ESC-CLOSE-20261029-01`, `BLG-BE-190`/`BLG-BE-187`) — Documentation only. Rationale: `verification_report.md` §4 routed `BLG-BE-190`'s missing entry to post-ship closure, and the PO + DoQ P2 acceptance made it a condition; the §8.4 entry lacked four of the six Known Deviation fields. Impact: documentation only. No §4–§13 rule, parameter, backtest or live-logic change, so §12.3's comparability acknowledgement does not apply; the code fix ships under `BLG-BE-190`. §13 reference: none (no AI or automation boundary touched). §15 re-run: 56 files cite a `strategy_rules.md` version; none cites v1.18 or later; 0 actionable findings. Written by the Strategy Rules & System Intent Owner under `ESC-CLOSE-20261029-01` option (a), agent-mediated (§5.3), user-directed, 2026-10-29. |
| 1.18 | 17 October 2026 | §13.3's third paragraph records the Overnight/Weekend Gap Risk Flag's standalone weekend-hold trigger as removed in v9.10, and §13.5's roster rows record Binding Condition 6 as met and no longer say PO-05 reuses IT-06's paper-trading mechanics (ST-38/ST-39, EPIC-06, v9.13, `BLG-GOV-376`/`BLG-GOV-377`) — Documentation only. Rationale: the text was stale against shipped behaviour. ST-14 (v9.10, `BLG-BE-136`) removed the weekend-hold trigger and ST-13 limited the earnings trigger to US positions, from the day after today up to the next trading day. ST-20 (v9.10) found that PO-05 runs on `strategy_engine.py` and makes no Alpaca call. The §13.3 paragraph is the "Proposed §13.3 third paragraph" from the gap-risk review's v9.10 addendum, word for word. Impact: documentation only. No §4–§13 rule, parameter, backtest or live-logic change, so §12.3's comparability acknowledgement does not apply. §13 reference: `docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md` (v9.10 addendum, Binding Condition 6 met) and `docs/product/decisions/po05_section13_preassessment.md` (v9.10 corrections, F1). Both features stay CONDITIONAL on the roster. §15 re-run: 55 files cite a `strategy_rules.md` version; every hit is a dated record, a provenance citation or a backlog problem statement; 0 actionable findings. Written under RISK-02 option (a), named writes authorised for ST-38 and ST-39 at sprint planning, 2026-10-16. |
| 1.17 | 17 October 2026 | §8.4 Month-end rebalance exit added; §8 becomes four exit conditions; §6.3, §10, §11 and §12.2 updated to match (ST-05, EPIC-01, v9.13, `BLG-GOV-391`) — Behavioural. Rationale: the live month-end rebalance signal (since v6.2, `BLG-FEAT-47`) and the production backtest (`strategy_engine.py` `rebalance_freq = "ME"`, the "No longer qualifies" exit) both rebalance monthly; §8 omitted it. Impact: live signal generation gains §8.1/§8.2 precedence, a ranking that does not depend on signal status, and a same-day momentum-signal-run precondition. No backtest change: live moves closer to the backtest, so backtest comparability improves. The existing nightly production backtest is the evidence; no new backtest is needed. Known deviation: the live last-trading-day check does not model public holidays (backlog item filed). §13: deterministic, rule-based, manually confirmed recommendation (§13.1); no boundary change. §15 re-run: no undated current-version citation found. Strategy Rules & System Intent Owner ruling `ESC-EXEC-20261016-01`, agent-mediated (§5.3), 2026-10-16. |
| 1.16 | 9 October 2026 | AI-assisted Monthly P&L narrative added to §13.5's re-attestation roster (ST-25, EPIC-04, v9.11, `BLG-FEAT-59`) — Documentation only: a roster row recording the feature's first §13 clearance, per §13.5's Maintenance rule; no §4–§13 rule, parameter or live behaviour change. Rationale: ESC-EXEC-20261008-02 (RISK-06 confirmation route) asked for a §13 determination before build; the determination is CONDITIONAL (12 binding conditions) and records that no §13 clause names financial reporting, so that question is controlled by its Conditions 5 and 6. Impact: documentation only — no backtest, live-logic or parameter change; §12.3 comparability acknowledgement not applicable. §13 reference: `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`, CONDITIONAL. Numbered 1.16 because v1.15 (ST-16, EPIC-03) merges first. |
| 1.15 | 12 October 2026 | §6.3 clarified: during grace the stored stop is the §5 initial stop and is neither recalculated nor ratcheted by the on-load or nightly path; trailing starts on day 10 (ST-16, EPIC-03, v9.11, BLG-BE-143) — Behavioural clarification: the nightly job no longer ratchets in-grace positions; on-load behaviour unchanged apart from no longer rewriting the in-grace stop. Rationale: §6.3's "calculated and stored" was ambiguous and the two live paths disagreed; §6.4's purpose and §7's "post-grace" scope support freezing, and the production backtest (`strategy_engine.py`) and replay engine already skip trailing during grace. Impact: live logic only — positions entered after deploy may carry a lower day-10 stop than under the old nightly ratchet; this moves live into line with backtests (improves comparability rather than losing it); in-grace stops already ratcheted before deploy are kept (§7.3), a transitional effect that ends within 10 calendar days. No §11 parameter change. Ruling: ESC-EXEC-20261008-01, 2026-10-09. |
| 1.14 | 5 October 2026 | §13.3 gap-risk exclusion clarified and the Overnight/Weekend Gap Risk Flag added to §13.5's re-attestation roster (ST-20, EPIC-04, v9.9, `BLG-GOV-358`/`BLG-GOV-360`) — Documentation-only boundary clarification: §13.3's literal wording narrowed to the scope its §13 review established; no §4–§11 rule, parameter or live behaviour changes. Rationale: the shipped BLG-FEAT-65 flag (v6.9) contradicted §13.3's literal text and had never been reviewed against it (its v6.9 AC-04 sign-off tested §13.2 only); the retroactive review finds the earnings trigger outside the exclusion (actionable before the gap, ticker-specific, already recognised by §4.2.3) and the standalone weekend-hold trigger within it, now recorded in §13.3 as a time-boxed deviation (`BLG-BE-136`, due 2027-02-06); new event types need their own §13 review. Impact: documentation only — no backtest, live-logic or parameter change; §12.3 comparability acknowledgement not applicable. §13 reference: `docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md`, CONDITIONAL, 9 binding conditions. |
| 1.13 | 1 October 2026 | §12.3 gains a cross-reference to the new parameter-change ledger (ST-22, EPIC-04, v9.9, BLG-GOV-344) — `docs/governance/strategy_parameter_change_ledger.md` backfills every §11 parameter's change history from this table; finds none of the 4 values has changed since v1.0. Documentation only — no behavioural or parameter-value change. |
| 1.12 | 1 October 2026 | §7.1 RISK-01 ruling (ST-01, EPIC-01, v9.9, `BLG-BE-135`): the ~5 apparent ATR implementations are in fact 3 deliberately distinct formulas (live stop-loss real-OHLC SMA-of-TR, screener Wilder's ATR, backtest/signal close-to-close approximation), matched to data availability per code path. 3 byte-identical copies of the backtest/signal formula consolidated into `utils/pricing.py::compute_atr_close_approximation`; live stop-loss and screener formulas unchanged. Full record: `docs/product/decisions/st01_atr_consolidation_ruling.md`. |
| 1.11 | 30 September 2026 | Added PO-05 (Lightweight Replay Mode) to §13.5's semi-annual re-attestation roster (ST-36, EPIC-06, v9.8, `BLG-GOV-348`) — `docs/product/decisions/po05_section13_preassessment.md`, CONDITIONAL determination, v9.6, 6 binding conditions carried forward. Roster row was missing since the review's own 2026-09-23 clearance; this closes that gap. No behavioural rules changed. |
| 1.10 | 16 September 2026 | §7.2's profitable-position formula gains an explicit `max(..., EntryPrice)` breakeven floor (ST-04, EPIC-01, v9.5, `BLG-BE-114`/`BLG-BE-119`) — Documentation-only: no change to live logic. Rationale: this has been live production behaviour since `BLG-BE-102` (v8.9) fixed a P0 bug where a profitable position's stop could stay frozen below entry; it was never back-ported into this formula, so `ST-04`'s attempted consolidation of the 3 "duplicate" trailing-stop implementations surfaced production diverging from this spec's literal text. Impact: documentation only — live logic (`calculate_trailing_stop`) is unchanged; the backtest tool (`position_manager.py`) is explicitly and intentionally exempted from this floor per the new §7.2 note, consistent with the `BLG-BE-102` precedent, so no backtest-comparability loss is introduced by this entry. No §13 boundary is touched. |
| 1.9 | 8 September 2026 | New §12.2 data-volume threshold trigger (100 closed trades since last review), §13.6 SI-02 gate-history-tied periodic boundary review cadence, §15 version cross-reference consistency check (first run: 0 actionable findings), §16 change-justification template (ST-30/ST-39/ST-41/ST-42, EPIC-04, v9.2, BLG-GOV-255/BLG-GOV-262/BLG-GOV-282/BLG-GOV-306) — Documentation/process-only: no change to §4, §12.1, or §13.1/§13.2 canonical behaviour. Rationale: closes 4 independently-scoped governance gaps (calibration-review triggering, event-driven boundary re-check, citation-drift detection, changelog-quality standardisation) surfaced as separate backlog items this cycle. Impact: documentation only — no backtest, live-logic, or comparability impact; §12.3's comparability-acknowledgement requirement does not apply since no listed §12.1/§12.2 parameter value changed. §13 reference: §13.6 extends (does not alter) the existing §13.5 semi-annual cadence; no existing §13 clearance is reopened by this entry itself — SI-02's boundary is only re-reviewed if and when §13.6's own 2-breach trigger condition is later met. This entry is written per the new §16 template itself (first real application). |
| 1.8 | 7 September 2026 | Added §4.1.8 worked numerical example of the low-ATR sizing edge case (ST-34, EPIC-05, v9.1, BLG-SPEC-101) — documents the existing interaction between §4.1's canonical risk-based sizing and §4.1.6's cash-constraint gate for low-volatility instruments. No functional/behavioural change — documentation only. Version chosen as 1.8, not 1.7, to avoid a collision with EPIC-04's independently in-flight (not yet merged) 1.6→1.7 bump (ST-21, §13.5 roster row, commit `5a65aadf`) — same precedent applied earlier this cycle to `OPERATIONAL_GUIDE.md` (v4.174) and `backlog.md` (BLG-QA-159). |
| 1.7 | 7 September 2026 | Added ST-06 — Automated AI Post-Trade Debrief (BLG-FEAT-90) to §13.5's semi-annual re-attestation roster (ST-21, EPIC-04, v9.1, BLG-GOV-311) — `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md`, CONDITIONAL determination, v8.9, 9 binding conditions remain in force. Reviewed against the review document's own reasoning before adding, not a mechanical copy: this feature is the highest-condition-count (9) and highest-risk free-text surface reviewed under §13 to date (per-trade, numeric-claim-bearing), making it a genuinely warranted — arguably higher-priority — addition to the re-attestation roster, not just a mechanical registration. No behavioural rules changed. |
| 1.6 | 6 August 2026 | Added §13.5 Semi-Annual Boundary Re-Attestation Cadence (ST-23, EPIC-05, v8.3, BLG-GOV-204) — proposes a rolling 6-month lightweight re-confirmation cadence for every shipped AI/automation-adjacent feature with a recorded §13 clearance (IT-06, SI-01, SI-02, SI-04, BLG-FEAT-50/51, PT-04, on-demand compliance recheck, Gemini thesis generation). First review date set: 2027-02-06. No behavioural rules changed. |
| 1.5 | 3 August 2026 | Added §13.4 continuity note (ST-15, EPIC-05, v8.1, BLG-SPEC-82) — explicit confirmation that the on-demand compliance recheck (BLG-FEAT-64, v6.9) re-applies SI-01's existing deterministic rule set and introduces no new automation/prediction surface beyond it, distinct from and non-duplicative of SI-02's separately-gated drift detection. No behavioural rules changed. |
| 1.4 | 20 May 2026 | Added §4.2 Pre-Entry Advisory Checks — formalises regime gate, sector concentration, earnings proximity, cash constraint, and sizing validity as advisory pre-entry conditions. No change to stop-loss, trailing logic, exit conditions, or position sizing calculation rules. §13 gate: SI-01 PASS recorded in docs/product/decisions/decisions--2026-05-19__release-v3.8--SI-01-section13-review.md. |
| 1.3 | 19 February 2026 | Revised §4.1.7 — replaced toggle activation model with always-visible widget model per pre-alignment decision record for roadmap item 3.2 (Decision 3). No changes to calculation rules, validity rules, FX handling, or cash constraint behaviour in §4.1.1–§4.1.6. |
| 1.2 | 18 February 2026 | Added canonical rules for the Position Sizing Calculator (Section 4.1). No changes to stop-loss, trailing logic, or exit conditions. |
| 1.1 | 18 February 2026 | Expanded system boundaries and design rationale (Section 13). No behavioural rules changed. |
| 1.0 | February 2026 | Initial canonical version. |

---

## 1. Purpose

This document defines the authoritative production strategy for the Momentum Trading System.

It is a behavioural contract between:
- strategy intent
- system implementation
- backtests and reported performance

If a behaviour can affect trading outcomes, it must be specified here. If there is any conflict between this document and the code, user interface, analytics, or user interpretation, this document prevails.

---

## 2. Strategy intent (non-negotiable)

The strategy is designed to:

1. Capture medium- to long-term momentum trends.  
2. Avoid premature exits caused by early volatility.  
3. Give losing trades time to resolve.  
4. Defend profits aggressively once momentum is confirmed.  
5. Enforce asymmetric risk: losses are tolerated; gains are defended.

These principles define the strategy’s intent and must remain stable over time.

---

## 3. Human-in-the-loop execution model

- Entries and exits are executed manually by the user.  
- Exit signals generated by the system are recommendations, not automatic orders.  
- The system provides decision support only and does not execute trades.

This is a deliberate design constraint.

---

## 4. Position entry rules

Positions are entered manually via the web interface.

**Required at entry:**
- ticker symbol  
- entry date  
- entry price  
- number of shares (fractional shares supported)  
- ATR value (used to calculate the stop at entry)

Fees are applied automatically based on market (UK / US).

---

## 4.1 Position Sizing Calculator (decision support) — canonical rules

This section defines the canonical, deterministic behaviour for the Position Sizing Calculator used during position entry.

- The calculator proposes a share quantity only.  
- It does not change the entry, stop, or exit rules.  
- All sizing calculations are performed on the backend and are authoritative.

### 4.1.1 Definitions

**Entry price**  
The user-entered entry price in the instrument’s native currency.

**Stop price**  
The stop price used for sizing. This is the entry-time initial stop for the prospective position, in the instrument’s native currency.

**Stop distance**  
The difference between Entry price and Stop price, in the instrument’s native currency.

```text
StopDistance = EntryPrice - StopPrice
```

**Portfolio value (GBP)**  
The portfolio value used for sizing. This is the most recent stored snapshot value:

```text
latest portfolio_history.total_value
```

**Available cash (GBP)**  
Cash available to allocate to a new position:

```text
portfolios.cash
```

### 4.1.2 Risk basis (canonical)

Risk is budgeted at the portfolio level.

```text
RiskAmount = PortfolioValue * RiskPercent
```

Available cash is an execution feasibility constraint and must not be used as the risk basis.

### 4.1.3 Share calculation (canonical)

```text
RawShares = RiskAmount / StopDistance
```

`RiskAmount` is in GBP, so `StopDistance` is converted to GBP first (§4.1.5). FX is the GBP/USD rate quoted as USD per £1 (e.g. 1.27). For a US position:

```text
StopDistanceGBP = StopDistance / FX
RawShares       = RiskAmount / StopDistanceGBP = RiskAmount × FX / StopDistance
```

Worked example: £100 risk, $10 stop distance, FX 1.27 → `100 × 1.27 / 10 = 12.7` shares. For a UK position FX is 1.0 and the two formulas are the same.

**Rounding and precision**
- Shares are returned to 4 decimal places.  
- Rounding is conservative to avoid exceeding the intended risk.

```text
SuggestedShares = floor(RawShares, 4dp)
```

The user interface may display shares to 2 decimal places for readability. The backend value remains 4 decimal places.

### 4.1.4 Validity rules (deterministic constraints)

The sizing result is **invalid** if any of the following are true:

- `RiskPercent <= 0`  
- `PortfolioValue <= 0`  
- `EntryPrice <= 0`  
- `StopPrice <= 0`  
- `StopDistance <= 0` (including `StopPrice >= EntryPrice`)
- `FxRate <= 0`, when the user supplies the rate for a US position

If invalid:
- the system must not apply `SuggestedShares`, and  
- the backend must return a deterministic invalid reason code.

If the portfolio value snapshot is missing, the backend must return an invalid result with reason code `NO_PORTFOLIO_VALUE_SNAPSHOT`.

### 4.1.5 Currency and FX handling (canonical)

- Entry price and Stop price are in the instrument’s native currency.  
- Portfolio value and Available cash are in GBP.

If conversion is required:
- the system uses an effective FX rate,  
- the default is the system-provided live FX rate, and  
- a user-provided FX rate overrides the live rate.

The FX rate used must be returned in the sizing response for auditability.

- Known deviation (v1.19), resolved in v1.21: `size_position()` (`backend/services/sizing_service.py`) multiplied the US stop distance by the GBP/USD rate instead of dividing by it, so a suggested share count risked about `RiskAmount / FX²`. ST-09 (EPIC-02, v9.14) applies §4.1.3's US formula, and the property-test oracle now asserts it. Status: Resolved (v9.14). Owner: Strategy Rules & System Intent Owner; Backend Engineering Patterns Owner. Backlog: `BLG-BE-190`.

### 4.1.6 Cash constraint (execution feasibility gate)

The calculator must not apply a share count that exceeds Available cash.

```text
EstimatedCost = (SuggestedShares * EntryPrice) + EstimatedFees
```

If:

```text
EstimatedCost > AvailableCash
```

then:

```text
Result = INSUFFICIENT_CASH
```

In this case:
- shares must not be auto-filled, and  
- the result may include `MaxAffordableShares` for user interface messaging.

### 4.1.7 User interface interaction requirement

- The Position Sizing Calculator is always visible within the Position Entry form. It does not require activation via a toggle or any other user action.

**Calculation behaviour**

- The calculator recalculates automatically as the user enters or modifies entry_price, stop_price, or risk_percent.
- Recalculation is debounced: the backend call is made 300ms after the user stops typing.
- A loading state is shown during the window between the debounce firing and the response returning.
- All sizing calculations are performed on the backend and are authoritative.

**Auto-fill behaviour**

- When a valid result is returned and the shares field is empty: the shares field is auto-filled with SuggestedShares.
- When a valid result is returned and the user has already manually entered a share count: the shares field is not overwritten. The suggested value is displayed alongside the field with an explicit "use this" affordance, allowing the user to apply it deliberately.
- When the result is INSUFFICIENT_CASH: the shares field is not auto-filled. MaxAffordableShares is shown as informational context only.
- When the result is invalid: the shares field is not auto-filled. An inline plain-language message is shown beneath the widget.

**Form submission**

- An invalid or cash-constrained sizing result does not block form submission.
- The user may enter shares manually and proceed regardless of widget state.
- The sizing calculator is decision support; it is not a submission gate.

**Rationale for change from v1.2**

The toggle model specified in v1.2 was written before the pre-alignment meeting for roadmap item 3.2. During that meeting, the Head of UX & Design and Product Owner agreed that the calculator should be always visible in the entry form — requiring users to discover and activate a toggle would reduce the daily workflow value that justifies the feature. The auto-fill protection rule (do not overwrite a manually entered value) is a financial safety constraint: silently replacing a user-entered share count could cause an unintended position size to be submitted. Full decision rationale: docs/product/decisions/3.2-position-sizing-calculator.md Decision 3.

### 4.1.8 Worked example — low-ATR sizing edge case

This is a worked numerical example only. It documents an existing interaction between §4.1's canonical rules and does not introduce, change, or reinterpret any calculation, validity, or gating rule defined above.

At entry-time sizing, the Stop price used in §4.1.1–§4.1.3 is the prospective position's initial stop (§5): `InitialStop = EntryPrice - (InitialATRMultiplier * ATR)`, so `StopDistance = InitialATRMultiplier * ATR` (§11: `InitialATRMultiplier = 5`). A ticker with an unusually small ATR relative to its price — a low-volatility instrument — therefore produces a small `StopDistance`, which the §4.1.3 division (`RawShares = RiskAmount / StopDistance`) can turn into a large `SuggestedShares`, without ever failing the §4.1.4 validity check (`StopDistance` is still `> 0`). The result is a mathematically valid but capital-heavy suggestion, which then meets the separate §4.1.6 cash-constraint gate rather than any sizing-validity rule.

**Example**
- `PortfolioValue` = £50,000
- `RiskPercent` = 1% → `RiskAmount` = £500
- `EntryPrice` = £20.00
- `ATR` = £0.10 (low-volatility instrument)
- `StopDistance` = `InitialATRMultiplier * ATR` = 5 × £0.10 = £0.50
- `StopPrice` = £20.00 − £0.50 = £19.50
- `RawShares` = £500 / £0.50 = 1,000 shares → `SuggestedShares` = 1,000.0000 (§4.1.3; passes §4.1.4 — `StopDistance > 0`)
- `EstimatedCost` = 1,000 × £20.00 = £20,000 (+ fees) (§4.1.6)
- If `AvailableCash` = £5,000: `EstimatedCost` (£20,000) `> AvailableCash` (£5,000) → `Result = INSUFFICIENT_CASH`; `MaxAffordableShares` ≈ 250 (informational only, per §4.1.7's cash-constrained auto-fill suppression)

**Why this is worth documenting:** the same mechanism that produces a valid, well-behaved `SuggestedShares` for an ordinary-volatility instrument can, for a low-ATR instrument, propose a share count whose cost is disproportionate to the portfolio's cash — not because the risk math is wrong (§4.1.2's `RiskAmount` is still respected per share of stop distance), but because a tight ATR-derived stop concentrates the same risk budget into far more shares. The `INSUFFICIENT_CASH` path (§4.1.6) is the existing, correct handling for this case — it already suppresses auto-fill and surfaces `MaxAffordableShares` as informational context. No new rule is required; this section exists so the interaction is discoverable at the canonical source rather than inferred informally, as it had been referenced across other backlog items prior to this addition.

---

## 4.2 Pre-Entry Advisory Checks (decision support)

This section defines advisory pre-entry conditions surfaced to the user during trade plan creation. All checks are non-blocking — they do not prevent plan submission. The user retains full discretion to proceed regardless of advisory status.

These checks are implemented via `GET /portfolio/pre-entry-validation` (SI-01). §13 compliance: the panel is display-only advisory; it is not a submission gate.

### 4.2.1 Regime gate

Do not enter a new position in a market that is in a risk-off regime (§8.2). The pre-entry check surfaces the current regime state for the target market (US: SPY 200-day MA; UK: FTSE 100 200-day MA).

- **Advisory status:** FAIL if the target market is currently risk-off.
- **Unknown regime (v1.20):** if the target market's regime cannot be measured (its index data is unavailable from every source), the regime is unknown and the check FAILs: new entries in that market are blocked until it is measured. An unknown regime is never treated as risk-on.
- **What "blocked" means (v1.23):** an entry is blocked by requiring the user to acknowledge the FAIL before it can be saved (§4.2.6). The system never rejects or auto-cancels the entry on its own, and once the FAIL is acknowledged the decision is the user's.
- Known deviation (v1.26), resolved in v1.27: a position created through Trade Entry from a Trade Plan whose stored pre-entry snapshot holds a WARN or FAIL is saved without the acknowledgement this section requires. For a plan-linked entry, Trade Entry shows only the on-plan summary line (`position_form.md` §Pre-Entry Checks; `trade-entry-pre-entry-checks` decision record, AC 3), and the Trade Plan form's own acknowledgement is advisory only (§4.2.6). No `pre_entry_override` event is written for that route. Canonical requirement: this section's "What 'blocked' means (v1.23)", applied by §4.2.6 to every route into Trade Entry. A risk-off or unknown-regime entry is blocked until the user acknowledges the FAIL. Priority: P2. Target resolution: v9.16. Owner: Strategy Rules & System Intent Owner; Frontend Specifications & UX Documentation Owner. Backlog: `BLG-FE-271`. Ruling: `ESC-CLOSE-20261106-01` option (a), 2026-11-06 — the rule applies to the plan-linked route. Resolution: ST-05 (EPIC-02, v9.16) makes the Trade Plan form save a dated snapshot (`trade_plan.md` v1.22 §5e), and Trade Entry shows the panel, with Submit disabled until acknowledged, whenever the linked plan's snapshot is more than 24 hours old or holds a WARN/FAIL the plan did not acknowledge (`position_form.md` v1.14). Status: Resolved (v9.16).
- **Rationale:** Entering a new position during a risk-off regime is inconsistent with the momentum strategy's intent (§2) to capture medium- to long-term trends. Risk-off regimes are an exit condition (§8.2); they also serve as an advisory caution at entry.

### 4.2.2 Sector concentration

A portfolio sector allocation projected to exceed 30% of total portfolio value is an advisory concentration warning. This threshold is shared with `GET /portfolio/concentration-status`.

- **Advisory status:** WARN if projected sector allocation ≥ 30%.
- **Threshold:** 30% of total portfolio value (cash + positions).
- **Calculation:** Current sector value (at live prices) + estimated new position value, divided by total portfolio value.
- **Rationale:** Concentrated sector exposure increases correlation risk and portfolio sensitivity to sector-specific events. 30% is the established operational limit.

### 4.2.3 Earnings proximity

A position opened within 5 calendar days of an earnings announcement carries elevated gap risk. This check applies to US tickers only (earnings data sourced from Alpha Vantage's earnings calendar, then Yahoo Finance, via `GET /earnings/{ticker}`).

- **Advisory status:** WARN if next earnings date is within 5 calendar days (0–5 inclusive).
- **Rationale:** Earnings announcements can cause large overnight gaps that bypass the trailing stop entirely. Entering immediately before earnings is inconsistent with the strategy's risk management principles (§7, §8).

### 4.2.4 Cash constraint

A proposed position whose estimated cost exceeds available portfolio cash is a feasibility advisory. This mirrors the §4.1.6 cash constraint in the Position Sizing Calculator.

- **Advisory status:** FAIL if estimated cost (quantity × live price, in GBP) exceeds available cash.
- **Calculation:** Same basis as §4.1.6: `EstimatedCost = quantity × live_price_gbp`.
- **Rationale:** The portfolio cash balance is the execution feasibility ceiling for new positions.

### 4.2.5 Sizing validity

When entry price and stop price are provided, the proposed stop configuration is checked against §4.1.4 validity constraints.

- **Advisory status:** FAIL if stop distance ≤ 0 (i.e. stop price ≥ entry price), or if either price ≤ 0.
- **Applies when:** Both `entry_price` and `stop_price` are supplied as query parameters.
- **Rationale:** A non-positive stop distance produces an invalid position sizing result (§4.1.4) and must be corrected before position entry.

### 4.2.6 Non-blocking principle (binding)

All pre-entry advisory checks are informational. The advisory panel must never prevent, gate, or auto-reject a trade plan submission. This principle is consistent with §4.1.7 (sizing calculator does not block form submission) and §3 (the system provides decision support only). Any future extension that introduces a hard submission gate requires a new §13 review.

**Acknowledge-to-proceed is not a hard submission gate (v1.23).** When any pre-entry check is WARN or FAIL, an entry form may keep Save disabled until the user ticks a one-click acknowledgement of the warnings. That acknowledgement is always available to the user, never depends on the check result changing, and is recorded as a `pre_entry_override` event. It is therefore not a "hard submission gate" under this section and needs no new §13 review. A gate the user cannot pass without the check result changing remains a hard gate. Trade Entry applies this to every route in (ST-01, v9.15); the Trade Plan form keeps its advisory-only acknowledgement.

---

## 5. Initial stop calculation

At entry, an initial protective stop is calculated:

```text
InitialStop = EntryPrice - (InitialATRMultiplier * ATR)
```

**Rules**
- The stop exists immediately.  
- The stop is stored and tracked from day one.  
- The stop is not enforced during the grace period.

**Purpose**
- to make downside risk visible  
- to anchor trailing stop logic  
- to reduce reactive decision-making

---

## 6. Grace period

### 6.1 Definition
A fixed grace period applies to all new positions.

### 6.2 Current production configuration
Grace period length: **10 calendar days** (days 0–9 inclusive)

### 6.3 Behaviour during the grace period
- Stop-loss enforcement is disabled.  
- The stop price is calculated once, at entry (§5), and stored. During the grace period the stored stop is not recalculated, not ratcheted and not rewritten: neither the on-load recompute path nor the nightly job applies §7.2 or §7.3 to a position whose holding days are below the grace period length. On day 10 the §7 trailing framework starts from the stored stop.  
- A stored stop that was already raised above the initial stop during the grace period, before this clarification (v1.15), is kept as it is. §7.3 forbids lowering it.  
- No stop-based exit recommendation may be generated.  
- A §8.4 rebalance exit recommendation is not stop-based and may be generated during the grace period.  
- Manual exit is always permitted.

### 6.4 Rationale
The grace period reduces the likelihood of exits caused by normal post-entry volatility rather than a breakdown of the trade thesis.

---

## 7. Trailing stop-loss framework (post-grace)

After the grace period, the position enters active risk management.

### 7.1 ATR framework
- ATR period: 14 days (rolling)
- ATR is recalculated daily, via the on-load recompute path (when a position is fetched) and a nightly job.

**RISK-01 ruling — three deliberately distinct ATR formulas, not one (ST-01, EPIC-01, v9.9, BLG-BE-135):** Prior to this ruling, the system carried what looked like 4-5 duplicate ATR implementations across `backend/utils/pricing.py`, `backend/services/strategy_engine.py`, `backend/services/screener_engine.py`, `backend/database.py`, `backend/position_manager.py`, and an additional, previously-unlisted copy in `backend/live_trading_assistant.py`. Closer inspection found these are not interchangeable duplicates of one formula — they are **three genuinely different formulas**, each matched to what data its code path actually has available:

1. **Live stop-loss (`utils/pricing.py::calculate_atr`)** — real OHLC bars (via Alpaca for US tickers, Yahoo Finance otherwise), simple moving average of true range over the last 14 bars. This is what actually computes the live trailing-stop levels this section governs. **Unchanged by this ruling.**
2. **Screener (`services/screener_engine.py::compute_atr`)** — real OHLC bars, Wilder's smoothed ATR (the textbook-standard recursive formula). Used only for entry screening (minimum-volatility gate), never for stop placement. **Unchanged by this ruling.**
3. **Backtest / signal generation (`services/strategy_engine.py::compute_atr`, `database.py::compute_atr_simple`, and the standalone copies below)** — a close-to-close absolute-change approximation, because `backend/services/backtest_rule_service.py` and `production_strategy.py` (the nightly backtest) both fetch only yfinance's `Close` column, never intraday highs/lows. This is not a shortcut bug: it is the only formula the backtest pipeline has ever had the data to compute, and it is the formula the strategy's current production parameters (§7.2 multipliers, §11) were actually validated against.

**Why not unify all three (the Owner's charter §1/§9 names "consistent backtest-to-live performance" as the core mandate — doesn't that argue for one formula?):** It does, but today's backtest-to-live divergence is pre-existing and goes both ways — live stop-loss already used real-OHLC ATR before this ruling, never the backtest's close-only approximation. Forcing either direction (making live match the cruder backtest approximation, or re-plumbing the backtest/nightly pipeline with real OHLC history so it can match live) is itself a strategy change with live-trading or backtest-validity consequences, which per §7's "Strategy changes are: Rare, Explicit, Versioned" bar deserves its own dedicated proposal and re-validation — not a side effect of a debt-clearance consolidation story. This ruling's scope is limited to **eliminating the genuine duplication** (3 byte-identical copies of formula 3) and **documenting the real divergence honestly**, which is itself the primary fix: the divergence was previously undocumented, not previously resolved.

**Consolidation applied:** `services/strategy_engine.py::compute_atr` and `database.py::compute_atr_simple` now both delegate to one canonical function, `utils/pricing.py::compute_atr_close_approximation` — zero behaviour change, confirmed by regression tests (`tests/test_atr_consolidation.py`). `backend/position_manager.py` (already noted in §7.2 above as a deliberately separate standalone backtest tool) and `backend/live_trading_assistant.py` (confirmed not imported by the running application — a legacy standalone script) keep their own inline copies of formula 3, explicitly marked exempt/legacy rather than refactored, per this story's acceptance criteria.

**Sign-off:** Strategy Rules & System Intent Owner — Approved. Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3, on explicit user direction grounding the ruling in backtest data availability), 2026-10-01. Full decision record: `docs/product/decisions/st01_atr_consolidation_ruling.md`.

### 7.2 Profit-aware stop logic

**Losing or breakeven positions**
```text
Stop = CurrentPrice - (InitialATRMultiplier * ATR)
```
- Wide stop intended to allow recovery.  
- Reduces noise-driven exits.

**Profitable positions**
```text
Stop = max(CurrentPrice - (ProfitATRMultiplier * ATR), EntryPrice)
```
- Tight trailing stop intended to lock in gains.
- Reduces drawdowns on winning positions.
- **Breakeven floor (added v1.10, ST-04/BLG-BE-114/BLG-BE-119, EPIC-01, v9.5):** a profitable position's stop must never sit below its own entry price — otherwise the "tight, gain-locking" stop could paradoxically land below breakeven, defeating §12.1's stable "profits are defended once momentum is confirmed" element. This has been the live production behaviour (`backend/utils/calculations.py::calculate_trailing_stop`) since `BLG-BE-102` (v8.9) fixed a P0 bug where a profitable position's stop could stay frozen at its stale, wide entry-time value; this entry formalises that already-shipped behaviour into the canonical formula rather than leaving it undocumented here. No live behaviour changes as a result of this documentation update.
- **§12.3 "applied consistently across backtests, live logic, and documentation" — explicit exception, per the BLG-BE-102 precedent:** `backend/position_manager.py` (the standalone backtest tool) deliberately does **not** implement this floor. `tests/test_stop_reconciliation.py` exists specifically to reconcile the *shared base formula* (the un-floored ATR trail) between the backtest tool and this spec, not to require full live-parity in an offline historical-simulation tool — see that test module's own docstring and `tests/test_trailing_stop_breakeven_floor.py`'s `TestPositionManagerNotOnLiveStopPath` for the confirmed, tested code-path separation. Backtest results are therefore not directly comparable to live stop levels for a profitable position that would have hit this floor; this has been true, tested, and accepted since v8.9 and is not a new comparability loss introduced here.
- **Sign-off:** Strategy Rules & System Intent Owner — Approved. Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3, on explicit user direction), 2026-09-16.

### 7.3 Stop movement rule (hard constraint)

```text
UpdatedStop = max(CurrentStop, NewlyCalculatedStop)
```

Stops must never move downwards. Once tightened, a stop must not be loosened. This rule is absolute.

---

## 8. Exit conditions

A position may exit under exactly four conditions.

### 8.1 Stop-loss trigger
- Active only after the grace period.  
- Triggered when the market price breaches the trailing stop.  
- Exit is recommended and requires manual confirmation.
- Not triggered while a detected split on the position is unconfirmed (§9.1).

### 8.2 Market risk-off override
- Positions are exited when the relevant market enters a risk-off regime.  
- The regime is defined by the 200-day moving average of the relevant index.  
- This applies regardless of stop position.
- An unknown regime (v1.20 — the index data could not be measured from any source) never triggers this exit. A position's risk-off state is left as it was until the regime is measured again; the stop (§8.1) still applies.

### 8.3 Manual exit
- User-initiated.  
- Available at any time, except while a detected stock split is unconfirmed (§9.1): confirm the split first.

### 8.4 Month-end rebalance exit
- Evaluated once, on the last trading day of each calendar month.  
- Triggered when an open position is not in that day's momentum ranking: the top 5 tickers from the active universe by 252-day momentum, with price above the 200-day moving average and the relevant market risk-on. This is the ranking used to generate entry signals.  
- Exit is recommended and requires manual confirmation.  
- Not stop-based. It applies during the grace period (§6), as it does in the production backtest.  
- Precedence: if §8.1 or §8.2 applies to the position on the same day, that condition governs and no §8.4 recommendation is generated.  
- The ranking is computed from that day's completed momentum signal run (the run that generates entry signals). If no completed run exists for that day, no §8.4 recommendation is generated and the failure is alerted.  

---

## 9. Position states

Each position exists in exactly one state at any time.

| State | Definition |
|---|---|
| GRACE | Days 0–9, stop inactive |
| LOSING | Post-grace, P&L ≤ 0, wide stop |
| PROFITABLE | Post-grace, P&L > 0, tight stop |
| EXITED | Position closed |

States are mutually exclusive and deterministic.

### 9.1 Stock split on an open position

*(v1.28 — ST-27, EPIC-05, v9.18, `BLG-BE-223`. Text approved by the Strategy Rules & System Intent Owner under §12.3, 23 November 2026, following the RISK-05 direction of 18 November 2026; "after the entry date" ruled the same day after code review.)*

A split is read from the market-data provider's split history for a held ticker, effective after the position's entry date. A split effective on the entry date is ignored: a position bought on the ex-date was bought at the post-split price (ruling 23 November 2026). The ratio r is new shares per old share (2:1 gives r = 2; a 1:10 reverse split gives r = 0.1).

On the user's confirmation:
- quantity × r;
- entry price, initial stop and trailing stop ÷ r;
- ATR from split-adjusted price history;
- per-share risk ÷ r, so the position's cost, currency risk and R-multiples are unchanged.

Until the user confirms, the position gets no stop-breach alert (§8.1) and no exit recommendation (§8).

The adjustment is a unit change, not a §7.3 stop movement: dividing the stop by r does not loosen it. The original entry fields stay stored, and the adjustment is recorded beside them (ratio, effective date, source).

If quantity × r is not a whole number, the adjustment is not confirmed automatically: Positions asks the user for the post-split share count. Entry price and stops are still ÷ r, so the cost becomes the entered count × the adjusted entry, and the difference from the original cost (cash in lieu of a fractional share) is shown before confirmation.

Worked example: 10 shares at 200.00 USD, initial stop 180.00, 2:1 split. After confirmation: 20 shares at 100.00 (cost 2,000.00 unchanged), stop 90.00, per-share risk 10.00 (was 20.00), currency risk 200.00 (unchanged). A UK (`.L`) position follows the same arithmetic in GBP.

---

## 10. Risk management summary

**Position-level**
- Fixed grace period.  
- Wide stops while losing.  
- Tight stops once profitable.  
- Stops only tighten.

**Portfolio-level**
- Market regime override.  
- Month-end momentum rebalance.  
- Currency-aware P&L.  
- Cash-flow-adjusted performance tracking.

---

## 11. Current production parameters

- Grace period: 10 days  
- Initial / losing stop multiplier: 5 × ATR  
- Profitable stop multiplier: 2 × ATR  
- ATR period: 14 days  
- Momentum ranking: top 5 by 252-day momentum (§8.4)  
- Rebalance frequency: month-end (§8.4)  

These parameters must be consistent across production backtests, live system logic, and reported performance metrics.

---

## 12. Parameter governance

The values above are parameters, not immutable rules. They describe how the strategy currently expresses its intent.

### 12.1 Stable elements
- A grace period exists.  
- Losses and profits are treated asymmetrically.  
- Profits are defended once momentum is confirmed.  
- Stops do not loosen.

### 12.2 Elements that may change
- Grace period length.  
- ATR multipliers.  
- ATR lookback period.
- Ranking size, momentum lookback and rebalance frequency.

**Data-volume threshold trigger (ST-39, EPIC-04, v9.2, BLG-GOV-262):** the elements above were calibrated against the trade history available at the time each was set — with a small closed-trade sample, any recalibration proposal is itself low-confidence. A review of these elements' calibration is triggered once **100 closed trades** have accumulated since the last time any element in this list was reviewed (whether or not it was changed) — tracked via a running count in `docs/specs/metrics_definitions.md`'s trade-count-dependent metrics infrastructure, not a new separate counter. Below 100 closed trades since the last review, a recalibration proposal may still be raised (nothing here prevents it) but must explicitly disclose the small-sample caveat per §12.3's "state the rationale and expected impact" requirement. This does not lower the bar §12.3 already sets for an actual change — it only defines when a *review* (not necessarily a change) is warranted on data-volume grounds specifically, distinct from a review prompted by a specific observed problem.

### 12.3 Change control requirements

Any parameter change must:
- be explicitly documented  
- be versioned at the strategy level  
- state the rationale and expected impact  
- acknowledge loss of direct comparability with prior results  
- be applied consistently across backtests, live logic, and documentation  

Until a change is made, the listed parameters define canonical production behaviour.

A dated history of every §11 parameter value and any change made to it is maintained in `docs/governance/strategy_parameter_change_ledger.md`.

---

## 13. System boundaries

### 13.1 This system is
- a deterministic decision-support engine  
- a risk-managed momentum framework  
- a single, explicit, human-designed strategy  
- human-in-the-loop by design

### 13.2 This system is not
- an automated trading bot  
- a broker execution engine  
- a discretionary or adaptive rule system  
- a multi-strategy or configurable strategy platform  
- a machine-learning or AI-driven prediction system  
- an options or futures trading system  
- a real-time streaming or execution system

AI-written text that describes the user's data (the daily briefing, chat, post-trade debrief, monthly P&L narrative and journal summary) must not suggest changing stops, position sizing, setups or any other strategy parameter: that would make the system a discretionary or adaptive rule system by another route. (v1.25, ST-28, `BLG-GOV-194`).

### 13.3 Design boundary rationale

Human-in-the-loop execution is a design principle, not a limitation.

Gap risk monitoring is excluded by design because the system operates on a daily decision cadence and cannot act on gaps at the moment they occur. Exposing a standing or real-time gap risk metric — one evaluated continuously or in the background, one pushed as a notification or alert, one that detects or reacts to gaps as or after they occur, or one that flags every position uniformly regardless of any event specific to that position's ticker — would increase noise without enabling a decision.

This exclusion does not cover a display-only flag, computed on request, that is tied to a known, dated event specific to the position's ticker, falls before that position's next trading session, and is already recognised as a gap-risk event by a canonical rule in this document. The only such event recognised today is a scheduled earnings date (§4.2.3). The user can act on such an event within the daily cadence, before the gap, through a manual exit (§8.3). Each flag of this kind, and each new event type or trigger added to one, requires its own §13 review before it ships and is permitted only under that review's binding conditions.

The shipped Overnight/Weekend Gap Risk Flag (BLG-FEAT-65, v6.9) is governed by `docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md` (CONDITIONAL, 2026-10-05; v9.10 addendum 2026-10-07). Its earnings trigger is cleared under the paragraph above, for US positions only (§4.2.3), from the day after today up to the next trading day. Its standalone weekend-hold trigger, which flagged every open position each Friday, was removed in v9.10 (BLG-BE-136). Any extension towards background evaluation, notification, realised-gap detection or forward-looking gap estimates requires a new §13 review.

The strategy is fixed and explicit. A strategy builder, adaptive rules engine, or machine learning-based signal generation would change the nature of the system and is outside the design intent.

### 13.4 §13 continuity note — On-demand compliance recheck (BLG-FEAT-64, v6.9)

The on-demand "Recheck Compliance" action added in `2026-07-10__release-v6.9` (ST-01, `docs/design/2026-07-10__release-v6.9/on-demand-compliance-recheck/ux_spec.md`) re-applies SI-01's existing, already-approved deterministic rule set against current position/market state, on user request, for a single open position. It introduces no new automation or prediction surface beyond SI-01's existing gate: no new rule logic, no scheduling/background execution, no persisted recommendation or flag (the result is point-in-time and dismissed on modal close, per the design spec §3 step 5), and no interaction with SI-02's drift-detection gate (which remains separately gated per §13.2/§14 and the `BLG-GOV-107` conditions). This is confirmed consistent with §13.1 (deterministic, human-in-the-loop) and §13.2 (not adaptive, not ML-driven) — the feature is a manual re-run of an existing check, not a new decision surface.

### 13.5 Semi-Annual Boundary Re-Attestation Cadence (ST-23, BLG-GOV-204, EPIC-05, v8.3)

Every shipped AI/automation-adjacent feature that previously cleared a §13 boundary review is re-attested on a rolling **semi-annual (6-month)** cadence — a lightweight re-confirmation that the feature still operates within the boundaries in §13.1/§13.2, not a full re-review from first principles. This closes a gap: `strategy_rules.md`'s Change Log shows individual §13 reviews accumulating one feature at a time (below), with no standing mechanism ever proposed for re-checking a previously-cleared feature after later, unrelated system changes.

**In scope — shipped features with a recorded §13 clearance (as of this cadence's proposal, 2026-08-06):**

| Feature | §13 Review Record | Cleared |
|---------|-------------------|---------|
| IT-06 (Arc 3 integration) | `docs/product/decisions/decisions--2026-05-15__release-v3.5--IT-06-section13-review.md` | v3.5 |
| SI-01 (pre-entry advisory checks) | `docs/product/decisions/decisions--2026-05-19__release-v3.8--SI-01-section13-review.md` | v3.8 |
| SI-02 (drift detection) | `docs/product/decisions/decisions--2026-05-30__release-v4.5--SI-02-section13-review.md` | v4.5 |
| SI-04 (strategy history / binding conditions) | `docs/product/decisions/decisions--2026-06-03__release-v5.0--SI-04-binding-conditions.md` | v5.0 |
| BLG-FEAT-50/51 (AI Advisory Layer — daily briefing + chat) | `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md` | v6.2 |
| PT-04 (Setup Quality Score) | `docs/product/decisions/decisions--2026-07-21__release-v7.7--PT-04-section13-review.md` | v7.7 |
| On-demand compliance recheck (BLG-FEAT-64) | §13.4 above | v6.9 |
| Gemini thesis generation (AI trade-plan generation, `POST /trade-plans/generate-plan`) | `docs/product/decisions/decisions--2026-12-30__release-v9.22--ST-82-plan-drafts-section13-review.md` | v4.0 shipped on its contract's compliance note; own §13 review v9.22 (**CONDITIONAL** — 8 binding conditions; output check yes, built in v9.22. Re-attestation should confirm that each drafted section still passes the shared trading-change check, and that no signal, stop, sizing, exit or order logic reads drafted text). Contract: `docs/specs/api_contracts/ai_thesis_generation.md`. `POST /trade-plans/{plan_id}/generate-thesis` was retired in v9.14 (ST-22, `BLG-BE-163`) |
| ST-06 — Automated AI Post-Trade Debrief (BLG-FEAT-90) | `docs/product/decisions/decisions--2026-08-17__release-v8.9--ST-06-section13-review.md` | v8.9 (**CONDITIONAL** — 9 binding conditions remain in force; one Known Deviation already recorded against Condition 1's literal example text, superseded by BLG-TECH-17/ST-04, v9.0) |
| PO-05 (Lightweight Replay Mode) | `docs/product/decisions/po05_section13_preassessment.md` | v9.6 (**CONDITIONAL** — 6 binding conditions carried forward for `BLG-FEAT-74`'s implementation sprint; PASS scoped to replay under the current rule set only, and runs on the strategy backtest engine with no Alpaca call, so Binding Condition 5's isolation is met by construction (v9.10 corrections, `po05_section13_preassessment.md`)) |
| Overnight/Weekend Gap Risk Flag (BLG-FEAT-65) | `docs/product/decisions/decisions--2026-09-30__release-v9.9--gap-risk-flag-section13-review.md` | v6.9 shipped; retroactive §13 review v9.9 (**CONDITIONAL** — 9 binding conditions; reviewed against §13.3 as well as §13.1/§13.2, so re-attestation must also confirm its §13.3 standing; earnings trigger cleared as outside §13.3's exclusion, for US positions only (v9.10 addendum); standalone weekend-hold trigger found within §13.3's noise rationale and removed in v9.10 (`BLG-BE-136`), so Binding Condition 6 is met (v9.10), ahead of this cadence's first review date, 2027-02-06, which should record it as met. Original v6.9 AC-04 sign-off, `claude/cycles/2026-07-10__release-v6.9/qa_evidence_EPIC-02.md`, covered §13.2 only) |
| ST-25 — AI-assisted Monthly P&L narrative (BLG-FEAT-59) | `docs/product/decisions/decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md` | v9.11 (**CONDITIONAL** — 12 binding conditions; confirmation route under RISK-06, not a full review; no §13 clause names financial reporting, so re-attestation must also confirm the narrative is still kept out of every export, snapshot and figure, per Condition 5) |
| AI journal summary (`POST /ai/journal-summary`) | `docs/product/decisions/decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md` | v9.13 (output check, ruling `ESC-EXEC-20261027-03`; amended v9.14 and v9.15); boundary clarified v9.15 (v1.25, §13.2). There was no standalone review record before the v9.15 re-read; re-attestation should confirm that the output check (`journal_summary_language_failures()`, B-JS-04) still withholds wording that suggests changing stops, sizing or setups |

This list is the **starting roster**, not a closed set — any future feature that clears its own §13 review (or pre-assessment, e.g. `arc6_ps03_section13_preassessment.md`, `si04_section13_preassessment.md`) is added to it at that time, per the Maintenance rule below.

**Re-attestation procedure:** For each in-scope feature, confirm:
1. No behavioural change has been made to the feature since its last clearance (or last re-attestation) that would alter its standing against §13.1/§13.2.
2. If a change *has* been made: determine whether it is covered by the existing clearance's stated scope, or requires a fresh full §13 review (per each review record's own "re-confirm only if..." language, where present — e.g. §13.4's own note above).
3. Record the outcome (unchanged / re-reviewed / escalated) in a dated re-attestation log entry — see Maintenance below for where.

**First review date:** 2027-02-06 (6 months from this cadence's proposal date).

**Maintenance:** A future re-attestation pass appends its findings to a new `docs/product/decisions/section13_reattestation_log.md` (create at the first actual re-attestation run, not by this story — no re-attestation has occurred yet as of this proposal). New features entering the roster do so by adding a row to the table above in the same commit that records their own initial §13 clearance.

**Sign-off:** Strategy Rules & System Intent Owner.

### 13.6 Periodic §13 Boundary Review Cadence Tied to SI-02's Gate History (ST-30, EPIC-04, v9.2, BLG-GOV-255)

§13.5's semi-annual cadence re-attests every in-scope feature on a fixed calendar schedule, regardless of how any individual feature is actually behaving. This subsection adds a second, **event-driven** trigger specifically for SI-02 (drift detection) — the one §13.5 roster feature whose gate has its own live, recurring status history (per `roadmap_prompt.md`-adjacent tracking and the SI-02 threshold calibration reviews already on record: `BLG-SPEC-72`, `BLG-SPEC-86`, `BLG-GOV-237`).

**Trigger:** if SI-02's gate status crosses from PASS to a non-PASS state (condition 2 or condition 3 breach, per `BLG-SPEC-72`/`BLG-SPEC-86`'s formalised thresholds) **twice within a rolling 6-month window**, this is treated as a signal that the boundary itself — not just the gate's calibration — may need re-examination, and a full §13 boundary review (not merely a semi-annual re-attestation) is triggered for SI-02 ahead of its next scheduled §13.5 date.

**Rationale:** a single gate breach is expected behaviour (that's what the gate is for — catching drift as it happens) and does not by itself imply the boundary is wrong. Two breaches within 6 months is a different signal: either the gate's thresholds are miscalibrated (a `BLG-SPEC-*` fix, already has a governed path) or the underlying assumption behind SI-02's boundary (that drift is an occasional, correctable deviation rather than a persistent characteristic of current market conditions) may no longer hold — which is a §13 boundary question, not a threshold-tuning question, and belongs to the Strategy Rules & System Intent Owner, not to a routine calibration fix.

**Procedure when triggered:** record the trigger event and its 2 qualifying breach dates in a new dated entry under `docs/product/decisions/section13_reattestation_log.md` (same file §13.5 uses, distinguished by an `Trigger: SI-02 gate-history (§13.6)` tag rather than `Trigger: semi-annual (§13.5)`), and open a full §13 review scoped specifically to whether SI-02's boundary (not just its threshold) remains correct.

**Sign-off:** Strategy Rules & System Intent Owner — Approved. Tying this specifically to SI-02 (rather than generalising to every §13.5 roster feature) is correct — SI-02 is the only roster feature whose gate produces a recurring, dated pass/fail history to trigger from; the other features are point-in-time clearances with no equivalent live signal. The 2-breaches-in-6-months threshold is a reasonable first calibration, consistent with the other 2-cycle/2-instance automatic-escalation thresholds already used elsewhere in this governance system (e.g. `shared_standards.md` §6.4). Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3), 2026-09-08.

---

## 14. Authority statement

This document is the single source of truth for production strategy behaviour.

If a discrepancy exists between code, user interface behaviour, analytics, or user interpretation, this document prevails.

**Guiding principle**  
If a rule can change outcomes, it must be explicit, intentional, and owned.

---

## 15. Version Cross-Reference Consistency Check (ST-41, EPIC-04, v9.2, BLG-GOV-282)

Other documents across the repository cite a specific `strategy_rules.md vX.Y` when recording what was canonical at that point (e.g. a §13 review's binding conditions, a decision record's "Governing Document" field, a changelog entry). These citations are **intentionally historical** — they document what version governed at the time, not a live pointer that must track the current version. This check exists to catch the *different* failure mode: a document that cites a `strategy_rules.md` version **without any dating context**, implying (misleadingly) that it is describing the current/canonical version when it is not being kept in sync.

**Method:** grep the repository for `strategy_rules.md` followed by a version string (`v[0-9]`), outside `strategy_rules.md` itself. For each hit, confirm the citation sits inside a dated, point-in-time artefact (a decision record, changelog entry, governance evidence file, or scope document tied to a specific past cycle) — these are compliant by construction, since their entire purpose is a historical record. Flag any citation that is **not** inside such a dated artefact — e.g. a live spec or currently-active reference document asserting a version number with no date qualifying it as historical.

**First run's findings (2026-09-08):** 7 real citations found outside this file: `docs/System_status_report.md` (dated EPIC-01 delivery-log row, v1.4 — compliant), `docs/product/changelog.md` ×2 (dated changelog rows, v1.3/v1.4 — compliant), `docs/product/scope/scope--2026-03-17__release-v2.0-reporting-alerts.md` (dated scope doc row, v1.3 — compliant), `docs/product/decisions/SRB-v1.7-2026-03-02__release-v1.7.md` (dated decision record's own "Governing Document" field, v1.3 — compliant, correctly records what governed at that decision's time), `docs/product/decisions/decisions--2026-05-19__release-v3.8--SI-01-section13-review.md` (dated §13 review's binding condition, v1.4 — compliant), `claude/charter/document_lifecycle_guide.md` (a template *example string* — `"strategy_rules.md v2.3 as of 2026-03-04"` — illustrating the checksum-note format, not an actual citation; not a real instance, excluded from the count).

**Triage outcome: 0 actionable findings.** All 6 real citations are correctly scoped as dated, historical point-in-time records; none asserts current-version status without dating context. No corrective action required this run.

**Re-run cadence:** re-run this grep at each future `strategy_rules.md` version bump (the moment new citations are most likely to appear), as part of applying §16's Strategy Rules Change-Justification Template below.

**Sign-off:** Strategy Rules & System Intent Owner — Approved. The check correctly distinguishes "cites an old version because it's a dated historical record" (fine, by design) from "cites a version as if current, undated" (the actual risk) — a naive version-match grep without this distinction would have produced 6 false-positive findings against perfectly correct historical records. Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3), 2026-09-08.

---

## 16. Strategy Rules Change-Justification Template (ST-42, EPIC-04, v9.2, BLG-GOV-306)

Every future `strategy_rules.md` version bump's Change Log entry (table below) should follow this template, so a reader can assess a change's weight without opening a linked decision record:

```markdown
| <version> | <date> | <One-line summary of what changed> (<ST-xx>, <EPIC-xx>, <cycle version>, <BLG-xx>) — <Behavioural/documentation-only classification>. <Rationale: why this change, in one sentence.> <Impact: what it affects — backtests / live logic / documentation only, per §12.3's comparability-acknowledgement requirement.> <§13 gate reference if the change touches an AI/automation boundary, else omit.> |
```

Required elements, in order: (1) what changed, (2) provenance (story/epic/cycle/backlog IDs), (3) behavioural-vs-documentation-only classification (per §12.3's own requirement to "state the rationale and expected impact" and "acknowledge loss of direct comparability with prior results" for behavioural changes), (4) rationale, (5) impact scope, (6) §13 cross-reference where applicable.

**Applied to the next version bump:** this cycle's own §12.2/§13.6/§15/§16 additions (this commit) are the template's first real application — see the Change Log table entry for this version below, written in the format above rather than free prose.

**Sign-off:** Strategy Rules & System Intent Owner — Approved. Self-applying the template to the same commit that introduces it is the right validation — it proves the format is usable in practice rather than only in the abstract. Sprint Execution Engine (agent-mediated, Strategy Rules & System Intent Owner role — §5.3), 2026-09-08.
