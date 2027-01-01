---
name: backlog-add
description: Add one or more items to the product backlog (claude/backlog/backlog.md) with correct IDs, formatting, and section placement. Use this skill whenever the user says "add to the backlog", "file this for later", "track this", "we should backlog this", or any time bugs, gaps, ideas, or improvement actions surface during a session that aren't being actioned immediately. Also use proactively after delivery verification or sprint closure when deviations or observations produce follow-up items.
---

# Backlog Add

Adds one or more correctly-formatted, correctly-IDed items to `claude/backlog/backlog.md`.

## Step 0 — Load lessons

Read `.claude/skills/lessons_learnt.md` before doing anything else. Look for entries tagged `[backlog-add]` and apply them now. If the file doesn't exist, continue.

## Step 1 — Scan existing IDs

Read `claude/backlog/backlog.md` in full **and** `claude/backlog/backlog_archive.md` in full. For every ID namespace, record the highest number currently in use across **both files** — archived items still consume their ID and must never be reused. Search for `### BLG-{NAMESPACE}-` in both files; take the maximum across both.

| Namespace | Covers | Example |
|-----------|--------|---------|
| BLG-GOV-xx | Governance process items | BLG-GOV-09 |
| BLG-FE-xx | Frontend / UX items | BLG-FE-07 |
| BLG-QA-xx | QA and test automation | BLG-QA-06 |
| BLG-OPS-xx | Operational / infrastructure | BLG-OPS-09 |
| BLG-SPEC-Dxx | Spec debt (sequential, not padded) | BLG-SPEC-D15 |
| BLG-TECH-xx | Platform / technical debt | BLG-TECH-05 |
| BLG-BE-xx | Backend engineering | BLG-BE-04 |
| BLG-FEAT-xx | User-facing product features | BLG-FEAT-11 |
| BLG-UX-xx | UX / interaction design | BLG-UX-01 |
| TEST-GAP-xxx | Test coverage gaps | TEST-GAP-EPIC-05-SLIP |

**Also scan other branches (BLG-QA-279, ST-41, v9.19).** Run `git fetch origin` first, then read `claude/backlog/backlog.md` and `backlog_archive.md` on `origin/main` and on every open `origin/exec/<active_cycle>/*` branch (`git show <ref>:claude/backlog/backlog.md`), and take the maximum across all of them. Another open EPIC branch may already have filed the next number. `scripts/check_staged_backlog_ids.py` (pre-commit) blocks a commit that cites an unfiled ID or files an ID another open branch uses.

Assign each new item ID = highest in its namespace + 1. Never reuse an ID even if the prior holder was archived.

## Step 2 — Determine namespace for each item

Use this guide:
- Governance process, prompt changes, workflow policy → **BLG-GOV**
- Frontend component, page, UX interaction → **BLG-FE** (or **BLG-UX** for pure navigation/layout)
- QA infrastructure, test automation, test tooling → **BLG-QA**
- Operational runbook, CI/CD, infrastructure, monitoring → **BLG-OPS**
- Spec debt — missing, wrong, or outdated documentation → **BLG-SPEC-D**
- Platform / third-party / non-feature technical debt → **BLG-TECH**
- Backend endpoint, service, data model → **BLG-BE**
- Net-new user-facing product feature → **BLG-FEAT**
- Test scenario coverage gap → **TEST-GAP**

When in doubt, ask the user which namespace fits best.

## Step 3 — Gather item details

For each item, collect the following. Infer as much as possible from the user's description; only ask about fields you genuinely cannot determine:

