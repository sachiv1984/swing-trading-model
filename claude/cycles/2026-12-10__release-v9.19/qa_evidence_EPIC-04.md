Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-14

# QA Evidence — EPIC-04: Data Retention, Discoverability and Production Operations

**EPIC:** EPIC-04 — Data Retention, Discoverability and Production Operations
**Cycle:** 2026-12-10__release-v9.19
**Sprint goal:** Ship Site Structure & Usability Phase 4 stages 3–4 (one product name with an in-app "How this works" view and data note, plain-language copy and an error-message standard, WCAG 2.2 AA fixes and checks, a route-split bundle within the performance budget, and a price/FX split of US trade P&L), and fix the v9.18 debrief, chat and trade-data defects so AI output and trade history are correct.
**Test scenarios used:** pending EPIC consolidation

## Story Evidence

### Confirm the v9.18 tables exist on production after deploy (ST-30, BLG-OPS-224)

**Production read (Human-Delegation, done before execution opened):** on **2026-12-10**, after `plan release v9.19` (PR #2317) sealed, the user (Infrastructure & Operations Owner) ran read-only queries on **production** and shared the output in session:

- `position_split_adjustments` (DS-42, `data_model.md` §DS-42): all 9 DS-42 columns present with matching types; indexes `position_split_adjustments_pkey`, `position_split_adjustments_position_id_effective_date_key` (DS-42's `UNIQUE (position_id, effective_date)`) and `idx_position_split_adjustments_position_id`.
- `loop_events` (DS-43, `data_model.md` §DS-43): **absent** at the first query. The user then **ran the DS-43 Up Migration on production** and re-checked: `loop_events_pkey` (`id`) and `idx_loop_events_type_created` (`event_type, created_at`) present, covering all 3 DS-43 columns.

**Result:** both v9.18 tables exist on production with their DS-42/DS-43 columns. v9.18's DS-43 production migration step (ST-17's Human-Delegation at deploy) is done, run by the user on 2026-12-10. The closed v9.18 cycle's `delegation_log.md` is not edited (restated AC). `BLG-OPS-224` is bannered ✅ COMPLETE in the ST-30 commit, under the plan-authorised named-file rule (`execution_prompt.md` §7 case (b); sealed `stage4_backlog_slice.md#ST-30` AC 2).

**Evidence form:** the user's in-session output (2026-12-10); recorded the same day in the engine's session memory and transcribed here on 2026-12-14. No query was run by the engine: the execution environment reaches only staging.
