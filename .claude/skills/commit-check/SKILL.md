---
name: commit-check
description: Run a pre-commit checklist to catch process violations before they become documented deviations. Use this skill before every git commit on an exec branch, whenever the user says "check before committing", "is this ready to commit?", "pre-commit check", or "commit check". Also use proactively whenever you are about to commit changes that touch API contracts, governance files, or involve a new endpoint — those are the highest-risk areas for silent process violations.
---

# Commit Check

Runs the project's mandatory pre-commit checklist and either clears the commit or surfaces what needs fixing first.

## Step 0 — Load lessons

Read `.claude/skills/lessons_learnt.md`. Look for entries tagged `[commit-check]` and apply them. If the file doesn't exist, continue.

## Step 1 — Get current context

Run these commands in parallel:

```bash
git branch --show-current                          # current branch name
git diff --cached --name-only                      # staged files
git diff --cached --stat                           # staged summary
git log --oneline -1                               # last commit (for context)
```

## Step 2 — Determine commit type

From the branch name, determine whether this is:

| Branch pattern | Commit type |
|----------------|-------------|
| `exec/<cycle>/<epic>` | **Sprint execution** — format: `[EPIC-xx][ST-xx] <description>` |
| `main` | **Direct-to-main** — only permitted for governance commits: `[GOVERNANCE] <description>` |
| Anything else | Flag as unexpected — confirm with user before proceeding |

## Step 3 — Run the checklist

Run every check. Do not skip any. Mark each PASS ✅, FAIL ❌, or N/A —.

---

### Check 1 — Branch matches EPIC

The commit must land on the branch corresponding to its EPIC.

- Get the EPIC of the story being committed (from staged file paths or ask the user)
- Confirm the branch name ends in the correct EPIC: `exec/<cycle>/EPIC-xx`
- **FAIL if:** EPIC-03 work is being committed on the EPIC-02 branch, or any cross-EPIC commit is about to happen

---

### Check 2 — Commit message format

The commit message must follow the canonical format exactly.

For sprint execution commits:
```
[EPIC-xx][ST-xx] <imperative description starting with a capital letter>
```

For governance commits (on main or governance branches):
```
[GOVERNANCE] <imperative description>
```

**FAIL if:** Missing brackets, wrong prefix, lowercase start, missing story ID, or any other format deviation.

If no commit message has been composed yet, draft the correct one for the user.

---

### Check 3 — OpenAPI drift detection

If any of the staged files match `docs/specs/api_contracts/**`:

1. Check whether the staged file contains a new or modified `## METHOD /path` heading (at exactly `##` level — not `###`)
2. If yes: confirm that `docs/reference/openapi.yaml` is also staged
3. **FAIL if:** A `## METHOD /path` heading was added or changed but openapi.yaml is not staged

Also check: if `docs/reference/openapi.yaml` is staged, confirm the version number was bumped.

Note: This is a hard gate — PRs will be blocked by `OpenAPI Drift Detection` CI if this is missed.

---

### Check 4 — Governance file §6 checklist

If any of the staged files are in `claude/system/`, `claude/charter/`, or `claude/strategy/`:

Confirm all four §6 steps are complete in this commit:
- [ ] Version bumped in the file's own header (`**Version:**`)
- [ ] `claude/system/OPERATIONAL_GUIDE.md` §14 governance table updated to the new version — **actually read both the edited file's new header `**Version:**` value and the §14 table's `| Version | X |` row for that file, and FAIL this check if they do not match exactly.** Do not mark this PASS from memory of having edited both; re-read both values fresh.
- [ ] Corresponding phase section in OPERATIONAL_GUIDE.md (§5–§10) source prompt header updated
- [ ] Entry appended to `claude/system/prompt_change_log.md`

**FAIL if:** Any of the four steps are missing. The §6 checklist is non-negotiable.

---

### Check 5 — No direct commits to main for sprint work

**FAIL if:** The current branch is `main` and the staged files include implementation code (backend Python files, frontend JS/JSX, SQL migrations). Only governance, documentation and CLAUDE.md-class changes are committed on the local `main`, and they reach GitHub through `scripts/push_main.sh` (one pull request), never a direct push.

---

### Check 6 — No sealed artefacts modified

