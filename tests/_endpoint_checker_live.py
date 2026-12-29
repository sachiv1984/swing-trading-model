"""Runs POST /test/endpoints twice against an empty database, for
test_endpoint_checker.py. A separate process, so it uses the real modules that
conftest.py stubs. Usage: _endpoint_checker_live.py <admin database URL>. Prints JSON."""
import asyncio
import contextlib
import io
import json
import logging
import os
import re
import sys
from pathlib import Path
from urllib.parse import urlparse, urlunparse

import httpx
import psycopg2

ROOT = Path(__file__).resolve().parent.parent
LISTS = ("watchlist", "price_alerts", "saved_filters", "trade_plans", "ticker_universe", "backtest_trades")
NAME = "endpoint_checker_test"

admin_url = sys.argv[1]
url = urlunparse(urlparse(admin_url)._replace(path=f"/{NAME}"))
for key in ("ANTHROPIC_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID", "API_KEY", "EDGE_SHARED_SECRET", "API_BASE_URL"):
    os.environ.pop(key, None)
os.environ.update(DATABASE_URL=url, DEPLOY_ENV="staging")
sys.path.insert(0, str(ROOT / "backend"))


def create_tables(cur):
    """The first CREATE TABLE of each table in data_model.md; the app adds the rest."""
    done = set()
    for statement in re.findall(r"^CREATE TABLE .*?^\);", (ROOT / "docs/specs/data_model.md").read_text(), re.S | re.M):
        name = re.match(r"CREATE TABLE (?:IF NOT EXISTS )?(?:public\.)?(\w+)", statement)[1]
        if name not in done:
            with contextlib.suppress(psycopg2.Error):  # e.g. it refers to a table the app creates
                cur.execute(statement)
                done.add(name)
    cur.execute("INSERT INTO portfolios DEFAULT VALUES")
    cur.execute("INSERT INTO settings DEFAULT VALUES")


async def run(cur):
    from main import app
    from routers import digest, test as checker

    digests = []
    digest.send_si05_digest = lambda: digests.append(1) or {"sent": False, "message_length": 0, "error": None}
    client_class = httpx.AsyncClient

    def client(**kwargs):
        return client_class(transport=httpx.ASGITransport(app=app), base_url="http://app", timeout=60)

    def lists():
        out = {}
        for table in LISTS:
            cur.execute(f"SELECT COALESCE(string_agg(t::text, '|' ORDER BY t::text), '') FROM {table} t")
            out[table] = cur.fetchone()[0]
        return out

    async with app.router.lifespan_context(app):
        cur.execute("INSERT INTO backtest_trades (ticker, entry_date, exit_date, entry_year)"
                    " VALUES ('KEEP', '2025-01-01', '2025-02-01', 2025)")
        cur.execute("INSERT INTO watchlist (portfolio_id, ticker, market) SELECT id, 'TSLA', 'US' FROM portfolios")
        before = lists()
        checker.httpx.AsyncClient = client
        runs = []
        async with client() as api:
            for _ in range(2):
                runs.append((await api.post("/test/endpoints")).json())
            bad_ids = {}
            for method, path in [("DELETE", "/watchlist/test-entry-id"), ("DELETE", "/saved-filters/x"),
                                 ("GET", "/trade-plans/x"), ("DELETE", "/price-alerts/x"), ("GET", "/positions/x")]:
                answer = await api.request(method, path)
                bad_ids[path] = [answer.status_code, answer.json()]
        return {"before": before, "after": lists(), "runs": runs, "digests": len(digests), "bad_ids": bad_ids}


admin = psycopg2.connect(admin_url)
admin.autocommit = True
admin.cursor().execute(f"DROP DATABASE IF EXISTS {NAME} WITH (FORCE)")
admin.cursor().execute(f"CREATE DATABASE {NAME}")
try:
    conn = psycopg2.connect(url)
    conn.autocommit = True
    logging.disable(logging.CRITICAL)
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        create_tables(conn.cursor())
        result = asyncio.run(run(conn.cursor()))
    print(json.dumps(result))
finally:
    admin.cursor().execute(f"DROP DATABASE IF EXISTS {NAME} WITH (FORCE)")
