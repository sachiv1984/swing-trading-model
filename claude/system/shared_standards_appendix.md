**Owner:** Head of Specs Team
**Class:** Governance Document (Class 6)
**Status:** Active
**Version:** 1.0
**Last Updated:** 2026-12-29 (sprint execution `2026-12-22__release-v9.21` ST-84, BLG-GOV-383 — created: full text of 13 situational sections and the background to four more, moved from `shared_standards.md`)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Shared Standards — Appendix

Companion to `claude/system/shared_standards.md`. Each section below is the full text of the section with the same number there. The core states the rule and says when to read the full text. Where the two differ, the core governs.

---

## 6.1 CI Failure Diagnosis and Workflow-Authoring Guidance (lessons-learnt deferred patches, `2026-08-05__release-v8.3` Phase 3 friction items 3–4, resolved 2026-08-07)

**Infra-outage vs real-failure classification:** Before treating a red CI check as a code regression, run `python3 scripts/check_ci_infra_outage.py --run <run-id>` (or `--pr <pr-number>` to list runs first). It scans job logs for known GitHub-side infrastructure-failure signature strings (`"Failed to resolve action download info"`, `"Error: Service Unavailable"` at the action-setup phase, and cancelled-with-no-`startedAt` queue-timeout patterns) and reports a classification per job — `infra_outage`, `real_failure_candidate`, or `inconclusive`. It also detects the "stuck rerun" symptom: `gh run rerun` returning `"workflow file may be broken"` while the run itself is still `queued`/`in_progress` is an outage symptom, not a real workflow-syntax problem — do not edit the workflow file in response to that message alone. This is a read-only diagnostic; it never retries or reruns anything itself. Extend `INFRA_SIGNATURES` in the script only when a new pattern is confirmed against a real, `githubstatus.com`-documented incident — do not add speculative signatures.

**Safe retry when a rerun attempt is stuck:** If `gh run rerun` on an already-attempted run reports the stuck-rerun symptom above, do not keep retrying the same run. Push an empty retrigger commit on the affected branch (`git commit --allow-empty -m "[EPIC-xx] Retrigger CI after GitHub Actions outage"`) to obtain a clean run on a fresh SHA instead of continuing to fight the stuck run-side state.

**`pipefail`/`tee` exit-code capture:** GitHub Actions `run:` steps default to `bash -e {0}` (errexit only) unless `shell: bash` is explicitly declared on the step or job — this silently defeats the common `cmd | tee output.log; echo $?` pattern for capturing a piped command's real exit code, since without `pipefail` the pipeline's exit status is that of the *last* command (`tee`, which almost always succeeds) rather than `cmd`. Any new workflow step that pipes a command through `tee`, `grep`, or similar for log capture while still needing the original command's exit code must either: (a) declare `shell: bash` on the step so `set -o pipefail` conventions apply consistently, or (b) capture the exit code explicitly via `${PIPESTATUS[0]}` (bash) immediately after the pipeline, not via a bare trailing `echo $?`. Check this whenever authoring or reviewing a new `.github/workflows/*.yml` step that pipes command output.

---

## 9.1 Version/state header cross-check — full wording and history

