"""Market intraday momentum (Gao, Han, Li & Zhou 2018 JFE; Baltussen, Da, Lammers & Martens 2021 JFE).

Rule: at `entry` (default 15:30) take the sign of the return from the previous close to
`predictor_end` and hold it until the close. One trade per day, ~30 minutes in the market.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import session_dates
from ..features.intraday import prev_session_close
from .base import Strategy, bar_end_times


def _predictor(df: pd.DataFrame, end_times: pd.Series, predictor_end: str) -> pd.Series:
    """Return from previous close to the close of the first bar ending at/after predictor_end,
    broadcast to the whole session but only USED after predictor_end (enforced by the caller)."""
    sess = session_dates(df.index)
    ret = df["close"] / prev_session_close(df) - 1
    at = end_times >= predictor_end
    first = ret.where(at).groupby(sess).transform("first")
    return first


@dataclass
class IntradayMomentum(Strategy):
    name: str = "intraday_momentum"
    rationale: str = ("Late-informed traders and dealers' gamma hedging / leveraged-ETF rebalancing "
                      "push the market in the direction of the day's move into the close.")
    reference: str = "Gao et al. (2018) JFE 129(2); Baltussen et al. (2021) JFE 142(1)"
    bar: str = "1min"
    param_grid: list[dict] = field(default_factory=lambda: [
        {"predictor_end": "10:00", "entry": "15:30", "min_abs": 0.0},
        {"predictor_end": "15:30", "entry": "15:30", "min_abs": 0.0},
        {"predictor_end": "10:00", "entry": "15:30", "min_abs": 0.0025},
        {"predictor_end": "15:30", "entry": "15:30", "min_abs": 0.0025},
    ])
    leverage: float = 1.0

    def signal(self, df: pd.DataFrame, params: dict) -> pd.Series:
        end = bar_end_times(df.index)
        pred = _predictor(df, end, params["predictor_end"])
        active = (end >= params["entry"]) & (end >= params["predictor_end"]) & (end < "16:00")
        sig = np.sign(pred).where(pred.abs() >= params.get("min_abs", 0.0), 0.0)
        return (sig * active).fillna(0.0)

    def weights(self, bars, params, fit_end=None):
        return pd.DataFrame({s: self.signal(df, params) * self.leverage for s, df in bars.items()})


@dataclass
class RegimeFilteredMomentum(IntradayMomentum):
    """Same rule, but only on days the HMM's FILTERED probability of the high-volatility state
    (estimated from data up to the previous close) exceeds `p_min`. Hedging-demand stories predict
    stronger momentum when volatility is high. HMM is fitted on the training window only."""
    name: str = "intraday_momentum_hmm"
    needs_fit: bool = True
    param_grid: list[dict] = field(default_factory=lambda: [
        {"predictor_end": "10:00", "entry": "15:30", "p_min": 0.5},
        {"predictor_end": "15:30", "entry": "15:30", "p_min": 0.5},
    ])

    def weights(self, bars, params, fit_end=None):
        from ..features.regimes import GaussianHMM
        out = {}
        for s, df in bars.items():
            daily = df["close"].groupby(session_dates(df.index)).last().pct_change().dropna()
            daily.index = pd.to_datetime(daily.index)
            train = daily if fit_end is None else daily[daily.index < fit_end.tz_localize(None)]
            if len(train) < 60:
                out[s] = pd.Series(0.0, index=df.index)
                continue
            hmm = GaussianHMM(n_states=2).fit(train)
            p_stress = hmm.filter(daily)["p_state1"].shift(1)  # known at previous close
            p_bar = pd.Series(np.asarray(p_stress.reindex(pd.to_datetime(session_dates(df.index)))), index=df.index)
            sig = self.signal(df, params)
            out[s] = (sig * (p_bar > params["p_min"])).fillna(0.0) * self.leverage
        return pd.DataFrame(out)
