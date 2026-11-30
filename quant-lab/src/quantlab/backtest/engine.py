"""Vectorised bar-by-bar backtest engine.

Timing convention (the single most important rule in this repository):
    weights[t] is the target exposure DECIDED at the close of bar t,
    using only information available at that moment.
    It is filled at close[t] (plus costs) and earns close[t] -> close[t+1].
So:  pnl[t+1] = weights[t] * (close[t+1]/close[t] - 1)      <- the shift(1) below
Additional latency can be simulated with `delay_bars`.
Intraday strategies are forced flat on the last bar of each session (no overnight risk).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.calendar import is_last_bar_of_session, session_dates
from .costs import CostModel


@dataclass
class BacktestResult:
    bar_returns: pd.Series          # net return per bar
    bar_gross: pd.Series
    bar_costs: pd.Series
    weights: pd.DataFrame           # decided weights (after EOD flattening/delay)
    daily: pd.DataFrame = field(default=None)  # columns: net, gross, cost, turnover

    @property
    def daily_net(self) -> pd.Series:
        return self.daily["net"]

    @property
    def n_trades(self) -> int:
        """Number of position changes (any symbol), a proxy for fills."""
        dw = self.weights.diff().fillna(self.weights)
        return int((dw.abs() > 1e-12).sum().sum())

    @property
    def break_even_bps(self) -> float:
        """Gross P&L per unit of turnover, in bp: the one-way cost at which the strategy breaks even."""
        to = self.daily["turnover"].sum()
        return float(self.daily["gross"].sum() / to * 1e4) if to > 0 else float("nan")


def run_backtest(close: pd.DataFrame | pd.Series, weights: pd.DataFrame | pd.Series,
                 costs: CostModel | None = None, flat_eod: bool = True, delay_bars: int = 0,
                 volume: pd.DataFrame | None = None) -> BacktestResult:
    costs = costs or CostModel()
    close = close.to_frame() if isinstance(close, pd.Series) else close
    weights = weights.to_frame(close.columns[0]) if isinstance(weights, pd.Series) else weights
    w = weights.reindex(index=close.index, columns=close.columns).fillna(0.0).astype(float)

    if delay_bars:
        # shift within the session so a late signal never leaks into the next day
        w = w.groupby(session_dates(w.index)).shift(delay_bars).fillna(0.0)
    if flat_eod:
        w.loc[is_last_bar_of_session(w.index)] = 0.0

    ret = close.pct_change().fillna(0.0)
    held = w.shift(1).fillna(0.0)                    # exposure carried INTO bar t
    gross = (held * ret).sum(axis=1)

    traded = w.diff()
    traded.iloc[0] = w.iloc[0]
    rate = costs.rate(close, volume=volume, traded=traded)
    cost = (traded.abs() * rate).sum(axis=1)
    net = gross - cost

    sess = pd.to_datetime(session_dates(close.index))
    daily = pd.DataFrame({
        "net": (1 + net).groupby(sess).prod() - 1,
        "gross": gross.groupby(sess).sum(),
        "cost": cost.groupby(sess).sum(),
        "turnover": traded.abs().sum(axis=1).groupby(sess).sum(),
    })
    daily.index.name = "session"
    return BacktestResult(bar_returns=net, bar_gross=gross, bar_costs=cost, weights=w, daily=daily)
