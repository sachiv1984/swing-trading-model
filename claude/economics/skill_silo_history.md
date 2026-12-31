**Owner:** Metrics Definitions & Analytics Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-30 (ST-119, BLG-GOV-440, v9.22 — Purpose states the new sustained-failure clause; no reading changes); prior — 2026-12-18 (PR #2404 review — How to update names the Source default, the state-field value and the same-window warning); prior — 2026-12-18 (sprint execution `2026-12-17__release-v9.20` ST-34, BLG-GOV-200 — created; 5 rebalance readings backfilled from the decision log)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Created by:** ST-34 (BLG-GOV-200, EPIC-06, v9.20)

---

# Skill-Silo Reading History

## Purpose

`roadmap_prompt.md` STEP 7.1 (Skill-Silo Alert) takes one reading per rebalance: the governance share (G + D + P stories ÷ all stories) over the last 3 shipped cycles, by the **pooled** method (sum over sum, never a mean of per-cycle percentages; ST-42, BLG-GOV-367). Each reading is already the rolling 3-cycle figure. STEP 7.1 also needs the trend across readings: the direction from the prior reading, how many consecutive readings above the 40% ceiling have not improved by at least 1 point, and how many sit above 60% (the sustained-failure clause, ruling of 2026-12-30). This record keeps one row per rebalance so `scripts/skill_silo_trend.py` can report these without re-reading decision-log prose.

**Ruling (2026-12-18, Metrics Definitions & Analytics Owner, the user in session):** the record stores pooled readings and the script reports the latest reading, its direction and the consecutive above-ceiling count. It does not average readings: three overlapping 3-cycle windows averaged would count cycles twice and break §7.1's pooled-only rule.

## How to update

At each rebalance, STEP 7.1 runs:

```
python3 scripts/skill_silo_trend.py claude/economics/skill_silo_history.md \
    --changelog docs/product/changelog.md --append <rebalance_id> --date <YYYY-MM-DD>
```

The script computes the pooled reading from the changelog's `[U|G|D|P]` tags (the same `skill_silo_diagnostic` that `scripts/compute_rebalance_diagnostics.py` uses), appends the row, and prints the trend STEP 8 records. The Source cell defaults to the rebalance's `run_manifest.md`; pass `--source DL-nnn` when the decision-log entry exists. The script also prints `last_skill_silo_rolling_avg` (pooled % / 100), the value the state field takes, and warns when the window matches the prior row (no cycle shipped in between). Append only; do not edit earlier rows. A rebalance that takes no Skill-Silo reading adds no row.

**Backfill provenance:** the first five rows are the readings recorded at those rebalances (decision-log entry named in the Source column; counts from `claude/roadmap/workforce_capacity.md`'s rebalance sections). Each agrees with `scripts/compute_rebalance_diagnostics.py --silo-history` over the same window (re-checked 2026-12-18). Readings before `2026-10-06__scheduled` were recorded as plain means and are not backfilled; their pooled restatements are in `roadmap_prompt_appendix.md` Part B.

## History (one row per rebalance, oldest first)

| Rebalance | Date | Window | Governance stories (G+D+P) | Total stories | Pooled % | Source |
|-----------|------|--------|----------------------------|---------------|----------|--------|
| 2026-10-06__scheduled | 2026-10-06 | v9.7–v9.9 | 93 | 102 | 91.2 | DL-083 |
| 2026-10-08__scheduled | 2026-10-08 | v9.8–v9.10 | 83 | 95 | 87.4 | DL-084 |
| 2026-10-16__scheduled | 2026-10-16 | v9.10–v9.12 | 78 | 112 | 69.6 | DL-086 |
| 2026-11-03__scheduled | 2026-11-03 | v9.12–v9.14 | 96 | 141 | 68.1 | DL-088 |
| 2026-11-18__scheduled | 2026-11-18 | v9.15–v9.17 | 56 | 93 | 60.2 | DL-089 |
| 2026-12-22__scheduled | 2026-12-22 | v9.18–v9.20 | 65 | 117 | 55.6 | claude/cycles/2026-12-22__scheduled/run_manifest.md |
