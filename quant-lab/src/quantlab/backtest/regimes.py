"""Regime split of daily strategy returns (quant_context AA6) and top-k-day dependence.

Rules that keep this honest:
1. The regime variable must be known at t-1 (pass it already shifted).
2. Tercile cut-offs use an EXPANDING window: a full-sample quantile would classify 2019 using 2020's vol.
3. "Drop the k best days" shows whether the P&L comes from a handful of crisis days.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .metrics import sharpe


def trailing_vol(close: pd.Series, window: int = 20) -> pd.Series:
    """Daily close-to-close realised vol over `window` sessions, SHIFTED so the value at t uses data to t-1."""
    r = close.pct_change()
    return r.rolling(window).std().shift(1)


def regime_labels(regime_var: pd.Series, min_hist: int = 252) -> pd.Series:
    """'low' / 'mid' / 'high' by expanding terciles (NaN until `min_hist` observations exist)."""
    v = regime_var.astype(float)
    q1 = v.expanding(min_hist).quantile(1 / 3)
    q2 = v.expanding(min_hist).quantile(2 / 3)
    lab = pd.Series(np.select([v <= q1, v <= q2], ["low", "mid"], "high"), index=v.index, dtype=object)
    return lab.where(q1.notna() & v.notna())


def regime_table(daily_ret: pd.Series, labels: pd.Series) -> pd.DataFrame:
    """Per regime: days, mean (bp), annualised Sharpe, hit rate, worst day (bp), share of total P&L."""
    lab = labels.reindex(daily_ret.index)
    d = daily_ret[lab.notna()]
    g = d.groupby(lab[lab.notna()])
    total = d.sum()
    tab = pd.DataFrame({
        "days": g.size(),
        "mean_bp": g.mean() * 1e4,
        "sharpe": g.apply(lambda x: sharpe(x)),
        "hit_rate": g.apply(lambda x: float((x[x != 0] > 0).mean()) if (x != 0).any() else float("nan")),
        "worst_bp": g.min() * 1e4,
        "pnl_share": g.sum() / total if total != 0 else np.nan,
    })
    return tab.reindex([r for r in ("low", "mid", "high") if r in tab.index])


def drop_top_k_sharpe(daily_ret: pd.Series, ks=(5, 10)) -> dict:
    """Sharpe after removing the k best days. A large drop means a 'crisis-day strategy', not a daily edge."""
    d = daily_ret.dropna()
    out = {"all": sharpe(d)}
    for k in ks:
        out[f"drop_top{k}"] = sharpe(d.drop(d.nlargest(k).index)) if len(d) > k + 2 else float("nan")
    return out
