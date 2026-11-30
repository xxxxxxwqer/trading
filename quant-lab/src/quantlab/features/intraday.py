"""Intraday features computed causally (value at t uses data up to the close of bar t)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..data.calendar import session_dates


def _sess(df: pd.DataFrame) -> pd.Index:
    return session_dates(df.index)


def session_open(df: pd.DataFrame) -> pd.Series:
    """Open price of the session's first bar, broadcast to every bar of that session."""
    return df["open"].groupby(_sess(df)).transform("first")


def prev_session_close(df: pd.DataFrame) -> pd.Series:
    """Last close of the PREVIOUS session, broadcast to every bar (NaN on the first session)."""
    sess = _sess(df)
    last = df["close"].groupby(sess).last()
    mapping = last.shift(1)
    return pd.Series(np.asarray(mapping.reindex(sess)), index=df.index, name="prev_close")


def session_vwap(df: pd.DataFrame) -> pd.Series:
    """Cumulative VWAP since the session open using typical price (H+L+C)/3.

    Causal: includes bar t itself, which is known at the close of bar t.
    Caveat: with Alpaca's free IEX feed the volume is a small slice of the market, so this is
    an *approximation* of the true consolidated VWAP.
    """
    tp = (df["high"] + df["low"] + df["close"]) / 3
    sess = _sess(df)
    pv = (tp * df["volume"]).groupby(sess).cumsum()
    v = df["volume"].groupby(sess).cumsum()
    return (pv / v.replace(0, np.nan)).fillna(df["close"]).rename("vwap")


def noise_sigma(df: pd.DataFrame, lookback: int = 14) -> pd.Series:
    """Zarattini-Aziz-Barbon (2024) 'noise area' width.

    sigma(t, HH:MM) = mean over the previous `lookback` sessions of |close(HH:MM)/open(session) - 1|.
    The current session is EXCLUDED (shift by one session) -> no look-ahead.
    """
    move = (df["close"] / session_open(df) - 1).abs()
    key = pd.DataFrame({"sess": _sess(df), "tod": df.index.strftime("%H:%M"), "m": move.to_numpy()})
    grid = key.pivot_table(index="sess", columns="tod", values="m", aggfunc="last")
    sig = grid.rolling(lookback, min_periods=lookback).mean().shift(1)
    stacked = sig.stack(future_stack=True)
    out = stacked.reindex(pd.MultiIndex.from_arrays([key["sess"], key["tod"]])).to_numpy()
    return pd.Series(out, index=df.index, name="noise_sigma")


def return_since_prev_close(df: pd.DataFrame) -> pd.Series:
    """close_t / previous session close - 1 (includes the overnight gap)."""
    return (df["close"] / prev_session_close(df) - 1).rename("ret_since_prev_close")


def relative_volume(df: pd.DataFrame, lookback: int = 14) -> pd.Series:
    """Cumulative session volume up to bar t divided by the average cumulative volume at the same
    time of day over the previous `lookback` sessions (the 'Stocks in Play' filter of ORB)."""
    sess = _sess(df)
    cumv = df["volume"].groupby(sess).cumsum()
    key = pd.DataFrame({"sess": sess, "tod": df.index.strftime("%H:%M"), "v": cumv.to_numpy()})
    grid = key.pivot_table(index="sess", columns="tod", values="v", aggfunc="last")
    base = grid.rolling(lookback, min_periods=lookback).mean().shift(1).stack(future_stack=True)
    b = base.reindex(pd.MultiIndex.from_arrays([key["sess"], key["tod"]])).to_numpy()
    return pd.Series(cumv.to_numpy() / b, index=df.index, name="rvol")


def daily_atr(df: pd.DataFrame, lookback: int = 14) -> pd.Series:
    """Average True Range of the previous `lookback` sessions (excludes today), broadcast to bars."""
    sess = _sess(df)
    d = df.groupby(sess).agg(high=("high", "max"), low=("low", "min"), close=("close", "last"))
    tr = pd.concat([d["high"] - d["low"], (d["high"] - d["close"].shift()).abs(),
                    (d["low"] - d["close"].shift()).abs()], axis=1).max(axis=1)
    atr = tr.rolling(lookback, min_periods=lookback).mean().shift(1)
    return pd.Series(np.asarray(atr.reindex(sess)), index=df.index, name="atr")


def same_slot_lag_return(df: pd.DataFrame, slot: str = "30min", lag_days: int = 1) -> pd.Series:
    """Heston-Korajczyk-Sadka (2010): return of the same intraday slot `lag_days` sessions ago.

    Returned on the slot's bars of the current day, so it is known before the slot starts.
    """
    from ..data.calendar import resample_bars
    r = resample_bars(df, slot)
    ret = r["close"] / r["open"] - 1
    key = pd.DataFrame({"sess": session_dates(r.index), "tod": r.index.strftime("%H:%M"), "r": ret.to_numpy()})
    grid = key.pivot_table(index="sess", columns="tod", values="r", aggfunc="last").shift(lag_days)
    st = grid.stack(future_stack=True)
    vals = st.reindex(pd.MultiIndex.from_arrays([key["sess"], key["tod"]])).to_numpy()
    return pd.Series(vals, index=r.index, name=f"slot_ret_lag{lag_days}")
