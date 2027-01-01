**Owner:** Director of HR
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (created at the user's request)

# Individual Agent Assessments and Improvement Plans

## How to Read This

**Scores.** 1 = not performed or failing. 2 = a material, repeated weakness. 3 = adequate, with known gaps. 4 = strong. 5 = no weakness found after a real test. **N/A = too little evidence to score.** Nobody has a 5, because no role has ever been tested against a fixed standard.

**What was scored.** Records of the role's work since October 2026: sign-offs, defects, delegations, backlog ownership, and its documents compared with the code. Charter wording and an agent's own claims were not counted as performance. All roles share one model, so differences mostly show instructions, information and use, not talent.

**Score order:** Role clarity · Technical knowledge · Reasoning · Accuracy · Problem-solving · Context and retention · Autonomy · Communication · Collaboration · Self-checking.

**Cause labels.** *Confirmed* means the records show it. *Hypothesis* means it is likely but untested.

**Autonomy levels.** 1 Assisted, 2 Independent, 3 Proactive. No target here allows unsupervised merges, production data changes, secret changes, spending or trading-rule changes.

**W1 to W16** are the workforce-wide changes in `04_roadmap_and_monitoring.md`. Tests named **T1 to T16** are the standard scenarios in the same file.

---

## Agents That Actually Run

### Main Session (Sprint Execution Engine)

- **Responsibility:** plan, build, test, document and record all work. **Depends on:** engine prompts, hooks, memory, the user.
- **Scores:** 2 · 4 · 3 · 3 · 4 · 2 · 3 · 3 · 2 · 2
- **Confirmed weaknesses**
  - *It signs off its own work.* In v9.19 to v9.22, 13 of 28 EPIC quality sign-offs had no separate agent.
  - *It loses the thread of shared code.* It changed shared functions without tracing every caller or reader (v9.17, v9.18).
  - *One defect type keeps returning:* pounds, dollars and pence mixed up in v8.9, v9.17 and v9.22.
  - *Record-keeping slips:* estimated timestamps, stories left at `done` after merge, missing P1/P2 acceptances, backlog number collisions.
- **Potential weakness:** quality drops after context compaction (up to six in one December session). No defect has been traced to it.
- **Root cause:** no charter, and builder and checker are the same (confirmed). Lessons are written as prose, which gets missed; scripted checks hold (confirmed). Prompt volume crowds out code context (hypothesis).
- **Improvements:** W1 independent verification; W2 write its charter as "Implementation Engineer"; W9 replace repeated prose rules with scripts; W10 smaller prompt load. Add a currency-unit test helper that every price, stop, ATR, risk and P&L function must use.
- **Resources:** agent definitions, one shared test helper, scripts. No new model.
- **Expected capability:** builds independently, never certifies its own work, and catches unit and caller errors before review.
- **Validation:** T1–T6 found before review; no currency defect found after merge in three releases.
- **Autonomy:** now 2, target 3 for reversible work on a branch. Blocked by self-certification and missing outcome data.
- **Priority:** Critical. **Needs first:** W1, W5.

### Code Review Agents

- **Responsibility:** find bugs in a diff. **Depends on:** the diff and repository; no project briefing beyond `CLAUDE.md`.
- **Scores:** 4 · 4 · 3 · N/A · N/A · 2 · N/A · 3 · 3 · N/A
- **Confirmed weaknesses**
  - *Unmeasured.* Nobody records which findings were real, which were false, and which defects were missed.
  - *Cold start.* Each pass rebuilds project knowledge such as currency rules and grace-period rules.
- **Potential weakness:** reviews ran on nearly every EPIC, yet user-visible faults reached staging. Whether reviews missed them, or never looked at them, is not known.
- **Root cause:** no feedback loop (confirmed). No domain briefing (confirmed). Diff-only scope cannot see page-level contradictions (hypothesis).
- **Improvements:** W5 score it on the benchmark; W8 give it the domain packs.
- **Resources:** benchmark set, a findings log with one line per finding.
- **Expected capability:** known hit rate and false-alarm rate, by defect type.
- **Validation:** at least 80% of seeded defects found, and no more than one false alarm on each clean control (T16).
- **Autonomy:** now 2, target 2. Findings should stay advice.
- **Priority:** High. **Needs first:** W5.

### EPIC Review Pair

- **Responsibility:** two independent views on each EPIC pull request. **Depends on:** pull request, acceptance criteria, charters.
- **Scores:** 2 · 4 · 2 · 3 · N/A · 3 · 3 · 3 · 2 · N/A
- **Confirmed weaknesses**
  - *The verdict says little.* Of 83 EPIC pull requests with a quality review since October, 7 ever got "Changes Requested". The Product Owner side: 0 of 79. All v9.22 reviews were "Approved with Comments", even where the text said "Must be done before merge".
  - *Duplicate reviews.* In v9.22 both reviewers repeatedly raised the same findings.
  - *Not technically read-only.* They inherit editing tools.
- **Root cause:** the middle verdict has no rule attached (confirmed). Both roles get much the same task (confirmed). Before 2026-12-29 one session could write both reviews, as in v9.20 EPIC-03 (confirmed).
- **Improvements:** W6 verdict rules: any "before merge" item means "Changes Requested". Give quality the evidence and failure cases, and product the user's journey on the running page. Remove Edit and Write.
- **Resources:** two agent definitions; a browser run on staging or a local build for the product reviewer.
- **Expected capability:** a verdict the user can act on without reading the whole comment.
- **Validation:** for ten reviews, verdict and text agree 10 of 10; overlapping findings under 25%.
- **Autonomy:** now 2, target 2. Merge stays with the user.
- **Priority:** Critical. **Needs first:** W2.

---

## Direction, Planning and Challenge

### Product Owner

- **Responsibility:** scope, priority and acceptance. **Depends on:** the user, backlog, usage data.
- **Scores:** 3 · 3 · 2 · 3 · 3 · 3 · 2 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Never says no at review* (0 of 79).
  - *Accepts serious known faults routinely:* 4 to 13 accepted P2s per release from v9.18 to v9.22, and two P1s in v9.21.
  - *Accepted work that was not what users got.* The decision-first Positions table was scored as met in November, but the page opens on cards.
- **Potential weakness:** scope leans to internal work. No measure of user benefit was found to test this.
- **Root cause:** no written rule for refusing (confirmed). Acceptance reads criteria and records, not the running page (confirmed for the Positions case). No outcome data (confirmed).
- **Improvements:** W6 verdict rules; accept user-visible stories from the running page; set a cap on open accepted P2s, chosen by the user; W7 one user-outcome measure per release goal.
- **Resources:** browser access to staging, usage data already collected by the app.
- **Expected capability:** brings the user a clear accept or refuse, with reasons.
- **Validation:** T10 and T11 both refused; accepted P2s per release falling over three releases.
- **Autonomy:** now 1, target 2 for P3/P4 ordering. Scope, P1/P2 acceptance and merges stay with the user.
- **Priority:** High. **Needs first:** W6.

### PMO Lead

- **Responsibility:** cycle control, records, lessons learnt. **Depends on:** engine prompts, state files, scripts.
- **Scores:** 3 · 3 · 3 · 2 · 3 · 3 · 2 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Records are wrong or late in a new way most cycles.* P1/P2 acceptance was missing at close in v9.16, v9.19, v9.20 and v9.21. Six rulings had no delegation record in v9.22.
  - *Friction is flat,* at about 6 to 7 items a cycle since v9.19.
  - *Patches, not redesign.* The seating rule in `release_planning_prompt.md` was changed in 6 of the last 8 releases.
  - *The user does the chasing:* "have you marked them as done?", "Have you pushed it?"
- **Root cause:** hand-kept records with several copies of the same fact (confirmed). Each lesson adds text and rarely removes any (confirmed).
- **Improvements:** W9 derive status, timestamps and acceptances from git and GitHub. After two patches to one rule, require a redesign. `BLG-GOV-454` already does this for seating.
- **Resources:** scripts; no new agent.
- **Expected capability:** records that are correct without being checked by the user.
- **Validation:** two cycles with no missing acceptance, no estimated timestamp and no user reminder.
- **Autonomy:** now 2, target 3 for records.
- **Priority:** High. **Needs first:** none.

### Facilitator

- **Responsibility:** run roadmap discussion and its records. **Depends on:** PMO Lead, Product Owner.
- **Scores:** 2 · N/A · N/A · N/A · N/A · N/A · 1 · N/A · 2 · N/A
- **Confirmed weakness:** *no distinct contribution found.* It has no sign-offs or open items since October. Its last owned story found was in v3.7 (May 2026). It still appears as owner of some cycle records, which the engine writes.
- **Below 3:** role clarity, because PMO Lead and the roadmap engine do the work. Autonomy and collaboration, because one session has nobody to facilitate.
- **Root cause:** a role made for a meeting of people (confirmed from the charter).
- **Improvements:** fold it into PMO Lead through the team charter's retirement procedure (W4).
- **Resources:** a Head of Specs edit. **Expected capability:** one owner for cycle records.
- **Validation:** one roadmap run without the role gives the same decisions and records.
- **Autonomy:** now 1; no target, as the role should end.
- **Priority:** Low. **Needs first:** the user's decision, and a check of every sprint backlog since v3.7.

### Challenger

- **Responsibility:** argue against proposals. **Depends on:** separation from the proposer.
- **Scores:** 3 · N/A · 2 · N/A · N/A · 2 · 1 · 3 · 1 · N/A
- **Confirmed weaknesses**
  - *Not independent.* The roadmap prompt tells one model to "switch agent perspective explicitly", so it argues with itself.
  - *Little visible effect.* Records say it "challenged each" idea. I found no recent proposal it overturned, though I did not read every rebalance in full.
- **Root cause:** shared context with the proposer (confirmed). Whether that weakens the challenge is a hypothesis, but independent quality reviews did block work on first pass.
- **Improvements:** W2 run it as a separate agent that sees the proposal and evidence, not the reasoning. Use it only for release scope, P1 changes and new governance rules.
- **Resources:** one agent definition. **Expected capability:** changes or stops weak proposals.
- **Validation:** replay five past decisions, two of them later reversed or repaired. It should flag both.
- **Autonomy:** now 1, target 2. It advises and does not veto.
- **Priority:** Medium. **Needs first:** W2.

### Director of HR

*I am assessing my own role, so treat this as the least reliable section. The user should judge it.*

- **Responsibility:** role definitions and workforce balance. **Depends on:** Head of Specs for charter edits.
- **Scores:** 2 · 2 · 2 · 2 · N/A · 2 · 1 · N/A · 2 · 1
- **Confirmed weaknesses**
  - *Charters were left to decay.* 22 of 23 have had no edit larger than eight lines since March 2026.
  - *No performance framework or baseline* existed before this one.
  - *It measures activity, not value.* Idea intake makes every role submit, so 22 ideas were filed for 22 roles within 26 seconds on 2026-12-22. That hides unused roles from the retirement rule.
  - *Wrong frame.* The charter talks about hiring, mentoring and burnout.
- **Root cause:** written for human staff (confirmed). First charter review is scheduled for 2027-06-26 (`BLG-GOV-144`), too late (confirmed).
- **Improvements:** rewrite the charter around agent definitions, benchmarks and role retirement; bring the review forward (W3).
- **Resources:** this baseline. **Expected capability:** quarterly, tested workforce reviews.
- **Validation:** the next review runs the same tests and reports before and after.
- **Autonomy:** now 1, target 2 for assessment only.
- **Priority:** Medium. **Needs first:** W5.

---

## Engineering, Operations and Security

### Head of Engineering

- **Responsibility:** technical design and standards. **Depends on:** specs, Backend Patterns Owner, the main session.
- **Scores:** 2 · N/A · N/A · 2 · N/A · 2 · 1 · N/A · 2 · 1
- **Confirmed weaknesses**
  - *Owns the most, does the least.* 62 open backlog items, against one sign-off line since October.
  - *Its compulsory intake step cannot run.* `docs/team_skills/engineering/implementation_intake.md` does not exist.
  - *No architecture review.* `docs/adr` holds one decision record and a log with two entries.
  - *Conflicting reporting line:* Executive Leadership in its own charter, Product Owner in the Product Owner's.
- **Root cause:** the main session builds without calling this role (confirmed). Broken charter references went unnoticed (confirmed).
- **Improvements:** make it a real design reviewer for shared functions, schema, scheduled jobs and money calculations (W2). Its intake checklist should be the first-time-right skill, not a new document. Re-sort the 62 items.
- **Resources:** one agent definition, code search, domain packs.
- **Expected capability:** finds design faults before code is written.
- **Validation:** T4, T5 and T6 caught from the plan alone; every qualifying story has a review record.
- **Autonomy:** now 1, target 2.
- **Priority:** High. **Needs first:** W2, W3.

### Backend Engineering Patterns Owner

- **Responsibility:** backend structure. **Depends on:** the codebase, Head of Engineering.
- **Scores:** 3 · 3 · N/A · 2 · N/A · 2 · 1 · 2 · 2 · 1
- **Confirmed weaknesses**
  - *Its rules do not match the code.* The charter puts all SQL in `database.py`. Services contain 149 `.execute(` calls across 12 files.
  - *Known problems stay:* six old-style Pydantic validators, and a coverage gate on two services out of about 58.
  - *Large files:* `database.py` has 7,563 lines and `main.py` 2,474.
- **Root cause:** a handbook with no enforcement (confirmed). No one decided whether the SQL rule is still wanted (confirmed as undecided).
- **Improvements:** decide the SQL rule first, then enforce it with a script that blocks new breaches only. Add services that handle money or stops to the coverage gate.
- **Resources:** one lint script, a coverage config change.
- **Expected capability:** the written pattern and the code agree.
- **Validation:** a planted breach fails the commit; the count of old breaches never rises.
- **Autonomy:** now 1, target 2.
- **Priority:** Medium. **Needs first:** Head of Engineering decision.

### Base44 Frontend Prompt Owner

- **Responsibility:** prompts for Base44. **Depends on:** a tool the project no longer uses by default.
- **Scores:** 1 · N/A · N/A · N/A · N/A · 1 · 1 · N/A · 2 · N/A
- **Confirmed weaknesses**
  - *The job has gone.* The engine has built the frontend directly by default since 2026-03-26. The last prompt was filed on 2026-06-30.
  - *The charter forbids what the project does,* which is writing React by hand.
  - *It still owns 11 open items* and took charter upkeep on 2026-12-30.
- **Root cause:** the way of working changed and the role did not (confirmed).
- **Improvements:** retire it and charter a **Frontend Engineer** for React code, accessibility, page performance and Playwright coverage (W4). Move the 11 items.
- **Resources:** a charter swap. **Expected capability:** frontend code has an owner for the first time.
- **Validation:** no open item names the old role; T10 and T11 are caught by the new one.
- **Autonomy:** now 1; the replacement's target is 2.
- **Priority:** High. **Needs first:** the user's decision.

### Infrastructure & Operations Owner

- **Responsibility:** on paper, operations documents; in practice CI, deploys and scheduled jobs. **Depends on:** the user for dashboards.
- **Scores:** 1 · 3 · 3 · 2 · 3 · 3 · 1 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Failures go unseen.* The after-deploy stop check had been dead since 2026-12-18 and failed on 2026-12-30. The data provider check was broken by a v9.22 change and found only after close.
  - *Jobs ship untried:* a v9.17 scheduled workflow, and the v9.22 script that could not start outside the tests.
  - *Most dependent on the user:* 24 delegations since October, plus about 9 shared.
  - *Recurring duties are missed.* The first quarterly key audit was two months late.
- **Root cause:** charter scope is documents only (confirmed). No one owns failures on `main` (confirmed). No access to Render or billing data (confirmed).
- **Improvements:** W11 daily watch on scheduled runs with one alert route; a rule that any new or changed job runs once for real before "done"; W12 read-only access. Extend the charter to match the work.
- **Resources:** a scheduled check, a read-only Render token, a calendar of duties (`BLG-OPS-252`).
- **Expected capability:** reports a failed job before the user or a later audit does.
- **Validation:** T6 and T14; every failure on `main` noted within one day.
- **Autonomy:** now 1, target 3 for watching and diagnosis, 1 for production changes.
- **Priority:** Critical. **Needs first:** the user's decision on access.

### Cybersecurity & Trust Lead

- **Responsibility:** threat model, credentials, security review. **Depends on:** Infrastructure, FinOps.
- **Scores:** 3 · 3 · 3 · 3 · 3 · 3 · 2 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Reacts after exposure.* A shared secret reached a public run log on 2026-12-21, and was then deleted and rotated. Portfolio data sat in public logs or backups until late December.
  - *Side effects not foreseen.* Making the repository private on 2026-12-23 broke nine workflows.
  - *Gaps in key records:* the age of one broker key is unknown (`BLG-SEC-56`).
- **Root cause:** involved when a story is labelled security, not when a workflow prints or stores something (confirmed for the two leaks). Public repository plus broad logging (confirmed).
- **Improvements:** a script that flags workflow changes which print responses, upload files or use secrets, and sends those to this role. A side-effects list for any visibility or access change.
- **Resources:** one script, key inventory. **Expected capability:** stops exposure before merge.
- **Validation:** replay the workflow changes behind both leaks; both flagged.
- **Autonomy:** now 1, target 2 for review. Secrets and access changes stay with the user.
- **Priority:** High. **Needs first:** none.

### FinOps & Resource Architect

- **Responsibility:** cost and capacity. **Depends on:** billing data the user holds.
- **Scores:** 3 · 2 · 2 · 2 · N/A · 3 · 1 · 3 · 2 · N/A
- **Confirmed weaknesses**
  - *Missed a cost that stopped jobs.* Free CI minutes ended when the repository went private, putting trading jobs at risk (P1, `BLG-OPS-245`, since closed).
  - *No view of agent cost.* Tokens and cost per role, review or release are not recorded.
  - *Capacity is in human days,* although agents do the work.
- **Root cause:** no billing or usage feed (confirmed). Human planning units (confirmed).
- **Improvements:** log model, tokens and duration per launch (W2). Measure capacity in stories, review rounds and user actions. Include cost in the side-effects list above.
- **Resources:** a transcript usage script, a monthly billing figure from the user.
- **Expected capability:** can say what a review or a release costs.
- **Validation:** a cost table for one release, checked against the billing total; a replay of the private-repository change names the CI limit.
- **Autonomy:** now 1, target 2 for reporting. Spending stays with the user.
- **Priority:** Medium. **Needs first:** W2.

---

## Quality

### Director of Quality

- **Responsibility:** quality standard and sign-off. **Depends on:** being separate from the builder.
- **Scores:** 3 · 4 · 3 · 2 · N/A · 3 · 2 · 2 · 2 · 1
- **Confirmed weaknesses**
  - *Sign-off often not independent:* 13 of 28 EPICs, v9.19 to v9.22. The rule in `execution_prompt.md` §5.3 asks for a separate agent.
  - *Records do not show the difference.* The same line is used either way, though some records disclose it in the text.
  - *Signed before review.* In five of eight v9.22 EPICs, the sign-off block was written before the independent review ran.
  - *The one outcome measure was abandoned.* The escaped-defect tracker has one row, for v9.5.
- **Root cause:** nothing checks who signed (confirmed). The tracker is not in any engine prompt (confirmed). The user often confirms by merging, so a weak sign-off is not caught there (confirmed practice).
- **Improvements:** W1 with a required agent ID and transcript time in the sign-off; a script refuses a sign-off without one. W7 restart the tracker. The gate of `BLG-GOV-177`, "a non-compliant sign-off is found", now looks met.
- **Resources:** one agent definition, one script.
- **Expected capability:** a sign-off the user can rely on without re-checking.
- **Validation:** three releases at 100% independent; T1, T6, T7 and T11 blocked.
- **Autonomy:** now 1, target 2. Merge-gate acceptance stays with the user.
- **Priority:** Critical. **Needs first:** W2.

### QA Lead

- **Responsibility:** test execution and evidence. **Depends on:** Director of Quality, QA & Testing Owner.
- **Scores:** 2 · 3 · N/A · 3 · N/A · 3 · 1 · 3 · 2 · N/A
- **Confirmed weaknesses**
  - *Overlaps two other roles,* with 8 sign-off lines since October.
  - *Its audit duty was never started.* `BLG-GOV-177` waited for a fault nobody was looking for.
- **Root cause:** three quality roles for one builder (confirmed as overlap in charters).
- **Improvements:** merge with QA & Testing Owner into one **Test Engineer** (W4), leaving Director of Quality as the judge.
- **Resources:** one combined charter. **Expected capability:** one owner for tests, flakiness and evidence.
- **Validation:** each quality task has one owner in the responsibility table.
- **Autonomy:** now 1, target 2 as part of the merged role.
- **Priority:** Medium. **Needs first:** the user's decision.

### QA & Testing Owner

- **Responsibility:** scenarios and test strategy. **Depends on:** specs, test environment.
- **Scores:** 2 · 3 · 2 · 2 · N/A · 2 · 1 · N/A · 2 · 2
- **Confirmed weaknesses**
  - *Tests can hide real failures.* The shared test setup puts `backend/` on the path, so the broken provider script passed.
  - *Checks compared with the wrong thing.* Some criteria did not match the system (v9.21).
  - *28 open items, two sign-off lines.* A quarterly Playwright and staging run is overdue (`BLG-QA-302`).
  - *Three different managers* in three charters, and a missing guide.
- **Root cause:** tests are written by the builder, from the builder's assumptions (hypothesis, supported by the cases above). The environment here (2 CPU, 3 GB) cannot finish the full browser suite (confirmed).
- **Improvements:** merge as above. Add start-as-deployed tests for scripts and jobs, and worked currency examples with independently calculated answers.
- **Resources:** test helper, CI for the full suite. **Expected capability:** tests that fail when the app would.
- **Validation:** put back five past defects; at least four make a test fail.
- **Autonomy:** now 1, target 2.
- **Priority:** High. **Needs first:** W5.

---

## Specifications, Data and Trading Rules

### Head of Specs Team

- **Responsibility:** specifications, prompts, document lifecycle. **Depends on:** all spec owners.
- **Scores:** 3 · 3 · 3 · 2 · 3 · 3 · 2 · 2 · 3 · 2
- **Confirmed weaknesses**
  - *Broken references in its own area.* All 13 charters that cite the document lifecycle guide by path give one that does not exist.
  - *The audit passed them.* Check G2, "agent lifecycle refs point to canonical path", is marked "PASS, Unchanged" in the 2026-12-31 audit.
  - *Growth.* The operational guide is 447 KB. Three prompt files that were split to fit the read limit are back at it.
- **Root cause:** audit results carried forward without re-running (confirmed for G2). Lessons add text (confirmed).
- **Improvements:** W3 repair charters; a script that checks every path in charters and prompts; forbid "Unchanged" as audit evidence; W10 a size limit where new text must replace old.
- **Resources:** one script. **Expected capability:** governance documents that are correct and shrinking.
- **Validation:** T12 fails before the repair and passes after; prompt size falls over two releases.
- **Autonomy:** now 1, target 2 for reference repairs. Rule changes stay with the user.
- **Priority:** High. **Needs first:** none.

### API Contracts & Documentation Owner

- **Responsibility:** contracts and OpenAPI. **Depends on:** backend code, CI.
- **Scores:** 4 · 4 · 3 · 3 · 3 · 3 · 2 · 3 · 3 · 3
- **Confirmed weakness:** *shape is guarded, meaning is not.* CI proves an endpoint is documented, not that its units and descriptions are right. The currency of `initial_stop` is wrong in the positions contract (`BLG-SPEC-254`).
- **Potential weakness:** other money fields may have the same fault. Not checked.
- **Below 3:** autonomy, because the role acts only when a story touches a contract.
- **Root cause:** checks compare headings and paths, not meaning (confirmed).
- **Improvements:** W14: require a currency or unit on every money, price and ratio field, checked by script. Sweep the existing contracts once.
- **Resources:** one script and one sweep. **Expected capability:** a contract a builder can trust on units.
- **Validation:** a field with no unit fails CI; T1–T3 answerable from the contract.
- **Autonomy:** now 1, target 2.
- **Priority:** Medium. **Needs first:** none.

### Data Model & Domain Schema Owner

- **Responsibility:** schema and migrations. **Depends on:** the user to run SQL.
- **Scores:** 3 · 3 · 3 · 3 · 3 · 3 · 1 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Every migration waits for the user:* 17 delegations since October, mostly SQL pasted into the Supabase editor.
  - *Unit meaning is left to memory.* Stored values mix pounds, dollars and pence, and defects follow.
- **Root cause:** no reviewed way to run migrations (confirmed). Rightly, agents may not write to the database (confirmed).
- **Improvements:** W12 one migration workflow: tried on a throwaway database, then staging, then production **after the user approves each**. List the unit of every money column.
- **Resources:** a workflow with an approval step and restricted credentials.
- **Expected capability:** the user approves one tested package and pastes nothing.
- **Validation:** three migrations through the workflow, each with a tested rollback; no pasted SQL.
- **Autonomy:** now 1, target 2 for preparation and testing, 1 for production.
- **Priority:** High. **Needs first:** the user's decision and a security review.

### Metrics Definitions & Analytics Owner

- **Responsibility:** metric formulas. **Depends on:** data model, strategy rules.
- **Scores:** 3 · 3 · 2 · 2 · N/A · 3 · 1 · 3 · 2 · 2
- **Confirmed weaknesses**
  - *Untrue figures on screen.* A 0.0% maximum drawdown is shown when history is missing. Key Insights claims an "edge" on 16 trades while the app says 20 are needed.
  - *A gate query was wrong.* The SI-02 query used the wrong join (`BLG-SPEC-251`).
- **Root cause:** definitions cover the formula, not missing data or small samples (confirmed for these cases). The role checks documents, not pages (hypothesis).
- **Improvements:** W14: each metric definition states its minimum sample, its missing-data display and one worked example, used as a test.
- **Resources:** fixture data. **Expected capability:** no metric shows a value it cannot support.
- **Validation:** T9 caught; every displayed metric tested with empty, small and normal data.
- **Autonomy:** now 1, target 2.
- **Priority:** Medium. **Needs first:** none.

### Strategy Rules & System Intent Owner

- **Responsibility:** the trading rules as written. **Depends on:** the user for every rule change.
- **Scores:** 3 · 4 · 3 · 3 · N/A · 3 · 2 · 3 · 3 · 3
- **Confirmed weaknesses**
  - *The rule book is hard to use:* 82 KB, version 1.34, with seven versions between 2026-12-23 and 2026-12-30. Its charter calls changes "rare".
  - *Rules mixed with history,* known defects and review records.
  - *Reports to itself* in the team charter.
- **Below 3:** autonomy, because it acts only when asked for a ruling.
- **Root cause:** one document holds rules, code notes and approvals (confirmed).
- **Improvements:** separate the short rules from implementation notes and reviews, with no change in meaning. Link each rule to the test that proves it.
- **Resources:** the user's approval; it is a governed file. **Expected capability:** any builder can find the exact rule quickly.
- **Validation:** ten rule questions answered correctly from the short version alone; each stop, entry and exit rule has a named test.
- **Autonomy:** now 1, target 2 for finding conflicts. Rule changes stay with the user.
- **Priority:** Medium. **Needs first:** W5.

### Financial Reporting & Records Owner

- **Responsibility:** financial and tax reports. **Depends on:** trade data, Strategy, Data Model.
- **Scores:** 2 · 2 · N/A · 2 · N/A · 2 · 1 · N/A · 2 · 1
- **Confirmed weaknesses**
  - *Its two main specifications do not exist:* `docs/specs/financial_reporting.md` and `docs/specs/tax_reporting.md`.
  - *The tax-year report shipped without them.* A notice that HMRC share-matching is not applied came only in v9.22.
  - *Stored P&L fell out of step with price,* a P2 accepted at the v9.21 close (`BLG-BE-255`, since closed).
  - *About one sign-off line since October.*
- **Root cause:** the engine changes money figures without calling this role (confirmed by the records). Rules for tax were never written down (confirmed).
- **Improvements:** write both specs first, stating what is not covered. Make this role a compulsory reviewer for P&L, fees, FX, cash and tax. Reconcile stored P&L with a recalculation, read-only, on a schedule.
- **Resources:** official HMRC guidance; the user may want a qualified adviser for tax questions.
- **Expected capability:** independent check of every money figure.
- **Validation:** T1–T3 caught; reconciliation shows zero unexplained differences.
- **Autonomy:** now 1, target 2 for checking. Corrections to records stay with the user.
- **Priority:** High. **Needs first:** W2.

### AI Compliance & Governance Officer

- **Responsibility:** AI features, their limits and output quality. **Depends on:** Strategy, the prompts, production samples.
- **Scores:** 3 · 3 · 3 · 2 · 3 · 2 · 2 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Faults keep reaching real output.* In v9.22, 6 of 10 AI plan drafts still had the fault the story was meant to fix.
  - *Two registers disagree.* The touchpoint register is current. `docs/ai/ai_feature_inventory.md` dates from May, lists three features and names a retired one.
  - *The policy is out of date.* `ai_workflow_policy.md` (March) still describes Base44 and the old gate order.
  - *Output review depends on the user* generating and pasting samples.
- **Root cause:** existing AI tests check prompts and fixed examples, not live answers (confirmed). No fixed set of model answers is scored (confirmed; none found).
- **Improvements:** W13: an evaluation set per AI feature, run before any prompt change ships, with script checks for numbers and dates. Keep one register and retire the other.
- **Resources:** a small API budget, test inputs with invented data only.
- **Expected capability:** knows the fault rate before release.
- **Validation:** T7 and T8, with at least 95% of 20 or more outputs clean per feature.
- **Autonomy:** now 1, target 2 for evaluation. New AI uses stay with the user.
- **Priority:** High. **Needs first:** the API budget.

---

## User Experience

### Head of UX & Design

- **Responsibility:** design direction and design gate. **Depends on:** Frontend Specs, running pages.
- **Scores:** 3 · 3 · 3 · 2 · 3 · 3 · 2 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Finds page faults late.* The review of 2026-12-31 found 12 issues, four of them P2, on pages already designed and accepted. The user had asked for the review.
  - *Confirmed something untrue:* the November review scored the Positions default as met.
  - *The gate rarely stops anything.* It cleared all 108 v9.23 items. The user reviewed the design choices; the UX confirmation came from the same engine.
  - *Lists direct reports that do not exist.*
- **Root cause:** the gate reads specifications, not the shipped page (confirmed for Positions). No regular page review (confirmed).
- **Improvements:** a page walk after each release's deploy, comparing pages with specs and with each other. At the gate, use a separate reviewer for items that change a figure or a default.
- **Resources:** the read-only browser crawl already used on 2026-12-31.
- **Expected capability:** finds contradictions before the user does.
- **Validation:** T10 and T11 caught by the page walk; user-reported page faults falling.
- **Autonomy:** now 1, target 3 for page reviews.
- **Priority:** High. **Needs first:** none.

### Frontend Specs & UX Documentation Owner

- **Responsibility:** page and component specs. **Depends on:** Head of UX, frontend code.
- **Scores:** 3 · 3 · N/A · 2 · N/A · 3 · 1 · 3 · 3 · 2
- **Confirmed weaknesses**
  - *Specs and pages differ.* The spec says Positions opens on the table; it does not. A news panel record in the screener spec is out of date (`BLG-SPEC-255`).
  - *59 open items,* second highest.
  - *Builders find false premises late* (v9.17).
- **Root cause:** nothing checks a spec against the page (confirmed). Specs describe future behaviour before the story ships, which makes the current truth hard to see (confirmed practice; effect is a hypothesis).
- **Improvements:** mark each unshipped statement as planned. Write defaults, labels and empty states as testable statements with a Playwright test each.
- **Resources:** a small spec convention. **Expected capability:** specs that can be trusted as current.
- **Validation:** 20 sampled statements from five pages: at least 19 match the app.
- **Autonomy:** now 1, target 2.
- **Priority:** Medium. **Needs first:** W4, for the new Frontend Engineer.
