"""Intraday pairs trading with a Kalman-filtered hedge ratio (Instagram post #2; Avellaneda & Lee 2010).

log(Y) = alpha_t + beta_t log(X) + e.  The spread is the Kalman one-step forecast error
(hedge ratio estimated with data up to t-1), standardised with a rolling mean/std over `window` bars.
Note: in LOG-price space the state noise `delta` must be tiny (1e-8..1e-7); with delta=1e-5 the
filter's intercept absorbs the whole spread and no signal is left (see tests).
Enter short-spread when z > entry, long-spread when z < -entry, exit when |z| < exit. Flat at close.
Gross exposure is normalised to 1: w_Y = s/(1+|beta|), w_X = -s*beta/(1+|beta|).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import session_dates
from ..features.stats import kalman_hedge_ratio
from .base import Strategy


@dataclass
class KalmanPairs(Strategy):
    name: str = "pairs_kalman"
    rationale: str = ("Two economically linked assets (same index/sector exposure) share a common price "
                      "component; the residual mean-reverts as arbitrageurs close the gap.")
    reference: str = "Gatev, Goetzmann & Rouwenhorst (2006) RFS; Avellaneda & Lee (2010) QF"
    bar: str = "1min"
    n_symbols: int = 2
    warmup_bars: int = 390
    param_grid: list[dict] = field(default_factory=lambda: [
        {"entry": 2.0, "exit": 0.5, "delta": 1e-8},
        {"entry": 1.5, "exit": 0.5, "delta": 1e-8},
        {"entry": 2.0, "exit": 0.5, "delta": 1e-7},
        {"entry": 1.5, "exit": 0.5, "delta": 1e-7},
    ])

    def weights(self, bars, params, fit_end=None):
        (sy, y), (sx, x) = list(bars.items())[:2]
        idx = y.index.intersection(x.index)
        ly, lx = np.log(y.loc[idx, "close"]), np.log(x.loc[idx, "close"])
        kf = kalman_hedge_ratio(ly, lx, delta=params["delta"], obs_var=params.get("obs_var", 1e-6))
        e = kf["spread"]
        w = params.get("window", 390)
        z = ((e - e.rolling(w).mean()) / e.rolling(w).std()).to_numpy()
        beta = kf["beta"].to_numpy()
        sess = np.asarray(session_dates(idx))
        side = np.zeros(len(idx))
        cur = 0.0
        for i in range(len(idx)):
            if i > 0 and sess[i] != sess[i - 1]:
                cur = 0.0
            if i >= self.warmup_bars and np.isfinite(z[i]):
                if cur == 0:
                    cur = -1.0 if z[i] > params["entry"] else 1.0 if z[i] < -params["entry"] else 0.0
                elif abs(z[i]) < params["exit"]:
                    cur = 0.0
            side[i] = cur
        g = 1 + np.abs(beta)
        return pd.DataFrame({sy: side / g, sx: -side * beta / g}, index=idx)
