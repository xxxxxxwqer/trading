"""Synthetic minute bars with KNOWN properties.

Why: with free data you only get ~30 days of 1-minute bars, too short to tell skill from luck.
Synthetic data lets us check that (a) the engine has no look-ahead and (b) the validation
pipeline detects an effect we planted on purpose and rejects pure noise.

Model per day d and minute m (390 minutes, 09:30-15:59):
    r[d,m] = sigma_d * u(m) * z[d,m]                 (z ~ Student-t, fat tails)
    sigma_d follows a 2-state Markov regime (calm / stressed)
    u(m)   = U-shaped intraday volatility profile (high at open and close)
Optional planted effect (Gao et al. 2018 style market intraday momentum):
    the last 30 minutes drift by  momentum_beta * (return from prev close to 10:00)
Overnight gap: N(0, overnight_vol).

Daily mode (interval "1day"): daily bars generated directly (fast, decades long) with an optional
planted TREND: r_d = sigma_d * (trend_strength * m_d + z_d), m_d a slow AR(1) drift (half-life
`trend_halflife` days, unit variance). trend_strength=0 is a pure random walk (the null for TSMOM).
"""
from __future__ import annotations

import zlib

import numpy as np
import pandas as pd

from ..config import RTH_MINUTES, TZ
from .base import DataSource


def intraday_vol_profile(n: int = RTH_MINUTES) -> np.ndarray:
    """U-shaped profile, normalised so the mean of squares is 1."""
    x = np.linspace(0, 1, n)
    u = 1.0 + 1.6 * np.exp(-x / 0.06) + 0.6 * np.exp(-(1 - x) / 0.08)
    return u / np.sqrt(np.mean(u**2))


