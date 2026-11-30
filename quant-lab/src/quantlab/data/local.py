"""Load bars you bought/downloaded (CSV or Parquet) from a folder: <root>/<SYMBOL>.(csv|parquet).

CSV needs a timestamp column (any of: timestamp, datetime, date, time) and OHLCV columns.
Naive timestamps are interpreted with `naive_tz` (default New York, as most vendors export).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..config import TZ
from .base import DataSource


class LocalFileSource(DataSource):
    name = "local"

    def __init__(self, root: str | Path = "data", naive_tz: str = TZ, **_):
        super().__init__(cache_dir=None)
        self.root = Path(root)
        self.naive_tz = naive_tz

    def _fetch(self, symbol, start, end, interval):
        for ext in (".parquet", ".csv"):
            p = self.root / f"{symbol}{ext}"
            if p.exists():
                df = pd.read_parquet(p) if ext == ".parquet" else pd.read_csv(p)
                break
        else:
            raise FileNotFoundError(f"no {symbol}.parquet/.csv under {self.root}")
        if not isinstance(df.index, pd.DatetimeIndex):
            col = next(c for c in df.columns if str(c).lower() in ("timestamp", "datetime", "date", "time"))
            df = df.set_index(pd.to_datetime(df[col])).drop(columns=[col])
        if df.index.tz is None:
            df.index = df.index.tz_localize(self.naive_tz)
        df.index = df.index.tz_convert(TZ)
        s = start.tz_localize(TZ) if start.tz is None else start
        e = end.tz_localize(TZ) if end.tz is None else end
        return df.loc[(df.index >= s) & (df.index < e + pd.Timedelta(days=1))]
