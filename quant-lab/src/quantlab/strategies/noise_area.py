"""Noise-area intraday momentum for SPY (Zarattini, Aziz & Barbon 2024, SFI RP 24-97).

Upper = max(open, prev_close) * (1 + vm*sigma),  Lower = min(open, prev_close) * (1 - vm*sigma)
sigma(HH:MM) = mean |close(HH:MM)/open - 1| over the previous 14 sessions.
Decisions only at HH:00 / HH:30 from 10:00. Long above Upper, short below Lower.
Trailing stop: long exits below max(Upper, VWAP); short exits above min(Lower, VWAP). Flat at close.
Sizing: 'unit' (1x) or 'voltarget' = min(max_leverage, target_daily_vol / sigma_daily_14d).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import session_dates
from ..features.intraday import noise_sigma, prev_session_close, session_open, session_vwap
from .base import Strategy, bar_end_times


@dataclass
class NoiseAreaMomentum(Strategy):
    name: str = "noise_area"
    rationale: str = ("A move outside the typical intraday range for this time of day signals an order-flow "
                      "imbalance that tends to persist (trend-following on intraday supply/demand shocks).")
    reference: str = "Zarattini, Aziz & Barbon (2024) Swiss Finance Institute RP 24-97"
    bar: str = "1min"
    param_grid: list[dict] = field(default_factory=lambda: [
        {"vm": 1.0, "vwap_stop": True},
        {"vm": 1.5, "vwap_stop": True},
        {"vm": 1.0, "vwap_stop": False},
    ])
    sizing: str = "unit"            # 'unit' or 'voltarget'
    target_daily_vol: float = 0.02
    max_leverage: float = 4.0
    lookback: int = 14

    def position(self, df: pd.DataFrame, params: dict) -> pd.Series:
        vm, use_vwap = params.get("vm", 1.0), params.get("vwap_stop", True)
        sig = noise_sigma(df, self.lookback) * vm
        o, pc = session_open(df), prev_session_close(df)
        ub = np.maximum(o, pc.fillna(o)) * (1 + sig)
        lb = np.minimum(o, pc.fillna(o)) * (1 - sig)
        vwap = session_vwap(df)
        end = bar_end_times(df.index)
        check = end.str.endswith(("00", "30")) & (end >= "10:00") & (end < "16:00") & sig.notna()

        c = df["close"].to_numpy()
        ubv, lbv, vw = ub.to_numpy(), lb.to_numpy(), vwap.to_numpy()
        chk = check.to_numpy()
        sess = np.asarray(session_dates(df.index))
        pos = np.full(len(df), np.nan)
        cur, last_sess = 0.0, None
        for i in np.flatnonzero(chk | np.r_[True, sess[1:] != sess[:-1]]):
            if sess[i] != last_sess:
                cur, last_sess = 0.0, sess[i]
                pos[i] = 0.0
            if not chk[i]:
                continue
            if cur == 0:
                cur = 1.0 if c[i] > ubv[i] else -1.0 if c[i] < lbv[i] else 0.0
            elif cur > 0:
                stop = max(ubv[i], vw[i]) if use_vwap else ubv[i]
                cur = -1.0 if c[i] < lbv[i] else (0.0 if c[i] < stop else 1.0)
            else:
                stop = min(lbv[i], vw[i]) if use_vwap else lbv[i]
                cur = 1.0 if c[i] > ubv[i] else (0.0 if c[i] > stop else -1.0)
            pos[i] = cur
        p = pd.Series(pos, index=df.index).groupby(sess).ffill().fillna(0.0)
        return p * self._size(df)

    def _size(self, df: pd.DataFrame) -> pd.Series | float:
        if self.sizing == "unit":
            return 1.0
        sess = session_dates(df.index)
        daily = df["close"].groupby(sess).last().pct_change()
        sd = daily.rolling(self.lookback).std()        # uses closes up to and including day d
        lev = (self.target_daily_vol / sd).clip(upper=self.max_leverage).shift(1)  # use it on day d+1
        return pd.Series(np.asarray(lev.reindex(sess)), index=df.index).fillna(0.0)

    def weights(self, bars, params, fit_end=None):
        return pd.DataFrame({s: self.position(df, params) for s, df in bars.items()})
