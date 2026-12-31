**Owner:** Head of Specs Team
**Class:** Planning Document (Class 4)
**Status:** Active
**Last Updated:** 2026-12-31 (BLG-GOV-445 queued by AUD-2026-12-31-004, then applied the same day; queue empty); prior — 2026-12-30 (sprint execution `2026-12-29__release-v9.22` EPIC-08 — created)

# Prompt Patch Queue

Batchable governance prompt patches wait here until post-ship closure STEP 8 applies them together, with one version bump per file per release. The rule, and what makes a patch urgent instead, is in `shared_standards.md` §11.

- **Add** a row when a patch is agreed. "Change" gives the exact text to add, replace or remove, so that the closure applies it without redesign.
- **Remove** the row in the commit that applies it. `prompt_change_log.md` then holds the record. A patch the Head of Specs Team rejects is also removed, with the reason in `closure_record.md` §6.

| Added | File | Section | Change | Source |
|-------|------|---------|--------|--------|
