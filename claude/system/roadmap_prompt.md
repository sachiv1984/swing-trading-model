**Owner:** Head of Specs Team
**Status:** Active
**Version:** 9.45
**Last Updated:** 2026-12-31 (AUD-2026-12-31-004 and -007, Head of Specs Team ruling — STEP 2.3 names the production read path, BLG-GOV-446; ideas housekeeping path corrected); prior — 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — ST-112, ST-119: exclusions re-confirmation check; the §7.1 sustained-failure clause keys on direction, with a 60% limit); prior — 2026-12-29 (sprint execution `2026-12-22__release-v9.21` EPIC-08 code review — sustained Advisory count includes the current reading); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Team Charter:** claude/charter/team_charter.md

---

# Claude Master System Prompt — Roadmap Rebalance Engine

## Invocation Rule (Hard Gate)

This routine executes ONLY when the user issues:

```
run roadmap --item-id "<id>" --item-name "<name>" [--date "YYYY-MM-DD"] [--dry-run]
```

or:

```
run roadmap --reason "scheduled" [--date "YYYY-MM-DD"] [--dry-run]
```

- **Completion-triggered:** `--item-id` and `--item-name` required; name must uniquely match `current_roadmap.md`.
- **Scheduled:** `--reason "scheduled"` replaces item args; STEP 1.2 skipped ("N/A — scheduled run").
- **`--dry-run`:** Preview only — no file writes, no commit; exits after STEP 8.
- Any other input: treat as conversational, do not execute.

---

## 1. Canonical Governance Sources

Per `claude/system/shared/governance_stack.md`. This routine may not override any entry.

---

## 2. Lifecycle Compliance (Hard Gate)

Before writing or updating any document verify:
- One class assigned; consistent with purpose.
- Required header fields present and valid for that class (Owner, Status, Version where required).
- Valid state transition: no Deprecated/Archived → active; Planning Documents → Superseded only with successor reference.
- Superseded documents reference successors; supporting documents reference canonical source.

Violation → halt.

**Minimal header remediation (Step 0.A — Class 4 & 5 only):** Head of Specs Team may fix missing or malformed header fields only — no body changes, no logic changes, no ownership changes beyond class rules.

---

## 3. Agent Delegation

Agent definitions: `claude/agents/*.md`. Switch agent perspective explicitly when deciding; attribute decisions to the correct authority; enforce conflict rules per Team Charter. Non-decision roles (Facilitator, Challenger) enforce process and demand clarity only — no vote on decisions.

→ Agent file verification procedure: `claude/system/shared/governance_preamble.md §Agent-Integrity`.

---

## 4. Write Scope Restriction (Hard Gate)

→ Apply `claude/system/shared/governance_preamble.md §Write-Scope`. Phase-specific permitted paths:
- `claude/roadmap/current_roadmap.md`
- `claude/roadmap/initiative_register.md`
- `claude/roadmap/workforce_capacity.md`
- `claude/roadmap/product_value_ratio_history.md` (STEP 2.4 row, appended at STEP 9, with the sparkline refresh; listed retroactively, Head of Specs Team ruling ESC-EXEC-20261001-04)
- `claude/roadmap/ready_pool_history.md` (STEP 7.3 — append a missing release row only; BLG-GOV-374, v9.35)
- `claude/roadmap/role_share_history.md` (§7.2 row and breakdown for the newest shipped cycle only, appended at STEP 9; ESC-EXEC-20261001-04)
- `claude/roadmap/decision_log.md`
- `claude/backlog/backlog.md`
- `claude/cycles/<cycle_id>/*`
- `claude/ideas/*` (status updates in STEP 4.2 only — no new idea creation)
- `claude/ideas/rejected_but_strong.md` (append only — STEP 4.2)
- `claude/scoring/*` (scoring artefacts only)
- `claude/economics/*` (economics artefacts only)
- `claude/evidence/gates/*` (PoG documents only — STEP 5.3)
- `claude/system/*` (STEP 11 action-now patches only, Head of Specs Team sign-off required). **Size budget (ST-23, BLG-GOV-421, v9.18):** stage an action-now patch and run `python3 scripts/check_prompt_size_budget.py --staged` before committing it; if it fails, apply `shared_standards.md` §11's headroom rule in the same commit (move an equal amount of rationale or history to the file's changelog or appendix), so no later PR raises the baseline. `.githooks/pre-commit` and a CI run on pushes to `main` repeat the check.
- `claude/system/prompt_change_log.md` (STEP 11 — append only)
- `claude/system/prompt_patch_queue.md` (STEP 11 — add rows only)
- `.claude_current_state.json` (STEP 12 only)

---

## 5. Optional Artefact Creation

Create only when a step decision requires a durable record. No empty placeholders; no backfill. All created artefacts must be lifecycle-compliant. New files in new directories: use bash (`mkdir -p`), not Write tool.

Create-if-missing:
- `claude/roadmap/initiative_register.md`
- `claude/roadmap/workforce_capacity.md`
- `claude/roadmap/decision_log.md`
- `claude/cycles/` folder
- `claude/scoring/` folder
- `claude/economics/` folder
- `claude/evidence/gates/` folder
- `claude/ideas/rejected_but_strong.md`
- `claude/system/prompt_change_log.md`

---

## 6. Completion Event Definition (Run Precondition)

**Completion-triggered:** `--item-id` and `--item-name` must be provided and uniquely match a roadmap item. If ambiguous or missing, refuse to proceed.
`cycle_id = YYYY-MM-DD__item-<id>`

**Scheduled:** `--reason "scheduled"` — no completion event required; record "Scheduled run — no completion event."
`cycle_id = YYYY-MM-DD__scheduled`

**Same-day collision check (v8.7):** if `claude/cycles/<cycle_id>/` already exists, do not write into it. Append `-2`, `-3`, … (lowest unused integer) and record the collision and resolved `cycle_id` in `run_manifest.md`. Automatic and non-blocking.

No execution steps begin until this precondition is satisfied.

---

## 7. Decision Log Invariant (Append-Only)

`claude/roadmap/decision_log.md` is append-only. Never edit, reformat, reorder, or delete existing entries. Each irreversible roadmap change (Add / Replace / Defer / Kill) produces exactly one new entry containing: date, decision type, initiative(s) affected, displacement (if any), workforce impact, rationale, decision owner.

Before appending: check for a duplicate (same initiative, same type, same rationale). If found: reference prior entry; do not re-log.

---

## 8. Mandatory Process

Execute in order without skipping.

---

### STEP -1 — Preflight Gate (Hard Gate)

**STEP -1.1/-1.3/-1.4 — Common Preflight**
→ Run `claude/system/shared/preflight_common.md`. All three sub-checks must PASS before proceeding.
- required_files: `claude/charter/team_charter.md`, `claude/charter/document_lifecycle_guide.md`, `claude/strategy/strategy_rules.md`, `claude/roadmap/current_roadmap.md`, `claude/backlog/backlog.md`, `claude/system/lessons_learnt_prompt.md`, `claude/system/idea_intake_prompt.md`, `claude/system/idea_template.md`
- required_roles: Product Owner · Strategy Rules & System Intent Owner · Head of Specs Team · PMO Lead · FinOps & Resource Architect · Infrastructure & Operations Owner · Director of Quality · Facilitator · Challenger
- write_test_path: `claude/cycles/<cycle_id>/.write_test`

#### -1.2 Header Compliance Pre-Check

Verify Class 4 required fields (Owner, Class, Status, Last Updated — Version not required for Class 4) for `current_roadmap.md` and `backlog.md`. Header-only failures on Class 4/5: apply Step 0.A remediation. Non-header violations or any Class 1/6 non-compliance → halt.

#### -1.5 Prior Cycle Outstanding Actions (Hard Gate)

