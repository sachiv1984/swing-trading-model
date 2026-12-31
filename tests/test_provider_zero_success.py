"""
ST-15 (BLG-OPS-244, EPIC-02, v9.21): alert when a data-provider feature had
failures and no success for a trading day.

The fixtures are production's api_call_log counts, read 2026-12-22, for the
rows with failures. Successful price and screener calls are added at their
usual daily volume.
"""
import os
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_provider_zero_success as check  # noqa: E402

TOKEN = "/v1/test/getcrumb"
EVERYDAY = [
    ("yahoo", "POST /signals/generate", "/v8/finance/chart/WDC", True, 412),
    ("alpaca_data", "POST /screener/run", "/v2/stocks/bars", True, 362),
    ("yahoo", "POST /screener/run", "/v8/finance/chart/BARC.L", True, 80),
    ("yahoo", "GET /positions", "/v8/finance/chart/WDC", True, 16),
]
DAYS = {
    "2026-11-26": EVERYDAY + [
        ("yahoo", "POST /screener/run", TOKEN, False, 3),
        ("yahoo", "POST /screener/run", "/", False, 3),
    ],
    "2026-11-24": EVERYDAY + [  # partly refused, but lookups worked
        ("yahoo", "GET /positions", TOKEN, True, 1), ("yahoo", "GET /positions", TOKEN, False, 3),
        ("yahoo", "GET /positions", "/v7/finance/quote", True, 1), ("yahoo", "GET /positions", "/v7/finance/quote", False, 2),
        ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", True, 1),
        ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", False, 2),
        ("yahoo", "POST /screener/run", TOKEN, False, 5),
    ],
    "2026-12-02": EVERYDAY + [  # the last token was issued at 04:51 UTC
        ("yahoo", "GET /positions", TOKEN, True, 1),
        ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", True, 1),
        ("yahoo", "POST /screener/run", TOKEN, False, 4),
    ],
    "2026-12-03": EVERYDAY + [  # the first trading day with none
        ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", False, 2),
        ("yahoo", "GET /positions", "/v7/finance/quote", False, 2),
        ("yahoo", "GET /positions", TOKEN, False, 3),
        ("yahoo", "POST /screener/run", TOKEN, False, 2),
    ],
}


@pytest.mark.parametrize("day, expected", [
    ("2026-11-24", []),
    ("2026-11-26", []),
    ("2026-12-02", []),
    ("2026-12-03", [("yahoo", "GET /positions", "lookups", 7)]),
])
def test_replay_of_the_yahoo_token_outage(day, expected):
    """AC 1."""
    assert check.find_outages(DAYS[day]) == expected


