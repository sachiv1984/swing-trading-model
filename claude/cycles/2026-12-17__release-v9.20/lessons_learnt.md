Owner: Head of Specs Team
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-17

---

# Lessons Learnt — Release Planning 2026-12-17__release-v9.20

## Friction Items

**Friction Item 1: readiness was first judged from the prior run's exclusion list, not from the current item.**
- **What happened:** the first selection pass excluded `BLG-GOV-200` and `BLG-GOV-201` as "no ACs", the reason v9.19's run manifest gave. But the v9.19 post-ship closure had added ACs to both that morning (2026-12-17, its §6 row 5 disposition). The mistake was caught when closure §6 was read, before any artefact was published. The pool and selection were rerun, which changed four round-robin seats.
- **Implication:** an exclusion carried from the last run is a claim to re-check against the item's current text, not a disposition. §1.3a already requires each scripted list to be read; the manual "not ready" list has no such rule.
- **Suggested patch (deferred):** a short §1.4c note. Every item on the not-ready list is re-read this run, and a reason copied from a prior manifest is confirmed against the item before it is reused.

**Friction Item 2: closure §6 rows that ask Release Planning to seat P3 items have no §1.4c tier.**
- **What happened:** v9.19 closure §6 rows 4 and 6 named `BLG-SPEC-245`, `BLG-FE-277` and `BLG-BE-215` with deadlines of "v9.20" or "next Release Planning run". The round-robin reaches none of them, so each needed an override, as `BLG-OPS-224` did at v9.19 (from a Carry-Forward row).
- **Implication:** two releases in a row have used overrides for closure-named P3 items. A row's deadline is a governed closure output, like the step 1a items, but nothing seats it.
- **Suggested patch (deferred):** either a §1.4c step 1d (seat ready items that a prior closure §6 row or Carry-Forward row names for this release), or a `post_ship_closure.md` rule that such rows set `Source`/`Provisional-Target` so step 1a covers them.

**Friction Item 3: a third release was planned without the rebalance its closure asked for.**
- **What happened:** the v2.77 §-1.2 question fired as designed, and the Product Owner chose to proceed. v9.20 therefore has no theme or §3 section from a rebalance, and once `BLG-SEC-48` is seated the DL-089 Phase 4 plan has no unseated row. The next release will have no programme or section to seat from.
- **Implication:** no prompt change is needed; the gate did its job. The rebalance is now the first action before v9.21.
- **Classification:** observation, carried as Outstanding Action 2.

## Prompt Change Classification

No action-now patches. Friction Items 1 and 2 are deferred patches. Friction Item 3 is an observation.

```yaml
// ARTEFACT_STATUS
{
  "file": "lessons_learnt.md",
  "cycle_id": "2026-12-17__release-v9.20",
  "phase": "Release",
  "filed_utc": "2026-12-17T12:45:00Z",
  "friction_item_count": 3,
  "action_now_count": 0,
  "deferred_count": 2,
  "status": "Active"
}
```