Check `.claude_current_state.json` for `sealed: true` flags and check `claude/cycles/{cycle_id}/state.json` for sealed artefact paths.

**FAIL if:** Any staged file is in the sealed artefacts list.

---

### Check 8 — QA sign-off Date completeness

This check fires when any `qa_evidence_EPIC-xx.md` file is staged for commit, or when the commit is about to open a PR (i.e., if the staged changes include a PR-related action for an EPIC).

1. For each staged `qa_evidence_EPIC-xx.md`, read the sign-off block.
2. Locate the line: `- Date:` in the sign-off block.
3. **FAIL if:** The Date field is blank or contains only a placeholder (e.g., `- Date:` with nothing after it, `- Date: <fill in>`, or `- Date: pending`).
4. **PASS if:** The Date field contains a non-blank, non-placeholder value (e.g., `- Date: 2026-04-14`).

Per execution_prompt.md §3.2.B (BLG-GOV-18): a PR must not be opened until the DoQ sign-off Date is non-blank.

---

### Check 7 — E2E coverage declaration for frontend stories

This check fires when **any** of the staged files are frontend implementation files (e.g. `src/**/*.js`, `src/**/*.jsx`, `src/**/*.ts`, `src/**/*.tsx`).

1. Identify the ST story ID from the commit message or staged context.
2. Look for a corresponding E2E coverage declaration. This can be in any of:
   - The QA evidence file for the active EPIC (`claude/cycles/{cycle_id}/qa_evidence_EPIC-xx.md`) — look for a row or note under the story's DoQ sign-off block
   - A comment block in the staged spec file (`tests/e2e/*.spec.js`) referencing the story ID
   - An explicit note in the commit message body (e.g. `E2E: SC-XX-01–05 in tests/e2e/foo.spec.js`)
3. **PASS if** any of the following are true:
   - One or more Playwright scenario IDs (e.g. `SC-*`) are referenced and a corresponding `tests/e2e/*.spec.js` file exists or is staged
   - The story is explicitly marked `E2E: N/A — visual-only AC` in the QA evidence or commit message (visual-only means no interaction, API call, or state-transition AC exists)
4. **FAIL if** neither condition is met — frontend code is being committed with no E2E declaration at all.

On FAIL, prompt the user to either:
- Identify which scenario IDs are covered and confirm the spec file exists, or
- Explicitly state `E2E: N/A — visual-only AC` if no testable interactions exist

This check is advisory for stories with `delegated_qa` status that have not yet had their E2E spec authored — flag it but do not block if the delegation log shows E2E authoring is a pending follow-up action.

---

### Check 9 — Diff verification for multi-file governance commits

This check fires when **2 or more** governance files (`claude/system/**`, `claude/charter/**`, `claude/agents/**`, `claude/roadmap/**`, `claude/backlog/**`) are staged together in the same commit.

1. Build the **intended file set** — the list of files the commit was actually meant to touch (from the task/story description, or from what was just edited in this session).
2. Compare against `git diff --cached --name-only` (the actual staged set).
3. **FAIL if:**
   - A file in the intended set is missing from staged (would silently drop a required change — e.g. a §6 checklist file left unstaged).
   - A file appears in staged that isn't in the intended set (would silently bundle an unrelated change into this commit — e.g. a leftover edit from earlier in the session).
4. **PASS if** the two sets match exactly.

This is the diff-verification step required by BLG-GOV-167 / `shared_standards.md §17` — multi-file governance commits are the highest-risk case for a partial or over-broad `git add`, since §6 compliance (version bump + OPERATIONAL_GUIDE.md + phase header + prompt_change_log.md) spans several files that must land together.

---

### Check 10 — Backend route four-way sync

This check fires when the staged diff in any `backend/routers/*.py` file adds a new `@router.get`, `@router.post`, `@router.put`, or `@router.delete` decorator.

1. Confirm `backend/routers/test.py` is also staged and contains a new test entry for the route (for parameterised routes like `/{ticker}`, a representative safe value such as `AAPL` is expected).
2. Confirm `src/pages/SystemStatus.js` is staged with the hardcoded fallback count (`Tests {totalTests || 'N'} endpoints`) incremented to the new total.
3. Confirm `tests/e2e/system-status.spec.js` is staged with `SC-SS-01b` updated to match the same new fallback value.
4. **FAIL if:** a new route decorator is staged but any of the other three files is missing from the staged set, or the counts don't agree with each other.