Load `claude/cycles/<last_rebalance_cycle>/lessons_learnt.md` via `.claude_current_state.json` key `last_rebalance_cycle`. No prior cycle → record "No prior cycle — first run."

| Action status | Required action |
|---------------|----------------|
| Resolved | Record resolved in run manifest |
| Unresolved — owner present | Owner must confirm resolution or carry forward with new owner + date |
| Unresolved — owner not determinable | Escalate to Head of Specs Team for assignment |

Any unresolved action with no carry-forward path → halt.

**Prompt patch confirmation:** Load deferred patches from prior `lessons_learnt.md`. For each:
- Present in target file → record "applied" in run manifest.
- Absent and **second consecutive cycle** carrying this patch → classify OVERDUE; escalate to Head of Specs Team immediately. Run may not proceed past -1.5 with any OVERDUE patch.
- **Seated patch (BLG-GOV-393):** a patch whose tracking backlog item (filed per appendix STEP 11.2) is seated — listed in the `sprint_backlog.md` of a cycle not yet Closed, or committed in a Now-horizon release section of `current_roadmap.md` — counts as carried, not OVERDUE, at any carry count. Record the item ID. An unseated patch follows the rule above.
- **Out-of-scope OVERDUE resolution (v8.7):** if an OVERDUE patch's target is outside §4 but a named authority holds a standing write privilege for it (e.g. `shared_standards.md` §17), "outside scope" is not a valid carry-forward reason. The escalation instructs applying the patch under that authority this session.
- **Condition-gated defer exemption (v8.8):** a deferred patch whose Target is a recurrence condition (not a cycle_id or date) is exempt from the OVERDUE rule. After 6 or more consecutive carries without the condition recurring, raise a non-blocking **Stale Condition-Gated Defer** advisory to Head of Specs Team (rewrite as action-now, or retire).
- **Stale release target check:** If a deferred patch's target event is a named release (`plan release vX.Y`), verify whether that release has already shipped by checking the release summary table in `current_roadmap.md`. If shipped → classify the patch as OVERDUE immediately; do not wait for the second-consecutive-cycle rule to fire. Record outcome in run manifest.

Record all outcomes under "Prior Cycle Outstanding Actions" in run manifest.

---

#### -1.5.5 Recent-Rebalance Recency Advisory (Non-Blocking — v9.8, BLG-GOV-216)

Read `.claude_current_state.json`'s `last_scheduled_rebalance_utc`. If this run's `--reason` is `"scheduled"` and `last_scheduled_rebalance_utc` is less than 24 hours before the current run's start time:

```
[ADVISORY] A scheduled roadmap rebalance already ran <N>h<M>m ago (last_scheduled_rebalance_utc: <ISO-8601>). Confirm you intend to run a second scheduled rebalance today before proceeding.
```

This is an **advisory, not a hard gate** — it does not halt the run. Record the advisory (fired or not, and elapsed time if fired) under "Recent-Rebalance Recency Advisory" in the run manifest. Gives the invoking user/PO a chance to confirm intent before STEP 0 runs, rather than discovering the collision only after `cycle_id` has already been auto-suffixed.

Does not apply to item-completion-triggered rebalances (`--item-id`) — only `--reason "scheduled"` invocations key off `last_scheduled_rebalance_utc`.

---

#### -1.5.6 Product-Scope Exclusions Re-confirmation (Non-Blocking)

(BLG-GOV-412.) Run `python3 scripts/check_exclusions_review_due.py`. It reads the next-due cycle count from the latest `docs/product/decisions/*strategic-exclusions-reconfirmation*.md` and prints nothing until it is reached. If it prints a line: record it in the run manifest and put the re-confirmation of the §2 exclusions to the Strategy Rules & System Intent Owner in STEP 5. The new decision record must say "the next is due at **<n>**".

---

### STEP -1.6 — Idea Intake (Conditional)

Count `claude/ideas/ideas_register.md` rows where Status is `Submitted` or `Parked-cycle-<n>` (exclude Promoted-Added, Promoted-Backlog, Promoted-Rejected, Rejected, Rejected-Strong, Withdrawn).

- **< 20 open ideas (or register absent/empty):** invoke `claude/system/idea_intake_prompt.md` inline — open window, collect submissions, close. Proceed with new submissions available.
- **≥ 20 open ideas:** note count, skip intake.

**Standalone pre-run exception (v9.27):** if a standalone `run ideas` window was opened and closed in the same session-chain immediately before this run, and its rows are still `Submitted`, do not open a second inline window: go to STEP 4 with those submissions. This does not apply when the only open rows are `Parked-cycle-<n>` carries; that case still opens a fresh inline window. Record the path taken in `run_manifest.md`. **Reduced-roster bound (ST-43, BLG-GOV-364, v9.12):** the exception applies only if that standalone window complied with `idea_intake_prompt.md` §4.1. An inline window opened by this step is full roster unless §4.1 conditions 1–4 are met and recorded in `run_manifest.md`.

**Large-window budget note:** When the inline window produces >30 submissions, budget additional context depth for STEPs 4 and 5. If advancing idea count exceeds 15, prioritise advancing only the highest-scoring ideas (per STEP 6 criteria) and park the remainder.

**State age advisory:** If `.claude_current_state.json` `last_updated_utc` is absent or > 30 days old: surface "State file not updated in >30 days — confirm active_cycle is current." Record in run manifest. Advisory only — do not halt.

---

### STEP -1.7 — Governance Health Score (Advisory)

Compute per OPERATIONAL_GUIDE.md §15 and record in `run_manifest.md` under `## Governance Health Score (Advisory)`:

1. **Header Compliance %** — compliant docs ÷ total docs in `claude/cycles/<active_cycle_id>/`
2. **Deferred Patch Indicator** — Green < 1 cycle / Amber 1–2 cycles / Red > 2 cycles since filed
3. **Outstanding Action Count** — from `open_escalations` (state file + execution_state.json) and prior `lessons_learnt.md`, plus a due-date scan (v9.3, widened v9.4): read the last 3 completed cycles' `lessons_learnt_closure.md`/`lessons_learnt.md` across all five routines and list, by ID and owning routine, every escalation due on or before this cycle's date, whatever its owner. Check both `^## ESC-`/`SLA due-by`/`Disposition: Open` entries and any `## Recurrence Escalations` row naming "next roadmap review" or an equivalent checkpoint.

Missing source file → record "N/A — source file absent". Advisory only — do not halt.

---

### STEP 0 — Load and Validate Inputs (Hard Gate)

Load and verify lifecycle compliance of:
- `claude/charter/team_charter.md`
- `claude/charter/document_lifecycle_guide.md`
- `claude/strategy/strategy_rules.md`
- `claude/roadmap/current_roadmap.md`
- `claude/backlog/backlog.md`

Create either planning file as an empty Class 4 structure if missing (do not invent content).

**Carry-Forward Advisory:** Check the most recently completed cycle's `lessons_learnt_closure.md` for a `## Carry-Forward` section (most recently completed = highest YYYY-MM-DD cycle with `post_ship_complete: true`). Surface each item as advisory; record count in `run_manifest.md`. Advisory only.

**Cycle ID:**
- Completion-triggered: `YYYY-MM-DD__item-<id>`
- Scheduled: `YYYY-MM-DD__scheduled`

Create `claude/cycles/<cycle_id>/` if missing. Missing required agent role → halt.

#### Step 0.B — Disagreement Routing (PO vs Head of Specs Team)

- Disagreement on lifecycle, document class, canonical truth → blocking governance issue; halt.
- Disagreement on prioritisation or trade-offs → record as "Open Decision" in run manifest; resolve at STEP 5/8.

#### Step 0.C — Run Tier Determination (System-Determined)

