"""
ST-65 (BLG-BE-259, EPIC-04, v9.23): the real INSERT ... ON CONFLICT keeps a saved sector
and industry when the request leaves them blank. Phase B only.
"""
import uuid
from unittest.mock import patch

import pytest

from tests._real_database import load_real_database
from tests.test_exit_idempotency_postgres import DB_URL, _connect, _db_available
import services.ticker_universe_service as service

pytestmark = pytest.mark.skipif(not _db_available(), reason="needs a reachable Postgres (CI Phase B)")


def test_blank_fields_keep_the_saved_ones():
    schema = f"st65_{uuid.uuid4().hex[:8]}"
    admin = _connect()
    admin.autocommit = True
    with admin.cursor() as cur:
        cur.execute(f"CREATE SCHEMA {schema}")
    database = load_real_database(f"database_real_{schema}")
    database.DATABASE_URL = f"{DB_URL}{'&' if '?' in DB_URL else '?'}options=-csearch_path%3D{schema}"
    try:
        with patch.object(service, "get_db", database.get_db), \
             patch.object(service, "get_sector_and_industry", return_value=(None, "Banks - Diversified")), \
             patch.object(service, "_yfinance_company_name", return_value=None):
            service.ensure_ticker_universe_table()
            service.ensure_company_name_column()
            service.add_ticker("barc", "UK", sector="Financials")
            assert service.soft_delete_ticker("BARC.L")
            row = service.add_ticker("BARC.L", "UK")
            with database.get_db() as conn, conn.cursor() as cur:
                cur.execute("INSERT INTO ticker_universe (ticker, market, active, sector, industry) "
                            "VALUES ('BP', 'UK', FALSE, 'Energy', 'Oil'), ('AZN', 'US', FALSE, 'Healthcare', 'Drugs')")
                conn.commit()
            assert service.add_ticker("BP", "UK")["ticker"] == "BP"
            assert service.add_ticker("AZN", "UK")["ticker"] == "AZN.L"
        assert (row["active"], row["sector"], row["industry"]) == (True, "Financial Services", "Banks - Diversified")
    finally:
        with admin.cursor() as cur:
            cur.execute(f"DROP SCHEMA {schema} CASCADE")
        admin.close()