Per CLAUDE.md §2 — omitting any of these four steps is a process deviation.

---

### Check 11 — Code review and change impact before commit

This check fires when any staged file is implementation code: `backend/**/*.py` (outside `tests/`), `src/**`, `.github/workflows/**`, or any `.env*` file. It does not fire for a commit that stages only tests or docs.

Why (added 2026-11-12, Head of Specs Team, after the v9.16 review): most v9.16 defects were found by agent-mediated PR reviews *after* the story was committed, and two fixes caused new defects nobody looked for. ST-16 made a crashing US exit succeed, which created BLG-BE-209. ST-12 removed the client-side `HAS_AI` check, which created BLG-FE-287. This check moves that review before the commit.

1. **Run `/code-review` on the staged diff before committing.**
   - Use **medium** by default.
   - Use **high** when the diff touches money, FX, data history or secrets: any file that reads or writes `fx_rate`, `entry_fx_rate`, `fill_price`, `entry_price`, `pnl`, `state_history` or a `status` column, plus `backend/routers/portfolio_risk.py`, `backend/utils/pricing.py`, `backend/utils/calculations.py`, `.github/workflows/**`, `.env*`, and any `REACT_APP_*` variable.
2. **Every finding is fixed in this commit or filed with `/backlog-add`.** Put each filed item's ID in the commit body: `Review: BLG-xx-nnn (<one line>)`, or `Review: clean` if nothing was found.
3. **State the change's impact in the commit body.** For each behaviour the diff changes, grep for its callers and consumers and list what each one now sees, under an `Impact:` heading. Behaviour changes include: an error path that now succeeds, a guard or gate removed or loosened, a value that can now be NULL, a status or state write added or removed, and a changed return shape. Example: `Impact: exit_position now succeeds for a NULL fill_price; _compute_net_r reads the resulting NULL entry_fx_rate as 1.0 (filed BLG-BE-209).` Write `Impact: none (refactor, no behaviour change)` only when that is true.
4. **Keep the shared matrices current.**
   - If the diff adds or changes a native-entry or FX conversion path, `tests/test_fx_market_matrix.py` must cover it.
   - If the diff adds or changes a trade plan or position status write, `tests/test_lifecycle_transitions.py` must cover it.
   - If either file has an `xfail` for the backlog item this story fixes, remove the marker in this commit.

**FAIL if:** the review was not run, a finding is neither fixed nor filed, the commit body has no `Review:` or `Impact:` line, or a new FX or status-write path is missing from its matrix.

### Check 12 — First-time-right record and pre-commit subset

This check fires on the same files as Check 11, on an `exec/**` branch. It was added on 2026-11-16 by user direction; see the `/first-time-right` skill.

1. **Pass A is recorded.** The story's `notes` in `execution_state.json` contain a `First-time-right:` line written before the first code commit. `.claude/hooks/check_commit_gates.py` blocks the commit when no `pass A` (or `not applicable`) line is recorded.
2. **Pre-commit subset of pass B:**
   - Every gap in this story's own work that takes under an hour is fixed in this commit, not filed (check 9).
   - Specs, contracts, the data model and OpenAPI that describe changed behaviour are staged in this commit (check 10).
   - Any edited spec table was read back unbroken (check 13).
   - The test fixtures added or changed in this commit match the writer's formula or a real row (check 18).
   - The change matrix rows are asserted (check 19).

**FAIL if:** the record is missing, or any pre-commit subset item is unmet with no reason given.

---

### Check 13 — E2E locator collisions (frontend diffs)

This check fires when any staged file matches `src/**/*.js` or `src/**/*.jsx`. Added 2026-11-23 (ST-21, BLG-QA-268, v9.18) as the scripted form of `execution_prompt.md` §3.1.A step 13.

1. Run `python3 scripts/check_e2e_locator_collisions.py` (it reads the staged diff).
2. Report every match it lists: the locator, the scenario ID, and whether the diff adds, removes or moves the text, or adds the attribute.
3. For each match, either scope the locator in this commit (a test ID, a region, `exact: true` or an accessible name) or state in the commit body why it still finds the intended element, as `Locators: <scenario> unchanged — <reason>`.