| Field | Required | Guidance |
|-------|----------|---------|
| Title | Yes | Short imperative phrase — "Add X", "Fix Y", "Define Z" |
| Priority | Yes | P0 Critical / P1 High / P2 Medium / P3 Low |
| Type | Yes | e.g. "Governance Process", "Frontend / UX", "Spec Debt", "QA / Test Automation" |
| Owner | Yes | One or more role names from `claude/agents/` |
| Source | Yes | Where it came from: session date, deviation ID, user request, etc. |
| Effort | Yes | XS (<1h) / S (~0.5d) / M (~1–2d) / L (~3–5d) / H (>5d) |
| Provisional-Target | Yes | vX.Y — use the next release after current if unsure |
| Problem | Yes | 2–4 sentences: what is broken or missing, and why it matters |
| Scope | Yes | Bullet list of what will actually be done |
| Acceptance Criteria | Yes | Bullet list of verifiable, observable outcomes. Where evidence must be recorded, name the QA evidence log of the cycle that will execute the item, never a file of the cycle filing it (sealed at its post-ship closure; LL-v9.19-Release-03) |
| Found | P0–P2 | Exactly `before merge`, `after merge, vX.Y` (the release that shipped the fault, or `unknown release`) or `not a defect`. Pre-commit and CI refuse a new P0–P2 item without it; the workforce scorecard counts it |
| Cause | P0–P2 faults | `this release, vX.Y - money` (or `stops`, `security`, `stored data`, `other`) when this release's work caused it, else `older fault`. An older fault needs a real `vX.Y` target. Only the user can defer it past that: `**Deferral approved:** the user, YYYY-MM-DD, vX.Y, <why>` names the target given up. Checked by `scripts/check_defect_limits.py` |
| Depends on | No | Other BLG-xxx items; only include if a hard dependency exists |

Draft the full item and show it to the user for confirmation before writing to the file. If adding multiple items, show all drafts together.

**Inside a governed routine (LL-v9.18-Closure-01, Head of Specs Team ruling 2026-12-22, AUD-2026-12-22-001):** when a governed routine (`run sprint`, `run delivery verification`, `run post-ship`, `run audit` follow-ups and the like) files an item whose content the user has already ruled on in this session, write it without a separate confirmation stop, and list its ID, title and priority in the routine's output. Any field the user has not ruled on (priority, owner, target) still needs confirmation. Standalone use always confirms.

## Step 4 — Find the insertion point

New items go under the **correct existing type section** in the active items area. The backlog is organised by type — never create a new numbered session section.

Read the top of `backlog.md` for the Placement Rule if present. Type sections are:

| Type | Section |
|------|---------|
| Platform / technical debt | §1 (BLG-TECH) |
| Product features | §2 (BLG-FEAT) |
| Frontend / UX | §3 (BLG-FE, BLG-UX) |
| Backend engineering | §4 (BLG-BE) |
| QA / test automation | §5 (BLG-QA, TEST-GAP) |
| Operations / infrastructure | §6 (BLG-OPS) |
| Spec debt | §7 (BLG-SPEC-D) |
| Governance process | §8 (BLG-GOV) |

Append the new item at the **bottom of the matching type section**, before the next `##` heading or `<!-- release-plan-marker -->` comment.

Never insert items inside a release slice section, a closed items table, or before existing active sections. Never create a new `## N. New Backlog Items — Session YYYY-MM-DD` section — this pattern was retired (lessons_learnt.md 2026-04-03).

## Step 5 — Write the item

Use this exact template for every item:

```
### {ID} — {Title}
**Priority:** {P0|P1|P2|P3} ({Critical|High|Medium|Low})
**Type:** {type}
**Owner:** {owner role(s)}
**Source:** {source description} — {YYYY-MM-DD}
**Effort:** {XS|S|M|L|H} ({human-readable estimate})
**Provisional-Target:** {vX.Y}
[**Found:** {before merge | after merge, vX.Y | not a defect} — P0 to P2 only]
[**Cause:** {this release, vX.Y - money|stops|security|stored data|other | older fault} — P0 to P2 faults only]
[**Depends on:** {BLG-xxx (description)} — only if applicable]

**Problem**
{2–4 sentences describing the gap or pain point and why it matters}

**Scope**
- {what will be done}
- {what will be done}

**Acceptance Criteria**
- {verifiable outcome}
- {verifiable outcome}

---
```

## Step 6 — Update the header

Update the `**Last Updated:**` line at the top of `backlog.md` to:
```
**Last Updated:** {YYYY-MM-DD} (session — {N} new item(s) added: {comma-separated IDs})
```

## Step 7 — Confirm

Tell the user:
- IDs assigned and titles
- Section they were added to
- That the Last Updated header was updated

## Error handling and lessons learnt

If anything goes wrong — wrong ID assigned, wrong section chosen, format rejected by user, duplicate ID detected — do the following immediately:

1. Fix the mistake in the file.
2. Append an entry to `.claude/skills/lessons_learnt.md`:

```
| {YYYY-MM-DD} | backlog-add | {what went wrong — be specific} | {what the correct approach is} |
```

Apply the fix in the same session. The goal is that this class of mistake never happens again.
