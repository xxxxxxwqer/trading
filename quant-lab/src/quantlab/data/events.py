"""Predetermined US NYSE calendar and official scheduled FOMC announcement dates (2000-2026).

Design invariant (zero look-ahead):
  - NYSE holidays and scheduled FOMC dates are published well in advance.
  - Every helper here is a PURE function of a calendar date `d` (never inspects price-series index `t+1`),
    so truncating a price DataFrame at ANY date produces bit-for-bit identical strategy weights.
  - Unscheduled emergency FOMC conference calls (e.g. Jan 2008, Oct 2008, Mar 2020) are strictly EXCLUDED
    because they were NOT known before the announcement.

FOMC source: Federal Reserve Board official FOMC meeting calendars (federalreserve.gov), 2000-2026.
"""
from __future__ import annotations

from datetime import date, timedelta
from functools import lru_cache


def _observed_holiday(d: date) -> date:
    if d.weekday() == 5:  # Saturday -> Friday
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sunday -> Monday
        return d + timedelta(days=1)
    return d


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    nxt = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    last = nxt - timedelta(days=1)
    offset = (last.weekday() - weekday) % 7
    return last - timedelta(days=offset)


def _easter_sunday(year: int) -> date:
    """Anonymous Gregorian algorithm for Easter Sunday."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


@lru_cache(maxsize=64)
def us_market_holidays(year: int) -> frozenset[date]:
    """Standard predetermined NYSE full-day market holidays for `year`."""
    hols: set[date] = set()
    # New Year's Day (if Jan 1 is Saturday, NYSE is closed Friday Dec 31 of prior year, not Jan)
    jan1 = date(year, 1, 1)
    if jan1.weekday() == 6:
        hols.add(date(year, 1, 2))
    elif jan1.weekday() < 5:
        hols.add(jan1)
    # Next year's Jan 1 observed on Dec 31 if Jan 1 is Saturday (rare; e.g., 2010-12-31)
    # Note: NYSE historically stays open on Dec 31 when Jan 1 is Saturday, so we keep standard holidays.
    hols.add(_nth_weekday(year, 1, 0, 3))                # MLK Jr. Day (3rd Mon Jan)
    hols.add(_nth_weekday(year, 2, 0, 3))                # Presidents' Day (3rd Mon Feb)
    hols.add(_easter_sunday(year) - timedelta(days=2))   # Good Friday
    hols.add(_last_weekday(year, 5, 0))                  # Memorial Day (last Mon May)
    if year >= 2022:
        hols.add(_observed_holiday(date(year, 6, 19)))   # Juneteenth
    hols.add(_observed_holiday(date(year, 7, 4)))        # Independence Day
    hols.add(_nth_weekday(year, 9, 0, 1))                # Labor Day (1st Mon Sep)
    hols.add(_nth_weekday(year, 11, 3, 4))               # Thanksgiving (4th Thu Nov)
    hols.add(_observed_holiday(date(year, 12, 25)))      # Christmas
    return frozenset(hols)


def is_us_trading_day(d: date) -> bool:
    return d.weekday() < 5 and d not in us_market_holidays(d.year)


def next_us_trading_day(d: date) -> date:
    cur = d + timedelta(days=1)
    while not is_us_trading_day(cur):
        cur += timedelta(days=1)
    return cur


@lru_cache(maxsize=512)
def _month_trading_days(year: int, month: int) -> tuple[date, ...]:
    nxt = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    days = []
    cur = date(year, month, 1)
    while cur < nxt:
        if is_us_trading_day(cur):
            days.append(cur)
        cur += timedelta(days=1)
    return tuple(days)


def trading_day_of_month(d: date) -> int:
    """1-indexed NYSE trading day number within `d`'s calendar month (pure function of `d`)."""
    days = _month_trading_days(d.year, d.month)
    return sum(1 for x in days if x <= d)


def trading_days_left_in_month(d: date) -> int:
    """Number of NYSE trading days remaining strictly AFTER `d` in `d`'s month (0 on last trading day)."""
    days = _month_trading_days(d.year, d.month)
    return sum(1 for x in days if x > d)


