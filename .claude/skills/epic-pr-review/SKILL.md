---
name: epic-pr-review
description: Review an EPIC pull request with two separate agents, Director of Quality and Product Owner, and post both reviews as one comment on the PR. Use as soon as an EPIC's pull request is opened at the end of `run sprint` (the check-epic-pr-review hook asks for it), or when the user says "review the PR", "run the PO and DoQ review", or "epic PR review". Optional argument - the PR number. Never merges.
---

# EPIC PR Review

Requested by the user on 2026-12-29: at the end of each EPIC, two agents review the pull request and post one comment. The human still makes the merge decision.

## Step 1 — Get the context

- PR number: the argument, or `gh pr view --json number` on the current branch. Stop if it is not open.
- Record the head SHA: `gh pr view <n> --json headRefOid,title,url`.
- Acceptance criteria: the EPIC's stories in the cycle's `stage4_backlog_slice.md` and its addendum, then "Acceptance Criteria Corrections" in `sprint_backlog.md`, which take precedence. Evidence: `qa_evidence_EPIC-xx.md`.

## Step 2 — Run the two reviewers at the same time

Start both in one message, so that neither sees the other's review. The user's request for this review covers both.

- **`quality-verifier`** (Director of Quality). If it already reviewed this exact code for the QA sign-off (a record in `claude/cycles/<cycle_id>/reviews/` whose `head_sha` has only records or documents committed after it), use that report instead of running it again.
- **`product-reviewer`** (Product Owner). Give it a way to see the pages if there is one: the staging address, or a local build.

Give each the PR number, the EPIC as `subject`, the full head SHA and the paths above. Their briefs, limits and report format are in `.claude/agents/`; add no findings of your own to the prompt. Run any other reviewer that `python3 scripts/check_independent_signoff.py --epic <EPIC-xx>` asks for in the same way.

A hook records each review and works out its verdict from the findings: a blocking finding, or a P0 or P1, is **Changes Requested**; any other finding is **Approved with Comments**; none is **Approved**. Use the recorded verdict (`verdict` in the record). Do not write or change one yourself.

## Step 3 — Post one comment

Post what the agents returned; do not soften a finding or a verdict. Write the body to a file in the scratchpad and use `gh pr comment <n> --body-file <file>`:

```markdown
# Agent-mediated PR review — <EPIC-xx>, head `<short SHA>`

Run by Claude Code at the owner's request. Neither review is the human QA sign-off or Product Owner acceptance.

## **[Agent-mediated review — on behalf of Director of Quality, pending human confirmation]**
**Verdict:** <recorded verdict: ✅ Approved / ⚠️ Approved with Comments / ❌ Changes Requested>
<review>

---

## **[Agent-mediated review — on behalf of Product Owner, pending human confirmation]**
**Verdict:** <recorded verdict: ✅ Approved / ⚠️ Approved with Comments / ❌ Changes Requested>
<review>

---

**Not merged.** The merge decision is the human developer's.
```

The labels are required (`execution_prompt_appendix.md` §5.3). Leave the Merge Gate Confirmations in `qa_evidence_EPIC-xx.md` blank. The repository is public: put no portfolio data, credentials or personal details in the comment.

## Step 4 — Act on the findings

- Fix a real finding in this EPIC's own work on the EPIC branch, after the merged-PR check in §3.2.B step 7. File the rest with `/backlog-add`. If a finding is wrong, say why.
- If a review requested changes and they were made, run that agent again on the new head and post a follow-up comment. CI refuses the pull request while a blocking finding is open, or while code has changed since the quality review.
- Only the user can accept a blocking finding unfixed. Record it under Merge Gate Confirmations in the QA evidence log: `- **Review finding accepted:** <agent> F<n> - the user, <YYYY-MM-DD>, <why>`.
- Commit the new record files with the fixes.
- Tell the user both verdicts, what was fixed or filed, and the comment's link, and that the PR waits for their decision. **Never merge.**
