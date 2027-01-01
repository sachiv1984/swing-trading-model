**Owner:** Director of HR
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (created at the user's request)

# Workforce Capability Gaps and Architecture

## Confirmed Workforce-Wide Weaknesses

### Work Is Often Checked by the Agent That Did It

| Release | EPIC quality sign-offs by a separate agent |
|---------|-------------------------------------------|
| v9.19 | 1 of 6 |
| v9.20 | 2 of 6 |
| v9.21 | 4 of 8 |
| v9.22 | 8 of 8 |
| **Total** | **15 of 28** |

I matched each sign-off to subagent launches in the transcripts. v9.20 EPIC-03 cites a "two-agent review", but the transcript shows one session writing both reviews before the user gave the sign-off.

v9.22 is a real improvement. But in five of its eight EPICs the sign-off block was written before the review ran.

Specialist checks shrank as well. The share of stories with a cleared role sign-off fell from 13 of 43 (v9.18) to 3 of 120 (v9.22).

**Why it matters:** earlier independent reviews did stop work on first pass. About 34 records mention a block or a retry.

### Verdicts Do Not Separate Good Work from Bad

Since October, 83 of 91 EPIC pull requests carry a quality review. Seven were ever "Changes Requested". The Product Owner review never was, in 79.

### Nobody Knows the Real Defect Rate

The escaped-defect tracker has one row, from v9.5. Accepted P2s ran at 5, 1, 11, 13, 6, 11 and 4 per release from v9.16 to v9.22. A rise may mean better detection, so this cannot show whether quality is improving.

### Lessons Do Not Stick

- **The same fault returns.** Currency and unit errors appeared in v8.9, v9.17 and v9.22.
- **Knowledge sits apart from the roles.** Charters hold none of it. It lives in memory and in the first-time-right skill.
- **Prose fails, scripts hold.** Written rules on timestamps and acceptances were broken repeatedly. Rules enforced by a script mostly were not.

### Failures in Running Jobs Have No Owner

Two safety checks were broken in December without anyone noticing at the time. There are about 65 workflows and no named owner for a failure on `main`.

### The User Is the Missing Tool

Of the 86 delegations since October, 85 mention the user or owner in the record. About 29 needed a ruling, 27 a dashboard or account action, and 25 SQL or a database action (my own sorting, approximate). Rulings belong with the user. Much of the rest is copying.

### Instructions Are Too Large

Prompts, charters, strategy and `CLAUDE.md` total about 2.1 MB. The project's audit puts prompt loading at 534,000 tokens or more per cycle, with low confidence. From v9.13 to v9.22, 49% of commits were process only. v9.22 improved to 0.39 process commits per story, against 1.30 over the whole period.

## Technical and Infrastructure Assessment

| Area | Finding | Type |
|------|---------|------|
| Model | Suitable for the work. No evidence that the model is what limits quality | Judgement |
| Same model as builder and checker | May share blind spots. Test another model as verifier before deciding | Hypothesis |
| Prompt quality | Engines are detailed but patched often; charters are general, with few testable statements | Confirmed |
| Instruction hierarchy | Clear on paper. Charters contradict each other on reporting lines | Confirmed |
| Context | Frequent compaction; three prompt files at the read limit | Confirmed |
| Memory | Useful, but shared. No role has its own | Confirmed |
| Knowledge | No short domain briefings for currency, stops or shared functions | Confirmed |
| Tools | Good for code. None for Render, billing or migrations | Confirmed |
| Permissions | Reviewers can edit. Nothing went wrong because of it, as far as found | Confirmed limit |
| Error handling | Jobs can fail without reaching anyone | Confirmed |
| Observability | No log of cost, model or outcome by role | Confirmed |
| Lint feedback hook | Its findings do not reach the agent (`BLG-QA-278`) | Confirmed by the item; not retested |
| Validation | Strong scripts and CI. No test of the agents themselves | Confirmed |
| Orchestration | One session runs everything in sequence, including its own challenge | Confirmed |

## Collaboration

### Overlapping Roles

| Roles | Overlap | Recommendation |
|-------|---------|----------------|
| Director of Quality, QA Lead, QA & Testing Owner | Evidence, testing and sign-off | One judge, one Test Engineer |
| PMO Lead, Facilitator, the engines | Cycle running and records | PMO Lead only |
| Quality and Product Owner reviewers | Same findings on the same pull request | Different tasks (W6) |
| Head of UX, Frontend Specs | Page behaviour | Keep both: one judges pages, one keeps specs |
| Two AI registers | Same subject, different content | Keep the touchpoint register |

### Responsibilities Without a Clear Owner

- Building the backend and frontend. The builder has no charter.
- Failures on `main` and in scheduled jobs.
- Architecture review across features.
- Live AI output evaluation before release.
- Performance of the agents themselves.
- Side effects of account, visibility or access changes.

### Handovers and Conflicts

- **Reporting lines conflict** for Head of Engineering, QA & Testing Owner and Strategy Owner. PMO Lead has none.
- **Handover is by document.** The next step often trusts a claim in the document without checking the code. Late discovery of false premises follows.
- **Owner names vary.** The open backlog uses 32 spellings for 23 roles, so counts by owner are unreliable.
- **Escalation works for formal blocks.** It is weak for quiet failures, which nobody raises.

## Recommended Shape

This keeps one builder. It adds a few separate checkers and removes roles that no longer do distinct work. It is not a proposal for 23 separate agents, which would cost more and add handovers.

| Agent | Configured as | Can edit? | Used when |
|-------|---------------|-----------|-----------|
| Implementation session | Main session, with a charter | Yes, on a branch | Always |
| Quality verifier | Own agent definition | No | Every EPIC, before sign-off |
| Product reviewer | Own agent definition, with a browser | No | EPICs with visible changes |
| Design and code-risk reviewer (Head of Engineering) | Own agent definition | No | Shared functions, schema, jobs |
| Money and rules checker (Financial Reporting, Strategy, Metrics) | Own agent definition | No | Any price, stop, FX, fee, P&L or tax change |
| Challenger | Own agent definition | No | Release scope, P1s, new rules |
| Operations watcher | Scheduled check | No | Daily |

The other roles stay as owners of documents and decisions, used by the main session.

**"Cannot edit" has a limit.** A verifier needs a shell to run tests, and a shell can write files. Removing Edit and Write and using a separate worktree lowers the risk but does not remove it.

**Charter changes:** 23 roles become 21.
- Base44 Frontend Prompt Owner is replaced by Frontend Engineer.
- QA Lead and QA & Testing Owner become Test Engineer.
- Facilitator joins PMO Lead.
- The builder's charter documents an agent that already exists, so it is not counted.
