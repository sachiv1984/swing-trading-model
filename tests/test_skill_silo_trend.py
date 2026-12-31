"""
ST-34 (BLG-GOV-200, EPIC-06, v9.20) — scripts/skill_silo_trend.py reads the
per-rebalance Skill-Silo record and reports roadmap_prompt.md STEP 7.1's
latest pooled reading, its direction and the consecutive above-ceiling count.
Readings are never averaged (Metrics Definitions & Analytics Owner ruling,
2026-12-18). Covers records with fewer than 3 rows.
"""
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("silo", ROOT / "scripts" / "skill_silo_trend.py")
silo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(silo)

RECORD = ROOT / "claude" / "economics" / "skill_silo_history.md"
HEAD = silo.HEADER + "\n|-----------|------|--------|----------------------------|---------------|----------|--------|\n"


def _record(*rows):
    """rows: (rebalance, gov, total, pct) — dates and windows filled in."""
    body = "".join(f"| {r} | 2026-11-{i + 10:02d} | v9.{i}–v9.{i + 2} | {g} | {t} | {p} | DL-{i} |\n"
                   for i, (r, g, t, p) in enumerate(rows))
    return "# Skill-Silo Reading History\n\n" + HEAD + body + "\nTrailing prose.\n"


# --- the real record -----------------------------------------------------------

def test_committed_record_parses_and_matches_recorded_readings():
    rows = silo.parse_record(RECORD.read_text(encoding="utf-8"))
    assert len(rows) >= 3
    assert [r["pooled_pct"] for r in rows[:5]] == [91.2, 87.4, 69.6, 68.1, 60.2]
    report = silo.trend(rows)
    assert report["latest"]["rebalance"] == rows[-1]["rebalance"]
    assert report["method"] == "pooled"


# --- trend: direction and consecutive above-ceiling count ----------------------

def test_three_readings_above_the_limit_trigger_sustained_failure():
    rows = silo.parse_record(_record(("a", 93, 102, 91.2), ("b", 83, 95, 87.4), ("c", 78, 112, 69.6)))
    report = silo.trend(rows)
    assert report["latest"]["pooled_pct"] == 69.6
    assert report["direction"] == "improved" and report["prior_pct"] == 87.4
    assert report["consecutive_above_ceiling"] == 3 and report["consecutive_above_limit"] == 3
    assert report["consecutive_not_improving"] == 0
    assert report["sustained_failure"] is True and report["skill_silo_alert"] is True


def _trend(*pcts):
    """trend() over readings of these percentages (one decimal, out of 1000)."""
    return silo.trend(silo.parse_record(_record(*[(f"r{i}", round(p * 10), 1000, p) for i, p in enumerate(pcts)])))


@pytest.mark.parametrize("pcts, not_improving, above_limit, fires", [
    ((55.0, 50.0, 48.0, 46.0), 0, 0, False),   # above 40% but falling each time
    ((50.0, 49.5, 49.1, 48.6), 3, 0, True),    # falling by less than 1 point
    ((50.0, 49.0, 48.0, 47.0), 0, 0, False),   # falling by exactly 1 point
    ((42.2, 41.2, 40.2), 0, 0, False),         # exactly 1 point, inexact in floating point
    ((45.0, 46.0, 47.0, 48.0), 3, 0, True),    # rising
    ((45.0, 46.0, 47.0), 2, 0, False),         # the first reading has no prior one
    ((45.0, 46.0, 47.0, 40.0), 0, 0, False),   # at the ceiling resets the count
    ((90.0, 80.0, 70.0), 0, 3, True),          # falling, but above 60%
    ((90.0, 80.0, 60.0), 0, 0, False),         # 60% itself is not above the limit
])
def test_sustained_failure_keys_on_direction_and_the_limit(pcts, not_improving, above_limit, fires):
    report = _trend(*pcts)
    assert report["consecutive_not_improving"] == not_improving
    assert report["consecutive_above_limit"] == above_limit
    assert report["sustained_failure"] is fires
    assert ("applies: >= 2" in silo.render(report)) is fires


def test_the_recorded_readings_no_longer_trigger_the_clause():
    rows = silo.parse_record(RECORD.read_text(encoding="utf-8"))[:6]
    report = silo.trend(rows)
    assert report["consecutive_above_ceiling"] == 6  # the clause as defined before 2026-12-30
    assert report["sustained_failure"] is False


def test_the_prompt_states_the_clause_the_script_applies():
    text = (ROOT / "claude" / "system" / "roadmap_prompt.md").read_text(encoding="utf-8")
    clause = next(line for line in text.splitlines() if line.startswith("**Mandatory pull-forward on sustained failure"))
    for words in ("3 or more consecutive", "above 40%", "at least 1 point", "above 60%", "BLG-GOV-440"):
        assert words in clause


