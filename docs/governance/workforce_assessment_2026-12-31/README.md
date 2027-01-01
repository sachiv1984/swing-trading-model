**Owner:** Director of HR
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (tracking moved into scripts); prior — 2026-12-31 (created at the user's request)

# AI Workforce Assessment: Executive Summary

## Main Conclusion

You do not have 23 agents. You have **one capable agent playing 23 roles**, which often checks its own work. The biggest gains will come from separating the checker from the builder, and from measuring whether quality improves. Rewriting 23 prompts would do little.

## Most Significant Weaknesses

1. **Self-certified quality.** From v9.19 to v9.22, 13 of 28 EPIC quality sign-offs were written without a separate agent. v9.22 used one for all eight, but five of those sign-offs were written before the review ran.
2. **Reviews that almost never refuse.** Since October the Product Owner review requested changes on 0 of 79 pull requests, and the quality review on 7 of 83.
3. **No measure of real quality.** The escaped-defect tracker stopped after one entry, for v9.5.
4. **Safety jobs that fail quietly.** Two monitoring checks were broken in December before anyone noticed. One of them checks your stops after a deploy.
5. **Repeated money errors.** Pounds, dollars and pence were confused in v8.9, v9.17 and v9.22. The Financial Reporting role, which should catch this, has almost no recorded involvement, and its two main specifications do not exist.
6. **Roles that no longer fit.** The Base44 role's job has gone. Nobody is chartered to build the frontend or backend. Three quality roles overlap.
7. **You fill the gaps.** Nearly all of the 86 delegations since October came to you. About 52 were dashboard, account or database actions.

## Highest-Priority Recommendations

| Order | Change | Why first |
|-------|--------|-----------|
| 1 | Refuse any quality sign-off without a separate reviewer's ID (W1) | Everything else relies on honest checks |
| 2 | Make any "before merge" finding an automatic "Changes Requested" (W6) | Small edit, immediate effect |
| 3 | Watch scheduled jobs daily, and run every new job once for real (W11) | Protects live trading checks |
| 4 | Build 16 test scenarios from past faults and record a baseline (W5) | Shows whether later changes work |
| 5 | Set up a few separate checkers, including one for money and trading rules (W2) | Targets the repeated faults |

The full order is in `04_roadmap_and_monitoring.md`.

## Resources Needed

- **No new model, and no large increase in agents.** About five checkers and one scheduled job.
- A few scripts, agent definition files and shorter charters.
- A small API budget for testing the app's AI output.
- Your approval for each change to prompts, charters, tools or workflows.

Separate reviewers use more tokens. I cannot estimate the cost, because usage is not recorded by role.

## Decisions for You

1. **Approve W1 and W6 before v9.23 pull requests open?** I recommend yes. Otherwise v9.23, with 108 items, runs under the current rules.
2. **Replace the Base44 role, merge the two QA roles and fold in the Facilitator?** I recommend yes. The team charter's retirement procedure applies.
3. **Give agents read-only Render access, and an approved migration workflow?** I recommend yes to both. You would still approve every production change.
4. **What is the most accepted P2 defects a release may close with?** Recent releases closed with 4 to 13.

## What This Assessment Did Not Cover

- **No agents were interviewed or tested.** Scores are judgements from records, not test results. The first benchmark run should correct them.
- **I am part of the workforce I assessed.** The same model did this review. My section on the Director of HR is the least reliable.
- **Transcripts start on 2026-12-10.** Earlier findings come from written records only.
- **Role activity counts are approximate.** Role names vary and sign-off lines were matched by script.
- **Not opened:** Render, Supabase, billing, GitHub branch protection and the `.env` file. Some long documents were read in part.
- **Effect on trading results was not assessed.**

## Access and Information That Would Improve the Next Review

| Needed | Used for |
|--------|----------|
| Approval to run separate agents on the test scenarios | Real capability scores |
| Read-only Render access | Checking job and deploy claims |
| Monthly Claude and GitHub usage figures | Cost of each role and review |
| Your list of faults you found yourself since v9.5 | Escaped-defect history |
| Branch protection settings | Checking what merges are technically blocked |

## How Progress Is Tracked

This folder is a dated record and is not updated. Progress is worked out from the system:

| What | Where |
|------|-------|
| Current figures and missed targets | `python3 scripts/workforce_scorecard.py`; shown at session start and in a GitHub issue while a target is missed |
| Failed, missed or untried scheduled jobs | `scripts/check_scheduled_jobs.py`, daily, by Telegram and a GitHub issue |
| Work not done yet | `BLG-OPS-256`, `BLG-AI-58`, `BLG-SPEC-256`, `BLG-SPEC-257` in the backlog |

The assessment itself changed no agent or prompt. The changes were made afterwards, on 2026-12-31, when the user asked for them.
