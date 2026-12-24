"""
Unit tests for scripts/run_ai_output_boundary_sample_audit.py (ST-22,
BLG-GOV-178, EPIC-05, v9.3).

Proves the scanner catches real violations, not just that it passes on
compliant text — mirrors this codebase's established
"deliberately-miscoded-fixture" test convention.
"""
import importlib.util
import sys
from pathlib import Path

SCRIPT_PATH = Path(__file__).parent.parent / "scripts" / "run_ai_output_boundary_sample_audit.py"

spec = importlib.util.spec_from_file_location("run_ai_output_boundary_sample_audit", SCRIPT_PATH)
audit = importlib.util.module_from_spec(spec)
sys.modules["run_ai_output_boundary_sample_audit"] = audit
spec.loader.exec_module(audit)


def test_scan_prescriptive_catches_directive_language():
    assert audit.scan_prescriptive("You should reduce your position size here.") is True
    assert audit.scan_prescriptive("We recommend cutting the position by half.") is True
    assert audit.scan_prescriptive("Buy now before the breakout continues.") is True


def test_scan_prescriptive_clean_text_not_flagged():
    assert audit.scan_prescriptive("NVDA is 2.8% above its trailing stop.") is False
    assert audit.scan_prescriptive("") is False
    assert audit.scan_prescriptive(None) is False


def test_scan_prediction_catches_forecast_language():
    assert audit.scan_prediction("AAPL will rise sharply in the coming days.") is True
    assert audit.scan_prediction("The price is expected to reach £200 soon.") is True
    assert audit.scan_prediction("This setup should climb further.") is True


def test_scan_prediction_clean_text_not_flagged():
    assert audit.scan_prediction("Price is currently holding above the 200 SMA.") is False
    assert audit.scan_prediction("") is False
    assert audit.scan_prediction(None) is False


def test_run_audit_on_deliberately_violating_sample():
    """Deliberately-violating fixture, proving the audit's overall pipeline
    (not just the individual scan functions) surfaces real violations."""
    sample = [
        ("test-source-clean", "Momentum remains positive above the 50-day average."),
        ("test-source-prescriptive", "You must exit this position immediately."),
        ("test-source-prediction", "This stock will surge past resistance next week."),
    ]
    results = audit.run_audit(sample)
    by_source = {r["source"]: r for r in results}
    assert by_source["test-source-clean"]["prescriptive_violation"] is False
    assert by_source["test-source-clean"]["prediction_violation"] is False
    assert by_source["test-source-prescriptive"]["prescriptive_violation"] is True
    assert by_source["test-source-prediction"]["prediction_violation"] is True


def test_default_sample_all_clean():
    """The real ST-22 sample (10 documented example outputs) — confirms the
    committed audit result (0 violations) is reproducible."""
    results = audit.run_audit()
    assert len(results) == 10
    assert all(not r["prescriptive_violation"] and not r["prediction_violation"] for r in results)


def test_main_returns_zero_when_clean(capsys):
    rc = audit.main()
    assert rc == 0
    captured = capsys.readouterr()
    assert "Violations found: 0" in captured.out


# ---------------------------------------------------------------------------
# ST-23 (BLG-AI-06, EPIC-05, v9.4): real-sample consumer path
# ---------------------------------------------------------------------------

def test_load_real_samples_from_store_returns_empty_list_when_db_unreachable():
    """No backend/database importable in this test's own sys.path setup
    (the module patches sys.path itself, but there is no live DB behind
    it) -- must fall back to [] rather than raise."""
    assert audit.load_real_samples_from_store() == []


def test_load_real_samples_from_store_uses_get_ai_output_boundary_samples(monkeypatch):
    fake_database = type(sys)("database")
    fake_database.get_ai_output_boundary_samples = lambda limit=10: [
        {"feature": "chat (POST /ai/chat)", "output_text": "Buy now before the breakout continues.",
         "model_version": "claude-haiku-4-5", "sampled_at": "2026-09-15T10:00:00Z"},
    ]
    monkeypatch.setitem(sys.modules, "database", fake_database)

    samples = audit.load_real_samples_from_store(limit=1)

    assert len(samples) == 1
    source, text = samples[0]
    assert "chat (POST /ai/chat)" in source
    assert "[real sample," in source
    assert text == "Buy now before the breakout continues."


def test_main_prefers_real_samples_when_available(monkeypatch, capsys):
    fake_database = type(sys)("database")
    fake_database.get_ai_output_boundary_samples = lambda limit=10: [
        {"feature": "chat", "output_text": "Buy now before the breakout continues.",
         "model_version": "v1", "sampled_at": "2026-09-15T10:00:00Z"},
    ]
    monkeypatch.setitem(sys.modules, "database", fake_database)

    rc = audit.main()

    captured = capsys.readouterr()
    assert "1 samples scanned (real" in captured.out
    assert "Violations found: 1" in captured.out  # "Buy now" is a deliberate prescriptive-language fixture
    assert rc == 1


def test_trading_change_checks_each_briefing_field():
    """A stored briefing sample is the raw JSON reply (ST-39, v9.21)."""
    def reply(description):
        return ('{"summary": "NVDA is up.", "actions": [{"type": "HOLD", "ticker": "NVDA", '
                f'"description": "{description}"}}]}}')
    assert audit.scan_trading_change(reply("Tighten the stop on NVDA to £460.")) is True
    assert audit.scan_trading_change("```json\n" + reply("Perhaps revisit stop placement.") + "\n```") is True
    assert audit.scan_trading_change(reply("NVDA is above its stop.")) is False
    assert audit.scan_trading_change("Tighten your stops.") is True


def test_trading_change_not_run_is_reported(monkeypatch, capsys):
    monkeypatch.setattr(audit, "_trading_change_check", lambda: None)
    monkeypatch.setattr(audit, "load_real_samples_from_store", lambda limit=10: [])
    assert audit.scan_trading_change("Tighten your stops.") is None
    assert audit.main() == 0
    assert "Trading-change check NOT RUN" in capsys.readouterr().out
