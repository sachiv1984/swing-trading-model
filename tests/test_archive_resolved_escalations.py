"""ST-77 (BLG-GOV-424, EPIC-08, v9.21): Resolved escalations leave the state file."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "archive_resolved_escalations", ROOT / "scripts" / "archive_resolved_escalations.py")
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


def record(disposition, summary="s"):
    return {"cycle": "c", "summary": summary, "owning_authority": "PMO Lead",
            "sla_due_utc": "2026-12-01T00:00:00Z", "disposition": disposition}


STATE = {
    "active_cycle": "c",
    "open_escalations": {"ESC-1": record("Resolved"), "ESC-2": record("Open")},
    "deferred_escalations": {"ESC-3": record("Deferred"), "ESC-4": record("Resolved")},
}


@pytest.fixture
def files(tmp_path):
    state = tmp_path / "state.json"
    state.write_text(json.dumps(STATE))
    return state, tmp_path / "escalations" / "resolved_archive.json"


def test_only_resolved_records_move_and_are_unchanged(files):
    state, archive = files
    assert mod.main([], *files) == 0
    after = json.loads(state.read_text())
    assert list(after["open_escalations"]) == ["ESC-2"]
    assert list(after["deferred_escalations"]) == ["ESC-3"]
    assert after["active_cycle"] == "c"
    assert json.loads(archive.read_text())["records"] == {
        "ESC-1": STATE["open_escalations"]["ESC-1"],
        "ESC-4": STATE["deferred_escalations"]["ESC-4"],
    }


def test_second_run_changes_nothing(files):
    mod.main([], *files)
    before = [p.read_bytes() for p in files]
    assert mod.main([], *files) == 0
    assert [p.read_bytes() for p in files] == before


def test_rerun_finishes_a_move_that_stopped_after_the_archive_write(files):
    state, archive = files
    mod.main([], *files)
    state.write_text(json.dumps(STATE))
    assert mod.main([], *files) == 0
    assert list(json.loads(state.read_text())["open_escalations"]) == ["ESC-2"]
    assert len(json.loads(archive.read_text())["records"]) == 2


def test_conflicting_id_fails_and_writes_nothing(files, capsys):
    state, archive = files
    mod.main([], *files)
    changed = copy.deepcopy(STATE)
    changed["open_escalations"]["ESC-1"]["summary"] = "different"
    state.write_text(json.dumps(changed))
    before = [p.read_bytes() for p in files]
    assert mod.main([], *files) == 1
    assert "ESC-1" in capsys.readouterr().out
    assert [p.read_bytes() for p in files] == before


def test_dry_run_writes_nothing(files):
    state, archive = files
    assert mod.main(["--dry-run"], *files) == 0
    assert json.loads(state.read_text()) == STATE
    assert not archive.exists()


def _schema_errors(state):
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads((ROOT / "claude" / "system" / "state_schema.json").read_text())
    return list(jsonschema.Draft7Validator(schema).iter_errors(state))


@pytest.mark.parametrize("name", ["open_escalations", "deferred_escalations"])
def test_schema_rejects_a_resolved_record_in_the_state_file(name):
    live = json.loads((ROOT / ".claude_current_state.json").read_text())
    assert _schema_errors({**live, name: {"ESC-9": record("Open")}}) == []
    assert _schema_errors({**live, name: {"ESC-9": record("Resolved")}})


def test_live_state_file_has_no_resolved_records():
    """Plain Python, because CI's pytest environment has no jsonschema. Fails when
    an escalation was resolved but not archived. Fix:
    python3 scripts/archive_resolved_escalations.py"""
    live = json.loads((ROOT / ".claude_current_state.json").read_text())
    _, _, moved, conflicts = mod.split_resolved(live, {"records": {}})
    assert moved + conflicts == []


def test_live_state_file_matches_the_schema():
    assert _schema_errors(json.loads((ROOT / ".claude_current_state.json").read_text())) == []
