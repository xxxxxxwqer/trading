"""Performance statistics, incl. Probabilistic & Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, norm, skew

from ..config import TRADING_DAYS

EULER_GAMMA = 0.5772156649015329


def sharpe(daily: pd.Series, annualise: bool = True) -> float:
    d = pd.Series(daily).dropna()
    if len(d) < 2 or d.std(ddof=1) == 0:
        return 0.0
    s = d.mean() / d.std(ddof=1)
    return float(s * np.sqrt(TRADING_DAYS)) if annualise else float(s)


def max_drawdown(daily: pd.Series) -> float:
    eq = (1 + pd.Series(daily).fillna(0)).cumprod()
    return float((eq / eq.cummax() - 1).min())


def probabilistic_sharpe_ratio(daily: pd.Series, sr_benchmark: float = 0.0) -> float:
    """P(true per-period SR > sr_benchmark) given sample length, skew and kurtosis.

    PSR = Phi( (SR - SR*) sqrt(T-1) / sqrt(1 - g3 SR + (g4-1)/4 SR^2) ), SR per period (NOT annualised).
    """
    d = pd.Series(daily).dropna()
    T = len(d)
    if T < 3:
        return float("nan")
    sr = sharpe(d, annualise=False)
    g3 = skew(d)
    g4 = kurtosis(d, fisher=False)
    denom = np.sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr**2))
    return float(norm.cdf((sr - sr_benchmark) * np.sqrt(T - 1) / denom))


def expected_max_sharpe(n_trials: int, sr_variance: float) -> float:
    """Expected maximum of n_trials per-period Sharpe ratios under the null of zero skill."""
    if n_trials <= 1:
        return 0.0
    return float(np.sqrt(sr_variance) * ((1 - EULER_GAMMA) * norm.ppf(1 - 1 / n_trials)
                                         + EULER_GAMMA * norm.ppf(1 - 1 / (n_trials * np.e))))


def deflated_sharpe_ratio(daily: pd.Series, n_trials: int, trial_sharpes: list[float] | None = None) -> float:
    """PSR against the Sharpe you'd expect from the luckiest of `n_trials` skill-less strategies.

    trial_sharpes: per-period Sharpe of every trial; their variance sets the null's scale.
    If unavailable we fall back to the sampling variance of a Sharpe estimate, 1/T.
    """
    d = pd.Series(daily).dropna()
    if trial_sharpes is not None and len(trial_sharpes) > 1:
        var = float(np.var(trial_sharpes, ddof=1))
    else:
        var = 1.0 / max(1, len(d))
    return probabilistic_sharpe_ratio(d, expected_max_sharpe(n_trials, var))


def t_stat(daily: pd.Series) -> float:
    d = pd.Series(daily).dropna()
    return float(sharpe(d, annualise=False) * np.sqrt(len(d))) if len(d) > 1 else 0.0


def alpha_vs_benchmark(strat: pd.Series, bench: pd.Series, nw_lags: int = 10) -> dict:
    """OLS of strategy on passive-benchmark daily returns: r_s = a + b * r_b + e.

    The alpha t-stat uses Newey-West (Bartlett) standard errors so overlapping monthly holdings do not
    inflate it. A long-only timing strategy with high Sharpe but alpha t ~ 0 is just the risk premium.
    """
    df = pd.concat([pd.Series(strat), pd.Series(bench)], axis=1, keys=["s", "b"]).dropna()
    n = len(df)
    nan = float("nan")
    if n < 30 or df["b"].std() == 0:
        return {"n": n, "alpha_ann": nan, "beta": nan, "alpha_t": nan, "corr": nan, "bench_sharpe": nan}
    X = np.column_stack([np.ones(n), df["b"].to_numpy()])
    y = df["s"].to_numpy()
    xtx_inv = np.linalg.inv(X.T @ X)
    coef = xtx_inv @ X.T @ y
    u = (y - X @ coef)[:, None] * X                     # score contributions
    S = u.T @ u
    for lag in range(1, min(nw_lags, n - 1) + 1):
        w = 1.0 - lag / (nw_lags + 1.0)
        G = u[lag:].T @ u[:-lag]
        S += w * (G + G.T)
    cov = xtx_inv @ S @ xtx_inv
    se_a = float(np.sqrt(cov[0, 0])) if cov[0, 0] > 0 else nan
    return {"n": n, "alpha_ann": float(coef[0] * TRADING_DAYS), "beta": float(coef[1]),
            "alpha_t": float(coef[0] / se_a) if se_a == se_a and se_a > 0 else nan,
            "corr": float(df["s"].corr(df["b"])), "bench_sharpe": sharpe(df["b"])}


def summary(daily: pd.Series, turnover: pd.Series | None = None) -> dict:
    d = pd.Series(daily).dropna()
    n = len(d)
    eq = (1 + d).prod()
    out = {
        "days": n,
        "total_return": float(eq - 1),
        "cagr": float(eq ** (TRADING_DAYS / n) - 1) if n else float("nan"),
        "ann_vol": float(d.std(ddof=1) * np.sqrt(TRADING_DAYS)) if n > 1 else float("nan"),
        "sharpe": sharpe(d),
        "t_stat": t_stat(d),
        "max_drawdown": max_drawdown(d),
        "hit_rate": float((d[d != 0] > 0).mean()) if (d != 0).any() else float("nan"),
        "active_days": int((d != 0).sum()),
        "psr_0": probabilistic_sharpe_ratio(d),
        "skew": float(skew(d)) if n > 2 else float("nan"),
        "kurtosis": float(kurtosis(d, fisher=False)) if n > 3 else float("nan"),
    }
    if turnover is not None:
        out["avg_daily_turnover"] = float(turnover.mean())
    return out