Classify (evaluate in order):

**Lightweight — ALL must be true:** completion-triggered; zero Submitted ideas in register; no ⚠ or ❌ initiatives from STEP 2; only a pre-noted displacement candidate involved.

**Extended — ANY must be true:** CPS ≥ 2.5 (absolute); CPS delta vs prior cycle ≥ 0.5; scheduled AND > 90 days since `last_scheduled_rebalance_utc`.

**Standard:** everything else. Ambiguous → Standard.

| | Lightweight | Standard | Extended |
|-|-------------|----------|----------|
| Workforce economics (STEP 7) | Condensed if no new FTE required | Full | Full |
| Horizon Review (2.3) | Performed | Performed | Performed + explicit Now→Next check |
| Idea debate (STEP 4–5) | Skipped if zero advancing | Full | Full |
| Hard gates | All apply | All apply | All apply |

**Condensed-tier threshold (ST-38, v9.2, BLG-GOV-247):** reviewed; the single "no new FTE required" test is retained.

All working content (STEPS 2–8) written as labelled sections of `claude/cycles/<cycle_id>/cycle_record.md`. `run_manifest.md`, `cycle_summary.md`, and `lessons_learnt.md` remain separate.

#### Step 0.D — Empty Horizon Advisory

If `## 3. Delivery Plan — Horizon: Now` contains no committed (non-shipped) items:
- Count active backlog items (not COMPLETE/CLOSED/ARCHIVED).
- If ≥ 1 active backlog items: surface advisory that `plan release` may be the right next step instead of a full roadmap debate. Record in `run_manifest.md`.
- Advisory only — Product Owner decides whether to proceed.

---

### STEP 1 — Run Manifest & Capacity Release Registration
Authorities: PMO Lead + FinOps & Resource Architect

#### 1.1 Run Manifest (Hard Requirement)

Create `claude/cycles/<cycle_id>/run_manifest.md` (Class 3, Owner: Infrastructure & Operations Owner) **before any other file is written**. Record:
- **Session start (UTC)** — captured via a real shell timestamp command (`date -u +%Y-%m-%dT%H:%M:%SZ`) at this file's creation, never estimated. Per `shared_standards.md §22`'s Governance-Cycle Wall-Clock Cost Logging Convention.
- Run type; completion event details or "N/A — scheduled run"
- Canonical inputs used; decision authorities and non-decision roles activated
- **Prior Cycle Outstanding Actions** — outcome for each
- **Cycle Velocity** — from `claude/cycles/velocity_metrics.md`: last cycle velocity + 6-cycle rolling average; or "velocity_metrics.md not found"
- **Meta-Review Countdown (ST-27, v9.2, BLG-GOV-217):** from `last_meta_review_cycle` in `.claude_current_state.json`, count completed rebalance cycles since. Record `"<n> of 3 cycles since <last_meta_review_cycle> — not due"`, or `"DUE this cycle — see §11.4"` when n ≥ 3 (the same count STEP 11.4 computes).

Cannot write lifecycle-compliant manifest → halt.

#### 1.2 Capacity Release Registration (Completion-triggered only)

Record: released FTE (FTE-weeks/months), skills released, duration freed, constraints. If values unknown: record "unknown" — flag as blocking only if later steps require numeric conflict resolution.

---

### STEP 2 — Roadmap Re-Validation
Authorities: Product Owner + Strategy Rules & System Intent Owner

For every active initiative answer: would we still choose this today? Classify:
- 🔥 Must continue
- ⚠ Re-evaluate
- ❌ Consider stopping

Justifications mandatory. Any ⚠ must be re-committed or replaced/deferred/killed by STEP 8.

#### 2.1 Strategy Proximity Score (Mandatory per Initiative)

Assigned by Strategy Rules & System Intent Owner (not PO):

| Score | Meaning |
|-------|---------|
| 1 | Infrastructure/maintenance — no strategy contact |
| 2 | Standard improvement |
| 3 | Standard feature |
| 4 | Boundary-adjacent — near a §13 constraint |
| 5 | Edge-walking — directly engages a §13 boundary |

Cite the specific `strategy_rules.md` section (or "None" for scores 1–2). Carry score into STEP 5 and STEP 6.

**Score-5:** Strategy Rules & System Intent Owner must be active in STEP 5 and holds explicit veto authority. Override requires a formal versioned amendment to `strategy_rules.md`.

**Score-4:** Challenger must lead STEP 5.1 with a §13-referenced counter-argument — no generic strategic risk argument.

#### 2.2 Cycle Proximity Aggregate (Mandatory)

CPS = arithmetic mean of active initiative scores (one decimal place). Load prior cycle CPS from `## STEP 2 — Re-Validation` of prior `cycle_record.md`. Compute delta.

**Delta alert (Δ ≥ 0.5):** Facilitator adds Strategy Drift Alert to STEP 2 section.
**Absolute alert (CPS > 2.5):** Facilitator adds Strategy Drift Alert.

Either alert: Strategy Rules & System Intent Owner must acknowledge before STEP 5 proceeds.

Record scores, CPS, and trend in `## STEP 2 — Re-Validation` of `cycle_record.md`.

#### 2.3 Horizon Review (Every Run)

Roadmap must use Now / Next / Later structure. If absent: record required update in STEP 9 Write Plan; map existing items without changing content — Head of Specs Team responsibility at STEP 9.

For each Later item: case for promoting to Next? For each Next item: promote to Now, stay, or demote to Later? Record outcomes in a `### Horizon Review` subsection within `## STEP 2`. Extended tier: explicit Now→Next promotion check required.

**SI-02 gate read (v8.4, LP-09):** cite the SI-02 row's `**Last formally confirmed:**` sub-field in `current_roadmap.md` §5 as the authoritative gate value; treat `**Unverified report:**` as context only. Only a governed routine with direct production database/API access may update `**Last formally confirmed:**`.

**Credential fallback (v9.6):** before a live re-check, confirm production API credentials exist in this checkout. If they are absent or the call fails auth, write no "live re-confirmed" claim, cite `**Last formally confirmed:**` unchanged, and record the attempt and why it failed in `run_manifest.md`. A read-only staging `DATABASE_URL` (`BLG-OPS-121`) is context only and never updates that field. **Production read path (BLG-GOV-446):** if the read-only Supabase MCP server is connected, use it for the live re-check. Show the user each query before it runs. A successful read may update `**Last formally confirmed:**`. Record in `run_manifest.md` which path was used; if the server is unavailable, the fallback above applies. This fallback is permanent behaviour (Product Owner, 2026-08-04, ST-15, BLG-GOV-279): do not file carry-forward items asking for a live re-check next cycle.

Horizon movements are candidates in STEP 5 only if they represent new commitments — zero-sum displacement rules apply.

**Operating mode (v9.20):** empty Now/Next horizons with every Later/Gated pre-condition unmet is expected in backlog-driven delivery, not a friction item. Record the operating mode in `run_manifest.md`/`cycle_record.md`, and still check every gate against current data each cycle.

---

### STEP 2.4 — Product Value Ratio Diagnostic (Mandatory)

Authority: Facilitator (compute), Product Owner (respond if alert fires)

Look back at the last 5 completed cycles from `docs/product/changelog.md`. For each story, use the classification below:
- **U** — User-facing feature or visible UX improvement
- **G** — Governance / prompt / process work
- **D** — Debt clearance (spec, QA, ops baseline, audit, pre-planning)
- **P** — Pre-work for a future feature (pre-design, pre-planning, pre-spec)

**Read the tag, don't re-derive it:** from `post_ship_closure.md` v2.17 onward each `Tech backlog items shipped` line carries an inline `[U|G|D|P]` tag; use it. Classify by judgement only for pre-v6.6 cycles or untagged lines.

