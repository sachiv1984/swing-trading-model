**Owner:** API Contracts & Documentation Owner
**Class:** Class 2
**Status:** Canonical
**Version:** 1.68.14
**Last Updated:** 2027-01-02 (ST-65, EPIC-04, v9.23 — ticker_universe_api_contract.md v1.4); prior — 2027-01-02 (ST-67, ST-68, EPIC-04, v9.23 — health_endpoints.md v1.15); prior — 2027-01-02 (ST-70, EPIC-04, v9.23 — ai_endpoints.md v1.57); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

# API Changelog

## Entry Template (ST-23, EPIC-04, v9.2, BLG-GOV-205)

Every release entry in this changelog follows this structure — documented here as the canonical template rather than left as an unstated convention:

```markdown
## vX.Y.0 (YYYY-MM-DD — Release vX.Y)

### <api_contracts_file>.md — vA.B (NEW | UPDATED)

**EPIC:** EPIC-xx
**ST:** ST-xx

| Change | Details |
|--------|---------|
| New endpoint: METHOD /path | One-sentence description of what it does and why (BLG-xx if applicable). |
| Updated endpoint: METHOD /path | What changed and why, if this is an UPDATED entry rather than NEW. |
```

Rules:
- One `## vX.Y.0` heading per release that changed the API surface — omit releases with no API changes entirely (do not add an empty heading).
- One `### <file>.md — vA.B` subsection per contract file touched in that release, even if multiple contract files changed in the same release (see `v8.5.0`'s single-file example above for the common case; multi-file releases add one subsection per file).
- `NEW` marks a contract file's first appearance in this changelog; `UPDATED` marks a subsequent revision to an already-listed file.
- The Change/Details table uses one row per endpoint added or materially changed — not one row per release. A release adding 3 endpoints to the same contract file gets 3 table rows under one subsection, not 3 subsections.
- Every entry must be traceable to a governing story: `**EPIC:**`/`**ST:**` fields are mandatory, matching `execution_prompt.md` §5.1's `spec_references` traceability discipline for the story itself.

**Conformance check (this story):** reviewed all existing entries in this file (`v8.9.0` down through the backfilled `v7.9.0`/`v8.2.0` entries) against the template above. **All existing entries already conform** — no migration note required. This is expected: the template above is a formalisation of the structure every entry already used ad hoc, not a new structure being retrofitted.

**Sign-off:** Head of Specs Team — Approved. Formalising an already-consistently-used structure (rather than introducing a new one requiring migration) is the right scope for this story — the conformance check confirms there was nothing to migrate. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-08.

---

## v9.23.0 (2026-12-31 — Release v9.23)

### ticker_universe_api_contract.md — v1.4 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-65

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ticker-universe | Blank sector and industry keep the saved value or are looked up; a saved ticker is not checked on Yahoo; `503` when Yahoo does not answer, `422` only when it does not list the ticker; one set of sector names (BLG-BE-259). |

### health_endpoints.md — v1.15 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-67, ST-68

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health | Gains `startup_schema`, the outcome of each startup schema step (BLG-BE-249). A failed `ai_journal` query is logged (BLG-BE-253). |

### ai_endpoints.md — v1.57 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-70

| Change | Details |
|--------|---------|
| Updated endpoint: POST /reports/monthly-pnl/narrative | A sampling fault can no longer fail the summary. No schema change (BLG-BE-260). |

### analytics_endpoints.md — v2.6.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-60, ST-61

| Change | Details |
|--------|---------|
| Trade reads | Filtered on the portfolio, as `GET /trades` |
| Periods | Start from the UTC date |

### portfolio_endpoints.md — v2.17.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-59, ST-62

| Change | Details |
|--------|---------|
| `POST /portfolio/position` | A finished plan is not linked; overlapping requests with one key create one position |

### trade_plan_endpoints.md — v0.27 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-59, ST-62

| Change | Details |
|--------|---------|
| `PUT /trade-plans/{id}` | `400` for a status change on a closed or abandoned plan |
| `PUT /trade-plans/bulk-archive` | Closed plans excluded with `closed_status_excluded` |
| `POST /trade-plans` | Overlapping requests with one key create one plan |

### grace_period_alert_endpoint.md — v1.3.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-57

| Change | Details |
|--------|---------|
| `stop_level` | In the position's post-split share units |

### position_endpoints.md — v2.32.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-58

| Change | Details |
|--------|---------|
| `GET /positions/search` | Server split fields are no longer returned |
| `lifecycle_reason` | Set while a split is pending |

### trade_endpoints.md — v2.15.0 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-53, ST-55

| Change | Details |
|--------|---------|
| Trade debrief and plan comparison | Plan prices are put in the trade's share units after a split; the debrief says why a stop is not known |

### pre_entry_validation.md — v1.0.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-63

| Change | Details |
|--------|---------|
| Earnings rule | Says "Earnings lookup failed; try again" when the lookup failed |

### research_endpoint.md — v1.4 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-51, ST-63, ST-64

| Change | Details |
|--------|---------|
| `earnings.data_status` | Tells a failed lookup from "no date"; a failed lookup is cached for 60 seconds |
| `sector.data_source` | Names the source that gave the value |
| ATR | In the ticker's own currency |

### signal_endpoints.md — v1.19 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-50

| Change | Details |
|--------|---------|
| UK signals | `current_price`, `atr_value` and `initial_stop` are converted from the listing's own quote currency. A UK ticker whose quote has no currency gets no signal (BLG-BE-218). |

### alerts_endpoints.md — v0.20 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-49

| Change | Details |
|--------|---------|
| Updated endpoint: POST /price-alerts | A ticker sent without `.L` that the app knows only from London is stored with `.L` and priced from London. `threshold_price` units stated: pounds for London, dollars for US (BLG-BE-217). |

### ai_endpoints.md — v1.56 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-72, ST-74

| Change | Details |
|--------|---------|
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat, POST /ai/journal-summary | The §13.2 trading-change check also withholds plain advice such as "Please tighten your stop." and "Your stop should be higher." The debrief and the monthly narrative use the same check. No schema change (BLG-AI-55). |
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat | The `stop_time` note for a stop in grace says it is the initial stop, held during the grace period, with the day. No schema change (BLG-AI-56). |

### ai_thesis_generation.md — v2.7.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-73

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trade-plans/generate-plan | More drafted sections that describe the planned entry as a breakout level, or add a closing-price rule to the stop, are withheld; v2.7.0 adds "closure below" the stop and "a breakout from a defined level". No schema change (BLG-AI-53). |

## v9.22.0 (2026-12-29 — Release v9.22)

### ai_thesis_generation.md — v2.5.0 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-81, ST-82

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trade-plans/generate-plan | Gains `withheld_fields`. A drafted section that misdescribes the entry or the stop is asked for once more, then returned as `null` and named there (BLG-AI-53). So is one that suggests changing stops, sizing or setups (BLG-AI-54). |

### reports_endpoints.md — v0.27 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-80

| Change | Details |
|--------|---------|
| Updated endpoints: GET and POST /reports/monthly-pnl/narrative | Once a tax year has ended, a summary saved during it is no longer returned, and new text saying "to date" or "so far" fails its check. No schema change (BLG-AI-52). |

### ai_endpoints.md — v1.54 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-77, ST-78, ST-79

| Change | Details |
|--------|---------|
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat, POST /ai/journal-summary | The §13.2 trading-change check is rebuilt on a sentence and clause split. More advice phrasings are withheld and fewer refusals are. No schema change (BLG-AI-43). |
| Updated endpoint: POST /ai/chat | Asked whether to exit, buy or hold, the chat is told to report what the strategy rule says and whether the position is flagged. No schema change (BLG-AI-46). |
| Updated endpoint: POST /ai/chat | `response_notes` can hold the new kind `stop_breach`: the answer is about a position whose price is at or below its stop and does not say so. The chat also receives the breach flag and the computed gap to the stop (BLG-AI-51). |

### ops_endpoints.md — v1.7 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-75

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ops/purge-audit-logs | Also deletes AI output samples older than 90 days; gains `ai_output_boundary_samples_rows_deleted`. Additive (BLG-OPS-247). |

### reports_endpoints.md — v0.26 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-28

| Change | Details |
|--------|---------|
| Updated endpoint: POST /reports/monthly-pnl/narrative | A failed Regenerate returns the stored AI summary with `kept_previous: true` when it is for the same figures and passes today's checks. Additive (BLG-FE-272). |

### trade_plan_endpoints.md — v0.26 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-22

| Change | Details |
|--------|---------|
| Updated endpoints: POST /trade-plans, PUT /trade-plans/{id} | `planned_entry_price`, `planned_stop_price` and `planned_quantity` documented; no behaviour change (BLG-FE-284). |

### pre_trade_research_endpoints.md — v0.2 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-21

| Change | Details |
|--------|---------|
| Updated endpoint: GET /research/{ticker} | `signal.status` lists the stored statuses; a `new` signal is returned first when two share the latest date (BLG-FE-283). |

### position_endpoints.md — v2.32.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-06

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Gains `stop_distance_pct`, computed as in GET /portfolio. Additive (BLG-SPEC-232). |

### reports_endpoints.md — v0.25 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-02

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/tax-year | The PDF and CSV state that HMRC's share-matching rules are not applied. The CSV gains a sixth metadata row, so its headings move from row 7 to row 8 (BLG-FE-366). |

### position_endpoints.md — v2.31.3 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-38

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Live prices and sectors can be up to 30 seconds old (BLG-BE-257). |

### portfolio_endpoints.md — v2.16.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-38

| Change | Details |
|--------|---------|
| Updated endpoint: GET /portfolio | Live prices can be up to 30 seconds old (BLG-BE-257). |

### health_endpoints.md — v1.13 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-38

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health | `ai_journal` reports its figures instead of always `unavailable` (BLG-BE-257). |

### alerts_endpoints.md — v0.19 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-45

| Change | Details |
|--------|---------|
| Updated endpoint: POST /alerts/evaluate | The regime alert compares each market with its own last measured reading, so an unknown market no longer hides a risk-off move in the other (BLG-BE-197). |

### trade_endpoints.md — v2.14.1 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-52

| Change | Details |
|--------|---------|
| Updated endpoint: GET /trades | `net_r_multiple` of a US trade with no entry exchange rate uses the exit rate, else `null`, never a rate of 1.0 (BLG-BE-209). |

### ai_endpoints.md — v1.51 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-51

| Change | Details |
|--------|---------|
| Updated endpoint: GET /ai/journal-summary/history | `records[].trade_ids` is an array of UUID strings, as documented; it was one `"{...}"` string (BLG-BE-206). |

### portfolio_endpoints.md — v2.17.0 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-46

| Change | Details |
|--------|---------|
| Updated endpoint: POST /portfolio/size | New reason code `INVALID_FX_RATE` for a US `fx_rate` of zero or less (BLG-BE-199). |

### health_endpoints.md — v1.14 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-40

| Change | Details |
|--------|---------|
| Updated endpoint: POST /test/endpoints | Checks that change data are skipped on the live app and counted in `summary.skipped`; each check has expected status codes (BLG-BE-258). |

### watchlist_endpoints.md — v1.5.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-40

| Change | Details |
|--------|---------|
| Updated endpoints: PATCH and DELETE /watchlist/{id} | 404 for an ID that is not a UUID (was a 500 with database text). The same rule covers every endpoint with an ID in its path: `conventions.md` §3 (BLG-BE-258). `POST /ai/chat/{answer_id}/rating` answered 422 before. |

### digest_endpoints.md — v0.10 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-40

| Change | Details |
|--------|---------|
| Updated endpoint: POST /digest/si05/send | Optional `dry_run` body field: nothing is sent (BLG-BE-258). |

### ops_endpoints.md — v1.6 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-43

| Change | Details |
|--------|---------|
| Updated endpoint: GET /ops/alpaca-call-report | Same fields, counted from the attributed `alpaca_data` rows: one per HTTP request, retries included (BLG-TECH-32). |

### signal_endpoints.md — v1.18 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-41

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/rebalance-exit | Each market is evaluated on the latest run that measured its regime; a failed index download is reported as a 503 naming the market, with no exits for it (BLG-BE-261). |

### position_endpoints.md — v2.31.4 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-41

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Ranking fields use the latest momentum run that measured the row's market. No field change (BLG-BE-261). |

### trade_endpoints.md — v2.14.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-54

| Change | Details |
|--------|---------|
| Updated endpoint: GET /trades/{trade_id}/plan-vs-reality | `entry_delta_pct` is measured from the linked plan's planned entry for trades closed from this version; null when it has none (BLG-BE-212). |

### position_endpoints.md — v2.31.5 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-39

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/nightly-stop-update | Stores `pnl` and `pnl_pct` with every price it stores, during grace too. Response unchanged (BLG-BE-255). |

---

## v9.21.0 (2026-12-22 — Release v9.21)

### position_endpoints.md — v2.31.2 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-70

| Change | Details |
|--------|---------|
| Documentation: POST /positions/risk-off-alerts | `us_regime_status`, `uk_regime_status`, the null flags and the unknown-regime rule are documented. No behaviour change (BLG-SPEC-210). |
| Documentation: GET /positions/analyze | Every `market_regime` field is listed, with the unknown case. No behaviour change. |

### signal_endpoints.md — v1.17 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-70

| Change | Details |
|--------|---------|
| Documentation: POST /signals/generate | `market_regime` flags can be `null`; an unknown market gets no entry signals. No behaviour change (BLG-SPEC-210). |

### strategy_version_comparison_contract.md — v0.2.2 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-72

| Change | Details |
|--------|---------|
| Documentation: GET /analytics/strategy-version-comparison | `win_rate` is defined by `pnl > 0`, as the code computes it. No behaviour change (BLG-SPEC-212). |

### ai_endpoints.md — v1.50 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-71

| Change | Details |
|--------|---------|
| Documentation: AI endpoint lists | The retired `generate-thesis` endpoint is out of the live lists; the monthly P&L narrative is in. No behaviour change (BLG-SPEC-211). |

### trade_plan_endpoints.md — v0.25 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-71

| Change | Details |
|--------|---------|
| Documentation: POST /trade-plans, PUT /trade-plans/{id} | The provenance fields name only `generate-plan`. No behaviour change (BLG-SPEC-211). |

### position_endpoints.md — v2.31.1 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-75

| Change | Details |
|--------|---------|
| Documentation: GET /positions | `pnl_percent` is the native price change since entry, before fees and exchange rates. No behaviour change (BLG-SPEC-219). |

### portfolio_endpoints.md — v2.16.1 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-75

| Change | Details |
|--------|---------|
| Documentation: GET /portfolio | `pnl_pct` is the native price change; `GET /trades` uses a different basis. No behaviour change (BLG-SPEC-219). |

### ai_thesis_generation.md — v2.3.0 (UPDATED)

**EPIC:** none (hotfix after EPIC-05)
**ST:** none (BLG-BE-256)

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trade-plans/generate-plan | The API enforces the reply's JSON format. `regime_context_at_entry` is `null` unless the request gives a regime, and `r_target` is the request's own. Unreadable replies are logged and costed (BLG-BE-256). |

### signal_endpoints.md — v1.16 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-45

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/rebalance-exit | The month-end is each market's last session on its own exchange calendar, holidays included (BLG-BE-187). |

### position_endpoints.md — v2.31.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-45

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | `next_rebalance_date` and `trading_days_to_rebalance` follow the market's exchange holidays (BLG-BE-187). |

### red_flag_journal.md — v1.3.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-44, ST-46

| Change | Details |
|--------|---------|
| Updated endpoint: GET /portfolio/red-flag-journal | A plan's override entries carry `plan_id` and, once the plan is linked, `position_id` (BLG-BE-186). At most one `checklist_skipped` entry per plan (BLG-BE-189). |

### trade_endpoints.md — v2.14.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-44

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trades/{trade_id}/debrief | The model sees only the trade's own red flags, inside the trade's window (BLG-BE-186). |

### reports_endpoints.md — v0.24 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-47

| Change | Details |
|--------|---------|
| Updated endpoint: POST /reports/monthly-pnl/narrative | `503` with no model call while restatement status is unknown; `GET` returns a null summary (BLG-BE-191). |

### ai_endpoints.md — v1.49 (UPDATED)

**EPIC:** none (hotfix after EPIC-05)
**ST:** none (BLG-FE-376)

| Change | Details |
|--------|---------|
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat, POST /ai/journal-summary, POST /trades/{trade_id}/debrief, POST /reports/monthly-pnl/narrative | Every §13.2 language check ignores bold, italic, code, heading and quote marks, so a mark can't hide advice (BLG-FE-376). |

### ai_endpoints.md — v1.48 (UPDATED)

**EPIC:** none (hotfix after EPIC-04)
**ST:** none (BLG-FE-375)

| Change | Details |
|--------|---------|
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat, POST /ai/journal-summary | Italic marks are ignored by the §13.2 check, as bold marks are (BLG-FE-375). |

### ai_endpoints.md — v1.47 (UPDATED)

**EPIC:** none (hotfix after EPIC-04)
**ST:** none (BLG-AI-50)

| Change | Details |
|--------|---------|
| Updated endpoints: POST /ai/daily-briefing, POST /ai/chat, POST /ai/journal-summary | Advice given directly to the reader ("You should lower your stop.") fails the §13.2 check, and bold marks are ignored by it (BLG-AI-50). The debrief and monthly narrative share the check. |

### ai_endpoints.md — v1.46 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-39, ST-40, ST-41

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/daily-briefing | The withheld note texts are re-ruled and no longer name the parameter; a withheld `EXIT` action's note gives its exit condition (BLG-AI-38). The entry day counts as grace in the context (BLG-BE-252). |
| Updated endpoint: POST /ai/chat | The withheld note says what the assistant can explain (BLG-AI-38). |
| Updated endpoint: POST /ai/journal-summary | A sentence that negates or declines a change is no longer withheld (BLG-AI-48). |

### trade_endpoints.md — v2.13.0 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-32, ST-34, ST-35, ST-39

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trades/{trade_id}/debrief | `prompt_version` v1.4; the output check reads number words and fails stop, sizing or setup advice and a sentence that blames the stop for the loss (BLG-AI-44, BLG-AI-45, BLG-AI-36, BLG-AI-37, BLG-AI-49). No shape change. |

### reports_endpoints.md — v0.23 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-39

| Change | Details |
|--------|---------|
| Updated endpoint: POST /reports/monthly-pnl/narrative | The output check also fails stop, sizing or setup advice (BLG-AI-37). No shape change. |

### portfolio_endpoints.md — v2.16.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-02

| Change | Details |
|--------|---------|
| Updated endpoint: GET /portfolio | A position with no stored trailing stop is judged on its initial stop. |

### position_endpoints.md — v2.30.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-02

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Gains `stop_distance_r`, the distance to the trailing stop in R from unrounded native prices, or `null`, and `stop_is_stored`. A position with no stored trailing stop no longer fails the request; its stop fields use the initial stop. `openapi.yaml` v3.71.0. |

### signal_endpoints.md — v1.15 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-01

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/generate | Only a run with the default `lookback_days` and `top_n` sets the ranking used by the month-end rebalance and `GET /positions` (BLG-BE-207). |

### ai_endpoints.md — v1.45 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-08

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/daily-briefing | Gains `summary_notes` and `actions[].description_notes`. The stop-time note, the ticker caveat and the withheld text move there from `summary` and `description`; a withheld field is `""` (BLG-UX-07). |
| Updated endpoint: POST /ai/chat | Gains `response_notes` for the stop-time note and the withheld text; a withheld `response` is `""`. `openapi.yaml` v3.69.0. |

### position_endpoints.md — v2.29.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-02

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Gains `open_r`, the open position's R multiple from unrounded native prices, or `null` (BLG-FEAT-106). `openapi.yaml` v3.70.0. |

### position_endpoints.md — v2.28.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-01

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Gains `in_top_ranking`, `momentum_rank`, `ranking_run_date`, `next_rebalance_date` and `trading_days_to_rebalance`, so Positions and the Dashboard can show before month end which holdings are outside the momentum ranking (BLG-FEAT-105). `openapi.yaml` v3.68.0. |

### signal_endpoints.md — v1.14 (UPDATED)

**EPIC:** None (hotfix)
**ST:** None (BLG-BE-251)

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/rebalance-exit | Evaluates the month-end even when the job starts after midnight; catches up a missed month-end for 7 days; evaluates each month-end once (new `already_evaluated`). `openapi.yaml` v3.64.0. |
| Updated endpoint: POST /signals/generate | Leaves an `exit_rebalance` row of the same date unchanged while the ticker is held, and replaces it once it is not. No shape change. |

### health_endpoints.md — v1.12 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-13

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health/scheduler | Reports each job's stored last run, so the status survives a restart (BLG-OPS-239). New `status_source` (`database` or `memory`); `last_status` `degraded` documented (already returned). `openapi.yaml` v3.65.0. |

### earnings_endpoints.md — v0.5 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-12

| Change | Details |
|--------|---------|
| Updated endpoint: GET /earnings/{ticker} | US dates come from Alpha Vantage's daily calendar first, then Yahoo (BLG-OPS-238). `data_source` can be `alpha_vantage`. No shape change. `openapi.yaml` v3.66.0. |

### conventions.md — v1.6 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-30

| Change | Details |
|--------|---------|
| Updated: every endpoint except GET /health | Responses carry `Cache-Control: no-store` and `Pragma: no-cache` (§2.3, BLG-SEC-47). No body change. `openapi.yaml` v3.67.0. |

---

## v9.20.0 (2026-12-17 — Release v9.20)

### grace_period_alert_endpoint.md — v1.3.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-30

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/grace-period-alerts | Optional query parameter `all` (boolean, default `false`). `?all=true` returns every open position in grace (GRACE state or under 10 calendar days since entry) with its trade plan summary, not only those with `grace_days_remaining <= 2`. Default unchanged; same response shape. Used by the Positions grace view (BLG-BE-215). openapi.yaml v3.63.0. |

### trade_plan_endpoints.md — v0.24 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-29

| Change | Details |
|--------|---------|
| Updated endpoint: PUT /trade-plans/{id} | An explicit `null` `pre_entry_validation_snapshot` clears the stored snapshot (SQL `NULL`) on a plan not linked to a position; on a linked plan (or a PUT that sets `position_id`) it is left unchanged, replace-only. Omitted still leaves it unchanged. The only PUT field where `null` clears. The Trade Plan form now sends `null` only when Planned Shares is empty and omits the field while its check is loading or has failed (BLG-FE-277). openapi.yaml v3.62.1. |

### reports_endpoints.md — v0.22, position_endpoints.md — v2.27.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-28

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/monthly-pnl | `by_exit_condition` gains a fourth key, `rebalance` (§8.4 Month-end rebalance exit: trades with `exit_reason` `Rebalance Exit`). The four categories sum to the month's `realised_pnl_gbp` and `trade_count`. Additive; earlier rebalance exits stay under `manual`. |
| Updated endpoint: POST /positions/{position_id}/exit | `exit_reason` accepts `Rebalance Exit` (data_model.md DS-47). Any other unlisted value still returns 400. openapi.yaml v3.62.0. |

### health_endpoints.md — v1.11 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-27

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health | Gains `red_flag_write_failures` (integer): failed red-flag event writes from Trade Plan and Trade Entry since process start. Each failure is also logged at WARNING with event type and ticker; the writes stay non-blocking (BLG-BE-185). `openapi.yaml` v3.61.0. |

### alerts_endpoints.md — v0.18 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-25, ST-26

| Change | Details |
|--------|---------|
| Updated endpoint: POST /alerts/evaluate (ST-26, v0.18) | The `daily_portfolio_summary` notification carries five numeric figures (open positions, unrealised P&L in GBP, change since the latest earlier snapshot within 7 days, near-stop and grace-ending counts) in its message, `context` and `values_compared`; no narrative text (BLG-BE-184). |
| Updated endpoint: POST /alerts/evaluate | The `grace_period_warning` message numbers the entry day as Day 1, as Positions ("{TICKER}: grace period ends tomorrow (day 9 of 10)." / "… ends today (day 10 of 10)."); `context` and `values_compared` gain `grace_day`. Firing rule unchanged (BLG-BE-183). |

### earnings_endpoints.md — v0.4.2 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-20

| Change | Details |
|--------|---------|
| Updated endpoint: GET /earnings/{ticker} | `data_status: "unavailable"` also covers a Yahoo session-token back-off: after two refused token lookups 60 s to 6 h apart, no lookup is sent for 24 hours (BLG-OPS-226). The response shape is unchanged. |

### openapi.yaml — v3.60.1 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-21

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | The OpenAPI `Position` schema now lists `stop_price_native` and `current_trailing_stop_native`, which the endpoint already returns and `position_endpoints.md` already documents (BLG-OPS-235). No change to the response. |

### trade_endpoints.md — v2.12.0 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-14, ST-16, ST-17

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trades/{trade_id}/debrief | The focus-area prompt labels each figure with its unit, the exit price as the sale price, the stop at exit as a stop level and the notes as the trader's own words (BLG-AI-41). `prompt_version` v1.2 → v1.3. Response schema unchanged. |
| Updated endpoint: POST /trades/{trade_id}/debrief | `summary_text` names a stop as hit only when the exit is at or below the stop × 1.02 (T = 2%, `metrics_definitions.md` §Debrief Stop-Hit Tolerance); otherwise it states the exit reason without naming the stop (BLG-BE-246). |
| Updated endpoint: GET /trades/{trade_id}/plan-vs-reality | `r_achieved` and `r_delta` use the debrief's plan choice and R basis (plan stop when the plan has one below entry and an R target), and the response gains `r_basis` and `r_stop` (BLG-BE-245). A plan stop of 0 no longer fails the endpoint. |

### ai_endpoints.md — v1.44 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-15, ST-18, ST-19

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/chat (ST-15, v1.43) | The model context gains the market regime (US: SPY vs its 200-day MA; UK: FTSE vs its 200-day MA; Risk-On, Risk-Off or Unknown) and labels each position's flag "market risk-off exit (strategy_rules.md §8.2): flagged / not flagged, as of the last risk-off run". Position prices and stops carry the market's own symbol ($ for US). `CHAT_PROMPT_VERSION` v1.4. MA with a 1–3 digit period (MA200) is a known non-ticker word. Response shape unchanged (BLG-AI-42). Row added with ST-18/ST-19: the ST-15 commit missed it. |
| Updated endpoint: POST /ai/daily-briefing (ST-15, v1.43) | Position prices and stops carry the market's own symbol; the regime lines come from the shared helper. `BRIEFING_PROMPT_VERSION` v1.5. Response shape unchanged. |
| Updated endpoints: POST /ai/journal-summary, POST /ai/daily-briefing, POST /ai/chat (ST-18/ST-19, v1.44) | The shared trading-change check follows ruling `ESC-EXEC-20261221-02` (A‴): the sentence-initial imperative needs the subject directly after the verb (or after up/back and a determiner), and takes "cut" only after perhaps/maybe; reported speech exempts only the trader, you, I or the notes/journal, up to ", so/but/therefore/yet/and"; "e.g.", "i.e.", "etc.", "vs.", "approx." and a single line break no longer end a sentence unless a capital letter follows. As clarified twice on 2026-12-21: form (6) keeps its 40-character reach with a narrow not-an-object exclusion; a bullet or numbered "Cut …" fails; "I" is not an exempt speaker. Some descriptive summaries that were withheld now pass, and some advisory text that passed is now withheld (BLG-AI-30, BLG-AI-31). Response shapes unchanged. |

---

## v9.19.0 (2026-12-10 — Release v9.19)

### trade_endpoints.md — v2.9.0 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-22, ST-23

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trades/{trade_id}/debrief | `summary_text` measures R achieved from the plan stop when the linked plan has a stop below entry and an R target, and names it ("measured from your planned stop of $868.00"); otherwise from `positions.initial_stop` as before (ruling DEL-20261215-02, BLG-BE-226). `prompt_version` v1.1 → v1.2. Response schema unchanged. |
| Updated endpoint: POST /trades/{trade_id}/debrief (ST-23) | The focus-area number check also accepts numbers the trade's own `entry_note`/`exit_note` marks with `$`, `£` or `%`, exactly as written with the same symbol (BLG-AI-35; ruling 2026-12-15). Calculated numbers still fail. Response schema unchanged. |

### position_endpoints.md — v2.26.0 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-21

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/{position_id}/exit | Optional `idempotency_key` (UUID): a repeat of a recorded request writes nothing and returns the first result with `already_recorded: true`. The trade row, position and cash are written in one locked transaction; a position changed mid-exit returns `409`. Stops the duplicate exit behind the INTC 2026-09-08 double row (BLG-BE-228). Numbered v2.26.0: EPIC-05's branch holds v2.25.0. |

### digest_endpoints.md — v0.9 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-36

| Change | Details |
|--------|---------|
| Clarified field: GET /digest/weekly | `alerts_dismissed_7d` is the count of alerts raised in the last 7 days that are now read (as computed since it shipped); an alert raised earlier and read this week is not counted. No response or computation change (BLG-SPEC-205). |

### alerts_endpoints.md — v0.16 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-32

| Change | Details |
|--------|---------|
| Updated endpoint: GET /notifications | `alert_type` gains `split_to_confirm` (`context` = `{position_id, ticker, ratio_label, effective_date}`), written once per newly detected stock split on an open position (BLG-BE-231). |
| Updated endpoint: GET /notifications/preferences | Six preference types; `split_to_confirm` defaults to `true` and is backfilled for already-seeded portfolios. |
| Updated endpoint: PATCH /notifications/preferences | Accepts the `split_to_confirm` key. |

### position_endpoints.md — v2.25.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-32

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/nightly-stop-update | `splits` gains `notices_caught_up`: notices written for splits already pending with no `split_to_confirm` notice (BLG-BE-231). |

### portfolio_endpoints.md — v2.15.1 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04

| Change | Details |
|--------|---------|
| Updated endpoint: POST /portfolio/position | The fetched-ATR no-stop `400` message is plain words with a next step and names the ATR period from `ATR_PERIOD_DAYS`; no rule reference (BLG-UX-14, BLG-UX-06). Status code and reject rule unchanged. |

### position_endpoints.md — v2.24.1 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/{position_id}/exit | The split-pending `409` message drops "(strategy_rules.md §9.1)" (BLG-UX-14). Wording only. |
| Updated endpoint: POST /positions/{position_id}/split-adjustment/confirm | The non-whole share count `400` message drops "(strategy_rules.md §9.1)" (BLG-UX-14). Wording only. |

## v9.18.0 (2026-11-19 — Release v9.18)

### digest_endpoints.md — v0.8 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-17

| Change | Details |
|--------|---------|
| New endpoint: POST /digest/events | Records one core-loop event (`weekly_digest_opened` or `due_today_action`) in the new `loop_events` table; `dry_run` writes nothing (BLG-FEAT-103). |
| Updated endpoint: GET /digest/weekly | Adds `loop`: this ISO week's signals, plans, entries, reflections and reviews counts, per `metrics_definitions.md` §Core Loop Metrics. `alerts_fired_7d` and `alerts_dismissed_7d` become integer \| null: `null` (was 0) when their query fails. |

### digest_endpoints.md — v0.7 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-16

| Change | Details |
|--------|---------|
| Updated endpoint: GET /digest/weekly | Adds `red_flags_7d`, the count of `red_flag_events` created in the last 7 × 24h, so the Weekly Digest can show and link the week's red flags (BLG-UX-12; Product Owner decision 2026-11-18). |

### digest_endpoints.md — v0.6 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-14

| Change | Details |
|--------|---------|
| Updated endpoint: GET /digest/weekly | Adds `journal_completion_rate_current`, `journal_completion_rate_7d_ago`, `closed_trades_total` and `closed_trades_total_7d_ago`; `compliance_score_current`/`_7d_ago` become deprecated aliases with the same values, because the figure is a journal completion rate, not a compliance score (BLG-SPEC-204). |

### trade_endpoints.md — v2.7.0 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-13

| Change | Details |
|--------|---------|
| Updated endpoint: GET /trades | Each trade gains server-computed `rules_followed` (`true \| false \| null`) and `rules_broken` (`string[]`), per `metrics_definitions.md` v1.36.0 §Rules Followed, so Trade History can filter by rules followed or broken (BLG-FE-320). Additive. |

### alerts_endpoints.md — v0.15 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-03

| Change | Details |
|--------|---------|
| Updated endpoint: GET /notifications | Each item gains derived `delivery_status` (`sent \| not_requested \| pending \| not_sent`) and `delivery_reason` (`telegram_not_configured \| delivery_failed \| null`), so the Feed can show when an alert was not sent (BLG-FE-318). Unconfigured Telegram is now stored as not delivered with `'Telegram not configured'`; `'email disabled'` becomes `'Telegram off for this alert type'`. |

### ai_endpoints.md — v1.42 (UPDATED)

**EPIC:** EPIC-07
**ST:** ST-39

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/daily-briefing | §13.2 parameter-change check (BLG-AI-29, ruling `ESC-EXEC-20261120-01`): a summary or action description suggesting changing stops, sizing or setups is regenerated once, then replaced by code-written text (action `type`/`ticker` kept); new `compliance_check_result` values `fail_regenerate:`, `pass_on_regenerate`, `fail_fallback:`; prompt v1.4. Response shape unchanged. |
| Updated endpoint: POST /ai/chat | Same check on `response`: regenerated once, then a fixed withheld message without `answer_id`; same result values; prompt v1.3. Response shape unchanged. |

### stop_trail_endpoint.md — v1.2.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-27

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/{position_id}/stop-trail | `409` while a stock split is pending (BLG-BE-223). The profit test, breakeven floor and `trail_r_terms` use the native entry, so US positions are no longer compared on a GBP entry (BLG-BE-229). Response shape unchanged. |

### position_endpoints.md — v2.23.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-27

| Change | Details |
|--------|---------|
| New endpoint: POST /positions/{position_id}/split-adjustment/confirm | Confirms a detected stock split (`strategy_rules.md` §9.1, `data_model.md` DS-42). Optional `shares` for a non-whole result. `409` when nothing is pending, `400` for a bad count (BLG-BE-223). |
| Updated endpoint: GET /positions | Each position gains `split_pending` (dialog figures, or `null`) and `split_adjustments` (confirmed splits); `risk_off_exit` is `false` while a split is pending. |
| Updated endpoint: POST /positions/{position_id}/exit | `409` while a split is pending. |
| Updated endpoint: POST /positions/nightly-stop-update | Detects splits first (`splits` summary); pending positions are skipped (`"split to confirm"`). |

### position_endpoints.md — v2.22.1 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-26

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/compliance | Stop distance is measured from the native entry (`native_entry_price()`), and a US risk is converted at the position's `fx_rate`, or the live rate when it is NULL, instead of a hard-coded 1.27 (BLG-BE-213). Before, a US position's GBP `entry_price` was compared with its native stops. Response shape unchanged; US flags can change. |

### settings_endpoints.md — v1.6.1 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-29

| Change | Details |
|--------|---------|
| Updated endpoint: GET /settings | A failed `settings_change_log` read logs a warning and returns the settings with `last_change: null` and `200`, instead of `500` (BLG-BE-181). Response shape unchanged. |

### reports_endpoints.md — v0.21 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-30

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/tax-year | `summary.estimated_unrealised_pnl` is the live sum of `get_positions_with_prices()` `pnl` (GBP), the `GET /positions` basis, instead of the nightly `positions.pnl` (BLG-SPEC-203); `null` if the live path fails. New `summary.unrealised_price_stale_count`. `unrealised_note` gains "Calculated live at current prices, on the same basis as the Positions page." |
| Updated endpoint: GET /reports/monthly-pnl | Same live `estimated_unrealised_pnl`, new top-level `unrealised_price_stale_count`. |
| Updated endpoint: GET /reports/daily-pnl | Same live `estimated_unrealised_pnl`, new top-level `unrealised_price_stale_count`. |

### earnings_endpoints.md — v0.4.1 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-33

| Change | Details |
|--------|---------|
| Updated endpoint: GET /earnings/{ticker} | New `data_status` (`ok \| unavailable`): `unavailable` for a failed lookup (error, throttled answer, no free lookup slot), `ok` when Yahoo answered, with or without an upcoming date (BLG-FE-294). Additive. Also fixed: the `Ticker.calendar` fallback now reads yfinance 1.7's dict shape (it never found a date before), so some equities now get a date from it. |
| Updated endpoint: GET /earnings/{ticker} | v0.4.1 (BLG-BE-235): an equity whose calendar fallback came back empty is cached 30 minutes, not 12 hours. No shape change. |

### watchlist_endpoints.md — v1.5.1 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-35

| Change | Details |
|--------|---------|
| Updated endpoint: GET /watchlist | `signal_status` for a UK row matches the signal ticker bare or with `.L`, same market only (BLG-BE-234, BLG-BE-236). No shape change. |

### position_endpoints.md — v2.24.0 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-33

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/{position_id}/gap-risk | `data` gains `data_status`, the earnings input's own; `unavailable` leaves `flagged` false and the page shows "Earnings: unknown" (BLG-FE-294). Not a new trigger. Additive. |


## v9.17.0 (2026-11-12 — Release v9.17)

### position_endpoints.md — v2.22.0 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-11

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/{position_id}/exit | A full exit now moves every `active` trade plan linked to the position to `closed` (best-effort, audit-logged), as `data_model.md` §Trade Plan Lifecycle requires (BLG-BE-211). A partial exit leaves the plan `active`. Request and response unchanged, so `openapi.yaml` is unchanged. Existing plans are closed by the DS-41 startup backfill. |

### position_endpoints.md — v2.21.0 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-09

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Gains read-only `stop_last_moved_date` (`YYYY-MM-DD` \| `null`) and `previous_stop` (native, 2 dp \| `null`): when a stop recompute last raised the stop, and the stop before that move (DS-40, BLG-BE-205). Written by both recompute paths. For the Dashboard Today list's Stops moved group. `openapi.yaml` 3.49.0. |
| Updated endpoint: POST /positions/nightly-stop-update | Writes `stop_last_moved_date` and `previous_stop` only when the stop it stores is above a stored stop; response shape unchanged (v2.21.0). |
| Updated endpoint: GET /positions/analyze | Writes the same two fields when its on-load recompute raises a stored stop, so a stop the 16:00 UTC snapshot raises is recorded (ruling 2026-11-13; v2.21.0). |

## v9.16.0 (2026-11-09 — Release v9.16)

### trade_plan_endpoints.md — v0.23 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trade-plans | Optional `pre_entry_validation_snapshot` object (`captured_at`, `advisory_status`, `checks`, `inputs`) documented; the route already accepted it. The Trade Plan form now sends it on save (`trade_plan.md` v1.22 §5e, BLG-FE-271). |
| Updated endpoint: PUT /trade-plans/{id} | Now stores `pre_entry_validation_snapshot` (JSONB), so an edited plan's snapshot is replaced; `null` or omitted leaves it unchanged. Writes the `pre_entry_override` event only when `pre_entry_override_acknowledged` changes from not-true to true. `openapi.yaml` 3.48.0. |

### position_endpoints.md — v2.20.1 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-17, ST-18

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | ST-17 (BLG-BE-176): `position_state` is decided against the same native entry `display_status` uses: `fill_price`, else `entry_price × fx_rate`, else `entry_price ×` the live rate when `fx_rate` is NULL (previously `UNKNOWN`). The badge had re-derived the entry from the response row, which is already native, multiplying a US entry by the FX rate twice. Values change for US rows only; no shape change (v2.20.0). |
| Updated endpoint: GET /positions/{position_id} | ST-17: a US row with a NULL `fx_rate` uses the live rate for its native entry and `position_state`; it returned `500` before (v2.20.0). |
| Updated endpoint: GET /positions/analyze | ST-18 (BLG-BE-177): writes `stop_frozen_reason = "atr_unavailable"` for a post-grace position whose stop is kept for lack of ATR even when no live price was fetched, and nothing else in that case (v2.20.1). |

### ai_endpoints.md — v1.41 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-20, ST-21

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/daily-briefing | ST-20 (BLG-AI-28; ruling `ESC-EXEC-20261110-01` (A)): check 3 treats PM, MA, ON and AM as non-tickers only in their usual usage (PM/AM after a clock time, MA after a number, period or determiner, ON after RISK); otherwise as tickers, caveated unless held, a context signal or in the context (v1.41). |
| Updated endpoint: POST /ai/chat | ST-20: the focus rule uses the same context rule, so "PM's stop was hit last week." with focus MU held and PM not held no longer gets the MU note (v1.41). |
| Updated endpoint: POST /ai/journal-summary | ST-21 (BLG-SPEC-195): the contract states the endpoint is Haiku-only; the stale "Override via `AI_MODEL` env var" sentence is removed. No behaviour change (v1.40). |

## v9.15.0 (2026-11-03 — Release v9.15)

### portfolio_endpoints.md — v2.15.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-01, ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: POST /portfolio/position | Optional `pre_entry_override_acknowledged` boolean. When `true`, one `pre_entry_override` red-flag event is written with `context.source: "trade_entry"`, as the Trade Plan path does, so the Red Flag Journal and the SI-05 digest count Trade Entry overrides (BLG-FE-244). A failed event write never fails the save. |
| Updated endpoint: POST /portfolio/position | The request `ticker` is trimmed and upper-cased before use, as `GET /market/atr/{ticker}` does, so the previewed stop equals the stored `initial_stop` (BLG-FE-222). |

### stop_trail_endpoint.md — v1.1.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-06

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/{position_id}/stop-trail | `atr_trail_stop` is the `strategy_rules.md` §7.2 stop from `calculate_trailing_stop` with the §11 multipliers and the breakeven floor, instead of `current_price − ATR × 2.0` (BLG-BE-173). It is not ratcheted against `current_stop`, so `trail_difference` stays signed. Response shape unchanged. |

### alerts_endpoints.md — v0.14 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-19

| Change | Details |
|--------|---------|
| Updated endpoint: POST /price-alerts | `threshold_price` is rounded to 4 dp (half away from zero, matching `NUMERIC(10,4)`) before the de-dup SELECT, the insert and the unique-violation fallback, so a 5+ dp resubmit returns the existing alert (200) instead of 500. A value that rounds to 0, or is not finite, returns 400. A fallback that finds no row returns a clear 500 message (BLG-BE-170). |

### reports_endpoints.md — v0.20 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-21

| Change | Details |
|--------|---------|
| Updated endpoint: POST /reports/monthly-pnl/narrative | When attempt 1 fails its output checks and the regeneration call raises, the code-written summary is stored and returned (`200`, `source: "fallback"`) with audit result `fail_fallback:model_call_failed`, instead of `503`. A first-call failure still returns `503`. No shape change; `openapi.yaml` 3.47.2 descriptions only (BLG-BE-172). |

### earnings_endpoints.md — v0.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-22

| Change | Details |
|--------|---------|
| Updated endpoint: GET /earnings/{ticker} | `next_earnings_date` from a timestamp is the America/New_York date; `days_until_earnings` counts from the US market date instead of the server date (BLG-BE-174, BLG-BE-204). No shape change. |

### position_endpoints.md — v2.19.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-22

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions/{position_id}/gap-risk | `avg_gap_pct`'s weekend set is every consecutive-session pair with a non-session day between them (NYSE calendar), including ordinary Friday-to-Monday gaps; the weekend statistic is used when the next session follows a non-session day; earnings timestamps are dated in America/New_York. No shape change (BLG-BE-174). |

### health_endpoints.md — v1.10 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-34

| Change | Details |
|--------|---------|
| Updated endpoint: POST /test/endpoints | Documentation only. The example shows the top-level `status` the handler returns, and `openapi.yaml` 3.47.3's `OkEndpointTest` drops the `data` envelope it had declared: `summary`, `results` and `timestamp` sit beside `status` (BLG-SPEC-194). No backend change. |

### openapi.yaml — v3.47.3 (reports_endpoints.md unchanged)

**EPIC:** EPIC-06
**ST:** ST-34

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/tax-year | Documentation only. `openapi.yaml` now declares `data.generated_at` and places `estimated_unrealised_pnl`/`unrealised_note` under `data.summary`, matching `reports_service.py` and `reports_endpoints.md` (BLG-SPEC-194). No backend or contract change. |

### signal_endpoints.md — v1.11 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-30, ST-32

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/rebalance-exit | Today's ranking is read from the momentum run's completion marker (`data_model.md` DS-39) instead of today's signal rows. No completed run today, including one that failed part way, still returns `503` with `screener_run_missing: true` (BLG-OPS-190). A completed run that ranked no tickers is now an empty ranking with `200` and §8.4 signals for eligible positions, instead of a false `503` (BLG-OPS-192). No shape change; `openapi.yaml` 3.47.4 descriptions only. |

## v9.14.0 (2026-10-29 — Release v9.14)

### market_endpoints.md — v0.4 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-03

| Change | Details |
|--------|---------|
| Updated endpoint: GET /market/status | Each index adds `regime_status` (`risk_on`, `risk_off` or `unknown`). When the index data is unavailable from every source, `price`, `ma200` and `is_risk_on` are `null` and `regime_status` is `unknown`, instead of a defaulted risk-on with price 0 (BLG-BE-193). |
| Updated endpoint: GET /market/regime | `data[].status` adds `unknown` for an unmeasured market (BLG-BE-193). |

### market_endpoints.md — v0.5 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04, ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: GET /market/status | Adds `fx_rate_source` (`live` / `last_known` / `constant`) and `fx_rate_as_of`; on a fetch failure `fx_rate` is the last good rate before the 1.27 constant (BLG-BE-194/BLG-BE-169). |

### portfolio_endpoints.md — v2.14.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04, ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: GET /portfolio | Adds `fx_rate_source` and `fx_rate_as_of` describing `live_fx_rate`, which falls back to the last good rate before the 1.27 constant (BLG-BE-194/BLG-BE-169). |

### position_endpoints.md — v2.18.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04, ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Each position adds `fx_rate_source` and `fx_rate_as_of` describing `live_fx_rate` (BLG-BE-194/BLG-BE-169). |

### position_endpoints.md — v2.19.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-07

| Change | Details |
|--------|---------|
| Updated endpoint: GET /positions | Each position adds `price_is_stale`: `true` when the live price fetch failed and the stored price is used, as on `GET /portfolio` (BLG-BE-168). |

### health_endpoints.md — v1.9 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-06

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health/detailed | `checks.yahooFinance` is `degraded` or `unhealthy`, with `details.reason`, when the FX rate or a regime index fell back; it adds `fx_rate_source`, `fx_rate_as_of`, `spy_regime_source` and `ftse_regime_source` to `details` (BLG-OPS-194). |

### portfolio_endpoints.md — v2.14.1 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-09

| Change | Details |
|--------|---------|
| Updated endpoint: POST /portfolio/size | For a US position `suggested_shares` is `RiskAmount × fx_rate_used / StopDistance` (`strategy_rules.md` v1.21 §4.1.3). It was `RiskAmount / (StopDistance × fx_rate_used)`, so US suggestions rise by a factor of FX². The examples are recomputed. No shape change (BLG-BE-190). |

### position_endpoints.md — v2.19.1 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-10

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/{position_id}/exit | Each service validation error returns its documented status with a `detail` string: `404` for a missing position or portfolio, `400` for a closed position, a non-positive price, negative or excess shares, or a US exit without `exit_fx_rate`. They were all `500` before (BLG-BE-188). |

### ai_endpoints.md — v1.33 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-41

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/check-daily-cost | Also checks the previous UTC day's final total against the threshold, before today's, so spend after the day's last scheduled run alerts for its own day. The 200 response gains `previous_day` (BLG-OPS-186). |

### ai_endpoints.md — v1.34–v1.37 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-15, ST-16, ST-17, ST-20

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/daily-briefing | Check 3 ignores 22 more indicator, earnings, macro and exchange acronyms (RSI, MACD, EPS, GDP, CPI, NB, …), which no longer get the outside-context caveat (ST-16, BLG-AI-21). Stop recalculation times are converted to UTC before formatting; a naive value is treated as UTC (ST-20, BLG-BE-165). |
| Updated endpoint: POST /ai/chat | A stop sentence naming any other ticker-like token is not attributed to the focus ticker and stays unattributed (ST-17, BLG-AI-22; ruling `ESC-EXEC-20261030-03`). Stop times converted to UTC as above (ST-20). |
| Updated endpoint: POST /ai/journal-summary | The language check also fails five advisory phrasing forms as `trading_change` (ST-15, BLG-AI-20; ruling `ESC-EXEC-20261030-02`). No response-shape change. |

### trade_endpoints.md — v2.6.2 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-19

| Change | Details |
|--------|---------|
| Updated endpoint: POST /trades/{trade_id}/debrief | Writes exactly one `claude_audit_log` row per request: a failed first output followed by a regeneration that raises now writes one `model_call_failed` row with the first attempt's tokens and cost, not two rows (BLG-BE-164). No response change. |

### ai_thesis_generation.md — v2.2.0 (UPDATED); gemini_thesis_generation.md (DELETED); trade_plan_endpoints.md — v0.21 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-22

| Change | Details |
|--------|---------|
| Removed endpoint: POST /trade-plans/{plan_id}/generate-thesis | Retired; the path now returns 404. Removed directly under `conventions.md` §14.1: no active consumer since "Improve with AI" moved to `POST /trade-plans/generate-plan` on 2026-05-25 (`f91a718a`); recorded in `deprecated_endpoint_sunset_tracker.md` §3a. `generate_setup_thesis()`, its prompt, its rate limit and its endpoint-test entry are removed; `openapi.yaml` v3.45.0 (BLG-BE-163). |
| Contract consolidation | `gemini_thesis_generation.md` (superseded since v4.2) is merged into `ai_thesis_generation.md` and deleted; `ai_thesis_generation.md` is the only thesis-generation contract and documents `POST /trade-plans/generate-plan`. |

### reports_endpoints.md — v0.19 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-24

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/monthly-pnl | Each month adds `by_exit_condition`: realised P&L and trade count for each `strategy_rules.md` §8 exit condition (`stop_loss`, `risk_off`, `manual`; `metrics_definitions.md` §Exit Condition Category), summing to the month's `realised_pnl_gbp` and `trade_count`. Omitted from every month when the breakdown fails or does not reconcile; the request still returns `200`. JSON only, CSV unchanged; `openapi.yaml` v3.46.0 (BLG-FEAT-99). |

## v9.13.0 (2026-10-16 — Release v9.13)

### position_endpoints.md — v2.16.1 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-02

| Change | Details |
|--------|---------|
| Updated endpoint: POST /positions/{position_id}/exit | Enforces the documented `exit_reason` list: an unlisted value, an empty string or a legacy snake-case spelling returns `400` before anything is written; omitted or `null` still means `Manual Exit` (BLG-SPEC-186). The list matches `data_model.md` DS-34's CHECK constraints. |

### signal_endpoints.md — v1.9 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-05

| Change | Details |
|--------|---------|
| Updated endpoint: POST /signals/rebalance-exit | Implements `strategy_rules.md` §8.4 (v1.17): the ranking is every ticker today's momentum signal run wrote, whatever its status; `risk_off_exit` positions and positions at their stop are skipped; with no run recorded today it creates nothing and returns 503 (BLG-GOV-391, BLG-OPS-190). |

### red_flag_journal.md — v1.1.0 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04

| Change | Details |
|--------|---------|
| Updated endpoint: GET /portfolio/red-flag-journal | Can now return `checklist_skipped` events, written when `POST /trade-plans` or `PUT /trade-plans/{id}` saves a non-empty, incomplete checklist; context `source`, `plan_id`, `unchecked_items`, `total_items` (BLG-BE-182). Response shape unchanged. |

### reports_endpoints.md — v0.18 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-09

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/monthly-pnl | A failure to read or write `monthly_pnl_snapshots` no longer fails the request: it returns `200` with realised P&L for every month and none of the four restatement fields, and logs the failure with `exc_info` (BLG-BE-156). Success shape unchanged. |

### position_endpoints.md — v2.17.0 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-10

| Change | Details |
|--------|---------|
| New endpoint: GET /positions/stop-freshness | Median and maximum age of `stop_calculated_at` across open positions, with the oldest stop's ticker and the never-recalculated count, for System Status (BLG-SPEC-188). Read-only. |

### portfolio_endpoints.md — v2.13.0 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-06

| Change | Details |
|--------|---------|
| Updated endpoint: POST /portfolio/position | A fetched (or fallback) ATR where `5 × ATR ≥ entry_price` is rejected with `400` before anything is stored: `strategy_rules.md` §5 gives no stop for the entry (BLG-BE-180; Strategy Rules & System Intent Owner ruling (A)). |

### settings_endpoints.md — v1.6.0 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-08

| Change | Details |
|--------|---------|
| Updated endpoint: POST /settings | Behavioural change: a body that sets `min_hold_days`, `atr_period`, `atr_multiplier_initial` or `atr_multiplier_trailing` to a non-null value returns `400` naming `strategy_rules.md` §11; nothing is written (was stored and ignored). Absent or `null` is a no-op (BLG-API-07). |
| Updated endpoint: PATCH /settings/{settings_id} | Same rule as `POST /settings`; a mixed body is rejected whole (BLG-API-07). |

### ai_endpoints.md — v1.32 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-28

| Change | Details |
|--------|---------|
| Updated endpoint: POST /ai/check-daily-cost | Response gains `status: "ok"`. A failed cost query now returns `503` with `status: "error"`, `error: "cost_query_failed"` and no totals (was a 200 reporting $0 spend), so the scheduler's step fails and sends a Telegram message (BLG-OPS-187). |

### health_endpoints.md — v1.8 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-29

| Change | Details |
|--------|---------|
| Updated endpoint: GET /health/detailed | Response gains `render_service_id` (Render's `RENDER_SERVICE_ID`, `null` off Render), so the staging smoke test can confirm the host behind `STAGING_API_URL` is the staging backend (BLG-OPS-189). |

### ops_endpoints.md — v1.4 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-31

| Change | Details |
|--------|---------|
| New endpoint: GET /ops/api-call-attribution | Market-data provider calls over the last day or week, grouped by the route or job that triggered them and by provider, with an estimated cost (every unit cost is 0.0 today) and the top 3 features; 503 if the query fails (BLG-OPS-19). |

### screener_api_contract.md — v1.6 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-32

| Change | Details |
|--------|---------|
| Updated endpoint: GET /screener/history | Each run gains `duration_seconds`, the run's time from start to persistence; `null` for runs before v9.13 (BLG-OPS-23). |

## v9.12.0 (2026-10-13 — Release v9.12)

### market_endpoints.md — v0.3 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-17

| Change | Details |
|--------|---------|
| New endpoint: GET /market/atr/{ticker} | Returns a ticker's 14-day ATR in native currency (or `null`), fetched as `POST /portfolio/position` fetches it, so Trade Entry can show the system stop, risk and suggested shares before save (BLG-BE-146). Read-only. |

## v9.11.0 (2026-10-09 — Release v9.11)

### reports_endpoints.md — v0.17 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-25

| Change | Details |
|--------|---------|
| New endpoint: GET /reports/monthly-pnl/narrative | Returns the stored AI summary of one tax year's Monthly P&L figures if it was written from the current figures; never calls the model (BLG-FEAT-59). |
| New endpoint: POST /reports/monthly-pnl/narrative | Returns the stored summary or generates one: output checks, regenerate once, code-written fallback, 10/min/IP rate limit, 40-call daily cap (429), fail-closed 503, `advisory: true`. §13 CONDITIONAL (BLG-FEAT-59). |

## v9.7.0 (2026-09-25 — Release v9.7)

### replay_endpoints.md — v1.0 (NEW)

**EPIC:** EPIC-01
**ST:** ST-01b

| Change | Details |
|--------|---------|
| New endpoint: POST /replay/run | Replays a date range or an explicit set of the user's own closed trades, independently, through the current strategy engine's stop/risk-off exit rules -- a deterministic, retrospective simulation (BLG-FEAT-74). Makes no Alpaca call, persists nothing. |

## v9.6.0 (2026-09-21 — Release v9.6)

### alerts_endpoints.md — v0.8 (UPDATED)

**EPIC:** EPIC-01
**ST:** ST-04

| Change | Details |
|--------|---------|
| Updated endpoint: POST /alerts/evaluate | Evaluates a new `reflection_reminder` step (closed trade, no saved reflection, ≥ 48 h; at most one per trade). Response gains `reflection_reminders` (BLG-FEAT-98). |
| Updated endpoint: GET /notifications/preferences | Now returns five preference types; `reflection_reminder` is backfilled for already-seeded portfolios and defaults to `email_enabled: false`. |
| Updated endpoint: PATCH /notifications/preferences | Accepts the `reflection_reminder` key (a preference type, not a rule type). |
| Updated endpoint: GET /notifications | `alert_type` gains `reflection_reminder`; `context` is `{trade_id, ticker, exit_date}` for that type. |

### reports_endpoints.md — v0.13 (UPDATED)

**EPIC:** EPIC-02
**ST:** ST-07, ST-08

| Change | Details |
|--------|---------|
| Updated endpoint: GET /reports/monthly-pnl | Per-month `data[]` objects gain `null_fee_trade_count` — count of that month's closed trades with `entry_fees` or `exit_fees` NULL in `trade_history` (BLG-FR-04). Audit signal only; does not change `realised_pnl_gbp`. |
| Updated endpoint: GET /reports/monthly-pnl | Per-month `data[]` objects gain `snapshotted`/`restated`/`snapshot_realised_pnl_gbp`/`restated_diff_gbp` — month-end immutable baseline + restatement diff, backed by new table `monthly_pnl_snapshots` (BLG-FR-05, `data_model.md` DS-20). |
| Updated endpoint: GET /reports/tax-year | `summary` gains `restated_month_count`/`restated_months_notice`, derived from the same snapshot table for months overlapping the tax year (BLG-FR-05). No separate tax-year snapshot. |

None of the above fields are added to either endpoint's `format=csv` export.

### strategy_benchmark_endpoints.md — v1.3 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-10

| Change | Details |
|--------|---------|
| Updated endpoint: GET /strategy/backtest-rule-change/runs | Gains `offset` query param for paging. A negative `limit` or `offset` now returns HTTP 400 `INVALID_PARAMS` instead of a 500 (BLG-BE-118). |

---

## v8.9.0 (2026-08-18 — Release v8.9)

### strategy_benchmark_endpoints.md — v1.2 (NEW)

**EPIC:** EPIC-02
**ST:** ST-07

| Change | Details |
|--------|---------|
| New endpoint: POST /strategy/backtest-rule-change/run | Runs a candidate `strategy_rules.md` parameter change against a bounded historical window (first 20 active `ticker_universe` tickers, trailing 4 years), entirely in-app, and compares it against the live rule set over the identical universe/window (BLG-FEAT-89). Persists the run for audit. |
| New endpoint: GET /strategy/backtest-rule-change/runs | Run history, most recent first (AC-03). |
| New endpoint: GET /strategy/backtest-rule-change/runs/{run_id} | Re-view a prior run's stored output without re-running (AC-03). |

## v8.5.0 (2026-08-10 — Release v8.5)

### screener_api_contract.md — v1.3 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-21

| Change | Details |
|--------|---------|
| New endpoint: GET /screener/regime-distribution | Returns the aggregate risk-on/risk-off market regime distribution over screener run history for a rolling 30d/60d/all window (BLG-FEAT-29). Sourced from `screener_runs.regime_us`/`regime_uk` (one row per run), not `screener_results` (one row per ticker). |

**Note (this entry, corrected by ST-26/EPIC-06/v8.8, BLG-SPEC-118):** this changelog had not been updated between `v7.8.0` and this entry — the `v7.9`–`v8.4` gap flagged here has since been backfilled below (`v8.2.0`, `v7.9.0`), based on a full re-derivation of every `docs/specs/api_contracts/*.md` Changelog table entry dated within that window, not just the products changelog's higher-level "Spec sections updated" column (which cites section references, not necessarily new-endpoint additions — cross-checking against the actual contract file text caught one false positive, `PATCH /watchlist/{entry_id}`, cited in `v7.9`'s product changelog row but confirmed pre-existing since `v5.3`).

## v8.2.0 (2026-08-05 — Release v8.2)

### reports_endpoints.md — v0.11 (NEW)

**EPIC:** EPIC-01
**ST:** ST-01

| Change | Details |
|--------|---------|
| New endpoint: GET /reports/reconciliation | P&L / tax record reconciliation report (BLG-FEAT-88) — compares the Tax Year report's system-computed realised P&L total against an independently re-derived export-side sum for the same tax year, and surfaces a pass/fail match indicator to the user. |

## v7.9.0 (2026-07-28 — Release v7.9)

### portfolio_endpoints.md — v2.5.0 (NEW)

**EPIC:** EPIC-02
**ST:** ST-02

| Change | Details |
|--------|---------|
| New endpoint: GET /portfolio/sector-regime-trend | Weekly-bucketed sector concentration + regime status trend (BLG-FEAT-67), backed by a new `sector_regime_history` table (going-forward capture only — no prior historical sector/regime data existed to aggregate). |

**Note (this entry):** the remaining 5 releases in the backfilled `v7.9`–`v8.4` window — `v7.10`, `v8.0`, `v8.1`, `v8.3`, `v8.4` — shipped no new endpoints (confirmed via a full scan of every contract file's own Changelog table for entries dated within each release's ship window; all changes in that period were field additions to existing endpoints, response-example corrections, or documentation backfill of already-shipped-but-undocumented routes — e.g. `v8.4`'s `GET /test/quick-health`/`POST /test/rate-limit-scenarios`, which `health_endpoints.md`'s own changelog states "both routes existed in `backend/routers/test.py` but were undocumented," not newly shipped). No entries added for those 5 releases — an empty release is not silently missing, it is confirmed empty.

## v7.8.0 (2026-07-27 — Release v7.8)

### changelog_endpoints.md — v1.0 (NEW)

**EPIC:** EPIC-01
**ST:** ST-01

| Change | Details |
|--------|---------|
| New endpoint: GET /changelog/latest | Returns the most recent release's version label and changes-shipped descriptions, parsed server-side from docs/product/changelog.md. Backs the in-app "What's New" panel (dashboard.md §6A). `data` is null if no parseable version section exists. |

### reports_endpoints.md — v0.10 (UPDATED)

**EPIC:** EPIC-05
**ST:** ST-05

| Change | Details |
|--------|---------|
| New query param: GET /reports/monthly-pnl?format=csv | Returns a CSV file download of the month rows (Year, Month, Realised P&L (GBP), Trades) instead of JSON — mirrors the existing GET /reports/tax-year?format=csv handler. Invalid format values return 400. |

### ai_endpoints.md — v1.8 (UPDATED)

**EPIC:** EPIC-06
**ST:** ST-06

| Change | Details |
|--------|---------|
| New endpoint: GET /ai/spend-trend | Returns Claude API spend for the last 6 release cycles, oldest to newest, bucketed by date windows parsed from docs/product/changelog.md version headings. Sourced from existing claude_audit_log data. |

## v6.1.0 (2026-06-23 — Release v6.1)

### portfolio_endpoints.md — v2.4.0 (UPDATED)

**EPIC:** EPIC-03
**ST:** ST-06

| Change | Details |
|--------|---------|
| New endpoint: GET /portfolio/sector-weights | Returns open-position sector breakdown by market value: sectors array (sector_name, position_count, exposure_pct), total_positions, concentration_alert (true when ≥40% in single sector). Positions without sector field grouped as "Unclassified". Silent graceful degradation on error. |

### trade_plan_endpoints.md — v0.5 (UPDATED)

**EPIC:** EPIC-04
**ST:** ST-08

| Change | Details |
|--------|---------|
| New endpoint: GET /trade-plans/setup-quality-score | Returns 0-100 setup quality score from closed trade history. Gate: returns gate_not_met=true when <20 closed trades. Score = clamp(win_rate×0.6 + max(avg_pnl_pct,0)×0.4, 0, 100). Response includes: score, matching_trades, win_rate, average_pnl_pct, score_explanation. |

**Sign-off:** Sprint Execution Engine (autonomous class) — 2026-06-23

---

## v2.9.0 (2026-04-23 — Release v2.9)

### alpaca_integration_contract.md — v1.0 (NEW)

**EPIC:** EPIC-01 (Arc 1 Specification Foundation)
**ST:** ST-02 (BLG-SPEC-22)

| Change | Details |
|--------|---------|
| New contract: Alpaca Markets API integration | External API contract for Alpaca Data API v2. Documents GET /v2/stocks/{symbol}/bars (OHLCV bars, DS-05) and GET /v1beta1/news (news headlines, DS-06). Includes rate limits, error codes, retry strategy, and explicit fallback strategy (Yahoo Finance for OHLCV; empty panel for news). US tickers only. API version pinned. |

**Sign-off:** Sprint Execution Engine (autonomous class) — 2026-04-23

---

### screener_api_contract.md — v1.0 (NEW)

**EPIC:** EPIC-01 (Arc 1 Specification Foundation)
**ST:** ST-03 (BLG-SPEC-23)

| Change | Details |
|--------|---------|
| New endpoint: GET /screener/results | Returns screener result records from the latest (or specified) completed screener run. Offset-based pagination. Filter by market. Results ordered by signal_score descending. |
| New endpoint: POST /screener/run | Triggers an async screener run. Returns run_id (UUID) immediately. Results retrievable via GET /screener/results?run_id={run_id}. Returns 409 if a run is already in progress. |

**Sign-off:** Sprint Execution Engine (autonomous class) — 2026-04-23

---

## v2.1.2 (2026-03-20 — Release v2.1)

### trade_endpoints.md — v2.1.0

**EPIC:** EPIC-05 (Financial Reporting Exports & Enhancements)
**ST:** ST-14

| Change | Details |
|--------|---------|
| New field: `fill_price` per trade | Actual fill price in native currency. `null` for trades entered before v2.1 (Fill Price capture not yet active). Source: `positions.fill_price`. |
| New field: `slippage_pct` per trade | Computed server-side: `(fill_price − entry_price) / entry_price * 100`. Negative = favourable (filled below market). Positive = unfavourable. `null` when `fill_price` is `null`. Rounded to 2dp. |
| New field: `avg_slippage_pct` (top-level) | Portfolio average slippage across all trades with `fill_price` recorded. `null` when no trades have `fill_price`. |
| Data model gate | `fill_price` was pre-existing in `data_model.md` v1.2 (`positions` table, nullable `DECIMAL(10,4)`). Gate cleared: Data Model & Domain Schema Owner + Head of Specs Team countersigned 2026-03-20. |

**Sign-off:** Data Model & Domain Schema Owner + Head of Specs Team (gate) — 2026-03-20

---


## v2.1.1 (2026-03-20 — Release v2.1)

### reports_endpoints.md — v0.3

**EPIC:** EPIC-05 (Financial Reporting Exports & Enhancements)
**ST:** ST-13

| Change | Details |
|--------|---------|
| New format: `GET /reports/tax-year?format=csv` | CSV download of tax-year P&L report. `Content-Type: text/csv`. `Content-Disposition: attachment; filename="tax-year-{year}-pnl.csv"`. |
| CSV structure | 5-row metadata block (Tax Year, Generated At, Total Realised P&L, Total Closed Trades, Win Rate %), blank row, 17-column trades table with human-readable headers. |
| Column headers | Trade ID, Ticker, Market, Entry Date, Exit Date, Holding Days, Entry Price (Native), Exit Price (Native), Entry FX Rate (GBP/USD), Exit FX Rate (GBP/USD), Shares, Total Cost (GBP), Exit Proceeds (GBP), Realised P&L (GBP), P&L %, Currency, Tags. |
| `format` validation tightened | Unknown `format` values now return `400 — "format must be one of: pdf, csv"`. Previously unspecified. |
| No schema migration | Pure format conversion of existing endpoint data. |

**Sign-off:** Head of Engineering (implementation) — 2026-03-20

---

## v2.1.0 (2026-03-20 — Release v2.1)

### alerts_endpoints.md — v0.1 (new file)

**EPIC:** EPIC-02 (Alerts & Notifications)
**ST:** ST-02
**ADR:** ADR-003 (FastAPI BackgroundTasks delivery architecture)

| Change | Details |
|--------|---------|
| New endpoint: `GET /alerts/rules` | List alert rules for portfolio. Seeds 4 defaults on first call. Returns array with `id`, `type`, `enabled`, `threshold_percent`. |
| New endpoint: `POST /alerts/rules` | Create alert rule (used to restore after deletion). Returns `400` if type already exists. |
| New endpoint: `PATCH /alerts/rules/{rule_id}` | Update rule `enabled` or `threshold_percent`. |
| New endpoint: `DELETE /alerts/rules/{rule_id}` | Delete alert rule. Standard DELETE envelope. |
| New endpoint: `POST /alerts/evaluate` | Evaluate all enabled rules against current portfolio state. Enqueues email delivery as FastAPI BackgroundTask. Returns `notifications_created`, `delivery_tasks_enqueued`, `redelivery_tasks_enqueued`. |
| New endpoint: `GET /notifications` | Notification feed, newest first. Page-based pagination (50/page). Returns `notifications[]`, `total`, `page`, `per_page`, `has_more`. |
| New endpoint: `PATCH /notifications/{id}` | Mark one notification as read. Idempotent. |
| New endpoint: `POST /notifications/mark-all-read` | Mark all unread as read. Returns `marked_read_count`. |
| New endpoint: `GET /notifications/preferences` | Per-type email preferences. Seeds defaults on first call. |
| New endpoint: `PATCH /notifications/preferences` | Update preferences for one or more alert types. Map body: `{ alert_type_key: { email_enabled: bool } }`. |
| Architecture | Delivery via FastAPI `BackgroundTasks` — no Redis/Celery. Retry: re-enqueue on next evaluation if `delivered = false` and `delivery_attempts < 3`. |

**Data model:** `data_model.md` v1.9 — 3 new tables: `alert_rules`, `notifications` (with delivery tracking), `notification_preferences`.

**Sign-off:** Head of Specs Team — 2026-03-20

---


## v2.0.0 (2026-03-17 — Release v2.0)

### reports_endpoints.md — v0.1 (new file)

**EPIC:** EPIC-02 (4.1b Tax-Year P&L)
**ST:** ST-03

| Change | Details |
|--------|---------|
| New endpoint: `GET /reports/tax-year` | Tax-year P&L statement for UK tax years. Attribution by `exit_date`. `year` query parameter = start year of UK tax year (e.g. `year=2025` = 6 Apr 2025 to 5 Apr 2026). |
| Response shape | Top-level: `tax_year_start`, `tax_year_end`, `tax_year_label`, `generated_at`. Summary: `total_realised_pnl`, `total_gross_profit`, `total_gross_loss`, `win_count`, `loss_count`, `win_rate`, `estimated_unrealised_pnl`, `unrealised_note`. Trades array: full per-trade breakdown including FX rates, GBP costs/proceeds, tags. |
| Validation | Future year returns 400. Absent or non-integer `year` returns 400. Empty tax year returns 200 with zero summary and empty trades array. |
| Scope | UK-based accounts only (6 April to 5 April boundary). Not a substitute for qualified tax advice. |

**Sign-off:** Head of Specs Team + Financial Reporting & Records Owner — 2026-03-17

---

## Purpose

This document is the running changelog for all API contract versions. It must be updated alongside every contract version bump.

**Maintenance obligation:** Whenever an `*_endpoints.md` contract file is incremented (major or minor version), a corresponding entry must be added here. This document is the single place to trace what changed between API versions.

---

## v1.9.0 (2026-03-05 — Release v1.8)

### analytics_endpoints.md — v1.9.0

**EPIC:** EPIC-06 (Release v1.7) — Spec Debt
**ST:** ST-06 (v1.7)

| Change | Details |
|--------|---------|
| Added `sharpe_ratio_trade_method` as 14th validated metric | `POST /validate/calculations` now validates 14 metrics total. `sharpe_ratio_trade_method` is severity `critical`. The method field on the Sharpe result distinguishes `portfolio`, `trade`, or `insufficient_data` calculation paths. |
| Total metric count | `summary.total: 14` (was 13). Severity distribution: critical: 4, high: 3, medium: 6, low: 1. |

### portfolio_endpoints.md — v1.9.0

**EPIC:** EPIC-06 (Release v1.7) — Spec Debt
**ST:** ST-07 (v1.7)

| Change | Details |
|--------|---------|
| Spec corrected to match live API | Position summary objects in `GET /portfolio` confirmed to include: `current_value`, `current_stop`, `pnl_pct`, `fx_rate`, `live_fx_rate`. Field `pnl_pct` is the canonical field name for position P&L percentage (not `pnl_percent` — that appears in trade history only for backward compatibility). |

### trade_endpoints.md — v1.9.0

**EPIC:** EPIC-06 (Release v1.7) — Spec Debt
**ST:** ST-08 (v1.7)

| Change | Details |
|--------|---------|
| Added `holding_days` to changelog | `GET /trades` trade objects include `holding_days` (integer, calendar days from `entry_date` to `exit_date` inclusive). Field was present in the implementation and added to the spec changelog. |

---

## v1.9.0 — settings_endpoints.md (2026-03-05 — Release v1.8)

**EPIC:** EPIC-03 (Release v1.8) — API & Spec Debt
**ST:** ST-09 (v1.8)

| Change | Details |
|--------|---------|
| Replaced `PUT /settings` with `PATCH /settings/{settings_id}` and `POST /settings` | The live backend implementation uses `PATCH /settings/{settings_id}` for updating an existing settings record and `POST /settings` for creating a new one. The spec previously documented `PUT /settings` which was never the live behaviour. ESC-20260304-01 option (a) — spec updated to follow implementation. |
| Added lifecycle header | `settings_endpoints.md` now has a canonical lifecycle header. Version incremented to 1.1.0. |

---

## v1.8.1 (prior to Release v1.8)

### openapi.yaml — v1.8.1

**EPIC:** BLG-TECH-02 (pre-v1.8 technical debt)

| Change | Details |
|--------|---------|
| Added severity model to ValidationResponse | Each `POST /validate/calculations` result now includes a `severity` field (critical \| high \| medium \| low). Summary includes `by_severity` breakdown. |

---

## v1.8.0 (Release v1.7 — prior history)

### settings_endpoints.md — v1.8.0 (approximate)

| Change | Details |
|--------|---------|
| Added `default_risk_percent` field | `GET /settings` response includes `default_risk_percent` (float, > 0, ≤ 100). Used to pre-populate the Position Sizing Calculator widget. Default: `1.00`. |

---

## Maintenance Notes

- This changelog covers contract versions from v1.8.0 onward. Earlier history was not captured in this document.
- For pre-v1.8.0 changes, refer to individual `*_endpoints.md` file history.
- All future API contract version bumps must include an entry here before the PR is merged.

---

## Change Log (this document)

| Version | Date | Change |
|---------|------|--------|
| 1.0.0 | 2026-03-05 | Initial version. Backfilled v1.9.0 changes from EPIC-06 (v1.7) and EPIC-03 (v1.8). ST-12, S2-08. |
