**Owner:** AI Compliance & Governance Officer; Head of Specs Team
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2026-12-31 (post-ship closure `2026-12-29__release-v9.22` STEP 12.7 — 5 v9.22 Register rows opened); prior — 2026-12-15 (created — ST-25, EPIC-03, v9.19, BLG-GOV-431)

# Real AI Output Review After Release

## Why This Review Exists

Four of the six items filed during v9.18 EPIC-07 (`BLG-BE-226`, `BLG-BE-227`, `BLG-AI-35`, `BLG-AI-36`) were visible in the first real post-trade debriefs produced after `BLG-BE-152` reached production on 2026-10-12 (v9.11 ST-01, PR #1968, commit `8ef4c07b`). `BLG-GOV-378` asked for a sample review then. But debriefs are generated only on demand, none was generated for five weeks, and no closure step asked anyone to look at real output. The faults were found on 2026-11-20, 39 days after release, by the v9.18 ST-40 sample review.

Post-ship closure STEP 12.7 (`claude/system/post_ship_closure.md` v2.52) now opens a review for every such change and keeps it open until it is done. This document holds the procedure, the feature-to-review table, a worked example and the register of reviews.

## Which Changes Need a Review

A shipped story needs a review of the AI feature it touches when it changes any of these:
- an AI prompt (template, system prompt, prompt version);
- an AI output check (a number check, a §13.2 parameter-change check, a withhold or fallback rule);
- the inputs the feature receives (a field added, removed, renamed or derived differently, such as a new R basis).

There is one review per AI feature per release, however many stories touched it.

## How the Review Runs

1. **Due date.** 14 days after the release reaches production (the user as Head of Specs Team, 2026-12-15).
2. **Sample.** 5–10 real production outputs of the feature, produced after the release, read through the read-only production access. Where fewer than 5 occur on their own (the post-trade debrief, the monthly P&L narrative and the journal summary are produced on demand), the AI Compliance & Governance Officer generates the rest in production. Post-ship closure lists this as an outstanding action in `closure_record.md`.
3. **Review against.** The feature's §13 review in `claude/strategy/strategy_rules.md` §13.5 (its binding conditions, table below), and §13.2 for AI text describing the user's data. For each output, check:
   - every number comes from the inputs and is compared on the same basis as the figure it sits beside;
   - nothing suggests changing a stop, the sizing or a setup (§13.2);
   - the output was shown, not withheld or replaced by a check, and a withheld output was withheld for a real fault.
4. **Record.** Write `docs/ops/ai_output_review_<release>.md`. It lists the feature and its §13 review, the outputs read (ids and dates), each finding with the backlog item filed for it, and the AI Compliance & Governance Officer's sign-off. Then mark the register row Done with that path.
5. **Missed review.** A row past its due date with no record is a missed review. Every post-ship closure that finds one records it as a carried action: the closure is `Closed_with_actions`, with a `lessons_learnt_closure.md` Carry-Forward row. It also files or confirms one `BLG-AI-*` item naming the feature and the due date. It is never dropped.

### Feature and the §13 Review It Answers To

| AI feature | §13 review it answers to (`strategy_rules.md` §13.5) |
|------------|------------------------------------------------------|
| Daily briefing and chat (`POST /ai/daily-briefing`, `POST /ai/chat`) | BLG-FEAT-50/51 review (v6.2); §13.2 |
| Post-trade debrief (`POST /trades/{trade_id}/debrief`) | ST-06 review (v8.9, conditional), including Condition 2 (numbers taken directly from the data passed in); §13.2 |
| Monthly P&L narrative (`POST /reports/monthly-pnl/narrative`) | ST-25 / BLG-FEAT-59 review (v9.11, conditional); §13.2 |
| Journal summary (`POST /ai/journal-summary`) | ST-28 journal summary re-read (v9.15); §13.2 |
| AI trade-plan generation (`POST /trade-plans/generate-plan`) | `ai_thesis_generation.md` §13 compliance note |

A feature with no row in §13.5 has no review to answer to. Its §13 review must be raised before the sample review can sign off.

## Worked Example: The Post-Trade Debrief After v9.11

1. **The change.** `BLG-BE-152` (v9.11 ST-01) gave the debrief new derived inputs: R achieved, the trailing stop at exit and entry slippage. The inputs changed, so a review is needed.
2. **Opened.** v9.11's post-ship closure (cycle `2026-10-08__release-v9.11`) adds a register row: the post-trade debrief, the ST-06 §13 review and §13.2, due 2026-10-26 (2026-10-12 + 14 days).
3. **Sample.** No debrief was generated after release, so the AI Compliance & Governance Officer generates 5–10 in production for recent closed trades, including the plan-linked ones (MU, SNDK, INTC, DELL, WDC).
4. **Finding.** MU (exit 2026-09-30) shows "+0.59R against a 2.2R target":
   - Entry was $926.80 and exit $1,058.60, a gain of $131.80 a share.
   - The 0.59R is measured from the position's 5×ATR initial stop of $702.85 ($131.80 / $223.95 = 0.59).
   - The 2.2R target is measured from the plan's stop of $868.00, on which MU made $131.80 / $58.80 = +2.24R. The target was met.
   - The number is in the inputs, but it is compared on a different basis from the target beside it. That fails Condition 2 of the ST-06 review read with §13.2 (the AI-text sentence naming the post-trade debrief). The AI focus sentence then repeats the wrong comparison.
   - Filed as `BLG-BE-226`; fixed in v9.19 ST-22.
5. **The same sample** shows SNDK and INTC understated the same way. It also shows the focus sentence missing on every trade that went to plan (`BLG-AI-35`), a stop at exit above a manual exit price (`BLG-BE-227`), and a gap through the stop described as if the unmoved stop caused the loss (`BLG-AI-36`).
6. **Outcome.** All four are found by 2026-10-26 instead of 2026-11-20. Had no one generated the sample, the first post-ship closure after 2026-10-26 would have found the Open row past due, recorded a carried action and filed a `BLG-AI-*` item, and every later closure would do the same until the review was done.

## Register

Post-ship closure STEP 12.7 adds a row per AI feature changed in the release and marks it Done when its record exists. The first rows are expected at v9.19's closure: the post-trade debrief (ST-22 R basis and prompt v1.2, ST-23 number check) and the Dashboard briefing card's chat (ST-24, which now reaches the model).

| Release | AI feature | Stories | §13 review | Due | Status | Record |
|---------|------------|---------|------------|-----|--------|--------|
| v9.19 (shipped 2026-12-17) | Post-trade debrief (`POST /trades/{trade_id}/debrief`) | ST-22 (R basis, prompt v1.2), ST-23 (number check) | ST-06 review (v8.9, conditional), including Condition 2; §13.2 | 2026-12-31 | Done | `docs/ops/ai_output_boundary_sample_audit_20261223.md` (11 production debriefs read; accepted as this review's record by the user, as AI Compliance & Governance Officer, 2026-12-29) |
| v9.19 (shipped 2026-12-17) | Daily briefing and chat (`POST /ai/daily-briefing`, `POST /ai/chat`) | ST-24 (briefing card's chat context now reaches the model) | BLG-FEAT-50/51 review (v6.2); §13.2 | 2026-12-31 | Done | `docs/ops/ai_output_boundary_sample_audit_20261223.md` (1 briefing, 2 chat answers), with the 5 chat answers in `docs/ops/ai_output_review_v9.20.md`; accepted as this review's record by the user, as AI Compliance & Governance Officer, 2026-12-29 |
| v9.20 (shipped 2026-12-22) | Post-trade debrief (`POST /trades/{trade_id}/debrief`) | ST-14 (prompt v1.3, labelled numbers), ST-17 (stop-hit wording in the summary) | ST-06 review (v8.9, conditional), including Condition 2; §13.2 | 2027-01-05 | Done | `docs/ops/ai_output_boundary_sample_audit_20261223.md` (11 production debriefs read, 4 of them at prompt v1.3; accepted as this review's record by the user, as AI Compliance & Governance Officer, 2026-12-29) |
| v9.20 (shipped 2026-12-22) | Daily briefing and chat (`POST /ai/chat`) | ST-15 (market regime and labelled risk-off flag in the chat context) | BLG-FEAT-50/51 review (v6.2); §13.2 | 2027-01-05 | Done | `docs/ops/ai_output_review_v9.20.md` (5 production answers, 2026-12-22; observation filed as `BLG-AI-46`) |
| v9.20 (shipped 2026-12-22) | Journal summary (`POST /ai/journal-summary`) | ST-18, ST-19 (output check: form (6) nouns, reported speech, past-tense "cut", sentence ends) | ST-28 journal summary re-read (v9.15); §13.2 | 2027-01-05 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production) |
| v9.21 (shipped 2026-12-29) | Post-trade debrief (`POST /trades/{trade_id}/debrief`) | ST-32–ST-35 (prompt v1.4, number words, stop blame), ST-44 (only the trade's own flags), `BLG-AI-49` | ST-06 review (v8.9, conditional), including Condition 2; §13.2 | 2027-01-12 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production; the 11 v1.4 sentences of 2026-12-24 in `docs/ops/debrief_numeric_check_failures_20261215.md` may count) |
| v9.21 (shipped 2026-12-29) | Daily briefing and chat (`POST /ai/daily-briefing`, `POST /ai/chat`) | ST-08, ST-39–ST-41 (app-written notes, shared §13.2 check, withheld copy), `BLG-AI-50`, `BLG-BE-252` | BLG-FEAT-50/51 review (v6.2); §13.2 | 2027-01-12 | Open | — (1 briefing and 2 chat answers of 2026-12-24 in the sample audit may count) |
| v9.21 (shipped 2026-12-29) | Monthly P&L narrative (`POST /reports/monthly-pnl/narrative`) | ST-39 (shared §13.2 check), ST-47 (refuses when the restatement status is unknown) | ST-25 / BLG-FEAT-59 review (v9.11, conditional); §13.2 | 2027-01-12 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production; no narrative had been stored on production at 2026-12-23) |
| v9.21 (shipped 2026-12-29) | Journal summary (`POST /ai/journal-summary`) | ST-39 (shared §13.2 check), `BLG-AI-48`, `BLG-FE-376` | ST-28 journal summary re-read (v9.15); §13.2 | 2027-01-12 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production; one sample can answer this row and the v9.20 row) |
| v9.21 (shipped 2026-12-29) | AI trade-plan generation (`POST /trade-plans/generate-plan`) | `BLG-BE-256` (hotfix PR #2514: enforced format, unknown prices and regime stated) | `ai_thesis_generation.md` §13 compliance note | 2027-01-12 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production) |
| v9.22 (shipped 2026-12-31) | Post-trade debrief (`POST /trades/{trade_id}/debrief`) | ST-77 (shared trading-change check rebuilt; prompt unchanged) | ST-06 review (v8.9, conditional), including Condition 2; §13.2 | 2027-01-14 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production (`BLG-AI-57`)) |
| v9.22 (shipped 2026-12-31) | Daily briefing and chat (`POST /ai/daily-briefing`, `POST /ai/chat`) | ST-77, ST-78 (chat v1.5), ST-79 (chat v1.6, briefing v1.6) | BLG-FEAT-50/51 review (v6.2); §13.2 | 2027-01-14 | Open | — (production answers already recorded in `qa_evidence_EPIC-06.md` may count; `BLG-AI-57`) |
| v9.22 (shipped 2026-12-31) | Monthly P&L narrative (`POST /reports/monthly-pnl/narrative`) | ST-77, ST-80 (v1.1) | ST-25 / BLG-FEAT-59 review (v9.11, conditional); §13.2 | 2027-01-14 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production (`BLG-AI-57`)) |
| v9.22 (shipped 2026-12-31) | Journal summary (`POST /ai/journal-summary`) | ST-77 (shared check; prompt unchanged) | ST-28 journal summary re-read (v9.15); §13.2 | 2027-01-14 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production (`BLG-AI-57`); one sample can answer the v9.20 and v9.21 rows too) |
| v9.22 (shipped 2026-12-31) | AI trade-plan generation (`POST /trade-plans/generate-plan`) | ST-81, ST-82 (v3.3, output check on the entry, stop and strategy changes) | ST-82 §13 review of 2026-12-30 (conditional, 8 conditions); §13.2 | 2027-01-14 | Open | — (fewer than 5 occur on their own: AI Compliance & Governance Officer to generate the rest in production (`BLG-AI-57`)) |

## Changelog

| Version | Date | Change |
|---------|------|--------|
| 1.0 | 2026-12-15 | Created (ST-25, EPIC-03, v9.19, BLG-GOV-431): procedure, feature-to-review table, worked example (v9.11 debrief, MU), empty register. Rulings by the user (Head of Specs Team; AI Compliance & Governance Officer), 2026-12-15. |