Compute: `user_value_ratio = U stories ÷ total stories` across the 5 cycles (one decimal, e.g. 0.42).

| Ratio | Status | Action |
|-------|--------|--------|
| ≥ 0.50 | Healthy | Record and continue |
| 0.30–0.49 | Advisory | Facilitator surfaces in STEP 8 before final decisions |
| < 0.30 | **Product Value Alert** | Challenger must treat this as equivalent weight to a §13 concern — requires explicit PO written response before STEP 8 concludes; pull-forward of a user-facing backlog item is mandatory unless PO provides written rationale |

Record the classification table and computed ratio in `run_manifest.md` under `## Product Value Ratio Diagnostic`.

**Optional acceleration (ST-25, v9.9, BLG-GOV-352):** `python3 scripts/compute_rebalance_diagnostics.py docs/product/changelog.md` reproduces this computation from the changelog tags. The manual procedure is authoritative if the two disagree (the script skips pre-v6.6 cycles).

**Structured history (ST-22, BLG-FEAT-72, v8.5):** compute, read-only, one row for `claude/roadmap/product_value_ratio_history.md` (cycle_id, date, ratio, tier, U/G/D/P, total, window, this cycle's `DL-xxx`) and record it in `run_manifest.md`. **Do not write the history file at this step:** list the append and the sparkline refresh as a write-plan row at STEP 8.5.B, and make them in the STEP 9 write (ST-82, BLG-GOV-429). If a row for this `cycle_id` is already present, as on a resumed run, verify it and do not append (AUD-2026-11-03-006). Use this file, not `decision_log.md` prose, for the consecutive-readings rules below. The `decision_log.md` prose sentence is still written.

**Effort-weighted reading (ST-34, v9.11, BLG-GOV-355 / BLG-GOV-339):** in the same History row, fill `Effort-weighted Ratio` (3 decimals): effort-days of U stories ÷ effort-days of U+G+D+P stories, over the same window and tags. Weight each story by the `**Estimated effort:**` line under its `#### ST-xx` block in its own cycle's `sprint_backlog.md`, converted to days with the normalisation table in `docs/specs/metrics_definitions.md` Appendix F ("1. Effort-weighted PVR"). Exclude from numerator and denominator any story with no such block, no effort line, or a value the table does not cover; never assume a weight. Record the coverage (e.g. `153/155`) and the excluded IDs in `run_manifest.md`; if no story can be weighted, write `—` and give the reason. Run `python3 scripts/compute_effort_weighted_pvr.py --window v<A>-v<B>`; it prints the reading, the coverage and the excluded IDs, and exits 2 if it cannot resolve the window (then compute by hand). The manual method is authoritative. Record both readings under `## Product Value Ratio Diagnostic`. The effort-weighted reading is diagnostic only: tiers, the Alert and the sustained-Advisory rule use the story-count ratio.

**Mandatory pull-forward on sustained Advisory tier (v9.9, ST-04, BLG-GOV-268):** if the rows of `product_value_ratio_history.md` plus the row just computed (not in the file until STEP 9) show the ratio in the Advisory band (0.30–0.49) for 3 or more consecutive readings, the Product Owner must commit **at least 1 build-and-ship-shaped U-item** at the next release (same content test as §7.1).

---

### STEP 3 — Backlog Health Review
Authority: Head of Specs Team (process), Product Owner (planning ownership)

Tag items: Obsolete? Duplicate? Still strategically aligned? Quick wins ignored? Technical debt accumulating? Do not delete or rewrite items at this stage.

#### 3.1 Actionable Backlog Assessment (Mandatory)

Categorise every active backlog item as one of:
- **A** — Actionable now (no gate, or gate already cleared)
- **T** — Time-gated (will clear within 3 months based on the stated condition date)
- **D** — Data-density-gated (depends on trade count, journal volume, or screener history; estimate clearance date from current rate — state the estimate explicitly)
- **L** — Long-horizon-gated (condition clears > 3 months away, or gate owner is external / uncontrollable)

**Scale-appropriate methodology (v9.1):** a full manual per-item read is the default below ~150 active items. At or above ~150, use this structural heuristic:
1. **A vs. gated split:** grep for the `**Gate criteria:**` field. Items without it are **A**. Items with it are gated (T/D/L, differentiated in step 2).
2. **T/D/L differentiation of gated items:** scan each `**Gate criteria:**` line's text for a keyword pattern: a date or "≥ N days"/"live for N days" phrase → **T**; a trade-count, closed-trade, or journal-volume phrase (e.g. "closed trades", "trade history") → **D**; anything else (external dependency, no stated timeframe) → **L**.
3. Record which method was used (manual or structural-heuristic) in `run_manifest.md` alongside the counts, so cross-cycle comparisons note a methodology change rather than treating the two series as directly comparable.

This does not change the reporting requirements below — only how the per-item classification is derived at scale.

**Date-lapse re-check (v9.25):** after the A/T/D/L split, for every gated item whose `**Gate criteria:**` names an ISO date or `~YYYY-MM-DD`, compare the **latest** such date with the run date, and check any gate naming a completed prior item against the archive. If the date has passed or the event has occurred, re-classify the item **A (date-lapsed — verify)**, list it by ID in `run_manifest.md` with any remaining non-date conditions, and carry the list into the cycle summary's capacity outlook. A lapsed date is **not** proof the gate is met.

Report in `run_manifest.md` under `## Actionable Backlog Assessment`:
- Count per category (A / T / D / L)
- For D-gated items: current value vs gate threshold vs estimated clearance date (e.g. "13/20 closed trades; ~3 weeks at current rate")
- For L-gated items: list top 5 by priority — flag any with conditions > 12 months away as archive candidates

**Advisory:** if A-items < 30% of active backlog, surface "Backlog Accessibility Warning" — most tracked items cannot be actioned in the next 2 releases. PO to consider archiving L-gated items with conditions > 12 months away in the next `groom backlog` run.

---

### STEP 4 — Idea Review and Document Management
Authority: Facilitator (review), Product Owner (classification)

**Pre-clean (advisory):** If `claude/system/ideas_housekeeping_prompt.md` has not been invoked since the last post-ship closure (i.e. not run as part of STEP 12.5 of the most recently completed post-ship run), invoke it now as a subroutine before loading ideas. This ensures terminal rows are archived before classification begins. If already run at post-ship: skip.

Load all rows with Status: Submitted, Parked, or Parked-cycle-<n> from `claude/ideas/ideas_register.md`. If none: record "No ideas available this cycle" and continue to STEP 5.

Do not generate new ideas here — only `run ideas` may collect ideas.

#### 4.0 Gate-Condition Re-Check

For any loaded idea whose Park Rationale references a specific backlog item (BLG-ID or named feature reference):
1. Check whether the referenced item has shipped. **Check both locations, in order:** (a) grep `backlog.md` — if absent, (b) grep `backlog_archive.md` before concluding "not shipped." An item absent from `backlog.md` alone is not evidence of non-shipment — archived/shipped items are removed from `backlog.md` by `groom backlog`.
2. **Shipped:** surface to PO as "Gate cleared — mandatory re-evaluation." Silent re-park not permitted — PO must Advance or Reject; re-park requires a new rationale not referencing the shipped item.
3. **Not shipped (confirmed absent from both files):** park rationale remains valid.

Record all checks in `### Gate-Condition Re-Check` under `## STEP 4 — Ideas` in `cycle_record.md`.

#### 4.1 Per-Idea Classification

PO classifies each idea:
- ✅ **Advance** — enters STEP 5 debate
- 🅿 **Park** — PO must provide a specific one-line rationale that names the exact dependency, scope issue, or timing constraint blocking progress. Vague rationale ("not yet", "timing isn't right", "wait and see") is invalid.
- 📋 **Backlog (gate-conditional)** — add to `backlog.md` immediately with a documented gate criteria block; idea exits the parked queue and becomes a tracked backlog item. Use when sound but depends on a specific future condition. **Sound + no future condition → file *ungated* instead** (v9.25): record `Backlog (ungated)` in the register's Step 4 column; do not fabricate a gate block.
- ❌ **Reject**

Any idea with `[FIELD REQUIRED]` flags on required template fields is ineligible to advance.

**Park rationale validation (Facilitator gate):** After PO states Park, the Facilitator must assess the rationale. If it does not name a specific blocker, the Facilitator must challenge it once. If the PO cannot provide a valid specific rationale on challenge, the item defaults to Reject (not strong) — a second vague park is not permitted.

**Stale ideas (parked ≥ 3 consecutive cycles):** see §4.5 — 3-cycle hard cap applies; re-parking is not an option at cycle 3.

#### 4.2 Document Management (Apply Before STEP 5)

| Classification | Register row update |
|----------------|---------------------|
| ✅ Advance | Status → Advancing |
| 🅿 Park (any) | Status → Parked-cycle-<n>; set/increment Park Count; update Park Rationale with PO's rationale |
| 📋 Backlog (gate-conditional) | Status → Promoted-Backlog; add item to `backlog.md` with gate criteria block; record the gate condition in the register row's Park Rationale field. If the item's `Provisional-Target` names a specific release, its `**Effort:**` field must include a day range per `shared_standards.md §16.12` — do not write a bare letter alone. |
| ❌ Reject — strong | Status → Rejected; append to `claude/ideas/rejected_but_strong.md` |
| ❌ Reject — not strong | Status → Rejected |

Rejected rows are not deleted. A park without a recorded rationale is treated as Reject — not strong.

**Idea Consolidation convention (v9.0, 2026-07-15):** When N submissions from the current window converge on the same feature/problem area (e.g. flagged by the window summary's own overlap notes, or self-evident from shared target BLG-IDs), the Facilitator may file one consolidated backlog item rather than N separate ones. Requirements:
- The consolidated item's `**Source:**` field must list every contributing Idea ID.
- Each contributing idea's register row `Step 5` column must name the consolidated item explicitly (not just "Advance"/"Backlog").
- A consolidation is only valid where the submissions share genuine scope overlap (same initiative, same problem statement, or same target BLG-ID) — do not consolidate merely-adjacent ideas to reduce backlog item count.
- Typical size: 3–10 ideas per consolidated item, based on the two confirming instances; consolidations outside this range should be double-checked for genuine overlap before filing.

#### 4.3 Idea Participation Check

Count submissions per agent. < 2 net-new from any agent: record innovation debt note in `## STEP 4`. No window summary: record "Idea intake engine was not run this cycle." Informational only.

#### 4.4 Write Summary

Write `## STEP 4 — Ideas` in `cycle_record.md` using `claude/system/templates/idea_summary_template.md`.

**Mandatory:** Verify queue row count equals "Advancing to STEP 5" count. Discrepancy → correct before proceeding to STEP 5.

#### 4.5 Parked Idea Expiry Rule

**3-cycle hard cap:** An idea parked 3 consecutive times reaches terminal status at the third-park decision point. The only valid outcomes are: Advance, Reject, or Backlog (gate-conditional). Re-parking beyond cycle 3 is not permitted — no exception, even with a written rationale.

For cycles 1 and 2: PO may re-park with a valid specific rationale (per §4.1 Facilitator gate). Silent re-park not permitted.

Reviving a Rejected-stale idea requires fresh submission through `run ideas`.

---

### STEP 5 — Structured Debate (Zero-Sum)
Authorities: Product Owner (chair) + Challenger (non-decision challenge)

**Challenger failure rule (SC-04):** Challenger must produce an evidence-based counter-argument for every advancing candidate — not silence, not "no objection," and not a blanket Clearance Statement when multiple candidates advance together. Issuing only Clearance Statements across all advancing candidates with no substantive challenge is convergence bias — treat as Challenger failure. Failure → halt; record Type E — Authority Gap in lessons learnt.

**Challenger Product Velocity Concern (exception to §13 basis requirement):** When STEP 2.4 user_value_ratio < 0.50, the Challenger may raise a "Product Velocity Concern" citing the STEP 2.4 ratio as evidence — this is the one context where a §13-grounded argument is not required. The concern must name the computed ratio, the last 5 cycles breakdown, and propose a specific user-facing pull-forward candidate from the backlog.

**Debate Queue preflight:** Read the `## STEP 5 Debate Queue` table from STEP 4.4. Every IDEA ID in the queue must have a debate entry before STEP 5 is marked complete. Queue empty → record "Queue empty — no debates required" and continue to STEP 6.

#### 5.0 Pre-Debate Gate Checks (Hard Gate)

**A) PoG validity:** For any candidate with a prior PoG in `claude/evidence/gates/`, verify the PoG's referenced document version has not been incremented. Incremented → PoG stale; item may not advance until PoG re-issued against current version.

**B) Score-5 presence check:** If any candidate is Score-5, confirm Strategy Rules & System Intent Owner is active. If a new Score-5 item wasn't scored in STEP 2, assign score now before proceeding.

