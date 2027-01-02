"""
ST-61 (BLG-BE-239, EPIC-04, v9.23): analytics periods start from the UTC date, whatever
the server's time zone. At 11:30 UTC on 31 December it is already 1 January in Auckland.
"""
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
import routers.analytics as analytics_router  # noqa: E402
import services.analytics_service as analytics_service  # noqa: E402

INSTANT = datetime(2026, 12, 31, 11, 30, tzinfo=timezone.utc)


class _Clock(datetime):
    @classmethod
    def now(cls, tz=None):
        return INSTANT.astimezone(tz) if tz else INSTANT.astimezone().replace(tzinfo=None)


@pytest.fixture
def auckland(monkeypatch):
    monkeypatch.setenv("TZ", "Pacific/Auckland")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


@pytest.mark.parametrize("module", [analytics_router, analytics_service])
def test_periods_start_from_the_utc_date(module, auckland):
    assert _Clock.now().date() == date(2027, 1, 1)     # the server's own date
    with patch.object(module, "datetime", _Clock):
        assert module._period_to_since_date("ytd") == date(2026, 1, 1)
        assert module._period_to_since_date("last_7_days") == date(2026, 12, 24)
