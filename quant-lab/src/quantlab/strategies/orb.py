"""Opening Range Breakout on 'Stocks in Play' (Zarattini, Barbon & Aziz 2024, SFI RP 24-98).

After the first `or_minutes`, trade in the direction of the opening-range candle (close vs open)
if relative volume >= rvol_min. Stop = entry -/+ stop_atr * ATR(14 sessions, excluding today).
Exit at stop or at the close.
Approximation (conservative-ish): the stop is detected with the bar's low/high and filled at that
bar's CLOSE (decision at bar close), not at the stop price.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import session_bar_number, session_dates
from ..features.intraday import daily_atr, relative_volume, session_open
from .base import Strategy


@dataclass
class OpeningRangeBreakout(Strategy):
    name: str = "orb"
    rationale: str = ("News-driven 'stocks in play' attract informed and momentum traders; the opening "
                      "range direction reveals the day's dominant order flow.")
    reference: str = "Zarattini, Barbon & Aziz (2024) Swiss Finance Institute RP 24-98"
    bar: str = "1min"
    param_grid: list[dict] = field(default_factory=lambda: [
        {"or_minutes": 5, "stop_atr": 0.10, "rvol_min": 0.0},
        {"or_minutes": 5, "stop_atr": 0.10, "rvol_min": 2.0},
        {"or_minutes": 15, "stop_atr": 0.10, "rvol_min": 2.0},
        {"or_minutes": 30, "stop_atr": 0.10, "rvol_min": 2.0},
    ])

    def position(self, df: pd.DataFrame, params: dict) -> pd.Series:
        k = int(params["or_minutes"])
        n = session_bar_number(df.index)
        sess = np.asarray(session_dates(df.index))
        o = session_open(df).to_numpy()
        c, lo, hi = df["close"].to_numpy(), df["low"].to_numpy(), df["high"].to_numpy()
        atr = daily_atr(df).to_numpy()
        rvol = relative_volume(df).to_numpy() if params.get("rvol_min", 0) > 0 else np.full(len(df), np.inf)
        pos = np.zeros(len(df))
        cur, stop = 0.0, np.nan
        for i in range(len(df)):
            if n[i] == 0:
                cur, stop = 0.0, np.nan
            if n[i] == k - 1:  # close of the opening range: decide
                d = np.sign(c[i] - o[i])
                if d != 0 and np.isfinite(atr[i]) and rvol[i] >= params.get("rvol_min", 0):
                    cur, stop = d, c[i] - d * params["stop_atr"] * atr[i]
            elif cur != 0 and n[i] >= k:
                if (cur > 0 and lo[i] <= stop) or (cur < 0 and hi[i] >= stop):
                    cur = 0.0
            pos[i] = cur
        return pd.Series(pos, index=df.index)

    def weights(self, bars, params, fit_end=None):
        return pd.DataFrame({s: self.position(df, params) for s, df in bars.items()})