**Required case (PO/sponsor must state for each candidate):**
1. What problem does this solve?
2. Which strategy intent/boundary in `strategy_rules.md` and which roadmap outcome does it serve?
3. What happens if we don't do it?
4. What initiative would we stop to fund this?

**Zero-sum displacement rule (IMP-33):** No displacement named → item cannot advance. Mode-independent — applies in both strict and standard mode.

#### 5.1 Challenger Counter-Argument (Mandatory, Evidence-Based)

For every ✅ Advance candidate, Challenger must produce exactly ONE of:

**(A) Counter-argument:**
- Position: Park | Reject
- Evidence: specific `strategy_rules.md` section (e.g. §3, §13)
- Reason: one paragraph
- Consequence: what breaks if we proceed

**(B) Clearance Statement:** *"Cleared — [specific `strategy_rules.md` sections reviewed and why none are engaged by this item]."* Must name sections reviewed — no generic clearances ("no objection", "looks fine" are invalid).

**Score-4:** counter-argument must name the specific §13 boundary being approached.
**Score-5:** counter-argument must open with the specific §13 clause engaged.

Neither produced → halt; record process failure.

#### 5.2 Product Owner Response (Mandatory)

PO must explicitly respond before any candidate proceeds to STEP 6:
- **Accept** — downgrade to Park/Reject with rationale
- **Rebut** — explain why counter-argument doesn't apply, with references
- **Modify** — change scope so counter-argument no longer applies; restate displacement

Response must address the evidence cited and state final outcome (Advance / Park / Reject).

**Score-5 veto check:** After PO states ✅ Advance on a Score-5 item, Strategy Rules & System Intent Owner must explicitly confirm or veto. Silence ≠ confirmation. Veto → immediately ❌ Reject; may not advance without formal versioned amendment to `strategy_rules.md`. Record veto and specific §13 basis in `## STEP 5 — Debate`.

PO fails to address counter-argument → item cannot proceed; governance failure; halt.

Update `claude/ideas/rejected_but_strong.md` where applicable.

#### 5.3 Proof of Gate (PoG) Issuance (Hard Gate)

Required for every advancing item with a recorded hard gate condition in `## STEP 5 — Debate`. Not required for items with no hard gates.

- Location: `claude/evidence/gates/<gate-slug>_<YYYYMMDD>.md`
- Class: **Class 8 — Proof of Gate** (immutable once issued; append-only folder; permanent governance record)
- Owner: authority responsible for clearing the gate

