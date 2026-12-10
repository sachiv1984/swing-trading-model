Owner: Head of Specs Team
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-10

---

# Lessons Learnt — Release Planning 2026-12-10__release-v9.19

## Friction Items

**Friction Item 1: a "run a rebalance first" carry-forward was skipped for the second time in three releases.** v9.18's closure Carry-Forward #2 asked for `run roadmap --reason "scheduled"` before `plan release`, as v9.16's did before v9.17. Both times the Product Owner named the release directly, §-1.2 cleared on the named line, and the carry-forward was read only at STEP 0, after the run had started (v9.17 Friction Item 3 recorded the same gap). Recommendation: §-1.2, when it clears on a named release line, reads the prior closure's Carry-Forward for a rebalance-first row and, if present and not done, stops for the Product Owner to confirm going ahead. Deferred to the Head of Specs Team (`release_planning_prompt.md` §-1.2).

**Friction Item 2: a re-gated clearance date was counted from the wrong release.** At v9.11, `BLG-OPS-53`'s gate was restated as "clears 2026-11-22 (6 months after the v4.0 ship)". `claude_audit_log` shipped in v4.2 (2026-05-29), not v4.0, so the true date was 2026-11-29. Both dates have passed, so this run's clearance is unaffected. Observation: §1.3a bound 4 already asks for "a correct, concrete clearance date"; no prompt change proposed.

**Friction Item 3: a backlog item's AC told evidence to go into a closed cycle's file.** `BLG-OPS-224` (filed at v9.18 delivery verification) asks for its result in `claude/cycles/2026-11-18__release-v9.18/delegation_log.md`. That cycle closed on 2026-12-10, and CLAUDE.md forbids editing sealed artefacts. The AC's fallback ("or the relevant QA evidence log") made a restatement possible. Recommendation: items filed at delivery verification or post-ship closure name the executing cycle's QA evidence log, not the filing cycle's files. Deferred to the Head of Specs Team (`delivery_verification_prompt.md` STEP 4.1; the `backlog-add` skill).

## Prompt Change Classification

No action-now patches. Friction Items 1 and 3 are deferred patches. Friction Item 2 is an observation.

```yaml
// ARTEFACT_STATUS
{
  "file": "lessons_learnt.md",
  "cycle_id": "2026-12-10__release-v9.19",
  "phase": "Release",
  "filed_utc": "2026-12-10T12:24:00Z",
  "friction_item_count": 3,
  "action_now_count": 0,
  "deferred_count": 2,
  "status": "Active"
}
```
