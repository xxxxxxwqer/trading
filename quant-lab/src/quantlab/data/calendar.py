"""Session helpers for US equities (regular trading hours only)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..config import RTH_CLOSE, RTH_OPEN, TZ


def to_ny(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Return the index converted to New York time (naive input is assumed UTC)."""
    if index.tz is None:
        index = index.tz_localize("UTC")
    return index.tz_convert(TZ)


def filter_rth(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only bars whose START time is within [09:30, 16:00)."""
    t = df.index.time
    mask = (t >= RTH_OPEN) & (t < RTH_CLOSE)
    return df.loc[mask]


def session_dates(index: pd.DatetimeIndex) -> pd.Index:
    """Calendar date (NY) of every bar, used to group bars into sessions."""
    return pd.Index(index.date, name="session")


def session_bar_number(index: pd.DatetimeIndex) -> np.ndarray:
    """0 for the first bar of each session, 1 for the second, ..."""
    s = pd.Series(1, index=index)
    return (s.groupby(session_dates(index)).cumcount()).to_numpy()


def is_last_bar_of_session(index: pd.DatetimeIndex) -> np.ndarray:
    """True on the final bar of each session (where intraday strategies must be flat)."""
    d = np.asarray(session_dates(index))
    last = np.ones(len(d), dtype=bool)
    if len(d) > 1:
        last[:-1] = d[:-1] != d[1:]
    return last


def resample_bars(df: pd.DataFrame, rule: str) -> pd.DataFrame:
    """Aggregate minute bars to coarser bars *within* each session (e.g. '30min').

    Bars are labelled by their start time and never cross the session boundary.
    """
    agg = {"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}
    out = []
    for _, day in df.groupby(session_dates(df.index)):
        r = day.resample(rule, label="left", closed="left", origin="start").agg(agg)
        out.append(r.dropna(subset=["close"]))
    return pd.concat(out) if out else df.iloc[0:0]


def split_overnight_intraday(daily_open: pd.Series, daily_close: pd.Series) -> pd.DataFrame:
    """Decompose close-to-close returns into overnight (prev close->open) and intraday (open->close).

    Lou, Polk & Skouras (2019) show many premia live in only one of the two parts.
    """
    overnight = daily_open / daily_close.shift(1) - 1
    intraday = daily_close / daily_open - 1
    return pd.DataFrame({"overnight": overnight, "intraday": intraday})