Required fields: Owner, Class (Proof of Gate — Class 8), Status, Gate ID (`POG-<YYYYMMDD>-<nn>`), Issued, Cycle, Initiative, Gate cleared (one sentence), Versioned document referenced (file path + version), Decision (exact text), Confirmed by (role name), Checksum note (document version at signing). Exact field template: `roadmap_prompt_appendix.md` §STEP 5.3.

**Validity:** PoG valid only while its referenced document is at the same version. Increment → PoG stale; must re-issue. Stale PoG: add `**Status:** Superseded` and `**Superseded by:** <new gate ID>`. Superseded document is not deleted.

Item with uncleared hard gate may not advance to STEP 6. Clearing authority unavailable → park the item.

---

### STEP 6 — Scoring Matrix Overlay (Decision Support Only)
Authority: Facilitator

Score each surviving item with rationale:
- Strategic alignment · Financial impact · Risk reduction · Workforce intensity · Time to value · Reversibility
- **Strategy Proximity Score** (carry from STEP 2.1 — do not re-score)
- **Effort band:** S (≤ 1 day) / M (2–5 days) / L (> 5 days) — assign at promotion time; carry forward for existing initiatives

Scores inform decisions but do not decide them. Proximity score and effort band displayed alongside other scores — they do not contribute to a weighted total.

Write: `claude/scoring/scored_initiatives.md` (create if needed — use bash heredoc if directory does not exist). This file reflects only the current cycle's scoring — it is overwritten each run and does not retain history. Do not create cycle-dated copies (e.g. `scored_initiatives_<date>.md`); any such file found in `claude/scoring/` is an orphan and should be removed.

**Overwrite verification (v8.6):** if the file exists, read it first and replace it fully; after writing, re-read it and confirm no section is dated to a prior cycle.

---

### STEP 7 — Workforce Economics Gate (Hard Constraint)
Authority: FinOps & Resource Architect

For every in-scope initiative: estimated FTE load, skill type, duration, opportunity cost. Ask: does this consume scarce skills better deployed elsewhere? Constraints violated → force Replace / Defer / Kill.

#### 7.1 Skill-Silo Alert

Classify each initiative: **Governance-heavy** (PO, Strategy Owner, Head of Specs, PMO Lead) or **Execution-heavy** (engineering, QA, design, infrastructure).

**Workload-composition framing (ST-24, v9.2, BLG-GOV-209):** where `**Owner:**`-field data exists and disagrees with the U/G/D/P proxy, prefer the role-based buckets in `docs/specs/metrics_definitions.md` Appendix D's Skill-Category Taxonomy; otherwise use the U/G/D/P formula.

Governance story % = (G + D + P stories from STEP 2.4) ÷ total stories delivered in last 3 cycles × 100, refined per the workload-composition note above when Owner-field data is available. Use story count, not FTE hours — this is a solo-developer context where FTE is not a meaningful unit.

**Aggregation method: pooled, and only pooled (ST-42, BLG-GOV-367, v9.12).** The rolling 3-cycle figure is the sum of G + D + P stories across the 3 cycles ÷ the sum of all their stories × 100, not the mean of the per-cycle percentages. `scripts/compute_rebalance_diagnostics.py` computes it (`method: pooled`). **Take the reading and trend from the script, not decision-log prose (ST-34, BLG-GOV-200, v9.20):** run `python3 scripts/skill_silo_trend.py claude/economics/skill_silo_history.md --changelog docs/product/changelog.md --append <rebalance_id> --date <YYYY-MM-DD>`. It appends this rebalance's pooled reading to the record and prints the reading, its direction from the prior reading and the two counts of the sustained-failure clause below; record those in `## STEP 8` and `last_skill_silo_rolling_avg` as printed. Every reading in `## STEP 8` and every improving / worsening / unresolved judgement in this section compares pooled readings only. Readings recorded before DL-084 were plain means: compare against the restated pooled figures in the appendix (Part B "Core wording moved at v9.35", STEP 7.1 aggregation method), not the recorded ones.

**> 40% Ceiling:** Skill-Silo Alert. Scan the backlog for the highest-priority U-classified item with no blockers and within capacity, and present it as a pull-forward candidate; the PO decides. The check is mandatory; record the result in `## STEP 8`. If the alert has fired for 2+ consecutive cycles despite a pull-forward, the PO should consider more than one U-item.

**Candidate gate verification (LP-05, v8.2):** before naming a candidate, read its `backlog.md` entry for `**Gate criteria:**`. If it is gated and the gate is not met or near-term clearing, name the next-highest-priority ungated U-item instead, or name it marked `[gate status unverified/unmet — release planning to confirm before accepting into scope]`.

**Candidate live-status cross-check (v9.7):** confirm the candidate is still open in `backlog.md` (not archived or `✅ COMPLETE`, including by a `groom backlog`/post-ship action earlier this session); otherwise name the next-highest-priority ungated U-item.

**Mandatory pull-forward on sustained failure (v8.3; keyed on direction, with a limit, by the ruling of 2026-12-30, BLG-GOV-440):** the Product Owner must commit **at least 2 build-and-ship-shaped U-items** at the next release (acceptance criteria require a shipped, user-visible change; an audit/investigation-shaped story does not count even if labelled user-facing — same content test as STEP 2.4) after 3 or more consecutive pooled readings that are each **either** (a) above 40% and not at least 1 point below the prior reading, **or** (b) above 60%, whatever the direction. Count (a) and (b) separately: 3 of one kind trigger the clause. A reading that does not meet a condition resets that count. The script prints both counts and whether the clause applies. This replaces the `ESC-RB-20261008-01` definition, under which any reading above 40% counted. The 40% alert above is unchanged. Ruling: appendix Part B §STEP 7.1.

**Optional acceleration (ST-25, v9.9, BLG-GOV-352):** the same script gives the U/G/D/P-proxy Governance story %. It does not apply the Owner-field refinement; when that refinement is in use, the manual procedure is authoritative and the script output is the proxy baseline only.

**Cross-role pairing rotation note (ST-37, EPIC-05, v9.5, BLG-GOV-322):** When naming a pull-forward candidate under either path above, also read `claude/roadmap/workforce_capacity.md`'s "Cross-Role Pairing Rotation Note" section — advisory context, does not override candidate selection by priority/gate-status.

**< 20% Floor:** Verify PO has sufficient sign-off capacity. If unconfirmable: record governance capacity risk in `## STEP 8`. Does not halt — must appear in lessons learnt.

Write: `claude/roadmap/workforce_capacity.md` and/or `claude/economics/workforce_economics.md`, plus `claude/economics/skill_silo_history.md` (one row per rebalance, appended by the script only)

#### 7.2 Cross-Role Workload Balance Check (ST-26, BLG-GOV-270, EPIC-05, v8.3)

Distinct from §7.1's Skill-Silo Alert, which classifies story *shape* (governance-heavy vs execution-heavy) — this check tallies story *ownership by named role* (the `**Owner:**` field on each ST item in `sprint_backlog.md`), to catch a single role silently carrying a disproportionate share of delivery across consecutive cycles even when the governance/execution shape ratio itself looks healthy.

