"""Multi-asset time-series momentum on DAILY bars (Moskowitz, Ooi & Pedersen 2012 JFE; quant_context AI1).

Built for high-cost accounts (Korean brokers, 7-25 bp per side, quant_context AF1/AI0): it trades a few
times per asset per year instead of every day.

Rule (pre-registered, ONE parameter set by default so it costs a single trial in the DSR count):
- signal_i   = sign(total return over the last `lookback` sessions)   (12 months in the paper)
- sigma_i    = sqrt(261 * EWMA of squared daily returns, centre of mass 60 days)   (paper, sec. 2.4)
- target_i   = signal_i * asset_vol_target / sigma_i / N_available      (paper uses 40% per asset)
- long-only by default (a Korean cash account cannot short US stocks, AF2); gross capped at `max_gross`
- decided only at the close of the FIRST session of each month. The month-start date is known without
  peeking at tomorrow, unlike "last day of the month", which needs tomorrow's date.
- no-trade band (Garleanu & Pedersen 2013, AI3): an asset's weight is changed only if it moves by more
  than `min_change` (or its sign flips); otherwise the old weight is kept.

Caveat: between rebalances the engine holds the WEIGHT constant, which implicitly assumes free daily
rebalancing against price drift. With monthly decisions that drift turnover is small but not zero.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.base import panel
from .base import Strategy


def month_start_mask(index: pd.DatetimeIndex) -> np.ndarray:
    """True on the first session of each calendar month (decidable with past dates only)."""
    ym = index.year * 12 + index.month
    out = np.ones(len(index), dtype=bool)
    out[1:] = ym[1:] != ym[:-1]
    out[0] = False                      # the very first bar has no history to decide on
    return out


@dataclass
class TimeSeriesMomentum(Strategy):
    name: str = "tsmom"
    rationale: str = ("Under-reaction then delayed over-reaction make 1-12 month trends persist across asset "
                      "classes; diversification across assets is the main source of the Sharpe ratio.")
    reference: str = "Moskowitz, Ooi & Pedersen (2012) JFE 104(2); Hurst, Ooi & Pedersen (2017) JPM"
    bar: str = "1day"
    n_symbols: int = 0                  # the whole universe is one portfolio
    flat_eod: bool = False              # holds for weeks
    param_grid: list[dict] = field(default_factory=lambda: [{"lookback": 252, "min_change": 0.05}])
    asset_vol_target: float = 0.40
    max_gross: float = 1.0
    allow_short: bool = False
    vol_com: float = 60.0
    ann_factor: float = 261.0

    def target(self, close: pd.DataFrame, params: dict, force_long: bool = False) -> pd.DataFrame:
        """Month-start targets (NaN on non-decision days). force_long=True gives the passive twin:
        same vol scaling, same dates, signal fixed at +1."""
        lb = int(params.get("lookback", 252))
        r = close.pct_change()
        sigma = np.sqrt(self.ann_factor * (r**2).ewm(com=self.vol_com, min_periods=60).mean())
        mom = close / close.shift(lb) - 1
        sig = np.sign(mom)
        if force_long:
            sig = sig.notna().astype(float).where(mom.notna())
        elif not self.allow_short:
            sig = sig.clip(lower=0)
        n_avail = (sigma.notna() & mom.notna()).sum(axis=1).replace(0, np.nan)
        raw = sig * self.asset_vol_target / sigma
        raw = raw.div(n_avail, axis=0).fillna(0.0)
        gross = raw.abs().sum(axis=1)
        scale = (self.max_gross / gross).clip(upper=1.0).fillna(1.0)
        raw = raw.mul(scale, axis=0)
        return raw.where(pd.Series(month_start_mask(close.index), index=close.index), np.nan, axis=0)

    def weights(self, bars, params, fit_end=None) -> pd.DataFrame:
        close = panel(bars, "close")
        return self._banded(self.target(close, params), float(params.get("min_change", 0.0)))

    def benchmark_weights(self, bars, params) -> pd.DataFrame:
        """Always long every asset with the same 40%/sigma sizing, band and dates (MOP 2012 passive)."""
        close = panel(bars, "close")
        return self._banded(self.target(close, params, force_long=True), float(params.get("min_change", 0.0)))

    def _banded(self, tgt: pd.DataFrame, band: float) -> pd.DataFrame:
        out = np.full(tgt.shape, np.nan)
        cur = np.zeros(tgt.shape[1])
        vals = tgt.to_numpy()
        for t in range(len(tgt)):
            row = vals[t]
            if not np.isnan(row).all():
                change = (np.abs(row - cur) > band) | (np.sign(row) != np.sign(cur))
                cur = np.where(change, row, cur)
                gross = np.abs(cur).sum()
                if gross > self.max_gross:     # keeping old weights can breach the cap
                    cur = cur * self.max_gross / gross
            out[t] = cur
        return pd.DataFrame(out, index=tgt.index, columns=tgt.columns)
