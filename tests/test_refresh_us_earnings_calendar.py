"""The scheduled job that stores the US earnings calendar (ST-12, BLG-OPS-238)."""
import os
import sys
from datetime import date
from pathlib import Path
from unittest.mock import MagicMock

import pytest
import requests
import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import refresh_us_earnings_calendar as job  # noqa: E402

KEY = "TESTKEY-not-real"
CSV = "symbol,name,reportDate\nWDC,WESTERN DIGITAL CORP,2027-02-04\n" + "".join(
    f"T{i},T,2027-01-29\n" for i in range(job.calendar.MIN_SYMBOLS))
# As the live endpoint answered a refused calendar request on 2026-12-23.
REFUSAL = "symbol,name,reportDate,fiscalDateEnding,estimate,currency,timeOfTheDay\nI,n,f,o,r,m,a\n"


@pytest.fixture
def provider(monkeypatch):
    """Queue answers from the provider; returns (requests.get, waits, saves)."""
    get, waits, saves = MagicMock(), [], []
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", KEY)
    monkeypatch.setenv("DATABASE_URL", "postgresql://u:p@db.example/x")
    monkeypatch.setattr(job.calendar.requests, "get", get)
    monkeypatch.setattr(job.time, "sleep", waits.append)
    monkeypatch.setattr(job, "save", saves.append)
    return get, waits, saves


def answer(text, status=200):
    return MagicMock(status_code=status, text=text)


def test_stores_a_full_calendar(provider):
    get, waits, saves = provider
    get.side_effect = [answer(CSV)]
    assert job.main(["--save"]) == 0
    assert saves[0]["WDC"] == ["2027-02-04"] and waits == []


def test_a_refusal_is_retried_a_minute_later(provider):
    get, waits, saves = provider
    get.side_effect = [answer(REFUSAL), answer(CSV)]
    assert job.main(["--save"]) == 0
    assert waits == [60] and len(saves) == 1


@pytest.mark.parametrize("bad", [answer(REFUSAL), answer("", 503), requests.ConnectionError(f"apikey={KEY}")])
def test_no_calendar_fails_the_run_and_stores_nothing(provider, bad, capsys, caplog):
    get, _, saves = provider
    get.side_effect = [bad, bad]
    assert job.main(["--save"]) == 1
    assert saves == [] and get.call_count == 2
    assert KEY not in capsys.readouterr().out + caplog.text


def test_fetch_only_never_stores(provider):
    get, _, saves = provider
    get.side_effect = [answer(CSV)]
    assert job.main([]) == 0
    assert saves == []


@pytest.mark.parametrize("missing", ["ALPHA_VANTAGE_API_KEY", "DATABASE_URL"])
def test_a_missing_secret_fails_before_any_request(provider, monkeypatch, missing):
    monkeypatch.setenv(missing, "")  # GitHub passes an unset secret as an empty string
    assert job.main(["--save"]) == 1
    provider[0].assert_not_called()


def test_a_failed_write_fails_the_run_without_showing_the_host(provider, monkeypatch, capsys):
    provider[0].side_effect = [answer(CSV)]
    monkeypatch.setattr(job, "save", MagicMock(side_effect=OSError("cannot reach db.example")))
    assert job.main(["--save"]) == 1
    assert "db.example" not in capsys.readouterr().out


def test_only_a_scheduled_or_ticked_run_gets_the_production_database():
    wf = yaml.safe_load((ROOT / ".github/workflows/us-earnings-calendar-refresh.yml").read_text())
    assert set(wf[True]) == {"schedule", "workflow_dispatch"}
    assert wf[True]["workflow_dispatch"]["inputs"]["save"]["default"] is False
    fetch, store = wf["jobs"]["refresh"]["steps"][-2:]
    assert "DATABASE_URL" not in fetch["env"] and "--save" not in fetch["run"]
    assert store["if"] == "github.event_name == 'schedule' || inputs.save"
    assert fetch["if"] == "github.event_name != 'schedule' && !inputs.save"


_DATABASE_URL = os.getenv("DATABASE_URL", "")


@pytest.mark.skipif("stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
                    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)")
@pytest.mark.parametrize("app_tried_first", [False, True])
def test_the_app_reads_what_the_job_stored_on_real_postgres(monkeypatch, app_tried_first):
    from tests._real_database import load_real_database
    database = load_real_database("database_real_for_calendar_job")
    monkeypatch.setattr(job, "database", database)
    for name in ("get_us_earnings_calendar", "claim_us_earnings_calendar_attempt", "save_us_earnings_calendar"):
        monkeypatch.setattr(job.calendar, name, getattr(database, name))
    monkeypatch.setenv("ALPHA_VANTAGE_API_KEY", KEY)
    get = MagicMock(return_value=answer(REFUSAL))
    monkeypatch.setattr(job.calendar.requests, "get", get)
    database.ensure_us_earnings_calendar_table()

    def clear():
        with database.get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM us_earnings_calendar")
            conn.commit()
        job.calendar.clear()

    clear()
    try:
        if app_tried_first:  # production's state on 2026-12-23: tried, refused, nothing stored
            assert job.calendar.next_report_date("WDC", date(2026, 12, 23)) is None
            job.calendar.clear()
        get.reset_mock()
        job.save({"WDC": ["2027-02-04"]})
        job.save({"WDC": ["2027-02-05"]})  # the next run replaces it
        assert job.calendar.next_report_date("WDC", date(2026, 12, 23)) == date(2027, 2, 5)
        get.assert_not_called()  # a fresh stored calendar saves the app its own request
    finally:
        clear()
