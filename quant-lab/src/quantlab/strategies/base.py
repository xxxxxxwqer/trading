"""Strategy interface.

A strategy turns bars into TARGET WEIGHTS (fraction of equity per symbol) for every bar,
using only information available at that bar's close. The engine does the timing shift.

Every strategy must declare:
- rationale : the economic story BEFORE looking at results (Arnott, Harvey & Markowitz 2019)
- reference : the paper it comes from
- param_grid: a SMALL, pre-registered list of parameter sets. Every entry counts as a trial
              in the Deflated Sharpe Ratio, so a big grid is punished automatically.
"""
from __future__ import annotations

import abc
from dataclasses import dataclass, field

import pandas as pd


@dataclass
class Strategy(abc.ABC):
    name: str = "base"
    rationale: str = ""
    reference: str = ""
    bar: str = "1min"                       # bar size the strategy expects ("1min", "30min", "1day", ...)
    n_symbols: int = 1                      # 1 = each symbol separately; 2 = pairs; 0 = whole universe as one portfolio
    flat_eod: bool = True                   # True = intraday (forced flat at each close); False = may hold overnight
    needs_fit: bool = False                 # True if it estimates parameters (then refit per fold)
    post_pub_date: str | None = None        # optional YYYY-MM-DD split to report pre vs post-publication decay (W1/O38)
    param_grid: list[dict] = field(default_factory=lambda: [{}])

    @abc.abstractmethod
    def weights(self, bars: dict[str, pd.DataFrame], params: dict,
                fit_end: pd.Timestamp | None = None) -> pd.DataFrame:
        """Return DataFrame(index=bar times, columns=symbols) of target weights.

        If needs_fit, any estimation must use only bars with index < fit_end.
        """

    def benchmark_weights(self, bars: dict[str, pd.DataFrame], params: dict) -> pd.DataFrame | None:
        """Passive twin for strategies that hold overnight: same assets and sizing, no timing signal.

        The pipeline requires a holding strategy to beat this twin (alpha t-stat), because a long-only
        timing rule on assets with positive drift earns the risk premium even when its signal is noise.
        None = no benchmark (intraday strategies are flat overnight, so the premium is not available).
        """
        return None

    def describe(self) -> dict:
        return {"name": self.name, "rationale": self.rationale, "reference": self.reference,
                "bar": self.bar, "n_trials": len(self.param_grid), "flat_eod": self.flat_eod,
                "post_pub_date": self.post_pub_date}


def bar_end_times(index: pd.DatetimeIndex) -> pd.Series:
    """Time at which each bar CLOSES (= decision time), as HH:MM strings.

    Bars are labelled by start; bar length is inferred from the most common spacing.
    """
    step = pd.Series(index).diff().mode().iloc[0] if len(index) > 1 else pd.Timedelta(minutes=1)
    return pd.Series((index + step).strftime("%H:%M"), index=index)
