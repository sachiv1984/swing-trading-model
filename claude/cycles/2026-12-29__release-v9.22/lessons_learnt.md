Owner: Head of Specs Team
Class: Operational Record (Class 3)
Status: Active
Last Updated: 2026-12-29

---

# Lessons Learnt — Release Planning 2026-12-29__release-v9.22

## Friction Items

**Friction Item 1: four open P3-next items were already met.**
- **What happened:** `BLG-BE-198`, `BLG-SPEC-223`, `BLG-FEAT-101` and `BLG-FE-279` were each delivered by a story filed under another ID (`BLG-BE-175`, `BLG-SPEC-211`, `BLG-UX-13`, `BLG-FE-295`). None carried a banner. They were found by checking the tier against the source. Two more, `BLG-TECH-31` and `BLG-FE-285`, had only one test left.
- **Implication:** §1.4c's already-met check covers steps 1c and 1d, and looks for banners and notes. Oldest-first selection reaches exactly the items most likely to have been overtaken.
- **Suggested patch (deferred):** before seating a round-robin item, check the file or behaviour its ACs name against `main`. Also, at sprint close, look for open items that a shipped story has met.

**Friction Item 2: an item asked for an edit that Sprint Execution may not make.**
- **What happened:** `BLG-GOV-428` asks for new `Priority` values on 12 backlog items. The named-file rule forbids that field in-sprint. The AC was restated so the sprint records the decision and grooming applies it.
- **Implication:** without the restatement, the story could not have passed as written.
- **Suggested patch (deferred):** at STEP 4, check each AC that writes to `claude/backlog/`, `claude/roadmap/` or `claude/strategy/` against `execution_prompt.md` §7.

**Friction Item 3: oldest-first filling now seats mostly very small stories.**
- **What happened:** 120 stories fill the band that held 90 at v9.21, and 106 are under one day. Every story still pays for its own branch, review and evidence, which the estimates leave out.
- **Classification:** observation. `BLG-GOV-425` (ST-101) measures this cost, and its figure should inform the next capacity decision.

## Prompt Change Classification

There are no action-now patches. Friction Items 1 and 2 are deferred patches. Friction Item 3 is an observation.

```yaml
// ARTEFACT_STATUS
{
  "file": "lessons_learnt.md",
  "cycle_id": "2026-12-29__release-v9.22",
  "phase": "Release",
  "filed_utc": "2026-12-29T18:21:03Z",
  "friction_item_count": 3,
  "action_now_count": 0,
  "deferred_count": 2,
  "status": "Active"
}
```