**Method:**
1. Read `claude/roadmap/role_share_history.md` (raw-tally method: each `**Owner:**` string tallied verbatim, compound multi-role strings as their own bucket). If the most recently shipped cycle has no row, run `python3 scripts/compute_role_share_history.py claude/cycles/<that cycle_id>/sprint_backlog.md` and compute its History row and Full Per-Role Breakdown section (same formats, with the updated rolling-aggregate line) read-only and record them in `run_manifest.md`. **Do not write the history file at this step:** list the append as a write-plan row at STEP 8.5.B, and make it in the STEP 9 write (ST-82, BLG-GOV-429). Take the last 3 shipped cycles from the file plus any row just computed; do not re-parse recorded cycles by hand. **Fallback:** if the file is missing or unreadable, tally each cycle's `sprint_backlog.md` `**Owner:**` fields directly and record the fallback in `run_manifest.md`. (ST-26, BLG-GOV-353, v9.9.)
2. Compute each role's share: role's story count ÷ total stories across the 3-cycle window × 100.
3. **> 40% Ceiling (mirrors §7.1's ceiling):** if any single role's rolling 3-cycle share exceeds 40%, surface as an advisory: "⚠ Cross-role workload balance: `<role>` owned N% of stories across the last 3 cycles (v<X>–v<Z>)." Record in `## STEP 8`, alongside the Skill-Silo Alert output.
4. **Advisory only:** no scope gate and no mandatory pull-forward. Role concentration can reflect a release's theme; the check gives the Product Owner and Director of HR visibility when scoping future releases.

**Formal threshold review (ST-37, v9.2, BLG-GOV-300):** advisory-only retained; no mandatory escalation.

Write: same target as §7.1 (`claude/roadmap/workforce_capacity.md` and/or `claude/economics/workforce_economics.md`), plus `claude/roadmap/role_share_history.md` (append-only, step 1; written at STEP 9).

#### 7.3 Ready-Pool Capacity Gap Trend (LL-v9.4-Release-Carry-03)

Distinct from §7.1/§7.2 (story shape and role concentration): tracks whether the ready (ungated) backlog pool grows faster than sprint capacity consumes it.

**Method:**
1. Read `claude/roadmap/ready_pool_history.md` (BLG-GOV-374, v9.35). Release Planning §1.4c appends one row per release. **Missing row:** if the newest release with a Release Planning `run_manifest.md` has no row, read that manifest's Scope Construction `**Result:**` line, append the row in the file's own format, and record the fallback in `run_manifest.md`. Never record "not re-measured".
2. The gap is ready-pool days minus the capacity band's upper bound (the file's `Gap` column). A positive gap that grows release-over-release means the pool is outpacing what any single release can select. From the first P3-split row (ST-79, BLG-GOV-439) the pool excludes P3-parked items, so also report that row's `P3-parked` items and days and their change; growth there is backlog growth that the gap no longer shows.
3. **Mandatory review trigger:** if the gap has increased release-over-release for **3 or more consecutive releases**, the Product Owner and Head of Specs Team must jointly decide at this rebalance between (a) raising the confirmed capacity band, (b) a secondary prioritisation pass within the P3 tier (sub-tiering), or (c) an explicit documented decision that the gap is acceptable. Record the decision and rationale in `decision_log.md`.
4. Below that threshold: advisory only. Note the gap and trend in `## STEP 8`.

**Runway (ST-32, EPIC-06, v9.8, BLG-GOV-340):** cite the newest row's `Runway` value (the `docs/specs/metrics_definitions.md` Appendix F "Ready-Pool Runway Forecast" method: leftover days ÷ |mean of the last 3 Δ leftover values|), or "N/A — pool growing". Record it in `## STEP 8` and in `workforce_capacity.md`. The rebalance does not write Appendix F; Appendix F takes its data from `ready_pool_history.md`.

**Sign-off:** Head of Specs Team + PMO Lead — Approved, 2026-09-15. Source moved to `ready_pool_history.md`, 2026-10-16 (Head of Specs Team, user-directed). Reading history and sign-off detail: appendix §STEP 7.3.

---

### STEP 8 — Final Rebalance Decision
Authority: Product Owner (within all constraints and vetoes)

For every initiative decide: ➕ Add · 🔁 Replace · ⏸ Defer · ❌ Kill

Hard rules: Adds require stops; stops ≥ adds; scarce skills protected. Quality / Security / Financial Records may block within their domains per Team Charter.

**Displacement candidate flag:** If any initiative is the natural next-stop candidate, record in `claude/roadmap/initiative_register.md`: `Displacement candidate: Yes — <rationale> — <date>`. Not in `cycle_record.md` or `current_roadmap.md`.

