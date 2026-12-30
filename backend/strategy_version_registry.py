"""
Strategy Version Registry — SI-04 (ST-01, EPIC-01, v7.7, BLG-FEAT-75).

There is no `strategy_version` column on `trade_history` and no separate
version-tracking database table (confirmed absent at v7.7 sprint execution
research — contradicts a stale claim in claude/backlog/backlog.md BLG-FEAT-75
that version-tagged trade history "already exists"). Instead, trades are
attributed to a strategy version by `entry_date` falling within that
version's active window, where each version's effective date comes directly
from claude/strategy/strategy_rules.md's own Change Log table.

This registry is a living reference, not a database table (contract
`strategy_version_comparison_contract.md` §Implementation Notes 2 left the
format "TBD at implementation time" — a hardcoded list mirroring the
canonical Change Log was chosen over a new schema/migration to avoid
introducing storage for data that is already recorded, in a different shape,
in strategy_rules.md itself).

Coverage rule (Strategy Rules & System Intent Owner ruling, 2026-10-06,
ST-05/BLG-BE-137, v9.10, ESC-EXEC-20261006-02): register **only** versions
that change behaviour or parameters. The registry groups trades by the
strategy that produced them (SI-04). A documentation-only version produces
identical trades, so registering it would split comparable trades into
separate cohorts. Every strategy_rules.md Change Log row must therefore be
either a registry entry (behavioural) or listed in
DOCUMENTATION_ONLY_VERSIONS below, in the same commit as the row is added.
tests/test_strategy_version_registry.py derives the version list from the
Change Log and fails on any version that is neither.

Grandfathered: 1.1 ("No behavioural rules changed") predates the ruling and
stays registered. Its window is zero-width (1.2 superseded it the same
day), so removing it would change no attribution. It is not listed in
DOCUMENTATION_ONLY_VERSIONS.

Effective-date rule (Strategy Rules & System Intent Owner ruling, 2026-11-04,
ST-20/BLG-BE-171, v9.15, ESC-EXEC-20261104-03): a **behavioural** version's
effective date is the date its code reaches production -- the day its PR
merges to `main`, which deploys -- not the date the ruling was made.
get_current_strategy_version() stamps `strategy_version_at_entry` from the
registry in the code that is live, so the stamp changes on the deploy date;
a window that opened on the earlier ruling date would put trades stamped
with the previous version into the new version's cohort. The Change Log row
for a behavioural version carries the same date (enforced by
tests/test_strategy_version_registry.py). The rule is date-granular: a trade
entered on the deploy date before the deploy finished carries the previous
stamp. Documentation-only versions are unaffected (not registered).
Applied to 1.15 (ruled 9 October 2026, PR #1970 merged 12 October 2026).
Applied to 1.17 and 1.20 by ST-50 (BLG-BE-203, v9.22): they reached `main` on
17 and 30 October 2026 (2bca2001, 48eab523), a day after they were ruled.

Attribution rule (Strategy Rules & System Intent Owner decision, 2026-07-23,
v7.7 ST-01 sprint execution): each version's window is
[effective_date, next_version's effective_date) in Change Log order. Two
versions sharing the same effective date (1.1 and 1.2, both 18 Feb 2026) are
NOT a data-entry error — 1.1 was superseded same-day, so its window is
zero-width and it will correctly report zero attributable trades /
insufficient_data if ever queried directly. The same holds for 1.20, deployed
an hour before 1.21 on 30 October 2026.
"""

from datetime import date

# Ordered oldest -> newest, per strategy_rules.md "## Change log" table.
STRATEGY_VERSION_REGISTRY = [
    {"version": "1.0", "effective_date": date(2026, 2, 1)},   # "February 2026" — no day specified; first-of-month used for ordering only
    {"version": "1.1", "effective_date": date(2026, 2, 18)},
    {"version": "1.2", "effective_date": date(2026, 2, 18)},
    {"version": "1.3", "effective_date": date(2026, 2, 19)},
    {"version": "1.4", "effective_date": date(2026, 5, 20)},
    # ST-16 (BLG-BE-143, EPIC-03, v9.11): §6.3 in-grace stop freeze. Behavioural
    # (the nightly job no longer ratchets in-grace positions), so registered.
    # ST-20 (BLG-BE-171, v9.15): the deploy date (PR #1970, e07d2a04, merged
    # 2026-10-12), not the 9 October ruling date, per the effective-date rule.
    {"version": "1.15", "effective_date": date(2026, 10, 12)},
    # ST-05 (BLG-GOV-391, EPIC-01, v9.13): §8.4 month-end rebalance exit.
    # Behavioural (live rebalance signals gain §8.1/§8.2 precedence, a
    # status-independent ranking and a same-day-run precondition), so registered.
    {"version": "1.17", "effective_date": date(2026, 10, 17)},
    # ST-03 (BLG-BE-193, EPIC-01, v9.14): §4.2.1/§8.2 unknown regime. Behavioural
    # (an unmeasured market fails the entry gate and gets no entry signals, and
    # never triggers the risk-off exit), so registered.
    {"version": "1.20", "effective_date": date(2026, 10, 30)},
    # ST-09 (BLG-BE-190, EPIC-02, v9.14): §4.1.3 US share formula divides the
    # stop distance by FX. Behavioural (US suggested shares rise by FX²), so
    # registered.
    {"version": "1.21", "effective_date": date(2026, 10, 30)},
    # ST-01 (BLG-FE-244, EPIC-01, v9.15): §4.2.6/§4.2.1 acknowledge-to-proceed.
    # Behavioural (Trade Entry keeps Save disabled until a WARN/FAIL pre-entry
    # check is acknowledged on every route in), so registered.
    {"version": "1.23", "effective_date": date(2026, 11, 4)},
    # ST-27 (BLG-BE-223, EPIC-05, v9.18): §9.1 stock split on an open position.
    # Behavioural (an unconfirmed split suppresses the stop-loss trigger and exit
    # recommendations; a confirmed split adjusts quantity, entry and stops), so
    # registered. Effective date = the PR's merge date (move both dates if later).
    {"version": "1.28", "effective_date": date(2026, 11, 23)},
]

