"""Mean-reversion tools for pairs / stat-arb (Instagram post #2; Avellaneda & Lee 2010)."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class OUFit:
    kappa: float      # mean-reversion speed per bar
    mu: float         # long-run mean
    sigma: float      # diffusion per sqrt(bar)
    sigma_eq: float   # equilibrium std = sigma / sqrt(2 kappa)
    half_life: float  # bars for a deviation to halve = ln2 / kappa

    def s_score(self, x):
        return (np.asarray(x) - self.mu) / self.sigma_eq


def fit_ou(x: pd.Series | np.ndarray) -> OUFit:
    """Fit an Ornstein-Uhlenbeck process via its exact AR(1) discretisation:
        x_{t+1} = a + b x_t + e,   b = exp(-kappa),  mu = a/(1-b),  Var(e) = sigma_eq^2 (1-b^2)
    """
    x = np.asarray(pd.Series(x).dropna(), dtype=float)
    X, Y = x[:-1], x[1:]
    b, a = np.polyfit(X, Y, 1)
    resid = Y - (a + b * X)
    if not 0 < b < 1:
        return OUFit(kappa=0.0, mu=float(x.mean()), sigma=float(resid.std()), sigma_eq=np.inf, half_life=np.inf)
    kappa = -np.log(b)
    sigma_eq = resid.std() / np.sqrt(1 - b**2)
    return OUFit(kappa=kappa, mu=a / (1 - b), sigma=sigma_eq * np.sqrt(2 * kappa), sigma_eq=sigma_eq,
                 half_life=np.log(2) / kappa)


def engle_granger(y: pd.Series, x: pd.Series) -> dict:
    """Engle-Granger two-step: OLS hedge ratio + ADF-type cointegration test (statsmodels.coint)."""
    from statsmodels.tsa.stattools import coint

    beta, alpha = np.polyfit(np.asarray(x), np.asarray(y), 1)
    t, p, _ = coint(y, x)
    return {"alpha": alpha, "beta": beta, "t_stat": t, "p_value": p, "spread": y - (alpha + beta * x)}


def kalman_hedge_ratio(y: pd.Series, x: pd.Series, delta: float = 1e-5, obs_var: float = 1e-3) -> pd.DataFrame:
    """Kalman FILTER (not smoother) for y_t = alpha_t + beta_t x_t + v_t with random-walk states.

    Output row t uses observations up to and including t:
      alpha, beta : posterior state estimates after seeing (x_t, y_t)
      spread      : y_t - (alpha_{t|t-1} + beta_{t|t-1} x_t)  -> the one-step-ahead forecast error
      spread_std  : its predicted standard deviation sqrt(Q_t)
    `delta` controls how fast beta may drift (bigger = faster adaptation, noisier).
    """
    yv, xv = np.asarray(y, float), np.asarray(x, float)
    n = len(yv)
    theta = np.zeros(2)
    P = np.eye(2)
    Vw = delta / (1 - delta) * np.eye(2)
    out = np.full((n, 4), np.nan)
    for t in range(n):
        F = np.array([1.0, xv[t]])
        R = P + Vw                       # predict state covariance
        yhat = F @ theta                 # predict observation
        Q = F @ R @ F + obs_var
        e = yv[t] - yhat
        K = R @ F / Q                    # Kalman gain
        theta = theta + K * e            # update
        P = R - np.outer(K, F) @ R
        out[t] = (theta[0], theta[1], e, np.sqrt(Q))
    return pd.DataFrame(out, index=y.index, columns=["alpha", "beta", "spread", "spread_std"])
