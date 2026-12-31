**Owner:** Head of Specs Team
**Class:** Governance Document (Class 6)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — full wording of four rules shortened in the core v2.61); prior — 2026-12-29 (sprint execution `2026-12-22__release-v9.21` ST-85, BLG-GOV-381 — created: full wording of six parts, moved from `post_ship_closure.md`); prior history retained — see prior entries in version control
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

# Post-Ship Closure Engine — Appendix

Companion to `claude/system/post_ship_closure.md`. Read §5.1 when the consolidation review is due, and §6 when the endpoint coverage check finds a gap: both are mandatory then. The other sections give the reasons behind rules the core states briefly. Where the two differ, the core governs.

---

## 0 Rebalance Cadence Check

**Rebalance Cadence Check (advisory — non-blocking):**
Read `completed_cycle_count` and `next_release` from `.claude_current_state.json` (already loaded above).
If `completed_cycle_count % 2 == 0` (i.e., even): record for the Advisory Summary block, and as a line in `closure_record.md` §1 — "⚠ REBALANCE DUE — completed_cycle_count = N (even). Run `run roadmap --reason scheduled` before next `plan release`."
If `completed_cycle_count % 2 == 1` (i.e., odd):
  Read `claude/roadmap/current_roadmap.md` §1's "Next planned release" line — parse its version and Status field.
  - **If `next_release` equals this run's own release version** (v2.34): Release Planning STEP 9 stamps `next_release` from its own `--version` argument at seal and nothing advances it afterwards, so at post-ship time it names the release *being closed*, not an unplanned successor. Treat it as `[TBD]`/unscoped for this check and record the same advisory as the `[TBD]` branch below: "⚠ REBALANCE SKIP WITHHELD — completed_cycle_count = N (odd), but `next_release` (`v<X.Y>`) is the release just shipped, so no successor is scoped. A rebalance or scoping decision is needed before `plan release` can proceed — recommend `run roadmap --reason scheduled` despite the odd cadence."
  - **If `next_release` is `[TBD]` or empty** (no version decided yet): the skip advisory's "proceed directly to `plan release v<next_release>`" instruction is not actionable — a scoping decision is still needed. Record instead: "⚠ REBALANCE SKIP WITHHELD — completed_cycle_count = N (odd), but `next_release` is `[TBD]`/unscoped. A rebalance or scoping decision is needed before `plan release` can proceed — recommend `run roadmap --reason scheduled` despite the odd cadence."
  - **If `current_roadmap.md` §1's "Next planned release" version matches `next_release` AND its Status is not `[TBD]`** (e.g. already `Planning`, `Committed`, or `✅ Complete` — meaning `plan release` has already run, or is already running, for that version): the next release is already-consumed, not a genuinely fresh scoping opportunity. Record instead: "⚠ REBALANCE SKIP WITHHELD — completed_cycle_count = N (odd), but v<next_release> is already scoped (current_roadmap.md §1 Status: <Status>) — the unconditional skip advisory is stale for an already-planned release. Verify scope is still current before proceeding; no rebalance action needed if release planning already completed for this version."
  - **Otherwise** (a genuinely fresh, unconsumed `next_release` with no existing Option(a)/Option(b) scoping decision yet): record the standard advisory unchanged — "✅ REBALANCE SKIP — completed_cycle_count = N (odd). Proceed directly to `plan release v<next_release>` — no rebalance required this cycle."
Rationale: rebalances run every 2nd cycle to reduce governance overhead and increase throughput. The PO may override and run a rebalance on any cycle — this advisory is guidance, not a gate. The `[TBD]`/already-consumed checks (v8.2, ST-11, EPIC-03, BLG-GOV-218) prevent the advisory from recommending an already-completed or not-yet-possible next action.

---

## 1.2 Entry Rules — classification tag

- **Each `Tech backlog items shipped` line must carry a `[U|G|D|P]` classification tag** immediately after the story ID, per `roadmap_prompt.md` STEP 2.4's schema: `U` = user-facing feature or visible UX improvement; `G` = governance/prompt/process work; `D` = debt clearance (spec, QA, ops baseline, audit, security hardening, backend correctness fix with no direct visible surface); `P` = pre-work for a future feature (pre-design/pre-planning/pre-spec). Assign the tag using the story's own backlog item content — do not defer this to a later reconstruction. This removes the reconstruction-variance risk documented in `2026-07-02__scheduled` lessons learnt Friction Item 3, where `roadmap_prompt.md` STEP 2.4 had to re-derive U/G/D/P per story from changelog prose each time it ran, producing different splits for the same cycle across sessions.

