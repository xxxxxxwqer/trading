"""Low-turnover event & calendar strategies on DAILY bars (quant_context AI2, Q3, O38).

Both strategies are holding strategies (`flat_eod=False`, long-only, gross <= 1.0) designed for
high-cost Korean retail accounts (~8-12 round-trips/year vs 252 for intraday strategies):
  1. `turn_of_month` : Classic 4-session turn-of-month window (-1 to +3 trading days; Lakonishok &
                       Smidt 1988, McConnell & Xu 2008). Evaluates post-2008 out-of-sample decay.
  2. `fomc_drift`    : Pre-FOMC announcement window (enter close before scheduled FOMC day, exit at
                       FOMC announcement day close; Lucca & Moench 2015). Evaluates post-2015 decay.

Invariants preserved:
  - 100% causal: calendar logic uses ONLY date `d` and predetermined public NYSE / Federal Reserve
    schedules (never peeks at `index[t+1]`).
  - Both implement `benchmark_weights()` (always-long equal-weight passive twin) so the pipeline
    tests Newey-West alpha t > 2.0 beyond passive equity drift.
  - Pre-registered SINGLE parameter set each (1 trial in DSR — no window-fishing).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from ..data.base import panel
from ..data.events import (
    FOMC_DATE_SET,
    next_us_trading_day,
    trading_day_of_month,
    trading_days_left_in_month,
)
from .base import Strategy


def _equal_weight_passive(close: pd.DataFrame) -> pd.DataFrame:
    """Always long every available asset equally, gross <= 1.0."""
    avail = close.notna().astype(float)
    n = avail.sum(axis=1).replace(0, np.nan)
    return avail.div(n, axis=0).fillna(0.0)


@dataclass
class TurnOfMonth(Strategy):
    name: str = "turn_of_month"
    rationale: str = (
        "Monthly institutional cash-flow and liquidity needs (payroll, pensions, fund flows) "
        "concentrate equity returns around the turn of the month (-1 through +3 trading days)."
    )
    reference: str = "McConnell & Xu (2008) FAJ 64(2); Lakonishok & Smidt (1988) RFS 1(4); Etula et al. (2020) RFS"
    bar: str = "1day"
    n_symbols: int = 0
    flat_eod: bool = False
    post_pub_date: str | None = "2008-01-01"
    param_grid: list[dict] = field(default_factory=lambda: [{"entry_days_before_end": 1, "exit_day_of_month": 3}])

    def weights(self, bars: dict[str, pd.DataFrame], params: dict,
                fit_end: pd.Timestamp | None = None) -> pd.DataFrame:
        close = panel(bars, "close")
        entry_before = int(params.get("entry_days_before_end", 1))
        exit_dom = int(params.get("exit_day_of_month", 3))
        # Engine applies held = w.shift(1):
        #   - Decide w=1 at close of bar with trading_days_left_in_month <= entry_before (2nd-to-last day -> holds last day -1)
        #   - Stay w=1 on last day (left==0 -> holds +1) and on days +1..+(exit_dom-1) (holds +2..+exit_dom)
        #   - Decide w=0 at close of day +exit_dom (flat from +(exit_dom+1) onward)
        dates = [ts.date() for ts in close.index]
        active = np.array(
            [
                (trading_days_left_in_month(d) <= entry_before) or (trading_day_of_month(d) < exit_dom)
                for d in dates
            ],
            dtype=bool,
        )
        base = _equal_weight_passive(close)
        return base.mul(active.astype(float), axis=0)

    def benchmark_weights(self, bars: dict[str, pd.DataFrame], params: dict) -> pd.DataFrame:
        """Always long the same equal-weight universe on every session (passive buy-and-hold twin)."""
        return _equal_weight_passive(panel(bars, "close"))


@dataclass
class FOMCDrift(Strategy):
    name: str = "fomc_drift"
    rationale: str = (
        "Pre-FOMC announcement drift: investors demand compensation for monetary-policy uncertainty "
        "in the 24h window ahead of the 8 scheduled annual FOMC rate decisions (~8 round-trips/year)."
    )
    reference: str = "Lucca & Moench (2015) JF 70(1), 329-371 (quant_context Q3, AI2)"
    bar: str = "1day"
    n_symbols: int = 0
    flat_eod: bool = False
    post_pub_date: str | None = "2015-01-01"
    param_grid: list[dict] = field(default_factory=lambda: [{"hold_days": 1}])

    def weights(self, bars: dict[str, pd.DataFrame], params: dict,
                fit_end: pd.Timestamp | None = None) -> pd.DataFrame:
        close = panel(bars, "close")
        hold_days = max(1, int(params.get("hold_days", 1)))
        # Engine applies held = w.shift(1):
        #   For hold_days=1: at close of trading day before scheduled FOMC date D (next_us_trading_day(d) == D),
        #   set w=1 so we hold from D-1 close through D close, then exit at D close (w=0).
        dates = [ts.date() for ts in close.index]
        active = np.zeros(len(dates), dtype=bool)
        for i, d in enumerate(dates):
            probe = d
            for _ in range(hold_days):
                probe = next_us_trading_day(probe)
                if probe in FOMC_DATE_SET:
                    active[i] = True
                    break
        base = _equal_weight_passive(close)
        return base.mul(active.astype(float), axis=0)

    def benchmark_weights(self, bars: dict[str, pd.DataFrame], params: dict) -> pd.DataFrame:
        """Always long the same equal-weight universe on every session (passive buy-and-hold twin)."""
        return _equal_weight_passive(panel(bars, "close"))
