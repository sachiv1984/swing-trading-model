"""
ST-18 (BLG-OPS-179, EPIC-03, v9.11) — the post-deploy stop health check fails
on a fixture with a non-§11 multiplier or a missing post-grace stop, and the
workflow alerts through the existing Telegram path.
"""
import json
import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures" / "post_grace_stop_health"
_spec = importlib.util.spec_from_file_location("stop_health", ROOT / "scripts" / "check_post_grace_stop_health.py")
stop_health = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(stop_health)


def test_healthy_fixture_passes(capsys):
    assert stop_health.main(["--fixture", str(FIX / "healthy.json")]) == 0
    assert "OK: 2 post-grace position(s)" in capsys.readouterr().out


def test_non_s11_multiplier_fails(capsys):
    assert stop_health.main(["--fixture", str(FIX / "non_s11_multiplier.json")]) == 1
    assert "MU: active_atr_multiplier=3.0 is not a §11 value" in capsys.readouterr().out


def test_missing_post_grace_stop_fails(capsys):
    assert stop_health.main(["--fixture", str(FIX / "missing_stop.json")]) == 1
    assert "DELL: post-grace position has no stop" in capsys.readouterr().out


def test_grace_positions_are_not_checked():
    assert stop_health.find_violations([
        {"ticker": "X", "grace_period": True, "stop_price_native": None, "active_atr_multiplier": None}
    ]) == []


def test_missing_multiplier_on_a_post_grace_position_fails():
    v = stop_health.find_violations([{"ticker": "Y", "grace_period": False, "stop_price_native": 10, "active_atr_multiplier": None}])
    assert v and "not a §11 value" in v[0]


def test_allowed_set_comes_from_the_single_parameter_source():
    import sys
    sys.path.insert(0, str(ROOT / "backend"))
    import strategy_parameters as sp
    assert stop_health.ALLOWED_MULTIPLIERS == (sp.INITIAL_ATR_MULTIPLIER, sp.PROFIT_ATR_MULTIPLIER)


def test_unreadable_source_exits_2(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    assert stop_health.main(["--fixture", str(bad)]) == 2


def test_workflow_alerts_through_the_existing_telegram_path():
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "post-deploy-stop-health.yml").read_text())
    steps = wf["jobs"]["stop-health"]["steps"]
    alert = next(s for s in steps if s["name"].startswith("Send alert"))
    assert alert["if"] == "steps.check.outputs.rc != '0'"
    assert alert["env"]["TELEGRAM_BOT_TOKEN"] == "${{ secrets.TELEGRAM_BOT_TOKEN }}"
    assert "api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" in alert["run"]
    run_step = next(s for s in steps if s.get("id") == "check")
    assert "scripts/check_post_grace_stop_health.py" in run_step["run"]


# BLG-OPS-184 (v9.11): a position just past grace has no multiplier until the
# next nightly run recomputes it (ST-16 stamps nothing during grace). That is
# pending, not a violation, for GRACE_PERIOD_DAYS + PENDING_TOLERANCE_DAYS days.
def test_day10_position_awaiting_first_recompute_passes(capsys):
    assert stop_health.main(["--fixture", str(FIX / "day10_awaiting_recompute.json")]) == 0
    out = capsys.readouterr().out
    assert "PENDING: 2 position(s) just past grace, awaiting first stop recompute: AMD, NVDA" in out
    assert "OK: 3 post-grace position(s)" in out


def test_pending_window_ends_after_the_tolerance():
    last = stop_health.GRACE_PERIOD_DAYS + stop_health.PENDING_TOLERANCE_DAYS
    base = {"ticker": "Z", "grace_period": False, "stop_price_native": 10, "active_atr_multiplier": None, "stop_calculated_at": None}
    assert stop_health.find_violations([{**base, "holding_days": last}]) == []
    v = stop_health.find_violations([{**base, "holding_days": last + 1}])
    assert v and "not a §11 value" in v[0]


def test_null_multiplier_after_a_recompute_is_still_a_violation():
    v = stop_health.find_violations([{"ticker": "Q", "grace_period": False, "holding_days": 10, "stop_price_native": 10,
                                      "active_atr_multiplier": None, "stop_calculated_at": "2026-10-12T22:30:00+00:00"}])
    assert v and "not a §11 value" in v[0]


def test_pending_position_still_needs_a_stop():
    v = stop_health.find_violations([{"ticker": "R", "grace_period": False, "holding_days": 10, "stop_price_native": None,
                                      "active_atr_multiplier": None, "stop_calculated_at": None}])
    assert v == ["R: post-grace position has no stop (stop_price_native=None)"]


def test_docstring_records_the_chosen_option():
    # ST-25 (BLG-OPS-184, v9.12) AC 3: the chosen option is recorded in the script docstring.
    doc = stop_health.__doc__
    assert "BLG-OPS-184 option (a)" in doc
    assert "Option (b)" in doc and "was not taken" in doc


