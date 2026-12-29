"""
ST-48 (BLG-SPEC-191, EPIC-07, v9.14) — scripts/compute_effort_weighted_pvr.py
parse_effort_weight() weights exactly the values docs/specs/metrics_definitions.md
Appendix F's effort normalisation table lists, one example per table row.
"""
import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("pvr", ROOT / "scripts" / "compute_effort_weighted_pvr.py")
pvr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pvr)


@pytest.mark.parametrize("effort, weight", [
    # Direct numeric with unit
    ("8.00d", 8.0),
    ("4.0 days", 4.0),
    # Numeric with band annotation
    ("0.5 (XS)", 0.5),
    ("9.0 (S+S+S+M+M+M+S)", 9.0),
    # Bare numeric
    ("0.75", 0.75),
    # Band with a day range at the start of its parenthetical
    ("S (~0.5-1d)", 0.75),
    ("M (~1–2 days)", 1.5),
    ("S (~0.5–1d, pending root cause)", 0.75),
    # Band with a single day quantity
    ("S (~0.5d)", 0.5),
    ("S (~1 day)", 1.0),
    ("M (~2 days, 3 small sub-items)", 2.0),
    # Hour- or minute-scale quantity: days at 8 hours a day, never below 0.15
    ("XS (<1h)", 0.15),
    ("XS (<1 hour)", 0.15),
    ("XS (~0.5 hr)", 0.15),
    ("S (~4 hrs)", 0.5),
    ("M (~10 hrs)", 1.25),
    ("M (~8-12 hrs)", 1.25),
    ("XS (~1.2h)", 0.15),
    ("S (~2h)", 0.25),
    ("XS (~15min)", 0.15),
    ("XS (~30m)", 0.15),
    ("S (~90 mins)", 0.1875),
    ("S (~240m)", 0.5),
    # "<" is always the floor
    ("XS (<1h, plus a live measurement re-run)", 0.15),
    # Parenthetical that does not start with a quantity -> band midpoint
    ("M (Product Owner-confirmed scope, 2026-08-14 — see below)", 1.75),
    ("XS (confirmation only, once DB access is available)", 0.4),
    ("M (2026-08-14 PO-confirmed)", 1.75),
    ("S (3 sub-items)", 0.75),
    ("L (2M+1S)", 3.5),
    ("L (3 M stories)", 3.5),
    # Band alone
    ("XS", 0.4), ("S", 0.75), ("M", 1.75), ("L", 3.5), ("VL", 3.5), ("VH", 12.0),
])
def test_table_rows_are_weighted(effort, weight):
    assert pvr.parse_effort_weight(effort) == pytest.approx(weight)


@pytest.mark.parametrize("effort", ["S–M (~1–2d)", "VS", "VS (~0.1-0.2d)", "TBD"])
def test_values_outside_the_table_are_not_weighted(effort):
    assert pvr.parse_effort_weight(effort) is None


# ST-87 (BLG-GOV-384, EPIC-08, v9.21): the window is an argument.

FOLDERS = {(8, 9): "a__release-v8.9", (9, 0): "c__release-v9.0",
           (9, 1): "d__release-v9.1", (9, 10): "e__release-v9.10"}


def test_a_window_is_every_release_in_it_in_version_order():
    assert [v for v, _ in pvr.expand_window("v8.9-v9.1", FOLDERS)] == ["v8.9", "v9.0", "v9.1"]
    whole = {**FOLDERS, **{(9, n): f"f__release-v9.{n}" for n in range(1, 10)}}
    assert pvr.expand_window("v9.1-v9.10", whole)[-1] == ("v9.10", "e__release-v9.10")


def test_a_release_missing_inside_the_window_is_an_error():
    gap = {**FOLDERS, **{(9, n): f"f__release-v9.{n}" for n in range(1, 10) if n != 4}}
    with pytest.raises(pvr.WindowError, match="v9.4"):
        pvr.expand_window("v9.1-v9.10", gap)


def test_a_release_with_no_changelog_entry_is_an_error():
    with pytest.raises(pvr.WindowError, match="v9.99 has no changelog entry"):
        pvr.expand_window("v9.99-v9.99", {(9, 99): "x__release-v9.99"})


@pytest.mark.parametrize("window", ["v9.1", "9.0-9.1", "v9.1-v8.9", "v9.1-v9.5", "v7.0-v9.1", "v9.0-v9.1x"])
def test_a_window_that_cannot_be_computed_is_an_error(window):
    with pytest.raises(pvr.WindowError):
        pvr.expand_window(window, FOLDERS)


def _readings(capsys, *args):
    assert pvr.main(list(args)) == 0
    out = capsys.readouterr().out
    return [line.split(": ")[1] for line in out.splitlines() if "Effort-weighted PVR:" in line], out


def test_no_argument_run_still_prints_the_five_backfilled_readings(capsys):
    """Appendix F's values. v9.1-v9.5 and v9.3-v9.7 were 0.021 and 0.093 before ST-48 (v9.14)."""
    readings, out = _readings(capsys)
    assert readings == ["0.457", "0.115", "0.109", "0.024", "0.104"]
    assert "MISMATCH" not in out


def test_a_window_outside_the_backfill_needs_no_edit(capsys):
    readings, out = _readings(capsys, "--window", "v9.6-v9.10")
    assert len(readings) == 1
    assert "Missing effort lookups: 0 of 155" in out


def test_an_unknown_release_exits_2_and_names_it(capsys):
    assert pvr.main(["--window", "v9.6-v99.9"]) == 2
    assert "v99.9" in capsys.readouterr().err