---

## 1.2 Entry Rules — User Impact

- **Each `Changes shipped` row's `User Impact` cell must be populated at authoring time, not deferred (ST-13, BLG-FE-161, v8.8):** write one to two sentences of curated, present-tense, user-benefit copy for any EPIC that changed something a user can see, click, or notice the effect of — no ticket IDs, no implementation nouns (endpoint/table/component names). Leave the cell `—` for EPICs with no user-facing effect (backend/infra/governance/test-coverage-only work). `Description` is unaffected and remains the full engineering record — `User Impact` is additive, not a replacement. `GET /changelog/latest` sources the in-app "What's New" panel from this column only, excluding blank/`—` rows entirely (`docs/specs/api_contracts/changelog_endpoints.md`) — an entry written without this column populated leaves the panel showing "Nothing to show" for the whole release. See `docs/product/changelog.md`'s own authoring convention note for the full rule.

---

## 5.1 Cross-Cycle Deviation Consolidation Review

Unlike STEP 5 above (which only checks *this cycle's* newly-filed deviations for field completeness), this sub-step periodically consolidates `DEV-*` deviation records **across recent cycles** to surface recurring patterns a single-cycle view would miss.

**Cadence:** Run this sub-step every 3rd Post-Ship Closure invocation (tracked via `.claude_current_state.json` — add a `last_deviation_consolidation_review_utc` / `deviation_consolidation_review_cycle_count` pair analogous to the existing `run audit` 3-cycle cadence tracking). On cycles where it does not fire, log "Deviation consolidation review: not due (N of 3 cycles since last run)."

**When due:**
1. Scan canonical spec files, supporting spec and testing docs, QA evidence logs, and verification reports for `DEV-*` records in every format in use. That means `## DEV-*` / `### DEV-*` headings, and also bold-paragraph entries (`**DEV-…**`) and `## Known Deviations` table rows. A heading-only scan misses the other two. **Broadened v2.38 (seventh run, `docs/governance/deviation_consolidation_review_2026-10-07.md` Finding 2):** that run found 6 canonical-spec records omitted from every earlier register for this reason.
2. Build a consolidated register: DEV ID, spec file, priority, status, target/resolved release. **Active-reference check (v2.38, seventh run Finding 1):** for every record that is not Resolved, Won't-fix or Accepted, confirm that its backlog reference still resolves to an *active* `claude/backlog/backlog.md` item, not one in `backlog_archive.md`. An open deviation whose only tracking item was archived without shipping has no active tracking. Record it as an Outstanding Action for the spec owner. The seventh run found `DEV-REPORTS-ST06-01`'s `BLG-SPEC-87` archived at `2026-08-03__release-v8.1` without shipping.
3. Check for recurring patterns: same spec file/component deviating repeatedly, same root-cause category, stale target-release dates (named target release more than 2 releases behind current), and resolution-status drift between a spec's own Known Deviations entry and any QA/test-scenario doc that separately tracked the same deviation to resolution.
4. Produce `docs/governance/deviation_consolidation_review_<date>.md` per the template in `docs/governance/deviation_consolidation_review_2026-08-03.md` (first run, ST-12).
5. Director of Quality sign-off required on the produced review.

This closes the gap the first run (2026-08-03) found directly: a deviation resolved via a QA/test-scenario doc does not automatically propagate its resolved status back to the canonical spec's own entry, because no existing step re-visits a spec's pre-existing DEV-* entries once filed.

---

## 6 Endpoint Coverage Drift Check

After all PRs for this cycle are merged, compare endpoint coverage between:

1. **`docs/reference/openapi.yaml`** — count all `path:` entries (each distinct HTTP method + path combination is one endpoint)
2. **`docs/ops/api_performance_baseline.md`** — count all endpoints listed in the measurement table(s)

**Path-parameter normalisation (required before diffing):** The two documents do not always use the same placeholder name for the same path parameter (e.g. `openapi.yaml` may use `{position_id}`/`{rule_id}`/`{trade_id}` while `api_performance_baseline.md` uses a generic `{id}`). Normalise both endpoint lists by replacing any `{paramName}` segment with a single generic token (e.g. `{id}`) before comparing — a literal string diff without this step produces false-positive gaps.

**Markdown-formatting normalisation (required before diffing, v2.33 — LL-v9.2-P-Closure-01):** Separately from path-parameter naming, the two source documents also do not share a consistent Markdown presentation for an endpoint identifier — `openapi.yaml` is structured YAML with no ambiguity, but `api_performance_baseline.md`'s endpoint table rows may or may not wrap the `METHOD /path` string in backticks, and may append an example query string to the same cell (e.g. `GET /analytics/metrics?period=all_time` for the bare `GET /analytics/metrics` endpoint). Before diffing: strip any surrounding backticks and any `?...` query-string suffix from every endpoint identifier extracted from either document, reducing each to a bare `METHOD /path` string, then apply the path-parameter normalisation above.

If openapi.yaml contains endpoints that are absent from the baseline doc (after normalisation):

- **Check for an existing open tracking item first** — grep `claude/backlog/backlog.md` for an already-open `BLG-OPS-*` item covering the same endpoint-coverage-drift gap class (e.g. a prior cycle's "N endpoints missing from api_performance_baseline.md" item) before filing a new one. If one exists and still covers the current gap: do not file a duplicate — reference the existing item in the closure record instead. **If the current normalised gap count/list has grown beyond that item's own recorded list** (new endpoints have accumulated since it was filed): do not edit the existing item's body (outside this routine's backlog write scope — mark-shipped-complete and add-missing-Phase-4-items only) — instead, note the delta explicitly in the closure record and Advisory Summary (e.g. "N endpoints missing, up from M at filing — BLG-OPS-xx's own list is stale by <count> items") so the item's owner can reconcile it at their own next review, rather than letting the tracking item silently understate the true gap.
- **Script-derived tracking-item handoff (AUD-2026-08-03-003):** When the delta rule above fires, also emit the fully re-derived current-gap endpoint list (already computed by this check's own diff) into the closure record's Advisory Summary in copy-paste-ready form, and instruct that the next engine actioning the item (or the next `groom backlog` review) apply that list verbatim rather than re-deriving the diff from scratch. This closes a 3-consecutive-cycle recurring drift pattern (`BLG-OPS-111`, v7.9→v7.10→v8.0) caused by the tracking item's list being manually maintained and only ever delta-noted, never corrected.
- Do **not** attempt to fill them in — performance re-runs require a live environment and human coordination
- Raise a backlog item (`BLG-OPS-xx`) titled "Add <N> new endpoints to api_performance_baseline.md re-run" referencing the missing paths, only if no existing open item covers the gap
- Record the gap in the closure record under §6 (Outstanding Actions)
- Record for the Advisory Summary block: "⚠ Endpoint coverage drift: N new paths not yet in api_performance_baseline.md — BLG-OPS-xx filed." (or "— already tracked by BLG-OPS-xx" if referencing an existing item)

This check is **advisory-only** — it does not block closure. If no gap exists, note "Endpoint coverage: no drift" in the closure record.

---

## 8 Same-cycle application pattern

**Same-cycle application pattern (v2.32):** When a Phase 3 or Phase 4 friction item's recommended fix is unambiguous once read closely, apply it at *this* — the immediately-following — Post-Ship Closure's own STEP 8, rather than deferring it to a later cycle. This is the expected default, not an exception requiring special justification. Defer only when the fix genuinely requires design input, a named-authority decision, or context only the next cycle will have — not merely because the friction item's own record frames itself as "needs Head of Specs Team design input" when that input is in fact already implicit in the item's own recommendation text.

---

## 12.6 AI Feature Usage Review Trigger

**Purpose:** `BLG-FEAT-59/60/63`, `BLG-FE-84`, `BLG-OPS-88`, and `BLG-GOV-140/141/142` (and any future analogous cluster) each gate on a 90-day post-ship AI feature usage/cost review, expressed as free-text `Gate criteria` in `claude/backlog/backlog.md`. Before this step existed, nothing fired this review on its own schedule — it surfaced only reactively, when a roadmap rebalance's STEP 3.1 date-lapse scan happened to notice the gate text. This step runs on **every** cycle close, independent of that cycle's own scope, matching the existing always-run pattern of STEP 11/12/12.5 above.

**This step is the trigger mechanism only — it does not conduct the review itself** (real adoption/cost data analysis is a separate, larger body of work, out of scope for this check). Pass through `--dry-run` if `run post-ship` was invoked with `--dry-run` — the scan (steps 1-2) and Advisory Summary line always run, but step 4's backlog-item filing is skipped in dry-run mode (report what would be filed instead).

1. Run `python3 scripts/scan_backlog_gate_conditions.py` (the same script `roadmap_prompt.md` §1.3a already uses for its own date-lapse scan — do not hand-roll a second parser).
2. From its `DATE-LAPSED` output, filter for entries whose `Gate criteria` text matches an AI-feature-usage-review pattern (case-insensitive): contains `AI feature usage review`, `AI adoption`, `AI cost review`, or `90` combined with both `day` and `ship` appearing anywhere in the same entry. It is deliberately broad, not a list of item IDs.
3. If zero matches: record "no AI feature usage review currently due" in the Advisory Summary (§ below) and continue — this is the expected steady state between review windows.
4. If one or more matches: this review is due/overdue.
   - Surface a prominent line in the Advisory Summary naming every matched backlog item ID and its gate date.
   - Check whether a review artefact already exists for this gate date (`docs/ops/*ai*usage*review*<date>*.md` or equivalent — confirm by filename pattern, not by re-deriving the review's content). If one exists, this cluster is already resolved; do not re-flag it, and note the artefact path in the Advisory Summary instead.
   - If no artefact exists: file (or confirm already filed, do not duplicate) a `BLG-GOV-*` backlog item via the standard new-item-addition write-scope exception, owned by **Head of Specs Team; PMO Lead** (the actual review's owning authority — this step does not conduct the review), naming the overdue gate date and every downstream item blocked on it. This makes the overdue review an actionable, tracked item rather than a silent recurring miss.

---

## 2 Roadmap annotation boundary

**Note (STEP 2 / STEP 11 boundary):** Do not write a `*RA:<release> retired — see roadmap_archive.md...*` annotation line at this step, even though prior cycles' roadmap entries show one immediately adjacent to the Current Version section. That line is written by STEP 11 (`roadmap_management_prompt.md`, invoked later in this same routine) when the item is actually archived — it does not yet exist at STEP 2. Writing it here records an archival that has not happened.

---

## 3.1 Remainder estimate

- **Remainder estimate (LL-v9.17-Release-02, applied v9.17 post-ship closure):** for every item kept open under case (i), add a dated note directly under its `**Effort:**` field giving the estimate for the open remainder only (for example `*Remainder estimate 2026-11-17: ~0.5d (TL-09/TL-10 only), post-ship closure <cycle_id>.*`). Leave the original Effort value in place. Release Planning and `workforce_capacity.md`'s "the item's own day figure wins" rule use this note as the item's day figure.

---

## 3.1 Banner on a Known Deviations reference

- **Banner on a Known Deviations backlog reference (LL-v9.16-Closure-01, applied v9.16 post-ship closure):** whenever this step banners an item ✅ COMPLETE without a story that fixed it (a planning-deferred item above, or a split-achievability case (ii) source item), grep `docs/` and `claude/strategy/` for the item ID. If it is the backlog reference of a Known Deviations entry that is still open, record a closure record §6 action for that spec's owner to mark the entry resolved, citing the banner. A story that fixes a deviation updates its spec in the same commit, but a banner touches only `backlog.md`, so nothing else updates the spec.

---

## 8 No deadline before plan release

**No "before `plan release`" deadline on a deferred prompt change (LL-v9.12-Release-01):** Release Planning cannot write `claude/system/`, and no engine with that write scope runs between this closure and the next `plan release`. A deferred action that needs a governance prompt change, given a deadline of "before `plan release`", therefore arrives open and leaves open. For each such action, either apply it at this STEP 8 under the immediate-action rule, or record it in §6 with a backlog item (via `/backlog-add`) and a sprint target. Do not give it a "before `plan release`" deadline.

---

## Process reference and same-cycle application (earlier wording)

**Process Reference:** None — the former process document `docs/team_skills/pmo/processess/post-ship_closure.md` was retired 2026-03-13 (commit `11db3666`, deleted with its whole `processess/` directory); this prompt is the sole authority for the Post-Ship Closure Engine.

**Same-cycle application (v2.32):** when a Phase 3 or Phase 4 friction item's recommended fix is unambiguous, apply it at this STEP 8. That is the default and needs no justification. Defer only when it needs design input, a named-authority decision or context only the next cycle will have. An item that says it "needs design input" already given in its own recommendation is not deferred.

---

## Change Log

See: [`claude/system/changelogs/post_ship_closure_changelog.md`](changelogs/post_ship_closure_changelog.md)