# ---------------------------------------------------------------------------
# ST-21 (EPIC-04, v9.20): read the stop field GET /positions returns
# (BLG-OPS-235) and wake the free-plan instance first (BLG-OPS-227).
# ---------------------------------------------------------------------------

import io  # noqa: E402
from datetime import date, datetime, timezone  # noqa: E402
import socket  # noqa: E402
import urllib.error  # noqa: E402
from unittest.mock import patch  # noqa: E402

import pytest  # noqa: E402


def _real_positions_output(rows, today_offset_days=None):
    """GET /positions' rows as get_positions_with_prices() builds them, from
    real-shaped database rows (no network, no database)."""
    import services.position_service as position_service
    with patch.object(position_service, "get_portfolio", return_value={"id": "pf-1"}), \
         patch.object(position_service, "get_positions", return_value=rows), \
         patch.object(position_service, "get_live_fx_rate", return_value=1.34), \
         patch.object(position_service, "get_current_price", return_value=470.0), \
         patch.object(position_service, "get_sector_and_industry", return_value=(None, None)):
        return position_service.get_positions_with_prices()


def _db_row(**over):
    # Shaped like production's WDC row (2026-12-21): US, stored stop 438.18
    # native, entry_price GBP = fill_price / fx_rate.
    row = {
        "id": "pos-1", "portfolio_id": "pf-1", "ticker": "WDC", "market": "US",
        "entry_date": date(2026, 11, 3), "fill_price": 402.10, "fx_rate": 1.3105,
        "entry_price": round(402.10 / 1.3105, 4), "shares": 3, "current_price": 470.0,
        "current_stop": 438.18, "initial_stop": 371.42, "holding_days": 30,
        "total_cost": round(3 * 402.10 / 1.3105, 2), "atr": 6.12, "status": "open",
        "active_atr_multiplier": 2.0,
        "stop_calculated_at": datetime(2026, 12, 19, 22, 30, 5, tzinfo=timezone.utc),
    }
    row.update(over)
    return row


def test_a_real_get_positions_row_with_a_stop_passes():
    """The run-50796980933 case: WDC has a stop, and the check must see it."""
    out = _real_positions_output([_db_row()])
    assert out[0]["grace_period"] is False
    assert stop_health.find_violations(out) == []


@pytest.mark.parametrize("stored", [0, None])
def test_a_real_post_grace_row_without_a_stop_fails(stored):
    """The row shows its initial stop, so the check reads stop_is_stored."""
    out = _real_positions_output([_db_row(current_stop=stored)])
    assert out[0]["stop_price_native"] == 371.42
    assert stop_health.find_violations(out) == ["WDC: post-grace position has no stored trailing stop (its initial stop is used)"]


def test_the_check_reads_only_fields_get_positions_returns():
    out = _real_positions_output([_db_row()])
    read = {"grace_period", "ticker", "stop_price_native", "stop_is_stored", "active_atr_multiplier",
            "stop_calculated_at", "holding_days", "status"}
    assert read <= set(out[0]), read - set(out[0])
    assert "current_stop" not in out[0]


class _Resp:
    def __init__(self, status, body=b"{}"):
        self.status = status
        self._body = body

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _http_error(code):
    return urllib.error.HTTPError("https://api.example/health", code, "x", {}, io.BytesIO(b""))


def test_the_positions_read_comes_after_the_warm_up(capsys):
    order = []

    def fake_urlopen(req, timeout):
        order.append((req.full_url.rsplit("/", 1)[-1], timeout))
        if req.full_url.endswith("/health"):
            return _Resp(200)
        return _Resp(200, b'{"data": []}')

    with patch.object(stop_health.urllib.request, "urlopen", side_effect=fake_urlopen):
        assert stop_health.main(["--api-url", "https://api.example", "--api-key", "k"]) == 0
    assert order == [("health", 60), ("positions", 60)]


def test_with_a_details_file_the_log_has_counts_and_no_tickers(tmp_path, capsys):
    positions = [
        {"ticker": "AMD", "status": "open", "grace_period": False, "stop_price_native": None,
         "active_atr_multiplier": 2.0, "holding_days": 30},
        {"ticker": "NVDA", "status": "open", "grace_period": False, "stop_price_native": 90.0,
         "active_atr_multiplier": None, "stop_calculated_at": None, "holding_days": 10},
    ]
    fixture, details = tmp_path / "positions.json", tmp_path / "details.txt"
    fixture.write_text(json.dumps(positions))
    assert stop_health.main(["--fixture", str(fixture), "--details-file", str(details)]) == 1
    out = capsys.readouterr().out
    assert "FAIL: 1 stop-health violation(s)" in out and "PENDING: 1 position(s)" in out
    assert "AMD" not in out and "NVDA" not in out
    assert "AMD: post-grace position has no stop" in details.read_text() and "NVDA" in details.read_text()