def test_a_reading_at_the_ceiling_resets_the_count():
    # 40/100 = 40.0 is "at or below 40%" (§7.1 v9.35), so it breaks the run
    rows = silo.parse_record(_record(("a", 50, 100, 50.0), ("b", 40, 100, 40.0), ("c", 41, 100, 41.0),
                                     ("d", 45, 100, 45.0)))
    report = silo.trend(rows)
    assert report["consecutive_above_ceiling"] == 2
    assert report["sustained_failure"] is False
    assert report["direction"] == "worsened"


def test_latest_at_ceiling_has_zero_count_and_no_alert():
    report = silo.trend(silo.parse_record(_record(("a", 60, 100, 60.0), ("b", 40, 100, 40.0))))
    assert report["consecutive_above_ceiling"] == 0
    assert report["skill_silo_alert"] is False


def test_unchanged_direction():
    report = silo.trend(silo.parse_record(_record(("a", 1, 2, 50.0), ("b", 2, 4, 50.0))))
    assert report["direction"] == "unchanged"


def test_readings_are_not_averaged():
    # mean of the three readings would be 55.0; the report must carry the latest pooled reading only
    rows = silo.parse_record(_record(("a", 90, 100, 90.0), ("b", 30, 100, 30.0), ("c", 45, 100, 45.0)))
    report = silo.trend(rows)
    assert report["latest"]["pooled_pct"] == 45.0
    assert "55.0" not in json.dumps(report) and "55.0" not in silo.render(report)


# --- fewer than 3 rows ---------------------------------------------------------

def test_two_rows_above_ceiling_do_not_reach_sustained_failure():
    report = silo.trend(silo.parse_record(_record(("a", 93, 102, 91.2), ("b", 83, 95, 87.4))))
    assert report["readings"] == 2
    assert report["consecutive_above_ceiling"] == 2
    assert report["sustained_failure"] is False


def test_one_row_has_no_direction():
    report = silo.trend(silo.parse_record(_record(("a", 56, 93, 60.2))))
    assert report["direction"] is None and report["prior_pct"] is None
    assert report["consecutive_above_ceiling"] == 1
    assert "only one reading" in silo.render(report)


def test_empty_record_reports_no_readings():
    report = silo.trend(silo.parse_record(_record()))
    assert report["readings"] == 0 and report["latest"] is None
    assert "No readings recorded." in silo.render(report)


# --- record validation -----------------------------------------------------------

@pytest.mark.parametrize("text, message", [
    ("no table here\n", "header not found"),
    (_record(("a", 56, 93, 60.3)), "differs from 56/93 = 60.2"),  # 60.215 rounds to 60.2, not 60.3
    (_record(("a", 0, 0, 0.0)), "total > 0"),
    (_record(("a", 94, 93, 101.1)), "G+D+P <= total"),
    (_record(("a", "x", 93, 60.2)), "must be numbers"),
    (_record(("a", 56, 93, 60.2), ("a", 56, 93, 60.2)), "appears twice"),
    (HEAD + "| a | 2026-11-18 | v9.1 | 1 | 2 |\n", "expected 7 cells"),
    (HEAD + "| a | 18/11/2026 | v9.1 | 1 | 2 | 50.0 | s |\n", "not YYYY-MM-DD"),
])
def test_bad_records_are_errors(text, message):
    with pytest.raises(silo.RecordError, match=message.replace("(", r"\(").replace("+", r"\+")):
        silo.parse_record(text)


# --- changelog reading and append ------------------------------------------------

CHANGELOG = """# Changelog

## v9.19
Cycle: 2026-12-10__release-v9.19
### Tech backlog items shipped
- [ST-01] [U] a
- [ST-02] [G] b
- [ST-03] [G] c

## v9.18
Cycle: 2026-11-18__release-v9.18
### Tech backlog items shipped
- [ST-01] [U] a
- [ST-02] [D] b

## v9.17
Cycle: 2026-11-11__release-v9.17
### Tech backlog items shipped
- [ST-01] [P] a
- [ST-02] [U] b

## v9.16
Cycle: 2026-11-06__release-v9.16
### Tech backlog items shipped
- [ST-01] [G] a
"""


