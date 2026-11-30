"""DataSource interface + canonical-format validation + parquet cache."""
from __future__ import annotations

import abc
import hashlib
from pathlib import Path

import pandas as pd

from ..config import OHLCV, RTH_OPEN, TZ, is_daily
from .calendar import filter_rth, to_ny


class DataSource(abc.ABC):
    """All sources implement `fetch(symbol, start, end, interval)`."""

    name: str = "base"

    def __init__(self, cache_dir: str | Path | None = "data_cache"):
        self.cache_dir = Path(cache_dir) if cache_dir else None

    @abc.abstractmethod
    def _fetch(self, symbol: str, start: pd.Timestamp, end: pd.Timestamp, interval: str) -> pd.DataFrame:
        """Return raw bars (any tz) with OHLCV columns."""

    def fetch(self, symbol: str, start, end, interval: str = "1min", use_cache: bool = True) -> pd.DataFrame:
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        path = self._cache_path(symbol, start, end, interval)
        if use_cache and path is not None and path.exists():
            return validate_bars(pd.read_parquet(path))
        raw = self._fetch(symbol, start, end, interval)
        bars = validate_bars(_canonicalise(raw, daily=is_daily(interval)))
        if path is not None and len(bars):
            path.parent.mkdir(parents=True, exist_ok=True)
            bars.to_parquet(path)
        return bars

    def _cache_path(self, symbol, start, end, interval) -> Path | None:
        if self.cache_dir is None or self.name == "synthetic":
            return None
        key = hashlib.md5(f"{self.name}|{symbol}|{start}|{end}|{interval}".encode()).hexdigest()[:12]
        return self.cache_dir / self.name / f"{symbol}_{interval}_{key}.parquet"


def _canonicalise(df: pd.DataFrame, daily: bool = False) -> pd.DataFrame:
    df = df.copy()
    df.columns = [str(c).lower() for c in df.columns]
    if daily:
        df.index = daily_index(pd.DatetimeIndex(df.index))
    else:
        df.index = to_ny(pd.DatetimeIndex(df.index))
    df = df[OHLCV].astype(float)
    df = df[~df.index.duplicated(keep="first")].sort_index()
    return filter_rth(df).dropna(subset=["close"])


def daily_index(idx: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Map daily bar labels (dates, any tz) to the session open, 09:30 New York.

    The calendar DATE is taken in the timestamp's own time zone. Converting a UTC-midnight daily stamp to
    New York first would shift every bar to the previous day, a silent one-day look-ahead.
    """
    dates = (idx.tz_localize(None) if idx.tz is not None else idx).normalize()
    return (dates + pd.Timedelta(hours=RTH_OPEN.hour, minutes=RTH_OPEN.minute)).tz_localize(TZ)


def validate_bars(df: pd.DataFrame) -> pd.DataFrame:
    """Raise if bars violate the canonical format; return them unchanged otherwise."""
    missing = set(OHLCV) - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {missing}")
    if not isinstance(df.index, pd.DatetimeIndex) or df.index.tz is None:
        raise ValueError("index must be a tz-aware DatetimeIndex")
    if str(df.index.tz) != TZ:
        raise ValueError(f"index must be in {TZ}, got {df.index.tz}")
    if not df.index.is_monotonic_increasing or df.index.has_duplicates:
        raise ValueError("index must be sorted and unique")
    if len(df) and ((df["high"] < df[["open", "close"]].max(axis=1) - 1e-9).any()
                    or (df["low"] > df[["open", "close"]].min(axis=1) + 1e-9).any()):
        raise ValueError("high/low inconsistent with open/close")
    return df


def load_many(source: DataSource, symbols, start, end, interval="1min") -> dict[str, pd.DataFrame]:
    return {s: source.fetch(s, start, end, interval) for s in symbols}


def panel(bars: dict[str, pd.DataFrame], field: str = "close") -> pd.DataFrame:
    """Align one field of several symbols on the union index (missing bars forward-filled within a day)."""
    df = pd.concat({s: b[field] for s, b in bars.items()}, axis=1).sort_index()
    if field == "volume":
        return df.fillna(0.0)
    return df.groupby(df.index.date).ffill()
