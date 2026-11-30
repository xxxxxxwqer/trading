"""Global constants for US equity regular trading hours (RTH)."""
from __future__ import annotations

from datetime import time

TZ = "America/New_York"
RTH_OPEN = time(9, 30)
RTH_CLOSE = time(16, 0)

# Trading days per year and RTH minutes per day, used to annualise statistics.
TRADING_DAYS = 252
RTH_MINUTES = 390

OHLCV = ["open", "high", "low", "close", "volume"]

# Daily bars are stamped at the session OPEN (09:30 New York), consistent with "label = bar start".
DAILY_INTERVALS = {"1day", "1d", "1D", "day", "daily"}


def is_daily(interval: str | None) -> bool:
    return str(interval) in DAILY_INTERVALS
