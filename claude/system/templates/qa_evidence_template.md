**Owner:** Head of Specs Team
**Status:** Active
**Version:** 1.23
**Last Updated:** 2026-12-31 (workforce assessment, user-directed — an engine sign-off needs a separate reviewer's record; accepted-finding line); prior — 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — ST-99, ST-104, ST-105: §25 sign-off line, row style, fixed words for a criterion not met as written); prior — 2026-12-22 (post-ship closure `2026-12-17__release-v9.20` STEP 8 — Part 1 "Scenarios run" names every `test_scenarios` path or a full-suite CI run ID (LL-v9.20-P4-01)); prior history retained — see prior entries in version control

# QA Evidence Template

Used by the Sprint Execution Engine at STEP 3.2.A and STEP 3.1.C. Read this file when creating or completing `qa_evidence_EPIC-xx.md`.

The template has two parts (ST-35, BLG-GOV-201, v9.20). **Part 1** is the log skeleton: copy it into the new log and fill in only what is specific to the EPIC. **Part 2** is the guidance every log follows: result values, evidence-table rules, sign-off rules and addenda. Logs cite Part 2 and never copy it. Every field that `delivery_verification_prompt.md` STEP -1.3 and STEP 2.1–2.3, `quality_gate.yml` ("Verify QA Evidence": a `Date: YYYY-MM-DD` line) and `scripts/check_doq_signoff_staleness.py` read is in Part 1.

---

## Part 1 — Log Skeleton

````markdown
Owner: Director of Quality
Class: Planning Document (Class 4)
Status: Active
Last Updated: <date>

# QA Evidence — EPIC-xx: <title>

**EPIC:** EPIC-xx — <title> · **Cycle:** <cycle_id> · **Sprint goal:** `sprint_goal.md`
**Test scenarios used:** <paths from `test_scenarios`, or "Derived from spec + AC">
**Rules:** `claude/system/templates/qa_evidence_template.md` Part 2 (result values, AC coverage, gates, sign-off formats).

| ST Item | Spec Reference | What was built | Acceptance criteria | Result | Deviations |
|---------|----------------|----------------|---------------------|--------|------------|
| ST-xx | <spec file#section> | <one line; commit> | <each AC: its evidence> | Pass | None |

**Checks:** AC coverage <ST-xx n, ST-yy n> · Frontend testing gate <N/A — no frontend-visible change, or Playwright IDs / staging date / backlog ID per AC> · Testing-gap consistency <none filed, or IDs> · Governance self-consistency <N/A, or `OPERATIONAL_GUIDE.md` x.y header, §14 self-row and Change Log agree> · AI evidence <only for an AI-touching story>

**QA test coverage:** Scenarios run: <every `test_scenarios` path for this EPIC, or "full suite, CI run <ID>", or "manual acceptance review"; scenario IDs alone or "the files above" are not enough (LL-v9.20-P4-01)> · Regression areas: <spec domains> · Known deviations: <None found — all stories' deviation checks completed with nothing to file, or refs>

## DoQ Sign-Off

- [ ] All acceptance criteria verified against canonical spec
- [ ] No unresolved P0 or P1 deviations
- [ ] Regression areas checked
- [ ] Direct URL construction (not via api.*) exposes its URL-base variable: <N/A or confirmed>
- [ ] Strategy values checked: <N/A — no stop/grace/ATR/exit/sizing logic touched, or ST-xx — §n>
- [ ] §25 checks (`shared_standards.md` §25): <`25.1: …`, `25.2: …`, `25.3: …` for each that applies, or `§25: not applicable`>
- [ ] Autonomous class (BLG-GOV-19, only when used): C1 all stories autonomous, no live interaction ✓ · C2 AC verifiable by code review and tests ✓ · C3 no `src/pages`/`src/components` change ✓ · C4 signer ✓
- Signed off by: <exact format from Part 2, Sign-Off Rules>
- Date: <YYYY-MM-DD, non-blank before the PR opens>
- Comments: <story-level authority sign-offs; CI conclusions per story (run IDs, head SHA); post-merge AC trackers>

## Merge Gate Confirmations

- **QA sign-off:** <who, where, when — or "no confirmation recorded">
- **Product Owner acceptance:** <who, where, when — or "confirmed by merge">
- **Merge:** <PR #, who, when, merge commit>
- **P1/P2 found defects filed during this EPIC:** <none, or ID — PO and DoQ acceptance and rationale>
- **Review finding accepted:** <only if the user accepts a blocking finding unfixed: agent F<n> - the user, YYYY-MM-DD, why>
````

Fill the `Merge Gate Confirmations` section on `main` once the PR has merged (`execution_prompt.md` STEP 4). Add an `## AI evidence` block under the table only when the detail does not fit in the row (Part 2, AI-Touching Story Evidence Addendum).

---

## Part 2 — Reference Guidance

### File Header Block

Every log starts with the four header lines in Part 1 (`Owner: Director of Quality`, `Class: Planning Document (Class 4)`, `Status: Active`, `Last Updated: <date>`).

### Consolidation Block

The consolidation block is everything in Part 1 above `## DoQ Sign-Off`: EPIC, cycle, sprint goal (a pointer to the cycle's `sprint_goal.md`, not its text), test scenarios used, one table row per ST item, the checks line and QA test coverage.

*(Result column: use "Pass", "Pass with notes", "Fail", "Pass_with_deviation", or "Pass, escalation open". "Pending DoQ" and "Awaiting QA" are pre-signing placeholders only — must be updated to "Pass"/"Fail" before sign-off block is completed. A story whose only open ACs were marked `post-merge` at seal is graded `Pass` (or `Pass with notes`), with the tracking item named in Comments (LL-v9.13-P3-03). Do not add a qualifier to the Result value (LL-v9.19-P4-01).)*

> **`Pass_with_deviation` (added v1.13, LL-v9.2-P4-01):** use when an AC was narrowed or partially unmet, the gap is disclosed transparently in this row's own comment/notes (not fabricated or silently omitted), and a confirmed backlog item tracks the remaining gap. The `Deviations` cell must name that backlog item. Treated as functionally equivalent to `Pass with notes` for verification purposes — not a `Fail` — and defaults to P3 severity unless the gap is later assessed as core-behaviour-incomplete. See `delivery_verification_prompt.md` §2.1.

> **`Pass, escalation open` (added v1.14, LL-v9.3-P4-02):** use when the AC's own literal wording is fully met (nothing narrowed or unmet), but a related, non-blocking escalation tracks a stronger evidentiary bar than the AC itself requires. The `Deviations` cell must name the open escalation ID (no backlog item is required, since nothing was narrowed or unmet). Treated as functionally equivalent to `Pass with notes` for verification purposes — not a `Fail` and not a deviation. See `delivery_verification_prompt.md` §2.1.
>
> **Disambiguation (added v1.15, LL-v9.4-P4-01):** `Pass, escalation open` is reserved for a named, open `ESC-*` record only. If a story's AC is fully met and the work merely surfaces a new, unrelated backlog item during its own execution (an incidental finding, not a tracked escalation), use plain `Pass` (or `Pass with notes`) with the backlog item cited in the `Deviations`/Comments cell instead — do not use `Pass, escalation open` for a backlog-item reference. Found live at `2026-09-14__release-v9.4`: `qa_evidence_EPIC-01.md`'s ST-05 row used `Pass, escalation open` but named `BLG-OPS-160` (a backlog item, not an `ESC-*` record) in its Deviations cell — non-blocking, corrected disposition guidance only, no verification-status impact.

*(Reconcile any partial per-item entries from STEP 3.1.C into this table. Do not duplicate — one row per ST item.)*

> **Requirement (OA-3/ST-03, elevated from advisory to hard requirement v1.7 — post-ship closure `2026-07-16__release-v7.3` STEP 8, Phase 4 lessons learnt):** Every AC in the backlog slice must appear in the evidence table — either as its own row, or explicitly named in a consolidated row's Evidence column (e.g. "Covers AC-01, AC-02, AC-03"). No AC may be silently absent from the table, even when it is functionally addressed elsewhere in the log (e.g. "What was built" narrative or "Regression areas checked"). This closes the gap found at `2026-07-16__release-v7.3` delivery verification, where an AC was addressed in prose but never listed in the evidence table itself.

> **Wording-only AC exception citation (ST-15, EPIC-03, v9.2, BLG-QA-109):** When an individual AC is wording-only (text content, no visual rendering/colour/layout claim) and its `Result` is marked `Pass` on the strength of code review alone rather than Playwright coverage or a recorded staging run, name the exception explicitly rather than leaving the evidence column silent on why no staging/Playwright evidence is attached — e.g. `"Pass — text/data-source-only change, no rendered-output difference; verified by code review per CLAUDE.md §2's FI-P3-02 exception."` This mirrors phrasing already used ad hoc in prior EPICs (e.g. `qa_evidence_EPIC-02.md`, `2026-08-05__release-v8.3`) before this note existed to standardise it. **This is narrower than, and independent of, the BLG-GOV-19 Autonomous Class block below:** FI-P3-02 applies per-AC, inside a story that may otherwise contain visual/layout/interaction ACs still requiring Playwright or staging evidence — it does not exempt the rest of that story's or EPIC's observable ACs, and does not by itself make the EPIC eligible for the Autonomous Class Sign-Off Block (Criterion 3's frontend-file detection rule still applies independently). Any AC involving visual rendering, colour, layout, or interaction timing is never eligible for this substitution, regardless of how small the change looks.

### Row Style

One story, one short row (BLG-GOV-436). "What was built" is one line and the commit. The acceptance criteria column gives, for each AC, a pointer to its evidence: a test name, a run ID, or "met (read back)". It is not a narrative: how the work was done belongs in the commit message, and a finding belongs in `Comments` or a backlog item.

- **Good:** `| ST-41 | data_model.md DS-39 | Failed index downloads no longer count as a ranking. a1b2c3d4 | AC 1: test_failed_download_is_not_valid. AC 2: met (read back) | Pass | None |`
- **Bad:** `| ST-41 | data_model.md | We first looked at how the ranking was stored and found that the download could fail without an error. After trying two approaches we … (600 characters) | All criteria are met, as described above | Pass | None |`

`python3 scripts/report_qa_log_size.py claude/cycles/<cycle_id>` prints bytes per story for each log and compares the cycle with v9.19 (target: at least 30% fewer). It is advisory; run it before sign-off and shorten a log that it marks.

### Criteria Not Met as Written

When an AC is not met, is met only in part, or is met in another form than its text says, use these words, so that the close finds it (`execution_prompt_appendix.md` §5.1 row 4):
- before sign-off: grade the row `Pass_with_deviation` (or `Fail`) and start the `Deviations` cell with `AC <n>`;
- after the merge, in a post-merge line: `- **ST-xx AC <n>: not met as written.** <what is true instead>. Ruling: <who, date, decision>. Tracker: <ID or none>`.

**QA test coverage** carries three fields: scenarios run, regression areas checked, and known deviations.

> **Wording note (ST-24, EPIC-06, v8.6, BLG-GOV-296):** the line above reads "Known deviations" (checks performed), not "Known deviations filed" — `execution_state.json`'s per-story `deviations_filed: true` means the deviation *check* completed, not that a deviation was necessarily found/filed (see `shared_standards.md` §16.15). Using "None found — all deviation checks completed" instead of a bare "Known deviations filed: None" avoids reading as contradictory next to every story row's `deviations_filed: true`.

### Standard Sign-Off Block

The DoQ sign-off in Part 1 is the standard block. The three checkboxes Delivery Verification STEP 2.3 counts are the first three; the URL-base, Strategy values and §25 lines are conditional and are never deleted (write N/A, or `§25: not applicable`).

**Sign-Off Rules**

> **Authoring note:** When completing the sign-off block, update all AC table rows from "Pending"/"Awaiting QA" to "Pass" or "Pass with notes" in the same edit. Sign-off block and AC table must be consistent.
> **Date field requirement:** The `Date:` field must be non-blank before the PR can be opened and before the merge gate runs. Fill in the date when signing off, not at sprint close.
> **Signer format requirement (v6.3 Phase 4 LL, applied v6.4 post-ship closure):** The `Signed off by:` value must be exactly one of: `Director of Quality`, `Sprint Execution Engine (autonomous class)`, or `Sprint Execution Engine (agent-mediated, <Role Name> role — §X.Y)` (or one of the two delegated-QA aggregate formats below). No other format is compliant — Tier 2 sign-off format flags at Delivery Verification STEP -1.3 are triggered by deviation from these exact strings.
> **Separate reviewer required:** any sign-off not given by the human Director of Quality, the autonomous class included, needs a `quality-verifier` record for this code in `reviews/` (`scripts/check_independent_signoff.py`). Fill in the block after the review, never before.
> **Agent-mediated provenance requirement (v7.5 Phase 4 LL, applied v7.5 post-ship closure):** When Director of Quality sign-off is performed by the engine acting in the Director of Quality role under explicit user direction (rather than by a human), the `Signed off by:` field **must** use `Sprint Execution Engine (agent-mediated, Director of Quality role — §5.3)` — not the literal `Director of Quality` string. This makes true signer provenance visible directly in the sign-off field itself rather than relying on cross-referencing `sprint_close.md` prose. The literal `Director of Quality` string is reserved for an actual human sign-off.
> **Post-open CI-fix restatement requirement (LL-v8.5-P4-01, 2nd carry-forward, applied v8.6):** When a story's PR required a post-open CI-triggered fix (PR opened, CI failed, a fix commit was then pushed), the `Comments:` field must restate the specific final CI run confirming green — the run ID or "all N checks green," plus the `head_sha` actually tested — not just record that the fix was applied. "Fixed in a follow-up commit; re-run pending" alone does not satisfy this requirement once the re-run has actually completed. **Applies per CI-triggered fix, not once per EPIC (LL-v8.7-P4-01, applied v8.7):** when an EPIC contains multiple stories and more than one independently required a post-open CI-triggered fix, each such story's own `Comments:` field must carry its own restatement — satisfying the requirement for one story in the EPIC does not satisfy it for a sibling story's separate post-open fix.

- **URL-base line (conditional):** for any frontend component making direct URL construction (not via api.* wrapper): confirm the URL-base variable is exposed on the imported object

> **Delegated-QA sign-off pattern (BLG-GOV-69/74):** When individual stories within an EPIC used the `delegated_qa` delegation class (each story signed off by its domain owner, not the Director of Quality directly), two valid sign-off formats are accepted for the EPIC-level DoQ sign-off block:
>
> **Format (i) — Individual sign-off:**
> - Signed off by: Director of Quality
> - Date: YYYY-MM-DD
> - Comments: Story-level sign-offs provided by [owner names] for [N] stories; reviewed and acknowledged in aggregate.
>
> **Format (ii) — Aggregate acknowledgement:**
> - Signed off by: Director of Quality: Confirmed — [owner] ([N] stories), YYYY-MM-DD
> - Date: YYYY-MM-DD
>
> Both variants are valid. The `Date:` field must be non-blank in both formats before the PR can be opened and before the merge gate runs. The EPIC-level DoQ block is always required even when per-story sign-offs have been collected — it represents the Director of Quality's acknowledgement of the aggregate evidence.

### Strategy-Values DoQ Line (ST-36, BLG-GOV-370, EPIC-06, v9.11)

The Standard Sign-Off Block's **Strategy values checked** line is conditional: it is completed whenever any story in the EPIC touches stop, grace, ATR, exit or position-sizing logic (code, a displayed value, a test oracle, or a spec that states one). For each such story, name the `strategy_rules.md` section(s) its values and formulas were checked against (§5 initial stop, §6 grace, §7 trailing stop, §8 exits, §9 lifecycle states, §10 risk, §11 production parameters, as applicable). It exists because v9.9's ST-01 consolidated the ATR code without anyone noticing the on-load path read editable multipliers: nothing in the sign-off asked for the values to be compared with the rules. Leave the line as `N/A — no stop/grace/ATR/exit/sizing logic touched` when no story qualifies; never delete it. The same line applies to the BLG-GOV-19 autonomous-class block below when its EPIC qualifies.

---

### Flaky-Test Disposition Addendum (ST-19, BLG-QA-172, EPIC-05, v9.6)

When a test is found flaky during DoQ sign-off (or at any other point QA evidence is being assessed), use this decision framework rather than handling the occurrence ad hoc:

1. **Single, unreproduced failure (not yet confirmed flaky):** retry once in the same CI run/PR before treating it as anything more than a possible one-off infra blip. Do not quarantine on a single occurrence — quarantining requires the confirmation step in (2).
2. **Confirmed flaky (fails intermittently — same test, same code, same environment sometimes passes and sometimes fails — and the failure is confirmed unrelated to the PR's own diff, e.g. by re-running in isolation or on `main`):** quarantine immediately using the existing mechanism — see `docs/testing/flaky_test_quarantine_process.md` for the required `test.fixme('FLAKY-QUARANTINE: <reason> — tracked in BLG-QA-<id>')` tag format, and file (or reuse) a tracking backlog item in the same commit as the quarantine. Do not let a confirmed-flaky test block merge of unrelated work.
3. **Deterministic failure, not actually flaky:** if the same test fails the same way every time, or the failure correlates with the PR's own diff, this is a real regression, not flakiness — fix the regression (or the test) now. Do not quarantine as a way to avoid investigating; `docs/testing/flaky_test_quarantine_process.md` explicitly excludes this case from the quarantine mechanism.
4. **No quarantine without a tracked follow-up:** an untracked quarantine (a `test.fixme` with no `BLG-*` reference) is a process violation, enforced in CI by `tests/test_flaky_quarantine_format.py`.

**Cross-reference (confirmed correct as of 2026-09-22, per this story's own AC-2):** the quarantine *mechanism* itself (the `test.fixme`/`FLAKY-QUARANTINE:` tag format, backlog cross-reference requirement, and CI enforcement) already shipped — `docs/testing/flaky_test_quarantine_process.md` (BLG-QA-117, EPIC-10, v7.8, Status: Canonical) — and is what step 2 above uses. `BLG-QA-75` (Playwright flake-rate tracking, consolidated) is a **separate, still gate-conditional** item: its lightweight quarantine-list/log scope is superseded by the mechanism above (a live per-test tag is a better source of truth than a separate hand-maintained log — see `docs/testing/flaky_test_quarantine_process.md` §Review Cadence for how quarantined tests are surfaced at each `groom backlog` pass), and its broader CI-pipeline-integrated flake-rate *tracking* scope remains gated on the first demonstrated flaky-test incident (not yet met — `docs/testing/flaky_test_quarantine_process.md` §Currently-Known Flaky Tests records none identified at time of writing). This decision framework governs an individual disposition call at sign-off time; it does not itself trigger `BLG-QA-75`'s gate — building the fuller CI-integrated tooling remains a separate question from disposing of one flaky test found during review.

---

### AI-Touching Story Evidence Addendum (ST-14, BLG-QA-183, EPIC-03, v9.8)

An AI-touching story is one whose acceptance criteria depend on the behaviour of a live-model call (chat, briefing, debrief, or trade-plan generation endpoints) or on the wording of a prompt template that governs one. Prior AI-touching stories (e.g. `BLG-AI-06`) reached DoQ sign-off with observable ACs recorded as staging-only, with no standard evidence shape for the AI-specific parts — reviewers had no fixed place to look for "did this change the prompt, and was the change checked against the §13 boundary."

For any AI-touching story, add the following two lines to its row's evidence (in the `What was built` cell, or as a dedicated `AI evidence:` line directly under the evidence table if the detail doesn't fit inline):

1. **Prompt-template version:** the `PROMPT_VERSION`/`prompt_version` value the story's change is recorded under (e.g. `gemini_service.py PROMPT_VERSION v3.0`), or `"unchanged"` if the story does not touch a prompt template at all. If the story *does* edit a covered template's text, this value must differ from the pre-change value — see `tests/test_ai_prompt_template_golden_fixtures.py` (ST-09, BLG-AI-07).
2. **Boundary-language sample:** one representative sample of the actual (or, if no live API access, illustrative) generated text this change produces or affects, with a one-line note on whether `scripts/run_ai_output_boundary_sample_audit.py`'s `scan_prescriptive`/`scan_prediction` checks were run against it and the result.

This addendum does not replace the observable-AC Playwright/staging evidence requirement (CLAUDE.md §2) for any AC that is itself frontend-visible — it is additive, covering the AI-specific evidence gap only.

---

### Mixed-Class EPIC Signer Format Note (ST-11 / LL-v5.2-P4-01)

When an EPIC contains **both** `delegated_backend` (or `delegated_frontend`) stories AND `autonomous` stories in the same EPIC:

- The sign-off block `Signed off by:` field **must** use the exact format:
  ```
  Sprint Execution Engine (agent-mediated, <Role Name> role — §5.3)
  ```
  where `<Role Name>` is the agent role that cleared the sign-off (e.g. `Head of Engineering`, `Cybersecurity & Trust Lead`, `Infrastructure & Operations Owner`).

- For multiple authority sign-offs in the same EPIC, list all on separate lines:
  ```
  Sprint Execution Engine (agent-mediated, Cybersecurity & Trust Lead role — §5.3)
  Sprint Execution Engine (agent-mediated, Head of Engineering role — §5.3)
  ```

- The BLG-GOV-19 autonomous class format (`Sprint Execution Engine (autonomous class)`) is only valid when **all** stories in the EPIC are `autonomous` with no `delegated_*` classification. A single `delegated_backend` story in the EPIC disqualifies the autonomous class — use the agent-mediated format above.

- **Rationale:** This prevents ambiguity at delivery verification about which authority cleared which story's AC, especially when one authority covers multiple stories.

---

### BLG-GOV-19 Autonomous Class Sign-Off Block

Use this block ONLY when all four qualifying criteria in `execution_prompt.md §3.2.A` are met. In a log, Part 1's one-line `Autonomous class` checkbox records it; this full form defines each criterion.

```
**Autonomous class eligibility check (BLG-GOV-19):**
- [ ] Criterion 1: All stories in this EPIC have `delegation_class: autonomous` — ✓ / ✗
- [ ] Criterion 2: All AC verifiable by code review alone — no observable UI behaviour, no staging run required — ✓ / ✗
- [ ] Criterion 3: No frontend-visible change — confirm no React page or UI component was created or modified (check `src/pages/` and `src/components/`) — ✓ / ✗
  - **Detection rule (BLG-GOV-135 — execution_prompt.md §3.2.A):** if any story in this EPIC creates or modifies a file under `src/components/**` or `src/pages/**`, this criterion is automatically unmet and the autonomous class path is unavailable, regardless of Playwright test coverage.
  - **Criterion 3 fail-path:** If any story in this EPIC has observable AC (frontend-visible change, UI rendering, user interaction) — autonomous class does not apply regardless of Playwright test coverage. Use the Standard Sign-Off Block above instead; record Playwright test file references in the DoQ Comments field.
- [ ] Criterion 4: Engine signer field populated as "Sprint Execution Engine (autonomous class)" — ✓ / ✗

- Signed off by: Sprint Execution Engine (autonomous class)
- Date: <today's date — must be non-blank>
- Comments: Autonomous class sign-off — all four qualifying criteria met (all stories autonomous, all AC code-review-verifiable, no frontend changes, engine signer populated).
```
