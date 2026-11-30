"""yfinance source (free, no key).

Hard limits imposed by Yahoo (as of 2026):
- 1m bars: only the most recent ~30 days, max 7 days per request  -> we chunk by 7 days
- 2m..30m bars: last 60 days;  60m bars: last ~730 days
These limits make 1-minute research with Yahoo a *smoke test*, not evidence.
Daily bars ("1day") go back decades and are downloaded dividend/split ADJUSTED (auto_adjust=True), i.e. total
return prices. Without that, bond ETFs (most of their return is distributions) look far worse than they were.
"""
from __future__ import annotations

import warnings

import pandas as pd

from .base import DataSource

_YF_INTERVAL = {"1min": "1m", "2min": "2m", "5min": "5m", "15min": "15m", "30min": "30m", "60min": "60m",
                "1day": "1d", "1D": "1d", "day": "1d", "daily": "1d"}
_MAX_LOOKBACK_DAYS = {"1m": 29, "2m": 59, "5m": 59, "15m": 59, "30m": 59, "60m": 729}
_CHUNK_DAYS = {"1m": 7}


class YahooSource(DataSource):
    name = "yahoo"

    def _fetch(self, symbol, start, end, interval):
        import yfinance as yf

        yi = _YF_INTERVAL.get(interval, interval)
        earliest = pd.Timestamp.now().normalize() - pd.Timedelta(days=_MAX_LOOKBACK_DAYS.get(yi, 10_000))
        if start < earliest:
            warnings.warn(f"Yahoo only serves {yi} bars back to {earliest.date()}; clipping start {start.date()}")
            start = earliest
        step = pd.Timedelta(days=_CHUNK_DAYS.get(yi, 10_000))
        parts, cur = [], start
        while cur < end:
            nxt = min(cur + step, end + pd.Timedelta(days=1))
            df = yf.download(symbol, start=cur, end=nxt, interval=yi, auto_adjust=(yi == "1d"),
                             prepost=False, progress=False, threads=False)
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = df.columns.get_level_values(0)
            if len(df):
                parts.append(df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]])
            cur = nxt
        if not parts:
            raise RuntimeError(f"Yahoo returned no {yi} data for {symbol} in [{start.date()}, {end.date()}]")
        return pd.concat(parts)