# Change Log versions classified as documentation-only under the 2026-10-06
# coverage rule. Each one's own Change Log summary states that no rule,
# parameter or live behaviour changed.
DOCUMENTATION_ONLY_VERSIONS = frozenset({
    "1.5",   # §13.4 continuity note
    "1.6",   # §13.5 re-attestation cadence
    "1.7",   # §13.5 roster row (ST-06 debrief)
    "1.8",   # §4.1.8 worked example
    "1.9",   # §12.2 trigger, §13.6, §15, §16 process sections
    "1.10",  # §7.2 breakeven floor documented (live since v8.9; no live change)
    "1.11",  # §13.5 roster row (PO-05)
    "1.12",  # §7.1 ATR ruling: formulas unchanged, duplicate copies consolidated
    "1.13",  # §12.3 cross-reference to the parameter ledger
    "1.14",  # §13.3 gap-risk wording clarified
    "1.16",  # §13.5 roster row (ST-25 monthly P&L narrative)
    "1.18",  # §13.3/§13.5 text aligned with v9.10 (weekend-hold removed; PO-05 not on IT-06)
    "1.19",  # Known Deviations entries: §4.1.5 US sizing FX inversion (BLG-BE-190), §8.4 fields completed
    "1.22",  # §13.5 roster row cites ai_thesis_generation.md; generate-thesis retired (ST-22, BLG-BE-163)
    "1.24",  # Change Log row 1.15 dated to its deploy date; effective-date rule (ST-20, BLG-BE-171)
    "1.25",  # §13.2 AI-text clarification; §13.5 roster row (journal summary) (ST-28, BLG-GOV-194)
    "1.26",  # §4.2.1 Known deviation: plan-linked Trade Entry skips the acknowledgement (ESC-CLOSE-20261106-01, BLG-FE-271)
    "1.27",  # §4.2.1 Known deviation (v1.26) resolved (ST-05, EPIC-02, v9.16, BLG-FE-271)
    "1.29",  # §4.2.3 names the earnings sources (ST-12, EPIC-02, v9.21, BLG-OPS-238)
    "1.30",  # §8.4 Known deviation (v1.17) removed: exchange holidays modelled (ST-45, EPIC-05, v9.21, BLG-BE-187)
    "1.31",  # Change Log rows 1.17 and 1.20 dated to their deploy dates (ST-50, EPIC-03, v9.22, BLG-BE-203)
    "1.32",  # §8.3 cross-references §9.1's exit refusal (ST-56, EPIC-03, v9.22, BLG-SPEC-243)
    "1.33",  # §4.1.4 lists a non-positive user FX rate as invalid; no valid size changes (ST-46, EPIC-03, v9.22, BLG-BE-199)
    "1.34",  # §13.5 roster row: plan generation cites its own §13 review (ST-82, EPIC-06, v9.22, BLG-AI-54)
})


def get_current_strategy_version() -> str:
    """Return the version label of the currently active (latest) strategy version.

    ST-01 (EPIC-01, v8.0, BLG-SPEC-78): used to stamp `strategy_version_at_entry`
    on trade_plans/positions at row-creation time. The registry's last entry is the
    current *behavioural* version: documentation-only versions are not registered
    (2026-10-06 coverage rule, module docstring), so trades stamped "1.4" were
    produced by the same rules as every later documentation-only version.
    """
    return STRATEGY_VERSION_REGISTRY[-1]["version"]


def resolve_version_window(version_label: str):
    """Return (start_date, end_date_or_None) for a version label, or None if not found.

    end_date is exclusive; None means the window is still open (current version).
    """
    for i, entry in enumerate(STRATEGY_VERSION_REGISTRY):
        if entry["version"] == version_label:
            start = entry["effective_date"]
            end = (
                STRATEGY_VERSION_REGISTRY[i + 1]["effective_date"]
                if i + 1 < len(STRATEGY_VERSION_REGISTRY)
                else None
            )
            return (start, end)
    return None