class SyntheticSource(DataSource):
    name = "synthetic"

    def __init__(self, annual_vol: float = 0.18, momentum_beta: float = 0.0, start_price: float = 100.0,
                 overnight_vol: float = 0.004, seed: int = 7, pair_beta: float = 1.5,
                 pair_kappa_per_min: float = 0.05, pair_resid_vol: float = 0.0008,
                 trend_strength: float = 0.0, trend_halflife: float = 120.0, drift_annual: float = 0.04, **_):
        super().__init__(cache_dir=None)
        self.annual_vol = annual_vol
        self.momentum_beta = momentum_beta
        self.start_price = start_price
        self.overnight_vol = overnight_vol
        self.seed = seed
        self.pair_beta = pair_beta
        self.pair_kappa = pair_kappa_per_min
        self.pair_resid_vol = pair_resid_vol
        self.trend_strength = trend_strength
        self.trend_halflife = trend_halflife
        self.drift_annual = drift_annual

    # -- public helpers ---------------------------------------------------
    def _rng(self, symbol: str) -> np.random.Generator:
        return np.random.default_rng(self.seed + zlib.crc32(symbol.encode()) % 10_000)

    def _fetch(self, symbol, start, end, interval):
        days = pd.bdate_range(start.normalize(), end.normalize())
        from ..config import is_daily
        if is_daily(interval):
            return self._daily(symbol, days)
        if symbol.upper().endswith("_B") and symbol.upper().startswith("PAIR"):
            leg_a = self._fetch(symbol[:-2] + "_A", start, end, "1min")
            return self._pair_leg(leg_a, symbol)
        bars = self._single(symbol, days)
        if interval not in ("1min", "1m"):
            from .calendar import resample_bars
            bars = resample_bars(bars.tz_convert(TZ), interval)
        return bars

    def _single(self, symbol: str, days: pd.DatetimeIndex) -> pd.DataFrame:
        rng = self._rng(symbol)
        n_d, n_m = len(days), RTH_MINUTES
        u = intraday_vol_profile(n_m)
        # 2-state regime for daily vol (calm 0.8x, stressed 2x), sticky transitions
        state = np.zeros(n_d, dtype=int)
        for i in range(1, n_d):
            stay = 0.97 if state[i - 1] == 0 else 0.90
            state[i] = state[i - 1] if rng.random() < stay else 1 - state[i - 1]
        daily_sigma = self.annual_vol / np.sqrt(252) * np.where(state == 1, 2.0, 0.8)
        z = rng.standard_t(df=5, size=(n_d, n_m)) / np.sqrt(5 / 3)
        r = daily_sigma[:, None] / np.sqrt(n_m) * u[None, :] * z
        gap = rng.normal(0, self.overnight_vol, size=n_d)

        if self.momentum_beta:
            # predictor = overnight gap + first 30 minutes; spread drift evenly over last 30 minutes
            pred = gap + r[:, :30].sum(axis=1)
            r[:, -30:] += (self.momentum_beta * pred / 30)[:, None]

        log_close = np.log(self.start_price) + np.cumsum((gap[:, None] * (np.arange(n_m) == 0) + r).ravel())
        close = np.exp(log_close)
        prev = np.r_[np.exp(np.log(self.start_price)), close[:-1]]
        open_ = prev * np.exp(np.where(np.tile(np.arange(n_m) == 0, n_d), gap.repeat(n_m), 0.0))
        wiggle = np.abs(rng.normal(0, 0.25, size=close.size)) * np.abs(np.log(close / open_)) + 1e-5
        high = np.maximum(open_, close) * (1 + wiggle)
        low = np.minimum(open_, close) * (1 - wiggle)
        vol_profile = (u**2) * 2_000
        volume = (vol_profile[None, :] * np.where(state == 1, 1.8, 1.0)[:, None]
                  * rng.lognormal(0, 0.3, size=(n_d, n_m))).ravel().round()
        idx = _minute_index(days)
        return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=idx)

    def _daily(self, symbol: str, days: pd.DatetimeIndex) -> pd.DataFrame:
        """Daily OHLCV with regime-switching vol and an optional slow trend component."""
        rng = self._rng(symbol)
        n = len(days)
        state = np.zeros(n, dtype=int)
        for i in range(1, n):
            stay = 0.97 if state[i - 1] == 0 else 0.90
            state[i] = state[i - 1] if rng.random() < stay else 1 - state[i - 1]
        sig = self.annual_vol / np.sqrt(252) * np.where(state == 1, 2.0, 0.8)
        phi = 0.5 ** (1.0 / self.trend_halflife)
        e = rng.normal(0, np.sqrt(1 - phi**2), n)
        m = np.zeros(n)
        for i in range(1, n):
            m[i] = phi * m[i - 1] + e[i]
        z = rng.standard_t(df=5, size=n) / np.sqrt(5 / 3)
        r = self.drift_annual / 252 + sig * (self.trend_strength * m + z)
        close = self.start_price * np.exp(np.cumsum(r))
        prev = np.r_[self.start_price, close[:-1]]
        open_ = prev * np.exp(rng.normal(0, 0.25, n) * sig)
        span = np.abs(rng.normal(0, 0.6, n)) * sig + 1e-5
        high = np.maximum(open_, close) * (1 + span)
        low = np.minimum(open_, close) * (1 - span)
        volume = (1e6 * np.where(state == 1, 1.8, 1.0) * rng.lognormal(0, 0.3, n)).round()
        idx = (days + pd.Timedelta(hours=9, minutes=30)).tz_localize(TZ)
        return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": volume}, index=idx)

    def _pair_leg(self, leg_a: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """B = beta*A (in log space, slowly drifting beta) + OU residual => cointegrated pair."""
        rng = self._rng(symbol)
        n = len(leg_a)
        beta = self.pair_beta + np.cumsum(rng.normal(0, 2e-5, size=n))  # slow drift -> Kalman useful
        x = np.zeros(n)
        b = np.exp(-self.pair_kappa)
        eps = rng.normal(0, self.pair_resid_vol, size=n)
        for i in range(1, n):
            x[i] = b * x[i - 1] + eps[i]
        log_b = beta * np.log(leg_a["close"].to_numpy() / leg_a["close"].iloc[0]) + np.log(50.0) + x
        close = np.exp(log_b)
        open_ = np.r_[close[0], close[:-1]]
        high = np.maximum(open_, close) * (1 + 1e-4)
        low = np.minimum(open_, close) * (1 - 1e-4)
        return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close,
                             "volume": leg_a["volume"].to_numpy()}, index=leg_a.index)


def _minute_index(days: pd.DatetimeIndex) -> pd.DatetimeIndex:
    offs = pd.to_timedelta(np.arange(RTH_MINUTES), unit="min") + pd.Timedelta(hours=9, minutes=30)
    idx = (days.values[:, None] + offs.values[None, :]).ravel()
    return pd.DatetimeIndex(idx).tz_localize(TZ)
