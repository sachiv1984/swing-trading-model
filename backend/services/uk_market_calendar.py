"""
UK (London Stock Exchange) trading-session calendar — ST-45 (BLG-BE-187, EPIC-05, v9.21)

Used with us_market_calendar.py to find each market's last trading day of the
month (strategy_rules.md §8.4). Deterministic and offline, like that module:
fixed rules plus dated one-off changes, no price history. Early closes
(24 and 31 December) are sessions.

Full-day closures (bank holidays in England and Wales):
  New Year's Day   1 Jan; on a weekend -> the next Monday
  Good Friday, Easter Monday
  Early May        1st Monday of May
  Spring           last Monday of May
  Summer           last Monday of August
  Christmas Day, Boxing Day   on a weekend -> the next free weekday

A new one-off holiday, or a moved one, is added here by a code change.
"""
from datetime import date, timedelta
from functools import lru_cache
from typing import FrozenSet

from dateutil.easter import easter

from services.us_market_calendar import _last_weekday, _nth_weekday, is_nyse_session

# Bank holidays moved to another date: the rule's date was a normal session.
MOVED_FROM: FrozenSet[date] = frozenset({
    date(2012, 5, 28), date(2020, 5, 4), date(2022, 5, 30),
})
# Where those holidays moved to, and one-off bank holidays.
ONE_OFF_CLOSURES: FrozenSet[date] = frozenset({
    date(2011, 4, 29),   # Royal wedding
    date(2012, 6, 4), date(2012, 6, 5),   # Spring holiday moved; Diamond Jubilee
    date(2020, 5, 8),    # Early May moved to VE Day
    date(2022, 6, 2), date(2022, 6, 3),   # Spring holiday moved; Platinum Jubilee
    date(2022, 9, 19),   # State funeral of Queen Elizabeth II
    date(2023, 5, 8),    # Coronation of King Charles III
})


@lru_cache(maxsize=64)
def lse_holidays(year: int) -> FrozenSet[date]:
    """LSE full-day closures by rule in a calendar year (one-offs excluded)."""
    new_year = date(year, 1, 1)
    while new_year.weekday() >= 5:
        new_year += timedelta(days=1)
    holidays = {
        new_year,
        easter(year) - timedelta(days=2),
        easter(year) + timedelta(days=1),
        _nth_weekday(year, 5, 0, 1),
        _last_weekday(year, 5, 0),
        _last_weekday(year, 8, 0),
    }
    christmas = [date(year, 12, 25), date(year, 12, 26)]
    holidays.update(d for d in christmas if d.weekday() < 5)
    for d in christmas:
        if d.weekday() >= 5:
            while d.weekday() >= 5 or d in holidays:
                d += timedelta(days=1)
            holidays.add(d)
    return frozenset(holidays - MOVED_FROM)


def is_lse_session(d: date) -> bool:
    return d.weekday() < 5 and d not in lse_holidays(d.year) and d not in ONE_OFF_CLOSURES


def is_session(d: date, market: str) -> bool:
    """True if the market ("UK", otherwise US) trades on d."""
    return is_lse_session(d) if market == "UK" else is_nyse_session(d)