def test_changelog_reading_matches_compute_rebalance_diagnostics(tmp_path):
    path = tmp_path / "changelog.md"
    path.write_text(CHANGELOG)
    reading = silo.current_reading(path)
    # v9.17–v9.19: G+D+P = 2 + 1 + 1 = 4 of 7 stories = 57.1%
    assert reading == {"window": "v9.17–v9.19", "governance": 4, "total": 7, "pooled_pct": 57.1}


def test_changelog_with_fewer_than_three_cycles_is_an_error(tmp_path):
    path = tmp_path / "changelog.md"
    path.write_text(CHANGELOG.split("## v9.17")[0])
    with pytest.raises(silo.RecordError, match="fewer than 3"):
        silo.current_reading(path)


def test_cli_append_adds_one_row_and_reports_it(tmp_path, capsys):
    record, changelog = tmp_path / "record.md", tmp_path / "changelog.md"
    record.write_text(_record(("a", 93, 102, 91.2), ("b", 83, 95, 87.4)))
    changelog.write_text(CHANGELOG)
    args = [str(record), "--changelog", str(changelog), "--append", "2026-12-18__scheduled", "--date", "2026-12-18"]
    assert silo.main(args) == 0
    out = capsys.readouterr().out
    assert "Latest: 2026-12-18__scheduled (2026-12-18) — 57.1% pooled (4/7, v9.17–v9.19)" in out
    assert "Changelog reading now: 57.1% pooled" in out
    rows = silo.parse_record(record.read_text())
    assert [r["rebalance"] for r in rows] == ["a", "b", "2026-12-18__scheduled"]
    assert record.read_text().endswith("Trailing prose.\n")
    assert silo.main(args) == 1  # the same rebalance again is refused
    assert len(silo.parse_record(record.read_text())) == 3


def test_cli_exit_codes(tmp_path, capsys):
    assert silo.main([str(RECORD)]) == 0
    assert silo.main([str(RECORD), "--json"]) == 0
    bad = tmp_path / "bad.md"
    bad.write_text(_record(("a", 56, 93, 60.3)))
    assert silo.main([str(bad)]) == 1
    assert silo.main([str(tmp_path / "missing.md")]) == 2
    assert silo.main([str(RECORD), "--append", "x"]) == 2


def test_cli_json_output(capsys):
    assert silo.main([str(RECORD), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["step_7_1_skill_silo_trend"]["method"] == "pooled"
    assert data["changelog_reading"] is None


# --- PR #2404 review fixes -----------------------------------------------------

def test_report_gives_the_state_field_as_a_fraction():
    report = silo.trend(silo.parse_record(_record(("a", 56, 93, 60.2))))
    assert report["last_skill_silo_rolling_avg"] == 0.602  # .claude_current_state.json unit, not 60.2
    assert "last_skill_silo_rolling_avg: 0.602" in silo.render(report)


def test_empty_record_report_has_the_same_keys_as_a_full_one():
    full = silo.trend(silo.parse_record(_record(("a", 56, 93, 60.2))))
    empty = silo.trend([])
    assert set(empty) == set(full)
    assert empty["last_skill_silo_rolling_avg"] is None


def test_append_source_defaults_to_the_run_manifest(tmp_path):
    record, changelog = tmp_path / "record.md", tmp_path / "changelog.md"
    record.write_text(_record(("a", 93, 102, 91.2)))
    changelog.write_text(CHANGELOG)
    assert silo.main([str(record), "--changelog", str(changelog), "--append", "2026-12-20__scheduled",
                      "--date", "2026-12-20"]) == 0
    assert silo.parse_record(record.read_text())[-1]["source"] == "claude/cycles/2026-12-20__scheduled/run_manifest.md"


def test_append_over_the_same_window_warns_but_still_appends(tmp_path, capsys):
    record, changelog = tmp_path / "record.md", tmp_path / "changelog.md"
    changelog.write_text(CHANGELOG)
    record.write_text(HEAD + "| a | 2026-12-18 | v9.17–v9.19 | 4 | 7 | 57.1 | DL-1 |\n")
    assert silo.main([str(record), "--changelog", str(changelog), "--append", "b", "--date", "2026-12-19"]) == 0
    assert "WARN: b reads the same window (v9.17–v9.19) as a" in capsys.readouterr().err
    assert len(silo.parse_record(record.read_text())) == 2


def test_append_over_a_new_window_does_not_warn(tmp_path, capsys):
    record, changelog = tmp_path / "record.md", tmp_path / "changelog.md"
    changelog.write_text(CHANGELOG)
    record.write_text(_record(("a", 93, 102, 91.2)))
    assert silo.main([str(record), "--changelog", str(changelog), "--append", "b", "--date", "2026-12-19"]) == 0
    assert "WARN" not in capsys.readouterr().err