**Displacement Debt Register update (ST-21, BLG-GOV-264, v8.9):** also update `claude/roadmap/displacement_debt_register.md` (create if missing; seed per appendix §STEP 8). New candidate: add a row (`Rationale as flagged`, `First flagged` = this cycle's DL ID/date, `Times re-flagged` 0, `Disposition` "Named, not yet displaced"). Existing row: increment `Times re-flagged` (unless added this cycle). A Kill/Replace here that resolves a "Named, not yet displaced" row: `Disposition` "Displaced" with this cycle's DL ID/date.

Valid outcome: no changes made. Still requires roadmap Last Updated refresh and a "no change" decision log entry.

---

### STEP 8.0 — Production Correctness Fast-Track (Mandatory Pre-Check)

Authority: Product Owner (decision), Head of Specs Team (escalation)

Before any horizon debate, scan `claude/backlog/backlog.md` for items where the description or Problem section indicates:
- **Correctness bug** — wrong output, wrong calculation, data shown incorrectly to the user
- **Security issue** — exposed data, missing authentication, known CVE

For any such item at **P0 or P1**: it must appear in the Now horizon for the next release before any governance, pre-planning, or debt items. PO may override only with a written safety rationale (e.g. "bug is display-only and cannot affect a trading decision").

Record findings in `run_manifest.md` under `## Production Correctness Fast-Track`. If any item is promoted by this check, record as "Correctness Fast-Track Promotion" in the decision log (counts as a net-zero displacement if it displaces a non-product item of equal or lower priority).

---

### Candidate/Item Backlog-Status Verification Subroutine (Callable — ST-39, EPIC-05, v9.5, BLG-GOV-324)

Single canonical definition called by both STEP 8.0.5 and STEP 8.2 (previously each defined near-identical logic independently — consolidated here, ST-39).

**Input:** one `BLG-<ID>`.

**Procedure:**
1. **Active backlog check:** `grep "BLG-<ID>" claude/backlog/backlog.md` — item must appear as a current row in the active backlog.
2. **If NOT found in active backlog:**
   - Check `claude/backlog/backlog_archive.md` — if found → item is archived/shipped → **exclude**; record `[caller] exclusion: [BLG-ID] — archived/shipped (found in backlog_archive.md)`.
   - If not found in either file → escalate to Head of Specs Team before proceeding.
3. **If found in active backlog AND carries `✅ COMPLETE` or an `RA:` roadmap annotation marker (already shipped):** **exclude**; record `[caller] exclusion: [BLG-ID] — already shipped (✅ COMPLETE / RA: marker)`.
4. **Otherwise:** item passes verification — include as a valid candidate.

`[caller]` is the invoking step's own name (`STEP 8.0.5` or `STEP 8.2`), substituted into the `run_manifest.md` record so the two call sites remain distinguishable in the output, exactly as they were before extraction.

---

### STEP 8.0.5 — Candidate List Pre-Clean (Mandatory)

**Fire at two points: (1) STEP 3 — when compiling the v5.x horizon candidate list from backlog items; (2) STEP 8.1 — immediately before presenting the candidate list to the PO for the Now horizon section.**

For each `BLG-<ID>` in the candidate list, run the verification subroutine above. Record removals in `run_manifest.md` as "Already shipped — excluded from candidates."

This is **not advisory**. History: appendix §STEP 8.0.5.

---

### STEP 8.1 — Empty Now Horizon Gate (Soft Gate — Any Rebalance)

**Condition — ANY of the following makes condition 1 true (v9.2, BLG-GOV-240):**
1a. `## 3. Delivery Plan — Horizon: Now` in `current_roadmap.md` contains no committed (non-shipped) items, OR
1b. It contains committed (non-shipped) items, but none of them sit under a version-labeled (`## vX.Y ...` or equivalent) Now-horizon heading — i.e. the items exist only under an un-versioned carry-forward heading (e.g. "Unblocked carry-forward items (un-versioned — pending next `plan release`)").

**Condition 2 (unchanged):** No next-release section exists in `current_roadmap.md` for the next anticipated release.

**Soft gate — requires documented PO choice:** When condition 1 (1a or 1b) AND condition 2 are true, the rebalance may not conclude without one of the following decisions explicitly recorded in `run_manifest.md` and the cycle summary:

**Option (a) — Add next-release section now:**
Record: `PO decision (STEP 8.1): Option (a) — next-release section added to current_roadmap.md. Section: [release name]. Rationale: [brief rationale].`
The section lists each item committed to the release as a table row (`Item | Why it is here | Priority | Effort`); `release_planning_prompt.md` §1.4c step 1c seats those rows (ST-40, BLG-GOV-433). An item named only in prose is not committed.

**Option (b) — Defer intentionally with written rationale:**
Record: `PO decision (STEP 8.1): Option (b) — defer. Now horizon intentionally empty for this cycle. Rationale: [why no release section is needed yet — e.g. insufficient backlog, dependency on external gate, rebalance immediately precedes release planning].`

This is **non-blocking** — either choice clears the gate. The gate prevents silent omission; it does not mandate adding a release section. If no PO decision is recorded, the gate re-fires at the next invocation of the Release Planning Engine (STEP -1.2) until resolved.

If this gate fires on consecutive scheduled rebalances without a recorded decision, escalate to Product Owner as a recurring advisory in `run_manifest.md`.

**Relabeling a resolved condition-1b carry-forward (v9.10, ST-09, BLG-GOV-240):** once adopted into a firm release, Head of Specs Team may relabel the heading directly under `shared_standards.md` §17 (heading label and adjacent metadata only; content changes still need `run roadmap`/`plan release`).

---

### STEP 8.1.5 — §13-Adjacent Initiative Expiry Review (Soft Gate — ST-19, EPIC-04, v9.2, BLG-GOV-245)

**Scope:** any roadmap initiative, idea (including `claude/ideas/rejected_but_strong.md` revival entries), or Now-horizon item whose advancement is gated on a §13 (strategy/compliance) review — i.e. it cannot proceed until a named `§13 review`, `§13 ATR review`, or equivalent compliance/strategy gate is opened and resolved.

**Check:** at every rebalance, scan for §13-adjacent items that have remained gated — no §13 review opened, no gate resolution recorded — for **more than 2 completed rebalance cycles** since first flagged as gated. For each such item found:
- Surface as an advisory: `"⚠ §13-adjacent expiry: [Item] has been gated on an unopened §13 review for [n] cycles since [first-flagged date]."`
- Record in `## STEP 8` alongside the other advisory outputs (Skill-Silo Alert, Cross-Role Workload Balance).
- **Non-blocking** (soft gate): it forces the finding to be surfaced, not the review to open. The Strategy Rules & System Intent Owner either schedules the review or records "still not ready, re-check next cycle"; either clears this cycle's surfacing, and the item is re-checked next cycle.

Write: `run_manifest.md` (advisory output), same location as §7.1/§7.2.

**Sign-off:** Strategy Rules & System Intent Owner — Approved, 2026-09-08. Detail: appendix §STEP 8.1.5.

---

### STEP 8.2 — Now Horizon Item Verification (Mandatory)

**Scope:** Every item (firm or conditional) proposed for inclusion in a Now horizon section — whether introduced via the formal STEP 3 candidate list or via prose references in run_manifest text, sprint history citations, or prior-cycle records.

For each `BLG-<ID>` proposed for Now horizon inclusion, run the Candidate/Item Backlog-Status Verification Subroutine above (identical procedure: active-backlog check → archive check if absent → shipped-marker check if present → escalate to Head of Specs Team if found in neither file).

**Why this step is distinct from STEP 8.0.5:** STEP 8.0.5 pre-cleans the *formal candidate list compiled at STEP 3*; STEP 8.2 catches items introduced later via prose references that never went through that list. Full root cause and history: `roadmap_prompt_appendix.md` §STEP 8.2.

**Record in `run_manifest.md`:**
- For each exclusion: `STEP 8.2 verification: [BLG-ID] — excluded (archived/shipped).`
- On completion: `STEP 8.2 verification complete — [N] items verified active, [M] items excluded.`

---

### STEP 8.5 — Stateless Write Safety Gate (Hard Gate)

#### 8.5.A Context Re-Anchoring

Discard all debate prose, hypothetical arguments, and exploratory reasoning from earlier steps. Re-anchor exclusively to:
- Final decisions from STEP 8
- On-disk content of: `current_roadmap.md`, `backlog.md`, `decision_log.md`, `workforce_capacity.md` (if applicable), `initiative_register.md` (if applicable)

If a change is not implied by a STEP 8 decision or required for lifecycle compliance: it must not appear in the write plan.

#### 8.5.B Stateless Verification

1. Re-read Section 4 (Write Scope Restriction).
2. Re-read Section 10 (Completion Condition).
3. Construct the write plan using `claude/system/templates/write_plan_template.md`. Include the history rows computed at STEP 2.4 and §7.2.
4. **Register row status verification:** Every `Status: Advancing` row from §4.2 must have a terminal status in the write plan (`Promoted-Added` or `Promoted-Rejected`). Missing → add explicitly.

5. **BLG-ID collision advisory (non-blocking):** before assigning new BLG-IDs, find the highest ID in each series across **both** `backlog.md` and `backlog_archive.md` (e.g. `grep -o 'BLG-GOV-[0-9]*' claude/backlog/backlog.md claude/backlog/backlog_archive.md | sort -t'-' -k3,3n | tail -1`) and assign from highest+1. History: appendix §STEP 8.5.B.

#### 8.5.C Verification Rules (Hard)

- Every file within allowed write scope (Section 4).
- Decision log updates append-only.
- No formatting-only edits.
- STEP 9 may only modify files in the verified write plan. Additional file needed → return to STEP 8.5.

#### 8.5.D Traceability Gate

Each planned write must be traceable to:
- **(A)** A recorded STEP 8 decision, or
- **(B)** A lifecycle compliance requirement (headers/required fields/state transitions — no logic changes).

Not traceable to A or B → remove from plan.

#### 8.5.E Failure Mode

Any violation → discard pending write plan; report offending file path(s), violated rule, and what would have been written; halt.

> **Extended-tier advisory:** STEP 9 for a large Extended-tier run (40+ ideas; ~13 files) may need a new session. Record the complete STEP 8.5.B write plan in `cycle_record.md` first; a new session runs STEP 9 from it without re-running STEPS 2–8.

---

## Continuation — STEP 9 Onward

**STEP 9 (Canonical Write) through STEP 12 (Stage, Commit & Global State Update), with the closing Invariants and Completion Condition, are in `claude/system/roadmap_prompt_appendix.md` Part A.** They are the mandatory continuation of this process, not supplementary material. Read Part A immediately after STEP 8.5.

---

## 9. Invariants

→ Apply `claude/system/shared/governance_preamble.md §Invariants` (system-wide) and `claude/system/invariants.md`. Violation → halt. (Full Invariants section restated in `roadmap_prompt_appendix.md` Part A for convenience when reading Part A standalone.)

---

## 10. Completion Condition

The run is complete when the STEP 12 commit succeeds with no outstanding halts. If blocked: report the exact failing step and rule. (See `roadmap_prompt_appendix.md` Part A for STEP 9–12 themselves.)

---

## Change Log

See: [`claude/system/changelogs/roadmap_prompt_changelog.md`](changelogs/roadmap_prompt_changelog.md)