FAILED_LOOKUPS = [("yahoo", "GET /positions", "/v7/finance/quote", False, 2),
                  ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", False, 2)]


@pytest.mark.parametrize("rows, alerts", [
    ([], False),
    ([("alpaca_data", "GET /research/{ticker}", "/v2/stocks/WDC/bars", False, 1)], False),  # one failure
    # yfinance repeats a failed request, so one bad ticker logs two or more.
    ([("yahoo", "GET /positions/{position_id}/gap-risk", "/v8/finance/chart/BAD", False, 4)], False),
    ([("alpaca_data", "GET /research/{ticker}", "/v2/stocks/WDC/bars", False, 1),
      ("alpaca_data", "GET /research/{ticker}", "/v2/stocks/MU/bars", False, 1)], True),
    # Alpha Vantage has one endpoint for every symbol.
    ([("alpha_vantage", "GET /earnings/{ticker}", "/query", False, 1)], False),
    ([("alpha_vantage", "GET /earnings/{ticker}", "/query", False, 2)], True),
    # So has Alpaca news.
    ([("alpaca_news", "GET /news/{ticker}", "/v1beta1/news", False, 1)], False),
    ([("alpaca_news", "GET /news/{ticker}", "/v1beta1/news", False, 2)], True),
    ([("alpaca_news", "GET /news/{ticker}", "/v1beta1/news", False, 2),
      ("alpaca_news", "GET /news/{ticker}", "/v1beta1/news", True, 1)], False),
    # Requests that need no token succeed during a refusal and must not hide it
    # (data_pipeline_cost_baseline.md §4: a refused load on 2026-11-19).
    ([("yahoo", "GET /positions", TOKEN, False, 3), ("yahoo", "GET /positions", "/v10/finance/quoteSummary/WDC", False, 2),
      ("yahoo", "GET /positions", "/v7/finance/quote", False, 2),
      ("yahoo", "GET /positions", "/ws/fundamentals-timeseries/v1/finance/timeseries/WDC", True, 1),
      ("yahoo", "GET /positions", "/v1/finance/search", True, 1),
      ("yahoo", "GET /positions", "/consent", True, 1)], True),
    ([("yahoo", "GET /positions", TOKEN, False, 2), ("yahoo", "GET /positions", TOKEN, True, 1)], False),
    # A token was issued, but every lookup failed.
    ([("yahoo", "GET /positions", TOKEN, True, 1), *FAILED_LOOKUPS], True),
    # Working prices do not hide failing lookups, nor one feature another.
    ([("yahoo", "GET /positions", "/v8/finance/chart/WDC", True, 9), *FAILED_LOOKUPS], True),
    ([("yahoo", "GET /earnings/{ticker}", "/v7/finance/quote", True, 9), *FAILED_LOOKUPS], True),
    # The screener's own lookups and prices still count.
    ([("yahoo", "POST /screener/run", "/v8/finance/chart/BARC.L", False, 2),
      ("yahoo", "POST /screener/run", "/v8/finance/chart/LGEN.L", False, 2)], True),
])
def test_rule(rows, alerts):
    assert bool(check.find_outages(rows)) is alerts


@pytest.mark.parametrize("now, day", [
    ("2026-12-22T00:05", "2026-12-21"),  # Tuesday: Monday
    ("2026-12-22T23:59", "2026-12-21"),  # started almost a day late: still Monday
    ("2026-12-19T00:05", "2026-12-18"),  # Saturday: Friday
    ("2026-12-20T12:00", "2026-12-18"),
    ("2026-12-21T12:00", "2026-12-18"),  # Monday, dispatched: Friday
])
def test_last_ended_weekday(now, day):
    now = datetime.fromisoformat(now).replace(tzinfo=timezone.utc)
    assert check.last_ended_weekday(now) == date.fromisoformat(day)


def _main(monkeypatch, rows, send=None, refused_since=None, calendar_stored=None):
    sent = []
    monkeypatch.setenv("PROD_DATABASE_URL", "postgresql://u:p@db.example/x")
    monkeypatch.setattr(sys, "argv", ["check", "--date", "2026-12-03"])
    monkeypatch.setattr(check, "fetch", rows if callable(rows) else lambda url, day: (rows, refused_since, calendar_stored))
    monkeypatch.setattr(check, "send_telegram", send or sent.append)
    return check.main(), sent


def test_alert_names_the_day_feature_and_failures(monkeypatch):
    code, sent = _main(monkeypatch, DAYS["2026-12-03"])
    assert code == 0
    assert sent == [
        "Data provider outage on Thu 2026-12-03 (UTC).\nEvery request failed that day for:\n"
        "- GET /positions: yahoo lookups, 7 failed"
    ]


def test_a_refusal_alerts_on_a_day_the_back_off_sent_no_lookup(monkeypatch):
    since = datetime(2026, 12, 3, 9, tzinfo=timezone.utc)
    code, sent = _main(monkeypatch, DAYS["2026-11-26"], refused_since=since)
    assert code == 0
    assert sent == [
        "Data provider outage on Thu 2026-12-03 (UTC).\nYahoo has refused its session token since at least "
        "Thu 2026-12-03, so earnings, sector and quote lookups may be missing."
    ]


@pytest.mark.parametrize("stored, text", [
    ("never", "has never been stored"),
    (datetime(2026, 12, 1, 9, tzinfo=timezone.utc), "was last stored Tue 2026-12-01"),
])
def test_a_refused_alpha_vantage_key_alerts_although_every_call_is_logged_as_a_success(monkeypatch, stored, text):
    rows = EVERYDAY + [("alpha_vantage", "GET /earnings/{ticker}", "/query", True, 6)]
    code, sent = _main(monkeypatch, rows, calendar_stored=stored)
    assert code == 0
    assert sent == [
        f"Data provider outage on Thu 2026-12-03 (UTC).\nAlpha Vantage's earnings calendar {text}, although it was "
        "asked for. Check the US Earnings Calendar Refresh runs on GitHub: US earnings dates may be missing."
    ]


def test_a_normal_day_sends_nothing(monkeypatch):
    assert _main(monkeypatch, DAYS["2026-11-26"]) == (0, [])


def test_unreadable_database_fails_without_showing_the_connection(monkeypatch, capsys):
    def refuse(url, day):
        raise OSError(f"cannot reach {url}")

    code, sent = _main(monkeypatch, refuse)
    assert (code, sent) == (1, [])
    assert "db.example" not in capsys.readouterr().out


def test_an_unsent_alert_fails_the_run(monkeypatch):
    def refuse(message):
        raise RuntimeError("Telegram send failed (OSError)")

    assert _main(monkeypatch, DAYS["2026-12-03"], send=refuse)[0] == 1


def test_workflow_runs_for_every_weekday():
    wf = yaml.safe_load((ROOT / ".github/workflows/provider-outage-check.yml").read_text())
    assert wf[True]["schedule"] == [{"cron": "5 0 * * 2-6"}]
    assert wf["permissions"] == {"contents": "read"}
    assert "${{ inputs" not in wf["jobs"]["check"]["steps"][-1]["run"]


_DATABASE_URL = os.getenv("DATABASE_URL", "")


needs_postgres = pytest.mark.skipif(
    "stub" in _DATABASE_URL.lower() or not _DATABASE_URL,
    reason="Phase A — DATABASE_URL is a stub; this test needs real Postgres (Phase B)",
)


@pytest.fixture
def call_log(monkeypatch):
    """Insert (service, endpoint, feature, success, time) rows and fetch a day."""
    psycopg2 = pytest.importorskip("psycopg2")
    schema = "st_15_outage_it"

    def sql(statement, rows=None):
        conn = psycopg2.connect(check._clean_db_url(_DATABASE_URL))
        try:
            with conn.cursor() as cur:
                cur.executemany(statement, rows) if rows else cur.execute(statement)
            conn.commit()
        finally:
            conn.close()

    def fetch(rows, day):
        if rows:
            sql("INSERT INTO api_call_log VALUES (%s, %s, %s, %s, %s)", rows)
        return check.fetch(_DATABASE_URL, date.fromisoformat(day))

    sql(f"DROP SCHEMA IF EXISTS {schema} CASCADE; CREATE SCHEMA {schema}")
    monkeypatch.setenv("PGOPTIONS", f"-c search_path={schema}")
    sql("CREATE TABLE api_call_log (service TEXT, endpoint TEXT, feature TEXT, success BOOLEAN, called_at TIMESTAMPTZ)")
    fetch.sql = sql
    yield fetch
    monkeypatch.delenv("PGOPTIONS")
    sql(f"DROP SCHEMA IF EXISTS {schema} CASCADE")


@needs_postgres
def test_query_reads_one_utc_day_on_real_postgres(call_log):
    quote = ("yahoo", "/v7/finance/quote", "GET /positions")
    rows, refused_since, calendar_stored = call_log([
        (*quote, False, "2026-12-03 00:00Z"), (*quote, False, "2026-12-03 23:59:59Z"),
        (*quote, True, "2026-12-02 23:59:59Z"), (*quote, True, "2026-12-04 00:00Z"),
        ("alpaca", "/v2/stocks/bars", None, False, "2026-12-03 12:00Z"),
        ("stooq", "/q/d/l/", None, False, "2026-12-03 12:00Z"),
    ], "2026-12-03")
    assert sorted(rows) == [
        ("stooq", "unattributed", "/q/d/l/", False, 1),
        ("yahoo", "GET /positions", "/v7/finance/quote", False, 2),
    ]
    assert refused_since is None
    assert calendar_stored is None  # the table does not exist before the first lookup


PAGE, SCREENER = "GET /positions", "POST /screener/run"
FIRST = datetime(2026, 12, 3, 9, tzinfo=timezone.utc)


@needs_postgres
@pytest.mark.parametrize("tokens, day, since", [
    # Refused on the 3rd; the 4th sent no page lookup, only the screener's.
    ([(PAGE, False, "2026-12-03 09:00Z"), (None, False, "2026-12-03 09:02Z"), (SCREENER, False, "2026-12-04 23:00Z")],
     "2026-12-04", FIRST),
    # A token issued since, to any feature, ends it.
    ([(PAGE, False, "2026-12-03 09:00Z"), (PAGE, False, "2026-12-03 09:02Z"), (SCREENER, True, "2026-12-04 23:00Z")],
     "2026-12-04", None),
    # Refusals of one lookup, seconds apart, are not confirmed.
    ([(PAGE, False, "2026-12-03 09:00:00Z"), (PAGE, False, "2026-12-03 09:00:02Z")], "2026-12-04", None),
    # The screener alone, and refusals after the day or older than the window.
    ([(SCREENER, False, "2026-12-03 09:00Z"), (SCREENER, False, "2026-12-04 09:00Z")], "2026-12-04", None),
    ([(PAGE, False, "2026-12-05 00:00Z"), (PAGE, False, "2026-12-05 00:05Z")], "2026-12-04", None),
    ([(PAGE, False, "2026-11-27 09:00Z"), (PAGE, False, "2026-11-27 09:05Z")], "2026-12-04", None),
])
def test_a_refusal_carries_over_on_real_postgres(call_log, tokens, day, since):
    rows = [("yahoo", TOKEN, feature, success, at) for feature, success, at in tokens]
    assert call_log(rows, day)[1] == since


@needs_postgres
@pytest.mark.parametrize("tried, stored, expected", [
    ("2026-12-03 09:00Z", None, "never"),
    ("2026-12-03 21:00Z", "2026-12-02 09:00Z", datetime(2026, 12, 2, 9, tzinfo=timezone.utc)),  # 36 hours
    ("2026-12-03 20:59Z", "2026-12-02 09:00Z", None),
    ("2026-12-03 09:00Z", "2026-12-03 09:00:05Z", None),  # a normal refresh
    ("2026-12-02 23:59Z", None, None),  # not asked for that day: the app was not used
])
def test_a_stale_calendar_is_found_on_real_postgres(call_log, tried, stored, expected):
    call_log.sql("CREATE TABLE us_earnings_calendar (id SMALLINT, last_attempt_at TIMESTAMPTZ, fetched_at TIMESTAMPTZ)")
    call_log.sql("INSERT INTO us_earnings_calendar VALUES (1, %s, %s)", [(tried, stored)])
    assert call_log([], "2026-12-03")[2] == expected


def test_the_script_starts_as_the_workflow_starts_it(tmp_path):
    """BLG-OPS-253: conftest puts backend/ on the path, which hid an import that
    failed in the real run. Start it alone, with no path set."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "DATABASE_URL", "PROD_DATABASE_URL")}
    run = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_provider_zero_success.py"), "--help"],
                         cwd=tmp_path, env=env, capture_output=True, text=True, timeout=60)
    assert run.returncode == 0, run.stderr


def test_the_workflow_installs_what_the_backend_package_imports():
    """backend/utils loads requests, pandas and numpy with any of its modules."""
    text = (ROOT / ".github" / "workflows" / "provider-outage-check.yml").read_text(encoding="utf-8")
    runs = [step.get("run", "") for step in yaml.safe_load(text)["jobs"]["check"]["steps"]]
    assert any("-r backend/requirements.txt" in run for run in runs)
