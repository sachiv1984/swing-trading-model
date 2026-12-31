Owner: Head of Specs Team
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-31

---

# Lessons Learnt — Release Planning 2026-12-31__release-v9.23

## Friction Items

**Friction Item 1: the pool now barely exceeds the doubled band.**
- **What happened:** the ready pool was 59.60d against 56.00d, and 3 items were left. P3-next is capped at 2 × the standing band's upper bound (56d), which is one doubled release.
- **Implication:** at double capacity the selection order decides almost nothing, and the next release starts from an almost empty P3-next.
- **Classification:** observation, for the rebalance that is due and for `BLG-GOV-454` (ST-98).

**Friction Item 2: a filing date can be read from the wrong place.**
- **What happened:** the first script took the first date on each `**Source:**` line. On 88 items that is a cycle ID, not the filing date at the end of the line. It was corrected and the selection re-run before anything was written. The seated items did not change.
- **Suggested patch (deferred):** in §1.4c step 3, say that the filing date is the last date on the `**Source:**` line that is not part of a cycle ID.

**Friction Item 3: the spec-debt age depends on when the script runs.**
- **What happened:** `report_spec_debt_aging.py` gave 8 ⚠ items before this cycle's folder existed and 10 after, because it counts cycle folders.
- **Suggested patch (deferred):** in §1.1, run the script before STEP 0 creates the folder, or say that the current cycle does not count.

## Prompt Change Classification

There are no action-now patches. Friction Items 2 and 3 are deferred patches. Friction Item 1 is an observation.

```yaml
// ARTEFACT_STATUS
{
  "file": "lessons_learnt.md",
  "cycle_id": "2026-12-31__release-v9.23",
  "phase": "Release",
  "filed_utc": "2026-12-31T11:05:22Z",
  "friction_item_count": 3,
  "action_now_count": 0,
  "deferred_count": 2,
  "status": "Active"
}
```
