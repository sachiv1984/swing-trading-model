Owner: Head of Specs Team
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-22

---

# Lessons Learnt — Release Planning 2026-12-22__release-v9.21

## Friction Items

**Friction Item 1: a committed item that was already met was seated first.**
- **What happened:** the v9.20 closure's Carry-Forward #1 and the rebalance's v9.21 §3 section both list `BLG-OPS-235` as open. But its own ✅ COMPLETE note records both ACs met at v9.20 ST-21 (commit `ce663565`, production run 51035584696). The first selection pass seated it under step 1/1c. The post-selection read found the note, and the selection was rerun.
- **Implication:** an "open" list copied from delivery verification into the closure, and then into the rebalance's committed table, is not re-checked against the item. §1.4c step 1c and step 1d trust those lists.
- **Suggested patch (deferred):** §1.4c steps 1c and 1d read each named item's Notes for a ✅ COMPLETE or met-AC record before seating it. Alternatively, `post_ship_closure.md` re-reads each Carry-Forward item at write time.

**Friction Item 2: filling a doubled band oldest-first pulls in mostly debt.**
- **What happened:** with the ceiling doubled, the round-robin seated 64 P3/P4 items (29.35d). The oldest-filed items in every category are governance, spec and QA debt, so the build share fell to 24% (v9.20: 54%). Meanwhile the Skill-Silo reading is in a sustained failure (55.6% pooled).
- **Implication:** §1.4c has no build-share floor. The STEP 3 rotation advisory only orders the EPIC table. A capacity increase meant to clear backlog does clear it (Δ leftover −14.70), but it worsens the silo metric the rebalance is trying to correct.
- **Classification:** observation for the next rebalance's STEP 7.1 reading. If the Product Owner wants a floor, it is a §1.4c rule change for Roadmap Rebalance and the Head of Specs Team to rule on.

**Friction Item 3: the §-1.7 change-log check did not reach `claude/system/shared/`.**
- **What happened:** this run's scripted check also scanned `claude/system/shared/*.md`. Three v1.0 files (`escalation_subroutine.md`, `governance_stack.md`, `lock_recovery_procedure.md`) have no `prompt_change_log.md` row. Earlier runs' checks covered only the top-level directory.
- **Implication:** either the `shared/` files are in §11's scope and need rows, or §-1.7 should say they are exempt.
- **Suggested patch (deferred):** Head of Specs Team rules on scope. This is Outstanding Action 5.

## Prompt Change Classification

There are no action-now patches. Friction Items 1 and 3 are deferred patches. Friction Item 2 is an observation.

```yaml
// ARTEFACT_STATUS
{
  "file": "lessons_learnt.md",
  "cycle_id": "2026-12-22__release-v9.21",
  "phase": "Release",
  "filed_utc": "2026-12-22T21:40:00Z",
  "friction_item_count": 3,
  "action_now_count": 0,
  "deferred_count": 2,
  "status": "Active"
}
```
