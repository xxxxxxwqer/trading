"""Volatility estimators (Instagram post #3): historical, EWMA, GARCH(1,1), realized variance + HAR."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from ..config import TRADING_DAYS
from ..data.calendar import session_dates


def realized_vol(returns: pd.Series, window: int = 20, periods_per_year: int = TRADING_DAYS) -> pd.Series:
    """Rolling standard deviation, annualised. Every day in the window has the same weight."""
    return returns.rolling(window).std() * np.sqrt(periods_per_year)


def ewma_vol(returns: pd.Series, lam: float = 0.94, periods_per_year: int = TRADING_DAYS) -> pd.Series:
    """RiskMetrics: s2_t = lam*s2_{t-1} + (1-lam)*r_{t-1}^2. Value at t is the forecast FOR t
    (uses returns up to t-1). Effective memory ~ 1/(1-lam) = 17 days for lam=0.94."""
    r2 = returns.pow(2).shift(1)
    var = r2.ewm(alpha=1 - lam, adjust=False).mean()
    return np.sqrt(var * periods_per_year)


@dataclass
class Garch11:
    omega: float
    alpha: float
    beta: float
    mu: float

    @property
    def persistence(self) -> float:
        return self.alpha + self.beta

    @property
    def long_run_var(self) -> float:
        return self.omega / max(1e-12, 1 - self.persistence)

    @property
    def half_life(self) -> float:
        """Days for a variance shock to halve: ln(0.5)/ln(alpha+beta)."""
        return np.log(0.5) / np.log(self.persistence) if 0 < self.persistence < 1 else np.inf

    def conditional_var(self, r: np.ndarray) -> np.ndarray:
        """sigma^2_t for t=0..n (last element = one-step-ahead forecast)."""
        e = np.asarray(r) - self.mu
        s2 = np.empty(len(e) + 1)
        s2[0] = np.var(e) if len(e) > 1 else self.long_run_var
        for t in range(len(e)):
            s2[t + 1] = self.omega + self.alpha * e[t] ** 2 + self.beta * s2[t]
        return s2

    def forecast(self, r: np.ndarray, horizon: int = 1) -> np.ndarray:
        """h-step variance forecasts: they decay geometrically toward the long-run variance."""
        s2 = self.conditional_var(r)[-1]
        out, lr, p = [], self.long_run_var, self.persistence
        for h in range(horizon):
            out.append(lr + p**h * (s2 - lr))
        return np.array(out)


def fit_garch11(returns: pd.Series | np.ndarray) -> Garch11:
    """Gaussian quasi-maximum-likelihood GARCH(1,1). Fit on the TRAINING window only."""
    r = np.asarray(pd.Series(returns).dropna(), dtype=float)
    scale = r.std()
    x = r / scale  # numerical stability

    def nll(p):
        mu, w, a, b = p
        if w <= 0 or a < 0 or b < 0 or a + b >= 0.999:
            return 1e10
        e = x - mu
        s2 = np.empty(len(e))
        s2[0] = e.var()
        for t in range(1, len(e)):
            s2[t] = w + a * e[t - 1] ** 2 + b * s2[t - 1]
        return 0.5 * np.sum(np.log(s2) + e**2 / s2)

    res = minimize(nll, x0=[0.0, 0.05, 0.08, 0.9], method="Nelder-Mead",
                   options={"maxiter": 4000, "xatol": 1e-7, "fatol": 1e-7})
    mu, w, a, b = res.x
    return Garch11(omega=w * scale**2, alpha=a, beta=b, mu=mu * scale)


def realized_variance_daily(bars: pd.DataFrame, sample: str = "5min") -> pd.Series:
    """Sum of squared intraday log returns per session (5-minute sampling to dampen microstructure noise)."""
    from ..data.calendar import resample_bars
    b = resample_bars(bars, sample) if sample not in ("1min", None) else bars
    lr = np.log(b["close"]).groupby(session_dates(b.index)).diff()
    rv = lr.pow(2).groupby(session_dates(b.index)).sum()
    rv.index = pd.to_datetime(rv.index)
    return rv.rename("rv")


def fit_har(rv: pd.Series):
    """Corsi (2009) HAR-RV: RV_{t+1} = c + b_d RV_t + b_w mean(RV_{t-4..t}) + b_m mean(RV_{t-21..t}).

    Returns (statsmodels OLS result, design DataFrame). Fit on training data only.
    """
    import statsmodels.api as sm

    X = pd.DataFrame({"rv_d": rv, "rv_w": rv.rolling(5).mean(), "rv_m": rv.rolling(22).mean()})
    y = rv.shift(-1).rename("rv_next")
    data = pd.concat([y, X], axis=1).dropna()
    model = sm.OLS(data["rv_next"], sm.add_constant(data[["rv_d", "rv_w", "rv_m"]])).fit(cov_type="HAC", cov_kwds={"maxlags": 5})
    return model, X