# Official scheduled FOMC policy announcement dates (final day of each scheduled meeting, 8/year), 2000-2026.
# Source: Federal Reserve Board (federalreserve.gov). Unscheduled emergency calls are strictly excluded.
FOMC_SCHEDULED_DATES: tuple[str, ...] = (
    # 2000
    "2000-02-02", "2000-03-21", "2000-05-16", "2000-06-28",
    "2000-08-22", "2000-10-03", "2000-11-15", "2000-12-19",
    # 2001
    "2001-01-31", "2001-03-20", "2001-05-15", "2001-06-27",
    "2001-08-21", "2001-10-02", "2001-11-06", "2001-12-11",
    # 2002
    "2002-01-30", "2002-03-19", "2002-05-07", "2002-06-26",
    "2002-08-13", "2002-09-24", "2002-11-06", "2002-12-10",
    # 2003
    "2003-01-29", "2003-03-18", "2003-05-06", "2003-06-25",
    "2003-08-12", "2003-09-16", "2003-10-28", "2003-12-09",
    # 2004
    "2004-01-28", "2004-03-16", "2004-05-04", "2004-06-30",
    "2004-08-10", "2004-09-21", "2004-11-10", "2004-12-14",
    # 2005
    "2005-02-02", "2005-03-22", "2005-05-03", "2005-06-30",
    "2005-08-09", "2005-09-20", "2005-11-01", "2005-12-13",
    # 2006
    "2006-01-31", "2006-03-28", "2006-05-10", "2006-06-29",
    "2006-08-08", "2006-09-20", "2006-10-25", "2006-12-12",
    # 2007
    "2007-01-31", "2007-03-21", "2007-05-09", "2007-06-28",
    "2007-08-07", "2007-09-18", "2007-10-31", "2007-12-11",
    # 2008
    "2008-01-30", "2008-03-18", "2008-04-30", "2008-06-25",
    "2008-08-05", "2008-09-16", "2008-10-29", "2008-12-16",
    # 2009
    "2009-01-28", "2009-03-18", "2009-04-29", "2009-06-24",
    "2009-08-12", "2009-09-23", "2009-11-04", "2009-12-16",
    # 2010
    "2010-01-27", "2010-03-16", "2010-04-28", "2010-06-23",
    "2010-08-10", "2010-09-21", "2010-11-03", "2010-12-14",
    # 2011
    "2011-01-26", "2011-03-15", "2011-04-27", "2011-06-22",
    "2011-08-09", "2011-09-21", "2011-11-02", "2011-12-13",
    # 2012
    "2012-01-25", "2012-03-13", "2012-04-25", "2012-06-20",
    "2012-08-01", "2012-09-13", "2012-10-24", "2012-12-12",
    # 2013
    "2013-01-30", "2013-03-20", "2013-05-01", "2013-06-19",
    "2013-07-31", "2013-09-18", "2013-10-30", "2013-12-18",
    # 2014
    "2014-01-29", "2014-03-19", "2014-04-30", "2014-06-18",
    "2014-07-30", "2014-09-17", "2014-10-29", "2014-12-17",
    # 2015
    "2015-01-28", "2015-03-18", "2015-04-29", "2015-06-17",
    "2015-07-29", "2015-09-17", "2015-10-28", "2015-12-16",
    # 2016
    "2016-01-27", "2016-03-16", "2016-04-27", "2016-06-15",
    "2016-07-27", "2016-09-21", "2016-11-02", "2016-12-14",
    # 2017
    "2017-02-01", "2017-03-15", "2017-05-03", "2017-06-14",
    "2017-07-26", "2017-09-20", "2017-11-01", "2017-12-13",
    # 2018
    "2018-01-31", "2018-03-21", "2018-05-02", "2018-06-13",
    "2018-08-01", "2018-09-26", "2018-11-08", "2018-12-19",
    # 2019
    "2019-01-30", "2019-03-20", "2019-05-01", "2019-06-19",
    "2019-07-31", "2019-09-18", "2019-10-30", "2019-12-11",
    # 2020 (unscheduled Mar 3 & Mar 15 emergency cuts strictly excluded)
    "2020-01-29", "2020-03-18", "2020-04-29", "2020-06-10",
    "2020-07-29", "2020-09-16", "2020-11-05", "2020-12-16",
    # 2021
    "2021-01-27", "2021-03-17", "2021-04-28", "2021-06-16",
    "2021-07-28", "2021-09-22", "2021-11-03", "2021-12-15",
    # 2022
    "2022-01-26", "2022-03-16", "2022-05-04", "2022-06-15",
    "2022-07-27", "2022-09-21", "2022-11-02", "2022-12-14",
    # 2023
    "2023-02-01", "2023-03-22", "2023-05-03", "2023-06-14",
    "2023-07-26", "2023-09-20", "2023-11-01", "2023-12-13",
    # 2024
    "2024-01-31", "2024-03-20", "2024-05-01", "2024-06-12",
    "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    # 2025
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    # 2026
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
    "2026-07-29", "2026-09-16", "2026-10-28", "2026-12-09",
)

FOMC_DATE_SET: frozenset[date] = frozenset(date.fromisoformat(s) for s in FOMC_SCHEDULED_DATES)