**FAIL if:** the script exits 1 and a listed match is neither scoped in this commit nor explained in the body. Exit 0 is a pass. The script cannot see text that comes from API data or from a constant in another module (its docstring lists the limits), so a pass does not replace reading a moved component's tests.

---

### Check 14 — Unit tests for changed src/lib modules

This check fires when any staged file matches `src/lib/*.js` and is not itself a test. Added 2026-11-23 from the PR #2311 Product Owner review: the `src/lib` unit-test convention (`docs/development/frontend_development_guide.md` §14) had no mechanical check.

1. For each staged `src/lib/<module>.js`, look for a staged or existing `src/lib/<module>.test.js` or `src/lib/<module>.*.test.js`.
2. If the module is new and has no test file, or changed and no test file is staged with it, report it.

**FAIL if:** a new `src/lib` module has no unit test file. **WARN** (not fail) if a changed module has tests but none is staged: say in the commit body why the existing tests still cover the change.

---

## Step 4 — Render the result

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
COMMIT CHECK — {branch} — {date}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Staged files ({n}):
  {list each staged file}

  ✅ Check 1 — Branch matches EPIC
  ✅ Check 2 — Commit message format
     Suggested: [EPIC-03][ST-07] Update health_endpoints.md to v1.1
  ❌ Check 3 — OpenAPI drift detection
     REASON: docs/specs/api_contracts/alerts_endpoints.md staged with new ## POST /alerts/rules
     but docs/reference/openapi.yaml is NOT staged.
     ACTION: Stage openapi.yaml before committing.
  ✅ Check 4 — Governance §6 checklist (N/A — no governance files staged)
  ✅ Check 5 — No direct commits to main for sprint work
  ✅ Check 6 — No sealed artefacts modified
  ✅ Check 7 — E2E coverage declaration (N/A — no frontend files staged)
  ✅ Check 11 — Code review and change impact (N/A — no implementation files staged)
  ✅ Check 12 — First-time-right record (N/A — no implementation files staged)
  ✅ Check 13 — E2E locator collisions (N/A — no src/**/*.js(x) staged)
  ✅ Check 14 — src/lib unit tests (N/A — no src/lib module staged)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESULT: ❌ NOT READY — 1 check failed
Fix Check 3 before committing.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

If all checks pass:
```
RESULT: ✅ READY TO COMMIT
Suggested message: [EPIC-03][ST-07] Update health_endpoints.md to v1.1
```

## Step 5 — On failure, help fix it

Don't just report failures — help resolve them:

- **Check 3 fail (OpenAPI):** Stage the openapi.yaml changes or prompt the user to add the missing path entry
- **Check 4 fail (§6):** Identify exactly which of the four steps is missing and action it
- **Check 2 fail (message):** Draft the correct commit message
- **Check 1 fail (branch):** Explain the correct branch and how to move the changes there
- **Check 11 fail (review/impact):** Run `/code-review` on the staged diff, fix or file each finding, then draft the `Review:` and `Impact:` lines from the findings and a grep of the changed behaviour's callers
- **Check 13 fail (locator collisions):** For each listed match, open the spec at the line given and scope the locator (prefer `getByTestId`, a region, `exact: true` or an accessible name); re-run the script until the only matches left are ones explained in the commit body
- **Check 7 fail (E2E):** Ask whether the story has interaction/API-call AC (if yes, identify which scenario IDs need spec coverage and whether a spec file exists or needs creating); if all AC is visual-only, add `E2E: N/A — visual-only AC` to the commit message body

Re-run the checklist after fixes are applied to confirm the commit is clean.

## Error handling and lessons learnt

If a check produced a false result (passed something it should have caught, or flagged something that was fine), append to `.claude/skills/lessons_learnt.md`:

```
| {YYYY-MM-DD} | commit-check | {check name} — {what was wrong with the check result} | {how to correctly evaluate this check} |
```

Common mistakes to watch for:
- Missing `##`-level vs `###`-level distinction when scanning api_contracts files for new endpoints
- Assuming openapi.yaml is already staged without actually checking `git diff --cached --name-only`
- Skipping Check 4 when governance files are staged alongside implementation files (both must pass)
