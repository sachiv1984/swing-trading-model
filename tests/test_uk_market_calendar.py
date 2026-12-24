"""LSE session calendar (ST-45, BLG-BE-187, EPIC-05, v9.21). Dates from the
published England and Wales bank holidays."""
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from services.uk_market_calendar import is_lse_session, is_session, lse_holidays  # noqa: E402


@pytest.mark.parametrize("year, days", [
    (2026, [(1, 1), (4, 3), (4, 6), (5, 4), (5, 25), (8, 31), (12, 25), (12, 28)]),
    (2027, [(1, 1), (3, 26), (3, 29), (5, 3), (5, 31), (8, 30), (12, 27), (12, 28)]),
    (2022, [(1, 3), (4, 15), (4, 18), (5, 2), (8, 29), (12, 26), (12, 27)]),
    (2023, [(1, 2), (4, 7), (4, 10), (5, 1), (5, 29), (8, 28), (12, 25), (12, 26)]),
])
def test_holidays_by_rule(year, days):
    assert lse_holidays(year) == {date(year, m, d) for m, d in days}


@pytest.mark.parametrize("day, open_", [
    (date(2022, 5, 30), True),    # Spring holiday moved
    (date(2022, 6, 2), False), (date(2022, 6, 3), False), (date(2022, 9, 19), False),
    (date(2020, 5, 4), True), (date(2020, 5, 8), False), (date(2023, 5, 8), False),
    (date(2026, 12, 24), True),   # early close is a session
    (date(2026, 8, 29), False),   # Saturday
])
def test_one_off_changes_and_ordinary_days(day, open_):
    assert is_lse_session(day) is open_


def test_is_session_uses_the_markets_own_calendar():
    assert (is_session(date(2026, 8, 31), "UK"), is_session(date(2026, 8, 31), "US")) == (False, True)
    assert (is_session(date(2026, 7, 3), "UK"), is_session(date(2026, 7, 3), "US")) == (True, False)
