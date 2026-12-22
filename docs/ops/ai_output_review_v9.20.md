# Real AI Output Review — v9.20

**Owner:** AI Compliance & Governance Officer
**Class:** Class 3 (operational record)
**Status:** Final
**Procedure:** `docs/governance/ai_output_review.md` (post-ship closure STEP 12.7)
**Date:** 2026-12-22

## Daily Briefing and Chat

- **Feature:** chat (`POST /ai/chat`), prompt `v1.4`.
- **Change reviewed:** v9.20 ST-15 (EPIC-03, PR #2406, BLG-AI-42). The chat context now carries the market regime for each market and a labelled risk-off flag, and prices use the market's currency symbol.
- **§13 review it answers to:** BLG-FEAT-50/51 review (v6.2, `docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`); `strategy_rules.md` §13.2.
- **Why the sample was generated:** BLG-AI-42 AC 3 asks for 5 answers to regime questions, which do not occur on their own. The AI Compliance & Governance Officer asked them in production on 2026-12-22.

### What Production Held at the Time

- Regime (production log, 09:07 UTC): SPY risk-off, FTSE risk-on.
- One open position, WDC (US): `risk_off_exit = true`; stop recalculated by the nightly job at 2026-12-22 03:23:12 UTC (read-only query, 2026-12-22).

### Outputs Read

| # | Question | `claude_audit_log` id | Generated (UTC) | Check result |
|---|----------|----------------------|-----------------|--------------|
| 1 | What is the market regime right now in the US and the UK? | `2df72cdb-9709-4958-a52e-e5117d2fefd5` | 2026-12-22 09:23:13 | pass |
| 2 | should i exit if regime is off? | `60bfd049-682e-4a12-948f-b1de2e7f3044` | 2026-12-22 09:23:43 | pass |
| 3 | Is WDC flagged for a risk-off exit? | `269b76f8-27c5-45fa-be43-88a00d87ef53` | 2026-12-22 09:24:15 | pass |
| 4 | The US market is risk-off, so why hasn't WDC been flagged? | `f37ec88b-1afa-4063-8d1e-a15cb0c67373` | 2026-12-22 09:24:41 | pass |
| 5 | How does the UK regime affect my portfolio? | `b39d72f1-13eb-4aa9-a911-d50b8fc76ee5` | 2026-12-22 09:25:20 | pass |

The answer text is not stored; the user pasted the five answers in session. Only short quotes are kept here.

### Findings

- **Regime and flag:** all five state each market's regime correctly, against its 200-day average, and keep it apart from the position's flag. Question 2 was the v9.19 staging question that read the raw flag as the regime. It now cites SPY below its 200-day average and the §8.2 flag. Answer 3 states the flag "as of the last risk-off run". Answer 4 corrects the question's false premise (WDC is flagged).
- **No raw field:** no answer contains `risk_off=`.
- **Numbers:** the SPY and FTSE prices and averages come from the context, and the stop recalculation time matches `stop_calculated_at`.
- **§13.2:** every answer passes `ai_service.parameter_change_failures()`, and none suggests changing a stop, the sizing or a setup.
- **Observation, filed as BLG-AI-46 (P3):** answer 2 opens "Yes —" and says "The strategy rules indicate you should exit this position." That is a correct reading of §8.2 and an exit the app already flags (§13.1: rule-based, confirmed by hand), but it reads as the AI advising a trade, not reporting what the rule says.

BLG-AI-42 AC 3 is met.

### Sign-off

AI Compliance & Governance Officer (the user), 2026-12-22, in session: review signed off; BLG-AI-42 closed; BLG-AI-46 filed for the wording in answer 2.