**§9.1 Version/state header cross-check (meta-review pattern, `2026-07-10__scheduled` — Type A Governance Drift recurring 3+ times across 2 cycles: `scored_initiatives.md` unbounded accumulation, `OPERATIONAL_GUIDE.md` header lagging its own Change Log table on 4 occasions, a backlog gate-field-label synonym silently excluded from an automated scan; recurred a further time at AUD-2026-07-14 despite this note, root-caused to the note covering the Change Log top row but not the §14 field-table's own summary row):** Before any edit that bumps a document's own `**Version:**`/`**Last Updated:**` header field, or before any step that is documented as "overwrite" rather than "append," apply this checklist:

**Mechanical enforcement note (added v3.18, AUD-2026-07-20-001 — 3rd recurrence of this exact pattern despite the v3.10 and v3.16 prose strengthenings above):** This checklist has now failed under real load twice since it was written (`OPERATIONAL_GUIDE.md` §14's self-row drifted 3 versions behind between the v3.16 fix and AUD-2026-07-20). Any governance commit that bumps `OPERATIONAL_GUIDE.md`'s header `**Version:**` must additionally pass a mechanical check — via the repo's `commit-check` skill — comparing that value against the §14 field-table's own `| Version | X |` row before the commit lands. Do not rely on this checklist alone a fourth time.

---

## 11.1 STEP -1.7-Class Prompt Change Log Gap Detection (date-scan method, v3.24, BLG-GOV-257)

Any STEP-numbered check across the governance prompts that needs to find "the most recently logged transition for file X" in `prompt_change_log.md` (the pattern used at Sprint Planning STEP -1.7 and equivalent hygiene advisories elsewhere) **must** use the date-scan method below, not a file-position shortcut.

**Why file position is unsafe:** `prompt_change_log.md` is not uniformly ordered. A contiguous block was written prepended-newest-first (per the v3.9→v3.10 `sprint_planning_prompt.md` fix), but it sits above an older historical backfill written in ascending chronological order that runs to the end of the file. A filename's true latest row can therefore be either the first `grep` match or one further down the file — `grep "<filename>" | head -1` silently returns a stale row whenever the true latest entry landed in the older, ascending-ordered tail. This produced a confirmed false-positive "prompt change log gap" advisory for `sprint_planning_prompt.md` during `plan sprint 2026-07-24__release-v7.8` (current v3.13; the check reported last-logged v3.12 when v3.13 was in fact already logged further down the file, at what was then line 572).

**Method:**
1. `grep "<filename>" claude/system/prompt_change_log.md` — collect **every** matching row, not just the first.
2. Parse the `Date` column (leftmost, `YYYY-MM-DD`) of each matched row.
3. Select the row with the **latest date**. If two or more rows share the same latest date, take the one with the highest `vOLD→vNEW` target version (the version after `→`).
4. Extract that row's target version and compare against the prompt's current `**Version:**` header per the calling check's own gap-reporting logic.

Do not use `head -1`, `tail`, or any other file-position-based selection — position does not correlate with recency across the whole file, only within the single prepend-ordered block at the top.

**Consumers of this method:** `sprint_planning_prompt.md` STEP -1.7 (Hygiene advisories — Prompt change log gaps). Any future STEP that performs an equivalent "most recent logged transition" lookup must cite this section rather than re-deriving its own file-position-based logic.

---

---

## 12. Parallel EPIC Branch Merge Sequencing — why

**Why this matters:** Without this convention, a 4-EPIC sprint with parallel branches requires several conflict resolution rounds, each triggering a CI re-run (~3–5 minutes each). Cumulative latency: 30–60 minutes per sprint close. With this convention, conflict rounds are eliminated.

*Trigger: Friction Item 1, lessons_learnt_execution.md — cycle 2026-03-06__release-v1.9 Sprint 1. Confirmed by Head of Specs Team.*

---

## 12.1 Per-EPIC Execution State Mechanism (added ST-19, BLG-GOV-284, cycle `2026-08-03__release-v8.1`)

Each EPIC branch owns exactly one file, `claude/cycles/<cycle_id>/execution_state/EPIC-xx.json`, and writes only to it — never to any other EPIC's file, and never directly to the cycle-level `execution_state.json`. Schema: `claude/system/schemas/execution_state_epic_schema.json`. Cycle-level fields (`sprint_goal`, `backlog_slice_source`, `invoked_utc`, `mode`, `open_escalations`, `process_notes`, `sealed`, `sealed_utc`) live in `claude/cycles/<cycle_id>/execution_state/_cycle_meta.json`, owned by whichever EPIC is designated the structural-transition owner for that sprint (or the first EPIC to open, absent a designation).

`claude/cycles/<cycle_id>/execution_state.json` is a **computed, regenerate-on-read summary** — never hand-edited, never hand-merged. It is produced by `claude/system/scripts/generate_execution_summary.py <cycle_id>`, which reads `_cycle_meta.json` plus every `EPIC-*.json` present and unions them into the same shape the legacy shared file used, so Delivery Verification and Post-Ship Closure continue reading it unchanged. Regenerate it (Rule 3) after every EPIC merge. A git conflict on the generated file is resolved by re-running the generator on the merged `main`, not by manual reconciliation — the file has no independent authority of its own to merge.

**Adoption note:** A sprint may run a mixed transition — EPICs already executing under the legacy shared-file mechanism when this mechanism lands may complete under it; EPICs opening afterward adopt the per-EPIC mechanism. See the sprint's own `sprint_planning_notes.md §Multi-EPIC Execution Notes` for the designated cutover point, if any.

---

## 16.5 ideas_register.md — Status column, full wording

One of: `Submitted`, `Advancing`, `Parked-cycle-<n>`, `Rejected`, `Promoted-Added`, `Promoted-Backlog`, `Promoted-Rejected`, `Withdrawn`. **`Promoted-Added` also covers a STEP 5 debate that resolves into a governance/prompt process patch rather than a roadmap/backlog addition** (e.g. `IDEA-challenger-20260702-01` at `2026-07-06__scheduled`, `IDEA-pmo-lead-20260708-02` at `2026-07-08__scheduled`) — use `Promoted-Added` with the Step 5 column noting "resolved as process patch, not a roadmap/backlog item." (Clarified v3.10 — this reuse had occurred twice without being documented, a Type B friction item.) **`Promoted-Backlog`** is a distinct terminal status, set by `roadmap_prompt.md`'s STEP 5/9 disposition table for the `📋 Backlog (gate-conditional)` Step 4 outcome — idea lifecycle complete, tracked as a gate-conditional backlog item from here, without having passed through `Advancing`/STEP 5 debate. It is functionally terminal in the same sense as `Promoted-Added` (idea → tracked backlog item) but distinguishes "advanced directly" from "sent to backlog pending a gate condition." (Formalised v3.11 — added retroactively; the status had been in continuous use by `roadmap_prompt.md` for many cycles but was never added to this enum, which `ideas_housekeeping_prompt.md §6` and this table both need to classify it correctly. Root cause: `claude/cycles/2026-07-08__release-v6.8/lessons_learnt_closure.md` Advisory Summary.)

---

## 16.14 Last Updated Header-History Retention — background

**Problem:** Documents chain every prior revision into the `**Last Updated:**` header field as `<date> (<reason>); prior — <date> (<reason>); ...`, with no depth or age limit, so the field grows on every touch until it dwarfs the content. The rule first covered Class 4 only; after `backlog.md`'s chain reached 56 entries (~32,000 characters) on 2026-08-07, it became universal — see below.

**Applies to:** Any document, of any Class, that uses the chained `**Last Updated:**` pattern at all — not just Class 4. This is now a CLAUDE.md §2 always-active non-negotiable, not an engine-specific write step, precisely because the prior narrower scoping (naming specific files/engines) is what let the pattern go unenforced everywhere else. A document that instead uses a dedicated `## Changelog` table or companion `claude/system/changelogs/*.md` file (per §11's `prompt_change_log.md` convention and the 2026-05-09 modular prompt refactor) is not exempt because of its Class — it is exempt because that structured, append-only storage is a different field serving a different purpose, and is not at risk of header-field bloat. A document with a bare single-line `**Last Updated:** <date>` field (no chaining) is already compliant and needs no action. `docs/specs/Specs_Index.md` (Class 1, Authoritative) is chaining directly in its header with no Changelog table of its own — this is filed as a structural follow-up (see backlog) rather than fixed in place, since giving it a proper Changelog table is a bigger change than a truncation.

---

## §16.15 `deviations_filed` Field Meaning (ST-24, EPIC-06, v8.6, BLG-GOV-296)

**Problem:** `execution_state.json`'s per-story `deviations_filed` boolean was documented nowhere outside `execution_prompt.md` STEP 3.1.A's inline prose (step 10), and not in the JSON schema (`claude/system/schemas/execution_state_schema.json`) or here in `shared_standards.md` at all. Read in isolation, the field name implies "a deviation record was filed for this story" — but the engine sets it `true` on **every** `done` story, including the (large majority of) stories where the deviation check ran and found nothing to file. This created a real, observed inconsistency: a `qa_evidence_EPIC-xx.md` consolidation block's "Known deviations filed: None" prose line coexists with every story row in the same file showing `deviations_filed: true` in `execution_state.json` — internally consistent once the field's actual meaning is known, but contradictory-looking to a reader who hasn't seen `execution_prompt.md`'s inline clarification.

**Actual, current meaning (canonical, this section):** `deviations_filed: true` means **"the deviation check was performed for this story, whether or not a deviation was found and filed as a result"** — not literally "a deviation record exists." A story where no deviation was found still sets `deviations_filed: true`, because the *check* is complete; a story where a deviation *was* found and filed also sets `deviations_filed: true`, with the actual filed deviation reference recorded separately (in the canonical spec's Known Deviations section, and cited in the `qa_evidence_EPIC-xx.md` row for that story). To find out whether a specific story actually has a filed deviation, read that story's `qa_evidence_EPIC-xx.md` row / spec's Known Deviations section — never infer presence-or-absence of a deviation from this boolean alone.

**Why this shape, not a rename:** Renaming the field (e.g. to `deviation_check_performed`) would be the semantically cleaner fix, but is out of scope for this documentation-alignment story — it would require a coordinated schema migration across every prior cycle's sealed `execution_state.json` records, every prompt file referencing the field name, and `execution_state_schema.json` itself, which is a larger structural change than a doc clarification. This section documents the field's real, current, intentional behaviour so no qa_evidence log or schema reader is misled by the name alone going forward — a rename remains a legitimate future backlog item if the naming friction recurs.

**Applies to:** `execution_state.json`'s `epics.<EPIC-xx>.stories.<ST-xx>.deviations_filed` field, written by `execution_prompt.md` STEP 3.1.A step 10/10a and read by Delivery Verification and Post-Ship Closure. `execution_state_schema.json` carries a matching `_deviations_filed_note` alongside this section (kept in sync — this file is the canonical explanation per §16's own stated purpose; the schema note is a pointer back here, not a duplicate).

---

## §16.16 Sandbox Access Constraint Disclosure Block (BLG-GOV-313, v8.9, Head of Specs Team direct action resolving `ESC-CLOSE-20260821-02`)

**Problem:** This agent's execution environment ("this sandbox") has no live network path to the system's staging or production infrastructure. When a story's acceptance criterion can only be fully verified against one of those live systems, the engine executes the best available substitute instead — but with no canonical statement to point to, each `qa_evidence_EPIC-xx.md` entry hitting this recurring constraint independently re-derives its own disclosure prose. First flagged at `2026-08-12__release-v8.7` Phase 4 (`lessons_learnt_cycle.md` friction item 2): three unrelated stories in the same cycle (ST-07/`BLG-BE-96`, ST-13/`BLG-SEC-30`, ST-15/`BLG-OPS-139`) each disclosed the identical underlying constraint with slightly different wording ("best-available-proxy", "same constraint class as ST-07", "no live Render dashboard access in this sandbox"). Carried unresolved across two further cycles (`2026-08-14__release-v8.8`, `2026-08-17__release-v8.9`) before being applied here at `ESC-CLOSE-20260821-02`.

**Canonical constraint statement:** This agent session runs in a sandboxed environment with no live network access to this system's staging or production infrastructure — no live database connection, no live hosting-platform dashboard/deploy-log access (Render or equivalent), and no live external API credentials (Claude/Gemini, Alpaca, Telegram, Yahoo Finance, or equivalent) beyond what a story's own committed code can exercise through mocked or fixture-driven test paths. An acceptance criterion that can only be verified against a genuinely live instance of one of these systems cannot be brought to a fully-verified result within this sandbox. The best available evidence in that case is a **best-available-proxy execution**: real code, real logic, validated against the nearest available substitute (a mocked call site, a synthetic dataset, a prior staging/production log excerpt, or a structural code-path audit) rather than a live round-trip. A best-available-proxy execution is not full closure of a live-access-requiring AC — it is the disclosed, honest ceiling of what this sandbox can verify, distinct from (and weaker than) a genuine live-verified reading.

**Stable disclosure IDs** — cite the relevant one(s) in a `qa_evidence_EPIC-xx.md` entry's Comments/Notes column instead of re-deriving prose each time:

| ID | Constraint |
|----|-----------|
| `SBX-NO-LIVE-DB` | No live staging/production database connection |
| `SBX-NO-LIVE-STAGING` | No live staging/production hosting-platform dashboard, deploy log, or console access (Render or equivalent) |
| `SBX-NO-LIVE-EXTERNAL-API` | No live external API credentials beyond what committed test/mock fixtures exercise (Claude/Gemini, Alpaca, Telegram, Yahoo Finance, or equivalent) |

**Usage:** When an AC can only be closed with genuine live access to one of the systems above, cite the relevant ID (e.g. *"SBX-NO-LIVE-DB — see `shared_standards.md` §16.16"*) in the `qa_evidence_EPIC-xx.md` entry's Comments/Notes field, alongside the story-specific detail of what was actually done as the best-available-proxy. This does not change what counts as verified — a best-available-proxy execution is still not full closure of a live-access-requiring AC — it only standardises how that gap is *described*, so different stories hitting the same recurring constraint read consistently instead of each inventing new wording.

**Applies to:** Any `qa_evidence_EPIC-xx.md` entry, `DEV-*` deviation note, or backlog item citing a live-access limitation as the reason an AC could not be fully closed within a Sprint Execution session.

---

## §16.17 "Signed off by: PENDING" Placeholder Convention (ST-20, EPIC-04, v9.1, BLG-GOV-310)

**Problem:** Some Class 3 (Operational Record) docs carry a static `Signed off by: PENDING` field even after the actual sign-off has genuinely happened — the sign-off is recorded only in the separate `qa_evidence_EPIC-xx.md` consolidation log that produced the doc, not propagated back into the doc's own sign-off block. A reader opening the doc directly (not the `qa_evidence` log) sees an apparently-unresolved sign-off gate, even though the work was in fact reviewed and accepted.

**Convention:** A standalone document (any Class 3 Operational Record, or equivalent, produced as part of a story's deliverable) that does **not itself own the authoritative sign-off gate** for that story — because the real gate lives in that story's `qa_evidence_EPIC-xx.md` entry — must not leave a bare `Signed off by: PENDING` field with no further context. Use one of:

1. **Point back to the authoritative gate (preferred for most cases):**
   ```
   Signed off by: PENDING — see agent-mediated review in qa_evidence_EPIC-xx.md
   ```
   This is the pattern already in live use (confirmed at `docs/security/npm_audit_baseline_review_2026-08-16.md`, `docs/ops/test_environment_parity_check_2026-08-16.md`, `docs/ops/endpoint_test_coverage_audit_2026-08-16.md`) — this section formalises it as the canonical convention rather than leaving it an undocumented, independently-reinvented pattern.
2. **Remove the field entirely** when the document does not itself need a sign-off gate at all (e.g. a pure data/measurement record whose only sign-off requirement lives at the EPIC-consolidation level) — do not carry a field with no meaningful state to hold.

**Applies to:** Any Class 3 (or lower) document produced by Sprint Execution, Delivery Verification, or Post-Ship Closure whose sign-off is authoritative in a separate `qa_evidence_EPIC-xx.md`/`verification_report.md`/`closure_record.md` entry, not in the document itself. Does **not** apply to `qa_evidence_EPIC-xx.md` itself, or any document whose own sign-off block IS the authoritative gate (e.g. the Standard Sign-Off Block per `qa_evidence_template.md`) — those must never carry an unresolved `PENDING` value; that case is a genuine gate failure, not a documentation convention.

---

## 17. `.claude/skills/` Write Authority (BLG-GOV-167)

No governed engine's declared Write Scope (§7 pattern, `claude/system/shared/governance_preamble.md §Write-Scope`) includes `.claude/skills/`. Skill files (`.claude/skills/**/SKILL.md`) are process tooling that sits adjacent to, but outside, the five governed routines — they are invoked directly by the user or by Claude Code's skill dispatch, not by any of the phase engines.

Background (why §17 exists): moved to `changelogs/shared_standards_changelog.md` (v3.42 entry).

**Provision:** The **Head of Specs Team** holds standing write authority over `.claude/skills/**`, independent of any single engine's per-run Write Scope. This authority may be exercised:
- Directly, at any time, without opening a governed cycle — skill files are process tooling, not release-scoped artefacts.
- As part of a sprint story (e.g. an EPIC-02-style governance-hardening story), in which case the story's own Write Scope entry for `claude/system/`-class files extends to cover the specific `.claude/skills/` path named in the story's acceptance criteria.

**Compliance rule:** Any commit that edits a file under `.claude/skills/` must be authored or reviewed by the Head of Specs Team (directly, or via delegated sprint-story execution under this provision). No other role may modify `.claude/skills/` content.

This closes the 3-cycle carry-forward escalation `ESC-CLOSE-20260706-01`.

**`CLAUDE.md` write authority (companion provision, added AUD-2026-07-10-001):** No governed routine's declared write scope currently includes `CLAUDE.md` itself — confirmed absent from `roadmap_prompt.md`'s write-scope text. This has left a structurally identical patch (a `CLAUDE.md` §6 Governance File Edit Checklist amendment) carried unresolved across 5 consecutive scheduled-rebalance cycles (2026-07-01 through 2026-07-10) for the same reason `.claude/skills/` was stuck before this section resolved it. The **Head of Specs Team** holds standing write authority over `CLAUDE.md`, independent of any single engine's per-run Write Scope, exercisable directly or via delegated sprint-story execution. This is not a routine invocation and does not require a `[GOVERNANCE]`-prefixed commit on its own, but any such edit must still comply with CLAUDE.md's own §6 Governance File Edit Checklist for any governance file it touches as a consequence, and should be recorded in the relevant cycle's `lessons_learnt` record once applied.

This closes the 5-cycle carry-forward `CLAUDE.md` §6 patch escalation, first raised at `2026-07-01__scheduled`.

**Now-horizon carry-forward version-label write (companion provision, added ST-09/BLG-GOV-240):** `roadmap_prompt.md` STEP 8.1 condition 1b treats a non-empty, un-versioned Now-horizon carry-forward heading in `current_roadmap.md` (e.g. "Unblocked carry-forward items (un-versioned — pending next `plan release`)") the same as an empty Now horizon, requiring a PO decision at the next rebalance. But relabeling that heading with a formal version label once Release Planning has actually adopted the carry-forward scope into a firm release previously required either waiting for a full `run roadmap` invocation, or an unauthorised out-of-band hand-edit — the same structural gap `.claude/skills/` and `CLAUDE.md` had before this section existed. The **Head of Specs Team** holds standing write authority to apply this specific, narrow edit directly — relabeling an existing un-versioned Now-horizon carry-forward heading in `current_roadmap.md` with the version label Release Planning has just confirmed for that scope — without opening a full `run roadmap` rebalance cycle. This authority extends **only** to the heading label itself and its directly adjacent version/date metadata; it does not extend to adding, removing, or reprioritising items within the section, which remains reserved to `run roadmap` / `plan release`. Record any such edit in the receiving release's `run_manifest.md` or `decisions--<cycle_id>.md` for traceability. This closes `BLG-GOV-240`.

---

## 18. Playwright Test Authoring Standard (BLG-GOV-123 — moved from `execution_prompt.md` §14)

When writing or updating Playwright tests in this project:

**Use `waitFor` patterns — not `networkidle`.**

`page.waitForLoadState('networkidle')` is unreliable on CI and is prohibited in new tests. Replace with:

- **`await expect(page.locator('selector')).toBeVisible({ timeout: N })`** — preferred; waits for a specific element that confirms the page/component has rendered.
- **`await page.waitForSelector('selector')`** — acceptable when `expect` is not available at the point of navigation.
- **`await page.waitForResponse(urlPattern)`** — when the test needs to confirm a specific API call was made.
- **`await page.waitForLoadState('domcontentloaded')`** — only in navigation helper functions where a specific element is unknown. Never in the body of a test scenario.

**Standard:**
1. Every `page.goto()` or `page.reload()` must be followed by an element-specific wait, not `networkidle`.
2. In test helper functions (e.g., `async function goto(page, hash)`), use `domcontentloaded` as the base wait only when no specific element is available.
3. `waitForLoadState('networkidle')` is never permitted in new test code. The QA Evidence sign-off block for any EPIC introducing new Playwright tests must confirm this standard was followed.

**Mock payload advisory (OA-02/CF-02):** Mock payloads must match the canonical API spec response shape. Before authoring mocks, read the relevant `openapi.yaml` path and use the documented response schema. Nested objects (e.g. `{data: {field: value}}`) must not be flattened in mocks. Mismatch = silent test failure in prod.

**Route ordering advisory (ST-11, v6.8, BLG-QA-64):** When registering multiple `page.route()` handlers for overlapping URL patterns (e.g. a generic catch-all plus a more specific handler for one path), Playwright evaluates handlers in reverse registration order (most-recently-registered first). A handler's `route.continue()` call sends the request onward to the real network — it does **not** fall through to an earlier-registered, more-specific handler. Use `route.fallback()` instead of `route.continue()` when the intent is to defer to a previously-registered handler for the same request. Register generic catch-all mocks **first**, specific mocks **last**, and use `route.fallback()` in any generic handler's non-matching branch.

**Backend `database` stub-isolation pattern (LL-v9.4-P3-01, post-ship closure `2026-09-14__release-v9.4` STEP 8, same-cycle application):** Any pytest test file that needs to reimport `backend/database.py` for stub/mock isolation must use the isolated-copy pattern — `importlib.util.spec_from_file_location` to load a private module instance, combined with a scoped `patch.dict` for the duration of the test — never a bare module-level `sys.modules.pop("database", None); import database`. A bare pop-and-reimport at module level permanently overwrites the shared `sys.modules["database"]` stub for the rest of the pytest session; because pytest collects and runs test files in alphabetical order, this silently leaks a real (unstubbed) `database` module into any later-collected test file that also imports it, producing a live Postgres connection attempt in a test that never touched the offending file. `tests/test_position_audit_log.py` is the canonical example of the correct isolated-copy pattern — cite it when authoring a new test with this need.

---

## 20. Dependency Vulnerability Scan Cadence (BLG-SEC-15, ST-04, EPIC-02, v8.5)

Dependency vulnerability scanning runs on three independent, overlapping cadences — no single one alone catches every gap the others close:

| Tier | Trigger | Tool(s) | Scope | Workflow / Prompt |
|------|---------|---------|-------|--------------------|
| 1 — Per-PR gate | Every PR + push to `main`/`develop` | `pip-audit` only | `backend/requirements.txt` | `.github/workflows/vulnerability-scan.yml` — HIGH/CRITICAL **blocks merge** |
| 2 — Pre-sprint check | Every `plan sprint` invocation (including `--dry-run`) | `pip-audit` only | `backend/requirements.txt` | `sprint_planning_prompt.md` STEP -1.8 — advisory, recorded in `sprint_planning_notes.md` §Pre-Sprint Vulnerability Scan |
| 3 — Scheduled re-scan | Monthly (1st of month, 07:00 UTC) + manual `workflow_dispatch` | `pip-audit` **and** `npm audit` | `backend/requirements.txt` **and** root `package-lock.json` | `.github/workflows/dependency-vuln-rescan.yml` — non-blocking; files/updates a GitHub issue (labels `security`, `dependency-scan`) for any finding not already present in `docs/security/dependency_vuln_baseline.json` |

Tier 1 and Tier 2 never run `npm audit`, and both are gated on human/CI activity (a PR being opened, a sprint being planned) — a dependency untouched by either in a given window could carry a newly-disclosed CVE unnoticed indefinitely. Tier 3 exists specifically to close that gap: it runs on a fixed calendar schedule independent of any other activity, and it is the only tier covering the frontend (`npm audit`) dependency tree at all.

**New-vs-known dedup:** Tier 3 does not re-file an issue for every run against the same already-known findings — `docs/security/dependency_vuln_baseline.json` tracks advisory IDs already surfaced (see the file's own header comment for the baseline-vs-accepted-risk distinction). Only advisory IDs absent from that file trigger a new issue. Analysis logic: `scripts/check_dependency_vuln_rescan.py`.

**Filed-item requirement:** Any new (not-in-baseline) HIGH/CRITICAL finding from Tier 3 results in a filed GitHub issue automatically (the CI-native equivalent of a backlog item — this workflow runs unattended on a schedule and cannot itself write to `claude/backlog/backlog.md`, which is governance-write-scoped to governed routines). Cybersecurity & Trust Lead triages the issue at the next convenient session, converting it to a formal `BLG-SEC-xx` backlog item via `/backlog-add` if it isn't resolved before then.

---

## 21. Deprecation Header Convention for Retiring API Endpoints (ST-18, EPIC-04, v9.2, BLG-GOV-244)

When an API endpoint is being retired (superseded by a replacement, or removed with no replacement), mark it in `docs/specs/api_contracts/*.md` at the point of deprecation — do not silently remove its `## METHOD /path` section, and do not wait until physical removal to document the change.

**Convention:** immediately below the endpoint's `## METHOD /path` heading, add:

```markdown
> **⚠ DEPRECATED (as of vX.Y, YYYY-MM-DD).** <One-line reason.> Superseded by: `METHOD /replacement-path` (or "No replacement — removed."). Scheduled removal: vX.Z (or "Not yet scheduled").
```

Rules:
- The deprecation marker is added in the **same commit** that stops recommending the endpoint for new use (e.g. the commit that ships its replacement, or the decision commit if there is no replacement) — not retroactively once removal is imminent.
- The endpoint's `openapi.yaml` entry gains `deprecated: true` in the same commit (OpenAPI's native deprecation flag), keeping the contract doc and the machine-readable spec in sync — this does not exempt the change from the existing OpenAPI Drift Detection gate (`CLAUDE.md` §2); a deprecated endpoint still requires both entries to exist and agree.
- "Scheduled removal" is a target release, not a hard commitment — if it slips, update the marker's version rather than silently missing it (this is not itself a hard gate; a slipped removal date without an updated marker is a spec-debt finding, not a CI failure).
- On actual removal: delete the `## METHOD /path` section and its `openapi.yaml` entry in the same commit, and add one line to `api_changelog.md` (per §21's sibling template, `api_changelog.md`'s own entry format — ST-23, this cycle) recording the removal and its original deprecation date for traceability.

This convention is referenced from `CLAUDE.md` §2's existing OpenAPI Drift Detection non-negotiable — a deprecation marker does not bypass that gate, it runs alongside it.

**Sign-off:** Head of Specs Team — Approved. Tying deprecation to the same commit as the replacement (rather than a separate later cleanup pass) is the right sequencing; it prevents the common failure mode where an endpoint quietly falls out of active use with no documented signal that new integrations should avoid it. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-08.

---

## 22. Governance-Cycle Wall-Clock Cost Logging Convention (ST-25, EPIC-04, v9.2, BLG-GOV-210)

**Purpose:** record how long a governed routine session actually took in wall-clock time, so future capacity/economics review (per `roadmap_prompt.md` STEP 7 Workforce Economics Gate) has real session-duration data rather than only story-count-based velocity (`claude/cycles/velocity_metrics.md` already tracks story throughput, not elapsed time).

**Convention:** every governed routine that writes a `run_manifest.md`, `cycle_record.md`, or equivalent Class 3 session record notes two timestamps in that record: `Session start (UTC)` and `Session end (UTC)`, captured via a real shell timestamp command (`date -u +%Y-%m-%dT%H:%M:%SZ`) at the actual start and end of the session — never estimated or narrated. Record the elapsed duration as a computed field (`end - start`), not re-typed by hand.

- **Session start:** captured at the routine's first write (STEP 0/-1 equivalent, whenever the manifest/record file is first created).
- **Session end:** captured at the routine's final write (immediately before the session's closing summary is produced) — if the session halts at a hard gate before reaching its normal end, record the halt point's timestamp instead and note `(halted, not completed)`.
- **Applied from:** the next cycle onward (this story does not retroactively backfill wall-clock times for prior cycles — no reliable source exists for a session's actual start/end time on already-closed cycles; retroactive backfill would be fabricated, not measured, data).

This is a logging convention only — it does not gate anything and has no pass/fail condition. Its value is purely as future input to workforce/economics review once enough readings accumulate to support a trend.

**Sign-off:** Head of Specs Team — Approved. Explicitly declining to backfill prior cycles (§ "Applied from") is the correct call — fabricated timestamps presented as measured data would be worse than no data at all. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-08.

---

## 23. `ensure_ascii=False` Convention for Governance JSON Writes (ST-21, EPIC-05, v9.7, BLG-GOV-331)

**Purpose:** a programmatic write to a governance JSON file (`.claude_current_state.json`, `execution_state.json`, and any other JSON file routinely carrying non-ASCII prose — em-dashes `—`, section markers `§`, curly quotes) must not silently re-escape every non-ASCII character into `\uXXXX` sequences on every write, which degrades diff quality and human readability far beyond the fields actually changed.

**Root cause:** moved to `changelogs/shared_standards_changelog.md` (v3.42 entry).

**Convention:** any programmatic write to a governance JSON file must pass `ensure_ascii=False` explicitly:

```python
json.dump(data, f, indent=2, ensure_ascii=False)
```

This preserves non-ASCII characters literally, keeping diffs minimal (only the semantically-changed fields appear as changed lines) and the raw file human-readable without needing to mentally decode escape sequences. Applies to `.claude_current_state.json`, every cycle's `execution_state.json`, and any other JSON file a governed routine writes that carries prose fields (as opposed to a pure data/config JSON file with no free-text content, where the distinction is moot).

**Sign-off:** Head of Specs Team — Approved. A one-line, mechanically-checkable convention is the right scope for this finding — it needs no engine STEP change, only a rule future writers (agent or human) see before writing. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-24.

---

## 24. `.claude_current_state.json` — `last_updated_utc` Write Convention (ST-34, EPIC-06, v9.8, BLG-GOV-342)

**Purpose:** `roadmap_prompt.md` STEP -1.6's state-age advisory ("State file not updated in >30 days — confirm active_cycle is current") reads `.claude_current_state.json`'s `last_updated_utc` field. Before this convention, the field did not exist at all, so the advisory's "absent" branch fired unconditionally on every single `run roadmap` invocation, regardless of how recently the state file had actually been touched — confirmed at `2026-09-19__scheduled` with `last_sync_utc` (a different, narrower field — see below) fresh.

**Convention:** any engine that writes `.claude_current_state.json` — regardless of which other field(s) that specific write touches — must set `last_updated_utc` to the real current UTC wall-clock time (e.g. via a shell `date -u +%Y-%m-%dT%H:%M:%SZ` call or language equivalent, not a narrated/estimated value — same derivation discipline already required of `execution_state.json`'s `blocked_since_utc`/`completed_utc` fields, `execution_prompt.md` §3.1.A step 4b / §3.1.B step 3) in the same write.

**Distinct from `last_sync_utc`:** `last_sync_utc` tracks a specific, narrower operation (an explicit `sync gh` / external-sync run — see `claude/schemas/state_field_owners.json`). `last_updated_utc` tracks *any* write to the file by *any* engine. Do not conflate the two, and do not infer one from the other.

**Ownership registry:** `claude/schemas/state_field_owners.json` maps every top-level field in `.claude_current_state.json` to the engine responsible for writing it, including this one. That file is tooling metadata (not a governance prompt) and may be updated directly as ordinary engineering work whenever a new field is added — see its own `_meta.maintenance` note.

**Validation:** `claude/system/state_schema.json` is the structural JSON Schema for `.claude_current_state.json` (field names/types/presence — distinct from `claude/system/lifecycle_schema.json`, the canonical state-machine definition of valid `status` values and transitions). Run `python3 scripts/validate_state_schema.py` to validate the live state file and report `last_updated_utc`'s computed age; not currently wired into any engine's preflight as a hard gate — advisory/manual use for now, same posture as other structural-drift detectors in this codebase (e.g. `check_specs_index_freshness.py`).

**Sign-off:** Head of Specs Team — Approved. Sprint Execution Engine (agent-mediated, Head of Specs Team role — §5.3), 2026-09-30.

---

## Change Log

See: [`claude/system/changelogs/shared_standards_changelog.md`](changelogs/shared_standards_changelog.md)
